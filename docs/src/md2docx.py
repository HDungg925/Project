#!/usr/bin/env python3
"""Xuất file Markdown đơn giản của nhóm ra .docx (chữ thường, không màu).

Hỗ trợ: tiêu đề #..####, đoạn văn, gạch đầu dòng "- ", danh sách "1. ",
trích dẫn "> ", bảng "|...|", khối lệnh ```, đường kẻ ---, **đậm**, `mã`.
Link Markdown chỉ giữ chữ hiển thị.

Chạy ở gốc repo (host Kali):
    python3 docs/src/md2docx.py docs/on-van-dap.md docs/chuan-bi-thuyet-trinh.md
Mỗi file ra một .docx cùng tên, cùng thư mục (ghi đè nếu đã có).
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

FONT = "Times New Roman"
MONO = "Consolas"
INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`)")
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")


def set_font(run, name=FONT, size=None, bold=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def add_inline(par, text, size=None):
    text = LINK.sub(r"\1", text)
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            set_font(par.add_run(part[2:-2]), size=size, bold=True)
        elif part.startswith("`") and part.endswith("`"):
            set_font(par.add_run(part[1:-1]), MONO, size=(size or 12) - 1)
        else:
            set_font(par.add_run(part), size=size)


def split_row(line):
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def set_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tbl_pr.append(borders)


def add_table(doc, rows):
    header, body = rows[0], [r for r in rows[2:]]
    table = doc.add_table(rows=1 + len(body), cols=len(header))
    set_borders(table)
    table.autofit = False
    # Độ rộng cột theo độ dài chữ trung bình (cột ngắn tối thiểu 1,5 cm)
    avg = []
    for c in range(len(header)):
        vals = [len(r[c]) if c < len(r) else 0 for r in [header] + body]
        avg.append(max(sum(vals) / len(vals), 4) ** 0.8)
    total = 29.7 - 2 * 1.8
    widths = [max(total * a / sum(avg), 1.5) for a in avg]
    widths = [w * total / sum(widths) for w in widths]
    for c, w in enumerate(widths):
        table.columns[c].width = Cm(w)
    for r, row in enumerate([header] + body):
        for c in range(len(header)):
            cell = table.cell(r, c)
            cell.width = Cm(widths[c])
            cell.text = ""
            par = cell.paragraphs[0]
            text = row[c] if c < len(row) else ""
            if r == 0:
                text = f"**{text}**" if text else ""
            add_inline(par, text, size=10)
    doc.add_paragraph()


def convert(src: Path):
    lines = src.read_text(encoding="utf-8").splitlines()
    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, m, Cm(1.8))
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith("```"):
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                set_font(doc.add_paragraph().add_run(lines[i]), MONO, 10)
                i += 1
        elif s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            add_table(doc, rows)
            continue
        elif s.startswith("#"):
            level = len(s) - len(s.lstrip("#"))
            par = doc.add_paragraph()
            add_inline(par, s[level:].strip(), size={1: 18, 2: 15, 3: 13}.get(level, 12))
            for run in par.runs:
                run.bold = True
            par.paragraph_format.space_before = Pt(10)
        elif s == "---" or not s:
            pass
        elif s.startswith("> "):
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.8)
            add_inline(par, s[2:])
        elif s.startswith("- "):
            add_inline(doc.add_paragraph(style="List Bullet"), s[2:])
        elif re.match(r"^\d+\. ", s):
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.6)
            add_inline(par, s)
        else:
            add_inline(doc.add_paragraph(), s)
        i += 1

    out = src.with_suffix(".docx")
    doc.save(out)
    print(f"{src} -> {out}")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        convert(Path(arg))
