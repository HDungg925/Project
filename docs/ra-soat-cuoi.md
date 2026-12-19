# Rà soát cuối (Phiên H, vòng 1, 19/12/2026)

> Vòng 1 chạy **trước** khi Dũng duyệt báo cáo và slide. Phiên H chỉ đọc và ghi lỗi, không sửa báo cáo, slide, kịch bản, vấn đáp hay sơ đồ. Phiên chính chuyển từng lỗi cho phiên giữ file (mục 2). Vòng 2 chạy sau khi các phiên sửa xong, rồi mới xuất file nộp (mục 6).
> Nhãn mức độ: **Sai** = nói sai sự thật hoặc mâu thuẫn với bằng chứng · **Lệch** = hai file nói khác nhau, không cái nào sai hẳn · **Nhỏ** = cách ghi, chính tả, chữ lỗi thời.
> Nguồn số liệu gốc: [`demo-ket-qua.md`](demo-ket-qua.md) mục 4 (lần quay 18/12) `[đã chạy 18/12]`.

## 0. Phạm vi vòng 1 (chốt với Dũng 19/12)

| # | Quyết định |
|---|---|
| H1 | Slide: đọc chữ và Notes bằng python-pptx, **và** xuất cả bộ ra ảnh bằng LibreOffice để xem hình nằm ở slide nào, chữ có tràn không. Animation và video không kiểm được trên LibreOffice, để vòng kiểm trên Windows |
| H2 | Bí mật: quét file sẽ nộp (`.docx`, `.pptx`) và mọi file repo đang theo dõi hoặc sắp commit. Video không trích khung hình để quét; dựa vào Phiên Demo (phần chữ ký link tạm đã che) |
| H3 | Lỗi xếp theo **phiên nên sửa**; mỗi lỗi có loại kiểm và mức độ; bảng tóm tắt theo loại kiểm ở mục 1 |
| H4 | Việc E23-6 (thay khối `mermaid` trong `tai-lieu-nhom.md`): **bỏ**, vì `tai-lieu-nhom.md` không nằm trong bài nộp |
| H5 | Danh sách nộp mặc định: báo cáo `.docx` + PDF, slide `.pptx` (nhúng video) + PDF dự phòng, 8 video `.mp4` rời. Repo, runbook chỉ nộp khi thầy hỏi. Bản ghi và ghi chú của thầy không ghi yêu cầu nộp nào khác |

Đã đọc: báo cáo `report/NT132-Nhom7-BaoCao.docx` (77 trang theo LibreOffice, 18 hình, 16 bảng); slide `slides/NT132-Nhom7-Slide.pptx` (52 slide, 8 video); `kich-ban-thuyet-trinh.md`; `on-van-dap.md`; `chuan-bi-thuyet-trinh.md`; `huong-dan-demo.md`; `demo-ket-qua.md`; 8 sơ đồ `diagrams/*.png`; 12 ảnh kết quả `slides/src/anh/kq-*.jpg`; Phụ lục `TODO.md`, `huong-dan-thuyet-trinh.md`, `ban-ghi-seminar-thu.md`.

## 1. Tóm tắt theo loại kiểm

