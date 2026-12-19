# Nội dung ch.3-6, tóm tắt, từ viết tắt (Phiên E2-E3, 19/12/2026). Cú pháp như noidung.py.
# Khối thêm: ("img", đường dẫn từ gốc repo, rộng cm, chú thích) ("code", nhiều dòng; dòng đầu ghi nơi chạy).
# Không dùng dấu gạch ngang dài; không ghi nhãn M1/M2/M3 (Dũng chốt 19/12).

TC = "(truy cập 19/12/2026)."
def D(title, path):
    return f'Ceph Project, "{title}," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/{path} {TC}'

REFS = {
 "monsvc": D("MON Service", "cephadm/services/mon/"),
 "hostmgmt": D("Host Management", "cephadm/host-management/"),
 "cephinstall": D("Deploying a New Ceph Cluster", "cephadm/install/"),
 "osdsvc": D("OSD Service", "cephadm/services/osd/"),
 "rgwsvc": D("RGW Service", "cephadm/services/rgw/"),
 "smbsvc": D("SMB Service", "cephadm/services/smb/"),
 "ecprofile": D("Erasure code profiles", "rados/operations/erasure-code-profile/"),
 "isasrc": 'Ceph Project, "src/erasure-code/isa/ErasureCodeIsa.cc," mã nguồn Ceph, tag v20.2.5. [Online]. Available: https://github.com/ceph/ceph/blob/v20.2.5/src/erasure-code/isa/ErasureCodeIsa.cc ' + TC,
 "standby": D("Terminology / Configuring standby metadata daemons", "cephfs/standby/"),
 "mdscache": D("MDS Cache Configuration", "cephfs/cache-configuration/"),
 "hwrec": D("Hardware Recommendations", "start/hardware-recommendations/"),
 "health": D("Health checks", "rados/operations/health-checks/"),
 "pgstates": D("Placement Group States", "rados/operations/pg-states/"),
 "monosd": D("Configuring Monitor/OSD Interaction", "rados/configuration/mon-osd-interaction/"),
 "crushmap": D("CRUSH Maps", "rados/operations/crush-map/"),
 "presign": 'Amazon Web Services, "Sharing objects with presigned URLs," *Amazon S3 User Guide*. [Online]. Available: https://docs.aws.amazon.com/AmazonS3/latest/userguide/ShareObjectPreSignedURL.html ' + TC,
 "mpu": 'Amazon Web Services, "Uploading and copying objects using multipart upload in Amazon S3," *Amazon S3 User Guide*. [Online]. Available: https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html ' + TC,
 "s3err": 'Amazon Web Services, "Error responses," *Amazon S3 API Reference*. [Online]. Available: https://docs.aws.amazon.com/AmazonS3/latest/API/ErrorResponses.html ' + TC,
 "rclone": 'rclone, "Amazon S3 Storage Providers," *rclone Documentation*. [Online]. Available: https://rclone.org/s3/ ' + TC,
 "libvirtnet": 'libvirt Project, "Network XML format," *libvirt Documentation*. [Online]. Available: https://libvirt.org/formatnetwork.html ' + TC,
 "cloudinit": 'Canonical, "cloud-init Documentation." [Online]. Available: https://cloudinit.readthedocs.io/en/latest/ ' + TC,
 "runbook": 'Nhóm 7, "Runbook dựng lab Ceph Tentacle 20.2.5 trên một laptop (bước 01 đến 07)," tài liệu nội bộ đồ án NT132, thư mục runbook/ của kho mã nguồn nhóm, phiên bản 1.2.1, 2026.',
}

C = []
def T(*b): C.append(b)

# ================================================================== CHƯƠNG 3
T("h1", "PHÂN TÍCH KIẾN TRÚC HỆ THỐNG")
T("p", "Chương này phân tích hệ thống mà nhóm xây dựng theo năm góc nhìn kiến trúc. Mỗi góc nhìn trả lời một câu hỏi riêng và được minh họa bằng một hoặc nhiều sơ đồ, như tóm tắt ở Bảng 3.1. Các sơ đồ chỉ thể hiện những thành phần nhóm đã triển khai và kiểm thử trên lab; các thành phần ngoài phạm vi (mục 1.2) không được vẽ. Mục cuối chương trình bày cách nhóm áp dụng các cơ chế bảo mật đã nêu ở mục 1.7 và 2.7.")
T("cap", "Bảng 3.1: Năm góc nhìn kiến trúc và sơ đồ tương ứng")
T("table", [
 ["Góc nhìn", "Câu hỏi trả lời", "Sơ đồ"],
 ["Nghiệp vụ", "Hệ thống phục vụ ai, giúp làm được những việc gì?", "Hình 3.1"],
 ["Ứng dụng", "Yêu cầu của người dùng đi qua những phần mềm nào để tới nơi lưu dữ liệu?", "Hình 3.2"],
 ["Tích hợp", "Bên trong một use case cụ thể, các thành phần trao đổi với nhau theo trình tự nào?", "Hình 3.3 đến Hình 3.6"],
 ["Hạ tầng", "Hệ thống chạy trên máy móc nào, các máy nối mạng với nhau ra sao?", "Hình 3.7"],
 ["Triển khai", "Mỗi máy chạy những tiến trình nào, vì sao bố trí như vậy?", "Hình 3.8"],
], [1800, 5000, 1900])
T("p", "Các sơ đồ dùng chung một bộ ký hiệu. Khối màu xanh lá là máy khách (client), tức người dùng hoặc chương trình gửi yêu cầu; khối màu cam là cổng lưu trữ (gateway); khối màu xanh dương là thành phần lõi của Ceph; khung màu tím là hạ tầng (máy vật lý, máy ảo). Mũi tên đen, nét đậm biểu diễn dữ liệu thật (nội dung tệp, đối tượng); mũi tên xanh xám, nét mảnh biểu diễn thông tin điều khiển hoặc metadata, chẳng hạn hỏi bản đồ cụm hay hỏi vị trí của một tệp trong cây thư mục.")

T("h2", "Kiến trúc nghiệp vụ")
T("p", "Kiến trúc nghiệp vụ mô tả các tác nhân (actor) sử dụng hệ thống và các use case mà hệ thống cung cấp cho họ (Hình 3.1). Toàn bộ use case được phục vụ bởi cùng một nền tảng là một cụm Ceph.")
T("img", "diagrams/02-business.png", 15.5, "Hình 3.1: Kiến trúc nghiệp vụ: các tác nhân và use case của hệ thống")
T("p", "Hệ thống có bốn tác nhân, ứng với các bên liên quan ở Bảng 1.1:")
T("li", "**Người dùng văn phòng** cần một thư mục dùng chung (UC1). Đây là nhu cầu lưu trữ tệp: nhân viên mở thư mục như một ổ mạng trên máy của mình.")
T("li", "**Máy chủ cần ổ đĩa** nhận thêm một ổ đĩa qua mạng khi hết dung lượng (UC2). Đây là nhu cầu lưu trữ khối.")
T("li", "**Lập trình viên**, hay chính xác hơn là các ứng dụng do họ viết, gửi và lấy đối tượng qua giao thức S3 (UC3), được kiểm soát quyền (UC4) và giới hạn mức sử dụng (UC6).")
T("li", "**Quản trị viên lưu trữ** dựng và vận hành hệ thống: tạo thư mục chia sẻ, cấp ổ đĩa, đặt quyền, đặt giới hạn và thay đổi số máy trong cụm. Quản trị viên không tham gia UC3, vì ở UC3 các ứng dụng tự gửi và lấy dữ liệu.")
T("p", "Bảng 3.2 tóm tắt các use case, tác nhân chính và mục tiêu (mục 1.3) mà mỗi use case phục vụ. Use case UC5 “Thay đổi số node” gồm hai phần: UC5a thêm một máy vào cụm và UC5b tắt một máy của cụm. Hai phần có chung cơ chế: Ceph tính vị trí đặt dữ liệu bằng thuật toán CRUSH từ danh sách máy hiện có, nên khi danh sách này thay đổi, cụm tự tính lại mà quản trị viên không phải sửa cấu hình bằng tay (mục 2.3.3).")
T("cap", "Bảng 3.2: Các use case của hệ thống")
T("table", [
 ["Mã", "Tên use case", "Tác nhân chính", "Mục tiêu phục vụ"],
 ["UC1", "Chia sẻ file qua SMB", "Người dùng văn phòng, quản trị viên", "Thứ nhất"],
 ["UC2", "Cấp ổ đĩa qua mạng", "Máy chủ, quản trị viên", "Thứ nhất"],
 ["UC3", "Một kho S3 cho nhiều chương trình", "Ứng dụng của lập trình viên", "Thứ nhất"],
 ["UC4", "Phân quyền truy cập S3", "Ứng dụng, quản trị viên", "Thứ ba"],
 ["UC5a", "Thay đổi số node: thêm node", "Quản trị viên", "Thứ hai"],
 ["UC5b", "Thay đổi số node: tắt node", "Quản trị viên", "Thứ hai"],
 ["UC6", "Ngưỡng và giới hạn", "Ứng dụng, quản trị viên", "Thứ ba"],
], [900, 3300, 2900, 1600])

T("h2", "Kiến trúc ứng dụng")
T("p", "Kiến trúc ứng dụng mô tả các thành phần phần mềm và đường đi của yêu cầu từ máy khách tới nơi lưu dữ liệu (Hình 3.2). Sơ đồ chia thành ba vùng, đọc từ trái sang phải: máy khách, cổng lưu trữ và cụm Ceph.")
T("img", "diagrams/03-application.png", 15.5, "Hình 3.2: Kiến trúc ứng dụng: máy khách, cổng lưu trữ và các thành phần của cụm Ceph")
T("p", "Bên trong cụm có bốn loại tiến trình đã giới thiệu ở Bảng 2.1. Có thể hình dung cụm như một công ty kho hàng: OSD là các kệ hàng, nơi dữ liệu thật sự được cất; MON giữ sơ đồ kho (bản đồ cụm), ai muốn cất hay lấy hàng đều hỏi MON trước; MDS giữ sổ mục lục của hệ thống tệp, tức tên tệp và cây thư mục; MGR là phòng quản lý, cung cấp trang web dashboard để theo dõi toàn cụm. Người dùng thông thường không nói được giao thức riêng của Ceph, vì vậy hệ thống có hai cổng lưu trữ đóng vai trò người phiên dịch: Samba nhận yêu cầu SMB ở cổng 445, RGW nhận yêu cầu S3 ở cổng 80; cả hai dịch yêu cầu sang giao thức của Ceph [@rgw], [@smb].")
T("p", "Từ máy khách tới cụm có bốn đường đi, ứng với ba kiểu lưu trữ và công việc quản trị:")
T("li", "**Lưu trữ khối (UC2):** máy chủ Kali không cần cổng lưu trữ, vì nhân Linux có sẵn trình điều khiển RBD (krbd). Bước 1, máy khách hỏi MON để lấy bản đồ cụm (mũi tên mảnh). Bước 2, máy khách tự tính vị trí dữ liệu và đọc, ghi thẳng tới các OSD qua mạng IP (mũi tên đậm) [@arch], [@rbdko]. Máy Kali thấy một ổ mới `/dev/rbd0` và dùng như ổ cứng gắn trong.")
T("li", "**Lưu trữ tệp (UC1):** máy người dùng gửi yêu cầu SMB tới Samba. Samba hỏi MDS về vị trí của tệp trong cây thư mục (mũi tên mảnh), rồi đọc hoặc ghi nội dung tệp trực tiếp ở các OSD (mũi tên đậm) [@cephfs].")
T("li", "**Lưu trữ đối tượng (UC3 đến UC6):** ứng dụng như aws cli hay rclone gửi yêu cầu S3 qua HTTP tới RGW; RGW xác thực, kiểm tra quyền rồi cất hoặc lấy đối tượng ở OSD [@rgw].")
T("li", "**Quản trị:** quản trị viên mở dashboard của MGR bằng trình duyệt qua HTTPS (cổng 8443), hoặc dùng lệnh `ceph` để gửi lệnh tới MON [@dashboard].")
T("p", "Như vậy hệ thống có ba cửa vào cho ba kiểu dữ liệu: lưu trữ khối đi thẳng nhờ trình điều khiển trong nhân Linux, lưu trữ tệp đi qua Samba, lưu trữ đối tượng đi qua RGW. Dù đi cửa nào, dữ liệu cuối cùng đều được cất ở cùng một nơi là các OSD của RADOS. Đây chính là ý nghĩa của việc dùng một cụm cho cả ba kiểu lưu trữ đã nêu ở mục 2.3.1.")

