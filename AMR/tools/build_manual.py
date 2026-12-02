#!/usr/bin/env python3
"""Build AMR_Lab_Manual.docx (and optionally the PDF) from the experiment folders' README.md files.

    python tools/build_manual.py            # -> AMR_Lab_Manual.docx
    python tools/build_manual.py --pdf      # also AMR_Lab_Manual.pdf (needs MS Word via docx2pdf, or LibreOffice)

Run from the AMR folder or anywhere: paths are relative to this file. The pages are AMR/NN-*/README.md, in
folder-name order (00-front-matter first). Only the markdown subset used there is supported: headings, paragraphs, **bold** / *italic* / `code` / [links](url), bullet and numbered
lists, tables, fenced code blocks, images, and the HTML the lab record uses (<div class="center">,
<div class="pagebreak">, <p style="...">, <em>, <br>). Anything else is written as plain text.
"""
import argparse
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image

AMR = Path(__file__).resolve().parent.parent
OUT_DOCX = AMR / "AMR_Lab_Manual.docx"

BODY_FONT = "Times New Roman"
CODE_FONT = "Courier New"
TEXT_WIDTH_IN = 6.27          # A4 (8.27 in) minus 1 in margins
MAX_IMAGE_HEIGHT_IN = 8.0
HEADING_PT = {1: 16, 2: 14, 3: 12, 4: 12}

INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*])|<em>.+?</em>|<br\s*/?>)")


class BuildError(Exception):
    """A problem in the markdown that would make a broken document."""


# ---------------------------------------------------------------- document setup
def new_document():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(1))
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    for level, size in HEADING_PT.items():
        st = doc.styles[f"Heading {level}"]
        st.font.name, st.font.size, st.font.bold = BODY_FONT, Pt(size), True
        st.font.color.rgb = RGBColor(0, 0, 0)
        rfonts = st.element.rPr.rFonts
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            rfonts.attrib.pop(qn(attr), None)  # the theme font would override the explicit one
        st.paragraph_format.space_before = Pt(12 if level > 1 else 18)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.keep_with_next = True
    add_page_number_footer(sec)
    return doc


def add_page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._r.append(el)


# ---------------------------------------------------------------- inline text
def clean(text):
    text = re.sub(r"\\([_*`#\[\]()|<>-])", r"\1", text)
    return html.unescape(text)


def add_inline(par, text, bold=False, italic=False, size=None, color=None):
    """Add text with **bold**, *italic*, `code`, [link](url), <url>, <em>, <br> to a paragraph."""
    text = re.sub(r"<(https?://[^>\s]+)>", r"\1", text)   # autolinks would otherwise be stripped as HTML tags
    for part in INLINE.split(text):
        if not part:
            continue
        b, i, code = bold, italic, False
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            part, b = part[2:-2], True
            if INLINE.search(part):          # nested, e.g. **`code`**
                add_inline(par, part, True, italic, size, color)
                continue
        elif part.startswith("<em>"):
            part, i = re.sub(r"</?em>", "", part), True
        elif re.fullmatch(r"<br\s*/?>", part):
            par.add_run().add_break()
            continue
        elif part.startswith("`") and part.endswith("`"):
            part, code = part[1:-1], True
        elif part.startswith("[") and "](" in part:
            label, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            add_inline(par, label, b, i, size, color)
            if url.startswith("http") and clean(label).strip("<>`") != url:
                add_inline(par, f" ({url})", b, i, size, color)
            continue
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        part = re.sub(r"<[^>]+>", "", part) if not code else part
        run = par.add_run(clean(part) if not code else html.unescape(part))
        run.bold, run.italic = b or None, i or None
        if code:
            run.font.name = CODE_FONT
            run.font.size = Pt(10)
        elif size:
            run.font.size = Pt(size)
        if color:
            run.font.color.rgb = RGBColor.from_string(color)


