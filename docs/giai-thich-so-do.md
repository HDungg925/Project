# Giải thích sơ đồ cho người mới

> Phiên D, từ 16/12/2026. Mỗi mục là lời giải thích một hình trong [`diagrams/`](../diagrams/), viết bằng từ đơn giản, **Dũng đã duyệt** (Dũng sửa lại rồi chốt). Dùng làm nội dung trình bày (Phiên F, G) và báo cáo ch.3 (Phiên E2).
> Các file `docs/kien-truc/*-explain.md` (bản 04/11) khó đọc; file này thay phần giải thích của chúng. Phần block, file, object (không có sơ đồ, D16) nằm ở [`noi-dung-block-file-object.md`](noi-dung-block-file-object.md).

## Hình 02: Hệ thống phục vụ ai, làm được gì

Hình: [`diagrams/02-business.png`](../diagrams/02-business.png). Duyệt 16/12.

### Hình này trả lời câu hỏi gì?

"Ai dùng hệ thống này, và họ dùng nó để làm gì?" Nói ngắn: hệ thống dành cho ai, giúp được việc gì.

6 việc trong hình cũng chính là 6 use case của nhóm và sẽ được trình bày ở phần demo.

### Bên trái: 3 kiểu người dùng

1. **Người dùng văn phòng → UC1: Chia sẻ file qua giao thức SMB.**
   Đây chính là "tủ hồ sơ chung" ở phần block, file, object. Nhân viên mở ổ `Z:` và cùng dùng một thư mục.
2. **Máy chủ → UC2: Cấp ổ đĩa khối.**
   Đây là "cho mượn ổ cứng trống". Khi một máy chủ cần thêm ổ, hệ thống đưa cho nó một ổ qua mạng.
3. **Lập trình viên → UC3, UC4, UC6.**
   Lập trình viên là người viết ứng dụng, ví dụ một trang web bán hàng. Trang web cần chỗ cất ảnh sản phẩm, nên nó gửi ảnh vào kho và lấy ảnh ra khi khách xem. Vì vậy, lập trình viên tức các ứng dụng họ viết làm 3 việc:
   * **UC3: Kho chung S3 cho nhiều chương trình.** Đây là kho lưu trữ chung. Nhiều chương trình khác nhau cùng gửi và lấy object từ một kho, ví dụ trang web, app điện thoại, công cụ sao lưu.
   * **UC4: Phân quyền truy cập S3.** Quy định ai được làm gì trong kho. Ví dụ: Alice chỉ được xem, không được tải lên.
   * **UC6: Ngưỡng và giới hạn.** UC4 trả lời "được làm gì", còn UC6 trả lời "được dùng bao nhiêu". Giống gói cước điện thoại:
     * Mỗi tháng chỉ được tối đa bao nhiêu GB (giới hạn lượng). Trong lab: mỗi bucket của một user chỉ được chứa tối đa 3 object.
     * Mỗi phút chỉ được gửi tối đa bao nhiêu yêu cầu (giới hạn tốc độ). Trong lab: một user chỉ được ghi 5 lần mỗi phút.
     * Mục đích: một người không chiếm hết kho, và người khác vẫn dùng được.

### Bên phải: quản trị viên

Quản trị viên là người dựng và trông coi hệ thống. Họ nối với 5 việc:

* UC1: tạo thư mục chung cho người dùng.
* UC2: cấp ổ đĩa cho máy chủ cần.
* UC4: đặt quyền cho từng người.
* UC6: đặt giới hạn cho từng người, và theo dõi để cả cụm không bị đầy.
* UC5: Chịu lỗi, thêm node. Khi một máy trong cụm bị hỏng, dữ liệu vẫn còn và vẫn đọc được. Khi cần thêm chỗ lưu, quản trị viên gắn thêm một máy (gọi là node) vào cụm.

Quản trị viên không nối với UC3, vì UC3 là các chương trình tự gửi và lấy dữ liệu. Quản trị viên không trực tiếp làm việc đó.

### Tóm lại

Có 4 kiểu người dùng và 6 việc, tất cả do cùng một cụm Ceph phục vụ.

## Hình 03: Các phần mềm nói chuyện với nhau thế nào

Hình: [`diagrams/03-application.png`](../diagrams/03-application.png). Lời giải thích Dũng sửa và chốt 18/12.

### Hình này trả lời câu hỏi gì?

Hình 02 nói "ai dùng, dùng để làm gì". Hình 03 đi sâu hơn một bước: "khi người dùng lưu hay mở dữ liệu, yêu cầu đi qua những phần mềm nào để tới nơi cất dữ liệu?"

### Nhìn tổng quan: hình có 3 phần, đọc từ trái sang phải

1. **Bên trái (xanh lá): client**, tức những người và máy gửi yêu cầu: quản trị viên, máy chủ Kali, máy dùng SMB, ứng dụng S3.
2. **Ở giữa (cam): gateway**, tức hai "người phiên dịch": Samba và RGW.
3. **Bên phải (khung xanh dương): cụm Ceph**, nơi quản lý và cất dữ liệu.

