# Kiểm chứng kỹ thuật · Phiên B (16/12/2026)

> **Mục đích:** kiểm các khẳng định kỹ thuật mà báo cáo, sơ đồ, slide và phần vấn đáp sẽ dùng, nhất là những chỗ thầy hỏi trong buổi seminar thử. Mỗi dòng có kết luận, nguồn và chỗ phải sửa.
> **Nguồn đã dùng:**
> - Docs Ceph bản Tentacle (`docs.ceph.com/en/tentacle/…`).
> - Mã nguồn Ceph đúng tag **`v20.2.5`** (đọc bằng `git show v20.2.5:<file>`). Khi ghi "mã nguồn" là nói `doc/…` hoặc `src/…` của tag này.
> - Docs AWS (IAM, S3).
> - Kết quả lab: video 18/11 (`docs/giai-thich-uc.md` mục 10), runbook, và lệnh chạy ngày 16/12 (mục 7).
>
> **Nhãn:** `[đã chạy dd/mm]` · `[docs]` · `[mã nguồn]` · `[dự kiến]` · `[?]`. **Kết luận:** ĐÚNG · SAI · ĐÚNG MỘT PHẦN.
> **Phạm vi (CHỐT 16/12, nhóm duyệt):** rà có trọng tâm, gồm các khái niệm thầy hỏi, các câu nói sai trong seminar, các dòng `[?]`/`[dự kiến]`, mục 5 và 6 của file AI cũ, và các khẳng định sẽ đưa vào báo cáo. Không rà lại những lệnh runbook đã chạy được trên lab.

## Mục lục

