# EduMind AI

EduMind AI is a study assistant that answers questions, writes summaries, and builds quizzes using only a student's own course PDFs. It cites the exact file and page for every answer, using retrieval-augmented generation (RAG) and Anthropic's Claude. Graduation project, Nişantaşı University, fall 2026.

## How to run

1. Create a virtual environment (Python 3.11):
   - Windows: `py -3.11 -m venv .venv` then `.venv\Scripts\activate`
   - macOS: `python3.11 -m venv .venv` then `source .venv/bin/activate`
2. Install the libraries: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and put your Claude API key in it.
4. Start the app: `streamlit run app.py`
5. Run the tests: `python -m pytest -v -m "not live"`

Project documents (URS, overview, task plan) are in [`docs/`](docs/). Rules for AI coding tools are in [`AGENTS.md`](AGENTS.md).
