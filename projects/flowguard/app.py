import os
import io
from datetime import datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai

st.set_page_config(
    page_title="FlowGuard | Spreadsheet Agent",
    page_icon="⚙️",
    layout="wide",
)

load_dotenv()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap');
:root { --ink:#17243b; --muted:#66758b; --line:#e4eaf2; --blue:#315cdb; --teal:#0f9f91; }
.stApp { background: radial-gradient(circle at 88% 2%, #e8f2ff 0, #f6f8fc 28%, #f6f8fc 70%); font-family:'DM Sans',sans-serif; }
.block-container { max-width:1260px; padding-top:1.35rem; padding-bottom:3rem; }
.hero { position:relative; overflow:hidden; padding:2rem 2.2rem; border-radius:24px; color:white;
 background:linear-gradient(118deg,#111d3b 0%,#203d70 52%,#167c83 100%); margin-bottom:1.35rem;
 box-shadow:0 16px 38px rgba(23,44,83,.18); }
.hero:after { content:""; position:absolute; width:270px; height:270px; border:1px solid rgba(255,255,255,.16);
 border-radius:50%; right:8%; top:-150px; box-shadow:0 0 0 28px rgba(255,255,255,.035),0 0 0 58px rgba(255,255,255,.025); }
.hero h1 { color:white; font-family:'Manrope',sans-serif; font-size:2.65rem; font-weight:800; margin:.2rem 0; letter-spacing:-.04em; }
.hero p { color:#d9e8ff; font-size:1.03rem; margin:.45rem 0 0; max-width:760px; }
.kicker { color:#66809e; font-size:.72rem; font-weight:800; letter-spacing:.16em; text-transform:uppercase; margin:1.2rem 0 .45rem; }
.panel { background:rgba(255,255,255,.9); padding:1.1rem 1.25rem; border:1px solid var(--line); border-radius:18px; box-shadow:0 7px 20px rgba(28,48,82,.045); }
.small { color:var(--muted); font-size:.88rem; }
div[data-testid="stMetric"] { background:white; border:1px solid var(--line); padding:1rem 1.1rem; border-radius:17px; box-shadow:0 5px 16px rgba(28,48,82,.04); }
div[data-testid="stMetricLabel"] { color:#65758d; font-weight:700; }
div[data-testid="stMetricValue"] { color:#17243b; font-family:'Manrope',sans-serif; }
.stButton > button, .stDownloadButton > button { border-radius:12px; font-weight:700; min-height:2.7rem; }
.stButton > button[kind="primary"] { background:linear-gradient(110deg,#315cdb,#167c91); border:0; }
.stTabs [data-baseweb="tab-list"] { gap:8px; background:#eaf0f8; padding:7px; border-radius:14px; }
.stTabs [data-baseweb="tab"] { border-radius:10px; padding:8px 15px; }
.stTabs [aria-selected="true"] { background:white; box-shadow:0 2px 8px rgba(25,45,80,.08); }
[data-testid="stFileUploader"] { background:white; padding:1rem; border:1px dashed #a9bad0; border-radius:16px; }
div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:14px; overflow:hidden; }
hr { border-color:#e5ebf3; }
</style>
""", unsafe_allow_html=True)

def gemini_client():
    key = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")
    return genai.Client(api_key=key) if key else None

def evaluate_rules(df, rules):
    flagged = pd.Series(False, index=df.index)
    reasons = {idx: [] for idx in df.index}
    for rule in rules:
        col, condition, value = rule["column"], rule["condition"], rule["value"]
        series = df[col]
        try:
            if condition == "Is blank":
                mask = series.isna() | series.astype(str).str.strip().eq("")
            elif condition == "Is not blank":
                mask = ~(series.isna() | series.astype(str).str.strip().eq(""))
            elif condition == "Equals":
                mask = series.astype(str).str.casefold().eq(str(value).casefold())
            elif condition == "Does not equal":
                mask = ~series.astype(str).str.casefold().eq(str(value).casefold())
            elif condition == "Contains":
                mask = series.astype(str).str.contains(str(value), case=False, na=False, regex=False)
            elif condition == "Greater than":
                mask = pd.to_numeric(series, errors="coerce") > float(value)
            elif condition == "Less than":
                mask = pd.to_numeric(series, errors="coerce") < float(value)
            elif condition == "Duplicate value":
                mask = series.notna() & series.duplicated(keep=False)
            else:
                continue
            mask = mask.fillna(False)
            flagged |= mask
            for idx in df.index[mask]:
                reasons[idx].append(f"{col}: {condition}" + (f" {value}" if value not in ("", None) else ""))
        except (ValueError, TypeError):
            continue
    out = df.copy()
    out["Exception"] = flagged.map({True: "Flagged", False: "Clear"})
    out["Exception reason"] = ["; ".join(reasons[idx]) for idx in out.index]
    return out

def build_status_note(results, source_name, rules, ai_enabled=False):
    flagged = results[results["Exception"] == "Flagged"]
    total = len(results)
    lines = [
        f"SPREADSHEET STATUS NOTE — {datetime.now().strftime('%d %B %Y %H:%M')}",
        f"Input file: {source_name}",
        f"Rows reviewed: {total}",
        f"Rows flagged: {len(flagged)}",
        f"Rows clear: {total - len(flagged)}",
        "",
        "RULES APPLIED:",
    ]
    for i, rule in enumerate(rules, 1):
        value = f" {rule['value']}" if rule["value"] not in ("", None) else ""
        lines.append(f"{i}. {rule['column']} — {rule['condition']}{value}")
    lines += ["", "FLAGGED ITEMS:"]
    if flagged.empty:
        lines.append("No rows matched the configured exception rules.")
    else:
        for n, (_, row) in enumerate(flagged.head(30).iterrows(), 1):
            fields = [f"{col}: {row[col]}" for col in results.columns if col not in ("Exception", "Exception reason")]
            lines.append(f"{n}. " + " | ".join(fields) + f" | Reason: {row['Exception reason']}")
        if len(flagged) > 30:
            lines.append(f"...and {len(flagged)-30} additional flagged rows. See the exported exception file.")
    lines += ["", "REVIEW STATUS: Draft for human review. No external action has been taken."]
    return "\n".join(lines)

def gemini_status_note(results, source_name, rules):
    client = gemini_client()
    if client is None:
        return None, "Gemini API key not found. Configure GEMINI_API_KEY in your .env file."
    flagged = results[results["Exception"] == "Flagged"].head(60)
    rule_text = "\n".join([f"- {r['column']}: {r['condition']} {r['value']}".strip() for r in rules])
    rows_text = flagged.drop(columns=[], errors="ignore").to_csv(index=False)
    prompt = f"""
You are a careful operations analyst writing a spreadsheet exception status note.
Use only the supplied spreadsheet summary and flagged rows. Do not invent causes, values,
owners, deadlines, or actions. Clearly separate observed facts from recommendations.
Do not claim you changed the source spreadsheet or contacted anyone.

Input file: {source_name}
Total rows reviewed: {len(results)}
Flagged rows: {(results['Exception'] == 'Flagged').sum()}
Rules applied:
{rule_text}

Flagged row data (CSV; may be truncated to 60 rows):
{rows_text[:18000]}

Write:
- A short status headline
- What was checked
- Main exceptions observed, grouped by pattern where possible
- Suggested next checks (label as suggestions, not completed actions)
- Any limitations
- A clear statement that this is a draft requiring human approval
Keep it concise and factual.
"""
    try:
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt,
        )
        return response.text, None
    except Exception as exc:
        return None, f"Gemini request failed: {exc}"

st.markdown("""
<div class="hero">
  <div class="kicker" style="color:#b9d7ef;margin-top:0">WORKFLOW INTELLIGENCE · GEMINI ENABLED</div>
  <h1>FlowGuard <span style="font-size:1.05rem;vertical-align:middle;background:rgba(255,255,255,.14);padding:.35rem .7rem;border-radius:999px;letter-spacing:0">AI OPS</span></h1>
  <p>Turn messy spreadsheets into clear actions. Detect exceptions, explore records and prepare a human-reviewed operations brief.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### ⚙️ FlowGuard workspace")
    configured = bool(os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", ""))
    st.caption("● Gemini connected" if configured else "○ Gemini key not configured")
    st.write("**Your workflow**")
    st.write("1. Upload a spreadsheet")
    st.write("2. Configure exception rules")
    st.write("3. Run checks")
    st.write("4. Review and export")
    st.divider()
    st.markdown("**Responsible use**")
    st.caption("The agent only analyzes the file you provide. It does not email, edit external systems, or publish results. A person reviews the output before action.")

st.markdown('<div class="kicker">01 / INPUT</div>', unsafe_allow_html=True)
uploaded = st.file_uploader("Upload a CSV or Excel spreadsheet", type=["csv", "xlsx", "xls"])
if uploaded is None:
    st.info("Upload a spreadsheet to begin, or use the included sample file `data/sample_operations.csv`.")
    if st.button("Load sample spreadsheet"):
        sample_path = os.path.join(os.path.dirname(__file__), "data", "sample_operations.csv")
        st.session_state["sample_df"] = pd.read_csv(sample_path)
        st.session_state["sample_name"] = "sample_operations.csv"
    if "sample_df" not in st.session_state:
        st.stop()
    df = st.session_state["sample_df"].copy()
    source_name = st.session_state["sample_name"]
else:
    try:
        if uploaded.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded)
        else:
            df = pd.read_excel(uploaded)
        source_name = uploaded.name
    except Exception as exc:
        st.error(f"Could not read the uploaded file: {exc}")
        st.stop()

if df.empty:
    st.warning("The uploaded spreadsheet has no data rows.")
    st.stop()
if len(df.columns) == 0:
    st.warning("No columns were found in this file.")
    st.stop()

df.columns = [str(c) for c in df.columns]
st.markdown('<div class="kicker">02 / DATA PREVIEW</div>', unsafe_allow_html=True)
m1, m2, m3 = st.columns(3)
m1.metric("Rows loaded", f"{len(df):,}")
m2.metric("Columns detected", len(df.columns))
m3.metric("Missing cells", f"{int(df.isna().sum().sum()):,}")
st.dataframe(df.head(12), use_container_width=True, hide_index=True)

st.markdown('<div class="kicker">03 / EXCEPTION RULES</div>', unsafe_allow_html=True)
st.write("Choose one or more checks. Rules are applied independently; a row is flagged if it matches at least one rule.")
if "rules" not in st.session_state:
    st.session_state.rules = []

with st.form("add_rule", clear_on_submit=True):
    c1, c2, c3 = st.columns([1.2, 1.2, 1.2])
    with c1:
        selected_col = st.selectbox("Column", list(df.columns))
    with c2:
        condition = st.selectbox("Condition", ["Is blank", "Is not blank", "Equals", "Does not equal", "Contains", "Greater than", "Less than", "Duplicate value"])
    with c3:
        rule_value = st.text_input("Value (if required)", placeholder="e.g. 100, Pending, Mumbai")
    add = st.form_submit_button("＋ Add exception rule", use_container_width=True)
    if add:
        if condition in ["Equals", "Does not equal", "Contains", "Greater than", "Less than"] and not rule_value.strip():
            st.error("Enter a value for this condition.")
        else:
            st.session_state.rules.append({"column": selected_col, "condition": condition, "value": rule_value.strip()})
            st.rerun()

st.markdown("**Quick-start rule presets**")
preset_cols = st.columns(3)
if preset_cols[0].button("＋ Find missing values", use_container_width=True):
    for col in df.columns:
        if df[col].isna().any() or df[col].astype(str).str.strip().eq("").any():
            st.session_state.rules.append({"column": col, "condition": "Is blank", "value": ""})
    st.rerun()
if preset_cols[1].button("＋ Find duplicates", use_container_width=True):
    for col in df.columns:
        if df[col].duplicated(keep=False).any():
            st.session_state.rules.append({"column": col, "condition": "Duplicate value", "value": ""})
    st.rerun()
if preset_cols[2].button("＋ Reset rules", use_container_width=True):
    st.session_state.rules = []
    st.session_state.pop("results", None)
    st.rerun()

if st.session_state.rules:
    for i, rule in enumerate(st.session_state.rules):
        a, b = st.columns([5, 1])
        a.write(f"**{i+1}. {rule['column']}** — {rule['condition']} {rule['value']}")
        if b.button("Remove", key=f"remove_{i}"):
            st.session_state.rules.pop(i)
            st.rerun()
    if st.button("Clear all rules"):
        st.session_state.rules = []
        st.rerun()
else:
    st.caption("No rules added yet. Example: choose `Amount` → `Greater than` → `50000`.")

st.markdown('<div class="kicker">04 / RUN WORKFLOW</div>', unsafe_allow_html=True)
progress = 1.0 if "results" in st.session_state else (0.65 if st.session_state.rules else 0.3)
st.progress(progress, text="Workflow ready for review" if "results" in st.session_state else ("Rules configured — ready to run" if st.session_state.rules else "Add at least one rule to enable the workflow"))
if st.button("▶ Run spreadsheet checks", type="primary", use_container_width=True, disabled=(len(st.session_state.rules) == 0)):
    st.session_state.results = evaluate_rules(df, st.session_state.rules)
    st.session_state.source_name = source_name
    st.session_state.note = build_status_note(st.session_state.results, source_name, st.session_state.rules)
    st.session_state.ai_note = None

if "results" in st.session_state:
    results = st.session_state.results.copy()
    flagged = results[results["Exception"] == "Flagged"]
    st.divider()
    st.markdown('<div class="kicker">05 / INTERACTIVE WORKSPACE</div>', unsafe_allow_html=True)
    a,b,c,d = st.columns(4)
    a.metric("Rows reviewed", f"{len(results):,}")
    b.metric("Exceptions flagged", f"{len(flagged):,}", delta=f"{len(flagged)/max(len(results),1):.0%} of rows", delta_color="inverse")
    c.metric("Clear rows", f"{len(results)-len(flagged):,}")
    d.metric("Rules applied", len(st.session_state.rules))

    overview_tab, records_tab, reports_tab = st.tabs(["📊 Overview", "🔎 Explore records", "📝 Reports & Gemini"])
    with overview_tab:
        left, right = st.columns([1.1, 1])
        with left:
            st.markdown("**Exception breakdown**")
            chart_data = pd.DataFrame({
                "Status": ["Flagged", "Clear"],
                "Rows": [len(flagged), len(results)-len(flagged)]
            }).set_index("Status")
            st.bar_chart(chart_data, y="Rows", use_container_width=True)
        with right:
            st.markdown("**Rules currently active**")
            for i, rule in enumerate(st.session_state.rules, 1):
                value = f" · {rule['value']}" if rule["value"] not in ("", None) else ""
                st.markdown(f"`{i}` **{rule['column']}** — {rule['condition']}{value}")
        if not flagged.empty:
            st.markdown("**Most common exception reasons**")
            reason_counts = flagged["Exception reason"].value_counts().head(8)
            st.bar_chart(reason_counts, horizontal=True)
        else:
            st.success("No records matched the configured exception rules.")

    with records_tab:
        st.markdown("**Search and filter the checked spreadsheet**")
        f1, f2 = st.columns([1, 2])
        with f1:
            status_filter = st.selectbox("Show records", ["All records", "Flagged only", "Clear only"])
        with f2:
            search_term = st.text_input("Search across all columns", placeholder="Type an ID, owner, status, amount...")
        view = results.copy()
        if status_filter == "Flagged only":
            view = view[view["Exception"] == "Flagged"]
        elif status_filter == "Clear only":
            view = view[view["Exception"] == "Clear"]
        if search_term.strip():
            searchable = view.astype(str).apply(lambda col: col.str.contains(search_term, case=False, na=False, regex=False))
            view = view[searchable.any(axis=1)]
        st.caption(f"Showing {len(view):,} of {len(results):,} records")
        st.dataframe(view, use_container_width=True, hide_index=True)
        if not view.empty:
            with st.expander("Inspect a single record"):
                record_options = list(view.index)
                chosen_index = st.selectbox("Choose record index", record_options, format_func=lambda x: f"Record {x + 1}")
                st.json(view.loc[chosen_index].to_dict())
        st.download_button("⬇ Download current view (CSV)", view.to_csv(index=False).encode("utf-8"), "flowguard_filtered_records.csv", "text/csv")
        x1, x2 = st.columns(2)
        x1.download_button("Download all checked records", results.to_csv(index=False).encode("utf-8"), "flowguard_checked_results.csv", "text/csv", use_container_width=True)
        x2.download_button("Download exceptions only", flagged.to_csv(index=False).encode("utf-8"), "flowguard_exceptions.csv", "text/csv", use_container_width=True)

    with reports_tab:
        st.markdown("**Draft operational status note**")
        st.text_area("Review and edit before sharing", st.session_state.note, height=230, key="editable_status_note")
        st.download_button("⬇ Download status note (TXT)", st.session_state.editable_status_note.encode("utf-8"), "flowguard_status_note.txt", "text/plain")
        st.divider()
        st.subheader("✨ Gemini AI status-note enhancement")
        st.caption("Gemini turns the flagged rows into a concise narrative. The deterministic rules above—not Gemini—decide which rows are flagged.")
        key_ready = bool(os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", ""))
        if not key_ready:
            st.info("Gemini is not configured yet. Add your key to .env and restart the app.")
        if st.button("✨ Generate Gemini status note", type="primary", use_container_width=True, disabled=not key_ready):
            with st.spinner("Gemini is reviewing the flagged records and drafting a note..."):
                ai_note, error = gemini_status_note(results, st.session_state.source_name, st.session_state.rules)
                if error:
                    st.error(error)
                else:
                    st.session_state.ai_note = ai_note
                    st.success("Draft generated. Verify the facts and suggested actions.")
        if st.session_state.get("ai_note"):
            st.markdown(st.session_state.ai_note)
            st.download_button("⬇ Download Gemini status note", st.session_state.ai_note.encode("utf-8"), "flowguard_gemini_status_note.md", "text/markdown")

st.divider()
foot1, foot2 = st.columns([3,1])
foot1.caption("FLOWGUARD · Spreadsheet exception monitoring · Human approval stays in control")
foot2.caption("🔒 API key stays local in .env")
