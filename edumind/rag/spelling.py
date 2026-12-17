"""Fix typos in a question using the words of the student's own course files.

The search compares meanings, and a misspelled word ("softwreengnering") has no meaning to compare, so the
right page is missed. Every word in the course files (and every pair of neighbouring words, written
together, so "softwareengineering" -> "software engineering") is a known word; an unknown word in the
question is replaced by the closest known one. The search then runs for both questions, so a wrong fix
can never lose a page the original question would have found.
"""

import re
from difflib import get_close_matches

from edumind import config

WORD = re.compile(r"[^\W\d_]+")


def course_vocabulary(chunks: list[dict]) -> dict[str, str]:
    """Known words of the course: lowercase word, or two neighbouring words written together -> real form."""
    vocabulary: dict[str, str] = {}
    for chunk in chunks:
        for line in chunk["text"].splitlines():
            words = [word.lower() for word in WORD.findall(line)]
            for word in words:
                if len(word) >= config.SPELL_MIN_WORD:
                    vocabulary.setdefault(word, word)
            for first, second in zip(words, words[1:]):
                if len(first) >= config.SPELL_MIN_WORD and len(second) >= config.SPELL_MIN_WORD:
                    vocabulary.setdefault(first + second, f"{first} {second}")
    return vocabulary


def correct_question(question: str, vocabulary: dict[str, str]) -> str:
    """The question with each unknown word replaced by the closest course word, if one is close enough."""
    known = list(vocabulary)
    # Swapped letters ("kye" for "key") score badly on short words, so they are matched by their letters.
    by_letters: dict[str, str] = {}
    for word in known:
        if " " not in vocabulary[word]:
            by_letters.setdefault("".join(sorted(word)), word)

    def fix(match: re.Match) -> str:
        """Replace one word when it is unknown and something in the course is close to it."""
        word = match.group(0)
        lower = word.lower()
        if len(lower) < config.SPELL_MIN_WORD or lower in vocabulary:
            return word
        # A fix must be about as long as the typed word ("thanks" is not a typo of "than").
        allowed = max(1, len(lower) // 5)
        for candidate in get_close_matches(lower, known, n=3, cutoff=config.SPELL_CUTOFF):
            if abs(len(candidate) - len(lower)) <= allowed:
                return vocabulary[candidate]
        return by_letters.get("".join(sorted(lower)), word)

    return WORD.sub(fix, question)