| Loại kiểm | Kết quả | Lỗi |
|---|---|---|
| Số liệu | Khớp ở mọi file: UC1 124 B lên 8.0 MiB; UC2 `/dev/rbd0` 1 GiB, 974 MB, MON :3300, OSD :6800/:6802, 8.9 MiB; UC3 200 rồi 403 sau 60 s, ETag `-13`; UC5a OSD up 52 s, backfill 88 s, 45 lên 60 GiB, %USE 2,06–2,28 %; UC5b 479/1626 degraded, 51 + 33 + 27 PG, ceph3 tắt 188 s; UC5-V1 25 PG peered; UC6 403 QuotaExceeded, 503 SlowDown; UC6-V1 0,82 %, ngưỡng 0.0122/0.0142/0.0162. Độ dài 8 video khớp ffprobe (tổng 10:39) | R5, R6 (cách ghi), R3 (chữ "treo" trên ảnh UC6-V1) |
| Tên gọi | Host, pool, bucket, user, tên file khớp ở mọi file (`nhom7-data`, `nhom7-owner`, `alice-ro`, `quota-user`/`quota-test`, `rl-user`/`rl-test`, `ec21`, `default.rgw.buckets.data`, `cephfs.cephfs.data`). UC5a/UC5b đúng Q12 trên slide, báo cáo, kịch bản, vấn đáp | R2, R4 (tên UC trên hình 02, tên UC4) |
| Quyết định | Q3 krbd: đúng (slide 22 không ghi FC/iSCSI, không ghi "RBD + KRBD"). Q10 UC4 không có tầng 2: đúng ở slide 26, báo cáo 2.7.2, 3.3.2, 5.5, vấn đáp 5.2. Q11 không có "·" trong slide, Notes, 8 sơ đồ. E23-7: báo cáo không có "–", không có nhãn M1/M2/M3 (slide 5, 37 cũng đã bỏ) | R1 (MDS ghi cứng trên hình 04) |
| Hình | Ảnh trong báo cáo và slide đúng là file PNG/JPG hiện tại (so md5). Thứ tự khớp: báo cáo Hình 3.1–3.8 = 02, 03, 04, 07, 05, 06, 08, 09; slide 15 (02), 16 (03), 17 (04, 05, 06), 18 (08), 20 (04), 26 (07), 27 (05), 31 (06), 41 (09, phụ lục theo F6). Slide không in số hình nên không có số để lệch. Hình 5.1–5.10 = ảnh phụ lục A2–A10, chú thích khớp nội dung ảnh | R1, R2 |
| Bí mật | Không thấy key, secret, keyring, mật khẩu, chữ ký link tạm trong `.docx`, `.pptx`, `on-van-dap.docx`, `chuan-bi-thuyet-trinh.docx` và 55 file văn bản của repo. Báo cáo dùng `$DASH_PW`, `<ACCESS_KEY>`; ảnh chỉ lộ tên tệp `smb.cred`, không lộ nội dung. `smb.cred` và `slides/*.pptx` đã có trong `.gitignore` | Không có |
| Yêu cầu của thầy | Xem mục 4 | R7 (cần Dũng xem) |

## 2. Lỗi theo phiên nên sửa

### 2.1 Phiên chính (sơ đồ, `huong-dan-demo.md`)

| # | Mức | Loại | File, vị trí | Nội dung | Nguồn đúng | Đề xuất |
|---|---|---|---|---|---|---|
| R1 | **Sai** | Quyết định, hình | `diagrams/04-luong-uc1-smb.html` dòng 57 (ô "MDS ceph2"); hiện ở slide 17, slide 20, báo cáo Hình 3.3 | Hình 04 ghi cứng MDS ở ceph2. Video UC1 ngày 18/12 có MDS active ở **ceph1**, và báo cáo 5.2 ghi "MDS active là MDS trên ceph1", nên báo cáo tự mâu thuẫn giữa Hình 3.3 và mục 5.2 | `demo-ket-qua.md` 2, 4.2, 4.4: MDS active đổi theo lần khởi động; quy tắc "không gắn cứng" đã áp dụng cho hình 09 | Đổi ô thành "MDS (active)" hoặc "MDS ceph1 hoặc ceph2", xuất lại PNG cùng lượt với hình 02, 06, 09; sau đó E2–E3, F dựng lại. Lỗi này **chưa** nằm trong danh sách "đã biết" (chỉ có hình 09) |
| R2 | Lệch | Tên gọi | `diagrams/02-business.html` (UC2, UC3, UC4); hiện ở slide 15, báo cáo Hình 3.1 | Hình 02 ghi "UC2: Cấp ổ đĩa khối", "UC3: Truy cập S3 nhiều client". Slide, báo cáo (Bảng 3.2, mục 5.3, 5.4), kịch bản ghi "Cấp ổ đĩa qua mạng", "Một kho S3 cho nhiều chương trình". E2–E3 đã nêu (TODO E1–E3) | Bảng 3.2 báo cáo, slide 22, 24 | Sửa cùng lượt với UC5a/UC5b của hình 02. Tên UC4 xem R4 |
| R8 | Lệch | Quyết định | `docs/huong-dan-demo.md` mục 4, đoạn "Live hay video?" (dòng 100); mục 5 | Còn đề xuất "UC1–UC4, UC6 chạy live nếu còn thời gian… Nhóm chốt ở Phiên G". Phiên G đã chốt 19/12: **chỉ chiếu video**, không chạy lab trong buổi | `chuan-bi-thuyet-trinh.md` mục 1; TODO Phiên G | Thay đoạn này bằng quyết định của G; mục 5 (chuẩn bị lab trước buổi) ghi rõ là chỉ cần nếu bị hỏi |

