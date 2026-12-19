# Nội dung trình bày: phân biệt block, file, object

> Phiên D, 16/12/2026. Dũng đã duyệt lời giải thích (mục 1–4). Phần này **không vẽ sơ đồ** (D16 trong [`diagrams/THAY-DOI.md`](../diagrams/THAY-DOI.md)): viết thành nội dung slide, người nói có thể tự vẽ lên bảng (tùy chọn).
> Dùng cho: Phiên F (slide mở đầu), Phiên E1 (báo cáo ch.2), Phiên G (lời nói).
> Mục 5 (kịch bản slide) là **ĐỀ XUẤT**. Phiên F dựng bản đầy đủ rồi Dũng duyệt.
> Nguồn ý: lời thầy trong [`ban-ghi-seminar-thu.md`](ban-ghi-seminar-thu.md) [00:17–05:03]; kiểm chứng ở [`kiem-chung.md`](kiem-chung.md) mục 3 (không nói "object tìm nhanh nhờ metadata", O4).

## 1. Block: "cho mượn một ổ cứng trống"

- **Ví dụ:** một công ty có máy chủ chạy phần mềm kế toán. Dữ liệu ngày càng nhiều, cần thêm ổ cứng. Nhưng máy chủ đã hết khe để cắm thêm ổ.
- **Cách làm:** công ty mua một **tủ đĩa** (SAN), tức một cái tủ chứa vài trăm ổ cứng. Từ tủ đĩa, người quản trị cắt ra một phần 5 TB rồi nối sang máy chủ bằng đường riêng: **FC** (cáp quang chuyên dụng) hoặc **iSCSI** (đi qua mạng thường).
- **Máy chủ thấy gì:** như vừa được cắm thêm một ổ cứng trống 5 TB. Nó tự định dạng (format) rồi dùng như ổ của chính mình.
- **Vì sao gọi là block (khối):** tủ đĩa chỉ đưa ra những khối dữ liệu trống. Nó không biết bên trong là file gì; việc sắp xếp file do máy chủ tự lo.
- Đây là cách làm truyền thống. Lab của nhóm không có tủ đĩa: Ceph đưa ổ đĩa qua mạng IP (UC2).

## 2. File: "tủ hồ sơ chung của cả phòng"

- **Ví dụ đời thường:** trong văn phòng có một tủ hồ sơ chung. Tủ chia ngăn, mỗi ngăn có các bìa hồ sơ, trong bìa là từng tờ giấy. Ai trong phòng cũng mở được tủ đó.
- **Trong máy tính cũng vậy:**
  - cái tủ là **máy chủ file**;
  - các ngăn và bìa là **thư mục**;
  - từng tờ giấy là **file**.
- **Nhân viên thấy gì:** trên máy của mình có thêm một ổ chung, ví dụ ổ `Z:`. Mở ra là thấy thư mục `Ke toan`, trong đó có `2026`, trong đó có `bao-cao-thang-12.xlsx`. Nhiều người cùng mở được một file.
- **Cách tìm một file:** đi lần lượt từng thư mục, giống mở đúng ngăn, đúng bìa rồi mới lấy được tờ giấy.
- Máy nhân viên nói chuyện với máy chủ file bằng **SMB**. Đó là cách Windows chia sẻ thư mục qua mạng.
- **Khác với block:**
  - Block chỉ đưa một ổ trống, máy chủ tự sắp xếp bên trong.
  - File thì kho đã sắp sẵn thư mục và file; người dùng mở ra là dùng, không phải format gì.

## 3. Object: "gửi đồ ở quầy giữ đồ, lấy lại bằng vé"

- **Ví dụ đời thường:** đi siêu thị, bạn gửi túi ở quầy giữ đồ.
  - Nhân viên đưa bạn một **tấm vé có số**.
  - Túi được treo một **thẻ ghi thông tin**: ngày gửi, loại đồ.
  - Bạn không cần biết túi nằm ở kệ nào. Khi lấy, bạn đưa đúng số vé là nhận lại đúng túi.
  - Quầy hết chỗ thì kê thêm kệ, khách không thấy gì khác.
