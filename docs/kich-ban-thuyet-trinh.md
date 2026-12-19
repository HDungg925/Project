# Kịch bản thuyết trình theo từng slide

> Phiên F, 19/12/2026. Đi kèm `slides/NT132-Nhom7-Slide.pptx` (dựng từ `slides/src/build.py`). Dũng yêu cầu viết ở Phiên F. **Một người nói cả bài** (thầy dặn, 19/12), cũng là người bấm slide; Phiên G dùng file này để tập.
> Người nghe là **các bạn trong lớp, chưa học đề tài**. Không đọc chữ trên slide: slide chỉ có ý chính, lời nói giải thích "nghĩa là gì" và "vì sao".
> Ký hiệu: **[bấm]** = bấm một lần cho hình tiếp theo hiện ra. Slide video tự chạy khi vừa chuyển tới; video không có tiếng, người nói nói kèm. Hết video thì **[bấm]** cho dòng kết quả hiện ra.
> Số liệu lấy từ lần quay 18/12 (`docs/demo-ket-qua.md` mục 4). Lệnh của từng UC: `docs/huong-dan-demo.md` mục 6.

## Thời lượng

Mục tiêu **≤ 27 phút**, chừa khoảng 3 phút cho chuyển slide và vấp.

| Phần | Slide | Nói | Video | Cộng |
|---|---|---|---|---|
| Mở đầu | 1–2 | 0:35 | | 0:35 |
| I. Giới thiệu | 3–6 | 2:20 | | 2:20 |
| II. Ba kiểu lưu trữ và Ceph | 7–13 | 5:05 | | 5:05 |
| III. Kiến trúc | 14–18 | 2:15 | | 2:15 |
| IV. Use case và demo | 19–35 | 5:00 | 10:39 | 15:39 |
| V. Kết luận | 36–39 | 1:15 | | 1:15 |
| **Tổng** | | **16:30** | **10:39** | **khoảng 27:10** |

Nếu tập thấy lố giờ: rút slide 13 (Ceph giữ dữ liệu an toàn) còn ý "3 bản sao tốn 3 lần, chia mảnh tốn 1,5 lần", và rút slide 27 (UC4 alice-ro) còn một câu, vì video UC4 cho thấy lại đúng ý đó.

Slide 40 trở đi là **phụ lục**: không trình bày, chỉ mở khi được hỏi.

---

## Mở đầu

### Slide 1: Bìa (20 giây)

Chào thầy và các bạn. Nhóm 7 trình bày đề tài "Xây dựng dịch vụ lưu trữ và cổng lưu trữ trên một cụm Ceph". Nói gọn: nhóm dựng **một** hệ thống lưu trữ phục vụ được **ba kiểu dữ liệu** khác nhau, và cho xem nó chạy thật.

### Slide 2: Nội dung (15 giây)

Bài có 5 phần. Đầu tiên là bài toán. Tiếp theo giải thích ba kiểu lưu trữ từ đầu, cho bạn nào chưa học cũng theo được. Sau đó là kiến trúc của hệ thống. Rồi tới 6 use case, mỗi use case có video chạy thật. Cuối cùng là kết luận.

---

## I. Giới thiệu

### Slide 3: Mục lớn I (5 giây)

Phần một: bài toán nhóm giải.

### Slide 4: Bối cảnh và phạm vi (55 giây)

Hãy hình dung một công ty khoảng 50 người. Đây là công ty nhóm **giả định** để có ví dụ cụ thể.

**[bấm]** Phòng kế toán cần một thư mục dùng chung để cùng mở báo cáo.
**[bấm]** Máy chủ phần mềm thì cần thêm ổ cứng, nhưng máy đã hết khe cắm.
**[bấm]** Trang web bán hàng cần chỗ cất hàng nghìn ảnh sản phẩm.

**[bấm]** Nếu mỗi nhu cầu mua một thiết bị riêng, công ty có ba hệ thống phải lo riêng. Một máy hỏng là mất truy cập. Kho dùng chung lại dễ bị cấp quyền quá rộng, hoặc một người chiếm hết chỗ.

**[bấm]** Phạm vi của nhóm: một cụm Ceph gồm 4 máy ảo chạy trên một laptop, làm cả ba kiểu, có phân quyền, giới hạn, thêm máy và tắt máy. Nhóm **không** làm TrueNAS và MinIO của đề gốc, vì thầy cho đổi sang Ceph. Nhóm cũng không làm gateway iSCSI và quyền theo nhóm người.

**[bấm]** Vậy công ty cần một nền tảng phục vụ được cả ba nhu cầu.

### Slide 5: Mục tiêu (40 giây)

Từ ba vấn đề đó, nhóm đặt ba mục tiêu. Mỗi mục tiêu giải một vấn đề.

**[bấm]** Mục tiêu thứ nhất: một nền tảng Ceph cho cả ổ đĩa, thư mục chung và kho ảnh.
**[bấm]** Mục tiêu thứ hai: hỏng một máy không mất dữ liệu, và thêm máy thì không phải tắt hệ thống.
**[bấm]** Mục tiêu thứ ba: kiểm soát được ai làm gì, và mỗi người dùng được bao nhiêu.

**[bấm]** Tóm lại là một nền tảng chung, bền khi có sự cố, an toàn khi nhiều người cùng dùng.

### Slide 6: Lợi ích (40 giây)

Làm xong thì công ty được gì?

**[bấm]** Thứ nhất, giảm rủi ro mất dữ liệu. Hỏng một máy vẫn đọc ghi được. Cách chia mảnh của Ceph chỉ tốn 1,5 lần chỗ, thay vì 3 lần nếu giữ 3 bản sao. Use case UC5b sẽ chứng minh.
**[bấm]** Thứ hai, một nền tảng dùng cho mọi kiểu dữ liệu, và thêm máy là thêm chỗ: UC1, UC2, UC3, UC5a.
**[bấm]** Thứ ba, kiểm soát truy cập và tài nguyên: UC4 và UC6.

