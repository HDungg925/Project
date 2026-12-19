"""Dựng report/NT132-Nhom7-BaoCao.docx từ templates/MauBaoCao.docx (Phiên E1 viết, E2-E3 mở rộng).

Chạy ở thư mục gốc repo:  python3 report/src/build.py
Nội dung: noidung.py (Mở đầu, ch.1-2) + noidung2.py (ch.3-6, trang đầu). Cú pháp nội dòng:
**đậm**, *nghiêng*, `mã`, [@khoa] = trích dẫn IEEE (đánh số theo thứ tự xuất hiện).
Khối: title h1 h2 h3 p li note cap table img code.
Lưu ý: dựng lại sẽ GHI ĐÈ file .docx; nếu đã sửa tay trong Word thì sửa thẳng XML.
"""
import re, sys, os, shutil, zipfile, struct
from xml.sax.saxutils import escape
SP = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(SP, "..", ".."))
sys.path.insert(0, SP)
from noidung import C as C1, REFS as R1
from noidung2 import C as C2, REFS as R2, TOMTAT, VIETTAT

C = C1 + C2
REFS = {**R1, **R2}
MAU = os.path.join(ROOT, "templates/MauBaoCao.docx")
OUT = os.path.join(ROOT, "report/NT132-Nhom7-BaoCao.docx")
W = os.path.join(SP, "build"); shutil.rmtree(W, ignore_errors=True)
zipfile.ZipFile(MAU).extractall(W)
doc = open(f"{W}/word/document.xml", encoding="utf8").read()

FONT = '<w:rFonts w:ascii="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman"/>'
CODEF = '<w:rFonts w:ascii="Courier New" w:cs="Courier New" w:eastAsia="Courier New" w:hAnsi="Courier New"/>'
cite = {}
def cnum(k):
    if k not in REFS: raise SystemExit("thiếu nguồn " + k)
    if k not in cite: cite[k] = len(cite) + 1
    return cite[k]

def rpr(b=False, i=False, code=False, size=None):
    x = (CODEF if code else FONT) + ("<w:b/><w:bCs/>" if b else "") + ("<w:i/><w:iCs/>" if i else "")
    sz = 24 if code and not size else size
    if sz: x += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    return x

def run(t, **kw): return f'<w:r><w:rPr>{rpr(**kw)}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>'

def runs(text, size=None, base_b=False, base_i=False):
    text = re.sub(r"\[@(\w+)\]", lambda m: f"[{cnum(m.group(1))}]", text)
    out = []
    for tok in re.split(r"(\*\*.+?\*\*|`[^`]+`|\*[^*]+\*)", text):
        if not tok: continue
        b, i, code = base_b, base_i, False
        if tok.startswith("**"): tok, b = tok[2:-2], True
        elif tok.startswith("`"): tok, code = tok[1:-1], True
        elif tok.startswith("*"): tok, i = tok[1:-1], not base_i
        out.append(run(tok, b=b, i=i, code=code, size=size))
    return "".join(out)

def fld(instr, cached):
    return (f'<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> {escape(instr)} </w:instrText></w:r>'
            f'<w:r><w:fldChar w:fldCharType="separate"/></w:r>{cached}<w:r><w:fldChar w:fldCharType="end"/></w:r>')

def para(text, ppr="", **kw): return f"<w:p><w:pPr>{ppr}</w:pPr>{runs(text, **kw)}</w:p>"
HNUM = {1: ('Heading1', 0, 360, 360), 2: ('Heading2', 1, 720, 360), 3: ('Heading3', 2, 1080, 360)}
def heading(lv, text, pagebreak):
    st, il, left, hang = HNUM[lv]
    pb = "<w:pageBreakBefore/>" if pagebreak else ""
    return (f'<w:p><w:pPr><w:pStyle w:val="{st}"/>{pb}<w:numPr><w:ilvl w:val="{il}"/><w:numId w:val="1"/></w:numPr>'
            f'<w:ind w:left="{left}" w:hanging="{hang}"/></w:pPr>{runs(text)}</w:p>')

