# EduMind AI — User Requirements Specification (URS)

**Oct 21, 2026 · @laith**

Markdown version of [`EduMind_URS.pdf`](EduMind_URS.pdf).

---

## 1. Document control

Version 0.1 is the first draft, agreed in the 21 October 2026 scoping session and pending advisor review.

Version 0.2 (8 December 2026): the AI model changed from Anthropic Claude to DeepSeek, and the chat may now give clearly labelled judgement and general explanations (FR-22, FR-24, NFR-03).

| Field | Value |
| --- | --- |
| Project | EduMind AI |
| Document | User Requirements Specification (URS) |
| Version | 0.2 (draft) |
| University | Nişantaşı University |
| Course | Graduation project, fall 2026 |
| Advisor | Dr. Sibel Boran |
| Team | Laith Aldarawsheh (lead), Hamza Albaghdadi, Tamer O M Kalbona |
| Company cooperation | None |
| Delivery target | Mid-December 2026 (working demo + report) |

## 2. Introduction

**Purpose.** This URS defines what EduMind AI must do for its users. It is the reference for building, testing, and the final report.

**Scope.** EduMind AI is a web app where a student uploads course PDFs and gets answers, summaries, and quizzes drawn from those files, with page citations. The December 2026 release is a fully working demo; a public launch is future work.

### Definitions and acronyms

| Term | Meaning |
| --- | --- |
| URS | User Requirements Specification: what the system must do, from the user's point of view |
| MVP | Minimum Viable Product: the smallest version that delivers the core value |
| RAG | Retrieval-Augmented Generation: find the relevant passages first, then let the AI write an answer from them only |
| LLM | Large Language Model: the AI that writes answers (here, DeepSeek) |
| API | Application Programming Interface: the paid connection the app uses to call DeepSeek |
| Embedding | A list of numbers representing a passage's meaning, so similar meanings can be found |
| FAISS | Facebook AI Similarity Search: library that finds the passages closest in meaning to a question |
| Chunk | A short passage of a PDF (a few paragraphs) stored with its file name and page number |
| Notebook | A student's workspace for one course, holding that course's PDFs, chats, summaries, and quizzes |
| Citation | A reference to the source file and page an answer came from |

## 3. Product overview

EduMind AI is a NotebookLM-style study assistant: each course is a notebook, and every answer comes from the student's own files.

**The problem.** Students spend hours searching long lecture PDFs, and general AI chatbots answer from the internet, not from their course, and can invent facts.

**The solution.** EduMind answers from the uploaded material and shows exactly which file and page each fact came from. If the answer is not in the files, it says so clearly, and any judgement or general knowledge it adds is labelled as such.

### How it works (RAG in four steps)

1. **Upload:** the student adds PDFs to a course notebook.
2. **Index:** the app extracts the text page by page, splits it into chunks, and stores each chunk's embedding with its file name and page number.
3. **Retrieve:** when the student asks something, the app finds the chunks closest in meaning to the question.
4. **Generate:** DeepSeek receives those chunks and a short outline of the course, then writes the answer, summary, or quiz, citing the pages used.

**Screen layout.** Three panels, as in NotebookLM: sources on the left, chat in the middle, study tools (summary, quiz) on the right.

## 4. User roles

The December release has one role: the registered student. Each student sees only their own notebooks, files, and history.

| Role | Who | Can do |
| --- | --- | --- |
| Visitor | Anyone not logged in | Sign up, log in |
| Student | Registered user | Create notebooks, upload PDFs, chat, generate summaries and quizzes, view own history, log out |

**Primary persona.** A university student preparing for an exam with 5 to 15 lecture PDFs per course, who wants fast, trustworthy answers they can verify against the slides.

## 5. Functional requirements

36 requirements across 7 areas. **Must** = required for the December demo; **Should** = planned if time allows.

