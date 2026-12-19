> **Bản dễ hiểu, Dũng đã duyệt: [`docs/giai-thich-so-do.md`](../giai-thich-so-do.md) mục Hình 03.**
>
> Nội dung bản 04/11/2026. Sơ đồ vẽ lại 16/12 (Phiên D): [`03-application.png`](../../diagrams/03-application.png). Bản Mermaid 04/11 chuyển sang [`docs/cu/kien-truc-0411/`](../cu/kien-truc-0411/slide07-application.mmd); lý do từng thay đổi ở [`diagrams/THAY-DOI.md`](../../diagrams/THAY-DOI.md). Bản 21/10 (có TrueNAS, Cloud Sync) không còn dùng.

#### **Cách đọc sơ đồ**

Đọc **từ trái sang phải qua 3 cột**:

1. **Cột trái (xanh lá):** client, tức bên chủ động gửi yêu cầu: quản trị viên, máy Kali có ổ `/dev/rbd0`, máy dùng SMB, ứng dụng S3.
2. **Cột giữa (cam):** gateway, "người phiên dịch" đổi giao thức của client sang Ceph: Samba (SMB, cổng 445) và RGW (S3, cổng 80).
3. **Khung "Cụm Ceph" bên phải (xanh dương):** MGR, MON, MDS, OSD. Bản cũ ghi "RADOS = MON + OSD" trên ô; bản mới bỏ chữ RADOS khỏi hình, giải thích bằng lời.

Ký hiệu:

* **Mũi tên đen, dày:** dữ liệu đi (đọc/ghi). **Mũi tên xanh xám, mảnh:** điều khiển hoặc metadata (hỏi bản đồ cụm, hỏi thư mục, lệnh quản trị).
* Số "1.", "2." trên mũi tên là thứ tự bước.

Sau đó lần theo **4 con đường**:

* **Block (UC2):** máy Kali "1. lấy bản đồ cụm" từ MON, rồi "2. đọc/ghi qua mạng IP" thẳng tới OSD bằng giao thức của Ceph; không qua gateway. Đây là chỗ bản cũ thiếu (không có MON, không ghi "qua mạng").
* **File (UC1):** máy dùng SMB → Samba → MDS (metadata) và OSD (dữ liệu).
* **Object (UC3–UC6):** ứng dụng S3 → RGW → OSD.
* **Quản trị:** trình duyệt → MGR (dashboard); lệnh `ceph` → MON.

Mũi tên "IAM API" nét đứt của bản cũ đã bỏ: phần đó (UC4 tầng 2) chưa chạy trên lab (C6).

#### **Ôn lại khái niệm nền trước khi vào từng khối**

* **Giao diện (interface):** thỏa thuận về cách hai phần mềm nói chuyện. Có 2 kiểu:
  * *Giao thức mạng*: SMB, HTTP. Hai bên có thể nằm ở hai máy khác nhau.
  * *Thư viện (library)*: librados, libcephfs. Chương trình gọi hàm trong thư viện, thư viện lo phần mạng.
* **REST/HTTP:** mỗi thao tác là một request HTTP tới một URL. Ví dụ: `PUT /nhom7-data/baocao.pdf` là ghi, `GET` cùng URL là đọc, `DELETE` là xóa. Bucket và key nằm ngay trong đường dẫn (path-style, gotcha S4).
* **SigV4:** client dùng secret key tính một chữ ký HMAC trên nội dung request và thời điểm gửi. Server tính lại rồi so sánh. **Secret key không bao giờ đi qua mạng.** Nhưng chú ý: SigV4 là *ký*, **không phải mã hóa**. Nội dung file vẫn đi dạng rõ qua HTTP.
* **SMB2/3:** giao thức chia sẻ file kiểu Windows (cái bạn dùng khi mở `\\server\share`). Samba do Ceph quản lý chỉ hỗ trợ SMB2 và SMB3; không có SMB1, bản có lỗ hổng EternalBlue/WannaCry.
* **Ổ khối (block device):** hệ điều hành thấy một ổ trống, ví dụ `/dev/rbd0`, rồi tự format (ví dụ ext4) và mount như ổ thật. **krbd** là driver RBD có sẵn trong kernel Linux; lệnh `rbd map` dùng nó để gắn một image RBD thành ổ.
* **Metadata và dữ liệu:** metadata là thông tin *về* file (tên, thư mục, quyền, kích thước); dữ liệu là *nội dung* file. CephFS tách hai thứ này: MDS giữ metadata, OSD giữ dữ liệu.

