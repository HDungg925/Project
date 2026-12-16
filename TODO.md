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
| B | Kiểm chứng kỹ thuật + nhận xét của thầy | A | C | 16/12 | [ ] |
| C | DESIGN-SYSTEM.md (skill `diagram-design`) | A | B | 16/12 | [ ] |
| D | Vẽ lại sơ đồ | B, C | E1 | 17/12 | [ ] |
| E1 | Báo cáo: mở đầu, ch.1 Tổng quan, ch.2 Cơ sở lý thuyết | B | D | 17/12 | [ ] |
| E2 | Báo cáo: ch.3 Phân tích kiến trúc | D, E1 | F | 18/12 | [ ] |
| E3 | Báo cáo: ch.4 Hiện thực, ch.5 Kiểm thử, Kết luận, danh mục, tài liệu tham khảo | E2 | F | 19/12 | [ ] |
| F | Làm lại slide | B, C, D | E2, E3 | 18–19/12 | [ ] |
| G | Kịch bản nói + ôn vấn đáp + tập demo | F | — | 20/12 | [ ] |
| H | Rà soát cuối (báo cáo ↔ slide ↔ demo khớp nhau), xuất file nộp | E3, F, G | — | 21/12 | [ ] |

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

- [ ] `/grill-me`
- [ ] **Block:** client krbd/librbd nối tới Ceph thế nào (giao thức riêng của Ceph trên TCP/IP, nối IP của MON 3300/6789 rồi nói thẳng với OSD) → kiểm bằng docs + `ss -tnp` trên Kali lúc đã map
- [ ] **Block cho nhiều hệ điều hành:** iSCSI gateway ("in maintenance as of November 2022"), NVMe-oF gateway (NVMe/TCP; Linux, VMware; `ceph orch apply nvmeof`), `rbd-wnbd` cho Windows → viết phần giải thích, **không demo** (Q3)
- [ ] So với FC/iSCSI của SAN truyền thống mà thầy vẽ: điểm giống, khác
- [ ] **Phân quyền (UC4):** mô hình thật của RGW (IAM policy cho user/group, bucket policy, role qua STS AssumeRole, IAM Accounts) so với "RBAC" thầy nói; đếm/nhóm các loại quyền (S3 actions); cách trình bày "cơ chế trước, use case sau"
- [ ] **File so với object:** kiểm câu "object tìm nhanh hơn nhờ metadata" (CephFS cũng có MDS giữ metadata; S3 không có tìm kiếm theo nội dung) → chọn cách nói đúng mà vẫn đơn giản
- [ ] Liệt kê các câu nhóm nói sai trong buổi seminar: "RBD làm việc trực tiếp với ổ cứng ở dưới" (sai: vẫn đi qua mạng), "SMB qua giao thức S3" (06:56, sai) …
- [ ] Rà lại các khẳng định quan trọng trong tài liệu nhóm và runbook (nhãn `[?]`, `[dự kiến]`), cập nhật theo kết quả lab đã chạy
- [ ] Kết quả: một file kiểm chứng (bảng: khẳng định · đúng/sai · nguồn · chỗ phải sửa) + danh sách sửa cho D, E, F

## Phiên C · DESIGN-SYSTEM.md

- [ ] `/grill-me`: tông màu, phông chữ, nền sáng/tối, dùng chung cho sơ đồ + slide + hình trong báo cáo
- [ ] Dùng skill `diagram-design` để dựng design system (màu, chữ, ký hiệu: client, gateway, lõi Ceph, node thêm, hạ tầng, nét đứt = ngoài phạm vi)
- [ ] Đối chiếu bảng màu cũ (cam = gateway, xanh dương = lõi Ceph, xanh lá = client, tím = hạ tầng, xám nét đứt = ngoài phạm vi): giữ hay đổi
- [ ] Ghi kích thước chữ tối thiểu cho slide (tham khảo bộ Tor: tiêu đề 36pt, câu chốt 21pt, thân 18–22pt)

## Phiên D · Vẽ lại sơ đồ

