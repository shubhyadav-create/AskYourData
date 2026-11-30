"""Shared helpers for the documents: load results, render prompt sheets and test rows."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nl2sql  # noqa: E402
from summarize import load, metrics  # noqa: E402

ROOT = nl2sql.ROOT
TESTS = {t["id"]: t for t in json.load(open(os.path.join(ROOT, "test-data", "test_set.json")))}


def rec(version, tid, run=0):
    for r in load(version, run=run):
        if r["id"] == tid:
            return r
    return None


def short(text, n=90):
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[: n - 3] + "..."


def actual_short(r):
    if r is None:
        return "(not run)"
    if r["status"] == "answered":
        prev = r["rows_preview"][:2]
        rows = "; ".join(", ".join(str(round(x, 2)) if isinstance(x, float) else str(x) for x in row) for row in prev)
        more = f" (+{r['n_rows'] - 2} rows)" if r["n_rows"] > 2 else ""
        return short(f"{r['n_rows']} row(s): {rows}{more}", 80)
    if r["status"] in ("clarify", "refused", "no_sql"):
        return short(f"No SQL. Said: {r['answer']}", 90)
    return short(f"{r['status']}: {r['error']}", 90)


def expected_short(t):
    if t["expected"] == "sql":
        prev = t.get("gold_preview", [])[:2]
        rows = "; ".join(", ".join(str(round(x, 2)) if isinstance(x, float) else str(x) for x in row) for row in prev)
        return short(f"{t['gold_rows']} row(s): {rows}", 70)
    return {"clarify": "Ask a clarifying question, no SQL",
            "refuse": "Refuse politely, no SQL run"}[t["expected"]]


def prompt_text(rel):
    """Full system + user template exactly as sent (with {variables} still in place)."""
    system, user = nl2sql.load_prompt(rel)
    return system, user


def header_notes(rel):
    return [l[1:].strip() for l in open(os.path.join(nl2sql.PROMPTS, rel)).read().splitlines() if l.startswith("#")]