#### **Giải thích từng khối**

| Khối | Là gì | Ví dụ đời thường |
| --- | --- | --- |
| **smbclient** | Công cụ dòng lệnh nói SMB, dùng thay cho File Explorer khi demo. | File Explorer bản gõ lệnh. |
| **rbd + krbd** (ổ `/dev/rbd0`) | `rbd` là lệnh quản lý image RBD. `rbd map` nhờ krbd trong kernel Kali gắn image thành ổ `/dev/rbd0`; sau đó Kali dùng như ổ thật (`mkfs.ext4`, `mount`). Đi **qua mạng IP** tới MON (lấy bản đồ cụm) rồi thẳng tới OSD, không qua gateway; không dùng FC hay iSCSI. Kali dùng một user Ceph riêng, chỉ có quyền trên pool `rbd` (gotcha K1). | Cắm ổ cứng USB, nhưng ổ nằm ở kho bên kia mạng. |
| **Client S3** (aws cli, rclone, boto3/curl) | Ba công cụ khác nhau, cùng nói S3 với cùng một RGW (chứng minh B2). Lưu ý: **boto3 chỉ tính ra presigned URL ngay trên máy client, không gửi gì tới RGW**; curl mới là bên gửi request GET. Mũi tên nét đứt IAM API là phần Should (UC4 tầng 2). | Ba hãng điện thoại khác nhau cùng gọi vào một tổng đài. |
| **Trình duyệt (dashboard)** | Mở dashboard của Ceph, một module nằm trong MGR, qua HTTPS (cổng 8443). | Màn hình camera của phòng điều hành. |
| **ceph CLI / radosgw-admin** | Công cụ quản trị. Đi **thẳng vào RADOS qua librados**, không qua S3, nên **không bị kiểm SigV4 hay bucket policy**. Chỉ dùng được trên máy có keyring admin (tệp chứa khóa quản trị). Mũi tên trỏ vào MON vì MON nhận lệnh quản trị cụm; radosgw-admin còn đọc/ghi thẳng các object cấu hình của RGW trên OSD. Ví dụ: `radosgw-admin user create`, `quota set`, `ceph -s`. | Chìa khóa vạn năng của quản lý tòa nhà, không cần quẹt thẻ ở cửa. |
| **Samba (module smb)** | **Gateway file:** nhận lệnh SMB, đổi thành thao tác trên CephFS qua thư viện libcephfs: hỏi MDS về metadata, ghi dữ liệu thẳng tới OSD. Chạy trong container do module `smb` (nằm trong MGR) dựng lên qua cephadm. Đây là gateway nghĩa (b) ở D17. | Quầy tiếp nhận hồ sơ giấy. |
| **RGW (RADOS Gateway)** | **Gateway object:** nhận request S3/IAM qua HTTP, kiểm chữ ký và quyền, rồi đổi thành thao tác trên RADOS qua librados. Đây là gateway nghĩa (a) ở D17. | Người phiên dịch ở quầy giao dịch: khách nói "S3", kho chỉ hiểu "RADOS". |
| **MGR (manager)** | Phòng điều hành, **không nằm trên đường đi của dữ liệu**. Ba module chính: dashboard (màn hình giám sát), smb (lo việc dựng và cấu hình Samba), cephadm (bộ phận triển khai, đưa daemon lên từng máy, slide 10). | Phòng điều hành có màn hình camera và bộ phận điều phối nhân sự. |
| **RADOS · MON** | Giữ **bản đồ cụm** (cluster map: có những OSD nào, đang sống hay chết, dữ liệu nào nằm ở đâu theo CRUSH). Cần đa số (2 trên 3) đồng ý mới cập nhật được bản đồ. | Ban quản lý giữ sơ đồ kho. |
| **RADOS · OSD** | Mỗi OSD quản lý một ổ đĩa: lưu dữ liệu của **cả ba kiểu** (object, file, block), chia mảnh EC, phục hồi khi có máy hỏng. | Thủ kho của từng kệ. |
| **MDS** | Metadata Server của CephFS: giữ "mục lục" (tên file, thư mục, quyền), **không** giữ nội dung file. Chỉ phần file (UC1) cần MDS; block và object không dùng. | Thủ thư giữ mục lục thư viện; sách vẫn nằm trên kệ. |
| **librados / libcephfs** (chữ trên mũi tên) | Thư viện. librados hỏi MON lấy bản đồ, **tự tính vị trí** (CRUSH) và **nói thẳng với OSD**. libcephfs là thư viện của CephFS, dựng trên librados, thêm phần nói chuyện với MDS. | Có sơ đồ kho trong tay thì tự đi thẳng tới kệ, không phải hỏi ban quản lý mỗi lần lấy hàng. |

