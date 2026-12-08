# EduMind AI — Project Overview

**Graduation Project · Fall 2026 · Nişantaşı University**

> Your course files, turned into a study assistant you can trust.

Markdown version of [`EduMind_Project_Overview.pdf`](EduMind_Project_Overview.pdf) (8 slides).

---

## Team

| Role | Name |
| --- | --- |
| Team | Laith Aldarawsheh |
| Team | Hamza Albaghdadi |
| Team | Tamer O M Kalbona |
| Advisor | Dr. Sibel Boran |

---

## The problem

**Students have the answers in their files, but finding them takes hours.**

| Problem | Why it hurts |
| --- | --- |
| **Slow to search** | Long lecture PDFs, scattered across many files. |
| **Off-course answers** | General chatbots answer from the internet, not the syllabus. |
| **Made-up facts** | AI can invent answers that look right, with no way to check. |

---

## The solution

**Upload your course PDFs. Ask anything. Every answer shows its page.**

| Feature | What it does |
| --- | --- |
| **Notebooks** | One per course, with its own files |
| **Chat with citations** | File and page for every answer |
| **Summaries** | Key points of a file or a whole course |
| **Quizzes** | Multiple-choice practice with a score |

---

## Under the hood

**Four pieces turn a PDF into grounded, cited answers.**

- **Embedding model:** turns each passage into a vector, a list of numbers that captures its meaning. Similar ideas get similar vectors, even with different words.
- **FAISS vector search:** stores every passage vector in an index. A question is turned into a vector too, and FAISS returns the nearest passages in milliseconds.
- **RAG:** Retrieval-Augmented Generation. Retrieve the relevant passages first, then generate the answer from them only, each tagged with its file and page.
- **DeepSeek:** the language model that writes answers, summaries and quizzes from the retrieved passages, labels any judgement as its own, and says clearly when something is not in the files.

---

## How it works

**Like an open-book exam: find the right pages first, then answer.**

```
1. Upload  ──►  2. Index  ──►  3. Retrieve  ──►  4. Answer
```

| Step | What happens |
| --- | --- |
| **1 · Upload** | PDF text is read page by page |
| **2 · Index** | Split into passages, tagged by meaning |
| **3 · Retrieve** | Finds the passages closest to the question |
| **4 · Answer** | AI writes from those passages, with citations |

This approach is called **RAG**, Retrieval-Augmented Generation.

---

## Why EduMind

**Not another chatbot: a study tool built on your own material.**

| | General AI chatbot | EduMind AI |
| --- | --- | --- |
| **Source of answers** | The internet | Your course files |
| **Can you verify it?** | Rarely | File and page cited |
| **When it doesn't know** | May guess | Says it isn't in your files |
| **Study tools** | Generic | Course summaries and quizzes |

---

*Thank you for listening.* EduMind AI · Nişantaşı University · Fall 2026
