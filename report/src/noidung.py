# Nội dung Mở đầu, ch.1, ch.2 (Phiên E1). Cú pháp nội dòng: **đậm**, *nghiêng*, `mã`, [@khoa] = trích dẫn.
# Khối: ("title",t) ("h1",t) ("h2",t) ("h3",t) ("p",t) ("li",t) ("cap",t) ("table",[hàng...]) ("note",t)

REFS = {
 "deban": 'D. Nguyễn, "Project 2 – Building up Storage Services and Storage Gateway," slide đề tài môn NT132 – Quản trị mạng và hệ thống, Trường Đại học Công nghệ Thông tin, ĐHQG-HCM, 2026.',
 "intro": 'Ceph Project, "Intro to Ceph," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/start/ (truy cập 18/12/2026).',
 "cephio": 'Ceph Foundation, "Ceph.io Home," *ceph.io*. [Online]. Available: https://ceph.io/en/ (truy cập 18/12/2026).',
 "discover": 'Ceph Foundation, "Discover," *ceph.io*. [Online]. Available: https://ceph.io/en/discover/ (truy cập 18/12/2026).',
 "arch": 'Ceph Project, "Architecture," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/architecture/ (truy cập 18/12/2026).',
 "cephadm": 'Ceph Project, "Cephadm," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/cephadm/ (truy cập 18/12/2026).',
 "rfc7143": 'M. Chadalapaka, J. Satran, K. Meth, and D. Black, "Internet Small Computer System Interface (iSCSI) Protocol (Consolidated)," IETF RFC 7143, Apr. 2014.',
 "rbd": 'Ceph Project, "Ceph Block Device," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/rbd/ (truy cập 18/12/2026).',
 "rbdko": 'Ceph Project, "Kernel Module Operations," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/rbd/rbd-ko/ (truy cập 18/12/2026).',
 "msgr2": 'Ceph Project, "Messenger v2," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/rados/configuration/msgr2/ (truy cập 18/12/2026).',
 "netref": 'Ceph Project, "Network Configuration Reference," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/rados/configuration/network-config-ref/ (truy cập 18/12/2026).',
 "iscsi": 'Ceph Project, "Ceph iSCSI Gateway," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/rbd/iscsi-overview/ (truy cập 18/12/2026).',
 "nvmeof": 'Ceph Project, "Ceph NVMe-oF Gateway," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/rbd/nvmeof-overview/ (truy cập 18/12/2026).',
 "rbdwin": 'Ceph Project, "RBD on Windows," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/rbd/rbd-windows/ (truy cập 18/12/2026).',
 "cephfs": 'Ceph Project, "Ceph File System," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/cephfs/ (truy cập 18/12/2026).',
 "smb": 'Ceph Project, "File System Shares Over SMB," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/mgr/smb/ (truy cập 18/12/2026).',
 "s3what": 'Amazon Web Services, "What is Amazon S3?," *Amazon S3 User Guide*. [Online]. Available: https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html (truy cập 18/12/2026).',
 "s3keys": 'Amazon Web Services, "Naming Amazon S3 objects," *Amazon S3 User Guide*. [Online]. Available: https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-keys.html (truy cập 18/12/2026).',
 "s3meta": 'Amazon Web Services, "Working with object metadata," *Amazon S3 User Guide*. [Online]. Available: https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingMetadata.html (truy cập 18/12/2026).',
 "listv2": 'Amazon Web Services, "ListObjectsV2," *Amazon S3 API Reference*. [Online]. Available: https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectsV2.html (truy cập 18/12/2026).',
 "rgw": 'Ceph Project, "Ceph Object Gateway," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/radosgw/ (truy cập 18/12/2026).',
 "sigv4": 'Amazon Web Services, "AWS Signature Version 4 for API requests," *IAM User Guide*. [Online]. Available: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_sigv.html (truy cập 18/12/2026).',
 "pools": 'Ceph Project, "Pools," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/rados/operations/pools/ (truy cập 18/12/2026).',
 "ec": 'Ceph Project, "Erasure code," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/rados/operations/erasure-code/ (truy cập 18/12/2026).',
 "usermgmt": 'Ceph Project, "User Management," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/rados/operations/user-management/ (truy cập 18/12/2026).',
 "policies": 'Amazon Web Services, "Policies and permissions in AWS Identity and Access Management," *IAM User Guide*. [Online]. Available: https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html (truy cập 18/12/2026).',
 "evallogic": 'Amazon Web Services, "How AWS enforcement code logic evaluates requests to allow or deny access," *IAM User Guide*. [Online]. Available: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html (truy cập 18/12/2026).',
 "bucketpol": 'Ceph Project, "Bucket Policies," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/radosgw/bucketpolicy/ (truy cập 18/12/2026).',
 "account": 'Ceph Project, "User Accounts," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/radosgw/account/ (truy cập 18/12/2026).',
 "rgwiam": 'Ceph Project, "Ceph Object Gateway IAM API," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/radosgw/iam/ (truy cập 18/12/2026).',
 "groups": 'Amazon Web Services, "IAM user groups," *IAM User Guide*. [Online]. Available: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_groups.html (truy cập 18/12/2026).',
 "abac": 'Amazon Web Services, "Define permissions based on attributes with ABAC authorization," *IAM User Guide*. [Online]. Available: https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction_attribute-based-access-control.html (truy cập 18/12/2026).',
 "bestpr": 'Amazon Web Services, "Security best practices in IAM," *IAM User Guide*. [Online]. Available: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html (truy cập 18/12/2026).',
 "dashboard": 'Ceph Project, "Ceph Dashboard," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/mgr/dashboard/ (truy cập 18/12/2026).',
 "acsrc": 'Ceph Project, "src/pybind/mgr/dashboard/services/access_control.py" và "src/pybind/mgr/dashboard/security.py," mã nguồn Ceph, tag v20.2.5. [Online]. Available: https://github.com/ceph/ceph/tree/v20.2.5 (truy cập 16/12/2026).',
 "rgwadmin": 'Ceph Project, "Admin Guide," *Ceph Documentation (Tentacle)*. [Online]. Available: https://docs.ceph.com/en/tentacle/radosgw/admin/ (truy cập 18/12/2026).',
}