### Cụm Ceph: giống một công ty kho hàng

Bên trong cụm Ceph có 4 phần mềm, mỗi phần mềm làm một việc:

| Phần mềm | Giống ngoài đời | Việc của nó |
|---|---|---|
| **OSD** | Các kệ hàng | Nơi thật sự cất dữ liệu. Mỗi máy trong cụm có một ổ dành cho OSD |
| **MON** | Người giữ sơ đồ kho | Biết kệ nào đang hoạt động, dữ liệu nằm ở kệ nào. Ai muốn lấy hay cất đồ thì hỏi MON trước |
| **MDS** | Người giữ sổ mục lục | Chỉ dùng cho kiểu file: nhớ tên file, thư mục nào chứa file nào |
| **MGR** | Phòng quản lý | Có trang web (dashboard) để xem tình trạng cả cụm |

### Gateway: hai người phiên dịch

Người dùng bình thường không nói được ngôn ngữ riêng của Ceph, nên cần người phiên dịch đứng giữa:

* **Samba** mở **cổng 445** để máy người dùng gửi yêu cầu SMB tới (SMB là cách Windows chia sẻ thư mục). Samba dịch yêu cầu đó sang ngôn ngữ của Ceph.
* **RGW** mở **cổng 80** để ứng dụng gửi yêu cầu S3 tới. RGW cũng dịch sang ngôn ngữ của Ceph.

Cổng giống số cửa: muốn gặp đúng người phiên dịch thì phải gõ đúng cửa.

### Hai loại mũi tên

* **Mũi tên đen, dày:** dữ liệu thật đi qua, ví dụ nội dung file hay tấm ảnh.
* **Mũi tên xanh xám, mảnh:** chỉ là hỏi han hoặc ra lệnh, ví dụ hỏi sơ đồ kho, hỏi file nằm ở thư mục nào.

### Từ client tới cụm Ceph: 4 đường đi

Đã biết bên trong cụm Ceph có gì và ai làm phiên dịch, bây giờ mình lần theo từng client xem yêu cầu của nó đi đường nào. Có 4 đường, ứng với 3 kiểu dữ liệu và việc quản trị.

**1. Ổ đĩa qua mạng (UC2): máy chủ Kali.**
Máy chủ Kali không cần người phiên dịch, vì Linux có sẵn **driver rbd** (giống driver máy in). Nhờ driver này, máy Kali nói được ngôn ngữ của Ceph:

* Bước 1: hỏi MON "dữ liệu của ổ này nằm ở kệ nào?" (mũi tên mảnh).
* Bước 2: đi thẳng tới các kệ OSD để đọc và ghi (mũi tên dày), qua mạng IP bình thường.

Máy chủ Kali thấy thêm ổ `/dev/rbd0` và dùng như ổ cứng thật. Block ở đây đi qua mạng IP, không phải FC hay iSCSI.

**2. Thư mục chia sẻ (UC1): máy dùng SMB.**

* Máy người dùng gửi yêu cầu với ngôn ngữ SMB tới Samba.
* Samba hỏi MDS (người giữ sổ mục lục) file nằm ở đâu trong cây thư mục (mũi tên mảnh).
* Sau đó Samba đọc hoặc ghi nội dung file ở OSD theo yêu cầu của người dùng (mũi tên dày).

**3. Kho S3 (UC3 đến UC6): ứng dụng S3 làm việc với object.**

* Ứng dụng (ví dụ `aws cli`, `rclone`) gửi yêu cầu S3 tới RGW.
* RGW tiếp nhận yêu cầu rồi dịch sang ngôn ngữ của Ceph, sau đó RGW cất hoặc lấy object ở OSD.

**4. Quản trị: quản trị viên.**

* Mở trình duyệt vào dashboard của MGR để xem tình trạng cụm.
* Có thể dùng các lệnh `ceph` để hỏi và ra lệnh cho MON (thao tác quản trị).

### Tóm lại

Có 3 cửa vào cho 3 kiểu dữ liệu:

* Block đi thẳng, nhờ driver rbd.
* File đi qua Samba.
* Object đi qua RGW.

Cuối cùng, dữ liệu của cả ba đều về cùng một chỗ là các kệ OSD.

## Hình 04: UC1, ghi một file vào thư mục chia sẻ

Hình: [`diagrams/04-luong-uc1-smb.png`](../diagrams/04-luong-uc1-smb.png). Duyệt 18/12.

### Hình này trả lời câu hỏi gì?

Hình 03 cho thấy các đường đi chung chung. Hình 04 phóng to **một đường**: khi một người lưu file vào thư mục chia sẻ, bên trong cụm Ceph xảy ra những bước nào? Đây là slide đi kèm UC1.

