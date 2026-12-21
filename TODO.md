# TODO · NT132 Project 2 (Ceph) · giai đoạn cuối kỳ

> **Hạn:** nộp báo cáo viết + thuyết trình **~22/12/2026** (1 tuần, tính từ 15/12) · Lab LAP-24 còn chạy, còn snapshot.
> **Cách dùng:** mỗi phiên (A, B, …) làm trong **một session Claude riêng**, mở đầu bằng `/grill-me` để chốt bối cảnh và yêu cầu.
> Xong việc nào thì đánh `[x]` và ghi ngày; việc mới thì thêm vào đúng phiên. Phiên chỉ được bắt đầu khi các phiên ở cột "Cần xong trước" đã xong.
> Người commit: **Dũng tự commit** (Claude không commit).
> Ký hiệu: `[ ]` chưa làm · `[~]` đang làm · `[x]` xong · `[-]` bỏ (ghi lý do).

## Tổng quan

| Phiên | Việc | Cần xong trước | Song song với | Ngày dự kiến | Trạng thái |
|---|---|---|---|---|---|
| 0 | Đọc repo, giải nghĩa bản ghi, lập kế hoạch, TODO.md | — | — | 13–15/12 | [x] 15/12 |
| A | Sắp xếp repo, `.gitignore`, đánh giá giữ/bỏ, CLAUDE.md | 0 | — | 15/12 | [x] 16/12 |
| B | Kiểm chứng kỹ thuật + nhận xét của thầy | A | C | 16/12 | [x] 16/12 |
| C | DESIGN-SYSTEM.md (skill `diagram-design`) | A | B | 16/12 | [x] 16/12 |
| D | Vẽ lại sơ đồ | B, C | E1 | 17/12 | [x] 18/12 (8 hình duyệt, chưa commit) |
| E1 | Báo cáo: mở đầu, ch.1 Tổng quan, ch.2 Cơ sở lý thuyết | B | D | 17/12 | [~] 18/12 (bản `.docx` chờ Dũng duyệt) |
| Demo | Sửa UC lỗi (UC5, UC6), kiểm lab, quay video UC4–UC6 (thêm 18/12) | D | E1, F (slide khái niệm) | 18–19/12 | [x] 18/12 (7 video, chưa commit); 21/12 thêm runbook 08 cho máy 16 GB |
| E2–E3 | Báo cáo: ch.3 Phân tích kiến trúc, ch.4 Hiện thực, ch.5 Kiểm thử, Kết luận, danh mục, tài liệu tham khảo (**gộp một phiên 19/12**: cùng sửa một file `.docx`; phiên này nhận luôn góp ý E1 của Dũng) | D, E1, Demo | F | 19–21/12 | [~] 19/12 (bản đủ 6 chương chờ Dũng duyệt; chờ PNG mới hình 02, 06, 09) |
| F | Làm lại slide (slide use case và phụ lục ảnh chờ Demo) | B, C, D; Demo cho slide UC | E1, E2 | 18–20/12 | [~] 19/12 (bộ slide + kịch bản chờ Dũng duyệt, chưa commit) |
| G | Kịch bản nói + ôn vấn đáp + tập demo | F, Demo | — | 20/12 | [x] 19/12 (bộ vấn đáp + chuẩn bị người nói, chưa commit; không tập demo trên lab) |
| H | Rà soát cuối (báo cáo ↔ slide ↔ demo khớp nhau), xuất file nộp | E3, F, G | — | 21/12 | [~] 19/12 (vòng 1 xong: `docs/ra-soat-cuoi.md`, 15 lỗi chờ chuyển; vòng 2 + xuất file sau khi Dũng duyệt) |

---

## Phiên 0 · Lập kế hoạch ✅

- [x] Đọc toàn bộ repo (tài liệu nhóm, file AI, runbook, sơ đồ, 2 bộ slide, mẫu báo cáo, bản ghi) — 15/12
- [x] Giải nghĩa bản ghi, nhóm duyệt (xem Phụ lục) — 15/12
- [x] Chốt các quyết định Q1–Q9 (xem "Quyết định đã chốt") — 15/12
- [x] Viết TODO.md — 15/12

## Phiên A · Sắp xếp repo + CLAUDE.md

- [x] `/grill-me`: cấu trúc thư mục mong muốn, file nào giữ/bỏ/chuyển — 15/12
- [x] Đề xuất cấu trúc thư mục, nhóm duyệt rồi mới chuyển: `docs/` (tài liệu, `docs/kien-truc/`, `docs/cu/`), `runbook/`, `slides/cu/`, `templates/`, `ref/`. `diagrams/`, `report/` để phiên D, E tự tạo — 16/12
- [x] Bảng đánh giá từng file (nhóm duyệt 15/12) — 16/12:

  | File cũ | Xử lý | Lý do |
  |---|---|---|
  | `NT132-P2-TaiLieuNhom.md` | giữ → `docs/tai-lieu-nhom.md` | nguồn chính cho báo cáo; xét gộp/bỏ ở Phiên E |
  | `NT132-P2-GiaiThichUC.md` | giữ, đưa vào git → `docs/giai-thich-uc.md` | dùng cho ch.5 và ôn vấn đáp |
  | `Ban_ghi_sau_demo_seminar.md` | giữ, đưa vào git → `docs/ban-ghi-seminar-thu.md` | nguồn gốc các yêu cầu sửa của thầy |
  | `format-ghichu.md` | giữ → `docs/huong-dan-thuyet-trinh.md` | ghi chú của thầy về thuyết trình |
  | `NT132-P2-AI.md` | → `docs/cu/ngu-canh-ai-cu.md`, xóa sau khi B/E rút xong gotchas (mục 5) và cách giải thích (mục 6) | đã thay bằng `CLAUDE.md` + skill; mục 4 cũ từ 04/11 |
  | `NT132-P2-kien-truc/` | → `docs/kien-truc/` | sơ đồ cũ 04/11; Phiên D vẽ lại |
  | Bộ `.pptx` v3 | → `slides/cu/nt132-v3-mot-cum-ceph.pptx` (giữ trong git) | thành bản cũ (Q8) |
  | `MauBaoCao.docx` | → `templates/`, đưa vào git | khung báo cáo (Q4) |
  | `Slide_antoanmang_Tor.pptx` | → `ref/`, ngoài git | chỉ để tham khảo cách trình bày |
  | `runbook/Project.code-workspace` | giữ trên máy, gỡ khỏi git | chứa đường dẫn riêng của máy |
  | `video_demo/` | giữ trên máy, ngoài git | 129 MB |