T("h2", "Kiến trúc tích hợp")
T("p", "Kiến trúc tích hợp phóng to từng đường đi ở Hình 3.2 để thấy trình tự trao đổi giữa các thành phần trong một use case cụ thể. Nhóm chọn ba luồng tiêu biểu, mỗi luồng ứng với một ý quan trọng của đề tài: ghi tệp qua SMB (UC1), kiểm tra quyền một yêu cầu S3 (UC4) và đọc đối tượng khi một máy đã tắt (UC5b).")

T("h3", "Luồng ghi một tệp qua SMB (UC1)")
T("p", "Hình 3.3 mô tả điều xảy ra bên trong cụm khi người dùng lưu tệp `baocao.pdf` vào thư mục chia sẻ. Trong lab, nhóm dùng chương trình `smbclient` trên máy Kali; trên Windows, người dùng làm cùng việc này bằng cách kéo tệp vào ổ mạng.")
T("img", "diagrams/04-luong-uc1-smb.png", 15.5, "Hình 3.3: Luồng ghi một tệp vào thư mục chia sẻ SMB (UC1)")
T("p", "CephFS dùng hai pool: pool metadata `cephfs.cephfs.meta` chứa cây thư mục và thông tin của tệp, pool dữ liệu `cephfs.cephfs.data` chứa nội dung tệp [@cephfs]. Cả hai pool là pool nhân bản với ba bản sao. Sau khi `smbclient` gửi tệp tới Samba (chạy trên ceph2) bằng giao thức SMB, việc ghi gồm hai bước tách riêng:")
T("li", "**Bước 1, ghi metadata:** Samba báo cho MDS có tệp mới trong thư mục. MDS ghi tên tệp, kích thước và quyền truy cập vào nhật ký của mình, và nhật ký này được lưu trong pool metadata, cũng với ba bản sao.")
T("li", "**Bước 2, ghi nội dung:** Samba gửi nội dung tệp thẳng tới OSD, không đi qua MDS. Nội dung tới OSD chính (primary) của placement group tương ứng; OSD chính tự gửi hai bản sao sang hai OSD khác do CRUSH chọn, trên hai máy khác nhau [@arch].")
T("p", "Kết quả là tệp có ba bản, mỗi bản nằm trên một OSD ở một máy khác nhau, còn tên tệp nằm trong metadata do MDS quản lý. Việc tách metadata khỏi dữ liệu giúp MDS không trở thành điểm nghẽn khi truyền tệp lớn: MDS chỉ giữ sổ, không chuyển hàng.")

T("h3", "Cơ chế phân quyền và luồng kiểm tra một yêu cầu S3 (UC4)")
T("p", "Theo góp ý của giảng viên, cơ chế phân quyền được trình bày trước, sau đó mới tới use case. Hình 3.4 tóm tắt cơ chế phân quyền của kho S3 dựa trên mô hình policy của AWS IAM đã trình bày ở mục 2.7.2.")
T("img", "diagrams/07-co-che-phan-quyen.png", 15.5, "Hình 3.4: Cơ chế phân quyền của kho S3 dựa trên policy")
T("p", "Mỗi câu lệnh (statement) trong policy trả lời bốn câu hỏi: **ai** (Principal: một người dùng, hoặc một nhóm người dùng khi policy gắn vào nhóm), **làm gì** (Action, ví dụ `s3:GetObject` để tải đối tượng về, `s3:PutObject` để tải đối tượng lên), **trên tài nguyên nào** (Resource: bucket và các đối tượng trong bucket) và **cho phép hay cấm** (Effect: Allow hoặc Deny). Ghép lại, một câu lệnh có thể đọc như một câu thông thường: “alice-ro được tải đối tượng trong bucket `nhom7-data` về: cho phép”.")
T("p", "Policy có thể gắn vào hai chỗ [@policies]. Thứ nhất, **bucket policy** gắn vào bucket, giống tờ nội quy dán trên cửa một căn phòng; vì dán ở cửa nên phải ghi rõ ai được vào (có trường Principal). Đây là cách nhóm dùng ở UC4 [@bucketpol]. Thứ hai, **policy dựa trên danh tính** gắn vào người dùng hoặc nhóm người dùng, giống thẻ ra vào phát cho từng người; thẻ đã thuộc về người giữ nên không cần trường Principal. Một nhóm người dùng không thể được ghi làm Principal trong policy [@groups], nên muốn phân quyền theo vai trò thì phải gắn policy vào nhóm: tạo nhóm “chỉ đọc”, gắn policy chỉ đọc vào nhóm, rồi thêm người dùng vào nhóm. Với RGW, người dùng và nhóm theo kiểu IAM nằm trong tính năng tài khoản (account) [@account], [@rgwiam]; nhóm trình bày cách này ở mức cơ chế, không triển khai trên lab (mục 1.2). Khi đánh giá một yêu cầu, RGW áp dụng hai luật chung: không có câu lệnh cho phép thì từ chối, và câu lệnh Deny luôn thắng câu lệnh Allow [@evallogic].")
T("p", "Trong lab, bucket `nhom7-data` do người dùng `nhom7-owner` tạo. Nhóm gắn vào bucket policy sau, chỉ cho người dùng `alice-ro` liệt kê và tải đối tượng về:")
T("code", """# Tệp policy-ro.json (gắn bằng aws s3api put-bucket-policy, chạy trên Kali)
{"Version": "2012-10-17",
 "Statement": [{
   "Sid": "ReadOnlyAlice",
   "Effect": "Allow",
   "Principal": {"AWS": ["arn:aws:iam:::user/alice-ro"]},
   "Action": ["s3:GetObject", "s3:ListBucket"],
   "Resource": ["arn:aws:s3:::nhom7-data",
                "arn:aws:s3:::nhom7-data/*"]}]}""")
T("p", "Hình 3.5 mô tả cách RGW xử lý khi `alice-ro` thử tải tệp `nho.txt` lên bucket này (thao tác PUT).")
T("img", "diagrams/05-luong-uc4-phan-quyen.png", 15.5, "Hình 3.5: Luồng RGW kiểm tra một yêu cầu S3 qua hai lớp xác thực và phân quyền (UC4)")
T("li", "**Lớp 1, xác thực (người gửi là ai?):** mỗi yêu cầu S3 kèm một chữ ký được tạo từ khóa bí mật của người dùng theo quy trình SigV4 [@sigv4]. RGW tự tính lại chữ ký và so sánh. Chữ ký sai thì yêu cầu bị từ chối với mã HTTP 403; chữ ký đúng thì RGW xác định được người gửi là `alice-ro`.")
T("li", "**Lớp 2, phân quyền (người đó được làm gì?):** RGW đọc bucket policy của `nhom7-data`. Policy chỉ có câu lệnh cho phép `alice-ro` thực hiện `s3:ListBucket` và `s3:GetObject`; không có câu lệnh nào cho phép `s3:PutObject`. Theo luật mặc định từ chối, RGW trả về `403 AccessDenied` [@s3err]. Nếu `alice-ro` liệt kê hoặc tải đối tượng về thì yêu cầu được phép.")
T("p", "Điểm chính của luồng này là `alice-ro` dùng khóa thật, chữ ký đúng, nhưng vẫn bị từ chối khi ghi: xác thực và phân quyền là hai việc khác nhau, qua được lớp thứ nhất chưa chắc qua được lớp thứ hai. Ngược lại, `nhom7-owner` là chủ bucket nên có toàn quyền trên bucket của mình; bucket policy ở đây chỉ cấp thêm quyền đọc cho `alice-ro` chứ không giới hạn chủ bucket.")

T("h3", "Luồng đọc đối tượng khi một máy đã tắt (UC5b)")
T("p", "Hình 3.6 trả lời câu hỏi: nếu một máy trong cụm mất điện đột ngột, ứng dụng có còn lấy được dữ liệu không? Tình huống trong lab: đối tượng `test200.bin` (200 MB) đã được lưu trong bucket; nhóm tắt ngang máy ceph3 rồi tải lại đối tượng bằng aws cli.")
T("img", "diagrams/06-luong-uc5-chiu-loi.png", 15.5, "Hình 3.6: Luồng đọc một đối tượng khi máy ceph3 đã tắt (UC5b)")
T("p", "Dữ liệu đối tượng của RGW nằm trong pool `default.rgw.buckets.data`, dùng erasure coding với profile `ec21`: k=2, m=1, miền lỗi là host (mục 2.6.2). Profile này dùng plugin `isa` (thư viện ISA-L của Intel), là plugin mặc định của bản Tentacle [@ecprofile], với kỹ thuật `reed_sol_van`. Khi chỉ có một mảnh mã hóa (m = 1), plugin `isa` tính mảnh này bằng phép XOR các mảnh dữ liệu [@isasrc]; vì vậy ví dụ XOR ở Bảng 2.2 đúng với cách lab thực sự tính. Mỗi đối tượng được chia thành hai mảnh dữ liệu và một mảnh mã hóa, đặt trên ba OSD thuộc ba máy khác nhau; còn hai trong ba mảnh là ghép lại được đối tượng, và chi phí lưu trữ chỉ khoảng 1,5 lần kích thước đối tượng.")
T("p", "Trình tự đọc diễn ra như sau. (1) aws cli gửi yêu cầu GET `test200.bin` tới RGW. (2) RGW gửi yêu cầu đọc tới OSD chính của placement group chứa đối tượng. (3) OSD chính giữ một mảnh và lấy thêm một mảnh từ OSD còn hoạt động; mảnh trên ceph3 không được hỏi tới vì máy đã tắt. (4) Có đủ hai trong ba mảnh, OSD chính dựng lại dữ liệu hoàn chỉnh. (5) RGW trả đối tượng về cho aws cli.")
T("p", "Placement group vẫn phục vụ được vì pool có `min_size` bằng 2: khi chỉ còn hai mảnh, placement group ở trạng thái `active+undersized`, vẫn nhận đọc và ghi [@pools], [@pgstates]. Kết quả kiểm thử ở mục 5.6.2 cho thấy tệp tải về đủ 200 MB và có mã băm md5 trùng với tệp gốc, tức dữ liệu còn nguyên vẹn.")

