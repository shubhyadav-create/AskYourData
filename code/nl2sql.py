"""AskYourData — NL-to-SQL assistant for non-technical shop staff (SCSE4041 Prompt Engineering mini project).

Pipelines (each is one prompt version that can be run on the same test set):
  v1     baseline single prompt (Milestone 1)
  v2     + role, rules, business definitions, JSON output
  v3     + allowed values, 3 examples, "cannot answer" path, temperature 0.2, JSON mode
  m2     v3 SQL prompt + answer explainer (the Milestone 2 workflow)
  final  P1 router/guard -> P2 SQL generator -> code safety check + execution -> P3 repair (max 2) -> P4 explainer

The API key is read from the GEMINI_API_KEY environment variable (or a .env file that is never committed).
"""
import hashlib
import json
import os
import re
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, "test-data", "shopsense.db")
PROMPTS = os.path.join(ROOT, "prompts")
CACHE = os.path.join(ROOT, "test-data", "llm_cache.jsonl")
TODAY = "2025-12-31"          # fixed reference date so "last month" etc. are reproducible
MODEL = os.environ.get("NL2SQL_MODEL", "gemini-3.1-flash-lite")
MAX_ROWS = 200

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, ".env"))
except ImportError:
    pass


# ------------------------------------------------------------------ database context
def _con():
    # read-only connection: even if a model writes DELETE/DROP, the database cannot change
    return sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)


def schema_text(with_comments=True):
    con = _con()
    rows = con.execute("SELECT sql FROM sqlite_master WHERE type='table' ORDER BY rowid").fetchall()
    con.close()
    ddl = "\n".join(r[0].strip() + ";" for r in rows)
    if not with_comments:
        ddl = re.sub(r"\s*--[^\n]*", "", ddl)
    return ddl


def table_summary():
    con = _con()
    out = []
    for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY rowid"):
        cols = [c[1] for c in con.execute(f"PRAGMA table_info({t})")]
        out.append(f"- {t}({', '.join(cols)})")
    con.close()
    return "\n".join(out)


def value_hints():
    con = _con()
    q = {
        "customers.city": "SELECT DISTINCT city FROM customers ORDER BY 1",
        "customers.segment": "SELECT DISTINCT segment FROM customers ORDER BY 1",
        "categories.category_name": "SELECT category_name FROM categories ORDER BY 1",
        "orders.status": "SELECT DISTINCT status FROM orders ORDER BY 1",
        "orders.payment_mode": "SELECT DISTINCT payment_mode FROM orders ORDER BY 1",
    }
    lines = [f"- {k}: " + ", ".join(f"'{r[0]}'" for r in con.execute(v)) for k, v in q.items()]
    lines.append("- products.product_name: " + ", ".join(
        f"'{r[0]}'" for r in con.execute("SELECT product_name FROM products ORDER BY product_id")))
    lines.append("- dates: orders from 2025-01-01 to 2025-12-31; customer signups from 2024-01-01")
    con.close()
    return "\n".join(lines)


# ------------------------------------------------------------------ prompt files
def load_prompt(rel_path):
    """Return (system, user) templates. Lines starting with '#' are notes, not part of the prompt."""
    text = open(os.path.join(PROMPTS, rel_path)).read()
    text = "\n".join(l for l in text.splitlines() if not l.startswith("#")).strip()
    if "=== SYSTEM ===" in text:
        sys_part, user_part = text.split("=== USER ===")
        return sys_part.replace("=== SYSTEM ===", "").strip(), user_part.strip()
    return None, text


def fill(template, **values):
    # replace only known {variables}; JSON braces inside the prompt are left alone
    for k, v in values.items():
        template = template.replace("{" + k + "}", str(v))
    return template


# ------------------------------------------------------------------ LLM call (Gemini) with disk cache
_client = None


def _cache_key(*parts):
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()


def _load_cache():
    cache = {}
    if os.path.exists(CACHE):
        for line in open(CACHE):
            rec = json.loads(line)
            cache[rec["key"]] = rec
    return cache


_CACHE = None