### 2.2 Phiên E2–E3 (báo cáo)

| # | Mức | Loại | Vị trí | Nội dung | Nguồn đúng | Đề xuất |
|---|---|---|---|---|---|---|
| R1 | **Sai** | Hình | Hình 3.3 (mục 3.3.1) và mục 5.2 | Xem R1 ở 2.1: hai chỗ trong báo cáo nói khác nhau về MDS | `demo-ket-qua.md` 4.2 | Dựng lại sau khi phiên chính xuất PNG hình 04 mới; văn bản 5.2 giữ nguyên |
| R3 | Lệch | Số liệu | Mục 5.7.3, đoạn "Kết quả", và Hình 5.10 | Văn bản ghi "tệp thứ ba bị từ chối ngay, lệnh không bị treo", nhưng ảnh Hình 5.10 in dòng `file 3: BỊ CHẶN (treo, cắt sau 30 giây)`. Người đọc thấy ảnh nói "treo". Dòng đó là chữ in sẵn của nhánh `\|\|` trong lệnh, in ra dù lệnh lỗi vì lý do gì; dòng `aws: [ERROR] … NoneType` ngay trên cho thấy aws trả lỗi chứ không bị `timeout` cắt | `demo-ket-qua.md` 4.2 (UC6-V1): "file 3 bị từ chối ngay (không treo…)"; mã HTTP vẫn `[?]` | Thêm một câu giải thích dòng chữ trên ảnh. Không ghi mã HTTP |
| R4 | Lệch | Tên gọi | Bảng 3.2, tiêu đề 5.5 "UC4: Phân quyền truy cập S3" | Slide 26–28 và `on-van-dap.md` ghi "UC4: Phân quyền S3"; hình 02 ghi "Phân quyền truy cập S3" | Chưa có quyết định | **Hỏi Dũng** chốt một tên, rồi phiên giữ file theo |
| R9 | Lệch | Kết luận | Mục 6.3 Hướng phát triển | Slide 38 có "thêm RGW thứ hai", "mỗi máy nhiều ổ"; báo cáo không có. Báo cáo có NVMe-oF, `rbd-wnbd`, EC k=2 m=2, mã hóa msgr2, đo hiệu năng; slide không có. Không cái nào sai, nhưng `on-van-dap.md` 8.2 theo slide | Slide 38; báo cáo 6.2 (RGW chỉ 1 bản là điểm hỏng duy nhất, `on-van-dap.md` 3.6) | Đề xuất thêm "thêm RGW thứ hai" vào 6.3 cho khớp slide (slide được phép là tập con). Dũng duyệt |
| R5 | Nhỏ | Số liệu | Mục 5.4 "file100.bin 100 MiB" | Slide 24, kịch bản, video ghi "100 MB". Phép tính 12,5 phần đúng với MiB | `demo-ket-qua.md` 4.2 không ghi đơn vị | Giữ MiB trong báo cáo (đúng hơn); chỉ ghi lại để Dũng biết là cố ý |

### 2.3 Phiên F (slide, kịch bản)

