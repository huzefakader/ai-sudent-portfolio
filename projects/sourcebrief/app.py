import pandas as pd
import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
from urllib.parse import urlparse
from datetime import date

st.set_page_config(page_title="SourceBrief | Research Studio", page_icon="📚", layout="wide")

load_dotenv()
def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

def generate_ai_analysis(topic, purpose, evidence):
    client = get_gemini_client()
    if client is None:
        return None, "Gemini API key not found. Add GEMINI_API_KEY to your .env file."
    evidence_lines = []
    for i, (_, row) in enumerate(evidence.iterrows(), 1):
        evidence_lines.append(
            f"[{i}] Claim: {row.get('claim','')}\\n"
            f"Figure: {row.get('figure','')}\\n"
            f"Source: {row.get('source_title','')} ({row.get('url','')})\\n"
            f"Supporting excerpt: {row.get('excerpt','')}"
        )
    prompt = f"""
You are a careful market research analyst. Draft a concise market brief using ONLY the supplied evidence.
Do not invent facts, statistics, dates, sources, or causal explanations. If evidence is insufficient, explicitly say so.
Every factual claim must include its source marker, such as [1] or [2]. Keep interpretation separate from reported facts.
Do not imply you independently verified the URLs. Do not add unsupported market background.

Topic: {topic}
Research question: {purpose}

Evidence:
{chr(10).join(evidence_lines)}

Write:
1. Executive summary (2-3 sentences)
2. Key findings (cite each claim with [n])
3. Trends, opportunities, and risks (only if supported; otherwise state evidence gap)
4. Implications for decision-makers
5. Limitations and unanswered questions

Use concise professional language. Preserve units, years, geography, and qualifiers exactly as provided.
"""
    try:
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt
        )
        return response.text, None
    except Exception as exc:
        return None, f"Gemini request failed: {exc}"