# ---------------------------------------------------------------- blocks
def add_code(doc, code_lines):
    par = doc.add_paragraph()
    pf = par.paragraph_format
    pf.space_after, pf.line_spacing = Pt(8), 1.0
    pf.left_indent = Inches(0.15)
    shade = OxmlElement("w:shd")
    shade.set(qn("w:val"), "clear")
    shade.set(qn("w:color"), "auto")
    shade.set(qn("w:fill"), "F2F2F2")
    par._p.get_or_add_pPr().append(shade)
    for n, line in enumerate(code_lines):
        if n:
            par.add_run().add_break()
        run = par.add_run(line.expandtabs(4) or " ")
        run.font.name, run.font.size = CODE_FONT, Pt(9)


def add_image(doc, md_file, rel, center=True):
    path = (md_file.parent / rel).resolve()
    if not path.is_file():
        raise BuildError(f"{md_file.parent.name}/{md_file.name}: image not found: {rel}")
    with Image.open(path) as im:
        w_px, h_px = im.size
        dpi = im.info.get("dpi", (96, 96))[0] or 96
    w_in, h_in = w_px / dpi, h_px / dpi
    scale = min(1.0, TEXT_WIDTH_IN / w_in, MAX_IMAGE_HEIGHT_IN / h_in)
    par = doc.add_paragraph()
    if center:
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.keep_with_next = True
    par.add_run().add_picture(str(path), width=Inches(max(w_in * scale, 0.1)))


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells, cur, in_code = [], "", False
    for ch in line:
        if ch == "`":
            in_code = not in_code
        if ch == "|" and not in_code and not cur.endswith("\\"):
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
    cells.append(cur.strip())
    return cells


def plain_len(text):
    return len(clean(re.sub(r"[*`]|<[^>]+>|\]\([^)]*\)", "", text)))


def column_widths(rows, ncols):
    """Share the text width by content length (long words count fully, very long cells are capped)."""
    need = [1.0] * ncols
    for row in rows:
        if is_spanning(row, ncols):
            continue
        for c, text in enumerate(row[:ncols]):
            longest_word = max((len(w) for w in clean(text).split()), default=0)
            need[c] = max(need[c], min(plain_len(text), 60), longest_word)
    floor = 0.9                                   # inches: fits a short bold word like "Confirmed"
    total = sum(need)
    widths = [max(floor, TEXT_WIDTH_IN * n / total) for n in need]
    shrink = TEXT_WIDTH_IN / sum(widths)
    return [Inches(w * shrink) for w in widths]


def is_spanning(row, ncols):
    """A row with text only in its first cell (the syllabus layout): render it across the whole table."""
    return ncols > 2 and bool(row and row[0]) and not any(row[1:])