### 5.1 Accounts and authentication

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-01 | A visitor can sign up with first name, email, and password. | Must |
| FR-02 | Email must be unique; a duplicate shows a clear error. | Must |
| FR-03 | Password must be at least 8 characters. | Must |
| FR-04 | A student logs in with email and password. | Must |
| FR-05 | Wrong credentials show one generic error, without saying which field was wrong. | Must |
| FR-06 | A student can log out from any screen. | Must |
| FR-07 | Pages other than sign-up and login require a logged-in student. | Must |
| FR-08 | A student can only see and use their own data. | Must |

### 5.2 Notebooks

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-09 | A student can create a notebook with a name (for example, one per course). | Must |
| FR-10 | A student sees a list of their notebooks and can open one. | Must |
| FR-11 | A student can rename and delete a notebook; delete asks for confirmation. | Must |

### 5.3 Sources (PDF upload and indexing)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-12 | A student can upload one or more PDFs into a notebook. | Must |
| FR-13 | Only text-based PDFs are accepted; files over 50 MB or 500 pages are rejected with a message. | Must |
| FR-14 | The app extracts text page by page and keeps the page number of every passage. | Must |
| FR-15 | The app splits text into chunks, creates embeddings, and indexes them for search. | Must |
| FR-16 | The student sees upload and indexing progress, then a ready status per file. | Must |
| FR-17 | A PDF with no extractable text (e.g. scanned) shows a clear warning instead of failing silently. | Must |
| FR-18 | The sources panel lists each file with name and page count. | Must |
| FR-19 | A student can delete a source; its chunks are removed from search. | Must |
| FR-20 | A student can select which sources a question, summary, or quiz uses. | Should |

### 5.4 Chat with citations

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-21 | A student can ask a question in the notebook's chat. | Must |
| FR-22 | Facts in answers come only from the notebook's sources. The AI may add judgement (for example likely exam topics) or general explanations only when it clearly labels them. | Must |
| FR-23 | Every answer cites file name and page for each claim, e.g. (Lecture3.pdf, p. 12). | Must |
| FR-24 | If the sources do not contain the answer, the app says so clearly and never presents general knowledge as if it came from the files. | Must |
| FR-25 | A student can expand a citation to see the exact passage used. | Must |
| FR-26 | Follow-up questions use the earlier messages in the same chat as context. | Should |
| FR-27 | Answers follow the question's language (English or Turkish). | Should |

### 5.5 Summaries

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-28 | A student can generate a summary of one source or the whole notebook. | Must |
| FR-29 | Summaries are structured with headings and key points, with page citations. | Must |
| FR-30 | A student can choose summary length: short or detailed. | Should |

### 5.6 Quizzes

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-31 | A student can generate a multiple-choice quiz from selected sources, choosing 5, 10, or 15 questions. | Must |
| FR-32 | Each question has 4 options, one correct answer, and a short explanation citing the page. | Must |
| FR-33 | The student answers in the app and gets a score with correct answers shown. | Must |

### 5.7 History

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-34 | Chats, summaries, and quizzes are saved and reopen with the notebook after logout. | Must |
| FR-35 | A student can clear a notebook's chat history. | Should |
| FR-36 | A student can see past quiz scores per notebook. | Should |

## 6. Non-functional requirements

These set how well the system must work. Numeric targets are initial and will be confirmed during evaluation.

| ID | Area | Requirement |
| --- | --- | --- |
| NFR-01 | Accuracy | At least 80% of answers on the test question set are judged correct against the source. |
| NFR-02 | Citation correctness | At least 90% of citations point to a page that actually supports the claim. |
| NFR-03 | Honesty | At least 90% of questions with no answer in the sources are clearly answered as not found in the files. |
| NFR-04 | Speed | A chat answer starts within 10 seconds; a 100-page PDF is indexed within 2 minutes on a normal laptop. |
| NFR-05 | Security | Passwords are stored hashed, never as plain text. |
| NFR-06 | Security | The DeepSeek API key lives only in a local .env file, never in code or GitHub. |
| NFR-07 | Privacy | A student's files and chats are never shown to another student. |
| NFR-08 | Reliability | Errors show a clear message (for example, "PDF upload failed: file is empty"), never a crash or blank page. |
| NFR-09 | Cost | Total API spend for the project stays under $100, with a monthly spending limit set in the provider dashboard. |
| NFR-10 | Usability | A first-time user can upload a PDF and get a cited answer within 3 minutes, without instructions. |
| NFR-11 | Maintainability | The AI logic is a separate Python module from the user interface, so the interface can be replaced later. |
| NFR-12 | Configurability | The AI model is set in one configuration value and can be switched without code changes. |