| # | Mức | Loại | Vị trí | Nội dung | Nguồn đúng | Đề xuất |
|---|---|---|---|---|---|---|
| R1 | **Sai** | Hình | Slide 17, 20 (hình 04) | Xem R1 ở 2.1 | | Dựng lại sau khi có PNG hình 04 mới |
| R3 | Lệch | Số liệu | Slide 49 (ảnh UC6-V1, chú thích "Ceph chặn ghi"); video `uc6v1_final` khoảng 0:44–1:03; kịch bản V6b "Dễ nói sai" | Màn hình in chữ "treo, cắt sau 30 giây" cho file 3. Người nghe dễ hỏi "sao lại treo?". Kịch bản chưa nhắc | `demo-ket-qua.md` 4.2 | Thêm một dòng vào "Dễ nói sai" của V6b (và Notes slide 35, 49): chữ "treo" là chữ in sẵn của lệnh, aws đã trả lỗi ngay |
| R6 | Nhỏ | Số liệu | Slide 21, 42 "8.0 MiB"; slide 6 "1,5 lần" | Trong cùng bộ slide, số thập phân lúc dùng dấu chấm, lúc dùng dấu phẩy. Báo cáo dùng dấu phẩy ("8,0 MiB") | Quy ước tiếng Việt: dấu phẩy | Thống nhất dấu phẩy trên slide (giữ nguyên chữ trong ảnh chụp terminal) |
| R10 | Nhỏ | Nguồn | Kịch bản V6 "Dễ nói sai", dòng rate limit | Ghi "[docs, cần kiểm lại trang `radosgw-admin ratelimit` bản Tentacle]", trong khi báo cáo (mục 3.6, [36]) và Notes slide 33 đã ghi là sự thật | `kiem-chung.md` R12: ĐÚNG, docs `radosgw/admin/` "per minute per RGW instance" | Bỏ chữ "cần kiểm lại", để `[docs]` |
| R11 | Nhỏ | Tên gọi | Kịch bản slide 4 ("không làm gateway iSCSI và quyền theo nhóm người"); slide 21 ("tăng đúng 8 MB") | Slide 4 ghi cả NVMe-oF; slide 21 ghi 8.0 MiB | Slide 4, 21 | Lời nói được phép gọn; chỉ sửa nếu tiện |
| R4 | Lệch | Tên gọi | Slide 26–28 "UC4: Phân quyền S3" | Xem R4 ở 2.2 | | Theo tên Dũng chốt |
| R9 | Lệch | Kết luận | Slide 38 | Xem R9 ở 2.2 | | Theo quyết định của Dũng |

### 2.4 Phiên G (vấn đáp, chuẩn bị)

| # | Mức | Loại | Vị trí | Nội dung | Nguồn đúng | Đề xuất |
|---|---|---|---|---|---|---|
| R12 | Lệch | Số liệu | `chuan-bi-thuyet-trinh.md` mục 4 ("chép cả thư mục `video_demo/` … khoảng 130 MB") | Thư mục `video_demo/` thực tế 670 MB (gồm video gốc 18/11 và video thô). 8 file chiếu trên slide chỉ 29 MB | `du -sh` ngày 19/12 | Ghi: chép 8 file ở bảng mục 4 (khoảng 30 MB), thêm `uc5/uc5_final.mp4` nếu muốn có đoạn `min_size 3` |
| R13 | Nhỏ | Lỗi thời | `chuan-bi-thuyet-trinh.md` mục 6 (6.1–6.4 vẫn "ĐỀ XUẤT"); mục 5 dòng ảnh Roles ("nếu F chưa đưa vào phụ lục") | F đã làm cả 4 góp ý: kịch bản dùng lời nói của Phiên Demo, bỏ M1/M2/M3, có phụ lục A11–A12, trỏ tới `on-van-dap.md` | Slide 51, 52; kịch bản mục "Lời nói kèm video" | Đổi trạng thái 6.1–6.4 thành đã làm; bỏ vế "nếu F chưa đưa vào phụ lục" |
| R3 | Lệch | Số liệu | `on-van-dap.md` 7.6 hoặc 7.3 | Chưa có câu cho chữ "treo" trên màn hình UC6-V1 | `demo-ket-qua.md` 4.2 | Thêm ý vào câu 7.6 hoặc 7.3 |
| R9 | Lệch | Kết luận | `on-van-dap.md` 8.2 | Theo slide 38; đổi theo quyết định R9 | | |

### 2.5 Hỏi Dũng (file không phiên nào giữ)