C = []
def T(*b): C.append(b)

# ------------------------------------------------------------------ MỞ ĐẦU
T("title", "MỞ ĐẦU")
T("hp", "Lý do chọn đề tài")
T("p", "Dữ liệu của một tổ chức ngày nay tồn tại dưới nhiều dạng: tài liệu văn phòng được nhân viên dùng chung, cơ sở dữ liệu của các máy chủ ứng dụng, hình ảnh và tệp sao lưu do phần mềm tự sinh ra. Mỗi dạng dữ liệu cần một cách lưu trữ và truy cập riêng. Nếu mỗi nhu cầu được đáp ứng bằng một thiết bị riêng, tổ chức phải quản trị, sao lưu và mở rộng nhiều hệ thống tách rời nhau. Hướng tiếp cận *lưu trữ định nghĩa bằng phần mềm* (Software-Defined Storage, SDS) giải quyết vấn đề này bằng cách dùng phần mềm gom ổ đĩa của nhiều máy chủ thông thường thành một kho chung, phục vụ được nhiều kiểu truy cập.")
T("p", "Đề tài gắn trực tiếp với nội dung môn NT132 – Quản trị mạng và hệ thống, cụ thể là các chương RAID và hệ thống tệp, sao lưu và phục hồi, máy chủ và lưu trữ đám mây, container. Thực hiện đề tài giúp nhóm vận dụng các kiến thức đó trên một hệ thống lưu trữ thực tế thay vì chỉ học lý thuyết.")
T("hp", "Đề tài gốc và điều chỉnh")
T("p", "Đề tài gốc mang tên \"Building up Storage Services and Storage Gateway\", yêu cầu dựng một hệ thống gồm NAS (TrueNAS), kho đối tượng theo chuẩn S3 và cổng lưu trữ MinIO, sau đó kiểm thử các tình huống chia sẻ tệp qua SMB, truy cập S3, phân quyền IAM, erasure coding, ngưỡng và giới hạn [@deban]. Theo định hướng của giảng viên, do MinIO đã loại bỏ chế độ gateway, nhóm dùng Ceph thay thế và chỉ dùng Ceph, không dùng TrueNAS. Vì vậy toàn bộ đề tài được hiện thực trên **một cụm Ceph** phục vụ đồng thời ba kiểu lưu trữ block, file và object.")
T("hp", "Phương pháp thực hiện")
T("li", "**Nghiên cứu tài liệu:** đọc tài liệu chính thức của Ceph đúng phiên bản Tentacle, mã nguồn Ceph khi tài liệu chưa rõ, và tài liệu S3/IAM của Amazon Web Services (AWS) cho phần giao thức S3.")
T("li", "**Thực nghiệm:** dựng một cụm Ceph Tentacle 20.2.5 gồm bốn máy ảo trên một máy tính xách tay, viết tài liệu hướng dẫn (runbook) cho từng bước.")
T("li", "**Kiểm thử theo tình huống sử dụng (use case):** sáu use case (UC1 đến UC6, trong đó UC5 gồm hai phần UC5a và UC5b) được kiểm trên cụm thật, mỗi kết quả được đối chiếu với tài liệu.")
T("hp", "Bố cục báo cáo")
T("p", "Ngoài phần Mở đầu, báo cáo gồm sáu chương. Chương 1 trình bày ngữ cảnh, phạm vi, mục tiêu và lợi ích của đề tài. Chương 2 trình bày cơ sở lý thuyết: ba kiểu lưu trữ, SDS, Ceph, giao thức S3, cổng lưu trữ, nhân bản và erasure coding, cơ chế kiểm soát truy cập. Chương 3 phân tích kiến trúc hệ thống theo các góc nhìn nghiệp vụ, ứng dụng, tích hợp, hạ tầng và triển khai. Chương 4 trình bày quá trình hiện thực. Chương 5 trình bày kết quả kiểm thử các use case. Chương 6 tổng kết kết quả, nêu hạn chế và hướng phát triển.")

# ------------------------------------------------------------------ CHƯƠNG 1
T("h1", "TỔNG QUAN ĐỀ TÀI")
T("p", "Chương này mô tả bối cảnh dẫn tới đề tài, xác định phạm vi thực hiện, các mục tiêu và lợi ích mong đợi, các bên liên quan và yêu cầu bảo mật của hệ thống.")

T("h2", "Ngữ cảnh")
T("p", "Để trình bày cụ thể, nhóm sử dụng một **kịch bản giả định**: một công ty quy mô nhỏ, khoảng 50 nhân viên, tự vận hành hạ tầng công nghệ thông tin. Công ty có ba nhu cầu lưu trữ khác nhau:")
T("li", "Nhân viên phòng kế toán cần một **thư mục dùng chung** để cùng mở và chỉnh sửa báo cáo, bảng tính.")
T("li", "Máy chủ chạy phần mềm nghiệp vụ cần **thêm ổ đĩa** vì dữ liệu tăng, trong khi máy đã hết khe cắm ổ.")
T("li", "Trang web bán hàng cần một **kho lưu ảnh sản phẩm** mà ứng dụng gọi được qua mạng, theo chuẩn S3 mà nhiều công cụ có sẵn đã hỗ trợ.")
T("p", "Nếu mỗi nhu cầu được đáp ứng bằng một sản phẩm riêng, chẳng hạn một NAS cho thư mục chung, ổ đĩa gắn riêng cho máy chủ và một dịch vụ S3 của nhà cung cấp đám mây, công ty gặp ba vấn đề. Thứ nhất, mỗi kho phải được quản trị, sao lưu và mở rộng riêng. Một NAS truyền thống chỉ mở rộng được tới giới hạn của chính thiết bị đó, và khi thiết bị hỏng thì toàn bộ dữ liệu tệp không truy cập được. Thứ hai, kho dùng chung cho nhiều người và nhiều ứng dụng dễ bị cấp quyền quá rộng, và một người dùng có thể chiếm hết dung lượng hoặc làm quá tải dịch vụ. Thứ ba, cách chịu lỗi đơn giản nhất là giữ ba bản sao của dữ liệu, khi đó chỉ một phần ba dung lượng ổ đĩa được dùng cho dữ liệu thật. Ngoài ra, dùng dịch vụ đám mây công cộng khiến công ty phụ thuộc vào kết nối Internet và phát sinh chi phí theo dung lượng.")
T("p", "Từ đó, công ty cần một nền tảng lưu trữ đáp ứng ba yêu cầu: phục vụ được cả ba kiểu lưu trữ trên cùng một hệ thống; tiếp tục hoạt động khi hỏng một máy và mở rộng được bằng cách thêm máy; kiểm soát được ai được đọc, ghi dữ liệu nào và mỗi người được dùng bao nhiêu tài nguyên.")