- [x] Tạo `.gitignore`: `video_demo/`, `ref/`, `smb.cred`, `~$*`, `*.code-workspace`, `.claude/settings.local.json`. Câu trong README runbook (dòng 271) nay đã đúng — 16/12
- [x] Sửa tên file sai chính tả thành `business-`, `integration-`, `infrastructure-explain.md`; sửa link và tên nhắc trong tài liệu nhóm — 16/12
- [x] `runbook/Project.code-workspace`: gỡ khỏi git (`git rm --cached`), file vẫn trên máy, `*.code-workspace` vào `.gitignore` — 16/12
- [x] Chuyển `Slide_antoanmang_Tor.pptx` vào `ref/`; `MauBaoCao.docx` vào `templates/` — 16/12
- [x] Sửa mọi link nội bộ sau khi chuyển; kiểm bằng `.claude/skills/kiem-tra-link/check_links.py` (86 link, hỏng 0) — 16/12
- [x] Viết `CLAUDE.md` (quy tắc chung) + skill `.claude/skills/kiem-tra-link/`; thêm `README.md` ở gốc — 16/12
- [x] Số phận `NT132-P2-AI.md`: chuyển vào `docs/cu/` (xem bảng trên) — 16/12

## Phiên B · Kiểm chứng kỹ thuật

> Mọi kết luận cần nguồn chính thức (docs Ceph đúng bản Tentacle 20.2.5, mã nguồn, hoặc lệnh chạy trên lab). Phản biện nhiều vòng, độc lập.

> Kết quả: [`docs/kiem-chung.md`](docs/kiem-chung.md). Nguồn: docs Tentacle, mã nguồn tag `v20.2.5`, docs AWS, lab.

- [x] `/grill-me`: rà có trọng tâm; lab chỉ đọc, nhóm tự chạy lệnh; liệt kê lỗi rồi duyệt một lần; lập trường "ý tưởng RBAC, cơ chế IAM policy"; mục 5–6 file AI vào phụ lục — 16/12
- [x] **Block:** qua mạng IP, giao thức riêng của Ceph (msgr2) trên TCP; hỏi MON 3300/6789 rồi tới OSD 6800–7568 (kiem-chung mục 1) — 16/12 [docs, mã nguồn]
- [x] Bằng chứng lab: `ss -tn` lúc map thấy TCP tới MON :3300 và OSD :6800/:6802, không có tiến trình (driver kernel); `mon dump`, `osd dump`, CephX caps của `kali-rbd`, 9 role × 19 scope của dashboard (kiem-chung mục 7) — 16/12 [đã chạy 16/12]
- [x] **Block cho nhiều hệ điều hành:** iSCSI (bảo trì từ 11/2022), NVMe-oF (NVMe/TCP, Linux + VMware, ≥ 2 gateway × 8 GB RAM), `rbd-wnbd` (kiem-chung 1.2) — 16/12
- [x] So với FC/iSCSI của SAN truyền thống (kiem-chung 1.3) — 16/12
- [x] **Phân quyền (UC4):** 3 lớp (CephX, IAM của RGW, RBAC của dashboard); mô hình thầy tả khớp đúng dashboard; RGW = policy, RBAC qua IAM group; 80 action `s3:*` (kiem-chung mục 2) — 16/12
- [x] **File so với object:** "tìm nhanh nhờ metadata" đúng một phần; S3 chỉ lọc theo prefix; cách nói ở kiem-chung 3.2 — 16/12
- [x] Liệt kê câu nói sai trong seminar, cả câu của thầy (kiem-chung mục 4). "SMB qua giao thức S3" ở mốc **07:19**, không phải 06:56 — 16/12
- [x] Rà tài liệu nhóm, runbook, `*-explain.md`: 7 mục sửa S1–S7 (kiem-chung mục 6); T6/T7 còn nhãn "[dự kiến]" dù lab đã chạy → để Phiên E xử lý — 16/12
- [x] Kiểm chứng mục 5, 6 của `docs/cu/ngu-canh-ai-cu.md` (kiem-chung Phụ lục A, B) — 16/12
- [x] Kết quả: `docs/kiem-chung.md` + mục 8 "Đầu vào cho các phiên sau" (D, E, F, G) — 16/12
- [x] Sửa S1–S5 (nhóm duyệt 16/12); S7 đã sửa trong TODO; chạy `kiem-tra-link` — 16/12
- [-] S6 (thêm 3 câu vấn đáp vào T9): chuyển sang Phiên G theo quyết định của nhóm 16/12

## Phiên C · DESIGN-SYSTEM.md

> Kết quả: [`diagrams/DESIGN-SYSTEM.md`](diagrams/DESIGN-SYSTEM.md) + hình mẫu `diagrams/mau/` (mục 0 = các quyết định C1–C11).

- [x] `/grill-me`: máy trình chiếu Windows + Office; nền trắng; khung slide xanh than `#1F2A44`; phông Cambria/Calibri (slide), Arial (sơ đồ), Times New Roman (báo cáo); **chỉ vẽ cái đã làm, bỏ ký hiệu nét đứt** — 16/12
- [x] Dựng design system bằng skill `diagram-design`: màu, chữ, ký hiệu client / gateway / lõi Ceph / ceph4 / khung hạ tầng, màu nhấn, mũi tên dữ liệu vs điều khiển; đo tương phản — 16/12
- [x] Đối chiếu bảng màu cũ: giữ 5 màu loại (mã cam, xanh dương làm đậm hơn), bỏ xám nét đứt và viền đứt ceph4, thêm màu nhấn `#B45309` — 16/12
- [x] Cỡ chữ: slide mọi chữ ≥ 20pt (mục 0 "I." 110pt + 48pt, tiêu đề 36pt, ⟹ 24pt, thân 20–24pt); sơ đồ khung 1280px, chữ ≥ 26px; hình báo cáo rộng 16 cm (chữ ≥ 9pt) — 16/12
- [x] Hình mẫu `diagrams/mau/mau-block.png`, `mau-slide.png`; cập nhật bảng cấu trúc CLAUDE.md + README.md; kiểm link (101 link, hỏng 0) — 16/12
- [x] Nhóm duyệt hình mẫu: bỏ nhãn "+UC5" (ceph4 vẽ như node khác); giữ khung nhấn nhưng bỏ khỏi chú thích; số thứ tự trên mũi tên dùng "1.", "2." (không dùng ①②); hình mẫu chỉ để minh họa, sơ đồ thật mỗi hình một luồng — 16/12
- [x] Cỡ chữ sơ đồ trên slide: giữ như mẫu (tên 34px, chữ phụ 28px, chú thích 26px trên khung 1280px) — 16/12

## Phiên D · Vẽ lại sơ đồ

> Kết quả: 8 hình trong `diagrams/` (02–09; hình 01 bỏ theo D16) (`NN-ten.html` + `.png`), Dũng duyệt cả 8 (16–18/12); rà soát sơ đồ cũ, quyết định D1–D16 và lý do từng thay đổi ở `diagrams/THAY-DOI.md`; lời giải thích từng hình ở `docs/giai-thich-so-do.md`. Chưa commit.

