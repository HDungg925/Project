# Chuẩn bị thuyết trình (Phiên G, 19/12/2026)

> Dùng cùng `docs/kich-ban-thuyet-trinh.md` (lời nói từng slide, Phiên F giữ) và `docs/on-van-dap.md` (câu hỏi). Bản `.docx`: `docs/chuan-bi-thuyet-trinh.docx`, xuất từ file này.
> File này **không sửa kịch bản**. Góp ý cho kịch bản và slide ở mục 6; phiên chính chuyển cho Phiên F.

## 1. Đã chốt (Dũng, 19/12)

| Việc | Chốt |
|---|---|
| Người nói | **Tiến Dũng** nói cả bài và bấm slide (thầy dặn chỉ 1 người nói) |
| Vấn đáp | Tiến Dũng trả lời; Dũng (Phan Hoàng Dũng, người dựng lab) hỗ trợ khi câu hỏi về lab, lệnh |
| Demo | **Chỉ chiếu video** nhúng trong slide. Không chạy lệnh trên lab trong buổi |
| Tập demo trên lab | **Không làm** (lab không dùng trong buổi) |
| Ảnh trang Roles của dashboard | Đã chụp 19/12: `slides/src/anh/dashboard-roles.png` (9 role), `dashboard-role-administrator.png` (19 scope × 4 quyền); mở khi bị hỏi "bao nhiêu role" |

## 2. Mốc giờ

Kịch bản nhắm khoảng 27 phút (16:30 nói + 10:39 video), chừa khoảng 3 phút cho chuyển slide và vấp. Nhìn đồng hồ ở các slide mở đầu mỗi phần:

| Khi tới slide | Đồng hồ nên ở khoảng | Phần vừa xong |
|---|---|---|
| 3 (mục lớn I) | 0:35 | Bìa, nội dung |
| 7 (mục lớn II) | 2:55 | Bối cảnh, mục tiêu, lợi ích |
| 14 (mục lớn III) | 8:00 | Block, file, object, Ceph |
| 19 (mục lớn IV) | 10:15 | 4 sơ đồ kiến trúc |
| 22 (UC2) | 12:00 | UC1 |
| 26 (UC4 cơ chế) | 15:50 | UC2, UC3 |
| 29 (UC5a) | 18:20 | UC4 |
| 33 (UC6) | 22:40 | UC5a, UC5b |
| 36 (mục lớn V) | 25:50 | UC6 |
| 39 (Cảm ơn) | khoảng 27:00 | Kết luận |

- **Phần dài nhất là II (5 phút, không có video).** Nếu tới slide 14 đã quá 9:00: rút slide 13 còn một câu "3 bản sao tốn 3 lần, chia mảnh tốn 1,5 lần" (kịch bản đã ghi cách rút).
- Nếu tới slide 26 đã quá 17:00: slide 27 (alice-ro) nói một câu "đúng người chưa chắc được làm", vì video UC4 cho thấy lại đúng ý đó.
- Lúc video chạy không cần nói kín: mốc ngắn dưới 5 giây có thể im cho người nghe đọc chú thích.
- Video tự chạy khi chuyển tới slide. Hết video mới **[bấm]** cho dòng kết quả. Bấm sớm thì dòng kết quả hiện ra trong lúc video còn chạy.

## 3. Chỗ dễ vấp

| Slide | Dễ vấp | Nói thế nào |
|---|---|---|
| 4 | Quên nói công ty là **giả định** | Câu đầu: "công ty nhóm giả định để có ví dụ cụ thể" |
| 4 | Ngoài phạm vi | Không làm TrueNAS, MinIO (thầy cho đổi sang Ceph), gateway iSCSI, quyền theo nhóm người |
| 8 | Nhiều cú bấm (5) | Bấm theo từng bước câu chuyện, đừng bấm hết rồi mới nói |
| 10 | Nói "object tìm nhanh hơn file" | Nói "gọi đúng tên là lấy được, mở rộng dễ" |
| 12 | "Samba" nghe như "S3" (lỗi ở seminar thử) | Nói rõ "Sam-ba"; hai người phiên dịch là Samba (SMB) và RGW (S3) |
| 12 | Đọc tên thành phần | OSD (kệ hàng), MON (sơ đồ kho), MDS (sổ mục lục), MGR (phòng quản lý). Nhấn ý "Ceph **tính** chỗ đặt dữ liệu", vì UC5 dùng lại ý này |
| 13 | Phép XOR | 1010 XOR 1100 = 0110. Tập nói chậm, chỉ tay vào từng bit |
| 16 | "Ổ đĩa đi thẳng" bị hiểu là không qua mạng | "Đi thẳng tới MON và OSD, **qua mạng IP**, không qua người phiên dịch" |
| 22 | Slide không ghi FC/iSCSI (F9), phải nói bằng lời | "Qua mạng IP, giao thức riêng của Ceph. Không FC, không iSCSI" |
| 26 | "9 vai trò" | 9 vai trò là của **dashboard**, không phải của kho S3. Kho S3 dùng luật; gom theo vai trò bằng group (chỉ trình bày, không demo) |
| 29, 31 | Lý do UC5 chung số | Nói lại ý slide 12: danh sách máy đổi thì Ceph tự tính lại |
| 30 | "45 lên 60 GiB" | Đây là dung lượng **thô** |
| 31 | Nói "chịu lỗi nhờ ceph4" | Không nói. Chia mảnh 2+1, 3 máy mất 1 vẫn chạy |
| 33, 34 | Gộp hai mã lỗi | Quota 403, rate limit 503 |
| 35 | Người nghe tưởng cụm đầy thật | Nói ngay đầu video: "nhóm **hạ ngưỡng** để mô phỏng" |
| 21 | MDS trong video là ceph1 | Không nói "MDS ở ceph2"; MDS active đổi theo lần khởi động |
| 37 | Số liệu | Thêm máy 88 giây; file 200 MB tải về md5 trùng; alice đọc được, ghi 403 |

