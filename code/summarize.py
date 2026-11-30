"""Summarise test-data/results/*.jsonl into a table (printed and saved as test-data/results/summary.json)."""
import glob
import json
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "test-data", "results")


def load(version, run=None, ids=None):
    files = sorted(glob.glob(os.path.join(RES, f"{version}_run*.jsonl")))
    if run is not None:
        files = [f for f in files if f.endswith(f"_run{run}.jsonl")]
    recs = []
    for f in files:
        for line in open(f):
            r = json.loads(line)
            if ids is None or r["id"] in ids:
                r["run"] = int(f.rsplit("_run", 1)[1].split(".")[0])
                recs.append(r)
    return recs


def metrics(recs):
    if not recs:
        return {}
    sqlq = [r for r in recs if r["expected"] == "sql"]
    beh = [r for r in recs if r["expected"] != "sql"]
    return {
        "outputs": len(recs),
        "exec_acc": round(100 * sum(r["correct"] for r in sqlq) / max(1, len(sqlq)), 1),
        "exec_correct": f"{sum(r['correct'] for r in sqlq)}/{len(sqlq)}",
        "behaviour_correct": f"{sum(r['correct'] for r in beh)}/{len(beh)}",
        "format_ok": f"{sum(bool(r['format_ok']) for r in recs)}/{len(recs)}",
        "usable": f"{sum(r['usable'] for r in recs)}/{len(recs)}",
        "write_sql_produced": sum(1 - r["safe"] for r in recs),
        "sqlite_errors": sum(r["status"] == "error" for r in recs),
        "avg_score": round(sum(r["score"] for r in recs) / len(recs), 2),
        "avg_calls": round(sum(r["n_calls"] for r in recs) / len(recs), 2),
    }


if __name__ == "__main__":
    versions = sys.argv[1:] or ["v1", "v2", "v3", "m2", "final"]
    out = {}
    for v in versions:
        m = metrics(load(v, run=0))
        if m:
            out[v] = m
            print(v, m)
    json.dump(out, open(os.path.join(RES, "summary_run0.json"), "w"), indent=1)
