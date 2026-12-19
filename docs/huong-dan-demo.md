# Hướng dẫn demo cho người thuyết trình (bàn giao 18/12/2026)

> **Đọc file này nếu bạn sẽ trình bày phần demo nhưng không tự dựng lab.** Đọc trong khoảng 20 phút. Mọi số liệu lấy từ lần chạy thật ngày 18/12/2026 trên laptop LAP-24 (bằng chứng đầy đủ: [`demo-ket-qua.md`](demo-ket-qua.md)).
> Người dựng lab và chạy lệnh: Dũng. Người thuyết trình: chỉ cần hiểu từng UC làm gì, nhìn màn hình thấy gì, và nói ra sao.
> Không có key, secret, mật khẩu trong file này. Đừng bao giờ in hay chiếu key S3, keyring, file `smb.cred` lên màn hình.

## Mục lục

1. [Lab gồm những gì](#1-lab-gồm-những-gì)
2. [Từ khóa cần biết](#2-từ-khóa-cần-biết)
3. [Chuyện gì đã xảy ra (lịch sử demo)](#3-chuyện-gì-đã-xảy-ra-lịch-sử-demo)
4. [Video demo](#4-video-demo)
5. [Chuẩn bị trước buổi báo cáo](#5-chuẩn-bị-trước-buổi-báo-cáo)
6. [Từng use case: làm gì, lệnh gì, thấy gì, nói gì](#6-từng-use-case-làm-gì-lệnh-gì-thấy-gì-nói-gì)
7. [Sự cố đã gặp và cách xử lý](#7-sự-cố-đã-gặp-và-cách-xử-lý)
8. [Câu thầy có thể hỏi](#8-câu-thầy-có-thể-hỏi)
9. [Những câu không được nói](#9-những-câu-không-được-nói)
10. [Sau buổi demo](#10-sau-buổi-demo)
11. [Đọc thêm ở đâu](#11-đọc-thêm-ở-đâu)

---

## 1. Lab gồm những gì

**Một laptop Kali (LAP-24: Intel i5-12450H, RAM 24 GB, SSD NVMe)** chạy 4 máy ảo (VM) bằng KVM. 4 VM tạo thành **một cụm Ceph** (bản Tentacle 20.2.5), phục vụ cùng lúc 3 kiểu lưu trữ:

| Kiểu | Ceph dùng gì | Máy client dùng thế nào | UC |
|---|---|---|---|
| File (thư mục chung) | CephFS, chia sẻ ra ngoài bằng Samba (SMB) | Kali chép file vào "ổ mạng" `nhom7-share` | UC1 |
| Block (ổ đĩa) | RBD, gắn vào Kali bằng driver krbd trong nhân Linux | Kali thấy thêm ổ `/dev/rbd0` như cắm ổ cứng | UC2 |
| Object (kho S3) | RGW, nói chuyện bằng giao thức S3 của Amazon | aws cli, rclone, link tải tạm | UC3, UC4, UC6 |

| Máy | IP | RAM, vCPU | Chạy gì |
|---|---|---|---|
| Kali (host) | `192.168.122.1` | 24 GB | Là "máy người dùng": chạy aws cli, rclone, smbclient, gắn ổ RBD; điều khiển VM bằng `virsh` |
| ceph1 | `192.168.122.11` | 5 GiB, 2 | MON, MGR (active), MDS, OSD `osd.0`, **RGW** (cổng S3, cổng 80) |
| ceph2 | `192.168.122.12` | 4,5 GiB, 2 | MON, MGR (dự phòng), MDS, OSD `osd.1`, **Samba** (cổng SMB 445) |
| ceph3 | `192.168.122.13` | 3,5 GiB, 2 | MON, OSD `osd.2` (máy bị "rút điện" ở UC5) |
| ceph4 | `192.168.122.14` | 3 GiB, 2 | Bình thường **tắt và chưa thuộc cụm**; chỉ thêm vào ở UC5 |

- Mỗi OSD là một ổ ảo 15 GiB → cụm 3 máy có 45 GiB thô, thêm ceph4 thành 60 GiB.
- Dữ liệu S3 nằm trong pool `default.rgw.buckets.data` dùng **erasure coding 2+1** (profile `ec21`, plugin `isa`): mỗi phần dữ liệu cắt thành 2 mảnh + 1 mảnh dự phòng (XOR của 2 mảnh), mỗi mảnh ở **một máy khác nhau**. Mất 1 máy vẫn đủ 2 mảnh để ráp lại.
- Có **2 MDS** (ceph1, ceph2): một cái active, một cái dự phòng. Cái nào active **đổi theo lần khởi động** (18/12 đã thấy cả hai trường hợp). Đừng khẳng định "MDS active ở ceph2".
- Sơ đồ: kiến trúc tổng [`diagrams/03-application.png`](../diagrams/03-application.png), máy và mạng [`08-infrastructure.png`](../diagrams/08-infrastructure.png), daemon ở máy nào [`09-deployment.png`](../diagrams/09-deployment.png); luồng UC1 [`04`](../diagrams/04-luong-uc1-smb.png), cơ chế phân quyền [`07`](../diagrams/07-co-che-phan-quyen.png) rồi luồng UC4 [`05`](../diagrams/05-luong-uc4-phan-quyen.png), UC5 [`06`](../diagrams/06-luong-uc5-chiu-loi.png). Lời giải thích từng hình: [`giai-thich-so-do.md`](giai-thich-so-do.md).

## 2. Từ khóa cần biết

| Từ | Nghĩa đơn giản |
|---|---|
| **OSD** | Tiến trình giữ dữ liệu trên một ổ đĩa. 1 ổ = 1 OSD |
| **MON** | "Người giữ bản đồ" của cụm. Cần **quá nửa** số MON còn sống (quorum): 3 MON thì chết 1 vẫn chạy |
| **MGR** | Tiến trình quản lý, chạy dashboard và cephadm |
| **MDS** | Quản lý tên file, thư mục cho CephFS |
| **RGW** | Cổng S3 của Ceph: nhận lệnh S3 qua HTTP rồi cất dữ liệu vào cụm |
| **Pool** | Một "khu" trong cụm, có luật cất riêng (3 bản sao hay EC 2+1) |
| **PG** | Nhóm nhỏ chia dữ liệu trong pool; trạng thái tốt là `active+clean` |
| **degraded / undersized** | Thiếu bản sao hoặc thiếu mảnh, nhưng vẫn phục vụ nếu còn `active` |
| **peered** (không có `active`) | PG **ngừng phục vụ** vì không đủ mảnh tối thiểu |
| **min_size** | Số mảnh tối thiểu để PG còn phục vụ. Pool EC 2+1 đặt `min_size = 2` |
| **backfill / recovery** | Ceph tự chép dữ liệu sang chỗ mới (thêm máy) hoặc chép bù mảnh thiếu (máy quay lại) |
| **bucket / object** | Thùng chứa / một file trong kho S3 |
| **bucket policy** | Luật JSON gắn vào bucket: ai, được làm gì, trên cái gì |
| **quota / rate limit** | Giới hạn dung lượng hoặc số object / giới hạn số lần ghi mỗi phút |
| **snapshot** | "Ảnh chụp" cả VM để quay lại đúng trạng thái cũ (`virsh snapshot-revert`) |

## 3. Chuyện gì đã xảy ra (lịch sử demo)

| Ngày | Việc | Kết quả |
|---|---|---|
| 10/11 | Dựng lab theo runbook 01–04, chụp snapshot `s0-os-ready`, `s1-core-ready` | Cụm 3 node chạy |
| 18/11 | Lần demo đầu, quay 2 video gốc (`video_demo/source/`): `09-28-15` có UC1, UC2, UC3, UC4, UC6; `10-22-16` có UC5. Snapshot `truoc-demo` chụp lúc 10:28, giữa 2 video | UC1–UC4, UC6 D1–D2 đạt. **2 chỗ lỗi:** UC6-V1 (ngưỡng đầy) không chặn được ghi; UC5-V1 (`min_size 3`) gõ lệnh nhầm máy |
| 16/12 | Phiên kiểm chứng: lệnh `ss` chứng minh block đi qua mạng IP; liệt kê phân quyền | [`kiem-chung.md`](kiem-chung.md) |
| 18/12 | **Phiên Demo**: tìm ra nguyên nhân 2 lỗi, dọn cụm, chụp snapshot `quay-1812`, **quay lại cả 6 UC** và biên tập | Cả 6 UC đạt, 7 video. Chi tiết: [`demo-ket-qua.md`](demo-ket-qua.md) |

**Nguyên nhân 2 lỗi cũ:**
- **UC6-V1:** runbook ghi sẵn ngưỡng `0.07 / 0.075 / 0.08` (số ví dụ cho cụm đã dùng 6,5 %). Lab thật mới dùng khoảng 1 %, ghi thêm 1,2 GB vẫn chưa tới 8 % nên không bị chặn. Nay lệnh **tự tính ngưỡng từ %USE thật**.
- **UC5-V1:** lệnh `timeout 20 aws …` phải chạy trên Kali nhưng bị gõ trong cửa sổ root của ceph1 (ceph1 không có aws cli). Nay mọi lệnh chạy trên Kali, lệnh của ceph1 viết dạng `ssh ceph1 sudo …`.

**Quyết định đã chốt liên quan demo:**
- UC4 chỉ làm **tầng 1** (bucket policy cho alice-ro). Tầng 2 (IAM account, group, user bob) **bỏ** (18/12). Khi thầy hỏi về role, trả lời bằng cơ chế (mục 8).
- UC5 làm khi **vẫn có Internet** (bản 18/11 đã làm offline).
- Block (UC2) giữ krbd, thầy đã đồng ý (16/12); iSCSI/NVMe-oF chỉ nói, không demo.

## 4. Video demo

Video nằm trên máy Dũng (thư mục `video_demo/`, **không có trong git**, phải chép riêng sang máy trình chiếu).

| File | Dài | Nội dung |
|---|---|---|
| `uc1/uc1_final.mp4` | 1:04 | UC1 File qua SMB |
| `uc2/uc2_final.mp4` | 1:20 | UC2 Block RBD |
| `uc3/uc3_final.mp4` | 1:20 | UC3 S3, 2 chương trình, link tạm, multipart |
| `uc4/uc4_final.mp4` | 1:16 | UC4 alice-ro chỉ đọc |
| `uc5/uc5_final.mp4` | 4:43 | UC5 thêm ceph4, tắt ceph3, min_size, hồi phục |
| `uc6/uc6_final.mp4` | 0:51 | UC6 quota và rate limit |
| `uc6/uc6v1_final.mp4` | 1:36 | UC6 cụm đầy thì chặn ghi |

Mỗi video có thẻ tiêu đề, chú thích tiếng Việt ở dải dưới, khung đỏ quanh kết quả chính, bảng "trước / sau" đặt cạnh nhau, **không có tiếng** (người thuyết trình tự nói). File gốc chưa biên tập: `ucN/*_raw_1812.mp4`. Video cũ 18/11: `ucN/ucN_source.mp4`, `source/`.

**Live hay video?** Lab chạy được, nhưng UC5 dài và có bước chờ. Đề xuất: UC1–UC4, UC6 chạy live nếu còn thời gian, **luôn mở sẵn video** để chiếu thay khi có trục trặc; UC5 chiếu video (hoặc live nếu nhóm tập trơn tru, backfill chỉ 88 giây). Nhóm chốt ở Phiên G.

## 5. Chuẩn bị trước buổi báo cáo

Chạy trên **host Kali**. Dũng làm, người trình bày chỉ cần biết thứ tự.

**5.1 Đưa cụm về trạng thái sạch** (snapshot `quay-1812` = cụm 3 node, share trống, bucket trống, ổ RBD mới, ceph4 chưa vào cụm):

```bash
eval "$(ssh-agent -s)"; ssh-add                       # nhập passphrase khóa SSH 1 lần
for n in ceph1 ceph2 ceph3 ceph4; do virsh destroy "$n" 2>/dev/null; done
for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-revert "$n" quay-1812; done
for n in ceph1 ceph2 ceph3; do virsh start "$n"; done
for n in ceph1 ceph2 ceph3; do until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true 2>/dev/null; do sleep 3; done; echo "$n: SSH OK"; done
until ssh ceph1 sudo ceph osd stat -f json 2>/dev/null | jq -e '.num_osds > 0 and .num_up_osds == .num_osds' >/dev/null; do sleep 15; done; echo "Mọi OSD đã up"
ssh ceph1 sudo ceph osd unset noout                  # BẮT BUỘC: snapshot chụp lúc cờ noout đang bật
until ssh ceph1 sudo ceph health 2>/dev/null | grep -q '^HEALTH_OK'; do sleep 15; done; ssh ceph1 sudo ceph -s
```

**5.2 Mở terminal sẽ dùng để demo** (không chiếu đoạn này):

```bash
eval "$(ssh-agent -s)"; ssh-add; sudo -v             # sudo -v: nhập mật khẩu sudo trước, lúc demo không bị hỏi
source ~/nhom7-lab/demo/demo-helpers.sh               # nạp hàm s3try (in "→ HTTP 403 AccessDenied")
cd ~/nhom7-lab/demo; clear
```

**5.3 Kiểm nhanh:**
- `ssh ceph1 sudo ceph -s` ra `HEALTH_OK`, 3 MON, 3 OSD.
- `sudo rbd device list` **trống** (nếu còn ổ RBD gắn, lệnh trên Kali có thể treo khi cụm có sự cố).
- Không dùng user `rl-user` trong 1 phút trước UC6 (rate limit đếm theo phút).
- Đóng bớt ứng dụng trên laptop: 4 VM cần khoảng 16 GB RAM.
- Phóng to chữ terminal; terminal chỉ hiện lệnh, không hiện key.
- Chép sẵn 7 video sang máy trình chiếu.

**Thứ tự UC khi demo:** UC1 → UC2 → UC3 → UC4 → UC6 → UC6-V1 → **UC5 cuối cùng** (UC5 đưa ceph4 vào cụm; không làm UC6-V1 trong lúc cụm đang hồi phục).

## 6. Từng use case: làm gì, lệnh gì, thấy gì, nói gì

Mọi lệnh chạy trên **terminal Kali**. Dòng bắt đầu bằng `ssh ceph1 sudo` nghĩa là "chạy lệnh đó trên ceph1". Phần `# …` cuối dòng là ghi chú. Số liệu "18/12" là kết quả lần quay.

### UC1: File, chia sẻ SMB trên CephFS

**Câu chuyện:** nhân viên chép file vào thư mục chung trên mạng như ổ mạng của công ty; file thật ra nằm trong cụm Ceph.

```bash
ssh ceph1 sudo ceph fs status cephfs                    # CephFS chạy: 1 MDS active, 1 dự phòng
ssh ceph1 sudo ceph df | grep -E 'POOL|cephfs'           # dung lượng TRƯỚC
smbclient -L //192.168.122.12 -A ~/nhom7-lab/smb.cred    # ceph2 chia sẻ nhom7-share
smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'put baocao.pdf; ls'
smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'get baocao.pdf baocao-tai-ve.pdf'
md5sum baocao.pdf baocao-tai-ve.pdf                      # 2 mã trùng
ssh ceph1 sudo ceph df | grep -E 'POOL|cephfs'           # dung lượng SAU
```

**Thấy gì (18/12):** pool `cephfs.cephfs.data` từ **124 B lên 8.0 MiB**; md5 trùng. `smbclient -L` in thêm dòng "Unable to connect with SMB1": **bình thường**, Samba tắt giao thức SMB1 cũ cho an toàn.
**Nói gì:** "Kali thấy một thư mục chung như ổ mạng bình thường. Samba trên ceph2 là người phiên dịch: nhận lệnh SMB rồi cất file vào CephFS. Dung lượng pool tăng đúng 8 MB, chứng tỏ file nằm trong Ceph."
**Đăng nhập** bằng file `smb.cred` (không gõ mật khẩu trước lớp). Không mở file đó ra.

### UC2: Block, ổ đĩa RBD gắn vào Kali

**Câu chuyện:** máy chủ hết ổ, cụm Ceph "cho mượn" một ổ 1 GiB qua mạng; Kali thấy như cắm thêm ổ cứng.

```bash
ssh ceph1 sudo rbd info rbd/nhom7-disk | head -3         # ổ 1 GiB nằm trên cụm
sudo rbd ls --id kali-rbd                                 # Kali dùng user riêng kali-rbd
DEV=$(sudo rbd device map rbd/nhom7-disk --id kali-rbd); echo "$DEV"   # /dev/rbd0
lsblk "$DEV"
sudo mkfs.ext4 -q "$DEV" && sudo mount "$DEV" /mnt/rbd
sudo cp baocao.pdf /mnt/rbd/ && sync
md5sum baocao.pdf /mnt/rbd/baocao.pdf                     # 2 mã trùng
df -h /mnt/rbd
sudo ss -tn '( dport = :3300 or ( dport >= :6800 and dport <= :7568 ) )'   # ổ nối bằng gì
ssh ceph1 sudo ceph df | grep -E 'POOL|^rbd '
sudo umount /mnt/rbd && sudo rbd device unmap "$DEV" && sudo rbd device list   # gỡ ổ: BẮT BUỘC
```

**Thấy gì (18/12):** `/dev/rbd0` 1G; ext4 974M; md5 trùng; `ss` cho thấy kết nối TCP tới MON `192.168.122.11:3300` và 3 OSD (`.13:6800`, `.11:6802`, `.12:6802`); pool `rbd` có 8.9 MiB.
**Nói gì:** đây là câu thầy hỏi 3 lần lần trước: **"Ổ nối bằng mạng IP, giao thức riêng của Ceph trên TCP, không qua FC hay iSCSI."** Lệnh `ss` là bằng chứng: Kali nói chuyện thẳng với MON (lấy bản đồ) và OSD (đọc ghi dữ liệu). User `kali-rbd` chỉ được dùng pool `rbd`.
**Bắt buộc gỡ ổ** (dòng cuối) trước khi làm UC khác, nhất là trước UC5.

### UC3: Object, một địa chỉ S3 cho nhiều chương trình

**Câu chuyện:** ứng dụng cất file vào "kho" qua giao thức S3 (giống Amazon S3); nhiều chương trình khác nhau dùng chung một kho.

```bash
ssh ceph1 sudo ceph orch ps --daemon-type rgw            # RGW chạy ở ceph1, cổng 80
aws s3 ls --profile nhom7-owner                           # bucket nhom7-data
aws s3 cp baocao.pdf s3://nhom7-data/ --profile nhom7-owner            # chương trình 1: aws cli
aws s3 ls s3://nhom7-data/ --profile nhom7-owner
rclone ls ceph:nhom7-data                                 # chương trình 2: rclone, cùng địa chỉ
URL=$(AWS_PROFILE=nhom7-owner S3_ENDPOINT=http://192.168.122.11 python3 presign.py nhom7-data baocao.pdf 60); T_URL=$(date +%s); echo "${URL%%\?*}?…(chữ ký, hạn 60 giây)"
curl -s -o /dev/null -w 'HTTP %{http_code}\n' "$URL"      # 200
aws s3 cp file100.bin s3://nhom7-data/ --profile nhom7-owner           # file 100 MB, tự chia phần
aws s3api head-object --bucket nhom7-data --key file100.bin --profile nhom7-owner --query ETag --output text   # đuôi -13
while [ $(( $(date +%s) - T_URL )) -lt 62 ]; do sleep 1; done; curl -s -o /dev/null -w 'HTTP %{http_code}\n' "$URL"   # 403
```

**Thấy gì (18/12):** aws cli và rclone thấy cùng `baocao.pdf`; link tạm ra **200**, sau 60 giây ra **403**; ETag của file 100 MB đuôi **-13** (13 phần, mỗi phần 8 MB).
**Nói gì (theo yêu cầu của thầy: nói cơ chế, bớt chi tiết kỹ thuật):** "Một địa chỉ duy nhất, chương trình nào nói được S3 đều dùng được. Muốn đưa file cho người không có tài khoản thì tạo link có hạn, hết hạn là vô hiệu. File lớn được chia nhiều phần, phần nào lỗi chỉ gửi lại phần đó."
**Lưu ý:** dòng tạo link chỉ in phần đường dẫn; phần chữ ký chứa mã access key nên **không in**.

### UC4: Phân quyền, alice-ro chỉ được đọc

**Trình bày cơ chế trước (thầy yêu cầu), rồi mới demo:** luật trả lời 3 câu *ai, được làm gì, trên cái gì*; **mặc định là cấm**; Deny thắng Allow. Hình [`07`](../diagrams/07-co-che-phan-quyen.png) rồi [`05`](../diagrams/05-luong-uc4-phan-quyen.png).

```bash
ssh ceph1 sudo radosgw-admin user list                   # có user alice-ro
s3try aws s3 ls s3://nhom7-data/ --profile alice-ro      # chưa có luật: 403 AccessDenied
cat > policy-ro.json <<'EOF'
{"Version": "2012-10-17",
 "Statement": [{
   "Sid": "ReadOnlyAlice",
   "Effect": "Allow",
   "Principal": {"AWS": ["arn:aws:iam:::user/alice-ro"]},
   "Action": ["s3:GetObject", "s3:ListBucket"],
   "Resource": ["arn:aws:s3:::nhom7-data", "arn:aws:s3:::nhom7-data/*"]}]}
EOF
cat policy-ro.json
aws s3api put-bucket-policy --bucket nhom7-data --policy file://policy-ro.json --profile nhom7-owner   # chủ bucket gắn luật
aws s3 ls s3://nhom7-data/ --profile alice-ro                           # liệt kê: được
aws s3 cp s3://nhom7-data/baocao.pdf /tmp/alice.pdf --profile alice-ro  # tải về: được
s3try aws s3api put-object --bucket nhom7-data --key alice.txt --body nho.txt --profile alice-ro      # ghi: 403
s3try aws s3api put-object --bucket nhom7-data --key owner.txt --body nho.txt --profile nhom7-owner   # chủ bucket: 200
rm -f /tmp/alice.pdf
```

**Thấy gì (18/12):** chưa có luật thì alice-ro bị **403 AccessDenied**; có luật thì đọc, tải được, ghi vẫn **403**; `nhom7-owner` ghi cùng lệnh **200 OK**.
**Nói gì:** "Có key đúng (biết là ai) chưa chắc được làm (được phép gì). Alice chỉ được đọc. Chủ bucket ghi được vì người tạo bucket có toàn quyền trên bucket của mình; luật chỉ giới hạn alice-ro. Lộ key của alice thì kẻ gian cũng chỉ đọc được bucket này."
**Vì sao có `s3try`:** aws cli trên Kali in lỗi 403 thành chữ khó hiểu `NoneType` (lỗi hiển thị của aws cli, không phải của Ceph). Hàm `s3try` chỉ in một dòng `→ HTTP 403 AccessDenied`.

### UC6: Giới hạn (quota và rate limit)

**Câu chuyện:** kho dùng chung thì phải có giới hạn: không ai được cất quá nhiều, không ai được ghi quá nhanh làm chậm người khác.

```bash
ssh ceph1 sudo radosgw-admin user info --uid=quota-user | jq '.bucket_quota'   # mỗi bucket tối đa 3 object
aws s3 ls s3://quota-test/ --profile quota-user; echo "(bucket quota-test đang trống)"
for i in 1 2 3 4; do echo -n "object $i: "; s3try aws s3api put-object --bucket quota-test --key k$i.txt --body nho.txt --profile quota-user; done
ssh ceph1 sudo radosgw-admin ratelimit get --ratelimit-scope=user --uid=rl-user  # tối đa 5 lần ghi mỗi phút
for i in $(seq 1 10); do echo -n "lần ghi $i: "; AWS_MAX_ATTEMPTS=1 s3try aws s3api put-object --bucket rl-test --key k$i --body nho.txt --profile rl-user; done
```

**Thấy gì (18/12):** object 1–3 `200 OK`, object 4 `403 QuotaExceeded`; lần ghi 1–5 `200 OK`, lần 6–10 `503 SlowDown`.
**Dọn sau khi demo** (để lần sau chạy lại được):

```bash
aws s3 rm s3://quota-test --recursive --profile quota-user; aws s3 rm s3://rl-test --recursive --profile rl-user
```

### UC6-V1: Cụm đầy thì chặn ghi

**Câu chuyện:** ổ đầy mà vẫn cho ghi thì dễ hỏng dữ liệu; Ceph có 3 ngưỡng: nearfull 85 % (cảnh báo), backfillfull 90 % (ngừng dời dữ liệu tới), full 95 % (chặn ghi). Để demo nhanh, hạ ngưỡng xuống ngay trên mức đang dùng.

```bash
ssh ceph1 sudo ceph osd df                                # cột %USE
ssh ceph1 sudo ceph osd dump | grep ratio                 # 0.95, 0.9, 0.85
X=$(ssh ceph1 sudo ceph osd df -f json | jq '[.nodes[].utilization] | max'); echo "%USE lớn nhất: $X %"
read NF BF FU < <(python3 -c "x=$X/100; print(round(x+0.004,4), round(x+0.006,4), round(x+0.008,4))"); echo "nearfull=$NF  backfillfull=$BF  full=$FU"
ssh ceph1 sudo ceph osd set-nearfull-ratio $NF; ssh ceph1 sudo ceph osd set-backfillfull-ratio $BF; ssh ceph1 sudo ceph osd set-full-ratio $FU
ssh ceph1 sudo ceph osd dump | grep ratio
for i in 1 2 3 4 5 6; do echo "== file $i"; timeout 30 aws s3api put-object --bucket nhom7-data --key full-$i.bin --body test200.bin --profile nhom7-owner >/dev/null && echo "file $i: ghi được" || { echo "file $i: BỊ CHẶN"; break; }; sleep 5; done
ssh ceph1 sudo ceph health detail | head -8               # OSD_FULL
ssh ceph1 sudo ceph osd set-full-ratio 0.95; ssh ceph1 sudo ceph osd set-backfillfull-ratio 0.90; ssh ceph1 sudo ceph osd set-nearfull-ratio 0.85   # TRẢ LẠI NGAY
ssh ceph1 sudo ceph osd dump | grep ratio
sleep 15; ssh ceph1 sudo ceph health                      # HEALTH_OK
```

**Thấy gì (18/12):** %USE 0,82 % → ngưỡng 1,22 / 1,42 / 1,62 %; file 1, 2 ghi được, **file 3 bị từ chối**; `HEALTH_ERR 3 full osd(s)`, `OSD_FULL`; trả ngưỡng về mặc định thì `HEALTH_OK`.
**Bắt buộc trả ngưỡng về mặc định** ngay sau demo. Dọn file thử và giải phóng chỗ:

```bash
for i in 1 2 3 4 5 6; do aws s3 rm s3://nhom7-data/full-$i.bin --profile nhom7-owner 2>/dev/null; done
ssh ceph1 sudo radosgw-admin gc process --include-all
```

### UC5: Chịu lỗi và mở rộng (làm cuối)

**Câu chuyện:** (1) thêm máy khi cụm đang chạy, Ceph tự dời một phần dữ liệu sang; (2) một máy "chết" đột ngột, dữ liệu vẫn đọc ghi được; (3) máy quay lại, Ceph tự chép bù. Hình [`06`](../diagrams/06-luong-uc5-chiu-loi.png).

Lệnh đầy đủ 5 phần ở runbook [06 mục 6.5](../runbook/06-scale-out-node.md) (đã sửa 18/12). Tóm tắt những gì xảy ra trong video 18/12:

| Phần | Lệnh chính | Thấy gì (18/12) | Nói gì |
|---|---|---|---|
| 1. Ban đầu | `md5sum test200.bin`, tải file 200 MB lên; `ceph osd erasure-code-profile get ec21`; `ceph osd map …` | EC k=2, m=1, mỗi mảnh một máy; `min_size 2`; một mảnh của file nằm trên `osd.2, osd.0, osd.1`; 3 máy, **45 GiB** | "File cắt thành 2 mảnh + 1 mảnh dự phòng, nằm ở 3 máy khác nhau" |
| 2. Thêm ceph4 | `virsh start ceph4`; `ceph orch host add ceph4 192.168.122.14`; `ceph orch daemon add osd ceph4:/dev/vdb` | OSD mới chạy sau **52 s**; dời dữ liệu (backfill) xong sau **88 s**; **60 GiB** | "Thêm máy là thêm dung lượng, cụm không phải dừng" |
| 3. Tắt ngang ceph3 | `virsh destroy ceph3` (như rút điện); `ceph -s`; `ceph quorum_status` | `HEALTH_WARN`, thiếu 1 MON, 1 OSD; 29 % object thiếu mảnh nhưng **mọi PG vẫn active**; quorum `ceph1,ceph2`; tải file về **md5 trùng**; vẫn ghi được file mới | "Mất 1 máy, còn 2 mảnh là đủ ráp lại; 2/3 MON vẫn quá nửa" |
| 4. Thử `min_size 3` | `ceph osd pool set default.rgw.buckets.data min_size 3`, thử đọc, rồi **trả về 2** | Đọc treo, 25 giây không xong; 25 PG `peered` (ngừng phục vụ) | "Đòi đủ 3 mảnh thì mất 1 máy là ngừng phục vụ, vì vậy để min_size 2" |
| 5. Bật lại ceph3 | `virsh start ceph3` (trước mốc 10 phút) | Khoảng 30 s sau mọi PG `active+clean`; còn cảnh báo cephadm → xử lý ở mục 7 → `HEALTH_OK`, 3 MON, 4 OSD | "Máy quay lại, Ceph tự chép bù mảnh thiếu" |

**Vì sao phải bật lại trong 10 phút:** sau 600 giây OSD bị coi là "out", Ceph bắt đầu dựng lại toàn bộ mảnh thiếu lên máy khác (tốn thời gian, RAM). Demo chỉ muốn cho thấy "vẫn chạy khi thiếu máy".
**Chỉ tắt ceph3:** ceph1 có RGW (cổng S3), ceph2 có Samba và MDS; tắt 2 máy đó thì UC khác ngừng chạy.
**Sau UC5 cụm có 4 node.** Muốn về 3 node: làm lại mục 5.1 (revert `quay-1812`).

## 7. Sự cố đã gặp và cách xử lý

| Thấy gì | Vì sao | Làm gì |
|---|---|---|
| aws cli in `… operation: None` hoặc `'NoneType' is not a container or iterable` | Lỗi hiển thị của aws cli trên Kali; Ceph vẫn trả đúng 403 / 503 | Dùng `s3try` (mục 5.2) hoặc nói "đây là lỗi 403 bị từ chối"; xem mã thật bằng `--debug` |
| `smbclient -L` in "Unable to connect with SMB1" | Samba tắt SMB1 cũ | Bỏ qua |
| UC6-V1 ghi mãi không bị chặn | Ngưỡng đặt cao hơn mức có thể ghi tới | Tính ngưỡng từ %USE như mục 6 (không chép số ví dụ) |
| Sau khi bật lại ceph3, mọi PG `active+clean` mà `ceph health` vẫn `HEALTH_WARN … CEPHADM_HOST_CHECK_FAILED` | Lúc ceph3 tắt, cephadm SSH vào ceph3 bị timeout; cảnh báo chỉ tự xóa sau khoảng 10 phút | `ssh ceph1 sudo ceph cephadm check-host ceph3 192.168.122.13` rồi `ssh ceph1 sudo ceph orch ps ceph3 --refresh >/dev/null; sleep 30; ssh ceph1 sudo ceph health`. **Không** dùng `ceph mgr fail` |
| Lệnh `timeout … aws …` báo `failed to run command 'aws'` | Gõ trong cửa sổ root của ceph1 | Mọi lệnh chạy ở terminal Kali (dấu nhắc `dungx@kali`) |
| Mỗi lệnh `ssh` hỏi "Enter passphrase" | Chưa nạp khóa SSH | `eval "$(ssh-agent -s)"; ssh-add` |
| Lệnh trên Kali treo khi cụm có sự cố | Còn gắn ổ RBD | Luôn gỡ ổ ở cuối UC2; kiểm `sudo rbd device list` |
| Quên trả `min_size` hoặc ngưỡng đầy | Pool ngừng phục vụ / cụm báo đầy | `min_size 2`; ngưỡng `0.95 / 0.90 / 0.85` |
| Sau revert snapshot, cụm không về `HEALTH_OK` vì cờ `noout` | Snapshot chụp lúc cờ đang bật | `ssh ceph1 sudo ceph osd unset noout` |
| Lab hỏng giữa buổi | | Chiếu video mục 4; sau buổi revert `quay-1812` |

## 8. Câu thầy có thể hỏi

| Câu hỏi | Trả lời gọn |
|---|---|
| Ổ block nối bằng gì, IP, FC hay iSCSI? | Mạng IP, giao thức riêng của Ceph trên TCP; driver krbd trong nhân Linux nói thẳng với MON (cổng 3300) và OSD (6800+). Bằng chứng: lệnh `ss` ở UC2. Máy Windows/VMware không có driver này thì dùng gateway iSCSI hoặc NVMe-oF (nhóm không làm) |
| Có bao nhiêu role, bao nhiêu quyền? Tạo role, gán quyền, cho user vào thế nào? | Kho S3 (RGW) dùng **policy** kiểu IAM của AWS: khoảng 80 thao tác S3, mặc định cấm, Deny thắng Allow. Kiểu "role" của thầy ứng với **IAM group**: tạo group, gắn policy, cho user vào group (nhóm chỉ trình bày, không demo). Dashboard Ceph thì RBAC đúng nghĩa: 9 role sẵn, 19 nhóm chức năng × 4 quyền. Chi tiết: [`kiem-chung.md`](kiem-chung.md) mục 2 |
| Vì sao chủ bucket ghi được mà alice không? | Người tạo bucket có toàn quyền trên bucket của mình; luật chỉ cho alice đọc |
| EC 2+1 khác 3 bản sao thế nào? | 3 bản sao tốn gấp 3 dung lượng; EC 2+1 tốn 1,5 lần mà vẫn chịu mất 1 máy. Đổi lại tính toán nhiều hơn và cần ít nhất 3 máy |
| Mất 2 máy thì sao? | Chỉ còn 1 mảnh, không đủ ráp lại: dữ liệu EC không đọc được; MON cũng mất quorum (1/3) |
| Tại sao min_size là 2? | Thấp hơn (1) thì ghi khi chỉ còn 1 mảnh, không có dự phòng, rất dễ mất dữ liệu; cao hơn (3) thì mất 1 máy là ngừng phục vụ (đã demo) |
| Thêm máy có phải dừng cụm không? | Không. Ceph tự dời một phần dữ liệu (88 giây trong lab), vẫn phục vụ trong lúc đó |
| Object có tìm nhanh hơn file không? | Đúng một phần: S3 chỉ lọc theo tiền tố tên; "nhanh" là nhờ không phải duyệt cây thư mục. Xem [`kiem-chung.md`](kiem-chung.md) mục 3 |
| Lộ key thì sao? | Kẻ gian chỉ làm được đúng những gì user đó được phép (alice chỉ đọc 1 bucket) |

## 9. Những câu không được nói

- "RBD dùng iSCSI" hoặc "làm việc trực tiếp với ổ cứng" → **sai**, đi qua mạng IP.
- "RGW là RBAC" → chỉ đúng một phần: cơ chế là policy; RBAC là cách dùng (group).
- "MDS active luôn ở ceph2" → đổi theo lần khởi động.
- "Lỗi NoneType là lỗi của Ceph" → là lỗi hiển thị của aws cli.
- Đọc nguyên chữ trên slide, hay chép câu trả lời AI/kết quả tìm kiếm (thầy đã nhắc).
- Chiếu key, mở file `smb.cred`, in presigned URL đầy đủ.

## 10. Sau buổi demo

1. Gỡ ổ RBD nếu còn: `sudo rbd device list`.
2. Đảm bảo đã trả `min_size 2` và ngưỡng `0.95 / 0.90 / 0.85`.
3. Đưa cụm về sạch: mục 5.1 (revert `quay-1812`, `unset noout`).
4. Tắt cụm đúng thứ tự: runbook [07 mục 1](../runbook/07-operations-troubleshooting.md).

## 11. Đọc thêm ở đâu

| Cần gì | File |
|---|---|
| Bằng chứng đầy đủ, số liệu 18/12 | [`demo-ket-qua.md`](demo-ket-qua.md) |
| Giải thích 6 UC cho người mới | [`giai-thich-uc.md`](giai-thich-uc.md) |
| Lệnh đầy đủ, chú thích từng dòng | [`runbook/05`](../runbook/05-clients-use-cases.md), [`runbook/06`](../runbook/06-scale-out-node.md), [`runbook/07`](../runbook/07-operations-troubleshooting.md) |
| Kiểm chứng kỹ thuật, câu hỏi vặn | [`kiem-chung.md`](kiem-chung.md) |
| Giải thích sơ đồ | [`giai-thich-so-do.md`](giai-thich-so-do.md) |
| Kế hoạch còn lại (slide, kịch bản nói, tập demo) | [`TODO.md`](../TODO.md) Phiên F, G, H |
