"""Hàm dựng slide dùng chung (Phiên F). Màu, phông, cỡ chữ theo diagrams/DESIGN-SYSTEM.md.

Quy ước: mọi tọa độ tính bằng inch trên slide 16:9 (13.333 x 7.5 in); mọi chữ >= 20pt.
"""
import copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

# ---- màu (DESIGN-SYSTEM mục 2) ----
NAVY = RGBColor(0x1F, 0x2A, 0x44)
TEXT = RGBColor(0x1B, 0x1B, 0x1B)
GRAY = RGBColor(0x5B, 0x6B, 0x82)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT = RGBColor(0xB4, 0x53, 0x09)
HILITE = RGBColor(0xFF, 0xF4, 0xC2)
SOFT = RGBColor(0xF3, 0xF5, 0xF9)      # nền thẻ nhạt trên slide
SOFT_LINE = RGBColor(0xD5, 0xDB, 0xE5)
OFF = RGBColor(0xC9, 0xCF, 0xD9)       # ô "đã tắt / mất" trong hình minh họa
LIGHT_ON_NAVY = RGBColor(0xC9, 0xD3, 0xE6)

C_FILL, C_LINE = RGBColor(0xE8, 0xF5, 0xE9), RGBColor(0x2E, 0x7D, 0x32)   # client
G_FILL, G_LINE = RGBColor(0xFF, 0xE9, 0xCC), RGBColor(0xC2, 0x41, 0x0C)   # gateway
K_FILL, K_LINE = RGBColor(0xE3, 0xEE, 0xFB), RGBColor(0x1E, 0x5A, 0xA8)   # lõi Ceph
H_FILL, H_LINE = RGBColor(0xEE, 0xE9, 0xF7), RGBColor(0x5B, 0x3F, 0xA0)   # hạ tầng

TITLE_FONT = "Cambria"
BODY_FONT = "Calibri"
CODE_FONT = "Consolas"
ARROW_FONT = "Cambria Math"   # ⟹ có thể không có trong Calibri (DESIGN-SYSTEM 3.1)

SW, SH = 13.333, 7.5
LM = 0.54                     # lề trái/phải
CW = SW - 2 * LM              # 12.25 in


def I(v):
    return Inches(v)


# ---------------------------------------------------------------- chữ
def _runs(p, text, size, color, font, bold, italic=False):
    """Thêm run vào đoạn p; '**' bật/tắt chữ đậm; ⟹ và ⊕ dùng Cambria Math."""
    parts = text.split("**")
    for i, seg in enumerate(parts):
        if not seg:
            continue
        b = bold if i % 2 == 0 else (not bold)
        buf = ""
        for ch in seg:
            if ch in "⟹⊕":
                if buf:
                    _one(p, buf, size, color, font, b, italic)
                    buf = ""
                _one(p, ch, size, color, ARROW_FONT, b, italic)
            else:
                buf += ch
        if buf:
            _one(p, buf, size, color, font, b, italic)


def _one(p, s, size, color, font, bold, italic):
    r = p.add_run()
    r.text = s
    f = r.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.name = font
    f.color.rgb = color
    rPr = r._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", font)


def fill_text(tf, text, size=20, color=TEXT, font=BODY_FONT, bold=False, align=PP_ALIGN.LEFT,
              anchor=MSO_ANCHOR.TOP, italic=False, space_after=4, bullet=False, margins=(0.08, 0.04)):
    """text: chuỗi, '\\n' tách đoạn. Đoạn bắt đầu bằng '- ' thành gạch đầu dòng."""
    tf.word_wrap = True
    tf.auto_size = None
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = I(margins[0])
    tf.margin_top = tf.margin_bottom = I(margins[1])
    lines = text.split("\n") if isinstance(text, str) else text
    first = True
    for line in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.space_after = Pt(space_after)
        is_b = bullet or line.startswith("- ")
        if line.startswith("- "):
            line = line[2:]
        if is_b:
            _bullet(p)
        _runs(p, line, size, color, font, bold, italic)


def _bullet(p):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(0.32))))
    pPr.set("indent", str(int(-Inches(0.28))))
    bu = etree.SubElement(pPr, qn("a:buChar"))
    bu.set("char", "•")


def tb(shapes, x, y, w, h, text, size=20, color=TEXT, font=BODY_FONT, bold=False,
       align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False, space_after=4, bullet=False,
       margins=(0.08, 0.04)):
    s = shapes.add_textbox(I(x), I(y), I(w), I(h))
    fill_text(s.text_frame, text, size, color, font, bold, align, anchor, italic, space_after, bullet,
              margins)
    return s


