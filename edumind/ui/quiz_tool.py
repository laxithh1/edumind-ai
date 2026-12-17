"""The Quiz tab in the Study tools panel."""

import streamlit as st

from edumind import config
from edumind.db import study
from edumind.db.connection import utc_now
from edumind.db.sources import count_ready_sources
from edumind.errors import EduMindError
from edumind.db.notebooks import get_notebook
from edumind.rag import quiz_generator, study_pdf
from edumind.ui import session
from edumind.ui.components import render_citations, render_clear_button


def _generate(user: dict, notebook_id: int, num_questions: int) -> None:
    """Write a new quiz, save it and make it the active one."""
    with st.spinner("Writing your quiz…"):
        questions = quiz_generator.generate_quiz(
            user["id"], notebook_id, num_questions,
            source_ids=session.get_selected_source_ids(notebook_id),
            model=session.ai_model_id(),
        )
    when = utc_now()[:16].replace("T", " ")
    title = f"Quiz · {when} · {len(questions)} questions"
    quiz_id = study.save_quiz(user["id"], notebook_id, title, questions)
    session.set_ui_value(f"active_quiz_{notebook_id}", quiz_id)
    st.rerun()


def _render_start(user: dict, notebook_id: int) -> None:
    """Choose a quiz size and generate the quiz."""
    size = st.segmented_control(
        "Number of questions",
        list(config.QUIZ_SIZES),
        default=config.QUIZ_SIZES[0],
        required=True,
        key=f"quiz_size_{notebook_id}",
    )
    if st.button(
        "Generate quiz",
        key=f"quiz_generate_{notebook_id}",
        type="primary",
        icon=":material/quiz:",
        width="stretch",
    ):
        try:
            _generate(user, notebook_id, size)
        except EduMindError as error:
            st.error(error.user_message)


def _render_questions(user: dict, notebook_id: int, quiz: dict) -> None:
    """Show the questions and grade the answers on submit."""
    answers = []
    for i, question in enumerate(quiz["questions"], start=1):
        choice = st.radio(
            f"{i}. {question.question}",
            range(len(question.options)),
            index=None,
            format_func=lambda option, options=question.options: options[option],
            key=f"quiz_{quiz['id']}_q{i}",
        )
        answers.append(choice)
    if st.button("Submit answers", key=f"quiz_submit_{quiz['id']}", type="primary", width="stretch"):
        score, total, correct = quiz_generator.grade_quiz(quiz["questions"], answers)
        study.save_attempt(user["id"], quiz["id"], answers, score, total)
        result = {"score": score, "total": total, "correct": correct}
        session.set_ui_value(f"quiz_result_{notebook_id}", result)
        st.rerun()


def _render_result(notebook_id: int, quiz: dict, result: dict) -> None:
    """Show the score, then what was right and why, and a button for a new quiz."""
    st.metric("Score", f"{result['score']}/{result['total']}", border=True)
    for i, (question, correct) in enumerate(zip(quiz["questions"], result["correct"]), start=1):
        st.markdown(f"**{i}. {question.question}**")
        if correct:
            st.markdown(":green[:material/check_circle: Correct]")
        else:
            st.markdown(f":red[:material/cancel: Wrong — correct answer:] {question.options[question.correct_index]}")
        st.caption(question.explanation)
        if question.citation:
            render_citations([question.citation], key=f"quiz_{quiz['id']}_q{i}")
    if st.button("New quiz", key=f"quiz_new_{notebook_id}", icon=":material/refresh:", width="stretch"):
        session.clear_ui_value(f"active_quiz_{notebook_id}")
        session.clear_ui_value(f"quiz_result_{notebook_id}")
        st.rerun()


def _quiz_file_name(notebook_name: str, quiz: dict) -> str:
    """A safe download name such as 'Databases_quiz_5_questions.pdf'."""
    safe_name = "".join(c if c.isalnum() else "_" for c in notebook_name).strip("_") or "EduMind"
    return f"{safe_name}_quiz_{len(quiz['questions'])}_questions.pdf"


def _render_download(user: dict, notebook_id: int, quiz: dict) -> None:
    """A Download PDF button for the quiz on screen. The PDF is only built when it is clicked."""
    notebook_name = get_notebook(user["id"], notebook_id)["name"]
    st.download_button(
        "Download quiz as PDF",
        data=lambda: study_pdf.build_quiz_pdf(quiz["questions"], notebook_name, quiz["created_at"]),
        file_name=_quiz_file_name(notebook_name, quiz),
        mime="application/pdf",
        key=f"quiz_pdf_{quiz['id']}",
        icon=":material/download:",
        width="stretch",
        on_click="ignore",
        help="The questions, then the answer key on the last page. Good for practising on paper.",
    )


def _render_past_scores(user: dict, notebook_id: int) -> None:
    """A small table of every saved score in this notebook."""
    attempts = study.list_attempts(user["id"], notebook_id)
    if not attempts:
        return
    st.markdown("**Past scores**")
    rows = [
        {
            "Quiz": attempt["quiz_title"],
            "Score": f"{attempt['score']}/{attempt['total']}",
            "Date": attempt["created_at"][:10],
        }
        for attempt in attempts
    ]
    st.dataframe(rows, hide_index=True, alt="Past quiz scores")


def _clear_quizzes(user: dict, notebook_id: int) -> None:
    """Delete every quiz and score in this notebook, and forget the quiz on screen."""
    study.clear_quizzes(user["id"], notebook_id)
    session.clear_ui_value(f"active_quiz_{notebook_id}")
    session.clear_ui_value(f"quiz_result_{notebook_id}")


def render_quiz_tool(user: dict, notebook_id: int) -> None:
    """Show the step the student is on: start, answer or result."""
    if count_ready_sources(user["id"], notebook_id) == 0:
        st.info("Upload a PDF to create a quiz.")
        return

    quiz_id = session.get_ui_value(f"active_quiz_{notebook_id}")
    if quiz_id is None:
        _render_start(user, notebook_id)
    else:
        quiz = study.get_quiz(user["id"], quiz_id)
        _render_download(user, notebook_id, quiz)
        result = session.get_ui_value(f"quiz_result_{notebook_id}")
        if result is None:
            _render_questions(user, notebook_id, quiz)
        else:
            _render_result(notebook_id, quiz, result)
    _render_past_scores(user, notebook_id)
    if study.count_quizzes(user["id"], notebook_id) > 0:
        render_clear_button(
            "Clear quizzes",
            "Clear all quizzes and scores in this notebook? This can't be undone.",
            f"quizzes_{notebook_id}",
            lambda: _clear_quizzes(user, notebook_id),
        )
