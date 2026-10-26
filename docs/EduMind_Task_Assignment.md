# EduMind AI — Task Assignment

**Draft 0.1 · 26 October 2026 · Owner: Laith Aldarawsheh**

> **Takeaway:** Hamza and Tamer get 10 tasks each: 7 Beginner and 3 Medium, with no Lead tasks. Laith keeps the 18 hard tasks that tie the app together. Each member owns one clear part of the app, so everyone has something real to explain in the defense.

Task details (prompts, checks, Git commands) are in [`EduMind_Task_Plan.md`](EduMind_Task_Plan.md). This file only says **who** does **what** and **when**.

---

## 1. Who owns what

| Member | Owns | Story for the defense |
| --- | --- | --- |
| **Hamza** | Track B: data and accounts, plus look and feel and report figures | "I built how EduMind stores students, notebooks, files, chats, summaries and quizzes, and how sign-up and login work." |
| **Tamer** | The first half of the AI pipeline (PDF → chunks → embeddings) and the simpler screens | "I built how EduMind reads a PDF, cuts it into passages and turns them into meaning vectors, plus the login, notebooks and summary screens." |
| **Laith** | Everything Lead-level: Claude connection, FAISS, indexer, retrieval, cited answers, summarizer, quiz generator, chat/sources/quiz screens, error-proofing, privacy test, evaluation runner, report outline, release | Ties all the parts together and reviews every Pull Request. |

Each person mostly works in their own folders, so two people rarely edit the same file at the same time.

---

## 2. Hamza — 10 tasks + setup (7 Beginner, 3 Medium)

| Week | ID | Task | Level | Waits for |
| --- | --- | --- | --- | --- |
| W1 | T-04 | Set up your laptop and make your first Pull Request | Beginner | T-02 ✅ |
| W1 | T-06 | Password hashing | Beginner | T-02 ✅ |
| W2 | T-07 | User functions | Beginner | T-05 (Laith) |
| W2 | T-08 | Sign-up and login rules | Medium | T-06, T-07 |
| W2 | T-15 | Notebook functions | Beginner | T-05 (Laith) |
| W3 | T-16 | Source and chunk functions ⚠️ **do first in W3** | Medium | T-15 |
| W3 | T-35 | Look and feel | Beginner | T-13 (Laith) |
| W4 | T-24 | Chat message functions | Beginner | T-15 |
| W4 | T-26 | Summary and quiz functions | Beginner | T-15 |
| W7 | T-40 | Results tables and chart | Medium | T-39 |
| W7 | T-43 | Screenshots and diagrams | Beginner | T-35 |

That's 11 rows because T-04 is the setup task every member does. Shared tasks are in section 4.

---

## 3. Tamer — 10 tasks + setup (7 Beginner, 3 Medium)

| Week | ID | Task | Level | Waits for |
| --- | --- | --- | --- | --- |
| W1 | T-04 | Set up your laptop and make your first Pull Request | Beginner | T-02 ✅ |
| W1 | T-03 | Generate the test PDFs ⚠️ **do first: everyone's tests need them** | Beginner | T-02 ✅ |
| W1 | T-09 | Read text from a PDF, page by page | Beginner | T-03 |
| W2 | T-10 | Split pages into chunks | Beginner | T-09 |
| W2 | T-11 | Turn text into embeddings ⚠️ **Laith's T-17 waits for this** | Medium | T-02 ✅ |
| W2 | T-14 | Login and sign-up screen | Beginner | T-08 (Hamza), T-13 (Laith) |
| W3 | T-20 | Notebook three-panel layout | Beginner | T-13 (Laith) |
| W3 | T-19 | Notebooks screen | Beginner | T-14, T-18 (Laith) |
| W5 | T-29 | Summary screen | Medium | T-25, T-27 (Laith), T-26 (Hamza) |
| W6 | T-32 | Choose which sources to use | Medium | T-21 (Laith) |
| W6 | T-33 | Clear chat history | Beginner | T-31 (Laith) |

That's 11 rows because T-04 is the setup task every member does. Shared tasks are in section 4.

---

## 4. Shared tasks (everyone)

