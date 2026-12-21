# CLAUDE.md · NT132 Project 2 (Ceph)

Đồ án môn NT132 (UIT), nhóm 7: một cụm **Ceph Tentacle 20.2.5** trên một laptop Kali (KVM, 4 VM ceph1–ceph4) phục vụ block (RBD), file (CephFS + SMB) và object (RGW/S3). Giai đoạn cuối kỳ: viết báo cáo `.docx`, làm lại sơ đồ và slide, thuyết trình khoảng 22/12/2026.

## Mở đầu mỗi phiên

1. Đọc `TODO.md`: tìm phiên đang làm (A, B, …), mục "Quyết định đã chốt" và Phụ lục nhận xét của thầy.
2. Chạy `/grill-me` (skill `mattpocock-skills:grilling`) để chốt yêu cầu của phiên với người dùng **trước khi** sửa file.
3. Chỉ làm việc thuộc phiên đó. Thấy việc khác cần làm → thêm vào đúng phiên trong `TODO.md`.

## Kết thúc mỗi việc

- Đánh dấu trong `TODO.md`: `[x]` kèm ngày (dd/mm), hoặc `[-]` kèm lý do; cập nhật cột Trạng thái ở bảng Tổng quan.
- Người dùng (Dũng) **tự commit**. Claude để thay đổi trong working tree, báo lại danh sách file đã đổi; dùng `git mv` khi chuyển file đã được theo dõi để giữ lịch sử.

## Ngôn ngữ và người đọc

- Viết tiếng Việt. Giữ thuật ngữ tiếng Anh (OSD, bucket, pool, quorum…) và giải thích nghĩa ở lần xuất hiện đầu.
- Người đọc/nghe là **người chưa học đề tài**: thầy yêu cầu trình bày cho người chưa nghiên cứu. Đi từ khái niệm nền (block / file / object) rồi mới tới Ceph; mỗi ý có ví dụ cụ thể và lý do.
- Câu ngắn, lời đơn giản. Viết bằng lời của nhóm; kết quả tìm kiếm hay câu trả lời AI chỉ là nguyên liệu (thầy nhắc "không chép kết quả tìm kiếm/AI vào slide").
- Lệnh đặt trong code block, ghi rõ **chạy ở đâu** (host Kali, ceph1…ceph4, `cephadm shell`, dashboard).

## Kiểm chứng

- Mọi khẳng định kỹ thuật cần nguồn chính thức **đúng phiên bản**: docs Ceph bản Tentacle (`docs.ceph.com/en/tentacle/`), mã nguồn Ceph, docs AWS S3/IAM cho phần S3, hoặc kết quả lệnh chạy trên lab.
- Ghi nhãn độ tin cậy như tài liệu nhóm: `[đã chạy dd/mm]` · `[docs]` · `[dự kiến]` · `[?]`. Chưa có nguồn thì ghi "cần kiểm" và chỉ cách kiểm.
- Thấy lỗi kỹ thuật hoặc mâu thuẫn giữa các file → nói ra một lần, kèm ảnh hưởng và cách kiểm.
- Nhãn trạng thái quyết định: CHỐT · ĐỀ XUẤT · CHƯA CHỐT. Chỉ CHỐT mới là quyết định.

## Bí mật

Tài liệu và lệnh chỉ chứa placeholder: `<ACCESS_KEY>`, `<SECRET_KEY>`, `<user-smb>`, mật khẩu hỏi bằng `read -rs`. Access key, secret key, keyring, mật khẩu thật nằm ngoài repo (`smb.cred` đã bị `.gitignore` chặn).

## Cấu trúc repo

