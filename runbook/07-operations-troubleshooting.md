# 07 · Vận hành hằng ngày, snapshot, xử lý sự cố, dọn dẹp

[← 06 – Thêm node](06-scale-out-node.md) · [README](README.md)

**Giá trị dùng trong bước này** — đã ghi thẳng trong các lệnh bên dưới. Bảng tổng và cách đổi giá trị: [README mục 5](README.md#5-giá-trị-của-lab-ghi-thẳng-trong-lệnh).

| Giá trị | Ý nghĩa |
|---|---|
| `default` | tên mạng ảo libvirt mà các VM cắm vào |
| `/data` | phân vùng chứa toàn bộ ổ đĩa ảo |
| `/data/libvirt/images` | thư mục chứa file ổ đĩa (qcow2) của các VM |
| `/data/libvirt/base` | thư mục chứa image Ubuntu gốc tải về |
| `ceph1` `ceph2` `ceph3` `ceph4` | tên 4 node (cũng là hostname của VM) |
| `ceph1` `ceph2` `ceph3` | 3 node dựng cụm Ceph ban đầu |
| `ceph1` | node chạy các lệnh quản trị Ceph (node bootstrap) |
| ceph1 `192.168.122.11` · ceph2 `192.168.122.12` · ceph3 `192.168.122.13` · ceph4 `192.168.122.14` | IP cố định của từng node |
| ceph1 `52:54:00:ce:00:11` · ceph2 `…:12` · ceph3 `…:13` · ceph4 `…:14` | địa chỉ MAC của từng VM (gắn với IP cố định ở bước 1.4) |
| `ubuntu-22.04-server-cloudimg-amd64.img` | tên file cloud image Ubuntu |
| `cephfs` | tên hệ thống file CephFS |
| `nhom7` | tên subvolume CephFS được chia sẻ qua SMB |
| `nhom7-smb` | tên cụm SMB (khái niệm của module `smb`) |
| `nhom7-share` | tên share SMB mà client nhìn thấy |
| `ceph2` | máy chạy Samba (gateway SMB), IP `192.168.122.12` |
| `kali-rbd` | user Ceph riêng của Kali (đầy đủ: `client.kali-rbd`) |
| `/mnt/rbd` | thư mục trên Kali để gắn ổ RBD |

Đầu phiên trên Kali: gõ `bash` , `set +H`, rồi `eval "$(ssh-agent -s)"; ssh-add` (nếu khóa SSH có passphrase) (README mục 4).

---

## 1. Tắt / bật cụm mỗi buổi làm việc

Quy tắc: gỡ ổ RBD trên Kali trước (K2) → đặt `noout` → tắt VM → lúc bật lại chờ cụm ổn định rồi bỏ `noout` (H3, H4, M1).

**TẮT**

```bash
# @kali
sudo rbd device list                       # phải trống; nếu còn: sudo umount "/mnt/rbd"; sudo rbd device unmap /dev/rbd0
ssh ceph1 sudo ceph osd set noout  # không cho MON đánh dấu OSD "out" khi node tắt → không dời dữ liệu
for n in ceph4 ceph3 ceph2 ceph1; do
  [ "$(virsh domstate "$n")" = "running" ] && virsh shutdown "$n"
done
until [ -z "$(virsh list --state-running --name | grep -xE 'ceph1|ceph2|ceph3|ceph4')" ]; do
  echo "$(date +%T) còn VM đang chạy, chờ tiếp…"; sleep 15
done; echo "Cả 4 VM đã tắt"
```

**Chú thích:**

- `sudo rbd device list` — kiểm Kali không còn cắm ổ RBD nào; nếu còn thì gỡ trước (lệnh trong ghi chú cuối dòng).
- `ssh … sudo ceph osd set noout` — bật cờ `noout`: khi các node tắt, Ceph không coi OSD là hỏng nên không dời dữ liệu.
- Vòng `for n in ceph4 ceph3 ceph2 ceph1; do … done` — đi qua các node theo thứ tự ngược (ceph4 trước, ceph1 sau cùng); VM nào đang chạy (`virsh domstate` = `running`) thì gửi lệnh tắt máy bình thường (như bấm nút nguồn).
- `until [ -z "$(virsh list --state-running --name | grep -xE 'ceph1|ceph2|ceph3|ceph4')" ]; do … sleep 15; done` — cứ 15 giây lấy danh sách VM đang chạy, lọc đúng 4 tên `ceph1`…`ceph4`; khi danh sách rỗng (`[ -z … ]`) nghĩa là cả 4 VM đã tắt thì dừng chờ.

**BẬT** (bình thường chỉ 3 node; nếu ceph4 đã vào cụm mà chưa revert thì thêm `ceph4` vào **cả 2** danh sách `ceph1 ceph2 ceph3` dưới đây)

> Vòng chờ dưới đây dùng `ssh -o BatchMode=yes` (SSH không được hỏi gì). Khóa SSH có passphrase thì phải chạy `eval "$(ssh-agent -s)"; ssh-add` trong terminal này trước (README mục 4), nếu không vòng chờ **không bao giờ dừng**.

```bash
# @kali
for n in ceph1 ceph2 ceph3; do virsh start "$n"; done
for n in ceph1 ceph2 ceph3; do
  until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true 2>/dev/null; do sleep 3; done; echo "$n: SSH OK"
done
until ssh ceph1 sudo ceph osd stat -f json 2>/dev/null | jq -e '.num_osds > 0 and .num_up_osds == .num_osds' >/dev/null; do sleep 15; done; echo "Mọi OSD đã up"     # mọi OSD up rồi mới bỏ noout
ssh ceph1 sudo ceph osd unset noout
until ssh ceph1 sudo ceph health 2>/dev/null | grep -q '^HEALTH_OK'; do sleep 15; done; echo "HEALTH_OK"
ssh ceph1 sudo ceph -s
ssh ceph1 sudo ceph time-sync-status | jq -c '.time_skew_status'
ssh ceph1 sudo ceph mgr services          # địa chỉ dashboard hiện tại (đi theo MGR active)
```

**Chú thích:**

- `for n in ceph1 ceph2 ceph3; do virsh start "$n"; done` — bật từng VM.
- Vòng `for n in ceph1 ceph2 ceph3; do until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true …; do sleep 3; done; …; done` — với từng VM, cứ 3 giây thử SSH vào và chạy lệnh `true` (không làm gì) tới khi vào được thì in `cephN: SSH OK`; `BatchMode=yes`: không hỏi mật khẩu.
- `until ssh ceph1 sudo ceph osd stat -f json | jq -e '.num_osds > 0 and .num_up_osds == .num_osds' …; do sleep 15; done` — cứ 15 giây hỏi ceph1 số OSD (dạng JSON); `jq -e` cho kết quả "đúng" khi số OSD đang chạy (`num_up_osds`) bằng tổng số OSD (`num_osds`), lúc đó dừng chờ và in `Mọi OSD đã up`.
- `ssh ceph1 sudo ceph osd unset noout` — tắt cờ `noout` (cụm trở lại hoạt động bình thường).
- `until ssh ceph1 sudo ceph health | grep -q '^HEALTH_OK'; do sleep 15; done` — cứ 15 giây hỏi sức khỏe cụm, tới khi kết quả bắt đầu bằng `HEALTH_OK` thì dừng chờ.
- Các vòng `until … done` chờ không giới hạn: quá 10 phút mà chưa xong thì bấm `Ctrl+C` rồi xem `ssh ceph1 sudo ceph -s` để biết đang kẹt ở đâu.
- `ssh … sudo ceph -s` — xem tóm tắt tình trạng cụm.
- `ssh … sudo ceph time-sync-status | jq -c '.time_skew_status'` — xem độ lệch giờ giữa các MON.
- `ssh … sudo ceph mgr services` — xem địa chỉ dashboard hiện tại.

<!-- -->

- **Mong đợi:** `HEALTH_OK` sau 2–5 phút; mọi MON có `"health":"HEALTH_OK"` trong `time_skew_status`.
- Giờ lệch: chrony của node đã cấu hình `makestep 1 -1` nên tự bước giờ; nếu vẫn lệch: `for n in ceph1 ceph2 ceph3; do ssh "$n" sudo chronyc makestep; done`.
- MDS active nên ở ceph2: `ssh ceph1 sudo ceph fs status cephfs`; nếu đang ở ceph1 thì làm như bước 4.1.
- Bật VM ít nhất **10–15 phút trước demo** (M1).

---

## 2. Snapshot

| Snapshot | Tạo ở | Trạng thái lưu | Dùng khi |
|---|---|---|---|
| `s0-os-ready` | [02 – 2.8](02-vm-provisioning.md#28-snapshot-s0-os-ready-điểm-quay-lại-trước-khi-cài-ceph) | Ubuntu + cloud-init, chưa có Ceph | Cài Ceph hỏng → làm lại từ bước 03 |
| `s1-core-ready` (tùy chọn) | [03 – 3.10](03-ceph-bootstrap.md#310-tùy-chọn-nên-làm-snapshot-cụm-trống-s1-core-ready) | 3 MON, 2 MGR, 3 OSD, chưa có dịch vụ | Thử lại bước 04 |
| `truoc-demo` | [06 – 6.4](06-scale-out-node.md#64-tắt-ceph4-và-chụp-snapshot-truoc-demo) | Cụm 3 node đủ UC1–UC6, ceph4 đã chuẩn bị, **chưa** vào cụm | Sau mỗi lần tập UC5; trước buổi báo cáo |

**Quy tắc (H3):** chỉ chụp và revert khi **mọi** VM đã tắt; luôn làm cho **cả 4 VM cùng lúc** (revert lẻ một node làm lệch trạng thái cụm); không chụp snapshot có RAM (làm giờ trong VM lùi lại).

```bash
# @kali — chụp (cả 4 VM đang tắt)
SNAP=truoc-demo
for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-create-as --domain "$n" --name "$SNAP"; done
# @kali — quay lại (dừng hẳn mọi VM trước; trạng thái hiện tại bị BỎ)
sudo rbd device list                                     # phải trống (K2)
for n in ceph1 ceph2 ceph3 ceph4; do virsh destroy "$n" 2>/dev/null; done
for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-revert "$n" "$SNAP"; done
# @kali — xem / xóa
virsh snapshot-list ceph1
# for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-delete "$n" "$SNAP"; done
du -sh /data/libvirt/images; df -h /data
```

**Chú thích:**

- `SNAP=truoc-demo` — đặt tên snapshot cần làm việc vào biến.
- `for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-create-as --domain "$n" --name "$SNAP"; done` — chụp snapshot cho cả 4 VM (VM phải đang tắt).
- `sudo rbd device list` — trước khi quay lại snapshot, kiểm Kali không còn cắm ổ RBD.
- `for n in ceph1 ceph2 ceph3 ceph4; do virsh destroy "$n"; done` — tắt ngay mọi VM (trạng thái hiện tại sẽ bị bỏ).
- `for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-revert "$n" "$SNAP"; done` — đưa cả 4 VM về trạng thái của snapshot.
- `virsh snapshot-list ceph1` — xem danh sách snapshot.
- `# for … virsh snapshot-delete …` (dòng ghi chú, chưa chạy) — xóa snapshot khỏi cả 4 VM khi không cần nữa.
- `du -sh /data/libvirt/images; df -h /data` — xem thư mục ổ VM chiếm bao nhiêu và `/data` còn trống bao nhiêu.

Sau revert về `truoc-demo` hoặc `s1-core-ready`: bật cụm như mục 1 (snapshot được chụp khi cờ `noout` đang bật → nhớ `unset noout`).

---

## 3. Xử lý sự cố

Nguyên tắc: đọc `ceph health detail` trước; lỗi của daemon xem bằng `cephadm logs --name <daemon>` **trên host chạy daemon đó** (tên daemon lấy từ `ceph orch ps`); hoạt động của orchestrator: `ceph log last cephadm`.

### 3.1 VM, libvirt, host

| Triệu chứng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| `virsh list --all` trống dù VM có trong virt-manager | Đang nối `qemu:///session` (H6) | Làm lại bước 1.0 (file `~/.config/libvirt/libvirt.conf` có `uri_default = "qemu:///system"`); `virsh uri` phải là `qemu:///system` |
| `error: Network not found: no network with matching name 'default'` | (1) `virsh` đang nối `qemu:///session` (H6); (2) libvirt hệ thống chưa khai báo mạng `default` | `virsh uri`: ra `qemu:///session` → làm bước 1.0. Đã là `qemu:///system` → `virsh net-list --all` không có `default` thì `virsh net-define /usr/share/libvirt/networks/default.xml` rồi làm lại bước 1.4 |
| `root@ceph1: Permission denied (publickey)` khi chạy khối đầu 3.7 / 6.2 | Chạy nhầm trong shell root **trên ceph1** thay vì terminal Kali (root của ceph1 không có khóa để SSH) | Mở terminal Kali (`bash`, `set +H`), chạy lại cả khối; không có gì bị thay đổi |
| `virt-install`: `--osinfo … unknown` | osinfo-db không có tên này | `virt-install --osinfo list \| grep -i ubuntu`, sửa `--osinfo ubuntu22.04` trong 4 lệnh ở bước 2.5 |
| `virt-install`: không tạo được ISO cloud-init | Thiếu `xorriso` / `genisoimage` | `sudo apt install -y xorriso` |
| VM không tự tắt sau 20 phút | cloud-init lỗi hoặc tải gói chậm | `virsh console <vm>` (đăng nhập `labadmin` + mật khẩu console), `sudo tail -50 /var/log/cloud-init-output.log`, `cloud-init status --long` |
| VM nhận IP khác `.11–.14` | MAC không khớp reservation | `virsh domiflist <vm>`, so với MAC trong bảng đầu bước 02 (`52:54:00:ce:00:11`…`14`); `virsh net-dumpxml default \| grep host` |
| `ssh`: `REMOTE HOST IDENTIFICATION HAS CHANGED` | Tạo lại VM → khóa host mới | `ssh-keygen -R ceph1` (và IP `192.168.122.11`) |
| VM ở trạng thái `paused` | `/data` đầy → QEMU tạm dừng VM (H2) | `virsh domstate <vm> --reason`; giải phóng chỗ (mục 3.6) rồi `virsh resume <vm>` |
| Daemon Ceph chết ngay, log có `Illegal instruction` / SIGILL | CPU ảo thiếu tập lệnh (x86-64-v2/v3) | `virsh dumpxml <vm> \| grep "cpu mode"` phải là `host-passthrough`; sửa bằng `virsh edit <vm>` khi VM tắt |
| `podman`: `container-init binary not found` | Thiếu `catatonit` | `ssh <node> sudo apt install -y catatonit` |
| `MON_CLOCK_SKEW`, hoặc S3 `RequestTimeTooSkewed` | Lệch giờ (S7, H4) | Kali: `chronyc tracking`; node: `chronyc -n sources` phải có `^* 192.168.122.1`; ép: `sudo chronyc makestep` |

### 3.2 Ceph core (cephadm, MON, OSD)

| Triệu chứng | Cách xử lý |
|---|---|
| Bootstrap lỗi giữa chừng | cephadm in sẵn lệnh dọn: `cephadm rm-cluster --force --zap-osds --fsid <fsid>` (`cephadm ls` xem fsid). Hoặc revert `s0-os-ready` cho cả 4 VM, làm lại từ 03 |
| `podman pull` / bootstrap không kéo được image | Mất Internet, sai tag. Kiểm `curl -sI https://quay.io` trên node; kiểm số phiên bản `20.2.5` đã gõ đúng |
| `ceph orch host add` lỗi | `ceph cephadm check-host <host> <ip>`; thường là khóa `/etc/ceph/ceph.pub` chưa vào `/root/.ssh/authorized_keys` của host (bước 3.7) |
| `ceph orch device ls`: vdb `Available: No` | Xem cột REJECT REASONS. Ổ có dấu vết cũ → `ceph orch device zap <host> /dev/vdb --force` (**xóa sạch**) |
| Daemon không `running` | `ceph orch ps \| grep -v running`; `ceph orch daemon restart <daemon>`; log: `cephadm logs --name <daemon>` trên host đó |
| `ceph` trên ceph1 báo lỗi quyền | Chạy bằng root (`sudo -i`) — keyring admin chỉ root đọc được |

Các cảnh báo `HEALTH_WARN` hay gặp:

| Mã | Ý nghĩa | Xử lý |
|---|---|---|
| `OSDMAP_FLAGS` (`noout flag(s) set`) | Quên bỏ cờ sau khi bật cụm | `ceph osd unset noout` |
| `MDS_INSUFFICIENT_STANDBY` | Chỉ còn 1 MDS (một node có MDS đang tắt) | Bật lại node; hoặc tạm `ceph fs set cephfs standby_count_wanted 0` (F3) |
| `RECENT_CRASH` | Có daemon từng crash | `ceph crash ls`, `ceph crash info <id>`; đã xử lý xong: `ceph crash archive-all` |
| `OSD_DOWN`, `PG_DEGRADED`, `MON_DOWN` | Có node tắt | Đúng kịch bản UC5; ngoài UC5 → bật node lại |
| `OSD_NEARFULL`, `OSD_FULL`, `POOL_FULL` | Ngưỡng đầy (thường do quên khôi phục sau UC6-V1) | `ceph osd set-nearfull-ratio 0.85; ceph osd set-backfillfull-ratio 0.90; ceph osd set-full-ratio 0.95` (E9) |
| `POOL_APP_NOT_ENABLED` | Pool chưa gắn application | `ceph osd pool application enable <pool> <rgw\|rbd\|cephfs>` |
| `CEPHADM_STRAY_DAEMON` / `CEPHADM_STRAY_HOST` | Daemon/host cephadm không quản lý | Xem `ceph health detail`; thường do làm tay ngoài cephadm |
| `AUTH_INSECURE_*` | Còn key CephX kiểu cũ | Không nên xuất hiện trên cụm mới 20.2.5; xem docs `auth-config-ref` (CVE-2025-30156) |

### 3.3 SMB (module smb, UC1)

```bash
# @ceph1 (root)
ceph smb show --password-filter=hidden --format=yaml      # toàn bộ tài nguyên smb đã khai báo
ceph orch ls smb; ceph orch ps --daemon-type smb --refresh
ceph health detail
ceph log last 50 info cephadm | grep -iE 'smb|samba|fail|error'
```

**Chú thích:**

- `ceph smb show --password-filter=hidden --format=yaml` — in mọi khai báo SMB (cụm, user, share) dạng YAML, ẩn mật khẩu.
- `ceph orch ls smb; ceph orch ps --daemon-type smb --refresh` — xem service Samba và daemon Samba đang chạy ở đâu, trạng thái gì (`running`, `starting`, `error`…); `--refresh` bắt cephadm quét lại host, chờ khoảng 30 giây rồi chạy lại `ceph orch ps --daemon-type smb` để thấy số mới.
- `ceph health detail` — xem chi tiết các cảnh báo của cụm, ví dụ `CEPHADM_DAEMON_PLACE_FAIL` (không đặt được daemon) hay `CEPHADM_FAILED_DAEMON` (daemon đã chết).
- `ceph log last 50 info cephadm | grep -iE '…'` — 50 dòng nhật ký gần nhất của cephadm (từ mức `info` trở lên), chỉ giữ dòng nhắc tới smb/samba hoặc lỗi; thường thấy `Deploying daemon smb…` và lý do thất bại nếu có.

```bash
# @kali — trên ceph2: image, trạng thái và log của Samba
ssh ceph2 "sudo podman images | grep -i samba"
ssh ceph2 "sudo systemctl list-units --all --no-pager 'ceph-*@smb.*'"
ssh ceph2 "sudo journalctl -u 'ceph-*@smb.*' -n 80 --no-pager"
ssh ceph2 "free -h; df -h /; sudo journalctl -k --no-pager | grep -iE 'out of memory|oom-kill' | tail -5"
```

**Chú thích:**

- `ssh ceph2 "sudo podman images | grep -i samba"` — xem ceph2 đã tải về image `samba-server` và `samba-metrics` chưa.
- `ssh ceph2 "sudo systemctl list-units --all --no-pager 'ceph-*@smb.*'"` — liệt kê các dịch vụ systemd của Samba mà cephadm tạo trên ceph2: dịch vụ chính `ceph-<fsid>@smb.…`, dịch vụ chuẩn bị cấu hình `ceph-<fsid>-init@smb.…`, và các container phụ `ceph-<fsid>-sidecar@smb.…:<tên>` (metrics, cephfs-proxy, configwatch). Cột `ACTIVE`/`SUB` cho biết từng cái đang `running` hay `failed`.
- `ssh ceph2 "sudo journalctl -u 'ceph-*@smb.*' -n 80 --no-pager"` — 80 dòng log cuối của tất cả các dịch vụ trên (mẫu `*` khớp cả dịch vụ chính, init và sidecar).
- `ssh ceph2 "free -h; df -h /; …"` — RAM và ổ của ceph2; dòng `journalctl -k | grep …` tìm dấu vết nhân Linux giết tiến trình vì hết RAM (OOM).
- Trên ceph2 **không có** lệnh `cephadm` (chỉ ceph1 được cài ở bước 3.2), nên xem log bằng `systemctl`/`journalctl`/`podman` như trên.

| Triệu chứng | Nguyên nhân | Xử lý |
|---|---|---|
| Không có service smb sau `apply` | Chưa có share nào (Samba chỉ triển khai khi có share) hoặc `apply` lỗi | Xem output `apply` (`"success"`); `ceph smb share ls nhom7-smb` |
| Journal trên ceph2: `Error: unrecognized namespace mode shareable passed`; các sidecar báo `no container with name or ID … found` | Podman 3.4 (Ubuntu 22.04) không hiểu `--ipc=shareable` mà cephadm dùng cho Samba (gotcha H13) | Chạy khối vá ở [04 – 4.2.3](04-storage-services.md#423-vá-lỗi---ipcshareable-của-podman-34-ubuntu-2204--gotcha-h13) |
| `ceph orch ls smb` báo `RUNNING 0/1` quá 10 phút | Chưa đặt được daemon, đang/không kéo được image, hoặc daemon chết khi khởi động | Chạy 2 khối lệnh ở đầu mục này; đọc dòng dưới cho từng trường hợp |
| `ceph orch ps --daemon-type smb` có dòng `running` dù `orch ls` còn `0/1` | Chỉ là số liệu cũ (cột `REFRESHED`) | Không cần làm gì; `ceph orch ls smb --refresh` rồi chờ 30 giây |
| Service smb có nhưng daemon lỗi, `podman images` không có `samba-server` | Không kéo được image `quay.io/samba.org/samba-server…` (mất Internet, quay.io chậm) | `ssh ceph2 "curl -sI https://quay.io \| head -1"`; kéo tay: `ssh ceph2 sudo podman pull quay.io/samba.org/samba-server:ceph20-centos-amd64` và `…/samba-metrics:ceph20-centos-amd64`, rồi `ceph orch redeploy smb.nhom7-smb` |
| Daemon `error`, có image, journal báo lỗi khi khởi động | Lỗi cấu hình hoặc tương thích (module `smb` của Tentacle còn "under active development") | Lưu 80 dòng journal; thử `ceph orch redeploy smb.nhom7-smb` (Ubuntu 22.04: sau đó **phải** chạy lại khối vá 4.2.3); vẫn lỗi → mốc kiểm F1 thất bại, xem phương án thay ở 4.2.4 |
| `ceph orch ps ceph2`: cột `MEM USE` toàn `-`; `podman stats` trên ceph2 báo `Error: could not find any cgroup in "/proc/…/cgroup"` (exit 125) | Podman 3.4 (Ubuntu 22.04) không đọc được cgroup của container phụ Samba (dùng chung PID namespace); cephadm đo RAM bằng một lệnh `podman stats` cho cả host nên mất số của mọi daemon trên ceph2 | Chỉ ảnh hưởng số liệu hiển thị (dashboard, `ceph orch ps`), daemon vẫn chạy. Đo RAM bằng systemd: khối lệnh ở [04 – cuối 4.2.4](04-storage-services.md#424-chờ-samba-chạy-và-kiểm) hoặc 5.9 |
| `journalctl -k` có `Out of memory` / `oom-kill` | ceph2 thiếu RAM (MON + MGR + MDS + OSD + Samba) | Tăng RAM ceph2 khi VM tắt (README mục 5.2, D11) |
| `smbclient`: `NT_STATUS_LOGON_FAILURE` | Sai user/mật khẩu | Kiểm `smb.cred`; đổi mật khẩu: `apply` lại riêng tài nguyên `ceph.smb.usersgroups` với mật khẩu mới |
| `put`: `NT_STATUS_ACCESS_DENIED` | Gốc subvolume không cho user Samba ghi | `ceph fs subvolume info cephfs nhom7 \| jq -r .mode` phải là `16895` (= 040777). Nếu là `16877` (755): xóa share → xóa subvolume (**mất dữ liệu trong đó**) → tạo lại `--mode=0777` → tạo lại share (lệnh dưới) |
| `smbclient -L`: `Connection refused` | Samba chưa chạy / sai IP | IP phải là của ceph2 (`192.168.122.12`); `ssh ceph2 "sudo ss -tlnp \| grep :445"` |
| `protocol negotiation failed` | Client chỉ dùng SMB1 | Samba của Ceph chỉ nhận SMB2/3; smbclient mới mặc định SMB2+ |

Tạo lại subvolume với quyền đúng:

```bash
# @ceph1 (root)
ceph smb share rm nhom7-smb nhom7-share
ceph fs subvolume rm cephfs nhom7
ceph fs subvolume create cephfs nhom7 --mode=0777
ceph smb share create nhom7-smb nhom7-share cephfs / --subvolume=nhom7
```

**Chú thích:**

- `ceph smb share rm …` — xóa share `nhom7-share`.
- `ceph fs subvolume rm …` — xóa subvolume `nhom7` (mất mọi dữ liệu bên trong).
- `ceph fs subvolume create … --mode=0777` — tạo lại subvolume với quyền 777 để user SMB ghi được.
- `ceph smb share create … --subvolume=nhom7` — tạo lại share trỏ vào subvolume mới.

Gỡ toàn bộ SMB (khi cần làm lại từ đầu):

```bash
# @ceph1 (root)
ceph smb apply -i - <<EOF
- {resource_type: ceph.smb.share, cluster_id: nhom7-smb, share_id: nhom7-share, intent: removed}
- {resource_type: ceph.smb.cluster, cluster_id: nhom7-smb, intent: removed}
- {resource_type: ceph.smb.usersgroups, users_groups_id: nhom7-smb-users, intent: removed}
EOF
```

**Chú thích:**

- `ceph smb apply -i - <<EOF … EOF` — gửi khai báo YAML đánh dấu share, cụm SMB và danh sách user là `removed` (gỡ bỏ); module `smb` xóa chúng và dừng Samba.

### 3.4 RGW và client S3

| Lỗi | Nguyên nhân | Xử lý |
|---|---|---|
| `Could not connect to the endpoint URL` | RGW không chạy / sai IP, cổng | `ssh ceph1 sudo ceph orch ps --daemon-type rgw`; `curl -I http://192.168.122.11` |
| `InvalidAccessKeyId` | Key sai, hoặc aws cli cũ đang gọi sang AWS thật | Chạy lại `rgw_user <uid>`; xem mục 5.1 bước 05 |
| `SignatureDoesNotMatch` | Secret sai; lệch path-style/region | Kiểm `~/.aws/config` (`addressing_style = path`, `region = us-east-1`) |
| `RequestTimeTooSkewed` (403) | Lệch giờ > 15 phút (S7) | Mục 3.1, dòng giờ |
| `MissingContentLength`, `XAmzContentSHA256Mismatch`, 400 lạ khi PUT | Checksum mặc định của aws cli/boto3 mới (S1) | Profile phải có `request_checksum_calculation = when_required`, `response_checksum_validation = when_required` |
| `InvalidLocationConstraint` khi `mb` | Region không khớp zonegroup (S4) | `region = us-east-1` |
| `AccessDenied` ngoài dự kiến | Sai Principal ARN (R6), sai Resource trong policy | `aws s3api get-bucket-policy …`; user thường: `arn:aws:iam:::user/<uid>` |
| `QuotaExceeded` / 503 `SlowDown` | Đúng kịch bản UC6 | Dọn bucket; chờ 1 phút để rate limit hồi |
| rclone: `LoadCustomCABundleError` | Biến môi trường `AWS_CA_BUNDLE` đang đặt (rclone `env_auth` đọc biến này) | `env -u AWS_CA_BUNDLE rclone ls ceph:nhom7-data`, hoặc `unset AWS_CA_BUNDLE` |

Log RGW: `ssh ceph1 "sudo cephadm logs --name \$(sudo cephadm ls | jq -r '.[] | select(.name|startswith(\"rgw\")) | .name') -- -n 50"`.

### 3.5 RBD (UC2)

| Triệu chứng | Xử lý |
|---|---|
| `rbd device map` lỗi | `dmesg \| tail -20`: `feature set mismatch` → tạo lại image với `--image-feature layering` (K3); lỗi xác thực/`protocol` → kiểm kernel ≥ 7.0 và `ceph-common` ≥ 20.2.4 (K4); `permission denied` → kiểm keyring `/etc/ceph/ceph.client.kali-rbd.keyring` và caps (`ceph auth get client.kali-rbd` trên ceph1) |
| `umount`/tắt máy Kali bị treo | Cụm tắt khi ổ RBD còn map (K2). Bật lại cụm rồi `umount` + `unmap`; bất đắc dĩ: `sudo rbd device unmap -o force /dev/rbd0` |

### 3.6 `/data` đầy (H2)

```bash
# @kali
df -h /data; sudo du -sh /data/libvirt/images/* /data/libvirt/base 2>/dev/null
for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-list "$n" --name; done     # snapshot cũ chiếm chỗ trong qcow2
for n in ceph1 ceph2 ceph3; do ssh "$n" sudo fstrim -av; done           # trả lại chỗ trống cho qcow2 (đã bật discard)
```

**Chú thích:**

- `df -h /data; sudo du -sh /data/libvirt/images/* /data/libvirt/base` — xem `/data` còn trống bao nhiêu và từng file ổ VM, image gốc chiếm bao nhiêu.
- `for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-list "$n" --name; done` — liệt kê tên snapshot của từng VM (snapshot cũ chiếm chỗ bên trong file qcow2).
- `for n in ceph1 ceph2 ceph3; do ssh "$n" sudo fstrim -av; done` — trong từng VM, báo cho ổ đĩa biết vùng nào đã trống để file qcow2 trên host trả lại chỗ.

Xóa snapshot không dùng (`virsh snapshot-delete <vm> <tên>`, làm khi VM tắt). Giữ `/data` dưới 80%.

---

## 4. Dọn dẹp / gỡ lab

**Quay về OS sạch** (giữ VM, xóa Ceph): tắt cả 4 VM, `virsh snapshot-revert <vm> s0-os-ready` cho cả 4, làm lại từ bước 03.

**Gỡ hẳn lab** (không hoàn tác được):

```bash
# @kali
sudo rbd device list                                         # phải trống
for n in ceph1 ceph2 ceph3 ceph4; do
  virsh destroy "$n" 2>/dev/null
  virsh undefine "$n" --remove-all-storage --snapshots-metadata
done
virsh net-update default delete ip-dhcp-host "<host mac='52:54:00:ce:00:11' name='ceph1' ip='192.168.122.11'/>" --live --config
virsh net-update default delete ip-dhcp-host "<host mac='52:54:00:ce:00:12' name='ceph2' ip='192.168.122.12'/>" --live --config
virsh net-update default delete ip-dhcp-host "<host mac='52:54:00:ce:00:13' name='ceph3' ip='192.168.122.13'/>" --live --config
virsh net-update default delete ip-dhcp-host "<host mac='52:54:00:ce:00:14' name='ceph4' ip='192.168.122.14'/>" --live --config
sudo sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' /etc/hosts
sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' ~/.ssh/config ~/.aws/config
sed -i '/^\[ceph\]$/,/^$/d' ~/.config/rclone/rclone.conf
sudo rm -f /etc/chrony/conf.d/nhom7-lab.conf /etc/ceph/ceph.conf /etc/ceph/ceph.client.kali-rbd.keyring
sudo systemctl restart chrony
# Key S3 trong ~/.aws/credentials: xóa các mục [nhom7-owner], [alice-ro], [quota-user], [rl-user] bằng trình soạn thảo
# Ảnh gốc: sudo rm -f "/data/libvirt/base/ubuntu-22.04-server-cloudimg-amd64.img"
```

**Chú thích:**

- `sudo rbd device list` — kiểm Kali không còn cắm ổ RBD.
- Vòng `for n in ceph1 ceph2 ceph3 ceph4; do virsh destroy …; virsh undefine "$n" --remove-all-storage --snapshots-metadata; done` — tắt ngay từng VM rồi xóa hẳn VM cùng mọi ổ đĩa và snapshot của nó (không hoàn tác được).
- 4 dòng `virsh net-update default delete ip-dhcp-host "<host mac='…' name='cephN' ip='…'/>" --live --config` — xóa 4 luật cấp IP cố định (đã tạo ở bước 1.4) khỏi mạng `default`.
- `sudo sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' /etc/hosts` và dòng `sed -i … ~/.ssh/config ~/.aws/config` — xóa các khối cấu hình do runbook thêm vào `/etc/hosts`, cấu hình SSH và cấu hình aws cli.
- `sed -i '/^\[ceph\]$/,/^$/d' ~/.config/rclone/rclone.conf` — xóa remote `[ceph]` khỏi cấu hình rclone.
- `sudo rm -f /etc/chrony/conf.d/nhom7-lab.conf /etc/ceph/ceph.conf …keyring` — xóa file cấu hình chrony của lab và file cấu hình, keyring Ceph trên Kali.
- `sudo systemctl restart chrony` — khởi động lại chrony để bỏ cấu hình phát giờ cho lab.
- Hai dòng cuối bắt đầu bằng `#` — việc làm tay: xóa key S3 trong `~/.aws/credentials`, và (nếu muốn) xóa image Ubuntu gốc.

---

## 5. Khác biệt so với T7 (tài liệu nhóm) và việc cần cập nhật

Runbook theo đúng thiết kế CHỐT (D1–D20). Các điểm dưới đây **khác cách viết trong T7/T6** hoặc **bổ sung dữ kiện mới**; nhóm duyệt rồi cập nhật tài liệu nhóm và file AI (gotcha, D11, D13).

| # | Chỗ trong tài liệu nhóm | Runbook làm gì | Lý do / nguồn |
|---|---|---|---|
| 1 | T7.6: tạo VM bằng virt-manager + ISO, cài tay | Ubuntu 22.04 **cloud image + cloud-init + `virt-install`**, VM tự tắt khi xong | Chép-dán được, 4 VM giống hệt nhau, làm lại trong vài phút. Đã chạy thử user-data trên Ubuntu 22.04 (QEMU) 06/11: hostname, hosts, swap, gói, chrony đúng |
| 2 | T7.6: không nói về CPU của VM | `--cpu host-passthrough` | Image Ceph/Samba dựng trên EL9 cần ≥ x86-64-v2; Ceph 21 và bản dựng Rocky 10 cần x86-64-v3 (mã nguồn cephadm nhánh `tentacle`, `UPGRADE_MIN_X86_64_ISA_LEVEL`). **Đề xuất gotcha H10** |
| 3 | T7.7: gói `podman lvm2 chrony python3` | Thêm `catatonit`, `jq`, `qemu-guest-agent` | `podman run --init` (cephadm dùng) cần `catatonit`; `jq` cho các bước kiểm. **Đề xuất gotcha H11** |
| 4 | T7.7: chrony `server 192.168.122.1 iburst` | Thêm `makestep 1 -1`, `minpoll 2 maxpoll 4` | Tự bước giờ sau sleep/resume/revert → H4 không cần `chronyc makestep` tay |
| 5 | T7.8: `cephadm add-repo --release tentacle` | `add-repo --version 20.2.5` | Ghim đúng bản vá D4 (`--release` = bản mới nhất của dòng) [mã nguồn `cephadmlib/packagers.py`] |
| 6 | T7.8: đổi mật khẩu dashboard sau bootstrap | `--initial-dashboard-password` + `--dashboard-password-noupdate` | Mật khẩu hỏi bằng `read -rs`, không in ra màn hình |
| 7 | T7.9, T7.17: `ssh-copy-id -f -i /etc/ceph/ceph.pub root@cephN` | Chép khóa qua Kali (`labadmin` + sudo) | Ubuntu cấm root đăng nhập bằng mật khẩu → `ssh-copy-id root@…` thất bại. **Đề xuất gotcha H12** |
| 8 | T7.10: spec `osd.default` tự tạo OSD trên ceph4? [?] | `ceph orch set-unmanaged osd.default` | Docs Tentacle: OSD từ `daemon add osd` vào `osd.default` "as managed OSDs with a valid spec" → chặn tự tạo OSD để giữ bước demo UC5-D3 (N1) |
| 9 | UC1-P3/P4: `ceph smb cluster create … --define-user-pass=<u>%<p>` | `ceph smb apply -i -` (YAML qua stdin của SSH), giữ cách cũ làm phương án | Mật khẩu không nằm trong lịch sử/file trên ceph1; khớp mẫu test QA `deploy_smb_mgr_res_basic.yaml` |
| 10 | UC1 "Cần kiểm khi dựng": quyền ghi gốc subvolume [?] | `ceph fs subvolume create … --mode=0777` | Bộ test QA module `smb` của Ceph dùng đúng `--mode=0777`. **Đề xuất gotcha F6** |
| 11 | UC1: container `cephfs-proxy` [?] | Ghi là sẽ có (provider mặc định `samba-vfs` = `samba-vfs/proxied`) | Docs `mgr/smb` nhánh `tentacle` + release notes 20.2.5 ("document the cephfs-proxy sidecar"). Cần cộng RAM cho ceph2 (D11) |
| 12 | UC1: image Samba | `quay.io/samba.org/samba-server:ceph20-centos-amd64` (+ `samba-metrics`) | Mã nguồn `python-common/ceph/cephadm/images.py` nhánh `tentacle` |
| 13 | T7.16: `ceph osd pool create rbd 8 8 replicated` rồi mới tắt autoscaler | Tắt ngay khi tạo: `--autoscale-mode=off` | Một bước, không có khoảng autoscaler kịp đổi số PG |
| 14 | T7.13: điền `<ACCESS_KEY>`/`<SECRET_KEY>` tay | Hàm `rgw_user`: key đi thẳng từ `radosgw-admin` vào `~/.aws/credentials`; rclone dùng `env_auth` + `profile` | Không bao giờ hiện key trên màn hình/chat |
| 15 | T7.17: `podman pull …:v20.2.5` cho ceph4 | Kéo **theo digest** lấy từ `ceph config get mgr container_image` | Đúng image cụm dùng, so digest dễ |
| 16 | D13 "xem lại khi Ceph thêm Ubuntu 24.04" | Vẫn dùng 22.04 | Release notes 20.2.5 (02/11) **đã** thêm Ubuntu 24.04 → điều kiện xem lại D13 đã xảy ra; 22.04 nằm trong bảng thử nghiệm từ 20.2.0 nên vẫn là lựa chọn an toàn. Nhóm chốt D13. **11/11:** thêm lý do nghiêng về 24.04 — service `smb` cần podman ≥ 4.1 (H13); 24.04 có podman 4.9.3 nên khỏi vá |
| 17 | T6, T7, T8, file AI, `application-explain.md`: tên tài nguyên `nhom2-*` | Dùng `nhom7-*`: bucket `nhom7-data`, `nhom7-ver`; user `nhom7-owner`, `nhom7-root`, `nhom7user` (SMB); cụm SMB `nhom7-smb`, share `nhom7-share`; subvolume `nhom7`; image `nhom7-disk`; service RGW `nhom7` | Nhóm là **nhóm 7**, làm **đề tài 2**. **Đã đổi 07/11** cả trong tài liệu nhóm, file AI và `application-explain.md` (ghi ở T12.2) → lệnh demo T6, T8 khớp với cụm dựng theo runbook. Muốn đổi tên nữa: tìm–thay trong toàn bộ runbook và tài liệu nhóm (README mục 5, phần "Đổi giá trị") |
| 18 | T7.3: `echo 'export LIBVIRT_DEFAULT_URI=qemu:///system' >> ~/.zshrc` | Ghi `uri_default = "qemu:///system"` vào `~/.config/libvirt/libvirt.conf` (bước 1.0) | File cấu hình client của libvirt cho từng user: có tác dụng với mọi shell (bash lẫn zsh) và cả virt-manager, không phụ thuộc file khởi động của shell [docs libvirt] |
| 19 | (runbook v1.1) file tham số `lab.env` + `source` | Bỏ `lab.env`: **giá trị ghi thẳng trong mọi lệnh**; đầu mỗi bước có bảng "Giá trị dùng trong bước này"; bảng tổng ở README mục 5 | Nhóm thấy đối chiếu biến ↔ giá trị khó (10/11). Đổi giá trị = tìm–thay (README mục 5) |
| 20 | T7.14, UC1: không nhắc tới phiên bản podman | Samba của cephadm cần podman ≥ 4.1 (`--ipc=shareable`); Ubuntu 22.04 chỉ có 3.4.4 → vá `unit.run` trên ceph2 (bước 4.2.3) | Gặp thật 11/11 trên LAP-24, xác nhận bằng mã nguồn cephadm + release notes podman. **Đề xuất gotcha H13**; xem lại D13. **17/11:** hệ quả thứ hai — `podman stats` lỗi cgroup khi có container Samba, cephadm mất số RAM của ceph2 → đo RAM bằng systemd (4.2.4, 5.9) |

Sau khi nhóm chạy từng bước trên LAP-24: đổi nhãn `[dự kiến]`/`[docs]` thành `[đã chạy dd/mm]` ở T6, T7; ghi số đo RAM vào D11; ghi thời gian backfill vào T8.1.