T("h2", "Phạm vi")
T("p", "Đề tài dựng **một cụm Ceph** đóng vai trò nền tảng lưu trữ nói trên. Phạm vi được xác định như sau.")
T("p", "**Trong phạm vi:**")
T("li", "Nền tảng: một cụm Ceph Tentacle 20.2.5, cài đặt bằng công cụ cephadm, gồm ba máy chủ lưu trữ (ceph1, ceph2, ceph3); máy thứ tư (ceph4) được thêm vào trong quá trình kiểm thử để minh họa khả năng mở rộng.")
T("li", "Lưu trữ tệp: hệ thống tệp CephFS, chia sẻ cho máy người dùng qua giao thức SMB bằng Samba do module `smb` của Ceph triển khai.")
T("li", "Lưu trữ khối: cấp một ổ đĩa RBD cho máy Linux qua mạng IP.")
T("li", "Lưu trữ đối tượng: Ceph Object Gateway (RGW) cung cấp giao diện tương thích S3 cho nhiều công cụ khách.")
T("li", "Các tính năng được kiểm thử: phân quyền truy cập bucket bằng bucket policy, erasure coding, thay đổi số máy trong cụm (thêm một máy, tắt một máy), hạn mức dung lượng (quota) và giới hạn tốc độ (rate limit).")
T("li", "Môi trường: một máy tính xách tay chạy Kali Linux, ảo hóa bằng KVM, bốn máy ảo Ubuntu Server 22.04; quy mô phòng thí nghiệm (lab).")
T("p", "**Ngoài phạm vi:**")
T("li", "TrueNAS và cổng MinIO của đề gốc (đã thay bằng Ceph như trình bày ở phần Mở đầu).")
T("li", "Cổng iSCSI và NVMe-oF cho lưu trữ khối; RBD làm ổ đĩa cho máy ảo (thuộc đề tài Proxmox).")
T("li", "Tài khoản (account), nhóm người dùng (group) và vai trò tạm thời (AssumeRole) theo kiểu IAM của RGW: chỉ trình bày ở mức lý thuyết (mục 2.7).")
T("li", "Gỡ máy có kế hoạch (drain), Samba dạng cụm, sao chép dữ liệu giữa nhiều địa điểm (multisite).")
T("li", "Đo hiệu năng và vận hành ở môi trường sản xuất: toàn bộ cụm chạy trên một máy vật lý nên không có tính sẵn sàng cao ở mức phần cứng.")

T("h2", "Mục tiêu")
T("p", "Đề tài đặt ra ba mục tiêu, mỗi mục tiêu giải quyết một nhóm vấn đề nêu ở mục 1.1:")
T("li", "**Mục tiêu thứ nhất:** dựng một nền tảng lưu trữ tự vận hành bằng Ceph, phục vụ cả lưu trữ khối, lưu trữ tệp qua SMB và lưu trữ đối tượng qua S3, thay cho vai trò của TrueNAS và cổng MinIO.")
T("li", "**Mục tiêu thứ hai:** bảo đảm dữ liệu không bị mất khi hỏng một máy và nền tảng mở rộng được bằng cách thêm máy mà không phải dừng dịch vụ.")
T("li", "**Mục tiêu thứ ba:** kiểm soát việc dùng chung kho lưu trữ: phân quyền truy cập bucket bằng bucket policy, giới hạn tài nguyên bằng quota và rate limit.")
T("p", "Ba mục tiêu nối tiếp nhau: mục tiêu thứ nhất tạo ra một nền tảng chung cho cả ba kiểu lưu trữ; mục tiêu thứ hai làm cho nền tảng đó bền vững khi có sự cố và lớn dần theo nhu cầu; mục tiêu thứ ba làm cho nền tảng an toàn khi nhiều người và nhiều ứng dụng cùng sử dụng.")

T("h2", "Lợi ích")
T("p", "Nếu được triển khai, nền tảng mang lại ba lợi ích. Mỗi lợi ích được chứng minh bằng một hoặc nhiều use case ở chương 5, và chỉ được phát biểu trong giới hạn đã kiểm thử. Use case UC5 “Thay đổi số node” gồm hai phần: UC5a thêm máy để kho lớn dần, UC5b tắt một máy để kiểm tra dữ liệu không mất. Hai phần được gộp chung một số vì có cùng cơ chế: Ceph tính vị trí đặt dữ liệu bằng thuật toán CRUSH từ danh sách máy hiện có, nên khi danh sách này thay đổi, cụm tự tính lại mà không cần cấu hình thủ công (mục 2.3.3).")
T("li", "**Giảm rủi ro mất dữ liệu.** Dữ liệu được chia thành nhiều mảnh nằm trên nhiều máy. Khi một máy ngừng hoạt động, người dùng vẫn đọc và ghi được, và cụm tự phục hồi khi máy hoạt động trở lại. Với erasure coding, cụm tốn ít dung lượng hơn so với giữ ba bản sao. Lợi ích này có giới hạn: cụm lab nằm trên một máy vật lý, và cấu hình erasure coding 2+1 chỉ chịu được mất một máy. Minh chứng: UC5b.")
T("li", "**Một nền tảng mở cho mọi kiểu dữ liệu, lớn dần theo nhu cầu.** Cùng một cụm phục vụ thư mục chia sẻ SMB, ổ đĩa qua mạng và kho S3 dùng được với các công cụ có sẵn như aws cli, rclone, boto3, không cần thuê dịch vụ đám mây. Thêm máy là thêm dung lượng mà không dừng dịch vụ. Nhóm chỉ khẳng định những khả năng đã kiểm thử, không khẳng định tương thích hoàn toàn với Amazon S3. Minh chứng: UC1, UC2, UC3 và UC5a.")
T("li", "**Kiểm soát truy cập và tài nguyên.** Mỗi người dùng hoặc ứng dụng chỉ thực hiện được đúng những thao tác được cấp; không ai chiếm hết dung lượng hay làm quá tải dịch vụ. Rate limit của RGW giới hạn theo từng người dùng hoặc bucket trên từng tiến trình RGW, vì vậy không được xem là biện pháp chống tấn công từ chối dịch vụ. Minh chứng: UC4 và UC6.")