T("h2", "Kiến trúc hạ tầng")
T("p", "Kiến trúc hạ tầng mô tả máy móc và mạng mà hệ thống chạy trên đó (Hình 3.7). Toàn bộ hệ thống nằm trên một máy tính xách tay; bên trong có bốn máy ảo (virtual machine, VM), và bốn máy ảo này hợp thành cụm Ceph. Cấu hình phần cứng của máy thật và từng máy ảo được trình bày ở Bảng 4.1.")
T("img", "diagrams/08-infrastructure.png", 15.5, "Hình 3.7: Kiến trúc hạ tầng: một máy tính xách tay chạy bốn máy ảo")
T("p", "Hàng trên của sơ đồ gồm ba thành phần của máy thật. **Host Kali + KVM** là máy tính xách tay chạy Kali Linux, dùng KVM để tạo và chạy máy ảo; trong mạng ảo, host có địa chỉ `192.168.122.1`. **Phân vùng `/data`** chứa ổ đĩa ảo của bốn máy ảo, mỗi ổ ảo là một tệp qcow2. **Mạng ảo `virbr0`** là một bộ chuyển mạch ảo kiểu NAT: các máy ảo và host cắm chung vào đó nên liên lạc được với nhau trong dải `192.168.122.0/24`; khi máy ảo cần ra Internet, host đứng ra gửi thay. Mỗi máy ảo được cấp địa chỉ IP cố định theo địa chỉ MAC của card mạng ảo, thông qua khai báo `host` trong phần DHCP của mạng libvirt [@libvirtnet]. Ceph cần điều này vì các tiến trình trong cụm tìm nhau theo địa chỉ IP; nếu địa chỉ thay đổi sau mỗi lần khởi động, cụm sẽ không hoạt động.")
T("p", "Hàng dưới là bốn máy ảo ceph1 đến ceph4 với địa chỉ `192.168.122.11` đến `.14` và các cổng mà mỗi máy mở. Bảng 3.3 liệt kê các cổng này.")
T("cap", "Bảng 3.3: Các cổng mạng của hệ thống")
T("table", [
 ["Cổng", "Dịch vụ", "Máy", "Ghi chú"],
 ["80", "RGW (S3 qua HTTP)", "ceph1", "Cổng nhóm chọn khi triển khai RGW"],
 ["8443", "Dashboard (HTTPS)", "ceph1", "Do MGR active phục vụ"],
 ["445", "Samba (SMB)", "ceph2", "Mỗi máy chỉ chạy được một dịch vụ SMB [@smbsvc]"],
 ["3300, 6789", "MON", "ceph1, ceph2, ceph3", "3300 cho giao thức msgr2, 6789 cho giao thức cũ [@msgr2]"],
 ["6800-7568", "OSD, MDS, MGR", "Cả bốn máy (ceph3, ceph4 chỉ có OSD)", "Dải cổng động, tiến trình tự chọn cổng trống [@netref]"],
], [1500, 2200, 2300, 2700])
T("p", "MON dùng cổng cố định vì MON là điểm hẹn đầu tiên: máy khách nào muốn vào cụm cũng phải biết trước địa chỉ MON để lấy bản đồ cụm. MON mở cả hai cổng: cổng 3300 cho giao thức messenger v2, hỗ trợ mã hóa đường truyền, và cổng 6789 cho giao thức v1 để tương thích với máy khách cũ [@msgr2]. Ngược lại, OSD, MDS và MGR không cần cổng cố định: khi khởi động, mỗi tiến trình tự chọn cổng còn trống trong dải 6800-7568, báo cho MON, và MON ghi vào bản đồ cụm; máy khách cần tìm tiến trình nào thì đọc bản đồ là biết [@netref]. Dải này rộng vì một máy có thể chạy nhiều tiến trình và mỗi tiến trình dùng vài cổng. Lệnh `ss -tn` trên máy Kali lúc gắn ổ RBD xác nhận điều này: máy Kali mở kết nối TCP tới MON ở cổng 3300 và tới ba OSD ở các cổng 6800, 6802 (mục 5.3).")

T("h2", "Kiến trúc triển khai")
T("p", "Kiến trúc triển khai cho biết mỗi máy ảo chạy những tiến trình nào (Hình 3.8). Ô xanh lá trên cùng là máy chủ Kali với các công cụ khách dùng trong kiểm thử; bốn cột tím là bốn máy ảo; ô xanh dương dưới cùng là các pool trải trên cả bốn máy. Mọi tiến trình Ceph và Samba chạy trong container do cephadm quản lý [@cephadm].")
T("img", "diagrams/09-deployment.png", 15.5, "Hình 3.8: Kiến trúc triển khai: tiến trình trên từng máy ảo")
T("cap", "Bảng 3.4: Tiến trình chạy trên từng máy")
T("table", [
 ["Máy", "Tiến trình"],
 ["ceph1", "MON; MGR (active, có dashboard); RGW (cổng 80); một trong hai MDS; OSD.0; nơi chạy lệnh quản trị"],
 ["ceph2", "MON; MGR (standby); Samba (cổng 445); một trong hai MDS; OSD.1"],
 ["ceph3", "MON; OSD.2"],
 ["ceph4", "OSD.3 (thêm vào ở UC5a)"],
], [1300, 7400])
T("p", "Trong hai MDS ở ceph1 và ceph2, tại mỗi thời điểm có một MDS active và một MDS dự phòng (standby). MDS nào active được quyết định lúc cụm khởi động, nên có thể thay đổi giữa các lần chạy: lúc nhóm kiểm tra lab ngày 18/12, MDS active nằm ở ceph2, còn lúc quay video UC1 sau khi khôi phục snapshot, MDS active nằm ở ceph1. Vì vậy sơ đồ ghi “1 MDS active, 1 dự phòng (ceph1, ceph2)” thay vì gắn cố định vào một máy.")
T("p", "Cả cụm chạy trên một máy tính xách tay có bộ nhớ hạn chế, nên không thể chạy mọi tiến trình trên mọi máy. Nhóm bố trí theo ba nguyên tắc: mỗi tiến trình quan trọng có đủ số bản để chịu được hỏng một máy; các bản đó nằm trên các máy khác nhau; máy nào chạy nhiều tiến trình thì được cấp nhiều RAM hơn. Cụ thể:")
T("li", "**MON: ba bản trên ceph1, ceph2, ceph3.** Các MON cần đa số đồng ý (mục 2.3.2); ba MON thì hỏng một vẫn còn hai trên ba. Thêm MON thứ tư không giúp chịu thêm lỗi (bốn MON vẫn chỉ chịu được mất một) mà tốn thêm RAM, nên ceph4 không có MON. Do cephadm mặc định triển khai tới năm MON và tự thêm MON khi có máy mới [@monsvc], nhóm ghim MON vào đúng ba máy bằng tham số placement.")
T("li", "**MGR: active ở ceph1, standby ở ceph2.** Hai bản để bản dự phòng thay thế khi bản chính gặp sự cố. ceph1 là máy khởi tạo cụm nên MGR đầu tiên chạy ở đó [@cephinstall].")
T("li", "**Hai cổng lưu trữ ở hai máy khác nhau: RGW ở ceph1, Samba ở ceph2.** Một máy hỏng chỉ làm mất một dịch vụ, không mất cả kho S3 lẫn thư mục chia sẻ; tải công việc cũng được chia ra.")
T("li", "**MDS: hai bản ở ceph1 và ceph2.** CephFS mong muốn luôn có ít nhất một MDS dự phòng; thiếu dự phòng thì cụm báo cảnh báo và không ở trạng thái `HEALTH_OK` [@standby].")
T("li", "**ceph3 chỉ có MON và OSD,** nên là máy được chọn để tắt trong UC5b: tắt ceph3 vừa kiểm tra được việc mất một trong ba MON, vừa kiểm tra được việc mất một OSD, mà không làm mất cổng lưu trữ nào.")
T("li", "**ceph4 chỉ có OSD** và được thêm vào ở UC5a để minh họa mở rộng theo chiều ngang; vì chỉ chạy OSD nên ceph4 được cấp ít RAM nhất.")
T("li", "**Mỗi máy một OSD,** quản lý ổ dữ liệu `/dev/vdb` của máy đó. Với miền lỗi là host, các bản sao hoặc các mảnh của cùng một đối tượng nằm trên các máy khác nhau [@crushmap].")
T("p", "Các pool của cụm được tóm tắt ở Bảng 3.5. Chỉ pool dữ liệu đối tượng của RGW dùng erasure coding, vì pool erasure coding mặc định chỉ hỗ trợ ghi cả đối tượng và ghi nối tiếp, phù hợp với RGW (mục 2.6.2); các pool còn lại dùng nhân bản ba bản sao.")
T("cap", "Bảng 3.5: Các pool của cụm")
T("table", [
 ["Pool", "Cơ chế bảo vệ", "Dùng cho"],
 ["`default.rgw.buckets.data`", "Erasure coding 2+1 (profile `ec21`, miền lỗi host), 32 PG", "Dữ liệu đối tượng S3 (UC3 đến UC6)"],
 ["Các pool khác của RGW (`.rgw.root`, `default.rgw.*`)", "Nhân bản, 3 bản sao", "Chỉ mục bucket, metadata của RGW"],
 ["`cephfs.cephfs.meta`, `cephfs.cephfs.data`", "Nhân bản, 3 bản sao", "Metadata và nội dung tệp của CephFS (UC1)"],
 ["`rbd`", "Nhân bản, 3 bản sao, 8 PG", "Ổ đĩa `nhom7-disk` (UC2)"],
 ["`.mgr`, `.smb`", "Nhân bản, 3 bản sao", "Dữ liệu nội bộ của MGR và module `smb`"],
], [3300, 2900, 2500])

T("h2", "Áp dụng các cơ chế bảo mật")
T("p", "Mục 1.6 đặt ra bốn yêu cầu bảo mật, mục 2.7 trình bày cơ sở lý thuyết của các cơ chế kiểm soát truy cập. Bảng 3.6 cho biết nhóm áp dụng các cơ chế đó cụ thể thế nào trong hệ thống.")
T("cap", "Bảng 3.6: Cách hệ thống đáp ứng các yêu cầu bảo mật")
T("table", [
 ["Yêu cầu", "Cách áp dụng trong hệ thống", "Kiểm chứng"],
 ["Xác thực", "Máy Kali dùng khóa CephX riêng của người dùng `client.kali-rbd` để gắn ổ RBD; ứng dụng S3 ký mọi yêu cầu bằng SigV4; người dùng SMB đăng nhập bằng tài khoản do module `smb` quản lý; dashboard yêu cầu đăng nhập", "UC1, UC2, UC4"],
 ["Đặc quyền tối thiểu", "`client.kali-rbd` chỉ có quyền `profile rbd` trên pool `rbd`; `alice-ro` chỉ được liệt kê và tải về trong bucket `nhom7-data`", "UC2, UC4"],
 ["Giới hạn tài nguyên", "Quota theo bucket cho `quota-user` (tối đa 3 đối tượng mỗi bucket); rate limit cho `rl-user` (tối đa 5 thao tác ghi mỗi phút trên mỗi tiến trình RGW); ngưỡng đầy của OSD", "UC6"],
 ["Tính sẵn sàng", "Ba MON; dữ liệu nhân bản ba bản sao hoặc erasure coding 2+1 với miền lỗi host; mỗi dịch vụ quan trọng có bản dự phòng ở máy khác", "UC5b"],
], [1900, 5200, 1600])
T("p", "Ở lớp CephX, nhóm tạo cho máy Kali một người dùng riêng thay vì dùng tài khoản quản trị `client.admin`. Quyền của người dùng này được giới hạn bằng các profile có sẵn [@usermgmt]:")
T("code", """# Chạy trên ceph1 (root)
ceph auth get-or-create client.kali-rbd \\
  mon 'profile rbd' osd 'profile rbd pool=rbd' \\
  mgr 'profile rbd pool=rbd' >/dev/null
ceph auth get client.kali-rbd | grep caps""")
T("p", "Nhờ vậy, nếu khóa của máy Kali bị lộ, người có khóa chỉ thao tác được trên ổ đĩa trong pool `rbd`, không đọc được dữ liệu CephFS hay dữ liệu đối tượng. Ở lớp S3, bucket policy của UC4 thể hiện nguyên tắc đặc quyền tối thiểu: người chỉ cần xem thì không được ghi. Quota và rate limit được đặt bằng lệnh `radosgw-admin` (mục 4.6). Cần lưu ý rate limit của RGW được tính riêng trên từng tiến trình RGW; nếu cụm có nhiều RGW, giới hạn thực tế bằng giới hạn đặt nhân với số RGW nhận yêu cầu [@rgwadmin]. Lab chỉ có một RGW nên giới hạn đặt và giới hạn thực tế trùng nhau.")
T("p", "Ngoài các cơ chế của Ceph, nhóm giữ bí mật trong quá trình vận hành theo ba quy tắc: mật khẩu được nhập bằng lệnh `read -rs` (không hiện trên màn hình, không lưu vào lịch sử lệnh); khóa S3 được ghi thẳng từ đầu ra của `radosgw-admin` vào tệp cấu hình của aws cli mà không in ra màn hình; tệp chứa mật khẩu SMB chỉ chủ sở hữu được đọc (quyền 600). Tài liệu và báo cáo chỉ dùng giá trị giữ chỗ như `<ACCESS_KEY>`, `<SECRET_KEY>`.")
T("p", "Hệ thống lab còn một hạn chế về bảo mật: RGW phục vụ qua HTTP ở cổng 80, nên nội dung đối tượng không được mã hóa trên đường truyền. Chữ ký SigV4 bảo đảm yêu cầu không bị giả mạo và khóa bí mật không bị gửi đi, nhưng không che giấu dữ liệu. Khi triển khai thật, RGW cần được cấu hình HTTPS [@rgwsvc].")
T("p", "Chương 3 đã phân tích hệ thống theo năm góc nhìn: các tác nhân và use case, đường đi của yêu cầu qua các thành phần, ba luồng tích hợp tiêu biểu, hạ tầng mạng và cách bố trí tiến trình trên các máy, cùng cách áp dụng các cơ chế bảo mật. Chương 4 trình bày quá trình nhóm dựng hệ thống này trên lab.")

