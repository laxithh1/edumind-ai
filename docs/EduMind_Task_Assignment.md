# EduMind AI — Task Assignment

**Draft 0.2 · 26 October 2026 · Owner: Laith Aldarawsheh**

> **Status check, 8 December 2026** (checked against `dev` and every team branch on GitHub):
> ✅ done · 🟡 partly done or not merged into `dev` yet · ⏳ not done.
> Sprints 1 and 2 are finished for everyone. Each person's open work is listed under "Still to finish".
> The AI model is moving from Claude to DeepSeek (Laith's branch `laith-deepseek`, not merged yet).

The work is split into **4 sprints of 2 weeks**. Each person has their own section below with their tasks for each sprint. The prompt, checks and Git commands for every task are in [`EduMind_Task_Plan.md`](EduMind_Task_Plan.md): find your task by its number (for example **T-09**).

---

## How sprints work

| Sprint | Dates | Goal at the end of the sprint |
| --- | --- | --- |
| **Sprint 1** | Oct 26 – Nov 8 | Repo ready, test PDFs exist, a student can sign up and log in |
| **Sprint 2** | Nov 9 – Nov 22 | Upload a PDF, ask a question, get an answer with a page citation |
| **Sprint 3** | Nov 23 – Dec 6 | Summaries, quizzes and every other feature working. **Feature freeze on Dec 6** |
| **Sprint 4** | Dec 7 – deadline (about Dec 18) | Evaluation results, final report, demo rehearsed, v1.0 released |

**We move through the sprints together.**

- All three of us start a sprint on the same day and finish it on the same day.
- A sprint is finished only when **every** task in it, for all three of us, is merged into `dev`.
- Nobody starts the next sprint's tasks early. If you finish early, help a teammate, test the app, or read the next sprint's prompts.
- At the end of each sprint we meet once: show what works, and each person explains one task they built.
- Inside a sprint, some tasks wait for someone else's task (see "Wait for"). Do the ⚠️ tasks first, because a teammate is waiting on them.

---

## Hamza

**Hamza's part of the app:** how EduMind reads a PDF, cuts it into passages and turns them into meaning vectors, plus the login, notebooks and summary screens.

### Sprint 1 · Oct 26 – Nov 8

| Task | Title | Wait for |
| --- | --- | --- |
| T-04 | Set up your laptop and make your first Pull Request ✅ done | — |
| T-03 | Generate the test PDFs ✅ done | T-04 |
| T-09 | Read text from a PDF, page by page ✅ done | T-03 |
| T-10 | Split pages into chunks ✅ done | T-09 |
| T-11 | Turn text into embeddings ✅ done | T-04 |
| T-14 | Login and sign-up screen ✅ done | Tamer's T-08, Laith's T-13 |

### Sprint 2 · Nov 9 – Nov 22

| Task | Title | Wait for |
| --- | --- | --- |
| T-20 | Notebook three-panel layout ✅ done (MVP, built by Laith on dev) | Laith's T-13 |
| T-19 | Notebooks screen ✅ done (MVP, built by Laith on dev) | T-14, Laith's T-18 |

### Sprint 3 · Nov 23 – Dec 6

| Task | Title | Wait for |
| --- | --- | --- |
| T-37 | Evaluation question set: write the questions for **PDF B** (no coding) ⚠️ Laith's T-38 waits for this ⏳ not done: no PDF B questions in the repo yet | — |
| T-29 | Summary screen ✅ done (MVP, built by Laith on dev) | Laith's T-25 and T-27, Tamer's T-26 |
| T-32 | Choose which sources to use ⏳ not done: the session helpers exist, but no screen lets a student pick sources | Laith's T-21 |
| T-33 | Clear chat history 🟡 built by Laith on branch `laith-clear-history`, not merged into dev | Laith's T-31 |

### Sprint 4 · Dec 7 – deadline

| Task | Title | Wait for |
| --- | --- | --- |
| T-39 | Grade the answers for **file B** ⏳ waiting for Laith's evaluation run | Laith runs the evaluation |
| T-42 | Write your report chapter (PDF reading, chunking and embeddings) ⏳ waiting for T-41 | Laith's T-41 |
| T-45 | Demo script and rehearsal: present your part ⏳ waiting for T-44 | Laith's T-44 |

**Still to finish (Hamza):** T-37 (17 questions for PDF B, and share the PDF), T-32, T-33 merge, then T-39, T-42, T-45.

---

## Tamer

**Tamer's part of the app:** how EduMind stores students, notebooks, files, chats, summaries and quizzes, and how sign-up and login work. Also the app's look and the report figures.

### Sprint 1 · Oct 26 – Nov 8

| Task | Title | Wait for |
| --- | --- | --- |
| T-04 | Set up your laptop and make your first Pull Request ✅ done | — |
| T-06 | Password hashing ✅ done | T-04 |
| T-07 | User functions ✅ done | Laith's T-05 |
| T-08 | Sign-up and login rules ✅ done ⚠️ Hamza's T-14 waits for this | T-06, T-07 |
| T-15 | Notebook functions ✅ done | Laith's T-05 |

### Sprint 2 · Nov 9 – Nov 22

| Task | Title | Wait for |
| --- | --- | --- |
| T-16 | Source and chunk functions ✅ done (MVP, built by Laith on dev) | T-15 |
| T-24 | Chat message functions ✅ done (MVP, built by Laith on dev) | T-15 |
| T-26 | Summary and quiz functions ✅ done (MVP, built by Laith on dev) | T-15 |

### Sprint 3 · Nov 23 – Dec 6

| Task | Title | Wait for |
| --- | --- | --- |
| T-37 | Evaluation question set: write the questions for **PDF A** (no coding) ⚠️ Laith's T-38 waits for this 🟡 PDF A's 17 questions and `eval/check_questions.py` are on branch `tamer`; the checker needs all 50 | — |
| T-35 | Look and feel ✅ done (MVP, built by Laith on dev) | Laith's T-13 |

### Sprint 4 · Dec 7 – deadline

| Task | Title | Wait for |
| --- | --- | --- |
| T-39 | Grade the answers for **file A** ⏳ waiting for Laith's evaluation run | Laith runs the evaluation |
| T-40 | Results tables and chart 🟡 script and 4 tests on branch `tamer`; run it on the graded files after T-39 | T-39 |
| T-43 | Screenshots and diagrams ✅ done on branch `tamer` (8 screenshots, RAG flow, architecture, database diagram) | T-35 |
| T-42 | Write your report chapter (database and accounts) ⏳ waiting for T-41 | Laith's T-41 |
| T-45 | Demo script and rehearsal: present your part ⏳ waiting for T-44 | Laith's T-44 |

**Still to finish (Tamer):** open the Pull Request(s) for T-37, T-40 and T-43; add Hamza's and Laith's questions to T-37; T-39 grading; run T-40 on the real results; T-42, T-45.

---

## Laith

**Laith's part of the app:** the Claude connection, the search index, the indexer, retrieval, cited answers, summaries, quizzes, the chat, sources and quiz screens, error-proofing, the privacy test, evaluation and the release. Laith also reviews and merges every Pull Request.

### Sprint 1 · Oct 26 – Nov 8

| Task | Title | Wait for |
| --- | --- | --- |
| T-01 | Create the GitHub repository and branches ✅ done | — |
| T-02 | Project skeleton, settings, errors, shared types ✅ done | — |
| T-05 | Database connection and tables ✅ done | — |
| T-12 | Connect to Claude ✅ done | — |
| T-13 | App shell, session and safe sections ✅ done | T-05 |

### Sprint 2 · Nov 9 – Nov 22

| Task | Title | Wait for |
| --- | --- | --- |
| T-17 | FAISS vector store ✅ done (MVP, built by Laith on dev) | Hamza's T-11 |
| T-18 | Indexer: from upload to searchable ✅ done (MVP, built by Laith on dev) | Hamza's T-10, Tamer's T-16, T-17 |
| T-21 | Sources panel: upload, progress, list, delete ✅ done (MVP, built by Laith on dev) | T-18, Hamza's T-20 |
| T-22 | Retriever ✅ done (MVP, built by Laith on dev) | T-18 |
| T-23 | Answers with citations ✅ done (MVP, built by Laith on dev) | T-12, T-22 |
| T-25 | Chat panel ✅ done (MVP, built by Laith on dev) | Hamza's T-20, T-23, Tamer's T-24 |

### Sprint 3 · Nov 23 – Dec 6

| Task | Title | Wait for |
| --- | --- | --- |
| T-27 | Summarizer ✅ done (MVP, built by Laith on dev) | T-12, Tamer's T-16 |
| T-31 | Follow-up questions and answer language ⚠️ Hamza's T-33 waits for this ✅ done on dev (chat history is passed to the answerer; answers use the question's language) | T-23, T-25 |
| T-28 | Quiz generator and grading ✅ done (MVP, built by Laith on dev) | T-12, Tamer's T-16 |
| T-30 | Quiz screen ✅ done (MVP, built by Laith on dev) | T-25, T-28, Tamer's T-26 |
| T-37 | Evaluation question set: write the questions for **PDF C**, then merge all three (no coding) ⏳ not done: no PDF C questions in the repo yet | — |
| T-38 | Evaluation runner ⏳ not done: no `eval/run_eval.py` yet | T-23, T-37 |
| T-41 | Report outline from the university template ⏳ not done: no `report/OUTLINE.md` yet | The university template |
| T-36 | Privacy and full-flow test ⏳ not done: no privacy test in `tests/` yet | T-23, T-27, T-28 |
| T-34 | Error-proofing pass on every screen (last task of the sprint) ⏳ not done: no T-34 commit yet | T-30, T-31, Hamza's T-29, T-32, T-33 |