# ---------------------------------------------------------------- hình
def shp(shapes, kind, x, y, w, h, fill=None, line=None, lw=1.5, text=None, size=20, color=TEXT,
        font=BODY_FONT, bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, radius=0.12,
        margins=(0.06, 0.03), rot=0):
    s = shapes.add_shape(kind, I(x), I(y), I(w), I(h))
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE and radius is not None:
        try:
            s.adjustments[0] = radius
        except IndexError:
            pass
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    s.shadow.inherit = False
    if rot:
        s.rotation = rot
    if text is not None:
        fill_text(s.text_frame, text, size, color, font, bold, align, anchor, margins=margins)
    return s


def rect(shapes, x, y, w, h, **kw):
    return shp(shapes, MSO_SHAPE.RECTANGLE, x, y, w, h, **kw)


def rbox(shapes, x, y, w, h, **kw):
    return shp(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, **kw)


def line(shapes, x1, y1, x2, y2, color=TEXT, lw=2.5, head=True, tail=False):
    c = shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x1), I(y1), I(x2), I(y2))
    c.line.color.rgb = color
    c.line.width = Pt(lw)
    ln = c.line._get_or_add_ln()
    if tail:
        e = etree.SubElement(ln, qn("a:headEnd"))
        e.set("type", "triangle"); e.set("w", "med"); e.set("len", "med")
    if head:
        e = etree.SubElement(ln, qn("a:tailEnd"))
        e.set("type", "triangle"); e.set("w", "med"); e.set("len", "med")
    return c


def data_arrow(shapes, x1, y1, x2, y2, **kw):
    return line(shapes, x1, y1, x2, y2, color=TEXT, lw=3, **kw)


def ctrl_arrow(shapes, x1, y1, x2, y2, **kw):
    return line(shapes, x1, y1, x2, y2, color=GRAY, lw=2, **kw)


def group(shapes):
    return shapes.add_group_shape()


def pic(shapes, path, x, y, w, h, align="center"):
    """Đặt ảnh vừa khung (x, y, w, h), giữ tỉ lệ."""
    from PIL import Image
    with Image.open(path) as im:
        iw, ih = im.size
    r = min(w / iw, h / ih)
    pw, ph = iw * r, ih * r
    px = x + (w - pw) / 2 if align == "center" else x
    py = y
    return shapes.add_picture(str(path), I(px), I(py), I(pw), I(ph))


# ---------------------------------------------------------------- biểu tượng tự vẽ
def ic_server(shapes, x, y, w, h, bays=4, filled=4, title=None, fill=SOFT, edge=NAVY, bay_fill=GRAY):
    g = group(shapes)
    rbox(g.shapes, x, y, w, h, fill=fill, line=edge, lw=2, radius=0.06)
    top = y + (0.5 if title else 0.18)
    if title:
        tb(g.shapes, x, y + 0.02, w, 0.45, title, size=20, bold=True, align=PP_ALIGN.CENTER)
    bh = (y + h - 0.15 - top) / bays
    for i in range(bays):
        f = bay_fill if i < filled else WHITE
        rbox(g.shapes, x + 0.15, top + i * bh + 0.04, w - 0.3, bh - 0.1, fill=f, line=edge, lw=1,
             radius=0.2)
    return g


def ic_computer(shapes, x, y, w, screen_text=None, screen_fill=C_FILL, edge=C_LINE, size=20):
    """Màn hình + chân đế. Cao khoảng 0.8*w."""
    g = group(shapes)
    sh = w * 0.62
    rbox(g.shapes, x, y, w, sh, fill=screen_fill, line=edge, lw=2.25, radius=0.06,
         text=screen_text, size=size, bold=True)
    rect(g.shapes, x + w * 0.44, y + sh, w * 0.12, w * 0.1, fill=edge)
    rbox(g.shapes, x + w * 0.28, y + sh + w * 0.1, w * 0.44, w * 0.06, fill=edge, radius=0.5)
    return g


def ic_disk(shapes, x, y, w, h, fill=HILITE, edge=ACCENT, text=None, size=20):
    return shp(shapes, MSO_SHAPE.CAN, x, y, w, h, fill=fill, line=edge, lw=2, text=text, size=size,
               bold=True)


