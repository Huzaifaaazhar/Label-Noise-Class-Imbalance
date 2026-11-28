"""Word helpers for the manuscript: reuses the styles, header and footer of the team's earlier draft."""
import re
from copy import deepcopy
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
WIDTH = 6.8                                          # US Letter minus 0.85 in margins


def T(name, **kw):
    return pd.read_csv(RES / "tables" / f"{name}.csv", **kw)


class Paper:
    def __init__(self, template, footer):
        self.d = Document(template)
        body = self.d.element.body
        for child in list(body):
            if child.tag != qn("w:sectPr"):
                body.remove(child)
        foot = self.d.sections[0].footer.paragraphs[0]
        first = foot.runs[0]
        first.text = footer
        self.table_no = self.figure_no = self.equation_no = 0

    def _runs(self, par, text, size=None):
        for token in re.split(r"(\*\*[^*]+\*\*|_\{[^}]*\}|(?<![\w*])\*[^*\n]+\*(?![\w*]))", text):
            if not token:
                continue
            if token.startswith("**"):
                r = par.add_run(token[2:-2])
                r.bold = True
            elif token.startswith("_{"):
                r = par.add_run(token[2:-1])
                r.font.subscript = True
            elif token.startswith("*") and token.endswith("*") and len(token) > 2:
                r = par.add_run(token[1:-1])
                r.italic = True
            else:
                r = par.add_run(token)
            if size:
                r.font.size = Pt(size)
        return par

    def center(self, text, size, bold=False, italic=False, after=2):
        par = self.d.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_after = Pt(after)
        r = par.add_run(text)
        r.font.size, r.bold, r.italic = Pt(size), bold, italic
        return par

    def h(self, text, level=1):
        return self.d.add_heading(text, level)

    def p(self, text, justify=True):
        par = self.d.add_paragraph()
        if justify:
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        par.paragraph_format.space_after = Pt(5)
        return self._runs(par, text)

    def bullets(self, items, style="List Bullet"):
        for item in items:
            self._runs(self.d.add_paragraph(style=style), item)

    def items(self, items):
        """Hanging-indent list with typed labels, e.g. ('RQ1.', 'text')."""
        for label, text in items:
            par = self.d.add_paragraph()
            par.paragraph_format.left_indent = Inches(0.55)
            par.paragraph_format.first_line_indent = Inches(-0.4)
            par.paragraph_format.space_after = Pt(2)
            par.paragraph_format.tab_stops.add_tab_stop(Inches(0.55))
            self._runs(par, f"**{label}**\t{text}")

    def table(self, caption, rows, widths=None, size=8.5, note=None, align_first_left=True):
        self.table_no += 1
        cap = self.d.add_paragraph(style="Caption")
        cap.paragraph_format.keep_with_next = True
        cap.add_run(f"Table {self.table_no}. {caption}")
        t = self.d.add_table(rows=len(rows), cols=len(rows[0]))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row in enumerate(rows):
            pr = t.rows[i]._tr.get_or_add_trPr()
            pr.append(OxmlElement("w:cantSplit"))
            if i == 0:
                pr.append(OxmlElement("w:tblHeader"))
            for j, value in enumerate(row):
                cell = t.rows[i].cells[j]
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(0)
                par.paragraph_format.line_spacing = 1.0
                if i < len(rows) - 1:
                    par.paragraph_format.keep_with_next = True
                par.alignment = WD_ALIGN_PARAGRAPH.LEFT if (j == 0 and align_first_left) else WD_ALIGN_PARAGRAPH.CENTER
                self._runs(par, f"**{value}**" if i == 0 and value else str(value), size=size)
                if i == 0:
                    shade = OxmlElement("w:shd")
                    shade.set(qn("w:val"), "clear")
                    shade.set(qn("w:fill"), "E7ECF5")
                    cell._tc.get_or_add_tcPr().append(shade)
        for row, values in zip(t.rows, rows):               # a row with text only in its first cell is a group heading
            if len(values) > 1 and values[0] and not any(values[1:]):
                merged = row.cells[0].merge(row.cells[-1])
                for extra in merged.paragraphs[1:]:
                    extra._p.getparent().remove(extra._p)
        if widths:
            t.autofit = False
            for row in t.rows:
                if len({id(c._tc) for c in row.cells}) == len(widths):
                    for cell, w in zip(row.cells, widths):
                        cell.width = Inches(w)
            for col, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
                col.set(qn("w:w"), str(int(w * 1440)))
        tail = self.d.add_paragraph()
        tail.paragraph_format.space_after = Pt(4)
        if note:
            r = tail.add_run(note)
            r.font.size, r.italic = Pt(8), True
        return self.table_no

    def figure(self, name, caption, width=WIDTH):
        self.figure_no += 1
        par = self.d.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.keep_with_next = True
        par.add_run().add_picture(str(RES / "figures" / f"{name}.png"), width=Inches(width))
        cap = self.d.add_paragraph(style="Caption")
        cap.add_run(f"Figure {self.figure_no}. {caption}")
        return self.figure_no

    def equation(self, *parts):
        """Native Word equation, numbered on the right."""
        self.equation_no += 1
        par = self.d.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        math = etree.SubElement(par._p, f"{{{M}}}oMath")
        for part in parts:
            math.append(deepcopy(part))
        par.add_run(f"      ({self.equation_no})")
        return self.equation_no

    def save(self, path):
        self.d.save(path)
        print("saved", path)


def _el(tag, *children):
    e = etree.Element(f"{{{M}}}{tag}", nsmap={"m": M})
    for c in children:
        e.append(deepcopy(c))
    return e


def mr(text):
    t = _el("t")
    t.text = text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return _el("r", t)


def mfrac(num, den):
    return _el("f", _el("num", *num), _el("den", *den))


def msub(base, sub):
    return _el("sSub", _el("e", mr(base)), _el("sub", mr(sub)))