T("h2", "Các bên liên quan")
T("p", "Bảng 1.1 liệt kê các bên liên quan trong kịch bản giả định, nhu cầu của từng bên và dịch vụ của nền tảng đáp ứng nhu cầu đó.")
T("cap", "Bảng 1.1: Các bên liên quan và nhu cầu")
T("table", [
 ["Bên liên quan", "Nhu cầu", "Dịch vụ đáp ứng"],
 ["Ban giám đốc", "Chi phí hợp lý, dữ liệu an toàn, không phụ thuộc dịch vụ trả phí", "Một cụm Ceph mã nguồn mở trên máy chủ thông thường; erasure coding"],
 ["Quản trị viên hệ thống", "Vận hành, giám sát, mở rộng một hệ thống thay vì nhiều hệ thống", "Công cụ cephadm, dashboard của Ceph, thêm máy vào cụm"],
 ["Nhân viên các phòng ban", "Thư mục dùng chung, mở như một ổ đĩa trên máy", "Chia sẻ SMB trên CephFS"],
 ["Máy chủ ứng dụng", "Thêm ổ đĩa khi hết dung lượng", "Ổ đĩa RBD qua mạng IP"],
 ["Lập trình viên ứng dụng", "Kho lưu ảnh, tệp sao lưu gọi được qua giao diện lập trình", "Kho S3 qua RGW, phân quyền bằng bucket policy, quota, rate limit"],
], [2300, 3200, 3200])

T("h2", "Yêu cầu bảo mật")
T("p", "Từ ngữ cảnh ở mục 1.1, hệ thống cần đáp ứng các yêu cầu bảo mật sau:")
T("li", "**Xác thực:** mọi máy khách và người dùng phải chứng minh danh tính trước khi truy cập dữ liệu.")
T("li", "**Phân quyền theo đặc quyền tối thiểu (least privilege):** mỗi người dùng chỉ được cấp đúng những quyền cần cho công việc [@bestpr]; ví dụ người chỉ cần xem ảnh thì không được ghi hay xóa.")
T("li", "**Giới hạn tài nguyên:** không người dùng nào được chiếm hết dung lượng hoặc gửi quá nhiều yêu cầu làm ảnh hưởng người khác.")
T("li", "**Tính sẵn sàng:** dữ liệu vẫn truy cập được khi một máy trong cụm gặp sự cố.")

T("h2", "Giải pháp bảo mật")
T("p", "Ceph đáp ứng các yêu cầu trên bằng nhiều lớp. Lớp CephX xác thực từng máy khách nói chuyện trực tiếp với cụm và giới hạn quyền của máy khách đó; ví dụ máy Linux dùng ổ RBD chỉ được cấp quyền trên đúng pool chứa ổ đĩa. Đối với kho S3, RGW phân quyền theo mô hình chính sách (policy) của AWS IAM, kết hợp quota và rate limit để giới hạn tài nguyên; trong đề tài, nhóm phân quyền S3 bằng bucket policy. Giao diện quản trị dashboard có cơ chế phân quyền theo vai trò (role) riêng. Tính sẵn sàng được bảo đảm bằng cách phân tán dữ liệu kèm mảnh dự phòng trên nhiều máy. Cơ sở lý thuyết của các cơ chế này được trình bày ở mục 2.6 và 2.7; cách nhóm áp dụng được phân tích ở chương 3.")

# ------------------------------------------------------------------ CHƯƠNG 2
T("h1", "CƠ SỞ LÍ THUYẾT")
T("p", "Chương này trình bày các khái niệm nền tảng cần thiết để hiểu hệ thống của nhóm. Mục 2.1 phân biệt ba kiểu lưu trữ block, file và object. Các mục tiếp theo lần lượt trình bày SDS, kiến trúc Ceph, giao thức S3, khái niệm cổng lưu trữ, hai cơ chế bảo vệ dữ liệu là nhân bản và erasure coding, và cuối cùng là các cơ chế kiểm soát truy cập.")

T("h2", "Ba kiểu lưu trữ dữ liệu")
T("p", "Ba kiểu lưu trữ khác nhau ở **đơn vị dữ liệu** mà máy khách nhìn thấy và **cách máy khách gọi tới dữ liệu**: lưu trữ khối cung cấp một ổ đĩa trống, lưu trữ tệp cung cấp cây thư mục, còn lưu trữ đối tượng cung cấp các đối tượng được gọi theo tên.")

