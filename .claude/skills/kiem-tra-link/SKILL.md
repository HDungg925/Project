---
name: kiem-tra-link
description: Kiểm link nội bộ trong các file .md của repo. Dùng sau khi chuyển, đổi tên, xóa file, hoặc sửa link/tiêu đề trong file Markdown.
---

# Kiểm link nội bộ

1. Từ gốc repo chạy:

   ```bash
   python3 .claude/skills/kiem-tra-link/check_links.py
   ```

   Script kiểm mọi link Markdown tương đối `[chữ](đường/dẫn#neo)` (kể cả ảnh): file đích có thật, và neo `#…` khớp một tiêu đề trong file đích theo cách GitHub sinh neo. Bỏ qua link web, link trong khối code, thư mục `video_demo/` và `ref/`.

2. Sửa từng dòng script báo (`file:dòng  không có file|không có neo: …`). Link đổi tiêu đề thì sửa neo theo tiêu đề mới; file đã chuyển thì tính lại đường dẫn tương đối **từ thư mục của file chứa link**.

3. Tìm tên file cũ còn sót ở dạng chữ (trong backtick hoặc văn xuôi), vì script chỉ kiểm link:

   ```bash
   grep -rn "<tên-cũ>" --include=*.md . | grep -v '^./video_demo'
   ```

   Trong `TODO.md` và `docs/cu/`, nhắc tên cũ để kể lại lịch sử thì giữ nguyên.

Xong khi script in `hỏng 0` và lệnh grep chỉ còn những chỗ cố ý giữ.
