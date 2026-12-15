# AGENTS.md — Rules for AI coding assistants

> Read this whole file before you write any code. Follow it exactly.
> If a task prompt and this file disagree, stop and ask the person which one to follow.

## 1. What this project is

**EduMind AI** is a Streamlit web app for students. A student signs up, creates a **notebook** (one per course), uploads course **PDFs**, and then:

- asks questions and gets answers **based on those PDFs**, with **file + page citations**. When a question needs judgement (for example "what will the exam focus on?"), the AI answers carefully and says it is its own judgement
- generates **summaries** of a file or the whole notebook
- generates **multiple-choice quizzes** and gets a score

The method is **RAG (Retrieval-Augmented Generation)**: find the relevant passages first, then let the AI write from them. If the answer is not in the PDFs, the app says so clearly before it offers any general knowledge.

This is a university graduation project (Nişantaşı University, fall 2026). The goal for December is a fully working demo, not a public product.

## 2. Stack — do not change

| Part | Tool |
| --- | --- |
| Language | Python 3.11 |
| Screens | Streamlit |
| PDF text | PyMuPDF (`import fitz`) |
| Embeddings | `sentence-transformers`, model name from `config.EMBEDDING_MODEL` |
| Vector search | `faiss-cpu` |
| Database | SQLite through Python's built-in `sqlite3` |
| Passwords | `bcrypt` |
| AI model | DeepSeek (`deepseek-flash`, `deepseek-v4-pro`) through the official `anthropic` Python SDK, pointed at DeepSeek's Anthropic-compatible endpoint (`config.LLM_BASE_URL`) |
| Settings | `python-dotenv` + `edumind/config.py` |
| Tests | `pytest` |

Do **not** add a new library unless the task says so. If you think one is needed, stop and say which one and why.

## 3. Folder map

```
edumind-ai/
├── AGENTS.md              ← this file
├── CLAUDE.md              ← one line: "Read and follow AGENTS.md."
├── README.md
├── requirements.txt
├── pytest.ini
├── .env.example           ← copy to .env and add your key (never commit .env)
├── app.py                 ← Streamlit entry point
├── edumind/
│   ├── config.py          ← ALL settings live here
│   ├── errors.py          ← EduMindError, NoTextError, log_error, log_info
│   ├── models.py          ← shared dataclasses (PageText, Chunk, Citation, Answer…)
│   ├── db/                ← Track B: SQLite tables and functions
│   ├── auth/              ← Track B: passwords, sign-up, login
│   ├── rag/               ← Track A: the AI "brain" (PDF → chunks → vectors → answers)
│   └── ui/                ← Track C: Streamlit screens and panels
├── tests/
│   ├── conftest.py        ← shared test setup (temporary data folder)
│   ├── fakes.py           ← FakeLLM for tests (no real API calls)
│   └── fixtures/          ← test PDFs made by make_fixtures.py
├── eval/                  ← Track D: evaluation questions, runner, results
├── docs/                  ← URS, overview, task plan
├── report/                ← final report files
├── team/                  ← one short file per member (first Pull Request practice)
├── scripts/               ← helper scripts (make_sample_db.py)
├── sample_data/           ← edumind_sample.db: demo database for viewing, built by the script
├── .streamlit/config.toml ← app colors and theme
└── data/                  ← created at runtime: database, uploads, indexes (never commit)
```

## 4. Golden rules

1. **Only touch the files your task lists.** If you must change another file, stop and say which file and why.
2. **Never change expected values in a test to make it pass.** Fix the code instead.
3. **Keep the layers separate.**
   - `edumind/rag/` never imports `streamlit`.
   - `edumind/ui/` never calls FAISS, the embedding model, or the `anthropic` SDK directly. It calls functions in `edumind/rag/` and `edumind/db/`.
4. **All settings come from `edumind/config.py`.** No hardcoded paths, model names, sizes, or limits anywhere else.
5. **Secrets stay out of code.** The API key is read from `.env` through `config`. Never print it, never commit `.env` or `data/`.
6. **Every function that touches a student's data takes `user_id` and checks ownership.** A student can never read, change, or delete another student's notebooks, files, chats, summaries, or quizzes. The only exceptions are the internal helpers in `edumind/db/chunks.py` and `edumind/rag/vector_store.py`, which are called only after ownership has already been checked.
7. **SQL uses `?` placeholders.** Never build SQL with f-strings or `+`.
8. **Type hints on every function**, plus a one or two line docstring.
9. **No bare `print()`.** Use `log_info()` or `log_error()` from `edumind/errors.py`.
10. **Small and readable beats clever.** Teammates are learning; write code a beginner can follow.

