import os
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

# Cloud pe secrets st.secrets mein hote hain; unhe env vars bana do (import se PEHLE)
try:
    for key, value in st.secrets.items():
        if isinstance(value, str):
            os.environ.setdefault(key, value)
except Exception:
    pass  # local run: .env file use hogi

from citescout.config import settings  # noqa: E402
from citescout.graph import graph  # noqa: E402
from citescout.tracking import totals  # noqa: E402

SAMPLE = ROOT / "eval" / "reports" / "q01.md"
ICON = {True: "✅", False: "❌", None: "❔"}
LABELS = {
    "planner": "Planned sub-questions",
    "searcher": "Searched the web",
    "reader": "Read the pages",
    "summarizer": "Summarized sources",
    "critic": "Checked for gaps",
    "writer": "Wrote the report",
    "verifier": "Verified claims",
}


def detail(node: str, ch: dict) -> str:
    if node == "planner":
        return f": {len(ch.get('sub_questions', []))} sub-questions"
    if node == "searcher":
        return f": {len(ch.get('sources', []))} sources"
    if node == "critic" and ch.get("needs_more"):
        return ": gaps found, searching more"
    return ""


st.set_page_config(page_title="CiteScout", page_icon="🔎", layout="wide")
st.title("🔎 CiteScout")
st.caption("Autonomous research agent: plans, searches, reads, critiques, and writes citation-backed reports.")

with st.sidebar:
    st.subheader("About")
    st.write(f"Model: `{settings.llm_model}`")
    st.write(f"Max search loops: {settings.max_search_loops}")
    st.caption("Running on a free-tier API, so daily limits may apply.")
    if SAMPLE.exists() and st.button("View sample report (no API call)"):
        st.session_state["sample"] = SAMPLE.read_text(encoding="utf-8")
        st.session_state.pop("result", None)

query = st.text_input("Research question", placeholder="e.g. Impact of LoRA on LLM fine-tuning cost")
run = st.button("Research", type="primary", disabled=not query.strip())

if run:
    st.session_state.pop("sample", None)
    final, before = {}, totals()
    try:
        with st.status("Researching...", expanded=True) as status:
            for update in graph.stream({"query": query.strip()}, stream_mode="updates"):
                for node, changes in update.items():
                    ch = changes or {}
                    final.update(ch)
                    st.write(f"✅ {LABELS.get(node, node)}{detail(node, ch)}")
            status.update(label="Done", state="complete")
    except Exception as e:
        msg = str(e)
        if "PerDay" in msg or "per day" in msg:
            st.error("Daily API quota is exhausted. Please try again later.")
        else:
            st.error(f"Run failed: {msg[:300]}")
        st.stop()

    if "report" not in final:
        st.error("No report was produced.")
        st.stop()

    after = totals()
    st.session_state["result"] = {
        "report": final["report"],
        "verifier_error": final.get("verifier_error"),
        "usage": {k: after[k] - before[k] for k in after},
    }

res = st.session_state.get("result")
if res:
    report = res["report"]
    st.header(report.title)
    st.markdown(report.body_markdown)

    claims = report.claims
    sup = sum(c.verified is True for c in claims)
    bad = sum(c.verified is False for c in claims)
    unv = len(claims) - sup - bad
    if res["verifier_error"]:
        st.warning("Verification was skipped because of an API error.")
    st.subheader("Claim verification")
    st.caption(f"✅ {sup} supported · ❌ {bad} not found in cited text · ❔ {unv} could not be checked")
    with st.expander("See each claim"):
        for c in claims:
            st.markdown(f"{ICON[c.verified]} {c.text} *(cited {c.source_ids})*")

    u = res["usage"]
    st.caption(f"LLM calls: {u['llm_calls']} · tokens in/out: {u['input_tokens']}/{u['output_tokens']}")
    st.download_button(
        "Download report (.md)",
        data=f"# {report.title}\n\n{report.body_markdown}",
        file_name="citescout_report.md",
        mime="text/markdown",
    )
elif "sample" in st.session_state:
    st.info("Sample report (generated earlier, no API call).")
    st.markdown(st.session_state["sample"])


# run root - streamlit run app/streamlit_app.pyDockerfile


