"""Draw the project diagrams (PNG) into docs/diagrams/ with matplotlib."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "diagrams")
os.makedirs(OUT, exist_ok=True)

C = {"llm": "#dbe7f7", "code": "#e3f1e4", "io": "#fdf0d5", "stop": "#f8dcdc", "ui": "#ece3f5", "sub": "#ffffff"}


def box(ax, x, y, w, h, text, kind, fs=9):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=C[kind], ec="#333", lw=1.1))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, wrap=True)


def arrow(ax, x1, y1, x2, y2, label="", color="#333", ls="-"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2, linestyle=ls, shrinkA=2, shrinkB=2))
    if label:
        ax.text((x1 + x2) / 2 + 0.05, (y1 + y2) / 2, label, fontsize=7.5, color=color, ha="left", va="center")


def legend(ax, x, y):
    for i, (k, t) in enumerate([("llm", "LLM prompt (Gemini)"), ("code", "Python code"), ("io", "Input / output"),
                                ("stop", "Stops with a message")]):
        ax.add_patch(FancyBboxPatch((x + i * 2.3, y), 0.3, 0.22, boxstyle="round,pad=0.01", fc=C[k], ec="#333"))
        ax.text(x + i * 2.3 + 0.4, y + 0.11, t, fontsize=7.5, va="center")


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def save(fig, name, title):
    fig.suptitle(title, fontsize=11, weight="bold", y=0.98)
    fig.savefig(os.path.join(OUT, name), dpi=170, bbox_inches="tight")
    plt.close(fig)


def workflow_final():
    fig, ax = canvas(10, 7.2)
    box(ax, 5, 6.6, 3.6, 0.5, "User question (English / Hinglish)", "io")
    box(ax, 5, 5.6, 3.6, 0.7, "P1  Router & guard\nintent + rewritten question", "llm")
    box(ax, 8.6, 5.6, 2.4, 0.9, "Clarifying question\nor polite refusal", "stop")
    box(ax, 5, 4.4, 3.6, 0.7, "P2  SQL generator\nschema + values + rules + examples", "llm")
    box(ax, 5, 3.2, 3.6, 0.7, "Safety check + run on\nread-only SQLite", "code")
    box(ax, 1.5, 3.2, 2.4, 0.7, "P3  SQL repair\n(max 2 tries)", "llm")
    box(ax, 5, 2.0, 3.6, 0.7, "P4  Answer explainer\nonly numbers from the rows", "llm")
    box(ax, 5, 0.8, 3.6, 0.6, "Answer + how + SQL + table", "io")
    arrow(ax, 5, 6.35, 5, 5.95)
    arrow(ax, 6.8, 5.6, 7.4, 5.6)
    ax.text(7.1, 5.78, "not answerable", fontsize=7.5, ha="center")
    arrow(ax, 5, 5.25, 5, 4.75, "answerable")
    arrow(ax, 5, 4.05, 5, 3.55)
    arrow(ax, 3.2, 3.38, 2.7, 3.38)
    ax.text(2.95, 3.6, "error / blocked", fontsize=7.5, ha="center")
    arrow(ax, 2.7, 3.02, 3.2, 3.02, ls="--")
    ax.text(2.95, 2.8, "fixed SQL (re-checked)", fontsize=7.5, ha="center")
    arrow(ax, 5, 2.85, 5, 2.35, "rows")
    arrow(ax, 5, 1.65, 5, 1.1)
    legend(ax, 0.3, 0.05)
    save(fig, "workflow_final.png", "Final prompt workflow (Milestone 3)")


def workflow_m2():
    fig, ax = canvas(10, 4.6)
    box(ax, 1.2, 2.6, 2.0, 0.8, "User\nquestion", "io")
    box(ax, 3.7, 2.6, 2.4, 1.0, "SQL prompt v3\nJSON {sql, explanation}", "llm")
    box(ax, 6.3, 2.6, 2.2, 1.0, "Safety check +\nread-only run", "code")
    box(ax, 8.8, 2.6, 2.0, 1.0, "Answer\nexplainer", "llm")
    box(ax, 3.7, 0.9, 2.4, 0.8, "sql = null:\nshow explanation", "stop")
    box(ax, 6.3, 0.9, 2.2, 0.8, "Error shown\n(no retry)", "stop")
    box(ax, 8.8, 0.9, 2.0, 0.8, "Answer + SQL\n+ table", "io")
    arrow(ax, 2.2, 2.6, 2.5, 2.6)
    arrow(ax, 4.9, 2.6, 5.2, 2.6, "sql")
    arrow(ax, 7.4, 2.6, 7.8, 2.6, "rows")
    arrow(ax, 3.7, 2.1, 3.7, 1.3)
    arrow(ax, 6.3, 2.1, 6.3, 1.3)
    arrow(ax, 8.8, 2.1, 8.8, 1.3)
    legend(ax, 0.3, 4.1)
    save(fig, "workflow_m2.png", "Milestone 2 prompt workflow (2 prompts)")


def decomposition():
    fig, ax = canvas(10, 4.6)
    box(ax, 5, 4.0, 5.4, 0.6, "Answer a staff question from the store database", "io", 10)
    subs = [("Understand the\nquestion", 1.2, ["fix spelling / Hinglish", "resolve dates", "detect ambiguity"]),
            ("Decide if it\nis allowed", 3.7, ["write request?", "data not stored?", "off-topic?"]),
            ("Write the\nquery", 6.3, ["map words to columns", "apply business rules", "fix errors"]),
            ("Explain the\nresult", 8.8, ["plain sentence", "no invented numbers", "say how"])]
    for title, x, items in subs:
        box(ax, x, 2.8, 2.1, 0.75, title, "llm")
        arrow(ax, 5, 3.7, x, 3.18)
        for i, it in enumerate(items):
            box(ax, x, 1.75 - i * 0.6, 2.1, 0.45, it, "sub", 8)
        arrow(ax, x, 2.42, x, 1.98)
    ax.text(1.2, 0.15, "P1", ha="center", fontsize=9, weight="bold")
    ax.text(3.7, 0.15, "P1 + code check", ha="center", fontsize=9, weight="bold")
    ax.text(6.3, 0.15, "P2 + P3", ha="center", fontsize=9, weight="bold")
    ax.text(8.8, 0.15, "P4", ha="center", fontsize=9, weight="bold")
    save(fig, "task_decomposition.png", "Task decomposition and which prompt handles each part")


def io_flow():
    fig, ax = canvas(10, 3.6)
    items = [("Input", "question\n+ today's date", "io"), ("Context added", "schema, column values,\nbusiness rules, 3 examples", "code"),
             ("LLM output 1", "JSON intent +\nclear question", "llm"), ("LLM output 2", "JSON {sql,\nexplanation}", "llm"),
             ("Database", "columns + rows\n(max 200)", "code"), ("Final output", "answer, how,\nSQL, table", "io")]
    for i, (h, t, k) in enumerate(items):
        x = 0.85 + i * 1.66
        ax.text(x, 2.75, h, ha="center", fontsize=8.5, weight="bold")
        box(ax, x, 1.9, 1.45, 1.1, t, k, 8)
        if i:
            arrow(ax, x - 1.66 + 0.73, 1.9, x - 0.73, 1.9)
    save(fig, "input_output_flow.png", "Input-output flow")


def architecture():
    fig, ax = canvas(10, 4.4)
    box(ax, 1.3, 2.2, 2.0, 1.4, "Shop staff\n(browser)", "io")
    box(ax, 4.0, 2.2, 2.4, 1.8, "Streamlit app\ncode/app.py\nquestion box,\nexamples, results", "ui")
    box(ax, 7.0, 3.2, 2.6, 1.0, "nl2sql.py pipeline\nprompts/final/*.txt", "code")
    box(ax, 7.0, 1.2, 2.6, 1.0, "SQLite shopsense.db\n(read-only mode)", "code")
    box(ax, 9.3, 3.2, 1.2, 1.0, "Gemini\n3.1 Flash-\nLite API", "llm", 8)
    arrow(ax, 2.3, 2.2, 2.8, 2.2)
    arrow(ax, 5.2, 2.6, 5.7, 3.1)
    arrow(ax, 8.3, 3.3, 8.7, 3.3)
    ax.text(8.5, 3.85, "prompt /\nJSON reply", fontsize=7, ha="center")
    arrow(ax, 8.7, 3.05, 8.3, 3.05)
    arrow(ax, 7.0, 2.7, 7.0, 1.7, "SELECT only")
    ax.text(5.6, 0.35, "API key kept in .env / Streamlit secrets (never in the repository). "
            "Responses cached in test-data/llm_cache.jsonl.", fontsize=7.5, ha="center")
    save(fig, "system_architecture.png", "System architecture")


if __name__ == "__main__":
    workflow_final()
    workflow_m2()
    decomposition()
    io_flow()
    architecture()
    print(sorted(os.listdir(OUT)))