**[bấm]** Lợi ích nào cũng có use case chạy thật, các bạn sẽ thấy ở phần bốn.

---

## II. Ba kiểu lưu trữ và Ceph

### Slide 7: Mục lớn II (5 giây)

Trước khi nói về Ceph, mình cần hiểu ba kiểu lưu trữ: block, file, object.

### Slide 8: Block (60 giây)

**[bấm]** Quay lại cái máy chủ hết khe cắm ổ.
**[bấm]** Cách làm truyền thống: công ty mua một tủ đĩa, gọi là SAN. Đó là một cái tủ chứa hàng trăm ổ cứng.
**[bấm]** Người quản trị cắt ra một phần, ví dụ 5 TB.
**[bấm]** Rồi nối phần đó sang máy chủ bằng cáp riêng (FC) hoặc qua mạng (iSCSI).
**[bấm]** Máy chủ thấy như vừa được cắm thêm một ổ cứng **trống** 5 TB. Nó tự định dạng rồi dùng như ổ của chính mình.

Vì sao gọi là block, tức là "khối"? Vì tủ đĩa chỉ đưa ra các khối dữ liệu trống. Nó không biết bên trong là file gì.

**[bấm]** Block: kho chỉ đưa một ổ trống, máy dùng tự lo phần file.

### Slide 9: File (50 giây)

**[bấm]** Văn phòng nào cũng có một tủ hồ sơ chung: có ngăn, trong ngăn có bìa, trong bìa có từng tờ giấy.
**[bấm]** Máy tính cũng vậy. Cái tủ là máy chủ file, ngăn và bìa là thư mục, tờ giấy là file.
**[bấm]** Nhân viên nào cũng thấy thêm một ổ chung, ví dụ ổ Z. Máy của họ nói chuyện với máy chủ file bằng SMB, cách Windows chia sẻ thư mục.
**[bấm]** Muốn lấy một file thì đi lần lượt từng thư mục: ổ Z, rồi "Ke toan", rồi "2026", rồi mới tới file.

**[bấm]** Khác với block: ở đây kho đã sắp sẵn thư mục, người dùng mở ra là dùng, không phải định dạng gì.

### Slide 10: Object (60 giây)

**[bấm]** Đi siêu thị, các bạn gửi túi ở quầy giữ đồ. Túi được treo một cái thẻ ghi thông tin, còn mình nhận một tấm vé có số.
**[bấm]** Trong máy tính, cái túi là dữ liệu, ví dụ một tấm ảnh. Cái thẻ là **metadata**: loại file, ngày tạo, ai tải lên. Số vé là **tên** của object. Gộp cả ba lại thành một **object**.
**[bấm]** Ứng dụng muốn lấy ảnh thì đưa đúng tên, kho trả lại đúng ảnh. Không cần biết ảnh nằm ở kệ nào, cũng không phải đi qua thư mục nào. Cách gửi và lấy này gọi là S3, chạy trên HTTP giống trình duyệt tải trang web.
**[bấm]** Quầy hết chỗ thì kê thêm kệ, tức là thêm máy. Vì vậy kho object lớn được tới hàng PB, tức hàng nghìn TB.

**[bấm]** Object: gọi đúng tên là lấy được.

*Lưu ý khi nói:* đừng nói "object tìm kiếm nhanh hơn file". Nói đúng là "lấy theo tên nhanh, và mở rộng dễ" (`docs/kiem-chung.md` 3.2).

### Slide 11: Ba kiểu, một cụm Ceph (30 giây)

**[bấm]** Block là cho mượn một ổ trống. Nhóm làm ổ đĩa qua mạng, ở UC2.
**[bấm]** File là tủ hồ sơ chung. Nhóm làm thư mục chia sẻ SMB, ở UC1.
**[bấm]** Object là quầy giữ đồ. Nhóm làm kho S3, ở UC3, UC4, UC6.
**[bấm]** Điểm đặc biệt là cả ba chạy trên **cùng một** cụm Ceph.

**[bấm]** Vậy Ceph là gì mà làm được cả ba?

### Slide 12: Ceph là gì (50 giây)

Ceph là phần mềm mã nguồn mở. Nó gom ổ đĩa của nhiều máy bình thường thành một kho chung. Không cần mua tủ đĩa đắt tiền.

**[bấm]** Ở đây có 3 máy, mỗi máy một ổ, gộp lại thành một kho.
**[bấm]** Bên trong Ceph giống một công ty kho hàng.
- OSD là các kệ hàng, nơi thật sự cất dữ liệu. Mỗi ổ có một OSD.
- MON giữ sơ đồ kho, biết kệ nào đang chạy.
- MDS giữ sổ mục lục, nhớ tên file và thư mục. Chỉ kiểu file mới cần.
- MGR là phòng quản lý, có trang web xem tình trạng.
- Samba và RGW là hai người phiên dịch: người dùng nói SMB hay S3, họ dịch sang ngôn ngữ của Ceph.

**[bấm]** Điểm hay nhất: Ceph không tra bảng xem dữ liệu nằm đâu, mà **tính** bằng một công thức tên là CRUSH, từ danh sách máy hiện có. Nhớ ý này, tới UC5 sẽ dùng.

### Slide 13: Ceph giữ dữ liệu an toàn thế nào (50 giây)

Một máy hỏng thì dữ liệu ra sao? Ceph có hai cách.

