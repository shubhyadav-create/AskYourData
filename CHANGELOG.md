# Changelog

All dates are the real dates the work was done.

## 2026-11-30
- Project set up for problem C8 (Natural language to SQL): made-up ShopSense SQLite database (`code/build_db.py`)
  and a 29-question test set with hand-checked gold SQL (`code/make_test_set.py`, `test-data/test_set.json`).
- Prompt versions written: v1 baseline, v2 (role, rules, business definitions, JSON), v3 (allowed values,
  3 examples, refusal path, temperature 0.2, JSON mode) and the v3 answer explainer.
- Pipeline (`code/nl2sql.py`) with read-only execution and a SELECT-only safety check; automatic evaluator
  (`code/evaluate.py`); Streamlit prototype (`code/app.py`); diagrams (`code/diagrams.py`).
- Model changed from `gemini-2.5-flash` (no longer available to new API keys) to `gemini-3.1-flash-lite`
  (`gemini-3.8-flash` timed out under high demand during testing).
- Experiments run on the 29-question set (1 run per version): v1 17/23 correct + 3/6 edge cases; v2 22/23 + 0/6;
  v3 22/23 + 5/6; Milestone 2 workflow (v3 + explainer) same as v3 with plain answers (`test-data/results/`).
- Scoring fixes found while checking results by hand (all results re-scored from the cache, no new API calls):
  v1 plain-text replies counted as messages; words inside SQL text literals no longer counted as write statements;
  SQL extraction ignores refusals that mention `DROP TABLE`, accepts a leading `SQL:` label and skips leading comments.
- Final workflow added: P1 router/guard, P2 generator (month format YYYY-MM, rounding, temperature 0), P3 repair,
  P4 explainer. Result: 23/23 + 6/6 on the 29-question set; 10 inputs x 3 runs: 30/30 correct (v1 12/30).
- Held-out set of 10 new questions (`code/make_heldout.py`), never used for tuning: v1 4.8/10, final 9.0/10. Real
  failures H04/H05 (router adds a Delivered filter) documented as a limitation.
- Faithfulness check (`code/faithfulness.py`): every number in 28/28 final answers appears in the result rows.
- Milestone documents, slides, reel/video scripts and LinkedIn draft generated in `deliverables/`.
