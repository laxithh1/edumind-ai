"""Create multiple-choice quizzes from a student's sources, and grade them."""

import json
import random
import re
from typing import Callable

from edumind import config
from edumind.db.chunks import get_chunks_for_sources
from edumind.db.study import recent_quiz_questions
from edumind.errors import EduMindError
from edumind.models import Citation, LLMResponse, QuizQuestion
from edumind.rag.highlighter import pick_highlight, quoted_highlight, repeated_lines
from edumind.rag.llm import ask_llm
from edumind.rag.summarizer import ready_source_ids

SYSTEM_PROMPT = """Create {num} multiple-choice questions that test understanding of the numbered passages.
Use ONLY these passages. Each question has exactly 4 different options and exactly one correct
answer. Mix easy and harder questions and cover different passages. Vary the kind of question:
what a term means, applying an idea to a small example, comparing two ideas, which statement is
true, what happens next in a process, spotting a mistake. Write in the same language as the passages. The explanation talks to the student about "your slides" or "your files" and never
mentions passages or their numbers. "quote" is the exact words of the source passage that prove the answer, copied word for
word (the shortest part that does, never the slide title or page footer). Reply with JSON only, no other
text, in this format:
{{"questions": [{{"question": "...", "options": ["...", "...", "...", "..."], "correct_index": 0,
"explanation": "One sentence on why.", "source": 1, "quote": "..."}}]}}"""


AVOID_TEXT = """The student already had these questions in earlier quizzes. Write new ones: ask about other
facts, or test a fact in a clearly different way. At most {allowed} of your questions may cover a fact
listed here.
{questions}"""


def _pick_passages(chunks: list[dict], limit: int, rng: random.Random) -> list[dict]:
    """At most limit passages, picked at random and in a random order, so each quiz starts somewhere else."""
    return rng.sample(chunks, min(limit, len(chunks)))


def _avoid_text(earlier: list[str], num_questions: int) -> str:
    """The note listing earlier questions, or "" for a notebook's first quiz."""
    if not earlier:
        return ""
    allowed = max(1, num_questions // 5)
    return AVOID_TEXT.format(allowed=allowed, questions="\n".join(f"- {question}" for question in earlier))


def _problem_with(item: dict, passage_count: int) -> str | None:
    """Why one question is invalid, or None if it is fine."""
    question = item.get("question")
    options = item.get("options")
    correct_index = item.get("correct_index")
    explanation = item.get("explanation")
    source = item.get("source")
    if not isinstance(question, str) or not question.strip():
        return "a question is empty"
    if not isinstance(options, list) or len(options) != 4:
        return "a question doesn't have exactly 4 options"
    if not all(isinstance(option, str) and option.strip() for option in options):
        return "an option is empty"
    if len(set(options)) != 4:
        return "a question has repeated options"
    if not isinstance(correct_index, int) or isinstance(correct_index, bool) or not 0 <= correct_index <= 3:
        return "correct_index must be 0 to 3"
    if not isinstance(explanation, str) or not explanation.strip():
        return "an explanation is empty"
    if not isinstance(source, int) or isinstance(source, bool) or not 1 <= source <= passage_count:
        return f"source must be between 1 and {passage_count}"
    return None


def _parse_quiz(reply: str, num: int, passage_count: int) -> tuple[list[dict] | None, str]:
    """Parse and check the AI's JSON. Returns (questions, "") or (None, the reason it is invalid)."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", reply.strip())
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return None, "it isn't valid JSON"
    questions = data.get("questions") if isinstance(data, dict) else None
    if not isinstance(questions, list) or len(questions) != num:
        return None, f"it must have exactly {num} questions"
    for item in questions:
        problem = _problem_with(item, passage_count) if isinstance(item, dict) else "a question isn't an object"
        if problem:
            return None, problem
    return questions, ""


def generate_quiz(
    user_id: int,
    notebook_id: int,
    num_questions: int,
    source_ids: list[int] | None = None,
    llm: Callable[..., LLMResponse] = ask_llm,
    model: str | None = None,
    rng: random.Random | None = None,
) -> list[QuizQuestion]:
    """Ask the AI for a quiz on the chosen ready sources, checking its reply strictly.

    Each quiz differs: the passages come in a random order (rng, for tests), and the AI is told the
    notebook's recent questions so it writes new ones.
    """
    if num_questions not in config.QUIZ_SIZES:
        raise EduMindError("Choose 5, 10 or 15 questions.", "quiz")
    ready = ready_source_ids(user_id, notebook_id, source_ids, "quiz")
    all_chunks = get_chunks_for_sources(ready)
    skip = repeated_lines(all_chunks)  # footers and repeated titles are never highlighted
    passages = _pick_passages(all_chunks, config.QUIZ_MAX_CHUNKS, rng or random.Random())
    material = "\n\n".join(
        f"[{n}] ({chunk['file_name']}, p. {chunk['page_number']})\n{chunk['text']}"
        for n, chunk in enumerate(passages, start=1)
    )
    earlier = recent_quiz_questions(user_id, notebook_id, config.QUIZ_AVOID_RECENT)
    avoid = _avoid_text(earlier, num_questions)
    if avoid:
        material = f"{material}\n\n{avoid}"
    system = SYSTEM_PROMPT.format(num=num_questions)
    # Room for every question and explanation, plus the thinking before it.
    max_tokens = num_questions * config.QUIZ_TOKENS_PER_QUESTION + config.QUIZ_THINKING_TOKENS
    messages = [{"role": "user", "content": material}]

    reply = llm(system, messages, max_tokens=max_tokens, model=model)
    questions, reason = _parse_quiz(reply.text, num_questions, len(passages))
    if questions is None:
        messages = messages + [
            {"role": "assistant", "content": reply.text},
            {"role": "user", "content": f"That reply was not valid: {reason}. Reply again with JSON only, in the exact format."},
        ]
        reply = llm(system, messages, max_tokens=max_tokens, model=model)
        questions, reason = _parse_quiz(reply.text, num_questions, len(passages))
    if questions is None:
        raise EduMindError("Couldn't create a valid quiz. Please try again.", "quiz")

    result = []
    for item in questions:
        passage = passages[item["source"] - 1]
        # Highlight the AI's quote if it is really in the passage, else the lines closest to the answer.
        quote = item.get("quote") if isinstance(item.get("quote"), str) else ""
        claim = f'{item["question"]} {item["options"][item["correct_index"]]}. {item["explanation"]}'
        highlight = quoted_highlight(passage["text"], [quote], skip) or pick_highlight(
            passage["text"], [quote, claim], skip
        )
        citation = Citation(item["source"], passage["file_name"], passage["page_number"], passage["text"], highlight)
        result.append(
            QuizQuestion(item["question"], item["options"], item["correct_index"], item["explanation"], citation)
        )
    return result


def grade_quiz(questions: list[QuizQuestion], answers: list[int | None]) -> tuple[int, int, list[bool]]:
    """Returns (score, total, correct or not per question). No answer counts as wrong."""
    results = [answer == question.correct_index for question, answer in zip(questions, answers)]
    return sum(results), len(questions), results
