#!/usr/bin/env python3
"""Kiểm link nội bộ trong mọi file .md của repo.

Kiểm: link Markdown tương đối `[chữ](đường/dẫn#neo)` trỏ tới file/thư mục có thật,
và neo `#...` khớp một tiêu đề trong file đích (theo cách GitHub sinh neo).
Bỏ qua: http(s), mailto, link nằm trong khối code ``` hoặc inline code `...`.
Thoát mã 1 nếu có link hỏng.

Chạy từ gốc repo:  python3 .claude/skills/kiem-tra-link/check_links.py
"""
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[3]
SKIP_DIRS = {".git", "video_demo", "ref", "node_modules"}
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]]*\]\(([^)\s]+)\)")


def slug(heading: str) -> str:
    """Neo kiểu GitHub: chữ thường, bỏ ký tự không phải chữ/số/khoảng trắng/gạch, khoảng trắng -> '-'."""
    s = unicodedata.normalize("NFC", heading.strip().lower())
    s = re.sub(r"[`*_\[\]()]", "", s)
    s = "".join(ch for ch in s if ch.isalnum() or ch in " -")
    return s.replace(" ", "-")


def anchors(md: Path) -> set:
    out, seen, in_code = set(), {}, False
    for line in md.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        m = None if in_code else re.match(r"#{1,6}\s+(.*)", line)
        if m:
            base = slug(m.group(1))
            n = seen.get(base, 0)
            out.add(base if n == 0 else f"{base}-{n}")
            seen[base] = n + 1
    return out


def md_files():
    for p in ROOT.rglob("*.md"):
        if not SKIP_DIRS.intersection(p.relative_to(ROOT).parts):
            yield p


def main() -> int:
    broken, total = [], 0
    for md in md_files():
        in_code = False
        for no, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            line = re.sub(r"`[^`]*`", "", line)  # bỏ inline code
            for m in LINK.finditer(line):
                target = m.group(1) or m.group(2)
                if re.match(r"^(https?:|mailto:)", target):
                    continue
                total += 1
                path_part, _, anchor = target.partition("#")
                dest = md if not path_part else (md.parent / unquote(path_part)).resolve()
                where = f"{md.relative_to(ROOT)}:{no}"
                if not dest.exists():
                    broken.append(f"{where}  không có file: {target}")
                elif anchor and dest.suffix == ".md":
                    if slug(unquote(anchor)) not in anchors(dest) and unquote(anchor) not in anchors(dest):
                        broken.append(f"{where}  không có neo: {target}")
    for b in broken:
        print(b)
    print(f"Đã kiểm {total} link, hỏng {len(broken)}.")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