## 5. Error handling — mandatory

- Expected problems raise `EduMindError(user_message, where)`. Creating one **automatically prints** this line in the terminal:
  `[EduMind ERROR] <where>: <user_message>`
- A PDF with no readable text raises `NoTextError` (a subclass of `EduMindError`).
- `user_message` is written for a student: short, plain, and says what to do next.
- Unexpected exceptions are caught at the edge (UI or indexer), logged with `log_error(where, message, exc)` which prints the traceback in the terminal, and shown to the student as a short friendly message.
- **The app must never crash or show a raw traceback in the browser.** Every UI section is wrapped with `safe_render()` from `edumind/ui/safe.py`.

## 6. Testing

- Tests live in `tests/test_<module>.py` and use `pytest`.
- Test PDFs come from `tests/fixtures/make_fixtures.py`: `sample.pdf` (12 pages), `second.pdf` (3 pages), `scanned.pdf` (image only), `not_a_pdf.pdf` (broken file). Their exact content is listed in task T-03.
- Tests use a **temporary data folder** through the `tmp_data` fixture in `tests/conftest.py`. Never write to the real `data/` folder in a test.
- Tests **must not call the real DeepSeek API**. Use `FakeLLM` from `tests/fakes.py`. A test that needs the real API is marked `@pytest.mark.live` and is skipped by default.
- Normal test run: `python -m pytest -v -m "not live"`
- When a task gives expected values (page numbers, counts, messages), the tests must assert exactly those values.

## 7. Track rules

**Track A, AI pipeline (`edumind/rag/`)**
- Functions that call the AI accept an `llm` argument that defaults to `ask_llm`, so tests can pass `FakeLLM`.
- Every passage sent to the AI carries its file name and page number.
- Facts about the course come only from the passages, with citations. The AI may add judgement or general knowledge only when it clearly labels it, and never invents course facts (dates, grading, what the instructor said).
- When the files don't contain the answer, the AI says so and starts its reply with the hidden `[NOT_IN_FILES]` tag, which sets `Answer.found` to False. The evaluation's honesty score depends on this.
- The embedding model is loaded once and reused.

**Track B, data and accounts (`edumind/db/`, `edumind/auth/`)**
- Get connections with `get_connection()` from `edumind/db/connection.py` (foreign keys on, rows as dict-like objects).
- Functions return plain `dict`s or dataclasses from `edumind/models.py`, never raw cursor objects.
- Emails are trimmed and lowercased before saving or searching.

**Track C, screens (`edumind/ui/`, `app.py`)**
- Page and panel files only render. They hold no business logic.
- Session helpers live in `edumind/ui/session.py`. Don't read `st.session_state` keys directly elsewhere.
- Every panel is called through `safe_render(name, function, *args)`.
- Use Streamlit's built-in widgets. No custom HTML or JavaScript unless the task says so.

**Track D, evaluation (`eval/`)**
- Evaluation uses its own data folder (`eval/.data/`) and never touches the real `data/` folder.
- Expected answers in `eval/questions.json` are written by people reading the PDFs, never invented by AI.

## 8. Git

- Work only on your own branch. **Never push to `dev` or `main`.**
- Before starting a task: `git checkout YOUR-BRANCH` then `git pull origin dev`.
- Commit message format: `T-XX: <task title>`.
- One task = one Pull Request into `dev`.
- Never use `git add -f` or upload files through the GitHub website. Never commit `data/`.
- `sample_data/edumind_sample.db` is only changed by running `python scripts/make_sample_db.py` after a schema change, never by hand or by the app.

## 9. Definition of done

A task is done when **all** of these are true:

- [ ] The code does what the task says, and only the listed files changed.
- [ ] Its tests pass with `python -m pytest -v -m "not live"`, and the whole test suite still passes.
- [ ] The "Check it yourself" step in the task gives the expected result.
- [ ] Errors print `[EduMind ERROR] …` in the terminal and show a friendly message on screen.
- [ ] No secrets, no `data/`, and no `.env` in the commit.
- [ ] A Pull Request into `dev` is open, titled `T-XX: <task title>`.