- [x] `/grill-me`: D1–D15 ở `diagrams/THAY-DOI.md` mục 0 — 16/12
- [x] Rà 5 sơ đồ cũ, mỗi lỗi kèm nguồn kiểm (THAY-DOI mục 1, 2), nhóm duyệt (D8) — 16/12
- [-] **Hình mới "block / file / object"**: bỏ hình (D16, 16/12). Lời giải thích Dũng đã duyệt, lưu ở `docs/noi-dung-block-file-object.md` — 16/12
- [x] Vẽ lại 5 sơ đồ kiến trúc (`02`, `03`, `04`–`06` tách từ Integration, `08`, `09`). Đã duyệt: `02` (16/12), `03`, `04`, `05`, `06`, `07`, `08`, `09` (18/12) — 18/12. Lời giải thích từng hình (Dũng duyệt) lưu ở `docs/giai-thich-so-do.md`
- [x] Sơ đồ block: đi qua mạng IP tới MON/OSD (`03-application`); không vẽ iSCSI/NVMe-oF, không nét đứt, bỏ Internet — 16/12
- [x] Sơ đồ cơ chế phân quyền UC4 (`07-co-che-phan-quyen`, theo alice-ro), duyệt 18/12. Không làm tầng 2 (Q10, 18/12), hình giữ nguyên — 18/12
- [x] Bớt chữ viết tắt trên hình: bỏ "rbd + krbd", RADOS, mã CAP/B — 16/12
- [x] (Từ Phiên B) Application: Kali → MON; Infrastructure: 6800–7568 — 16/12
- [x] Xuất PNG ×2 bằng Chrome headless; cả 8 hình qua `self_check.py`, `verify_geometry.py` — 16/12, sửa lại 18/12
- [x] `git mv` sơ đồ Mermaid 04/11 sang `docs/cu/kien-truc-0411/`; sửa "Cách đọc sơ đồ" và link trong `docs/kien-truc/*-explain.md`, bảng T5.0 `tai-lieu-nhom.md`, `runbook/README.md`, bảng cấu trúc `CLAUDE.md`, `README.md`; kiểm link hỏng 0 — 16/12
- [x] 3 ký hiệu mở rộng (THAY-DOI 4.2): đường "Tác nhân dùng use case" ở 02, màu gateway cho phần của policy ở 07, chú thích "Request" ở 05 — duyệt cùng các hình, 18/12
- [-] Lệnh kiểm lab ở THAY-DOI mục 3: chuyển sang Phiên G (lúc tập demo) — 18/12

## Phiên E1–E3 · Báo cáo cuối kỳ (.docx theo mẫu)

- [x] `/grill-me` (mỗi phiên). E1 xong 18/12, chốt ở mục "Quyết định Phiên E1" bên dưới; E2–E3 chốt 19/12 ở "Quyết định Phiên E2–E3" — 19/12
- [x] Sửa trang bìa của mẫu (18/12, E1; tên GV ghi "ThS. NGUYỄN DUY"): mẫu đang ghi **NT140 / GV Lê Đức Thịnh** → đổi sang **NT132.R11.ANTT / ThS. Duy Nguyễn**; thành viên: Phan Hoàng Dũng 24520348, **Nguyễn Tiến Dũng 24520341**, Huỳnh Đăng Khoa 24520815 (mẫu đang ghi sai "Nguyễn Đức Hiệp 24520482")
- [x] Các mục "Yêu cầu bảo mật / Giải pháp bảo mật" trong mẫu: giữ tên, viết ngắn ở ch.1 (1.6, 1.7); cơ chế chi tiết ở ch.2 mục 2.7 (lý thuyết) và ch.3 (E2, cách áp dụng) — 18/12
- [~] E1: Mở đầu, ch.1 (ngữ cảnh, phạm vi, mục tiêu, lợi ích), ch.2 (block/file/object, SDS, Ceph, S3, gateway, EC) — lấy từ tài liệu nhóm T1, T4, file AI mục 6, sau khi B kiểm. Phần block/file/object viết bằng chữ theo `docs/noi-dung-block-file-object.md` (không có sơ đồ, D16)
- [x] E2: ch.3 kiến trúc (3.1–3.6, thêm 3.6 áp dụng bảo mật; viết theo nội dung mới của hình 02, 06, 09, đang chèn PNG cũ) — 19/12: 5 góc nhìn vẽ thành 7 hình (`02`, `03`, `04`–`06`, `08`, `09` trong `diagrams/`), giải thích theo `docs/giai-thich-so-do.md` (Dũng đã duyệt). Hình `07` (cơ chế phân quyền) dùng ở phần UC4, đặt trước hình `05`
- [-] (Bỏ, Dũng chốt 19/12 ở Phiên H (H4): `tai-lieu-nhom.md` không nằm trong bài nộp) (Chuyển sang Phiên H theo E23-6, 19/12: không thuộc file báo cáo) (Từ Phiên D, sửa 18/12) E2: thay các khối `mermaid` 04/11 trong T5 của `docs/tai-lieu-nhom.md` bằng hình mới ở `diagrams/`. `docs/kien-truc/*-explain.md` (bản 04/11) chỉ để tham khảo câu vấn đáp, "Không được nói"; lời giải thích dùng `docs/giai-thich-so-do.md`
- [x] (Bảng 4.1, 19/12) (Từ Phiên D, 18/12) E3 ch.4: bảng cấu hình hạ tầng (không còn trên hình 08): laptop LAP-24 (i5-12450H, RAM 24 GB, SSD NVMe); RAM, vCPU, đĩa 20 + 15 GB từng VM; `/data` 98 GB, VM cấp 140 GB cấp phát mỏng; RAM trống khoảng 7 GiB. Kiểm RAM, vCPU bằng `virsh dominfo` (THAY-DOI mục 3)
- [x] (19/12) E3: ch.4 hiện thực (tóm tắt runbook, không chép nguyên), ch.5 kiểm thử UC1–UC6 (sửa 19/12: ảnh/kết quả từ video và `docs/demo-ket-qua.md` ngày 18/12, UC5 chia UC5a/UC5b theo Q12; `docs/giai-thich-uc.md`), Kết luận, danh mục hình/bảng/viết tắt, tài liệu tham khảo chuẩn IEEE
- [x] (19/12: dựng lại bằng `report/src/build.py` vì Dũng chưa sửa tay; xem E23-1) (Từ E1, 18/12) E2, E3 sửa thẳng `report/NT132-Nhom7-BaoCao.docx` (unpack → sửa `word/document.xml` → zip), chèn vào chỗ tiêu đề ch.3–6 đang ghi "(Phiên E… viết.)". Cách dựng của E1 (thụt đầu dòng, gạch đầu dòng `numId` 2, bảng, chú thích): xem ghi chú E1 trong thư mục notes chung của các phiên
- [x] (19/12: [37]–[58]) (Từ E1) Tài liệu tham khảo: E1 đã đánh số [1]–[36] theo thứ tự xuất hiện ở Mở đầu–ch.2. E2, E3 nối tiếp từ [37]; nguồn đã có thì dùng lại số cũ
- [x] (19/12: chú thích dùng trường SEQ, mục lục và danh mục hình/bảng là trường TOC, Word tự cập nhật khi mở file) (Từ E1) Chú thích bảng/hình đang là chữ thường ("Bảng 2.1: …"), giống mẫu, chưa dùng trường SEQ → E3 lập danh mục hình/bảng bằng tay hoặc đổi sang Insert Caption; cập nhật Mục lục (mẫu đang là mục lục giả)
- [x] (19/12) (Từ E1) E3 viết trang "TÓM TẮT ĐỒ ÁN" (đã đổi tên từ "TÓM TẮT KHÓA LUẬN"); danh mục từ viết tắt (ch.1–2 dùng: SDS, SAN, NAS, FC, iSCSI, NVMe-oF, SMB, S3, REST, RBD, RADOS, MON, MGR, OSD, MDS, RGW, PG, CRUSH, EC, IAM, RBAC, SigV4, POSIX)
- [x] (19/12: máy đã có `libreoffice-writer`, xuất PDF kiểm được; số trang mục lục vẫn do Word tính) (Từ E1) Phiên H: máy Kali không có `libreoffice-writer` nên Claude không xuất PDF/xem trước được `.docx`; xuất PDF bằng Word hoặc cài `libreoffice-writer`
- [ ] Ghi chú lại phần nào **chưa xong / thiếu bằng chứng** ngay trong báo cáo hoặc ở đây
- [ ] File nào đã gộp hết vào báo cáo → đề xuất bỏ (nhóm duyệt)
- [ ] Thay hình 02, 06, 09 khi phiên chính xuất PNG mới: chép đè PNG trong `diagrams/` rồi chạy `python3 report/src/build.py` (báo cáo đã viết theo nội dung mới: UC5a/UC5b, "1 MDS active, 1 dự phòng", plugin `isa`)
- [ ] Dũng duyệt bản đủ 6 chương (mở bằng Word, bấm Yes khi Word hỏi cập nhật trường để có số trang). Góp ý gửi cho phiên E2–E3, không sửa tay file `.docx` (E23-1)
- [ ] (Từ E2–E3, 19/12) Phiên H: tên UC2, UC3 trên hình 02 ("Cấp ổ đĩa khối", "Truy cập S3 nhiều client") khác slide và báo cáo ("Cấp ổ đĩa qua mạng", "Một kho S3 cho nhiều chương trình"); slide kết luận còn nhãn "M1/M2/M3" (báo cáo đã bỏ theo yêu cầu 19/12)