- **Trong máy tính:**
  - cái túi là **dữ liệu**, ví dụ một tấm ảnh;
  - thẻ ghi thông tin là **metadata**: loại file, ngày tạo, ai tải lên;
  - số vé là **tên** (key) của object;
  - túi, thẻ và số vé gộp lại gọi là một **object**.
- **Ví dụ thật:** khi bạn đăng ảnh lên một mạng xã hội hay trang bán hàng, ảnh được cất vào kho object. Mỗi ảnh có một đường link riêng. Ứng dụng muốn hiện ảnh thì gọi đúng link đó.
- Ứng dụng nói chuyện với kho bằng **S3**. S3 là một cách gửi và lấy object qua HTTP, cùng kiểu trình duyệt tải trang web.
- **Khác với file:**
  - Kho object không có cây thư mục để đi từng tầng. Muốn lấy thì gọi đúng tên, giống đưa đúng số vé.
  - Kho lớn thêm chỉ bằng cách thêm máy, giống kê thêm kệ, nên chứa được rất nhiều: tới hàng PB (1 PB = 1.000 TB).

## 4. So sánh nhanh

| | Block | File | Object |
|---|---|---|---|
| Giống ngoài đời | Cho mượn ổ cứng trống | Tủ hồ sơ chung | Quầy giữ đồ |
| Người dùng thấy | Một ổ trống, tự format | Thư mục và file | Object, gọi theo tên |
| Tìm dữ liệu bằng | Máy chủ tự lo | Đi từng thư mục | Gọi đúng tên |
| Ceph của nhóm làm | Ổ đĩa qua mạng (UC2) | Thư mục chia sẻ SMB (UC1) | Kho S3 (UC3 đến UC6) |

**Câu chốt:** Ceph của nhóm làm được cả 3 kiểu trên cùng một cụm máy.

## 5. Ý tưởng slide của Dũng (ĐỀ XUẤT, Phiên F dựng bản đầy đủ)

Mỗi kiểu một slide (cần thì hai). Hình minh họa hiện dần từng bước bằng animation, khớp với lời giải thích ở mục 1–3. Slide cuối gom hình tiêu biểu của mỗi kiểu rồi chốt.

| Slide | Hình hiện dần theo lời nói | Hình tiêu biểu (dùng lại ở slide chốt) |
|---|---|---|
| Block | 1. Máy chủ, các khe ổ đã đầy. 2. Hiện tủ đĩa nhiều ổ. 3. Tô màu một phần "5 TB" trong tủ. 4. Đường nối "FC hoặc iSCSI" sang máy chủ. 5. Máy chủ hiện thêm "ổ trống 5 TB" | Ổ cứng trống |
| File | 1. Tủ hồ sơ có ngăn, bìa, tờ giấy. 2. Tủ đổi thành máy chủ file, ngăn và bìa thành thư mục, giấy thành file. 3. Vài máy nhân viên nối vào, cùng thấy ổ `Z:`. 4. Hiện đường đi `Z:\Ke toan\2026\bao-cao-thang-12.xlsx` | Tủ hồ sơ (hoặc biểu tượng thư mục) |
| Object | 1. Quầy giữ đồ: túi, thẻ thông tin, vé có số. 2. Túi thành tấm ảnh, thẻ thành metadata, vé thành tên (link). 3. Ứng dụng đưa "vé", nhận lại ảnh. 4. Kê thêm kệ: kho lớn thêm | Tấm vé giữ đồ |
| Chốt | Ba hình tiêu biểu xếp ngang; dưới mỗi hình là cái Ceph của nhóm làm: ổ đĩa qua mạng (UC2), thư mục chia sẻ SMB (UC1), kho S3 (UC3 đến UC6) | "⟹ Ceph của nhóm làm được cả 3 kiểu trên cùng một cụm máy" |

Lưu ý khi dựng:

- Chữ trên slide từ 20pt trở lên; màu, phông theo [`diagrams/DESIGN-SYSTEM.md`](../diagrams/DESIGN-SYSTEM.md). Không dùng dấu "·".
- Hình minh họa: tự vẽ biểu tượng đơn giản, hoặc dùng bộ icon miễn phí có ghi nguồn (tránh vấn đề bản quyền).
- Animation chỉ cần "Appear" từng bước, khớp lời nói.
