# EduMind AI — Project Task Plan

**Draft 0.1 · 26 October 2026 · Owner: Laith Aldarawsheh**

> **Takeaway:** 45 small tasks across 8 weeks get EduMind from an empty repo to a tested demo. Every coding task is a prompt you paste into your AI tool (Antigravity or any other). It builds the code, prints clear errors, and tests itself.

Related documents: **URS** (requirement IDs such as FR-21), **Project Overview PDF**, and **AGENTS.md** (the rulebook every prompt reads first).

> **Change, 8 December 2026:** the AI model is now **DeepSeek**, not Claude. Read "Claude" in older task text as "the AI model". Keys go in `.env` as `DEEPSEEK_API_KEY` (plus an optional `DEEPSEEK_EVAL_API_KEY` for evaluation). The models are `deepseek-flash` (default) and `deepseek-v4-pro`, so T-39 compares Flash vs Pro instead of Sonnet vs Opus. The chat may also give clearly labelled judgement; see AGENTS.md §7.

---

## 0. Open questions (assumptions used in this draft)

Each assumption below is already built into the plan. If one is wrong, tell Laith and the affected tasks get updated.

| # | Question | Assumption used | Affects |
| --- | --- | --- | --- |
| Q1 | What is the exact final deadline (report + demo)? | About **18 December 2026**; week 8 is the final week | Schedule, T-44, T-45 |
| Q2 | What operating system do Hamza's and Tamer's laptops use? | Windows (macOS commands are given too) | T-04 |
| Q3 | Will any course PDFs be in Turkish? | Yes, possibly, so a **multilingual** embedding model is used | T-02, T-11 |
| Q4 | What are the university report template and its formatting rules? | Not uploaded yet, so T-41 is blocked until it is | T-41, T-42 |
| Q5 | Does the university or advisor allow AI-assisted code and writing? | Yes for code, as long as each member can explain their part; report text is written by the team and only helped by AI | T-42 |
| Q6 | Can the GitHub repo use protected branches? | Laith gets **GitHub Pro free through the Student Developer Pack**, because private repos on the free plan can't protect branches | T-01 |
| Q7 | How are Claude API keys shared? | Laith creates **one key per member** in his Anthropic Console, with a spending limit | T-02, T-04 |
| Q8 | Which 3 real course PDFs will be used for evaluation? | Chosen by the team in week 4 | T-37 |
| Q9 | Who takes the "Lead" level tasks? | Laith (he can hand some to members later) | Task board |

---

## 1. How this plan works

**Tracks.** Each task belongs to one track so that people rarely touch the same files.

| Track | What it covers | Main folders |
| --- | --- | --- |
| **0 · Setup** | Repo, skeleton, test files, laptops | root, `tests/fixtures/` |
| **A · AI pipeline** | PDF → chunks → embeddings → FAISS → Claude answers, summaries, quizzes | `edumind/rag/` |
| **B · Data & accounts** | Database tables, sign-up, login, saving everything | `edumind/db/`, `edumind/auth/` |
| **C · Screens** | Every Streamlit page and panel | `app.py`, `edumind/ui/` |
| **D · Evaluation** | Test questions, runner, results | `eval/` |
| **E · Report & delivery** | Report, figures, demo | `report/` |

**Levels.** A level tells Laith who a task suits when he assigns it.

| Level | Meaning |
| --- | --- |
| **Beginner** | Paste the prompt, run the check, push. Good first tasks. |
| **Medium** | Same, but involves a few moving parts. Read the "What you built" note carefully. |
| **Lead** | Ties several parts together or needs judgment. Recommended for Laith. |

**Statuses** on the task board:

`To Do` → `In Progress` → `Submitted` (Pull Request open) → `Changes requested` (if Laith asks for fixes) → `Done` (merged into `dev`)

**Branches.**

```
main      ← finished, working versions only (Laith merges dev → main at milestones)
  └── dev       ← Laith's branch: everyone's work is combined and tested here
        ├── hamza   ← Hamza pushes here, then opens a Pull Request into dev
        └── tamer   ← Tamer pushes here, then opens a Pull Request into dev
```

Nobody except Laith merges into `dev` or `main`.

**What every task contains.**

- **Header:** track, level, what it needs first, the only files it may touch, and the URS requirements it covers.
- **Prompt:** copy everything in the box into your AI tool. It always tells the AI to read `AGENTS.md`, build exactly one thing, print clear `[EduMind ERROR]` messages when something goes wrong, then write and run tests with expected values fixed by the task.
- **Check it yourself:** what you must see with your own eyes. The AI cannot mark its own homework.
- **Git:** the exact commands to save and send your work.
- **What you built:** two plain sentences so you can explain your part in the presentation and defense.

---

## 2. How to do a task (step by step)

1. **Get assigned.** Laith puts your name in the Owner column of the task board.
2. **Get the latest code.** Open a terminal in the `edumind-ai` folder:
   ```
   git checkout YOUR-BRANCH
   git pull origin dev
   ```
3. **Set status** to `In Progress`.
4. **Open the project** in your AI tool (Antigravity, VS Code with an AI, etc.). Start a **new chat** for each task.
5. **Paste the prompt** from the task, everything inside the box.
6. **Let it finish.** It will create files, run the tests, and show the output. Read the last lines: you want to see `passed` and no `failed`.
7. **Do "Check it yourself."** If what you see matches the task, continue. If not, go to step 8.
8. **If anything fails:** use the **Fix prompt** in section 3 in the same chat. Repeat until the check passes. If you're stuck after 3 tries, message Laith with a screenshot.
9. **Run all tests once** to be sure you didn't break anything else:
   ```
   python -m pytest -v -m "not live"
   ```
10. **Save and send** using the task's Git commands, then open a **Pull Request**:
    GitHub → your repo → **Pull requests** → **New pull request** → base: `dev`, compare: `YOUR-BRANCH` → title `T-XX: <task title>` → **Create pull request**.
11. **Set status** to `Submitted`.
12. **Read "What you built"** and make sure you could explain it in two sentences.

---

## 3. Fix prompt and review prompt (same for every task)

**Fix prompt.** Use it when a test fails, the app shows an error, or "Check it yourself" doesn't match.

```text
Read AGENTS.md first. I am working on task T-XX (same task as above in this chat).
It did not work. Here is what I did and what I saw:
[describe in one or two sentences]

Here is the full output, including any lines that start with [EduMind ERROR]:
[paste everything from the terminal]

Fix it. Rules:
- Only edit the files listed in task T-XX.
- Do not change the expected values in the tests.
- First explain the cause in two plain sentences, then fix it.
- Then run the tests again and show me the full output.
```

**Review prompt.** Use it when Laith marks your Pull Request `Changes requested`.

```text
Read AGENTS.md first. My Pull Request for task T-XX was reviewed.
Here are the reviewer's comments:
[paste the comments]

Apply each comment. Rules:
- Only edit the files listed in task T-XX.
- Do not change the expected values in the tests.
- List each comment and what you changed for it.
- Run python -m pytest -v -m "not live" and show me the full output.
```

After the fix: run the task's Git commands again (same commit message plus " (review fixes)"). The Pull Request updates by itself.

---

## 4. Laith's review checklist (every Pull Request)

- [ ] Only the files listed in the task changed (GitHub → Pull Request → **Files changed**).
- [ ] The tests assert the **exact expected values** written in the task and were not weakened.
- [ ] `python -m pytest -v -m "not live"` passes on `dev` after merging locally.
- [ ] No API key, `.env`, `data/`, or test database in the commit.
- [ ] Error paths raise `EduMindError` with a friendly message; nothing prints a raw traceback to the screen.
- [ ] Code is readable; no unexplained new libraries.
- [ ] The member can say the "What you built" sentences in their own words (ask them once a week).

Merge with **Squash and merge**, then tell the team to `git pull origin dev`.

---

## 5. Schedule and milestones

| Week | Dates | Focus | Milestone at the end |
| --- | --- | --- | --- |
| W1 | Oct 26 – Nov 1 | Setup, first database and PDF pieces | Repo ready; every member merged one PR; test PDFs exist |
| W2 | Nov 2 – Nov 8 | Accounts, chunks, embeddings, Claude connection, login screen | A student can sign up and log in |
| W3 | Nov 9 – Nov 15 | Notebooks, sources, FAISS, indexer, upload screen | Upload a PDF and see it indexed |
| W4 | Nov 16 – Nov 22 | Retrieval, cited answers, chat screen | **First full demo: ask a question, get a cited answer** |
| W5 | Nov 23 – Nov 29 | Summaries, quizzes, their screens; eval questions; report outline | All "Must" features working |
| W6 | Nov 30 – Dec 6 | "Should" features, error-proofing, look, privacy test | **Feature freeze (Dec 6)** |
| W7 | Dec 7 – Dec 13 | Evaluation runs, results, screenshots, report drafting | Results tables and report draft |
| W8 | Dec 14 – deadline | Release v1.0, final report, demo rehearsal | **Delivered** |

After the feature freeze, only bug fixes are merged.

---

## 6. Task board

Copy this table into the shared tracker. Owner and Status are filled in by Laith.

| ID | Task | Track | Level | Needs first | Week | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T-01 | Create the GitHub repository and branches | 0 | Lead | — | W1 |  | To Do |
| T-02 | Project skeleton, settings, errors, shared types | 0 | Lead | T-01 | W1 |  | To Do |
| T-03 | Generate the test PDFs | 0 | Beginner | T-02 | W1 | Hamza | Done |
| T-04 | Set up your laptop and make your first Pull Request | 0 | Beginner | T-02 | W1 | Hamza, Tamer | Done |
| T-05 | Database connection and tables | B | Medium | T-02 | W1 |  | To Do |
| T-06 | Password hashing | B | Beginner | T-02 | W1 |  | To Do |
| T-07 | User functions | B | Beginner | T-05 | W2 |  | To Do |
| T-08 | Sign-up and login rules | B | Medium | T-06, T-07 | W2 |  | To Do |
| T-09 | Read text from a PDF, page by page | A | Beginner | T-03 | W1 | Hamza | Done |
| T-10 | Split pages into chunks | A | Beginner | T-09 | W2 | Hamza | Done |
| T-11 | Turn text into embeddings | A | Medium | T-02 | W2 | Hamza | Done |
| T-12 | Connect to Claude | A | Lead | T-02 | W2 |  | To Do |
| T-13 | App shell, session and safe sections | C | Medium | T-05 | W2 |  | To Do |
| T-14 | Login and sign-up screen | C | Beginner | T-08, T-13 | W2 | Hamza | Done |
| T-15 | Notebook functions | B | Beginner | T-05 | W2 |  | To Do |
| T-16 | Source and chunk functions | B | Medium | T-15 | W3 |  | To Do |
| T-17 | FAISS vector store | A | Medium | T-11 | W3 |  | To Do |
| T-18 | Indexer: from upload to searchable | A | Lead | T-10, T-16, T-17 | W3 |  | To Do |
| T-19 | Notebooks screen | C | Beginner | T-14, T-18 | W3 |  | To Do |
| T-20 | Notebook three-panel layout | C | Beginner | T-13 | W3 |  | To Do |
| T-21 | Sources panel: upload, progress, list, delete | C | Medium | T-18, T-20 | W3 |  | To Do |
| T-22 | Retriever | A | Medium | T-18 | W4 |  | To Do |
| T-23 | Answers with citations | A | Lead | T-12, T-22 | W4 |  | To Do |
| T-24 | Chat message functions | B | Beginner | T-15 | W4 |  | To Do |
| T-25 | Chat panel | C | Medium | T-20, T-23, T-24 | W4 |  | To Do |
| T-26 | Summary and quiz functions | B | Beginner | T-15 | W4 |  | To Do |
| T-27 | Summarizer | A | Lead | T-12, T-16 | W5 |  | To Do |
| T-28 | Quiz generator and grading | A | Medium | T-12, T-16 | W5 |  | To Do |
| T-29 | Summary screen | C | Medium | T-25, T-26, T-27 | W5 |  | To Do |
| T-30 | Quiz screen | C | Medium | T-25, T-26, T-28 | W5 |  | To Do |
| T-31 | Follow-up questions and answer language | A | Medium | T-23, T-25 | W6 |  | To Do |
| T-32 | Choose which sources to use | C | Medium | T-21 | W6 |  | To Do |
| T-33 | Clear chat history | C | Beginner | T-31 | W6 |  | To Do |
| T-34 | Error-proofing pass on every screen | C | Medium | T-29 – T-33 | W6 |  | To Do |
| T-35 | Look and feel | C | Beginner | T-13 | W6 |  | To Do |
| T-36 | Privacy and full-flow test | B | Medium | T-23, T-27, T-28 | W6 |  | To Do |
| T-37 | Evaluation question set (no coding) | D | Beginner | — | W4 – W5 |  | To Do |
| T-38 | Evaluation runner | D | Lead | T-23, T-37 | W6 |  | To Do |
| T-39 | Run Sonnet vs Opus and grade answers | D | Beginner | T-38 | W7 |  | To Do |
| T-40 | Results tables and chart | D | Medium | T-39 | W7 |  | To Do |
| T-41 | Report outline from the university template | E | Lead | Template (Q4) | W5 |  | Blocked |
| T-42 | Write report chapters | E | All | T-41 | W5 – W8 |  | To Do |
| T-43 | Screenshots and diagrams | E | Beginner | T-35 | W7 |  | To Do |
| T-44 | Release v1.0 | 0 | Lead | T-36, T-40 | W8 |  | To Do |
| T-45 | Demo script and rehearsal | E | All | T-44 | W8 |  | To Do |

---

## 7. The tasks

### Phase 0 · Setup (Week 1)

---

### T-01 · Create the GitHub repository and branches

| Track | Level | Needs first | Who | URS |
| --- | --- | --- | --- | --- |
| 0 · Setup | Lead | — | Laith (manual steps, no AI prompt) | — |

**Steps**

1. **Get GitHub Pro for free (recommended).** Apply for the GitHub Student Developer Pack with your university email at education.github.com/pack. Private repos on the free plan can't protect branches; Pro can. Approval can take a few days, so continue with the steps below meanwhile.
2. **Create the repo.** GitHub → **New repository** → name `edumind-ai` → **Private** → add a README → .gitignore template **Python** → Create.
3. **Create the branches** on your laptop:
   ```
   git clone https://github.com/LAITH-USERNAME/edumind-ai.git
   cd edumind-ai
   git checkout -b dev
   git push -u origin dev
   git checkout -b hamza
   git push -u origin hamza
   git checkout dev
   git checkout -b tamer
   git push -u origin tamer
   git checkout dev
   ```
4. **Make `dev` the default branch:** Settings → General → Default branch → `dev`. New Pull Requests will then point at `dev` automatically.
5. **Add the team:** Settings → Collaborators → add Hamza and Tamer.
6. **Protect `main` and `dev`** (once Pro is active): Settings → Branches → add a rule for each → tick **Require a pull request before merging**. Leave "Do not allow bypassing" unticked so you, as admin, can still push setup commits.
7. **Squash merges only:** Settings → General → Pull Requests → allow **Squash merging** only.
8. **Create the shared task board** by copying section 6 of this plan into the team's tracker.

**Check it yourself**
- `git branch -a` lists `main`, `dev`, `hamza`, `tamer`.
- Hamza and Tamer have accepted their invitations.

**What you built:** A private GitHub repository where `main` holds finished versions, `dev` combines everyone's work, and each member has a personal branch. Only Laith merges into `dev` and `main`, so every change is reviewed first.

---

### T-02 · Project skeleton, settings, errors, shared types

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| 0 · Setup | Lead | T-01 | Everything listed in the prompt | NFR-06, NFR-08, NFR-11, NFR-12 |

**Before you paste:** copy `AGENTS.md` from this plan into the repo root.

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-02: create the project skeleton.
Create exactly these files and nothing else:

1. requirements.txt with (no version pins for now): streamlit, pymupdf, sentence-transformers,
   faiss-cpu, numpy, bcrypt, anthropic, python-dotenv, pytest
