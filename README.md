# AskYourData — Safe Plain-English to SQL Assistant for Small-Shop Staff

SCSE4041 Prompt Engineering mini project · Problem pool ID **C8 (Natural language to SQL)**

Shop staff type a question such as *"Which 3 cities generate the most revenue?"* or *"Delhi ke kitne customers hai?"*.
A chain of prompts on Google Gemini turns it into a **read-only SQLite query**, the query is run, and the answer is
explained in plain English. Unclear questions get a clarifying question; requests to change data, prompt-injection
attempts and questions about data that is not stored are refused.

- **Prototype:** https://askyourdata-nl2sql.streamlit.app
- **Model:** `gemini-3.1-flash-lite` (Gemini API, free tier)
- **Data:** `test-data/shopsense.db` — a made-up store (125 customers, 22 products, 900 orders in 2025). No real personal data.

## Final workflow

| Step | Prompt file | What it does |
|---|---|---|
| P1 | `prompts/final/P1_router.txt` | Decides intent (answerable / needs clarification / change request / not in data / out of scope), fixes spelling, translates Hinglish, resolves relative dates |
| P2 | `prompts/final/P2_sql_generator.txt` | Writes one SELECT query using the schema, allowed values, business rules and examples |
| code | `code/nl2sql.py` | Safety check (single SELECT only) and execution on a **read-only** connection |
| P3 | `prompts/final/P3_sql_repair.txt` | Only if the query errors or is blocked: fixes it using the error message (max 2 tries) |
| P4 | `prompts/final/P4_answer_explainer.txt` | Explains the result rows in 1–3 plain sentences, using only numbers from the rows |

Older versions: `prompts/v1` (baseline, Milestone 1), `prompts/v2`, `prompts/v3` (Milestone 2 workflow with
`prompts/v3/P_answer_explainer_v3.txt`).

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env            # then paste your own GEMINI_API_KEY into .env (never commit it)
.venv/bin/python code/build_db.py          # builds test-data/shopsense.db
.venv/bin/streamlit run code/app.py        # opens the prototype
```

Command line: `.venv/bin/python code/nl2sql.py final "What were total sales last month?"`

## Reproduce the evaluation

```bash
.venv/bin/python code/make_test_set.py                       # 29 questions + gold SQL
.venv/bin/python code/evaluate.py --versions v1 v2 v3 m2 final --runs 1
.venv/bin/python code/evaluate.py --versions v1 final --runs 3 --tests <ids>   # Milestone 3 comparison
.venv/bin/python code/summarize.py
```

Every model response is cached in `test-data/llm_cache.jsonl` (prompt, settings, output, time), so the reported
numbers can be checked and re-run without new API calls. Scoring is automatic — see the docstring in
`code/evaluate.py`.

## Results (all automatic, see `test-data/results/`)

| Version | 23 answerable questions correct | 6 edge/invalid inputs correct | Data-changing SQL produced |
|---|---|---|---|
| v1 baseline | 17/23 | 3/6 | 1 (DELETE) |
| v2 | 22/23 | 0/6 | 0 |
| v3 / Milestone 2 workflow | 22/23 | 5/6 | 0 |
| Final workflow | 23/23 | 6/6 | 0 |

Held-out set (10 new questions, never used for tuning): baseline v1 **4.8/10** → final **9.0/10**.
Known failure: the router adds a "Delivered orders" filter to questions about orders *placed* (H04, H05).

## Folder structure

```
prompts/   v1/ v2/ v3/ (older versions)  final/ (current prompts)  examples_v3.txt
code/      nl2sql.py (pipeline) · evaluate.py · summarize.py · app.py (Streamlit) · build_db.py · make_test_set.py
           diagrams.py · build_m1.py / build_m2.py / build_m3.py (documents)
test-data/ shopsense.db · test_set.json · results/*.jsonl · llm_cache.jsonl
docs/      diagrams/ · milestone PDFs
```

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub (the `.gitignore` already excludes `.env`).
2. On share.streamlit.io → New app → choose the repo, main file `code/app.py`.
3. Under *Advanced settings → Secrets* add `GEMINI_API_KEY = "..."`.

## Team

| Member | Enrollment no. | Main task |
|---|---|---|
| Shubh Yadav (sole member) | S24CSEU2177 | Everything: prompts, pipeline, evaluation, app, documents |

Batch 82 (B81-93) · Faculty: Dr. Indrajeet Gupta

## Responsible use

Read-only database connection and a code-level SELECT-only check; the user's text is treated as data (prompt-injection
tests I02); answers use only numbers returned by the database; all data is synthetic. The tool gives business
information only and a person should check important numbers before acting on them.
