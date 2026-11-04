"""The marketing content of the landing page: animated product screens, built only with HTML and CSS."""

import streamlit as st

from edumind import config
from edumind.ui import style


def render_intro() -> None:
    """The logo, the headline and the one-line promise."""
    st.html(
        f"""
        <div class="lp-brand">{style.logo_mark_img()}<span>EduMind <em>AI</em></span></div>
        <h1 class="lp-title">Ask your notes anything. <span class="lp-stroke">See exactly where</span> the answer came from.</h1>
        <p class="lp-lead">Upload your course PDFs. EduMind answers only from them and highlights the sentence
        behind every answer, so you can check it in one click.</p>
        """
    )


def render_product_screen() -> None:
    """The looping hero: a question, a cited answer, then the highlighter on the real page."""
    st.html(
        """
        <div class="lp-screen" role="img" aria-label="A student asks what a primary key is. EduMind answers and highlights the sentence on page 5 of the lecture PDF.">
          <div class="lp-bar"><b></b><b></b><b></b><span>Databases</span><span class="lp-live">sample.pdf</span></div>
          <div class="lp-chat">
            <div class="lp-msg lp-q">What is a primary key?</div>
            <div class="lp-typing"><i></i><i></i><i></i></div>
            <div class="lp-msg lp-a">
              A primary key uniquely identifies each row in a table <span class="lp-ref">[1]</span>.
              <br><span class="lp-chip">Open PDF at page 5</span>
            </div>
          </div>
          <div class="lp-page">
            <h4>Chapter 2 (continued)</h4>
            <p>A table is only useful if we can refer to one particular row without any confusion.</p>
            <p class="lp-key"><span class="lp-sweep">A primary key uniquely identifies each row in a table.</span></p>
            <p>In the Student table from the previous page, student_id is the primary key. No two rows can have the same value in that column, and the value can never be NULL.</p>
            <p>The DBMS checks both rules and refuses any change that would break them.</p>
            <h4>Choosing a primary key</h4>
            <p>It should be unique now and stay unique in the future, and it should rarely change once it has been assigned.</p>
            <div class="lp-pageno">sample.pdf, page 5 of 12</div>
          </div>
        </div>
        """
    )


def render_sections() -> None:
    """Everything below the first screen: what it does, how it works, and who made it."""
    st.html(
        f"""
        <section class="lp-section">
          <h2>One notebook for each course</h2>
          <p class="lp-sub">Chat, summaries and quizzes, all drawn from the files you trust.</p>
          <div class="lp-grid">
            <article class="lp-card">
              <div class="lp-demo" aria-hidden="true">
                <div class="lp-note"><b>Key ideas: Normalization</b></div>
                <div class="lp-note">Store each fact in exactly one place <span>p. 9</span></div>
                <div class="lp-note">1NF: every column holds one atomic value <span>p. 10</span></div>
                <div class="lp-note">Redundancy causes update anomalies <span>p. 9</span></div>
              </div>
              <h3>Summaries with sources</h3>
              <p>Turn a lecture or a whole course into revision notes, with the page behind every point.</p>
            </article>
            <article class="lp-card">
              <div class="lp-demo" aria-hidden="true">
                <div class="lp-quizq">Which ACID property protects committed data after a crash?</div>
                <div class="lp-opt">Isolation</div>
                <div class="lp-opt right">Durability</div>
                <div class="lp-opt">Atomicity</div>
              </div>
              <h3>Quizzes that explain</h3>
              <p>Test yourself, see why each answer is right, and jump straight to the page to review it.</p>
            </article>
            <article class="lp-card">
              <div class="lp-demo" aria-hidden="true">
                <div class="lp-nf-q">What is the capital of France?</div>
                <div class="lp-nf-a">I couldn't find this in your sources. Try rephrasing, or upload a file that covers it.</div>
              </div>
              <h3>Honest when it doesn't know</h3>
              <p>If your files don't cover a question, EduMind says so instead of guessing.</p>
            </article>
          </div>
        </section>
        <section class="lp-section">
          <h2>From PDF to exam-ready in three steps</h2>
          <p class="lp-sub">No setup and nothing to learn.</p>
          <div class="lp-steps">
            <div class="lp-step"><i>1</i><b>Upload your PDFs</b><span>Add lecture notes and readings to a notebook for the course.</span></div>
            <div class="lp-step"><i>2</i><b>Ask, summarize or quiz</b><span>Work the way you study best, in any language your notes are written in.</span></div>
            <div class="lp-step"><i>3</i><b>Check the source</b><span>Open the PDF at the exact page, with the sentence already highlighted.</span></div>
          </div>
        </section>
        <footer class="lp-footer">
          <span>{config.APP_NAME}</span>
          <span>Graduation project, Nişantaşı University, 2026</span>
        </footer>
        """
    )
