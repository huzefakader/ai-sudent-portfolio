import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="AI Project Portfolio",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
:root { --navy:#101d36; --blue:#315ee8; --muted:#64748b; --line:#e4eaf3; }
.stApp { background:#f5f7fb; color:#17243b; }
[data-testid="stHeader"] { background:transparent; }
.block-container { max-width:1120px; padding:0 24px 3rem; }
.hero-shell {
    background:linear-gradient(120deg,#101d36,#24477f 70%,#315ee8);
    color:white; margin:0 calc((1120px - 100vw)/2);
    padding:34px max(6vw,24px) 54px;
}
.hero-nav { max-width:1120px; margin:auto; display:flex; justify-content:space-between;
    align-items:center; color:#dce6ff; font-size:14px; }
.hero { max-width:1120px; margin:54px auto 0; }
.eyebrow { font-size:12px; letter-spacing:.16em; font-weight:700;
    color:#b9cbff; text-transform:uppercase; }
.hero h1 { font-size:clamp(38px,6vw,64px); line-height:1.05;
    letter-spacing:-.04em; margin:16px 0; max-width:780px; color:white; }
.hero p { font-size:18px; line-height:1.6; color:#dce6ff; max-width:680px; margin:0; }
.stats { display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin-top:28px; }
.stat,.portfolio-card,.principle {
    background:white; border:1px solid var(--line); border-radius:16px;
    padding:20px; box-shadow:0 8px 25px #1b2d4e0a;
}
.stat b { display:block; font-size:25px; color:#17243b; }
.stat span,.muted { color:var(--muted); font-size:13px; }
.section-title { font-size:27px; letter-spacing:-.03em; margin:42px 0 8px; color:#17243b; }
.intro { color:var(--muted); margin:0 0 20px; }
.project-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:18px; }
.portfolio-card { padding:24px; display:flex; flex-direction:column; min-height:245px; }
.num { font-size:12px; color:var(--blue); font-weight:800; letter-spacing:.12em; }
.portfolio-card h3 { font-size:22px; margin:12px 0 8px; color:#17243b; }
.portfolio-card p { color:var(--muted); line-height:1.55; margin:0 0 15px; }
.tag { font-size:12px; background:#edf2ff; color:#3152bd; border-radius:30px;
    padding:7px 10px; display:inline-block; align-self:flex-start; }
.principles { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px; }
.principle h3 { margin:0 0 7px; font-size:18px; color:#17243b; }
.principle p { margin:0; color:var(--muted); line-height:1.55; }
.doc-links { color:var(--blue); font-weight:650; line-height:2; }
.footer { background:#101d36; color:#cbd5e1; padding:25px max(6vw,24px);
    margin:0 calc((1120px - 100vw)/2); font-size:13px; }
@media(max-width:700px) {
 .project-grid,.principles,.stats { grid-template-columns:1fr; }
 .hero { margin-top:38px; }
 .hero-nav { gap:12px; flex-wrap:wrap; }
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<header class="hero-shell">
  <nav class="hero-nav"><strong>AI PROJECT PORTFOLIO</strong><span>Applied AI · Python · Streamlit</span></nav>
  <div class="hero">
    <div class="eyebrow">Four practical AI-agent exercises</div>
    <h1>Building useful AI, with evidence and responsibility.</h1>
    <p>A portfolio of four working projects covering grounded question answering, review analysis, research synthesis and workflow automation.</p>
  </div>
</header>
""", unsafe_allow_html=True)

st.markdown("""
<section class="stats">
  <div class="stat"><b>04</b><span>Independent projects</span></div>
  <div class="stat"><b>20</b><span>Evaluation rows prepared per project</span></div>
  <div class="stat"><b>Human-led</b><span>Review and verification approach</span></div>
</section>
<h2 class="section-title">Projects</h2>
<p class="intro">Presented in the same order as the KJSIT session exercises.</p>
<section class="project-grid">
  <article class="portfolio-card"><span class="num">01 / GROUNDING &amp; RETRIEVAL</span><h3>Campus FAQ Agent</h3><p>A student help assistant that answers from a defined department FAQ and says when the supplied evidence is insufficient.</p><span class="tag">Grounding · Retrieval · Refusal</span></article>
  <article class="portfolio-card"><span class="num">02 / PROMPT DESIGN &amp; EVALUATION</span><h3>Review Summariser</h3><p>Groups customer feedback into themes and drafts insights, with human approval before any response is published.</p><span class="tag">Prompting · Evaluation · Human review</span></article>
  <article class="portfolio-card"><span class="num">03 / SOURCE DISCIPLINE</span><h3>Research Brief Generator</h3><p>Builds a structured research brief from supplied evidence, keeping citations and fact-checking central.</p><span class="tag">Evidence · Citations · Fact-checking</span></article>
  <article class="portfolio-card"><span class="num">04 / TOOL USE &amp; ERROR HANDLING</span><h3>Workflow Automation</h3><p>Checks spreadsheet records, flags exceptions and prepares a structured operational status note.</p><span class="tag">Automation · Structured output · Exceptions</span></article>
</section>
<h2 class="section-title">What this portfolio demonstrates</h2>
<p class="intro">The four standards expected of a strong student portfolio.</p>
<section class="principles">
  <div class="principle"><h3>01 · Short project write-ups</h3><p>Problem, approach, failures, measurement, limitations and next steps for each project.</p></div>
  <div class="principle"><h3>02 · Evidence of checking</h3><p>Evaluation sheets are provided for recording 20 test cases per project. Results must be run and entered honestly.</p></div>
  <div class="principle"><h3>03 · Responsible use</h3><p>No personal data in prompts, sources cited, and a human approval step before outputs are published or acted upon.</p></div>
  <div class="principle"><h3>04 · Clear communication</h3><p>A two-minute plain-English demo outline is provided for each project.</p></div>
</section>
<h2 class="section-title">Documentation</h2>
<p class="intro doc-links">Responsible-use statement&nbsp; · &nbsp;Evaluation sheets&nbsp; · &nbsp;Project write-ups&nbsp; · &nbsp;Demo outlines</p>
""", unsafe_allow_html=True)

st.markdown("""
<footer class="footer">AI Project Portfolio · Built with Python and Streamlit project apps · Verify all outputs before relying on them.</footer>
""", unsafe_allow_html=True)