**[bấm]** Cách một: giữ 3 bản giống hệt nhau trên 3 máy. Mất một máy vẫn còn 2 bản. Nhưng chỉ dùng được một phần ba dung lượng. Nhóm dùng cách này cho thư mục chung và ổ đĩa.

**[bấm]** Cách hai: chia mảnh, gọi là EC 2+1. Dữ liệu cắt thành 2 mảnh A và B, rồi tính thêm mảnh dự phòng P bằng phép XOR. XOR nghĩa là hai bit giống nhau ra 0, khác nhau ra 1.
**[bấm]** Giả sử máy giữ B bị mất.
**[bấm]** Lấy A XOR P là ra lại đúng B: 1010 XOR 1100 bằng 0110.
**[bấm]** Cách này dùng được hai phần ba dung lượng. Nhóm dùng cho kho S3.

**[bấm]** Mất một máy, vẫn còn đủ để ghép lại dữ liệu.

---

## III. Kiến trúc

### Slide 14: Mục lớn III (5 giây)

Phần ba: hệ thống của nhóm nhìn từ bốn góc.

### Slide 15: Business (30 giây)

Góc thứ nhất: hệ thống phục vụ ai, làm được gì. Bên trái là người dùng: nhân viên văn phòng dùng thư mục chung, máy chủ cần ổ đĩa, lập trình viên viết ứng dụng dùng kho S3. Bên phải là quản trị viên, người dựng và trông coi. Ở giữa là các use case, cũng chính là phần demo. Tất cả do một cụm Ceph phục vụ.

### Slide 16: Application (40 giây)

Góc thứ hai: khi người dùng lưu dữ liệu, yêu cầu đi qua phần mềm nào. Màu xanh lá là người gửi, màu cam là người phiên dịch, khung xanh dương là cụm Ceph. Có ba cửa vào:
- Ổ đĩa thì máy Kali đi thẳng, vì Linux có sẵn driver của Ceph: hỏi MON trước, rồi đọc ghi thẳng ở OSD.
- File thì đi qua Samba.
- Object thì đi qua RGW.

Cuối cùng, dữ liệu của cả ba đều về các kệ OSD.

### Slide 17: Integration (20 giây)

Góc thứ ba: mỗi use case là một luồng đi qua client, gateway, rồi lõi Ceph. Ba luồng tiêu biểu là ghi file qua SMB, kho S3 kiểm tra một yêu cầu, và đọc file khi một máy tắt. Mỗi luồng nhóm sẽ giải thích kỹ ở đúng use case của nó, nên giờ chỉ giới thiệu.

### Slide 18: Infrastructure (40 giây)

Góc thứ tư: chạy trên máy nào. Tất cả nằm trong **một** laptop. Phần mềm KVM tạo 4 máy ảo, ceph1 tới ceph4. Bốn máy cắm chung vào một mạng ảo. Mỗi máy có một địa chỉ IP cố định, vì các phần mềm trong cụm phải luôn tìm thấy nhau. MON ngồi ở cổng cố định 3300 để ai cũng biết đường tới hỏi. Các phần mềm khác tự chọn một cổng trống rồi báo cho MON.

---

## IV. Use case và demo

> Mỗi use case gồm 2 phần: **slide cơ chế** (Ceph làm việc này thế nào, và còn làm được gì ngoài phần demo), rồi **slide video**. Lời nói lúc chạy video: xem mục "Lời nói kèm video" ở mỗi UC.

### Slide 19: Mục lớn IV (5 giây)

Phần bốn: 6 use case. Mỗi use case nhóm nói cơ chế trước, rồi chiếu video chạy thật.

### Slide 20: UC1, cơ chế (35 giây)

Câu chuyện: phòng kế toán cần một thư mục chung, mở như ổ Z. Hình này cho thấy chuyện gì xảy ra khi lưu một file. Samba nhận file. Bước một, nó báo MDS ghi **tên file** vào sổ mục lục. Bước hai, nó gửi **nội dung file** thẳng tới kệ OSD, và OSD tự chép thành 3 bản ở 3 máy.

Ngoài phần demo, Ceph còn chia sẻ được cho máy Linux qua NFS, chụp lại trạng thái thư mục (snapshot), và giới hạn dung lượng từng thư mục.

### Slide 21: Demo UC1 (video 64 giây)

*Lời nói kèm video: mục V1 cuối file.*
Hết video **[bấm]**: dung lượng trong Ceph tăng đúng 8 MB, mã md5 trùng, nghĩa là file thật sự nằm trong Ceph và không sai byte nào.

### Slide 22: UC2, cơ chế (40 giây)

Câu chuyện: máy chủ hết khe cắm, cụm Ceph cho mượn một ổ 1 GiB qua mạng.

**[bấm]** Đây là máy chủ Kali. **[bấm]** Đây là cụm Ceph.
**[bấm]** Đầu tiên Kali hỏi MON sơ đồ kho.
**[bấm]** Sau đó Kali tự tính rồi đọc ghi **thẳng** tới các kệ OSD. Tất cả đi qua mạng IP bình thường, bằng ngôn ngữ riêng của Ceph. Không có tủ đĩa, không có máy trung gian.
**[bấm]** Kali thấy thêm một ổ tên `/dev/rbd0`, định dạng rồi dùng như ổ thật.

Ceph còn nới rộng ổ được, chụp snapshot, nhân bản ổ, và làm ổ cho máy ảo.

**[bấm]** Ổ đĩa đi qua mạng IP.

*Nếu thầy hỏi "FC hay iSCSI?":* không phải cả hai. Đây là mạng IP với giao thức riêng của Ceph trên TCP; lệnh `ss` trong video là bằng chứng (`docs/kiem-chung.md` 1.4–1.5).

### Slide 23: Demo UC2 (video 80 giây)