Lời nói kèm video: dùng bản Phiên Demo đã kiểm theo đúng cảnh trong video (xem góp ý 6.1). Mỗi video có mục "Dễ nói sai" ở cuối.

## 4. Nếu video nhúng không chạy

Video không có tiếng, nên chiếu bằng trình phát nào cũng được. Chép cả thư mục `video_demo/` (ngoài git, khoảng 130 MB) sang máy trình chiếu trước buổi.

| Slide | File thay thế | Dài |
|---|---|---|
| 21 Demo UC1 | `video_demo/uc1/uc1_final.mp4` | 1:04 |
| 23 Demo UC2 | `video_demo/uc2/uc2_final.mp4` | 1:20 |
| 25 Demo UC3 | `video_demo/uc3/uc3_final.mp4` | 1:20 |
| 28 Demo UC4 | `video_demo/uc4/uc4_final.mp4` | 1:16 |
| 30 Demo UC5a | `video_demo/uc5/uc5a_slide.mp4` | 1:46 |
| 32 Demo UC5b | `video_demo/uc5/uc5b_slide.mp4` | 1:26 |
| 34 Demo UC6 (1) | `video_demo/uc6/uc6_final.mp4` | 0:51 |
| 35 Demo UC6 (2) | `video_demo/uc6/uc6v1_final.mp4` | 1:36 |

Cách làm:
1. Trước buổi, mở sẵn thư mục `video_demo/` trong một cửa sổ phía sau PowerPoint.
2. Video trong slide không chạy: bấm Esc (hoặc Alt+Tab), mở file theo bảng trên, phóng toàn màn hình, nói kèm như kịch bản. Hết video thì quay lại PowerPoint, bấm tiếp.
3. Không dùng `uc5/uc5_final.mp4` (4:43, gồm cả UC5a, UC5b và đoạn `min_size 3` đã cắt khỏi slide), trừ khi thầy hỏi về `min_size 3`.

## 5. Trước buổi báo cáo (không tập trên lab)

| Việc | Ai | Khi nào |
|---|---|---|
| Mở `NT132-Nhom7-Slide.pptx` trên đúng máy trình chiếu (Windows, PowerPoint): video tự chạy, hiệu ứng hiện dần, dấu tiếng Việt, ký tự ⟹ (việc còn mở của Phiên F) | Tiến Dũng | Trước 22/12 |
| Chép `video_demo/` sang máy trình chiếu, mở thử từng file ở mục 4 | Dũng | Trước 22/12 |
| Chép 2 ảnh trang Roles (`slides/src/anh/dashboard-roles.png`, `dashboard-role-administrator.png`) sang máy trình chiếu, mở khi bị hỏi câu 5.1 (nếu F chưa đưa vào phụ lục) | Dũng | Trước 22/12 |
| Đọc `on-van-dap.md`, trước hết các câu mức **Chắc** | Tiến Dũng, Dũng | Trước 22/12 |
| Nói thử cả bài một lần, bấm giờ theo mục 2 (không cần lab) | Tiến Dũng | Nếu có thời gian |
| Mang bản in hoặc bản `.docx` của `on-van-dap` | Dũng | Hôm báo cáo |

Lab không dùng trong buổi. Cụm đã về 3 node (Phiên Demo revert `quay-1812` và `ceph osd unset noout` ngày 19/12).

## 6. Góp ý cho kịch bản và slide (phiên chính chuyển cho Phiên F)

| # | Chỗ | Góp ý | Trạng thái |
|---|---|---|---|
| 6.1 | `kich-ban-thuyet-trinh.md`, mục "Lời nói kèm video" | Mục này vẫn là bản nháp của F. Phiên Demo đã viết bản kiểm theo đúng cảnh trong video, có thêm "Dễ nói sai" cho từng video (notes chung `phien-F-loi-video.md`). Đề xuất thay mục này bằng bản của Phiên Demo | ĐỀ XUẤT |
| 6.2 | Kịch bản slide 5 và 37 ("M1:", "M2:", "M3:") | Dũng sẽ tự bỏ nhãn M1/M2/M3 trên slide; lời nói trong kịch bản nên đổi theo ("mục tiêu thứ nhất"...) cho khớp slide và báo cáo | Dũng đã chốt bỏ nhãn trên slide |
| 6.3 | Slide 26 và phụ lục | Thêm phụ lục A11: ảnh trang Roles của dashboard, đã có sẵn `slides/src/anh/dashboard-roles.png` và `dashboard-role-administrator.png` (`docs/demo-ket-qua.md` mục 5) | ĐỀ XUẤT |
| 6.4 | Kịch bản dòng "Câu hỏi thầy có thể hỏi..." (cuối phần phụ lục) | Trỏ thêm tới `docs/on-van-dap.md` (bộ vấn đáp của Phiên G) | ĐỀ XUẤT |
| 6.5 | `docs/huong-dan-demo.md` mục 4 (danh sách video) | Thiếu `uc5a_slide.mp4`, `uc5b_slide.mp4` mà slide 30, 32 dùng. File này do phiên chính sửa (TODO Phiên G, mục Q12) | ĐỀ XUẤT |
