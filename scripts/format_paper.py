"""Typeset the final manuscript for submission (layout only; no wording, number or equation is edited).

Reads the manuscript written by paper_build.py and the author details in Authors.md, and writes an A4 copy with a title
page, a table of contents and consistent styles to submission/Final_Formatted/.

    python scripts/format_paper.py [pages.json]     # pages.json: {heading: page}, used to prefill the contents page
"""
import hashlib
import json
import re
import sys
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor, Twips
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "submission" / "Label_Noise_Class_Imbalance_Research_Paper_Final.docx"
OUT = ROOT / "submission" / "Final_Formatted" / "Final_Research_Paper_Formatted.docx"
LOGO = ROOT / "media" / "FAST-NU.png"
FONT = "Times New Roman"
TEXT_W = 11906 - 2 * 1440                                  # A4 width minus 1 in margins, in twips
RUNNING_TITLE = "Label Noise and Class Imbalance on Tabular Machine Learning"
UNIVERSITY = "National University of Computer and Emerging Sciences"      # from the logo and the manuscript
CAMPUS = "FAST-NUCES, Karachi Campus, Pakistan"                           # from the manuscript affiliation
NUMERIC = re.compile(r"^[\d\s.,%±+\-−–\[\]()/<>=]+$")


def W(tag, **attrs):
    e = OxmlElement("w:" + tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e


def read_authors(path):
    text = path.read_text(encoding="utf-8")

    def one(pattern):
        m = re.search(pattern, text, re.M)
        if not m:
            raise SystemExit(f"Authors.md: nothing matches {pattern!r}")
        return m.group(1).strip().rstrip(".")

    info = {"course": one(r"course of (.+?) \(DS\d+\)"), "code": one(r"^Course Code:\s*(.+)$"),
            "degree": one(r"students of (.+?) \(MSDS\) program"), "program": one(r"^Program:\s*(.+)$"),
            "section": one(r"^Section:\s*(.+)$"), "instructor": one(r"^Instructor:\s*(.+)$"),
            "instructor_email": one(r"^Instructor Email:\s*(\S+)")}
    students = re.findall(r"Name:\s*(.+?)\.?\s*\nRoll No:\s*(.+?)\.?\s*\nEmail:\s*(\S+)", text)
    if len(students) != 2:
        raise SystemExit(f"Authors.md: expected 2 student co-authors, found {len(students)}")
    return info, students


# ---------------------------------------------------------------- styles
def define(doc, name, size=12, bold=False, italic=False, align=AL.LEFT, before=0, after=0, line=1.0, left=0, first=0,
           keep=False, base="Normal", style_id=None):
    styles = doc.styles
    s = styles[name] if name in [x.name for x in styles] else styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    if style_id:                                             # a Word built-in: Word's own contents update must find it
        s.style_id = style_id
        s.element.attrib.pop(qn("w:customStyle"), None)
    if name != "Normal":
        s.base_style = styles[base]
    f = s.font
    f.size, f.bold, f.italic, f.color.rgb = Pt(size), bold, italic, RGBColor(0, 0, 0)
    fonts = s.element.get_or_add_rPr().get_or_add_rFonts()
    fonts.attrib.clear()                                     # drops theme fonts inherited from the template
    for k in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn("w:" + k), FONT)
    pf = s.paragraph_format
    pf.alignment, pf.space_before, pf.space_after, pf.line_spacing = align, Pt(before), Pt(after), line
    pf.left_indent, pf.first_line_indent = Inches(left), Inches(first)
    pf.keep_with_next, pf.widow_control = keep, True
    return s