Ví dụ trong demo: trên máy chủ Kali, nhóm dùng chương trình `smbclient` để lưu file `baocao.pdf` vào thư mục chung. Ngoài đời, người dùng làm cùng việc này bằng cách kéo file vào ổ `Z:` trên Windows.

### Nhìn tổng quan

Hình đọc từ trái sang phải, rồi xuống dưới:

* **Xanh lá:** người gửi file (`smbclient` trên Kali).
* **Cam:** người phiên dịch Samba (chạy trên máy ceph2).
* **Xanh dương:** các phần trong cụm Ceph (MDS, OSD, pool).
* **Ô trắng góc dưới phải:** kết quả cuối cùng.

Hai từ mới cần biết trước:

* **Pool:** một khu riêng trong kho, dành cho một loại hàng. Ở đây có hai khu: khu cất **sổ mục lục** (metadata) và khu cất **nội dung file**.
* **Bản sao:** Ceph không cất file một lần mà cất **3 bản giống nhau trên 3 kệ khác nhau**. Một kệ hỏng thì vẫn còn 2 bản.

### Đi theo từng bước

**Mở đầu:** `smbclient` gửi file `baocao.pdf` tới Samba bằng ngôn ngữ SMB.

**Bước 1: ghi tên file vào sổ mục lục** (mũi tên mảnh, vì chỉ là thông tin về file, chưa phải nội dung).

* Samba báo MDS (người giữ sổ mục lục): "có file mới tên `baocao.pdf` trong thư mục này".
* MDS ghi tên file và quyền (ai được mở) vào sổ, rồi cất sổ đó vào **pool metadata**, cũng 3 bản.

**Bước 2: cất nội dung file** (mũi tên dày, vì đây là dữ liệu thật).

* Samba gửi nội dung file **thẳng tới OSD**, không đi qua MDS. MDS chỉ giữ sổ, không giữ hàng.
* Nội dung đến một kệ gọi là **OSD chính**, giống thủ kho nhận hàng.
* OSD chính tự gửi **2 bản sao** sang 2 kệ OSD khác.

### Kết quả

File `baocao.pdf` có **3 bản, mỗi bản nằm trên một kệ OSD khác nhau**. Tên file nằm trong sổ mục lục của MDS. Lần sau ai mở thư mục sẽ thấy file này, và một kệ hỏng thì file vẫn còn.

### Tóm lại

Ghi một file qua SMB gồm **2 việc tách riêng**:

1. Ghi **tên file** vào sổ mục lục (MDS).
2. Cất **nội dung file** lên kệ (OSD), mỗi file 3 bản.

## Hình 05: UC4, kho S3 kiểm tra một yêu cầu thế nào

Hình: [`diagrams/05-luong-uc4-phan-quyen.png`](../diagrams/05-luong-uc4-phan-quyen.png). Duyệt 18/12, lời giải thích Dũng sửa và chốt. Trên slide, hình 07 (cơ chế phân quyền) đứng trước hình này ("cơ chế trước, use case sau").

### Hình này trả lời câu hỏi gì?

Khi một người gửi yêu cầu vào kho S3, RGW quyết định "cho" hay "không cho" như thế nào?

### Ví dụ ngoài đời: vào một tòa nhà văn phòng

1. **Ở cổng**, bảo vệ kiểm thẻ nhân viên: thẻ có thật không, có đúng người không. Thẻ giả thì không cho vào. Việc này gọi là **xác thực**: "bạn là ai?".
2. **Vào tới cửa phòng**, trên cửa dán tờ nội quy: "Alice chỉ được vào xem tài liệu, không được mang đồ vào". Alice có thẻ thật, nhưng vẫn phải làm đúng nội quy. Việc này gọi là **phân quyền**: "bạn được làm gì?".

RGW cũng kiểm hai lớp giống hệt như vậy.

### Nhìn tổng quan

* **Xanh lá:** người gửi yêu cầu. Trong demo là user alice-ro, đang thử tải file `nho.txt` lên kho (gọi là PUT).
* **Hai ô cam:** RGW kiểm hai lớp, xác thực trước, phân quyền sau.
* **Ba ô trắng phía dưới:** ba kết quả có thể xảy ra.

### Đi theo từng bước

Khi user alice-ro đang thử tải file `nho.txt` lên kho (với lệnh PUT) thì sẽ đi theo từng bước:

**Bước 1: Xác thực, "bạn có đúng là alice-ro không?"**

* Mỗi yêu cầu S3 đều kèm một chữ ký. Chữ ký được tạo từ khóa bí mật của người dùng (SigV4 là tên cách ký này).
* RGW tự tính lại chữ ký và so với chữ ký gửi kèm:
  * Sai → trả về mã lỗi 403 (bị từ chối) vì chữ ký sai.
  * Đúng → đúng là alice-ro và cho qua.

**Bước 2: Phân quyền, "alice-ro được làm việc này không?"**

