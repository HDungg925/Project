# NT132 · Project 2 · Ceph: block, file, object

Đồ án môn NT132 (Quản trị mạng và hệ thống, UIT), nhóm 7. Một cụm **Ceph Tentacle 20.2.5** chạy trên một laptop Kali (KVM), phục vụ cả ba kiểu lưu trữ:

- **Block:** RBD, máy Kali thấy như một ổ đĩa qua mạng.
- **File:** CephFS, chia sẻ qua SMB (Samba).
- **Object:** RGW, giao tiếp chuẩn S3.

## Thư mục

| Đường dẫn | Nội dung |
|---|---|
| `TODO.md` | Kế hoạch giai đoạn cuối kỳ, chia theo phiên A–H. Xem trước tiên |
| `docs/tai-lieu-nhom.md` | Tài liệu đầy đủ của nhóm (T0–T13): phạm vi, kiến trúc, đặc tả UC, câu hỏi vấn đáp… |
| `docs/giai-thich-uc.md` | Giải thích 6 use case bằng lời đơn giản, dành cho người mới |
| `docs/giai-thich-so-do.md` | Giải thích từng sơ đồ bằng lời đơn giản, dành cho người mới |
| `docs/noi-dung-block-file-object.md` | Nội dung trình bày phân biệt block / file / object bằng ví dụ đời thường, kèm ý tưởng slide |
| `docs/kiem-chung.md` | Kiểm chứng kỹ thuật (Phiên B): block qua mạng, phân quyền, file/object, câu nói sai ở seminar; đầu vào cho các phiên sau |
| `docs/demo-ket-qua.md` | Kết quả Phiên Demo: bằng chứng lab 18/12, kết quả quay lại UC1–UC6, điểm khác sơ đồ |
| `docs/huong-dan-demo.md` | Bàn giao demo cho người thuyết trình: lab, lịch sử, lệnh từng UC, sự cố, câu hỏi |
| `docs/kich-ban-thuyet-trinh.md` | Kịch bản nói theo từng slide (Phiên F), thời lượng, lời nói kèm video |
| `docs/on-van-dap.md` | Bộ vấn đáp (Phiên G): câu thầy đã hỏi, câu dễ bị hỏi tiếp theo từng UC, ý chính kèm nguồn; bản in `on-van-dap.docx` |
| `docs/chuan-bi-thuyet-trinh.md` | Chuẩn bị cho người nói (Phiên G): mốc giờ, chỗ dễ vấp, video dự phòng, góp ý cho kịch bản; bản in `.docx`. `docs/src/md2docx.py` xuất `.md` ra `.docx` |
| `docs/ra-soat-cuoi.md` | Rà soát cuối (Phiên H): lỗi lệch giữa báo cáo, slide, kịch bản, vấn đáp, sơ đồ theo phiên nên sửa; danh sách xuất file nộp |
| `docs/kien-truc/` | File giải thích 5 góc nhìn kiến trúc (sơ đồ ở `diagrams/`) |
| `diagrams/` | Quy ước vẽ chung `DESIGN-SYSTEM.md`, hình mẫu, 8 sơ đồ mới (HTML + PNG) và `THAY-DOI.md` (rà soát, lý do thay đổi) |
| `docs/ban-ghi-seminar-thu.md` | Bản ghi lời thầy nhận xét buổi seminar thử (giải nghĩa ở Phụ lục `TODO.md`) |
| `docs/huong-dan-thuyet-trinh.md` | Ghi chú của thầy về cách làm bài thuyết trình |
| `docs/cu/` | Tài liệu cũ, chỉ để tham khảo (`kien-truc-0411/`: sơ đồ Mermaid 04/11) |
| `runbook/` | Hướng dẫn dựng lab từng bước (01–07), bắt đầu từ `runbook/README.md`; `08-lab-may-16gb.md` là bản rút gọn 3 VM cho máy Kali 16 GB |
| `slides/` | Slide mới (Phiên F): `src/build.py` dựng ra `NT132-Nhom7-Slide.pptx` (ngoài git) |
| `report/` | Báo cáo cuối kỳ `.docx` (Phiên E1–E3); `src/` script dựng, `anh/` ảnh kết quả cắt từ video |
| `templates/` | Mẫu báo cáo `.docx` |
| `CLAUDE.md`, `.claude/skills/` | Quy tắc và skill cho Claude Code |

Có thể có trên máy nhưng không đưa vào git: `video_demo/`, `ref/` (xem `.gitignore`).

## Nhóm

Phan Hoàng Dũng (24520348), Nguyễn Tiến Dũng (24520341), Huỳnh Đăng Khoa (24520815). Giảng viên: ThS. Duy Nguyễn.