def styles(doc):
    define(doc, "Normal", align=AL.JUSTIFY, after=6, line=1.5)
    define(doc, "Heading 1", 14, bold=True, before=18, after=8, line=1.15, keep=True)
    define(doc, "Heading 2", 12, bold=True, before=12, after=6, line=1.15, keep=True)
    define(doc, "Heading 3", 12, bold=True, italic=True, before=10, after=4, line=1.15, keep=True)
    define(doc, "Body Left", base="Normal", after=6, line=1.5)
    define(doc, "Keywords", before=6, after=6, line=1.5)
    define(doc, "List Bullet", align=AL.JUSTIFY, after=4, line=1.5)
    s = define(doc, "Labelled List", align=AL.JUSTIFY, after=4, line=1.5, left=0.85, first=-0.55)
    s.paragraph_format.tab_stops.add_tab_stop(Inches(0.85))
    define(doc, "Caption", 11, align=AL.CENTER, before=6, after=14)
    define(doc, "Table Caption", 11, align=AL.CENTER, before=12, after=6, keep=True, base="Caption")
    define(doc, "Figure", align=AL.CENTER, before=8, keep=True)
    define(doc, "Table Text", 10)
    define(doc, "Table Note", 10, italic=True, before=4, after=12)
    define(doc, "Table Spacer", 6, after=6)
    define(doc, "Equation", align=AL.CENTER)
    define(doc, "Reference", after=6, left=0.5, first=-0.5).paragraph_format.keep_together = True
    define(doc, "Contents Title", 14, bold=True, align=AL.CENTER, after=18)
    for level, (left, before, size) in enumerate([(0, 5, 12), (0.35, 0, 11.5)], start=1):
        s = define(doc, f"toc {level}", size, before=before, left=left, style_id=f"TOC{level}")
        s.paragraph_format.tab_stops.add_tab_stop(Twips(TEXT_W), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    define(doc, "Header", 9, align=AL.RIGHT)
    define(doc, "Footer", 11, align=AL.CENTER)
    for name, kw in {"Cover University": dict(size=16, bold=True, after=4), "Cover Campus": dict(size=13, after=54),
                     "Cover Title": dict(size=22, bold=True, after=14, line=1.1),
                     "Cover Subtitle": dict(size=14, italic=True, after=60), "Cover Name": dict(size=13, bold=True, after=3),
                     "Cover Detail": dict(size=12, after=3)}.items():
        define(doc, name, align=AL.CENTER, **kw)
    link = doc.styles.add_style("Hyperlink", WD_STYLE_TYPE.CHARACTER)
    link.element.attrib.pop(qn("w:customStyle"), None)
    link.font.color.rgb = RGBColor(0, 0, 0)


# ---------------------------------------------------------------- paragraph helpers
def clean(par, style=None):
    """Drop direct formatting so the style governs; bold, italic and sub/superscript are kept."""
    pPr = par._p.pPr
    if pPr is not None:
        for child in list(pPr):
            if child.tag not in (qn("w:pStyle"), qn("w:sectPr")):
                pPr.remove(child)
    for rPr in par._p.iter(qn("w:rPr")):
        for child in list(rPr):
            if child.tag in (qn("w:rFonts"), qn("w:sz"), qn("w:szCs"), qn("w:color"), qn("w:shd")):
                rPr.remove(child)
    if style:
        par.style = style


def run_el(text, rPr=None):
    r = W("r")
    if rPr is not None:
        r.append(deepcopy(rPr))
    t = W("t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    return r


def hyperlink(par, url, text, before=None, rPr=None):
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), par.part.relate_to(url, RT.HYPERLINK, is_external=True))
    props = deepcopy(rPr) if rPr is not None else W("rPr")
    props.insert(0, W("rStyle", val="Hyperlink"))
    link.append(run_el(text, props))
    if before is None:
        par._p.append(link)
    else:
        before.addprevious(link)