| Đường dẫn | Nội dung |
|---|---|
| `TODO.md` | Kế hoạch phiên A–H, quyết định đã chốt, nhận xét của thầy |
| `docs/tai-lieu-nhom.md` | Tài liệu đầy đủ của nhóm (T0–T13) |
| `docs/giai-thich-uc.md` | Giải thích 6 use case cho người mới |
| `docs/giai-thich-so-do.md` | Lời giải thích từng sơ đồ mới cho người mới, Dũng duyệt từng hình (thay phần giải thích của `docs/kien-truc/*-explain.md`) |
| `docs/noi-dung-block-file-object.md` | Nội dung trình bày block / file / object (ví dụ đời thường, ý tưởng slide); không có sơ đồ (D16) |
| `docs/kiem-chung.md` | Kiểm chứng kỹ thuật (Phiên B): khẳng định · kết luận · nguồn; đầu vào cho D, E, F, G |
| `docs/demo-ket-qua.md` | Kết quả Phiên Demo: bằng chứng lab 18/12, kết quả quay lại UC1–UC6, điểm khác sơ đồ |
| `docs/huong-dan-demo.md` | Bàn giao demo cho người thuyết trình: lab, lịch sử, lệnh từng UC, sự cố, câu hỏi |
| `docs/kich-ban-thuyet-trinh.md` | Kịch bản nói theo từng slide (Phiên F), thời lượng, lời nói kèm video |
| `docs/on-van-dap.md` | Bộ vấn đáp (Phiên G): câu thầy đã hỏi, câu dễ bị hỏi tiếp theo từng UC, ý chính kèm nguồn; bản in `on-van-dap.docx` |
| `docs/chuan-bi-thuyet-trinh.md` | Chuẩn bị cho người nói (Phiên G): mốc giờ, chỗ dễ vấp, video dự phòng, góp ý cho kịch bản; bản in `.docx`. `docs/src/md2docx.py` xuất `.md` ra `.docx` |
| `docs/ra-soat-cuoi.md` | Rà soát cuối (Phiên H): lỗi lệch giữa báo cáo, slide, kịch bản, vấn đáp, sơ đồ theo phiên nên sửa; danh sách xuất file nộp |
| `docs/kien-truc/` | `*-explain.md`: giải thích 5 góc nhìn kiến trúc (cách đọc sơ đồ đã cập nhật 16/12) |
| `diagrams/` | `DESIGN-SYSTEM.md` (Phiên C): màu, phông, ký hiệu, cỡ chữ cho sơ đồ + slide + hình báo cáo; `mau/` hình mẫu; 8 sơ đồ mới `NN-ten.html` + `.png` (Phiên D, 02–09); `THAY-DOI.md` rà soát sơ đồ cũ và lý do thay đổi |
| `docs/ban-ghi-seminar-thu.md` | Bản ghi lời thầy (từ bị nhận dạng sai: xem Phụ lục `TODO.md`) |
| `docs/huong-dan-thuyet-trinh.md` | Ghi chú của thầy về cách thuyết trình |
| `docs/cu/` | Tài liệu cũ, chỉ để tham khảo; nội dung ở đây có thể đã lỗi thời. `docs/cu/kien-truc-0411/`: 5 sơ đồ Mermaid 04/11 |
| `runbook/` | Lệnh dựng lab 01–07, đọc từ `runbook/README.md`; `08-lab-may-16gb.md`: bản rút gọn 3 VM cho máy Kali 16 GB, mọi lệnh chạy từ Kali |
| `slides/` | Slide mới (Phiên F): `src/build.py` dựng ra `NT132-Nhom7-Slide.pptx` (ngoài git, nhúng video) |
| `report/NT132-Nhom7-BaoCao.docx` | Báo cáo cuối kỳ (Phiên E1–E3), dựng từ mẫu `templates/MauBaoCao.docx` bằng `report/src/build.py` (nội dung `noidung.py`, `noidung2.py`; ảnh kết quả `report/anh/`). Dựng lại sẽ ghi đè file `.docx` |
| `templates/MauBaoCao.docx` | Khung báo cáo (trang bìa phải sửa cho NT132) |
| `ref/`, `video_demo/` | Chỉ có trên máy, ngoài git |

Thư mục mới (`report/`…) do phiên cần đến tạo ra; cập nhật bảng này và `README.md` khi tạo.

## Skill của dự án

- `.claude/skills/kiem-tra-link/`: chạy sau mỗi lần chuyển, đổi tên file hoặc sửa link trong file `.md`.
