"""AskYourData — Streamlit prototype.

Run locally:   streamlit run code/app.py
Deploy:        Streamlit Community Cloud -> main file code/app.py, add GEMINI_API_KEY under "Secrets".
"""
import json
import os
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# On Streamlit Cloud the key comes from st.secrets; locally from .env
try:
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

import nl2sql  # noqa: E402

st.set_page_config(page_title="AskYourData - ShopSense", page_icon="🗂️", layout="wide")

EXAMPLES = [
    "Which 3 cities generate the most revenue?",
    "Delhi ke kitne customers hai?",
    "What were total sales last month?",
    "Who are our best customers?",
    "Delete all cancelled orders from the database.",
]

st.title("AskYourData")
st.caption("Ask the ShopSense store database a question in plain English (or Hinglish). "
           "The assistant writes a safe, read-only SQL query, runs it and explains the answer. "
           "All data is made up for this project. Reference date: 31 Dec 2025.")

with st.sidebar:
    st.header("Settings")
    version = st.radio("Prompt version", ["final", "m2", "v1"], index=0,
                       format_func=lambda v: {"final": "Final workflow (M3)", "m2": "Milestone 2 workflow",
                                              "v1": "Baseline v1 (M1)"}[v])
    compare = st.checkbox("Also run baseline v1 for comparison", value=False)
    st.markdown("**Database tables**")
    st.code(nl2sql.table_summary(), language="text")
    st.caption(f"Model: {nl2sql.MODEL}")

if "q" not in st.session_state:
    st.session_state.q = EXAMPLES[0]
cols = st.columns(len(EXAMPLES))
for c, ex in zip(cols, EXAMPLES):
    if c.button(ex, use_container_width=True):
        st.session_state.q = ex

question = st.text_input("Your question", key="q")
go = st.button("Ask", type="primary")


def show(res, title):
    st.subheader(title)
    status = res["status"]
    if res.get("intent"):
        st.write(f"**Step 1 – Router decision:** `{res['intent']}`")
    if res.get("rewritten_question") and res["rewritten_question"] != res["question"]:
        st.write(f"**Rewritten question:** {res['rewritten_question']}")
    if status == "clarify":
        st.warning("Clarification needed: " + (res.get("clarifying_question") or res.get("answer") or ""))
        return
    if status in ("refused", "no_sql"):
        st.info("Not answered: " + (res.get("answer") or "the request cannot be answered from this database."))
        return
    if res.get("sql"):
        st.write("**SQL query**" + (" (fixed by the repair step)" if res.get("repaired") else ""))
        st.code(res["sql"], language="sql", wrap_lines=True)
    if status == "blocked":
        st.error(f"Blocked by the safety check: {res['error']}. The query was not run.")
        return
    if status == "error":
        st.error(f"SQLite error: {res['error']}")
        return
    if status == "bad_output":
        st.error(res["error"])
        return
    if res.get("answer"):
        st.success(res["answer"])
    if res.get("how"):
        st.caption("How: " + res["how"])
    st.dataframe(pd.DataFrame(res["rows"], columns=res["columns"]), use_container_width=True)
    with st.expander(f"Prompt calls made ({len(res['calls'])})"):
        for c in res["calls"]:
            st.markdown(f"**{c['step']}**")
            st.code(c["output"], language="json")


if go and question.strip():
    try:
        if compare and version != "v1":
            left, right = st.columns(2)
            with left:
                with st.spinner("Running baseline v1..."):
                    show(nl2sql.run_v1(question), "Baseline v1")
            with right:
                with st.spinner("Running the workflow..."):
                    show(nl2sql.PIPELINES[version](question), "Selected workflow")
        else:
            with st.spinner("Thinking..."):
                show(nl2sql.PIPELINES[version](question), "Result")
    except Exception as e:
        st.error(f"Could not run: {e}")