def linkify(par):
    for r in list(par._p.findall(qn("w:r"))):
        text = "".join(t.text or "" for t in r.findall(qn("w:t")))
        if "http" not in text:
            continue
        rPr, pos = r.find(qn("w:rPr")), 0
        for m in re.finditer(r"https?://\S+", text):
            url = m.group(0)
            while url[-1] in ".,;" or (url[-1] == ")" and url.count(")") > url.count("(")):
                url = url[:-1]
            r.addprevious(run_el(text[pos:m.start()], rPr))
            hyperlink(par, url, url, before=r, rPr=rPr)
            pos = m.start() + len(url)
        r.addprevious(run_el(text[pos:], rPr))
        par._p.remove(r)


def bold_label(par):
    """'Table 1. Closest studies' -> bold 'Table 1.', plain remainder; same characters."""
    m = re.match(r"((?:Table|Figure) \d+\.)(.*)", par.text, re.S)
    for r in list(par._p.findall(qn("w:r"))):
        par._p.remove(r)
    par.add_run(m.group(1)).bold = True
    par.add_run(m.group(2))


# ---------------------------------------------------------------- tables
def borders(tag, **sides):
    box = W(tag)
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if side in sides:
            size, colour = sides[side]
            box.append(W(side, val="single", sz=size, space=0, color=colour) if size else W(side, val="nil"))
    return box


def table_props(tbl, widths, tbl_borders, margins=(40, 72)):
    old = tbl.tblPr
    pr = W("tblPr")
    pr.append(W("tblW", w=sum(widths), type="dxa"))
    pr.append(W("jc", val="center"))
    pr.append(tbl_borders)
    pr.append(W("tblLayout", type="fixed"))
    mar = W("tblCellMar")
    for side, value in (("top", margins[0]), ("left", margins[1]), ("bottom", margins[0]), ("right", margins[1])):
        mar.append(W(side, w=value, type="dxa"))
    pr.append(mar)
    tbl.replace(old, pr)
    for col, w in zip(tbl.tblGrid.findall(qn("w:gridCol")), widths):
        col.set(qn("w:w"), str(w))


def cell_props(tc, width, valign="center", edge=None, span=1):
    old = tc.find(qn("w:tcPr"))
    if old is not None:
        tc.remove(old)
    pr = W("tcPr")
    pr.append(W("tcW", w=width, type="dxa"))
    if span > 1:
        pr.append(W("gridSpan", val=span))
    if edge:
        pr.append(borders("tcBorders", **edge))
    pr.append(W("vAlign", val=valign))
    tc.insert(0, pr)


def cell_text(tc):
    return " ".join("".join(t.text or "" for t in p.iter(qn("w:t"))) for p in tc.findall(qn("w:p"))).strip()


def column_widths(grid, ncols):
    """Widths (twips) from Times New Roman metrics so that numbers do not wrap; returns widths, font size, numeric flags."""
    fonts = {b: ImageFont.truetype(rf"C:\Windows\Fonts\times{'bd' if b else ''}.ttf", 200) for b in (False, True)}
    full = [row for row in grid if len(row) == ncols]
    numeric = [sum(bool(NUMERIC.match(r[j])) for r in full[1:]) > 0.7 * (len(full) - 1) for j in range(ncols)]
    for wrap_intervals in (False, True):
        for size in (10.5, 10, 9.5, 9, 8.5):
            def width(s, bold=False):
                return int(fonts[bold].getlength(s) / 200 * size * 20) + 180
            low, want = [], []
            for j in range(ncols):
                lo, hi = [], []
                for i, row in enumerate(full):
                    s, head = row[j], i == 0
                    if head:
                        pieces = s.split()
                    elif numeric[j]:
                        pieces = re.split(r"\s(?=\[)", s) if wrap_intervals else [s]
                    else:
                        pieces = s.split()
                    lo += [width(x, head) for x in pieces] or [180]
                    hi.append(width(s, head))
                low.append(max(lo))
                want.append(max(hi))
            if sum(low) <= TEXT_W:
                if sum(want) <= TEXT_W:
                    out = [w * TEXT_W / sum(want) for w in want]
                else:
                    spare = TEXT_W - sum(low)
                    gap = [h - l for h, l in zip(want, low)]
                    out = [l + spare * g / sum(gap) for l, g in zip(low, gap)]
                out = [int(w) for w in out]
                out[-1] += TEXT_W - sum(out)
                return out, size, numeric
    raise SystemExit(f"table cannot fit the page: {grid[0]}")