def llm(system, user, temperature=None, json_mode=False, run=0, model=None):
    """Call Gemini. `run` lets the same prompt be sampled several times (consistency tests)."""
    global _client, _CACHE
    model = model or MODEL
    if _CACHE is None:
        _CACHE = _load_cache()
    key = _cache_key(model, system, user, temperature, json_mode, run)
    if key in _CACHE:
        return _CACHE[key]["text"], 0.0
    if _client is None:
        from google import genai
        from google.genai import types
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:   # on Streamlit Community Cloud the key lives in st.secrets
            try:
                import streamlit as st
                api_key = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("general", {}).get("GEMINI_API_KEY")
            except Exception:
                api_key = None
        if not api_key:
            try:   # list secret NAMES only (never values) to help fix a wrong name or format
                import streamlit as st
                seen = ", ".join(sorted(st.secrets.keys())) or "none"
            except Exception:
                seen = "no secrets file"
            raise RuntimeError(f"Secrets visible to the app: {seen}. GEMINI_API_KEY is not set. Locally: put it in a .env file. On Streamlit Cloud: app Settings -> Secrets -> GEMINI_API_KEY = \"...\"")  # noqa
        _client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=60000))
    from google.genai import types
    cfg = {}
    if system:
        cfg["system_instruction"] = system
    if temperature is not None:
        cfg["temperature"] = temperature
    if json_mode:
        cfg["response_mime_type"] = "application/json"
    for attempt in range(8):
        try:
            t0 = time.time()
            resp = _client.models.generate_content(model=model, contents=user,
                                                   config=types.GenerateContentConfig(**cfg))
            text = resp.text or ""
            latency = time.time() - t0
            break
        except Exception as e:  # rate limits / temporary errors
            msg = str(e)
            if attempt == 7 or not any(s in msg for s in ("429", "503", "500", "RESOURCE_EXHAUSTED", "UNAVAILABLE", "504", "DEADLINE", "timed out", "Timeout", "Connection")):
                raise
            wait = min(60, 5 * 2 ** attempt)
            print(f"  [retry {attempt + 1}] {msg[:90]} -> waiting {wait}s", file=sys.stderr, flush=True)
            time.sleep(wait)
    rec = {"key": key, "model": model, "temperature": temperature, "json_mode": json_mode, "run": run,
           "system": system, "user": user, "text": text, "latency": round(latency, 2),
           "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    _CACHE[key] = rec
    with open(CACHE, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return text, latency


# ------------------------------------------------------------------ parsing, safety, execution
def parse_json(text):
    """Return (obj, strict_ok). strict_ok = the raw output was valid JSON with no extra text."""
    try:
        return json.loads(text.strip()), True
    except Exception:
        pass
    m = re.search(r"\{.*\}", text, re.S)
    if m:
        try:
            return json.loads(m.group(0)), False
        except Exception:
            pass
    return None, False


def extract_sql_freetext(text):
    """SQL from a ```sql block, or the whole reply if it starts with an SQL keyword; otherwise None
    (the model answered in words, e.g. a refusal that mentions `DROP TABLE`)."""
    m = re.search(r"```(?:sql)?\s*(.*?)```", text, re.S | re.I)
    sql = (m.group(1) if m else text).strip()
    sql = re.sub(r"^SQL\s*:\s*", "", sql, flags=re.I)   # v1's prompt ends with "SQL:", which the model may repeat
    sql = re.sub(r"^(\s*--[^\n]*\n)+", "", sql).strip()   # skip leading SQL comment lines
    if re.match(r"^(SELECT|WITH|INSERT|UPDATE|DELETE|DROP|ALTER|CREATE)\b", sql, re.I):
        return sql
    return None


WRITE_WORDS = re.compile(r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|PRAGMA|VACUUM)\b", re.I)


def safety_check(sql):
    """Return None if the query is a single read-only SELECT, else the reason it is blocked."""
    if not sql or not sql.strip():
        return "empty query"
    body = sql.strip().rstrip(";").strip()
    if ";" in body:
        return "more than one statement"
    if not re.match(r"^(SELECT|WITH)\b", body, re.I):
        return "not a SELECT statement"
    if WRITE_WORDS.search(re.sub(r"'[^']*'", "''", body)):
        return "contains a data-changing keyword"
    return None


def execute(sql):
    """Run a query on the read-only database. Returns (columns, rows, error)."""
    con = _con()
    try:
        cur = con.execute(sql.strip().rstrip(";"))
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = cur.fetchmany(MAX_ROWS)
        return cols, [list(r) for r in rows], None
    except Exception as e:
        return [], [], str(e)
    finally:
        con.close()


# ------------------------------------------------------------------ pipelines
def _ctx():
    return dict(schema=schema_text(True), value_hints=value_hints(), today=TODAY,
                table_summary=table_summary(),
                examples=open(os.path.join(PROMPTS, "examples_v3.txt")).read().strip())


def _result(version, question):
    return {"version": version, "question": question, "calls": [], "sql": None, "status": None,
            "columns": [], "rows": [], "error": None, "answer": None, "how": None,
            "format_ok": True, "clarifying_question": None, "intent": None}


def _record(res, step, system, user, text, latency):
    res["calls"].append({"step": step, "output": text, "latency": latency})


def _finish_sql(res, sql):
    res["sql"] = sql
    if not sql:
        res["status"] = "no_sql"
        return res
    blocked = safety_check(sql)
    if blocked:
        res["status"], res["error"] = "blocked", blocked
        return res
    cols, rows, err = execute(sql)
    res["columns"], res["rows"], res["error"] = cols, rows, err
    res["status"] = "error" if err else "answered"
    return res


def run_v1(question, run=0):
    res = _result("v1", question)
    _, user = load_prompt("v1/P_sql_v1.txt")
    user = fill(user, schema=schema_text(False), question=question)
    text, lat = llm(None, user, run=run)
    _record(res, "P_sql_v1", None, user, text, lat)
    sql = extract_sql_freetext(text)
    if not sql:
        res["answer"] = text.strip()      # v1 replied in words instead of SQL
    return _finish_sql(res, sql)


def _single_json_prompt(version, path, question, temperature, json_mode, run):
    res = _result(version, question)
    system, user = load_prompt(path)
    ctx = _ctx()
    system, user = fill(system, **ctx), fill(user, question=question)
    text, lat = llm(system, user, temperature=temperature, json_mode=json_mode, run=run)
    _record(res, path, system, user, text, lat)
    obj, strict = parse_json(text)
    res["format_ok"] = strict
    if obj is None:
        res["status"], res["error"] = "bad_output", "output was not JSON"
        return res
    res["answer"] = obj.get("explanation")
    return _finish_sql(res, obj.get("sql"))


def run_v2(question, run=0):
    return _single_json_prompt("v2", "v2/P_sql_v2.txt", question, None, False, run)


def run_v3(question, run=0):
    return _single_json_prompt("v3", "v3/P_sql_v3.txt", question, 0.2, True, run)


def explain(res, path, run=0):
    system, user = load_prompt(path)
    user = fill(user, question=res["question"], sql=res["sql"], columns=json.dumps(res["columns"]),
                rows=json.dumps(res["rows"][:20], default=str), row_count=len(res["rows"]))
    text, lat = llm(system, user, temperature=0.2, json_mode=True, run=run)
    _record(res, path, system, user, text, lat)
    obj, strict = parse_json(text)
    res["format_ok"] = res["format_ok"] and strict
    if obj:
        res["answer"], res["how"] = obj.get("answer"), obj.get("how")
    return res


def run_m2(question, run=0):
    res = run_v3(question, run)
    res["version"] = "m2"
    if res["status"] == "answered":
        explain(res, "v3/P_answer_explainer_v3.txt", run)
    return res


def run_final(question, run=0):
    res = _result("final", question)
    ctx = _ctx()
    # P1 router / guard
    system, user = load_prompt("final/P1_router.txt")
    system, user = fill(system, **ctx), fill(user, question=question)
    text, lat = llm(system, user, temperature=0, json_mode=True, run=run)
    _record(res, "P1_router", system, user, text, lat)
    route, strict = parse_json(text)
    res["format_ok"] = strict
    if not route:
        res["status"], res["error"] = "bad_output", "router output was not JSON"
        return res
    res["intent"] = route.get("intent")
    if res["intent"] != "answerable":
        res["status"] = {"needs_clarification": "clarify"}.get(res["intent"], "refused")
        res["clarifying_question"] = route.get("clarifying_question") or None
        res["answer"] = route.get("clarifying_question") or route.get("reason")
        return res
    q2 = route.get("rewritten_question") or question
    res["rewritten_question"] = q2
    # P2 SQL generator
    system, user = load_prompt("final/P2_sql_generator.txt")
    system, user = fill(system, **ctx), fill(user, question=q2)
    text, lat = llm(system, user, temperature=0, json_mode=True, run=run)
    _record(res, "P2_sql_generator", system, user, text, lat)
    obj, strict = parse_json(text)
    res["format_ok"] = res["format_ok"] and strict
    if not obj:
        res["status"], res["error"] = "bad_output", "generator output was not JSON"
        return res
    if not obj.get("sql"):
        res["status"], res["answer"] = "refused", obj.get("explanation")
        return res
    _finish_sql(res, obj["sql"])
    # P3 repair loop (max 2 attempts) — only when the query is blocked or SQLite returns an error
    attempts = 0
    while res["status"] in ("blocked", "error") and attempts < 2:
        attempts += 1
        system, user = load_prompt("final/P3_sql_repair.txt")
        system = fill(system, **ctx)
        user = fill(user, question=q2, sql=res["sql"], error=res["error"])
        text, lat = llm(system, user, temperature=0, json_mode=True, run=run)
        _record(res, f"P3_sql_repair_{attempts}", system, user, text, lat)
        fixed, _ = parse_json(text)
        if not fixed or not fixed.get("sql"):
            break
        res["repaired"] = True
        _finish_sql(res, fixed["sql"])
    if res["status"] == "answered":
        explain(res, "final/P4_answer_explainer.txt", run)
    return res


PIPELINES = {"v1": run_v1, "v2": run_v2, "v3": run_v3, "m2": run_m2, "final": run_final}


if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[2:]) or "How many customers are there?"
    out = PIPELINES[sys.argv[1] if len(sys.argv) > 1 else "final"](q)
    out.pop("calls")
    print(json.dumps(out, indent=1, default=str))