T("h3", "Lưu trữ khối (block storage)")
T("p", "Lưu trữ khối cung cấp cho máy khách một ổ đĩa thô, gồm các khối dữ liệu có kích thước cố định. Hệ thống lưu trữ không biết bên trong các khối chứa tệp gì; máy khách tự định dạng (format) ổ đĩa bằng một hệ thống tệp như ext4 hay NTFS và tự quản lý tệp bên trong.")
T("p", "Ví dụ điển hình là mạng lưu trữ SAN (Storage Area Network) trong doanh nghiệp. Khi máy chủ hết chỗ cắm thêm ổ, doanh nghiệp dùng một tủ đĩa chứa hàng trăm ổ cứng. Người quản trị cắt từ tủ đĩa một ổ logic, chẳng hạn 5 TB, rồi nối sang máy chủ. Máy chủ nhìn thấy ổ logic đó như một ổ cứng trống vừa được cắm thêm, định dạng rồi sử dụng như ổ của chính mình. Đường nối giữa tủ đĩa và máy chủ thường dùng một trong các công nghệ sau:")
T("li", "**Fibre Channel (FC):** một mạng chuyên dụng cho lưu trữ, cần card và bộ chuyển mạch riêng.")
T("li", "**iSCSI:** chuyển các lệnh đọc, ghi ổ đĩa SCSI qua mạng TCP/IP thông thường [@rfc7143].")
T("li", "**NVMe over Fabrics (NVMe-oF):** chuyển lệnh của chuẩn ổ đĩa NVMe qua mạng, trong đó có biến thể chạy trên TCP (NVMe/TCP).")
T("p", "Ceph cung cấp lưu trữ khối dưới dạng **RBD** (RADOS Block Device). Máy khách giao tiếp với cụm thông qua module trong nhân Linux (krbd) hoặc thư viện `librbd` [@rbd], [@rbdko]. Cách nối này khác SAN ở chỗ không dùng FC cũng không dùng iSCSI: máy khách dùng **giao thức riêng của Ceph** (messenger v2) chạy trên TCP/IP [@arch], [@msgr2]. Trước tiên máy khách hỏi tiến trình Monitor của cụm, mặc định ở cổng 3300 (hoặc 6789 với giao thức cũ), để lấy bản đồ cụm; sau đó máy khách tự tính vị trí của từng phần dữ liệu và gửi trực tiếp tới các tiến trình OSD, mặc định nằm trong dải cổng 6800–7568 [@netref]. Như vậy, ổ đĩa RBD đi tới máy khách **qua mạng IP**, và máy khách nói chuyện cùng lúc với nhiều máy lưu trữ thay vì một bộ điều khiển trung tâm như tủ đĩa SAN.")
T("p", "Đối với máy không có trình điều khiển Ceph, Ceph cung cấp cổng iSCSI và cổng NVMe-oF để xuất ổ RBD theo giao thức chuẩn. Tài liệu Ceph cho biết cổng iSCSI chỉ còn được bảo trì từ tháng 11/2022 [@iscsi]; cổng NVMe-oF là hướng thay thế, hỗ trợ máy khách Linux và VMware [@nvmeof]. Máy Windows có thể dùng công cụ `rbd-wnbd` [@rbdwin]. Các cách này nằm ngoài phạm vi đề tài.")

T("h3", "Lưu trữ tệp (file storage)")
T("p", "Lưu trữ tệp tổ chức dữ liệu thành **cây thư mục**. Mỗi tệp có một đường dẫn duy nhất, ví dụ `Z:\\Ke toan\\2026\\bao-cao-thang-12.xlsx`, và nhiều người dùng có thể cùng truy cập một tệp. Có thể hình dung lưu trữ tệp như một tủ hồ sơ chung của văn phòng: tủ chia thành ngăn, mỗi ngăn chứa các bìa hồ sơ, trong bìa là từng tờ giấy; muốn lấy một tờ giấy, người dùng phải mở đúng ngăn, đúng bìa. Khác với lưu trữ khối, hệ thống lưu trữ tệp tự quản lý tệp và thư mục; người dùng mở ra là dùng ngay, không phải định dạng ổ đĩa.")
T("p", "Thiết bị cung cấp lưu trữ tệp qua mạng thường được gọi là NAS (Network Attached Storage). Máy Windows truy cập thư mục dùng chung qua giao thức **SMB** (Server Message Block), và thư mục đó xuất hiện như một ổ mạng. Mỗi tệp cũng có siêu dữ liệu (metadata) như tên, kích thước, quyền truy cập và thời gian sửa đổi.")
T("p", "Ceph cung cấp lưu trữ tệp bằng **CephFS**, một hệ thống tệp tuân theo chuẩn POSIX, xây dựng trên kho đối tượng phân tán RADOS. Metadata của tệp được lưu trong một pool riêng và do các tiến trình Metadata Server (MDS) phục vụ, còn nội dung tệp nằm ở các OSD [@cephfs]. Để máy Windows dùng được CephFS, module `smb` của Ceph triển khai và quản lý các dịch vụ Samba, chia sẻ CephFS qua giao thức SMB [@smb].")

T("h3", "Lưu trữ đối tượng (object storage)")
T("p", "Lưu trữ đối tượng lưu dữ liệu thành các **đối tượng** (object) nằm trong các **bucket**. Mỗi đối tượng gồm dữ liệu và metadata, và được xác định duy nhất trong bucket bằng một **khóa** (key), tức tên của đối tượng [@s3what]. Không gian tên của bucket là phẳng, không có cây thư mục; các \"thư mục\" mà công cụ hiển thị thực chất được suy ra từ tiền tố của tên đối tượng [@s3keys]. Metadata gồm phần do hệ thống quản lý (kích thước, thời gian tạo…) và phần do người dùng tự đặt dưới dạng cặp khóa–giá trị [@s3meta]. Ứng dụng gửi và lấy đối tượng qua giao thức HTTP theo kiểu REST [@s3what].")
T("p", "Cách hoạt động của lưu trữ đối tượng có thể so sánh với quầy giữ đồ ở siêu thị. Khách gửi túi và nhận một tấm vé có số; túi được gắn thẻ ghi ngày gửi và loại đồ; khi lấy lại, khách chỉ cần đưa đúng số vé mà không cần biết túi nằm ở kệ nào. Trong phép so sánh này, túi là dữ liệu, thẻ là metadata và số vé là khóa. Khi quầy hết chỗ, nhân viên chỉ cần kê thêm kệ. Tương tự, kho đối tượng mở rộng bằng cách thêm máy, nên có thể chứa tới hàng petabyte (1 PB = 1.000 TB) dữ liệu. Ví dụ thực tế là ảnh mà người dùng đăng lên một trang web: mỗi ảnh có một đường dẫn riêng, và ứng dụng gọi đúng đường dẫn đó để hiển thị ảnh.")
T("p", "Ưu điểm của lưu trữ đối tượng là lấy dữ liệu theo khóa mà không phải duyệt qua cây thư mục, và mở rộng dễ dàng. Tuy nhiên, giao diện S3 không tìm kiếm theo nội dung hay theo metadata: thao tác liệt kê đối tượng chỉ lọc được theo tiền tố của khóa [@listv2]. Muốn tìm theo metadata, hệ thống cần thêm một thành phần lập chỉ mục riêng. Ceph cung cấp lưu trữ đối tượng bằng **RGW** (Ceph Object Gateway), trình bày ở mục 2.5.")
T("p", "Tóm lại, ba kiểu lưu trữ phục vụ ba nhu cầu khác nhau, và Ceph cung cấp cả ba trên cùng một cụm máy xây dựng từ phần cứng thông thường [@cephio]. Trong hệ thống của nhóm, lưu trữ khối được dùng cho ổ đĩa của máy chủ, lưu trữ tệp cho thư mục dùng chung của nhân viên, và lưu trữ đối tượng cho kho S3 của ứng dụng.")