def style_table(table, has_note):
    tbl = table._tbl
    rows = tbl.findall(qn("w:tr"))
    ncols = len(tbl.tblGrid.findall(qn("w:gridCol")))
    grid = [[cell_text(tc) for tc in tr.findall(qn("w:tc"))] for tr in rows]
    widths, size, numeric = column_widths(grid, ncols)
    table_props(tbl, widths, borders("tblBorders", top=(12, "000000"), bottom=(12, "000000"), left=(0, ""), right=(0, ""),
                                     insideH=(2, "BFBFBF"), insideV=(0, "")))
    for i, tr in enumerate(rows):
        old = tr.find(qn("w:trPr"))
        if old is not None:
            tr.remove(old)
        trPr = W("trPr")
        trPr.append(W("cantSplit"))
        if i == 0:
            trPr.append(W("tblHeader"))
        tr.insert(0, trPr)
        cells = tr.findall(qn("w:tc"))
        group = len(cells) < ncols
        for j, tc in enumerate(cells):
            edge = None
            if i == 0:
                edge = {"bottom": (8, "000000")}
            elif group:
                edge = {"top": (6, "000000"), "bottom": (6, "000000")}
            cell_props(tc, TEXT_W if group else widths[j], "bottom" if i == 0 else "center", edge, ncols if group else 1)
            for p in tc.findall(qn("w:p")):
                par = Paragraph(p, table)
                clean(par, "Table Text")
                par.alignment = AL.CENTER if (not group and numeric[j]) else AL.LEFT
                # whole table stays on one page where it fits; the header row repeats if it cannot
                par.paragraph_format.keep_with_next = i < len(rows) - 1 or has_note
                for run in par.runs:
                    if size != 10:
                        run.font.size = Pt(size)
                    if i == 0:
                        run.bold = True
    return size


def equation_table(doc, par):
    """Move a displayed equation into a borderless row: equation centred, number at the right margin."""
    math = par._p.find(qn("m:oMath"))
    number = "".join(t.text or "" for t in par._p.iter(qn("w:t"))).strip()
    side = 720
    widths = [side, TEXT_W - 2 * side, side]
    table = doc.add_table(rows=1, cols=3)
    tbl = table._tbl
    table_props(tbl, widths, borders("tblBorders", **{s: (0, "") for s in ("top", "left", "bottom", "right", "insideH", "insideV")}),
                margins=(100, 0))
    tr = tbl.findall(qn("w:tr"))[0]
    trPr = tr.get_or_add_trPr()
    trPr.append(W("cantSplit"))
    for j, tc in enumerate(tr.findall(qn("w:tc"))):
        cell_props(tc, widths[j])
        cp = Paragraph(tc.find(qn("w:p")), table)
        cp.style = "Equation"
        if j == 1:
            block, props, jc = OxmlElement("m:oMathPara"), OxmlElement("m:oMathParaPr"), OxmlElement("m:jc")
            jc.set(qn("m:val"), "center")
            props.append(jc)
            block.append(props)
            block.append(deepcopy(math))
            cp._p.append(block)
        if j == 2:
            cp.alignment = AL.RIGHT
            cp.add_run(number)
    previous = par._p.getprevious()
    if previous is not None and previous.tag == qn("w:tbl") and previous.find(".//" + qn("m:oMath")) is not None:
        previous.append(tr)                                  # consecutive equations share one table
        tbl.getparent().remove(tbl)
    else:
        par._p.addprevious(tbl)
    par._p.getparent().remove(par._p)


