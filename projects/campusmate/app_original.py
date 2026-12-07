import streamlit as st
from retriever import load_passages, find_answer

st.set_page_config(
    page_title="CampusMate | Student Help Desk",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Visual theme ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

    :root {
        --ink: #17243b;
        --muted: #66758b;
        --blue: #315ee8;
        --pale: #f3f6fc;
        --line: #e5eaf3;
    }
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background:
            radial-gradient(circle at 85% 3%, rgba(92, 133, 255, .10), transparent 26rem),
            #f5f7fb;
        color: var(--ink);
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] {
        background: #17243b;
        border-right: 1px solid rgba(255,255,255,.08);
    }
    [data-testid="stSidebar"] * { color: #e9efff !important; }
    [data-testid="stSidebar"] .stAlert {
        background: rgba(255,255,255,.09);
        border: 1px solid rgba(255,255,255,.15);
    }
    .block-container {
        max-width: 1200px;
        padding-top: 2.2rem;
        padding-bottom: 3rem;
    }
    .brandline {
        display: flex; align-items: center; gap: 10px;
        color: #315ee8; font-size: .78rem; font-weight: 700;
        letter-spacing: .13em; text-transform: uppercase;
        margin-bottom: 1rem;
    }
    .brandmark {
        display: inline-flex; align-items: center; justify-content: center;
        width: 34px; height: 34px; border-radius: 11px;
        background: #e8eeff; font-size: 18px;
    }
    .hero {
        background: linear-gradient(118deg, #17243b 0%, #263f70 66%, #315ee8 120%);
        border-radius: 24px;
        padding: 2.1rem 2.3rem;
        color: white;
        box-shadow: 0 18px 45px rgba(31, 52, 91, .16);
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
    }
    .hero:after {
        content: "✳";
        position: absolute; right: 3rem; top: -2.8rem;
        font-size: 13rem; line-height: 1;
        color: rgba(255,255,255,.06);
    }
    .hero-kicker {
        color: #b9cbff; font-size: .76rem; font-weight: 700;
        letter-spacing: .16em; text-transform: uppercase;
        margin-bottom: .65rem;
    }
    .hero h1 {
        font-family: 'Manrope', sans-serif;
        color: white; font-size: clamp(2rem, 4vw, 3.1rem);
        letter-spacing: -.045em; line-height: 1.12;
        margin: 0 0 .65rem 0;
    }
    .hero p {
        color: #d9e3fb; font-size: 1rem;
        max-width: 620px; margin: 0;
    }
    .section-label {
        color: #74839a; font-size: .72rem; font-weight: 700;
        letter-spacing: .13em; text-transform: uppercase;
        margin: .35rem 0 .75rem 0;
    }
    .panel {
        background: white; border: 1px solid var(--line);
        border-radius: 19px; padding: 1.35rem 1.45rem;
        box-shadow: 0 8px 25px rgba(27, 45, 78, .045);
        min-height: 210px;
    }
    .panel h3 {
        font-family: 'Manrope', sans-serif; color: #17243b;
        font-size: 1.08rem; margin: 0 0 .45rem 0;
    }
    .panel p { color: #66758b; font-size: .91rem; }
    .mini-tag {
        display: inline-block; border-radius: 99px;
        padding: .28rem .65rem; background: #edf2ff;
        color: #315ee8; font-size: .72rem; font-weight: 700;
        margin-bottom: .75rem;
    }
    .stTextInput label {
        color: #253550 !important; font-weight: 700 !important;
    }
    .stTextInput input {
        border-radius: 12px !important;
        border: 1px solid #dce3ef !important;
        min-height: 3rem;
        background: #fbfcff !important;
    }
    .stButton > button, .stFormSubmitButton > button {
        border-radius: 11px;
        border: 0;
        background: #315ee8;
        color: white;
        font-weight: 700;
        min-height: 2.8rem;
        padding: 0 1.3rem;
        box-shadow: 0 7px 16px rgba(49,94,232,.18);
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover {
        background: #244bc5; color: white; border: 0;
    }
    div[data-testid="stAlert"] { border-radius: 13px; }
    .answer-card {
        background: #f0f5ff; border: 1px solid #d9e5ff;
        border-left: 4px solid #315ee8; border-radius: 14px;
        padding: 1.15rem 1.25rem; color: #203451;
        line-height: 1.65; margin: .75rem 0;
    }
    .source-line { color: #718098; font-size: .8rem; margin-top: .65rem; }
    .footer {
        border-top: 1px solid #e3e8f1; margin-top: 2rem;
        padding-top: 1rem; color: #8290a4; font-size: .78rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(
        """
        <div style="padding: .4rem 0 1.4rem 0;">
          <div style="font-size:2rem;">🎓</div>
          <div style="font-family:Manrope,sans-serif;font-size:1.25rem;font-weight:800;">
            CampusMate
          </div>
          <div style="font-size:.78rem;opacity:.72;">STUDENT INFORMATION DESK</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown("**ABOUT THE ASSISTANT**")
    st.write(
        "CampusMate searches the department FAQ passages and responds only "
        "when it finds a sufficiently relevant match."
    )
    st.markdown("**HOW TO UPDATE CONTENT**")
    st.write("Edit `data/department_faq.txt`, save the file, and restart the app.")
    st.markdown("---")
    st.caption("DEMO ENVIRONMENT")
    st.warning(
        "The included FAQ is demo content, not official KJSIT policy. "
        "Replace it with approved department information before sharing."
    )

# ---------- Page header ----------
st.markdown(
    """
    <div class="brandline"><span class="brandmark">✦</span> CAMPUS SUPPORT • AI ASSISTANT</div>
    <div class="hero">
      <div class="hero-kicker">Your campus, made simpler</div>
      <h1>What would you like<br>to know today?</h1>
      <p>Ask a department question and get an answer grounded in the available FAQ.
      If the information is not there, CampusMate will say so.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

passages = load_passages()
if not passages:
    st.error("No FAQ passages found. Add content to data/department_faq.txt.")
    st.stop()

left, right = st.columns([1.65, 1], gap="large")

with left:
    st.markdown('<div class="section-label">01 / ASK YOUR QUESTION</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="panel">
          <span class="mini-tag">DEPARTMENT FAQ ASSISTANT</span>
          <h3>Ask CampusMate</h3>
          <p>Be as specific as you can. The assistant checks the available department
          information before responding.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.form("campus_question_form", clear_on_submit=False):
        question = st.text_input(
            "Your question",
            placeholder="e.g. Where can students find the academic calendar?",
            label_visibility="visible",
        )
        submitted = st.form_submit_button("Search the FAQ  →", use_container_width=True)

    if submitted:
        if not question.strip():
            st.info("Type a question first, then search the FAQ.")
        else:
            result = find_answer(question, passages)
            st.session_state["campus_last_question"] = question
            st.session_state["campus_last_result"] = result

    if "campus_last_result" in st.session_state:
        result = st.session_state["campus_last_result"]
        st.markdown('<div class="section-label">02 / RESPONSE</div>', unsafe_allow_html=True)
        if result["found"]:
            st.success("A relevant answer was found in the department document.")
            st.markdown(
                f'<div class="answer-card">{result["answer"]}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="source-line">SOURCE: {result["source"]} &nbsp; • &nbsp; '
                f'MATCH SCORE: {result["score"]:.2f}</div>',
                unsafe_allow_html=True,
            )
            with st.expander("View the retrieved FAQ passage"):
                st.write(result["passage"])
        else:
            st.warning("I couldn't verify an answer from the available department documents.")
            st.caption(
                "No sufficiently relevant passage was found. Please contact the department office."
            )

with right:
    st.markdown('<div class="section-label">QUICK GUIDE</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="panel">
          <span class="mini-tag">HOW IT WORKS</span>
          <h3>Answers with a source</h3>
          <p style="margin-bottom:1.1rem;">A simple, document-grounded process keeps responses
          tied to the information provided.</p>
          <div style="display:flex;gap:12px;margin:1rem 0;">
            <div style="background:#edf2ff;border-radius:10px;width:36px;height:36px;
                        display:flex;align-items:center;justify-content:center;">⌕</div>
            <div><b style="color:#243550;">Ask</b><br><span style="color:#718098;font-size:.84rem;">
            Enter a campus or department question.</span></div>
          </div>
          <div style="display:flex;gap:12px;margin:1rem 0;">
            <div style="background:#edf2ff;border-radius:10px;width:36px;height:36px;
                        display:flex;align-items:center;justify-content:center;">▤</div>
            <div><b style="color:#243550;">Retrieve</b><br><span style="color:#718098;font-size:.84rem;">
            Relevant FAQ content is searched.</span></div>
          </div>
          <div style="display:flex;gap:12px;margin:1rem 0;">
            <div style="background:#edf2ff;border-radius:10px;width:36px;height:36px;
                        display:flex;align-items:center;justify-content:center;">✓</div>
            <div><b style="color:#243550;">Verify</b><br><span style="color:#718098;font-size:.84rem;">
            An answer or a clear refusal is shown.</span></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="panel" style="min-height:0;">
          <span class="mini-tag">TRY ASKING</span>
          <h3>Example questions</h3>
          <p style="margin-bottom:.35rem;">• Where can I find the academic calendar?</p>
          <p style="margin-bottom:.35rem;">• Who should I contact about my timetable?</p>
          <p style="margin-bottom:0;">• Where are department notices shared?</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="footer">
      CAMPUSMATE AI &nbsp; • &nbsp; Document-grounded demo
      <span style="float:right;">Verify important information with the department.</span>
    </div>
    """,
    unsafe_allow_html=True,
)