T("h2", "Lưu trữ định nghĩa bằng phần mềm (SDS)")
T("p", "Trong mô hình lưu trữ truyền thống, chức năng lưu trữ gắn với một thiết bị chuyên dụng như tủ đĩa SAN hay hộp NAS. Lưu trữ định nghĩa bằng phần mềm (Software-Defined Storage, SDS) tách chức năng lưu trữ khỏi phần cứng: một lớp phần mềm chạy trên nhiều máy chủ thông thường, gom ổ đĩa của các máy đó thành một kho chung, và tự đảm nhận việc phân tán dữ liệu, tạo bản dự phòng và phục hồi khi có ổ hoặc máy hỏng. Ceph tự mô tả là một hệ thống SDS, có thể triển khai trên phần cứng phổ biến [@discover].")
T("p", "Khác biệt quan trọng giữa hai mô hình nằm ở cách mở rộng. Thiết bị truyền thống thường mở rộng theo chiều dọc (scale-up): thêm ổ vào cùng một thiết bị cho tới khi chạm giới hạn của thiết bị đó. Hệ thống SDS như Ceph mở rộng theo chiều ngang (scale-out): thêm máy chủ vào cụm, và phần mềm tự phân bố lại dữ liệu sang các ổ mới [@arch]. Nhờ vậy dung lượng và khả năng phục vụ tăng theo số máy, và việc hỏng một máy không làm mất toàn bộ dịch vụ.")

T("h2", "Hệ thống lưu trữ Ceph")
T("p", "Ceph là hệ thống lưu trữ phân tán mã nguồn mở, cung cấp giao diện lưu trữ đối tượng, khối và tệp từ một cụm duy nhất [@cephio]. Phiên bản được nhóm sử dụng là Tentacle 20.2.5.")
T("h3", "RADOS và các giao diện")
T("p", "Nền tảng của Ceph là **RADOS**, một dịch vụ lưu trữ đối tượng phân tán và tin cậy. Mọi dữ liệu mà cụm nhận được, dù đến từ ổ đĩa RBD, từ tệp CephFS hay từ đối tượng S3, cuối cùng đều được lưu thành các đối tượng RADOS [@arch]. Phía trên RADOS là thư viện `librados` và các giao diện dịch vụ xây dựng trên thư viện này: RBD cho lưu trữ khối, CephFS cho lưu trữ tệp và RGW cho lưu trữ đối tượng [@arch]. Vì ba giao diện dùng chung một kho bên dưới, một cụm Ceph có thể phục vụ đồng thời cả ba kiểu lưu trữ.")
T("h3", "Các thành phần của cụm")
T("p", "Một cụm Ceph gồm nhiều tiến trình nền (daemon), mỗi loại đảm nhận một vai trò. Bảng 2.1 tóm tắt các thành phần được dùng trong đề tài.")
T("cap", "Bảng 2.1: Các thành phần chính của cụm Ceph")
T("table", [
 ["Thành phần", "Vai trò"],
 ["Monitor (MON)", "Giữ bản gốc của bản đồ cụm (cluster map): cụm có những máy, những OSD nào, đang ở trạng thái nào [@arch]"],
 ["Manager (MGR)", "Theo dõi số liệu vận hành và trạng thái cụm; chạy các module Python, trong đó có giao diện web Ceph Dashboard [@intro]"],
 ["OSD (Object Storage Daemon)", "Lưu dữ liệu, xử lý nhân bản, phục hồi và cân bằng lại dữ liệu [@intro]; trong lab, mỗi ổ đĩa dữ liệu do một OSD quản lý"],
 ["MDS (Metadata Server)", "Quản lý metadata của tệp khi dùng CephFS [@arch]"],
 ["RGW (Object Gateway)", "Cung cấp giao diện REST tương thích S3 cho ứng dụng [@rgw]"],
], [2600, 6100])
T("p", "Các Monitor dùng thuật toán Paxos và cần sự đồng thuận của **đa số** Monitor về trạng thái hiện tại của cụm [@arch]. Với ba Monitor, cụm vẫn hoạt động khi một Monitor ngừng, vì hai Monitor còn lại vẫn là đa số. Tài liệu Ceph cũng khuyến nghị một cụm thường có ít nhất ba Monitor, hai Manager và ba OSD để có dự phòng [@intro].")
T("h3", "Pool, placement group và thuật toán CRUSH")
T("p", "Ceph chia dữ liệu thành các **pool**, mỗi pool là một vùng chứa logic có quy tắc bảo vệ dữ liệu riêng (nhân bản hay erasure coding). Trong mỗi pool, đối tượng được ánh xạ vào các **placement group** (PG) bằng hàm băm; sau đó thuật toán **CRUSH** tính xem PG đó được lưu trên những OSD nào [@intro]. Điểm đặc biệt là vị trí của đối tượng được **tính toán** chứ không tra trong một bảng trung tâm: máy khách có bản đồ cụm và tự tính ra OSD cần gửi dữ liệu tới [@arch]. Cách làm này loại bỏ điểm nghẽn trung tâm và cho phép máy khách làm việc trực tiếp với các OSD. CRUSH cũng cho phép quy định *miền lỗi* (failure domain); khi miền lỗi là máy chủ (host), các bản sao hoặc các mảnh của một đối tượng được đặt trên các máy khác nhau, nên hỏng một máy không làm mất cùng lúc nhiều phần của cùng một đối tượng.")
T("p", "Khi một OSD mới được thêm vào, bản đồ cụm được cập nhật và CRUSH tính lại vị trí, khiến một phần dữ liệu được chuyển sang OSD mới [@arch]. Đây là cơ chế giúp Ceph mở rộng theo chiều ngang như trình bày ở mục 2.2.")
T("h3", "Công cụ triển khai cephadm")
T("p", "cephadm là công cụ triển khai và quản lý cụm Ceph. Công cụ này chạy các tiến trình Ceph dưới dạng container, có thể thêm, gỡ và cập nhật các container đó, và sau bước khởi tạo ban đầu thì dùng giao diện điều phối (orchestrator) để thêm máy và dịch vụ vào cụm [@cephadm]. Nhờ chạy trong container, các thành phần của Ceph không phụ thuộc vào gói phần mềm của từng hệ điều hành; đây là điểm liên hệ với nội dung container của môn học.")