def math_run(text):
    r, t = OxmlElement("m:r"), OxmlElement("m:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    return r


def math_part(tag, *children):
    e = OxmlElement("m:" + tag)
    e.extend(children)
    return e


def superscript_stars(body):
    """The typed 'p*' renders like a product in math mode; set the asterisk as a superscript (same symbols)."""
    for sub in list(body.iter(qn("m:sSub"))):
        base = sub.find(qn("m:e"))
        if "".join(t.text for t in base.iter(qn("m:t"))) == "p*":
            sub.addprevious(math_part("sSubSup", math_part("e", math_run("p")), sub.find(qn("m:sub")),
                                      math_part("sup", math_run("*"))))
            sub.getparent().remove(sub)
    for r in list(body.iter(qn("m:r"))):
        text = r.findtext(qn("m:t")) or ""
        if text.startswith("p*"):
            r.addprevious(math_part("sSup", math_part("e", math_run("p")), math_part("sup", math_run("*"))))
            r.find(qn("m:t")).text = text[2:]


# ---------------------------------------------------------------- pages
def title_page(doc, title, subtitle, info, students):
    parts = []

    def add(text="", style="Cover Detail", before=None, after=None):
        p = doc.add_paragraph(text, style=style)
        if before is not None:
            p.paragraph_format.space_before = Pt(before)
        if after is not None:
            p.paragraph_format.space_after = Pt(after)
        parts.append(p._p)
        return p

    logo = add(before=14, after=18)
    shape = logo.add_run().add_picture(str(LOGO), width=Inches(1.4))
    shape._inline.docPr.set("descr", "FAST-NUCES university logo")
    add(UNIVERSITY, "Cover University")
    add(CAMPUS, "Cover Campus")
    add(title, "Cover Title")
    add(subtitle, "Cover Subtitle")
    table = doc.add_table(rows=1, cols=2)
    widths = [TEXT_W // 2, TEXT_W - TEXT_W // 2]
    table_props(table._tbl, widths, borders("tblBorders", **{s: (0, "") for s in ("top", "left", "bottom", "right", "insideH", "insideV")}))
    for cell, w, (name, roll, email) in zip(table.rows[0].cells, widths, students):
        cell_props(cell._tc, w, "top")
        first = cell.paragraphs[0]
        first.style, first.text = "Cover Name", name
        cell.add_paragraph(f"Roll No. {roll}", "Cover Detail")
        hyperlink(cell.add_paragraph(style="Cover Detail"), "mailto:" + email, email)
    parts.append(table._tbl)
    add(info["instructor"], "Cover Name", before=20)
    add("Course Instructor and Co-Author")
    mail = info["instructor_email"]
    hyperlink(add(), "mailto:" + mail, mail)
    add(f"Program: {info['degree']} ({info['program']})", before=72)
    add(f"Section: {info['section']}")
    add(f"Course: {info['course']}")
    add(f"Course Code: {info['code']}", after=0)
    return parts


def field_char(kind):
    r = W("r")
    r.append(W("fldChar", fldCharType=kind))
    return r


def instruction(text):
    r = W("r")
    t = W("instrText")
    t.text = f" {text} "
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    return r


def contents(doc, pages):
    """A real Word TOC field over the heading styles, prefilled so it reads correctly before any update."""
    heads = [(int(p.style.name[-1]), p) for p in doc.paragraphs if p.style.name.startswith("Heading ")]
    parts = [doc.add_paragraph("Table of Contents", style="Contents Title")._p]
    for i, (level, head) in enumerate(heads):
        name = f"_Toc{200000 + i}"
        start, end = W("bookmarkStart", id=i, name=name), W("bookmarkEnd", id=i)
        head._p.insert(1 if head._p.pPr is not None else 0, start)
        head._p.append(end)
        entry = doc.add_paragraph(style=f"toc {level}")
        if i == 0:
            for x in (field_char("begin"), instruction('TOC \\o "1-3" \\h \\z \\u'), field_char("separate")):
                entry._p.append(x)
        link = OxmlElement("w:hyperlink")
        link.set(qn("w:anchor"), name)
        link.append(run_el(head.text))
        tab = W("r")
        tab.append(W("tab"))
        for x in (tab, field_char("begin"), instruction(f"PAGEREF {name} \\h"), field_char("separate"),
                  run_el(str(pages.get(head.text, 1))), field_char("end")):
            link.append(x)
        entry._p.append(link)
        if i == len(heads) - 1:
            entry._p.append(field_char("end"))
        parts.append(entry._p)
    return parts


def page_field(par):
    f = W("fldSimple", instr="PAGE")
    f.append(run_el("1"))
    par._p.append(f)


def sections(doc, title_end, contents_end):
    base = doc.element.body.sectPr
    for tag, attrs in (("pgSz", {"w": 11906, "h": 16838}),
                       ("pgMar", {"top": 1440, "right": 1440, "bottom": 1440, "left": 1440, "header": 708, "footer": 708,
                                  "gutter": 0})):
        new = W(tag, **attrs)
        base.replace(base.find(qn("w:" + tag)), new)
    for paragraph in (title_end, contents_end):
        s = deepcopy(base)
        for child in list(s):
            if child.tag in (qn("w:headerReference"), qn("w:footerReference"), qn("w:pgNumType"), qn("w:titlePg")):
                s.remove(child)
        paragraph.get_or_add_pPr().append(s)
    for sect, fmt, start in ((doc.sections[1], "lowerRoman", 2), (doc.sections[2], "decimal", 1)):
        sect._sectPr.find(qn("w:pgMar")).addnext(W("pgNumType", fmt=fmt, start=start))
        for part, style in ((sect.header, "Header"), (sect.footer, "Footer")):
            part.is_linked_to_previous = False
            for extra in part.paragraphs[1:]:
                extra._p.getparent().remove(extra._p)
            par = part.paragraphs[0] if part.paragraphs else part.add_paragraph()
            for child in list(par._p):
                par._p.remove(child)
            par.style = style
            if style == "Header":
                par.add_run(RUNNING_TITLE)
            else:
                page_field(par)


# ---------------------------------------------------------------- check
def squeeze(elements):
    return "".join("".join(t.text or "" for t in e.iter(qn("w:t"), qn("m:t"))) for e in elements).translate(
        {ord(c): None for c in " \t\n\xa0"})


def image_hashes(doc):
    return [hashlib.sha256(doc.part.related_parts[s._inline.graphic.graphicData.pic.blipFill.blip.embed].blob).hexdigest()
            for s in doc.inline_shapes]


def main():
    pages = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")) if len(sys.argv) > 1 else {}
    info, students = read_authors(ROOT / "Authors.md")
    doc = Document(SOURCE)
    body = doc.element.body
    blocks = [e for e in body.iterchildren() if e.tag != qn("w:sectPr")]
    start = next(i for i, e in enumerate(blocks) if e.tag == qn("w:p") and Paragraph(e, doc._body).text == "Abstract")
    cover_old = [Paragraph(e, doc._body).text for e in blocks[:start]]
    title, subtitle = cover_old[0], cover_old[1]
    names = [s[0] for s in students] + [info["instructor"].removeprefix("Mr ")]
    emails = [s[2] for s in students] + [info["instructor_email"]]
    if not all(n in cover_old[2] for n in names) or not all(e in cover_old[4] for e in emails):
        raise SystemExit("Authors.md and the manuscript title block disagree")
    symbols = sorted(squeeze(body.iter(qn("m:oMath"))))
    superscript_stars(body)
    if sorted(squeeze(body.iter(qn("m:oMath")))) != symbols:
        raise SystemExit("equation symbols changed")
    before_text, before_images = squeeze(blocks[start:]), image_hashes(doc)
    for e in blocks[:start]:
        body.remove(e)
    styles(doc)

    section = ""
    for e in [e for e in body.iterchildren() if e.tag == qn("w:p")]:
        par = Paragraph(e, doc._body)
        text, style = par.text, par.style.name
        after_table = e.getprevious() is not None and e.getprevious().tag == qn("w:tbl") \
            and e.getprevious().find(".//" + qn("m:oMath")) is None
        if style.startswith("Heading"):
            clean(par)
            section = text
            if text.startswith("Appendix"):
                par.paragraph_format.page_break_before = True
        elif e.find(qn("m:oMath")) is not None:
            equation_table(doc, par)
        elif e.find(".//" + qn("w:drawing")) is not None:
            clean(par, "Figure")
        elif style == "Caption":
            clean(par, "Table Caption" if text.startswith("Table") else "Caption")
            bold_label(par)
        elif after_table:
            clean(par, "Table Note" if text.strip() else "Table Spacer")
        elif style == "List Bullet":
            clean(par)
        elif re.match(r"(RQ\d|H\d[a-d]?)\.?\t", text):
            clean(par, "Labelled List")
        elif text.startswith("Keywords:"):
            clean(par, "Keywords")
        elif section == "References":
            clean(par, "Reference")
            linkify(par)
        else:
            clean(par, "Body Left" if "http" in text else "Normal")
            linkify(par)

    last = body.sectPr.getprevious()                         # a trailing spacer could spill onto a blank page
    if last.tag == qn("w:p") and Paragraph(last, doc._body).style.name == "Table Spacer":
        body.remove(last)

    data_tables = [t for t in doc.tables if t._tbl.find(".//" + qn("m:oMath")) is None]
    sizes = []
    for t in data_tables:
        nxt = t._tbl.getnext()
        sizes.append(style_table(t, nxt is not None and nxt.tag == qn("w:p")
                                 and Paragraph(nxt, doc._body).style.name == "Table Note"))

    for shape in doc.inline_shapes:
        if shape.width > Twips(TEXT_W):
            ratio = Twips(TEXT_W) / shape.width
            shape.width, shape.height = Twips(TEXT_W), int(shape.height * ratio)
        caption = shape._inline.getparent().getparent().getparent().getnext()
        shape._inline.docPr.set("descr", Paragraph(caption, doc._body).text)

    front = title_page(doc, title, subtitle, info, students)
    toc = contents(doc, pages)
    first = next(e for e in body.iterchildren() if e.tag == qn("w:p") and Paragraph(e, doc._body).text == "Abstract"
                 and Paragraph(e, doc._body).style.name == "Heading 1")
    for e in front + toc:
        first.addprevious(e)
    sections(doc, front[-1], toc[-1])

    zoom = doc.settings.element.find(qn("w:zoom"))          # the template omits an attribute the schema requires
    if zoom is not None:
        zoom.set(qn("w:percent"), "100")
    props = doc.core_properties
    props.title, props.subject = title, f"{info['course']} ({info['code']})"
    props.author = "; ".join(names)
    props.last_modified_by, props.comments = names[0], ""

    # content check: same body text, same figures (plus the logo)
    after_blocks = [e for e in body.iterchildren() if e.tag != qn("w:sectPr")]
    after_text = squeeze(after_blocks[after_blocks.index(first):])
    if after_text != before_text:
        i = next((i for i, (a, b) in enumerate(zip(before_text, after_text)) if a != b), min(len(before_text), len(after_text)))
        raise SystemExit(f"body text changed near: {before_text[i - 60:i + 60]!r} -> {after_text[i - 60:i + 60]!r}")
    if image_hashes(doc)[1:] != before_images:
        raise SystemExit("figures changed")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print("saved", OUT)
    print("body characters identical:", len(after_text), "| figures identical:", len(before_images),
          "| data tables:", len(data_tables), "| table font sizes:", sizes)


if __name__ == "__main__":
    main()