### Quyết định Phiên E1 (grill-me 18/12)

| # | Quyết định |
|---|---|
| E1-1 | File: `report/NT132-Nhom7-BaoCao.docx`, dùng chung E1–E3; viết thẳng vào `.docx` (không nháp Markdown) |
| E1-2 | Tên đề tài: "Xây dựng dịch vụ lưu trữ và cổng lưu trữ (block, file, object) trên một cụm Ceph" / "Building up Storage Services and Storage Gateways with Ceph" |
| E1-3 | Ch.1: Ngữ cảnh, Phạm vi, Mục tiêu, Lợi ích, Các bên liên quan, Yêu cầu bảo mật, Giải pháp bảo mật (hai mục bảo mật viết ngắn) |
| E1-4 | Ngữ cảnh: công ty giả định khoảng 50 người (ghi rõ là giả định) |
| E1-5 | Độ dài: Mở đầu 1–1,5 trang, ch.1 4–5 trang, ch.2 10–12 trang; không có bảng so sánh block/file/object; EC minh họa bằng bảng XOR, không dùng hình |
| E1-6 | Ch.2 có mục 2.7 "Cơ chế kiểm soát truy cập" (lý thuyết); ch.3 chỉ dẫn lại và nói cách áp dụng |
| E1-7 | IEEE, đánh số theo thứ tự xuất hiện; E1 tự lập danh mục, E2/E3 nối thêm |
| E1-8 | Giữ trang Nhận xét GV; đổi "TÓM TẮT KHÓA LUẬN" → "TÓM TẮT ĐỒ ÁN" (E3 viết) |
| E1-9 | Không viết về tình trạng bảo trì của MinIO; Mở đầu chỉ nêu định hướng của giảng viên (MinIO đã loại bỏ gateway → dùng Ceph) |
| E1-10 | Mở đầu: lý do, đề gốc và điều chỉnh, phương pháp, bố cục (mục tiêu, phạm vi chỉ ở ch.1); ch.2 giữ ví dụ đời thường sau định nghĩa; xưng "nhóm"; GV "ThS. NGUYỄN DUY" |

### Quyết định Phiên E2–E3 (grill-me 19/12)

| # | Quyết định |
|---|---|
| E23-1 | Dựng lại báo cáo bằng script (`report/src/build.py` + `noidung.py`, `noidung2.py`) thay vì sửa tay XML; trong lúc duyệt Dũng góp ý bằng comment hoặc nhắn, không gõ thẳng vào `.docx` |
| E23-2 | "KẾT LUẬN" theo mẫu là **Chương 6** (Heading 1, có mục 6.1 Kết quả, 6.2 Hạn chế, 6.3 Hướng phát triển); câu Bố cục ở Mở đầu sửa thành "sáu chương" |
| E23-3 | Ch.3: 3.1 Nghiệp vụ, 3.2 Ứng dụng, 3.3 Tích hợp (UC1; UC4 hình 07 rồi 05; UC5b), 3.4 Hạ tầng, 3.5 Triển khai, 3.6 Áp dụng bảo mật |
| E23-4 | Ch.4 viết bằng lời + bảng, trích lệnh then chốt (Courier New 12pt, khung xám, dòng đầu ghi nơi chạy), lệnh đầy đủ dẫn tới `runbook/` |
| E23-5 | Ch.5 mỗi UC: mục tiêu, các bước, tiêu chí đạt, kết quả + ảnh (dùng lại ảnh của Phiên F, cắt gọn ở `report/anh/`), nhận xét; bảng tổng hợp đầu chương; UC5-V1 (`min_size 3`) và UC6-V1 (cụm đầy) là kiểm thử bổ sung |
| E23-6 | Mục lục, danh mục hình, danh mục bảng là trường của Word (tự cập nhật khi mở); danh mục từ viết tắt dạng bảng 3 cột; tóm tắt chỉ tiếng Việt; thay mermaid trong `tai-lieu-nhom.md` chuyển sang Phiên H |
| E23-7 | Báo cáo **không dùng dấu "–"** (dùng "-") và **không ghi nhãn M1/M2/M3**, gọi "mục tiêu thứ nhất…" (Dũng yêu cầu 19/12, sửa cả phần E1) |