T("h2", "Giao thức S3")
T("p", "S3 (Simple Storage Service) là dịch vụ lưu trữ đối tượng của Amazon Web Services; giao diện lập trình của nó được nhiều hệ thống khác, trong đó có Ceph RGW, hỗ trợ tương thích. Giao diện S3 là một giao diện REST chạy trên HTTP [@s3what]. Ba khái niệm cơ bản là bucket, đối tượng và khóa như đã trình bày ở mục 2.1.3.")
T("p", "Để xác thực, mỗi người dùng S3 có một cặp khóa truy cập gồm **access key ID** (định danh, tương tự tên đăng nhập) và **secret access key** (khóa bí mật) [@sigv4]. Máy khách không dùng trực tiếp khóa bí mật để ký yêu cầu, cũng không gửi khóa đó trong yêu cầu; thay vào đó, máy khách dẫn xuất từ khóa bí mật một khóa ký có phạm vi hẹp, dùng khóa ký để tạo chữ ký cho yêu cầu theo quy trình Signature Version 4 (SigV4), rồi gắn chữ ký vào tiêu đề `Authorization` [@sigv4]. Máy chủ biết khóa bí mật nên tự tính lại chữ ký và so sánh. Khóa bí mật chỉ xuất hiện trên đường truyền vào lúc được tạo ra, vì vậy cần được giữ kín ở bước này.")
T("p", "Cần phân biệt **xác thực** (người gửi là ai) với **phân quyền** (người đó được làm gì). Một yêu cầu có chữ ký hợp lệ vẫn có thể bị từ chối với mã lỗi 403 AccessDenied nếu người dùng không có quyền thực hiện thao tác đó. Cơ chế phân quyền được trình bày ở mục 2.7.")

T("h2", "Cổng lưu trữ (storage gateway)")
T("p", "Cổng lưu trữ là thành phần đứng giữa máy khách và kho lưu trữ, chuyển đổi giao thức mà máy khách sử dụng sang cách lưu trữ của kho. Trong đề gốc, vai trò này do MinIO đảm nhận [@deban]. Trong hệ thống của nhóm, có hai cổng lưu trữ:")
T("li", "**RGW:** là giao diện lưu trữ đối tượng xây dựng trên `librados`, đóng vai trò cổng REST giữa ứng dụng và cụm Ceph; RGW hỗ trợ giao diện tương thích với phần lớn API của Amazon S3 và của OpenStack Swift [@rgw]. RGW nhận yêu cầu S3 qua HTTP và lưu dữ liệu thành các đối tượng RADOS.")
T("li", "**Samba:** nhận yêu cầu SMB từ máy người dùng và đọc, ghi dữ liệu trên CephFS; các dịch vụ Samba được module `smb` của Ceph triển khai và quản lý [@smb].")
T("p", "Lưu trữ khối RBD không cần cổng lưu trữ: máy khách Linux có sẵn trình điều khiển nói trực tiếp giao thức của Ceph như trình bày ở mục 2.1.1. Cổng iSCSI và NVMe-oF là các cổng lưu trữ dành cho lưu trữ khối, phục vụ những máy không có trình điều khiển Ceph; đề tài không triển khai các cổng này.")

T("h2", "Nhân bản và erasure coding")
T("p", "Để dữ liệu không bị mất khi ổ hoặc máy hỏng, Ceph lưu thêm thông tin dự phòng theo một trong hai cơ chế: nhân bản (replication) hoặc erasure coding. Cơ chế được chọn riêng cho từng pool.")
T("h3", "Nhân bản")
T("p", "Với pool nhân bản, Ceph giữ nhiều bản sao đầy đủ của mỗi đối tượng trên các OSD khác nhau. Theo mặc định, Ceph giữ ba bản sao, tương ứng thông số `size` bằng 3 [@pools]. Thông số `min_size` quy định số bản sao (hoặc số mảnh, với erasure coding) tối thiểu phải còn hoạt động để PG tiếp tục phục vụ đọc, ghi [@pools]. Nhân bản đơn giản và phục hồi nhanh, nhưng tốn dung lượng: với ba bản sao, chỉ một phần ba dung lượng thô được dùng cho dữ liệu thật.")
T("h3", "Erasure coding")
T("p", "Erasure coding chia mỗi đối tượng thành **k mảnh dữ liệu** và tính thêm **m mảnh mã hóa** (mảnh chẵn lẻ, parity) [@arch]. Các mảnh được đặt trên các OSD khác nhau, và pool chịu được việc mất tối đa m OSD mà không mất dữ liệu. Hệ số tốn dung lượng của pool erasure coding là (k+m)/k [@ec]. Tài liệu Ceph cho biết pool erasure coding đơn giản nhất (k=2, m=1) tương tự RAID 5 và cần ít nhất ba máy [@ec]; khác ở chỗ các mảnh nằm trên nhiều máy thay vì nhiều ổ trong một máy.")
T("p", "Bảng 2.2 minh họa ý tưởng với k=2, m=1 bằng phép XOR (cộng từng bit không nhớ). Đối tượng được chia thành hai mảnh A và B; mảnh chẵn lẻ P = A ⊕ B. Nếu mất mảnh B, cụm khôi phục được B = A ⊕ P. Ví dụ chỉ nhằm minh họa nguyên lý; thuật toán thực tế do plugin erasure coding của Ceph thực hiện, mặc định dùng kỹ thuật Reed–Solomon (`reed_sol_van`) [@ec].")
T("cap", "Bảng 2.2: Minh họa erasure coding k=2, m=1 bằng phép XOR")
T("table", [
 ["Mảnh", "Giá trị (bit)", "Ghi chú"],
 ["A (dữ liệu)", "1010", "Nằm trên máy thứ nhất"],
 ["B (dữ liệu)", "0110", "Nằm trên máy thứ hai"],
 ["P = A ⊕ B (chẵn lẻ)", "1100", "Nằm trên máy thứ ba"],
 ["Khôi phục B = A ⊕ P", "1010 ⊕ 1100 = 0110", "Khi máy thứ hai hỏng"],
], [3000, 3000, 2700])
T("p", "Theo mặc định, pool erasure coding chỉ hỗ trợ các thao tác ghi toàn bộ đối tượng và ghi nối tiếp, phù hợp với RGW; muốn đặt dữ liệu RBD hoặc CephFS trên pool erasure coding phải bật tùy chọn `allow_ec_overwrites` [@ec]. Vì vậy trong hệ thống của nhóm, erasure coding được dùng cho dữ liệu đối tượng của RGW.")
T("h3", "So sánh hai cơ chế")
T("p", "Bảng 2.3 so sánh nhân bản ba bản sao với hai cấu hình erasure coding về tỷ lệ dung lượng dùng được và số OSD có thể mất mà không mất dữ liệu.")
T("cap", "Bảng 2.3: So sánh nhân bản và erasure coding")
T("table", [
 ["Cơ chế", "Dung lượng dùng được", "Số OSD có thể mất", "Số máy tối thiểu (miền lỗi host)"],
 ["Nhân bản, size = 3", "1/3", "2", "3"],
 ["Erasure coding k=2, m=1", "2/3", "1", "3"],
 ["Erasure coding k=2, m=2", "1/2", "2", "4"],
], [2700, 2000, 1900, 2100])
T("p", "Erasure coding tiết kiệm dung lượng hơn nhân bản nhưng phải tính toán khi ghi và khi phục hồi. Lab của nhóm có ba máy lưu trữ nên chọn cấu hình k=2, m=1 cho pool dữ liệu của RGW: dùng được hai phần ba dung lượng thô và chịu được mất một máy.")

