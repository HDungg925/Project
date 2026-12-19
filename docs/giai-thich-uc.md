# NT132 · Project 2 · Giải thích 6 use case cho người mới

> **Nhóm 7 · Đề tài 2** · bản 24/11/2026. File này giải thích **bằng lời đơn giản** mỗi use case (UC) làm gì, chứng minh điều gì, **vì sao** phải chạy từng lệnh, kết quả đúng trông thế nào, xem gì trên dashboard Ceph, và thầy có thể hỏi gì.
> Lệnh để **gõ** nằm ở runbook: [05 – Client và use case](../runbook/05-clients-use-cases.md), [06 – Thêm node ceph4](../runbook/06-scale-out-node.md). Đặc tả gốc: tài liệu nhóm `docs/tai-lieu-nhom.md` mục T6. File này là chỗ để **hiểu**; runbook là chỗ để **làm**.
> Thứ tự gợi ý khi học lần đầu: UC3 → UC4 → UC6 (cùng là S3) → UC1 → UC2 → UC5 (khó nhất).

## Mục lục

- [1. Bức tranh tổng](#1-bức-tranh-tổng)
- [2. Thuật ngữ và mã thường gặp](#2-thuật-ngữ-và-mã-thường-gặp)
- [3. UC1 – Thư mục chia sẻ: SMB trên CephFS](#3-uc1--thư-mục-chia-sẻ-smb-trên-cephfs)
- [4. UC2 – Ổ đĩa qua mạng: RBD](#4-uc2--ổ-đĩa-qua-mạng-rbd)
- [5. UC3 – Kho S3: một endpoint, nhiều client](#5-uc3--kho-s3-một-endpoint-nhiều-client)
- [6. UC4 – Phân quyền IAM](#6-uc4--phân-quyền-iam)
- [7. UC5 – Hỏng máy và thêm máy (erasure coding)](#7-uc5--hỏng-máy-và-thêm-máy-erasure-coding)
- [8. UC6 – Ngưỡng và giới hạn](#8-uc6--ngưỡng-và-giới-hạn)
- [9. Dùng dashboard Ceph](#9-dùng-dashboard-ceph)
- [10. Thu bằng chứng và tập demo](#10-thu-bằng-chứng-và-tập-demo)

---

## 1. Bức tranh tổng

**Đề tài muốn chứng minh:** một công ty nhỏ hiện cần **3 kho riêng** (NAS cho thư mục chia sẻ, ổ đĩa riêng cho máy chủ, kho S3 cho lập trình viên). Nhóm chứng minh **một cụm Ceph** làm được cả 3 việc (mục tiêu **O1**), cụm đó **bền**, hỏng một máy không mất dữ liệu và thêm máy thì lớn dần (**O2**), và **kiểm soát được** ai làm gì, dùng bao nhiêu (**O3**).

**Use case (UC)** = một tình huống sử dụng có thật, là một phép thử chứng minh một phần của câu trên.

| UC | Tên dễ hiểu | Tình huống ngoài đời | Làm gì trong lab | Chứng minh |
|---|---|---|---|---|
| **UC1** | Thư mục chia sẻ | Nhân viên chép tài liệu vào "ổ mạng" chung | `smbclient` chép `baocao.pdf` vào share, tải về, so md5 | Ceph làm được việc của **NAS** (O1, B2) |
| **UC2** | Ổ đĩa qua mạng | Máy chủ cần thêm một ổ cứng, nằm trong cụm Ceph | Gắn `nhom7-disk` vào Kali thành `/dev/rbd0`, format, ghi file | Ceph làm được **ổ đĩa (block)** (O1, B2) |
| **UC3** | Kho S3 | Lập trình viên lưu file qua S3 như Amazon S3, nhưng ở công ty | `aws cli` và `rclone` cùng thấy một file; link tải có hạn; tải file lớn | Ceph làm được **kho object S3**, công cụ S3 nào cũng dùng được (O1, B2) |
| **UC4** | Phân quyền | Thực tập sinh chỉ được **xem**, không được **sửa** | `alice-ro` đọc được; ghi bị `403 AccessDenied` | **Đúng người, đúng quyền** (O3, B3) |
| **UC5** | Hỏng máy và thêm máy | Một máy chủ cháy nguồn; công ty mua thêm máy | Thêm ceph4, dữ liệu tự dàn sang; "rút điện" ceph3 vẫn tải được file, md5 khớp | Dữ liệu **không mất**, kho **lớn dần** (O2, B1) |
| **UC6** | Giới hạn | Không ai được dùng hết kho hay gửi lệnh dồn dập | Quota 3 file thì file thứ 4 bị từ chối; quá 5 lần ghi/phút thì `503`; gần đầy thì chặn ghi | **Không ai dùng quá phần** (O3, B3) |

Cách nhớ: **UC1–UC3** = một cụm, ba kiểu lưu trữ · **UC4 + UC6** = dùng chung mà vẫn kiểm soát · **UC5** = bền và lớn dần.

**Phần Must / Should / Could của từng UC**

| UC | Must (bắt buộc) | Should (nên có) | Could (làm nếu dư nhiều thời gian) |
|---|---|---|---|
| UC1 | Ghi, đọc, so md5; MDS active; dung lượng tăng | — | — |
| UC2 | Gắn ổ, format, ghi file, md5 khớp | — | — |
| UC3 | `aws cli` + `rclone`, presigned URL (200 rồi 403), multipart | **S1** versioning: ghi đè vẫn lấy lại được bản cũ | — |
| UC4 | **Tầng 1**: user + bucket policy | **Tầng 2**: IAM Accounts (nhóm user, như phòng ban) | AssumeRole: mượn quyền tạm |
| UC5 | Thêm node, node chết, tự phục hồi | **V1** video `min_size 3`; **S1** so EC với pool 3 bản sao | — |
| UC6 | Quota, rate limit, ngưỡng đầy (video) | **S1** `rgw_max_put_size` | — |

---

## 2. Thuật ngữ và mã thường gặp

**Hạng ưu tiên (phương pháp MoSCoW)**

| Từ | Nghĩa | Ví dụ |
|---|---|---|
| **Must** | Phải có, thiếu là không đạt | UC1 ghi/đọc qua SMB |
| **Should** | Nên có, thêm điểm cộng, thiếu vẫn đạt | Versioning ở UC3 |
| **Could** | Có thì hay, làm khi dư nhiều thời gian | AssumeRole ở UC4 |
| **Loại khỏi phạm vi** | Cố ý không làm, có ghi lý do | TrueNAS, SMB nhiều máy (CTDB) |

**Mã trong tài liệu nhóm**

| Mã | Nghĩa | Ví dụ |
|---|---|---|
| `PP1–PP3` | **P**ain **P**oint – vấn đề của công ty | PP3: kho dùng chung khó kiểm soát |
| `O1–O3` | **O**bjective – mục tiêu | O2: bền và lớn dần |
| `B1–B3` | **B**enefit – lợi ích | B1: giảm rủi ro mất dữ liệu |
| `CAPx` | **Cap**ability – một khả năng của hệ thống | CAP4: phân quyền |
| `UCx-Pn` | Bước **chuẩn bị** trước buổi báo cáo | UC4-P1: tạo user `alice-ro` |
| `UCx-Dn` | Bước **demo trực tiếp** | UC4-D2: alice ghi, bị 403 |
| `UCx-Sn` | Phần **Should** | UC3-S1: versioning |
| `UCx-Vn` | Phần **quay video** | UC5-V1: `min_size 3` |
| `D11`, `D13`… (**không** có `UCx-` phía trước) | **Quyết định** (decision) của nhóm, ghi ở file AI | D11: RAM của từng VM |
| `E4`, `R6`, `H13`… | **Gotcha** = bẫy đã biết kèm cách tránh (E = erasure coding, R = RGW, H = host, F = file/SMB, K = RBD, S = client S3, N = thêm node, M = demo) | H13: lỗi podman 3.4 với Samba |

Chữ **D** dễ nhầm: `UC4-D2` là **bước demo**, `D11` là **quyết định** số 11.

**Mã trả về HTTP hay gặp:** `200` = thành công · `403` = bị từ chối (không có quyền, hết quota, link hết hạn) · `503` = quá tải, hãy chậm lại.

---

## 3. UC1 – Thư mục chia sẻ: SMB trên CephFS

### Ý tưởng

"Ổ mạng" ở trường hay công ty dùng giao thức **SMB** (cách chia sẻ file của Windows). Trước đây phải mua máy **NAS** riêng. UC1 chứng minh **chính cụm Ceph làm được việc của NAS**; nhân viên vẫn mở thư mục chia sẻ như bình thường.

```
smbclient (Kali, đóng vai máy nhân viên)
   │  SMB
   ▼
Samba trên ceph2 ── gateway: đổi SMB thành lệnh CephFS
   ▼
CephFS ── MDS giữ "mục lục" (tên file, thư mục, quyền) · OSD giữ nội dung (3 bản sao)
```

| Thuật ngữ | Nghĩa đơn giản |
|---|---|
| **SMB** | "Ngôn ngữ" chia sẻ file của Windows |
| **Samba** | Phần mềm nói SMB; ở đây do **module `smb` của Ceph** tự dựng, chạy trong container trên ceph2 |
| **CephFS** | Hệ thống file (thư mục, tên, quyền) xây trên kho RADOS |
| **MDS** | "Thủ thư" giữ mục lục; nội dung file **không** đi qua MDS |
| **Subvolume** `nhom7` | Thư mục do Ceph quản lý trong CephFS; share trỏ vào đây |
| **Share** `nhom7-share` | Tên thư mục chia sẻ mà client thấy |
| **md5** | "Dấu vân tay" của file: md5 trùng = nội dung giống từng bit |

Samba **chỉ phiên dịch, không lưu dữ liệu**. Samba chết thì dữ liệu vẫn còn, chỉ tạm không mở được qua SMB.

### Chuẩn bị (UC1-P1 → P6, đã làm ở runbook 4.1–4.2) – vì sao

| Bước | Làm gì | Vì sao |
|---|---|---|
| Tạo CephFS + 2 MDS | 1 MDS **active** + 1 **standby** | Thiếu MDS dự phòng thì cụm cảnh báo, không lên `HEALTH_OK`; MDS active chết thì có MDS khác thay |
| `mds_cache_memory_limit` = 512 MiB | Giới hạn bộ nhớ đệm MDS | Mặc định 4 GiB, quá lớn so với VM 4,5 GB (F2) |
| `ceph mgr module enable smb` | Bật module `smb` | Module tự dựng Samba, khỏi cài tay |
| `ceph fs subvolume create cephfs nhom7 --mode=0777` | Tạo thư mục chia sẻ, cho ghi được | User SMB trong container **không phải root**; quyền 755 mặc định sẽ báo `ACCESS_DENIED`. Ai vào được share thì Samba vẫn kiểm bằng user/mật khẩu |
| `ceph smb apply -i -` (YAML gửi từ Kali) | Khai báo cụm SMB `nhom7-smb` chạy trên **ceph2**, user, share | Gửi qua SSH để **mật khẩu không nằm trên ceph1**; đặt ở ceph2 để **chia tải** với RGW ở ceph1 (F4) |
| `~/nhom7-lab/smb.cred` (quyền 600) | Lưu user + mật khẩu SMB trên Kali | Demo dùng `-A smb.cred` nên **không phải gõ mật khẩu** trước lớp |
| Vá `--ipc=shareable` (runbook 4.2.3) | Sửa script khởi động Samba trên ceph2 | Ubuntu 22.04 có podman 3.4, không hiểu tùy chọn đó nên Samba không chạy (**H13**) – khó khăn thật, nên kể khi được hỏi |

### Demo – từng lệnh

| Bước | Lệnh | Ở | Vì sao | Kết quả đúng |
|---|---|---|---|---|
| P7 | `ceph df \| grep -E 'POOL\|cephfs'` | ceph1 | Ghi dung lượng **trước** để so **trước – sau** | Dòng `cephfs.cephfs.data`, cột STORED |
| D1 | `smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'put baocao.pdf; ls'` | Kali | Giả làm nhân viên **chép file** vào ổ mạng; `ls` để thấy file đã có; `-c` chạy 2 lệnh rồi thoát | Danh sách có `baocao.pdf` |
| D2 | `smbclient … -c 'get baocao.pdf baocao-tai-ve.pdf'` | Kali | Tải về **tên khác** để không ghi đè file gốc, mới so được | `getting file …` |
| | `md5sum baocao.pdf baocao-tai-ve.pdf` | Kali | File đi một vòng Kali → Samba → CephFS → OSD rồi về **không sai một bit** | **2 mã trùng** |
| D3 | `ceph fs status cephfs` | ceph1 | Cho thấy MDS active, standby, 2 pool CephFS | `… active`, có 1 standby |
| | `ceph df \| grep -E 'POOL\|cephfs'` | ceph1 | So với P7: **STORED tăng khoảng 8 MiB** = file thật sự nằm trong Ceph | STORED tăng |

Hai pool: `cephfs.cephfs.meta` (mục lục, rất nhỏ) và `cephfs.cephfs.data` (nội dung; USED khoảng 3× STORED vì 3 bản sao). Dọn sau khi tập: xóa `baocao.pdf` trên share và `baocao-tai-ve.pdf` trên Kali.

### Dashboard

**File → File Systems → `cephfs`** (MDS active/standby, pool, client) · **File → SMB** (nếu bản có) · **Cluster → Services** (`smb.nhom7-smb`, `mds.cephfs`) · **Cluster → Hosts → ceph2** (các daemon trên ceph2).

### Thầy có thể hỏi

| Câu hỏi | Trả lời gọn |
|---|---|
| Samba có lưu dữ liệu không? | Không; chỉ phiên dịch. Nội dung ở OSD, mục lục ở MDS |
| Sao không cho Windows nối thẳng CephFS? | Người dùng chỉ biết SMB; gateway giúp họ không phải cài gì |
| SMB phiên bản nào? | Chỉ SMB2/SMB3, không nhận SMB1 (lỗ hổng EternalBlue) |
| ceph2 chết thì sao? | Dữ liệu còn, nhưng share tạm ngừng vì chỉ có 1 Samba (SPOF; CTDB ngoài phạm vi) |
| Khó khăn lớn nhất? | Samba không chạy do podman 3.4 không hiểu `--ipc=shareable`; đọc log, đối chiếu mã nguồn Ceph và release notes podman, vá script (H13) |

---

## 4. UC2 – Ổ đĩa qua mạng: RBD

### Ý tưởng

| Kiểu | Ví dụ | Ai lo tên file, thư mục |
|---|---|---|
| **Block** (UC2) | Ổ cứng trống cắm vào máy, phải tự format | **Máy dùng ổ** (Kali tạo ext4) |
| File (UC1) | Thư mục mạng có sẵn | Máy chủ (CephFS/MDS) |
| Object (UC3) | Quầy gửi đồ | Kho S3 (theo key) |

Ổ 1 GiB được Ceph cắt thành các **object 4 MiB**, rải trên OSD, mỗi object 3 bản sao. **Không có gateway**: Kali dùng driver **krbd** trong kernel nói thẳng với MON và OSD, nên cần `ceph.conf` (địa chỉ 3 MON) và **keyring** (thẻ ra vào) của user `client.kali-rbd`. **Cấp phát mỏng** = khai báo 1 GiB nhưng chỉ chiếm chỗ khi ghi. **Map/unmap** = cắm/rút ổ; **mount/umount** = gắn/gỡ vào thư mục.

### Chuẩn bị (runbook 4.5) – vì sao

| Lệnh | Vì sao |
|---|---|
| `ceph osd pool create rbd 8 8 replicated --autoscale-mode=off` | Ổ đĩa ghi/sửa từng chút nên **3 bản sao** hợp hơn EC; 8 PG vừa cụm 3 OSD; tắt autoscale để không đổi giữa lúc demo (E8) |
| `rbd pool init rbd` | Đánh dấu pool dùng cho RBD |
| `ceph auth get-or-create client.kali-rbd … 'profile rbd' …` + `>/dev/null` | **User riêng, quyền tối thiểu** (K1); không chép khóa admin sang Kali; `>/dev/null` vì lệnh in cả key |
| Lấy `ceph.conf` + keyring về Kali qua SSH, `chmod 600` | Kali cần địa chỉ 3 MON và thẻ ra vào; key không hiện ra màn hình; vì keyring chỉ root đọc nên lệnh `rbd` cần `sudo` |
| `sudo ceph osd pool create thu-quyen 8 --id kali-rbd` (phải bị từ chối) | Chứng minh user này **chỉ** có quyền tối thiểu (`EACCES`) |

### Demo – từng lệnh

| Bước | Lệnh | Ở | Vì sao | Kết quả đúng |
|---|---|---|---|---|
| P1 | `rbd create --size 1024 rbd/nhom7-disk` | ceph1 | Tạo ổ 1 GiB, cấp phát mỏng | — |
| D1 | `sudo rbd ls --id kali-rbd` | Kali | Kali thấy ổ, dùng user riêng | `nhom7-disk` |
| | `DEV=$(sudo rbd device map rbd/nhom7-disk --id kali-rbd)` | Kali | **Cắm ổ**; lưu tên thiết bị vào biến để không phải đoán | `/dev/rbd0` |
| | `lsblk "$DEV"` | Kali | Kali coi nó như **ổ cứng thật** | `rbd0 … 1G disk` |
| | `sudo mkfs.ext4 -q "$DEV"` | Kali | **Kali tự format**: bằng chứng của kiểu block | — |
| D2 | `sudo mount "$DEV" /mnt/rbd` | Kali | Gắn vào thư mục để dùng | — |
| | `sudo cp baocao.pdf /mnt/rbd/ && sync` | Kali | `sync` ép ghi ngay xuống ổ (xuống Ceph), không để trong RAM | — |
| | `md5sum baocao.pdf /mnt/rbd/baocao.pdf` | Kali | File trên ổ RBD giống hệt gốc | **2 mã trùng** |
| | `ceph df \| grep -E "POOL\|^rbd "` | ceph1 | Dữ liệu thật sự nằm trong Ceph | STORED > 0 |

**Gỡ ổ ngay sau UC2 (K2):** `sudo umount /mnt/rbd` → `sudo rbd device unmap "$DEV"` → `sudo rbd device list` phải trống. Quên gỡ mà cụm tắt hoặc gặp sự cố thì lệnh trên Kali có thể **treo** (như rút USB khi đang chép). **Trước demo (P3):** `rbd rm` rồi `rbd create` lại, để `mkfs` không dừng hỏi "đã có filesystem, ghi đè không?". Lỗi feature khi map (K3): xem `dmesg | tail`, tạo lại với `--image-feature layering`.

### Dashboard

**Block → Images** (`nhom7-disk`, 1 GiB, Provisioned vs Used = cấp phát mỏng) · **Cluster → Pools** (`rbd`) · **Ceph Users** (`client.kali-rbd`, caps `profile rbd` – đừng bấm xem key khi quay).

### Thầy có thể hỏi

| Câu hỏi | Trả lời gọn |
|---|---|
| RBD khác CephFS? | RBD = ổ trống, **một máy** dùng, máy tự format; CephFS = thư mục chung, nhiều máy cùng mở |
| 2 máy cùng mount `nhom7-disk`? | **Không** với ext4: hai máy cùng ghi làm hỏng filesystem. Dùng chung thì dùng CephFS |
| Sao không có gateway? | Kali tự tính dữ liệu nằm ở OSD nào (CRUSH) nên không cần máy đứng giữa; dữ liệu vẫn đi qua mạng IP tới MON, OSD |
| Nối bằng gì: FC hay iSCSI? | Không cái nào: qua mạng IP, bằng giao thức riêng của Ceph trên TCP (MON cổng 3300, OSD 6800–7568) |
| Lộ keyring của Kali? | Chỉ dùng được RBD trong pool `rbd`, không quản trị được cụm |

---

## 5. UC3 – Kho S3: một endpoint, nhiều client

### Ý tưởng

| Quầy gửi đồ | S3 | Lab |
|---|---|---|
| Dãy tủ | Kho S3 | Ceph, mặt tiền là RGW |
| Ngăn tủ có tên | **Bucket** | `nhom7-data` |
| Món đồ | **Object** | `baocao.pdf`, `file100.bin` |
| Số trên thẻ | **Key** | `baocao.pdf` |
| Địa chỉ quầy | **Endpoint** | `http://192.168.122.11` |
| Thẻ nhân viên + chữ ký | **Access key + secret key** | key của `nhom7-owner` |

S3 nói qua **HTTP**. **Secret key không bao giờ gửi qua mạng**: client dùng nó để **ký** từng yêu cầu, RGW kiểm chữ ký. **RGW** (RADOS Gateway) là người phiên dịch S3 sang kho Ceph, chạy trên **ceph1** cổng **80** = chữ "storage gateway" của đề tài.

### Chuẩn bị (runbook 5.1, 5.2, UC3-P1/P2) – vì sao

| Thành phần | Vì sao |
|---|---|
| 4 profile trong `~/.aws/config` (`nhom7-owner`, `alice-ro`, `quota-user`, `rl-user`) | Mỗi profile = một danh tính; UC4, UC6 chỉ cần đổi `--profile` |
| `endpoint_url = http://192.168.122.11` | **Thiếu thì aws cli gọi sang Amazon thật** và báo `InvalidAccessKeyId` |
| `region = us-east-1` | aws cli bắt buộc có region; RGW không quan tâm |
| `addressing_style = path` | Gọi `http://IP/bucket` thay vì `http://bucket.IP` (lab không có DNS cho tên bucket) |
| `…checksum… = when_required` | aws cli mới tự gắn checksum mà RGW có thể không hiểu (S1) |
| `chmod 700/600` | File chứa key, là bí mật |
| Hàm `rgw_user` | Tạo user trên RGW, đưa key **thẳng** vào `~/.aws/credentials`: key không hiện ra màn hình (video, slide công khai) |
| rclone `[ceph]` với `env_auth` + `profile` | Công cụ **thứ hai, khác hãng** để chứng minh RGW nói đúng chuẩn S3; mượn key từ profile, không chép thêm |
| `presign.py` (boto3) | Đóng vai **ứng dụng do lập trình viên viết**; công cụ thứ ba nói S3 |
| `aws s3 mb s3://nhom7-data` + `aws s3 ls` | Tạo "ngăn tủ" (chủ là `nhom7-owner`); `ls` kiểm luôn aws cli nói đúng với RGW |

### Demo – từng lệnh

| Bước | Lệnh | Vì sao | Kết quả đúng |
|---|---|---|---|
| D1 | `aws s3 cp baocao.pdf s3://nhom7-data/ --profile nhom7-owner` + `aws s3 ls s3://nhom7-data/ …` | Công cụ chính hãng Amazon dùng được kho của nhóm | `upload: …`, thấy `baocao.pdf` |
| D2 | `rclone ls ceph:nhom7-data` | **Điểm chính**: công cụ khác hẳn thấy cùng file = chuẩn chung | `8388608 baocao.pdf` |
| D3 | `URL=$(… python3 presign.py nhom7-data baocao.pdf 60)` | Gửi file cho người ngoài mà **không đưa key**; chữ ký và hạn nằm trong link | (link lưu vào `URL`) |
| | `curl -s -o /dev/null -w '%{http_code}\n' "$URL"` | Người nhận không có key vẫn tải được | `200` |
| | Cùng `curl` sau ≥ 60 giây | Link **tự hết hạn**, lỡ gửi nhầm cũng chỉ lộ ngắn (S5) | `403` |
| D4 | `aws s3 cp file100.bin s3://nhom7-data/ …` | File lớn **chia phần 8 MiB** (multipart); phần nào lỗi chỉ gửi lại phần đó | `upload: …` |
| | `aws s3api head-object … --query ETag` | Hậu tố `-13` = gửi thành 13 phần (100 ÷ 8 = 12,5 → 13); ETag multipart **không phải md5** | `"…-13"` |

### Dashboard

**Object → Gateways** (`rgw.nhom7…` trên ceph1) · **Object → Users** (`nhom7-owner`) · **Object → Buckets** (`nhom7-data`: owner, số object, dung lượng; trước D1 = 0, sau D4 = 2 object khoảng 108 MB) · **Cluster → Pools** (`default.rgw.buckets.data`). Biểu đồ hiệu năng trống là đúng (không cài monitoring stack, D19).

### Should – UC3-S1 versioning

Bật lưu nhiều phiên bản cho bucket: ghi đè `ghichu.txt` vẫn lấy lại được bản cũ theo mã phiên bản → chống ghi đè/xóa nhầm (củng cố **B1**). Làm trên bucket riêng `nhom7-ver` vì versioning **không tắt hẳn được** (chỉ "Suspended") và bản cũ làm lệch `ceph df` của UC5.

### Thầy có thể hỏi

| Câu hỏi | Trả lời gọn |
|---|---|
| S3 khác thư mục chia sẻ? | Không có thư mục thật; mỗi object là một món có tên, lấy/gửi qua HTTP, hợp cho ứng dụng |
| Presigned URL an toàn không? | Ai có link thì tải được, nhưng chỉ trong thời gian ngắn, đúng một file, không lộ key |
| Sao không dùng MinIO? | MinIO đã gỡ gateway (PP1); Ceph làm cả ba kiểu trong một cụm |
| ETag `-13`? | File gửi thành 13 phần, mỗi phần 8 MiB |

---

## 6. UC4 – Phân quyền IAM

### Ý tưởng

Phòng hồ sơ `nhom7-data`: **trưởng phòng** `nhom7-owner` làm mọi việc; **thực tập sinh** `alice-ro` (read-only) chỉ được xem. Hệ thống hỏi hai câu khác nhau:

| Bước | Câu hỏi | Trong S3 | Sai thì |
|---|---|---|---|
| ① Xác thực | Bạn **là ai**? | Chữ ký từ access/secret key | `InvalidAccessKeyId` / `SignatureDoesNotMatch` |
| ② Phân quyền | Bạn **được làm gì**? | **Bucket policy** | `403 AccessDenied` |

**Điểm chính:** key của Alice **đúng** (qua ①) nhưng ghi vẫn bị chặn ở ② → **có key chưa chắc có quyền**. Nguyên tắc **least privilege** (quyền tối thiểu): lộ key của Alice thì kẻ gian cũng chỉ đọc được.

### Bucket policy `policy-ro.json`

Trả lời câu "**AI** được **LÀM GÌ** trên **CÁI GÌ**":

| Trường | Ở đây | Vì sao |
|---|---|---|
| `Version` | `2012-10-17` | Ngày ra đời của **ngữ pháp** policy, không phải ngày viết; luôn ghi đúng giá trị này |
| `Sid` | `ReadOnlyAlice` | Tên điều khoản cho người đọc |
| `Effect` | `Allow` | Cấp quyền |
| `Principal` (AI) | `arn:aws:iam:::user/alice-ro` | ARN = "số căn cước"; 3 dấu `:` liền vì tenant/account trống (user thường). Sai dạng thì không khớp Alice (R6) |
| `Action` (LÀM GÌ) | `s3:GetObject`, `s3:ListBucket` | Chỉ đọc; **không** có `PutObject` (ghi), `DeleteObject` (xóa) |
| `Resource` (CÁI GÌ) | `nhom7-data` **và** `nhom7-data/*` | `ListBucket` áp lên **bucket**, `GetObject` áp lên **object bên trong** (`/*`); thiếu một dòng là hỏng một quyền |

S3 **mặc định cấm**: không cho phép rõ ràng thì bị từ chối, nên không cần dòng "cấm ghi".

### Chuẩn bị – vì sao

| Lệnh | Vì sao |
|---|---|
| `rgw_user alice-ro "Alice read-only"` | Cần người **thứ hai**, không phải chủ bucket; key không hiện ra màn hình |
| `cat > policy-ro.json …` | Viết luật ra file, dễ đọc lại, đưa lên slide |
| `jq . policy-ro.json >/dev/null && echo "JSON hợp lệ"` | Thiếu `}` hay `,` là RGW từ chối với lỗi khó hiểu |
| `aws s3api put-bucket-policy … --profile nhom7-owner` | **Chỉ chủ** mới được đặt luật cho bucket; `file://` = đọc từ file |
| `aws s3api get-bucket-policy … \| jq -c '.Statement[].Principal'` | Kiểm RGW đã lưu đúng, Principal đúng dạng (R6) |

### Demo – từng lệnh

| Bước | Lệnh | Vì sao | Kết quả đúng |
|---|---|---|---|
| D1 | `aws s3 ls s3://nhom7-data/ --profile alice-ro` | Policy cho `ListBucket` | Thấy danh sách |
| | `aws s3 cp s3://nhom7-data/baocao.pdf /tmp/alice-doc.pdf --profile alice-ro` | Policy cho `GetObject` | `download: …` |
| D2 | `aws s3 cp nho.txt s3://nhom7-data/ --profile alice-ro` | Phép thử chính | `An error occurred (AccessDenied) when calling the PutObject operation` |
| Đối chứng | Cùng lệnh với `--profile nhom7-owner` | Chứng minh lỗi do **quyền**, không do lệnh sai hay RGW hỏng (đổi đúng một thứ) | `upload: …` |
| Dọn | `rm -f /tmp/alice-doc.pdf` | Lần tập sau bắt đầu sạch | — |

Theo kịch bản T8: sau UC4 mở lại presigned URL của UC3 → `403` (đã quá 60 giây).

### Dashboard

**Object → Users** (`nhom7-owner`, `alice-ro`) · **Object → Buckets → `nhom7-data`** (Owner; Bucket policy nếu bản có hiện). Lỗi 403 **không** hiện trên dashboard; bằng chứng nằm ở terminal.

### Should / Could

| Phần | Ý tưởng | Khác tầng 1 |
|---|---|---|
| Tầng 2 – IAM Accounts (Should) | Account (như phòng ban) có quản trị viên `nhom7-root`; tạo nhóm `readonly`/`uploader`, gắn quyền cho nhóm, đưa `bob` vào nhóm | Gắn luật lên **người/nhóm** (identity policy, không có Principal) thay vì lên bucket; 100 người chỉ cần cho vào nhóm. User mới **mặc định không có quyền** (R5) |
| AssumeRole (Could) | Mượn quyền tạm thời, key tạm tự hết hạn | Cần cấu hình STS (R7) |

### Thầy có thể hỏi

| Câu hỏi | Trả lời gọn |
|---|---|
| Xác thực khác phân quyền? | Xác thực = là ai (chữ ký); phân quyền = được làm gì (policy) |
| Alice xóa được không? | Không; chỉ có `GetObject`, `ListBucket`, còn lại mặc định cấm |
| Sao không cho Alice bucket riêng? | Tình huống thật là nhiều người dùng chung một kho, quyền khác nhau (PP3) |
| 403 khác 401? | Theo chuẩn HTTP: 401 = chưa xác thực được. S3 báo 403 cho cả lỗi quyền, kèm mã chữ (`AccessDenied`, `SignatureDoesNotMatch`) |

---

## 7. UC5 – Hỏng máy và thêm máy (erasure coding)

### Khái niệm

| Thuật ngữ | Ví dụ nhà kho | Lab |
|---|---|---|
| **OSD** | Thủ kho, mỗi người trông một ổ | `osd.0`…`osd.2`, sau thêm `osd.3` (ceph4) |
| **PG** | Ngăn kệ gom nhiều món | Pool EC có 32 PG |
| **CRUSH** | Công thức tính ngăn kệ nào do ai giữ | Ai có sơ đồ cũng tự tính được |
| **MON** | Ban quản lý giữ sơ đồ; thay đổi cần **đa số** (quorum) | 3 MON (ceph1–3); mất 1 còn 2/3 |
| **Failure domain = host** | Các mảnh của một món ở các máy khác nhau | Hỏng 1 máy chỉ mất 1 mảnh |

**Erasure coding 2+1:** cắt thành 2 mảnh dữ liệu (A, B) + 1 mảnh chẵn lẻ P = A ⊕ B (XOR), mỗi mảnh một máy.

```
A = 1010 (ceph1)    B = 0110 (ceph2)    P = A ⊕ B = 1100 (ceph3)
Mất B → B = A ⊕ P = 1010 ⊕ 1100 = 0110 ✓
```

| Cách bảo vệ | 200 MB tốn | Chịu mất | Dùng được |
|---|---|---|---|
| Replica 3 | 600 MB (3×) | 2 máy | 1/3 |
| **EC 2+1** | khoảng 300 MB (**1,5×**) | **1 máy** | 2/3 |

| Trạng thái | Nghĩa |
|---|---|
| `active+clean` | Ngăn kệ khỏe: đủ mảnh, đúng chỗ |
| `degraded` / `undersized` | Thiếu mảnh nhưng vẫn phục vụ |
| `min_size = 2` | Cần ≥ 2/3 mảnh mới đọc/ghi (E1) |
| **Backfill** | Dời ngăn kệ sang chỗ mới (khi thêm máy) |
| **Recovery** | Dựng lại mảnh thiếu (khi máy quay lại) |
| `noout` | Đừng coi OSD hỏng hẳn (tắt có kế hoạch) |
| `mon_osd_down_out_interval` = 600 s | OSD chết quá 10 phút mới bị "out" và Ceph chép lại phần thiếu (N4) |

### Chuẩn bị – vì sao

| Lệnh | Vì sao |
|---|---|
| (4.3) `ceph osd erasure-code-profile set ec21 k=2 m=1 crush-failure-domain=host` | Công thức 2+1, mỗi mảnh một máy |
| (4.3) `ceph osd pool create default.rgw.buckets.data 32 32 erasure ec21 …` | Tạo **trước** RGW; để RGW tự tạo thì pool là 3 bản sao (E3); 32 PG, tắt autoscale (E8) |
| (5.7 P1) `ceph osd pool get … min_size` | Phải là 2; là 3 thì mất 1 máy là treo (E4) |
| (5.7 P2/P3) `cat test200.md5`, upload `test200.bin` | md5 gốc để so lúc thiếu máy; file 200 MB đủ lớn để thấy dung lượng và có dữ liệu cần dời |
| (6.3) Kéo sẵn image Ceph về ceph4, snapshot `truoc-demo` | Thêm ceph4 được khi **không có Internet** (N2) |

### Demo – từng bước (runbook 6.5)

**Bước 0 – ngắt Internet** (`nmcli radio wifi off`): phòng báo cáo có thể không có Internet; cụm vẫn nói chuyện qua `virbr0`. **Bật ceph4 sớm** (`virsh start ceph4`): VM cần khoảng 1 phút; chưa thuộc cụm.

| Bước | Lệnh | Vì sao | Kết quả đúng |
|---|---|---|---|
| D1 | `OBJ=$(rados -p default.rgw.buckets.data ls \| head -1)` | Lấy tên **object RADOS có thật**; RGW cắt file S3 thành nhiều object tên dài (E6) | Một tên dài |
| | `ceph osd map default.rgw.buckets.data "$OBJ"` | Object do những OSD nào giữ | `up [a,b,c]`: 3 OSD, 3 máy |
| D2 | `ceph df` | Ghi TOTAL và STORED/USED của pool EC **trước** khi thêm máy | USED ÷ STORED khoảng **1,5** |
| D3 | `N_BEFORE=…`; `T0=$(date +%s)` | Nhớ số OSD và mốc giờ | `3` |
| | `ceph orch host add ceph4 192.168.122.14` | cephadm quản lý máy mới | — |
| | `ceph orch ps ceph4` | Chỉ có `crash.ceph4`, **không** tự thêm MON (giữ MON lẻ) | Chỉ `crash.ceph4` |
| | `ceph orch device ls ceph4 --refresh` | Ổ `/dev/vdb` sẵn sàng | `Available: Yes` |
| | `ceph orch daemon add osd ceph4:/dev/vdb` | **Chủ động** tạo OSD (đã tắt tự lấy ổ ở bước 3) | — |
| | `until … num_up_osds …`; `echo "OSD mới up sau … s"` | Chờ `osd.3` chạy | vài chục giây |
| D4 | Vòng `while ceph pg stat \| grep -qE 'backfill\|…'` | Theo dõi backfill: **chỉ một phần** PG dời, cụm vẫn phục vụ | Dòng có `backfill` |
| | `echo "BACKFILL XONG sau … s"` | ≤ 90 s thì demo trực tiếp, > 90 s thì chiếu video (T8.1) | Ghi lại |
| | `ceph osd df` · `ceph df` · `ceph -s` | `osd.3` có dữ liệu; **TOTAL tăng khoảng 15 GiB**; `HEALTH_OK` | Kho lớn lên, không dừng dịch vụ |
| D5 | `virsh destroy ceph3` | **Ngắt điện đột ngột** như sự cố thật; chọn ceph3 vì ceph1 có RGW, ceph2 có Samba + MDS (R1); ghi `T_D5` | — |
| D6 | `sleep 30` | Ceph cần 20–30 s mới phát hiện OSD mất (E5) | — |
| | `ceph -s` | Cảnh báo nhưng vẫn chạy | `HEALTH_WARN`, PG `degraded` nhưng `active` |
| | `ceph quorum_status …` | Vẫn đủ đa số 2/3 | `ceph1,ceph2` |
| D7 | `aws s3 cp s3://nhom7-data/test200.bin ./tai-ve.bin …` | **Đọc** khi mất một mảnh; Ceph tự tính lại mảnh thiếu (XOR) | Tải xong |
| | `md5sum tai-ve.bin; cat test200.md5` | Đúng từng bit dù thiếu máy | **2 mã trùng** |
| | `aws s3 cp nho.txt …/nho-khi-thieu-node.txt` | **Ghi** vẫn được (còn 2 mảnh = `min_size`) | `upload: …` |
| D8 | `echo "ceph3 đã tắt … s"` (phải < 600) rồi `virsh start ceph3` | Quay lại **trước 10 phút** chỉ cần bù phần thay đổi (recovery nhanh); quá 10 phút thì chép lại toàn bộ phần thiếu (N4) | — |
| | Vòng `until ceph health \| grep -q HEALTH_OK` | Cụm **tự phục hồi**; demo xem lại ở cuối UC6 | `HEALTH_OK` |

Trong lúc recovery: đo RAM từng VM (`free -h`) = lần đo **D11 thứ hai**, lúc RAM cao nhất (E11). **Kết thúc buổi tập:** quay về snapshot `truoc-demo` (gỡ node đàng hoàng – drain – ngoài phạm vi, D18).

### Dashboard (UC "đẹp" nhất để quay)

Mở sẵn **Overview** cạnh terminal:

| Thời điểm | Trang | Sẽ thấy |
|---|---|---|
| Trước D3 | Overview | Health xanh; Capacity khoảng 45 GiB; PG `active+clean` |
| Sau host add | Cluster → Hosts | Xuất hiện ceph4 |
| Trong D4 | Overview | PG Status có `backfilling`/`remapped`; Recovery throughput có số |
| Sau D4 | Cluster → OSDs; Overview | Có `osd.3`; Capacity khoảng 60 GiB |
| Sau D5 | Overview, OSDs, Monitors | `HEALTH_WARN`; `osd.2` down; quorum 2/3 |
| Sau D8 | Overview | Xanh lại `HEALTH_OK` |

### Should

| Phần | Ý tưởng | Bài học |
|---|---|---|
| V1 (video) `min_size 3` | Lúc ceph3 tắt, nâng `min_size` lên 3 → đọc file **treo**; đặt lại 2 ngay | Vì sao phải để `min_size = k = 2` (E4) |
| S1 | Pool 3 bản sao chứa cùng file 200 MB, so `ceph df` | Thấy tận mắt 3× so với 1,5× |

### Thầy có thể hỏi

| Câu hỏi | Trả lời gọn |
|---|---|
| Mất 2 máy cùng lúc? | EC 2+1 chỉ chịu mất 1; mất 2 thì không đủ `min_size`, kho ngừng phục vụ (dữ liệu chưa mất nếu máy quay lại). Muốn chịu 2 máy cần EC 2+2/4+2, nhiều máy hơn |
| Sao không 3 bản sao? | An toàn hơn nhưng tốn gấp 3; mục tiêu là dự phòng rẻ (B1: 1,5×) |
| Thêm máy phải dừng dịch vụ? | Không; chỉ một phần PG dời, client vẫn đọc ghi |
| Sao 3 MON mà không 4? | 3 chịu mất 1; 4 cũng chỉ chịu mất 1 (cần 3/4) mà tốn RAM hơn |
| Sao đợi 10 phút mới chép lại? | Tránh chép thừa khi máy chỉ khởi động lại hoặc chập chờn |
| Dữ liệu có đúng không? | md5 lúc thiếu máy trùng md5 gốc |

---

## 8. UC6 – Ngưỡng và giới hạn

### Ý tưởng

UC4 = "được làm **gì**"; UC6 = "được làm **bao nhiêu, nhanh cỡ nào**":

| Loại | Ví dụ ký túc xá | Lab | Vượt thì |
|---|---|---|---|
| **Quota** – giới hạn **lượng** | Mỗi phòng tối đa 3 tủ | Mỗi bucket của `quota-user` tối đa **3 object** | `403 QuotaExceeded` |
| **Rate limit** – giới hạn **tốc độ** | 5 lần bấm thang máy mỗi phút | `rl-user` tối đa **5 lần ghi/phút** | `503 SlowDown` |
| **Ngưỡng đầy** – giới hạn **cả cụm** | Bồn gần đầy báo động, đầy khóa vòi | OSD 85% cảnh báo · 90% ngừng dời dữ liệu tới · 95% **chặn ghi** | `OSD_FULL` |

Không cho dùng tới 100% vì Ceph cần chỗ trống để **tự sửa lỗi** (UC5).

### Chuẩn bị – vì sao

| Lệnh | Vì sao |
|---|---|
| `rgw_user quota-user …`, `rgw_user rl-user …` | **Không** áp giới hạn lên `nhom7-owner` (sẽ chặn nhầm UC3, UC5); mỗi user một loại giới hạn cho dễ đọc |
| `aws s3 mb s3://quota-test …`, `… rl-test …` **trước** khi bật giới hạn | Tạo bucket cũng là một lần **ghi**; làm sau thì có thể bị chặn |
| `radosgw-admin quota set --quota-scope=bucket --uid=quota-user --max-objects=3` | Quota theo **bucket** có hiệu lực ngay; theo user cập nhật chậm (R3) |
| `radosgw-admin quota enable …` | `set` = ghi luật; `enable` = **bắt đầu áp dụng** |
| `radosgw-admin user info … \| jq '.bucket_quota'` | Kiểm `enabled: true`, `max_objects: 3` |
| `radosgw-admin ratelimit set --ratelimit-scope=user --uid=rl-user --max-write-ops=5` + `enable` + `get` | Giới hạn số **thao tác ghi**; đọc vẫn thoải mái; bật rồi kiểm lại |

Rate limit đếm **trên từng RGW** (R2): 2 RGW thì user được 10 lần/phút → dùng để hạn chế lạm dụng, không thay chống DoS ở tầng mạng.

### Demo – từng lệnh

Mẫu lặp lại: `lệnh >/dev/null 2>&1 && echo "$i OK" || echo "$i BỊ TỪ CHỐI"` – giấu thông báo dài, thành công in `OK`, thất bại in `BỊ TỪ CHỐI` → kết quả gọn như bảng chấm điểm.

| Bước | Lệnh | Vì sao | Kết quả đúng |
|---|---|---|---|
| D1 | Vòng `for i in 1 2 3 4` upload vào `quota-test` | Quota 3 nên thử 4 để thấy ranh giới | `1 OK`…`3 OK`, `4 BỊ TỪ CHỐI` |
| | `aws s3 cp nho.txt s3://quota-test/k9.txt --profile quota-user` (không giấu lỗi) | Xem **lý do** bị chặn | Có chữ `QuotaExceeded` |
| D2 | Vòng `for i in $(seq 1 10)` ghi bằng `rl-user` | Vượt 5 lần trong cùng một phút | Khoảng 5 `OK`, rồi `FAIL` |
| | `AWS_MAX_ATTEMPTS=1` | aws cli tự **thử lại** khi gặp 503 và che mất giới hạn (S6); đặt 1 = chỉ thử một lần | `FAIL` hiện ngay |

Xem mã lỗi chính xác: chạy một lệnh kèm `--debug` (quota `403 QuotaExceeded`, rate limit `503 SlowDown`). **Dọn trước demo:** `aws s3 rm s3://quota-test --recursive …` (còn 3 file thì lần 1 đã bị từ chối) và không dùng `rl-user` trong **1 phút** trước demo.

### UC6-V1 – ngưỡng đầy (Must, quay video)

Chỉ quay video vì cố ý làm cụm "đầy" là rủi ro, và ghi thật cho đầy 45 GB quá lâu → hạ ngưỡng xuống ngay trên mức đang dùng.

| Lệnh | Vì sao |
|---|---|
| `ceph osd df` | Lấy %USE **lớn nhất** (X); chỉ cần **một OSD** đầy là cả pool bị chặn |
| `ceph osd dump \| grep ratio` | Ghi lại ngưỡng mặc định 0.85 / 0.90 / 0.95 |
| `ceph osd set-nearfull-ratio 0.07`, `set-backfillfull-ratio 0.075`, `set-full-ratio 0.08` (ví dụ X = 6,5%) | Hạ ngưỡng ngay trên X; **giữ thứ tự** cảnh báo < ngừng dời < chặn ghi |
| Vòng ghi `test200.bin` `\|\| break` | Đổ dữ liệu tới khi bị chặn; `break` dừng ngay lần lỗi đầu |
| `ceph health detail` | Bằng chứng `OSD_FULL` / `POOL_FULL` |
| Đặt lại 0.85 / 0.90 / 0.95 rồi `ceph osd dump \| grep ratio` | **Trả ngay** về mặc định – bước không được quên |
| Xóa `full-*.bin` | Trả dung lượng, không làm lệch số liệu UC5 |

Làm **sau cùng**, khi `HEALTH_OK` (E9): hạ ngưỡng lúc đang backfill/recovery sẽ làm việc dời dữ liệu bị chặn giữa chừng.

### Dashboard

**Overview** (Health xanh → vàng/đỏ nearfull/full → xanh lại; Capacity) – nên quay trong V1 · **Cluster → OSDs** (Usage) · **Object → Users → `quota-user`** (cấu hình quota; rate limit có thể không có trên dashboard, dùng ảnh `ratelimit get`) · **Object → Buckets → `quota-test`** (số object dừng ở 3). Lỗi 403/503 không hiện trên dashboard.

### Should – UC6-S1 `rgw_max_put_size`

Giới hạn kích thước **một lần** tải lên (ví dụ 100 MiB): gửi file 150 MB một cục bị `EntityTooLarge`; `aws s3 cp` chia phần (multipart) thì thành công → ép ứng dụng dùng multipart cho file lớn. Đổi giá trị xong phải khởi động lại RGW (R4).

### Thầy có thể hỏi

| Câu hỏi | Trả lời gọn |
|---|---|
| Quota khác rate limit? | Quota = **bao nhiêu**; rate limit = **nhanh cỡ nào** |
| Sao quota 403 mà rate limit 503? | 403 = không được (hết phần); 503 = tạm thời, đi chậm lại là được |
| Rate limit chống DDoS? | Không hẳn; theo user/bucket, đếm trên từng RGW; chống DDoS phải làm ở tầng mạng |
| Sao không dùng tới 100%? | Cần chỗ trống để tự phục hồi khi hỏng máy |
| Hạ ngưỡng trong video nguy hiểm không? | Có nếu quên trả lại; nên chỉ quay video, làm lúc cụm khỏe, khôi phục ngay |

---

## 9. Dùng dashboard Ceph

- Địa chỉ: `https://192.168.122.11:8443` (nếu đổi MGR active: `ssh ceph1 sudo ceph mgr services`), user `admin`. Trình duyệt cảnh báo chứng chỉ tự ký → chấp nhận. Chỉ mở **1 tab** (tiết kiệm RAM host).
- Trang **"Welcome to Ceph Dashboard … Add storage"** chỉ là trang chào / trình hướng dẫn cho người mới: nhóm đã tạo kho bằng lệnh nên **không bấm** vào đó. Các trang quan sát nằm ở menu trái: **Overview**, **Cluster** (Hosts, OSDs, Pools, Monitors, Services, Logs), **Block**, **Object**, **File**.
- Băng **"Activate Telemetry"** = gửi số liệu sử dụng về nhà phát triển Ceph: **không bật**, bấm ✕.
- Biểu đồ hiệu năng trống là **đúng**: nhóm không cài monitoring stack để tiết kiệm RAM (D19). Tên mục menu có thể hơi khác tùy bản.
- Trên ceph2 (Ubuntu 22.04 + Samba), cột **MEM USE** của `ceph orch ps` và dashboard trống do lỗi `podman stats` của podman 3.4 (hệ quả của H13); đo RAM bằng systemd (runbook 4.2.4, 5.9).

| UC | Trang nên mở | Ảnh nên chụp |
|---|---|---|
| UC1 | File → File Systems → `cephfs` | MDS active/standby |
| UC2 | Block → Images | `nhom7-disk` 1 GiB, Used nhỏ |
| UC3 | Object → Buckets | `nhom7-data` trước/sau (số object, dung lượng) |
| UC4 | Object → Users | 2 user khác nhau |
| UC5 | Overview (+ Hosts, OSDs, Monitors) | trước · đang backfill · sau thêm · mất máy · phục hồi |
| UC6 | Overview (V1), Object → Users → `quota-user` | Health đổi màu; cấu hình quota |

---

## 10. Thu bằng chứng và tập demo

### Bằng chứng từ video đã quay (18/11)

Tua video, chụp các khung dưới, đặt tên `UCx-số-tên-ngắn.png`. **Không** để lộ mật khẩu hay access/secret key S3 trong ảnh (slide nằm trong repo công khai); IP `192.168.122.x` và fsid thì không sao. Ảnh **không** đưa vào repo; kết quả được ghi bằng chữ vào tài liệu nhóm T6.

| UC | Ảnh | Phải thấy |
|---|---|---|
| UC1 | 1 · 2 · 3 · 4 | `put` + `ls` có `baocao.pdf` · md5 trùng · `ceph fs status` có MDS active · `ceph df` cephfs STORED trước/sau |
| UC2 | 1 · 2 · 3 | `rbd ls` + map ra `/dev/rbd0` · mkfs/mount + md5 trùng · `ceph df` pool `rbd` > 0 |
| UC3 | 1 – 5 | aws cli upload + ls · rclone ls · curl `200` · ETag `-13` · curl `403` |
| UC4 | 1 · 2 · 3 | alice-ro ls được · alice-ro cp `AccessDenied` · nhom7-owner cp thành công |
| UC5 | 1 – 8 | `osd map` up [a,b,c] · **`ceph df` trước thêm node (STORED, USED, TOTAL)** · OSD mới up sau … s · **`BACKFILL XONG sau … s`** · `osd df` + `ceph df` TOTAL tăng · `ceph -s` WARN + quorum ceph1,ceph2 · md5 trùng + ghi được · `HEALTH_OK` |
| UC6 | 1 · 2 · 3 | **quota: 3 OK, lần 4 bị từ chối + `QuotaExceeded`** · rate limit: khoảng 5 OK rồi FAIL/503 · ngưỡng đầy: bị chặn, `OSD_FULL`, khôi phục `HEALTH_OK` |

Ba ảnh **in đậm** cần nhất để điền slide: tỉ lệ USED ÷ STORED (UC5), thời gian backfill (UC5, quyết định live hay video), mã lỗi quota (UC6).

### Lần tập tới

1. Mở terminal Kali: `bash` · `set +H` · `eval "$(ssh-agent -s)"; ssh-add` (README runbook mục 4).
2. **Ghi lại toàn bộ phiên terminal** vào file văn bản:
   ```bash
   script -q -a ~/nhom7-lab/log-tap-$(date +%d%m).txt
   ```
   Từ lúc này mọi thứ hiện trên màn hình được ghi vào file (mật khẩu gõ ẩn bằng `read -rs`, passphrase của `ssh-add` không hiện ra nên **không** bị ghi). Tập xong gõ `exit` để dừng ghi. Trước khi gửi file log, mở ra tìm chữ `secret` / `password` cho chắc.
3. Mở dashboard ở cửa sổ cạnh terminal theo bảng ở mục 9, chụp ảnh các thời điểm ⭐.
4. Bấm giờ từng UC (T8.1 cần số này); UC5 ghi `OSD mới up sau … s` và `BACKFILL XONG sau … s`.
5. Trong lúc UC5 recovery: đo RAM từng VM (D11 lần 2).
6. Dư khoảng 5 phút: làm thêm UC3-S1 versioning.
7. Cuối buổi: quay về snapshot `truoc-demo` (runbook 06), tắt cụm theo khối TẮT ở runbook 07.