# ================================================================== CHƯƠNG 4
T("h1", "HIỆN THỰC ĐỀ TÀI")
T("p", "Chương này tóm tắt quá trình nhóm dựng hệ thống trên lab. Toàn bộ các bước được nhóm viết thành tài liệu hướng dẫn (runbook) gồm bảy bước, từ chuẩn bị máy thật tới vận hành và xử lý sự cố [@runbook]. Mỗi khối lệnh trong runbook ghi rõ nơi chạy và kèm kết quả mong đợi để kiểm tra trước khi sang bước sau. Chương này chỉ trích những lệnh then chốt; dòng đầu mỗi khung lệnh ghi máy chạy lệnh. Mọi mật khẩu và khóa trong lệnh được thay bằng giá trị giữ chỗ.")

T("h2", "Môi trường thực hiện")
T("p", "Hệ thống chạy trên một máy tính xách tay của nhóm (đặt tên LAP-24). Bảng 4.1 tóm tắt cấu hình phần cứng của máy thật và của từng máy ảo; số liệu RAM và vCPU của máy ảo được đọc bằng lệnh `virsh dominfo` ngày 18/12/2026.")
T("cap", "Bảng 4.1: Cấu hình hạ tầng của lab")
T("table", [
 ["Máy", "CPU", "RAM", "Ổ đĩa", "Vai trò"],
 ["LAP-24 (máy thật)", "Intel Core i5-12450H, 12 luồng", "24 GB", "SSD NVMe; phân vùng `/data` 98 GB chứa ổ ảo", "Host Kali Linux, KVM; máy khách"],
 ["ceph1", "2 vCPU", "5 GiB", "20 GB (hệ điều hành) + 15 GB (OSD)", "MON, MGR, RGW, MDS, OSD.0"],
 ["ceph2", "2 vCPU", "4,5 GiB", "20 GB + 15 GB", "MON, MGR, Samba, MDS, OSD.1"],
 ["ceph3", "2 vCPU", "3,5 GiB", "20 GB + 15 GB", "MON, OSD.2"],
 ["ceph4", "2 vCPU", "3 GiB", "20 GB + 15 GB", "OSD.3 (thêm ở UC5a)"],
], [1700, 1900, 1000, 2300, 1800])
T("p", "Tổng RAM cấp cho bốn máy ảo là 16 GiB, phần còn lại khoảng 7 GiB dành cho Kali và các công cụ khách. Bốn máy ảo được cấp tổng cộng 140 GB ổ đĩa ảo nhưng dùng cấp phát mỏng (thin provisioning): tệp qcow2 chỉ lớn dần theo dữ liệu thật, nên vừa với phân vùng `/data` 98 GB. Bảng 4.2 liệt kê phiên bản phần mềm.")
T("cap", "Bảng 4.2: Phiên bản phần mềm")
T("table", [
 ["Thành phần", "Phiên bản", "Ghi chú"],
 ["Host", "Kali Linux rolling, nhân Linux 7.1.5", "KVM, libvirt, virt-install"],
 ["Hệ điều hành máy ảo", "Ubuntu Server 22.04 LTS (cloud image)", "Cấu hình lần đầu bằng cloud-init [@cloudinit]"],
 ["Container", "Podman 3.4.4", "Từ kho gói của Ubuntu 22.04"],
 ["Ceph", "Tentacle 20.2.5, image `quay.io/ceph/ceph:v20.2.5`", "Cài bằng cephadm bản độc lập 20.2.5"],
 ["Samba", "Image `samba-server:ceph20-centos-amd64`", "Image mặc định do cephadm chọn, chỉ hỗ trợ SMB2 và SMB3"],
 ["Máy khách trên Kali", "`ceph-common` 20.2.4, `smbclient`, aws cli, rclone, `python3-boto3`", "Khách RBD, SMB và S3"],
], [2200, 3700, 2800])

T("h2", "Chuẩn bị máy chủ Kali")
T("p", "Bước đầu tiên chuẩn bị máy thật để chạy máy ảo. Nhóm tạo phân vùng `/data` riêng cho ổ ảo để ổ hệ thống của Kali không bị đầy, cài KVM, libvirt và virt-install, rồi khai báo trước địa chỉ IP cố định cho bốn máy ảo trong mạng `default` của libvirt:")
T("code", """# Chạy trên Kali (lặp lại cho ceph2, ceph3, ceph4 với MAC và IP tương ứng)
virsh net-update default add-last ip-dhcp-host \\
  "<host mac='52:54:00:ce:00:11' name='ceph1' ip='192.168.122.11'/>" \\
  --live --config""")
T("p", "Tiếp theo, nhóm khai báo tên bốn máy trong `/etc/hosts`, cấu hình Kali làm máy chủ thời gian (chrony) cho mạng lab và tạo khóa SSH để đăng nhập vào các máy ảo. Đồng bộ thời gian là bắt buộc vì các MON so sánh đồng hồ của nhau và báo cảnh báo `MON_CLOCK_SKEW` khi lệch quá ngưỡng [@health]; đặt máy chủ thời gian ngay trên host giúp các máy ảo vẫn đồng bộ khi máy tính mất Internet lúc thuyết trình. Cuối cùng, nhóm cài các công cụ khách (`ceph-common`, `smbclient`, aws cli, rclone, boto3) và tắt chế độ ngủ của máy tính để cụm không bị dừng giữa chừng.")

T("h2", "Tạo máy ảo")
T("p", "Thay vì cài Ubuntu bằng tay qua tệp ISO, nhóm dùng cloud image của Ubuntu 22.04 kết hợp cloud-init. Mỗi máy ảo nhận một tệp cấu hình cloud-init đặt tên máy, tạo người dùng quản trị `labadmin` với khóa SSH, đặt múi giờ, trỏ chrony về host, tạo vùng swap 2 GiB và cài các gói cần cho cephadm (podman, lvm2, chrony) [@cloudinit]. Mỗi máy ảo có hai ổ: `vda` 20 GB cho hệ điều hành và `vdb` 15 GB để làm OSD. Máy ảo được tạo bằng `virt-install` với tùy chọn `--cpu host-passthrough`, để máy ảo thấy đủ tập lệnh của CPU thật; image Ceph được dựng cho CPU hỗ trợ tập lệnh x86-64-v2, và CPU ảo mặc định có thể thiếu tập lệnh này khiến tiến trình Ceph bị dừng.")
T("p", "Khi cloud-init chạy xong, nhóm tắt cả bốn máy ảo và chụp snapshot `s0-os-ready`, làm điểm quay lại trước khi cài Ceph. Snapshot chỉ được chụp khi máy ảo đã tắt để ổ đĩa ở trạng thái nhất quán.")

T("h2", "Dựng cụm Ceph")
T("p", "Nhóm cài Ceph bằng cephadm bản độc lập đúng phiên bản 20.2.5, tải từ trang của Ceph, thay vì gói `cephadm` trong kho của Ubuntu 22.04 vì gói đó thuộc phiên bản Ceph cũ hơn. Cụm được khởi tạo (bootstrap) trên ceph1:")
T("code", """# Chạy trên ceph1 (root); mật khẩu nhập bằng read -rs
cephadm --image quay.io/ceph/ceph:v20.2.5 bootstrap \\
  --mon-ip 192.168.122.11 \\
  --skip-monitoring-stack \\
  --initial-dashboard-user admin \\
  --initial-dashboard-password "$DASH_PW" \\
  --dashboard-password-noupdate""")
T("p", "Bước bootstrap tạo MON và MGR đầu tiên trên ceph1, tạo khóa SSH của cụm, ghi tệp cấu hình `/etc/ceph/ceph.conf` và khóa quản trị [@cephinstall]. Tùy chọn `--skip-monitoring-stack` bỏ qua bộ giám sát Prometheus và Grafana để tiết kiệm RAM; dashboard của MGR vẫn dùng được. Trước khi tạo OSD, nhóm hạ mức bộ nhớ mục tiêu của mỗi OSD từ mặc định 4 GiB xuống 2 GiB; tài liệu Ceph không khuyến nghị đặt dưới 2 GiB và cho biết mức từ 2 đến 4 GiB thường chạy được nhưng có thể giảm hiệu năng [@hwrec]. Bộ nhớ đệm của MDS được giới hạn ở 512 MiB, thấp hơn mức tối thiểu 1 GiB mà tài liệu khuyến nghị [@mdscache]; nhóm chấp nhận vì lab chỉ chứa ít tệp. Hai điều chỉnh này cần thiết vì mỗi máy ảo chỉ có từ 3 đến 5 GiB RAM.")
T("code", """# Chạy trên ceph1 (root)
ceph config set osd osd_memory_target_autotune false
ceph config set osd osd_memory_target 2147483648
ceph config set mds mds_cache_memory_limit 536870912""")
T("p", "Sau đó nhóm chép khóa SSH của cụm sang ceph2, ceph3 để cephadm điều khiển được các máy này, thêm hai máy vào cụm và ghim MON, MGR vào đúng các máy đã thiết kế ở mục 3.5 [@hostmgmt], [@monsvc]:")
T("code", """# Chạy trên ceph1 (root)
ceph orch host add ceph2 192.168.122.12
ceph orch host add ceph3 192.168.122.13
ceph orch apply mon --placement="ceph1 ceph2 ceph3"
ceph orch apply mgr --placement="ceph1 ceph2"
""")
T("p", "Cuối cùng, mỗi máy được tạo một OSD trên ổ `/dev/vdb` bằng lệnh `ceph orch daemon add osd <máy>:/dev/vdb`. Nhóm chuyển dịch vụ OSD mặc định sang chế độ không tự quản lý (`ceph orch set-unmanaged osd.default`), để cephadm không tự tạo OSD trên mọi ổ trống của máy mới thêm vào; nhờ vậy ở UC5a nhóm chủ động quyết định thời điểm ceph4 nhận dữ liệu [@osdsvc]. Khi `ceph osd tree` cho thấy ba OSD đều ở trạng thái `up`, nhóm chụp snapshot `s1-core-ready` của cụm trống.")