* RGW đọc bucket policy, như tờ nội quy dán trên "căn phòng" `nhom7-data`. (Bucket là một ngăn chứa trong kho S3.)
* Nội quy của alice-ro chỉ có một dòng cho phép: được xem danh sách file và lấy file về (LIST, GET).
* Mà Alice đang muốn tải file lên (PUT). Nhưng trong nội quy không có dòng nào cho phép việc này.
  * Không có dòng cho phép → mặc định từ chối → 403 AccessDenied (bị từ chối truy cập). Không ghi là được thì coi như không được.
  * Có dòng cho phép (khi alice xem danh sách hoặc tải file về) → được phép.

### Điều quan trọng nhất của hình

Alice dùng khóa thật, đúng người, vậy mà vẫn bị 403 khi tải file lên. Lý do: **xác thực** (bạn là ai) và **phân quyền** (bạn được làm gì) là hai việc khác nhau. Qua được cổng chưa chắc đã được làm mọi việc trong phòng.

### Tóm lại

RGW kiểm mỗi yêu cầu hai lớp:

1. Đúng người không? Sai thì 403.
2. Được làm việc này không? Không có dòng cho phép thì 403, có thì cho.

## Hình 06: UC5, đọc file khi một máy trong cụm đã tắt

Hình: [`diagrams/06-luong-uc5-chiu-loi.png`](../diagrams/06-luong-uc5-chiu-loi.png). Duyệt 18/12, lời giải thích Dũng sửa và chốt.

### Hình này trả lời câu hỏi gì?

Nếu một máy trong cụm bị hỏng hoặc mất điện, người dùng còn lấy được file không? Đây là slide đi kèm UC5.

Tình huống trong demo:

* Nhóm đã cất sẵn một file `test200.bin` nặng 200 MB vào kho S3.
* Nhóm tắt hẳn máy **ceph3**, giống rút điện đột ngột.
* Sau đó nhóm tải lại file đó về bằng `aws cli`.

### Cần biết trước: Ceph cất file này kiểu "chia mảnh"

Ở hình 04, file được cất **3 bản giống nhau**. Với kho S3, nhóm dùng cách tiết kiệm chỗ hơn, gọi là **EC 2+1**:

* File được cắt làm **2 mảnh dữ liệu**.
* Ceph tính thêm **1 mảnh dự phòng** từ 2 mảnh kia.
* 3 mảnh nằm trên **3 máy khác nhau**.

Ví dụ bằng số cho dễ hình dung:

| | Mảnh 1 | Mảnh 2 | Mảnh dự phòng |
|---|---|---|---|
| Giá trị | 3 | 5 | 8 (= 3 + 5) |

Nếu mất mảnh 2, ta vẫn tìm lại được: 8 − 3 = 5. Nói chung, **còn 2 trong 3 mảnh là ghép lại được cả file**. Ceph dùng phép XOR thay cho phép cộng, nhưng ý tưởng giống vậy.

Cách này chỉ tốn khoảng 1,5 lần dung lượng file. Cất 3 bản giống nhau thì tốn 3 lần.

### Nhìn tổng quan

* **Xanh lá:** `aws cli` trên Kali xin tải file `test200.bin`.
* **Cam:** RGW, người phiên dịch S3.
* **Xanh dương:** các kệ OSD. Ô **ceph3 ghi "đã tắt"** và **không có mũi tên nào đi tới nó**, vì không ai hỏi được một máy đã tắt.
* **Ô trắng:** kết quả.

### Đi theo từng bước

1. User `aws cli` gửi yêu cầu muốn lấy file `test200.bin` tới RGW (mũi tên GET).

   Với kiểu object, trước khi lưu xuống kho, file được chia thành 2 mảnh rồi XOR với nhau ra mảnh thứ 3. Sau đó OSD chính giữ 1 mảnh và gửi 2 mảnh còn lại cho 2 OSD khác.

2. RGW hỏi OSD chính, tức kệ phụ trách file này (mũi tên đọc).
3. OSD chính đang giữ 1 mảnh. Nó cần thêm 1 mảnh nữa, nên lấy từ OSD khác còn chạy (mũi tên gửi mảnh).
4. Có đủ 2 trong 3 mảnh, OSD chính ghép lại thành file hoàn chỉnh mà không cần tới mảnh trên ceph3 bị hỏng.
5. RGW trả file về cho user `aws cli` (mũi tên trả file).

### Kết quả

* Tải về đủ 200 MB.
* md5 khớp. md5 giống "dấu vân tay" của file: nhóm tính dấu vân tay lúc mới cất file và sau khi tải về, hai dấu giống hệt nhau. Nghĩa là file còn nguyên vẹn, không sai một byte nào, dù một máy đã tắt.

### Tóm lại

Ceph chia file thành 2 mảnh dữ liệu và 1 mảnh dự phòng, đặt trên 3 máy khác nhau. Một máy tắt, vẫn còn 2 mảnh, vẫn ghép lại được file nguyên vẹn.