**Vì sao sơ đồ không vẽ mũi tên MDS → RADOS và MGR → RADOS?** MDS và MGR cũng lưu trạng thái của mình vào RADOS, nhưng vẽ thêm 2 mũi tên này làm lõi Ceph bị đẩy xuống một tầng, đường nối dài và rối hơn (bố cục sửa 04/11). Ý này nói miệng khi cần.

#### **Lời nói mẫu khi thuyết trình (khoảng 75 giây)**

> "Slide trước là thực đơn; slide này mở chiếc hộp ra xem bên trong có những phần mềm nào. Đọc từ trên xuống qua ba khung.
>
> Khung xanh lá trên cùng là client: smbclient cho file, lệnh rbd cho ổ đĩa, aws cli và rclone cho S3, cùng các công cụ quản trị.
>
> Khung cam ở giữa là gateway, tức người phiên dịch. Samba nhận giao thức SMB và dịch sang CephFS. RGW nhận S3 và dịch sang RADOS. Đây chính là chữ *storage gateway* trong tên đề tài.
>
> Khung xanh dương dưới cùng là lõi Ceph. RADOS gồm MON giữ bản đồ cụm và OSD giữ dữ liệu. MDS giữ mục lục cho file. MGR là phòng điều hành.
>
> Chú ý ba điều. Một: file, block và object cuối cùng đều ghi vào cùng các OSD, một kho cho ba kiểu. Hai: block không cần gateway; ổ đĩa vẫn đi qua mạng IP, Kali hỏi MON rồi nói thẳng với OSD. Ba: công cụ quản trị đi thẳng vào RADOS, không qua S3, nên chỉ máy có khóa admin mới dùng được.
>
> Slide sau sẽ cho thấy một request cụ thể đi qua các khối này như thế nào."

#### **3 câu hỏi vấn đáp dễ gặp**

1. **"Block không qua gateway thì ai đổi ổ đĩa thành object?"**
   Thư viện phía client: krbd trong kernel Kali chia ổ thành nhiều object RADOS (mặc định mỗi object 4 MiB [docs; kiểm bằng `rbd info`]), lấy bản đồ cụm từ MON, tự tính vị trí bằng CRUSH rồi gửi qua mạng IP thẳng tới OSD. Không có daemon trung gian nên không có điểm nghẽn ở giữa. Đổi lại, máy client phải có khóa Ceph; vì vậy Kali chỉ được cấp một user riêng có quyền trên pool `rbd` (K1).
2. **"Dữ liệu file có đi qua MDS không? MDS có phải điểm nghẽn?"**
   Không. MDS chỉ trả lời câu hỏi về metadata (file tên gì, nằm trong thư mục nào, ai có quyền); nội dung file đi thẳng từ Samba tới OSD. Lab chạy 2 MDS (một active, một standby) để MDS active hỏng thì bản standby nhận thay (gotcha F3).
3. **"ceph CLI / radosgw-admin có bị bucket policy chặn không?"**
   Không: chúng đi thẳng librados, không qua S3/SigV4. Chỉ chạy được trên máy có keyring admin. Vì vậy keyring admin phải giữ kỹ, không chép sang máy client.

#### **Không được nói**

* "Samba (hoặc RGW) **lưu** dữ liệu." Gateway chỉ dịch giao thức; dữ liệu nằm ở OSD.
* "Dữ liệu file đi **qua MDS**." MDS chỉ giữ metadata.
* "Block cũng **đi qua gateway**." RBD nói thẳng với MON, OSD qua mạng IP.
* "Block **làm việc trực tiếp với ổ cứng**." Sai: dữ liệu đi qua mạng IP tới OSD; OSD mới là chương trình giữ ổ cứng.
* "MON hoặc MGR **tham gia đọc/ghi dữ liệu**." MON chỉ đưa bản đồ cụm; MGR là phòng điều hành.
* "SigV4 **mã hóa** nội dung." SigV4 chỉ ký; muốn mã hóa đường truyền phải có TLS (D14).
* "Module smb **chính là** Samba." Module `smb` nằm trong MGR, chỉ dựng và cấu hình container Samba.
