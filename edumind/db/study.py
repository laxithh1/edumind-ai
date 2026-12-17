"""Database functions for summaries, quizzes and quiz scores. Every function checks ownership."""

import json

from edumind.db.connection import get_connection, utc_now
from edumind.db.notebooks import get_notebook, touch_notebook
from edumind.errors import EduMindError
from edumind.models import Citation, QuizQuestion


def save_summary(
    user_id: int,
    notebook_id: int,
    scope: str,
    source_ids: list[int] | None,
    length: str,
    content: str,
    citations: list[Citation],
) -> int:
    """Save a summary of a file or the whole notebook and return its id."""
    get_notebook(user_id, notebook_id)
    if scope not in ("source", "notebook") or length not in ("short", "detailed"):
        raise EduMindError("Invalid summary options.", "study")
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO summaries
                (notebook_id, user_id, scope, source_ids_json, length, content, citations_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                notebook_id,
                user_id,
                scope,
                json.dumps(source_ids or []),
                length,
                content,
                json.dumps([c.to_dict() for c in citations]),
                utc_now(),
            ),
        )
        conn.commit()
        summary_id = cur.lastrowid
        assert summary_id is not None
    finally:
        conn.close()
    touch_notebook(notebook_id)
    return summary_id


def list_summaries(user_id: int, notebook_id: int) -> list[dict]:
    """The summaries of the student's notebook, newest first."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, scope, source_ids_json, length, content, citations_json, created_at
            FROM summaries
            WHERE notebook_id = ? AND user_id = ?
            ORDER BY id DESC
            """,
            (notebook_id, user_id),
        ).fetchall()
    finally:
        conn.close()
    return [
        {
            "id": row["id"],
            "scope": row["scope"],
            "source_ids": json.loads(row["source_ids_json"] or "[]"),
            "length": row["length"],
            "content": row["content"],
            "citations": [Citation.from_dict(item) for item in json.loads(row["citations_json"] or "[]")],
            "created_at": row["created_at"],
        }
        for row in rows
    ]


def clear_summaries(user_id: int, notebook_id: int) -> int:
    """Delete the summaries of the student's notebook and return how many were deleted."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        cur = conn.execute(
            "DELETE FROM summaries WHERE notebook_id = ? AND user_id = ?", (notebook_id, user_id)
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def save_quiz(user_id: int, notebook_id: int, title: str, questions: list[QuizQuestion]) -> int:
    """Save a quiz in the student's notebook and return its id."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO quizzes (notebook_id, user_id, title, questions_json, created_at) VALUES (?, ?, ?, ?, ?)",
            (notebook_id, user_id, title, json.dumps([q.to_dict() for q in questions]), utc_now()),
        )
        conn.commit()
        quiz_id = cur.lastrowid
        assert quiz_id is not None
    finally:
        conn.close()
    touch_notebook(notebook_id)
    return quiz_id


def get_quiz(user_id: int, quiz_id: int) -> dict:
    """Load one quiz, or raise if it is missing or someone else's."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, notebook_id, title, questions_json, created_at FROM quizzes WHERE id = ? AND user_id = ?",
            (quiz_id, user_id),
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        raise EduMindError("Quiz not found.", "study")
    return {
        "id": row["id"],
        "notebook_id": row["notebook_id"],
        "title": row["title"],
        "questions": [QuizQuestion.from_dict(item) for item in json.loads(row["questions_json"])],
        "created_at": row["created_at"],
    }


def count_quizzes(user_id: int, notebook_id: int) -> int:
    """How many quizzes the student's notebook has."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS total FROM quizzes WHERE notebook_id = ? AND user_id = ?", (notebook_id, user_id)
        ).fetchone()
        return row["total"]
    finally:
        conn.close()


def clear_quizzes(user_id: int, notebook_id: int) -> int:
    """Delete the quizzes of the student's notebook, and so their scores. Returns how many quizzes."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        cur = conn.execute(
            "DELETE FROM quizzes WHERE notebook_id = ? AND user_id = ?", (notebook_id, user_id)
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def save_attempt(user_id: int, quiz_id: int, answers: list[int | None], score: int, total: int) -> int:
    """Save the student's answers and score for one of their quizzes and return its id."""
    get_quiz(user_id, quiz_id)
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO quiz_attempts (quiz_id, user_id, answers_json, score, total, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (quiz_id, user_id, json.dumps(answers), score, total, utc_now()),
        )
        conn.commit()
        attempt_id = cur.lastrowid
        assert attempt_id is not None
        return attempt_id
    finally:
        conn.close()