# ---------- Visual system ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:linear-gradient(180deg,#f5f7fc 0%,#fbfcff 55%,#f4f7fb 100%);}
.block-container {max-width:1250px;padding-top:1.4rem;padding-bottom:3rem;}
[data-testid="stSidebar"] {background:#111d35;}
[data-testid="stSidebar"] * {color:#eaf0ff;}
[data-testid="stSidebar"] .stButton button {background:#243657;border:1px solid #3c5278;color:white;}
.hero {padding:1.8rem 2rem;border-radius:22px;background:linear-gradient(115deg,#111d35 0%,#1f3e70 58%,#3265a8 100%);color:white;box-shadow:0 14px 35px #203b651c;margin-bottom:1.3rem;position:relative;overflow:hidden;}
.hero:after {content:"";position:absolute;width:260px;height:260px;border-radius:50%;background:#ffffff10;right:-60px;top:-100px;}
.hero h1 {font-family:Manrope,sans-serif;color:white;font-size:2.25rem;letter-spacing:-1px;margin:0;}
.hero p {color:#dce8ff;margin:.45rem 0 0;font-size:1.02rem;}
.eyebrow {font-size:.72rem;letter-spacing:2px;text-transform:uppercase;color:#a9c8ff;font-weight:700;margin-bottom:.45rem;}
.section-kicker {color:#5273a8;font-weight:700;font-size:.76rem;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:.25rem;}
.panel {background:white;border:1px solid #e5eaf3;border-radius:17px;padding:1rem 1.15rem;box-shadow:0 5px 18px #172b4d08;}
.metric {background:white;border:1px solid #e5eaf3;border-radius:15px;padding:1rem 1.1rem;box-shadow:0 5px 18px #172b4d08;}
.metric-label {font-size:.78rem;color:#65748b;font-weight:600;}
.metric-value {font-family:Manrope,sans-serif;font-size:1.8rem;font-weight:800;color:#172b4d;line-height:1.3;}
.metric-note {font-size:.75rem;color:#7c8ba1;}
div.stButton > button[kind="primary"] {background:linear-gradient(100deg,#2457a7,#397bd0);border:0;border-radius:11px;padding:.65rem 1rem;font-weight:700;}
div.stButton > button {border-radius:10px;}
div[data-testid="stDataEditor"] {border:1px solid #e4eaf3;border-radius:12px;overflow:hidden;}
div[data-testid="stTabs"] button {font-weight:700;}
.small-note {color:#728097;font-size:.82rem;}
.status-pill {display:inline-block;padding:4px 10px;border-radius:30px;background:#eaf2ff;color:#2457a7;font-size:.75rem;font-weight:700;}
hr {border-color:#e8edf5;}
</style>
<div class="hero">
  <div class="eyebrow">Research workspace · Evidence first</div>
  <h1>📚 SourceBrief Studio</h1>
  <p>Turn sourced research into a sharp market brief — with every claim traceable to evidence.</p>
</div>
""", unsafe_allow_html=True)

# ---------- State and helpers ----------
def blank_evidence():
    return pd.DataFrame(columns=["claim","figure","source_title","url","excerpt","checked"])

def valid_url(value):
    try:
        p=urlparse(str(value).strip())
        return p.scheme in ("http","https") and bool(p.netloc)
    except Exception:
        return False

if "evidence" not in st.session_state:
    try:
        st.session_state.evidence=pd.read_csv("data/sample_evidence.csv")
    except Exception:
        st.session_state.evidence=blank_evidence()
if "brief_ready" not in st.session_state:
    st.session_state.brief_ready=False

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## SOURCEBRIEF")
    st.caption("MARKET RESEARCH WORKSPACE")
    st.divider()
    st.markdown("### Your workflow")
    steps=["Define the research question","Collect evidence","Verify every source","Build & export the brief"]
    for i,label in enumerate(steps,1):
        st.markdown(f"**{i:02d}**  {label}")
    st.divider()
    st.markdown("### Research quality")
    evidence=st.session_state.evidence.fillna("")
    populated=evidence[evidence["claim"].astype(str).str.strip().ne("")]
    total=len(populated)
    checked=sum(bool(x) for x in populated.get("checked",[]))
    progress=checked/total if total else 0
    st.progress(progress, text=f"{checked} of {total} sources checked")
    st.caption("A checked box is your confirmation that you opened and reviewed the source.")
    st.divider()
    if st.button("↻ Reset workspace",use_container_width=True):
        st.session_state.evidence=blank_evidence()
        st.session_state.brief_ready=False
        st.rerun()
    st.caption("No sources are fetched automatically. You control the evidence.")

# ---------- Project details ----------
st.markdown('<div class="section-kicker">01 / Set the direction</div>',unsafe_allow_html=True)
st.subheader("What are you researching?")
a,b=st.columns([1.2,1])
with a:
    topic=st.text_input("Market or topic", "Indian quick-service restaurant market", help="Keep the topic focused and specific.")
with b:
    researcher=st.text_input("Prepared by", "Student researcher")
purpose=st.text_area("Research question", "What are the market's key trends, opportunities, and risks?",height=78)

# Live dashboard metrics
df=st.session_state.evidence.fillna("")
active=df[df["claim"].astype(str).str.strip().ne("")]
n=len(active)
n_checked=sum(bool(x) for x in active.get("checked",[]))
n_cited=sum(valid_url(x) for x in active.get("url",[]))
n_figures=sum(str(x).strip() not in ("","nan","None") for x in active.get("figure",[]))
m1,m2,m3,m4=st.columns(4)
for col,label,value,note in [
    (m1,"Evidence items",n,"Claims and findings"),
    (m2,"Sources linked",n_cited,"Valid web addresses"),
    (m3,"Figures recorded",n_figures,"Numbers with units / years"),
    (m4,"Sources reviewed",n_checked,"Human-verified sources")]:
    with col:
        st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',unsafe_allow_html=True)

st.write("")
tab_collect,tab_review,tab_brief,tab_ai=st.tabs(["✍️  Build evidence","🔎  Quality check","📄  Brief preview","✨  Gemini AI analysis"])

with tab_collect:
    st.markdown('<div class="section-kicker">02 / Build your evidence base</div>',unsafe_allow_html=True)
    st.subheader("Evidence register")
    st.write("Add one finding per row. Attach the source and the excerpt that supports it.")
    with st.expander("＋ Add a new finding",expanded=False):
        with st.form("add_finding",clear_on_submit=True):
            claim=st.text_area("Finding / claim",placeholder="What did the source establish?")
            x1,x2=st.columns(2)
            with x1: figure=st.text_input("Figure (include unit and year)",placeholder="e.g. 8.4% in 2025")
            with x2: source_title=st.text_input("Source title",placeholder="Report, article, dataset...")
            url=st.text_input("Direct source URL",placeholder="https://...")
            excerpt=st.text_area("Supporting excerpt or evidence",placeholder="Paste a short relevant excerpt or careful paraphrase.")
            submitted=st.form_submit_button("＋ Add to evidence register",type="primary",use_container_width=True)
            if submitted:
                if not claim.strip() or not source_title.strip() or not excerpt.strip() or not valid_url(url):
                    st.error("Add a finding, source title, supporting excerpt, and a valid http(s) URL.")
                else:
                    new=pd.DataFrame([{"claim":claim.strip(),"figure":figure.strip(),"source_title":source_title.strip(),"url":url.strip(),"excerpt":excerpt.strip(),"checked":False}])
                    st.session_state.evidence=pd.concat([st.session_state.evidence,new],ignore_index=True)
                    st.session_state.brief_ready=False
                    st.success("Finding added. Open the source and mark it checked in the table when verified.")
                    st.rerun()
    st.markdown("**Edit evidence directly**")
    edited=st.data_editor(st.session_state.evidence,num_rows="dynamic",use_container_width=True,
        hide_index=True,
        column_config={
          "claim":st.column_config.TextColumn("Finding / claim",width="large",help="One evidence-backed point per row"),
          "figure":st.column_config.TextColumn("Figure · unit · year",width="medium"),
          "source_title":st.column_config.TextColumn("Source title",width="medium"),
          "url":st.column_config.LinkColumn("Open source URL",help="Use the direct page or report URL"),
          "excerpt":st.column_config.TextColumn("Supporting excerpt",width="large"),
          "checked":st.column_config.CheckboxColumn("Verified by me",help="Tick only after opening and checking the source")
        })
    if not edited.equals(st.session_state.evidence):
        st.session_state.evidence=edited
        st.session_state.brief_ready=False
    st.caption("Tip: use official statistics, regulators, company filings, reputable industry reports, and peer-reviewed research.")

with tab_review:
    st.markdown('<div class="section-kicker">03 / Check source discipline</div>',unsafe_allow_html=True)
    st.subheader("Evidence quality control")
    review=st.session_state.evidence.fillna("")
    review=review[review["claim"].astype(str).str.strip().ne("")]
    if review.empty:
        st.info("Add your first finding in the Build evidence tab.")
    else:
        for idx,row in review.iterrows():
            issues=[]
            if not valid_url(row.get("url","")): issues.append("Missing or invalid URL")
            if not str(row.get("source_title","")).strip(): issues.append("Missing source title")
            if not str(row.get("excerpt","")).strip(): issues.append("Missing supporting excerpt")
            if not bool(row.get("checked",False)): issues.append("Source not marked as reviewed")
            with st.container(border=True):
                left,right=st.columns([4,1])
                left.markdown(f"**{row['claim']}**")
                left.caption(f"{row.get('source_title','')} · {row.get('figure','')}")
                if issues:
                    right.warning(f"{len(issues)} check(s) pending")
                    st.caption(" · ".join(issues))
                else:
                    right.success("Evidence complete")
                    st.caption("Source URL, title, excerpt, and review status are present.")
        complete=sum(
            valid_url(r.get("url","")) and bool(str(r.get("source_title","")).strip())
            and bool(str(r.get("excerpt","")).strip()) and bool(r.get("checked",False))
            for _,r in review.iterrows()
        )
        st.metric("Evidence completeness",f"{complete}/{len(review)}")
        st.progress(complete/len(review))

with tab_brief:
    st.markdown('<div class="section-kicker">04 / Turn evidence into a brief</div>',unsafe_allow_html=True)
    st.subheader("One-page market brief")
    st.write("The preview is built from the evidence you entered. No figures or sources are invented.")
    if st.button("Generate / refresh brief",type="primary",use_container_width=True):
        st.session_state.brief_ready=True
    if st.session_state.brief_ready:
        data=st.session_state.evidence.fillna("")
        data=data[data["claim"].astype(str).str.strip().ne("")]
        problems=[]
        for ix,row in data.iterrows():
            if not valid_url(row.get("url","")): problems.append(f"Finding {ix+1}: valid source URL required.")
            if not str(row.get("source_title","")).strip(): problems.append(f"Finding {ix+1}: source title required.")
            if not str(row.get("excerpt","")).strip(): problems.append(f"Finding {ix+1}: supporting excerpt required.")
            if not bool(row.get("checked",False)): problems.append(f"Finding {ix+1}: source must be reviewed and checked.")
        if data.empty: problems.append("Add at least one finding.")
        if problems:
            st.error("The brief is not ready. Resolve these evidence checks:")
            for p in problems: st.write("• "+p)
        else:
            lines=[f"# {topic}: Market Brief",f"*Prepared by {researcher} · {date.today().isoformat()}*","",f"**Research question:** {purpose}","","## Key findings"]
            for i,(_,r) in enumerate(data.iterrows(),1):
                figure=f" **{r['figure']}**" if str(r["figure"]).strip() else ""
                lines.append(f"{i}. {r['claim']}{figure} ([{r['source_title']}]({r['url']})).")
            lines += ["","## Evidence notes"]
            for i,(_,r) in enumerate(data.iterrows(),1):
                lines += [f"**[{i}] {r['source_title']}** — {r['excerpt']}",""]
            lines += ["## Implications","Based on the findings above, identify the opportunities, risks, and information gaps. Keep interpretation separate from source-backed facts.","","## Limitations","This brief reflects only the sources entered in the evidence register. Check publication dates, definitions, geography, sample sizes, units, and comparability before drawing conclusions."]
            md="\n".join(lines)
            st.success(f"Brief generated from {len(data)} reviewed evidence items.")
            st.markdown(md)
            d1,d2=st.columns(2)
            with d1: st.download_button("⬇ Download market brief",md.encode("utf-8"),"market_brief.md","text/markdown",use_container_width=True)
            with d2: st.download_button("⬇ Download evidence register",data.to_csv(index=False).encode("utf-8"),"evidence_register.csv","text/csv",use_container_width=True)


with tab_ai:
    st.markdown('<div class="section-kicker">05 / AI-assisted synthesis</div>',unsafe_allow_html=True)
    st.subheader("Generate an evidence-grounded analysis with Gemini")
    st.write("Gemini will use only the claims and excerpts in your evidence register. It will cite each finding using the evidence numbers shown in the register.")
    st.warning("AI output can still contain errors. Check every citation against the original source before submitting.")
    current=st.session_state.evidence.fillna("")
    current=current[current["claim"].astype(str).str.strip().ne("")]
    api_present=bool(os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY",""))
    if not api_present:
        st.info("Add your Gemini API key to a local .env file, then restart Streamlit.")
    if st.button("✨ Generate AI market analysis",type="primary",use_container_width=True,disabled=(len(current)==0)):
        if not api_present:
            st.error("Gemini API key not found. Follow the setup steps in README.md.")
        else:
            with st.spinner("Gemini is analyzing your evidence..."):
                answer,error=generate_ai_analysis(topic,purpose,current)
                if error: st.error(error)
                else:
                    st.session_state["gemini_analysis"]=answer
                    st.success("Draft generated. Verify the numbered citations before using it.")
    if st.session_state.get("gemini_analysis"):
        st.markdown(st.session_state["gemini_analysis"])
        st.download_button("⬇ Download AI analysis",st.session_state["gemini_analysis"].encode("utf-8"),"gemini_market_analysis.md","text/markdown",use_container_width=True)

st.divider()
st.markdown('<p class="small-note">SourceBrief Studio · Research support, not automated fact-checking. Researchers remain responsible for source quality, interpretation, and final claims.</p>',unsafe_allow_html=True)