def table(rows, widths):
    tw = sum(widths); bd = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="000000"/>' for s in ("top","left","bottom","right","insideH","insideV"))
    x = [f'<w:tbl><w:tblPr><w:tblW w:w="{tw}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{bd}</w:tblBorders>'
         f'<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'
         + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>"]
    for ri, r in enumerate(rows):
        hdr = ri == 0
        x.append("<w:tr><w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if hdr else "") + "</w:trPr>")
        for c, w in zip(r, widths):
            shd = '<w:shd w:val="clear" w:color="auto" w:fill="D9D9D9"/>' if hdr else ""
            jc = '<w:jc w:val="center"/>' if hdr else '<w:jc w:val="left"/>'
            x.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}</w:tcPr>'
                     f'<w:p><w:pPr><w:spacing w:before="40" w:after="40" w:line="264" w:lineRule="auto"/>{jc}</w:pPr>{runs(c, size=24, base_b=hdr)}</w:p></w:tc>')
        x.append("</w:tr>")
    x.append("</w:tbl>")
    return "".join(x) + '<w:p><w:pPr><w:spacing w:after="0"/></w:pPr></w:p>'

# ---- chú thích hình/bảng: số chương ghi chữ, số thứ tự là trường SEQ (Word lập danh mục) ----
captions = {"Hình": [], "Bảng": []}
def caption(text, below):
    m = re.match(r"(Hình|Bảng) (\d+)\.(\d+): (.*)", text)
    assert m, text
    kind, ch, n, rest = m.groups()
    captions[kind].append(f"{kind} {ch}.{n}: {rest}")
    sp = '<w:spacing w:before="60" w:after="200" w:line="240" w:lineRule="auto"/>' if below else '<w:keepNext/><w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/>'
    sw = f"\\r {n}" if n == "1" else ""  # đầu mỗi chương đặt lại về 1 (Word và LibreOffice đều hiểu \\r)
    body = run(f"{kind} {ch}.", i=True) + fld(f"SEQ {kind} \\* ARABIC {sw}".strip(), run(n, i=True)) + runs(": " + rest, base_i=True)
    return f'<w:p><w:pPr>{sp}<w:jc w:val="center"/></w:pPr>{body}</w:p>'

# ---- hình ----
media = []
def png_size(p):
    with open(p, "rb") as f: h = f.read(32)
    if h[:8] == b"\x89PNG\r\n\x1a\n": return struct.unpack(">II", h[16:24])
    from PIL import Image
    return Image.open(p).size
def image(path, width_cm, cap):
    path = os.path.join(ROOT, path)
    k = len(media) + 1; ext = os.path.splitext(path)[1].lower().lstrip(".").replace("jpeg", "jpg")
    name = f"hinh{k}.{ext}"; media.append((path, name))
    wpx, hpx = png_size(path)
    cx = int(width_cm * 360000); cy = int(cx * hpx / wpx)
    rid = f"rIdImg{k}"; did = 100 + k
    pic = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
           f'<wp:docPr id="{did}" name="Hinh {k}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
           f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{did}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
           f'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
    return (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>{pic}</w:p>'
            + caption(cap, below=True))

# ---- khung lệnh: Courier New 12pt, nền xám nhạt, viền mảnh ----
def code(text):
    lines = text.strip("\n").split("\n"); out = []
    bd = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/>' for s in ("top", "left", "bottom", "right"))
    for j, ln in enumerate(lines):
        last = j == len(lines) - 1
        ppr = (("" if last else "<w:keepNext/>") + f'<w:pBdr>{bd}</w:pBdr><w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>'
               f'<w:spacing w:before="{120 if j == 0 else 0}" w:after="{160 if last else 0}" w:line="240" w:lineRule="auto"/><w:ind w:left="113" w:right="113"/><w:jc w:val="left"/>')
        out.append(f'<w:p><w:pPr>{ppr}</w:pPr>{run(ln or " ", code=True)}</w:p>')
    return "".join(out)

BODY = '<w:spacing w:before="0" w:after="120"/><w:ind w:firstLine="567"/><w:jc w:val="both"/>'
LI = '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="2"/></w:numPr><w:spacing w:before="0" w:after="80"/><w:ind w:left="851" w:hanging="284"/><w:jc w:val="both"/>'
SECT_FOOTER = ('<w:sectPr><w:footerReference r:id="rId7" w:type="default"/><w:type w:val="nextPage"/><w:pgSz w:h="16838" w:w="11906" w:orient="portrait"/>'
               '<w:pgMar w:bottom="1985" w:top="1701" w:left="1985" w:right="1134" w:header="708" w:footer="708" w:gutter="0"/><w:pgNumType w:start="1"/></w:sectPr>')