## Phiên F · Slide mới

> Kết quả: `slides/NT132-Nhom7-Slide.pptx` (dựng bằng `slides/src/build.py`, file `.pptx` ngoài git vì nhúng video), kịch bản nói `docs/kich-ban-thuyet-trinh.md`. Quyết định: bảng "Quyết định Phiên F" bên dưới.

- [x] `/grill-me`: chốt F1–F15 (bảng dưới) — 19/12
- [x] Học cách trình bày của `ref/Slide_antoanmang_Tor.pptx` (bản 38 slide): slide mục lớn, tiêu đề đánh số, câu chốt `⟹`, mỗi slide một ý — 19/12
- [x] (CHỐT 19/12, F4) Cách trình bày mỗi UC: slide cơ chế (hình minh họa hoặc sơ đồ, "Ceph còn làm được", "Demo cho thấy") rồi slide video nhúng, kết quả và câu chốt hiện khi bấm — 19/12
- [~] Dựng bộ slide theo bố cục F5: 39 slide chính + 13 slide phụ lục (thêm A11, A12 trang Roles của dashboard theo góp ý Phiên G), 8 video nhúng (file khoảng 32 MB); render kiểm bằng LibreOffice, mọi chữ ≥ 20pt, không có "·" — 19/12, **chờ Dũng duyệt**
- [x] 3 slide block, file, object + slide chốt: hình tự vẽ bằng khối PowerPoint, hiện dần theo lời giải thích (F8) — 19/12
- [x] UC2: hình minh họa Kali → mạng IP → MON, OSD; không ghi FC/iSCSI trên slide (F9). Câu "qua IP, FC hay iSCSI?" trả lời bằng lời và lệnh `ss` trong video — 19/12
- [x] UC3: nói cơ chế, bỏ chi tiết kỹ thuật (presigned URL, rclone…) — 19/12
- [x] UC4: slide cơ chế (hình 07) trước, slide alice-ro (hình 05) sau, rồi video — 19/12
- [x] Cắt video UC5 thành UC5a (0:00–1:50) và UC5b (1:50–2:47 + 3:33–4:02; bỏ đoạn `min_size 3` và cảnh báo cephadm, F11); file mới trong `video_demo/uc5/`, giữ nguyên `uc5_final.mp4`. Ra `uc5a_slide.mp4` (106 s, bỏ thẻ tiêu đề cũ), `uc5b_slide.mp4` (86 s) — 19/12
- [x] Phụ lục: hình 09 Deployment (F6), ảnh kết quả từng UC cắt từ video (`slides/src/anh/`), ảnh đoạn `min_size 3` — 19/12
- [x] Màu, phông, cỡ chữ theo `diagrams/DESIGN-SYSTEM.md` (mọi chữ ≥ 20pt, trừ chữ trong sơ đồ theo C11); số trang không kèm tổng — 19/12
- [ ] Thay hình 02, 06, 09 khi phiên chính xuất PNG mới (Q12, UC5a/UC5b; MDS active) rồi dựng lại
- [~] Kịch bản thuyết trình theo từng slide `docs/kich-ban-thuyet-trinh.md` (Dũng yêu cầu 19/12; trước là việc của Phiên G): xong bản đầu, khoảng 27 phút; lời nói kèm video thay bằng bản Phiên Demo kiểm theo cảnh; một người nói cả bài; bỏ nhãn M1/M2/M3 ở slide 5, 37 và kịch bản; trỏ thêm `docs/on-van-dap.md` (góp ý 6.1–6.4 của Phiên G) — 19/12
- [ ] (Từ Phiên C) Kiểm trên Windows: dấu tiếng Việt của Calibri/Consolas, ký tự ⟹ trong Calibri, video nhúng phát được (DESIGN-SYSTEM 3.1)
- [-] (Từ Phiên C) Slide UC2 ghi dòng "Máy Windows/VMware: gateway iSCSI hoặc NVMe-oF": bỏ, Dũng chốt 19/12 không ghi FC/iSCSI trên slide UC2 (F9); để dành cho vấn đáp
- [x] Bộ slide cũ `slides/cu/nt132-v3-mot-cum-ceph.pptx`: xóa (Dũng chốt 19/12, `git rm`, vẫn còn trong lịch sử git) — 19/12

### Quyết định Phiên F (grill-me 18–19/12)

| # | Quyết định |
|---|---|
| F1 | Khoảng 30 phút **gồm cả video**; chấp nhận khoảng 39 slide vì slide mục lớn, bìa, slide video lướt nhanh (thay Q7 "18–22 slide"). Kịch bản nhắm ≤ 27 phút |
| F2 | Nhúng cả video vào `.pptx` (H.264, không tiếng, tổng khoảng 35 MB); video tự chạy khi vào slide, người nói nói kèm |
| F3 | UC5 tách 2 video theo Q12 (UC5a thêm node, UC5b tắt node) |
| F4 | Mỗi UC: slide cơ chế rồi slide video; kết quả và câu chốt `⟹` hiện khi bấm sau video. **Mọi UC đều nói cơ chế trước demo** và có dòng "Ceph còn làm được" để người nghe không tưởng Ceph chỉ có phần demo |
| F5 | Bố cục: I Giới thiệu (bối cảnh + phạm vi gộp một slide, mục tiêu, lợi ích); II Ba kiểu lưu trữ và Ceph (block, file, object, slide chốt, Ceph là gì, Ceph giữ dữ liệu an toàn thế nào với ví dụ XOR của bộ v3); III Kiến trúc (02, 03, Integration = 04 + 05 + 06 trên một slide chỉ để giới thiệu, 08); IV Use case UC1 → UC6 theo số (F7); V Kết luận; phụ lục |
| F6 | Hình 09 Deployment xuống phụ lục (thầy chỉ đòi 4 kiến trúc) |
| F7 | Thứ tự UC trên slide: UC1, UC2, UC3, UC4, UC5a, UC5b, UC6 (theo số, không theo thứ tự demo) |
| F8 | Hình minh họa tự vẽ bằng khối PowerPoint, nhiều hình, dễ hiểu, animation "Appear" theo cú bấm; không dùng emoji, không dùng icon ngoài |
| F9 | UC2 không ghi FC hay iSCSI trên slide |
| F10 | Sơ đồ chính thức nằm trong UC của nó: UC1 hình 04, UC4 hình 07 rồi 05, UC5b hình 06; UC2, UC3, UC5a, UC6 dùng hình minh họa. Slide Integration chỉ giới thiệu 3 luồng (chữ trong hình nhỏ, chấp nhận) |
| F11 | Video UC5b bỏ đoạn `min_size 3` (46 s) và đoạn cảnh báo cephadm (41 s); đoạn `min_size 3` đưa vào phụ lục, để dành cho vấn đáp |
| F12 | Bìa ghi "ThS. Nguyễn Duy" như báo cáo; chân trang chỉ có số trang (20pt), không có tổng |
| F13 | File `slides/NT132-Nhom7-Slide.pptx` ngoài git (`.gitignore`), script `slides/src/build.py` trong git; Notes chỉ ghi ý chính và nguồn |
| F14 | Mẫu slide UC: hình bên trái; cột phải "Câu chuyện", "Ceph còn làm được", "Demo cho thấy"; không đưa lệnh lên slide |
| F15 | Xóa bộ slide cũ v3 |