| Week | ID | Task | Split |
| --- | --- | --- | --- |
| W4 – W5 | T-37 | Evaluation question set (no coding) | Each member takes **one PDF** and writes about 17 questions by hand. Laith merges the three sheets into the final 50. |
| W7 | T-39 | Run Sonnet vs Opus and grade answers | Laith runs it. **Hamza grades file A, Tamer grades file B.** |
| W5 – W8 | T-42 | Write report chapters | One chapter each at least. Owners are set in T-41's outline. Hamza's should cover the database and accounts; Tamer's should cover PDF reading, chunking and embeddings. |
| W8 | T-45 | Demo script and rehearsal | Each person presents the part they built. |

---

## 5. Laith — 18 tasks (all Lead, plus the hard Medium ones)

| Week | Tasks |
| --- | --- |
| W1 | ~~T-01~~ ✅, ~~T-02~~ ✅, **T-05** Database tables (do it early: it unblocks Hamza's T-07 and T-15) |
| W2 | T-12 Connect to Claude, T-13 App shell (unblocks Tamer's T-14 and T-20, and Hamza's T-35) |
| W3 | T-17 FAISS, T-18 Indexer, T-21 Sources panel |
| W4 | T-22 Retriever, T-23 Answers with citations, T-25 Chat panel |
| W5 | T-27 Summarizer, T-28 Quiz generator, T-30 Quiz screen, T-41 Report outline |
| W6 | T-31 Follow-ups, T-34 Error-proofing, T-36 Privacy test, T-38 Evaluation runner |
| W8 | T-44 Release v1.0 |
| Every week | Review and merge all Pull Requests (checklist in the task plan, section 4) |

---

## 6. Week-by-week view

| Week | Hamza | Tamer | Laith |
| --- | --- | --- | --- |
| **W1** Oct 26 – Nov 1 | T-04, T-06 | T-04, **T-03**, T-09 | **T-05** |
| **W2** Nov 2 – 8 | T-07, T-08, T-15 | T-10, **T-11**, T-14 | T-12, T-13 |
| **W3** Nov 9 – 15 | **T-16**, T-35 | T-20, T-19 | T-17, T-18, T-21 |
| **W4** Nov 16 – 22 | T-24, T-26, T-37 | T-37 | T-22, T-23, T-25 |
| **W5** Nov 23 – 29 | T-37, T-42 | T-29, T-37, T-42 | T-27, T-28, T-30, T-41 |
| **W6** Nov 30 – Dec 6 | T-42 | T-32, T-33, T-42 | T-31, T-34, T-36, T-38 |
| **W7** Dec 7 – 13 | T-39 (grade A), T-40, T-43 | T-39 (grade B), T-42 | T-39 (run) |
| **W8** Dec 14 – deadline | T-42, T-45 | T-42, T-45 | T-44, T-45 |

**Bold** = someone else is waiting on it, so finish it first that week.

---

## 7. Ground rules (so you actually learn it)

These tasks are sized for beginners, but they are **your** tasks. Laith will not do them for you.

1. **You run every step yourself:** paste the prompt, read the output, do "Check it yourself" with your own eyes. "The AI said it passed" doesn't count.
2. **Stuck?** Use the Fix prompt (task plan, section 3) up to **3 times** first. Then message Laith with a screenshot and the full terminal output, not just "it doesn't work."
3. **Explain it.** Once a week Laith will pick one of your merged tasks and ask you to explain it in your own words. Learn the "What you built" note for every task you finish, because you'll need it in the defense too.
4. **One task = one Pull Request**, titled `T-XX: <task title>`. Only touch the files the task lists.
5. **Deadlines are real.** If a ⚠️ task is more than **2 days** late, Laith takes it over so the team isn't blocked, and you pick up one of Laith's Beginner-sized pieces instead.
6. **Update your status** on the task board (`In Progress` → `Submitted`) so nobody has to ask.

---

## 8. Changing this plan

If someone finishes early, they can take the next unassigned Beginner task in their own track, after asking Laith. If something is too hard, say so early. It's better to swap a task in week 2 than to miss the feature freeze on **6 December**.