def ic_cabinet(shapes, x, y, w, h, labels=("", "", ""), fill=SOFT, edge=NAVY):
    g = group(shapes)
    rbox(g.shapes, x, y, w, h, fill=fill, line=edge, lw=2.25, radius=0.04)
    n = len(labels)
    dh = (h - 0.2) / n
    for i, lb in enumerate(labels):
        rbox(g.shapes, x + 0.12, y + 0.1 + i * dh + 0.04, w - 0.24, dh - 0.08, fill=WHITE, line=edge,
             lw=1.5, radius=0.08, text=lb or None, size=20, anchor=MSO_ANCHOR.TOP)
        rbox(g.shapes, x + w / 2 - 0.25, y + 0.1 + (i + 1) * dh - 0.22, 0.5, 0.1, fill=edge, radius=0.5)
    return g


def ic_folder(shapes, x, y, w, h, text=None, fill=HILITE, edge=ACCENT, size=20):
    g = group(shapes)
    rbox(g.shapes, x, y, w * 0.42, h * 0.25, fill=fill, line=edge, lw=2, radius=0.3)
    rbox(g.shapes, x, y + h * 0.15, w, h * 0.85, fill=fill, line=edge, lw=2, radius=0.08, text=text,
         size=size, bold=True)
    return g


def ic_ticket(shapes, x, y, w, h, text="Vé số 27", fill=HILITE, edge=ACCENT, size=20):
    g = group(shapes)
    rbox(g.shapes, x, y, w, h, fill=fill, line=edge, lw=2, radius=0.15, text=text, size=size, bold=True)
    d = h * 0.34
    shp(g.shapes, MSO_SHAPE.OVAL, x - d / 2, y + h / 2 - d / 2, d, d, fill=WHITE, line=edge, lw=2)
    shp(g.shapes, MSO_SHAPE.OVAL, x + w - d / 2, y + h / 2 - d / 2, d, d, fill=WHITE, line=edge, lw=2)
    return g


def ic_bag(shapes, x, y, w, h, fill=K_FILL, edge=K_LINE):
    g = group(shapes)
    shp(g.shapes, MSO_SHAPE.ROUNDED_RECTANGLE, x + w * 0.3, y, w * 0.4, h * 0.3, fill=None, line=edge,
        lw=3, radius=0.5)
    rbox(g.shapes, x, y + h * 0.18, w, h * 0.82, fill=fill, line=edge, lw=2.25, radius=0.12)
    return g


def ic_photo(shapes, x, y, w, h, edge=K_LINE):
    g = group(shapes)
    rect(g.shapes, x, y, w, h, fill=WHITE, line=edge, lw=2.25)
    shp(g.shapes, MSO_SHAPE.ISOSCELES_TRIANGLE, x + w * 0.08, y + h * 0.42, w * 0.55, h * 0.5,
        fill=C_LINE)
    shp(g.shapes, MSO_SHAPE.ISOSCELES_TRIANGLE, x + w * 0.42, y + h * 0.55, w * 0.5, h * 0.37,
        fill=RGBColor(0x5C, 0xA8, 0x60))
    shp(g.shapes, MSO_SHAPE.OVAL, x + w * 0.68, y + h * 0.12, w * 0.16, w * 0.16, fill=RGBColor(0xF2, 0xB1, 0x34))
    return g


def ic_shelf(shapes, x, y, w, h, items=3, edge=K_LINE, item_fill=K_FILL):
    """Kệ 2 tầng, mỗi tầng vài hộp."""
    g = group(shapes)
    rect(g.shapes, x, y, 0.08, h, fill=edge)
    rect(g.shapes, x + w - 0.08, y, 0.08, h, fill=edge)
    for k in range(2):
        yy = y + (k + 1) * h / 2 - 0.08
        rect(g.shapes, x, yy, w, 0.08, fill=edge)
        bw = (w - 0.3) / items
        for i in range(items):
            rbox(g.shapes, x + 0.15 + i * bw + 0.04, yy - h / 2 + 0.22, bw - 0.08, h / 2 - 0.26,
                 fill=item_fill, line=edge, lw=1.25, radius=0.1)
    return g


def ic_clock(shapes, x, y, d, edge=NAVY):
    g = group(shapes)
    shp(g.shapes, MSO_SHAPE.OVAL, x, y, d, d, fill=WHITE, line=edge, lw=2.5)
    line(g.shapes, x + d / 2, y + d / 2, x + d / 2, y + d * 0.18, color=edge, lw=2.5, head=False)
    line(g.shapes, x + d / 2, y + d / 2, x + d * 0.76, y + d / 2, color=edge, lw=2.5, head=False)
    return g