def list_attempts(user_id: int, notebook_id: int) -> list[dict]:
    """The quiz scores of the student's notebook, newest first."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT q.title AS quiz_title, a.score, a.total, a.created_at
            FROM quiz_attempts a
            JOIN quizzes q ON q.id = a.quiz_id
            WHERE q.notebook_id = ? AND a.user_id = ?
            ORDER BY a.id DESC
            """,
            (notebook_id, user_id),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def list_quizzes(user_id: int, notebook_id: int) -> list[dict]:
    """The quizzes of the student's notebook, newest first, each with its number of questions and its
    tries: how many, the last score and the best score (None when never taken)."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        quizzes = conn.execute(
            "SELECT id, title, questions_json, created_at FROM quizzes WHERE notebook_id = ? AND user_id = ? "
            "ORDER BY id DESC",
            (notebook_id, user_id),
        ).fetchall()
        attempts = conn.execute(
            "SELECT quiz_id, score, total FROM quiz_attempts WHERE user_id = ? ORDER BY id",
            (user_id,),
        ).fetchall()
    finally:
        conn.close()
    tries: dict[int, list] = {}
    for attempt in attempts:
        tries.setdefault(attempt["quiz_id"], []).append(attempt)
    result = []
    for quiz in quizzes:
        taken = tries.get(quiz["id"], [])
        result.append({
            "id": quiz["id"],
            "title": quiz["title"],
            "created_at": quiz["created_at"],
            "question_count": len(json.loads(quiz["questions_json"])),
            "tries": len(taken),
            "last_score": taken[-1]["score"] if taken else None,
            "best_score": max(attempt["score"] for attempt in taken) if taken else None,
        })
    return result


def latest_attempt(user_id: int, quiz_id: int) -> dict | None:
    """The student's most recent try at one of their quizzes (answers, score, total), or None."""
    get_quiz(user_id, quiz_id)
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT answers_json, score, total, created_at FROM quiz_attempts "
            "WHERE quiz_id = ? AND user_id = ? ORDER BY id DESC LIMIT 1",
            (quiz_id, user_id),
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        return None
    return {
        "answers": json.loads(row["answers_json"]),
        "score": row["score"],
        "total": row["total"],
        "created_at": row["created_at"],
    }


def recent_quiz_questions(user_id: int, notebook_id: int, limit: int) -> list[str]:
    """The question texts of the notebook's latest quizzes, newest first, at most limit of them."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT questions_json FROM quizzes WHERE notebook_id = ? AND user_id = ? ORDER BY id DESC",
            (notebook_id, user_id),
        ).fetchall()
    finally:
        conn.close()
    questions = [item["question"] for row in rows for item in json.loads(row["questions_json"])]
    return questions[:limit]


def get_study_stats(user_id: int) -> dict:
    """Totals for the student's home page: notebooks, ready PDFs, questions asked and quiz results."""
    conn = get_connection()
    try:
        notebook_count = conn.execute(
            "SELECT COUNT(*) FROM notebooks WHERE user_id = ?", (user_id,)
        ).fetchone()[0]
        source_count = conn.execute(
            "SELECT COUNT(*) FROM sources WHERE user_id = ? AND status = 'ready'", (user_id,)
        ).fetchone()[0]
        question_count = conn.execute(
            "SELECT COUNT(*) FROM messages WHERE user_id = ? AND role = 'user'", (user_id,)
        ).fetchone()[0]
        quiz_row = conn.execute(
            "SELECT COUNT(*), SUM(score), SUM(total) FROM quiz_attempts WHERE user_id = ?", (user_id,)
        ).fetchone()
    finally:
        conn.close()
    attempts, score, total = quiz_row[0], quiz_row[1] or 0, quiz_row[2] or 0
    return {
        "notebooks": notebook_count,
        "sources": source_count,
        "questions": question_count,
        "quizzes": attempts,
        "average_score": round(100 * score / total) if total else None,
    }
