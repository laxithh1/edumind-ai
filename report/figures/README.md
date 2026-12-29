# Report figures (T-43)

Screenshots were taken at 1440×900 from a clean demo account ("Demo") with one notebook,
"Algorithm Analysis", holding the course PDF `Algoritma_Analizi_18_11_25.pdf` (23 pages).

| File | Caption |
| --- | --- |
| `fig01_login.png` | Landing page with the log-in and sign-up form. |
| `fig02_notebooks.png` | The notebooks page: one notebook per course, with its number of sources. |
| `fig03_upload_progress.png` | Uploading a PDF: the progress bar shows the indexing step ("Understanding the text…"). |
| `fig04_chat_citation.png` | A citation opened: the source PDF at page 15 with the passage behind the answer highlighted. |
| `fig04b_chat_answer.png` | A chat answer with numbered citations and an "Open PDF at page N" button for each source. |
| `fig05_not_found.png` | An off-topic question (Dijkstra's algorithm): EduMind says it could not find the answer in the sources. |
| `fig06_summary.png` | A short summary of the notebook, with a file and page citation for each point. |
| `fig07_quiz_result.png` | A graded 5-question quiz: the score, and for each question whether it was right, with its source page. |
| `fig08_error_message.png` | A scanned PDF with no readable text: a friendly message instead of a crash, and the file marked "No text". |
| `fig09_rag_flow.png` | The RAG flow: Upload → Index → Retrieve → Answer (slide 6 of the project overview). |
| `fig10_architecture.png` | System architecture: the screens, accounts, AI pipeline and data layers, and the storage and models they use. Rendered from `architecture.mmd`. |
| `fig11_db_schema.png` | Database schema: the 8 SQLite tables, their columns, and their one-to-many relationships. Rendered from `db_schema.mmd`. |
| `architecture.mmd` | Mermaid source for fig10, built from the imports in `edumind/`. |
| `db_schema.mmd` | Mermaid source for fig11, built from `edumind/db/schema.sql`. |

To edit a diagram, paste its `.mmd` file into https://mermaid.live and export a new PNG.
