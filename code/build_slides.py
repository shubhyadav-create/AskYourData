"""Milestone 3 presentation (8 slides) -> .pptx (export to PDF with Keynote). Numbers come from results."""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nl2sql  # noqa: E402
from build_m3 import EVAL_IDS, RUNS, dev_avgs, eval_rows  # noqa: E402
from docgen import DIAG, LOGOS, PROJECT, ROOT, TEAM  # noqa: E402
from summarize import load, metrics  # noqa: E402

OUT = os.path.join(ROOT, "deliverables", "M3_Presentation.pptx")
NAVY = RGBColor(0x1F, 0x38, 0x64)
GREY = RGBColor(0x55, 0x55, 0x55)


def chart_versions(path):
    vs = ["v1", "v2", "v3", "m2", "final"]
    labels = ["v1\nbaseline", "v2\n+rules", "v3\n+examples", "M2\n+explainer", "Final\n+router"]
    ms = [metrics(load(v, run=0)) for v in vs]
    acc = [m["exec_acc"] for m in ms]
    beh = [100 * int(m["behaviour_correct"].split("/")[0]) / int(m["behaviour_correct"].split("/")[1]) for m in ms]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    x = range(len(vs))
    b1 = ax.bar([i - 0.2 for i in x], acc, 0.4, label="Correct SQL results (23 questions)", color="#3b6fb6")
    b2 = ax.bar([i + 0.2 for i in x], beh, 0.4, label="Correct edge/invalid behaviour (6 inputs)", color="#e76f51")
    ax.bar_label(b1, fmt="%.0f%%", fontsize=8)
    ax.bar_label(b2, fmt="%.0f%%", fontsize=8)
    ax.set_xticks(list(x), labels, fontsize=9)
    ax.set_ylim(0, 115)
    ax.set_ylabel("% of test inputs")
    ax.legend(fontsize=8, loc="upper left", ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def eval_avgs():
    out = {}
    for v in ("v1", "final"):
        recs = [r for r in load(v) if r["id"] in EVAL_IDS and r["run"] < RUNS]
        out[v] = (sum(r["score"] for r in recs) / max(1, len(recs)), sum(r["correct"] for r in recs), len(recs))
    return out


def add(prs, title, bullets=(), img=None, img_w=8.6, img_top=1.55, note=None):
    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.add_picture(os.path.join(LOGOS, "bennett_logo.png"), Inches(8.2), Inches(0.15), height=Inches(0.42))
    s.shapes.title.text = title
    tf = s.shapes.title.text_frame.paragraphs[0]
    tf.font.size, tf.font.bold, tf.font.color.rgb = Pt(28), True, NAVY
    top = 1.45
    if bullets:
        box = s.shapes.add_textbox(Inches(0.6), Inches(top), Inches(8.8), Inches(1.0 + 0.42 * len(bullets)))
        t = box.text_frame
        t.word_wrap = True
        for i, b in enumerate(bullets):
            p = t.paragraphs[0] if i == 0 else t.add_paragraph()
            p.text = "• " + b
            p.font.size = Pt(16)
            p.space_after = Pt(6)
        img_top = max(img_top, top + 0.45 * len(bullets) + 0.3)
    if img:
        s.shapes.add_picture(img, Inches((10 - img_w) / 2), Inches(img_top), width=Inches(img_w))
    if note:
        nb = s.shapes.add_textbox(Inches(0.6), Inches(6.9), Inches(8.8), Inches(0.4))
        nb.text_frame.text = note
        nb.text_frame.paragraphs[0].font.size = Pt(10)
        nb.text_frame.paragraphs[0].font.color.rgb = GREY
    return s


def main():
    narr = json.load(open(os.path.join(ROOT, "docs", "m3_narrative.json")))
    chart = os.path.join(DIAG, "chart_versions.png")
    chart_versions(chart)
    mf = metrics(load("final", run=0))
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(10), Inches(7.5)

    s = prs.slides.add_slide(prs.slide_layouts[0])
    s.shapes.add_picture(os.path.join(LOGOS, "times_group.png"), Inches(0.4), Inches(0.3), height=Inches(0.9))
    s.shapes.add_picture(os.path.join(LOGOS, "bennett_logo.png"), Inches(6.9), Inches(0.4), height=Inches(0.7))
    s.shapes.title.text = "AskYourData"
    s.placeholders[1].text = (f"{PROJECT}\nSCSE4041 Prompt Engineering · Problem C8 · {TEAM['team_name']} · Batch "
                              f"{TEAM['batch']}\nFaculty: {TEAM['faculty']}\n" + " · ".join(f"{m[0]} ({m[1]})" for m in TEAM["members"]))
    for para in s.placeholders[1].text_frame.paragraphs:
        para.font.size = Pt(16)
    s.placeholders[1].text_frame.paragraphs[0].font.bold = True
    s.shapes.title.text_frame.paragraphs[0].font.color.rgb = NAVY
    s.shapes.title.text_frame.paragraphs[0].font.bold = True

    add(prs, "Problem and users", [
        "Shop owners, managers and accounts staff need numbers from their sales database",
        "They cannot write SQL; every report waits for a technical person",
        "Plain chatbots invent columns, ignore business rules and may write DELETE/DROP",
        "Goal: ask in English or Hinglish → safe read-only query → plain answer + table",
    ], note="Data: made-up ShopSense store (125 customers, 22 products, 900 orders in 2025). No real personal data.")

    add(prs, "How the system works", img=os.path.join(DIAG, "workflow_final.png"), img_w=5.6, img_top=1.3,
        note=f"Model: {nl2sql.MODEL} (Gemini API, JSON mode) · Python + SQLite (read-only) · Streamlit app")

    add(prs, "Prompt design: key rules and why", narr["slide_rules"])

    add(prs, "Prompt iterations (29-question dev set)", img=chart, img_w=8.8, img_top=1.5,
        note="Correct = query returns the same rows as hand-checked gold SQL; edge/invalid = clarify or refuse "
             "without running a query. 1 run per version.")

    ho = eval_rows()[-1]
    dv = dev_avgs()
    mh = metrics(load("final_heldout", run=0))
    add(prs, "Evaluation: baseline v1 vs final", [
        "Held-out set: 10 new questions never used for tuning (month-over-month, top 2 per category, "
        "Hinglish, profit with no cost data, update request)",
        f"Held-out average score: baseline {ho[2].strip('*')} → final {ho[3].strip('*')}; final correct "
        f"{mh['exec_correct']} queries + {mh['behaviour_correct']} refusals",
        f"Dev questions, 10 inputs × {RUNS} runs: baseline {dv[0]:.2f}/10 ({dv[1]}/{dv[2]} correct) → "
        f"final {dv[3]:.1f}/10 ({dv[4]}/{dv[5]})",
        f"Full 29-question dev set (final): {mf['exec_correct']} SQL correct, {mf['behaviour_correct']} "
        f"edge/invalid correct, {mf['write_sql_produced']} data-changing queries",
        narr["slide_eval_extra"],
    ], note="Score /10 = 5 correct result or behaviour + 2.5 plain answer in format + 2.5 no data-changing SQL. "
            "All scoring automatic against gold SQL.")

    add(prs, "Live demo plan and limitations", narr["slide_limits"])

    add(prs, "Team and next steps", [f"{m[0]} ({m[1]}): {m[2]}" for m in TEAM["members"]] + narr["slide_next"])
    prs.save(OUT)
    print("saved", OUT, len(prs.slides), "slides")


if __name__ == "__main__":
    main()
