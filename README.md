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
| `docs/kien-truc/` | 5 sơ đồ kiến trúc (Mermaid + ảnh PNG) và file giải thích từng sơ đồ (bản 04/11) |
| `docs/ban-ghi-seminar-thu.md` | Bản ghi lời thầy nhận xét buổi seminar thử (giải nghĩa ở Phụ lục `TODO.md`) |
| `docs/huong-dan-thuyet-trinh.md` | Ghi chú của thầy về cách làm bài thuyết trình |
| `docs/cu/` | Tài liệu cũ, chỉ để tham khảo |
| `runbook/` | Hướng dẫn dựng lab từng bước (01–07), bắt đầu từ `runbook/README.md` |
| `slides/cu/` | Bộ slide cũ (v3) |
| `templates/` | Mẫu báo cáo `.docx` |
| `CLAUDE.md`, `.claude/skills/` | Quy tắc và skill cho Claude Code |

Có thể có trên máy nhưng không đưa vào git: `video_demo/`, `ref/` (xem `.gitignore`).

## Nhóm

Phan Hoàng Dũng (24520348), Nguyễn Tiến Dũng (24520341), Huỳnh Đăng Khoa (24520815). Giảng viên: ThS. Duy Nguyễn.
