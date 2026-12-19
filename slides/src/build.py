"""Dựng bộ slide NT132 nhóm 7 (Phiên F, 19/12/2026).

Chạy trên host Kali, từ gốc repo:
    python3 slides/src/build.py
Ra: slides/NT132-Nhom7-Slide.pptx (ngoài git, nhúng video từ video_demo/).

Nội dung theo TODO.md "Quyết định Phiên F" (F1–F15). Mọi chữ >= 20pt (C10).
Sửa nội dung thì sửa file này rồi dựng lại; đừng sửa tay file .pptx trước khi Dũng duyệt.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lib import *  # noqa: F401,F403

ROOT = Path(__file__).resolve().parents[2]
DIAG = ROOT / "diagrams"
ANH = Path(__file__).parent / "anh"
VID = ROOT / "video_demo"
OUT = ROOT / "slides" / "NT132-Nhom7-Slide.pptx"


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = I(SW)
        self.prs.slide_height = I(SH)
        self.blank = self.prs.slide_layouts[6]
        self.n = 0

    def _new(self, bg=None):
        s = self.prs.slides.add_slide(self.blank)
        self.n += 1
        if bg is not None:
            s.background.fill.solid()
            s.background.fill.fore_color.rgb = bg
        return s

    def _pageno(self, s, color=GRAY):
        tb(s.shapes, SW - LM - 1.0, 6.95, 1.0, 0.45, str(self.n), size=20, color=color, align=PP_ALIGN.RIGHT)

    @staticmethod
    def notes(s, text):
        s.notes_slide.notes_text_frame.text = text

    def content(self, title, chot=None, notes=""):
        s = self._new()
        tb(s.shapes, LM, 0.28, CW, 0.8, title, size=36, color=NAVY, font=TITLE_FONT, bold=True,
           anchor=MSO_ANCHOR.BOTTOM)
        rect(s.shapes, LM + 0.08, 1.12, 1.3, 0.06, fill=NAVY)
        ch = None
        if chot:
            ch = tb(s.shapes, LM, 6.38, CW - 1.1, 0.6, "⟹ " + chot, size=24, color=NAVY, bold=True,
                    anchor=MSO_ANCHOR.MIDDLE)
        self._pageno(s)
        self.notes(s, notes)
        return s, Timing(), ch

    def section(self, num, name, sub="", notes=""):
        s = self._new(NAVY)
        tb(s.shapes, 0.9, 2.2, 11.5, 1.0, name, size=48, color=WHITE, font=TITLE_FONT, bold=True,
           anchor=MSO_ANCHOR.BOTTOM)
        if sub:
            tb(s.shapes, 0.9, 3.25, 11.5, 0.6, sub, size=24, color=LIGHT_ON_NAVY)
        rect(s.shapes, 0.98, 4.05, 1.6, 0.06, fill=ACCENT)
        tb(s.shapes, 0.9, 4.2, 6, 2.0, num, size=110, color=WHITE, font=TITLE_FONT, bold=True)
        self._pageno(s, LIGHT_ON_NAVY)
        self.notes(s, notes)
        return s

    def diagram(self, title, img, chot, notes=""):
        s, t, ch = self.content(title, chot, notes)
        pic(s.shapes, img, LM, 1.35, CW, 4.95)
        return s

    def uc(self, title, story, more, demo, chot, notes=""):
        """Slide cơ chế của một UC: vùng hình bên trái (trả về), 3 thẻ bên phải (F14)."""
        s, t, ch = self.content(title, chot, notes)
        x, w = 8.6, SW - LM - 8.6
        y = 1.38
        for head, body, h in (("Câu chuyện", story, 1.64), ("Ceph còn làm được", more, 1.66),
                              ("Demo cho thấy", demo, 1.66)):
            rbox(s.shapes, x, y, w, h - 0.1, fill=SOFT, line=SOFT_LINE, lw=1, radius=0.06)
            rect(s.shapes, x, y, 0.07, h - 0.1, fill=ACCENT)
            tb(s.shapes, x + 0.12, y + 0.02, w - 0.15, 0.4, head, size=20, color=ACCENT, bold=True)
            tb(s.shapes, x + 0.12, y + 0.38, w - 0.15, h - 0.5, body, size=20, space_after=0)
            y += h
        return s, t, ch

    def video(self, title, path, poster, result, notes=""):
        s, t, _ = self.content(title, None, notes)
        vh = 5.62
        vw = vh * 16 / 9
        vx, vy = (SW - vw) / 2, 1.3
        mv = s.shapes.add_movie(str(path), I(vx), I(vy), I(vw), I(vh), poster_frame_image=str(poster),
                                mime_type="video/mp4")
        import subprocess
        dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]))
        box = rect(s.shapes, vx, vy + vh - 1.1, vw, 1.1, fill=NAVY, text=result, size=22, color=WHITE,
                   bold=True, align=PP_ALIGN.LEFT, margins=(0.2, 0.05))
        t.autoplay(mv, int(dur * 1000))
        t.click(box)
        t.apply(s)
        return s


# ====================================================================== nội dung
d = Deck()
SRC_BAOCAO = "Nguồn: báo cáo ch.1 (Phiên E1)."

# ---------------------------------------------------------------- 1. Bìa
s = d._new(NAVY)
tb(s.shapes, 0.8, 0.55, 8, 0.5, "NT132.R11.ANTT, Quản trị mạng và hệ thống", size=20, color=LIGHT_ON_NAVY)
tb(s.shapes, 0.8, 1.2, 7.7, 2.5, "Xây dựng dịch vụ lưu trữ và cổng lưu trữ (block, file, object) trên một cụm Ceph",
   size=40, color=WHITE, font=TITLE_FONT, bold=True, anchor=MSO_ANCHOR.BOTTOM)
tb(s.shapes, 0.8, 3.8, 7.7, 0.9, "Building up Storage Services and Storage Gateways with Ceph", size=22,
   color=LIGHT_ON_NAVY, italic=True)
rect(s.shapes, 0.88, 4.75, 1.6, 0.06, fill=ACCENT)
tb(s.shapes, 0.8, 4.95, 7.7, 2.3,
   "Giảng viên: **ThS. Nguyễn Duy**\nNhóm 7: Phan Hoàng Dũng (24520348)\nNguyễn Tiến Dũng (24520341)\n"
   "Huỳnh Đăng Khoa (24520815)", size=20, color=WHITE, space_after=2)
# hình bên phải: 3 máy gom thành một kho
for i in range(3):
    ic_server(s.shapes, 8.9 + i * 1.35, 1.5, 1.1, 1.5, bays=3, filled=3, fill=NAVY, edge=WHITE,
              bay_fill=LIGHT_ON_NAVY)
    line(s.shapes, 9.45 + i * 1.35, 3.1, 9.45 + i * 1.35, 3.75, color=WHITE, lw=2.5)
ic_disk(s.shapes, 9.0, 3.8, 3.75, 1.7, fill=K_FILL, edge=WHITE, text="Một kho chung", size=24)
tb(s.shapes, 8.6, 5.65, 4.4, 0.5, "block, file, object", size=22, color=LIGHT_ON_NAVY, align=PP_ALIGN.CENTER)
d.notes(s, "Chào thầy và các bạn. Tên đề tài theo báo cáo (E1-2). GV ghi như báo cáo (F12).")

# ---------------------------------------------------------------- 2. Nội dung
s, t, _ = d.content("Nội dung trình bày", notes="5 phần. Thời lượng khoảng 27 phút gồm cả video demo.")
items = [("I", "Giới thiệu", "Bối cảnh, phạm vi, mục tiêu, lợi ích"),
         ("II", "Ba kiểu lưu trữ và Ceph", "Block, file, object; Ceph là gì"),
         ("III", "Kiến trúc", "Business, Application, Integration, Infrastructure"),
         ("IV", "Use case và demo", "6 use case, có video chạy thật"),
         ("V", "Kết luận", "Kết quả, giới hạn, hướng phát triển")]
for k, (num, name, desc) in enumerate(items):
    col, row = (0, k) if k < 3 else (1, k - 3)
    x, y = LM + col * 6.25, 1.5 + row * 1.6
    rbox(s.shapes, x, y, 6.0, 1.4, fill=SOFT, line=SOFT_LINE, lw=1, radius=0.08)
    tb(s.shapes, x + 0.15, y, 1.0, 1.4, num, size=32, color=ACCENT, font=TITLE_FONT, bold=True,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(s.shapes, x + 1.15, y + 0.12, 4.8, 0.5, name, size=24, bold=True, color=NAVY)
    tb(s.shapes, x + 1.15, y + 0.62, 4.8, 0.7, desc, size=20, color=GRAY)

# ======================================================== I. GIỚI THIỆU
d.section("I.", "Giới thiệu", "Bối cảnh, phạm vi, mục tiêu, lợi ích")

# ---------------------------------------------------------------- Bối cảnh và phạm vi
s, t, ch = d.content("1. Bối cảnh và phạm vi", "Cần một nền tảng phục vụ cả 3 nhu cầu",
                     notes="Công ty giả định ~50 người (E1-4). 3 nhu cầu, 3 vấn đề, phạm vi trong/ngoài. " + SRC_BAOCAO)
tb(s.shapes, LM, 1.25, 7.2, 0.45, "Một công ty giả định, khoảng 50 nhân viên, có 3 nhu cầu:", size=20, color=GRAY)
needs = []
g = group(s.shapes)
ic_person(g.shapes, 0.75, 1.95, 0.8); ic_person(g.shapes, 1.35, 1.95, 0.8)
ic_folder(g.shapes, 0.95, 2.85, 1.1, 0.75, text="Z:")
tb(g.shapes, LM, 3.7, 2.35, 0.75, "Phòng kế toán cần thư mục chung", size=20, align=PP_ALIGN.CENTER, space_after=0)
needs.append(g)
g = group(s.shapes)
ic_server(g.shapes, 3.35, 1.85, 1.2, 1.75, bays=4, filled=4)
ic_disk(g.shapes, 4.65, 2.55, 0.55, 0.75, text="+")
tb(g.shapes, 2.95, 3.7, 2.35, 0.75, "Máy chủ cần thêm ổ, đã hết khe", size=20, align=PP_ALIGN.CENTER, space_after=0)
needs.append(g)
g = group(s.shapes)
rbox(g.shapes, 5.5, 1.9, 1.9, 1.65, fill=WHITE, line=C_LINE, lw=2, radius=0.05)
rect(g.shapes, 5.5, 1.9, 1.9, 0.3, fill=C_LINE)
ic_photo(g.shapes, 5.7, 2.35, 0.7, 0.55); ic_photo(g.shapes, 6.5, 2.35, 0.7, 0.55)
ic_photo(g.shapes, 5.7, 2.95, 0.7, 0.55); ic_photo(g.shapes, 6.5, 2.95, 0.7, 0.55)
tb(g.shapes, 5.3, 3.7, 2.35, 0.75, "Web bán hàng cần chỗ cất ảnh", size=20, align=PP_ALIGN.CENTER, space_after=0)
needs.append(g)
prob = group(s.shapes)
rbox(prob.shapes, LM, 4.55, 7.15, 1.75, fill=SOFT, line=SOFT_LINE, lw=1, radius=0.05)
tb(prob.shapes, LM + 0.1, 4.6, 7.0, 1.7,
   "**Mua 3 thiết bị riêng thì:**\n- 3 hệ thống, phải quản trị và mở rộng riêng\n- Hỏng một máy là mất truy cập dữ liệu\n"
   "- Dễ cấp quyền quá rộng, một người chiếm hết chỗ", size=20, space_after=0)
scope = group(s.shapes)
x0 = 8.0
rbox(scope.shapes, x0, 1.3, SW - LM - x0, 2.45, fill=WHITE, line=NAVY, lw=1.5, radius=0.05)
tb(scope.shapes, x0 + 0.1, 1.33, SW - LM - x0 - 0.2, 2.4,
   "**Nhóm làm (phạm vi)**\n- 1 cụm Ceph: 4 máy ảo, 1 laptop\n- Cả 3 kiểu: ổ đĩa, thư mục chung, kho S3\n"
   "- Phân quyền, giới hạn, thêm và tắt máy", size=20, space_after=0)
rbox(scope.shapes, x0, 3.9, SW - LM - x0, 2.4, fill=WHITE, line=GRAY, lw=1.5, radius=0.05)
tb(scope.shapes, x0 + 0.1, 3.93, SW - LM - x0 - 0.2, 2.35,
   "**Không làm**\n- TrueNAS, MinIO (đề gốc, thầy cho đổi sang Ceph)\n- Gateway iSCSI, NVMe-oF\n"
   "- Quyền theo nhóm người (IAM group)", size=20, color=GRAY, space_after=0)
for x in needs:
    t.click(x)
t.click(prob); t.click(scope); t.click(ch); t.apply(s)

# ---------------------------------------------------------------- Mục tiêu
s, t, ch = d.content("2. Mục tiêu", "Một nền tảng chung, bền khi có sự cố, an toàn khi dùng chung",
                     notes="Ba mục tiêu (không dùng nhãn M1/M2/M3, Dũng chốt 19/12), mỗi mục tiêu giải một vấn đề ở slide trước. " + SRC_BAOCAO)
tb(s.shapes, LM, 1.3, 4.6, 0.45, "Vấn đề", size=20, color=GRAY, bold=True)
tb(s.shapes, 5.75, 1.3, 6, 0.45, "Mục tiêu của nhóm", size=20, color=ACCENT, bold=True)
rows = [("3 kiểu dữ liệu, 3 thiết bị riêng", "1", "Một nền tảng Ceph cho cả ổ đĩa, thư mục chung và kho S3"),
        ("Hỏng một máy là mất truy cập; khó mở rộng", "2", "Hỏng một máy không mất dữ liệu; thêm máy không phải dừng"),
        ("Kho dùng chung dễ bị cấp quyền quá rộng, bị chiếm hết chỗ", "3",
         "Kiểm soát ai được làm gì, và mỗi người được dùng bao nhiêu")]
for k, (prb, m, goal) in enumerate(rows):
    y = 1.8 + k * 1.5
    g = group(s.shapes)
    rbox(g.shapes, LM, y, 4.6, 1.3, fill=SOFT, line=SOFT_LINE, lw=1, radius=0.08, text=prb, size=20,
         color=GRAY, align=PP_ALIGN.LEFT, margins=(0.15, 0.05))
    data_arrow(g.shapes, 5.2, y + 0.65, 5.7, y + 0.65)
    rbox(g.shapes, 5.75, y, SW - LM - 5.75, 1.3, fill=WHITE, line=NAVY, lw=2, radius=0.08)
    tb(g.shapes, 5.85, y, 1.0, 1.3, m, size=32, color=ACCENT, font=TITLE_FONT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    tb(g.shapes, 6.85, y, SW - LM - 7.0, 1.3, goal, size=22, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    t.click(g)
t.click(ch); t.apply(s)

# ---------------------------------------------------------------- Lợi ích
s, t, ch = d.content("3. Lợi ích", "Lợi ích nào cũng có use case chạy thật ở phần IV",
                     notes="Thầy: ít nhất 3 lợi ích phải nằm trong use case và có trong demo. Phát biểu trong giới hạn đã kiểm thử. "
                     + SRC_BAOCAO)
cards = [("Giảm rủi ro mất dữ liệu", "Hỏng 1 máy vẫn đọc, ghi được; máy quay lại thì tự đồng bộ.\nChia mảnh EC 2+1 chỉ tốn 1,5 lần chỗ, thay vì 3 lần.", "UC5b"),
         ("Một nền tảng cho mọi kiểu dữ liệu", "Thư mục chung, ổ đĩa, kho S3 dùng được với công cụ có sẵn.\nThêm máy là thêm chỗ.", "UC1, UC2, UC3, UC5a"),
         ("Kiểm soát truy cập và tài nguyên", "Mỗi người chỉ làm đúng việc được cấp.\nKhông ai chiếm hết chỗ hay làm nghẽn kho.", "UC4, UC6")]
cw = (CW - 0.4) / 3
for k, (head, body, uc) in enumerate(cards):
    x = LM + k * (cw + 0.2)
    g = group(s.shapes)
    rbox(g.shapes, x, 1.4, cw, 4.85, fill=SOFT, line=SOFT_LINE, lw=1, radius=0.05)
    tb(g.shapes, x + 0.15, 1.5, cw - 0.3, 1.05, head, size=24, bold=True, color=NAVY)
    tb(g.shapes, x + 0.15, 2.6, cw - 0.3, 2.6, body, size=20)
    rbox(g.shapes, x + 0.15, 5.3, cw - 0.3, 0.75, fill=HILITE, line=ACCENT, lw=1.25, radius=0.3,
         text="Chứng minh: " + uc, size=20, bold=True, color=ACCENT)
    t.click(g)
t.click(ch); t.apply(s)

# ======================================================== II. BA KIỂU LƯU TRỮ
d.section("II.", "Ba kiểu lưu trữ và Ceph", "Block, file, object; Ceph là gì, giữ dữ liệu ra sao")

# ---------------------------------------------------------------- Block
s, t, ch = d.content("1. Block: cho mượn một ổ cứng trống",
                     "Block: kho chỉ đưa một ổ trống, máy dùng tự lo phần file bên trong",
                     notes="Theo docs/noi-dung-block-file-object.md mục 1 (Dũng duyệt). 5 bước bấm. Lab không có tủ đĩa: Ceph đưa ổ qua mạng IP (UC2).")
st1 = group(s.shapes)
ic_server(st1.shapes, 0.9, 1.5, 2.2, 2.7, bays=4, filled=4, title="Máy chủ")
tb(st1.shapes, 0.55, 4.25, 2.9, 0.8, "Khe cắm ổ đã đầy", size=20, align=PP_ALIGN.CENTER)
st2 = group(s.shapes)
rbox(st2.shapes, 8.3, 1.4, 4.4, 3.0, fill=SOFT, line=NAVY, lw=2.25, radius=0.03)
for r in range(4):
    for c in range(7):
        ic_disk(st2.shapes, 8.5 + c * 0.6, 1.6 + r * 0.68, 0.45, 0.55, fill=WHITE, edge=GRAY)
tb(st2.shapes, 8.3, 4.45, 4.4, 0.8, "Tủ đĩa (SAN): hàng trăm ổ", size=20, align=PP_ALIGN.CENTER, bold=True)
st3 = group(s.shapes)
rbox(st3.shapes, 8.42, 1.52, 1.35, 2.75, fill=None, line=ACCENT, lw=4, radius=0.08)
tb(st3.shapes, 6.3, 1.55, 1.85, 0.8, "Cắt ra\n5 TB", size=22, color=ACCENT, bold=True, align=PP_ALIGN.RIGHT,
   space_after=0)
st4 = group(s.shapes)
data_arrow(st4.shapes, 8.3, 3.2, 3.2, 3.2)
tb(st4.shapes, 3.6, 2.7, 4.5, 0.5, "Nối bằng FC hoặc iSCSI", size=20, align=PP_ALIGN.CENTER, bold=True)
st5 = group(s.shapes)
ic_disk(st5.shapes, 4.35, 3.55, 1.6, 1.4, text="5 TB\ntrống", size=20)
tb(st5.shapes, 2.6, 5.05, 7.0, 1.2,
   "Máy chủ thấy như vừa cắm thêm một ổ cứng.\nNó tự định dạng (format) rồi dùng như ổ của mình.", size=20,
   align=PP_ALIGN.CENTER)
for x in (st1, st2, st3, st4, st5, ch):
    t.click(x)
t.apply(s)

# ---------------------------------------------------------------- File
s, t, ch = d.content("2. File: tủ hồ sơ chung của cả phòng", "File: kho đã sắp sẵn thư mục, nhiều người cùng mở",
                     notes="noi-dung mục 2. Máy nhân viên nói chuyện với máy chủ file bằng SMB.")
st1 = group(s.shapes)
ic_cabinet(st1.shapes, 0.8, 1.45, 2.4, 3.0, labels=("Kế toán", "Nhân sự", "Kinh doanh"))
tb(st1.shapes, 0.5, 4.5, 3.0, 0.5, "Tủ hồ sơ chung", size=20, bold=True, align=PP_ALIGN.CENTER)
st2 = group(s.shapes)
for k, (a, b) in enumerate((("Tủ", "máy chủ file"), ("Ngăn, bìa", "thư mục"), ("Tờ giấy", "file"))):
    y = 1.6 + k * 0.95
    tb(st2.shapes, 3.45, y, 1.55, 0.6, a, size=22, bold=True, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    data_arrow(st2.shapes, 5.05, y + 0.3, 5.55, y + 0.3)
    tb(st2.shapes, 5.6, y, 2.0, 0.6, b, size=22, bold=True, color=ACCENT, anchor=MSO_ANCHOR.MIDDLE)
st3 = group(s.shapes)
ic_server(st3.shapes, 9.55, 1.4, 1.8, 2.0, bays=3, filled=3, title="Máy chủ file")
for k in range(3):
    xx = 7.85 + k * 1.75
    ic_computer(st3.shapes, xx, 4.25, 1.45, screen_text="Z:")
    ctrl_arrow(st3.shapes, xx + 0.72, 4.25, xx + 0.72, 3.85, head=False)
line(st3.shapes, 8.57, 3.85, 12.07, 3.85, color=GRAY, lw=2, head=False)
line(st3.shapes, 10.45, 3.85, 10.45, 3.4, color=GRAY, lw=2, head=False)
tb(st3.shapes, 10.55, 3.4, 2.3, 0.45, "nói bằng SMB", size=20, color=GRAY)
st4 = group(s.shapes)
tb(st4.shapes, LM, 5.0, 7.0, 0.45, "Tìm một file: đi lần lượt từng thư mục", size=20, bold=True)
xx = LM
for k, (lab, w) in enumerate((("Z:", 0.6), ("Ke toan", 1.3), ("2026", 0.85), ("bao-cao-thang-12.xlsx", 3.3))):
    last = k == 3
    rbox(st4.shapes, xx, 5.5, w, 0.6, fill=HILITE if last else SOFT, line=ACCENT if last else GRAY, lw=1.5,
         radius=0.2, text=lab, size=20, font=CODE_FONT if False else BODY_FONT, bold=last)
    xx += w
    if not last:
        tb(st4.shapes, xx - 0.02, 5.5, 0.32, 0.6, "›", size=24, bold=True, align=PP_ALIGN.CENTER,
           anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0))
        xx += 0.28
for x in (st1, st2, st3, st4, ch):
    t.click(x)
t.apply(s)

# ---------------------------------------------------------------- Object
s, t, ch = d.content("3. Object: gửi đồ ở quầy, lấy lại bằng vé",
                     "Object: gọi đúng tên là lấy được, không phải đi qua cây thư mục",
                     notes="noi-dung mục 3; câu về object theo kiem-chung 3.2: không nói 'object tìm nhanh hơn', nói 'lấy theo tên nhanh, mở rộng dễ'. S3 gửi và lấy object qua HTTP.")
st1 = group(s.shapes)
ic_bag(st1.shapes, 0.85, 1.45, 1.5, 1.7)
shp(st1.shapes, MSO_SHAPE.PENTAGON, 2.45, 2.05, 1.6, 0.6, fill=WHITE, line=K_LINE, lw=2,
    text="thẻ", size=20)
ic_ticket(st1.shapes, 0.95, 3.4, 2.1, 0.75, text="Vé số 27")
tb(st1.shapes, LM, 4.25, 3.8, 0.5, "Gửi túi, nhận vé", size=20, bold=True, align=PP_ALIGN.CENTER)
st2 = group(s.shapes)
for k, (a, b) in enumerate((("Túi", "dữ liệu, ví dụ một tấm ảnh"), ("Thẻ", "metadata: loại, ngày, ai tải lên"),
                            ("Số vé", "tên (key): anh-sp-27.jpg"))):
    y = 1.45 + k * 0.85
    tb(st2.shapes, 4.4, y, 1.2, 0.6, a, size=22, bold=True, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    data_arrow(st2.shapes, 5.65, y + 0.3, 6.15, y + 0.3)
    tb(st2.shapes, 6.2, y, 6.6, 0.6, b, size=22, color=ACCENT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
tb(st2.shapes, 4.4, 4.0, 8.3, 0.5, "Túi + thẻ + tên = một **object**", size=22, align=PP_ALIGN.LEFT)
st3 = group(s.shapes)
rbox(st3.shapes, LM, 4.75, 2.1, 1.35, fill=C_FILL, line=C_LINE, lw=2, text="Ứng dụng", size=22, bold=True)
data_arrow(st3.shapes, 2.7, 5.05, 5.0, 5.05)
tb(st3.shapes, 2.7, 4.55, 2.4, 0.45, "đưa tên (qua HTTP)", size=20, align=PP_ALIGN.CENTER)
data_arrow(st3.shapes, 5.0, 5.85, 2.7, 5.85)
tb(st3.shapes, 2.7, 5.88, 2.4, 0.45, "nhận lại ảnh", size=20, align=PP_ALIGN.CENTER)
ic_shelf(st3.shapes, 5.1, 4.6, 2.0, 1.65)
st4 = group(s.shapes)
ic_shelf(st4.shapes, 7.3, 4.6, 2.0, 1.65, edge=ACCENT, item_fill=HILITE)
tb(st4.shapes, 9.45, 4.65, 3.35, 1.6, "Hết chỗ: kê thêm kệ (thêm máy), lớn tới hàng PB", size=20,
   anchor=MSO_ANCHOR.MIDDLE)
for x in (st1, st2, st3, st4, ch):
    t.click(x)
t.apply(s)

# ---------------------------------------------------------------- Chốt 3 kiểu
s, t, ch = d.content("4. Ba kiểu, một cụm Ceph", "Ceph của nhóm làm được cả 3 kiểu trên cùng một cụm máy",
                     notes="noi-dung mục 4 (bảng so sánh) và mục 5 (slide chốt).")
cols = [("Block", "Một ổ trống, máy tự format", "Ổ đĩa qua mạng (UC2)"),
        ("File", "Thư mục và file", "Thư mục chia sẻ SMB (UC1)"),
        ("Object", "Object, gọi theo tên", "Kho S3 (UC3, UC4, UC6)")]
cw = (CW - 0.4) / 3
gs = []
for k, (name, see, ours) in enumerate(cols):
    x = LM + k * (cw + 0.2)
    g = group(s.shapes)
    rbox(g.shapes, x, 1.35, cw, 3.85, fill=SOFT, line=SOFT_LINE, lw=1, radius=0.05)
    if k == 0:
        ic_disk(g.shapes, x + cw / 2 - 0.6, 1.5, 1.2, 1.2, text="trống", size=20)
    elif k == 1:
        ic_cabinet(g.shapes, x + cw / 2 - 0.55, 1.45, 1.1, 1.3, labels=("", "", ""))
    else:
        ic_ticket(g.shapes, x + cw / 2 - 0.85, 1.75, 1.7, 0.7, text="Vé số 27")
    tb(g.shapes, x, 2.8, cw, 0.55, name, size=28, bold=True, color=NAVY, font=TITLE_FONT, align=PP_ALIGN.CENTER)
    tb(g.shapes, x + 0.15, 3.4, cw - 0.3, 0.8, "Người dùng thấy:\n" + see, size=20, align=PP_ALIGN.CENTER,
       space_after=0)
    rbox(g.shapes, x + 0.15, 4.3, cw - 0.3, 0.75, fill=HILITE, line=ACCENT, lw=1.25, radius=0.3, text=ours,
         size=20, bold=True, color=ACCENT)
    gs.append(g)
bar = group(s.shapes)
for k in range(3):
    xc = LM + k * (cw + 0.2) + cw / 2
    line(bar.shapes, xc, 5.2, xc, 5.45, color=K_LINE, lw=2.5, head=False)
rbox(bar.shapes, LM, 5.45, CW, 0.75, fill=K_FILL, line=K_LINE, lw=2, radius=0.2,
     text="Một cụm Ceph: ceph1, ceph2, ceph3 (thêm ceph4 ở UC5a)", size=22, bold=True)
for x in gs + [bar, ch]:
    t.click(x)
t.apply(s)

# ---------------------------------------------------------------- Ceph là gì
s, t, ch = d.content("5. Ceph là gì", "Nhiều máy thường thành một kho; Ceph tự tính dữ liệu nằm ở đâu",
                     notes="Tổng quan công nghệ (What). Ví dụ công ty kho hàng theo giai-thich-so-do hình 03 (Dũng duyệt). "
                     "CRUSH: docs Tentacle architecture/ (client tự tính vị trí, không bảng trung tâm). SDS: báo cáo 2.2.")
tb(s.shapes, LM, 1.25, CW, 0.85,
   "Phần mềm mã nguồn mở, gom ổ đĩa của nhiều máy thường thành một kho chung "
   "(lưu trữ định nghĩa bằng phần mềm, SDS).", size=22)
st1 = group(s.shapes)
for i in range(3):
    xx = LM + 0.1 + i * 1.55
    rbox(st1.shapes, xx, 2.3, 1.35, 1.0, fill=H_FILL, line=H_LINE, lw=2, radius=0.08, text=f"ceph{i+1}",
         size=20, bold=True, anchor=MSO_ANCHOR.TOP)
    ic_disk(st1.shapes, xx + 0.45, 2.75, 0.45, 0.45, fill=K_FILL, edge=K_LINE)
    line(st1.shapes, xx + 0.67, 3.3, xx + 0.67, 3.7, color=K_LINE, lw=2.5)
rbox(st1.shapes, LM + 0.1, 3.72, 4.45, 0.8, fill=K_FILL, line=K_LINE, lw=2.25, radius=0.15,
     text="Một kho chung", size=22, bold=True)
st3 = group(s.shapes)
tb(st3.shapes, LM, 4.7, 4.75, 1.6,
   "Chỗ đặt dữ liệu được **tính** bằng công thức (CRUSH) từ danh sách máy, không tra bảng.", size=20)
st2 = group(s.shapes)
x0 = 5.6
tb(st2.shapes, x0, 2.25, 7.2, 0.45, "Giống một công ty kho hàng:", size=22, bold=True, color=NAVY)
roles = [("OSD", "Kệ hàng: nơi cất dữ liệu, mỗi ổ một OSD", K_FILL, K_LINE),
         ("MON", "Giữ sơ đồ kho: biết kệ nào đang chạy", K_FILL, K_LINE),
         ("MDS", "Giữ sổ mục lục: tên file, thư mục", K_FILL, K_LINE),
         ("MGR", "Phòng quản lý: trang web xem tình trạng", K_FILL, K_LINE),
         ("Samba, RGW", "Người phiên dịch: SMB, S3 sang ngôn ngữ Ceph", G_FILL, G_LINE)]
for k, (n, desc, f, e) in enumerate(roles):
    y = 2.78 + k * 0.7
    rbox(st2.shapes, x0, y, 1.75, 0.6, fill=f, line=e, lw=2, radius=0.12, text=n, size=20, bold=True)
    tb(st2.shapes, x0 + 1.85, y, SW - LM - x0 - 1.85, 0.6, desc, size=20, anchor=MSO_ANCHOR.MIDDLE)
for x in (st1, st2, st3, ch):
    t.click(x)
t.apply(s)

# ---------------------------------------------------------------- Giữ dữ liệu an toàn
s, t, ch = d.content("6. Ceph giữ dữ liệu an toàn thế nào", "Mất 1 máy vẫn còn đủ để ghép lại dữ liệu",
                     notes="Cách hoạt động (How). Ví dụ XOR lấy từ slide 7 bộ v3 (Dũng chọn). Lab: pool ec21 k=2 m=1, plugin isa, m=1 tính bằng XOR "
                     "[đã chạy 18/12, mã nguồn ErasureCodeIsa.cc]. Pool CephFS, rbd: 3 bản sao.")
L = group(s.shapes)
tb(L.shapes, LM, 1.3, 5.7, 0.5, "Cách 1: giữ 3 bản giống nhau", size=24, bold=True, color=NAVY)
for i in range(3):
    xx = LM + i * 1.9
    rbox(L.shapes, xx, 1.9, 1.7, 1.25, fill=H_FILL, line=H_LINE, lw=2, radius=0.08, text=f"ceph{i+1}",
         size=20, bold=True, anchor=MSO_ANCHOR.TOP)
    rbox(L.shapes, xx + 0.3, 2.42, 1.1, 0.55, fill=K_FILL, line=K_LINE, lw=1.5, radius=0.15, text="File",
         size=20, bold=True)
tb(L.shapes, LM, 3.35, 5.7, 1.0, "Nhóm dùng cho thư mục chung và ổ đĩa", size=20, color=GRAY)
tb(L.shapes, LM, 4.85, 5.7, 0.45, "Dùng được **1/3** dung lượng", size=20)
rbox(L.shapes, LM, 5.35, 5.5, 0.4, fill=SOFT, line=SOFT_LINE, lw=1, radius=0.5)
rbox(L.shapes, LM, 5.35, 5.5 / 3, 0.4, fill=GRAY, radius=0.5)
x0 = 6.75
R1 = group(s.shapes)
tb(R1.shapes, x0, 1.3, 6.1, 0.5, "Cách 2: chia mảnh EC 2+1", size=24, bold=True, color=NAVY)
blocks = [("ceph1", "A = 1010", K_FILL, K_LINE), ("ceph2", "B = 0110", K_FILL, K_LINE),
          ("ceph3", "P = 1100", G_FILL, G_LINE)]
for i, (n, v, f, e) in enumerate(blocks):
    xx = x0 + i * 2.03
    rbox(R1.shapes, xx, 1.9, 1.9, 1.25, fill=f, line=e, lw=2, radius=0.08)
    tb(R1.shapes, xx, 1.92, 1.9, 0.45, n, size=20, bold=True, align=PP_ALIGN.CENTER)
    tb(R1.shapes, xx, 2.4, 1.9, 0.6, v, size=22, bold=True, font=CODE_FONT, align=PP_ALIGN.CENTER)
tb(R1.shapes, x0, 3.2, 6.1, 0.5, "A, B: 2 mảnh dữ liệu.  P = A ⊕ B: mảnh dự phòng", size=20, color=GRAY)
R2 = group(s.shapes)
rbox(R2.shapes, x0 + 2.03, 1.9, 1.9, 1.25, fill=OFF, line=GRAY, lw=2, radius=0.08)
tb(R2.shapes, x0 + 2.03, 1.92, 1.9, 0.45, "ceph2", size=20, bold=True, align=PP_ALIGN.CENTER)
tb(R2.shapes, x0 + 2.03, 2.4, 1.9, 0.6, "mất", size=22, bold=True, align=PP_ALIGN.CENTER, color=TEXT)
R3 = group(s.shapes)
rbox(R3.shapes, x0, 3.75, 6.05, 0.95, fill=NAVY, radius=0.08,
     text="B = A ⊕ P = 1010 ⊕ 1100 = 0110", size=22, color=WHITE, font=CODE_FONT, bold=True)
tb(R3.shapes, x0, 4.72, 6.1, 0.5, "⊕ (XOR): hai bit giống nhau ra 0, khác nhau ra 1", size=20, color=GRAY)
R4 = group(s.shapes)
tb(R4.shapes, x0, 5.25, 6.1, 0.45, "Dùng được **2/3** dung lượng; nhóm dùng cho kho S3", size=20)
rbox(R4.shapes, x0, 5.75, 6.05, 0.4, fill=SOFT, line=SOFT_LINE, lw=1, radius=0.5)
rbox(R4.shapes, x0, 5.75, 6.05 * 2 / 3, 0.4, fill=K_LINE, radius=0.5)
for x in (L, R1, R2, R3, R4, ch):
    t.click(x)
t.apply(s)

# ======================================================== III. KIẾN TRÚC
d.section("III.", "Kiến trúc", "Business, Application, Integration, Infrastructure")
d.diagram("1. Business: hệ thống phục vụ ai, làm được gì", DIAG / "02-business.png",
          "Mọi người dùng đều do cùng một cụm Ceph phục vụ",
          notes="Hình 02 (Dũng duyệt; phiên chính sửa thành UC5a/UC5b, thay PNG khi có). Lời giảng: docs/giai-thich-so-do.md hình 02.")
d.diagram("2. Application: các phần mềm nói chuyện thế nào", DIAG / "03-application.png",
          "3 cửa vào: ổ đĩa đi thẳng, file qua Samba, object qua RGW",
          notes="Hình 03. Lời giảng: giai-thich-so-do hình 03. Block đi qua mạng IP tới MON rồi OSD (kiem-chung mục 1).")
s, t, ch = d.content("3. Integration: yêu cầu đi qua những đâu",
                     "Mỗi luồng sẽ được giải thích ở use case của nó",
                     notes="F10: slide này chỉ giới thiệu 3 luồng (chữ trong hình nhỏ, đã chấp nhận). Hình 04 ở UC1, 05 ở UC4, 06 ở UC5b.")
tb(s.shapes, LM, 1.25, CW, 0.5, "Mỗi use case là một luồng: client, gateway, lõi Ceph", size=22)
cw = (CW - 0.4) / 3
for k, (img, cap) in enumerate(((DIAG / "04-luong-uc1-smb.png", "UC1: ghi một file qua SMB"),
                                (DIAG / "05-luong-uc4-phan-quyen.png", "UC4: kho S3 kiểm tra một yêu cầu"),
                                (DIAG / "06-luong-uc5-chiu-loi.png", "UC5b: đọc file khi một máy tắt"))):
    x = LM + k * (cw + 0.2)
    rbox(s.shapes, x, 1.9, cw, 4.35, fill=WHITE, line=SOFT_LINE, lw=1, radius=0.04)
    pic(s.shapes, img, x + 0.1, 2.05, cw - 0.2, 3.2)
    tb(s.shapes, x + 0.1, 5.3, cw - 0.2, 0.9, cap, size=20, bold=True, align=PP_ALIGN.CENTER)
d.diagram("4. Infrastructure: một laptop chạy 4 máy ảo", DIAG / "08-infrastructure.png",
          "4 máy ảo cắm chung một mạng ảo, mỗi máy một địa chỉ cố định",
          notes="Hình 08. Lời giảng: giai-thich-so-do hình 08 (MON cổng cố định 3300/6789; OSD, MDS, MGR tự chọn cổng 6800–7568). "
          "Cấu hình RAM, vCPU ở báo cáo.")

# ======================================================== IV. USE CASE
d.section("IV.", "Use case và demo", "Mỗi use case: cơ chế trước, video chạy thật sau")

V = {"uc1": (VID / "uc1/uc1_final.mp4", ANH / "poster-uc1.jpg"),
     "uc2": (VID / "uc2/uc2_final.mp4", ANH / "poster-uc2.jpg"),
     "uc3": (VID / "uc3/uc3_final.mp4", ANH / "poster-uc3.jpg"),
     "uc4": (VID / "uc4/uc4_final.mp4", ANH / "poster-uc4.jpg"),
     "uc5a": (VID / "uc5/uc5a_slide.mp4", ANH / "poster-uc5a.jpg"),
     "uc5b": (VID / "uc5/uc5b_slide.mp4", ANH / "poster-uc5b.jpg"),
     "uc6": (VID / "uc6/uc6_final.mp4", ANH / "poster-uc6.jpg"),
     "uc6v1": (VID / "uc6/uc6v1_final.mp4", ANH / "poster-uc6v1.jpg")}
DEMO = "Kết quả: docs/demo-ket-qua.md mục 4 [đã chạy 18/12]. Lệnh: docs/huong-dan-demo.md mục 6."

# ---------------------------------------------------------------- UC1
s, t, ch = d.uc("UC1: Chia sẻ file qua SMB",
                "Phòng kế toán cần một thư mục chung, mở như ổ Z: trên máy mình.",
                "Chia sẻ cho máy Linux qua NFS; chụp snapshot thư mục; giới hạn dung lượng từng thư mục.",
                "Chép baocao.pdf (8 MB) qua SMB rồi tải về: md5 trùng; dữ liệu trong Ceph tăng 8 MiB.",
                "Tên file vào sổ mục lục (MDS), nội dung lên kệ (OSD), 3 bản",
                notes="Hình 04, lời giảng giai-thich-so-do hình 04. 'Còn làm được' [docs Tentacle: mgr/nfs, cephfs/snapshots, "
                "cephfs/quota]. " + DEMO)
pic(s.shapes, DIAG / "04-luong-uc1-smb.png", LM, 1.5, 7.85, 4.75)
d.video("Demo UC1: Chia sẻ file qua SMB", *V["uc1"],
        "124 B lên 8.0 MiB, md5 trùng\n⟹ file thật sự nằm trong cụm Ceph",
        notes="Video 64 s, tự chạy. Nói kèm theo chú thích trong video. Bấm 1 lần cho dòng kết quả. " + DEMO)

# ---------------------------------------------------------------- UC2
s, t, ch = d.uc("UC2: Cấp ổ đĩa qua mạng",
                "Máy chủ hết khe cắm ổ. Cụm Ceph cho mượn một ổ 1 GiB qua mạng.",
                "Nới rộng ổ; chụp snapshot, nhân bản ổ; làm ổ cho máy ảo.",
                "Kali thấy ổ /dev/rbd0, chép file md5 trùng; lệnh ss thấy kết nối tới MON và OSD.",
                "Ổ đĩa đi qua mạng IP, Kali nói thẳng với MON và OSD",
                notes="Trả lời câu thầy hỏi 3 lần bằng lời: qua mạng IP, giao thức riêng của Ceph trên TCP; không FC, không iSCSI "
                "(kiem-chung 1.4; F9: không ghi FC/iSCSI trên slide). Driver rbd có sẵn trong nhân Linux. "
                "'Còn làm được' [docs rbd/rbd-snapshot, rbd resize, librbd QEMU]. " + DEMO)
a1 = group(s.shapes)
ic_computer(a1.shapes, 0.75, 2.0, 2.0, screen_text="Kali")
tb(a1.shapes, 0.5, 3.6, 2.5, 0.5, "Máy chủ Kali", size=20, bold=True, align=PP_ALIGN.CENTER)
cl = group(s.shapes)
rbox(cl.shapes, 5.4, 1.4, 2.95, 4.25, fill=None, line=K_LINE, lw=2, radius=0.04)
tb(cl.shapes, 5.4, 1.42, 2.95, 0.45, "Cụm Ceph", size=20, bold=True, color=K_LINE, align=PP_ALIGN.CENTER)
rbox(cl.shapes, 5.6, 1.9, 2.55, 0.7, fill=K_FILL, line=K_LINE, lw=2, radius=0.12, text="MON: sơ đồ kho",
     size=20, bold=True)
for k in range(3):
    rbox(cl.shapes, 5.6, 2.95 + k * 0.85, 2.55, 0.7, fill=K_FILL, line=K_LINE, lw=2, radius=0.12,
         text=f"OSD ceph{k+1}", size=20, bold=True)
a2 = group(s.shapes)
ctrl_arrow(a2.shapes, 2.8, 2.25, 5.6, 2.25)
tb(a2.shapes, 2.8, 1.75, 2.7, 0.45, "1. hỏi sơ đồ kho", size=20, color=GRAY, align=PP_ALIGN.CENTER)
a3 = group(s.shapes)
line(a3.shapes, 2.8, 2.95, 4.3, 2.95, head=False, lw=3)
line(a3.shapes, 4.3, 2.95, 4.3, 4.99, head=False, lw=3)
for k in range(3):
    data_arrow(a3.shapes, 4.3, 3.3 + k * 0.85, 5.6, 3.3 + k * 0.85)
tb(a3.shapes, 2.55, 3.05, 1.75, 1.2, "2. đọc, ghi thẳng tới kệ", size=20, bold=True, align=PP_ALIGN.RIGHT)
tb(a3.shapes, 5.4, 5.7, 2.95, 0.45, "tất cả qua mạng IP", size=20, color=GRAY, align=PP_ALIGN.CENTER)
a4 = group(s.shapes)
ic_disk(a4.shapes, 0.95, 4.25, 1.4, 1.1, text="1 GiB", size=20)
tb(a4.shapes, LM, 5.45, 4.3, 0.85, "Kali thấy ổ /dev/rbd0: format, dùng như ổ thật", size=20, bold=True)
for x in (a1, cl, a2, a3, a4, ch):
    t.click(x)
t.apply(s)
d.video("Demo UC2: Ổ đĩa qua mạng", *V["uc2"],
        "/dev/rbd0 dùng như ổ thật; Kali nối TCP tới MON :3300 và OSD :6800\n⟹ ổ đĩa đi qua mạng IP",
        notes="Video 80 s. Đoạn lệnh ss (0:52–1:01) là bằng chứng 'qua mạng IP'. Luôn gỡ ổ cuối UC2 nếu chạy live. " + DEMO)

# ---------------------------------------------------------------- UC3
s, t, ch = d.uc("UC3: Một kho S3 cho nhiều chương trình",
                "Trang web, công cụ sao lưu, script… cùng cất và lấy file ở một kho chung.",
                "Giữ nhiều phiên bản file; tự xóa file cũ theo luật; khóa file không cho xóa.",
                "aws cli tải lên, rclone thấy cùng file; link tạm 200 rồi 403; file 100 MB thành 13 phần.",
                "Chương trình nào nói được S3 cũng dùng chung được một kho",
                notes="Thầy dặn: nói cơ chế, bỏ chi tiết kỹ thuật (presigned URL, rclone). Nói: 'link tạm', 'chia phần'. "
                "'Còn làm được' [docs radosgw/s3 feature table: versioning, lifecycle, object lock]. " + DEMO)
b1 = group(s.shapes)
for k, n in enumerate(("aws cli", "rclone", "Trình duyệt")):
    rbox(b1.shapes, LM, 1.5 + k * 1.0, 2.3, 0.8, fill=C_FILL, line=C_LINE, lw=2, radius=0.12, text=n, size=20,
         bold=True)
    data_arrow(b1.shapes, 2.84, 1.9 + k * 1.0, 3.75, 1.9 + k * 1.0)
rbox(b1.shapes, 3.75, 1.4, 1.95, 2.95, fill=G_FILL, line=G_LINE, lw=2, radius=0.08,
     text="RGW\nmột địa chỉ S3", size=20, bold=True)
data_arrow(b1.shapes, 5.7, 2.9, 6.3, 2.9, tail=True)
rbox(b1.shapes, 6.3, 2.2, 1.95, 1.4, fill=K_FILL, line=K_LINE, lw=2, radius=0.08, text="Kho\nnhom7-data",
     size=20, bold=True)
b2 = group(s.shapes)
ic_clock(b2.shapes, 0.7, 4.6, 0.75)
tb(b2.shapes, 1.6, 4.5, 6.7, 0.95, "Link tạm 60 giây: còn hạn thì tải được (200), hết hạn bị từ chối (403)",
   size=20)
b3 = group(s.shapes)
tb(b3.shapes, LM, 5.55, 3.5, 0.7, "File 100 MB chia 13 phần", size=20, anchor=MSO_ANCHOR.MIDDLE)
for k in range(13):
    rect(b3.shapes, 4.1 + k * 0.32, 5.65, 0.27, 0.5, fill=K_FILL if k != 6 else HILITE,
         line=K_LINE if k != 6 else ACCENT, lw=1.25)
for x in (b1, b2, b3, ch):
    t.click(x)
t.apply(s)
d.video("Demo UC3: Một kho S3, nhiều chương trình", *V["uc3"],
        "aws cli và rclone thấy cùng file; link tạm 200 rồi 403 sau 60 giây\n⟹ một kho chung cho mọi chương trình nói S3",
        notes="Video 80 s. Phần chữ ký của link được che (không lộ key). " + DEMO)

# ---------------------------------------------------------------- UC4
s, t, ch = d.uc("UC4: Phân quyền S3 (1) cơ chế",
                "Kho dùng chung: phải quy định rõ ai được làm gì, trên bucket nào.",
                "Gắn luật cho nhóm người (group): vào nhóm là có quyền. Dashboard có 9 vai trò sẵn.",
                "Nhóm dùng bucket policy: alice-ro chỉ được đọc bucket nhom7-data.",
                "Mỗi dòng luật: ai, làm gì, trên cái gì, cho hay cấm; không ghi là cấm",
                notes="Q10: cơ chế trước, use case sau. Hình 07, lời giảng giai-thich-so-do hình 07. Nếu hỏi 'bao nhiêu quyền': 80 loại thao tác S3, "
                "gom 4 nhóm; RBAC kiểu thầy = IAM group (chỉ trình bày, không demo); dashboard 9 role, 19 scope x 4 quyền "
                "(kiem-chung 2.2, 2.6, 7.3).")
pic(s.shapes, DIAG / "07-co-che-phan-quyen.png", LM, 1.5, 7.85, 4.75)
s, t, ch = d.content("UC4: Phân quyền S3 (2) alice-ro chỉ được đọc",
                     "Đúng người (xác thực) chưa chắc được làm (phân quyền)",
                     notes="Hình 05, lời giảng giai-thich-so-do hình 05 (ví dụ tòa nhà: bảo vệ kiểm thẻ, nội quy trên cửa phòng).")
pic(s.shapes, DIAG / "05-luong-uc4-phan-quyen.png", LM, 1.35, CW, 4.5)
tb(s.shapes, LM, 5.85, CW, 0.5,
   "Demo: chưa có luật thì bị 403; có luật thì đọc được, ghi vẫn 403; chủ bucket ghi được (200)",
   size=20, color=GRAY, align=PP_ALIGN.CENTER)
d.video("Demo UC4: alice-ro chỉ được đọc", *V["uc4"],
        "alice-ro: đọc được, ghi bị 403; chủ bucket ghi được (200)\n⟹ luật chỉ cho alice đọc, đúng như cơ chế",
        notes="Video 76 s. Dòng 'NoneType' của aws cli là lỗi hiển thị; hàm s3try in mã HTTP thật (huong-dan-demo mục 7). " + DEMO)

# ---------------------------------------------------------------- UC5a
CR = ("UC5 'Thay đổi số node' (Q12): Ceph tính chỗ đặt dữ liệu bằng CRUSH từ danh sách máy hiện có; danh sách đổi thì tự tính lại, "
      "không sửa tay. ")
s, t, ch = d.uc("UC5a: Thêm node (cụm thay đổi số node)",
                "Kho sắp đầy: gắn thêm một máy khi cụm vẫn đang chạy.",
                "Gỡ máy có kế hoạch (drain); thêm nhiều ổ, nhiều máy cùng lúc.",
                "Thêm ceph4: OSD mới chạy sau 52 s, dời dữ liệu xong sau 88 s; 45 lên 60 GiB.",
                "Thêm máy là thêm chỗ, cụm không phải dừng",
                notes=CR + "Thêm ceph4 thì Ceph tự dời một phần dữ liệu (backfill). 'Còn làm được' [docs cephadm/host-management: "
                "drain]. " + DEMO)
tb(s.shapes, LM, 1.3, 7.9, 0.85,
   "Ceph tính chỗ đặt dữ liệu từ danh sách máy. Danh sách đổi thì Ceph tự tính lại.", size=20, bold=True,
   color=NAVY)
COLS = [K_LINE, C_LINE, G_LINE, H_LINE]
c1 = group(s.shapes)
for i in range(3):
    xx = LM + i * 1.95
    rbox(c1.shapes, xx, 2.25, 1.75, 2.35, fill=H_FILL, line=H_LINE, lw=2, radius=0.06, text=f"ceph{i+1}",
         size=20, bold=True, anchor=MSO_ANCHOR.TOP)
    for j in range(4):
        rect(c1.shapes, xx + 0.2 + (j % 2) * 0.72, 2.8 + (j // 2) * 0.72, 0.6, 0.6,
             fill=COLS[(i + j) % 4])
c2 = group(s.shapes)
xx = LM + 3 * 1.95 + 0.15
rbox(c2.shapes, xx, 2.25, 1.75, 2.35, fill=H_FILL, line=ACCENT, lw=3.5, radius=0.06, text="ceph4",
     size=20, bold=True, anchor=MSO_ANCHOR.TOP)
tb(c2.shapes, xx - 0.1, 4.65, 2.0, 0.45, "máy mới", size=20, color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
c3 = group(s.shapes)
for j in range(3):
    rect(c3.shapes, xx + 0.2 + (j % 2) * 0.72, 2.8 + (j // 2) * 0.72, 0.6, 0.6, fill=COLS[j])
data_arrow(c3.shapes, LM + 5.65, 3.45, xx - 0.05, 3.45)
tb(c3.shapes, LM, 4.7, 5.6, 0.5, "Ceph tự dời một phần dữ liệu sang (backfill)", size=20)
c4 = group(s.shapes)
tb(c4.shapes, LM, 5.3, 1.6, 0.45, "Trước", size=20, color=GRAY)
rect(c4.shapes, LM + 1.25, 5.35, 6.4 * 45 / 60, 0.38, fill=GRAY)
tb(c4.shapes, LM + 1.3 + 6.4 * 45 / 60, 5.3, 1.6, 0.45, "45 GiB", size=20, bold=True)
tb(c4.shapes, LM, 5.8, 1.6, 0.45, "Sau", size=20, color=GRAY)
rect(c4.shapes, LM + 1.25, 5.85, 6.4, 0.38, fill=K_LINE)
tb(c4.shapes, LM + 1.3 + 6.4 - 1.25, 5.8, 1.3, 0.45, "60 GiB", size=20, bold=True, color=WHITE)
for x in (c1, c2, c3, c4, ch):
    t.click(x)
t.apply(s)
d.video("Demo UC5a: Thêm ceph4 khi cụm đang chạy", *V["uc5a"],
        "OSD mới chạy sau 52 s, dời dữ liệu xong sau 88 s; 45 lên 60 GiB\n⟹ thêm máy là thêm chỗ, không phải dừng",
        notes="Video 106 s, cắt từ uc5_final.mp4 0:03.5–1:49.6 (bỏ thẻ tiêu đề cũ 'UC5: Chịu lỗi và mở rộng'). " + DEMO)

# ---------------------------------------------------------------- UC5b
s, t, ch = d.uc("UC5b: Tắt node (cụm thay đổi số node)",
                "Một máy mất điện đột ngột: dữ liệu còn không, còn dùng được không?",
                "Máy tắt quá 10 phút thì Ceph tự dựng lại mảnh thiếu ở máy khác.",
                "Tắt ceph3: vẫn phục vụ; file 200 MB tải về md5 trùng; bật lại tự đồng bộ.",
                "Mất 1 máy vẫn còn 2 trong 3 mảnh, đủ ghép lại file",
                notes=CR + "Tắt ceph3 thì phục vụ bằng các mảnh còn lại; bật lại thì tự đồng bộ. KHÔNG nói UC5b dựa vào ceph4: EC 2+1, "
                "min_size 2 mất 1 host vẫn active kể cả khi chỉ có 3 host. Hình 06 (phiên chính sửa tiêu đề thành UC5b). "
                "'Còn làm được': mon_osd_down_out_interval 600 s [docs]. min_size 3 (UC5-V1) ở phụ lục. " + DEMO)
pic(s.shapes, DIAG / "06-luong-uc5-chiu-loi.png", LM, 1.4, 7.85, 3.45)
steps = ["Tắt ngang ceph3", "Vẫn đọc, ghi được\n(md5 trùng)", "Bật lại: Ceph tự\nđồng bộ"]
gs = []
for k, txt in enumerate(steps):
    g = group(s.shapes)
    x = LM + k * 2.72
    rbox(g.shapes, x, 5.0, 2.35, 1.2, fill=SOFT, line=NAVY, lw=1.5, radius=0.1, text=txt, size=20, bold=True)
    if k:
        data_arrow(g.shapes, x - 0.35, 5.6, x - 0.02, 5.6)
    gs.append(g)
for x in gs + [ch]:
    t.click(x)
t.apply(s)
d.video("Demo UC5b: Tắt ngang ceph3", *V["uc5b"],
        "Thiếu ceph3 vẫn phục vụ, file tải về md5 trùng; bật lại tự đồng bộ\n⟹ mất 1 máy không mất dữ liệu",
        notes="Video 86 s, ghép từ uc5_final.mp4 1:49.6–2:46.6 và 3:33.1–4:02.1 (bỏ đoạn min_size 3 và cảnh báo cephadm, F11). "
        "ceph3 tắt 188 s, cờ noout đang bật nên Ceph không dựng lại lên ceph4. " + DEMO)

# ---------------------------------------------------------------- UC6
s, t, ch = d.uc("UC6: Ngưỡng và giới hạn",
                "Kho dùng chung giống gói cước: mỗi người một mức, và cả kho không được tràn.",
                "Quota theo dung lượng hoặc số object, cho user hoặc bucket; giới hạn cả đọc lẫn ghi.",
                "Object thứ 4 bị 403; lần ghi thứ 6 bị 503; hạ ngưỡng đầy thì file 3 bị chặn.",
                "Giới hạn từng người, và cả cụm tự chặn ghi khi sắp đầy",
                notes="'Còn làm được' [docs radosgw/admin quota, ratelimit: max_read_ops, max_write_ops, max_read_bytes, max_write_bytes]. "
                "Rate limit tính theo từng tiến trình RGW, không phải chống DDoS (báo cáo 1.4). Ngưỡng mặc định 0.85/0.90/0.95 "
                "[đã chạy 18/12]. " + DEMO)
q = group(s.shapes)
tb(q.shapes, LM, 1.35, 7.9, 0.45, "**Quota:** được cất bao nhiêu (tối đa 3 object)", size=20)
for k in range(4):
    last = k == 3
    rbox(q.shapes, LM + k * 1.0, 1.85, 0.85, 0.7, fill=OFF if last else C_FILL, line=GRAY if last else C_LINE,
         lw=2, radius=0.12, text=str(k + 1), size=20, bold=True)
tb(q.shapes, LM + 4.1, 1.88, 3.8, 0.65, "cái thứ 4: từ chối (403)", size=20, color=ACCENT, bold=True,
   anchor=MSO_ANCHOR.MIDDLE)
r_ = group(s.shapes)
tb(r_.shapes, LM, 2.85, 7.9, 0.45, "**Rate limit:** ghi nhanh cỡ nào (5 lần mỗi phút)", size=20)
for k in range(10):
    ok = k < 5
    rbox(r_.shapes, LM + k * 0.5, 3.35, 0.4, 0.7, fill=C_FILL if ok else OFF, line=C_LINE if ok else GRAY,
         lw=1.5, radius=0.15)
tb(r_.shapes, LM + 5.1, 3.38, 2.9, 0.65, "từ lần 6: chậm lại (503)", size=20, color=ACCENT, bold=True,
   anchor=MSO_ANCHOR.MIDDLE)
fu = group(s.shapes)
tb(fu.shapes, LM, 4.35, 7.9, 0.45, "**Cả cụm:** sắp đầy thì tự bảo vệ (thang 80 % tới 100 %)", size=20)
bx, bw = LM, 7.8
segs = [(80, 85, C_FILL), (85, 90, HILITE), (90, 95, G_FILL), (95, 100, RGBColor(0xF6, 0xC9, 0xC0))]
for a, b, f in segs:
    rect(fu.shapes, bx + (a - 80) / 20 * bw, 4.9, (b - a) / 20 * bw, 0.45, fill=f, line=GRAY, lw=1)
for v, lab in ((85, "85 %: cảnh báo"), (90, "90 %: ngừng dời dữ liệu"), (95, "95 %: chặn ghi")):
    xv = bx + (v - 80) / 20 * bw
    line(fu.shapes, xv, 4.85, xv, 5.45, color=TEXT, lw=2, head=False)
for v, lab, yy in ((85, "85 %: cảnh báo", 5.45), (95, "95 %: chặn ghi", 5.45), (90, "90 %: ngừng dời dữ liệu", 5.85)):
    xv = bx + (v - 80) / 20 * bw
    tb(fu.shapes, xv - 1.6, yy, 3.2, 0.42, lab, size=20, bold=(v == 95), align=PP_ALIGN.CENTER)
line(fu.shapes, bx + 0.5 * bw, 5.45, bx + 0.5 * bw, 5.85, color=TEXT, lw=1.5, head=False)
for x in (q, r_, fu, ch):
    t.click(x)
t.apply(s)
d.video("Demo UC6 (1): Quota và rate limit", *V["uc6"],
        "Object 4: 403 (vượt quota); lần ghi 6 tới 10: 503 (chậm lại)\n⟹ mỗi người chỉ dùng trong mức cho phép",
        notes="Video 51 s. " + DEMO)
d.video("Demo UC6 (2): Cụm đầy thì chặn ghi", *V["uc6v1"],
        "File 3 bị chặn, cụm báo OSD_FULL; trả ngưỡng về mặc định thì HEALTH_OK\n⟹ cụm sắp đầy thì chặn ghi để giữ an toàn dữ liệu",
        notes="Video 96 s (UC6-V1). Để demo nhanh, nhóm hạ ngưỡng xuống ngay trên mức đang dùng (0,82 %), rồi trả về mặc định. " + DEMO)

# ======================================================== V. KẾT LUẬN
d.section("V.", "Kết luận", "Kết quả, giới hạn, hướng phát triển")
s, t, ch = d.content("1. Kết quả so với mục tiêu", "Cả 3 mục tiêu đều có use case chạy thật trên lab",
                     notes="Nối ba mục tiêu với UC (thầy: use case phải chứng minh mục tiêu, lợi ích). Số liệu 18/12. " + DEMO)
rows = [("Mục tiêu", "Use case", "Kết quả trên lab (18/12)"),
        ("Một nền tảng cho cả 3 kiểu", "UC1, UC2, UC3", "Thư mục SMB, ổ đĩa qua mạng, kho S3 cùng chạy; md5 đều trùng"),
        ("Không mất dữ liệu, mở rộng không dừng", "UC5a, UC5b", "Thêm ceph4: 88 s, 45 lên 60 GiB; tắt ceph3: md5 vẫn trùng"),
        ("Kiểm soát kho dùng chung", "UC4, UC6", "alice-ro ghi bị 403; quota 403, rate limit 503; cụm đầy chặn ghi")]
tbl = s.shapes.add_table(4, 3, I(LM), I(1.45), I(CW), I(4.6)).table
for j, wv in enumerate((3.9, 2.0, 6.35)):
    tbl.columns[j].width = I(wv)
for i, row in enumerate(rows):
    for j, v in enumerate(row):
        c = tbl.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY if i == 0 else (SOFT if i % 2 else WHITE)
        fill_text(c.text_frame, v, size=20, bold=(i == 0 or j == 0), color=WHITE if i == 0 else TEXT,
                  anchor=MSO_ANCHOR.MIDDLE)
s, t, ch = d.content("2. Giới hạn và hướng phát triển", "Lab chứng minh được cơ chế; dùng thật cần nhiều máy vật lý",
                     notes="Giới hạn theo báo cáo 1.2 (ngoài phạm vi), 1.4 (giới hạn lợi ích). RGW chạy cổng 80 (HTTP) trên lab.")
half = (CW - 0.3) / 2
rbox(s.shapes, LM, 1.4, half, 4.85, fill=SOFT, line=SOFT_LINE, lw=1, radius=0.04)
tb(s.shapes, LM + 0.15, 1.5, half - 0.3, 4.7,
   "**Giới hạn**\n- Cả cụm trên 1 laptop: laptop hỏng là hỏng hết\n- EC 2+1 chỉ chịu mất 1 máy\n"
   "- Kho S3 chạy HTTP, chưa mã hóa đường truyền\n- Chưa làm quyền theo nhóm người, iSCSI, NVMe-oF", size=20)
rbox(s.shapes, LM + half + 0.3, 1.4, half, 4.85, fill=WHITE, line=NAVY, lw=1.5, radius=0.04)
tb(s.shapes, LM + half + 0.45, 1.5, half - 0.3, 4.7,
   "**Hướng phát triển**\n- Chạy trên nhiều máy thật, mỗi máy nhiều ổ\n- Bật HTTPS, thêm RGW thứ hai\n"
   "- Phân quyền theo nhóm người (IAM group)\n- Giám sát bằng Prometheus, Grafana", size=20)
s = d._new(NAVY)
tb(s.shapes, 0.9, 2.4, 11.5, 1.2, "Cảm ơn thầy và các bạn đã lắng nghe", size=44, color=WHITE, font=TITLE_FONT,
   bold=True, align=PP_ALIGN.CENTER)
rect(s.shapes, SW / 2 - 0.8, 3.75, 1.6, 0.06, fill=ACCENT)
tb(s.shapes, 0.9, 4.0, 11.5, 0.7, "Nhóm 7 sẵn sàng nhận câu hỏi", size=24, color=LIGHT_ON_NAVY, align=PP_ALIGN.CENTER)
d._pageno(s, LIGHT_ON_NAVY)

# ======================================================== PHỤ LỤC
d.section("A.", "Phụ lục", "Chỉ mở khi được hỏi")
d.diagram("A1. Deployment: phần mềm nào chạy ở máy nào", DIAG / "09-deployment.png",
          "Hỏng bất kỳ một máy nào, cụm vẫn chạy",
          notes="F6: hình 09 xuống phụ lục. CẦN THAY khi phiên chính xuất PNG mới (MDS active đổi theo lần khởi động). "
          "Lời giảng giai-thich-so-do hình 09.")
APP = [("A2. UC1: dung lượng trước và sau", "kq-uc1", "cephfs.cephfs.data từ 124 B lên 8.0 MiB, md5 trùng"),
       ("A3. UC2: ổ đi qua mạng IP", "kq-uc2", "Lệnh ss: Kali nối TCP tới MON :3300 và 3 OSD :68xx"),
       ("A4. UC3: link tạm hết hạn", "kq-uc3", "Cùng một link: lúc đầu HTTP 200, sau 60 giây HTTP 403"),
       ("A5. UC4: alice-ro và chủ bucket", "kq-uc4", "Cùng lệnh ghi: alice-ro 403 AccessDenied, nhom7-owner 200 OK"),
       ("A6. UC5a: dung lượng khi thêm ceph4", "kq-uc5a", "3 máy 45 GiB, thêm ceph4 thành 60 GiB"),
       ("A7. UC5b: tải file khi thiếu ceph3", "kq-uc5b", "md5 file tải về trùng file gốc"),
       ("A8. UC5b: thử min_size 3", "kq-uc5b-minsize",
        "Đòi đủ 3 mảnh: 25 PG chỉ còn peered, đọc treo; vì vậy để min_size 2"),
       ("A9. UC6: cụm đầy", "kq-uc6v1", "HEALTH_ERR, OSD_FULL: Ceph chặn ghi")]
for title, img, cap in APP:
    s, t, ch = d.content(title, notes="Ảnh cắt từ video 18/12 (" + img + "). " + DEMO)
    pic(s.shapes, ANH / f"{img}.jpg", LM, 1.35, CW, 4.95)
    tb(s.shapes, LM, 6.4, CW - 1.1, 0.5, cap, size=20, color=GRAY)
s, t, ch = d.content("A10. UC6: quota và rate limit", notes="Ảnh cắt từ video uc6_final.mp4. " + DEMO)
for k, (img, cap) in enumerate((("kq-uc6-quota", "Object thứ 4: 403 QuotaExceeded"),
                                ("kq-uc6-rate", "Từ lần ghi thứ 6: 503 SlowDown"))):
    x = LM + k * (CW / 2 + 0.1)
    pic(s.shapes, ANH / f"{img}.jpg", x, 1.6, CW / 2 - 0.1, 3.6)
    tb(s.shapes, x, 5.25, CW / 2 - 0.1, 0.5, cap, size=20, color=GRAY, align=PP_ALIGN.CENTER)

for title, img, cap in (("A11. Dashboard: 9 vai trò sẵn có", "dashboard-roles", "Trang Roles của dashboard: 9 vai trò dựng sẵn"),
                        ("A12. Dashboard: quyền của một vai trò", "dashboard-role-administrator",
                         "Vai trò administrator: 19 nhóm chức năng, mỗi nhóm 4 quyền (đọc, tạo, sửa, xóa)")):
    s, t, ch = d.content(title, notes="Phiên Demo chụp 19/12 (docs/demo-ket-qua.md mục 5). Mở khi bị hỏi 'bao nhiêu role, "
                         "bao nhiêu quyền' (kiem-chung 2.2, 7.3).")
    pic(s.shapes, ANH / f"{img}.png", LM, 1.35, CW, 4.95)
    tb(s.shapes, LM, 6.4, CW - 1.1, 0.5, cap, size=20, color=GRAY)

OUT.parent.mkdir(exist_ok=True)
d.prs.save(OUT)
print("Đã ghi", OUT, d.n, "slide")