- [0. Tóm tắt](#0-tóm-tắt)
- [1. Block: ổ đĩa nối với máy bằng gì?](#1-block-ổ-đĩa-nối-với-máy-bằng-gì)
- [2. Phân quyền (UC4): Ceph có những cơ chế nào?](#2-phân-quyền-uc4-ceph-có-những-cơ-chế-nào)
- [3. File và object: object có "tìm nhanh hơn nhờ metadata" không?](#3-file-và-object-object-có-tìm-nhanh-hơn-nhờ-metadata-không)
- [4. Các câu nói trong buổi seminar thử](#4-các-câu-nói-trong-buổi-seminar-thử)
- [5. Rà tài liệu nhóm, runbook, file giải thích sơ đồ](#5-rà-tài-liệu-nhóm-runbook-file-giải-thích-sơ-đồ)
- [6. Danh sách sửa đề xuất (chờ nhóm duyệt)](#6-danh-sách-sửa-s1s5-đã-sửa-1612)
- [7. Bằng chứng lab 16/12](#7-bằng-chứng-lab-1612)
- [8. Đầu vào cho các phiên sau](#8-đầu-vào-cho-các-phiên-sau)
- [Phụ lục A. Kiểm chứng mục 5 (gotchas) của file AI cũ](#phụ-lục-a-kiểm-chứng-mục-5-gotchas-của-file-ai-cũ)
- [Phụ lục B. Kiểm chứng mục 6 (cách giải thích) của file AI cũ](#phụ-lục-b-kiểm-chứng-mục-6-cách-giải-thích-của-file-ai-cũ)
- [Phụ lục C. Nguồn](#phụ-lục-c-nguồn)

---

## 0. Tóm tắt

1. **Câu thầy hỏi 3 lần ("block nối bằng gì: IP, FC hay iSCSI?").** Trả lời: **qua mạng IP**, nhưng không dùng FC, cũng không dùng iSCSI. Máy Kali dùng driver `rbd` trong kernel, nói **giao thức riêng của Ceph** (messenger v2) trên TCP/IP. Driver hỏi MON (cổng 3300) để lấy bản đồ cụm, rồi gửi dữ liệu thẳng tới các OSD (cổng 6800–7568). Câu nhóm đã nói, "làm việc trực tiếp với ổ cứng ở dưới", là **SAI**. Gốc của lỗi: sơ đồ và tài liệu ghi "rbd → **thẳng** OSD" mà không ghi "qua mạng". Xem mục 1.
2. **Phân quyền.** Ceph có **ba lớp** phân quyền riêng: CephX (máy hay chương trình nào được nói chuyện với cụm), IAM của RGW (ai được làm gì trên bucket S3), và RBAC của dashboard. Mô hình thầy tả ("tạo role → gán quyền → cho user vào role") **khớp đúng từng bước với dashboard của Ceph**. Với S3, RGW làm theo kiểu IAM của AWS: gắn policy vào user, group, role hoặc bucket. Chính AWS gọi cách dùng group/role theo chức vụ là RBAC. Nhóm mới demo tầng "user + bucket policy"; group chưa chạy. Xem mục 2.
3. **File và object.** Câu "object tìm nhanh nhờ metadata" **ĐÚNG MỘT PHẦN**. S3 **không** tìm theo nội dung hay theo metadata; nó chỉ lọc theo tiền tố tên (prefix). Ưu điểm thật của object: lấy theo tên (key) rất nhanh, không phải đi qua cây thư mục, mở rộng tới cỡ PB, và gắn được metadata tùy ý để ứng dụng tự quản lý. Xem mục 3.
4. **Bằng chứng lab 16/12:** `ss -tn` trên Kali lúc map thấy kết nối TCP tới MON `:3300` và OSD `:6800`, `:6802`, không có tiến trình (driver kernel), không có iSCSI. Xem mục 7.
5. **Lỗi số liệu cần sửa ở nhiều file:** dải cổng OSD trong Tentacle là **6800–7568**, không phải 6800–7300 `[mã nguồn: ms_bind_port_max = 7568]`. Câu "MDS khuyến nghị ≥ 8 GB" không còn trong docs Tentacle; docs nay ghi "tối thiểu 1 GiB". Xem mục 6.
6. **File AI cũ:** 51 gotcha: giữ 43, sửa 7, bỏ 1. 12 cách giải thích: giữ 10, sửa 2. Khi E đã rút xong thì xóa được file. Xem Phụ lục A, B.

---

## 1. Block: ổ đĩa nối với máy bằng gì?

### 1.1 Bảng kiểm chứng

| # | Khẳng định | Kết luận | Nguồn | Chỗ phải sửa |
|---|---|---|---|---|
| B1 | Client RBD (krbd trong kernel, hoặc thư viện librbd) nối tới cụm Ceph qua mạng | ĐÚNG | [docs] `rbd/`: "Ceph block storage clients communicate with Ceph clusters through kernel modules or the `librbd` library" | — |
| B2 | Client hỏi MON trước để lấy bản đồ cụm (cluster map) | ĐÚNG | [docs] `architecture/`: client "must contact a Ceph Monitor and obtain a current copy of the cluster map" | Sơ đồ Application: thêm mũi tên client → MON (D) |
| B3 | Sau đó client gửi dữ liệu **thẳng tới OSD**, không qua máy trung gian nào | ĐÚNG | [docs] `architecture/`: "This enables clients to interact with Ceph OSDs directly" | — |
| B4 | Giao thức là giao thức riêng của Ceph, chạy trên TCP/IP | ĐÚNG | [docs] `architecture/`: "Ceph Clients use the native protocol"; `network-config-ref/`: kiểu mạng mặc định "Posix uses standard TCP/IP networking and is default"; `msgr2/`: messenger v2 | Ghi rõ "TCP/IP" trên sơ đồ, slide (D, F) |
| B5 | MON nghe cổng 3300 (msgr2) và 6789 (v1, kiểu cũ) | ĐÚNG | [docs] `network-config-ref/`: "Ceph Monitors listen on ports `3300` and `6789` by default" | — |
| B6 | OSD (và MDS, MGR) dùng dải cổng **6800–7300** | **SAI** (số cũ) | [mã nguồn] `src/common/options/global.yaml.in`: `ms_bind_port_min` 6800, `ms_bind_port_max` **7568**; [docs] `network-config-ref/`: "The default range is `6800:7568`" | `tai-lieu-nhom.md` dòng 608–611, `kien-truc/infrastructure-explain.md` dòng 37, `kien-truc/slide09-infrastructure.mmd` dòng 40–43 (S1) |
| B7 | "RBD làm việc trực tiếp với ổ cứng ở dưới" (seminar 06:56) | **SAI** | Như B1–B4: dữ liệu đi qua mạng IP tới OSD; mỗi OSD mới là chương trình giữ một ổ cứng | Kịch bản nói (G) |
| B8 | RBD không có daemon gateway; client tự chia ổ thành object và tự tính chỗ đặt (CRUSH) | ĐÚNG | [docs] `architecture/` (client tính vị trí bằng CRUSH, "Ceph eliminates this centralized component") | — |
| B9 | Ổ RBD được chia thành các object 4 MiB | ĐÚNG (mặc định) | [mã nguồn] `doc/man/8/rbd.rst`: "default object size is 4M" | — |
| B10 | Image tạo mới mặc định có các feature `layering, exclusive-lock, object-map, fast-diff, deep-flatten` | ĐÚNG | [mã nguồn] `src/common/options/rbd.yaml.in` (`rbd_default_features`) | — |
| B11 | Lệnh map: `rbd device map <pool>/<image> --id <user>` | ĐÚNG | [docs] `rbd/rbd-ko/` | — |
| B12 | Kali map được image mặc định, không cần `--image-feature layering` | ĐÚNG | [đã chạy 18/11] (UC2 trong video: `rbd ls`, map ra `/dev/rbd0`, mkfs, md5 trùng) | — |
| B13 | Ceph có hỗ trợ Fibre Channel (FC) | **SAI**: không có | Docs Tentacle không có FC target nào; FC chỉ được nhắc một lần ở trang Windows, nói về cách Hyper-V đánh số ổ | Nói rõ khi bị hỏi (G) |

### 1.2 Các cách đưa ổ RBD tới máy không có client Ceph (chỉ trình bày, không demo; Q3)

| Cách | Là gì | Giao thức, cổng | Máy dùng được | Trạng thái trong Tentacle | Nguồn |
|---|---|---|---|---|---|
| **krbd / librbd** (nhóm dùng) | Client Ceph chính chủ | Giao thức Ceph trên TCP; MON 3300/6789, OSD 6800–7568 | Linux (krbd); ứng dụng dùng librbd (QEMU…) | Chính thức | [docs] `rbd/`, `rbd/rbd-ko/` |
| **rbd-wnbd** | Client Ceph cho Windows: tạo ổ đĩa trên Windows từ image RBD | Như trên (client Ceph thật, không qua gateway) [?: trang docs không ghi thẳng câu này; suy ra từ việc lệnh `rbd` chạy "exactly like it would on Linux"] | Windows (phiên bản nào: xem bảng OS của Ceph) | Chính thức | [docs] `rbd/rbd-windows/` |
| **iSCSI gateway** | Một máy gateway mở iSCSI target, xuất image RBD thành ổ SCSI | iSCSI trên TCP/IP, cổng 3260 (RFC 7143) | Mọi hệ điều hành có iSCSI initiator (Windows, VMware, Linux…) | **"in maintenance as of November 2022"**: không thêm tính năng mới | [docs] `rbd/iscsi-overview/` |
| **NVMe-oF gateway** | Gateway mở NVMe/TCP target, xuất image RBD | NVMe/TCP, cổng 4420 trong ví dụ | Linux, VMware ("Initiators can be Linux clients, VMWare clients, or both"); Windows không được nhắc | Có trong Tentacle; dựng bằng `ceph orch apply nvmeof <pool> --placement=…`; cần ≥ 2 gateway, mỗi gateway ≥ 8 GB RAM | [docs] `rbd/nvmeof-overview/`, `nvmeof-requirements/`, `nvmeof-target-configure/` |

Lab không dựng iSCSI hay NVMe-oF. Riêng NVMe-oF cần ít nhất 2 × 8 GB RAM, vượt sức LAP-24 (24 GB cho cả 4 VM).

### 1.3 So với SAN truyền thống mà thầy vẽ

| | SAN truyền thống (thầy vẽ) | Ceph RBD (nhóm làm) |
|---|---|---|
| Kho | Một tủ đĩa (storage array) gom hàng trăm ổ | Nhiều máy thường, mỗi ổ có một OSD |
| "Ổ ảo" | Logical volume / LUN 5 TB | Image RBD (lab: `nhom7-disk` 1 GiB) |
| Đường nối | FC (mạng riêng: card HBA, switch FC) hoặc iSCSI (SCSI chạy trên TCP/IP) | Mạng IP thường, giao thức riêng của Ceph |
| Client nói với ai | Một bộ điều khiển (controller) của tủ đĩa | MON (lấy bản đồ) rồi **nhiều OSD cùng lúc**; client tự tính chỗ đặt dữ liệu |
| Phần mềm phía máy | iSCSI initiator (có sẵn trong mọi hệ điều hành) hoặc card HBA | Driver `rbd` (Linux), `rbd-wnbd` (Windows); máy khác dùng gateway iSCSI/NVMe-oF |
| Xác thực, giới hạn truy cập | Zoning, LUN masking (FC); CHAP (iSCSI) | CephX: key riêng + quyền (`profile rbd`), user `client.kali-rbd` |
| Máy dùng thấy gì | Một ổ cứng trống → tự format | Giống hệt: `/dev/rbd0` → `mkfs.ext4` → `mount` |
| Hỏng một ổ | RAID trong tủ đĩa lo | Ceph giữ 3 bản sao trên 3 máy khác nhau, tự chép lại |

**Giống nhau:** máy dùng thấy một ổ cứng trống và tự format. Đó là định nghĩa của *block*.
**Khác nhau:** đường nối và "người giữ ổ". SAN có một tủ đĩa trung tâm; Ceph có nhiều máy ngang hàng, client nói chuyện với tất cả.

Thầy nói "có hai cách map block là FC và iSCSI" **[01:05, 11:53]**. Với SAN truyền thống thì **ĐÚNG MỘT PHẦN**: đây là hai cách phổ biến nhất, ngoài ra còn NVMe-oF (NVMe/TCP, NVMe/FC) và FCoE. Ceph có thêm cách thứ ba là giao thức riêng của nó. Còn ý "phải đi qua IP" của thầy **[11:41]** thì **ĐÚNG** với Ceph.

### 1.4 Cách nói đơn giản

> "Ổ đĩa của máy Kali không nằm trong máy. Nó nằm rải trên ba máy Ceph và đi tới Kali **qua mạng IP**, giống ổ mạng của công ty. Kali không dùng FC hay iSCSI như SAN. Kali có sẵn một driver của Ceph trong nhân Linux, driver này nói thẳng ngôn ngữ của Ceph. Đầu tiên nó hỏi MON (người giữ bản đồ cụm) ở cổng 3300 để biết cụm có những máy nào. Sau đó nó tự tính từng mẩu dữ liệu nằm ở máy nào và gửi thẳng tới đó. Kali thấy một ổ cứng trống tên `/dev/rbd0`, format rồi dùng như ổ thật."

Một câu: **"Qua mạng IP, bằng giao thức riêng của Ceph. Không FC, không iSCSI. Máy nào không có driver Ceph thì Ceph có cổng iSCSI hoặc NVMe-oF, nhưng nhóm không dùng."**

### 1.5 Thầy có thể hỏi vặn

| Câu hỏi | Trả lời gọn | Nguồn |
|---|---|---|
| Vậy có phải iSCSI không? | Không. iSCSI cần một máy gateway ở giữa; nhóm không có gateway nào cho block | 1.2 |
| Không có gateway thì ai biết dữ liệu nằm đâu? | Chính client: lấy bản đồ từ MON, rồi tính bằng thuật toán CRUSH | B2, B8 |
| Chứng minh là qua mạng? | `ss -tn` trên Kali lúc đang map: kết nối TCP từ Kali tới `ceph1:3300` (MON) và `ceph3:6800`, `ceph2:6802` (OSD); không có tiến trình nào, vì là driver trong kernel [đã chạy 16/12] | Mục 7.1 |
| Windows dùng được không? | Được, bằng `rbd-wnbd`; hoặc qua iSCSI gateway (đang chỉ bảo trì) | 1.2 |
| Sao không làm iSCSI cho giống thầy? | iSCSI gateway của Ceph đã ngừng phát triển từ 11/2022; cái thay thế là NVMe-oF, cần ≥ 2 gateway × 8 GB RAM, laptop không đủ | 1.2 |
| Mất mạng thì sao? | Ổ treo, lệnh đọc/ghi chờ mãi. Vì thế phải `umount` và `rbd device unmap` trước khi tắt cụm (K2) | Phụ lục A |
| Hai máy cùng map một ổ được không? | Map được, nhưng hai máy cùng ghi ext4 sẽ hỏng filesystem. Dùng chung thì dùng CephFS | `giai-thich-uc.md` mục 4 |

---

## 2. Phân quyền (UC4): Ceph có những cơ chế nào?

### 2.1 Ba lớp phân quyền của Ceph

| Lớp | Bảo vệ cái gì | Chủ thể | Quyền viết thế nào | Lab dùng | Nguồn |
|---|---|---|---|---|---|
| **CephX** | Ai được nói chuyện với chính cụm (MON, OSD, MDS, MGR) | User Ceph, ví dụ `client.kali-rbd` | "Capabilities" theo daemon: `mon 'allow r'`, `osd 'allow rw pool=…'`, hoặc profile có sẵn: `profile rbd`, `profile rbd-read-only`… | `client.kali-rbd` chỉ có `profile rbd` trên pool `rbd` [đã chạy 16/12] | [docs] `rados/operations/user-management/` |
| **IAM của RGW** | Ai được làm gì trên bucket, object S3 | User RGW; user, group, role trong IAM Account | Policy JSON theo kiểu AWS: Effect + Action + Resource (+ Principal, Condition) | User + bucket policy [đã chạy 18/11]; group chưa chạy | [docs] `radosgw/bucketpolicy/`, `radosgw/account/`, `radosgw/iam/`, `radosgw/role/`, `radosgw/STS/` |
| **RBAC của dashboard** | Ai được xem, sửa gì trên giao diện web quản trị | User dashboard | **Role** = tập (scope → quyền read/create/update/delete); gán role cho user | Chỉ có user `admin` [đã chạy 16/12] | [docs] `mgr/dashboard/` mục "User and Role Management" |

(Thêm một lớp nhỏ: user SMB của module `smb`, loại `ceph.smb.usersgroups`, hoặc user Active Directory [docs `mgr/smb/`].)

### 2.2 Mô hình thầy tả: khớp với cái nào?

Thầy nói [14:28–14:47]: *"cơ chế role-based, có N quyền… tạo một role, assign quyền vào, cho user vào role"*.

| Bước thầy nói | Dashboard của Ceph | RGW (S3) |
|---|---|---|
| Có N quyền | 19 scope × 4 quyền (read, create, update, delete) [mã nguồn `src/pybind/mgr/dashboard/security.py`; đã chạy 16/12 `ac-role-show administrator`; docs liệt kê 16 scope, thiếu `user`, `nvme-of`, `smb`] | 80 action `s3:*`, 58 action `iam:*`, 5 `sts:*`, 7 `sns:*` [mã nguồn `src/rgw/rgw_iam_policy.h`]; docs bucket policy liệt kê 48 action S3 |
| Tạo role | `ceph dashboard ac-role-create <role>` | IAM group: `aws iam create-group`; hoặc IAM role: `radosgw-admin role create` / `aws iam create-role` |
| Gán quyền vào role | `ac-role-add-scope-perms <role> <scope> <quyền…>` | `put-group-policy` / `attach-group-policy` (policy có sẵn: `AmazonS3ReadOnlyAccess`, `AmazonS3FullAccess`…); role: `role policy put` |
| Cho user vào role | `ac-user-set-roles <user> <role…>` | `aws iam add-user-to-group`; với role: user **mượn** role qua STS AssumeRole, nhận key tạm |
| Role có sẵn | 9 role hệ thống: administrator, read-only, block-manager, rgw-manager, cluster-manager, pool-manager, cephfs-manager, ganesha-manager, smb-manager [mã nguồn `services/access_control.py`; đã chạy 16/12; docs liệt kê 7] | Không có role sẵn; có 6 managed policy dựng sẵn [docs `radosgw/iam/`] |

**Kết luận:**
- Với **dashboard**, ý thầy **ĐÚNG**: đây là RBAC đúng nghĩa.
- Với **RGW**, câu "RGW là RBAC" chỉ **ĐÚNG MỘT PHẦN**. Cơ chế gốc là **policy** (phân quyền theo chính sách). RBAC là một cách dùng nó: nhóm quyền theo chức vụ vào một group, rồi cho người vào group. AWS tự mô tả đúng như vậy: "In IAM, you implement RBAC by creating different policies for different job functions", rồi gắn policy đó vào user, group hoặc role [docs AWS `introduction_attribute-based-access-control`].
- Từ "role" bị trùng nghĩa: **IAM role** của AWS/RGW là một danh tính để *mượn* tạm (có key tạm thời). Nó không phải "role" theo nghĩa RBAC, AWS có ghi rõ chỗ này. Ý "cho user vào role" của thầy ứng với **IAM group** (AWS: group "is a collection of IAM users").

### 2.3 Quy tắc ra quyết định (IAM)

| # | Khẳng định | Kết luận | Nguồn |
|---|---|---|---|
| P1 | Mặc định là cấm: không có dòng Allow thì bị từ chối | ĐÚNG | [docs AWS] "By default, all requests are implicitly denied" (trừ root của account); [docs Ceph] account: "account users start with no permissions at all" |
| P2 | Một dòng Deny rõ ràng thắng mọi Allow | ĐÚNG | [docs AWS] "An explicit deny overrides an explicit allow". Docs Ceph không nhắc lại, chỉ dẫn sang luật của AWS |
| P3 | Bucket policy là "resource-based" (gắn vào tài nguyên, có Principal); policy của user/group là "identity-based" (gắn vào người, không có Principal) | ĐÚNG | [docs AWS] `access_policies` |
| P4 | Group không được ghi làm Principal trong policy | ĐÚNG | [docs AWS] "You cannot identify a user group as a `Principal` in a policy" |
| P5 | IAM Accounts có từ bản Squid; ID = "RGW" + 17 chữ số | ĐÚNG | [docs] `radosgw/account/` |
| P6 | Account hỗ trợ group, policy của user/group/role, managed policy có sẵn | ĐÚNG | [docs] `radosgw/iam/` (bảng Users, Groups, Roles; 6 managed policy). Lưu ý: docs bucket policy còn câu cũ "We do not yet support setting policies on users, groups, or roles", mâu thuẫn với trang account/IAM; tin trang account/IAM vì mới hơn (Squid) |
| P7 | Tự tạo managed policy riêng (`CreatePolicy`) | KHÔNG có trong docs | [docs] `radosgw/iam/` không có `CreatePolicy` → dùng inline policy (`put-group-policy`) |
| P8 | AssumeRole cần `rgw_sts_key` và `rgw_s3_auth_use_sts = true` (mặc định false) | ĐÚNG | [docs] `radosgw/STS/`; [mã nguồn] `rgw_s3_auth_use_sts` default false |
| P9 | Key đúng vẫn có thể bị 403: xác thực (là ai) khác phân quyền (được làm gì) | ĐÚNG | [đã chạy 18/11] alice-ro `AccessDenied` khi `PutObject` |

### 2.4 Cách trình bày "cơ chế trước, use case sau" (đề xuất cho F, G)

1. **Ba câu hỏi của phân quyền:** *Ai?* (Principal: user, group, role) · *Được làm gì?* (Action: `s3:GetObject`, `s3:PutObject`…) · *Trên cái gì?* (Resource: bucket, object). Thêm luật: **mặc định cấm, Deny thắng Allow.**
2. **Hai chỗ gắn luật:** gắn vào **bucket** (bucket policy: "ai được vào phòng này") hoặc gắn vào **người/nhóm** (IAM policy: "người này được vào những phòng nào").
3. **Có bao nhiêu quyền:** RGW 20.2.5 định nghĩa 80 loại thao tác S3, chia 4 nhóm dễ nhớ: **đọc** (Get…, List…), **ghi** (Put…, Delete…, multipart), **quản trị bucket** (policy, versioning, lifecycle, CORS, tag…), **bảo vệ dữ liệu** (Object Lock: retention, legal hold; replication). Đây là cách nhóm tự gom để dễ nói, không phải phân loại của Ceph.
4. **Kiểu RBAC trên RGW:** tạo group `readonly` → gắn policy chỉ-đọc → cho `bob` vào group. 100 nhân viên thì chỉ cần cho vào nhóm.
5. **Use case của nhóm:** alice-ro chỉ đọc (bucket policy) → ghi bị 403, chủ bucket ghi được.
6. (Một câu) Dashboard của Ceph cũng có RBAC đúng như mô tả: 9 role sẵn, 4 loại quyền.

### 2.5 Cách nói đơn giản

> "Phân quyền trong kho S3 của Ceph trả lời ba câu: *ai*, *được làm gì*, *trên cái gì*. Không ghi là cấm. Có hai chỗ ghi luật. Một là dán lên cửa phòng (bucket policy): 'Alice được xem, không được ghi'. Hai là phát thẻ cho từng nhóm người (IAM group): nhóm 'chỉ đọc', nhóm 'được tải lên', ai vào nhóm nào thì có quyền của nhóm đó. Cách thứ hai chính là role-based mà thầy nói."

### 2.6 Thầy có thể hỏi vặn

| Câu hỏi | Trả lời gọn |
|---|---|
| Có bao nhiêu role, bao nhiêu permission? | RGW không có role dựng sẵn; nhóm tự tạo group. Có 80 loại thao tác S3, gom thành 4 nhóm (2.4). Dashboard có 9 role sẵn và 4 loại quyền |
| Vậy là RBAC hay không? | Ý tưởng là RBAC (gom quyền theo chức vụ); cơ chế bên dưới là policy theo chuẩn IAM của AWS, và AWS cũng gọi cách dùng này là RBAC |
| Alice có quyền đọc, thêm dòng Deny đọc thì sao? | Bị cấm: Deny thắng Allow (P2) |
| User mới tạo trong account làm được gì? | Không làm được gì, cho tới khi có policy (P1, P5) |
| Lộ key của Alice thì sao? | Kẻ gian chỉ đọc được bucket đó (least privilege) |
| Nhóm có demo group không? | Hiện chưa (tầng 2 chưa chạy). Lệnh đã có ở runbook 05 mục tầng 2 [docs] |

---

## 3. File và object: object có "tìm nhanh hơn nhờ metadata" không?

### 3.1 Bảng kiểm chứng

| # | Khẳng định | Kết luận | Nguồn |
|---|---|---|---|
| O1 | File và object lưu được cùng loại dữ liệu (ảnh, Word…) | ĐÚNG | Lời thầy [02:25]; lab: cùng `baocao.pdf` lưu qua SMB (UC1) và S3 (UC3) [đã chạy 18/11] |
| O2 | Object có metadata (tên, cỡ, loại…) | ĐÚNG | [docs AWS] `UsingMetadata`: metadata hệ thống + metadata người dùng tự đặt (cặp key–value) |
| O3 | File **không** có metadata | **SAI** nếu nói vậy | File cũng có metadata (tên, cỡ, quyền, thời gian). Trong CephFS, MDS giữ metadata này [docs `architecture/`: "A Ceph Metadata Server (MDS) manages file metadata"] |
| O4 | S3 tìm object theo nội dung hoặc theo metadata | **SAI** | [docs AWS] `ListObjectsV2` chỉ lọc theo tiền tố tên (`prefix`, `delimiter`); không có tham số lọc theo metadata hay nội dung. Muốn tìm theo metadata phải thêm hệ thống khác (AWS: S3 Metadata tables + Athena; RGW: sync module ElasticSearch [docs `radosgw/elastic-sync-module/`, chỉ hỗ trợ ElasticSearch ≤ 6]) |
| O5 | Lấy một object theo tên (key) rất nhanh, không phải đi qua cây thư mục | ĐÚNG | [docs] `architecture/`: OSD lưu object "in a flat namespace… not stored in a hierarchy of directories"; vị trí tính bằng CRUSH, không tra bảng trung tâm |
| O6 | Object storage mở rộng tới cỡ PB, nhiều tỷ object | ĐÚNG (ý chung) | Thiết kế scale-out của RADOS [docs `architecture/`] |
| O7 | "File server 500 GB tìm kiếm là treo máy" | ĐÚNG MỘT PHẦN | Tìm *theo nội dung* trên ổ mạng chậm vì phải đọc từng file. S3 cũng không tìm theo nội dung (O4). Cái chậm là việc quét, không phải bản thân kiểu "file" |
| O8 | File server là "kiến trúc cũ" | ĐÚNG MỘT PHẦN | Vẫn dùng rộng rãi cho người dùng (chính UC1 làm việc này). Object hợp với *ứng dụng* cần lưu dữ liệu rất lớn |
| O9 | "File: client–server; object: app–server" | ĐÚNG (ở mức đơn giản hóa) | Người dùng mở ổ SMB như thư mục; object thì ứng dụng gọi qua HTTP (S3 API). Thực ra cả hai đều là client–server |
| O10 | Object biết "mảnh nằm ở đâu" nhờ metadata [03:22] | ĐÚNG MỘT PHẦN | Trong Ceph, cả file (CephFS) lẫn object (RGW) đều cắt thành object RADOS; vị trí tính bằng CRUSH, **không** ghi trong metadata của object S3 |

### 3.2 Cách nói đúng mà vẫn đơn giản

> "File và object chứa cùng loại dữ liệu. Khác ở **cách gọi tên**. File nằm trong cây thư mục: muốn tới `baocao.pdf` phải đi `Z:\phong-ke-toan\2026\baocao.pdf`, qua từng tầng. Object thì giống quầy gửi đồ: mỗi món có một **mã số (key)**, đưa mã là lấy ngay, không có tầng nào. Vì không có cây thư mục, kho object nới ra tới hàng tỷ món, cỡ PB, mà vẫn lấy nhanh. Mỗi món còn được dán **nhãn (metadata)** tùy ý, ví dụ `khach-hang=A`. Ứng dụng dùng nhãn đó để tự quản lý. Lưu ý: S3 **không tự tìm theo nội dung**, chỉ lọc theo đầu tên. Muốn tìm theo nhãn thì cần thêm một hệ thống chỉ mục."

**Câu tránh:** "object tìm kiếm nhanh hơn file". **Câu nên nói:** "object **lấy theo tên** nhanh và **mở rộng** dễ hơn file".

### 3.3 Thầy có thể hỏi vặn

| Câu hỏi | Trả lời gọn |
|---|---|
| Vậy metadata để làm gì? | Ứng dụng đọc nhãn mà không cần tải cả file; dùng trong luật phân quyền, vòng đời, báo cáo chi phí. Tìm theo nhãn thì cần thêm chỉ mục |
| CephFS có metadata không? | Có. MDS giữ tên, thư mục, quyền; nội dung file nằm ở OSD |
| Sao Facebook không dùng file server? | Hàng tỷ ảnh, cỡ PB: cây thư mục và một máy chủ file không gánh nổi; kho object chia ra nhiều máy |

---

## 4. Các câu nói trong buổi seminar thử

Mốc thời gian theo `docs/ban-ghi-seminar-thu.md`; từ bị nhận dạng sai đã giải nghĩa theo Phụ lục của `TODO.md`. "Ai nói" ghi Nhóm hoặc Thầy. Bảng nêu cả phía thầy, cho công bằng.

### 4.1 Câu của nhóm

| Mốc | Câu (đã giải nghĩa) | Kết luận | Câu đúng nên nói |
|---|---|---|---|
| 06:27 | MGR "tạo giao diện dashboard… để tìm quét đồ" | ĐÚNG MỘT PHẦN | MGR chạy dashboard và các module quản lý, theo dõi cụm |
| 06:34 | MON "giữ bản đồ… lưu trữ như thế nào, giữ ở đâu" | ĐÚNG MỘT PHẦN | MON giữ bản đồ cụm (có những máy, OSD nào, đang sống hay chết). MON **không** biết từng object nằm đâu; client tự tính bằng CRUSH |
| 06:56 | RBD "không qua gateway nào" | ĐÚNG | — |
| 06:56 | RBD "làm việc trực tiếp với cái ổ cứng ở dưới luôn" | **SAI** | "Đi qua mạng IP, nói thẳng với MON và OSD, không qua gateway" (mục 1) |
| 06:56 | "radio block device" | Lỗi nhận dạng / nói nhầm | **RADOS Block Device** |
| 07:19 | RGW "hay gọi là S3 API, lưu dữ liệu xuống OSD" | ĐÚNG | RGW cung cấp S3 API, dịch sang RADOS |
| 07:19 | File SMB "nó qua cái giao thức là S3" | **SAI** | SMB tới **Samba** (gateway file); Samba dùng libcephfs nói với CephFS. S3 không dính gì tới đường này |
| 07:19 | "SMB đi qua một cái cổng là CephFS" | ĐÚNG MỘT PHẦN | Cổng là **Samba**; CephFS là filesystem đứng sau |
| 07:19 | Dữ liệu thật xuống ổ đĩa, metadata do MDS quản lý | ĐÚNG | — |
| 09:29 | "[Samba] là người phiên dịch, dịch SMB sang CephFS" | ĐÚNG (nếu là Samba) | Nói rõ "Samba", vì nghe rất dễ nhầm với "S3" |
| 09:42 | MDS giữ metadata, OSD giữ dữ liệu, file lưu trên 3 máy | ĐÚNG | Pool `cephfs.cephfs.data` replicated ×3 |
| 11:20 | "RBD là random block" | **SAI** | RBD = RADOS Block Device |
| 11:24 | KRBD là driver trong kernel | ĐÚNG | — |
| 11:27 | "kết nối thông qua giao thức RBD để kết nối xuống" | ĐÚNG MỘT PHẦN | Giao thức trên dây là **giao thức riêng của Ceph (messenger v2) trên TCP/IP**; RBD là cách chia ổ thành object |
| 11:40 | "Không, xuống dưới luôn à?" (trả lời câu "hay phải qua IP?") | **SAI** | "Qua IP ạ, tới IP của MON và OSD" |
| 12:29 | "Object là… một cái cổng Ceph" | **SAI** | Object là một món dữ liệu (nội dung + metadata + key). Cổng là RGW |
| 12:37–12:42 | Block là "ổ đĩa ẩn", "ổ cứng của kernel" | **SAI / mơ hồ** | "Ổ ảo nằm trong cụm Ceph, gắn vào Kali qua mạng; kernel có driver để dùng nó" |
| 12:45 | aws cli là "công cụ của Amazon" | ĐÚNG | Dùng được với mọi kho tương thích S3, kể cả RGW |
| 12:50–13:04 | rclone để đồng bộ dữ liệu | ĐÚNG | — |
| 13:04–13:25 | Presigned URL gửi cho người ngoài, hết hạn sau 60 giây | ĐÚNG | [đã chạy 18/11: curl 200 rồi 403] |
| 14:00 | UC4 "chỉ có một cái user" | **SAI** | Có 2 user: `nhom7-owner` (chủ bucket) và `alice-ro`; cơ chế còn hỗ trợ group, role (mục 2) |

### 4.2 Câu của thầy (để nhóm hiểu, không phải để cãi)

| Mốc | Ý của thầy | Kết luận | Ghi chú |
|---|---|---|---|
| 00:28–01:30 | Hết slot → tủ đĩa → logical volume → map vào máy chủ = block | ĐÚNG | Mô tả SAN; dùng làm phần mở đầu (Phiên D, F) |
| 01:05, 11:53 | Chỉ có hai cách map block: FC và iSCSI | ĐÚNG MỘT PHẦN | Đúng với SAN thường gặp; còn NVMe-oF, FCoE; Ceph có cách riêng (1.3) |
| 11:37–11:41 | Phải đi qua IP của Ceph | ĐÚNG | Đây là câu trả lời nhóm cần nói |
| 02:25 | File và object lưu cùng loại dữ liệu | ĐÚNG | O1 |
| 03:22 | Object có metadata → search nhanh, biết mảnh nằm đâu | ĐÚNG MỘT PHẦN | O4, O5, O10 |
| 04:21–04:28 | File server 500 GB search treo máy, kiến trúc cũ | ĐÚNG MỘT PHẦN | O7, O8 |
| 14:28–14:47 | Role-based: tạo role → gán quyền → cho user vào role | ĐÚNG với dashboard; ĐÚNG MỘT PHẦN với RGW | Mục 2.2 |

**Ghi chú cho `TODO.md`:** TODO ghi "SMB qua giao thức S3 (06:56)". Theo bản ghi, câu này ở mốc **07:19**; mốc 06:56 là câu "RBD trực tiếp với ổ cứng".

---

## 5. Rà tài liệu nhóm, runbook, file giải thích sơ đồ

### 5.1 Các khẳng định chính

| # | Khẳng định (file, dòng) | Kết luận | Nguồn | Hành động |
|---|---|---|---|---|
| R1 | "rbd/krbd trên Kali → **thẳng** OSD, không qua gateway" (`application-explain.md` 22, 42, 66, 83; `tai-lieu-nhom.md` 441, 446; sơ đồ `slide07` mũi tên `C_RBD → D_OSD`) | ĐÚNG nhưng **dễ hiểu sai**: thiếu "qua mạng", thiếu MON | B1–B4 | Thêm "qua mạng IP, hỏi MON rồi tới OSD" (S2) |
| R2 | "Sao không có gateway? krbd nói thẳng MON và OSD, nhanh hơn" (`giai-thich-uc.md` 200) | ĐÚNG MỘT PHẦN: "nhanh hơn" không có số đo; lý do thật là client tự tính vị trí (CRUSH) nên không cần ai đứng giữa | B8 | Sửa câu (S3) |
| R3 | Cổng OSD 6800–7300 (4 chỗ) | SAI | B6 | S1 |
| R4 | "MDS mặc định 4 GiB cache; docs khuyến nghị ≥ 8 GB RAM" (`tai-lieu-nhom.md` 1648, câu vấn đáp 5) | ĐÚNG MỘT PHẦN: 4 GiB đúng [mã nguồn `mds.yaml.in`: `4_G`]; docs Tentacle không còn "≥ 8 GB" mà ghi "We recommend 1 GiB as a minimum" [docs `start/hardware-recommendations`]. Lab dùng 512 MiB, **dưới** mức tối thiểu đó; chấp nhận được vì lab ít file | — | Sửa câu trả lời (S4) |
| R5 | "CephFS pool data mặc định nên replicated [docs, chưa kiểm lại trên Tentacle]" (`tai-lieu-nhom.md` 1693, câu 50) | ĐÚNG | [docs Tentacle] `cephfs/createfs/`: "Use of an EC pool for the default data pool is discouraged" | Đổi nhãn (S5) |
| R6 | "krbd khác librbd… [kinh nghiệm]" (`tai-lieu-nhom.md` 1685, câu 42) | ĐÚNG | [docs] `rbd/`: kernel modules hoặc librbd; "Kernel modules can use Linux page caching" | Đổi nhãn (S5) |
| R7 | Module `smb` "under active development" (runbook 04 dòng 38, 07 dòng 219, README 29; `tai-lieu-nhom.md` 1764) | ĐÚNG, nhưng câu này nằm ở trang `cephadm/services/smb`, không phải `mgr/smb` | [mã nguồn] `doc/cephadm/services/smb.rst` dòng 9 | Ghi đúng trang khi trích trong báo cáo (E) |
| R8 | iSCSI "in maintenance as of November 2022" | ĐÚNG | [mã nguồn] `doc/rbd/iscsi-overview.rst` dòng 47 | — |
| R9 | Tentacle bật autoscaler; pool tạo không ghi `pg_num` bắt đầu với 1 PG; `mon_max_pg_per_osd` 250; `mon_target_pg_per_osd` 100 | ĐÚNG | [mã nguồn] `global.yaml.in` (mô tả của `osd_pool_default_pg_num`), `mgr.yaml.in` | — |
| R10 | `mon_osd_down_out_interval` mặc định 10 phút | ĐÚNG | [mã nguồn] `mon.yaml.in`: `10_min` | — |
| R11 | Cephadm bật `osd_memory_target_autotune` mặc định (E10) | ĐÚNG | [docs] `cephadm/services/osd/`: "Cephadm sets `osd_memory_target_autotune` to `true` by default" (mặc định gốc trong `global.yaml.in` là false; cephadm đặt lại) | — |
| R12 | Rate limit RGW tính theo từng instance | ĐÚNG | [docs] `radosgw/admin/`: "per minute per RGW instance" | Nâng nguồn từ blog lên docs |
| R13 | `rgw_s3_auth_use_sts` mặc định false | ĐÚNG | [mã nguồn] | — |
| R14 | Samba chỉ SMB2/SMB3 | ĐÚNG | [docs] `mgr/smb/`: "only supports SMB2 and SMB3" | — |
| R15 | MDS chỉ giữ metadata; dữ liệu file đi từ Samba (libcephfs) thẳng tới OSD | ĐÚNG | [docs] `architecture/` (MDS "manages file metadata"; client nói thẳng với OSD). Lab có thêm container `cephfs-proxy` nằm giữa Samba và libcephfs [đã chạy 17/11], vẫn không đi qua MDS | Sơ đồ có thể ghi `cephfs-proxy` (D, tùy) |
| R16 | Ổ RBD dùng chung giữa 2 máy với ext4 sẽ hỏng filesystem | ĐÚNG | Hiểu biết chung về filesystem không có cluster (ext4); docs Ceph không nói riêng | Giữ |
| R17 | Kernel client không chạy chung máy với OSD (F5) | ĐÚNG, nay có docs | [docs] `rados/troubleshooting/troubleshooting-pg/`: "DO NOT mount kernel clients directly on the same node as your Ceph Storage Cluster"; `start/quick-rbd/` (dùng VM thì được) | Đổi nhãn F5 |
| R18 | Tầng 2 UC4 (IAM Accounts, group) | [dự kiến]: chưa chạy | runbook 05 dòng 452 | Xem 8.4 (đề xuất chạy) |

### 5.2 Nhãn `[?]` và `[dự kiến]` trong `tai-lieu-nhom.md`

- **T6, T7 còn ghi "[dự kiến] / chưa chạy" cho cả lab**, trong khi cụm đã dựng và quay đủ UC1–UC6 ngày 18/11. Runbook (mới hơn) và `giai-thich-uc.md` mục 10 mới là nguồn đúng. Đây là việc đổi nhãn hàng loạt. Đề xuất: **không** sửa từng dòng trong tài liệu nhóm; Phiên E lấy số liệu từ runbook + video, rồi đề xuất bỏ T6/T7 khi báo cáo đã có ch.4–5 (đúng mục "file nào đã gộp hết vào báo cáo → đề xuất bỏ" của Phiên E).
- Các `[?]` đã có câu trả lời trong runbook 07 mục 5: dòng 812 (placement Samba), 855 (`--mode=0777`, F6), 856 (`cephfs-proxy` có thật), 1364/1496/1768 (`osd.default` → `set-unmanaged`). Không cần kiểm lại.
- Các `[?]` còn lại chỉ liên quan dựng lab (chrony, tag image, UEFI snapshot, aws cli `endpoint_url`). Lab đã chạy được nên không ảnh hưởng báo cáo; để nguyên.

---

## 6. Danh sách sửa (S1–S5 đã sửa 16/12)

**Trạng thái (16/12):** nhóm duyệt S1–S5, đã sửa trong working tree; S6 chuyển sang Phiên G; S7 đã sửa trong `TODO.md`. Sơ đồ (mũi tên RBD → OSD trong `slide07`, ảnh PNG) để Phiên D vẽ lại.

Chỉ sửa lỗi kỹ thuật rõ ràng. Không sửa `ban-ghi-seminar-thu.md` (bản ghi lời nói). Không sửa file AI cũ (sẽ xóa).

| Mã | File, dòng | Hiện tại | Sửa thành |
|---|---|---|---|
| S1 | `tai-lieu-nhom.md` 608–611; `kien-truc/slide09-infrastructure.mmd` 40–43; `kien-truc/infrastructure-explain.md` 37 | `OSD 6800–7300` | `OSD 6800–7568` (PNG xem trước để Phiên D vẽ lại) |
| S2 | `kien-truc/application-explain.md` 22, 42, 66, 73, 83; `tai-lieu-nhom.md` 441, 446, 863 | "nói/đi **thẳng** OSD, không qua gateway" | "qua mạng IP bằng giao thức của Ceph: hỏi MON lấy bản đồ cụm, rồi gửi thẳng tới OSD; không qua gateway" (câu ngắn gọn theo từng chỗ) |
| S3 | `giai-thich-uc.md` 200 | "krbd nói thẳng MON và OSD, nhanh hơn" | "Kali tự tính dữ liệu nằm ở OSD nào (CRUSH) nên không cần máy đứng giữa; vẫn đi qua mạng IP tới MON, OSD" |
| S4 | `tai-lieu-nhom.md` 1648 (câu 5) | "docs khuyến nghị ≥ 8 GB RAM…" | "docs Tentacle khuyến nghị cache tối thiểu 1 GiB; lab hạ 512 MiB vì ít file, đã chạy ổn [đã chạy 17/11]" |
| S5 | `tai-lieu-nhom.md` 1685 (câu 42), 1693 (câu 50) | `[kinh nghiệm]`, `[docs, chưa kiểm lại trên Tentacle]` | `[docs Tentacle]` |
| S6 | `tai-lieu-nhom.md` T9: thêm 3 câu vấn đáp | — | "Block nối bằng gì?" (1.4) · "Có bao nhiêu role/permission?" (2.6) · "Object tìm nhanh hơn file?" (3.3); hoặc để Phiên G thêm (xem 8.4) |
| S7 | `TODO.md` Phiên B | "SMB qua giao thức S3 (06:56)" | "(07:19)" |

---

## 7. Bằng chứng lab 16/12

> Chạy 16/12/2026 lúc 14:18 trên LAP-24 (kernel 7.1.5; cụm 3 node ceph1–ceph3, ceph4 tắt). Script chỉ đọc: map `nhom7-disk` rồi unmap, không ghi gì vào ổ; không in key. Nhãn: **[đã chạy 16/12]**.

### 7.1 Block đi qua mạng IP (trên host Kali)

```text
$ sudo rbd device map rbd/nhom7-disk --id kali-rbd
/dev/rbd0
$ lsmod | grep -E '^(rbd|libceph)'
rbd                   135168  1
libceph               606208  1 rbd
$ sudo ss -tnpe '( dport = :3300 or dport = :6789 or ( dport >= :6800 and dport <= :7568 ) )'
State Recv-Q Send-Q Local Address:Port    Peer Address:Port Process
ESTAB 0      0      192.168.122.1:48460 192.168.122.11:3300 ino:154641 sk:2 cgroup:/ <->
ESTAB 0      0      192.168.122.1:56686 192.168.122.13:6800 ino:149856 sk:1 cgroup:/ <->
ESTAB 0      0      192.168.122.1:54724 192.168.122.12:6802 ino:154652 sk:3 cgroup:/ <->
```

Đọc kết quả:
- Kali (`192.168.122.1`) mở **kết nối TCP** tới `ceph1:3300` (MON, giao thức msgr2) và tới `ceph3:6800`, `ceph2:6802` (OSD). Đây là bằng chứng trực tiếp cho câu "**qua mạng IP, giao thức của Ceph**" (B1–B5).
- Cột `Process` **trống**: kết nối do driver trong kernel mở, không phải do một chương trình chạy ở user space. Khớp với "krbd là driver trong nhân Linux".
- Không có kết nối tới cổng 3260 (iSCSI) hay 4420 (NVMe/TCP): **không có gateway**.
- Kali chỉ nối tới một MON (đủ để lấy bản đồ) và chỉ tới những OSD đang giữ dữ liệu nó vừa đọc. Lúc mới map, Kali chỉ đọc phần đầu image (`rbd_header…` trên `osd.2`), nên chưa nối tới `osd.0`. Khi ghi nhiều dữ liệu thì sẽ có thêm kết nối tới các OSD khác.

Driver Ceph trong kernel (`/sys/kernel/debug/ceph/<fsid>.client104505/`): `monc` cho thấy đã có `monmap 3`, `osdmap 403` (đã lấy bản đồ cụm từ MON); `osdc` cho thấy driver đang theo dõi object `rbd_header.12570859a81c0` ở PG `10.1`, nhóm OSD `[2,1,0]`, chính là osd.2 trước. Nghĩa là **client tự biết object nằm ở OSD nào** (B8).

### 7.2 Địa chỉ MON, OSD (trên ceph1)

```text
$ ceph mon dump | grep -E '^[0-9]+:'
0: [v2:192.168.122.11:3300/0,v1:192.168.122.11:6789/0] mon.ceph1
1: [v2:192.168.122.13:3300/0,v1:192.168.122.13:6789/0] mon.ceph3
2: [v2:192.168.122.12:3300/0,v1:192.168.122.12:6789/0] mon.ceph2
$ ceph osd dump | grep -E '^osd\.'      (rút gọn: địa chỉ public, địa chỉ cluster)
osd.0 up in … [v2:192.168.122.11:6802, v1:…:6803] [v2:…:6804, v1:…:6805]
osd.1 up in … [v2:192.168.122.12:6802, v1:…:6803] [v2:…:6804, v1:…:6805]
osd.2 up in … [v2:192.168.122.13:6800, v1:…:6801] [v2:…:6802, v1:…:6803]
```

- Mỗi MON nghe 3300 (v2) và 6789 (v1): khớp B5.
- OSD dùng 6800–6805: nằm ở đầu dải 6800–7568 (B6). Lab chỉ dùng vài cổng đầu nên con số 7300 cũ không gây lỗi gì.
- `ceph versions`: mọi daemon (3 MON, 2 MGR, 3 OSD, 2 MDS, 1 RGW) đều `20.2.5 tentacle`.

### 7.3 Phân quyền (trên ceph1)

| Lệnh | Kết quả | Ý nghĩa |
|---|---|---|
| `ceph auth get client.kali-rbd` (bỏ dòng key) | `mon "profile rbd"` · `osd "profile rbd pool=rbd"` · `mgr "profile rbd pool=rbd"` | CephX: Kali chỉ được dùng RBD trong pool `rbd` (K1, mục 2.1) |
| `radosgw-admin user list` | `nhom7-owner`, `alice-ro`, `quota-user`, `rl-user`, `dashboard` | Có 2 user cho UC4 (sửa câu "chỉ có một user" ở 14:00). User `dashboard` do dashboard tự tạo để quản lý RGW |
| `radosgw-admin account list`, `role list` | Rỗng | UC4 tầng 2 (account, group) và role chưa làm (R18) |
| `ceph config get client.rgw rgw_s3_auth_use_sts` | `false` | STS/AssumeRole chưa bật (P8) |
| `ceph dashboard ac-role-show` | 9 role: administrator, read-only, block-manager, rgw-manager, cluster-manager, pool-manager, cephfs-manager, ganesha-manager, smb-manager | Khớp mã nguồn (mục 2.2) |
| `ceph dashboard ac-role-show administrator` | **19 scope** × 4 quyền (create, delete, read, update), gồm cả `nvme-of`, `smb`, `user` | Khớp mã nguồn; docs liệt kê thiếu 3 scope |
| `ceph dashboard ac-user-show` | `["admin"]` | Dashboard mới có 1 user. Muốn demo RBAC của dashboard thì tạo thêm user, gán role `read-only` |

## 8. Đầu vào cho các phiên sau

### 8.1 Phiên D (sơ đồ)

1. **Hình mở đầu "block / file / object"** theo cách thầy vẽ (4.2). Đặt hình SAN cạnh hình Ceph RBD theo bảng 1.3: cùng kết quả "máy thấy một ổ trống", khác đường nối.
2. **Sơ đồ block (UC2):** Kali → (mạng IP 192.168.122.0/24) → MON (3300, mũi tên "lấy bản đồ cụm") và → nhiều OSD (6800–7568, mũi tên "đọc/ghi dữ liệu"). Ghi chữ "giao thức Ceph trên TCP/IP" trên đường nối. **Không** ghi "RBD + KRBD"; dùng "driver Ceph trong nhân Linux".
3. **Nét đứt "ngoài phạm vi":** máy Windows/VMware → iSCSI gateway (bảo trì từ 11/2022) / NVMe-oF gateway → cụm. Windows còn có `rbd-wnbd` (client trực tiếp).
4. **Sơ đồ phân quyền UC4:** ba ô *Ai* (user / group / role) → *Policy* (Effect, Action, Resource) → *Cái gì* (bucket / object); hai chỗ gắn luật: bucket policy và IAM policy; ghi chú "mặc định cấm · Deny thắng Allow". Ví dụ: group `readonly` ← `bob`; bucket `nhom7-data` ← policy alice-ro.
5. Có thể thêm một hình nhỏ "3 lớp phân quyền của Ceph" (2.1) nếu slide còn chỗ.
6. **Sửa số:** cổng OSD 6800–7568 (Infrastructure). Application: thêm mũi tên client → MON cho block (hiện chỉ có `C_RBD → D_OSD`).
7. File: mũi tên Samba → MDS (metadata) và Samba → OSD (dữ liệu) vẫn đúng (R15).

### 8.2 Phiên E (báo cáo)

1. **Ch.2:** viết block theo trình tự SAN → Ceph (1.3); nêu đủ ba cách nối (FC/iSCSI/NVMe-oF) rồi tới giao thức của Ceph; trích B1–B5 với nguồn.
2. **Ch.2:** viết file/object theo 3.2; **không** viết "object tìm nhanh hơn nhờ metadata".
3. **Ch.2 hoặc ch.3:** mục "Cơ chế phân quyền" theo 2.1–2.4 (3 lớp; IAM: principal–action–resource, mặc định cấm, Deny thắng; RBAC kiểu group).
4. **Mục "Yêu cầu / Giải pháp bảo mật" của mẫu:** dùng 3 lớp ở 2.1: CephX (`client.kali-rbd`, least privilege), IAM (alice-ro), dashboard RBAC; cộng thêm SigV4 (secret không đi qua mạng khi ký) và bản vá CVE-2025-30156 (key `aes256k`).
5. **Ch.4–5:** lấy trạng thái lab từ runbook + video 18/11, không lấy từ T6/T7 của tài liệu nhóm (5.2). Ghi rõ phần chưa chạy: UC4 tầng 2, AssumeRole, iSCSI/NVMe-oF.
6. **Tài liệu tham khảo:** dùng danh sách Phụ lục C (đã có URL đúng bản Tentacle).
7. Gotcha và cách giải thích đã kiểm ở Phụ lục A, B: dùng bản đã sửa; xong thì đề xuất xóa `docs/cu/ngu-canh-ai-cu.md`.

### 8.3 Phiên F (slide)

1. **UC2:** một slide trả lời thẳng "Qua mạng IP · giao thức Ceph · không FC, không iSCSI" (1.4), kèm hình D2 và (nếu có) ảnh `ss -tn` ở mục 7.
2. **UC4:** slide cơ chế trước (2.4 bước 1–4), rồi mới slide use case alice-ro. Trả lời câu "bao nhiêu quyền" bằng con số 80 action, 4 nhóm.
3. **Phần mở đầu:** block/file/object theo cách thầy làm mẫu; câu về object dùng 3.2.
4. Câu chốt `⟹` gợi ý:
   - "⟹ Block của Ceph đi qua mạng IP, không cần tủ đĩa, không cần FC."
   - "⟹ Phân quyền S3 = Ai · Được làm gì · Trên cái gì; không ghi là cấm."
   - "⟹ Object lấy theo tên, không đi qua cây thư mục, nên mở rộng tới PB."

### 8.4 Phiên G (vấn đáp)

- Bảng hỏi vặn: 1.5, 2.6, 3.3. Danh sách câu từng nói sai: 4.1 (tập nói lại cho đúng).
- **Câu dễ bị hỏi vặn nhất:**
  1. "Vậy cái này có phải iSCSI không?" → Không (1.5).
  2. "Có bao nhiêu role?" → RGW không có role dựng sẵn; nhóm tự tạo group; dashboard có 9 role (2.6).
  3. "Chứng minh qua mạng" → `ss -tn` (mục 7).
  4. "Metadata giúp tìm kiếm thế nào?" → S3 chỉ lọc theo đầu tên; muốn tìm theo nhãn cần chỉ mục (3.3).
  5. "MON có biết file nằm ở đâu không?" → Không; MON giữ bản đồ cụm, client tự tính bằng CRUSH (4.1, mốc 06:34).
- **Đề xuất (ĐỀ XUẤT, nhóm quyết):** chạy thử UC4 tầng 2 (account → group `readonly` → `bob`) trên lab trước buổi báo cáo, khoảng 15 phút, theo runbook 05 mục tầng 2. Làm vậy thì trả lời được câu "tạo role → gán quyền → cho user vào" bằng demo thật thay vì chỉ trình bày.

---

## Phụ lục A. Kiểm chứng mục 5 (gotchas) của file AI cũ

Kết luận: **GIỮ** (đúng, dùng được) · **SỬA** (đúng ý nhưng sai chi tiết, nguồn) · **BỎ** (hết tác dụng). Cột "Đi đâu" chỉ nơi nên giữ nội dung sau khi xóa file AI: `RB07` = `runbook/07-operations-troubleshooting.md`; `—` = chỉ cần ở đây.

| ID | Kết luận | Nguồn đã kiểm | Nội dung đã sửa / ghi chú | Đi đâu |
|---|---|---|---|---|
| F1 | GIỮ (đã xong) | [đã chạy 11/11] module `smb` chạy được; "under active development" nằm ở `cephadm/services/smb.rst` | Thành bài học: "thử thành phần rủi ro sớm nhất" | — (đã ở runbook 04) |
| F2 | SỬA | [mã nguồn] mặc định `4_G`; [docs Tentacle] "We recommend 1 GiB as a minimum" | Lý do: "cache mặc định 4 GiB, ceph2 chỉ 4.5 GB; docs khuyên tối thiểu 1 GiB, lab dùng 512 MiB vì ít file" | RB07 |
| F3 | GIỮ | [docs] `cephfs/standby` (`standby_count_wanted`, đặt 0 thì tắt cảnh báo) | — | RB07 |
| F4 | GIỮ | kinh nghiệm; khớp sơ đồ Deployment | — | RB07 |
| F5 | SỬA (nâng nguồn) | [docs] `troubleshooting-pg`, `quick-rbd` | Docs cấm mount kernel client trên chính node của cụm, trừ khi client nằm trong VM. Lab: client ở host Kali, OSD trong VM → không chung kernel, đúng ý docs | RB07 |
| S1 | GIỮ | [đã chạy] runbook 05 đặt `when_required` cho mọi profile; RGW Tentacle có hỗ trợ checksum mới không: [?] | — | — (đã ở runbook 05) |
| S2 | GIỮ | kinh nghiệm (ngưỡng multipart mặc định 8 MB của aws cli) | — | — |
| S3 | GIỮ | [đã chạy 18/11] ETag `-13` | — | — |
| S4 | GIỮ | kinh nghiệm; [đã chạy] profile `us-east-1`, path-style | — | — |
| S5 | GIỮ | [đã chạy 18/11] 200 rồi 403 | — | — |
| S6 | GIỮ | kinh nghiệm; [đã chạy 18/11] rate limit ra 503 | — | RB07 |
| S7 | GIỮ | kinh nghiệm (SigV4 từ chối request lệch giờ quá ~15 phút) | — | RB07 |
| R1 | GIỮ | sơ đồ Deployment; [đã chạy 18/11] tắt ceph3 | — | RB07 |
| R2 | SỬA (nâng nguồn) | [docs] `radosgw/admin/`: "per minute per RGW instance" | Nguồn: docs Tentacle thay blog | RB07 |
| R3 | GIỮ | [docs] `radosgw/admin/` (quota thống kê cache theo từng RGW); [đã chạy 18/11] `QuotaExceeded` | — | — |
| R4 | GIỮ | [?] chưa kiểm; UC6-S1 là Should | — | — |
| R5 | GIỮ | [docs] `radosgw/account/` | — | — |
| R6 | GIỮ | [docs] account ARN; [đã chạy 18/11] `arn:aws:iam:::user/alice-ro` khớp | — | — |
| R7 | SỬA (nâng nguồn) | [docs] `radosgw/STS/`; [mã nguồn] default false | Nguồn: docs + mã nguồn | — |
| E1 | GIỮ | [docs] `erasure-code` ("We recommend that `min_size` be `K+1` or greater"); [đã chạy 18/11] | — | — |
| E2 | GIỮ | [docs] | — | — |
| E3 | GIỮ | kinh nghiệm; runbook làm đúng thứ tự | — | — |
| E4 | GIỮ | kinh nghiệm | — | — |
| E5 | GIỮ | kinh nghiệm | — | RB07 |
| E6 | GIỮ | kinh nghiệm | — | — |
| E7 | BỎ | Phương án B không dựng (D20) | — | — |
| E8 | GIỮ | [mã nguồn v20.2.5] mô tả `osd_pool_default_pg_num`: pool mới "will start out with 1 pg"; 250 / 100 | — | — |
| E9 | GIỮ | kinh nghiệm; [đã chạy 18/11] video ngưỡng đầy | — | RB07 |
| E10 | SỬA (nâng nguồn) | [docs] `cephadm/services/osd/` | Nguồn: docs cephadm thay docs Red Hat | — |
| E11 | GIỮ | kinh nghiệm; số đo lúc backfill vẫn chưa có (D11) | — | — |
| H1 | GIỮ | kinh nghiệm | — | — |
| H2 | GIỮ | kinh nghiệm | — | RB07 |
| H3 | GIỮ | kinh nghiệm; runbook 06 dùng snapshot `truoc-demo` | — | RB07 |
| H4 | GIỮ | runbook 07 mục 5 dòng 4: `makestep 1 -1` → chrony tự bước giờ | Ghi thêm: lab đã tự động hóa | — |
| H5 | GIỮ | kinh nghiệm | — | — |
| H6 | GIỮ | runbook 07 mục 5 dòng 18 | — | — |
| H7 | GIỮ | kinh nghiệm | — | RB07 |
| H8 | GIỮ | [docs] | — | — |
| H9 | GIỮ | [docs] | — | — |
| M1 | GIỮ | kinh nghiệm | — | RB07 |
| M2 | SỬA | Số đo 17/11: lề host ≈ 7 GiB khi bật ceph4, không phải 2.5 GiB | Lý do: "giữ lề RAM; ngưỡng đầy làm hỏng các bước sau" | RB07 |
| M3 | GIỮ | [đã chạy 18/11] video | — | — |
| M4 | GIỮ | kinh nghiệm | — | RB07 |
| K1 | GIỮ | [docs] `profile rbd`; [đã chạy 18/11] | — | — |
| K2 | GIỮ | kinh nghiệm | — | RB07 |
| K3 | SỬA | [đã chạy 18/11] map được image mặc định | Giữ làm dự phòng; ghi "trên kernel 7.1.5 không gặp" | — |
| K4 | GIỮ | [docs] `auth-config-ref` (`aes256k`); [đã chạy 04/11] | — | — |
| N1 | GIỮ | [docs] `cephadm/services/mon` | — | — |
| N2 | GIỮ | [?] có kéo lại image không: chưa ghi kết quả | — | — |
| N3 | GIỮ | kinh nghiệm | — | — |
| N4 | GIỮ | [mã nguồn] `mon_osd_down_out_interval` = `10_min` | — | — |

Tổng: 51 gotcha (F 5, S 7, R 7, E 11, H 9, M 4, K 4, N 4). Giữ 43; sửa 7 (F2, F5, R2, R7, E10, M2, K3; trong đó F5, R2, R7, E10 chỉ nâng nguồn); bỏ 1 (E7).

Gotcha mới mà runbook 07 mục 5 đề xuất (H10 `host-passthrough`, H11 `catatonit`/`jq`, H12 chép khóa SSH qua user thường, H13 podman ≥ 4.1 cho Samba, F6 `--mode=0777`) đã nằm sẵn trong runbook, không cần chép từ file AI.

## Phụ lục B. Kiểm chứng mục 6 (cách giải thích) của file AI cũ

| Khái niệm | Kết luận | Nguồn / ghi chú | Bản dùng cho báo cáo |
|---|---|---|---|
| 3 kiểu lưu trữ | SỬA | Thêm "block đi qua mạng" | "Block = ổ trống gắn vào máy **qua mạng**; File = cây thư mục + phân quyền (SMB/NFS); Object = quầy gửi đồ: dữ liệu + metadata + key, lấy qua HTTP. Ceph làm cả 3 trên một cụm, chung RADOS bên dưới" |
| S3 (secret không gửi qua mạng) | SỬA | Đúng khi ký request (SigV4). Secret vẫn đi qua mạng **một lần** lúc tạo key (output `radosgw-admin`, hoặc phản hồi `CreateAccessKey`) | Thêm "…khi dùng; chỉ lộ lúc tạo key, nên giữ kín lúc đó" |
| Storage gateway | GIỮ | Thêm một câu: iSCSI/NVMe-oF là gateway cho block, ngoài phạm vi (1.2) | Như cũ + câu thêm |
| SDS | GIỮ | — | Như cũ |
| Ceph (ẩn dụ nhà kho) | GIỮ | MON cần đa số [docs `architecture/`]; thêm "MON không biết từng món nằm đâu" | Như cũ + câu thêm |
| Pool / PG / CRUSH | GIỮ | [docs `architecture/`] | Như cũ |
| Thêm node | GIỮ | [đã chạy 18/11] | Như cũ |
| Node chết và gỡ node | GIỮ | — | Như cũ |
| Erasure coding (XOR) | GIỮ | Phép tính đúng: 1010 ⊕ 0110 = 1100; 1010 ⊕ 1100 = 0110 | Như cũ |
| Replication vs EC | GIỮ | — | Như cũ |
| min_size | GIỮ | — | Như cũ |
| Vì sao bỏ TrueNAS / MinIO | GIỮ | — | Như cũ |

---

## Phụ lục C. Nguồn

**Ceph Tentacle (docs.ceph.com/en/tentacle/…):** `architecture/` · `rbd/` · `rbd/rbd-ko/` · `rbd/iscsi-overview/` · `rbd/nvmeof-overview/` · `rbd/nvmeof-requirements/` · `rbd/nvmeof-target-configure/` · `rbd/nvmeof-initiators/` · `rbd/rbd-windows/` · `rados/configuration/msgr2/` · `rados/configuration/network-config-ref/` · `rados/operations/user-management/` · `rados/troubleshooting/troubleshooting-pg/` · `start/quick-rbd/` · `start/hardware-recommendations/` · `cephfs/createfs/` · `cephfs/standby/` · `mgr/dashboard/` · `mgr/smb/` · `cephadm/services/smb/` · `cephadm/services/osd/` · `radosgw/account/` · `radosgw/iam/` · `radosgw/bucketpolicy/` · `radosgw/role/` · `radosgw/STS/` · `radosgw/admin/` · `radosgw/elastic-sync-module/`. Đọc 16/12/2026.

**Mã nguồn Ceph, tag `v20.2.5`** (github.com/ceph/ceph): `src/common/options/global.yaml.in` (`ms_bind_port_*`, `osd_pool_default_pg_num`, `mon_max_pg_per_osd`) · `mon.yaml.in` · `mds.yaml.in` · `mgr.yaml.in` · `rbd.yaml.in` · `src/rgw/rgw_iam_policy.h` (danh sách action) · `src/pybind/mgr/dashboard/security.py` (scope, quyền) · `src/pybind/mgr/dashboard/services/access_control.py` (role hệ thống) · `doc/…` như trên.

**AWS:** IAM User Guide: `reference_policies_evaluation-logic`, `reference_policies_evaluation-logic_policy-eval-denyallow`, `access_policies`, `id_roles`, `id_groups`, `introduction_attribute-based-access-control` · S3: `API_ListObjectsV2`, `UsingMetadata`. Đọc 16/12/2026.

**Chuẩn khác:** IETF RFC 7143 (iSCSI, cổng 3260).

**Lab:** video 18/11 (`giai-thich-uc.md` mục 10) · runbook 01–07 · số đo RAM 17/11 · lệnh 16/12 (mục 7).
