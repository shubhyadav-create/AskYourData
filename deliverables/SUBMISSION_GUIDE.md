# Submission guide — AskYourData (SCSE4041 mini project, problem C8)

## Details already filled in
Team name **Team AskYourData** · Batch **82 (B81-93)** · Faculty **Dr. Indrajeet Gupta** · one member: **Shubh Yadav
(S24CSEU2177)**, 100%. The Team ID is left blank on every cover page. If you get one later, set `team_id` in
`code/docgen.py` and rebuild:
```bash
cd "/Users/shubh/AI project/PromptEng_NL2SQL" && .venv/bin/python code/build_m1.py && .venv/bin/python code/build_m2.py && .venv/bin/python code/build_m3.py && .venv/bin/python code/build_slides.py
```
```bash
cd "/Users/shubh/AI project/PromptEng_NL2SQL" && code/to_pdf.sh deliverables/M1_AskYourData_Proposal.docx deliverables/M2_AskYourData.docx deliverables/TeamAskYourData_ResearchAbstract.docx deliverables/AskYourData_B81-93.docx
```
Still placeholders: the 3 links (prototype, GitHub, reel) — fill `LINKS` in `code/docgen.py` once you have them.

## Milestone 1 (8 marks)
| Item | File |
|---|---|
| Proposal (components 1–9; feedback section removed) | `M1_AskYourData_Proposal.pdf` |
| Feedback section | Removed (no feedback was collected) |

## Milestone 2 (12 marks) — Microsoft Form, team leader only
| Form item | What to give |
|---|---|
| Q10 number of prompts | **2** (SQL generator v3, answer explainer) |
| Q17 number of test inputs | **14** (rows in the Section 4 table) |
| Q18 number of prompt versions | **3** (v1, v2, v3) |
| Q19 prototype status | **Some modules working** (router and repair were "Not started" at M2) |
| Q20 working modules | Question box and example buttons (Streamlit) · SQL generator prompt (v3) · Safety check and read-only execution · Answer explainer prompt · Automatic evaluator |
| Q9 tool and model | Gemini API, gemini-3.1-flash-lite |
| Q15/Q16 supporting document | Research abstract → `TeamAskYourData_ResearchAbstract.pdf` |
| Q21 Milestone 2 PDF | `M2_AskYourData.pdf` (add the Team ID to the name if you get one) |
| Q11 prototype link | Deploy on Streamlit Community Cloud (steps in README) and test it in an incognito window |
| Q12 repository link | Push this folder to a **public** GitHub repo. `.env` is git-ignored; check that no key is visible. Replace the Section 5 figure with a real GitHub screenshot if you like. |
| Q13/Q14 reel | Record using `M2_Reel_Script.md` (90–150 s, real runs only), upload unlisted, enter the exact seconds |

## Milestone 3 (10 marks)
| Item | File |
|---|---|
| Final report (≤ 6 pages + cover) | `AskYourData_B81-93.pdf` (the form wants TeamID_Batch.pdf — add the Team ID in front if you get one) |
| Slides (8) | `M3_Presentation.pdf` |
| LinkedIn post | `M3_LinkedIn_Post.md` (draft — post it from your account and add the links) |
| YouTube video 3–5 min | `M3_YouTube_Script.md` |
| Live demo on the call | `streamlit run code/app.py` (or the deployed link). Test the internet and the API key before the call. |

## Viva prep: questions you should be able to answer
- Why "revenue = Delivered orders only" is written in the prompt (v1 counted cancelled orders: N06, N07, N10, N16 wrong).
- Why v2 got 0/6 edge cases (no way to say "I can't", so it faked refusals as `SELECT 'Operation not permitted'`).
- Why the router is a separate prompt (E04 "best customers" was guessed in M2; now it asks).
- Why the database is opened read-only even though the prompt says "only SELECT" (never trust model output; v1 wrote DELETE).
- How scoring works (run generated SQL, compare rows with gold SQL; 5 + 2.5 + 2.5 points).
- Where it still fails (H04: 26 instead of 34, because P1 added a Delivered filter) and the fix.
- Why there is a held-out set (the 29 dev questions were used while tuning, so their 100% flatters the system).