## Phiên Demo · Hoàn thành demo và quay video (thêm 18/12)

> Lý do: demo chưa xong. Báo cáo ch.4–5 (E3), slide use case và phụ lục (F), tập demo (G) cần kết quả chạy thật. E1 và slide khái niệm của F không phụ thuộc nên chạy song song.
> Trạng thái theo Dũng (18/12, cần kiểm lại): UC1, UC2, UC3 đã có video (`video_demo/uc1`–`uc3`, cắt từ một trong hai video gốc 18/11 ở `video_demo/source/`, chưa rõ video nào). UC4 xong một phần (alice-ro), chưa có video (`video_demo/uc4` trống). UC5, UC6 lỗi, chưa chạy thành công.

> Kết quả: [`docs/demo-ket-qua.md`](docs/demo-ket-qua.md). Video đã biên tập: `video_demo/ucN/ucN_final.mp4` (UC6 có thêm `uc6v1_final.mp4`), ngoài git.

- [x] `/grill-me`: quay lại cả UC1–UC6 cho sạch, Claude dán lệnh từng cảnh và biên tập bằng ffmpeg (chú thích dưới, khung đỏ, bảng trước/sau, không nhạc, chữ thường); UC5 giữ Internet; snapshot `quay-1812` trước khi quay — 18/12
- [x] Rà trạng thái thật: UC1–UC4, UC6 nằm trong video gốc `09-28-15`, UC5 trong `10-22-16`; snapshot `truoc-demo` chụp 18/11 10:28 giữa hai video (demo-ket-qua mục 1, 2) — 18/12
- [x] Nguyên nhân và sửa: UC6-V1 dùng số ngưỡng ví dụ (0.07/0.08) trong khi %USE thật ~1 % → nay tính ngưỡng từ %USE; UC5-V1 gõ `aws` nhầm trong shell ceph1; chữ `None`/`NoneType` là lỗi hiển thị của aws cli (RGW trả đúng 403). Cả hai chạy đạt 18/12; sửa runbook 05, 06 — 18/12
- [-] UC4 tầng 2: bỏ (Q10, Dũng chốt 18/12). Slide nói cơ chế (bucket policy và IAM policy), demo chỉ bucket policy với alice-ro. Video UC4 tầng 1 cần cắt lại cho đủ: alice tải về, alice ghi bị 403, chủ bucket ghi được (video gốc `09-28-15`, khoảng 14:45–15:25)
- [x] Lệnh kiểm lab của Phiên D: MGR active ceph1; MDS active đổi theo lần khởi động (ceph2 lúc 20:38, ceph1 sau revert); `ec21` plugin `isa`, XOR khi m = 1; RAM/vCPU từng VM (demo-ket-qua mục 2) — 18/12
- [x] Quay lại và biên tập UC1–UC6 + UC6-V1 (Dũng duyệt kiểu 18/12); UC1–UC3 và `uc4_source.mp4` cũ cắt từ video gốc `09-28-15` — 18/12
- [x] Ghi bằng chứng `[đã chạy 18/12]` ở `docs/demo-ket-qua.md`; sửa runbook 05 (UC4 "Đạt khi", ngưỡng UC6-V1), 06 (`CEPHADM_HOST_CHECK_FAILED`); điểm khác sơ đồ ghi ở Phiên G bên dưới — 18/12
- [x] Viết tài liệu bàn giao demo cho người thuyết trình không dựng lab: `docs/huong-dan-demo.md` — 18/12
- [x] Quay cụm về 3 node: revert snapshot `quay-1812` rồi `ceph osd unset noout` (Dũng chạy) — 19/12
- [x] Chụp trang Roles của dashboard (9 role, 19 scope × 4 quyền) làm hình dự phòng vấn đáp: `slides/src/anh/dashboard-roles.png`, `dashboard-role-administrator.png` (demo-ket-qua mục 5) — 19/12
- [x] `/grill-me` (21/12): hướng dẫn dựng lại lab cho Tiến Dũng tự tập và hiểu (không demo trực tiếp), máy Kali 16 GB; bỏ cách chuyển VM qua mạng (hai máy không chung mạng); 3 VM RAM 4,5 / 4 / 3 GiB, ceph4 (UC5a) là tùy chọn; mọi lệnh chạy từ một terminal Kali; giải thích từng lệnh làm gì, vì sao; nhắc quan sát dashboard — 21/12
- [x] Viết `runbook/08-lab-may-16gb.md` (không sửa runbook 01–07). Mức RAM và cách chạy 3 VM chưa chạy thử `[dự kiến]` — 21/12
- [ ] Tiến Dũng dựng thử theo runbook 08, báo lại chỗ sai hoặc thiếu RAM để sửa

## Phiên G · Kịch bản nói + ôn vấn đáp

> Kết quả: [`docs/on-van-dap.md`](docs/on-van-dap.md) (bộ vấn đáp, 85 câu theo chủ đề, mức Chắc / Có thể, ý chính kèm nguồn) và [`docs/chuan-bi-thuyet-trinh.md`](docs/chuan-bi-thuyet-trinh.md) (mốc giờ, chỗ dễ vấp, video dự phòng, góp ý cho kịch bản ở mục 6). Bản `.docx` cùng tên, xuất bằng `docs/src/md2docx.py`. Chưa commit.

