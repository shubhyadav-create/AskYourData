"""Milestone 1 document: Problem identification, use case and prompt proposal (8 marks)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nl2sql  # noqa: E402
from docgen import Doc, PROJECT, ROOT, cover  # noqa: E402

OUT = os.path.join(ROOT, "deliverables", "M1_AskYourData_Proposal.docx")

d = Doc()
cover(d, "Milestone 1: Problem Identification, Use Case and Prompt Proposal")
d.page_break()

d.h("1. Project title and prompt-engineering use case (1.0)")
d.p(f"**Title:** {PROJECT}")
d.p("**Use case in one line:** a shop owner or staff member types a question such as \"Which 3 cities "
    "generate the most revenue?\" and gets a plain-English answer, the table behind it and the SQL query, "
    "without knowing SQL. A chain of prompts on a large language model (LLM) turns the question into a safe, "
    "read-only SQLite query, the query is run, and a second prompt explains the result.")
d.p("**Problem pool ID:** C8 - Natural language to SQL (Part C, course problems).")

d.h("2. Problem and user context (1.0)")
d.p("Small retail businesses keep their sales in a database (billing software, POS export, or a simple "
    "SQLite/MySQL file), but the people who need numbers from it - owners, store managers, accounts staff - "
    "usually cannot write SQL. Every report (\"sales last month\", \"which products are running out\") "
    "has to wait for someone technical or be built by hand in Excel.")
d.table(["Item", "Definition for this project"], [
    ("User", "Non-technical staff of a small store (owner, store manager, accounts/billing staff)"),
    ("Context", "A made-up store database 'ShopSense' with 5 tables: customers, categories, products, orders, "
                "order_items (125 customers, 22 products, 900 orders in 2025). No real personal data."),
    ("Input", "A question in plain English (sometimes with spelling mistakes or Hinglish) + the database schema"),
    ("Desired output", "(1) a correct, read-only SQL query, (2) the result table, (3) a 1-3 sentence plain "
                       "answer and how it was found; or a clarifying question / polite refusal when the "
                       "question is unclear, asks to change data, or asks for data that is not stored"),
    ("Success criteria", "Execution accuracy on a gold test set (query returns the same rows as a "
                         "hand-checked gold query), valid output format, zero data-changing queries, "
                         "correct refusals/clarifications on edge cases"),
], widths=[1.5, 5.3])

d.h("3. Reason for selection (0.5)")
d.bullets([
    "The task is a good fit for prompt engineering: the model must follow strict rules (only SELECT, only "
    "existing columns), use injected context (schema, business definitions) and return machine-readable output.",
    "Results can be checked objectively: a generated query either returns the right rows or it does not, so "
    "every prompt change can be measured with numbers instead of opinions.",
    "It has clear real value: it removes the dependency on a technical person for everyday business questions.",
    "It has real risks that prompts must handle - invented columns (hallucination), wrong business logic "
    "(counting cancelled orders as revenue), and harmful queries (DELETE/DROP, prompt injection).",
])

d.h("4. Target users and stakeholders (0.5)")
d.table(["Stakeholder", "Interest"], [
    ("Shop owners / managers (primary users)", "Quick answers on sales, stock and customers without SQL"),
    ("Accounts and billing staff", "Monthly totals, payment-mode splits, cancelled orders"),
    ("IT person / developer of the shop", "Fewer ad-hoc report requests; needs the tool to be read-only and safe"),
    ("Customers of the shop (indirect)", "Their data must not be exposed or changed"),
], widths=[2.6, 4.2])

d.h("5. Prompt-engineering task definition (1.0)")
d.p("The work is split into prompt tasks (the final number may change after experiments):")
d.table(["Task", "Input", "Output"], [
    ("T1 Understand and route the question", "question, table/column list, today's date",
     "intent (answerable / unclear / change request / not in data / off-topic) and a cleaned question"),
    ("T2 Generate SQL", "cleaned question, schema with comments, allowed values, business rules, examples",
     "JSON {sql, explanation}"),
    ("T3 Repair SQL (only on error)", "question, failed SQL, SQLite error message", "JSON {sql, fix}"),
    ("T4 Explain the result", "question, SQL, result rows", "JSON {answer, how} in plain English"),
], widths=[1.9, 2.6, 2.3])
d.p("Python code (not the LLM) checks that the query is a single SELECT and runs it on a read-only "
    "connection, so even a bad model output cannot change the data.")

d.h("6. Technology, model and tool approach (0.5)")
d.bullets([
    "**Model:** Google Gemini 3.1 Flash-Lite through the Gemini API (Google AI Studio). Free tier, fast, supports "
    "system instructions, temperature control and a JSON output mode - all needed for the experiments.",
    "**Code:** Python 3 with SQLite (built in, no server), a small pipeline module that loads prompt "
    "templates from text files, and an automatic evaluator.",
    "**Interface:** Streamlit web app (question box, example questions, answer, SQL and table), deployable "
    "free on Streamlit Community Cloud.",
    "**Version control:** every prompt version saved as a .txt file in prompts/v1, v2, v3 and final.",
])

d.h("7. Existing solutions and gap (1.0)")
d.table(["Existing option", "What it does", "Limitation for a small shop"], [
    ("Writing SQL by hand / asking IT", "Exact answers", "Staff cannot do it; slow; depends on one person"),
    ("Excel pivot tables on exports", "Familiar to staff", "Manual every time; joins across tables are hard"),
    ("BI tools with AI (Power BI Copilot, Databricks AI/BI Genie, BigQuery with Gemini)",
     "Natural-language questions on data", "Paid enterprise stacks, need data in their platform and setup"),
    ("Text-to-SQL tools (e.g. Vanna.ai, AI2SQL)", "Generate SQL from a question",
     "Usually return SQL only; staff still need to read SQL; business definitions not built in"),
    ("General chatbot (ChatGPT/Gemini) with the schema pasted", "Free and quick",
     "May invent columns, ignore business rules, write DELETE/DROP if asked, and never runs or checks the query"),
], widths=[2.1, 1.9, 2.8])
d.p("**Gap / opportunity:** a lightweight, free tool that (a) knows the shop's business definitions, (b) "
    "refuses unsafe or impossible requests, (c) checks and repairs its own query by actually running it, and "
    "(d) explains the answer in plain language - and whose prompts are measured on a test set.")

d.h("8. Research and evidence (1.0)")
d.bullets([
    "Yu et al. (2018), **Spider**: a large cross-domain text-to-SQL benchmark; introduced the idea of "
    "evaluating on unseen databases. (EMNLP 2018)",
    "Li et al. (2023), **BIRD**: a benchmark with large, realistic databases and external knowledge; strong "
    "LLMs scored far below human experts, showing that business knowledge and dirty values are a key "
    "difficulty. (NeurIPS 2023 Datasets & Benchmarks)",
    "Rajkumar, Li and Bahdanau (2022), **Evaluating the Text-to-SQL Capabilities of Large Language Models**: "
    "giving the model CREATE TABLE statements (and sample values) in the prompt improves accuracy. (arXiv 2204.00498)",
    "Pourreza and Rafiei (2023), **DIN-SQL**: decomposing the task into steps and adding a self-correction "
    "step improves LLM text-to-SQL. (NeurIPS 2023)",
    "Gao et al. (2024), **DAIL-SQL**: the choice and format of few-shot examples has a large effect on "
    "accuracy. (VLDB 2024)",
    "Chen et al. (2024), **Teaching Large Language Models to Self-Debug**: feeding execution errors back to "
    "the model lets it fix its own code. (ICLR 2024)",
    "OWASP **Top 10 for LLM Applications** - LLM01 Prompt Injection: user text must be treated as data, and "
    "model output must be checked before it is executed.",
])
d.p("These sources directly shape the design: schema + values in the prompt (Rajkumar), task decomposition "
    "and a repair step (DIN-SQL, Self-Debug), few-shot examples (DAIL-SQL), business definitions (BIRD) and "
    "an execution guard (OWASP).", italic=True)

d.h("9. Initial prompt / workflow concept (0.5)")
d.p("**Baseline prompt v1** (no system prompt, default settings). {schema} holds the CREATE TABLE statements "
    "and {question} the user's question:")
_, v1 = nl2sql.load_prompt("v1/P_sql_v1.txt")
d.code(v1)
d.p("**Representative expected output** for the question \"What is the total revenue from delivered orders?\":")
d.code("SELECT SUM(oi.quantity * oi.unit_price) AS total_revenue\nFROM order_items oi\n"
       "JOIN orders o ON o.order_id = oi.order_id\nWHERE o.status = 'Delivered';")
d.p("**Expected weaknesses of the baseline** (to be measured in Milestone 2): no business definitions "
    "(\"sales\" may include cancelled orders), free-text output that is hard to parse, no refusal for "
    "DELETE/DROP requests, no plain-English explanation, invented column names for data that does not exist.")
d.p("**Planned workflow:** question -> router prompt -> SQL prompt -> code safety check and execution "
    "-> repair prompt on error -> explanation prompt -> answer + SQL + table.")
d.img("workflow_final.png", 5.0, "Figure 1: Planned prompt workflow")

d.h("Team")
d.table(["Member", "Enrollment no.", "Responsibility"],
        [("Shubh Yadav", "S24CSEU2177", "Sole member: problem research, prompt design, pipeline code, "
                                          "evaluation, interface and documentation")],
        widths=[2.0, 1.6, 3.2])

d.save(OUT)
print("saved", OUT)