| # | Mức | File | Nội dung | Đề xuất |
|---|---|---|---|---|
| R14 | Nhỏ | `TODO.md` Phiên G, dòng "(Phiên chính chuyển cho F) Góp ý 6.1–6.5" | Vẫn `[ ]`, nhưng 6.1–6.4 F đã làm; còn 6.5 (`huong-dan-demo.md` mục 4) thuộc việc "đã biết" của phiên chính | Phiên chính đánh dấu khi chuyển việc |
| R15 | Nhỏ | `TODO.md` mục E1–E3, dòng "(Chuyển sang Phiên H theo E23-6…) thay các khối `mermaid`" | Dũng chốt bỏ (H4) | Phiên H đã đánh `[-]` kèm lý do |

## 3. Đã biết, không báo lại

Hình 02 và 06 chưa đổi sang UC5a/UC5b; hình 09 ghi cứng MDS active ở ceph2; lời giải thích hình 06 chưa ghi plugin `isa`; `huong-dan-demo.md` mục 4 thiếu `uc5a_slide.mp4`, `uc5b_slide.mp4` (và tiêu đề mục 6 "UC5: Chịu lỗi và mở rộng" thuộc cùng việc Q12). Phiên chính sửa sau; báo cáo, slide chỉ cần chép đè PNG rồi dựng lại.

## 4. Yêu cầu của thầy (Phụ lục `TODO.md`, `huong-dan-thuyet-trinh.md`)

| Yêu cầu | Báo cáo | Slide, kịch bản | Kết luận |
|---|---|---|---|
| 1. Giải thích block / file / object từ đầu rồi mới tới Ceph | Mục 2.1 (SAN, FC/iSCSI, tủ hồ sơ, quầy giữ đồ) rồi 2.3 | Slide 8–11 rồi 12 | Đạt |
| 2. UC2 trả lời "qua IP, FC hay iSCSI?" | Mục 2.1.1, 5.3 (kết quả `ss -tn`) | Slide 22, 23, A3; kịch bản slide 22 | Đạt |
| 3. Không ghi "RBD + KRBD" lên slide, vẽ hình đơn giản | Không áp dụng | Slide 22 chỉ có Kali, MON, OSD, ổ 1 GiB; không có chữ krbd | Đạt |
| 4. UC3 chỉ nói cơ chế, không trình bày kỹ thuật (presigned URL, rclone…) | Không áp dụng | Slide 24 dùng "link tạm", "chia phần"; nhưng hình và ô "Demo cho thấy" vẫn ghi tên `aws cli`, `rclone`, "100 MB chia 13 phần"; slide 25 dòng kết quả có "aws cli và rclone" | **R7, cần Dũng xem**: tên công cụ có còn là "chi tiết kỹ thuật" thầy dặn bỏ không |
| 5. UC4 nói cơ chế trước (bao nhiêu role, quyền; tạo role, gán quyền, cho user vào) | Mục 2.7, 3.3.2 trước 5.5 | Slide 26 trước 27, 28; A11, A12 (9 role, 19 scope × 4 quyền) | Đạt |
| 6. Trình bày cho người chưa học; không chép kết quả tìm kiếm/AI | Ví dụ đời thường ở 2.1, 3.2 | Mỗi khái niệm có ví dụ | Không kiểm được bằng máy; Dũng tự đọc |
| Ghi chú thuyết trình: 4 kiến trúc (Business, Application, Integration, Infrastructure) | Ch.3 có thêm Triển khai | Slide 15–18; Deployment ở phụ lục (F6) | Đạt |
| Ghi chú thuyết trình: lợi ích nằm trong use case và có trong demo | Mục 1.4 ghi "Minh chứng: UC…" | Slide 6, 37 | Đạt |
| Ghi chú thuyết trình: khoảng 15 slide, 30 phút | | 39 slide chính + 13 phụ lục, kịch bản khoảng 27 phút | Lệch có chủ ý, đã chốt ở F1; chỉ nhắc lại |

## 5. Kiểm thêm không ra lỗi

- Báo cáo: số chú thích Hình 3.1–3.8, 5.1–5.10, Bảng 1.1–5.1 hiện đúng khi xuất PDF bằng LibreOffice; mục lục, danh mục là trường TOC (LibreOffice không có số trang, Word tự tính khi mở).
- Slide: không có chữ tràn khung khi xem ảnh xuất ra; số trang không kèm tổng (F12); Notes chỉ có ý chính và nguồn.
- Video: 8 file trong slide trùng kích thước với file trong `video_demo/` (H.264), độ dài khớp kịch bản.
- `on-van-dap.md`: cột "Mở" trỏ đúng slide phụ lục (A2 = 42, A6 = 46, A7 = 47, A9 = 49, A10 = 50, A1 = 41).