T("h2", "Triển khai các dịch vụ lưu trữ")
T("p", "Các dịch vụ được triển khai theo thứ tự CephFS và SMB, rồi pool erasure coding và RGW, cuối cùng là RBD. SMB được làm sớm nhất vì tài liệu Ceph ghi chức năng SMB vẫn đang được phát triển [@smbsvc]; biết sớm nó có chạy được hay không giúp nhóm còn thời gian xử lý.")
T("h3", "CephFS và chia sẻ SMB")
T("p", "Hệ thống tệp `cephfs` được tạo bằng một lệnh; lệnh này tự tạo hai pool metadata và dữ liệu, đồng thời triển khai hai MDS trên ceph1 và ceph2. Nhóm tạo thêm một subvolume `nhom7` làm thư mục chia sẻ và bật module `smb` của MGR [@smb]:")
T("code", """# Chạy trên ceph1 (root)
ceph fs volume create cephfs "ceph1 ceph2"
ceph fs subvolume create cephfs nhom7 --mode=0777
ceph mgr module enable smb""")
T("p", "Cụm SMB được khai báo bằng tệp YAML gồm ba tài nguyên: cụm SMB `nhom7-smb` chạy trên ceph2 với chế độ xác thực người dùng cục bộ, danh sách người dùng SMB, và thư mục chia sẻ `nhom7-share` trỏ vào subvolume `nhom7`. Tệp được gửi từ Kali qua SSH bằng lệnh `ceph smb apply`, nhờ vậy mật khẩu SMB không nằm trên ceph1. Đoạn dưới đây là phần khai báo cụm và thư mục chia sẻ:")
T("code", """# Một phần tệp khai báo, gửi cho: ceph smb apply -i -
- resource_type: ceph.smb.cluster
  cluster_id: nhom7-smb
  auth_mode: user
  placement: {hosts: [ceph2]}
  clustering: never
- resource_type: ceph.smb.share
  cluster_id: nhom7-smb
  share_id: nhom7-share
  cephfs: {volume: cephfs, subvolume: nhom7, path: /}""")
T("p", "Khi triển khai, nhóm gặp một lỗi tương thích: cephadm khởi động container Samba với tùy chọn `--ipc=shareable`, tùy chọn mà Podman 3.4 của Ubuntu 22.04 chưa hỗ trợ, nên container Samba không chạy được. Nhóm viết một đoạn lệnh vá tệp khởi động do cephadm sinh ra trên ceph2 để bỏ tùy chọn này, rồi khởi động lại dịch vụ. Sau khi vá, `smbclient -L` từ Kali thấy thư mục chia sẻ `nhom7-share`, và nhóm thử chép một tệp lên, tải về, so khớp mã md5 để xác nhận dịch vụ chạy đúng.")
T("h3", "Pool erasure coding và RGW")
T("p", "Pool dữ liệu của RGW được tạo **trước** khi triển khai RGW. Nếu để RGW tự tạo, pool sẽ là pool nhân bản; tạo trước với đúng tên `default.rgw.buckets.data` thì RGW dùng luôn pool erasure coding này [@runbook]:")
T("code", """# Chạy trên ceph1 (root)
ceph osd erasure-code-profile set ec21 k=2 m=1 crush-failure-domain=host
ceph osd pool create default.rgw.buckets.data 32 32 erasure ec21 \\
  --autoscale-mode=off
ceph osd pool application enable default.rgw.buckets.data rgw
ceph orch apply rgw nhom7 --placement="1 ceph1" --port=80""")
T("p", "Profile chỉ khai báo k, m và miền lỗi; các tham số còn lại lấy giá trị mặc định, trong đó plugin là `isa` [@ecprofile]. Lệnh `ceph osd pool get default.rgw.buckets.data min_size` cho kết quả 2, tức bằng k: pool vẫn phục vụ khi mất một mảnh. Nhóm tắt tính năng tự điều chỉnh số placement group của pool này để số PG không thay đổi giữa các buổi demo.")
T("h3", "Pool RBD")
T("p", "Pool `rbd` là pool nhân bản ba bản sao với 8 placement group, được khởi tạo bằng `rbd pool init`. Người dùng CephX `client.kali-rbd` được tạo với quyền giới hạn như đã trình bày ở mục 3.6. Khóa của người dùng này được chép sang Kali vào tệp keyring chỉ root đọc được, cùng với tệp `ceph.conf` tối giản chứa địa chỉ các MON, để máy Kali gắn được ổ RBD [@rbdko].")

T("h2", "Cấu hình máy khách và tài khoản kiểm thử")
T("p", "Trên Kali, mỗi người dùng S3 có một profile riêng của aws cli trỏ tới `http://192.168.122.11:80`, dùng kiểu địa chỉ path-style. Nhóm đặt tùy chọn tính checksum của aws cli ở mức `when_required`, vì các bản aws cli và boto3 mới mặc định gửi kiểu checksum mới mà nhóm chưa xác nhận được RGW hỗ trợ. rclone đọc khóa từ chính profile của aws cli nên khóa không phải chép thêm lần nữa [@rclone]. Bảng 4.3 liệt kê các người dùng RGW được tạo cho kiểm thử.")
T("cap", "Bảng 4.3: Người dùng RGW dùng trong kiểm thử")
T("table", [
 ["Người dùng", "Vai trò", "Use case"],
 ["`nhom7-owner`", "Chủ bucket `nhom7-data`, toàn quyền trên bucket của mình", "UC3, UC4, UC5"],
 ["`alice-ro`", "Chỉ được liệt kê và tải về trong `nhom7-data` qua bucket policy", "UC4"],
 ["`quota-user`", "Bucket `quota-test`, quota tối đa 3 đối tượng mỗi bucket", "UC6"],
 ["`rl-user`", "Bucket `rl-test`, rate limit tối đa 5 thao tác ghi mỗi phút", "UC6"],
], [2000, 5000, 1700])
T("p", "Quota và rate limit được đặt trên ceph1 bằng `radosgw-admin` [@rgwadmin]. Nhóm tạo bucket trước khi bật giới hạn, vì thao tác tạo bucket cũng được tính là một thao tác ghi:")
T("code", """# Chạy trên ceph1 (root)
radosgw-admin quota set --quota-scope=bucket --uid=quota-user --max-objects=3
radosgw-admin quota enable --quota-scope=bucket --uid=quota-user
radosgw-admin ratelimit set --ratelimit-scope=user --uid=rl-user \\
  --max-write-ops=5
radosgw-admin ratelimit enable --ratelimit-scope=user --uid=rl-user""")

T("h2", "Thêm node ceph4")
T("p", "Máy ceph4 được tạo cùng lúc với ba máy kia nhưng chưa tham gia cụm. Để có thể thêm ceph4 cả khi máy tính không có Internet lúc thuyết trình, nhóm làm trước ba việc: chép khóa SSH của cụm sang ceph4, kéo sẵn image Ceph về ceph4 theo đúng mã digest mà cụm đang dùng, và kiểm tra mọi dịch vụ đều được ghim theo tên máy cụ thể để ceph4 không tự nhận thêm MON hay tiến trình khác. Sau đó nhóm tắt cả bốn máy ảo và chụp snapshot `truoc-demo`. Khi kiểm thử UC5a, ceph4 được thêm theo hai bước: thêm máy trước, tạo OSD sau:")
T("code", """# Chạy trên ceph1 (root)
ceph orch host add ceph4 192.168.122.14
ceph orch device ls ceph4 --refresh
ceph orch daemon add osd ceph4:/dev/vdb""")
T("p", "Trước khi tắt ceph3 ở UC5b, cụm được đặt cờ `noout`. Theo mặc định, MON đánh dấu một OSD đã ngừng là `out` sau 600 giây và cụm bắt đầu dựng lại dữ liệu sang OSD khác [@monosd]; cờ `noout` ngăn việc này để buổi kiểm thử chỉ quan sát cụm phục vụ khi thiếu một máy, và ceph3 được bật lại trước mốc 600 giây.")

T("h2", "Vận hành và xử lý sự cố")
T("p", "Khi kết thúc mỗi buổi làm việc, nhóm gỡ ổ RBD trên Kali, đặt cờ `noout` để Ceph không dời dữ liệu khi các máy tắt, rồi tắt các máy ảo từ ceph4 về ceph1. Khi bật lại, nhóm bật ceph1, ceph2, ceph3, chờ mọi OSD lên trạng thái `up` rồi mới bỏ cờ `noout`, và chờ cụm về `HEALTH_OK`. Các snapshot được chụp ở những mốc quan trọng (Bảng 4.4) để quay lại khi một bước kiểm thử làm thay đổi trạng thái cụm, chẳng hạn sau khi thêm ceph4.")
T("cap", "Bảng 4.4: Các snapshot của lab")
T("table", [
 ["Snapshot", "Thời điểm", "Trạng thái"],
 ["`s0-os-ready`", "10/11/2026", "Bốn máy ảo đã cài xong hệ điều hành, chưa có Ceph"],
 ["`s1-core-ready`", "10/11/2026", "Cụm ba máy, ba OSD, chưa có dịch vụ lưu trữ"],
 ["`truoc-demo`", "18/11/2026", "Đủ dịch vụ, ceph4 đã chuẩn bị nhưng chưa vào cụm"],
 ["`quay-1812`", "18/12/2026", "Cụm ba máy đã dọn sạch dữ liệu thử, dùng cho đợt kiểm thử ở chương 5"],
], [2000, 1700, 5000])
T("p", "Bảng 4.5 tóm tắt các sự cố chính nhóm gặp trong quá trình hiện thực và kiểm thử, cùng cách xử lý.")
T("cap", "Bảng 4.5: Các sự cố chính và cách xử lý")
T("table", [
 ["Sự cố", "Nguyên nhân", "Cách xử lý"],
 ["Container Samba không khởi động", "cephadm dùng tùy chọn `--ipc=shareable` mà Podman 3.4 chưa hỗ trợ", "Vá tệp khởi động trên ceph2 (mục 4.5.1)"],
 ["Cụm báo thiếu MDS dự phòng", "CephFS cần ít nhất một MDS standby [@standby]", "Chạy hai MDS trên ceph1 và ceph2"],
 ["Thử cụm đầy (UC6) nhưng ghi vẫn thành công", "Đặt ngưỡng theo số ví dụ trong khi mức sử dụng thật của OSD thấp hơn nhiều", "Tính ngưỡng từ %USE thật của OSD ngay trước khi thử (mục 5.7.3)"],
 ["aws cli in lỗi `NoneType` thay vì mã lỗi S3", "Lỗi hiển thị của aws cli; chế độ `--debug` cho thấy RGW trả đúng mã 403", "Dùng hàm `s3try` chạy aws cli ở chế độ `--debug` và chỉ in mã HTTP"],
 ["Cảnh báo `CEPHADM_HOST_CHECK_FAILED` sau khi bật lại ceph3", "cephadm không kết nối SSH được tới ceph3 trong lúc máy tắt", "`ceph cephadm check-host ceph3` rồi làm mới trạng thái tiến trình"],
], [2700, 3100, 2900])
T("p", "Chương 4 đã trình bày quá trình hiện thực từ máy thật tới các dịch vụ lưu trữ và tài khoản kiểm thử. Chương 5 trình bày kết quả kiểm thử các use case trên hệ thống này.")