*Lời nói kèm video: mục V2 cuối file.*
Hết video **[bấm]**: ổ dùng như ổ thật, và lệnh `ss` cho thấy Kali nối thẳng tới MON cổng 3300 và OSD cổng 6800. Vậy ổ đĩa đi qua mạng IP.

### Slide 24: UC3, cơ chế (30 giây)

Câu chuyện: trang web, công cụ sao lưu, các đoạn script cùng cất và lấy file ở một kho chung.

**[bấm]** Chương trình nào nói được S3 cũng gửi tới cùng một địa chỉ là RGW, rồi RGW cất vào kho.
**[bấm]** Muốn đưa file cho người không có tài khoản thì tạo một link tạm có hạn. Còn hạn thì tải được, hết hạn là bị từ chối.
**[bấm]** File lớn được chia thành nhiều phần. Phần nào lỗi thì chỉ gửi lại phần đó.

Ceph còn giữ được nhiều phiên bản của một file, tự xóa file cũ theo luật, và khóa file không cho xóa.

**[bấm]** Một kho chung cho mọi chương trình.

### Slide 25: Demo UC3 (video 80 giây)

*Lời nói kèm video: mục V3 cuối file.*
Hết video **[bấm]**.

### Slide 26: UC4 (1), cơ chế phân quyền (45 giây)

Thầy dặn nói cơ chế trước, nên đây là phần cơ chế. Kho S3 dựa vào **luật** (policy) để biết ai được làm gì. Mỗi dòng luật trả lời 4 câu hỏi: **ai**, được **làm gì**, trên **cái gì**, **cho hay cấm**.

Luật dán được ở hai chỗ. Một là dán lên bucket, giống tờ nội quy trên cửa phòng: nhóm dùng cách này. Hai là gắn vào người hoặc **nhóm người**: ai được cho vào nhóm "chỉ đọc" thì tự có quyền của nhóm. Đây chính là cách gom quyền theo vai trò mà thầy hỏi.

Hai luật chung: không ghi "được" là cấm, và dòng cấm mạnh hơn dòng cho phép. Trang quản trị của Ceph còn có sẵn 9 vai trò.

### Slide 27: UC4 (2), alice-ro chỉ được đọc (30 giây)

Áp dụng vào ví dụ: alice-ro muốn tải file lên. Bước một, RGW kiểm chữ ký: đúng là alice. Bước hai, RGW đọc luật: luật chỉ cho alice xem và tải về, không có dòng cho tải lên, nên trả 403. Điều cần nhớ: **đúng người** chưa chắc **được làm**.

### Slide 28: Demo UC4 (video 76 giây)

*Lời nói kèm video: mục V4 cuối file.*
Hết video **[bấm]**.

### Slide 29: UC5a, thêm node (35 giây)

UC5 là chuyện cụm **thay đổi số máy**. Nhớ lại ý ở slide Ceph là gì: Ceph **tính** chỗ đặt dữ liệu từ danh sách máy. Danh sách đổi thì Ceph tự tính lại, không ai phải sửa tay.

**[bấm]** Lúc đầu có 3 máy, dữ liệu rải đều.
**[bấm]** Kho sắp đầy, nhóm gắn thêm ceph4 khi cụm vẫn đang chạy.
**[bấm]** Ceph tự tính lại và dời một phần dữ liệu sang máy mới.
**[bấm]** Dung lượng thô của các ổ từ 45 lên 60 GiB.

Ceph còn gỡ máy có kế hoạch được, và thêm nhiều máy cùng lúc.

**[bấm]** Thêm máy là thêm chỗ, không phải dừng.

### Slide 30: Demo UC5a (video 106 giây)

*Lời nói kèm video: mục V5a cuối file.*
Hết video **[bấm]**.

### Slide 31: UC5b, tắt node (35 giây)

Bây giờ là chiều ngược lại: một máy mất điện đột ngột. Nhóm tắt ngang ceph3. Theo hình: aws cli xin file, RGW hỏi OSD chính. OSD chính có 1 mảnh, lấy thêm 1 mảnh ở máy còn chạy, có đủ 2 trong 3 mảnh thì ghép lại được file, giống phép XOR lúc nãy.

**[bấm]** Tắt ngang ceph3. **[bấm]** Vẫn đọc, ghi được. **[bấm]** Bật ceph3 lại thì Ceph tự đồng bộ phần còn thiếu.

Nếu máy tắt quá 10 phút, Ceph còn tự dựng lại mảnh thiếu ở máy khác.

**[bấm]** Mất một máy, còn 2 trong 3 mảnh, đủ ghép lại file.

*Không nói* "UC5b được là nhờ có ceph4". Chia mảnh 2+1 với 3 máy, mất 1 máy vẫn chạy.

### Slide 32: Demo UC5b (video 86 giây)

*Lời nói kèm video: mục V5b cuối file.*
Hết video **[bấm]**.

### Slide 33: UC6, ngưỡng và giới hạn (40 giây)

Kho dùng chung giống gói cước điện thoại: mỗi người có một mức, và cả kho không được tràn.

**[bấm]** Quota: được cất bao nhiêu. Trong lab, mỗi bucket tối đa 3 object, cái thứ tư bị từ chối.
**[bấm]** Rate limit: được ghi nhanh cỡ nào. 5 lần mỗi phút, từ lần thứ sáu phải chờ.
**[bấm]** Cả cụm: tới 85 % thì cảnh báo, 90 % thì ngừng dời dữ liệu tới, 95 % thì chặn ghi để giữ an toàn dữ liệu.

Ceph còn đặt quota theo dung lượng, cho cả user lẫn bucket, và giới hạn cả đọc lẫn ghi.