- [x] `/grill-me`: Tiến Dũng là người nói duy nhất, Dũng hỗ trợ vấn đáp; hôm báo cáo **chỉ chiếu video**, không chạy lab, không tập demo trên lab; câu trả lời chỉ ghi ý chính (không câu mẫu); 2 file `.md` + xuất `.docx` chữ thường; nhãn M1/M2/M3 trên slide Dũng tự bỏ; ảnh trang Roles: Phiên Demo hướng dẫn Dũng chụp — 19/12
- [-] Kịch bản nói từng slide: Phiên F đã viết (`docs/kich-ban-thuyet-trinh.md`); G chỉ ghi góp ý (`chuan-bi-thuyet-trinh.md` mục 6) — 19/12
- [x] Bộ câu hỏi thầy đã hỏi + câu dễ bị hỏi tiếp (từ tài liệu nhóm T9, bổ sung từ bản ghi) — 19/12
- [x] (Sửa 19/12) **Chỉ 1 người nói cả bài** (Tiến Dũng). Tập demo trên LAP-24: bỏ, Dũng chốt 19/12 chỉ chiếu video — 19/12
- [x] (Phiên Demo làm) Chụp trang Roles của dashboard làm hình dự phòng cho câu 5.1: `slides/src/anh/dashboard-roles.png`, `dashboard-role-administrator.png` (`docs/demo-ket-qua.md` mục 5) — 19/12
- [ ] (Phiên chính chuyển cho F) Góp ý 6.1–6.5 ở `docs/chuan-bi-thuyet-trinh.md` mục 6: thay "Lời nói kèm video" bằng bản Phiên Demo đã kiểm; lời nói slide 5, 37 bỏ M1/M2/M3; phụ lục A11 ảnh Roles; trỏ tới `on-van-dap.md`; `huong-dan-demo.md` mục 4 thiếu `uc5a_slide`, `uc5b_slide`
- [x] (19/12) Phiên G không sửa `docs/kich-ban-thuyet-trinh.md` và slide: Phiên F giữ hai file này; G ghi góp ý cho kịch bản vào file riêng, phiên chính chuyển cho F
- [x] (Từ Phiên B, S6, xong 19/12: `on-van-dap.md` 1.2, 1.7, 5.1 và mục 2) Thêm 3 câu thầy đã hỏi vào bộ vấn đáp: block nối bằng gì, bao nhiêu role/quyền, object tìm nhanh hơn file (gợi ý trả lời: `docs/kiem-chung.md` 1.5, 2.6, 3.3)
- [-] (Bỏ, Q10 đổi 18/12) **(Q10 cũ, 16/12) Làm UC4 tầng 2 lúc tập demo:** account → group `readonly` → gắn policy → `bob` vào group → thử đọc được, ghi bị 403 (runbook 05). Mục đích: demo đúng ý thầy [14:28–14:47] "tạo role → gán quyền → cho user vào". Trước khi chạy: kiểm lệnh với docs Tentacle (`radosgw/account/`, `radosgw/iam/`; lưu ý P7 không có `CreatePolicy`, dùng inline policy). Ghi bằng chứng `[đã chạy dd/mm]`, không in key
- [-] (Chuyển sang Phiên Demo, 18/12) (Từ Phiên D, 18/12) Lúc tập demo, kiểm trên lab rồi sửa hình/giải thích nếu khác: `ceph mgr stat`, `ceph fs status` (MGR active ceph1, MDS active ceph2 trên hình 09); `ceph osd erasure-code-profile get ec21` (plugin, technique: ý "mảnh dự phòng = XOR" ở hình 06); `virsh dominfo` (RAM, vCPU cho bảng cấu hình báo cáo E3). Lệnh đủ ở `diagrams/THAY-DOI.md` mục 3. Nhóm xác nhận lý do đặt MDS active ở ceph2 (đang ghi là suy luận trong `docs/giai-thich-so-do.md` hình 09)
- [-] Sau khi tầng 2 chạy xong thì cập nhật sơ đồ và slide UC4: bỏ, vì không làm tầng 2 (Q10, 18/12)
- [ ] (Từ Phiên Demo, 18/12) Phiên chính kiểm rồi sửa: hình 09 và `docs/giai-thich-so-do.md` hình 09 ghi "1 MDS active, 1 dự phòng (ceph1, ceph2)" vì MDS active đổi theo lần khởi động; lời giải thích hình 06 ghi plugin `isa` (XOR khi m = 1) (`docs/demo-ket-qua.md` 2, 4.4)
- [ ] (19/12, Q12) Phiên chính đổi UC5 thành UC5a, UC5b: hình 02 Business (đang ghi "UC5: Chịu lỗi, thêm node") và lời giải thích hình 02; tiêu đề hình 06 và lời giải thích (thành UC5b); bảng tóm tắt `docs/giai-thich-uc.md`; `docs/huong-dan-demo.md` (bàn giao cho người thuyết trình). Không đổi `docs/tai-lieu-nhom.md`, runbook, `docs/demo-ket-qua.md` (mã con giữ nguyên; chỉ thêm 1 dòng ghi chú nếu cần)
- [ ] (Từ Phiên Demo, 18/12) Slide/báo cáo UC dùng số liệu và ảnh từ video 18/12 (`docs/demo-ket-qua.md` 4.2–4.3): UC1 124 B → 8.0 MiB; UC5 backfill 88 s, 45 → 60 GiB; UC6-V1 `OSD_FULL`. Tập demo: UC5 backfill ≤ 90 s nên demo trực tiếp được (T8.1); aws cli hiện `NoneType` thay cho 403 → dùng hàm `s3try` hoặc nói trước
- [x] (19/12, `on-van-dap.md` 5.1, 5.2, 5.4) Vấn đáp UC4: nếu thầy hỏi "role, bao nhiêu quyền", trả lời bằng cơ chế IAM group (nói rõ là không demo) và RBAC của dashboard: 9 role, 19 scope × 4 quyền (`docs/kiem-chung.md` 2.2, 7.3, đã chạy 16/12). Tùy chọn: chụp trang Roles của dashboard làm hình dự phòng

## Phiên H · Rà soát cuối

> Kết quả vòng 1: [`docs/ra-soat-cuoi.md`](docs/ra-soat-cuoi.md) (phạm vi H1–H5 ở mục 0; lỗi R1–R15 theo phiên nên sửa ở mục 2; danh sách xuất file ở mục 6). Chưa commit.

- [x] `/grill-me`: vòng 1 chạy trước khi Dũng duyệt; slide đọc chữ + xuất ảnh kiểm hình; quét bí mật file nộp và cả repo (video không quét khung hình); lỗi xếp theo phiên nên sửa; bỏ việc thay `mermaid` trong `tai-lieu-nhom.md` (H4); danh sách nộp mặc định (H5) — 19/12
- [x] Vòng 1: đối chiếu báo cáo, slide, kịch bản, vấn đáp, hướng dẫn demo, sơ đồ với `docs/demo-ket-qua.md`: số liệu và tên gọi khớp; 15 lỗi (R1 hình 04 ghi cứng "MDS ceph2" là lỗi Sai mới); bí mật sạch — 19/12
- [ ] (Phiên chính) Chuyển lỗi R1–R15 ở `docs/ra-soat-cuoi.md` mục 2 cho phiên giữ file; hỏi Dũng R4 (tên UC4), R7 (tên công cụ trên slide UC3), R9 (RGW thứ hai ở hướng phát triển)
- [ ] Vòng 2 (sau khi Dũng duyệt và các phiên sửa xong): báo cáo, slide, demo dùng cùng số liệu, cùng tên, cùng sơ đồ (`ra-soat-cuoi.md` mục 7)
- [ ] Xuất báo cáo `.docx` + PDF (bằng Word), slide `.pptx` + PDF; video dự phòng sẵn trên máy demo (`ra-soat-cuoi.md` mục 6)