## 6. Danh sách xuất file nộp (làm ở vòng 2, chưa xuất)

Thứ tự: các phiên sửa xong lỗi mục 2 và PNG hình 02, 04, 06, 09 → E2–E3, F dựng lại → Phiên H rà vòng 2 → xuất.

| # | File | Cách xuất | Cách kiểm |
|---|---|---|---|
| X1 | `report/NT132-Nhom7-BaoCao.docx` | Dựng lại: `python3 report/src/build.py` (chạy ở gốc repo, ghi đè `.docx`). Mở bằng **Word trên Windows**, bấm Yes khi Word hỏi cập nhật trường, rồi Lưu | Mục lục, danh mục hình, danh mục bảng có số trang; số chương 1–6; 18 hình hiện đủ; trang bìa NT132.R11.ANTT, ThS. Nguyễn Duy, 3 thành viên đúng mã số |
| X2 | `NT132-Nhom7-BaoCao.pdf` | Từ Word: File > Save As > PDF (sau bước cập nhật trường ở X1). **Không** xuất PDF nộp bằng LibreOffice trên Kali: máy không có Times New Roman, LibreOffice thay bằng Liberation Serif nên ngắt trang khác Word | `pdffonts` thấy Times New Roman được nhúng; số trang mục lục khớp nội dung; mở thử trên máy khác |
| X3 | `slides/NT132-Nhom7-Slide.pptx` | Dựng lại: `python3 slides/src/build.py`. File khoảng 33 MB, ngoài git | Mở bằng **PowerPoint trên máy trình chiếu**: 8 video tự chạy, animation hiện dần đúng cú bấm, dấu tiếng Việt của Calibri/Cambria/Consolas, ký tự ⟹ (đặt riêng Cambria Math). Đây cũng là việc còn mở của F (TODO Phiên F, DESIGN-SYSTEM 3.1) |
| X4 | `NT132-Nhom7-Slide.pdf` (dự phòng, không có video) | Từ PowerPoint: File > Export > PDF. Slide video chỉ còn ảnh poster | Đủ 52 trang; dòng kết quả, câu chốt ⟹ hiện trong PDF (animation bị phẳng ra, chữ không bị che) |
| X5 | 8 video dự phòng | Chép từ `video_demo/`: `uc1/uc1_final.mp4`, `uc2/uc2_final.mp4`, `uc3/uc3_final.mp4`, `uc4/uc4_final.mp4`, `uc5/uc5a_slide.mp4`, `uc5/uc5b_slide.mp4`, `uc6/uc6_final.mp4`, `uc6/uc6v1_final.mp4` (tổng khoảng 29 MB). Thêm `uc5/uc5_final.mp4` (16 MB) nếu cần đoạn `min_size 3` | Mở từng file trên máy trình chiếu bằng trình phát mặc định; bảng slide → file ở `chuan-bi-thuyet-trinh.md` mục 4 |
| X6 | Bản in vấn đáp (không nộp) | `python3 docs/src/md2docx.py docs/on-van-dap.md docs/chuan-bi-thuyet-trinh.md` sau khi G sửa | Mở `.docx`, đúng nội dung `.md` mới |

Trước khi nộp, chạy lại quét bí mật của vòng 1 trên các file X1–X4 (mục 1, dòng Bí mật). Không nộp `smb.cred`, `video_demo/source/`, video thô `*_raw_1812.mp4`.

## 7. Việc của vòng 2

1. Kiểm lỗi R1–R15 đã được sửa hoặc có lý do giữ nguyên.
2. Kiểm hình 02, 04, 06, 09 mới trong báo cáo và slide (so md5 với `diagrams/*.png`), cùng các lỗi "đã biết" ở mục 3.
3. Đọc lại phần Dũng góp ý cho báo cáo và slide, kiểm các chỗ sửa không làm lệch số liệu ở mục 1.
4. Xuất file theo mục 6.
