# Ôn vấn đáp (Phiên G, 19/12/2026)

> **Người dùng file:** Tiến Dũng (người nói duy nhất) và Dũng (hỗ trợ trả lời vấn đáp). Bản `.docx` để in hoặc mở trên máy: `docs/on-van-dap.docx`, xuất từ file này.
> **Cách dùng:** mỗi câu chỉ ghi **ý chính** để tự nói bằng lời của mình, không có câu mẫu để đọc thuộc (thầy dặn không chép câu AI). Cột "Mở" là slide phụ lục cần mở khi trả lời.
> **Mức:** **Chắc** = thầy đã hỏi, hoặc rất dễ bị hỏi · **Có thể** = câu hỏi tiếp, nếu còn thời gian.
> **Nhãn nguồn:** `[đã chạy dd/mm]` = kết quả trên lab LAP-24 · `[docs]` = docs Ceph Tentacle hoặc docs AWS · `[mã nguồn]` = mã Ceph v20.2.5 · `[dự kiến]` = cơ chế có trong docs nhưng lab chưa chạy · `[?]` = chưa kiểm.
> Số liệu và tên gọi theo slide `NT132-Nhom7-Slide.pptx` và báo cáo (lần quay 18/12). Tên UC trên slide: UC1 Chia sẻ file qua SMB, UC2 Cấp ổ đĩa qua mạng, UC3 Một kho S3 cho nhiều chương trình, UC4 Phân quyền S3, UC5a Thêm node, UC5b Tắt node, UC6 Ngưỡng và giới hạn.

## Mục lục