**[bấm]** Giới hạn từng người, và cả cụm tự chặn ghi khi sắp đầy.

### Slide 34: Demo UC6 (1) quota và rate limit (video 51 giây)

*Lời nói kèm video: mục V6 cuối file.*
Hết video **[bấm]**.

### Slide 35: Demo UC6 (2) cụm đầy (video 96 giây)

*Lời nói kèm video: mục V6b cuối file.*
Hết video **[bấm]**.

---

## V. Kết luận

### Slide 36: Mục lớn V (5 giây)

Phần cuối: kết luận.

### Slide 37: Kết quả so với mục tiêu (30 giây)

Quay lại ba mục tiêu lúc đầu. Mục tiêu thứ nhất: thư mục chung, ổ đĩa và kho S3 cùng chạy trên một cụm, file đi qua đều nguyên vẹn. Mục tiêu thứ hai: thêm máy mất 88 giây và không dừng; tắt một máy, file vẫn nguyên. Mục tiêu thứ ba: alice chỉ đọc được, ghi bị chặn; quota, rate limit, cụm đầy đều chặn đúng. Cả ba mục tiêu đều có use case chạy thật.

### Slide 38: Giới hạn và hướng phát triển (30 giây)

Nhóm nói thẳng giới hạn. Cả cụm nằm trên một laptop, nên laptop hỏng là hỏng hết. Chia mảnh 2+1 chỉ chịu mất một máy. Kho S3 chưa mã hóa đường truyền. Nhóm chưa làm quyền theo nhóm người, iSCSI và NVMe-oF. Hướng phát triển: chạy trên nhiều máy thật, bật HTTPS, phân quyền theo nhóm, giám sát bằng Prometheus và Grafana.

### Slide 39: Cảm ơn (10 giây)

Cảm ơn thầy và các bạn đã lắng nghe. Nhóm sẵn sàng nhận câu hỏi.

---

## Phụ lục (slide 40–52, chỉ mở khi được hỏi)

| Slide | Mở khi bị hỏi |
|---|---|
| 41 Deployment (hình 09) | "Phần mềm nào chạy ở máy nào?", "Vì sao ceph4 không có MON?" (`docs/giai-thich-so-do.md` hình 09) |
| 42–49 | Ảnh kết quả từng UC, nếu cần chỉ lại một con số |
| 51–52 A11, A12 Trang Roles của dashboard | "Có bao nhiêu role, bao nhiêu quyền?": dashboard có 9 role sẵn; role administrator có 19 nhóm chức năng × 4 quyền (`docs/demo-ket-qua.md` mục 5) |
| 48 Thử `min_size 3` | "Vì sao min_size là 2?": đòi đủ 3 mảnh thì mất 1 máy là ngừng phục vụ |

Câu hỏi thầy có thể hỏi và cách trả lời ngắn: bộ vấn đáp [`on-van-dap.md`](on-van-dap.md) (Phiên G), `docs/huong-dan-demo.md` mục 8, `docs/kiem-chung.md` 1.5, 2.6, 3.3. Câu không được nói: `docs/huong-dan-demo.md` mục 9.

---

## Lời nói kèm video

> Phiên Demo soạn theo đúng cảnh trong video (19/12), Phiên F ghép vào. Mốc của UC5a, UC5b đã quy theo thời gian của video trong slide. Chú thích trên màn hình nói "cái gì"; lời nói giải thích "vì sao" và "nghĩa là gì". Nói khoảng 2–3 chữ mỗi giây; mốc dưới 5 giây có thể im lặng cho người xem đọc. Mục **Dễ nói sai** cuối mỗi video là câu không được nói hoặc chỗ thầy hay hỏi.
> Hôm báo cáo chỉ chiếu video, không chạy lab (Phiên G chốt 19/12), nên các ghi chú "nếu chạy trực tiếp" chỉ để hiểu khi bị hỏi.

### V1. UC1: File (64 s)

| Mốc | Lời nói |
|---|---|
| 0:00–0:03 | (thẻ tiêu đề) Ca đầu tiên là lưu trữ dạng file, giống ổ mạng chung của một phòng ban. |
| 0:03–0:13 | Ceph có một thành phần tên MDS, giữ "mục lục" của hệ thống file: tên file, thư mục, quyền. Có một MDS chính và một MDS dự phòng, MDS chính hỏng thì MDS dự phòng lên thay. |
| 0:13–0:20 | Trước khi chép, nhóm ghi lại dung lượng pool dữ liệu để lát nữa so sánh. Hiện pool gần như trống. |
| 0:20–0:28 | Máy Windows hay Kali không nói chuyện trực tiếp với Ceph. ceph2 chạy Samba làm "cửa", chia sẻ thư mục bằng giao thức SMB quen thuộc. Dòng báo lỗi SMB1 chỉ có nghĩa là bản giao thức cũ, kém an toàn, đã bị tắt. |
| 0:28–0:37 | Người dùng chép file như chép vào ổ mạng, không cần biết phía sau là Ceph. |
| 0:37–0:44 | Giờ tải ngược file về với tên khác, để so sánh với bản gốc. |
| 0:44–0:52 | md5 là "dấu vân tay" của file. Hai dấu vân tay giống nhau nghĩa là không sai một byte nào. |
| 0:52–1:04 | Đặt hai lần đo cạnh nhau: pool tăng đúng khoảng 8 MB. Vậy file thật sự nằm trong cụm Ceph, Samba chỉ là cửa vào. |

**Dễ nói sai**
- Dòng "SMB1" không phải lỗi của demo. Không nói "bị lỗi nhưng vẫn chạy".
- Không nói "MDS chính luôn ở ceph2". MDS chính đổi theo từng lần khởi động: trong video là ceph1, lúc kiểm 18/12 trước đó là ceph2.
- Kali không gắn CephFS trực tiếp. Kali nói SMB với Samba trên ceph2, rồi Samba ghi vào CephFS.