T("h2", "Cơ chế kiểm soát truy cập")
T("p", "Ceph có ba lớp kiểm soát truy cập độc lập, mỗi lớp bảo vệ một đối tượng khác nhau: lớp CephX bảo vệ chính cụm, lớp IAM của RGW bảo vệ dữ liệu S3, và lớp phân quyền theo vai trò của dashboard bảo vệ giao diện quản trị.")
T("h3", "CephX")
T("p", "CephX là cơ chế xác thực giữa máy khách và các tiến trình của cụm. Mỗi người dùng Ceph có một khóa riêng và một tập **capabilities** (caps), tức các quyền được cấp sau khi xác thực [@usermgmt]. Quyền được ghi theo từng loại tiến trình, chẳng hạn quyền đọc trên Monitor, quyền đọc ghi trên một pool cụ thể ở OSD, hoặc dùng các profile có sẵn như `profile rbd`. Nhờ vậy một máy khách chỉ được truy cập đúng phần dữ liệu cần thiết.")
T("h3", "Mô hình IAM của RGW")
T("p", "Đối với kho S3, RGW áp dụng mô hình chính sách (policy) của AWS IAM. Một policy gồm các câu lệnh trả lời ba câu hỏi: **ai** (principal: người dùng, nhóm, vai trò), **được làm gì** (action, ví dụ `s3:GetObject`, `s3:PutObject`) và **trên tài nguyên nào** (resource: bucket, đối tượng), kèm theo hiệu lực cho phép (Allow) hoặc từ chối (Deny). Việc đánh giá tuân theo hai quy tắc: mặc định mọi yêu cầu bị từ chối ngầm định nếu không có câu lệnh cho phép, và một câu lệnh từ chối tường minh luôn thắng mọi câu lệnh cho phép [@evallogic].")
T("p", "Policy có thể gắn vào hai chỗ. Policy dựa trên tài nguyên, như bucket policy, được gắn vào bucket và ghi rõ principal được cấp quyền; policy dựa trên danh tính được gắn vào người dùng, nhóm hoặc vai trò [@policies]. RGW hỗ trợ bucket policy [@bucketpol] và, từ khi có tính năng tài khoản (account), hỗ trợ người dùng, nhóm và policy theo kiểu IAM bên trong mỗi tài khoản [@account], [@rgwiam].")
T("p", "Phân quyền theo vai trò (Role-Based Access Control, RBAC) là cách gom quyền theo chức năng công việc. Trong IAM, RBAC được thực hiện bằng cách tạo các policy khác nhau cho các chức năng công việc khác nhau [@abac], rồi gắn policy vào một nhóm người dùng (group), vốn là một tập hợp người dùng IAM [@groups]. Khi đó, cấp quyền cho một nhân viên mới chỉ cần thêm người đó vào đúng nhóm. Lưu ý rằng khái niệm *IAM role* của AWS là một danh tính được mượn tạm thời với khóa tạm thời, khác với \"vai trò\" theo nghĩa RBAC. Đề tài trình bày cơ chế nhóm người dùng ở mức lý thuyết; phần thực nghiệm chỉ dùng bucket policy.")
T("h3", "Phân quyền theo vai trò của dashboard")
T("p", "Giao diện quản trị Ceph Dashboard có cơ chế RBAC theo đúng nghĩa: mỗi vai trò (role) là tập ánh xạ giữa một phạm vi bảo mật (scope) và một tập quyền gồm đọc, tạo, cập nhật và xóa; vai trò được gán cho người dùng của dashboard [@dashboard]. Theo mã nguồn phiên bản 20.2.5, dashboard định nghĩa 19 scope và 9 vai trò hệ thống, ví dụ administrator, read-only, block-manager, rgw-manager [@acsrc].")
T("h3", "Quota và rate limit")
T("p", "Ngoài phân quyền, RGW kiểm soát tài nguyên bằng hai cơ chế. Quota giới hạn số đối tượng tối đa và dung lượng tối đa của một bucket hoặc của một người dùng; rate limit giới hạn số thao tác đọc và ghi trong mỗi phút [@rgwadmin]. Hai cơ chế này đáp ứng yêu cầu \"không người dùng nào chiếm hết tài nguyên\" đã nêu ở mục 1.6.")

T("p", "Chương 2 đã trình bày các khái niệm nền tảng của đề tài: ba kiểu lưu trữ, mô hình SDS, kiến trúc Ceph với RADOS, các thành phần và thuật toán CRUSH, giao thức S3, cổng lưu trữ, hai cơ chế bảo vệ dữ liệu và các lớp kiểm soát truy cập. Chương 3 sẽ dựa trên các khái niệm này để phân tích kiến trúc hệ thống mà nhóm xây dựng.")