> Nguồn: EC 2+1 profile `ec21`, failure domain host (runbook 04 mục 4.3); md5 khớp [đã chạy, runbook 06]. "Mảnh dự phòng = XOR của 2 mảnh" đúng với EC có 1 mảnh dự phòng (m = 1) theo cách tính Reed–Solomon của plugin, nhưng **cần kiểm** plugin thực tế của profile: trong `cephadm shell` trên ceph1 chạy `ceph osd erasure-code-profile get ec21` và xem dòng `plugin`, `technique`.

## Hình 07: Cơ chế phân quyền của kho S3

Hình: [`diagrams/07-co-che-phan-quyen.png`](../diagrams/07-co-che-phan-quyen.png). Duyệt 18/12. Trên slide, hình này đứng **trước** hình 05: nghe xong cơ chế, người nghe sang hình 05 sẽ thấy alice-ro bị chặn đúng theo cơ chế đó.

### Hình này trả lời câu hỏi gì?

Thầy yêu cầu "nói cơ chế trước, use case sau". Hình này trả lời: **kho S3 dựa vào đâu để biết ai được làm gì?**

Câu trả lời là dựa vào **policy**. Policy là bản nội quy, giống tờ nội quy ở tòa nhà văn phòng trong hình 05.

### Phần trên: mỗi dòng nội quy trả lời 4 câu hỏi

| Câu hỏi | Tên gọi | Ví dụ |
|---|---|---|
| **Ai?** | Principal | user alice-ro, hoặc một nhóm user (group) |
| **Làm gì?** | Action | xem file (`s3:GetObject`), tải file lên (`s3:PutObject`) |
| **Trên cái gì?** | Resource | bucket `nhom7-data` và các file trong đó |
| **Cho hay cấm?** | Effect | Allow (cho phép) hoặc Deny (cấm) |

Ghép lại thành một câu bình thường: "**Alice** được **xem file** trong **bucket nhom7-data**: **cho phép**."

### Phần giữa: nội quy dán ở đâu?

1. **Dán lên cửa phòng: bucket policy** (ô bên trái).
   * Nội quy gắn vào **bucket**, giống tờ giấy dán trên cửa một căn phòng.
   * Vì dán ở cửa, nên phải **ghi rõ tên người** được vào (Principal). Ví dụ: "Alice được xem".
   * **Đây là cách nhóm đã dùng ở UC4.**
2. **Phát thẻ cho người hoặc nhóm: IAM policy** (ô bên phải).
   * Nội quy gắn vào **người** (user) hoặc **nhóm người** (group), giống phát thẻ ra vào cho từng người.
   * Thẻ đã thuộc về người đó, nên **không cần ghi tên ai** trên thẻ.
   * Ai được cho vào nhóm "chỉ đọc" thì tự có quyền của nhóm đó. Có 100 nhân viên thì chỉ cần cho họ vào nhóm, không phải ghi tên từng người. Đây chính là **cách gom quyền theo vai trò (role-based)** mà thầy hỏi.
   * Lưu ý: phần group sẽ được nhóm chạy thêm trên lab ở buổi tập demo (Phiên G). Bây giờ hình chỉ nêu group như một loại "Ai".

### Phần dưới: ví dụ và luật chung

* **Ô trái, ví dụ của nhóm:** bucket `nhom7-data` có nội quy: alice-ro được xem danh sách file và tải file về (ListBucket, GetObject). Không có dòng nào cho alice-ro tải file lên (PUT), nên bị 403. Đó chính là hình 05.
* **Ô phải, hai luật chung:**
  1. **Không có dòng cho phép là cấm.** Không ghi "được" thì coi như "không được".
  2. **Deny > Allow:** dòng cấm mạnh hơn dòng cho phép. Nếu vừa có dòng "Alice được xem" vừa có dòng "Alice bị cấm xem", thì Alice bị cấm.

### Tóm lại

Phân quyền S3 dựa trên **nội quy (policy)**. Mỗi dòng nội quy trả lời **ai, làm gì, trên cái gì, cho hay cấm**. Nội quy có thể **dán lên bucket** hoặc **phát cho người hay nhóm**. Không ghi là cấm, và cấm mạnh hơn cho phép.

> Nguồn: [`kiem-chung.md`](kiem-chung.md) mục 2.3 (P1 mặc định cấm, P2 Deny thắng Allow, P3 hai loại policy, P4 group không làm Principal) và 2.4; policy của alice-ro: runbook 05 mục 5.6 [đã chạy 18/11].

## Hình 08: Hạ tầng, một laptop chạy 4 máy ảo

Hình: [`diagrams/08-infrastructure.png`](../diagrams/08-infrastructure.png). Duyệt 18/12. Trên hình chỉ giữ địa chỉ và cổng; cấu hình máy (RAM, vCPU, dung lượng đĩa) ghi trong báo cáo.