### V2. UC2: Block (80 s)

| Mốc | Lời nói |
|---|---|
| 0:00–0:03 | (thẻ tiêu đề) Ca thứ hai là ổ đĩa ảo, dạng block. |
| 0:03–0:10 | Ổ đĩa này không nằm trên một máy nào cả. Ceph cắt nó thành nhiều mảnh nhỏ rải trên các máy trong cụm. |
| 0:10–0:16 | Kali dùng một tài khoản riêng chỉ được đụng vào pool rbd. Nếu tài khoản này bị lộ thì các dữ liệu khác vẫn an toàn. |
| 0:16–0:29 | Gắn xong, Kali thấy một ổ mới tên rbd0. Hệ điều hành coi nó như một ổ cứng cắm thêm, không biết nó nằm trên mạng. |
| 0:29–0:38 | Vì là ổ trống, ta tự định dạng ext4 như một ổ mới mua về, rồi chép file vào. Lệnh sync đẩy hết dữ liệu xuống ổ thay vì để trong bộ nhớ đệm. |
| 0:38–0:46 | Dấu vân tay md5 trùng nhau: dữ liệu ghi vào ổ không bị sai. |
| 0:46–0:53 | Ổ 1 GiB nhưng chỉ còn khoảng 974 MB dùng được, vì ext4 giữ một phần để quản lý. |
| 0:53–1:02 | Ổ này nối qua mạng IP bình thường. Kali nói chuyện trực tiếp với MON để lấy bản đồ cụm, rồi đọc ghi thẳng vào các OSD. |
| 1:02–1:11 | Trên ceph1, pool rbd giờ có khoảng 9 MiB: dữ liệu của ổ thật sự nằm trong Ceph. |
| 1:11–1:20 | Dùng xong thì gỡ ổ ra, giống rút ổ USB an toàn. |

**Dễ nói sai**
- Không nói "qua iSCSI". Kali dùng trình điều khiển RBD có sẵn trong nhân Linux.
- Không giải thích 8.9 MiB là "8 MB nhân 3 bản sao". Cột đó là dữ liệu đã lưu, phần dư so với 8 MB là dữ liệu quản lý của ext4 [dự kiến, chưa đo riêng]. Nếu bị hỏi, nói "hơi lớn hơn file vì có thêm phần quản lý của ext4".
- Không nói Kali "đi qua MON để ghi dữ liệu". MON chỉ đưa bản đồ, dữ liệu đi thẳng tới OSD.


### V3. UC3: Object (80 s)

| Mốc | Lời nói |
|---|---|
| 0:00–0:03 | (thẻ tiêu đề) Ca thứ ba là lưu trữ object qua giao thức S3, kiểu Amazon S3 nhưng chạy trên cụm của mình. |
| 0:03–0:09 | RGW là "cổng" nói giao thức S3. Mọi chương trình biết S3 đều dùng được Ceph mà không cần sửa. |
| 0:09–0:16 | Bucket giống một thùng chứa. Mỗi file bỏ vào là một object, có tên và dữ liệu, không có cây thư mục. |
| 0:16–0:30 | Chương trình thứ nhất là aws cli, công cụ của Amazon, tải file lên. Liệt kê lại thấy object 8 MB. |
| 0:30–0:38 | Chương trình thứ hai là rclone, của một nhóm khác, trỏ cùng địa chỉ và thấy đúng object đó. Đó là lợi ích của chuẩn chung. |
| 0:38–0:45 | Link tải tạm có chữ ký và hạn dùng, ở đây là 60 giây. Phần chữ ký được che vì ai có nó là tải được. |
| 0:45–0:52 | Người không có tài khoản vẫn tải được bằng link, trả về HTTP 200. Dùng khi muốn gửi file cho người ngoài mà không đưa mật khẩu. |
| 0:52–0:59 | File lớn thì chia thành nhiều phần, gọi là multipart. Mạng chập chờn thì chỉ gửi lại phần lỗi, không phải gửi lại cả 100 MB. |
| 0:59–1:07 | Bằng chứng: mã ETag có đuôi trừ 13, nghĩa là file được ghép từ 13 phần. 100 chia 8 là 12 phần rưỡi, làm tròn lên 13. |
| 1:07–1:20 | Hết 60 giây, cùng link đó bị từ chối, HTTP 403. Link tạm tự hết hiệu lực, không cần ai thu hồi. |

**Dễ nói sai**
- Mốc 8 MB là mặc định của aws cli (tự chia khi file lớn hơn 8 MB, mỗi phần 8 MB), không phải giới hạn của Ceph hay S3.
- Không gọi link tạm là "link công khai". Link có chữ ký và hết hạn.
- 403 sau 60 giây là kết quả mong đợi, không phải lỗi.


### V4. UC4: Phân quyền (76 s)

| Mốc | Lời nói |
|---|---|
| 0:00–0:03 | (thẻ tiêu đề) Ca thứ tư: ai được làm gì trên bucket. |
| 0:03–0:10 | alice-ro là một người dùng khác, không phải chủ bucket. Ví dụ: một bạn chỉ cần xem tài liệu. |
| 0:10–0:18 | Chưa có luật gì thì alice-ro bị từ chối. Ceph theo nguyên tắc mặc định là cấm, ai cần gì thì cấp đúng cái đó. |
| 0:18–0:31 | Luật viết bằng JSON, theo chuẩn của Amazon S3. Mỗi luật trả lời ba câu: ai, được làm gì, trên cái gì. |
| 0:31–0:38 | Chỉ chủ bucket mới được gắn luật lên bucket của mình. |
| 0:38–0:49 | Cùng một lệnh, trước khi có luật thì bị từ chối, sau khi có luật thì liệt kê được. Luật có tác dụng ngay. |
| 0:49–0:55 | Tải về cũng được, vì "đọc" nằm trong luật. |
| 0:55–1:04 | Ghi thì bị từ chối, vì luật chỉ cho đọc. Không cho ghi thì alice-ro không thể sửa hay xóa nhầm. |
| 1:04–1:16 | Chủ bucket ghi được. Lý do: người tạo bucket mặc định có toàn quyền trên bucket của mình, còn luật vừa gắn chỉ nói về alice-ro. |

