# 03 · Cài cephadm 20.2.5, bootstrap và dựng cụm 3 node

[← 02 – Tạo VM](02-vm-provisioning.md) · [README](README.md) · Tiếp: [04 – Dịch vụ lưu trữ →](04-storage-services.md)

> **Mục tiêu:** cụm Ceph Tentacle 20.2.5 gồm ceph1–ceph3: 3 MON, 2 MGR (ceph1, ceph2), 3 OSD, dashboard mở được,
> `HEALTH_OK`. **Chạy ở:** ceph1 (root) và Kali. **Thời gian:** 45–60 phút.
> **Cần Internet** (kéo image từ `quay.io`, gói từ `download.ceph.com`).

**Giá trị dùng trong bước này** — đã ghi thẳng trong các lệnh bên dưới. Bảng tổng và cách đổi giá trị: [README mục 5](README.md#5-giá-trị-của-lab-ghi-thẳng-trong-lệnh).

| Giá trị | Ý nghĩa |
|---|---|
| `ceph1` `ceph2` `ceph3` | 3 node dựng cụm Ceph ban đầu |
| `ceph1` | node chạy các lệnh quản trị Ceph (node bootstrap) |
| ceph1 `192.168.122.11` · ceph2 `192.168.122.12` · ceph3 `192.168.122.13` · ceph4 `192.168.122.14` | IP cố định của từng node |
| `20.2.5` | phiên bản Ceph được cài (D4) |
| `quay.io/ceph/ceph:v20.2.5` | image container Ceph mà mọi daemon chạy |
| `/dev/vdb` | ổ đĩa trong mỗi VM dùng làm OSD |
| `2147483648` | mức RAM mục tiêu cho mỗi OSD, đơn vị byte (= 2 GiB) |
| `ceph1` `ceph2` `ceph3` | các máy chạy MON |
| `ceph1` `ceph2` | các máy chạy MGR |
| `536870912` | giới hạn bộ nhớ đệm của MDS, đơn vị byte (= 512 MiB) |

**Ôn nhanh khái niệm**

| Khái niệm | Ý nghĩa ngắn |
|---|---|
| RADOS | Tầng lưu trữ object phân tán bên dưới mọi thứ của Ceph (RBD, CephFS, RGW đều ghi xuống RADOS). |
| MON | Giữ "bản đồ cụm" (cluster map). Cần **đa số** đồng ý (2/3) mới hoạt động → chống split-brain. |
| MGR | Chạy module quản lý: dashboard, cephadm (orchestrator), smb… 1 active + standby. |
| OSD | Một daemon cho một ổ đĩa; lưu dữ liệu, nhân bản, tự phục hồi. |
| cephadm | Công cụ cài/quản lý Ceph: mỗi daemon là một **container podman**; MGR điều khiển các host qua **SSH**. |
| `ceph orch …` | Lệnh của orchestrator (cephadm) để thêm host, đặt daemon (placement), tạo OSD. |
| Placement | Quy định daemon chạy trên host nào. Mặc định cephadm tự chọn → nhóm **ghim** để khớp sơ đồ Deployment (F4, N1). |

---

## 3.1 Vào ceph1 với quyền root

```bash
# @kali
ssh ceph1
```

**Chú thích:**

- `ssh ceph1` — đăng nhập vào VM ceph1 bằng SSH (user và khóa lấy từ `~/.ssh/config` đã cấu hình ở bước 1.7).

```bash
# @ceph1
sudo -i
set +H
cd /root
```

**Chú thích:**

- `sudo -i` — chuyển sang user root (quyền quản trị cao nhất) trên ceph1, có shell riêng của root.
- `set +H` — tắt tính năng biến dấu `!` thành lệnh cũ (như trên Kali).
- `cd /root` — đi vào thư mục home của root.

Từ đây tới hết bước 03, mọi khối `# @ceph1 (root)` chạy trong shell root này (dấu nhắc `root@ceph1:~#`). **Riêng các khối `# @kali` (3.5, đầu 3.7) chạy ở một terminal Kali khác** (dấu nhắc kiểu `dungx@kali:~$`): mở thêm một cửa sổ/tab terminal trên Kali, gõ `bash`, `set +H`, `eval "$(ssh-agent -s)"; ssh-add` (nếu khóa SSH có passphrase), và giữ nguyên terminal root của ceph1 để quay lại.

---

## 3.2 Tải cephadm standalone đúng bản 20.2.5 và cài `ceph-common` (gotcha H8)

```bash
# @ceph1 (root)
curl -fsSL -o /root/cephadm https://download.ceph.com/rpm-20.2.5/el9/noarch/cephadm
chmod +x /root/cephadm
/root/cephadm version
/root/cephadm add-repo --version 20.2.5       # thêm kho download.ceph.com/debian-20.2.5 (jammy)
/root/cephadm install cephadm ceph-common               # cephadm + ceph, rbd, rados, radosgw-admin
which cephadm ceph radosgw-admin
ceph --version
```

**Chú thích:**

- `curl -fsSL -o /root/cephadm "…"` — tải công cụ cài đặt `cephadm` đúng bản 20.2.5 từ trang của Ceph (`-s`: không in tiến trình, `-S`: vẫn in lỗi).
- `chmod +x /root/cephadm` — cho phép chạy file vừa tải như một chương trình.
- `/root/cephadm version` — kiểm bản cephadm vừa tải.
- `/root/cephadm add-repo --version 20.2.5` — thêm kho gói Ceph 20.2.5 vào danh sách nguồn cài phần mềm của Ubuntu.
- `/root/cephadm install cephadm ceph-common` — cài gói `cephadm` và `ceph-common` (các lệnh `ceph`, `rbd`, `rados`, `radosgw-admin`) từ kho vừa thêm.
- `which cephadm ceph radosgw-admin` — cho biết mỗi lệnh nằm ở đâu, để chắc đã cài.
- `ceph --version` — xem phiên bản lệnh `ceph`.

<!-- -->

- File `cephadm` tải từ đường dẫn `rpm-…/el9/noarch` là **bản Python zipapp** chạy được trên mọi distro (đúng cách docs Ceph hướng dẫn), không phải gói RPM.
- `add-repo --version 20.2.5` ghim **đúng** bản vá (khác `--release tentacle` = bản mới nhất của dòng). Không dùng `apt install cephadm` của Ubuntu: kho Ubuntu 22.04 chỉ có Ceph 17 (H8).

**✅ Kiểm tra:** `cephadm version 20.2.5 (…) tentacle (stable)`; `which` in ra `/usr/sbin/cephadm`, `/usr/bin/ceph`, `/usr/bin/radosgw-admin`; `ceph version 20.2.5 (…) tentacle (stable)`.

---

## 3.3 Kéo image Ceph và kiểm host trước khi bootstrap

```bash
# @ceph1 (root)
podman pull quay.io/ceph/ceph:v20.2.5                      # gotcha: kiểm tag có thật trước khi bootstrap
podman images --digests | grep ceph/ceph
cephadm check-host                             # podman, systemctl, lvcreate, chrony, hostname
```

**Chú thích:**

- `podman pull quay.io/ceph/ceph:v20.2.5` — tải image container của Ceph 20.2.5 về máy; mọi daemon Ceph sẽ chạy từ image này.
- `podman images --digests | grep ceph/ceph` — liệt kê image đã có, kèm mã nhận dạng (digest).
- `cephadm check-host` — cephadm tự kiểm máy có đủ điều kiện chưa (podman, systemd, lvm, đồng bộ giờ, hostname).

**✅ Kiểm tra:** pull xong không lỗi; `check-host` kết thúc bằng `Host looks OK`.
Tag không tồn tại → kiểm lại số phiên bản đã gõ; 20.2.5 có lỗi thì lùi về 20.2.4 (D4): đổi `20.2.5` thành `20.2.4` trong bước 03 (README mục 5, phần "Đổi giá trị"; bước 06 kéo image theo digest của cụm nên tự đúng) rồi làm lại từ 3.2.

---

## 3.4 Bootstrap cụm (MON + MGR đầu tiên trên ceph1)

Đặt mật khẩu dashboard (≥ 8 ký tự; không chứa dấu nháy đơn):

```bash
# @ceph1 (root)
printf 'Mật khẩu dashboard cho user admin (không hiện khi gõ): '; read -rs DASH_PW; echo
cephadm --image quay.io/ceph/ceph:v20.2.5 bootstrap \
  --mon-ip 192.168.122.11 \
  --skip-monitoring-stack \
  --initial-dashboard-user admin \
  --initial-dashboard-password "$DASH_PW" \
  --dashboard-password-noupdate
unset DASH_PW
```

**Chú thích:**

- `printf '…'; read -rs DASH_PW; echo` — hỏi mật khẩu dashboard, không hiện chữ khi gõ, lưu vào biến `DASH_PW`.
- `cephadm --image … bootstrap …` — tạo cụm Ceph mới trên ceph1: chạy MON và MGR đầu tiên, tạo khóa SSH của cụm, ghi `/etc/ceph/ceph.conf` và keyring quản trị. Ý nghĩa từng tùy chọn: xem bảng ngay dưới.
- `unset DASH_PW` — xóa biến chứa mật khẩu khỏi shell.

| Tùy chọn | Ý nghĩa |
|---|---|
| `--image` | Ghim image 20.2.5 cho cả cụm (cephadm sẽ đổi sang dạng digest `@sha256:…`). |
| `--mon-ip` | IP của MON đầu tiên = IP ceph1 trên mạng lab. Public network suy ra từ IP này (`192.168.122.0/24`). |
| `--skip-monitoring-stack` | Không cài Prometheus, Grafana, Alertmanager, node-exporter, ceph-exporter (D19). |
| `--initial-dashboard-…`, `--dashboard-password-noupdate` | Đặt sẵn mật khẩu dashboard, không bắt đổi ở lần đăng nhập đầu. |

Bootstrap mất 3–8 phút. Cuối output có dòng `Bootstrap complete.` và khối "Ceph Dashboard is now available at" — khối này **in lại mật khẩu** dashboard: không chụp màn hình, không dán phần đó vào chat; xóa màn hình (`clear`) sau khi đọc xong.
Bootstrap tự: tạo khóa SSH của cụm (`/etc/ceph/ceph.pub`), ghi `/etc/ceph/ceph.conf` và keyring `client.admin`, gắn nhãn `_admin` cho ceph1, triển khai service `crash` trên mọi host [docs].

**✅ Kiểm tra**

```bash
# @ceph1 (root)
ceph -s                                   # 1 mon, 1 mgr; HEALTH_WARN "OSD count 0 < osd_pool_default_size 3" là BÌNH THƯỜNG lúc này
ceph versions                             # mọi daemon: ceph version 20.2.5 ... tentacle (stable)
ceph orch ps                              # mon.ceph1, mgr.ceph1.xxxx, crash.ceph1 đều "running"
ceph config get mgr container_image       # quay.io/ceph/ceph@sha256:... (hoặc :v20.2.5 nếu chưa đổi sang digest) — dùng ở bước 06
ceph --format=json mon dump | jq -r '.auth_preferred_cipher.name'   # aes256k (K4)
ceph health detail | grep -c AUTH_INSECURE || true                  # 0
ceph mgr services                         # {"dashboard": "https://...:8443/"}
```

**Chú thích:**

- `ceph -s` — xem tóm tắt tình trạng cụm (sức khỏe, số MON, MGR, OSD, dung lượng).
- `ceph versions` — xem bản Ceph mà từng loại daemon đang chạy.
- `ceph orch ps` — liệt kê các daemon (container) cephadm đang quản lý và trạng thái của chúng.
- `ceph config get mgr container_image` — xem image container cụm đang dùng (ghi lại cho bước 06).
- `ceph --format=json mon dump | jq -r '.auth_preferred_cipher.name'` — xem kiểu mã hóa khóa CephX mà cụm dùng (mong đợi `aes256k`, bản an toàn).
- `ceph health detail | grep -c AUTH_INSECURE || true` — đếm cảnh báo bảo mật về khóa CephX cũ (mong đợi 0); `|| true` để lệnh không báo lỗi khi đếm được 0.
- `ceph mgr services` — xem địa chỉ dashboard hiện tại.

---

## 3.5 Mở dashboard trên Kali (để quan sát các bước sau)

```bash
# @kali
curl -sk -o /dev/null -w '%{http_code}\n' https://192.168.122.11:8443/     # 200
xdg-open https://192.168.122.11:8443/ >/dev/null 2>&1 &
```

**Chú thích:**

- `curl -sk -o /dev/null -w '%{http_code}\n' https://…:8443/` — thử mở dashboard và chỉ in mã trả về HTTP (200 = mở được); `-k` bỏ qua cảnh báo chứng chỉ tự ký.
- `xdg-open https://…:8443/ … &` — mở địa chỉ dashboard bằng trình duyệt mặc định của Kali; `&` cho chạy nền để terminal không bị chờ.

Trình duyệt cảnh báo chứng chỉ tự ký (self-signed) → chấp nhận. Đăng nhập `admin` + mật khẩu vừa đặt. Không có monitoring stack nên các biểu đồ hiệu năng trống: **đúng như dự kiến** (D19). Chỉ mở **1 tab** dashboard (RAM host).

---

## 3.6 Cấu hình bộ nhớ trước khi tạo OSD và MDS (gotcha E10, F2)

```bash
# @ceph1 (root)
ceph config set osd osd_memory_target_autotune false
ceph config set osd osd_memory_target 2147483648        # 2 GiB
ceph config set mds mds_cache_memory_limit 536870912     # 512 MiB
ceph config dump | grep -E 'osd_memory_target|mds_cache_memory_limit'
```

**Chú thích:**

- `ceph config set osd osd_memory_target_autotune false` — tắt việc cephadm tự tính RAM cho OSD.
- `ceph config set osd osd_memory_target 2147483648` — đặt mục tiêu RAM cho mỗi OSD là 2 GiB.
- `ceph config set mds mds_cache_memory_limit 536870912` — giới hạn bộ nhớ đệm của MDS (CephFS) ở 512 MiB cho vừa VM nhỏ.
- `ceph config dump | grep …` — xem lại 3 cấu hình vừa đặt.

<!-- -->

- Tắt autotune **trước** khi có OSD: autotune của cephadm có thể tính ra giá trị quá thấp trên VM nhỏ (E10).
- `osd_memory_target` là **mục tiêu**, không phải trần: lúc recovery/backfill OSD dùng nhiều hơn (E11).

---

## 3.7 Cho cephadm SSH vào ceph2, ceph3 (khóa của cụm)

cephadm trên MGR điều khiển host khác bằng SSH với user **root** và khóa `/etc/ceph/ceph.pub`. Ubuntu cấm root đăng nhập bằng mật khẩu nên `ssh-copy-id root@…` (cách của T7.9) thất bại; thay vào đó **chép khóa qua Kali**, nơi đã SSH được vào mọi node bằng user `labadmin` + sudo:

```bash
# @kali — terminal của KALI (dấu nhắc kiểu dungx@kali:~$), KHÔNG chạy trong shell root của ceph1
CEPH_PUB=$(ssh ceph1 sudo cat /etc/ceph/ceph.pub)
echo "${CEPH_PUB:0:30}..."                       # ssh-rsa AAAA... hoặc ssh-ed25519 AAAA...
if [ -n "$CEPH_PUB" ]; then
  for n in ceph2 ceph3; do
    ssh "$n" "sudo install -d -m 700 /root/.ssh && sudo touch /root/.ssh/authorized_keys && sudo chmod 600 /root/.ssh/authorized_keys && (sudo grep -qxF '$CEPH_PUB' /root/.ssh/authorized_keys || echo '$CEPH_PUB' | sudo tee -a /root/.ssh/authorized_keys >/dev/null) && echo $n: OK"
  done
else
  echo "LỖI: chưa lấy được khóa của cụm. Khối này phải chạy trên Kali (xem Chú thích)."
fi
```

**Chú thích:**

- `CEPH_PUB=$(ssh ceph1 sudo cat /etc/ceph/ceph.pub)` — từ Kali, SSH vào ceph1 bằng user `labadmin` (khóa SSH của Kali, bước 1.7), đọc khóa SSH công khai của cụm (bootstrap đã tạo ở `/etc/ceph/ceph.pub`) và lưu vào biến `CEPH_PUB` trên Kali.
- `echo "${CEPH_PUB:0:30}..."` — in 30 ký tự đầu để kiểm đã lấy được khóa.
- `if [ -n "$CEPH_PUB" ]; then … else … fi` — chỉ làm tiếp khi biến **không rỗng** (`-n` = "chuỗi có nội dung"); rỗng thì in `LỖI` và không đụng tới ceph2, ceph3.
- Vòng `for n in ceph2 ceph3; do ssh "$n" "…"; done` — trên ceph2, ceph3: tạo thư mục `/root/.ssh` (quyền 700) và file `authorized_keys` (quyền 600), rồi thêm khóa của cụm vào file nếu chưa có (`grep -qxF` kiểm trước để không thêm trùng). Nhờ vậy cephadm trên ceph1 SSH được vào các node bằng root.

<!-- -->

- Thấy `root@ceph1: Permission denied (publickey)` (có thể kèm câu hỏi `Are you sure you want to continue connecting`) nghĩa là khối này đang chạy **trên ceph1** thay vì Kali: root của ceph1 không có khóa SSH nào để vào `ceph1`, nên lệnh đầu thất bại và `CEPH_PUB` rỗng. Không có gì bị thay đổi; mở terminal Kali và chạy lại cả khối. (Dòng `Permanently added 'ceph1'` chỉ ghi khóa máy ceph1 vào `/root/.ssh/known_hosts` của chính nó, vô hại.)
- Chạy lại nhiều lần không sao: khóa đã có thì không thêm lần nữa.

**✅ Kiểm tra** (cephadm tự SSH thử và kiểm điều kiện của host):

```bash
# @ceph1 (root)
ceph cephadm check-host ceph2 192.168.122.12
ceph cephadm check-host ceph3 192.168.122.13
```

**Chú thích:**

- `ceph cephadm check-host ceph2 192.168.122.12` — cephadm thử SSH vào ceph2 (IP `192.168.122.12`) và kiểm điều kiện của máy; tương tự cho ceph3.

Mong đợi: `ceph2 (192.168.122.12) ok` và `ceph3 (192.168.122.13) ok`. Lỗi `check-host failed` kèm `Permission denied (publickey)` → khóa chưa vào `/root/.ssh/authorized_keys` của node đó.

---

## 3.8 Thêm host, ghim MON và MGR (gotcha N1, F4)

```bash
# @ceph1 (root)
ceph orch host add ceph2 192.168.122.12
ceph orch host add ceph3 192.168.122.13
ceph orch apply mon --placement="ceph1 ceph2 ceph3"      # 3 MON: ceph1 ceph2 ceph3 (ceph4 sau này KHÔNG có MON)
ceph orch apply mgr --placement="ceph1 ceph2"      # 2 MGR: ceph1 ceph2
```

**Chú thích:**

- `ceph orch host add ceph2 192.168.122.12` (và dòng ceph3) — thêm ceph2, ceph3 vào cụm, kèm IP của từng máy (cephadm bắt đầu quản lý 2 máy này).
- `ceph orch apply mon --placement="ceph1 ceph2 ceph3"` — yêu cầu chạy MON đúng trên 3 máy này (ghim, không để cephadm tự chọn).
- `ceph orch apply mgr --placement="ceph1 ceph2"` — yêu cầu chạy MGR đúng trên ceph1 và ceph2.

cephadm đặt daemon **dần dần, chạy nền**: lệnh `apply` trả về ngay, nhưng phải mất vài phút cephadm mới kéo image (khoảng 1 GB) về ceph2, ceph3 rồi dựng MON, MGR trên đó. Chạy vòng chờ dưới đây **trước khi** kiểm:

```bash
# @ceph1 (root) — thường 2–5 phút
until [ "$(ceph quorum_status | jq '.quorum_names | length')" = 3 ] && [ "$(ceph mgr stat | jq '.num_standby')" = 1 ]; do
  echo "$(date +%T) đang chờ: MON trong quorum $(ceph quorum_status | jq -c '.quorum_names'), MGR dự phòng: $(ceph mgr stat | jq '.num_standby')"; sleep 15
done; echo "Đủ 3 MON trong quorum + 2 MGR"
```

**Chú thích:**

- `ceph quorum_status | jq '.quorum_names | length'` — hỏi MON danh sách các MON đang trong quorum (`quorum_names`, ví dụ `["ceph1","ceph2","ceph3"]`) rồi đếm số phần tử; cần bằng `3`.
- `ceph mgr stat | jq '.num_standby'` — số MGR dự phòng (standby); có MGR trên ceph2 thì bằng `1` (1 active + 1 standby = 2 MGR).
- `until [ … ] && [ … ]; do …; sleep 15; done` — lặp, cứ 15 giây kiểm một lần và in tiến độ, tới khi **cả hai** điều kiện đúng thì in `Đủ 3 MON trong quorum + 2 MGR`.
- Vòng này không tự dừng khi có lỗi: quá 10 phút thì bấm `Ctrl+C`, xem `ceph -s`, `ceph health detail` và nhật ký cephadm `ceph log last cephadm`. Lỗi hay gặp: ceph2/ceph3 không kéo được image (mất Internet) hoặc cephadm không SSH được vào node (xem lại 3.7).
- Lúc một MON mới vào quorum, các lệnh `ceph` có thể khựng vài giây (các MON đang bầu lại leader): bình thường.

**✅ Kiểm tra**

```bash
# @ceph1 (root)
ceph orch host ls                        # 3 host; ceph1 có nhãn _admin; cột STATUS trống (= online)
ceph orch ls mon; ceph orch ls mgr       # RUNNING 3/3 và 2/2; PLACEMENT "ceph1;ceph2;ceph3" và "ceph1;ceph2" (tên host, không phải số đếm)
ceph orch ps --daemon-type mon           # 3 dòng mon.ceph1, mon.ceph2, mon.ceph3, đều running
ceph orch ps --daemon-type mgr           # 2 dòng: mgr.ceph1.xxxxxx, mgr.ceph2.xxxxxx
ceph mon stat                            # e3 (hoặc số lớn hơn): 3 mons at {...}, ..., quorum 0,1,2 ceph1,ceph2,ceph3
ceph mgr stat | jq -r '.active_name'     # ceph1.xxxxxx (active)
```

**Chú thích:**

- `ceph orch host ls` — liệt kê các host trong cụm kèm nhãn.
- `ceph orch ls mon; ceph orch ls mgr` — xem service MON, MGR và vị trí (PLACEMENT) đã ghim; cột `RUNNING` là "đang chạy / cần có".
- `ceph orch ps --daemon-type mon` / `mgr` — liệt kê từng daemon MON, MGR đang chạy ở máy nào.
- `ceph mon stat` — xem các MON đang trong quorum (nhóm đa số); `e3` là số phiên bản (epoch) của monmap, tăng mỗi lần thêm MON.

<!-- -->

- Cột `REFRESHED` của `ceph orch ls` / `ceph orch ps` cho biết thông tin đó cũ bao lâu: cephadm chỉ quét lại các host vài phút một lần, nên ngay sau `apply` có thể vẫn thấy `1/2`, `1/3` hoặc thiếu dòng dù daemon đang được dựng. `ceph mon stat` và `ceph quorum_status` lấy trực tiếp từ MON nên luôn mới; muốn bắt cephadm quét lại ngay: `ceph orch ps --refresh`.
- `ceph mgr stat | jq -r '.active_name'` — xem tên MGR đang active.

Nếu MGR active không ở ceph1 (sơ đồ ghi active ở ceph1): `ceph mgr fail` để chuyển; dashboard đi theo MGR active (`ceph mgr services`).

---

## 3.9 Tạo 3 OSD (mỗi node một ổ `/dev/vdb`)

```bash
# @ceph1 (root)
ceph orch device ls --refresh            # vdb 15G trên ceph1-3, cột AVAILABLE = Yes
```

**Chú thích:**

- `ceph orch device ls --refresh` — quét lại và liệt kê ổ đĩa trên các host, cho biết ổ nào dùng được cho OSD (cột AVAILABLE).

Đợi tới khi cả 3 host đều hiện `/dev/vdb … Yes` (có thể mất 1–2 phút sau khi thêm host), rồi:

```bash
# @ceph1 (root)
for n in ceph1 ceph2 ceph3; do ceph orch daemon add osd "$n:/dev/vdb"; done
ceph osd tree
```

**Chú thích:**

- `for n in ceph1 ceph2 ceph3; do ceph orch daemon add osd "$n:/dev/vdb"; done` — tạo OSD trên ổ `/dev/vdb` của ceph1, ceph2, ceph3 (cephadm xóa trắng ổ đó và biến thành nơi lưu dữ liệu của Ceph).
- `ceph osd tree` — xem cây OSD: host nào có OSD nào, trạng thái up/down.

<!-- -->

- **Không** dùng `ceph orch apply osd --all-available-devices` (N1): có nó thì ổ trống của ceph4 thành OSD ngay khi thêm host, mất bước demo "thêm OSD" của UC5.
- Docs Tentacle: OSD tạo bằng `daemon add osd` được gom vào service `osd.default` **có spec quản lý** [docs]. Để chắc chắn spec này không tự biến ổ của ceph4 thành OSD, chuyển nó sang *unmanaged* (OSD đang có vẫn chạy bình thường; `daemon add osd` tường minh vẫn dùng được):

```bash
# @ceph1 (root)
ceph orch ls osd --export                # xem spec osd.default
ceph orch set-unmanaged osd.default      # nếu báo không tìm thấy service: bỏ qua, nghĩa là không có spec tự động
ceph orch ls osd                         # cột PLACEMENT hiện <unmanaged>
```

**Chú thích:**

- `ceph orch ls osd --export` — in cấu hình (spec) của service OSD dạng YAML.
- `ceph orch set-unmanaged osd.default` — chuyển spec `osd.default` sang "không tự quản": cephadm không tự biến ổ trống của máy mới (ceph4) thành OSD.
- `ceph orch ls osd` — kiểm cột PLACEMENT hiện `<unmanaged>`.

**✅ Kiểm tra**

```bash
# @ceph1 (root)
ceph osd tree                                  # 3 host, osd.0–osd.2 đều "up", weight ~0.0146 (15 GB)
for i in 0 1 2; do echo -n "osd.$i: "; ceph config show "osd.$i" osd_memory_target; done   # 2147483648
ceph -s                                        # HEALTH_OK; 3 osds: 3 up, 3 in; pools: 1 (.mgr)
```

**Chú thích:**

- `ceph osd tree` — kiểm 3 OSD đều `up`.
- `for i in 0 1 2; do …; ceph config show "osd.$i" osd_memory_target; done` — xem giá trị RAM mục tiêu mà từng OSD đang thực sự dùng.
- `ceph -s` — xem tình trạng cụm (mong đợi `HEALTH_OK`).

Ổ `vdb` không hiện `Available: Yes` → xem cột `REJECT REASONS`; nếu có dấu vết cũ: `ceph orch device zap <host> /dev/vdb --force` (**xóa sạch ổ đó**).

---

## 3.10 (Tùy chọn, nên làm) Snapshot "cụm trống" `s1-core-ready`

**Snapshot là gì?** Là "ảnh chụp" ổ đĩa của VM tại một thời điểm. Sau này nếu làm hỏng, chỉ cần một lệnh là đưa VM về đúng trạng thái lúc chụp, không phải cài lại. Bạn đã có snapshot `s0-os-ready` (bước 2.8: Ubuntu sạch, chưa có Ceph).

**"Cụm trống"** là trạng thái ngay lúc này: cụm Ceph đã có 3 MON, 2 MGR, 3 OSD và `HEALTH_OK`, nhưng **chưa có dịch vụ lưu trữ nào** (CephFS, SMB, RGW, RBD là việc của bước 04). Chụp `s1-core-ready` bây giờ thì nếu bước 04 hỏng (ví dụ module `smb` lỗi), bạn quay về đây làm lại 04 trong vài phút, khỏi phải làm lại cả bước 03.

**Điều kiện:** chỉ chụp khi **cả 4 VM đã tắt**, và chụp cho **cả 4 VM** cùng tên (gotcha H3). Vì vậy rất hợp để làm vào cuối buổi, ngay trước khi nghỉ.

1. Tắt cụm: chạy khối **TẮT** ở [07 – mục 1](07-operations-troubleshooting.md#1-tắt--bật-cụm-mỗi-buổi-làm-việc) **trên Kali** (thoát shell của ceph1 bằng `exit` 2 lần, hoặc mở terminal Kali khác; nhớ `bash`, `set +H`, `ssh-add` nếu khóa có passphrase). Đợi tới khi in `Cả 4 VM đã tắt`.
2. Chụp snapshot:

```bash
# @kali — chỉ chạy khi cả 4 VM đã tắt
for n in ceph1 ceph2 ceph3 ceph4; do
  virsh snapshot-create-as --domain "$n" --name s1-core-ready --description "Ceph 20.2.5: 3 MON, 2 MGR, 3 OSD, chua co dich vu"
done
for n in ceph1 ceph2 ceph3 ceph4; do echo "== $n"; virsh snapshot-list "$n" --name; done
df -h /data
```

**Chú thích:**

- Vòng `for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-create-as --domain "$n" --name s1-core-ready --description "…"; done` — chụp snapshot tên `s1-core-ready` cho từng VM, kèm dòng mô tả (viết không dấu cho chắc). Mỗi VM in `Domain snapshot s1-core-ready created`.
- Vòng `virsh snapshot-list "$n" --name` — liệt kê tên các snapshot của từng VM; mỗi VM phải có `s0-os-ready` và `s1-core-ready`.
- `df -h /data` — xem `/data` còn trống bao nhiêu. Snapshot nằm ngay trong file qcow2 của VM và chỉ lớn dần khi dữ liệu thay đổi về sau.

<!-- -->

- Báo `snapshot … already exists`: đã chụp rồi, bỏ qua được. Muốn chụp lại thì xóa bản cũ trước: `virsh snapshot-delete <vm> s1-core-ready` cho cả 4 VM (VM đang tắt).
- Cụm được chụp lúc cờ `noout` đang bật (khối TẮT bật nó). Khối **BẬT** ở 07 mục 1 tự bỏ cờ này, nên cứ bật cụm theo khối đó.
- Quay lại snapshot khi cần: [07 – mục 2](07-operations-troubleshooting.md#2-snapshot), với `SNAP=s1-core-ready`.

3. Làm tiếp ngay thì chạy khối **BẬT** ở [07 – mục 1](07-operations-troubleshooting.md#1-tắt--bật-cụm-mỗi-buổi-làm-việc). Nghỉ thì cứ để các VM tắt; lần sau chạy khối BẬT rồi sang bước 04.

---

## ✅ Kết thúc bước 03

| Kiểm | Lệnh (ceph1 root) | Đạt khi |
|---|---|---|
| Phiên bản | `ceph versions` | Mọi dòng `20.2.5` |
| Sức khỏe | `ceph -s` | `HEALTH_OK`, `mon: 3 daemons, quorum ceph1,ceph2,ceph3`, `mgr: ceph1…(active), standbys: ceph2…`, `osd: 3 osds: 3 up, 3 in` |
| Key CephX | `ceph --format=json mon dump \| jq -r '.auth_preferred_cipher.name'` | `aes256k` |
| Placement | `ceph orch ls` | mon, mgr là tên host; osd `<unmanaged>`; crash `*` |
| Dashboard | trình duyệt Kali | Đăng nhập được, trang Hosts có 3 host |

Muốn nghỉ giữa chừng (sau bước này hay bất kỳ bước nào): khối **TẮT** ở [07 – mục 1](07-operations-troubleshooting.md#1-tắt--bật-cụm-mỗi-buổi-làm-việc); lần sau khối **BẬT** rồi làm tiếp.

Tiếp theo: [04 – CephFS + SMB, pool EC + RGW, RBD →](04-storage-services.md)
