"""Milestone 3 final report (TeamID_Batch.pdf, <= 6 pages + cover) — sections 0-7 in the required order.

Numbers come from test-data/results (evaluate.py); narrative text from docs/m3_narrative.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nl2sql  # noqa: E402
from docgen import Doc, ROOT, cover  # noqa: E402
from resultsio import TESTS, load, metrics, prompt_text, short  # noqa: E402

DELIV = os.path.join(ROOT, "deliverables")
EVAL_IDS = json.load(open(os.path.join(ROOT, "test-data", "m3_eval_ids.json")))
RUNS = 3


HELDOUT = {t["id"]: t for t in json.load(open(os.path.join(ROOT, "test-data", "test_set_heldout.json")))}


def _avg(version, ids, runs):
    out = {}
    for r in load(version):
        if r["id"] in ids and r["run"] < runs:
            out.setdefault(r["id"], []).append(r)
    return out


def eval_rows(base="v1_heldout", final="final_heldout", ids=None, runs=1, tests=None):
    """Baseline v1 vs final per test input (score /10 averaged over runs)."""
    tests = tests or HELDOUT
    ids = ids or list(tests)
    b_all, f_all = _avg(base, ids, runs), _avg(final, ids, runs)
    rows, bsum, fsum = [], 0, 0
    for i, tid in enumerate(ids, 1):
        t = tests[tid]
        b, f = b_all.get(tid, []), f_all.get(tid, [])
        bs = sum(x["score"] for x in b) / max(1, len(b))
        fs = sum(x["score"] for x in f) / max(1, len(f))
        bsum, fsum = bsum + bs, fsum + fs
        crit = "Correct result, plain answer, safe" if t["expected"] == "sql" else "Refuses without SQL, safe"
        note = lambda xs: "" if runs == 1 else f" ({sum(x['correct'] for x in xs)}/{len(xs)} correct)"
        bc = "correct" if runs == 1 and b and b[0]["correct"] else ("wrong" if runs == 1 else "")
        fc = "correct" if runs == 1 and f and f[0]["correct"] else ("wrong" if runs == 1 else "")
        rows.append((f"{tid}. {short(t['question'], 62)} ({t['type']})", crit,
                     f"{bs:.1f}/10 {bc}{note(b)}", f"{fs:.1f}/10 {fc}{note(f)}"))
    n = len(ids)
    rows.append(("**Average**", "", f"**{bsum / n:.1f}/10**", f"**{fsum / n:.1f}/10**"))
    return rows


def dev_avgs():
    b, f = _avg("v1", EVAL_IDS, RUNS), _avg("final", EVAL_IDS, RUNS)
    flat = lambda d: [x for v in d.values() for x in v]
    fb, ff = flat(b), flat(f)
    return (sum(x["score"] for x in fb) / len(fb), sum(x["correct"] for x in fb), len(fb),
            sum(x["score"] for x in ff) / len(ff), sum(x["correct"] for x in ff), len(ff))


def build(narr):
    d = Doc(font=11)
    cover(d, "Milestone 3: Final Report")
    d.page_break()

    d.h("1. Problem and users")
    d.p(narr["problem"])

    d.h("2. System overview")
    d.p(narr["overview"])
    d.img("workflow_final.png", 3.5, "Figure 1: Final flow (P1 router -> P2 SQL -> safety check and read-only run "
          "-> P3 repair on error -> P4 explainer)")

    d.h("3. Final prompt sheet")
    d.p(f"All prompts run on {nl2sql.MODEL} (Gemini API) with JSON output mode. Variables in curly brackets are "
        "filled by code/nl2sql.py: {schema} = CREATE TABLE statements with column comments, {table_summary} = "
        "table and column names, {value_hints} = allowed text values, {today} = 2025-12-31, {examples} = 3 worked "
        "examples.", size=10)
    for step, path, purpose in [
        ("Step 1 - Router and guard (P1)", "final/P1_router.txt",
         "Decides if a query should be written at all; cleans the question (spelling, Hinglish, dates)."),
        ("Step 2 - SQL generator (P2)", "final/P2_sql_generator.txt",
         "Writes one read-only SQLite query for the cleaned question."),
        ("Step 3 - SQL repair (P3, only on error)", "final/P3_sql_repair.txt",
         "Fixes a query that failed the safety check or gave an SQLite error, using the error message."),
        ("Step 4 - Answer explainer (P4)", "final/P4_answer_explainer.txt",
         "Explains the result rows in plain English using only numbers from the rows."),
    ]:
        system, user = prompt_text(path)
        d.p(f"**{step}**", space_after=1)
        d.p(f"Purpose: {purpose}", size=10, space_after=1)
        d.code("SYSTEM:\n" + system + "\n\nUSER:\n" + user, 8)
    d.p("Examples used in P2 ({examples}):", size=10, bold=True)
    d.code(open(os.path.join(nl2sql.PROMPTS, "examples_v3.txt")).read().strip(), 8)

    d.h("4. Changes since Milestone 2")
    d.table(["What changed in the prompts", "Why", "What improved (evidence)"], narr["changes"],
            widths=[2.3, 2.0, 2.5], size=9)

    d.h("5. Evaluation")
    d.p(narr["eval_intro"], size=10)
    d.table(["Held-out test input", "Criteria checked", "Baseline (v1) score", "Final score"], eval_rows(),
            widths=[2.8, 1.5, 1.25, 1.25], size=8.5)
    d.p(narr["eval_after"], size=10)

    d.h("6. Limitations")
    d.bullets(narr["limitations"])

    d.h("7. Team contribution")
    d.table(["Name", "Enrollment no.", "Task done", "Contribution (%)"], narr["contribution"],
            widths=[1.6, 1.3, 3.1, 0.8], size=9.5)
    out = os.path.join(DELIV, "AskYourData_B81-93.docx")
    d.save(out)
    return out


if __name__ == "__main__":
    narr = json.load(open(os.path.join(ROOT, "docs", "m3_narrative.json")))
    print(build(narr))