### Hình này trả lời câu hỏi gì?

Các hình trước nói về phần mềm. Hình này trả lời: **cả hệ thống chạy trên máy móc nào, các máy nối mạng với nhau ra sao?**

Câu trả lời ngắn: tất cả chạy trên **một chiếc laptop**. Trong laptop có **4 máy tính ảo**, và 4 máy này hợp lại thành cụm Ceph.

### Cần biết trước: máy ảo là gì?

**Máy ảo (VM)** là một máy tính "giả" chạy bên trong máy tính thật. Nó có RAM, CPU, ổ cứng và hệ điều hành riêng, nhưng tất cả đều mượn từ máy thật. Giống một căn nhà chia thành 4 phòng cho thuê: mỗi phòng có cửa riêng, đồ đạc riêng, nhưng dùng chung điện nước của căn nhà.

### Nhìn tổng quan

* **Khung tím lớn ngoài cùng** là chiếc laptop. Mọi thứ đều nằm trong nó.
* **Hàng trên** có 3 ô: ổ chứa dữ liệu, laptop (host), và mạng ảo.
* **Hàng dưới** có 4 ô: 4 máy ảo ceph1 đến ceph4.
* **Đường xanh xám không có mũi tên** nghĩa là "cắm vào", giống cắm dây mạng hay gắn ổ cứng. Nó không phải dữ liệu đang chạy.

### Hàng trên: 3 thứ của laptop

1. **Host: Kali + KVM** (ô giữa).
   * "Host" là laptop thật, chạy hệ điều hành Kali Linux.
   * **KVM** là phần mềm tạo và chạy máy ảo. Nhờ nó, laptop chạy được 4 máy ảo cùng lúc.
   * Trong mạng ảo, laptop có địa chỉ `192.168.122.1`.
2. **Ổ đĩa /data** (ô trái).
   * Đây là một phần ổ cứng của laptop. Nó chứa **ổ cứng ảo** của 4 máy ảo: mỗi "ổ cứng" của máy ảo thật ra là một file nằm trong /data.
3. **Mạng virbr0 (NAT)** (ô phải).
   * **virbr0** là **bộ chia mạng ảo** (switch ảo) nằm trong laptop. 4 máy ảo và laptop cùng "cắm dây" vào đó, nên nói chuyện được với nhau. Mọi địa chỉ trong mạng này có dạng `192.168.122.x`.
   * **NAT:** khi một máy ảo cần ra Internet (ví dụ tải phần mềm lúc cài), laptop đứng ra gửi thay. Giống lễ tân một tòa nhà: thư gửi ra ngoài đều mang địa chỉ của tòa nhà. Bên ngoài chỉ thấy laptop, không thấy từng máy ảo.
   * **IP cố định theo MAC:** mỗi card mạng có một mã riêng gọi là **MAC**, giống số khung xe (card mạng của ceph1 có MAC `52:54:00:ce:00:11`). Laptop giữ một danh sách "card mạng có MAC này thì luôn cấp địa chỉ IP này". Nhờ vậy ceph1 lúc nào cũng là `192.168.122.11`, bật lại bao nhiêu lần cũng không đổi. Ceph cần điều này: nếu địa chỉ các máy thay đổi, các phần mềm trong cụm sẽ không tìm thấy nhau.

### Hàng dưới: 4 máy ảo

Mỗi ô ghi **địa chỉ IP** của máy, rồi tới **các cổng** máy đó mở. Cổng là "số cửa" để gõ đúng phần mềm.

| Cổng | Phần mềm | Có ở máy nào |
|---|---|---|
| **80** | Kho S3 (RGW) | ceph1 |
| **8443** | Trang quản lý (dashboard) | ceph1 |
| **445** | Thư mục chia sẻ (Samba) | ceph2 |
| **3300, 6789** | Người giữ sơ đồ kho (MON) | ceph1, ceph2, ceph3 |
| **6800–7568** | Dải cổng dùng chung cho OSD, MDS, MGR | ceph1, ceph2: cả ba phần mềm; ceph3, ceph4: chỉ có OSD |

Ví dụ: muốn vào trang quản lý thì mở trình duyệt tới `https://192.168.122.11:8443`, tức là máy ceph1, cửa số 8443.

### Vì sao MON có 2 cổng (3300 và 6789)?

Ceph có **hai đời "ngôn ngữ"** để các máy nói chuyện với nhau:

* **Đời mới (v2), cổng 3300.** Có từ năm 2019, an toàn hơn, có thể mã hóa dữ liệu trên đường đi.
* **Đời cũ (v1), cổng 6789.** Giữ lại để các máy và chương trình đời cũ vẫn nói chuyện được.

MON mở **cả hai cửa**, ai biết ngôn ngữ nào thì vào cửa đó. Giống một cửa hàng vừa mở cửa mới vừa giữ cửa cũ, để khách quen đi lối cũ vẫn vào được. Trong lab, máy chủ Kali đi **cửa mới 3300**: lúc map ổ đĩa, lệnh `ss -tn` trên Kali cho thấy kết nối tới `192.168.122.11:3300`.