out = []; h1count = 0; toc = []; hn = [0, 0, 0]
for b in C:
    k = b[0]
    if k == "title":
        out.append(f'<w:p><w:pPr><w:pStyle w:val="Title"/><w:pageBreakBefore/></w:pPr>{runs(b[1])}</w:p>'); toc.append((1, b[1]))
    elif k == "hp":
        out.append(para(b[1], '<w:keepNext/><w:spacing w:before="160" w:after="80"/>', base_b=True))
    elif k in ("h1", "h2", "h3"):
        lv = int(k[1]); hn[lv - 1] += 1
        for j in range(lv, 3): hn[j] = 0
        num = f"Chương {hn[0]}." if lv == 1 else ".".join(str(x) for x in hn[:lv]) + "."
        toc.append((lv, f"{num} {b[1]}"))
        if lv == 1:
            h1count += 1
            if h1count == 2:  # kết thúc section (MỞ ĐẦU + ch.1) có footer, đánh số trang từ 1 (như mẫu)
                out.append(f'<w:p><w:pPr>{SECT_FOOTER}</w:pPr></w:p>')
            out.append(heading(1, b[1], pagebreak=(h1count != 2)))
        else: out.append(heading(lv, b[1], False))
    elif k == "p": out.append(para(b[1], BODY))
    elif k == "li": out.append(para(b[1], LI))
    elif k == "note": out.append(para(b[1], BODY, base_i=True))
    elif k == "cap": out.append(caption(b[1], below=False))
    elif k == "table": out.append(table(b[1], b[2]))
    elif k == "img": out.append(image(b[1], b[2], b[3]))
    elif k == "code": out.append(code(b[1]))
    else: raise SystemExit(k)
new = "".join(out)

def pstart(s, marker, frm=0):
    i = s.find(marker, frm); assert i > 0, marker
    return s.rfind("<w:p ", 0, i)
a = pstart(doc, ">MỞ ĐẦU</w:t>"); z = pstart(doc, ">TÀI LIỆU THAM KHẢO</w:t>")
doc = doc[:a] + new + doc[z:]
toc.append((1, "TÀI LIỆU THAM KHẢO"))

# ---- Tài liệu tham khảo ----
order = sorted(cite, key=cite.get)
refxml = "".join(para(f"[{cite[k]}]\t" + REFS[k], '<w:tabs><w:tab w:val="left" w:pos="567"/></w:tabs><w:spacing w:before="0" w:after="100" w:line="276" w:lineRule="auto"/><w:ind w:left="567" w:hanging="567"/><w:jc w:val="left"/>') for k in order)
i = doc.find(">Theo chuẩn IEEE</w:t>"); s = doc.rfind("<w:p ", 0, i); e = doc.find("</w:p>", i) + 6
doc = doc[:s] + refxml + doc[e:]

# ---- Trang đầu: mục lục, danh mục hình/bảng (trường TOC), từ viết tắt, tóm tắt ----
def front_region(title):
    """Vùng nội dung sau trang Title cho tới đoạn chứa sectPr hoặc Title kế tiếp (giữ ngắt section của mẫu)."""
    t = doc.find(f">{title}</w:t>"); assert t > 0, title
    s = doc.find("</w:p>", t) + 6
    nxt_title = doc.find('<w:pStyle w:val="Title"/>', s)
    nxt_sect = doc.find("<w:sectPr", s)
    e = doc.rfind("<w:p ", 0, min(x for x in (nxt_title, nxt_sect) if x > 0))
    if e < s: e = s
    return s, e
TOCP = '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="8777"/></w:tabs><w:spacing w:before="0" w:after="60" w:line="312" w:lineRule="auto"/>'
def toc_field(instr, entries):
    """entries: [(mức thụt, chữ, đậm)] - nội dung tạm; Word cập nhật (có số trang) khi mở file."""
    if not entries: entries = [(0, "(trống)", False)]
    ps = []
    for j, (lv, t, bold) in enumerate(entries):
        body = run(t, b=bold, size=26)
        if j == 0: body = fld_begin(instr) + body
        if j == len(entries) - 1: body += '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        ps.append(f'<w:p><w:pPr>{TOCP}<w:ind w:left="{lv * 284}"/></w:pPr>{body}</w:p>')
    return "".join(ps)
def fld_begin(instr):
    return (f'<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> {escape(instr)} </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>')
def replace_region(title, xml):
    global doc
    s, e = front_region(title)
    assert "fldChar" not in doc[e:doc.find("</w:p>", e)], title
    doc = doc[:s] + xml + doc[e:]

replace_region("MỤC LỤC", toc_field('TOC \\o "1-3" \\h \\z \\u',
               [(0 if lv == 1 else lv - 1, t, lv == 1) for lv, t in toc]))