# ================================================================== CHƯƠNG 5
T("h1", "KIỂM THỬ ĐỀ TÀI")
T("p", "Chương này trình bày kết quả kiểm thử sáu use case đã nêu ở mục 3.1. Mỗi use case được trình bày theo cùng một khuôn: mục tiêu, các bước, tiêu chí đạt, kết quả và nhận xét. Hình minh họa là ảnh cắt từ video quay màn hình của đợt kiểm thử.")

T("h2", "Môi trường và phương pháp kiểm thử")
T("p", "Đợt kiểm thử được thực hiện ngày 18/12/2026 trên lab mô tả ở chương 4. Trước khi kiểm thử, nhóm dọn sạch dữ liệu của các lần thử trước (thư mục chia sẻ, bucket, ổ RBD), kiểm tra cụm ở trạng thái `HEALTH_OK` với ba MON, ba OSD và toàn bộ 111 placement group ở trạng thái `active+clean`, rồi chụp snapshot `quay-1812`. Mọi thao tác được thực hiện trong một cửa sổ terminal trên Kali; lệnh quản trị cho ceph1 được gửi qua `ssh ceph1 sudo …`. Màn hình được quay lại bằng OBS, sau đó biên tập thêm chú thích và khung đánh dấu kết quả chính.")
T("p", "Hai kỹ thuật được dùng xuyên suốt. Thứ nhất, để chứng minh dữ liệu không bị sai lệch, nhóm so sánh mã băm md5 của tệp gốc với tệp đọc lại; md5 giống nhau nghĩa là hai tệp trùng nhau từng byte. Thứ hai, aws cli trên Kali hiển thị một số lỗi S3 thành thông báo `NoneType` khó đọc, trong khi RGW thật ra trả đúng mã lỗi; vì vậy nhóm dùng hàm `s3try` chạy lệnh aws ở chế độ `--debug` và chỉ in ra mã HTTP cùng mã lỗi S3. Bảng 5.1 tổng hợp kết quả.")
T("cap", "Bảng 5.1: Tổng hợp kết quả kiểm thử")
T("table", [
 ["Use case", "Tiêu chí đạt", "Kết quả chính", "Đánh giá"],
 ["UC1", "Chép tệp qua SMB, tải về trùng md5; dữ liệu nằm trong pool CephFS", "Pool dữ liệu tăng từ 124 B lên 8,0 MiB; md5 trùng", "Đạt"],
 ["UC2", "Gắn ổ RBD, định dạng, ghi đọc trùng md5; kết nối qua mạng IP", "`/dev/rbd0` 1 GiB; md5 trùng; TCP tới MON :3300 và OSD :68xx", "Đạt"],
 ["UC3", "Hai công cụ thấy cùng đối tượng; link tạm hết hạn; tải nhiều phần", "aws cli và rclone thấy cùng tệp; link 200 rồi 403; ETag đuôi -13", "Đạt"],
 ["UC4", "alice-ro đọc được, ghi bị 403; chủ bucket ghi được", "Ghi: alice-ro 403 AccessDenied, nhom7-owner 200 OK", "Đạt"],
 ["UC5a", "Thêm ceph4 khi cụm đang chạy, dung lượng tăng, dữ liệu tự phân bố lại", "Phân bố lại xong sau 88 giây; 45 GiB lên 60 GiB", "Đạt"],
 ["UC5b", "Tắt một máy, mọi PG vẫn active, đọc ghi được; bật lại tự đồng bộ", "Mọi PG active; md5 trùng; về `HEALTH_OK` sau khi bật lại", "Đạt"],
 ["UC6", "Vượt quota bị từ chối; vượt rate limit bị từ chối; cụm đầy thì chặn ghi", "403 QuotaExceeded; 503 SlowDown; `OSD_FULL` chặn ghi", "Đạt"],
], [1100, 3000, 3300, 1300])

T("h2", "UC1: Chia sẻ file qua SMB")
T("p", "**Mục tiêu.** Kiểm tra người dùng lưu và mở được tệp trong thư mục chia sẻ SMB, và tệp thật sự được lưu trong CephFS chứ không nằm trên máy chạy Samba.")
T("p", "**Các bước.** (1) Ghi lại dung lượng pool `cephfs.cephfs.data` bằng `ceph df`. (2) Từ Kali, chép tệp `baocao.pdf` (8 MB) lên `nhom7-share` bằng `smbclient`. (3) Tải tệp về với tên khác và so sánh md5. (4) Đo lại dung lượng pool.")
T("p", "**Tiêu chí đạt.** Chép và tải được; md5 hai tệp trùng nhau; dung lượng pool dữ liệu tăng tương ứng kích thước tệp.")
T("img", "report/anh/kq-uc1.jpg", 15, "Hình 5.1: UC1: dung lượng pool dữ liệu CephFS trước và sau khi chép tệp, md5 hai tệp trùng nhau")
T("p", "**Kết quả.** Tệp được chép và tải về thành công, md5 của hai tệp trùng nhau (`f8f65d11…`). Dung lượng lưu trong pool `cephfs.cephfs.data` tăng từ 124 B lên 8,0 MiB (Hình 5.1). Lệnh `smbclient -L` in thêm một dòng báo không kết nối được bằng SMB1; đây là hành vi đúng vì Samba chỉ bật SMB2 và SMB3. Trong lần chạy này, MDS active là MDS trên ceph1.")
T("p", "**Nhận xét.** Dung lượng tăng đúng bằng kích thước tệp cho thấy Samba chỉ là cửa vào: nội dung tệp được ghi vào RADOS theo luồng ở Hình 3.3. Người dùng chỉ cần một công cụ SMB thông thường, không cần biết phía sau là Ceph.")

T("h2", "UC2: Cấp ổ đĩa qua mạng")
T("p", "**Mục tiêu.** Kiểm tra máy chủ Linux nhận được một ổ đĩa từ cụm và dùng như ổ cứng gắn trong; đồng thời trả lời câu hỏi ổ đĩa đi tới máy chủ bằng đường nào.")
T("p", "**Các bước.** (1) Trên ceph1, tạo ổ `rbd/nhom7-disk` 1 GiB. (2) Trên Kali, gắn ổ bằng `rbd device map` với người dùng `kali-rbd`. (3) Định dạng ext4, gắn vào `/mnt/rbd`, chép `baocao.pdf`, so sánh md5. (4) Xem các kết nối TCP của Kali bằng `ss -tn`. (5) Gỡ ổ.")
T("p", "**Tiêu chí đạt.** Kali thấy thiết bị khối mới; ghi đọc đúng (md5 trùng); kết nối đi tới MON và OSD qua mạng IP.")
T("img", "report/anh/kq-uc2.jpg", 15, "Hình 5.2: UC2: ổ /dev/rbd0 được gắn, md5 trùng và các kết nối TCP từ Kali tới MON, OSD")
T("p", "**Kết quả.** Lệnh map trả về thiết bị `/dev/rbd0` dung lượng 1 GiB; sau khi định dạng, `df` báo 974 MB dùng được; md5 tệp gốc và tệp trên ổ trùng nhau. Lệnh `ss -tn` cho thấy Kali (`192.168.122.1`) mở kết nối TCP tới MON `192.168.122.11:3300` và tới ba OSD `192.168.122.13:6800`, `192.168.122.11:6802`, `192.168.122.12:6802` (Hình 5.2). Pool `rbd` lưu 8,9 MiB sau khi chép tệp. Sau khi gỡ, danh sách thiết bị RBD trên Kali trống.")
T("p", "**Nhận xét.** Kết quả `ss -tn` trả lời trực tiếp câu hỏi “ổ đĩa nối bằng gì”: ổ RBD đi tới máy chủ qua mạng IP bằng giao thức riêng của Ceph, không qua Fibre Channel hay iSCSI. Máy khách nói chuyện cùng lúc với một MON để lấy bản đồ cụm và với nhiều OSD để đọc ghi dữ liệu, đúng như mô tả ở mục 2.1.1 và Hình 3.2.")

T("h2", "UC3: Một kho S3 cho nhiều chương trình")
T("p", "**Mục tiêu.** Kiểm tra một điểm truy cập S3 phục vụ được nhiều chương trình khách khác nhau, cùng hai tính năng thường dùng của S3: link tải tạm thời và tải lên nhiều phần (multipart).")
T("p", "**Các bước.** (1) Dùng aws cli tạo bucket `nhom7-data` và tải `baocao.pdf` lên. (2) Dùng rclone liệt kê cùng bucket. (3) Tạo link tải tạm (presigned URL) có hạn 60 giây bằng một đoạn mã boto3, tải bằng `curl` ngay và sau 60 giây. (4) Tải tệp `file100.bin` 100 MiB lên bằng aws cli rồi xem ETag của đối tượng.")
T("p", "**Tiêu chí đạt.** Hai công cụ thấy cùng đối tượng; link tạm hoạt động trong thời hạn và bị từ chối khi hết hạn; tệp lớn được tải theo nhiều phần.")
T("img", "report/anh/kq-uc3.jpg", 15, "Hình 5.3: UC3: aws cli và rclone thấy cùng đối tượng; link tạm trả 200 rồi 403 sau 60 giây; ETag đuôi -13")
T("p", "**Kết quả.** aws cli và rclone cùng liệt kê đối tượng `baocao.pdf` kích thước 8 388 608 byte. Link tạm trả về HTTP 200 lúc đầu và HTTP 403 sau 60 giây (Hình 5.3). Đối tượng `file100.bin` có ETag kết thúc bằng `-13`.")
T("p", "**Nhận xét.** Một link tạm mang chữ ký và thời hạn, cho phép người không có tài khoản tải một đối tượng trong khoảng thời gian giới hạn [@presign]; hết hạn thì link tự mất hiệu lực. Đuôi `-13` của ETag cho biết đối tượng được ghép từ 13 phần: theo cấu hình mặc định, aws cli tự chuyển sang tải nhiều phần khi tệp lớn hơn 8 MiB, mỗi phần 8 MiB; 100 MiB chia 8 MiB được 12,5, làm tròn lên 13. Tải nhiều phần giúp gửi tệp lớn hiệu quả hơn và chỉ phải gửi lại phần bị lỗi khi mạng gián đoạn [@mpu]. Việc hai công cụ của hai nhà phát triển khác nhau cùng dùng được một kho cho thấy lợi ích của giao diện chuẩn S3; nhóm chỉ khẳng định cho các thao tác đã kiểm thử.")

T("h2", "UC4: Phân quyền truy cập S3")
T("p", "**Mục tiêu.** Kiểm tra cơ chế phân quyền ở mục 3.3.2: mặc định từ chối, và bucket policy cấp đúng quyền chỉ đọc cho `alice-ro`.")
T("p", "**Các bước.** (1) Khi bucket `nhom7-data` chưa có policy, `alice-ro` thử liệt kê bucket. (2) `nhom7-owner` gắn bucket policy chỉ đọc (mục 3.3.2). (3) `alice-ro` liệt kê và tải đối tượng về. (4) `alice-ro` thử ghi một đối tượng. (5) `nhom7-owner` chạy cùng lệnh ghi.")
T("p", "**Tiêu chí đạt.** Bước 1 bị từ chối; bước 3 thành công; bước 4 bị từ chối với `403 AccessDenied`; bước 5 thành công.")
T("img", "report/anh/kq-uc4.jpg", 15, "Hình 5.4: UC4: cùng lệnh ghi, alice-ro nhận 403 AccessDenied còn nhom7-owner nhận 200 OK")
T("p", "**Kết quả.** Khi chưa có policy, `alice-ro` liệt kê bucket bị từ chối với `403 AccessDenied`. Sau khi gắn policy, `alice-ro` liệt kê và tải tệp về được; lệnh ghi của `alice-ro` nhận `403 AccessDenied`, cùng lệnh đó với `nhom7-owner` nhận `200 OK` (Hình 5.4).")
T("p", "**Nhận xét.** Bước 1 minh họa luật mặc định từ chối: `alice-ro` có tài khoản hợp lệ nhưng chưa được cấp quyền gì trên bucket của người khác. Bước 4 minh họa sự khác nhau giữa xác thực và phân quyền ở Hình 3.5. Phần phân quyền theo nhóm người dùng (IAM group) trong tài khoản RGW không được kiểm thử, như đã xác định ở phạm vi đề tài.")