1. [Câu thầy đã hỏi ở buổi seminar thử](#1-câu-thầy-đã-hỏi-ở-buổi-seminar-thử)
2. [Hỏi vặn tiếp theo các câu đó](#2-hỏi-vặn-tiếp-theo-các-câu-đó)
3. [Ceph và kiến trúc](#3-ceph-và-kiến-trúc)
4. [UC1, UC2, UC3](#4-uc1-uc2-uc3)
5. [UC4: phân quyền](#5-uc4-phân-quyền)
6. [UC5a, UC5b: thay đổi số node](#6-uc5a-uc5b-thay-đổi-số-node)
7. [UC6: ngưỡng và giới hạn](#7-uc6-ngưỡng-và-giới-hạn)
8. [Giới hạn của đồ án](#8-giới-hạn-của-đồ-án)
9. [Câu nhóm từng nói sai, cách nói lại](#9-câu-nhóm-từng-nói-sai-cách-nói-lại)
10. [Không được nói](#10-không-được-nói)

---

## 1. Câu thầy đã hỏi ở buổi seminar thử

Nguồn: `docs/ban-ghi-seminar-thu.md`, từ nhận dạng sai đã sửa theo Phụ lục `TODO.md`. **Bản ghi thiếu đoạn đầu**: chỉ biết những câu trong đoạn đã ghi, nên còn có thể có câu thầy đã hỏi mà bảng này không có.

| # | Câu thầy hỏi (mốc) | Mức | Ý chính | Nguồn | Mở |
|---|---|---|---|---|---|
| 1.1 | Máy chủ đầy ổ, hết khe cắm thì làm sao? [00:17–00:23] | Chắc | Cách cũ: tủ đĩa (SAN) cắt một phần, nối sang máy chủ bằng FC hoặc iSCSI. Cách của nhóm: cụm Ceph cho mượn một ổ qua mạng IP (UC2). Máy chủ thấy một ổ trống, tự định dạng | Slide 8, 22; `kiem-chung.md` 1.3 | 43 |
| 1.2 | Ổ block nối bằng gì: qua IP, FC hay iSCSI? (hỏi 3 lần) [11:37–12:06] | **Chắc** | Qua **mạng IP**, bằng giao thức riêng của Ceph (msgr2) chạy trên TCP. **Không FC, không iSCSI.** Driver `rbd` có sẵn trong nhân Linux. Kali hỏi MON ở cổng 3300 để lấy bản đồ cụm, rồi đọc ghi thẳng tới các OSD (cổng 6800-7568). Bằng chứng: lệnh `ss` trong video UC2 thấy kết nối TCP tới MON `:3300` và 3 OSD `:6800`, `:6802` | `[đã chạy 16/12]`, `[đã chạy 18/12]`; `[docs]` dải cổng: `[mã nguồn]` `ms_bind_port_max = 7568`; `kiem-chung.md` 1.4, 7.1 | 43 |
| 1.3 | "RBD + KRBD" là gì? [11:08–11:27] | Chắc | RBD = **RADOS Block Device**: ổ ảo của Ceph, cắt thành nhiều object nhỏ rải trên các OSD. krbd = driver RBD trong nhân Linux, tạo ra `/dev/rbd0`. Slide mới không ghi hai chữ này (thầy dặn) | `[docs]` `rbd/`; `kiem-chung.md` 4.1 | |
| 1.4 | SMB client là cái gì, một máy à? [09:20] | Có thể | Một máy người dùng, ví dụ máy nhân viên mở ổ Z. Trong lab, máy Kali đóng vai này | `huong-dan-demo.md` mục 1 | |
| 1.5 | Object là cái gì? [12:27] | Chắc | Một **món dữ liệu** gồm nội dung, metadata (nhãn: loại, ngày, ai tải lên) và tên (key). Lấy bằng tên qua S3, không đi qua cây thư mục. RGW mới là "cổng" | Slide 10; `kiem-chung.md` 4.1 (mốc 12:29) | |
| 1.6 | Hệ thống có bao nhiêu role, bao nhiêu permission? [14:12] | **Chắc** | Xem mục 5, câu 5.1 | `kiem-chung.md` 2.2, 2.6, 7.3 | 26 |
| 1.7 | (Ý thầy) Object có metadata nên tìm nhanh hơn file? [03:22] | **Chắc** | **Đúng một phần.** Object **lấy theo tên** nhanh vì không đi qua cây thư mục, và mở rộng tới cỡ PB. Nhưng S3 **không tìm theo nội dung hay metadata**: chỉ lọc theo phần đầu tên (prefix). Muốn tìm theo nhãn phải thêm hệ thống chỉ mục. File cũng có metadata (MDS giữ) | `[docs]` AWS `ListObjectsV2`, Ceph `architecture/`; `kiem-chung.md` 3.1, 3.2 | |
| 1.8 | Triển khai tới đâu rồi, demo được không? [08:03–08:18] | Có thể | Xong cả 6 UC (UC5 tách UC5a, UC5b), quay lại toàn bộ ngày 18/12 trên lab thật. Hôm nay chiếu video vì UC5 có bước chờ | `demo-ket-qua.md` mục 4 `[đã chạy 18/12]` | |

## 2. Hỏi vặn tiếp theo các câu đó

Ba câu Phiên B chuyển sang (S6): block nối bằng gì (1.2), bao nhiêu role (5.1), object tìm nhanh hơn file (1.7). Dưới đây là các câu dễ bị hỏi tiếp.

### 2.1 Sau câu "block nối bằng gì"

| # | Câu hỏi | Mức | Ý chính | Nguồn |
|---|---|---|---|---|
| 2.1.1 | Vậy có phải iSCSI không? | **Chắc** | Không. iSCSI cần một máy gateway ở giữa. Lab không có gateway nào cho block; `ss` không thấy cổng 3260 (iSCSI) hay 4420 (NVMe/TCP) | `[đã chạy 16/12]` `kiem-chung.md` 7.1 |
| 2.1.2 | Không có gateway thì ai biết dữ liệu nằm ở đâu? | Chắc | Chính máy Kali: lấy bản đồ cụm từ MON, rồi tự tính chỗ đặt bằng công thức CRUSH. Không có bảng tra trung tâm | `[docs]` `architecture/`; `kiem-chung.md` 7.1 |
| 2.1.3 | Máy Windows dùng ổ này được không? | Có thể | Được bằng `rbd-wnbd`. Máy không có driver Ceph thì dùng gateway NVMe-oF, hoặc iSCSI (bảo trì từ 11/2022). Nhóm không làm | `[docs]`; `kiem-chung.md` 1.2 |
| 2.1.4 | Sao không làm iSCSI cho giống SAN? | Có thể | Gateway iSCSI của Ceph chỉ còn bảo trì từ 11/2022. Cái thay thế là NVMe-oF, cần ít nhất 2 gateway, mỗi cái 8 GB RAM, laptop không đủ. Thầy đã đồng ý dùng RBD vì nhóm làm trên Linux (16/12) | `[docs]`; `TODO.md` Q3 |
| 2.1.5 | Mất mạng thì ổ ra sao? | Có thể | Ổ treo, lệnh đọc ghi chờ mãi. Vì vậy phải `umount` và gỡ ổ trước khi tắt cụm | `kiem-chung.md` Phụ lục A (K2) |
| 2.1.6 | Hai máy cùng gắn một ổ được không? | Có thể | Gắn được, nhưng hai máy cùng ghi ext4 sẽ hỏng filesystem. Muốn dùng chung thì dùng CephFS (UC1) | `kiem-chung.md` 1.5 |
| 2.1.7 | krbd khác librbd ở đâu? | Có thể | krbd là driver trong nhân, tạo `/dev/rbd0` (UC2 dùng). librbd là thư viện, QEMU dùng làm ổ cho máy ảo, không cần driver trong nhân | `[docs]` `rbd/` |

### 2.2 Sau câu "object tìm nhanh hơn file"

| # | Câu hỏi | Mức | Ý chính | Nguồn |
|---|---|---|---|---|
| 2.2.1 | Vậy metadata dùng để làm gì? | Chắc | Ứng dụng đọc nhãn mà không cần tải cả file; dùng trong luật phân quyền, vòng đời, thống kê. Tìm theo nhãn thì cần thêm chỉ mục | `kiem-chung.md` 3.3 |
| 2.2.2 | CephFS có metadata không? | Có thể | Có. MDS giữ tên, thư mục, quyền; nội dung file nằm ở OSD | `[docs]` `architecture/` |
| 2.2.3 | Sao các trang lớn không dùng file server để cất ảnh? | Có thể | Hàng tỷ ảnh, cỡ PB: một máy chủ file và cây thư mục không gánh nổi. Kho object chia ra nhiều máy, thêm máy là thêm chỗ | `kiem-chung.md` 3.3 |
| 2.2.4 | File khác object ở điểm nào? | Chắc | Chứa cùng loại dữ liệu, khác **cách gọi tên**. File: cây thư mục, sửa tại chỗ, mở như ổ mạng. Object: tên + metadata, ghi cả object qua HTTP (S3), ứng dụng gọi | `kiem-chung.md` 3.1 (O1, O9) |

## 3. Ceph và kiến trúc

| # | Câu hỏi | Mức | Ý chính | Nguồn | Mở |
|---|---|---|---|---|---|
| 3.1 | Vì sao không dùng MinIO như đề gốc? | Chắc | MinIO đã bỏ phần gateway, nên giảng viên định hướng chuyển sang Ceph. Ceph làm được cả block, file, object trên một cụm | Báo cáo phần Mở đầu (E1-9) | |
| 3.2 | Vì sao bỏ TrueNAS? | Có thể | Thầy xác nhận chỉ dùng Ceph. Ceph tự làm phần NAS (CephFS + Samba), bớt một hệ thống phải quản trị | `tai-lieu-nhom.md` T9 câu 9 | |
| 3.3 | MON có biết file nằm ở đâu không? | **Chắc** | Không. MON giữ **bản đồ cụm**: có máy nào, OSD nào, đang sống hay chết. Máy client tự tính từng mảnh nằm ở đâu bằng CRUSH | `[docs]` `architecture/`; `kiem-chung.md` 4.1 (mốc 06:34) | |
| 3.4 | "Gateway" của nhóm là gì? Block có gateway không? | Chắc | Gateway = phần mềm dịch giao thức của người dùng sang ngôn ngữ của Ceph: RGW dịch S3, Samba dịch SMB. Block không có gateway: driver trên Kali nói thẳng với Ceph | Slide 12, 16; `tai-lieu-nhom.md` T9 câu 2 | |
| 3.5 | 4 máy ảo trên 1 laptop thì có ý nghĩa gì? | **Chắc** | Để học và chứng minh cơ chế (CRUSH, chia mảnh, tự hồi phục, thêm máy). Dùng thật phải tách máy, ổ, nguồn điện, mạng: laptop hỏng là hỏng cả cụm | Slide 38; `tai-lieu-nhom.md` T9 câu 6 | |
| 3.6 | Hệ thống có điểm nào hỏng là chết cả (SPOF)? | Chắc | Cả laptop. RGW chỉ 1 bản (ceph1), Samba chỉ 1 bản (ceph2). MDS có dự phòng nên không phải SPOF | `tai-lieu-nhom.md` T9 câu 4; `huong-dan-demo.md` mục 1 | 41 |
| 3.7 | Tắt ceph1 hay ceph2 thì sao? | Có thể | Tắt ceph1: dữ liệu vẫn còn nhưng mất cổng S3 (RGW); MGR chuyển sang ceph2. Tắt ceph2: mất SMB (Samba); MDS dự phòng lên thay. Vì vậy UC5b chỉ tắt ceph3 | `huong-dan-demo.md` mục 6 UC5; T9 câu 25 | 41 |
| 3.8 | Vì sao ceph4 không có MON? | Có thể | Giữ 3 MON (số lẻ). 4 MON cần 3 đồng ý, cũng chỉ chịu mất 1 như 3 MON, mà tốn thêm RAM | T9 câu 45 | 41 |
| 3.9 | MDS active ở máy nào? | Có thể | Có 2 MDS (ceph1, ceph2): 1 active, 1 dự phòng. Máy nào active **đổi theo lần khởi động**: video 18/12 là ceph1, lúc kiểm trước đó là ceph2 | `[đã chạy 18/12]` `demo-ket-qua.md` 2, 4.2 | 41 |
| 3.10 | Infrastructure khác Deployment thế nào? | Có thể | Infrastructure: máy và mạng (laptop, 4 VM, IP). Deployment: phần mềm nào chạy trên máy nào (hình 09, phụ lục) | `giai-thich-so-do.md` hình 08, 09 | 41 |
| 3.11 | Một cụm cho cả 3 kiểu thì có nhược điểm gì? | Có thể | Cụm hỏng là mất cả 3 cùng lúc. Dùng chung RAM, đĩa, mạng nên một kiểu ăn hết sẽ ảnh hưởng kiểu khác (vì vậy có UC6). Vận hành Ceph khó hơn một NAS | T9 câu 10 | |
| 3.12 | 3 bản sao khác chia mảnh EC 2+1 thế nào? | **Chắc** | 3 bản sao tốn gấp 3 dung lượng (dùng được 1/3). EC 2+1 tốn 1,5 lần (dùng được 2/3), vẫn chịu mất 1 máy. Đổi lại phải tính toán, và cần ít nhất 3 máy | Slide 13; `huong-dan-demo.md` mục 8 | |
| 3.13 | Mảnh dự phòng tính thế nào? | Có thể | Với 1 mảnh dự phòng (m = 1), plugin `isa` tính bằng phép XOR hai mảnh dữ liệu, đúng như ví dụ trên slide 13 | `[đã chạy 18/12]` profile `ec21`; `[mã nguồn]` `ErasureCodeIsa.cc` | |
| 3.14 | EC khác RAID 5 ở đâu? | Có thể | Mảnh nằm trên nhiều **máy**, không phải nhiều ổ trong một máy; CRUSH tự chọn chỗ; hồi phục tự động | T9 câu 24 | |
| 3.15 | Vì sao thư mục chung và ổ đĩa dùng 3 bản sao, không dùng EC? | Có thể | Docs khuyên pool dữ liệu mặc định của CephFS là replicated; RBD trên EC cần thêm cấu hình. Nhóm để EC ở một chỗ (kho S3) cho dễ giải thích | `[docs]` `cephfs/createfs`; T9 câu 50 | |

## 4. UC1, UC2, UC3

| # | Câu hỏi | Mức | Ý chính | Nguồn | Mở |
|---|---|---|---|---|---|
| 4.1 | UC1: dữ liệu file có đi qua MDS không? | Chắc | Không. Samba báo MDS ghi **tên file** vào mục lục, còn **nội dung** gửi thẳng tới OSD, OSD tự chép 3 bản. Nên MDS không bị nghẽn | Slide 20 (hình 04); T9 câu 38 | |
| 4.2 | UC1: vì sao cần 2 MDS? | Có thể | 1 active, 1 dự phòng: active hỏng thì dự phòng lên thay. Thiếu dự phòng thì cụm báo cảnh báo | T9 câu 39 | |
| 4.3 | UC1: dòng "SMB1" trong video là lỗi à? | Có thể | Không. Samba tắt bản giao thức cũ SMB1 vì kém an toàn (bị WannaCry khai thác năm 2017); máy vẫn kết nối bằng SMB2/3 | `[đã chạy 18/12]`; T9 câu 40 | 42 |
| 4.4 | UC1: sao biết file thật sự nằm trong Ceph? | Chắc | Pool `cephfs.cephfs.data` từ 124 B lên 8.0 MiB sau khi chép file 8 MB; md5 file gửi và file tải về trùng | `[đã chạy 18/12]` | 42 |
| 4.5 | Share SMB và bucket S3 có thấy cùng dữ liệu không? | Có thể | Không. CephFS và RGW là hai cửa riêng, dữ liệu nằm ở pool khác nhau. Nhóm không làm phần nối hai bên | T9 câu 8 | |
| 4.6 | UC2: ổ RBD khác thư mục SMB thế nào khi nhìn từ máy dùng? | Chắc | RBD: một ổ trống, máy tự định dạng, chỉ một máy dùng. SMB: thư mục có sẵn, nhiều người cùng mở | Slide 8, 9; T9 câu 41 | |
| 4.7 | UC2: ổ 1 GiB sao chỉ còn 974 MB? | Có thể | ext4 giữ một phần để quản lý | `[đã chạy 18/12]` | |
| 4.8 | UC2: pool `rbd` có 8,9 MiB, sao không phải 8 MB? | Có thể | Hơi lớn hơn file vì có thêm phần quản lý của ext4 `[dự kiến, chưa đo riêng]`. **Không** giải thích là "8 MB nhân 3 bản sao" | Notes `phien-F-loi-video.md` (UC2) | |
| 4.9 | UC2: tài khoản `kali-rbd` được làm gì? | Có thể | Chỉ được dùng RBD trong pool `rbd`, không có quyền quản trị cụm. Lộ key thì các dữ liệu khác vẫn an toàn (quyền tối thiểu) | `[đã chạy 16/12]` `kiem-chung.md` 7.3 | |
| 4.10 | UC3: "tương thích S3" nghĩa là gì? | Chắc | Nói cùng giao thức S3, nên aws cli, rclone... dùng được mà không sửa. Không có nghĩa là có đủ mọi tính năng của AWS | T9 câu 11 | |
| 4.11 | UC3: link tạm an toàn tới đâu? | Chắc | Ai có link cũng tải được cho tới khi hết hạn (lab: 60 giây). Nên đặt hạn ngắn và dùng HTTPS. Phần chữ ký được che trong video | `[đã chạy 18/12]` 200 rồi 403; T9 câu 13 | 44 |
| 4.12 | UC3: chia phần (multipart) để làm gì? Đuôi "-13" là gì? | Có thể | File lớn gửi từng phần, phần lỗi chỉ gửi lại phần đó. aws cli tự chia khi file lớn hơn 8 MB, mỗi phần 8 MB: file 100 MB thành 13 phần. Mốc 8 MB là mặc định của aws cli, không phải giới hạn của Ceph | `[đã chạy 18/12]`; `[docs]` AWS multipart | |
| 4.13 | UC3: chữ ký của S3 (SigV4) hoạt động thế nào? | Có thể | Máy dùng secret key để ký nội dung yêu cầu và thời gian; RGW tính lại rồi so. Secret không gửi qua mạng khi ký; yêu cầu lệch giờ quá xa bị từ chối | T9 câu 12; `kiem-chung.md` Phụ lục B (S3) | |

## 5. UC4: phân quyền

| # | Câu hỏi | Mức | Ý chính | Nguồn | Mở |
|---|---|---|---|---|---|
| 5.1 | Có bao nhiêu role, bao nhiêu quyền? Tạo role, gán quyền, cho user vào thế nào? | **Chắc** | Ceph có 3 lớp phân quyền. (1) **Kho S3 (RGW)** dùng **luật (policy)** theo chuẩn IAM của AWS: RGW 20.2.5 có 80 loại thao tác S3, gom 4 nhóm dễ nhớ (đọc, ghi, quản trị bucket, bảo vệ dữ liệu). Không có role dựng sẵn. Kiểu "tạo role, gán quyền, cho user vào" của thầy ứng với **IAM group**: tạo group, gắn policy, cho user vào group. (2) **Dashboard** là RBAC đúng nghĩa: **9 role** có sẵn, **19 nhóm chức năng (scope) × 4 quyền** (read, create, update, delete). (3) CephX cho máy và chương trình nói chuyện với cụm (ví dụ `kali-rbd`) | `[mã nguồn]` `rgw_iam_policy.h`, dashboard `security.py`; `[đã chạy 16/12]` `ac-role-show`; `kiem-chung.md` 2.1, 2.2, 7.3 | 26, ảnh `slides/src/anh/dashboard-roles.png`, `dashboard-role-administrator.png` |
| 5.2 | Vì sao không demo IAM group? | **Chắc** | Nhóm chọn dành thời gian cho UC5, UC6; thầy cần nghe cơ chế trước (đã trình bày ở slide 26). Demo dùng bucket policy, cùng một cách viết luật. Nói rõ: **group chỉ trình bày, chưa chạy trên lab** | `TODO.md` Q10 (18/12) | 26 |
| 5.3 | Vậy RGW có phải RBAC không? | Chắc | Ý tưởng là RBAC (gom quyền theo chức vụ vào nhóm). Cơ chế bên dưới là policy theo chuẩn IAM; chính AWS gọi cách dùng group như vậy là RBAC | `[docs]` AWS; `kiem-chung.md` 2.2 | |
| 5.4 | 9 role của dashboard là gì? | Có thể | administrator, read-only, block-manager, rgw-manager, cluster-manager, pool-manager, cephfs-manager, ganesha-manager, smb-manager. Docs chỉ liệt kê 7, lab có 9 | `[đã chạy 16/12]` `kiem-chung.md` 7.3; ảnh chụp 19/12 (`demo-ket-qua.md` mục 5) | ảnh `dashboard-roles.png` |
| 5.5 | IAM role của AWS có phải "role" thầy nói không? | Có thể | Không hẳn. IAM role là danh tính để **mượn tạm** (nhận key tạm). Ý "cho user vào role" ứng với IAM group. Lab chưa bật STS nên không có role | `[docs]` AWS; `[đã chạy 16/12]` `rgw_s3_auth_use_sts = false` | |
| 5.6 | Vì sao chủ bucket ghi được mà alice-ro không? | **Chắc** | Người tạo bucket mặc định có toàn quyền trên bucket của mình. Luật chỉ nói về alice-ro, cho đọc. Không có dòng cho ghi nên alice-ro ghi bị 403 (mặc định là cấm) | `[đã chạy 18/12]` | 45 |
| 5.7 | Thêm một dòng Deny đọc cho alice-ro thì sao? | Có thể | Bị cấm: dòng cấm luôn thắng dòng cho phép | `[docs]` AWS "explicit deny overrides" | |
| 5.8 | Xác thực khác phân quyền thế nào? | Chắc | Xác thực: "bạn là ai" (chữ ký đúng là alice). Phân quyền: "bạn được làm gì" (luật). Đúng người chưa chắc được làm | Slide 27; T9 câu 15 | |
| 5.9 | Bucket policy khác IAM policy ra sao? | Có thể | Bucket policy dán lên bucket, có trường "ai" (Principal). IAM policy gắn vào user hoặc group, không có trường đó | `kiem-chung.md` 2.3 (P3) | |
| 5.10 | Lộ key của alice-ro thì sao? | Chắc | Kẻ gian chỉ đọc được đúng bucket đó, không ghi, không xóa được (quyền tối thiểu) | `kiem-chung.md` 2.6 | |
| 5.11 | Lệnh `ceph`, `radosgw-admin` có bị bucket policy chặn không? | Có thể | Không. Các lệnh này đi thẳng vào cụm, không qua S3; chỉ chạy được trên máy có keyring quản trị | T9 câu 37 | |
| 5.12 | Trong video có chữ lạ, hoặc chạy lại thấy chữ `NoneType`? | Có thể | Xem câu 7.3 | | |

## 6. UC5a, UC5b: thay đổi số node

| # | Câu hỏi | Mức | Ý chính | Nguồn | Mở |
|---|---|---|---|---|---|
| 6.1 | Vì sao UC5a và UC5b chung số 5? | **Chắc** | Cả hai là chuyện **cụm thay đổi số máy**. Điểm chung: Ceph **tính** chỗ đặt dữ liệu bằng CRUSH từ danh sách máy hiện có. Thêm máy (UC5a) hay mất máy (UC5b) thì danh sách đổi, Ceph tự tính lại, không ai sửa tay | `TODO.md` Q12; slide 12, 29 | |
| 6.2 | Cụm 4 máy khác cụm 3 máy thế nào khi mất một máy? | **Chắc** | Cả hai đều **vẫn phục vụ**: EC 2+1, `min_size 2`, mất 1 máy vẫn còn 2 mảnh. Khác nhau: nếu máy tắt quá 10 phút, cụm **4 máy có chỗ dựng lại** mảnh thiếu lên máy thứ tư, hết thiếu mảnh mà không cần máy hỏng quay lại. Cụm 3 máy không có chỗ (3 mảnh phải ở 3 máy khác nhau), nên thiếu mảnh tới khi máy về. **Video không có cảnh dựng lại** (ceph3 tắt 188 giây, cờ `noout` đang bật). **Không nói** UC5b chạy được là nhờ ceph4 | `[docs]` `mon_osd_down_out_interval` = 10 phút (`[mã nguồn]` `mon.yaml.in`); phần dựng lại lên máy thứ tư `[dự kiến]`; `TODO.md` Q12 | |
| 6.3 | Mất 2 máy thì sao? | Chắc | Chỉ còn 1 mảnh, không đủ ghép lại: dữ liệu EC không đọc được. MON cũng mất quorum (còn 1/3), cụm không điều khiển được. EC 2+1 chỉ chịu mất 1 máy (slide 38) | `huong-dan-demo.md` mục 8 | |
| 6.4 | Vì sao `min_size` là 2? | **Chắc** | Bằng 3: mất 1 máy là ngừng phục vụ (video gốc có thử: 25 PG chỉ còn peered, đọc treo). Bằng 1: ghi khi chỉ còn 1 mảnh, không còn dự phòng, rất dễ mất dữ liệu | `[đã chạy 18/12]`; `demo-ket-qua.md` 4.3 | 48 |
| 6.5 | Docs khuyên `min_size` = k+1, sao lab để 2? | Có thể | Với 3 máy, k+1 = 3 thì mất 1 máy là dừng (câu 6.4). Dùng thật nên nhiều máy hơn, EC lớn hơn (ví dụ 4+2) và để k+1 | T9 câu 22 | 48 |
| 6.6 | Thêm máy có phải dừng cụm không? | Chắc | Không. OSD mới chạy sau 52 giây, Ceph tự dời một phần dữ liệu sang, xong sau 88 giây; trong lúc đó vẫn đọc ghi bình thường | `[đã chạy 18/12]` | 46 |
| 6.7 | 45 lên 60 GiB, vậy người dùng có thêm 15 GiB? | Có thể | Không. Đó là dung lượng **thô** của các ổ. Kho S3 chia mảnh 2+1 nên dùng được khoảng 2/3 | Notes `phien-F-loi-video.md` (UC5a) | 46 |
| 6.8 | Thêm ceph4 thì dữ liệu dời hết sang à? | Có thể | Chỉ một phần dời sang ổ mới cho đều, không dời toàn bộ | T9 câu 44 | |
| 6.9 | Tắt ceph3 thì người dùng có bị gián đoạn không? | Có thể | Có thể chờ ngắn tới khi Ceph đánh dấu ổ là down (khoảng 30 giây trong lab), sau đó chạy tiếp ở trạng thái thiếu mảnh. Mọi PG vẫn active | `[đã chạy 18/12]` `demo-ket-qua.md` 4.3 | 47 |
| 6.10 | HEALTH_WARN có phải cụm hỏng không? | Có thể | Không. Vàng là cảnh báo: thiếu một mảnh nhưng vẫn phục vụ. HEALTH_ERR mới là lỗi | `[đã chạy 18/12]` | |
| 6.11 | Vì sao bật ceph3 lại trước 10 phút? | Có thể | Sau 10 phút ổ bị coi là mất hẳn, Ceph bắt đầu dựng lại mảnh thiếu (tốn thời gian, RAM). Demo chỉ muốn cho thấy "vẫn chạy khi thiếu máy" và "máy về thì tự đồng bộ" | `huong-dan-demo.md` mục 6 UC5 | |
| 6.12 | Vì sao chỉ tắt ceph3? | Có thể | ceph1 có RGW (cổng S3), ceph2 có Samba; tắt hai máy đó thì cửa vào ngừng, dù dữ liệu vẫn còn | Câu 3.7 | 41 |
| 6.13 | Xóa node trong demo khác gỡ node thật thế nào? | Có thể | Demo là máy chết đột ngột. Gỡ có kế hoạch (drain) thì chép dữ liệu đi trước rồi mới gỡ, lúc nào cũng còn dự phòng; nhóm không demo | T9 câu 47; slide 29 | |

## 7. UC6: ngưỡng và giới hạn

| # | Câu hỏi | Mức | Ý chính | Nguồn | Mở |
|---|---|---|---|---|---|
| 7.1 | Quota khác rate limit thế nào? | **Chắc** | Quota giới hạn **bao nhiêu** (dung lượng, số object). Rate limit giới hạn **nhanh tới đâu** (số lần ghi, đọc mỗi phút) | Slide 33; T9 câu 28 | 50 |
| 7.2 | Sao hai lỗi khác mã nhau? | Chắc | Vượt quota: **403 QuotaExceeded**. Vượt rate limit: **503 SlowDown** ("chậm lại"), sang phút sau được ghi lại | `[đã chạy 18/12]` | 50 |
| 7.3 | Chữ `NoneType` của aws cli là gì? | Chắc | Lỗi **hiển thị của aws cli** trên Kali, không phải lỗi Ceph. Kiểm bằng `--debug`: RGW trả đúng `403 AccessDenied`. Video dùng hàm `s3try` để in ra mã HTTP thật | `[đã chạy 18/12]` `demo-ket-qua.md` 2 | 45 |
| 7.4 | Rate limit tính cho cả cụm hay từng RGW? | Có thể | Từng tiến trình RGW. Lab chỉ có 1 RGW nên con số đúng như cài | `[docs]` `radosgw/admin/` "per minute per RGW instance" | |
| 7.5 | Rate limit có chống được tấn công từ chối dịch vụ không? | Có thể | Không thay được. Nó chỉ chặn một user hay bucket dùng quá mức; chống tấn công phải làm ở tầng mạng | T9 câu 29 | |
| 7.6 | Cụm đầy thật 15 GB à? | **Chắc** | Không. Nhóm **hạ ngưỡng để mô phỏng**: %USE lớn nhất 0,82 %, đặt ngưỡng 1,22 / 1,42 / 1,62 %. Ceph phản ứng giống như đầy thật. Xong trả ngưỡng về 85 / 90 / 95 % | `[đã chạy 18/12]` | 49 |
| 7.7 | Vì sao chặn ghi ở 95 % mà không đợi 100 %? | Có thể | Chừa chỗ cho hồi phục và dời dữ liệu; ổ đầy hẳn thì rất khó cứu, có thể hỏng cả dữ liệu cũ | T9 câu 27 | |
| 7.8 | Ngưỡng tính theo cả cụm hay từng ổ? | Có thể | Theo **ổ đầy nhất**. Một ổ chạm mức full là pool bị chặn ghi | Notes `phien-F-loi-video.md` (UC6-V1) | |
| 7.9 | File thứ ba bị từ chối với mã gì? | Có thể | Chỉ nói "bị từ chối", cụm báo `OSD_FULL`. Mã HTTP chính xác chưa ghi lại `[?]` | `demo-ket-qua.md` 4.2 | 49 |

## 8. Giới hạn của đồ án

| # | Câu hỏi | Mức | Ý chính | Nguồn |
|---|---|---|---|---|
| 8.1 | Đồ án còn thiếu gì? | **Chắc** | Cả cụm trên 1 laptop; EC 2+1 chỉ chịu mất 1 máy; kho S3 chạy HTTP, chưa mã hóa đường truyền; chưa làm quyền theo nhóm người, iSCSI, NVMe-oF | Slide 38 |
| 8.2 | Làm tiếp thì làm gì? | Chắc | Chạy trên nhiều máy thật, mỗi máy nhiều ổ; bật HTTPS, thêm RGW thứ hai; phân quyền theo IAM group; giám sát bằng Prometheus, Grafana | Slide 38 |
| 8.3 | Dashboard có thay được dòng lệnh không? | Có thể | Dashboard xem trạng thái và làm được một số việc. Nhóm cài bằng lệnh để chạy lại được, đối chiếu docs và có bằng chứng | T9 câu 51 |
| 8.4 | Máy khác trong lớp vào được S3, SMB của lab không? | Có thể | Lab dùng mạng NAT của KVM, mặc định máy ngoài không vào được nếu không chuyển cổng `[cần kiểm]`. Mọi chương trình trên laptop thì vào được | T9 câu 35 |

## 9. Câu nhóm từng nói sai, cách nói lại

Từ buổi seminar thử (`kiem-chung.md` 4.1). Tập nói lại cho đúng.

| Mốc | Câu đã nói | Nói lại |
|---|---|---|
| 06:34 | MON "cho biết lưu trữ ở đâu" | MON giữ bản đồ cụm; máy client tự tính chỗ đặt bằng CRUSH |
| 06:56 | RBD "làm việc trực tiếp với ổ cứng ở dưới" | Đi qua mạng IP, nói thẳng với MON và OSD, không qua gateway |
| 06:56, 11:20 | "radio block device", "random block" | RADOS Block Device |
| 07:19 | File SMB "qua giao thức S3" | SMB tới **Samba**; Samba ghi vào CephFS. Không có S3 ở đường này |
| 09:29 | "S3 là người phiên dịch" | **Samba** là người phiên dịch SMB. Nói rõ "Sam-ba" vì nghe dễ nhầm với "S3" |
| 11:40 | "Không, xuống dưới luôn" (khi thầy hỏi "hay phải qua IP?") | "Qua IP ạ, tới IP của MON và OSD" |
| 12:29 | "Object là một cái cổng Ceph" | Object là một món dữ liệu; cổng là RGW |
| 12:37 | Block là "ổ đĩa ẩn", "ổ cứng của kernel" | Ổ ảo nằm trong cụm Ceph, gắn vào Kali qua mạng; nhân Linux có driver để dùng nó |
| 14:00 | UC4 "chỉ có một user" | Có 2 user: `nhom7-owner` (chủ bucket) và `alice-ro`; cơ chế còn có group |

## 10. Không được nói

- "RBD dùng iSCSI", "làm việc trực tiếp với ổ cứng".
- "Object tìm kiếm nhanh hơn file". Nói: "lấy theo tên nhanh, mở rộng dễ".
- "RGW là RBAC". Nói: cơ chế là policy, RBAC là cách dùng (group).
- "Nhóm đã demo IAM group". Group chỉ trình bày.
- "UC5b chạy được nhờ có ceph4".
- "Người dùng có thêm 15 GiB" (đó là dung lượng thô).
- "Mảnh dự phòng là bản sao". Mảnh dự phòng là XOR của hai mảnh.
- "MDS active luôn ở ceph2".
- "NoneType là lỗi của Ceph".
- "Cụm đã đầy thật". Nói: hạ ngưỡng để mô phỏng.
- Gộp chung "bị chặn 403" cho quota và rate limit (403 khác 503).
- Mở file `smb.cred`, chiếu key, in link tạm đầy đủ.