### Vì sao OSD, MDS, MGR dùng chung một dải cổng 6800–7568?

**MON có cổng cố định**, vì MON là **điểm hẹn đầu tiên**: ai muốn vào cụm cũng phải biết trước địa chỉ MON để hỏi đường. Giống quầy lễ tân của khách sạn, ai cũng biết quầy ở đâu.

**OSD, MDS, MGR thì không cần cổng cố định:**

1. Khi mới chạy, mỗi phần mềm **tự chọn một cổng còn trống** trong dải 6800–7568.
2. Nó báo với MON: "tôi đang ở cổng này".
3. MON ghi vào sơ đồ cụm.
4. Ai cần tìm phần mềm đó thì hỏi MON là biết nó ở cổng nào.

Giống khách thuê phòng: lễ tân xếp cho khách một phòng còn trống trong dãy phòng 6800–7568, ai cần tìm khách thì hỏi lễ tân.

Vì sao cần cả một dải rộng: một máy có thể chạy **nhiều phần mềm cùng lúc** (ceph1 chạy cả OSD, MDS và MGR), và mỗi phần mềm lại dùng **vài cổng**. Ví dụ OSD trên ceph3 dùng các cổng 6800, 6801, 6802, 6803: một phần cho client nói chuyện, một phần cho các OSD nói chuyện với nhau, có cả đời mới lẫn đời cũ. Dải 6800–7568 có 769 cổng, dư chỗ cho tất cả.

### Tóm lại

Một laptop chạy 4 máy ảo. Cả 4 cắm chung vào một mạng ảo, mỗi máy có một địa chỉ cố định và mở các cổng cho phần mềm Ceph nó đang chạy. MON đứng ở cửa cố định để mọi người tìm tới; các phần mềm còn lại tự chọn cửa trống trong một dãy rồi báo lại cho MON.

> Nguồn: [`kiem-chung.md`](kiem-chung.md) B5 (MON 3300, 6789), B6 (dải 6800–7568, mã nguồn `ms_bind_port_max`), mục 7.1–7.2 (`ss -tn`, `ceph mon dump`, `ceph osd dump` [đã chạy 16/12]); MAC và IP cố định: runbook 02.

## Hình 09: Phần mềm nào chạy ở máy nào

Hình: [`diagrams/09-deployment.png`](../diagrams/09-deployment.png). Duyệt 18/12.

### Hình này trả lời câu hỏi gì?

Hình 08 cho biết có những máy nào. Hình 09 trả lời hai câu: **trên mỗi máy đang chạy những phần mềm nào**, và **vì sao lại chia như vậy**.

### Nhìn tổng quan

* **Ô xanh lá trên cùng:** máy chủ Kali, nơi chạy các công cụ của người dùng.
* **4 cột tím:** 4 máy ảo ceph1 đến ceph4, mỗi cột là một máy, dưới tên máy là địa chỉ IP. Đọc **từ trái sang phải** để so sánh các máy; đọc **từ trên xuống** trong mỗi cột để biết máy đó chạy gì.
* **Ô xanh dương dưới cùng:** pool, tức các khu chứa dữ liệu, trải trên cả 4 máy.

Màu các ô giữ như các hình trước: **xanh dương** là phần mềm lõi Ceph (MON, MGR, MDS, OSD); **cam** là người phiên dịch (RGW, Samba); **xanh lá** là công cụ của người dùng hoặc của quản trị viên.

### Trên cùng: công cụ trên máy chủ Kali

Đây là các công cụ nhóm dùng trong demo:

* `aws cli`, `rclone`, `boto3`: các chương trình làm việc với kho S3.
* `smbclient`: mở thư mục chia sẻ.
* Ổ `/dev/rbd0`: ổ đĩa mượn từ Ceph.
* Trình duyệt: mở trang quản lý.

### Mỗi máy chạy gì

Hai từ cần biết trước:

* **Active:** bản đang làm việc.
* **Standby:** bản dự bị, ngồi chờ. Bản đang làm gặp sự cố thì bản dự bị lên thay, nên hệ thống không bị ngừng.

| Máy | Phần mềm đang chạy |
|---|---|
| **ceph1** | MON (người giữ sơ đồ kho); MGR active (phòng quản lý, có dashboard cổng 8443); RGW (người phiên dịch S3, cổng 80); MDS standby (người giữ sổ mục lục, bản dự bị); OSD.0 (kệ chứa số 0); chỗ gõ lệnh quản trị (`cephadm shell`) |
| **ceph2** | MON; MGR standby; Samba (người phiên dịch SMB, cổng 445); MDS active; OSD.1 |
| **ceph3** | MON; OSD.2 |
| **ceph4** | OSD.3 |