T("h2", "UC5: Thay đổi số node")
T("p", "UC5 kiểm tra hai tình huống làm thay đổi số máy của cụm. Hai phần được thực hiện liên tiếp trong cùng một buổi: UC5a thêm ceph4 vào cụm ba máy, sau đó UC5b tắt ceph3. Cả hai dùng đối tượng `test200.bin` (200 MB) đã lưu sẵn trong bucket `nhom7-data`.")
T("h3", "UC5a: Thêm node")
T("p", "**Mục tiêu.** Kiểm tra cụm mở rộng được bằng cách thêm máy khi đang chạy, và dữ liệu tự phân bố lại sang máy mới.")
T("p", "**Các bước.** (1) Ghi lại tổng dung lượng thô (`ceph df`) và vị trí các mảnh của một đối tượng (`ceph osd map`). (2) Thêm ceph4 bằng `ceph orch host add`, kiểm tra ổ `/dev/vdb` sẵn sàng, tạo OSD (mục 4.7). (3) Theo dõi đến khi mọi placement group trở lại `active+clean`. (4) Xem lại dung lượng và mức sử dụng từng OSD (`ceph osd df`).")
T("p", "**Tiêu chí đạt.** OSD mới ở trạng thái `up`; tổng dung lượng tăng; OSD mới nhận placement group và dữ liệu; cụm về `active+clean` mà không dừng dịch vụ.")
T("img", "report/anh/kq-uc5a.jpg", 15, "Hình 5.5: UC5a: tổng dung lượng thô tăng từ 45 GiB lên 60 GiB sau khi thêm ceph4")
T("p", "**Kết quả.** Trước khi thêm, cụm có ba máy, ba OSD, tổng dung lượng thô 45 GiB; một mảnh của `test200.bin` nằm ở placement group có tập OSD `[2,0,1]`. OSD mới `osd.3` lên trạng thái `up` sau 52 giây, và việc phân bố lại dữ liệu hoàn tất sau 88 giây tính từ lệnh thêm máy. Tổng dung lượng thô tăng lên 60 GiB (Hình 5.5); bốn OSD có mức sử dụng từ 2,06 % đến 2,28 %, tức dữ liệu đã được chia đều sang OSD mới.")
T("p", "**Nhận xét.** Quản trị viên chỉ thêm máy và tạo OSD; việc chọn dữ liệu nào chuyển sang ceph4 do CRUSH tự tính lại từ bản đồ cụm mới (mục 2.3.3). Thời gian 88 giây đủ ngắn để thực hiện trực tiếp trong buổi thuyết trình. Con số này phụ thuộc vào lượng dữ liệu nhỏ của lab và không đại diện cho cụm thật.")

T("h3", "UC5b: Tắt node")
T("p", "**Mục tiêu.** Kiểm tra dữ liệu vẫn đọc ghi được khi một máy của cụm ngừng đột ngột, và cụm tự đồng bộ lại khi máy hoạt động trở lại.")
T("p", "**Các bước.** (1) Tắt ngang máy ảo ceph3 bằng `virsh destroy`, tương đương rút điện. (2) Sau khoảng 30 giây, xem trạng thái cụm, trạng thái placement group và quorum của MON. (3) Tải `test200.bin` về, so sánh md5; ghi thêm một đối tượng mới. (4) Bật lại ceph3 và theo dõi đến khi cụm về `HEALTH_OK`.")
T("p", "**Tiêu chí đạt.** Mọi placement group vẫn ở trạng thái active; quorum MON vẫn còn; đọc đúng (md5 trùng) và ghi được; sau khi bật lại, cụm tự về `active+clean`.")
T("img", "report/anh/kq-uc5b.jpg", 15, "Hình 5.6: UC5b: khi ceph3 tắt, các PG vẫn active, quorum còn ceph1 và ceph2, tệp tải về trùng md5")
T("p", "**Kết quả.** Sau 30 giây, cụm báo `HEALTH_WARN` với `1/3 mons down`, `1 osds down` và 479 trên 1 626 đối tượng ở trạng thái degraded (29,459 %). Trong 111 placement group có 51 `active+undersized+degraded`, 33 `active+undersized` và 27 `active+clean`: mọi placement group đều active. Quorum còn ceph1 và ceph2. Tệp `test200.bin` tải về có md5 trùng với tệp gốc (`aa98cbcd…`), và đối tượng mới ghi thành công (Hình 5.6). ceph3 tắt tổng cộng 188 giây; khoảng 30 giây sau khi bật lại, mọi placement group trở về `active+clean`. Cụm còn cảnh báo `CEPHADM_HOST_CHECK_FAILED` do cephadm không kết nối được ceph3 trong lúc máy tắt; sau khi chạy `ceph cephadm check-host ceph3`, cụm về `HEALTH_OK` với ba MON, bốn OSD và 111 placement group `active+clean`.")
T("p", "**Nhận xét.** Lúc chạy UC5b, cụm đã có bốn máy do UC5a thực hiện trước đó. Tuy vậy kết quả không phụ thuộc vào ceph4: vì cờ `noout` đã được đặt, cụm không dựng lại mảnh bị thiếu sang ceph4, các placement group bị ảnh hưởng chỉ ở trạng thái undersized và phục vụ bằng hai mảnh còn lại. Với erasure coding 2+1 và `min_size` bằng 2, cụm ba máy mất một máy cũng cho kết quả tương tự. Ba MON còn hai nên vẫn đủ đa số. Khi ceph3 trở lại, các mảnh trên ceph3 được đồng bộ bù phần thay đổi trong lúc vắng mặt mà quản trị viên không phải can thiệp.")

T("h3", "Kiểm thử bổ sung: tăng min_size lên 3")
T("p", "Để thấy vai trò của tham số `min_size`, trong lúc ceph3 còn tắt nhóm tạm đặt `min_size` của pool dữ liệu RGW lên 3, tức yêu cầu đủ cả ba mảnh mới phục vụ, rồi thử đọc lại `test200.bin`.")
T("img", "report/anh/kq-uc5b-minsize.jpg", 15, "Hình 5.7: Khi min_size bằng 3 và thiếu một mảnh, 25 PG chuyển sang peered, không đọc được dữ liệu")
T("p", "Lệnh đọc không hoàn thành trong 25 giây; `ceph pg stat` cho thấy 25 placement group ở trạng thái `undersized+degraded+peered`, không còn active (Hình 5.7). Theo tài liệu Ceph, trạng thái peered nghĩa là placement group đã thống nhất trạng thái nhưng không phục vụ được máy khách vì chưa đủ số bản theo `min_size` [@pgstates]. Nhóm trả `min_size` về 2 ngay sau đó. Kiểm thử này cho thấy dữ liệu không mất khi thiếu một mảnh, nhưng khả năng phục vụ phụ thuộc vào cấu hình `min_size`; giá trị bằng k là điều kiện để pool erasure coding 2+1 tiếp tục phục vụ khi mất một máy.")

T("h2", "UC6: Ngưỡng và giới hạn")
T("p", "UC6 kiểm tra ba cơ chế giới hạn tài nguyên ở ba mức: quota theo bucket, rate limit theo người dùng và ngưỡng đầy của toàn cụm.")
T("h3", "Quota theo bucket")
T("p", "**Mục tiêu và các bước.** Với quota tối đa 3 đối tượng cho mỗi bucket của `quota-user` (mục 4.6), lần lượt ghi bốn đối tượng vào bucket `quota-test`. **Tiêu chí đạt:** ba đối tượng đầu được ghi, đối tượng thứ tư bị từ chối.")
T("img", "report/anh/kq-uc6-quota.jpg", 15, "Hình 5.8: UC6: quota 3 đối tượng, đối tượng thứ tư nhận 403 QuotaExceeded")
T("p", "**Kết quả.** Đối tượng 1 đến 3 nhận `200 OK`, đối tượng thứ tư nhận `403 QuotaExceeded` (Hình 5.8).")
T("h3", "Rate limit theo người dùng")
T("p", "**Mục tiêu và các bước.** Với rate limit tối đa 5 thao tác ghi mỗi phút cho `rl-user`, ghi liên tiếp mười đối tượng trong vòng một phút, tắt cơ chế tự gửi lại của aws cli để thấy ngay lỗi. **Tiêu chí đạt:** năm lần ghi đầu thành công, các lần sau bị từ chối.")
T("img", "report/anh/kq-uc6-rate.jpg", 15, "Hình 5.9: UC6: rate limit 5 lần ghi mỗi phút, từ lần ghi thứ sáu nhận 503 SlowDown")
T("p", "**Kết quả.** Lần ghi 1 đến 5 nhận `200 OK`, lần 6 đến 10 nhận `503 SlowDown` (Hình 5.9). Mã `SlowDown` là mã mà S3 dùng để yêu cầu máy khách giảm tốc độ gửi yêu cầu [@s3err].")
T("h3", "Kiểm thử bổ sung: cụm đầy")
T("p", "**Mục tiêu.** Kiểm tra Ceph tự chặn ghi khi OSD vượt ngưỡng đầy, để không làm hỏng dữ liệu. Mặc định các ngưỡng nearfull, backfillfull và full lần lượt là 0,85, 0,90 và 0,95 [@health]; với lượng dữ liệu nhỏ của lab, ghi tới 95 % mất quá nhiều thời gian, nên nhóm tạm hạ ngưỡng xuống ngay trên mức sử dụng hiện tại.")
T("p", "**Các bước.** (1) Đọc mức sử dụng lớn nhất của các OSD: 0,82 %. (2) Đặt ngưỡng nearfull, backfillfull, full lần lượt là 0,0122, 0,0142 và 0,0162, tức cao hơn mức đang dùng 0,4, 0,6 và 0,8 điểm phần trăm. (3) Ghi lần lượt các tệp 200 MB. (4) Xem `ceph health detail`. (5) Trả ngưỡng về mặc định.")
T("p", "**Tiêu chí đạt.** Khi OSD vượt ngưỡng full, lệnh ghi bị từ chối và cụm báo `OSD_FULL`; trả ngưỡng về mặc định thì cụm trở lại bình thường.")
T("img", "report/anh/kq-uc6v1.jpg", 15, "Hình 5.10: Khi vượt ngưỡng full, cụm báo HEALTH_ERR, OSD_FULL và chặn ghi")
T("p", "**Kết quả.** Tệp thứ nhất và thứ hai được ghi; tệp thứ ba bị từ chối ngay, lệnh không bị treo. `ceph health detail` báo `HEALTH_ERR` với `OSD_FULL: 3 full osd(s)` và `POOL_FULL` (Hình 5.10). Sau khi trả ngưỡng về 0,85, 0,90, 0,95, cụm về `HEALTH_OK`.")
T("p", "**Nhận xét.** Ba mức giới hạn bổ sung cho nhau: quota giới hạn lượng dữ liệu của một bucket, rate limit giới hạn tốc độ của một người dùng, còn ngưỡng full bảo vệ toàn cụm khi ổ đĩa sắp đầy. Như đã nêu ở mục 3.6, rate limit được tính trên từng tiến trình RGW nên không được xem là biện pháp chống tấn công từ chối dịch vụ.")