## 7. Technical constraints and assumptions

Everything runs locally on a laptop except answer writing, which calls DeepSeek through its API.

| Component | Choice | Cost |
| --- | --- | --- |
| Language | Python | Free |
| User interface | Streamlit | Free |
| PDF text extraction | PyMuPDF | Free |
| Embeddings | Local model via sentence-transformers (multilingual if Turkish PDFs are in scope) | Free |
| Vector search | FAISS | Free |
| Database | SQLite (users, notebooks, sources, chats, quizzes) | Free |
| Answer model, development and demo | DeepSeek `deepseek-flash` | Paid per use |
| Answer model, comparison in the evaluation | DeepSeek `deepseek-v4-pro` | Paid per use |
| Version control | GitHub: main (protected) ← dev (lead) ← personal branches, merged by reviewed Pull Requests | Free |

### Constraints

- **Team:** 3 students; two are new to software development and will work from step-by-step task prompts.
- **Timeline:** working demo and report by mid-December 2026.
- **Budget:** under $100 in API costs for the whole project.

### Assumptions

- Course PDFs are text-based, not scanned images.
- Development and the demo run on a team member's laptop with internet access for DeepSeek calls.
- The university report template will be followed once it is provided.

## 8. Out of scope and future work

The December release excludes the items below; the public launch comes after the project is submitted.

### Out of scope for December 2026

- Scanned or image-only PDFs (OCR, Optical Character Recognition)
- File types other than PDF (Word, PowerPoint, web links)
- Answers from the internet or general knowledge
- Audio overviews, mind maps, and flashcards
- Mobile app
- Password reset by email and email verification
- User-facing choice of AI model
- Public hosting

### Future work (go-live phase)

- Public hosting with a production database (e.g. PostgreSQL) in place of SQLite
- React frontend in place of Streamlit, reusing the same AI module
- Password reset, email verification, and per-user usage limits to control API cost
- OCR for scanned PDFs and support for more file types
- Model choice in Settings

## 9. Acceptance criteria

The December release is accepted when every Must requirement passes the checks below on the demo laptop.

| Check | Covers | Pass condition |
| --- | --- | --- |
| Sign-up, login, logout | FR-01 to FR-07 | New account works; wrong password and duplicate email show errors; logged-out user cannot reach notebooks |
| Data isolation | FR-08, NFR-07 | Student B cannot see Student A's notebooks or files |
| Notebook lifecycle | FR-09 to FR-11 | Create, open, rename, delete with confirmation |
| Upload and index | FR-12 to FR-19 | Fixed test PDF shows the correct page count and Ready status; scanned PDF shows a warning |
| Cited answers | FR-21 to FR-25 | Test question returns a correct answer citing the right file and page; expanded citation shows the passage |
| Not-found behavior | FR-24, NFR-03 | Question outside the material gets a reply that clearly says it is not in the files |
| Summary | FR-28, FR-29 | Summary of the test PDF has headings, key points, and page citations |
| Quiz | FR-31 to FR-33 | 5-question quiz generates, can be answered, and shows a score with explanations |
| History | FR-34 | Chats, summaries, and quizzes are still there after logout and login |
| Quality targets | NFR-01 to NFR-03 | Evaluation on the test question set meets the accuracy, citation, and honesty targets |

**Traceability.** Each development task references the requirement IDs it implements, and each test references the IDs it checks.

## Open questions

- Will course PDFs include Turkish material? This decides the embedding model.
- Is the final deadline mid-December or end of December?
- Does the university report template require a specific URS format?