def ic_person(shapes, x, y, w, edge=C_LINE, fill=C_FILL):
    g = group(shapes)
    shp(g.shapes, MSO_SHAPE.OVAL, x + w * 0.3, y, w * 0.4, w * 0.4, fill=fill, line=edge, lw=2)
    shp(g.shapes, MSO_SHAPE.ROUND_2_SAME_RECTANGLE, x + w * 0.1, y + w * 0.45, w * 0.8, w * 0.5,
        fill=fill, line=edge, lw=2)
    return g


# ---------------------------------------------------------------- animation
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


class Timing:
    """Dựng p:timing: mỗi bước là một cú bấm (hoặc tự chạy), các hình trong bước hiện cùng lúc."""

    def __init__(self):
        self.n = 2
        self.steps = []     # (kind, [(action, spid, dur_ms)])
        self.media = []
        self.sp_ids = []

    def _id(self):
        self.n += 1
        return self.n

    def click(self, *shapes):
        self.steps.append(("click", [("appear", s.shape_id, 0) for s in shapes]))
        for s in shapes:
            if s._element.tag == qn("p:sp"):
                self.sp_ids.append(s.shape_id)

    def autoplay(self, movie, dur_ms):
        self.steps.append(("auto", [("play", movie.shape_id, dur_ms)]))
        self.media.append(movie.shape_id)

    def xml(self):
        out = []
        for kind, items in self.steps:
            outer = self._id()
            mid = self._id()
            cond = ('<p:cond delay="indefinite"/>' if kind == "click" else
                    '<p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>')
            inner = []
            for j, (act, spid, dur) in enumerate(items):
                eid = self._id()
                if act == "appear":
                    nt = "clickEffect" if j == 0 else "withEffect"
                    sid = self._id()
                    inner.append(
                        f'<p:par><p:cTn id="{eid}" presetID="1" presetClass="entr" presetSubtype="0" '
                        f'fill="hold" grpId="0" nodeType="{nt}"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                        f'<p:childTnLst><p:set><p:cBhvr><p:cTn id="{sid}" dur="1" fill="hold"><p:stCondLst>'
                        f'<p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                        f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                        f'<p:to><p:strVal val="visible"/></p:to></p:set></p:childTnLst></p:cTn></p:par>')
                else:
                    sid = self._id()
                    inner.append(
                        f'<p:par><p:cTn id="{eid}" presetID="1" presetClass="mediacall" presetSubtype="0" '
                        f'fill="hold" nodeType="afterEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                        f'<p:childTnLst><p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="{sid}" '
                        f'dur="{dur}" fill="hold"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
                        f'</p:cmd></p:childTnLst></p:cTn></p:par>')
            out.append(
                f'<p:par><p:cTn id="{outer}" fill="hold"><p:stCondLst>{cond}</p:stCondLst><p:childTnLst>'
                f'<p:par><p:cTn id="{mid}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                f'<p:childTnLst>{"".join(inner)}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')
        media = []
        for spid in self.media:
            mid = self._id()
            media.append(
                f'<p:video><p:cMediaNode vol="80000"><p:cTn id="{mid}" fill="hold" display="0"><p:stCondLst>'
                f'<p:cond delay="indefinite"/></p:stCondLst><p:endCondLst><p:cond evt="onStopAudio" delay="0">'
                f'<p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:endCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/>'
                f'</p:tgtEl></p:cMediaNode></p:video>')
        bld = "".join(f'<p:bldP spid="{i}" grpId="0" animBg="1"/>' for i in self.sp_ids)
        bld = f"<p:bldLst>{bld}</p:bldLst>" if bld else ""
        return (
            f'<p:timing xmlns:p="{P_NS}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" '
            f'nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" '
            f'dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(out)}</p:childTnLst></p:cTn>'
            f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
            f'</p:seq>{"".join(media)}</p:childTnLst></p:cTn></p:par></p:tnLst>{bld}</p:timing>')

    def apply(self, slide):
        sld = slide._element
        old = sld.find(qn("p:timing"))
        if old is not None:
            sld.remove(old)
        if not self.steps:
            return
        el = etree.fromstring(self.xml())
        # p:timing phải đứng sau p:clrMapOvr và trước p:extLst
        ext = sld.find(qn("p:extLst"))
        if ext is not None:
            ext.addprevious(el)
        else:
            sld.append(el)
