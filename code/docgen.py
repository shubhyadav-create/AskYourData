"""Small helpers to build the milestone documents with python-docx (exported to PDF with MS Word)."""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG = os.path.join(ROOT, "docs", "diagrams")
LOGOS = os.path.join(ROOT, "docs", "logos")

PROJECT = "AskYourData: A Safe Plain-English to SQL Assistant for Small-Shop Staff"
SHORT = "AskYourData"
PROBLEM_ID = "C8 (Natural language to SQL)"
COURSE = "SCSE4041 Prompt Engineering, B.Tech 5th Semester"
TEAM = {
    "team_id": "",
    "team_name": "Team AskYourData",
    "batch": "82 (B81-93)",
    "faculty": "Dr. Indrajeet Gupta",
    "members": [
        ("Shubh Yadav", "S24CSEU2177", "Sole member: prompt design, pipeline code, evaluation, documentation"),
    ],
}
LINKS = {
    "prototype": "https://askyourdata-nl2sql.streamlit.app",
    "repo": "https://github.com/shubhyadav-create/AskYourData",
    "reel": "[REEL LINK - unlisted YouTube / Drive]",
}


class Doc:
    def __init__(self, font=11):
        self.d = Document()
        st = self.d.styles["Normal"]
        st.font.name = "Calibri"
        st.font.size = Pt(font)
        for s in self.d.sections:
            s.left_margin = s.right_margin = Inches(0.8)
            s.top_margin = Inches(1.15)
            s.bottom_margin = Inches(0.7)
            s.header_distance = Inches(0.3)
            self._logo_header(s)

    def _logo_header(self, section):
        """Times Group emblem on the left, Bennett University logo on the right (as in earlier reports)."""
        hdr = section.header
        t = hdr.add_table(rows=1, cols=2, width=Inches(6.9))
        left, right = t.rows[0].cells
        left.width, right.width = Inches(3.45), Inches(3.45)
        left.paragraphs[0].add_run().add_picture(os.path.join(LOGOS, "times_group.png"), height=Inches(0.55))
        rp = right.paragraphs[0]
        rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rp.add_run().add_picture(os.path.join(LOGOS, "bennett_logo.png"), height=Inches(0.5))
        if hdr.paragraphs and not hdr.paragraphs[0].text:
            hdr.paragraphs[0]._p.getparent().remove(hdr.paragraphs[0]._p)

    # text ------------------------------------------------------------
    def h(self, text, level=1):
        return self.d.add_heading(text, level=level)

    def p(self, text="", bold=False, italic=False, size=None, align=None, space_after=4):
        par = self.d.add_paragraph()
        par.paragraph_format.space_after = Pt(space_after)
        self._runs(par, text, bold, italic, size)
        if align == "center":
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return par

    def _runs(self, par, text, bold=False, italic=False, size=None):
        # **bold** markup inside text
        parts = text.split("**")
        for i, part in enumerate(parts):
            if not part:
                continue
            r = par.add_run(part)
            r.bold = bold or (i % 2 == 1)
            r.italic = italic
            if size:
                r.font.size = Pt(size)

    def bullets(self, items, style="List Bullet"):
        for it in items:
            par = self.d.add_paragraph(style=style)
            par.paragraph_format.space_after = Pt(2)
            self._runs(par, it)

    def code(self, text, size=8.5):
        par = self.d.add_paragraph()
        par.paragraph_format.space_after = Pt(6)
        shd = OxmlElement("w:shd")
        for k, v in (("w:val", "clear"), ("w:color", "auto"), ("w:fill", "F3F3F3")):
            shd.set(qn(k), v)
        par._p.get_or_add_pPr().append(shd)
        r = par.add_run(text)
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(size)
        return par

    def img(self, name, width=6.4, caption=None):
        path = name if os.path.isabs(name) else os.path.join(DIAG, name)
        self.d.add_picture(path, width=Inches(width))
        self.d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if caption:
            self.p(caption, italic=True, size=9, align="center")

    def table(self, header, rows, widths=None, size=9, header_fill="1F3864"):
        t = self.d.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(header):
            c = t.rows[0].cells[i]
            c.text = ""
            r = c.paragraphs[0].add_run(str(h))
            r.bold = True
            r.font.size = Pt(size)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            shd = OxmlElement("w:shd")
            for k, v in (("w:val", "clear"), ("w:color", "auto"), ("w:fill", header_fill)):
                shd.set(qn(k), v)
            c._tc.get_or_add_tcPr().append(shd)
        for row in rows:
            cells = t.add_row().cells
            for i, v in enumerate(row):
                cells[i].text = ""
                self._runs(cells[i].paragraphs[0], str(v), size=size)
        if widths:
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Inches(w)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def kv(self, rows, size=10):
        t = self.d.add_table(rows=0, cols=2)
        t.style = "Table Grid"
        for k, v in rows:
            c = t.add_row().cells
            c[0].text = ""
            r = c[0].paragraphs[0].add_run(k)
            r.bold = True
            r.font.size = Pt(size)
            c[1].text = ""
            self._runs(c[1].paragraphs[0], v, size=size)
            c[0].width, c[1].width = Inches(1.9), Inches(4.9)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    def page_break(self):
        self.d.add_page_break()

    def save(self, path):
        self.d.save(path)
        return path


def cover(doc, title_line, extra_rows=()):
    doc.d.add_picture(os.path.join(LOGOS, "bennett_crest.jpeg"), width=Inches(1.5))
    doc.d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.p("BENNETT UNIVERSITY", bold=True, size=18, align="center")
    doc.p("School of Computer Science Engineering and Technology", size=11, align="center")
    doc.p(COURSE, size=11, align="center", space_after=16)
    doc.p(title_line, bold=True, size=15, align="center")
    doc.p(PROJECT, bold=True, size=13, align="center", space_after=16)
    rows = [("Team ID", TEAM["team_id"]), ("Team name", TEAM["team_name"]), ("Project title", PROJECT),
            ("Problem ID", PROBLEM_ID), ("Batch", TEAM["batch"]), ("Faculty", TEAM["faculty"])]
    rows += list(extra_rows)
    doc.kv(rows)
    doc.table(["Member", "Enrollment no.", "Role"], TEAM["members"], widths=[2.0, 1.6, 3.2], size=10)