replace_region("DANH MỤC HÌNH VẼ", toc_field('TOC \\h \\z \\c "Hình"', [(0, t, False) for t in captions["Hình"]]))
replace_region("DANH MỤC BẢNG", toc_field('TOC \\h \\z \\c "Bảng"', [(0, t, False) for t in captions["Bảng"]]))
replace_region("DANH MỤC TỪ VIẾT TẮT", table([["Viết tắt", "Tên đầy đủ", "Nghĩa"]] + VIETTAT, [1700, 3600, 3400]))
replace_region("TÓM TẮT KHÓA LUẬN", "".join(para(t, BODY) for t in TOMTAT))

# ---- Trang bìa ----
REP = [("NGUYỄN ĐỨC HIỆP - 24520482", "NGUYỄN TIẾN DŨNG - 24520341", 2),
       ("NT140.R11.ANTT", "NT132.R11.ANTT", 2),
       ("LÊ ĐỨC THỊNH", "ThS. NGUYỄN DUY", 1),
       ("&lt;TÊN TIẾNG VIỆT&gt;", "XÂY DỰNG DỊCH VỤ LƯU TRỮ VÀ CỔNG LƯU TRỮ (BLOCK, FILE, OBJECT) TRÊN MỘT CỤM CEPH", 1),
       ("&lt;TÊN TIẾNG ANH&gt;", "BUILDING UP STORAGE SERVICES AND STORAGE GATEWAYS WITH CEPH", 1),
       ("TÓM TẮT KHÓA LUẬN", "TÓM TẮT ĐỒ ÁN", 1)]
for o, n, cnt in REP:
    assert doc.count(o) == cnt, (o, doc.count(o)); doc = doc.replace(o, n)
# Không dùng dấu gạch ngang dài trong báo cáo (Dũng chốt 19/12)
doc = doc.replace("–", "-").replace("—", "-")
open(f"{W}/word/document.xml", "w", encoding="utf8").write(doc)

# ---- Numbering: danh sách gạch đầu dòng (numId 2) ----
nb = open(f"{W}/word/numbering.xml", encoding="utf8").read()
absn = ('<w:abstractNum w:abstractNumId="2"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
        '<w:numFmt w:val="bullet"/><w:lvlText w:val="-"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="851" w:hanging="284"/></w:pPr>'
        f'<w:rPr>{FONT}</w:rPr></w:lvl></w:abstractNum>')
nb = nb.replace('<w:num w:numId="1">', absn + '<w:num w:numId="1">', 1)
nb = nb.replace('</w:numbering>', '<w:num w:numId="2"><w:abstractNumId w:val="2"/></w:num></w:numbering>')
open(f"{W}/word/numbering.xml", "w", encoding="utf8").write(nb)

# ---- Word tự cập nhật trường (mục lục, danh mục, SEQ) khi mở file ----
st = open(f"{W}/word/settings.xml", encoding="utf8").read()
if "w:updateFields" not in st:
    st = st.replace("<w:compat>", '<w:updateFields w:val="true"/><w:compat>', 1)  # đúng thứ tự schema: trước compat
open(f"{W}/word/settings.xml", "w", encoding="utf8").write(st)

# ---- Ảnh: media, quan hệ, kiểu nội dung ----
os.makedirs(f"{W}/word/media", exist_ok=True)
rels = open(f"{W}/word/_rels/document.xml.rels", encoding="utf8").read()
for k, (src, name) in enumerate(media, 1):
    shutil.copy(src, f"{W}/word/media/{name}")
    rels = rels.replace("</Relationships>", f'<Relationship Id="rIdImg{k}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/></Relationships>')
open(f"{W}/word/_rels/document.xml.rels", "w", encoding="utf8").write(rels)
ct = open(f"{W}/[Content_Types].xml", encoding="utf8").read()
for ext, mime in (("png", "image/png"), ("jpg", "image/jpeg")):
    if f'Extension="{ext}"' not in ct:
        ct = ct.replace("<Default ", f'<Default Extension="{ext}" ContentType="{mime}"/><Default ', 1)
open(f"{W}/[Content_Types].xml", "w", encoding="utf8").write(ct)

if os.path.exists(OUT): os.remove(OUT)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.write(f"{W}/[Content_Types].xml", "[Content_Types].xml")
    for root, _, files in os.walk(W):
        for f in files:
            p = os.path.join(root, f); rel = os.path.relpath(p, W)
            if rel != "[Content_Types].xml": zf.write(p, rel)
shutil.rmtree(W)
print("ok:", len(cite), "nguồn;", len(captions["Hình"]), "hình;", len(captions["Bảng"]), "bảng; chưa dùng:", [k for k in REFS if k not in cite])