def add_table(doc, rows):
    header, body = rows[0], [r for r in rows[1:] if not re.fullmatch(r"[\s|:\-]+", "|".join(r))]
    ncols = max(len(r) for r in [header] + body)
    table = doc.add_table(rows=0, cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = column_widths([header] + body, ncols)
    for r_i, row in enumerate([header] + body):
        cells = table.add_row().cells
        for c_i in range(ncols):
            cells[c_i].width = widths[c_i]
        if is_spanning(row, ncols):
            cells = [cells[0].merge(cells[-1])]
        for c_i, cell in enumerate(cells):
            text = row[c_i] if c_i < len(row) else ""
            par = cell.paragraphs[0]
            par.paragraph_format.space_after = Pt(0)
            add_inline(par, text, bold=(r_i == 0 and bool(text)), size=10)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


P_STYLE = re.compile(r'<p(?:\s+style="([^"]*)")?\s*>(.*?)</p>', re.S)


def add_styled_p(doc, style, inner, center):
    par = doc.add_paragraph()
    size = re.search(r"font-size:\s*(\d+)pt", style or "")
    color = re.search(r"(?<![-\w])color:\s*#([0-9A-Fa-f]{6})", style or "")
    if center or "text-align:center" in (style or "").replace(" ", ""):
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    background = re.search(r"background:\s*#([0-9A-Fa-f]{6})", style or "")
    if background:                      # banner: shaded paragraph (e.g. VISION / MISSION headings)
        shade = OxmlElement("w:shd")
        shade.set(qn("w:val"), "clear")
        shade.set(qn("w:color"), "auto")
        shade.set(qn("w:fill"), background.group(1))
        par._p.get_or_add_pPr().append(shade)
        par.paragraph_format.space_before = Pt(12)
    add_inline(par, inner.strip(), bold="font-weight:bold" in (style or "").replace(" ", ""),
               size=int(size.group(1)) if size else None, color=color.group(1) if color else None)


def render_file(doc, md_file):
    lines = md_file.read_text(encoding="utf-8").splitlines()
    i, center = 0, False
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s or s in ("<br>", "<br><br>", "<br/>") or re.fullmatch(r"(<br>\s*)+", s):
            i += 1
            continue
        if s.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            if j == len(lines):
                raise BuildError(f"{md_file.parent.name}/{md_file.name}:{i + 1}: code block is never closed")
            add_code(doc, lines[i + 1:j])
            i = j + 1
            continue
        if s == '<div class="pagebreak"></div>':
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        elif s.startswith('<div class="center">'):
            center = True
        elif s == "</div>":
            center = False
        elif P_STYLE.fullmatch(s):
            style, inner = P_STYLE.fullmatch(s).groups()
            add_styled_p(doc, style, inner, center)
        elif m := re.fullmatch(r"(#{1,4})\s+(.*)", s):
            heading = doc.add_heading(level=len(m.group(1)))
            add_inline(heading, m.group(2))
        elif m := re.fullmatch(r"!\[[^\]]*\]\(([^)\s]+)\)", s):
            add_image(doc, md_file, m.group(1), center=True)
        elif s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            add_table(doc, rows)
            continue
        elif m := re.fullmatch(r"[-*]\s+(.*)", s):
            par = doc.add_paragraph(style="List Bullet")
            add_inline(par, m.group(1))
        elif m := re.fullmatch(r"(\d+)[.)]\s+(.*)", s):
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Inches(0.3)
            par.paragraph_format.first_line_indent = Inches(-0.3)
            add_inline(par, f"{m.group(1)}.\t{m.group(2)}")
            # continuation lines of the same item (indented)
            while i + 1 < len(lines) and lines[i + 1].startswith("   ") and lines[i + 1].strip() and not lines[i + 1].strip().startswith("```"):
                i += 1
                add_inline(par, " " + lines[i].strip())
        elif s.startswith(">"):
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Inches(0.3)
            add_inline(par, s.lstrip("> "), italic=True)
        elif re.fullmatch(r"</?\w+[^>]*>", s):
            pass  # other bare HTML tags carry no text
        else:
            # paragraph: join following plain lines
            buf = [s]
            while i + 1 < len(lines):
                nxt = lines[i + 1].strip()
                if not nxt or re.match(r"(#{1,4}\s|```|\||!\[|[-*]\s|\d+[.)]\s|>|<div|</div|<p[\s>])", nxt):
                    break
                buf.append(nxt)
                i += 1
            par = doc.add_paragraph()
            if center:
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_inline(par, " ".join(buf))
        i += 1


def build(root=AMR, out=OUT_DOCX):
    files = sorted(root.glob("[0-9][0-9]-*/README.md"))
    if not files:
        raise BuildError(f"no NN-*/README.md pages under {root}")
    doc = new_document()
    for f in files:
        render_file(doc, f)
    doc.core_properties.title = "Autonomous Mobile Robots (BMHA314E) - Lab Manual"
    doc.core_properties.author = "KL Mithunvel"
    doc.save(out)
    return out, len(files)


def to_pdf(docx_path):
    pdf = docx_path.with_suffix(".pdf")
    try:
        from docx2pdf import convert  # Windows / macOS with Microsoft Word
        convert(str(docx_path), str(pdf))
        return pdf
    except ImportError:
        pass
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if soffice:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(docx_path.parent), str(docx_path)],
                       check=True)
        return pdf
    raise BuildError("no PDF converter: pip install docx2pdf (needs MS Word) or install LibreOffice (soffice)")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also write AMR_Lab_Manual.pdf")
    args = ap.parse_args(argv)
    try:
        out, n = build()
        print(f"wrote {out.name} from {n} files")
        if args.pdf:
            print(f"wrote {to_pdf(out).name}")
    except BuildError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
