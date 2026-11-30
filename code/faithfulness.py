"""Check that every number written in a plain-English answer also appears in the result rows.

A number counts as grounded if it equals (after removing commas) a value in the rows rounded to 0, 1 or 2
decimals, the row count, a number written in the question, or a year/month/day that is part of a date or text in the rows.
This works only on the rows saved in results (first 5 rows), so answers over longer results are skipped.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from summarize import load  # noqa: E402

_TD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "test-data")
Q = {t["id"]: t["question"] for f in ("test_set.json", "test_set_heldout.json")
     for t in json.load(open(os.path.join(_TD, f)))}

NUM = re.compile(r"(?<![A-Za-z])\d[\d,]*(?:\.\d+)?")


def grounded(answer, rows, n_rows, question=""):
    allowed = {str(n_rows)} | set(re.findall(r"\d+", question or ""))
    for row in rows:
        for v in row:
            if isinstance(v, (int, float)):
                for d in (0, 1, 2):
                    x = round(float(v), d)
                    allowed.add(str(int(x)) if d == 0 or x == int(x) else f"{x:.{d}f}".rstrip("0").rstrip("."))
                    allowed.add(f"{x:.{d}f}")
            else:
                allowed.update(re.findall(r"\d+", str(v)))
    bad = []
    for m in NUM.findall(answer or ""):
        n = m.replace(",", "").rstrip(".")
        if n in allowed or n.lstrip("0") in allowed or n in {"1", "2", "3", "0"}:
            continue
        bad.append(m)
    return bad


def check(version, run=0):
    total = ok = 0
    problems = []
    for r in load(version, run=run):
        if r["status"] != "answered" or not r.get("answer") or r["n_rows"] > 5:
            continue
        total += 1
        bad = grounded(r["answer"], r["rows_preview"], r["n_rows"], Q[r["id"]])
        if bad:
            problems.append((r["id"], bad, r["answer"]))
        else:
            ok += 1
    return ok, total, problems


if __name__ == "__main__":
    out = {}
    for v in sys.argv[1:] or ["m2", "final"]:
        ok, total, problems = check(v)
        out[v] = {"grounded": ok, "checked": total, "problems": problems}
        print(v, f"{ok}/{total} answers fully grounded")
        for p in problems:
            print("   ", p)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                     "test-data", "results", "faithfulness.json"), "w"), indent=1)
