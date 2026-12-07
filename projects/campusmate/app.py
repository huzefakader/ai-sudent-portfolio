import streamlit as st
from retriever import load_passages, find_answer

st.set_page_config(page_title="CampusMate | Student Help Desk", page_icon="🎓", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
.stApp{background:#f4f7fc;color:#17243b}
.block-container{max-width:1180px;padding-top:1.4rem;padding-bottom:3rem}
[data-testid="stSidebar"]{background:#14233e}
[data-testid="stSidebar"] *{color:#edf2ff}
.hero{padding:2.2rem 2.4rem;border-radius:24px;background:linear-gradient(115deg,#14233e,#294b86 70%,#315ee8);color:white;margin-bottom:1.5rem;box-shadow:0 16px 40px #14233e20}
.kicker{color:#c2d2ff;font-size:.75rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase}
.hero h1{font-family:Manrope,sans-serif;color:white;font-size:clamp(2.1rem,4vw,3.2rem);margin:.55rem 0}
.hero p{color:#e0e9ff;max-width:720px;font-size:1.02rem;margin:0}
.section-kicker{font-size:.72rem;font-weight:800;letter-spacing:.14em;color:#71809a;text-transform:uppercase;margin:1rem 0 .65rem}
.panel{background:white;border:1px solid #e3eaf4;border-radius:18px;padding:1.2rem 1.35rem;box-shadow:0 8px 25px #1b2d4e09}
.panel h3{color:#1b2c49;margin:.2rem 0 .45rem;font-size:1.08rem}
.panel p{color:#66758b}
div.stButton>button,div.stFormSubmitButton>button{background:#315ee8;color:white;border:0;border-radius:11px;font-weight:700;min-height:2.7rem}
div.stButton>button:hover,div.stFormSubmitButton>button:hover{background:#244bc5;color:white;border:0}
.stTextInput input{border-radius:11px;min-height:2.9rem}
.answer{background:#eff5ff;border:1px solid #d8e5ff;border-left:4px solid #315ee8;border-radius:14px;padding:1rem 1.2rem;line-height:1.65;color:#203451}
.metric{background:#fff;border:1px solid #e3eaf4;border-radius:14px;padding:14px 16px}
.metric b{font-size:1.3rem;color:#1b2c49;display:block}
.metric span{font-size:.76rem;color:#71809a}
div[data-testid="stTabs"] button{font-weight:700}
.footer{border-top:1px solid #e2e8f2;margin-top:2rem;padding-top:1rem;color:#7b899e;font-size:.78rem}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🎓 CampusMate")
    st.caption("STUDENT INFORMATION DESK")
    st.markdown("---")
    st.markdown("### What you can do")
    st.write("• Ask a campus question")
    st.write("• Try suggested questions")
    st.write("• Browse the available FAQ")
    st.write("• Inspect the source passage")
    st.markdown("---")
    st.warning("Demo FAQ content is not official KJSIT policy. Verify important details with the department.")
    st.caption("Avoid entering personal or confidential student information.")

st.markdown("""
<div class="hero">
 <div class="kicker">Campus support · AI assistant</div>
 <h1>Your campus, made simpler.</h1>
 <p>Get help with common department questions. CampusMate searches the supplied FAQ, shows its source, and refuses to guess when the information is not available.</p>
</div>
""", unsafe_allow_html=True)

passages = load_passages()
if not passages:
    st.error("No FAQ passages were found. Check that department_faq.txt is present in the CampusMate project folder.")
    st.stop()

# Read optional category metadata from the FAQ passage headings.
def passage_category(p):
    for line in p.splitlines():
        if line.lower().startswith("category:"):
            return line.split(":", 1)[1].strip()
    return "General"

def passage_question(p):
    for line in p.splitlines():
        if line.lower().startswith("question:"):
            return line.split(":", 1)[1].strip()
    return p.splitlines()[0][:90] if p.splitlines() else "FAQ entry"

categories = sorted({passage_category(p) for p in passages})
suggestions = []
for p in passages:
    q = passage_question(p)
    if q and q not in suggestions:
        suggestions.append(q)
suggestions = suggestions[:6]

if "campus_answer" not in st.session_state:
    st.session_state.campus_answer = None
if "campus_query" not in st.session_state:
    st.session_state.campus_query = ""

def ask(question):
    st.session_state.campus_query = question
    st.session_state.campus_answer = find_answer(question, passages)

st.markdown('<div class="section-kicker">Quick start</div>', unsafe_allow_html=True)
st.markdown("Choose a suggested question or type your own.")
cols = st.columns(3)
for i, q in enumerate(suggestions):
    with cols[i % 3]:
        if st.button("💬 " + q, key=f"suggest_{i}", use_container_width=True):
            ask(q)

tab_ask, tab_browse, tab_how = st.tabs(["💬 Ask CampusMate", "📚 Browse FAQ", "⚙️ How it works"])

with tab_ask:
    left, right = st.columns([1.55, 1], gap="large")
    with left:
        st.markdown('<div class="section-kicker">Ask a question</div>', unsafe_allow_html=True)
        with st.form("campus_question_form"):
            question = st.text_input("Your question", value=st.session_state.campus_query, placeholder="e.g. Where can I find the academic calendar?")
            submitted = st.form_submit_button("Search department FAQ  →", use_container_width=True)
        if submitted:
            if question.strip():
                ask(question.strip())
            else:
                st.info("Enter a question before searching.")
        if st.session_state.campus_answer is not None:
            result = st.session_state.campus_answer
            st.markdown('<div class="section-kicker">Your result</div>', unsafe_allow_html=True)
            if result.get("found"):
                st.success("A relevant FAQ passage was found.")
                st.markdown(f'<div class="answer">{result["answer"]}</div>', unsafe_allow_html=True)
                st.caption(f'Source: {result.get("source", "Department FAQ")} · Retrieval score: {result.get("score", 0):.2f}')
                with st.expander("🔎 See the retrieved source passage"):
                    st.write(result.get("passage", ""))
            else:
                st.warning("I couldn't verify an answer from the available FAQ.")
                st.write("CampusMate won't invent an answer. Please contact the department office to confirm.")
                if "score" in result:
                    st.caption(f'Best retrieval score: {result["score"]:.2f}')
        else:
            st.info("Your answer will appear here, along with the source passage when a match is found.")
    with right:
        st.markdown('<div class="section-kicker">At a glance</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric"><b>{len(passages)}</b><span>FAQ passages currently loaded</span></div>', unsafe_allow_html=True)
        st.markdown("")
        st.markdown('<div class="panel"><h3>How to get a useful answer</h3><p>Use specific terms such as the topic, office, document or process you are asking about.</p><p><b>Evidence first:</b> answers are retrieved from the FAQ, not invented from general knowledge.</p><p><b>Know the limit:</b> if a relevant passage is not found, CampusMate refuses to guess.</p></div>', unsafe_allow_html=True)

with tab_browse:
    st.markdown('<div class="section-kicker">Explore the available information</div>', unsafe_allow_html=True)
    selected = st.selectbox("Filter by category", ["All categories"] + categories)
    filtered = [p for p in passages if selected == "All categories" or passage_category(p) == selected]
    st.caption(f"{len(filtered)} FAQ entries shown")
    for idx, p in enumerate(filtered, 1):
        with st.expander(f"{idx:02d} · {passage_question(p)}"):
            st.write(p)

with tab_how:
    a, b, c = st.columns(3)
    with a:
        st.markdown('<div class="panel"><h3>1. Ask</h3><p>Enter a specific student or department question.</p></div>', unsafe_allow_html=True)
    with b:
        st.markdown('<div class="panel"><h3>2. Retrieve</h3><p>CampusMate ranks the supplied FAQ passages for relevance.</p></div>', unsafe_allow_html=True)
    with c:
        st.markdown('<div class="panel"><h3>3. Answer or refuse</h3><p>It answers from a matching passage or says the evidence is insufficient.</p></div>', unsafe_allow_html=True)
    st.warning("This is a demonstration system. The included FAQ is sample content and must be replaced with approved, current department information before real use.")

st.markdown('<div class="footer">CAMPUSMATE · Document-grounded student help desk · Verify important information with the department.</div>', unsafe_allow_html=True)
