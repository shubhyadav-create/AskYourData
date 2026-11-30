"""Milestone 2 PDF (7 sections in the required order) + supporting document (research abstract).

Every number in this document is read from test-data/results/*.jsonl, produced by code/evaluate.py.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nl2sql  # noqa: E402
from docgen import Doc, LINKS, PROJECT, ROOT, TEAM, cover  # noqa: E402
from resultsio import TESTS, actual_short, expected_short, header_notes, load, metrics, prompt_text, rec, short  # noqa: E402

DELIV = os.path.join(ROOT, "deliverables")
SHOTS = os.path.join(ROOT, "docs", "screenshots")
M = {v: metrics(load(v, run=0)) for v in ["v1", "v2", "v3", "m2"]}
TEST_IDS = json.load(open(os.path.join(ROOT, "test-data", "m2_test_table_ids.json")))
N_PROMPTS, N_VERSIONS = 2, 3
WORKING = ["Question box and example buttons (Streamlit)", "SQL generator prompt (v3)",
           "Safety check and read-only execution", "Answer explainer prompt", "Automatic evaluator"]


def build_main(narr):
    d = Doc()
    # ---------------------------------------------------------------- 1 cover
    d.h("1. Cover page")
    cover(d, "Milestone 2: Prompt Design, Experimentation, Implementation and Demonstration", extra_rows=[
        ("Prototype link", LINKS["prototype"]), ("Repository link", LINKS["repo"]),
        ("Reel link", LINKS["reel"]),
        ("Counts", f"{N_PROMPTS} final prompts · {len(TEST_IDS)} test inputs · {N_VERSIONS} prompt versions"),
        ("Main AI tool and model", f"Gemini API, {nl2sql.MODEL}")])
    d.page_break()

    # ---------------------------------------------------------------- 2 design
    d.h("2. Prompt and solution design")
    d.h("2(a) Design summary", 2)
    for para in narr["design"]:
        d.p(para)
    d.h("2(b) Diagrams", 2)
    d.img("workflow_m2.png", 6.3, "Figure 1: Prompt workflow used in Milestone 2 (2 prompts + code)")
    d.img("task_decomposition.png", 6.3, "Figure 2: Task decomposition (planned full system; Milestone 2 covers "
          "'write the query' and 'explain the result', the router P1 and repair P3 are planned for Milestone 3)")
    d.img("input_output_flow.png", 6.3, "Figure 3: Input-output flow")
    d.img("system_architecture.png", 6.0, "Figure 4: System architecture of the Streamlit prototype")
    d.h("2(c) Prompt sheets", 2)
    sheets = [
        ("P1 - SQL generator (v3)", "v3/P_sql_v3.txt", "Step 1: question -> SQL",
         "Turns the staff member's question into one read-only SQLite query, or null if it cannot/should not be answered.",
         "temperature 0.2, response_mime_type = application/json",
         [("{schema}", "CREATE TABLE statements with column comments (from the database)"),
          ("{value_hints}", "allowed values of text columns, product names, date range"),
          ("{today}", "reference date 2025-12-31"), ("{examples}", "3 worked examples (prompts/examples_v3.txt)"),
          ("{question}", "the user's question")], 3, 'JSON {"sql": string or null, "explanation": string}', "N17"),
        ("P2 - Answer explainer", "v3/P_answer_explainer_v3.txt", "Step 2: rows -> plain answer",
         "Explains the result rows in 1-3 plain sentences without inventing numbers.",
         "temperature 0.2, response_mime_type = application/json",
         [("{question}", "the user's question"), ("{sql}", "the query that was run"),
          ("{columns}", "result column names"), ("{rows}", "first 20 result rows as JSON"),
          ("{row_count}", "number of rows")], 0, 'JSON {"answer": string, "how": string}', "N17"),
    ]
    for name, path, step, purpose, settings, variables, n_ex, fmt, sample_id in sheets:
        d.h(name, 3)
        system, user = prompt_text(path)
        d.kv([("Prompt ID and name", name), ("Step in workflow", step), ("Purpose", purpose),
              ("Tool and model", f"Gemini API, {nl2sql.MODEL}"), ("Settings", settings),
              ("Examples included", str(n_ex)), ("Output format", fmt)], size=9)
        d.p("**System prompt (full text):**")
        d.code(system, 7.5)
        d.p("**User prompt template:**")
        d.code(user, 7.5)
        d.table(["Variable", "What it holds"], variables, widths=[1.4, 5.4], size=8)
        r = rec("m2", sample_id)
        d.p(f"**Sample run (test {sample_id}, real output):** input \"{TESTS[sample_id]['question']}\"")
        raw = r["raw"][0] if path.startswith("v3/P_sql") else (r["raw"][1] if len(r["raw"]) > 1 else "")
        d.code(raw, 7.5)

    # ---------------------------------------------------------------- 3 implementation
    d.page_break()
    d.h("3. Implementation")
    for para in narr["implementation"]:
        d.p(para)
    d.table(["Module", "What it does", "Status", "Notes"], [
        ("Question box and example buttons (Streamlit)", "Takes the question, shows answer, SQL, table and prompt calls",
         "Working", "code/app.py; compare mode runs baseline v1 side by side"),
        ("SQL generator prompt (v3)", "Question -> JSON {sql, explanation}", "Working",
         f"Execution accuracy {M['m2']['exec_correct']} on the dev set"),
        ("Safety check and read-only execution", "Blocks anything except one SELECT; runs on a read-only connection",
         "Working", "code/nl2sql.py safety_check() and execute()"),
        ("Answer explainer prompt", "Rows -> plain 1-3 sentence answer + how", "Working", "Runs only when a query succeeds"),
        ("Automatic evaluator", "Runs any prompt version on the test set and scores it", "Working",
         "code/evaluate.py, results in test-data/results/"),
        ("Router / guard prompt", "Clarify, refuse or rewrite before writing SQL", "Not started",
         "Planned for Milestone 3 (needed: see failures in Section 4)"),
        ("SQL repair prompt", "Fix a query using the SQLite error message", "Not started", "Planned for Milestone 3"),
    ], widths=[1.6, 2.3, 0.9, 2.0], size=8.5)
    d.h("Prompt iteration log", 2)
    d.table(["Version", "What changed", "Why it was changed", "Result after the change (dev set, 29 inputs, 1 run)"],
            narr["iteration_rows"], widths=[0.6, 2.0, 1.6, 2.6], size=8.5)
    for label, path in [("v1 (baseline)", "v1/P_sql_v1.txt"), ("v2", "v2/P_sql_v2.txt"), ("v3", "v3/P_sql_v3.txt")]:
        system, user = prompt_text(path)
        d.p(f"**Full text of {label}:**")
        d.code((("SYSTEM:\n" + system + "\n\nUSER:\n") if system else "") + user, 7)
    d.p("**Few-shot examples used in v3 ({examples}):**")
    d.code(open(os.path.join(nl2sql.PROMPTS, "examples_v3.txt")).read().strip(), 7)

    # ---------------------------------------------------------------- 4 demonstration and testing
    d.page_break()
    d.h("4. Demonstration and testing")
    d.p(f"All tests below were run on the Milestone 2 workflow (SQL generator v3 + answer explainer) with "
        f"{nl2sql.MODEL}. Expected outputs come from hand-checked gold SQL run on the same database. "
        "Pass = the query returned the same rows as the gold query (or, for Edge/Invalid inputs, the system "
        "behaved as expected).")
    rows = []
    for i, tid in enumerate(TEST_IDS, 1):
        t, r = TESTS[tid], rec("m2", tid)
        rows.append((f"{i} ({tid})", short(t["question"], 55), t["type"], expected_short(t), actual_short(r),
                     "Pass" if r and r["correct"] else "Fail"))
    d.table(["Test no.", "Input (short)", "Type", "Expected output", "Actual output (short)", "Pass / Fail"], rows,
            widths=[0.6, 1.6, 0.6, 1.5, 2.0, 0.5], size=8)
    passed = sum(1 for tid in TEST_IDS if rec("m2", tid)["correct"])
    d.p(f"**Result:** {passed} of {len(TEST_IDS)} passed on this table. On the full 29-question dev set the "
        f"Milestone 2 workflow got {M['m2']['exec_correct']} SQL questions right and {M['m2']['behaviour_correct']} "
        "edge/invalid behaviours right.")
    for fname, cap in narr["screenshots"]:
        p = os.path.join(SHOTS, fname)
        if os.path.exists(p):
            d.img(p, 6.2, cap)
    d.h("Known limitations and what we will try next", 2)
    d.bullets(narr["limitations"])

    # ---------------------------------------------------------------- 5 repository
    d.page_break()
    d.h("5. Repository")
    p = os.path.join(SHOTS, "repository.png")
    if os.path.exists(p):
        d.img(p, 6.0, "Figure: repository structure")
    d.p("**Changes since Milestone 1:**")
    d.bullets(narr["repo_changes"])

    # ---------------------------------------------------------------- 6 supporting document
    d.h("6. Supporting document (Research abstract)")
    d.p(narr["abstract_title"], bold=True)
    d.p(narr["abstract"])

    # ---------------------------------------------------------------- 7 team contribution
    d.h("7. Team contribution")
    d.table(["Member name", "Enrollment no.", "Role", "Tasks done in Milestone 2", "Evidence", "Contribution (%)"],
            narr["contribution"], widths=[1.1, 1.1, 0.9, 1.7, 1.5, 0.7], size=8.5)
    d.p("This is a one-member project, so all work and evidence belong to the single member.", italic=True)
    out = os.path.join(DELIV, "M2_AskYourData.docx")
    d.save(out)
    return out


def build_abstract(narr):
    d = Doc(font=11)
    d.p(f"{TEAM['team_name']} - Research Abstract", bold=True, size=14)
    d.p(PROJECT, italic=True)
    d.p(narr["abstract_title"], bold=True, size=12)
    d.p(narr["abstract"])
    d.p("Keywords: text-to-SQL, prompt engineering, few-shot prompting, structured output, LLM safety", italic=True)
    d.p(f"Author: {', '.join(m[0] + ' (' + m[1] + ')' for m in TEAM['members'])}", size=9)
    out = os.path.join(DELIV, "TeamAskYourData_ResearchAbstract.docx")
    d.save(out)
    return out


if __name__ == "__main__":
    narr = json.load(open(os.path.join(ROOT, "docs", "m2_narrative.json")))
    print(build_main(narr))
    print(build_abstract(narr))