- [ ] `/grill-me`
- [ ] **Hình mới "block / file / object"** theo cách thầy vẽ: máy chủ hết ổ → tủ đĩa → logical volume → map qua mạng (block); file server (file); ứng dụng gọi S3 (object); cuối cùng "Ceph có cả 3"
- [ ] Vẽ lại 5 sơ đồ kiến trúc (Business, Application, Integration, Infrastructure, Deployment) theo kết quả B và design system C
- [ ] Sơ đồ block: thể hiện rõ **đi qua mạng IP tới MON/OSD**; ghi chú iSCSI/NVMe-oF cho máy không có client Ceph (nét đứt)
- [ ] Sơ đồ cơ chế phân quyền cho UC4
- [ ] Bớt chữ viết tắt trên hình (thầy: đừng ghi "RBD + KRBD")
- [ ] Xuất SVG/PNG cho slide và báo cáo

## Phiên E1–E3 · Báo cáo cuối kỳ (.docx theo mẫu)

- [ ] `/grill-me` (mỗi phiên)
- [ ] Sửa trang bìa của mẫu: mẫu đang ghi **NT140 / GV Lê Đức Thịnh** → đổi sang **NT132.R11.ANTT / ThS. Duy Nguyễn**; thành viên: Phan Hoàng Dũng 24520348, **Nguyễn Tiến Dũng 24520341**, Huỳnh Đăng Khoa 24520815 (mẫu đang ghi sai "Nguyễn Đức Hiệp 24520482")
- [ ] Các mục "Yêu cầu bảo mật / Giải pháp bảo mật" trong mẫu: giữ (gắn với CephX, IAM, least privilege) hay đổi tên cho hợp đề tài
- [ ] E1: Mở đầu, ch.1 (ngữ cảnh, phạm vi, mục tiêu, lợi ích), ch.2 (block/file/object, SDS, Ceph, S3, gateway, EC) — lấy từ tài liệu nhóm T1, T4, file AI mục 6, sau khi B kiểm
- [ ] E2: ch.3 kiến trúc (5 sơ đồ mới + giải thích từ `docs/kien-truc/*-explain.md`)
- [ ] E3: ch.4 hiện thực (tóm tắt runbook, không chép nguyên), ch.5 kiểm thử UC1–UC6 (ảnh chụp/kết quả từ video 18/11, `docs/giai-thich-uc.md`), Kết luận, danh mục hình/bảng/viết tắt, tài liệu tham khảo chuẩn IEEE
- [ ] Ghi chú lại phần nào **chưa xong / thiếu bằng chứng** ngay trong báo cáo hoặc ở đây
- [ ] File nào đã gộp hết vào báo cáo → đề xuất bỏ (nhóm duyệt)

## Phiên F · Slide mới

- [ ] `/grill-me`
- [ ] Học cách trình bày của `ref/Slide_antoanmang_Tor.pptx`: slide mục lớn `I.`, `II.` · tiêu đề `1. …`, `2. …` · câu chốt `⟹ …` · mỗi slide một ý, slide dày thì tách
- [ ] Khoảng 18–22 slide gồm cả slide mục lớn, phần chính ~30 phút; ảnh chụp kết quả demo để phụ lục (Q7)
- [ ] Phần mở đầu: giải thích block / file / object từ đầu như thầy làm mẫu, rồi mới tới Ceph
- [ ] UC2: trả lời câu hỏi "qua IP, FC hay iSCSI?" ngay trên slide
- [ ] UC3: nói cơ chế, bỏ chi tiết kỹ thuật (presigned URL, rclone…)
- [ ] UC4: slide cơ chế phân quyền trước, use case sau
- [ ] Màu theo DESIGN-SYSTEM.md; bỏ số trang "x / 25" sai và các slide trống của bộ cũ
- [ ] Bộ slide cũ (nay ở `slides/cu/nt132-v3-mot-cum-ceph.pptx`): giữ làm bản lưu hay xóa, nhóm quyết

## Phiên G · Kịch bản nói + ôn vấn đáp

- [ ] `/grill-me`
- [ ] Kịch bản nói từng slide bằng lời đơn giản, cho người chưa học đề tài (thầy nhận xét "vấn đề ăn nói")
- [ ] Bộ câu hỏi thầy đã hỏi + câu dễ bị hỏi tiếp (từ tài liệu nhóm T9, bổ sung từ bản ghi)
- [ ] Phân công ai nói phần nào; tập demo trên LAP-24 (còn snapshot)

