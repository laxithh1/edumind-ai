"""Help: a quick start and answers to common questions."""

import streamlit as st

from edumind import config

FAQ = [
    ("Where do the answers come from?",
     "Only from the PDFs in the open notebook. EduMind finds the passages that match your question, "
     "and the AI writes the answer from them, with the file and page for every point."),
    ("What if my files don't cover the question?",
     "EduMind tells you it couldn't find it in your sources. It may then add general knowledge, "
     "but it always says clearly that it did."),
    ("Which files can I upload?",
     f"PDFs with selectable text, up to {config.MAX_FILE_MB} MB each. Scanned pages that are only images "
     "can't be read yet."),
    ("Can I ask in another language?",
     "Yes. Ask in the language you like; it works best when it matches the language of your notes."),
    ("How do I check an answer?",
     "Click the yellow page button under an answer. The PDF opens at that page with the sentence highlighted."),
    ("Can other students see my notebooks?",
     "No. Every notebook, file, chat, summary and quiz belongs to your account only."),
    ("How do I delete my data?",
     "Delete a single PDF or notebook from its card, or delete your whole account in Settings → Account."),
]

STEPS = [
    (":material/create_new_folder:", "Make a notebook", "One per course, for example “Databases”."),
    (":material/upload_file:", "Upload your PDFs", "Lecture slides, notes and readings."),
    (":material/forum:", "Ask, summarize, quiz", "Every answer points to the exact page."),
]


def render_help_page() -> None:
    """Show the quick start, the questions and the about box."""
    with st.container(key="page_intro"):
        st.title("Help & FAQ")
        st.caption("Everything you need to start studying with EduMind.")

    st.subheader("Quick start")
    columns = st.columns(len(STEPS))
    for column, (icon, title, text) in zip(columns, STEPS):
        with column.container(border=True, key=f"help_step_{title[:4]}"):
            st.markdown(f"### {icon}")
            st.markdown(f"**{title}**")
            st.caption(text)

    st.subheader("Common questions")
    for question, answer in FAQ:
        with st.expander(question):
            st.write(answer)

    st.subheader("About")
    with st.container(border=True, key="help_about"):
        st.markdown(f"**{config.APP_NAME}** is an AI study assistant that answers from your own course files.")
        st.caption("Graduation project, Nişantaşı University, 2026.")
