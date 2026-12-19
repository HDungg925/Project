# 06 · Thêm node `ceph4` (scale-out) và tập kịch bản UC5

[← 05 – Client và use case](05-clients-use-cases.md) · [README](README.md) · Tiếp: [07 – Vận hành, sự cố →](07-operations-troubleshooting.md)

> **Mục tiêu:** (1) chuẩn bị `ceph4` **khi còn Internet** để lúc demo thêm được vào cụm **không cần Internet** (N2);
> (2) chụp snapshot `truoc-demo` (cụm 3 node, ceph4 đã chuẩn bị nhưng chưa vào cụm);
> (3) tập UC5 đúng thứ tự CHỐT 04/11: **thêm ceph4 → backfill xong → ceph3 chết → vẫn đọc/ghi → bật lại → recovery**, đo thời gian backfill
> để chọn live hay video (T8.1, ngưỡng 90 giây). **Chạy ở:** Kali, ceph1, ceph4. **Thời gian:** 45–60 phút.

> **Muốn hiểu vì sao chạy từng lệnh?** Giải thích 6 use case cho người mới (thuật ngữ, lý do từng lệnh, dashboard, câu hỏi thường gặp): [docs/giai-thich-uc.md](../docs/giai-thich-uc.md).

**Giá trị dùng trong bước này** — đã ghi thẳng trong các lệnh bên dưới. Bảng tổng và cách đổi giá trị: [README mục 5](README.md#5-giá-trị-của-lab-ghi-thẳng-trong-lệnh).

| Giá trị | Ý nghĩa |
|---|---|
| `~/nhom7-lab` | thư mục làm việc của lab trên Kali (chứa `cloud-init/`, `check-node.sh`, `smb.cred`, `demo/`) |
| `ceph1` `ceph2` `ceph3` `ceph4` | tên 4 node (cũng là hostname của VM) |
| `ceph1` `ceph2` `ceph3` | 3 node dựng cụm Ceph ban đầu |
| `ceph4` | node thêm vào cụm ở UC5 (scale-out) |
| `ceph1` | node chạy các lệnh quản trị Ceph (node bootstrap) |
| ceph1 `192.168.122.11` · ceph2 `192.168.122.12` · ceph3 `192.168.122.13` · ceph4 `192.168.122.14` | IP cố định của từng node |
| `/dev/vdb` | ổ đĩa trong mỗi VM dùng làm OSD |
| `default.rgw.buckets.data` | pool chứa dữ liệu object của RGW (pool EC) |
| `nhom7-data` | bucket chính dùng cho UC3–UC6 |

**Ôn nhanh khái niệm**

| Khái niệm | Ý nghĩa ngắn |
|---|---|
| Scale-out | Thêm máy là thêm dung lượng; CRUSH tính lại vị trí, chỉ **một phần** PG chuyển sang OSD mới (**backfill**), cụm vẫn phục vụ. |
| Backfill / recovery | Backfill: chép PG sang vị trí mới (do thay đổi bản đồ). Recovery: dựng lại bản/mảnh còn thiếu sau khi OSD quay lại hoặc bị đánh dấu out. |
| `noout` | Cờ cấm MON tự đánh dấu OSD "out" khi OSD down → không kích hoạt dựng lại dữ liệu. Dùng khi tắt có kế hoạch. |
| `mon_osd_down_out_interval` | Mặc định **600 s**: OSD down quá 10 phút thì bị out → khi có 4 host, Ceph tự dựng lại mảnh thiếu lên host còn lại (N4). |

---

## 6.1 Bật ceph4 và kiểm OS

Đầu phiên trên Kali: gõ `bash`, `set +H`, rồi `eval "$(ssh-agent -s)"; ssh-add` (nếu khóa SSH có passphrase) (README mục 4).

> Vòng chờ dưới đây dùng `ssh -o BatchMode=yes` (SSH không được hỏi gì). Khóa SSH có passphrase thì phải chạy `eval "$(ssh-agent -s)"; ssh-add` trong terminal này trước (README mục 4), nếu không vòng chờ **không bao giờ dừng**.

```bash
# @kali
virsh start ceph4
until ssh -o ConnectTimeout=3 -o BatchMode=yes ceph4 true 2>/dev/null; do sleep 3; done; echo "ceph4: SSH OK"
ssh ceph4 bash -s -- ceph1 ceph2 ceph3 ceph4 < ~/nhom7-lab/check-node.sh
```

**Chú thích:**

- `virsh start ceph4` — bật VM ceph4.
- `until ssh -o ConnectTimeout=3 -o BatchMode=yes ceph4 true …; do sleep 3; done; …` — cứ 3 giây thử SSH vào ceph4 (chạy lệnh `true`, không làm gì) tới khi vào được thì in `ceph4: SSH OK`; `BatchMode=yes`: không hỏi mật khẩu.
- `ssh ceph4 bash -s -- ceph1 ceph2 ceph3 ceph4 < …/check-node.sh` — chạy script kiểm node (tạo ở bước 2.9) trên ceph4.

**✅ Kiểm tra:** giống bước 2.9 — `hostname: ceph4`, `ip … 192.168.122.14/24`, `disks: vda=20G vdb=15G`, `time src: ^* 192.168.122.1`, có `catatonit`, `x86-64-v3 (supported`, `errors=[]`.

---

## 6.2 Cho cephadm SSH vào ceph4 (như bước 3.7)

```bash
# @kali — terminal của KALI, không chạy trong shell root của ceph1
CEPH_PUB=$(ssh ceph1 sudo cat /etc/ceph/ceph.pub)
[ -n "$CEPH_PUB" ] || echo "LỖI: chưa lấy được khóa của cụm. Khối này phải chạy trên Kali (xem bước 3.7)."
[ -n "$CEPH_PUB" ] && ssh ceph4 "sudo install -d -m 700 /root/.ssh && sudo touch /root/.ssh/authorized_keys && sudo chmod 600 /root/.ssh/authorized_keys && (sudo grep -qxF '$CEPH_PUB' /root/.ssh/authorized_keys || echo '$CEPH_PUB' | sudo tee -a /root/.ssh/authorized_keys >/dev/null) && echo ceph4: OK"
```

**Chú thích:**

- `CEPH_PUB=$(ssh ceph1 sudo cat /etc/ceph/ceph.pub)` — lấy khóa SSH công khai của cụm từ ceph1 về Kali.
- `[ -n "$CEPH_PUB" ] || echo "LỖI: …"` — biến rỗng (lấy khóa thất bại, thường do chạy nhầm trên ceph1) thì in lỗi; `||` = "nếu kiểm tra trước thất bại thì chạy lệnh sau".
- `[ -n "$CEPH_PUB" ] && ssh ceph4 "…"` — chỉ khi đã có khóa (`&&` = "nếu kiểm tra trước đúng thì chạy lệnh sau"): trên ceph4: tạo `/root/.ssh` và `authorized_keys` với quyền đúng, rồi thêm khóa của cụm nếu chưa có; nhờ vậy cephadm trên ceph1 SSH được vào ceph4 bằng root.

```bash
# @ceph1 (root)
ceph cephadm check-host ceph4 192.168.122.14     # ceph4 (192.168.122.14) ok
```

**Chú thích:**

- `ceph cephadm check-host ceph4 192.168.122.14` — cephadm thử SSH vào ceph4 và kiểm điều kiện của máy; lệnh này chỉ kiểm, chưa thêm ceph4 vào cụm.

`check-host` chỉ kiểm, **không** thêm host vào cụm.

---

## 6.3 Kéo sẵn đúng image Ceph về ceph4 (N2)

cephadm chạy daemon bằng image ghi **theo digest** (`…@sha256:…`). Kéo đúng digest đó về ceph4 khi còn Internet:

```bash
# @kali
IMG=$(ssh ceph1 sudo ceph config get mgr container_image); echo "$IMG"   # quay.io/ceph/ceph@sha256:... (hoặc :v20.2.5)
ssh ceph4 sudo podman pull "$IMG"
for n in ceph1 ceph4; do echo "== $n"; ssh "$n" "sudo podman images --digests --format '{{.Repository}} {{.Digest}}' | grep ceph/ceph"; done
```

**Chú thích:**

- `IMG=$(ssh ceph1 sudo ceph config get mgr container_image); echo "$IMG"` — hỏi cụm đang dùng đúng image nào (thường ghi theo mã digest `@sha256:…`), lưu vào biến và in ra.
- `ssh ceph4 sudo podman pull "$IMG"` — tải đúng image đó về ceph4 ngay bây giờ, khi còn Internet.
- Vòng `for n in …; do ssh "$n" "sudo podman images --digests …"; done` — in mã digest của image Ceph trên ceph1 và ceph4 để so; trùng nhau là cùng một image.

**✅ Kiểm tra:** digest trên ceph4 **trùng** digest trên ceph1.

Những service sẽ tự đặt daemon lên host mới là service có placement `*` (không có monitoring stack, D19) — kiểm để chắc chúng chỉ cần image Ceph:

```bash
# @ceph1 (root)
ceph orch ls --format json | jq -r '.[] | select(.placement.host_pattern != null) | "\(.service_name)\t\(.placement.host_pattern)"'   # mong đợi: chỉ crash  *
ceph orch ls     # N1, F4: mon/mgr/mds/rgw/smb đều là tên host cụ thể; osd <unmanaged>
```

**Chú thích:**

- `ceph orch ls --format json | jq -r '…'` — liệt kê các service có vị trí đặt dạng mẫu tên máy (ví dụ `*` = mọi máy); những service này sẽ tự chạy trên ceph4 khi ceph4 vào cụm.
- `ceph orch ls` — xem toàn bộ service và vị trí đặt, để chắc MON, MGR, MDS, RGW, SMB đều đã ghim vào tên máy cụ thể.

Nếu có service khác placement `*` hoặc chỉ có số đếm (ví dụ `count:2`) → ghim lại bằng tên host trước khi tiếp tục (N1).

---

## 6.4 Tắt ceph4 và chụp snapshot `truoc-demo`

Tắt cụm đúng quy trình ([07 – mục 1](07-operations-troubleshooting.md#1-tắt--bật-cụm-mỗi-buổi-làm-việc)), ceph4 lúc này **chưa** là thành viên nên chỉ cần tắt máy:

```bash
# @kali
sudo rbd device list                                  # phải trống (K2)
ssh ceph1 sudo ceph osd set noout
virsh shutdown ceph4
for n in ceph3 ceph2 ceph1; do virsh shutdown "$n"; done
until [ -z "$(virsh list --state-running --name | grep -xE 'ceph1|ceph2|ceph3|ceph4')" ]; do
  echo "$(date +%T) còn VM đang chạy, chờ tiếp…"; sleep 15
done; echo "Cả 4 VM đã tắt"
for n in ceph1 ceph2 ceph3 ceph4; do
  virsh snapshot-create-as --domain "$n" --name truoc-demo \
    --description "Cum 3 node HEALTH_OK, UC1-UC6 da chuan bi, ceph4 da chuan bi nhung CHUA vao cum"
done
virsh snapshot-list ceph4
```

**Chú thích:**

- `sudo rbd device list` — kiểm Kali không còn cắm ổ RBD nào (nếu còn, lệnh trên Kali có thể treo khi cụm tắt).
- `ssh … sudo ceph osd set noout` — bật cờ `noout`: Ceph không coi OSD đang tắt là hỏng, nên không dời dữ liệu đi.
- `virsh shutdown ceph4`, rồi vòng `for n in ceph3 ceph2 ceph1; do virsh shutdown "$n"; done` — gửi lệnh tắt máy bình thường (như bấm nút nguồn) cho ceph4, rồi ceph3, ceph2, ceph1.
- `until [ -z "$(virsh list --state-running --name | grep -xE 'ceph1|ceph2|ceph3|ceph4')" ]; do … sleep 15; done` — cứ 15 giây lấy danh sách VM đang chạy, lọc đúng 4 tên `ceph1`…`ceph4`; khi danh sách rỗng (`[ -z … ]`) nghĩa là cả 4 VM đã tắt thì dừng chờ.
- Vòng `for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-create-as … --name truoc-demo …; done` — chụp snapshot tên `truoc-demo` cho cả 4 VM khi đang tắt.
- `virsh snapshot-list ceph4` — xem danh sách snapshot của ceph4 để kiểm.

Bật lại cụm 3 node:

> Vòng chờ dưới đây dùng `ssh -o BatchMode=yes` (SSH không được hỏi gì). Khóa SSH có passphrase thì phải chạy `eval "$(ssh-agent -s)"; ssh-add` trong terminal này trước (README mục 4), nếu không vòng chờ **không bao giờ dừng**.

```bash
# @kali
for n in ceph1 ceph2 ceph3; do virsh start "$n"; done
for n in ceph1 ceph2 ceph3; do
  until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true 2>/dev/null; do sleep 3; done; echo "$n: SSH OK"
done
until ssh ceph1 sudo ceph osd stat -f json 2>/dev/null | jq -e '.num_osds > 0 and .num_up_osds == .num_osds' >/dev/null; do sleep 15; done; echo "Mọi OSD đã up"
ssh ceph1 sudo ceph osd unset noout
until ssh ceph1 sudo ceph health 2>/dev/null | grep -q '^HEALTH_OK'; do sleep 15; done; echo "HEALTH_OK"
```

**Chú thích:**

- `for n in ceph1 ceph2 ceph3; do virsh start "$n"; done` — bật lại 3 VM của cụm (ceph4 để tắt).
- Vòng `for n in ceph1 ceph2 ceph3; do until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true …; do sleep 3; done; …; done` — với từng VM, cứ 3 giây thử SSH vào và chạy lệnh `true` (không làm gì) tới khi vào được thì in `cephN: SSH OK`; `BatchMode=yes`: không hỏi mật khẩu.
- `until ssh ceph1 sudo ceph osd stat -f json | jq -e '.num_osds > 0 and .num_up_osds == .num_osds' …; do sleep 15; done` — cứ 15 giây hỏi ceph1 số OSD (dạng JSON); `jq -e` cho kết quả "đúng" khi số OSD đang chạy (`num_up_osds`) bằng tổng số OSD (`num_osds`), lúc đó dừng chờ và in `Mọi OSD đã up`.
- `ssh ceph1 sudo ceph osd unset noout` — tắt cờ `noout` khi mọi OSD đã chạy.
- `until ssh ceph1 sudo ceph health | grep -q '^HEALTH_OK'; do sleep 15; done` — cứ 15 giây hỏi sức khỏe cụm, tới khi kết quả bắt đầu bằng `HEALTH_OK` thì dừng chờ.
- Các vòng `until … done` chờ không giới hạn: quá 10 phút mà chưa xong thì bấm `Ctrl+C` rồi xem `ssh ceph1 sudo ceph -s` để biết đang kẹt ở đâu.

> Trước buổi báo cáo, làm lại các bước "làm sẵn" của T8.1 (tạo lại image `nhom7-disk`, dọn `quota-test`…) rồi **chụp lại** `truoc-demo` (xóa bản cũ: `virsh snapshot-delete <vm> truoc-demo` cho cả 4 VM khi đang tắt).

---

## 6.5 Tập UC5 lúc **không có Internet** (N2, N3, N4)

**Điều kiện bắt đầu:** `ceph -s` là `HEALTH_OK`; ceph4 đang tắt; `test200.bin` đã ở bucket (5.7); không có ổ RBD nào đang map.

### Bước 0 — ngắt Internet của host (mạng lab `virbr0` vẫn chạy)

```bash
# @kali
nmcli radio wifi off              # và rút cáp mạng nếu đang cắm
curl -sS -m 5 -o /dev/null https://quay.io && echo "VẪN CÒN INTERNET" || echo "Đã ngắt Internet"
ssh ceph1 sudo ceph -s | head -5        # cụm vẫn trả lời qua virbr0
```

**Chú thích:**

- `nmcli radio wifi off` — tắt Wi-Fi của Kali để mô phỏng buổi demo không có Internet (mạng ảo `virbr0` giữa Kali và VM vẫn chạy).
- `curl -sS -m 5 -o /dev/null https://quay.io && echo … || echo …` — thử truy cập trang `quay.io` trong 5 giây: vào được là vẫn còn Internet, không vào được là đã ngắt.
- `ssh … sudo ceph -s | head -5` — kiểm cụm vẫn trả lời bình thường qua mạng nội bộ.

### Đầu UC5 — bật ceph4 (chưa vào cụm) trong lúc làm D1–D2

```bash
# @kali
virsh start ceph4
```

**Chú thích:**

- `virsh start ceph4` — bật ceph4 (chưa vào cụm), để nó khởi động trong lúc làm D1–D2.

### UC5-D1, D2 — object nằm ở đâu, dung lượng thật của pool EC

```bash
# @ceph1 (root)
OBJ=$(rados -p default.rgw.buckets.data ls | head -1); echo "$OBJ"     # E6: tên có thật
ceph osd map default.rgw.buckets.data "$OBJ"                             # up [a,b,c]: 3 OSD giữ 3 mảnh
ceph df                                                          # ghi lại TOTAL (RAW STORAGE) và USED/STORED của pool EC
```

**Chú thích:**

- `OBJ=$(rados -p default.rgw.buckets.data ls | head -1); echo "$OBJ"` — lấy tên object RADOS đầu tiên trong pool dữ liệu RGW và in ra.
- `ceph osd map default.rgw.buckets.data "$OBJ"` — cho biết object đó nằm ở PG nào, trên những OSD nào (3 OSD giữ 3 mảnh).
- `ceph df` — ghi lại dung lượng thô (TOTAL) và dung lượng pool EC trước khi thêm node, để so sau.

### UC5-D3, D4 — thêm ceph4: host trước, OSD sau; đo thời gian tới khi backfill xong

```bash
# @ceph1 (root)
N_BEFORE=$(ceph osd stat -f json | jq .num_osds); echo "Số OSD trước khi thêm: $N_BEFORE"   # 3
T0=$(date +%s)
ceph orch host add ceph4 192.168.122.14
sleep 20
ceph orch ps ceph4                       # mong đợi: chỉ crash.ceph4 (KHÔNG có mon, KHÔNG có osd tự tạo)
ceph orch device ls ceph4 --refresh      # /dev/vdb 15G Available: Yes (chờ và chạy lại nếu chưa thấy)
ceph orch daemon add osd ceph4:/dev/vdb
until [ "$(ceph osd stat -f json | jq .num_up_osds)" -eq $((N_BEFORE + 1)) ]; do sleep 5; done
echo "OSD mới up sau $(( $(date +%s) - T0 )) s"
ceph osd tree                                  # host ceph4 chứa osd.3, up
# Theo dõi backfill (UC5-D4) — trong lúc chờ, thuyết trình phần "thêm node"
sleep 5
while ceph pg stat | grep -qE 'backfill|recover|peering|remapped|misplaced|degraded|activating'; do
  ceph pg stat; sleep 10
done
echo "BACKFILL XONG sau $(( $(date +%s) - T0 )) s tính từ 'host add'"
ceph osd df                                    # osd.3 có %USE > 0, cột PGS > 0
ceph df                                        # TOTAL tăng khoảng 15 GiB so với D2
ceph -s                                        # HEALTH_OK, mọi PG active+clean
```

**Chú thích:**

- `N_BEFORE=$(ceph osd stat -f json | jq .num_osds)` — đếm số OSD hiện có (3) và lưu lại.
- `T0=$(date +%s)` — ghi thời điểm bắt đầu (tính bằng giây) để đo thời gian.
- `ceph orch host add ceph4 192.168.122.14` — thêm ceph4 (IP `192.168.122.14`) vào cụm.
- `sleep 20; ceph orch ps ceph4` — chờ 20 giây rồi xem các daemon cephadm đã đặt lên ceph4 (mong đợi chỉ có `crash`).
- `ceph orch device ls ceph4 --refresh` — quét ổ đĩa của ceph4, kiểm `/dev/vdb` dùng được.
- `ceph orch daemon add osd ceph4:/dev/vdb` — tạo OSD mới trên ổ `/dev/vdb` của ceph4.
- `until [ … num_up_osds … -eq $((N_BEFORE + 1)) ]; do sleep 5; done` — chờ tới khi số OSD đang chạy tăng thêm 1; rồi in số giây đã trôi qua.
- `ceph osd tree` — kiểm ceph4 và OSD mới đã có trong cây OSD.
- Vòng `while ceph pg stat | grep -qE 'backfill|…'; do ceph pg stat; sleep 10; done` — trong lúc PG còn đang dời dữ liệu (backfill…), cứ 10 giây in tình trạng một lần; hết dời thì thoát vòng lặp và in tổng thời gian.
- `ceph osd df`, `ceph df`, `ceph -s` — kiểm OSD mới đã có dữ liệu, tổng dung lượng đã tăng, cụm về `HEALTH_OK`.

**Ghi lại:** thời gian `osd.3 up`, thời gian `BACKFILL XONG`. Lấy lần chậm hơn trong 2 lần tập:
- **≤ 90 s** → demo UC5-D3→D4 live.
- **> 90 s** → phương án (c): chiếu video UC5-V2, demo D5→D8 với 3 node (không bật ceph4) — T8.1.

Nếu sau `host add` mà ceph4 **đã tự có OSD** (spec `osd.default` còn managed, [?] T10.4) → ghi lại, sửa UC5-D3 trong tài liệu nhóm; nếu cephadm báo **không kéo được image** → Internet vẫn cần (N2 [?]) → chiếu video phần này.

### UC5-D5, D6 — ceph3 "mất điện" đột ngột

```bash
# @kali — CHỈ tắt ceph3 (R1: ceph1 có RGW, ceph2 có Samba + MDS active)
virsh destroy ceph3; T_D5=$(date +%s)
```

**Chú thích:**

- `virsh destroy ceph3` — tắt ngay ceph3 như rút điện (mô phỏng node chết đột ngột).
- `T_D5=$(date +%s)` — ghi thời điểm ceph3 "chết" để tính mốc 10 phút.

```bash
# @ceph1 (root) — chờ khoảng 30 s (E5) rồi:
sleep 30
ceph -s                    # HEALTH_WARN: 1/3 mons down, 1 osds down, PG degraded/undersized nhưng vẫn active
ceph osd tree | grep -E 'host|down'
ceph quorum_status | jq -r '.quorum_names | join(",")'   # ceph1,ceph2 (đa số 2/3 vẫn đủ)
```

**Chú thích:**

- `sleep 30` — chờ 30 giây để cụm phát hiện OSD và MON của ceph3 đã mất.
- `ceph -s` — xem cụm báo `HEALTH_WARN` (thiếu 1 MON, 1 OSD) nhưng vẫn hoạt động.
- `ceph osd tree | grep -E 'host|down'` — chỉ in các dòng host và OSD đang `down`.
- `ceph quorum_status | jq -r '.quorum_names | join(",")'` — in tên các MON còn trong quorum (mong đợi ceph1,ceph2 — đa số 2/3 vẫn đủ).

### UC5-D7 — vẫn đọc/ghi khi thiếu một node

```bash
# @kali
cd ~/nhom7-lab/demo
aws s3 cp s3://nhom7-data/test200.bin ./tai-ve.bin --profile nhom7-owner
md5sum tai-ve.bin; cat test200.md5            # hai giá trị TRÙNG nhau
aws s3 cp nho.txt s3://nhom7-data/nho-khi-thieu-node.txt --profile nhom7-owner   # vẫn ghi được
```

**Chú thích:**

- `cd ~/nhom7-lab/demo` — đi vào thư mục demo.
- `aws s3 cp "s3://…/test200.bin" ./tai-ve.bin …` — tải lại file 200 MB từ bucket khi cụm đang thiếu một node.
- `md5sum tai-ve.bin; cat test200.md5` — so md5 file vừa tải với md5 đã lưu lúc đầu; trùng nhau là dữ liệu còn nguyên.
- `aws s3 cp nho.txt "s3://…/nho-khi-thieu-node.txt" …` — thử ghi file mới khi thiếu node: vẫn ghi được.

<details>
<summary><b>UC5-V1 (Should, quay video): <code>min_size 3</code> → I/O treo (E4)</b> — làm khi ceph3 đang tắt, trước mốc 10 phút</summary>

```bash
# @ceph1 (root)
ceph osd pool set default.rgw.buckets.data min_size 3
```

**Chú thích:**

- `ceph osd pool set default.rgw.buckets.data min_size 3` — đòi đủ cả 3 mảnh mới cho đọc/ghi; vì ceph3 đang tắt (chỉ còn 2 mảnh) nên pool sẽ ngừng phục vụ.

```bash
# @kali — request treo, timeout sau 20 s
timeout 20 aws s3 cp s3://nhom7-data/test200.bin /tmp/treo.bin --profile nhom7-owner --cli-read-timeout 10 \
  || echo "Không đọc được: PG không còn active vì thiếu mảnh so với min_size 3"
```

**Chú thích:**

- `timeout 20 aws s3 cp … --cli-read-timeout 10 || echo "…"` — thử tải file; lệnh bị treo vì pool ngừng phục vụ, `timeout 20` cắt sau 20 giây và in thông báo.

```bash
# @ceph1 (root) — ĐẶT LẠI NGAY
ceph osd pool set default.rgw.buckets.data min_size 2
ceph pg stat
```

**Chú thích:**

- `ceph osd pool set default.rgw.buckets.data min_size 2` — trả `min_size` về 2 ngay để pool phục vụ lại.
- `ceph pg stat` — xem tình trạng các PG.

</details>

### UC5-D8 — bật lại ceph3 **trong vòng 10 phút** kể từ D5 (N4)

```bash
# @kali
echo "ceph3 đã tắt $(( $(date +%s) - T_D5 )) s"     # phải < 600
virsh start ceph3
```

**Chú thích:**

- `echo "ceph3 đã tắt $(( $(date +%s) - T_D5 )) s"` — in số giây ceph3 đã tắt (phải dưới 600 giây = 10 phút).
- `virsh start ceph3` — bật lại ceph3.

```bash
# @ceph1 (root) — recovery chạy nền; trong buổi demo quay lại xem ở cuối UC6
until ceph health | grep -q HEALTH_OK; do ceph pg stat; sleep 10; done
ceph -s                                             # HEALTH_OK; 3 mon quorum; 4 osds: 4 up, 4 in
```

**Chú thích:**

- `until ceph health | grep -q HEALTH_OK; do ceph pg stat; sleep 10; done` — trong lúc cụm chưa về `HEALTH_OK`, cứ 10 giây in tình trạng PG (đang recovery) một lần.

> **Thêm 18/12 (Phiên Demo):** mọi PG đã `active+clean` mà vòng lặp vẫn chạy mãi → xem `ceph health detail`. Lần chạy 18/12 còn `CEPHADM_HOST_CHECK_FAILED: host ceph3 … failed check: Failed to connect … TimeoutError()`: lúc ceph3 tắt, cephadm SSH vào ceph3 bị timeout, cảnh báo chỉ tự xóa ở lần kiểm định kỳ sau (khoảng 10 phút). Xóa ngay: `ceph cephadm check-host ceph3 192.168.122.13` rồi `ceph orch ps ceph3 --refresh`, chờ 30 giây → `HEALTH_OK` [đã chạy 18/12]. Không dùng `ceph mgr fail` (đổi MGR active sang ceph2).
- `ceph -s` — xem tình trạng cuối: `HEALTH_OK`, đủ 3 MON, 4 OSD.

Đo RAM lúc backfill/recovery (E11): trong lúc vòng lặp trên chạy, ở terminal khác:

```bash
# @kali
free -h
for n in ceph1 ceph2 ceph3 ceph4; do echo -n "$n: "; ssh "$n" free -h | awk '/^Mem/ {print "used", $3, "/", $2}'; done
```

**Chú thích:**

- `free -h` — xem RAM của host Kali lúc cụm đang backfill/recovery.
- Vòng `for n in ceph1 ceph2 ceph3 ceph4; do …; ssh "$n" free -h | awk …; done` — xem RAM đã dùng / tổng RAM của từng VM.

### Kết thúc buổi tập — quay về cụm 3 node

ceph4 giờ là thành viên thật của cụm; **không** gỡ bằng cách khác (drain nằm ngoài phạm vi, D18). Quay về snapshot `truoc-demo` cho **cả 4 VM**:

> Vòng chờ dưới đây dùng `ssh -o BatchMode=yes` (SSH không được hỏi gì). Khóa SSH có passphrase thì phải chạy `eval "$(ssh-agent -s)"; ssh-add` trong terminal này trước (README mục 4), nếu không vòng chờ **không bao giờ dừng**.

```bash
# @kali
sudo rbd device list                                # phải trống (K2) — nếu còn: umount + unmap trước
for n in ceph1 ceph2 ceph3 ceph4; do virsh destroy "$n" 2>/dev/null; done      # bỏ trạng thái hiện tại, sắp revert
for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-revert "$n" truoc-demo; done
nmcli radio wifi on
for n in ceph1 ceph2 ceph3; do virsh start "$n"; done
for n in ceph1 ceph2 ceph3; do
  until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true 2>/dev/null; do sleep 3; done; echo "$n: SSH OK"
done
until ssh ceph1 sudo ceph osd stat -f json 2>/dev/null | jq -e '.num_osds > 0 and .num_up_osds == .num_osds' >/dev/null; do sleep 15; done; echo "Mọi OSD đã up"
ssh ceph1 sudo ceph osd unset noout
until ssh ceph1 sudo ceph health 2>/dev/null | grep -q '^HEALTH_OK'; do sleep 15; done; echo "HEALTH_OK"
ssh ceph1 sudo ceph -s                      # 3 host, 3 OSD (ceph4 không còn trong cụm)
ssh ceph1 sudo ceph time-sync-status | jq -c '.time_skew_status'
```

**Chú thích:**

- `sudo rbd device list` — kiểm Kali không còn cắm ổ RBD.
- `for n in ceph1 ceph2 ceph3 ceph4; do virsh destroy "$n"; done` — tắt ngay cả 4 VM (trạng thái hiện tại sẽ bị bỏ, vì sắp quay về snapshot).
- `for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-revert "$n" truoc-demo; done` — đưa cả 4 VM về đúng trạng thái lúc chụp `truoc-demo` (cụm 3 node).
- `nmcli radio wifi on` — bật lại Wi-Fi.
- `for n in ceph1 ceph2 ceph3; do virsh start "$n"; done` — bật lại 3 VM của cụm.
- Vòng `for n in ceph1 ceph2 ceph3; do until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true …; do sleep 3; done; …; done` — với từng VM, cứ 3 giây thử SSH vào và chạy lệnh `true` (không làm gì) tới khi vào được thì in `cephN: SSH OK`; `BatchMode=yes`: không hỏi mật khẩu.
- `until ssh ceph1 sudo ceph osd stat -f json | jq -e '.num_osds > 0 and .num_up_osds == .num_osds' …; do sleep 15; done` — cứ 15 giây hỏi ceph1 số OSD (dạng JSON); `jq -e` cho kết quả "đúng" khi số OSD đang chạy (`num_up_osds`) bằng tổng số OSD (`num_osds`), lúc đó dừng chờ và in `Mọi OSD đã up`.
- `ssh ceph1 sudo ceph osd unset noout` — tắt cờ `noout` (snapshot được chụp khi cờ đang bật).
- `until ssh ceph1 sudo ceph health | grep -q '^HEALTH_OK'; do sleep 15; done` — cứ 15 giây hỏi sức khỏe cụm, tới khi kết quả bắt đầu bằng `HEALTH_OK` thì dừng chờ.
- `ssh … sudo ceph -s` — kiểm cụm đã về 3 host, 3 OSD.
- `ssh … sudo ceph time-sync-status | jq -c '.time_skew_status'` — kiểm giờ giữa các MON không bị lệch sau khi revert.

Snapshot `truoc-demo` được chụp lúc cụm có cờ `noout` (bước 6.4) → sau mỗi lần revert phải `ceph osd unset noout`.

---

## ✅ Kết thúc bước 06

| Kiểm | Đạt khi |
|---|---|
| Chuẩn bị ceph4 | `check-node.sh` đạt; `ceph cephadm check-host ceph4` ok; image cùng digest với ceph1 |
| Snapshot | `virsh snapshot-list <vm>` của cả 4 VM có `truoc-demo` |
| Tập UC5 (offline) | thêm ceph4 thành công không cần Internet; ghi được thời gian backfill; md5 trùng khi ceph3 tắt; HEALTH_OK sau khi bật lại |
| Sau buổi tập | revert về 3 node, `HEALTH_OK` |

Tiếp theo: [07 – Vận hành hằng ngày, snapshot, xử lý sự cố →](07-operations-troubleshooting.md)