### Sprint 4 · Dec 7 – deadline

| Task | Title | Wait for |
| --- | --- | --- |
| T-39 | Run Sonnet vs Opus ⏳ waiting for T-38 (the models to compare change with the DeepSeek switch) | T-38 |
| T-44 | Release v1.0 ⏳ waiting for T-36 and T-40 | T-36, Tamer's T-40 |
| T-42 | Write your report chapter (AI pipeline and answers) ⏳ waiting for T-41 | T-41 |
| T-45 | Demo script and rehearsal: present your part ⏳ waiting for T-44 | T-44 |

**Still to finish (Laith):** merge `laith-deepseek` and `laith-clear-history` into dev; T-37 (PDF C and merge all 50), T-38, T-41, T-36, T-34; then T-39, T-44, T-42, T-45. Also review the Pull Requests from `tamer`.

---

## Ground rules

1. **Do your own tasks.** Paste the prompt, read the output, and do "Check it yourself" with your own eyes. "The AI said it passed" doesn't count.
2. **Stuck?** Use the Fix prompt (task plan, section 3) up to **3 times** first. Then message Laith with a screenshot and the full terminal output.
3. **Explain it.** At each sprint review you explain one of your tasks in your own words. Learn the "What you built" note for every task you finish.
4. **One task = one Pull Request**, titled `T-XX: <task title>`. Only touch the files the task lists.
5. **⚠️ tasks can't slip.** If one is more than **2 days** late, Laith takes it over so the team isn't blocked, and you take one of Laith's tasks in exchange.
6. **Update your status** on the task board (`In Progress` → `Submitted`) so nobody has to ask.
