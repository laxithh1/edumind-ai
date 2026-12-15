# EduMind AI

EduMind AI is a study assistant that answers questions, writes summaries, and builds quizzes using only a student's own course PDFs. It cites the exact file and page for every answer, using retrieval-augmented generation (RAG) and DeepSeek's AI models. Graduation project, Nişantaşı University, fall 2026.

## How to run

1. Create a virtual environment (Python 3.11):
   - Windows: `py -3.11 -m venv .venv` then `.venv\Scripts\activate`
   - macOS: `python3.11 -m venv .venv` then `source .venv/bin/activate`
2. Install the libraries: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and put your DeepSeek API key in it.
4. Start the app: `streamlit run app.py`
5. Run the tests: `python -m pytest -v -m "not live"`

## Looking at the database

- **Sample database (in git):** `sample_data/edumind_sample.db` has every table filled with mock data for testing: 5 users, 7 notebooks, 12 files (including processing, failed and no-text ones), chats, summaries, quizzes and scores. Every demo account logs in with the password `Demo1234`. Open it with [DB Browser for SQLite](https://sqlitebrowser.org/) or the VS Code extension "SQLite Viewer". Don't edit it by hand. After `edumind/db/schema.sql` changes, rebuild it with `python scripts/make_sample_db.py`.
- **Your real database (not in git):** `data/edumind.db` is created the first time you run `streamlit run app.py`. It holds what you do in the app on your own computer, so it's different for everyone and is never committed.

## Git workflow (Hamza, Tamer)

Each person works only on their own branch (`hamza` or `tamer`). Laith merges into `dev` and `main`.

Every task:

```
git checkout tamer               # 1. be on YOUR branch (check with: git branch)
git pull origin dev              # 2. get the latest dev before you start
# ... do the task ...
git status                       # 3. check: no data/, .env or .venv/ in the list
git add <the files the task lists>
git commit -m "T-XX: <task title>"
git push origin tamer            # 4. push only to your own branch
```

Then open a Pull Request on GitHub from your branch into `dev`, titled `T-XX: <task title>`.

Don't:
- push to `dev` or `main`
- use `git add -f`, or upload files through the GitHub website
- use `git push --force`

If your branch is broken or you want to start again from `dev` (this deletes your unpushed work):

```
git fetch origin
git checkout tamer
git reset --hard origin/dev
git push --force-with-lease origin tamer
```

Project documents (URS, overview, task plan) are in [`docs/`](docs/). Rules for AI coding tools are in [`AGENTS.md`](AGENTS.md).