### Vì sao bố trí như vậy?

**Ý chung:** cả cụm chạy trên một laptop, RAM có hạn, nên không thể bật mọi phần mềm trên mọi máy. Nhóm theo ba nguyên tắc:

1. Mỗi phần mềm quan trọng có **đủ số bản để chịu được một máy hỏng**.
2. Các bản đó **nằm ở các máy khác nhau**.
3. Máy nào làm nhiều việc thì **được cấp nhiều RAM hơn**: ceph1 nhiều nhất, ceph4 ít nhất.

Từng phần mềm được đặt như sau:

1. **MON: 3 cái, ở ceph1, ceph2, ceph3.**
   * Các MON phải **đồng ý theo đa số** về sơ đồ kho. Có 3 MON thì hỏng 1 máy vẫn còn 2 trên 3, đủ đa số.
   * **ceph4 không có MON:** 4 MON thì phải có 3 đồng ý mới đủ đa số, nên cũng chỉ chịu được mất 1 MON như khi có 3 MON, mà lại tốn thêm RAM. Vì vậy giữ số lẻ là 3.
   * Ceph mặc định tự thêm MON lên máy mới, nên nhóm phải "ghim" MON vào đúng 3 máy này.
2. **MGR: active ở ceph1, standby ở ceph2.**
   * 2 bản để một bản hỏng thì bản kia lên thay.
   * ceph1 là máy dựng cụm đầu tiên, nên MGR đầu tiên chạy ở đó. Các lệnh quản trị cũng gõ ở ceph1.
3. **Hai người phiên dịch ở hai máy khác nhau: RGW ở ceph1, Samba ở ceph2.**
   * Một máy hỏng thì chỉ mất **một** dịch vụ: tắt ceph1 thì mất kho S3, tắt ceph2 thì mất thư mục chia sẻ. Không bao giờ mất cả hai cùng lúc.
   * Việc cũng được chia ra, một máy không phải gánh hết.
4. **MDS: 2 bản, ở ceph1 và ceph2.**
   * Ceph muốn thư mục chia sẻ luôn có **một MDS dự bị**. Thiếu dự bị thì Ceph báo cảnh báo, và cụm không ở trạng thái "khỏe" (HEALTH_OK).
   * MDS active đặt ở ceph2, để ceph1 (đã có MGR active và RGW) đỡ phải gánh thêm. ceph2 cũng là nơi có Samba, phần mềm dùng MDS nhiều nhất. *(Lý do này là suy luận, chưa có trong tài liệu nhóm. Cần nhóm xác nhận.)*
5. **ceph3 chỉ có MON và OSD, nên là "máy an toàn để tắt" khi demo UC5.** Tắt ceph3 thì thấy được cả hai ý cùng lúc: mất 1 trong 3 MON vẫn đủ đa số, và mất 1 kệ OSD vẫn đọc được file. Đồng thời không mất dịch vụ nào, vì RGW và Samba nằm ở máy khác.
6. **ceph4 chỉ có OSD.** Đây là máy nhóm thêm vào ở UC5, để cho thấy cụm lớn thêm bằng cách gắn thêm kệ chứa. Chỉ cần OSD là đủ, nên ceph4 được ít RAM nhất.
7. **Mỗi máy một OSD.** Dữ liệu được rải đều trên các máy, nên một máy hỏng vẫn còn đủ bản sao hoặc đủ mảnh để đọc.

### Dưới cùng: pool, khu chứa dữ liệu chung

Dữ liệu không nằm trên riêng máy nào. Nó được rải trên các kệ OSD của cả 4 máy.

* Dữ liệu của kho S3 dùng cách **chia mảnh EC 2+1**, như ở hình 06.
* Các pool khác (sổ mục lục và nội dung thư mục chia sẻ, ổ đĩa của Kali) giữ **3 bản sao**, như ở hình 04.

### Tóm lại

Mỗi máy chạy một phần việc: ceph1 và ceph2 gánh nhiều nhất, và hai người phiên dịch nằm ở hai máy này; ceph3 giữ thêm một MON và là máy để tắt khi demo; ceph4 chỉ chứa dữ liệu. Dữ liệu rải đều trên cả 4 máy. Bố trí như vậy để **hỏng bất kỳ một máy nào, cụm vẫn chạy**, đồng thời vừa với RAM của một laptop.

> Nguồn: placement ở runbook 03 mục 3.5 (MON, MGR), runbook 04 mục 4.1 (MDS), 4.2 (Samba), 4.4 (RGW); `tai-lieu-nhom.md` T5 (Deployment), câu hỏi vấn đáp 45 (ceph4 không có MON), UC5 (vì sao tắt ceph3); gotcha F3 (MDS dự bị). **Cần kiểm lúc chụp slide:** MGR active, MDS active đang ở máy nào (`ceph mgr stat`, `ceph fs status`, chạy trên ceph1 trong `cephadm shell`).