**Dễ nói sai**
- Nếu chạy trực tiếp mà aws cli in "NoneType" hay "None": đó là lỗi hiển thị của aws cli. RGW thật ra trả 403 AccessDenied (đã kiểm bằng `--debug` 18/12). Không nói "lỗi lạ" hay "Ceph bị lỗi". Video dùng hàm `s3try` để in đúng mã HTTP.
- Không nói "luật cấp quyền cho chủ bucket". Chủ bucket có quyền sẵn, không nhờ luật.
- Không nói alice-ro "bị chặn bởi luật" khi ghi. Luật không nhắc tới ghi, nên áp dụng mặc định là cấm.


### V5a. UC5a: Thêm node (106 s)

Mốc theo video slide (= `uc5_final` trừ 3,5 s).

| Mốc | Lời nói |
|---|---|
| 0:00–0:05 | Ca thứ năm là thay đổi số máy khi cụm đang chạy. Phần đầu: thêm một máy mới, ceph4. |
| 0:05–0:18 | Ghi lại dấu vân tay của một file 200 MB rồi tải lên. Cuối phần sau sẽ so lại để chứng minh dữ liệu không mất. |
| 0:18–0:24 | Pool này không chép 3 bản đầy đủ. Ceph cắt dữ liệu thành 2 mảnh và tính thêm 1 mảnh dự phòng, mỗi mảnh đặt ở một máy khác. Mất một máy vẫn ghép lại được từ hai mảnh còn lại. |
| 0:24–0:28 | min_size 2 nghĩa là còn 2 mảnh là vẫn phục vụ đọc và ghi. |
| 0:28–0:37 | Ba mảnh của cùng một phần dữ liệu nằm trên ba OSD khác nhau, tức ba máy khác nhau. |
| 0:37–0:47 | Lúc đầu cụm có 3 máy, tổng dung lượng thô 45 GiB. |
| 0:47–0:56 | Khi ceph4 đã khởi động, chỉ một lệnh trên ceph1 là đưa ceph4 vào cụm. |
| 0:56–1:11 | Ceph tự tìm ổ trống trên ceph4 và tạo một OSD mới trên đó, không cần cài tay. |
| 1:11–1:23 | Sau khoảng một phút, OSD mới chạy và xuất hiện trong cây OSD, dưới tên máy ceph4. |
| 1:23–1:33 | Ceph tự dời một phần dữ liệu sang ổ mới cho đều. Trong lúc dời, cụm vẫn đọc ghi bình thường. Người dùng không phải làm gì. |
| 1:33–1:39 | Giờ dữ liệu chia đều trên 4 OSD. |
| 1:39–1:46 | Thêm một máy là tổng dung lượng thô tăng từ 45 lên 60 GiB, không phải dừng hệ thống. |

**Dễ nói sai**
- 45 và 60 GiB là dung lượng **thô** của các ổ. Với EC 2+1, dùng được khoảng 2/3 con số đó. Không nói "người dùng có thêm 15 GiB".
- Không gọi mảnh dự phòng là "bản sao". EC 2+1 không chép nguyên bản; với m=1, mảnh dự phòng được tính bằng phép XOR (plugin `isa`, kiểm trong mã nguồn v20.2.5).
- Thời gian 52 giây và 88 giây là của lab này, không phải con số cố định của Ceph.


### V5b. UC5b: Tắt node (86 s)

Mốc theo video slide: 0:00–0:57 = `uc5_final` 1:49.6–2:46.6; 0:57–1:26 = `uc5_final` 3:33.1–4:02.1 (đã bỏ đoạn thử min_size 3 và cảnh báo cephadm).

| Mốc | Lời nói |
|---|---|
| 0:00–0:06 | Phần hai: giả lập sự cố. Tắt ngang ceph3 như bị rút điện, không tắt máy đúng cách. |
| 0:06–0:16 | Sau khoảng 30 giây, Ceph phát hiện và báo vàng HEALTH_WARN. Vàng là cảnh báo, không phải hỏng: dữ liệu thiếu một mảnh nhưng vẫn phục vụ. |
| 0:16–0:26 | Ổ trên ceph3 được đánh dấu down, nghĩa là Ceph biết ổ đó không trả lời. |
| 0:26–0:32 | Còn 2 trên 3 MON, vẫn hơn một nửa. Ceph cần quá nửa MON đồng ý, gọi là quorum, để tránh hai nhóm máy cùng tự nhận là cụm. |
| 0:32–0:51 | Tải lại file 200 MB khi thiếu ceph3: dấu vân tay trùng file gốc. Ceph ghép lại dữ liệu từ hai mảnh còn lại. |
| 0:51–0:57 | Không chỉ đọc, ghi file mới cũng vẫn được, vì vẫn còn đủ 2 mảnh theo min_size. |
| 0:57–1:07 | ceph3 mới tắt khoảng 3 phút. Ceph chờ 10 phút mới coi ổ là mất hẳn và chép lại sang chỗ khác. Ta bật ceph3 trước mốc đó. |
| 1:07–1:26 | ceph3 trở lại, Ceph tự chép bù phần dữ liệu ghi trong lúc nó vắng. Mọi PG về active+clean, tức đầy đủ và khỏe. Không ai phải can thiệp. |