## Phiên H · Rà soát cuối

- [ ] Báo cáo, slide, demo dùng cùng số liệu, cùng tên, cùng sơ đồ
- [ ] Xuất báo cáo `.docx` (+ PDF nếu cần), slide `.pptx`/PDF; video dự phòng sẵn trên máy demo

---

## Quyết định đã chốt (15/12/2026)

| # | Quyết định |
|---|---|
| Q1 | Cách giải nghĩa bản ghi như Phụ lục |
| Q2 | Hạn chung khoảng 22/12/2026; lab LAP-24 còn chạy, còn snapshot |
| Q3 | Block: giữ krbd, giải thích rõ đi qua mạng IP bằng giao thức riêng của Ceph; iSCSI/NVMe-oF/`rbd-wnbd` chỉ trình bày, không demo |
| Q4 | Dùng khung `templates/MauBaoCao.docx`, sửa trang bìa cho NT132; thành viên thứ 2 là Nguyễn Tiến Dũng |
| Q5 | Báo cáo nộp dạng `.docx` |
| Q6 | Video, slide Tor để ngoài git (`.gitignore`); mẫu `.docx` ở `templates/` |
| Q7 | Slide khoảng 18–22 trang gồm slide mục lớn, ~30 phút, ảnh kết quả để phụ lục |
| Q8 | Bộ `.pptx` hiện tại sẽ thành bản cũ; Dũng tự commit |
| Q9 | Thứ tự phiên như bảng Tổng quan |

## Phụ lục · Nhận xét của thầy trong buổi seminar thử (bản ghi đã giải nghĩa, nhóm duyệt 15/12)

**Từ bị nhận dạng sai trong bản ghi:** SAP = Ceph · SQ = S3 · IKJ, SC = iSCSI · FC = Fibre Channel · "SC và IP" (11:53) = FC và iSCSI · "Kali" (11:24) = kernel (KRBD là driver trong Linux kernel) · radio/random block device = RADOS Block Device · OST = OSD · CFS = CephFS · RGX = RGW · "mod" = MON · USK, UK = use case · drone = role · role batch = role-based (RBAC) · resign URL = presigned URL · clone = rclone · "công cụ của Amazon" = aws cli · "S3 là người phiên dịch" (09:29) = Samba.

**Thầy muốn:**
1. Giải thích block / file / object từ đầu: máy chủ hết ổ, hết khe → tủ đĩa gom hàng trăm ổ thành logical volume (5 TB) → map vào máy chủ qua FC hoặc iSCSI, hiện ra như một ổ cứng = **block**. File server (client–server) chỉ để chứa, tìm trong 500 GB file là treo máy = kiến trúc cũ. **Object**: ứng dụng gọi qua S3, có metadata (tên, cỡ, loại, mảnh nằm đâu) → quản lý, tìm nhanh, lớn tới PB. Rồi mới nói "Ceph có cả block, SMB, S3", không cần vẽ nhiều.
2. Block (UC2): thầy hỏi 3 lần "nối bằng gì, qua IP, FC hay iSCSI?", nhóm không trả lời được.
3. Không ghi "RBD + KRBD" lên slide; vẽ hình đơn giản (một máy tính, một ổ cứng được map lên).
4. UC3: không trình bày kỹ thuật (presigned URL, rclone…), chỉ nói cơ chế.
5. UC4: trình bày cơ chế phân quyền trước (bao nhiêu role, permission; tạo role → gán quyền → cho user vào role), rồi mới tới use case.
6. Chung: làm tốt, đã làm xong, nhưng trình bày chưa tốt; phải trình bày cho người chưa nghiên cứu đề tài; không chép kết quả tìm kiếm/AI vào slide.

**Kiểm nhanh ban đầu (Phiên B kiểm kỹ lại):** krbd không dùng FC/iSCSI mà dùng giao thức riêng của Ceph trên TCP/IP; câu "làm việc trực tiếp với ổ cứng" là sai. Giao thức cho nhiều hệ điều hành thầy nhắc = iSCSI (Ceph: "in maintenance as of November 2022"); thay thế là NVMe-oF gateway (Tentacle, Linux + VMware); Windows có `rbd-wnbd`. RGW dùng mô hình IAM của AWS, không phải RBAC thuần.