T("h2", "Đánh giá chung")
T("p", "Cả sáu use case đều đạt tiêu chí đề ra. Đối chiếu với mục tiêu ở mục 1.3: mục tiêu thứ nhất được chứng minh bằng UC1, UC2 và UC3, khi cùng một cụm phục vụ thư mục SMB, ổ đĩa qua mạng và kho S3, với dữ liệu đọc lại trùng md5. Mục tiêu thứ hai được chứng minh bằng UC5a và UC5b: cụm thêm máy mà không dừng dịch vụ, mất một máy vẫn đọc ghi được và tự đồng bộ khi máy trở lại. Mục tiêu thứ ba được chứng minh bằng UC4 và UC6: người dùng chỉ làm được đúng thao tác được cấp, và mức sử dụng bị giới hạn ở cả mức bucket, người dùng và toàn cụm.")
T("p", "Kết quả kiểm thử có các giới hạn sau. Mỗi use case được chạy một lần trong đợt kiểm thử chính thức, với lượng dữ liệu nhỏ (vài trăm MB), nên các con số thời gian chỉ mang tính minh họa. Toàn bộ cụm chạy trên một máy vật lý, nên tình huống “mất một máy” ở UC5b là mất một máy ảo, không phải mất nguồn điện hay mạng của máy thật. Nhóm không đo hiệu năng và không kiểm thử các thành phần ngoài phạm vi như IAM group, cổng iSCSI hay NVMe-oF.")

# ================================================================== CHƯƠNG 6
T("h1", "KẾT LUẬN")
T("h2", "Kết quả đạt được")
T("p", "Đề tài đã xây dựng thành công một nền tảng lưu trữ trên một cụm Ceph Tentacle 20.2.5 gồm bốn máy ảo, thay cho tổ hợp TrueNAS và cổng MinIO của đề gốc. Cùng một cụm phục vụ đồng thời ba kiểu lưu trữ: thư mục chia sẻ qua SMB trên CephFS, ổ đĩa RBD qua mạng IP cho máy Linux, và kho đối tượng tương thích S3 qua RGW. Sáu use case được kiểm thử trên cụm thật và đều đạt, tương ứng với ba mục tiêu của đề tài:")
T("li", "**Một nền tảng cho cả ba kiểu lưu trữ:** tệp, ổ đĩa và đối tượng được lưu và đọc lại nguyên vẹn; nhiều công cụ S3 khác nhau dùng chung một kho (UC1, UC2, UC3).")
T("li", "**Không mất dữ liệu, mở rộng không dừng dịch vụ:** thêm một máy làm dung lượng thô tăng từ 45 GiB lên 60 GiB và dữ liệu tự phân bố lại sau 88 giây; tắt một máy vẫn đọc ghi được nhờ erasure coding 2+1, chỉ tốn khoảng 1,5 lần dung lượng (UC5a, UC5b).")
T("li", "**Kiểm soát kho dùng chung:** bucket policy cấp đúng quyền chỉ đọc; quota, rate limit và ngưỡng đầy chặn việc dùng quá mức (UC4, UC6).")
T("p", "Ngoài sản phẩm, nhóm đã viết bộ runbook bảy bước cho phép dựng lại toàn bộ lab, phân tích kiến trúc theo năm góc nhìn, và kiểm chứng các khẳng định kỹ thuật bằng tài liệu Ceph đúng phiên bản, mã nguồn Ceph hoặc kết quả chạy trên lab. Qua đề tài, nhóm vận dụng được các nội dung của môn học như hệ thống tệp và RAID (so sánh với erasure coding), sao lưu và phục hồi (snapshot, khả năng chịu lỗi), lưu trữ đám mây (giao thức S3) và container (cephadm chạy mọi tiến trình trong container).")
T("h2", "Hạn chế")
T("li", "Toàn bộ cụm chạy trên một máy tính xách tay, nên không có tính sẵn sàng cao ở mức phần cứng: máy thật hỏng thì cả cụm ngừng.")
T("li", "Cấu hình erasure coding 2+1 chỉ chịu được mất một máy; hai máy hỏng cùng lúc thì dữ liệu đối tượng không đọc được.")
T("li", "Phân quyền S3 mới được kiểm thử bằng bucket policy; phân quyền theo nhóm người dùng trong tài khoản RGW mới dừng ở mức cơ chế.")
T("li", "RGW phục vụ qua HTTP, chưa cấu hình HTTPS; lưu trữ khối mới phục vụ máy Linux có trình điều khiển Ceph.")
T("li", "Chưa đo hiệu năng (thông lượng, độ trễ) và chưa kiểm thử với lượng dữ liệu lớn.")
T("h2", "Hướng phát triển")
T("li", "Triển khai tài khoản, nhóm người dùng và policy theo kiểu IAM của RGW để phân quyền theo vai trò cho nhiều người dùng.")
T("li", "Cấu hình HTTPS cho RGW và bật chế độ mã hóa đường truyền của giao thức messenger v2.")
T("li", "Thêm cổng NVMe-oF để cấp ổ đĩa cho máy VMware, và dùng `rbd-wnbd` cho máy Windows.")
T("li", "Đưa cụm lên nhiều máy vật lý, tăng số máy để dùng cấu hình erasure coding chịu được mất hai máy (ví dụ k=2, m=2 với bốn máy trở lên).")
T("li", "Bổ sung giám sát bằng Prometheus và Grafana, và đo hiệu năng bằng các công cụ như `rados bench`, `fio`.")

# ================================================================== TRANG ĐẦU
TOMTAT = [
 "Đề tài “Xây dựng dịch vụ lưu trữ và cổng lưu trữ (block, file, object) trên một cụm Ceph” giải quyết bài toán của một tổ chức nhỏ cần ba kiểu lưu trữ khác nhau: thư mục dùng chung cho nhân viên, ổ đĩa cho máy chủ và kho đối tượng cho ứng dụng. Thay vì dùng một thiết bị riêng cho mỗi nhu cầu như đề gốc (TrueNAS và cổng MinIO), nhóm dùng một cụm Ceph duy nhất theo hướng lưu trữ định nghĩa bằng phần mềm.",
 "Nhóm dựng cụm Ceph Tentacle 20.2.5 gồm bốn máy ảo Ubuntu 22.04 trên một máy tính xách tay chạy Kali Linux và KVM, cài đặt bằng cephadm. Cụm cung cấp thư mục chia sẻ SMB trên CephFS thông qua Samba, ổ đĩa RBD qua mạng IP cho máy Linux, và kho đối tượng tương thích S3 thông qua Ceph Object Gateway. Dữ liệu đối tượng được bảo vệ bằng erasure coding 2+1, các dữ liệu còn lại bằng ba bản sao. Kiến trúc hệ thống được phân tích theo năm góc nhìn nghiệp vụ, ứng dụng, tích hợp, hạ tầng và triển khai.",
 "Sáu use case được kiểm thử trên cụm thật và đều đạt: chia sẻ tệp qua SMB, cấp ổ đĩa qua mạng, một kho S3 cho nhiều chương trình, phân quyền bằng bucket policy, thay đổi số node (thêm một máy làm dung lượng thô tăng từ 45 GiB lên 60 GiB sau 88 giây phân bố lại; tắt một máy vẫn đọc đúng dữ liệu), và giới hạn tài nguyên bằng quota, rate limit, ngưỡng đầy. Hạn chế chính là toàn bộ cụm nằm trên một máy vật lý và cấu hình erasure coding 2+1 chỉ chịu được mất một máy.",
]

VIETTAT = [
 ["AWS", "Amazon Web Services", "Dịch vụ điện toán đám mây của Amazon"],
 ["CLI", "Command-Line Interface", "Giao diện dòng lệnh"],
 ["CPU", "Central Processing Unit", "Bộ xử lý trung tâm"],
 ["CRUSH", "Controlled Replication Under Scalable Hashing", "Thuật toán tính vị trí đặt dữ liệu của Ceph"],
 ["EC", "Erasure Coding", "Chia dữ liệu thành mảnh kèm mảnh mã hóa để phục hồi"],
 ["FC", "Fibre Channel", "Mạng chuyên dụng cho lưu trữ"],
 ["HTTP", "Hypertext Transfer Protocol", "Giao thức truyền siêu văn bản"],
 ["HTTPS", "HTTP Secure", "HTTP có mã hóa"],
 ["IAM", "Identity and Access Management", "Quản lý danh tính và quyền truy cập"],
 ["IP", "Internet Protocol", "Giao thức Internet"],
 ["iSCSI", "Internet Small Computer System Interface", "Truyền lệnh ổ đĩa SCSI qua mạng TCP/IP"],
 ["JSON", "JavaScript Object Notation", "Định dạng dữ liệu dạng văn bản"],
 ["KVM", "Kernel-based Virtual Machine", "Công nghệ ảo hóa trong nhân Linux"],
 ["MAC", "Media Access Control", "Địa chỉ phần cứng của card mạng"],
 ["MD5", "Message-Digest Algorithm 5", "Hàm băm, dùng để kiểm tra tệp còn nguyên vẹn"],
 ["MDS", "Metadata Server", "Tiến trình quản lý metadata của CephFS"],
 ["MGR", "Manager", "Tiến trình quản lý, chạy dashboard của Ceph"],
 ["MON", "Monitor", "Tiến trình giữ bản đồ cụm Ceph"],
 ["NAS", "Network Attached Storage", "Thiết bị lưu trữ tệp qua mạng"],
 ["NAT", "Network Address Translation", "Chuyển đổi địa chỉ mạng"],
 ["NVMe-oF", "NVMe over Fabrics", "Truyền lệnh ổ đĩa NVMe qua mạng"],
 ["OSD", "Object Storage Daemon", "Tiến trình lưu dữ liệu trên một ổ đĩa"],
 ["PG", "Placement Group", "Nhóm đối tượng dùng để đặt dữ liệu lên OSD"],
 ["POSIX", "Portable Operating System Interface", "Chuẩn giao diện hệ điều hành kiểu Unix"],
 ["RADOS", "Reliable Autonomic Distributed Object Store", "Kho đối tượng phân tán, nền tảng của Ceph"],
 ["RAID", "Redundant Array of Independent Disks", "Gộp nhiều ổ đĩa để tăng dung lượng, độ an toàn"],
 ["RAM", "Random Access Memory", "Bộ nhớ trong"],
 ["RBAC", "Role-Based Access Control", "Phân quyền theo vai trò"],
 ["RBD", "RADOS Block Device", "Ổ đĩa khối của Ceph"],
 ["REST", "Representational State Transfer", "Kiểu giao diện lập trình trên HTTP"],
 ["RGW", "RADOS Gateway (Ceph Object Gateway)", "Cổng lưu trữ đối tượng của Ceph"],
 ["S3", "Simple Storage Service", "Dịch vụ, giao thức lưu trữ đối tượng của AWS"],
 ["SAN", "Storage Area Network", "Mạng lưu trữ khối"],
 ["SDS", "Software-Defined Storage", "Lưu trữ định nghĩa bằng phần mềm"],
 ["SigV4", "Signature Version 4", "Quy trình ký yêu cầu của AWS"],
 ["SMB", "Server Message Block", "Giao thức chia sẻ tệp qua mạng"],
 ["SSH", "Secure Shell", "Giao thức đăng nhập từ xa có mã hóa"],
 ["TCP", "Transmission Control Protocol", "Giao thức điều khiển truyền vận"],
 ["UC", "Use case", "Tình huống sử dụng"],
 ["URL", "Uniform Resource Locator", "Địa chỉ tài nguyên trên mạng"],
 ["vCPU", "Virtual CPU", "CPU ảo cấp cho máy ảo"],
 ["VM", "Virtual Machine", "Máy ảo"],
 ["YAML", "YAML Ain't Markup Language", "Định dạng tệp cấu hình dạng văn bản"],
]