**Dễ nói sai**
- Không nói cụm "chịu được lỗi nhờ có ceph4" (Q12, 19/12). Lý do chịu lỗi là EC 2+1 với min_size 2 và còn 2/3 MON; cụm 3 máy cũng chịu được như vậy.
- HEALTH_WARN không phải "cụm hỏng". Chỉ HEALTH_ERR mới là lỗi.
- Mốc 10 phút là cài đặt mặc định `mon_osd_down_out_interval` = 600 giây [docs]. Không nói "Ceph rebuild ngay khi máy tắt".
- Video slide bỏ đoạn thử min_size 3. Nếu thầy hỏi vì sao không để min_size 3: video gốc có thử, đọc file bị treo 25 giây vì PG chỉ còn peered, nên pool EC 2+1 để min_size 2.
- Video slide dừng trước cảnh báo cephadm. Nếu chạy trực tiếp mà còn `CEPHADM_HOST_CHECK_FAILED`: đó là cephadm không SSH được lúc ceph3 tắt, không liên quan dữ liệu; sửa bằng `ceph cephadm check-host ceph3 192.168.122.13` (chạy trên ceph1).


### V6. UC6: Quota và rate limit (51 s)

| Mốc | Lời nói |
|---|---|
| 0:00–0:03 | (thẻ tiêu đề) Ca thứ sáu: mỗi người dùng chỉ được dùng trong mức cho phép. |
| 0:03–0:12 | Quota là hạn mức. Ở đây đặt rất nhỏ, mỗi bucket tối đa 3 object, để thấy kết quả nhanh. Thực tế thường giới hạn theo dung lượng. |
| 0:12–0:18 | Bucket thử đang trống. |
| 0:18–0:26 | Ghi 4 object: ba cái đầu được nhận, cái thứ tư bị từ chối với mã QuotaExceeded. Một người dùng không thể chiếm hết chỗ của người khác. |
| 0:26–0:35 | Rate limit là giới hạn tốc độ: tối đa 5 lần ghi mỗi phút. Quota giới hạn "bao nhiêu", rate limit giới hạn "nhanh tới đâu". |
| 0:35–0:51 | Ghi liên tục 10 lần: 5 lần đầu được, từ lần thứ 6 bị trả 503 SlowDown, tức "chậm lại". Một chương trình chạy lỗi, ghi liên tục, cũng không làm chậm người khác. Sang phút sau thì được ghi lại. |

**Dễ nói sai**
- Hai mã khác nhau: vượt quota là 403 QuotaExceeded, vượt rate limit là 503 SlowDown. Không gộp chung "bị chặn 403".
- Rate limit trong RGW được đếm riêng trên từng tiến trình RGW [docs, cần kiểm lại trang `radosgw-admin ratelimit` bản Tentacle]. Lab chỉ có 1 RGW nên con số đúng như cài. Không nói "giới hạn chung cho cả cụm".


### V6b. UC6: Cụm đầy thì chặn ghi (96 s)

| Mốc | Lời nói |
|---|---|
| 0:00–0:03 | (thẻ tiêu đề) Biến thể của ca sáu: khi cả cụm sắp đầy thì Ceph làm gì. |
| 0:03–0:09 | Mỗi ổ đang dùng chưa tới 1 %. Muốn làm đầy thật 15 GB thì mất nhiều thời gian, nên nhóm làm cách khác. |
| 0:09–0:16 | Ceph có ba mức báo động. 85 % thì cảnh báo, 90 % thì ngừng dời dữ liệu tới ổ đó, 95 % thì chặn ghi. Giống bình xăng có đèn báo trước khi cạn. |
| 0:16–0:29 | Nhóm hạ ba mức này xuống sát mức đang dùng, chỉ trên vài phần mười phần trăm. Như vậy chỉ cần ghi vài file là chạm ngưỡng. |
| 0:29–0:44 | Đặt cạnh nhau: ngưỡng mặc định và ngưỡng đã hạ. Cách Ceph phản ứng giống hệt khi ổ đầy thật. |
| 0:44–1:00 | Ghi liên tiếp các file 200 MB, mỗi file làm mỗi ổ đầy thêm khoảng 0,65 %. |
| 1:00–1:03 | Hai file đầu được nhận. File thứ ba bị từ chối vì cụm đã chạm ngưỡng đầy. |
| 1:03–1:13 | Cụm báo đỏ HEALTH_ERR, OSD_FULL. Ceph thà từ chối ghi còn hơn để ổ đầy tràn, vì ổ đầy hẳn thì có thể hỏng cả dữ liệu cũ. |
| 1:13–1:24 | Trả ba ngưỡng về mặc định. Trên cụm thật, cách xử lý là thêm ổ hoặc xóa bớt dữ liệu. |
| 1:24–1:36 | Đặt cạnh nhau: lúc đầy và sau khi trả ngưỡng. Cụm về xanh HEALTH_OK, không mất dữ liệu nào. |

**Dễ nói sai**
- Ổ không đầy thật. Phải nói rõ là **hạ ngưỡng để mô phỏng**, nếu không người nghe tưởng 15 GB đã đầy.
- Không nói một mã HTTP cụ thể cho file thứ ba bị từ chối: mã chính xác chưa ghi lại [?]. Chỉ nói "bị từ chối".
- Ngưỡng tính theo **ổ đầy nhất** (%USE lớn nhất), không phải trung bình cả cụm. Một ổ chạm full là cả pool bị chặn ghi.
- HEALTH_ERR ở đây là kết quả mong đợi, đúng thiết kế.