2. .gitignore that ignores: .env, data/, eval/.data/, eval/pdfs/, .venv/, __pycache__/,
   .pytest_cache/, *.pyc. Do NOT ignore tests/fixtures/*.pdf.
3. .env.example with two lines:
   ANTHROPIC_API_KEY=your-key-here
   EDUMIND_MODEL=claude-sonnet-5-5
4. pytest.ini: testpaths = tests, and register the marker
   "live: calls the real Claude API and costs money".
5. CLAUDE.md with one line: Read and follow AGENTS.md.
6. README.md: project name, one-paragraph description, and "How to run" steps:
   create venv, pip install -r requirements.txt, copy .env.example to .env and add the key,
   streamlit run app.py, python -m pytest -v -m "not live".
7. Empty package files: edumind/__init__.py, edumind/db/__init__.py, edumind/auth/__init__.py,
   edumind/rag/__init__.py, edumind/ui/__init__.py
8. Placeholder files so the folders exist: docs/.gitkeep, eval/.gitkeep, report/.gitkeep,
   team/.gitkeep, tests/fixtures/.gitkeep

9. edumind/errors.py:
   - class EduMindError(Exception): __init__(self, user_message: str, where: str = "app").
     Stores user_message and where. Creating one immediately calls log_error(where, user_message).
   - class NoTextError(EduMindError): for PDFs with no readable text.
   - log_error(where: str, message: str, exc: Exception | None = None) -> None:
     prints "[EduMind ERROR] {where}: {message}" to stderr; if exc is given, also prints its traceback.
   - log_info(where: str, message: str) -> None: prints "[EduMind] {where}: {message}".

10. edumind/config.py (loads .env with python-dotenv):
   - APP_NAME = "EduMind AI"
   - data_dir() -> Path: from env EDUMIND_DATA_DIR, default "data". Read the env var on every call.
   - db_path() = data_dir()/"edumind.db"; upload_dir() = data_dir()/"uploads";
     index_dir() = data_dir()/"indexes"; ensure_dirs() creates all three folders.
   - EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
   - EMBEDDING_DIM = 384
   - CHUNK_SIZE = 800 and CHUNK_OVERLAP = 150 (characters)
   - TOP_K = 5 and MIN_SCORE = 0.30
   - MAX_FILE_MB = 50 and MAX_PAGES = 500
   - llm_model() -> str: env EDUMIND_MODEL, default "claude-sonnet-5-5". Read on every call.
   - LLM_MAX_TOKENS = 1500
   - SUMMARY_DIRECT_LIMIT_CHARS = 120_000
   - QUIZ_SIZES = (5, 10, 15) and QUIZ_MAX_CHUNKS = 30
   - NOTEBOOK_NAME_MAX = 60, FIRST_NAME_MAX = 50, PASSWORD_MIN_LENGTH = 8
   - MODEL_PRICES_PER_MTOK = {"claude-sonnet-5-5": {"input": None, "output": None},
     "claude-opus-5-5": {"input": None, "output": None}}
     with a comment: "Fill in USD per million tokens from Anthropic's pricing page."
   - get_api_key() -> str: returns env ANTHROPIC_API_KEY; if missing or equal to "your-key-here",
     raise EduMindError("The Claude API key is missing. Add ANTHROPIC_API_KEY to your .env file.", "config").

11. edumind/models.py with these dataclasses (type hints, short docstrings):
   - PageText(page_number: int, text: str)
   - Chunk(source_id: int, page_number: int, chunk_index: int, text: str, id: int | None = None)
   - RetrievedChunk(chunk_id: int, source_id: int, file_name: str, page_number: int, text: str, score: float)
   - Citation(number: int, file_name: str, page_number: int, text: str) with to_dict() and
     classmethod from_dict()
   - Answer(text: str, citations: list[Citation], found: bool, input_tokens: int = 0, output_tokens: int = 0)
   - LLMResponse(text: str, input_tokens: int, output_tokens: int, model: str)
   - QuizQuestion(question: str, options: list[str], correct_index: int, explanation: str,
     citation: Citation | None = None) with to_dict() and classmethod from_dict()

12. tests/conftest.py:
   - fixture tmp_data(monkeypatch, tmp_path): sets env EDUMIND_DATA_DIR to tmp_path/"data",
     calls config.ensure_dirs(), returns that path.
   - fixture fixtures_dir: returns Path to tests/fixtures.
13. tests/fakes.py: class FakeLLM. __init__(self, responses: str | list[str]).
   __call__(self, system, messages, max_tokens=None, model=None) -> LLMResponse with the next scripted
   response (repeat the last one when the list runs out), input_tokens=100, output_tokens=50, model="fake".
   Records every call in self.calls as a dict with system, messages, max_tokens, model.

14. tests/test_skeleton.py with exactly these 6 tests:
   a) config.CHUNK_SIZE == 800, config.EMBEDDING_DIM == 384, config.TOP_K == 5
   b) with EDUMIND_MODEL unset, config.llm_model() == "claude-sonnet-5-5";
      with EDUMIND_MODEL="claude-opus-5-5", it returns "claude-opus-5-5"
   c) EduMindError("hello", "test") prints "[EduMind ERROR] test: hello" (use capsys) and keeps user_message
   d) NoTextError is a subclass of EduMindError
   e) FakeLLM(["one", "two"]) returns "one", then "two", then "two", and records 3 calls
   f) the tmp_data fixture creates uploads and indexes folders inside the temporary path

Finally run: python -m pytest -v
Show me the full output. All 6 tests must pass. Do not change the expected values above.
```

**Check it yourself**
- The test output ends with `6 passed`.
- `git status` does **not** list `.env` or `data/`.

**Git**
```
git add .
git commit -m "T-02: Project skeleton, settings, errors, shared types"
git push origin dev
```
(Laith only: setup commits go straight to `dev`.)

**What you built:** The empty structure of EduMind: one settings file every part reads from, one error system that prints `[EduMind ERROR]` lines, and shared data types so all three tracks speak the same language. Because everything follows it, separate parts written by different people fit together.

---

### T-03 · Generate the test PDFs

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| 0 · Setup | Beginner | T-02 | `tests/fixtures/make_fixtures.py`, the 4 PDFs it creates, `tests/test_fixtures.py` | FR-13, FR-17 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-03: create the test PDFs every other task uses.

Create tests/fixtures/make_fixtures.py. When run with "python tests/fixtures/make_fixtures.py"
it (re)creates these 4 files in tests/fixtures/ using PyMuPDF (fitz), A4 pages, font size 12,
heading on the first line and the sentence on the next line:

1) sample.pdf, 12 pages, exactly this text:
 p1: "Introduction to Databases" / "EduMind test document. Course: Database Systems 101."
 p2: "Chapter 1: Data and Databases" / "A database is an organized collection of data stored electronically."
 p3: "Chapter 1 (continued)" / "A DBMS (Database Management System) is software that creates and manages databases."
 p4: "Chapter 2: The Relational Model" / "In the relational model, data is organized into tables made of rows and columns."
 p5: "Chapter 2 (continued)" / "A primary key uniquely identifies each row in a table."
 p6: "Chapter 2 (continued)" / "A foreign key links a row in one table to a row in another table."
 p7: "Chapter 3: SQL" / "The SELECT statement is used to read data from a table."
 p8: "Chapter 3 (continued)" / "INSERT adds new rows, UPDATE changes existing rows, and DELETE removes rows."
 p9: "Chapter 4: Normalization" / "Normalization is the process of reducing data redundancy."
 p10: "Chapter 4 (continued)" / "First normal form (1NF) requires that every column holds a single, atomic value."
 p11: "Chapter 5: Transactions" / "ACID stands for Atomicity, Consistency, Isolation and Durability."
 p12: "Summary" / "Databases store data, SQL reads and changes it, and normalization keeps it clean."

2) second.pdf, 3 pages:
 p1: "Introduction to Networks" / "EduMind test document. Course: Computer Networks 101."
 p2: "IP Addresses" / "An IP address identifies a device on a network."
 p3: "TCP" / "TCP provides reliable, ordered delivery of data between applications."

3) scanned.pdf: 1 page that contains only a drawn image (for example a grey rectangle inserted as
   an image) and NO text at all, so text extraction returns nothing.

4) not_a_pdf.pdf: a plain text file containing "This is not a PDF." saved with a .pdf name.

Make sure each sentence fits on its page without wrapping in the middle of a word.

Then create tests/test_fixtures.py with exactly these 5 tests:
 a) all 4 files exist
 b) sample.pdf has 12 pages, and page 5 text contains "A primary key uniquely identifies each row in a table."
 c) second.pdf has 3 pages, and page 3 text contains "TCP provides reliable, ordered delivery"
 d) scanned.pdf has 1 page and its extracted text is empty after strip()
 e) opening not_a_pdf.pdf with fitz raises an exception

If the script fails while writing a file, it must print "[EduMind ERROR] make_fixtures: <what failed>"
using log_error from edumind/errors.py.

Finally run:
 python tests/fixtures/make_fixtures.py
 python -m pytest tests/test_fixtures.py -v
Show me the full output. All 5 tests must pass. Do not change the expected text above.
```

**Check it yourself**
- Open `tests/fixtures/sample.pdf`: 12 pages, and page 5 says "A primary key uniquely identifies each row in a table."
- Open `scanned.pdf`: a grey shape, and you can't select any text.

**Git**
```
git add tests/fixtures tests/test_fixtures.py
git commit -m "T-03: Generate the test PDFs"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** Four small PDFs whose content we know exactly, so every test can check precise results such as "the answer must cite page 5." This stops the AI from writing tests that pass no matter what.

---

### T-04 · Set up your laptop and make your first Pull Request

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| 0 · Setup | Beginner (every member) | T-02 | `team/YOURNAME.md` | — |

**Steps**

1. **Install** Python 3.11 (python.org; on Windows tick **"Add python.exe to PATH"**), Git (git-scm.com, default options), and your AI tool (Antigravity or another).
2. **Tell Git who you are** (once per laptop):
   ```
   git config --global user.name "Your Full Name"
   git config --global user.email "the-email-on-your-github-account"
   ```
3. **Accept the GitHub invitation** from Laith (check your email).
4. **Download the project and switch to your branch:**
   ```
   git clone https://github.com/LAITH-USERNAME/edumind-ai.git
   cd edumind-ai
   git checkout YOUR-BRANCH
   git pull origin dev
   ```
   The first time, a browser window asks you to log in to GitHub. Allow it.
5. **Create the virtual environment** (a private Python just for this project):
   - Windows: `py -3.11 -m venv .venv` then `.venv\Scripts\activate`
     (PowerShell: `.venv\Scripts\Activate.ps1`; if it's blocked, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.)
   - macOS: `python3.11 -m venv .venv` then `source .venv/bin/activate`
   - You should now see `(.venv)` at the start of the terminal line. **Activate it every time you open a new terminal.**
6. **Install the libraries:** `pip install -r requirements.txt` (several minutes, because it also downloads PyTorch for the embedding model).
7. **Add your API key:** copy `.env.example` to `.env` (Windows: `copy .env.example .env`, macOS: `cp .env.example .env`), open `.env`, and paste the key Laith sent you **privately**. Never share it or commit it.
8. **Run the tests:** `python -m pytest -v` should end with `passed` and no `failed`.
9. **Make your first Pull Request.** Open the project in your AI tool and paste:

```text
Read AGENTS.md first. This is task T-04. Create the file team/YOURNAME.md (replace YOURNAME with my
first name in lowercase). Content: a heading with my full name, the line "Branch: YOUR-BRANCH",
and three bullet points: "Studying: [fill in]", "AI tool I use: [fill in]",
"One thing I want to learn in this project: [fill in]".
Do not create or change any other file. Then run "git status" and show me the output.
```

Fill in the three bullets yourself, then:

**Git**
```
git add team/YOURNAME.md
git commit -m "T-04: Add YOURNAME to the team folder"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev` (section 2, step 10).

**Check it yourself**
- Your Pull Request shows **1 file changed**: `team/YOURNAME.md`.
- After Laith merges it, `git pull origin dev` brings his merge back to your branch.

**What you built:** A working development setup on your laptop and your first full GitHub cycle: branch → commit → push → Pull Request → review → merge. Every later task repeats this cycle.

---

### Phase 1 · Foundations (Weeks 1–2)

---

### T-05 · Database connection and tables

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| B · Data | Medium | T-02 | `edumind/db/connection.py`, `edumind/db/schema.sql`, `tests/test_db_schema.py` | FR-08, FR-34, NFR-07 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-05: the SQLite database connection and all tables.

1) Create edumind/db/schema.sql using CREATE TABLE IF NOT EXISTS for these 8 tables.
   Every id is INTEGER PRIMARY KEY AUTOINCREMENT. Every created_at/updated_at is TEXT (UTC ISO time).
   Every foreign key uses ON DELETE CASCADE.
 - users(id, first_name TEXT NOT NULL, email TEXT NOT NULL UNIQUE COLLATE NOCASE,
   password_hash TEXT NOT NULL, created_at)
 - notebooks(id, user_id -> users, name TEXT NOT NULL, created_at, updated_at)
 - sources(id, notebook_id -> notebooks, user_id -> users, file_name TEXT NOT NULL,
   stored_path TEXT NOT NULL, page_count INTEGER DEFAULT 0,
   status TEXT NOT NULL CHECK(status IN ('processing','ready','failed','no_text')),
   error_message TEXT, created_at)
 - chunks(id, source_id -> sources, notebook_id -> notebooks, page_number INTEGER NOT NULL,
   chunk_index INTEGER NOT NULL, text TEXT NOT NULL)
 - messages(id, notebook_id -> notebooks, user_id -> users,
   role TEXT NOT NULL CHECK(role IN ('user','assistant')), content TEXT NOT NULL,
   citations_json TEXT, created_at)
 - summaries(id, notebook_id -> notebooks, user_id -> users,
   scope TEXT NOT NULL CHECK(scope IN ('source','notebook')), source_ids_json TEXT,
   length TEXT NOT NULL CHECK(length IN ('short','detailed')), content TEXT NOT NULL,
   citations_json TEXT, created_at)
 - quizzes(id, notebook_id -> notebooks, user_id -> users, title TEXT NOT NULL,
   questions_json TEXT NOT NULL, created_at)
 - quiz_attempts(id, quiz_id -> quizzes, user_id -> users, answers_json TEXT NOT NULL,
   score INTEGER NOT NULL, total INTEGER NOT NULL, created_at)
 Add indexes on notebooks(user_id), sources(notebook_id), chunks(source_id), chunks(notebook_id),
 messages(notebook_id).

2) Create edumind/db/connection.py:
 - get_connection() -> sqlite3.Connection: opens config.db_path() (create the parent folder if
   needed), sets row_factory = sqlite3.Row, runs PRAGMA foreign_keys = ON.
 - init_db() -> None: runs schema.sql. Safe to call many times.
 - utc_now() -> str: current UTC time in ISO format.
 - If the database can't be opened, raise EduMindError(
   "Could not open the database. Check that the data folder can be written to.", "db").

3) Create tests/test_db_schema.py (use the tmp_data fixture) with exactly these 5 tests:
 a) after init_db(), these tables exist and no others (ignore sqlite_sequence): users, notebooks,
    sources, chunks, messages, summaries, quizzes, quiz_attempts
 b) calling init_db() twice raises no error
 c) PRAGMA foreign_keys returns 1 on a new connection
 d) deleting a user also deletes that user's notebooks (insert rows with plain SQL)
 e) inserting "A@x.com" and then "a@x.com" into users raises sqlite3.IntegrityError

Finally run: python -m pytest tests/test_db_schema.py -v
Show me the full output. All 5 tests must pass. Do not change the expected values above.
Only create the 3 files listed.
```

**Check it yourself**
- The output ends with `5 passed`.
- Your real `data/` folder was **not** created by the tests (they use a temporary folder).

**Git**
```
git add edumind/db/connection.py edumind/db/schema.sql tests/test_db_schema.py
git commit -m "T-05: Database connection and tables"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The database that stores everything: students, notebooks, files, text chunks, chats, summaries, and quizzes. "Cascade" means deleting a notebook automatically deletes everything inside it, so no orphaned data is left behind.

---

### T-06 · Password hashing

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| B · Accounts | Beginner | T-02 | `edumind/auth/passwords.py`, `tests/test_passwords.py` | NFR-05 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-06: safe password storage with bcrypt.

Create edumind/auth/passwords.py with:
 - hash_password(password: str) -> str: returns a bcrypt hash as a normal string.
 - verify_password(password: str, password_hash: str) -> bool: True only if the password matches.
   If password_hash is not a valid bcrypt hash, do not crash: call
   log_error("passwords", "Stored password hash is invalid.") and return False.

Create tests/test_passwords.py with exactly these 5 tests:
 a) hash_password("secret123") is not "secret123" and starts with "$2"
 b) verify_password("secret123", that hash) is True
 c) verify_password("wrong-pass", that hash) is False
 d) hashing "secret123" twice gives two different hashes (salting)
 e) verify_password("secret123", "not-a-hash") returns False and prints
    "[EduMind ERROR] passwords: Stored password hash is invalid." (check with capsys)

Finally run: python -m pytest tests/test_passwords.py -v
Show me the full output. All 5 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- The output ends with `5 passed`.

**Git**
```
git add edumind/auth/passwords.py tests/test_passwords.py
git commit -m "T-06: Password hashing"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** Passwords are never stored as typed. bcrypt turns them into a one-way scrambled "hash" with a random salt, so even someone who reads the database can't see anyone's password.

---

### T-07 · User functions

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| B · Accounts | Beginner | T-05 | `edumind/db/users.py`, `tests/test_users.py` | FR-01, FR-02 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-07: database functions for users.

Create edumind/db/users.py using get_connection() and utc_now() from edumind/db/connection.py:
 - create_user(first_name: str, email: str, password_hash: str) -> int: inserts and returns the new id.
   Trim first_name. Trim and lowercase email.
   If the email already exists, raise EduMindError("An account with this email already exists.", "users").
 - get_user_by_email(email: str) -> dict | None: trims and lowercases before searching.
   Returns keys: id, first_name, email, password_hash, created_at.
 - get_user_by_id(user_id: int) -> dict | None: returns id, first_name, email, created_at
   (no password_hash).

Create tests/test_users.py (call init_db() first, use the tmp_data fixture) with exactly these 5 tests:
 a) create_user("Sara", "sara@example.com", "hash") returns an int id
 b) get_user_by_email("  Sara@Example.COM ") finds that user
 c) get_user_by_id(id) has no "password_hash" key
 d) creating "SARA@example.com" again raises EduMindError with the exact message above
 e) get_user_by_email("nobody@example.com") returns None

Finally run: python -m pytest tests/test_users.py -v
Show me the full output. All 5 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- The output ends with `5 passed`, and you can see `[EduMind ERROR] users: An account with this email already exists.` in the output of test d (run with `-s` to see prints).

**Git**
```
git add edumind/db/users.py tests/test_users.py
git commit -m "T-07: User functions"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The functions that save and find student accounts. Emails are cleaned (trimmed, lowercased), so "Sara@Example.com" and "sara@example.com" count as the same account.

---

### T-08 · Sign-up and login rules

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| B · Accounts | Medium | T-06, T-07 | `edumind/auth/service.py`, `tests/test_auth_service.py` | FR-01 – FR-05 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-08: the rules for signing up and logging in.

Create edumind/auth/service.py using edumind/db/users.py and edumind/auth/passwords.py:
 - sign_up(first_name: str, email: str, password: str) -> dict
   Checks, in this order, raising EduMindError(message, "auth") with these exact messages:
   1. first name blank after trim -> "Please enter your first name."
   2. first name longer than config.FIRST_NAME_MAX -> "First name must be 50 characters or fewer."
   3. email not like name@domain.tld (no spaces) -> "Please enter a valid email address."
   4. password shorter than config.PASSWORD_MIN_LENGTH -> "Password must be at least 8 characters."
   Then hashes the password, calls create_user (which raises the duplicate-email error),
   and returns {"id", "first_name", "email"}.
 - log_in(email: str, password: str) -> dict
   - email or password empty -> "Please enter your email and password."
   - unknown email OR wrong password -> "Email or password is incorrect." (same message for both,
     so nobody can learn which emails are registered)
   - success returns {"id", "first_name", "email"}

Create tests/test_auth_service.py (init_db() first, tmp_data fixture) with exactly these 9 tests:
 a) sign_up("Sara", "  Sara@Example.com ", "password123") returns first_name "Sara",
    email "sara@example.com", an int id, and no password_hash key
 b) blank first name -> exact message 1
 c) email "sara.example.com" -> exact message 3
 d) password "abc123" -> exact message 4
 e) signing up the same email twice -> "An account with this email already exists."
 f) log_in("SARA@example.com", "password123") succeeds after (a)
 g) wrong password -> "Email or password is incorrect."
 h) unknown email -> "Email or password is incorrect."
 i) empty password -> "Please enter your email and password."

Finally run: python -m pytest tests/test_auth_service.py -v
Show me the full output. All 9 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- The output ends with `9 passed`.

**Git**
```
git add edumind/auth/service.py tests/test_auth_service.py
git commit -m "T-08: Sign-up and login rules"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The account rules: what counts as a valid sign-up and when a login succeeds. A failed login gives the same message whether the email or the password was wrong, which is a standard security practice.

---

### T-09 · Read text from a PDF, page by page

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Beginner | T-03 | `edumind/rag/pdf_reader.py`, `tests/test_pdf_reader.py` | FR-13, FR-14, FR-17 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-09: extract text from a PDF, page by page.

Create edumind/rag/pdf_reader.py with:
 extract_pages(file_path: str | Path) -> list[PageText]   (PageText is in edumind/models.py)
 Steps, raising EduMindError(message, "pdf_reader") with these exact messages:
 1. file does not exist -> "File not found: <file name>"
 2. size above config.MAX_FILE_MB -> "This file is larger than <MAX_FILE_MB> MB. Please upload a smaller PDF."
 3. PyMuPDF can't open it -> "This file isn't a valid PDF."
 4. it needs a password -> "This PDF is password-protected. Please remove the password and upload it again."
 5. more than config.MAX_PAGES pages -> "This PDF has more than <MAX_PAGES> pages. Please split it into smaller files."
 Then read every page with page.get_text("text"). Clean it: strip each line, drop empty lines,
 join lines with "\n", and replace runs of spaces with one space. Keep empty pages as PageText
 with text "" so page numbers stay correct. page_number starts at 1.
 6. if all pages together have fewer than 20 non-space characters, raise NoTextError(
    "No readable text found. This looks like a scanned PDF, which isn't supported yet.", "pdf_reader")
 Always close the document (use "with").

Add a block at the bottom so this works:
 python -m edumind.rag.pdf_reader tests/fixtures/sample.pdf
 It prints "12 pages" and the first 80 characters of every page with its page number.

Create tests/test_pdf_reader.py (use the fixtures_dir fixture) with exactly these 7 tests:
 a) sample.pdf gives 12 PageText items with page numbers 1 to 12
 b) item 5 (page_number 5) contains "A primary key uniquely identifies each row in a table."
 c) second.pdf gives 3 pages and page 3 contains "TCP provides reliable"
 d) scanned.pdf raises NoTextError with the exact message from step 6
 e) not_a_pdf.pdf raises EduMindError "This file isn't a valid PDF."
 f) a missing file raises EduMindError whose message starts with "File not found"
 g) with config.MAX_FILE_MB monkeypatched to 0.0001, sample.pdf raises EduMindError whose message
    contains "is larger than"

Finally run: python -m pytest tests/test_pdf_reader.py -v
Show me the full output. All 7 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- `python -m edumind.rag.pdf_reader tests/fixtures/sample.pdf` prints `12 pages`, and page 5 shows the primary key sentence.
- `python -m edumind.rag.pdf_reader tests/fixtures/scanned.pdf` prints a line starting with `[EduMind ERROR] pdf_reader: No readable text found`.

**Git**
```
git add edumind/rag/pdf_reader.py tests/test_pdf_reader.py
git commit -m "T-09: Read text from a PDF page by page"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** Step one of the AI pipeline: it opens a PDF and pulls out the text of every page while remembering the page number, which later makes page citations possible. It also rejects bad files with clear messages instead of crashing.

---

### T-10 · Split pages into chunks

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Beginner | T-09 | `edumind/rag/chunker.py`, `tests/test_chunker.py` | FR-14, FR-15 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-10: split page text into small passages ("chunks").

Create edumind/rag/chunker.py with:
 chunk_pages(pages: list[PageText], source_id: int, chunk_size: int | None = None,
             overlap: int | None = None) -> list[Chunk]
 Rules:
 - None means use config.CHUNK_SIZE / config.CHUNK_OVERLAP.
 - If overlap >= chunk_size raise EduMindError("Chunk overlap must be smaller than chunk size.", "chunker").
 - A chunk never crosses pages. Every chunk keeps its page_number.
 - Skip pages whose text is empty.
 - A page whose text is at most chunk_size characters becomes exactly one chunk (the whole text).
 - A longer page is split into pieces of at most chunk_size characters. Cut at the last sentence end
   (". ", "? ", "! " or a newline) before the limit; if there is none, cut at the last space.
   Never cut inside a word unless one word is longer than chunk_size.
 - The next piece starts about `overlap` characters before the previous cut, moved forward to the
   start of a word.
 - chunk_index counts 0, 1, 2… across the whole source in reading order.

Add a block so this works:
 python -m edumind.rag.chunker tests/fixtures/sample.pdf
 It uses extract_pages, prints "12 chunks", then the first 3 chunks with page number and index.

Create tests/test_chunker.py with exactly these 6 tests:
 a) sample.pdf (via extract_pages) gives 12 chunks, page numbers 1..12, chunk_index 0..11
 b) the chunk with chunk_index 4 has page_number 5 and contains "primary key"
 c) a single page of 2,000 characters (repeat "Sentence number N is here. " with N counting up),
    chunk_size 800, overlap 150 -> at least 3 chunks, every chunk at most 800 characters, all with
    the same page_number, and each chunk after the first starts with text that also appears at the
    end of the chunk before it
 d) every chunk's text is found inside its page text, and starts at the beginning of the page or
    right after a space or newline
 e) pages [ (1, "Hello world."), (2, ""), (3, "Bye.") ] give 2 chunks with page numbers [1, 3]
 f) overlap 800 with chunk_size 800 raises EduMindError with the exact message above

Finally run: python -m pytest tests/test_chunker.py -v
Show me the full output. All 6 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- `python -m edumind.rag.chunker tests/fixtures/sample.pdf` prints `12 chunks`.

**Git**
```
git add edumind/rag/chunker.py tests/test_chunker.py
git commit -m "T-10: Split pages into chunks"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The chunker cuts each page into short passages, like index cards. Small passages make search precise, and the overlap means an idea that sits on the cut line still appears whole in at least one card.

---

### T-11 · Turn text into embeddings

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Medium | T-02 | `edumind/rag/embedder.py`, `tests/test_embedder.py` | FR-15, FR-27 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-11: turn text into embeddings (meaning vectors).

Create edumind/rag/embedder.py with sentence-transformers:
 - get_model(): loads SentenceTransformer(config.EMBEDDING_MODEL) once and reuses it
   (use functools.lru_cache). If loading fails, raise EduMindError(
   "Could not load the embedding model. The first run needs internet to download it (about 500 MB).",
   "embedder").
 - embed_texts(texts: list[str]) -> numpy.ndarray of shape (len(texts), config.EMBEDDING_DIM),
   dtype float32, each row normalized to length 1 (normalize_embeddings=True), batch_size 32,
   no progress bar. An empty list returns an empty array of shape (0, config.EMBEDDING_DIM).
 - embed_query(text: str) -> numpy.ndarray of shape (config.EMBEDDING_DIM,).
   Blank text raises EduMindError("Text to embed is empty.", "embedder").

Add a block so this works: python -m edumind.rag.embedder
 It embeds the question "What uniquely identifies each row in a table?" and these 2 sentences:
 "A primary key uniquely identifies each row in a table."
 "TCP provides reliable, ordered delivery of data between applications."
 and prints the similarity score (dot product) of the question with each sentence.

Create tests/test_embedder.py with exactly these 6 tests:
 a) embed_texts of 3 sentences has shape (3, 384) and dtype float32
 b) every row has length 1 (within 0.001)
 c) the question above is more similar to the primary key sentence than to the TCP sentence
 d) the Turkish question "Birincil anahtar nedir?" is more similar to the primary key sentence
    than to the TCP sentence
 e) embed_texts([]) has shape (0, 384)
 f) get_model() returns the same object when called twice

Finally run: python -m pytest tests/test_embedder.py -v
The first run downloads the model and can take a few minutes. Show me the full output.
All 6 tests must pass. Do not change the expected values above. Only create the 2 files listed.
```

**Check it yourself**
- `python -m edumind.rag.embedder` prints two scores, and the primary key score is clearly higher.

**Git**
```
git add edumind/rag/embedder.py tests/test_embedder.py
git commit -m "T-11: Turn text into embeddings"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The embedder gives every passage "coordinates on a map of meaning," a list of 384 numbers. Passages that mean similar things land close together even when the words differ, and the model also handles Turkish.

---

### T-12 · Connect to Claude

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Lead | T-02 | `edumind/rag/llm.py`, `tests/test_llm.py` | NFR-06, NFR-08, NFR-12 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-12: one function that talks to Claude.

Create edumind/rag/llm.py using the official anthropic Python SDK:
 - _get_client(): creates the Anthropic client once (lru_cache) with config.get_api_key().
   Do not read the key at import time.
 - ask_llm(system: str, messages: list[dict], max_tokens: int | None = None,
           model: str | None = None) -> LLMResponse
   model defaults to config.llm_model(); max_tokens defaults to config.LLM_MAX_TOKENS.
   Join all text blocks of the reply into one string. Fill input_tokens and output_tokens from usage.
   Call log_info("llm", "model=<model> in=<input tokens> out=<output tokens>").
 - Error mapping. Catch the SDK's own exception classes and raise EduMindError(message, "llm"):
   authentication or permission error -> "The Claude API key is missing or invalid. Check your .env file."
   rate limit -> "Claude is busy right now (rate limit). Wait a minute and try again."
   connection error or timeout -> "Can't reach Claude. Check your internet connection."
   any other API status error -> "Claude returned an error (status <code>). Try again."
   reply with no text -> "Claude returned an empty answer. Try again."
 - A block so this works: python -m edumind.rag.llm "Reply with exactly the word OK."
   It prints the reply, the model, and the token counts.

Create tests/test_llm.py. Tests replace _get_client with a small fake client (monkeypatch);
they must NOT call the real API, except the one marked live. Exactly these tests:
 a) success: fake reply text "Hello" with usage 10/5 -> LLMResponse("Hello", 10, 5, model)
 b) system and messages reach the client unchanged; model defaults to config.llm_model(), and
    model="claude-opus-5-5" overrides it
 c) authentication error -> exact message above
 d) rate limit error -> exact message above
 e) connection error -> exact message above
 f) with ANTHROPIC_API_KEY removed from the environment and the client cache cleared, calling
    ask_llm raises "The Claude API key is missing. Add ANTHROPIC_API_KEY to your .env file."
 g) @pytest.mark.live: real call with "Reply with exactly the word OK." -> "OK" is in the text

Finally run: python -m pytest tests/test_llm.py -v -m "not live"
Show me the full output: 6 passed, 1 deselected. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself** (costs less than a cent)
- `python -m edumind.rag.llm "Reply with exactly the word OK."` prints `OK` and token counts.
- `python -m pytest tests/test_llm.py -m live -v` shows `1 passed`.
- Temporarily put a wrong key in `.env` and run the first command again: you must see `[EduMind ERROR] llm: The Claude API key is missing or invalid…`. Then put the right key back.

**Git**
```
git add edumind/rag/llm.py tests/test_llm.py
git commit -m "T-12: Connect to Claude"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The single "plug" between EduMind and Claude. Everything that needs AI goes through `ask_llm()`, so switching from Sonnet to Opus is one line in `.env`, and API problems become friendly messages instead of crashes.

---

### T-13 · App shell, session and safe sections

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Medium | T-05 | `app.py`, `edumind/ui/session.py`, `edumind/ui/safe.py`, `edumind/ui/auth_page.py`, `edumind/ui/notebooks_page.py`, `edumind/ui/notebook_view.py`, `tests/test_app_shell.py` | FR-06, FR-07, NFR-08 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-13: the app's frame, login state, and error safety.

1) edumind/ui/session.py: helpers over st.session_state (all keys start with "edumind_"):
 login_user(user: dict), logout() (removes every "edumind_" key), is_logged_in() -> bool,
 current_user() -> dict | None, open_notebook(notebook_id: int), close_notebook(),
 get_open_notebook() -> int | None, get_selected_source_ids(notebook_id: int) -> list[int] | None
 (None means "all sources"), set_selected_source_ids(notebook_id: int, ids: list[int] | None),
 and small UI-state helpers for things like "confirm delete" boxes:
 get_ui_value(key: str, default=None), set_ui_value(key: str, value), clear_ui_value(key: str).

2) edumind/ui/safe.py: safe_render(section_name: str, fn, *args, **kwargs) -> None.
 Calls fn. On EduMindError show st.error(error.user_message). On any other exception call
 log_error(section_name, "Unexpected error", exc) and show
 st.error(f"Something went wrong in {section_name}. Details were printed in the terminal.").

3) Temporary stubs (later tasks replace them; keep these exact function names):
 - edumind/ui/auth_page.py: render_auth_page(). Shows title "EduMind AI", st.info("Login screen
   coming in T-14."), and a button "Continue as test user (temporary)" that calls
   login_user({"id": 1, "first_name": "Test", "email": "test@example.com"}) then st.rerun().
 - edumind/ui/notebooks_page.py: render_notebooks_page(user: dict). Shows a header
   "Hi <first_name>", st.info("Notebooks screen coming in T-19."), and a button
   "Open demo notebook (temporary)" that calls open_notebook(1) then st.rerun().
 - edumind/ui/notebook_view.py: render_notebook_view(user: dict, notebook_id: int). A button
   "← All notebooks" (close_notebook, rerun), st.info("Notebook screen coming in T-20."), and a
   button "Test error handling (temporary)" that raises EduMindError("This is a test error.", "notebook_view").

4) app.py:
 - st.set_page_config(page_title="EduMind AI", page_icon="📘", layout="wide")
 - config.ensure_dirs() and init_db() once per server (st.cache_resource)
 - logged out: safe_render("Login", render_auth_page)
 - logged in: sidebar shows "EduMind AI", "Logged in as <first_name>", and a "Log out" button
   (logout, rerun). Main area: if a notebook is open, safe_render("Notebook", render_notebook_view,
   user, id), otherwise safe_render("Notebooks", render_notebooks_page, user).

5) tests/test_app_shell.py using streamlit.testing.v1.AppTest (set EDUMIND_DATA_DIR to a temp
 folder with the tmp_data fixture). Exactly these 4 tests:
 a) app.py runs with no exception and shows the "Continue as test user (temporary)" button
 b) clicking it shows "Logged in as Test" in the sidebar
 c) clicking "Log out" returns to the login screen
 d) safe_render with a function that raises EduMindError("Boom message", "t") shows an error
    element containing "Boom message" (use AppTest.from_function)

Finally run: python -m pytest tests/test_app_shell.py -v
Show me the full output. All 4 tests must pass. Do not change the expected values above.
Only create or edit the 7 files listed.
```

**Check it yourself**
- Run `streamlit run app.py`. A browser opens with the login stub.
- Click **Continue as test user** → the sidebar says "Logged in as Test" → **Open demo notebook** → **Test error handling**. You must see a red box "This is a test error." on screen **and** `[EduMind ERROR] notebook_view: This is a test error.` in the terminal. The app must not crash.
- **Log out** returns to the login stub.

**Git**
```
git add app.py edumind/ui tests/test_app_shell.py
git commit -m "T-13: App shell, session and safe sections"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The frame of the website: it knows who is logged in, decides which screen to show, and wraps every section in a safety net. If one part fails, the student sees a short message instead of a crash, and the details go to the terminal.

---

### T-14 · Login and sign-up screen

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Beginner | T-08, T-13 | `edumind/ui/auth_page.py`, `tests/test_app_shell.py`, `tests/test_auth_page.py` | FR-01 – FR-05, NFR-10 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-14: the real login and sign-up screen.

Replace the stub in edumind/ui/auth_page.py. Keep the function name render_auth_page().
 - Center the content (st.columns([1, 2, 1]), use the middle column).
 - Title "EduMind AI", caption "Study from your own course files."
 - st.tabs(["Log in", "Sign up"]).
 - Log in tab: st.form with Email, Password (type="password"), submit button "Log in".
   Calls log_in() from edumind/auth/service.py, then session.login_user(user), then st.rerun().
 - Sign up tab: st.form with First name, Email, Password (type="password", help text
   "At least 8 characters"), submit button "Create account". Calls sign_up(), then logs the user in
   and reruns.
 - Catch EduMindError and show st.error(error.user_message) inside that tab.
 - Remove the temporary "Continue as test user" button.

Update tests/test_app_shell.py: wherever it used the removed test-user button, sign up through the
new form instead (first name "Test", email "test@example.com", password "password123").
Keep its other checks the same.

Create tests/test_auth_page.py with AppTest (tmp_data fixture) and exactly these 4 tests:
 a) signing up "Sara" / "sara@example.com" / "password123" shows "Logged in as Sara" in the sidebar
 b) signing up with password "abc" shows the error "Password must be at least 8 characters."
 c) after (a) and logging out, logging in with a wrong password shows "Email or password is incorrect."
 d) logging in with the right password shows "Logged in as Sara"

Finally run: python -m pytest tests/test_auth_page.py tests/test_app_shell.py -v
Show me the full output. All 8 tests must pass. Do not change the expected values above.
Only edit or create the 3 files listed.
```

**Check it yourself**
- `streamlit run app.py` → **Sign up** with your own name → you land on the notebooks stub, with your name in the sidebar.
- **Log out** → **Log in** with a wrong password → red message "Email or password is incorrect."
- Sign up again with the same email → "An account with this email already exists."

**Git**
```
git add edumind/ui/auth_page.py tests/test_app_shell.py tests/test_auth_page.py
git commit -m "T-14: Login and sign-up screen"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The first screen a student sees. It only handles display. All the actual rules live in the auth service from T-08, which keeps the screen simple and the rules testable.

---

### Phase 2 · Notebooks and sources (Weeks 2–3)

---

### T-15 · Notebook functions

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| B · Data | Beginner | T-05 | `edumind/db/notebooks.py`, `tests/test_notebooks.py` | FR-08 – FR-11 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-15: database functions for notebooks.

Create edumind/db/notebooks.py (use get_connection and utc_now). Every function checks that the
notebook belongs to user_id. Errors use where="notebooks".
 - create_notebook(user_id: int, name: str) -> int. Trim the name. Blank or longer than
   config.NOTEBOOK_NAME_MAX -> EduMindError("Notebook name must be 1 to 60 characters.").
 - list_notebooks(user_id: int) -> list[dict] with id, name, created_at, updated_at, source_count,
   most recently updated first.
 - get_notebook(user_id: int, notebook_id: int) -> dict. Missing or owned by someone else ->
   EduMindError("Notebook not found.").
 - rename_notebook(user_id: int, notebook_id: int, new_name: str) -> None. Same name rules,
   updates updated_at.
 - delete_notebook(user_id: int, notebook_id: int) -> None. Deletes the row (cascade removes the rest).
 - touch_notebook(notebook_id: int) -> None. Sets updated_at to now.

Create tests/test_notebooks.py (init_db, tmp_data, create users with create_user) with exactly these 7 tests:
 a) create_notebook(user, "Databases") then list_notebooks shows it with source_count 0
 b) a blank name raises the exact message above
 c) a 61-character name raises the exact message above
 d) with notebooks A then B, renaming A moves A to the top of the list
 e) get_notebook by a different user raises "Notebook not found."
 f) rename_notebook by a different user raises "Notebook not found."
 g) delete_notebook removes it, and a source row inserted with plain SQL for that notebook is gone too

Finally run: python -m pytest tests/test_notebooks.py -v
Show me the full output. All 7 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- The output ends with `7 passed`.

**Git**
```
git add edumind/db/notebooks.py tests/test_notebooks.py
git commit -m "T-15: Notebook functions"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** Functions to create, list, rename, and delete notebooks, one per course. Every function checks ownership, so a student can never open someone else's notebook even by guessing its number.

---

### T-16 · Source and chunk functions

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| B · Data | Medium | T-15 | `edumind/db/sources.py`, `edumind/db/chunks.py`, `tests/test_sources_chunks.py` | FR-12 – FR-19 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-16: database functions for uploaded files
("sources") and their text passages ("chunks").

Create edumind/db/sources.py (where="sources"):
 - add_source(user_id, notebook_id, file_name: str, stored_path: str) -> int. Checks the notebook
   with get_notebook (raises "Notebook not found."). Status starts as "processing". Calls touch_notebook.
 - list_sources(user_id, notebook_id) -> list[dict]: id, file_name, page_count, status,
   error_message, created_at; oldest first.
 - get_source(user_id, source_id) -> dict with all columns. Missing or someone else's ->
   EduMindError("Source not found.").
 - set_source_ready(source_id, page_count: int) -> None: status "ready", error_message NULL.
 - set_source_status(source_id, status: str, error_message: str) -> None: only "failed" or "no_text",
   otherwise EduMindError("Invalid source status.").
 - delete_source_row(user_id, source_id) -> None (checks ownership).
 - count_ready_sources(user_id, notebook_id) -> int.

Create edumind/db/chunks.py (where="chunks"), using the Chunk dataclass from edumind/models.py:
 - add_chunks(notebook_id, chunks: list[Chunk]) -> list[int]: inserts all in one transaction and
   returns the new ids in the same order.
 - get_chunks_by_ids(ids: list[int]) -> dict[int, dict]: keys id, source_id, file_name (joined from
   sources), page_number, chunk_index, text.
 - get_chunks_for_sources(source_ids: list[int]) -> list[dict] with the same keys, ordered by
   source_id then chunk_index.
 - get_chunk_ids_for_source(source_id) -> list[int].
 - delete_chunks_for_source(source_id) -> int: number deleted.

Create tests/test_sources_chunks.py (init_db, tmp_data) with exactly these 8 tests:
 a) add_source gives status "processing" and appears in list_sources
 b) list_sources for user B on user A's notebook raises "Notebook not found."
 c) get_source by user B raises "Source not found."
 d) set_source_ready(id, 12) gives status "ready", page_count 12, and count_ready_sources == 1
 e) set_source_status(id, "no_text", "msg") stores both; set_source_status(id, "weird", "x") raises
    "Invalid source status."
 f) add_chunks with 3 chunks returns 3 ids in order
 g) get_chunks_by_ids returns file_name and page_number for each id
 h) delete_chunks_for_source returns 3 and get_chunk_ids_for_source then returns []

Finally run: python -m pytest tests/test_sources_chunks.py -v
Show me the full output. All 8 tests must pass. Do not change the expected values above.
Only create the 3 files listed.
```

**Check it yourself**
- The output ends with `8 passed`.

**Git**
```
git add edumind/db/sources.py edumind/db/chunks.py tests/test_sources_chunks.py
git commit -m "T-16: Source and chunk functions"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The records for each uploaded PDF (name, pages, status) and for every passage cut from it. Each passage stores its file and page, which is exactly what a citation needs later.

---

### T-17 · FAISS vector store

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Medium | T-11 | `edumind/rag/vector_store.py`, `tests/test_vector_store.py` | FR-15, FR-19, NFR-04 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-17: store and search meaning vectors with FAISS.

Create edumind/rag/vector_store.py. One FAISS index file per notebook at
config.index_dir()/f"notebook_{notebook_id}.faiss". Use faiss.IndexIDMap2 around
faiss.IndexFlatIP(config.EMBEDDING_DIM) (inner product = cosine similarity, since vectors are
normalized). Load from disk on each call and save after each change. Errors use where="vector_store".
 - add_vectors(notebook_id: int, ids: list[int], vectors: numpy.ndarray) -> None.
   If len(ids) != number of rows, or the vector width != config.EMBEDDING_DIM, raise
   EduMindError("Vector data doesn't match the expected size.").
 - search(notebook_id: int, query_vector: numpy.ndarray, k: int) -> list[tuple[int, float]]:
   (chunk id, score), best first. No index file or empty index -> [].
 - remove_ids(notebook_id: int, ids: list[int]) -> int: number removed.
 - count(notebook_id: int) -> int.
 - delete_index(notebook_id: int) -> None. No error if the file doesn't exist.
 - If an index file can't be read, raise EduMindError(
   "The search index for this notebook is damaged. Please re-upload its sources.").

Create tests/test_vector_store.py (tmp_data; build normalized random vectors with numpy, seed 42)
with exactly these 7 tests:
 a) add 3 vectors with ids [10, 11, 12] -> count == 3
 b) searching with vector 11 returns id 11 first with a score of about 1.0 (within 0.001)
 c) remove_ids([11]) returns 1, count == 2, and 11 is never returned by search
 d) vectors added to notebook 1 are not found when searching notebook 2 (returns [])
 e) results survive a "restart": after adding, search again in a fresh call and still get results
 f) a vector of width 10 raises the exact size message
 g) after delete_index, search returns [] and count returns 0

Finally run: python -m pytest tests/test_vector_store.py -v
Show me the full output. All 7 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- The output ends with `7 passed`.

**Git**
```
git add edumind/rag/vector_store.py tests/test_vector_store.py
git commit -m "T-17: FAISS vector store"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The "library catalogue" of meaning. FAISS stores every passage's vector and, given a question's vector, finds the closest passages in milliseconds. Each notebook has its own index, so courses never mix.

---

### T-18 · Indexer: from upload to searchable

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Lead | T-10, T-16, T-17 | `edumind/rag/indexer.py`, `tests/test_indexer.py` | FR-11 – FR-19 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-18: the indexer that turns an uploaded PDF into
searchable passages. It connects pdf_reader, chunker, embedder, vector_store and the db functions.
Errors use where="indexer".

Create edumind/rag/indexer.py:

1) index_source(user_id: int, notebook_id: int, file_name: str, file_bytes: bytes,
                progress: Callable[[float, str], None] | None = None) -> dict
 Before saving anything:
 - get_notebook(user_id, notebook_id) (raises "Notebook not found.")
 - empty bytes -> raise EduMindError("This file is empty.")
 - bigger than config.MAX_FILE_MB -> raise EduMindError(
   "This file is larger than <MAX_FILE_MB> MB. Please upload a smaller PDF.")
 Then:
 - safe_name = file_name with anything except letters, digits, ".", "-", "_" replaced by "_"
 - path = config.upload_dir()/f"user_{user_id}"/f"notebook_{notebook_id}"/f"{8 random hex chars}_{safe_name}"
 - write the bytes, then add_source(user_id, notebook_id, file_name, str(path))
 - progress(0.1, "Reading PDF…") -> extract_pages
 - progress(0.3, "Splitting into passages…") -> chunk_pages -> add_chunks
 - progress(0.5, "Understanding the text…") -> embed_texts -> add_vectors
 - set_source_ready(source_id, number of pages); progress(1.0, "Ready")
 Failures after the source row exists must NOT raise. Instead:
 - NoTextError -> set_source_status(id, "no_text", its user_message)
 - other EduMindError -> set_source_status(id, "failed", its user_message)
 - any other exception -> log_error("indexer", "Indexing failed", exc) and
   set_source_status(id, "failed", "Something went wrong while processing this file.")
 - in all failure cases remove any chunks and vectors already added for this source
 Always return get_source(user_id, source_id).

2) remove_source(user_id: int, source_id: int) -> None: get_source (ownership), remove its vector
 ids with vector_store.remove_ids, delete_chunks_for_source, delete the stored file if it exists,
 delete_source_row, log_info.

3) delete_notebook_data(user_id: int, notebook_id: int) -> None: get_notebook (ownership),
 vector_store.delete_index, delete the folder upload_dir/user_X/notebook_Y if it exists,
 then notebooks.delete_notebook.

Create tests/test_indexer.py (init_db, tmp_data, a user and a notebook) with exactly these 8 tests:
 a) indexing sample.pdf -> status "ready", page_count 12, 12 chunk ids, vector_store.count == 12,
    and the stored file exists
 b) after (a), embedding "What uniquely identifies each row in a table?" and searching gives a top
    chunk on page 5
 c) scanned.pdf -> status "no_text" and error_message starts with "No readable text found"
 d) not_a_pdf.pdf -> status "failed" and error_message "This file isn't a valid PDF."
 e) the progress callback for sample.pdf receives values that end with 1.0
 f) remove_source after (a) -> 0 chunks, vector count 0, file deleted, get_source raises "Source not found."
 g) user B indexing into user A's notebook raises "Notebook not found."
 h) delete_notebook_data -> get_notebook raises "Notebook not found.", the index file and the upload
    folder are gone

Finally run: python -m pytest tests/test_indexer.py -v -s
Show me the full output. All 8 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- The output ends with `8 passed`.
- In the `-s` output you can see `[EduMind ERROR] pdf_reader: No readable text found…` from test c, and the app kept going.

**Git**
```
git add edumind/rag/indexer.py tests/test_indexer.py
git commit -m "T-18: Indexer from upload to searchable"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The conveyor belt of EduMind: save file → read pages → cut into passages → turn into vectors → store in FAISS → mark Ready. If a file is bad, the source is marked Failed or No text with a clear reason and nothing half-finished is left behind.

---

### T-19 · Notebooks screen

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Beginner | T-14, T-18 | `edumind/ui/notebooks_page.py`, `tests/test_notebooks_page.py` | FR-09 – FR-11 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-19: the notebooks screen.

Replace the stub in edumind/ui/notebooks_page.py. Keep render_notebooks_page(user: dict).
 - Header "Hi <first_name>" and subheader "Your notebooks".
 - st.form "New notebook": text input "Notebook name" (placeholder "e.g. Databases") and a
   "Create" button -> create_notebook -> st.rerun().
 - Show notebooks from list_notebooks in a grid of 3 columns. Each is a st.container(border=True)
   with the name, a caption "<N> sources · updated <YYYY-MM-DD>", and buttons:
   "Open" -> session.open_notebook(id), st.rerun()
   "Rename" -> shows a small form with the current name, "Save" and "Cancel"
   "Delete" -> shows st.warning("Delete '<name>' and all its files, chats, summaries and quizzes?
   This can't be undone.") with "Yes, delete" (calls indexer.delete_notebook_data) and "Cancel".
   Use session.get_ui_value/set_ui_value/clear_ui_value to remember which card is renaming or
   confirming a delete. Give every widget a unique key using the notebook id.
 - No notebooks: st.info('No notebooks yet. Create one for each course, for example "Databases".')
 - Show EduMindError messages with st.error.
 - Remove the temporary "Open demo notebook" button.

Create tests/test_notebooks_page.py with AppTest (tmp_data; sign up first) and exactly these 5 tests:
 a) a new user sees the "No notebooks yet" message
 b) creating "Databases" shows a card "Databases" with "0 sources"
 c) creating a blank name shows "Notebook name must be 1 to 60 characters."
 d) clicking "Open" shows the notebook view (the "← All notebooks" button is visible)
 e) "Delete" then "Yes, delete" removes the card and the "No notebooks yet" message returns

Finally run: python -m pytest tests/test_notebooks_page.py -v
Show me the full output. All 5 tests must pass. Do not change the expected values above.
Only edit or create the 2 files listed.
```

**Check it yourself**
- `streamlit run app.py` → log in → create "Databases" and "Networks" → rename "Networks" to "Computer Networks" → delete it (confirm) → open "Databases".

**Git**
```
git add edumind/ui/notebooks_page.py tests/test_notebooks_page.py
git commit -m "T-19: Notebooks screen"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The home screen after login, listing one notebook per course like NotebookLM. Deleting asks for confirmation first, because it removes the files, chats, summaries, and quizzes inside.

---

### T-20 · Notebook three-panel layout

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Beginner | T-13 | `edumind/ui/notebook_view.py`, `edumind/ui/sources_panel.py`, `edumind/ui/chat_panel.py`, `edumind/ui/tools_panel.py`, `edumind/ui/summary_tool.py`, `edumind/ui/quiz_tool.py`, `tests/test_notebook_view.py` | FR-10, NFR-08 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-20: the notebook screen with three panels,
like Google NotebookLM: sources on the left, chat in the middle, study tools on the right.

1) Replace the stub in edumind/ui/notebook_view.py. Keep render_notebook_view(user, notebook_id).
 - Load the notebook with get_notebook. If it raises EduMindError: session.close_notebook(),
   show st.error(message) and a "Back to notebooks" button, then stop.
 - Top row: a "← All notebooks" button (close_notebook, rerun) and the notebook name as the title.
 - st.columns([1, 2, 1.2], gap="large"). Column subheaders: "Sources", "Chat", "Study tools".
 - Call each panel through its MODULE so tests can replace it, wrapped in safe_render:
   safe_render("Sources", sources_panel.render_sources_panel, user, notebook_id)
   safe_render("Chat", chat_panel.render_chat_panel, user, notebook_id)
   safe_render("Study tools", tools_panel.render_tools_panel, user, notebook_id)
 - Remove the temporary "Test error handling" button.

2) Create stubs (later tasks fill them; keep these exact names and arguments):
 - edumind/ui/sources_panel.py: render_sources_panel(user, notebook_id) -> st.caption("Coming in T-21.")
 - edumind/ui/chat_panel.py: render_chat_panel(user, notebook_id) -> st.caption("Coming in T-25.")
 - edumind/ui/summary_tool.py: render_summary_tool(user, notebook_id) -> st.caption("Coming in T-29.")
 - edumind/ui/quiz_tool.py: render_quiz_tool(user, notebook_id) -> st.caption("Coming in T-30.")

3) Create edumind/ui/tools_panel.py (real, not a stub): render_tools_panel(user, notebook_id) shows
 st.tabs(["Summary", "Quiz"]) and inside them
 safe_render("Summary", summary_tool.render_summary_tool, user, notebook_id) and
 safe_render("Quiz", quiz_tool.render_quiz_tool, user, notebook_id).

4) tests/test_notebook_view.py with AppTest (tmp_data; sign up, create and open "Databases"),
 exactly these 4 tests:
 a) the page shows the title "Databases" and the subheaders "Sources", "Chat", "Study tools"
 b) tabs "Summary" and "Quiz" exist
 c) if chat_panel.render_chat_panel is replaced by a function that raises RuntimeError, the page still
    shows "Sources" and an error containing "Something went wrong in Chat"
 d) "← All notebooks" returns to the notebooks list

Finally run: python -m pytest tests/test_notebook_view.py -v
Show me the full output. All 4 tests must pass. Do not change the expected values above.
Only create or edit the 7 files listed.
```

**Check it yourself**
- `streamlit run app.py` → open a notebook → three columns with "Coming in T-…" captions, and Summary / Quiz tabs on the right.

**Git**
```
git add edumind/ui tests/test_notebook_view.py
git commit -m "T-20: Notebook three-panel layout"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The main study screen's layout, with an empty "slot" for each panel. Each panel lives in its own file, so three people can build three panels at the same time without editing the same file, and a crash in one panel doesn't take down the others.

---

### T-21 · Sources panel: upload, progress, list, delete

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Medium | T-18, T-20 | `edumind/ui/sources_panel.py`, `tests/test_sources_panel.py` | FR-12 – FR-19 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-21: the Sources panel (left column).

Replace the stub in edumind/ui/sources_panel.py. Keep render_sources_panel(user, notebook_id).

1) A helper with no Streamlit inside, so it can be tested directly:
 process_uploads(user_id: int, notebook_id: int, files: list[tuple[str, bytes]],
                 make_progress=None) -> list[dict]
 For each (name, bytes) call indexer.index_source (passing a progress callback from make_progress(name)
 if given). If index_source raises EduMindError, return a dict
 {"file_name": name, "status": "failed", "error_message": user_message, "page_count": 0} for that file.
 Return one result dict per file.

2) The panel:
 - st.file_uploader("Add PDFs", type=["pdf"], accept_multiple_files=True). Its key includes the
   notebook id and a counter stored with session.set_ui_value, so it can be cleared after upload.
 - Button "Add to notebook" (disabled when no files are chosen). For each file show st.progress with
   the message from the callback. Save the results with set_ui_value, bump the counter, st.rerun().
 - After the rerun show the last results: ready -> st.success("<name>: ready (<n> pages)"),
   no_text -> st.warning("<name>: <message>"), failed -> st.error("<name>: <message>").
 - List the sources from list_sources: file name in bold, then a caption "<n> pages · <status label>".
   Labels: ready "Ready", processing "Processing…", no_text "No text (scanned PDF)",
   failed "Failed: <error_message>".
 - Each source has a "Delete" button -> confirm with "Yes, remove" / "Cancel" ->
   indexer.remove_source -> rerun. Unique widget keys using the source id.
 - No sources: st.caption("No sources yet. Upload your course PDFs above.")

Create tests/test_sources_panel.py (tmp_data, init_db, a user and a notebook) with exactly these 4 tests:
 a) process_uploads with sample.pdf and scanned.pdf returns statuses ["ready", "no_text"]
 b) with sample.pdf already indexed, AppTest of the notebook view shows "sample.pdf", "12 pages"
    and "Ready"
 c) AppTest: clicking "Delete" then "Yes, remove" shows "No sources yet. Upload your course PDFs above."
 d) with not_a_pdf.pdf indexed, the list shows "Failed: This file isn't a valid PDF."

Finally run: python -m pytest tests/test_sources_panel.py -v
Show me the full output. All 4 tests must pass. Do not change the expected values above.
Only edit or create the 2 files listed.
```

**Check it yourself**
- `streamlit run app.py` → open a notebook → upload `sample.pdf` and `scanned.pdf` together → progress bars → "sample.pdf: ready (12 pages)" in green and a yellow warning for `scanned.pdf`.
- Delete `scanned.pdf` (confirm). It disappears.

**Git**
```
git add edumind/ui/sources_panel.py tests/test_sources_panel.py
git commit -m "T-21: Sources panel upload progress list delete"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The left panel where students add their course PDFs and watch them get processed. Each file ends up clearly Ready, No text, or Failed with a reason, and can be removed later.

> **Milestone (end of W3):** sign up → create a notebook → upload a PDF → see it Ready.

---

### Phase 3 · Chat with citations (Week 4)

---

### T-22 · Retriever

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Medium | T-18 | `edumind/rag/retriever.py`, `tests/test_retriever.py` | FR-20, FR-22 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-22: find the passages most related to a question.

Create edumind/rag/retriever.py (where="retriever"):
 retrieve(user_id: int, notebook_id: int, question: str, k: int | None = None,
          source_ids: list[int] | None = None) -> list[RetrievedChunk]
 - Blank question -> EduMindError("Please type a question.")
 - get_notebook(user_id, notebook_id) (ownership).
 - If source_ids is given, check each with get_source and that it belongs to this notebook,
   otherwise EduMindError("Source not found.").
 - k defaults to config.TOP_K.
 - embed_query(question) -> vector_store.search(notebook_id, vector, k * 5 if source_ids else k)
 - Load the chunks with get_chunks_by_ids, keep only the chosen sources (if any), build
   RetrievedChunk objects, sort by score (highest first), return the first k.
 - log_info("retriever", "<n> results, top score <score>").
 - A notebook with no vectors returns [].

Create tests/test_retriever.py (tmp_data, init_db; index sample.pdf and second.pdf into the same
notebook with indexer.index_source) with exactly these 7 tests:
 a) "What uniquely identifies each row in a table?" -> first result is sample.pdf page 5
 b) "What does TCP provide?" -> first result is second.pdf page 3
 c) with source_ids=[the sample.pdf id], no result comes from second.pdf and there are at most 5
 d) k=3 returns exactly 3 results with scores in descending order
 e) a blank question raises "Please type a question."
 f) another user raises "Notebook not found."
 g) an empty notebook returns []

Finally run: python -m pytest tests/test_retriever.py -v
Show me the full output. All 7 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- The output ends with `7 passed`.

**Git**
```
git add edumind/rag/retriever.py tests/test_retriever.py
git commit -m "T-22: Retriever"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The "R" in RAG. It turns the question into a vector and pulls the closest passages from the notebook, with file name, page, and a similarity score, optionally only from the sources the student picked.

---

### T-23 · Answers with citations

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Lead | T-12, T-22 | `edumind/rag/answerer.py`, `tests/test_answerer.py` | FR-21 – FR-24, FR-27, NFR-01 – NFR-03 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-23: answer a question from the retrieved passages
with page citations, or honestly say it isn't in the sources. Errors use where="answerer".

Create edumind/rag/answerer.py:
 NOT_FOUND_TEXT = "I couldn't find this in your sources. Try rephrasing, or upload a file that covers it."

 SYSTEM_PROMPT (a constant with a {sources} placeholder):
 "You are EduMind, a study assistant. Answer the student's question using ONLY the numbered sources
 below.
 Rules:
 1. End every sentence that uses a source with its number in square brackets, like [1] or [2][3].
 2. Do not use any outside knowledge.
 3. If the sources do not contain the answer, reply with exactly NOT_FOUND and nothing else.
 4. Be clear and concise. Use short paragraphs or bullet points.
 5. Answer in the same language as the question.

 Sources:
 {sources}"

 answer_question(user_id, notebook_id, question, source_ids=None, history=None,
                 llm=ask_llm, model=None) -> Answer
 1. chunks = retrieve(user_id, notebook_id, question, source_ids=source_ids)
 2. If there are no chunks, or the top score < config.MIN_SCORE: return
    Answer(NOT_FOUND_TEXT, [], False) WITHOUT calling llm.
 3. Build the sources text: for i, chunk starting at 1: "[i] (file_name, p. page_number)\n<text>",
    separated by a blank line.
 4. Call llm(SYSTEM_PROMPT filled in, [{"role": "user", "content": question}], model=model).
    (history is accepted but not used yet; T-31 adds it.)
 5. If the reply text stripped starts with "NOT_FOUND": return Answer(NOT_FOUND_TEXT, [], False, tokens).
 6. Find every [n] in the reply. Keep n between 1 and the number of chunks. Build Citation(n,
    file_name, page_number, chunk text) in order of first appearance, no duplicates. Remove any
    out-of-range [n] from the text.
 7. Return Answer(text, citations, True, input_tokens, output_tokens).

Create tests/test_answerer.py (tmp_data, init_db; index sample.pdf; use FakeLLM from tests/fakes.py)
with exactly these 7 tests:
 a) fake reply "A primary key uniquely identifies each row in a table [1]." for the question
    "What uniquely identifies each row in a table?" -> found True, citations[0].file_name "sample.pdf",
    citations[0].page_number 5
 b) the system prompt the fake received contains "(sample.pdf, p. 5)" and "NOT_FOUND"
 c) fake reply "NOT_FOUND" -> found False, text == NOT_FOUND_TEXT, citations == []
 d) a notebook with no sources -> NOT_FOUND_TEXT and the fake was called 0 times
 e) fake reply "Answer [1] and [9]." -> only citation 1 is kept and "[9]" is removed from the text
 f) model="claude-opus-5-5" reaches the fake's recorded call
 g) @pytest.mark.live: real Claude, same question as (a) -> found True and a citation with page_number 5

Finally run: python -m pytest tests/test_answerer.py -v -m "not live"
Show me the full output: 6 passed, 1 deselected. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself** (costs a cent or two)
- `python -m pytest tests/test_answerer.py -m live -v -s` → `1 passed`, and the printed answer cites `[1]` for page 5.

**Git**
```
git add edumind/rag/answerer.py tests/test_answerer.py
git commit -m "T-23: Answers with citations"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The "G" in RAG. Claude receives only the numbered passages and must cite them like [1], which the code turns into file and page references. If the passages don't contain the answer, or nothing relevant was found, EduMind says so instead of guessing.

---

### T-24 · Chat message functions

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| B · Data | Beginner | T-15 | `edumind/db/chats.py`, `tests/test_chats.py` | FR-34, FR-35 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-24: save and load chat messages.

Create edumind/db/chats.py (where="chats"):
 - add_message(user_id, notebook_id, role: str, content: str,
               citations: list[Citation] | None = None) -> int
   Checks the notebook with get_notebook. role must be "user" or "assistant", otherwise
   EduMindError("Invalid message role."). Store citations as JSON using Citation.to_dict.
   Call touch_notebook.
 - list_messages(user_id, notebook_id, limit: int = 200) -> list[dict], oldest first, with keys
   id, role, content, citations (a list of Citation objects, empty if none), created_at.
 - clear_messages(user_id, notebook_id) -> int: number deleted.

Create tests/test_chats.py (tmp_data, init_db, a user and a notebook) with exactly these 5 tests:
 a) add a user message then an assistant message -> list_messages returns 2, in that order
 b) citations round-trip: the Citation objects read back equal the ones saved
 c) user B calling list_messages on user A's notebook raises "Notebook not found."
 d) role "system" raises "Invalid message role."
 e) clear_messages returns 2 and list_messages then returns []

Finally run: python -m pytest tests/test_chats.py -v
Show me the full output. All 5 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- The output ends with `5 passed`.

**Git**
```
git add edumind/db/chats.py tests/test_chats.py
git commit -m "T-24: Chat message functions"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** Chat history storage. Each answer is saved together with its citations, so when a student comes back tomorrow, the conversation and its page references are still there.

---

### T-25 · Chat panel

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Medium | T-20, T-23, T-24 | `edumind/ui/chat_panel.py`, `edumind/ui/components.py`, `tests/test_chat_panel.py` | FR-21 – FR-25, FR-34, NFR-10 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-25: the Chat panel (middle column).

1) Create edumind/ui/components.py:
 - render_citations(citations: list[Citation]) -> None: a caption
   "Sources: [1] sample.pdf p. 5 · [2] …" and, for each citation,
   st.expander(f"[{n}] {file_name} — page {page_number}") showing the passage text.
 - render_answer(content: str, citations: list[Citation], found: bool = True) -> None:
   found -> st.markdown(content); not found -> st.info(content). Then render_citations if any.

2) Replace the stub in edumind/ui/chat_panel.py. Keep render_chat_panel(user, notebook_id).
 - If count_ready_sources(...) == 0: st.info("Upload a PDF to start asking questions.") and show
   the chat input disabled.
 - Messages in st.container(height=520): for each saved message use st.chat_message(role).
   User -> st.markdown. Assistant -> render_answer(content, citations,
   found=(content != answerer.NOT_FOUND_TEXT)).
 - No messages yet: st.caption("Ask anything about your files. Every answer shows the page it came from.")
 - st.chat_input("Ask a question about your sources", key=f"chat_{notebook_id}").
   On submit: add_message(user) -> with st.spinner("Searching your sources…"):
   answerer.answer_question(user id, notebook_id, question,
   source_ids=session.get_selected_source_ids(notebook_id)) -> add_message(assistant, text, citations)
   -> st.rerun().
 - Call answer_question through the module (answerer.answer_question) so tests can replace it.
 - EduMindError from answering is shown with st.error and the app keeps working.

3) tests/test_chat_panel.py with AppTest (tmp_data; sign up, create and open a notebook, index
 sample.pdf). Replace answerer.answer_question with a fake. Exactly these 5 tests:
 a) a notebook with no ready sources shows "Upload a PDF to start asking questions."
 b) with a fake Answer("A primary key uniquely identifies each row [1].", [Citation(1, "sample.pdf", 5,
    "A primary key…")], True), asking a question shows the question, the answer text, and an expander
    label containing "sample.pdf — page 5"
 c) after (b), a fresh AppTest run (log in again, open the notebook) still shows both messages
 d) a fake not-found Answer shows NOT_FOUND_TEXT in an info box
 e) a fake that raises EduMindError("Can't reach Claude. Check your internet connection.", "llm")
    shows that message as an error, and the app does not crash

Finally run: python -m pytest tests/test_chat_panel.py -v
Show me the full output. All 5 tests must pass. Do not change the expected values above.
Only create or edit the 3 files listed.
```

**Check it yourself** (real Claude, a few cents)
- `streamlit run app.py` → open a notebook with `sample.pdf` → ask "What uniquely identifies each row in a table?" → the answer ends with `[1]`; open the expander: **sample.pdf — page 5**.
- Ask "What is the capital of France?" → a blue box: "I couldn't find this in your sources…"
- Log out and back in: the conversation is still there.

**Git**
```
git add edumind/ui/chat_panel.py edumind/ui/components.py tests/test_chat_panel.py
git commit -m "T-25: Chat panel"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The heart of the demo: a chat where every answer shows numbered citations, and each citation opens the exact passage from the PDF. Questions outside the material get an honest "not found."

> **Milestone (end of W4):** first full demo. Upload a PDF, ask a question, get a cited answer.

---

### Phase 4 · Summaries and quizzes (Week 5)

---

### T-26 · Summary and quiz functions

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| B · Data | Beginner | T-15 | `edumind/db/study.py`, `tests/test_study.py` | FR-28, FR-31, FR-33, FR-34, FR-36 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-26: save and load summaries, quizzes, and quiz scores.

Create edumind/db/study.py. Every function checks ownership. Errors use where="study".
 - save_summary(user_id, notebook_id, scope: str, source_ids: list[int] | None, length: str,
   content: str, citations: list[Citation]) -> int. scope must be "source" or "notebook" and length
   "short" or "detailed", otherwise EduMindError("Invalid summary options."). Store lists as JSON.
 - list_summaries(user_id, notebook_id) -> list[dict], newest first: id, scope, source_ids (list),
   length, content, citations (list of Citation), created_at.
 - save_quiz(user_id, notebook_id, title: str, questions: list[QuizQuestion]) -> int
   (questions stored as JSON using QuizQuestion.to_dict).
 - get_quiz(user_id, quiz_id) -> dict: id, notebook_id, title, questions (list of QuizQuestion),
   created_at. Missing or someone else's -> EduMindError("Quiz not found.").
 - save_attempt(user_id, quiz_id, answers: list[int | None], score: int, total: int) -> int.
 - list_attempts(user_id, notebook_id) -> list[dict], newest first: quiz_title, score, total, created_at.

Create tests/test_study.py (tmp_data, init_db, a user and a notebook) with exactly these 6 tests:
 a) a saved summary is read back with the same content and equal Citation objects
 b) length "medium" raises "Invalid summary options."
 c) a saved quiz with 2 QuizQuestion items is read back equal
 d) get_quiz by another user raises "Quiz not found."
 e) save_attempt(score=7, total=10) then list_attempts shows the quiz title, 7 and 10
 f) list_summaries by another user raises "Notebook not found."

Finally run: python -m pytest tests/test_study.py -v
Show me the full output. All 6 tests must pass. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself**
- The output ends with `6 passed`.

**Git**
```
git add edumind/db/study.py tests/test_study.py
git commit -m "T-26: Summary and quiz functions"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** Storage for the study tools. Summaries, quizzes, and every quiz score are saved per notebook, so a student can reopen old summaries and track their scores over time.

---

### T-27 · Summarizer

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Lead | T-12, T-16 | `edumind/rag/summarizer.py`, `tests/test_summarizer.py` | FR-28 – FR-30 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-27: summaries of one source or the whole notebook,
with page citations. Errors use where="summarizer".

Create edumind/rag/summarizer.py:
 summarize(user_id, notebook_id, source_ids: list[int] | None, length: str,
           llm=ask_llm, model=None) -> Answer
 1. length must be "short" or "detailed", else EduMindError("Choose a short or detailed summary.")
 2. get_notebook (ownership). Use the READY sources from list_sources, limited to source_ids if given
    (each must belong to this notebook, else "Source not found."). None ready ->
    EduMindError("Upload at least one ready source first.")
 3. get_chunks_for_sources -> group by file and page -> one block per page:
    "(file_name, p. N)\n<that page's text>"
 4. SYSTEM prompt (a constant):
    "You are EduMind, a study assistant. Summarize the course material for a student preparing for
    an exam. Use ONLY the material given. Format: Markdown with a short title, then sections with
    ## headings and bullet points of key ideas, definitions and facts. End each bullet with where it
    came from, written exactly like (Lecture3.pdf, p. 12). Length: {length_rule}. Write in the same
    language as the material."
    short -> "about 150 to 250 words"; detailed -> "about 500 to 900 words".
    The material goes in the user message.
 5. If the material is at most config.SUMMARY_DIRECT_LIMIT_CHARS characters: one llm call.
    Otherwise split the page blocks into parts no longer than the limit, summarize each part
    ("This is part i of n."), then make one final call whose user message starts with
    "Combine these partial summaries into one summary. Keep every citation exactly as written."
 6. Find citations with the pattern (<something>.pdf, p. <number>) and build unique Citation objects
    in order of appearance (number = 1, 2, 3…; text = the first chunk text of that page, or "").
 7. Return Answer(text, citations, True, total input tokens, total output tokens).

Create tests/test_summarizer.py (tmp_data, init_db; index sample.pdf and second.pdf; FakeLLM) with
exactly these 7 tests:
 a) short summary of sample.pdf: exactly 1 llm call; the text sent contains "(sample.pdf, p. 5)"
    and "150 to 250 words"
 b) fake output "## Keys\n- A primary key identifies rows (sample.pdf, p. 5)" gives one citation:
    sample.pdf page 5
 c) with SUMMARY_DIRECT_LIMIT_CHARS monkeypatched to 300: more than 2 llm calls, and the last user
    message starts with "Combine"
 d) length "medium" raises "Choose a short or detailed summary."
 e) a notebook with no ready sources raises "Upload at least one ready source first."
 f) source_ids=[second.pdf id]: the text sent contains "second.pdf" and not "sample.pdf"
 g) @pytest.mark.live: real short summary of sample.pdf contains "(sample.pdf, p."

Finally run: python -m pytest tests/test_summarizer.py -v -m "not live"
Show me the full output: 6 passed, 1 deselected. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself** (a few cents)
- `python -m pytest tests/test_summarizer.py -m live -v -s` → `1 passed`; the printed summary has headings, bullets, and `(sample.pdf, p. …)` references.

**Git**
```
git add edumind/rag/summarizer.py tests/test_summarizer.py
git commit -m "T-27: Summarizer"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** One-click revision notes. Short material is summarized in one go. Long material is summarized in parts that are then combined ("map-reduce"), and every bullet keeps its file and page reference.

---

### T-28 · Quiz generator and grading

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Medium | T-12, T-16 | `edumind/rag/quiz_generator.py`, `tests/test_quiz_generator.py` | FR-31 – FR-33 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-28: create multiple-choice quizzes from the
sources, and grade them. Errors use where="quiz".

Create edumind/rag/quiz_generator.py:
 generate_quiz(user_id, notebook_id, num_questions: int, source_ids=None, llm=ask_llm, model=None)
   -> list[QuizQuestion]
 1. num_questions not in config.QUIZ_SIZES -> EduMindError("Choose 5, 10 or 15 questions.")
 2. Ready sources exactly like the summarizer (ownership, source_ids filter). None ->
    EduMindError("Upload at least one ready source first.")
 3. Take the chunks of those sources. If there are more than config.QUIZ_MAX_CHUNKS, pick that many
    spread evenly from start to end. Number them: "[n] (file_name, p. N)\n<text>".
 4. SYSTEM prompt (a constant):
    "Create {num} multiple-choice questions that test understanding of the numbered passages.
    Use ONLY these passages. Each question has exactly 4 different options and exactly one correct
    answer. Mix easy and harder questions and cover different passages. Write in the same language
    as the passages. Reply with JSON only, no other text, in this format:
    {"questions": [{"question": "...", "options": ["...", "...", "...", "..."], "correct_index": 0,
    "explanation": "One sentence on why.", "source": 1}]}"
    The passages go in the user message.
 5. Parse the reply: remove ```json fences if present, json.loads, then check: exactly num questions;
    non-empty question; 4 non-empty, different options; correct_index 0 to 3; non-empty explanation;
    source between 1 and the number of passages.
 6. If invalid: ask once more, adding the bad reply and a user message
    "That reply was not valid: <reason>. Reply again with JSON only, in the exact format."
    Still invalid -> EduMindError("Couldn't create a valid quiz. Please try again.")
 7. Return QuizQuestion objects with citation = Citation(source n, file_name, page_number, text).

 grade_quiz(questions: list[QuizQuestion], answers: list[int | None]) -> tuple[int, int, list[bool]]
 returns (score, total, a list of correct/incorrect per question). None counts as wrong.

Create tests/test_quiz_generator.py (tmp_data, init_db; index sample.pdf; FakeLLM; a helper that
builds valid quiz JSON for N questions) with exactly these 8 tests:
 a) valid JSON for 5 -> 5 QuizQuestion items, each with 4 options and a citation file "sample.pdf"
 b) the same JSON wrapped in ```json fences is still parsed
 c) first reply has a question with 3 options, second reply is valid -> 2 llm calls, 5 questions
 d) two invalid replies -> "Couldn't create a valid quiz. Please try again."
 e) num_questions=7 -> "Choose 5, 10 or 15 questions."
 f) with QUIZ_MAX_CHUNKS monkeypatched to 4: the text sent contains "[4]" and not "[5]"
 g) grade_quiz with correct indexes [0,1,2,3,0] and answers [0,1,0,None,0]
    -> (3, 5, [True, True, False, False, True])
 h) @pytest.mark.live: a real 5-question quiz on sample.pdf passes all the checks in step 5

Finally run: python -m pytest tests/test_quiz_generator.py -v -m "not live"
Show me the full output: 7 passed, 1 deselected. Do not change the expected values above.
Only create the 2 files listed.
```

**Check it yourself** (a few cents)
- `python -m pytest tests/test_quiz_generator.py -m live -v -s` → `1 passed`; read the 5 printed questions and check that the answers are really on the cited pages.

**Git**
```
git add edumind/rag/quiz_generator.py tests/test_quiz_generator.py
git commit -m "T-28: Quiz generator and grading"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** Claude writes quiz questions as structured JSON, which the code checks strictly: 4 options, one correct answer, a valid source. If Claude makes a formatting mistake, EduMind asks once more before giving up politely.

---

### T-29 · Summary screen

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Medium | T-25, T-26, T-27 | `edumind/ui/summary_tool.py`, `tests/test_summary_tool.py` | FR-28 – FR-30, FR-34 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-29: the Summary tab in the Study tools panel.

Replace the stub in edumind/ui/summary_tool.py. Keep render_summary_tool(user, notebook_id).
 - No ready sources: st.info("Upload a PDF to create a summary.")
 - st.selectbox "Summarize": "All selected sources" plus each ready source's file name.
   "All selected sources" uses session.get_selected_source_ids(notebook_id); a file uses [its id].
 - st.radio "Length": "Short" / "Detailed" (horizontal).
 - Button "Generate summary" -> st.spinner("Writing your summary…") ->
   summarizer.summarize(...) (call it through the module) -> study.save_summary(scope "notebook" for
   all, "source" for one file, the source ids, "short"/"detailed", text, citations) -> st.rerun().
 - Show the newest summary with render_answer(content, citations) from edumind/ui/components.py.
 - Under it, "Previous summaries": one st.expander per older summary, labelled
   "<YYYY-MM-DD HH:MM> · <Short/Detailed> · <All sources or file name>".
 - EduMindError is shown with st.error.

Create tests/test_summary_tool.py with AppTest (tmp_data; sign up, create and open a notebook,
index sample.pdf; replace summarizer.summarize with a fake returning
Answer("## Key ideas\n- A primary key identifies rows (sample.pdf, p. 5)",
[Citation(1, "sample.pdf", 5, "A primary key…")], True)). Exactly these 4 tests:
 a) a notebook with no ready sources shows "Upload a PDF to create a summary."
 b) clicking "Generate summary" shows "Key ideas" and an expander label containing "sample.pdf — page 5"
 c) generating twice shows a "Previous summaries" section with 1 expander
 d) a fake that raises EduMindError("Upload at least one ready source first.", "summarizer") shows that error

Finally run: python -m pytest tests/test_summary_tool.py -v
Show me the full output. All 4 tests must pass. Do not change the expected values above.
Only edit or create the 2 files listed.
```

**Check it yourself** (a few cents)
- `streamlit run app.py` → open a notebook with `sample.pdf` → Summary tab → Short → **Generate summary** → headings, bullets, and page references you can expand.

**Git**
```
git add edumind/ui/summary_tool.py tests/test_summary_tool.py
git commit -m "T-29: Summary screen"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The Summary tab. A student picks a file or all sources and a length, and gets structured notes with page references. Older summaries stay available underneath.

---

### T-30 · Quiz screen

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Medium | T-25, T-26, T-28 | `edumind/ui/quiz_tool.py`, `tests/test_quiz_tool.py` | FR-31 – FR-33, FR-36 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-30: the Quiz tab in the Study tools panel.

Replace the stub in edumind/ui/quiz_tool.py. Keep render_quiz_tool(user, notebook_id).
Use session.get_ui_value/set_ui_value with keys that include the notebook id to remember the
active quiz id and the last result.
 - No ready sources: st.info("Upload a PDF to create a quiz.")
 - No active quiz: st.radio "Number of questions" [5, 10, 15] (horizontal) and a button
   "Generate quiz" -> st.spinner("Writing your quiz…") -> quiz_generator.generate_quiz(...,
   source_ids=session.get_selected_source_ids(notebook_id)) (call through the module) ->
   study.save_quiz(title "Quiz · <YYYY-MM-DD HH:MM> · <n> questions") -> remember its id -> st.rerun().
 - Active quiz, not submitted: for each question i, st.radio(f"{i}. {question}", options,
   index=None, key unique per quiz and question). Button "Submit answers" -> grade_quiz ->
   study.save_attempt -> remember the result -> st.rerun().
 - Submitted: st.metric("Score", f"{score}/{total}"). For each question show "Correct" or
   "Wrong — correct answer: <option text>" in words (not color alone), the explanation as a caption,
   and render_citations([citation]). A button "New quiz" clears the active quiz.
 - At the bottom, "Past scores": a small table from list_attempts with Quiz, Score, Date.
 - EduMindError is shown with st.error.

Create tests/test_quiz_tool.py with AppTest (tmp_data; sign up, create and open a notebook, index
sample.pdf; replace quiz_generator.generate_quiz with a fake returning 5 fixed QuizQuestion items
whose correct_index is 0, each with a sample.pdf citation). Exactly these 5 tests:
 a) a notebook with no ready sources shows "Upload a PDF to create a quiz."
 b) "Generate quiz" shows 5 radio groups
 c) choosing option 0 for questions 1–3 and option 1 for questions 4–5, then "Submit answers",
    shows "3/5", the word "Correct", and "Wrong — correct answer:"
 d) after (c), "Past scores" shows a row with score 3 and total 5
 e) "New quiz" brings back the "Generate quiz" button

Finally run: python -m pytest tests/test_quiz_tool.py -v
Show me the full output. All 5 tests must pass. Do not change the expected values above.
Only edit or create the 2 files listed.
```

**Check it yourself** (a few cents)
- `streamlit run app.py` → Quiz tab → 5 questions → answer → **Submit answers** → a score, explanations, and expandable page references → **New quiz**.

**Git**
```
git add edumind/ui/quiz_tool.py tests/test_quiz_tool.py
git commit -m "T-30: Quiz screen"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The Quiz tab. The student answers the questions, gets a score, and sees why each answer is right with a link to the page. Every attempt is saved so progress is visible.

> **Milestone (end of W5):** every "Must" requirement works.

---

### Phase 5 · Should-haves, polish and privacy (Week 6)

---

### T-31 · Follow-up questions and answer language

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| A · AI pipeline | Medium | T-23, T-25 | `edumind/rag/answerer.py`, `edumind/config.py`, `edumind/ui/chat_panel.py`, `tests/test_answerer_followup.py` | FR-26, FR-27 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-31: let students ask follow-up questions
("give me an example") and check that answers follow the question's language.

1) edumind/config.py: add CHAT_HISTORY_MESSAGES = 4 and FOLLOWUP_MAX_WORDS = 8. Change nothing else.

2) edumind/rag/answerer.py, in answer_question:
 - history is a list of {"role": "user" | "assistant", "content": str}, oldest first.
 - Send the last config.CHAT_HISTORY_MESSAGES history messages before the new question in the
   messages list (the new question is always last).
 - Search query: if history has an earlier user message and the new question has fewer than
   config.FOLLOWUP_MAX_WORDS words, search with "<previous user question> <new question>".
   Otherwise search with the new question alone.
 - Keep everything else the same. All tests in tests/test_answerer.py must still pass.

3) edumind/ui/chat_panel.py: before saving the new user message, build history from list_messages
 (role and content only) and pass history=... to answer_question. Change nothing else.

Create tests/test_answerer_followup.py (tmp_data, init_db; index sample.pdf; FakeLLM; replace
retrieve with a wrapper that records the question it receives) with exactly these 5 tests:
 a) history [user "What is a primary key?", assistant "A primary key uniquely identifies each row [1]."]
    and the question "Give an example." -> the fake receives 3 messages, the last one "Give an example."
 b) with 6 history messages only the last 4 are sent (5 messages in total with the question)
 c) the short follow-up "And a foreign key?" is searched together with "What is a primary key?"
 d) a question of 8 or more words is searched on its own
 e) @pytest.mark.live: "Birincil anahtar nedir?" on sample.pdf -> found True and a citation on page 5

Finally run: python -m pytest -v -m "not live"
Show me the full output. Everything must pass. Do not change the expected values above.
Only edit or create the 4 files listed.
```

**Check it yourself** (a few cents)
- In the app: ask "What is a primary key?", then "Give me an example." The answer is still about primary keys.
- Ask "Birincil anahtar nedir?" The answer is in **Turkish** and cites page 5.

**Git**
```
git add edumind/rag/answerer.py edumind/config.py edumind/ui/chat_panel.py tests/test_answerer_followup.py
git commit -m "T-31: Follow-up questions and answer language"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The chat now remembers the last few messages, so "give me an example" makes sense, and short follow-ups are searched together with the previous question. Answers come back in the language the student asked in.

---

### T-32 · Choose which sources to use

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Medium | T-21 | `edumind/ui/sources_panel.py`, `tests/test_source_selection.py` | FR-20 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-32: let the student choose which sources the
chat, summaries and quizzes use.

In edumind/ui/sources_panel.py only:
 - Next to every READY source, add st.checkbox("Use", value=True, key unique per source).
 - After drawing the list, collect the checked ids:
   all checked -> session.set_selected_source_ids(notebook_id, None)   (None = all)
   some checked -> set_selected_source_ids(notebook_id, [those ids])
   none checked -> set_selected_source_ids(notebook_id, None) and show
   st.warning("No sources selected, so all sources will be used.")
 - The chat, summary and quiz screens already read get_selected_source_ids, so don't edit them.

Create tests/test_source_selection.py with AppTest (tmp_data; sign up, create and open a notebook,
index sample.pdf and second.pdf; replace answerer.answer_question with a fake that records source_ids)
with exactly these 3 tests:
 a) unchecking second.pdf then asking a question -> the fake received [the sample.pdf id]
 b) with both checked -> the fake received None
 c) unchecking both -> the warning text appears and the fake received None

Finally run: python -m pytest -v -m "not live"
Show me the full output. Everything must pass. Do not change the expected values above.
Only edit or create the 2 files listed.
```

**Check it yourself**
- Upload `sample.pdf` and `second.pdf`, untick `second.pdf`, ask "What does TCP provide?" → "I couldn't find this in your sources…". Tick it again and ask again → a cited answer from `second.pdf`.

**Git**
```
git add edumind/ui/sources_panel.py tests/test_source_selection.py
git commit -m "T-32: Choose which sources to use"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** Checkboxes that focus EduMind on certain files, for example only this week's lecture. Because the choice is stored in one place, chat, summaries, and quizzes all follow it automatically.

---

### T-33 · Clear chat history

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Beginner | T-31 | `edumind/ui/chat_panel.py`, `tests/test_clear_chat.py` | FR-35 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-33: a "Clear chat" button.

In edumind/ui/chat_panel.py only:
 - When the notebook has messages, show a small "Clear chat" button above the messages.
 - Clicking it shows st.warning("Clear all messages in this notebook? This can't be undone.") with
   "Yes, clear" and "Cancel" (remember the confirm state with session.set_ui_value, key includes the
   notebook id).
 - "Yes, clear" -> chats.clear_messages -> st.rerun(). "Cancel" hides the warning.

Create tests/test_clear_chat.py with AppTest (tmp_data; sign up, create and open a notebook, index
sample.pdf, fake answer_question; ask one question first) with exactly these 2 tests:
 a) "Clear chat" then "Yes, clear" -> the empty-chat caption "Ask anything about your files…" is back
 b) "Clear chat" then "Cancel" -> the messages are still there

Finally run: python -m pytest -v -m "not live"
Show me the full output. Everything must pass. Do not change the expected values above.
Only edit or create the 2 files listed.
```

**Check it yourself**
- In the app: ask something → **Clear chat** → **Yes, clear** → the chat is empty, and stays empty after logging out and back in.

**Git**
```
git add edumind/ui/chat_panel.py tests/test_clear_chat.py
git commit -m "T-33: Clear chat history"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** A way to start a fresh conversation in a notebook, with a confirmation step so nobody deletes their history by accident.

---

### T-34 · Error-proofing pass on every screen

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Medium | T-29 – T-33 | any file in `edumind/ui/`, `tests/test_error_paths.py` | NFR-08, NFR-10 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-34: make sure no screen can crash or confuse a student.

Review every file in edumind/ui/ and fix only what is needed so that:
 1. Every panel and tool is called through safe_render.
 2. Every place that calls edumind/rag or edumind/db shows EduMindError messages with st.error and
    keeps the rest of the screen working.
 3. Every long action (indexing, answering, summarizing, quiz generation) shows a spinner or progress bar.
 4. The chat refuses questions longer than 2,000 characters with
    st.error("Your question is too long. Please keep it under 2,000 characters.") and does not call
    answer_question.
 5. Every empty state has a helpful caption (no blank areas).
Do not change any function names or arguments. Do not edit files outside edumind/ui/ except the test.

Create tests/test_error_paths.py with AppTest (tmp_data; sign up, create and open a notebook, index
sample.pdf) with exactly these 4 tests:
 a) answer_question replaced by a function raising RuntimeError -> an error containing
    "Something went wrong in Chat" appears, and "Sources" and "sample.pdf" are still shown
 b) summarizer.summarize replaced by a function raising RuntimeError -> an error containing
    "Something went wrong in Summary" appears
 c) a 2,001-character question shows the "too long" message and answer_question is not called
 d) on the sign-up form, submitting all fields empty shows "Please enter your first name."

Finally run: python -m pytest -v -m "not live"
Show me the full output. Everything must pass. Do not change the expected values above.
At the end, list every file you changed and one line on why.
```

**Check it yourself.** Try to break the app and fill in this table in the Pull Request description:

| Try this | Expected on screen | Expected in terminal | OK? |
| --- | --- | --- | --- |
| Upload `not_a_pdf.pdf` | "Failed: This file isn't a valid PDF." | `[EduMind ERROR] pdf_reader…` |  |
| Upload a 0-byte file renamed to .pdf | "This file is empty." | `[EduMind ERROR] indexer…` |  |
| Upload a password-protected PDF | "This PDF is password-protected…" | `[EduMind ERROR] pdf_reader…` |  |
| Put a wrong key in `.env`, restart, ask a question | "The Claude API key is missing or invalid…" | `[EduMind ERROR] llm…` |  |
| Turn Wi-Fi off and ask a question | "Can't reach Claude…" | `[EduMind ERROR] llm…` |  |
| Ask, summarize, and quiz with Wi-Fi off | Each shows a message; other panels still work | error lines |  |

**Git**
```
git add edumind/ui tests/test_error_paths.py
git commit -m "T-34: Error-proofing pass on every screen"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** A safety sweep. Whatever goes wrong (bad file, wrong key, no internet), the student gets a clear message, the developer gets a `[EduMind ERROR]` line, and the rest of the app keeps working.

---

### T-35 · Look and feel

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| C · Screens | Beginner | T-13 | `.streamlit/config.toml`, `app.py`, `tests/test_theme.py` | NFR-10 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-35: give EduMind a clean, consistent look
(same colors as our presentation).

1) Create .streamlit/config.toml:
 [theme]
 base = "light"
 primaryColor = "#3A4CC9"
 backgroundColor = "#F7F7F3"
 secondaryBackgroundColor = "#EEF0F8"
 textColor = "#1B1F3B"
 font = "sans serif"
 [client]
 toolbarMode = "minimal"

2) In app.py only: under "EduMind AI" in the sidebar add st.caption("Answers only from your own
 course files."). Change nothing else.

Create tests/test_theme.py with exactly these 2 tests:
 a) .streamlit/config.toml parses with tomllib and primaryColor is "#3A4CC9"
 b) AppTest of app.py runs with no exception

Finally run: python -m pytest -v -m "not live"
Show me the full output. Everything must pass. Do not change the expected values above.
Only create or edit the 3 files listed.
```

**Check it yourself**
- Restart `streamlit run app.py`. Buttons and highlights are now indigo blue, and the background is a soft off-white.

**Git**
```
git add .streamlit/config.toml app.py tests/test_theme.py
git commit -m "T-35: Look and feel"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** One theme file sets EduMind's colors and font everywhere, matching the presentation, so screenshots in the report and the live demo look like one product.

---

### T-36 · Privacy and full-flow test

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| B · Data | Medium | T-23, T-27, T-28 | `tests/test_end_to_end.py` | FR-08, NFR-07, all Must FRs |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-36: one test file that checks the whole flow and
proves students can't see each other's data. Use only functions from edumind/auth, edumind/db and
edumind/rag (no UI). Use FakeLLM for every AI call. Do not change any code outside this test file.

Create tests/test_end_to_end.py (tmp_data, init_db) with exactly these 4 tests:
 a) Full flow for student A: sign_up -> create_notebook -> index_source(sample.pdf) -> answer_question
    (fake reply citing [1]) gives a citation on page 5 -> add_message and list_messages work ->
    summarize (fake) -> save_summary -> generate_quiz (fake valid JSON) -> save_quiz -> grade_quiz ->
    save_attempt -> list_attempts shows the score.
 b) Student B tries to reach A's data. Each of these must raise EduMindError:
    get_notebook, list_sources, retrieve, answer_question, list_messages, list_summaries
    -> "Notebook not found."
    remove_source on A's source -> "Source not found."
    get_quiz on A's quiz -> "Quiz not found."
    delete_notebook_data on A's notebook -> "Notebook not found."
 c) B indexes second.pdf into B's own notebook; retrieving "What uniquely identifies each row in a
    table?" there never returns a sample.pdf chunk.
 d) delete_notebook_data(A) leaves 0 rows for that notebook in chunks, messages, summaries and
    quizzes (count with plain SQL), and its index file is gone.

Finally run: python -m pytest -v -m "not live"
Show me the full output. Everything must pass. Do not change the expected values above.
If a test fails because of a real bug, do NOT fix the code: stop and describe the bug in 3 sentences
so it can be assigned as a separate fix.
```

**Check it yourself**
- Open the app in a normal browser window as student A and in a private/incognito window as student B. B must never see A's notebooks, files, chats, or quizzes.

**Git**
```
git add tests/test_end_to_end.py
git commit -m "T-36: Privacy and full-flow test"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** A safety net for the whole system: one test runs a student's full journey, and another tries every way to peek at someone else's data. If anyone breaks privacy later, this test fails immediately.

> **Milestone (Dec 6): feature freeze.** After this, only bug fixes are merged into `dev`.

---

### Phase 6 · Evaluation (Weeks 4–7)

---

### T-37 · Evaluation question set (no coding)

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| D · Evaluation | Beginner (all members) | — | `eval/questions.json`, `eval/check_questions.py` | NFR-01 – NFR-03 |

**Steps**

1. **Pick 3 real course PDFs** together: text-based (you can select the text), 20–150 pages each, from different courses if possible. Include one Turkish PDF if Q3 is "yes."
2. **Keep them out of GitHub.** Put them in `eval/pdfs/` on your laptop (this folder is ignored by Git) and share them through Google Drive.
3. **Each member takes one PDF** and writes questions in a shared spreadsheet with these columns:
   `id | question | expected_answer | file | pages | type | answerable`
4. **Write about 17 rows per PDF, 50 in total:**

| Type | How many | What it is |
| --- | --- | --- |
| `fact` | 20 | One fact on one page ("What does ACID stand for?") |
| `explain` | 12 | Needs a short explanation from one or two paragraphs |
| `multi` | 8 | The answer needs 2 or more pages |
| `unanswerable` | 10 | On the course topic but **not** in the PDF (check with Ctrl+F) |

5. **Rules:** write `expected_answer` in your own words from the PDF. Use the page number your PDF viewer shows, not the number printed on the slide. **Never ask AI to invent questions or answers**, because then we would be testing AI with AI.
6. **Convert to JSON.** Export the sheet as CSV, then paste this prompt plus the CSV into your AI tool:

```text
Read AGENTS.md first. This is task T-37. Convert my question table (CSV below) into
eval/questions.json. Do NOT invent, change, fix, or add any question or answer. Copy them exactly.
Each item: {"id": "Q01", "question": "...", "expected_answer": "...", "file": "name.pdf",
"pages": [12, 13], "type": "fact" | "explain" | "multi" | "unanswerable", "answerable": true/false}.
For unanswerable items, expected_answer is "" and pages is [].

Then create eval/check_questions.py that checks the file and prints
"[EduMind ERROR] check_questions: <problem>" for each problem found:
 - exactly 50 items with unique ids
 - exactly 40 answerable and 10 unanswerable
 - every answerable item has a file that exists in eval/pdfs/ and pages inside that PDF's page count
If everything is fine it prints "OK: 50 questions".
Run: python eval/check_questions.py and show me the full output.

[paste the CSV here]
```

**Check it yourself**
- `python eval/check_questions.py` prints `OK: 50 questions`.
- Spot-check 5 random answers against the PDF pages yourself.

**Git**
```
git add eval/questions.json eval/check_questions.py
git commit -m "T-37: Evaluation question set"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`. (The PDFs stay on Drive.)

**What you built:** An exam for EduMind with answers we already know, written by people from the real PDFs. It includes questions the PDFs can't answer, to test whether EduMind honestly says "not found."

---

### T-38 · Evaluation runner

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| D · Evaluation | Lead | T-23, T-37 | `eval/__init__.py`, `eval/run_eval.py`, `tests/test_run_eval.py` | NFR-01 – NFR-04, NFR-09 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-38: a script that asks EduMind every evaluation
question and records the results. Errors use where="eval".

Create eval/__init__.py (empty) and eval/run_eval.py:
 - At the very top, before importing anything from edumind, set os.environ["EDUMIND_DATA_DIR"] to
   "eval/.data" so evaluation never touches the real data folder.
 - Command: python -m eval.run_eval --model <model id> --out <csv path> [--limit N]
 - Setup: init_db; log in as "eval@edumind.local" (sign up first with password "evaluation-only"
   if needed); use the notebook "Evaluation" (create it if needed); index every PDF in eval/pdfs/
   unless a READY source with the same file name already exists.
 - score_row(cited: list[tuple[str, int]], expected_file: str, expected_pages: list[int],
             answerable: bool, found: bool) -> dict with:
   citation_ok: for answerable AND found rows, True if any cited (file, page) has the expected file
   and a page in expected_pages, else False; blank otherwise.
   honest: for unanswerable rows, True if found is False, else False; blank otherwise.
 - run_questions(questions, user_id, notebook_id, model, llm=ask_llm) -> list[dict]. For each
   question, time answer_question(..., llm=llm, model=model) and record the columns:
   id, type, answerable, question, expected_answer, expected_file, expected_pages, found, answer,
   cited ("file.pdf p12; file.pdf p13"), citation_ok, honest, latency_s, input_tokens, output_tokens,
   cost_usd, correct
   cost_usd uses config.MODEL_PRICES_PER_MTOK (blank if the prices are None).
   correct is left empty for people to fill in.
   If a question raises EduMindError, record answer "ERROR: <message>" and continue.
 - Write the CSV (UTF-8 with BOM so Excel shows Turkish letters correctly), then print a summary:
   questions run, citation_ok rate, honest rate, average latency, total cost.

Create tests/test_run_eval.py (tmp_data; FakeLLM; use tests/fixtures/sample.pdf as the eval PDF)
with exactly these 5 tests:
 a) score_row([("a.pdf", 12)], "a.pdf", [12, 13], True, True) -> citation_ok True
 b) score_row([("a.pdf", 14)], "a.pdf", [12, 13], True, True) -> citation_ok False
 c) score_row([], "", [], False, False) -> honest True
 d) run_questions with 2 questions and a FakeLLM returns 2 rows that have every column listed above
 e) with prices monkeypatched to input 1.0 and output 2.0 USD per million tokens, 100 input and
    50 output tokens cost 0.0002

Finally run: python -m pytest tests/test_run_eval.py -v
Show me the full output. All 5 tests must pass. Do not change the expected values above.
Only create the 3 files listed.
```

**Check it yourself** (a few cents)
- `python -m eval.run_eval --model deepseek-flash --out eval/results/trial.csv --limit 3` → a CSV with 3 rows. Open it in Excel or Google Sheets. The first run takes a few minutes because it indexes the PDFs.

**Git**
```
git add eval/__init__.py eval/run_eval.py tests/test_run_eval.py
git commit -m "T-38: Evaluation runner"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** An automatic exam proctor. It asks EduMind all 50 questions, checks citations and honesty by itself, measures speed and cost, and leaves one column for humans to judge whether each answer is correct.

---

### T-39 · Run DeepSeek Flash vs Pro and grade answers

| Track | Level | Needs first | Who | URS |
| --- | --- | --- | --- | --- |
| D · Evaluation | Beginner | T-38, feature freeze | Laith runs; Hamza and Tamer grade | NFR-01 – NFR-03, NFR-09 |

**Steps**

1. **Laith: check prices.** `MODEL_PRICES_PER_MTOK` in `edumind/config.py` holds DeepSeek's peak prices per million tokens. Check them against DeepSeek's pricing page and the balance on the DeepSeek platform.
2. **Laith: run both models** on `dev` after the freeze:
   ```
   python -m eval.run_eval --model deepseek-flash --out eval/results/flash.csv
   python -m eval.run_eval --model deepseek-v4-pro --out eval/results/pro.csv
   ```
3. **Laith: hide the model names** for fair grading. Copy them to `results_A.csv` and `results_B.csv` and keep the mapping private until grading is done.
4. **Hamza grades A and Tamer grades B.** For every answerable row, fill `correct` by comparing the answer with `expected_answer` **and** the PDF page:
   - `y` = fully correct, with no false claims
   - `partial` = correct but missing an important part
   - `n` = wrong, or contains a false claim
5. **Cross-check:** each grader re-grades 10 random rows of the other file. Write down how many of the 20 you agreed on. That agreement rate goes in the report.
6. **Threshold, once only:** if honesty is below 90%, or many answerable questions wrongly got "not found," Laith may change `MIN_SCORE` **once**, re-run both models, and note the change in the report.
7. Save the graded files as `eval/results/flash_graded.csv` and `eval/results/pro_graded.csv` (CSV, UTF-8).

**Git**
```
git add eval/results edumind/config.py
git commit -m "T-39: Flash vs Pro results and grading"
git push origin dev
```

**What you built:** Real, measured numbers for the report: how often EduMind is right, cites the right page, and admits when it doesn't know, for two DeepSeek models side by side, graded blind by two people.

---

### T-40 · Results tables and chart

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| D · Evaluation | Medium | T-39 | `eval/summarize_results.py`, `requirements.txt`, `tests/test_summarize_results.py`, `eval/results/summary.md`, `eval/results/summary.csv`, `eval/results/chart.png` | NFR-01 – NFR-04, NFR-09 |

**Prompt**

```text
Read AGENTS.md first and follow it. This is task T-40: turn the graded results into tables and one
chart for the report. You may add matplotlib to requirements.txt (only that).

Create eval/summarize_results.py. Command:
 python -m eval.summarize_results eval/results/sonnet_graded.csv eval/results/opus_graded.csv
For each file (model name = file name before "_graded"), compute:
 - Answer accuracy (strict) = rows with correct "y" / answerable rows, as a %
 - Answer accuracy (lenient) = rows with "y" or "partial" / answerable rows, as a %
 - Citation correctness = citation_ok True / answerable rows that were found, as a %
 - Honesty = honest True / unanswerable rows, as a %
 - Wrong "not found" = answerable rows with found False / answerable rows, as a %
 - Average latency in seconds, average cost per question and total cost in USD
Write eval/results/summary.md (one Markdown table, models as columns, plus a line with the targets:
accuracy 80%, citation 90%, honesty 90%) and eval/results/summary.csv.
Draw eval/results/chart.png with matplotlib: grouped bars for strict accuracy, citation correctness
and honesty, one color per model (Sonnet #3A4CC9, Opus #12856F), the value written on top of each
bar, a dashed grey line at each target, the y axis from 0 to 100 labelled "%", a legend, a short
title, size 8x4.5 inches at 200 dpi.
If a file is missing or a column is absent, print "[EduMind ERROR] summarize_results: <problem>"
and stop.

Create tests/test_summarize_results.py with a tiny made-up graded CSV and exactly these 4 tests:
 a) 4 answerable rows with correct y, y, y, n -> strict accuracy 75.0
 b) 2 unanswerable rows, one honest -> honesty 50.0
 c) citation correctness only counts answerable rows where found is True
 d) running the command creates chart.png and summary.md

Finally run: python -m pytest tests/test_summarize_results.py -v, then run the command on the real
graded files and show me summary.md.
All 4 tests must pass. Do not change the expected values above.
```

**Check it yourself**
- Open `eval/results/chart.png`: two bars per measure, values on top, target lines visible.
- The numbers in `summary.md` match a quick count in the spreadsheet for one model.

**Git**
```
git add eval/summarize_results.py requirements.txt tests/test_summarize_results.py eval/results
git commit -m "T-40: Results tables and chart"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The evaluation chapter's evidence: one table and one chart comparing Sonnet and Opus on accuracy, citations, honesty, speed, and cost, against the targets set in the URS.

---

### Phase 7 · Report and delivery (Weeks 5–8)

---

### T-41 · Report outline from the university template

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| E · Report | Lead | The template (Q4) | `report/OUTLINE.md`, `report/template/`, `docs/` | — |

**Before you paste:** put the university template in `report/template/`. The URS and overview are already in `docs/` as `EduMind_URS.md` and `EduMind_Project_Overview.md`.

**Prompt**

```text
Read AGENTS.md first. This is task T-41: create our report outline. Do not write chapter text.

Read the university template in report/template/, plus docs/EduMind_URS.md and docs/EduMind_Project_Overview.md.
Create report/OUTLINE.md with:
1. "Formatting rules": every rule from the template (page size, margins, fonts and sizes, line
   spacing, heading numbering, figure and table captions, reference style, page limits, cover page,
   required declarations), quoted exactly with the template page where it appears.
2. "Chapters": every chapter and section the template requires, in order. Under each: 2 to 4
   bullets on what goes there, which of our files it draws from (docs/, edumind/, eval/results/),
   a target length, and "Owner: [Laith/Hamza/Tamer]".
3. "Questions": anything in the template that is unclear, each starting with "QUESTION:".
Show me the outline when done.
```

**Check it yourself**
- Every heading in the template appears in the outline, in the same order.
- Laith fills in the owners and sends the "QUESTION:" items to Dr. Sibel Boran.

**Git**
```
git add report/OUTLINE.md report/template docs
git commit -m "T-41: Report outline from the template"
git push origin dev
```

**What you built:** The skeleton of the final report, with every required chapter, the formatting rules in one place, and an owner for each part, so writing can start in parallel.

---

### T-42 · Write report chapters

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| E · Report | All (one task per chapter) | T-41 | `report/chapters/NN_<name>.md` (your own chapter only) | — |

> **Check Q5 first:** confirm the university's rules on AI help with writing. The prompt below drafts from our own material only, and the final text must be rewritten and checked by the chapter's owner.

**Prompt**

```text
Read AGENTS.md and report/OUTLINE.md first. This is task T-42: help me draft my chapter
"<chapter number and name>". Owner: <my name>.

Use ONLY facts from: report/OUTLINE.md, docs/, the code in <folders this chapter is about>, and
eval/results/summary.md. Follow the formatting rules in OUTLINE.md and the target length.
Write report/chapters/<NN>_<short-name>.md.
Rules:
 - Do not invent numbers, results, quotes, or references. Where something is missing, write [TODO: …].
 - Explain each technical term in plain language the first time it appears, and define acronyms.
 - Every number must come from eval/results/summary.md or docs/, with its source file named in a
   comment at the end of the paragraph, like <!-- source: eval/results/summary.md -->.
 - End with a list of every file you used.
```

**Then, yourself:** rewrite the draft in your own words, resolve every `[TODO]`, check every number against `eval/results/summary.md`, and make sure you can explain each paragraph aloud.

**Git**
```
git add report/chapters/NN_short-name.md
git commit -m "T-42: Draft chapter NN short-name"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** Your chapter of the report, built from the project's real documents and measured results, then written in your own words so you can defend it.

---

### T-43 · Screenshots and diagrams

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| E · Report | Beginner | T-35 | `report/figures/` | — |

**Steps**

1. Create a clean demo account with one notebook ("Databases") holding a real course PDF.
2. Take these screenshots at the same browser size (for example 1440×900), saved as PNG in `report/figures/`:
   `fig01_login.png`, `fig02_notebooks.png`, `fig03_upload_progress.png`, `fig04_chat_citation.png` (with a citation expanded), `fig05_not_found.png`, `fig06_summary.png`, `fig07_quiz_result.png`, `fig08_error_message.png`.
3. Diagrams: reuse the RAG flow and architecture from the overview PDF, and generate the database diagram with this prompt:

```text
Read AGENTS.md first. This is task T-43. Read edumind/db/schema.sql and create
report/figures/db_schema.mmd: a Mermaid erDiagram with every table, its columns and types, and the
relationships (users 1-to-many notebooks, notebooks 1-to-many sources, and so on). Do not add tables
or columns that are not in schema.sql. Also create report/figures/README.md listing every figure file
with a one-line caption.
```

**Check it yourself**
- Paste `db_schema.mmd` into mermaid.live. The diagram renders and matches `schema.sql`.

**Git**
```
git add report/figures
git commit -m "T-43: Screenshots and diagrams"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** The visuals for the report and the presentation: real screenshots of every feature, plus diagrams of how the system and the database are built.

---

### T-44 · Release v1.0

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| 0 · Setup | Lead | T-36, T-40 | `README.md`, `requirements.txt` | Acceptance criteria (URS §9) |

**Prompt**

```text
Read AGENTS.md first. This is task T-44: prepare release v1.0.
1. Pin requirements.txt to the exact versions installed in .venv (use pip freeze), keeping only the
   libraries already listed in requirements.txt.
2. Rewrite README.md for someone who has never seen the project: what EduMind is (3 sentences),
   requirements (Python 3.11, internet for first run and for Claude), step-by-step setup for Windows
   and macOS, how to add the API key, how to run the app, how to switch to Opus in .env, how to run
   the tests and the evaluation, and the project structure in one short tree.
3. Run python -m pytest -v -m "not live" and show me the output. Everything must pass.
Only edit README.md and requirements.txt.
```

**Steps after the prompt**

1. **Clean-laptop test:** a member who didn't write the README clones the repo into a new folder and follows it word for word. Fix every unclear step.
2. Run the acceptance checks from the URS (§9) once by hand and tick them in the Pull Request.
3. Pull Request `dev` → `main` titled **Release v1.0**, then merge.
4. Tag it:
   ```
   git checkout main
   git pull origin main
   git tag v1.0
   git push origin v1.0
   ```
5. GitHub → **Releases** → **Draft a new release** → tag `v1.0` → notes: the features and the evaluation summary.

**What you built:** The final, tagged version of EduMind that anyone can install from the README, with exact library versions so it runs the same on the examiners' machine as on ours.

---

### T-45 · Demo script and rehearsal

| Track | Level | Needs first | Files you may touch | URS |
| --- | --- | --- | --- | --- |
| E · Delivery | All | T-44 | `report/demo_script.md` | — |

**Prompt**

```text
Read AGENTS.md first. This is task T-45: write report/demo_script.md for a 5-minute live demo of
EduMind AI by 3 presenters (Laith, Hamza, Tamer). Use only features that exist in the app.
Format: a table with columns Time, Presenter, What to click, What to say (one sentence), What the
audience sees.
Flow: log in -> open a notebook with an already-indexed course PDF -> ask a question and open its
citation -> ask an off-topic question to show "not found" -> ask a follow-up -> generate a short
summary -> generate and submit a 5-question quiz -> close with the evaluation results from
eval/results/summary.md.
Add a section "If something fails": no internet, Claude is slow, or an answer is wrong. Say what to
do and when to switch to the backup video.
Keep it to one page.
```

**Steps**

- [ ] Demo laptop: `.env` has `EDUMIND_MODEL=claude-opus-5-5`, the spending limit has room, and the notebook is **already indexed** (no waiting on stage).
- [ ] Pre-test every question in the script on the demo laptop the day before.
- [ ] Record a **backup video** of the full demo.
- [ ] Phone hotspot ready in case the venue Wi-Fi fails.
- [ ] Browser zoom 125% so the projector is readable; close other apps and notifications.
- [ ] Rehearse twice with a timer. Each member practises their "What you built" lines for questions.

**Git**
```
git add report/demo_script.md
git commit -m "T-45: Demo script"
git push origin YOUR-BRANCH
```
Then open a Pull Request into `dev`.

**What you built:** A rehearsed, timed demo with a plan B for every likely failure, so the presentation shows EduMind at its best even if the internet doesn't cooperate.

---

*End of plan. Changes to scope, owners, or dates are made here first, then on the task board.*