---

## Quyết định đã chốt (15/12/2026)

| # | Quyết định |
|---|---|
| Q1 | Cách giải nghĩa bản ghi như Phụ lục |
| Q2 | Hạn chung khoảng 22/12/2026; lab LAP-24 còn chạy, còn snapshot |
| Q3 | Block: giữ krbd, giải thích rõ đi qua mạng IP bằng giao thức riêng của Ceph; iSCSI/NVMe-oF/`rbd-wnbd` chỉ trình bày, không demo. **Thầy đã đồng ý (16/12)**: nhóm triển khai trên Linux nên dùng RBD/krbd là được, không cần đổi cách làm; lỗi lần trước chỉ là trình bày chưa rõ. Hệ quả: slide giữ một trang trả lời "qua IP, FC hay iSCSI?"; iSCSI/NVMe-oF chỉ nhắc ngắn ở báo cáo ch.2 và để dành cho vấn đáp, không vẽ (C6) |
| Q4 | Dùng khung `templates/MauBaoCao.docx`, sửa trang bìa cho NT132; thành viên thứ 2 là Nguyễn Tiến Dũng |
| Q5 | Báo cáo nộp dạng `.docx` |
| Q6 | Video, slide Tor để ngoài git (`.gitignore`); mẫu `.docx` ở `templates/` |
| Q7 | Slide khoảng 18–22 trang gồm slide mục lớn, ~30 phút, ảnh kết quả để phụ lục |
| Q8 | Bộ `.pptx` hiện tại sẽ thành bản cũ; Dũng tự commit |
| Q9 | Thứ tự phiên như bảng Tổng quan |
| Q10 | (Đổi 18/12) **Không làm UC4 tầng 2.** Slide cơ chế (hình 07) đặt trước UC4 nêu 2 chỗ gắn luật: bucket policy và IAM policy (user, group); mặc định cấm, Deny thắng Allow. Demo chỉ bucket policy (alice-ro đọc được, ghi bị 403). Lý do: thầy cần nghe cơ chế, không bắt demo; dồn thời gian cho UC5, UC6. Hình 07 và slide UC4 giữ theo alice-ro. (Bản 16/12 cũ: làm tầng 2 lúc tập demo) |
| Q11 | (16/12, Phiên D, D15) **Không dùng dấu "·"** trong mọi sơ đồ và slide (dùng xuống dòng, dấu phẩy hoặc dấu hai chấm). Chi tiết các quyết định vẽ D8–D15: `diagrams/THAY-DOI.md` mục 0 |
| Q12 | (19/12) **Tách UC5 thành UC5a và UC5b**, UC6 giữ số. UC5 mang tên chung **"Thay đổi số node"**: UC5a thêm node (thêm ceph4, backfill 88 s, dung lượng 45 lên 60 GiB); UC5b tắt node (tắt ceph3, mọi PG vẫn active, md5 trùng, bật lại thì tự đồng bộ). Kịch bản nói: UC5 là chuyện cụm thay đổi số node; điểm chung là Ceph *tính* chỗ đặt dữ liệu bằng CRUSH từ danh sách máy hiện có, danh sách đổi thì tự tính lại, không sửa tay. Không nói UC5b dựa vào ceph4: EC 2+1 với `min_size 2` mất 1 host vẫn active dù chỉ có 3 host; video không có cảnh dựng lại lên ceph4 (`noout`, ceph3 tắt 188 s). Mã con giữ nguyên (`UC5-V1` thuộc UC5b). Video: `uc5_final.mp4` 0:00–1:50 là UC5a, 1:50–4:02 là UC5b |

## Phụ lục · Nhận xét của thầy trong buổi seminar thử (bản ghi đã giải nghĩa, nhóm duyệt 15/12)

**Bản ghi thiếu đoạn đầu:** câu đầu tiên ("[00:00] Đó, đây là client nè…") cho thấy thầy đã nói từ trước, nhưng máy không ghi lại. Vì vậy không biết thầy bắt đầu giải thích block / file / object từ đâu, và trước đó đã nói gì. Phần dưới đây chỉ tả được **đoạn đã ghi**; đừng viết "thầy giải thích theo thứ tự…" như thể đó là toàn bộ lời thầy.

**Từ bị nhận dạng sai trong bản ghi:** SAP = Ceph · SQ = S3 · IKJ, SC = iSCSI · FC = Fibre Channel · "SC và IP" (11:53) = FC và iSCSI · "Kali" (11:24) = kernel (KRBD là driver trong Linux kernel) · radio/random block device = RADOS Block Device · OST = OSD · CFS = CephFS · RGX = RGW · "mod" = MON · USK, UK = use case · drone = role · role batch = role-based (RBAC) · resign URL = presigned URL · clone = rclone · "công cụ của Amazon" = aws cli · "S3 là người phiên dịch" (09:29) = Samba.

**Thầy muốn:**
1. Giải thích block / file / object từ đầu: máy chủ hết ổ, hết khe → tủ đĩa gom hàng trăm ổ thành logical volume (5 TB) → map vào máy chủ qua FC hoặc iSCSI, hiện ra như một ổ cứng = **block**. File server (client–server) chỉ để chứa, tìm trong 500 GB file là treo máy = kiến trúc cũ. **Object**: ứng dụng gọi qua S3, có metadata (tên, cỡ, loại, mảnh nằm đâu) → quản lý, tìm nhanh, lớn tới PB. Rồi mới nói "Ceph có cả block, SMB, S3", không cần vẽ nhiều.
2. Block (UC2): thầy hỏi 3 lần "nối bằng gì, qua IP, FC hay iSCSI?", nhóm không trả lời được.
3. Không ghi "RBD + KRBD" lên slide; vẽ hình đơn giản (một máy tính, một ổ cứng được map lên).
4. UC3: không trình bày kỹ thuật (presigned URL, rclone…), chỉ nói cơ chế.
5. UC4: trình bày cơ chế phân quyền trước (bao nhiêu role, permission; tạo role → gán quyền → cho user vào role), rồi mới tới use case.
6. Chung: làm tốt, đã làm xong, nhưng trình bày chưa tốt; phải trình bày cho người chưa nghiên cứu đề tài; không chép kết quả tìm kiếm/AI vào slide.

**Kiểm nhanh ban đầu (Phiên B kiểm kỹ lại):** krbd không dùng FC/iSCSI mà dùng giao thức riêng của Ceph trên TCP/IP; câu "làm việc trực tiếp với ổ cứng" là sai. Giao thức cho nhiều hệ điều hành thầy nhắc = iSCSI (Ceph: "in maintenance as of November 2022"); thay thế là NVMe-oF gateway (Tentacle, Linux + VMware); Windows có `rbd-wnbd`. RGW dùng mô hình IAM của AWS, không phải RBAC thuần.
