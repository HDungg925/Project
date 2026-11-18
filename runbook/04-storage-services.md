# 04 · Dịch vụ lưu trữ: CephFS + SMB → pool EC + RGW → RBD

[← 03 – Dựng cụm](03-ceph-bootstrap.md) · [README](README.md) · Tiếp: [05 – Client và use case →](05-clients-use-cases.md)

> **Mục tiêu:** một cụm, ba kiểu lưu trữ. **File:** CephFS `cephfs` + 2 MDS + share SMB do module `smb` dựng trên ceph2.
> **Object:** pool EC 2+1 (tạo **trước** RGW) + RGW trên ceph1 cổng 80. **Block:** pool `rbd` + user `client.kali-rbd` và cấu hình client trên Kali.
> **Chạy ở:** ceph1 (root) và Kali. **Thời gian:** 60–90 phút. **Cần Internet** (image Samba lấy từ `quay.io/samba.org`).

**Giá trị dùng trong bước này** — đã ghi thẳng trong các lệnh bên dưới. Bảng tổng và cách đổi giá trị: [README mục 5](README.md#5-giá-trị-của-lab-ghi-thẳng-trong-lệnh).

| Giá trị | Ý nghĩa |
|---|---|
| `~/nhom7-lab` | thư mục làm việc của lab trên Kali (chứa `cloud-init/`, `check-node.sh`, `smb.cred`, `demo/`) |
| `ceph1` | node chạy các lệnh quản trị Ceph (node bootstrap) |
| ceph1 `192.168.122.11` · ceph2 `192.168.122.12` · ceph3 `192.168.122.13` · ceph4 `192.168.122.14` | IP cố định của từng node |
| `cephfs` | tên hệ thống file CephFS |
| `ceph1` `ceph2` | các máy chạy MDS (của CephFS) |
| `536870912` | giới hạn bộ nhớ đệm của MDS, đơn vị byte (= 512 MiB); đã đặt ở bước 3.6, bước này chỉ kiểm lại |
| `16` | số PG cố định của pool dữ liệu CephFS |
| `nhom7` | tên subvolume CephFS được chia sẻ qua SMB |
| `nhom7-smb` | tên cụm SMB (khái niệm của module `smb`) |
| `nhom7-share` | tên share SMB mà client nhìn thấy |
| `ceph2` | máy chạy Samba (gateway SMB), IP `192.168.122.12` |
| `nhom7user` | tên user đăng nhập share SMB (mật khẩu không ghi trong runbook) |
| `ec21` (k=`2`, m=`1`) | "công thức" erasure coding: 2 mảnh dữ liệu + 1 mảnh chẵn lẻ |
| `default.rgw.buckets.data` | pool chứa dữ liệu object của RGW (pool EC) |
| `32` | số PG cố định của pool dữ liệu RGW |
| `nhom7` | tên service RGW trong cephadm (daemon tên `rgw.nhom7…`) |
| `ceph1` | máy chạy RGW (gateway S3) |
| `80` | cổng mà RGW lắng nghe |
| `http://192.168.122.11` | địa chỉ S3 mà client gọi tới (= RGW trên ceph1) |
| `rbd` | pool chứa ổ đĩa RBD |
| `8` | số PG cố định của pool `rbd` |
| `kali-rbd` | user Ceph riêng của Kali (đầy đủ: `client.kali-rbd`) |
| `/mnt/rbd` | thư mục trên Kali để gắn ổ RBD |

**Thứ tự (D20, F1):** 4.1 CephFS → 4.2 **SMB + mốc kiểm F1** → 4.3 pool EC → 4.4 RGW → 4.5 RBD.
Lý do SMB đi trước: module `smb` của Tentacle còn "under active development"; phải biết sớm nó chạy được hay không để còn chốt lại D16.

**Ôn nhanh khái niệm**

| Khái niệm | Ý nghĩa ngắn |
|---|---|
| Pool, PG | Pool = vùng chứa logic có chính sách riêng (nhân bản ×3 hay EC). Mỗi object được băm vào một PG (placement group); CRUSH tính PG nằm trên những OSD nào. |
| Replicated ×3 / EC 2+1 | ×3: 3 bản sao, dùng được 1/3 dung lượng. EC k=2, m=1: chia dữ liệu thành 2 mảnh + 1 mảnh chẵn lẻ (giống RAID 5 trải trên 3 host), dùng được 2/3; mất 1 host vẫn đọc/ghi (min_size = 2) nhưng **hết dự phòng** (E1). |
| Autoscaler | Tự đổi số PG của pool. Nhóm **tắt** cho 3 pool chứa dữ liệu, đặt số PG cố định (E8): thấy rõ backfill khi thêm ceph4, số PG không tự đổi giữa buổi demo. |
| MDS | "Thủ thư" giữ metadata của CephFS (tên file, thư mục, quyền); dữ liệu file vẫn nằm ở OSD. |
| Subvolume | Thư mục được quản lý của CephFS (có quota, quyền riêng) — thứ được chia sẻ qua SMB. |
| Module `smb` | Module của MGR: nhận khai báo "cụm SMB + user + share", rồi nhờ cephadm chạy container Samba. Samba = **gateway** dịch SMB → CephFS. |
| RGW | RADOS Gateway: dịch S3/HTTP → RADOS (gateway object). |

Đầu phiên trên Kali: gõ `bash`, `set +H`, rồi `eval "$(ssh-agent -s)"; ssh-add` (nếu khóa SSH có passphrase) (README mục 4). Đầu phiên trên ceph1: `ssh ceph1`, rồi `sudo -i`, rồi `set +H`.

---

## 4.1 CephFS và 2 MDS (UC1; gotcha F2, F3, F4, E8)

```bash
# @ceph1 (root)
ceph config get mds mds_cache_memory_limit                  # 536870912 (đã đặt ở 3.6, trước khi có MDS)
ceph fs volume create cephfs "ceph1 ceph2"       # tạo FS + 2 pool + MDS ghim vào "ceph1 ceph2" [docs]
```

**Chú thích:**

- `ceph config get mds mds_cache_memory_limit` — kiểm lại giới hạn bộ nhớ đệm của MDS đã đặt ở bước 3.6.
- `ceph fs volume create cephfs "ceph1 ceph2"` — tạo hệ thống file CephFS tên `cephfs`: tự tạo 2 pool (metadata, data) và 2 MDS chạy trên ceph1, ceph2.

`ceph fs volume create <tên> [placement]`: tham số thứ hai là placement của MDS, viết dạng chuỗi, **phải để trong dấu nháy** vì có dấu cách. Lệnh tự tạo 2 pool `cephfs.cephfs.meta` và `cephfs.cephfs.data` [docs].

Chờ khoảng 1 phút cho 2 MDS lên, rồi cố định số PG của pool data (E8):

```bash
# @ceph1 (root)
ceph osd pool set cephfs.cephfs.data pg_autoscale_mode off
ceph osd pool set cephfs.cephfs.data pg_num 16
```

**Chú thích:**

- `ceph osd pool set … pg_autoscale_mode off` — tắt chế độ tự đổi số PG cho pool dữ liệu của CephFS.
- `ceph osd pool set … pg_num 16` — đặt cố định số PG của pool đó là 16.

**✅ Kiểm tra**

```bash
# @ceph1 (root)
ceph orch ls mds                       # PLACEMENT: ceph1;ceph2 — RUNNING 2/2
ceph fs status cephfs          # rank 0 "active" + 1 "standby"; 2 pool metadata/data
ceph osd pool get cephfs.cephfs.data pg_num     # pg_num: 16
ceph osd pool autoscale-status | grep -E 'POOL|cephfs'    # cephfs.cephfs.data: AUTOSCALE off
ceph health detail                     # HEALTH_OK, KHÔNG có MDS_INSUFFICIENT_STANDBY (F3)
```

**Chú thích:**

- `ceph orch ls mds` — xem service MDS: chạy ở máy nào, bao nhiêu bản đang chạy.
- `ceph fs status cephfs` — xem tình trạng CephFS: MDS nào active, MDS nào standby, các pool và dung lượng.
- `ceph osd pool get … pg_num` — xem số PG hiện tại của pool dữ liệu CephFS.
- `ceph osd pool autoscale-status | grep …` — xem chế độ tự đổi PG của các pool, chỉ giữ dòng tiêu đề và dòng của CephFS.
- `ceph health detail` — xem chi tiết sức khỏe cụm, kể cả các cảnh báo (nếu có).

**MDS active nên ở ceph2** (sơ đồ Deployment). Nếu `ceph fs status` thấy MDS active là `cephfs.ceph1.…`:

```bash
# @ceph1 (root)
ceph mds fail cephfs:0       # đánh rớt rank 0 → MDS standby (ceph2) lên active; MDS cũ quay lại làm standby [docs]
sleep 20; ceph fs status cephfs
```

**Chú thích:**

- `ceph mds fail cephfs:0` — buộc MDS đang active (vị trí số 0 của `cephfs`) nhường chỗ; MDS standby nhận làm active, MDS cũ quay lại làm standby.
- `sleep 20; ceph fs status …` — chờ 20 giây rồi xem lại MDS nào đang active.

Placement chỉ quyết định MDS chạy **trên host nào**, không quyết định MDS nào active; sau khi khởi động lại cụm có thể phải làm lại bước này (không ảnh hưởng UC5 vì chỉ tắt ceph3).

---

## 4.2 SMB bằng module `smb` (UC1; gotcha F1, F4) — **mốc kiểm F1**

### 4.2.1 Bật module và tạo subvolume để chia sẻ

```bash
# @ceph1 (root)
ceph mgr module enable smb
for i in $(seq 1 30); do ceph smb cluster ls >/dev/null 2>&1 && break; sleep 5; done   # chờ module sẵn sàng
ceph mgr module ls --format json | jq -r '.enabled_modules[]' | grep -x smb             # in ra: smb
ceph fs subvolume create cephfs nhom7 --mode=0777
ceph fs subvolume getpath cephfs nhom7       # /volumes/_nogroup/nhom7/<uuid>
```

**Chú thích:**

- `ceph mgr module enable smb` — bật module `smb` của MGR (phần của Ceph lo việc dựng share SMB).
- Vòng `for i in $(seq 1 30); do ceph smb cluster ls … && break; sleep 5; done` — thử lệnh của module tối đa 30 lần, mỗi lần cách 5 giây, tới khi module trả lời được.
- `ceph mgr module ls --format json | jq … | grep -x smb` — kiểm `smb` có trong danh sách module đã bật.
- `ceph fs subvolume create cephfs nhom7 --mode=0777` — tạo subvolume `nhom7` (một thư mục được Ceph quản lý) với quyền 777 để user SMB ghi được.
- `ceph fs subvolume getpath …` — in đường dẫn thật của subvolume bên trong CephFS.

<!-- -->

- `--mode=0777` cho thư mục gốc của subvolume: user SMB trong container Samba **không phải root**, nên subvolume mặc định (mode `755`, chủ là root) sẽ báo `NT_STATUS_ACCESS_DENIED` khi ghi. Bộ test QA chính thức của Ceph cho module `smb` cũng tạo subvolume với `--mode=0777`. Quyền truy cập share vẫn do Samba kiểm (phải đăng nhập user/mật khẩu).
- Tạo subvolume bằng lệnh của Ceph, **không** mount CephFS lên node nào (F5).

### 4.2.2 Khai báo cụm SMB + user + share (đẩy từ Kali, mật khẩu không nằm trên ceph1)

Dùng cách **khai báo (declarative)** `ceph smb apply -i -`: nội dung YAML đi qua stdin của SSH, nên mật khẩu không nằm trong lịch sử lệnh hay file nào trên ceph1. Mật khẩu chỉ lưu ở file `smb.cred` quyền `600` trên Kali (dùng cho `smbclient -A` ở bước 05).

```bash
# @kali
printf 'Mật khẩu SMB cho user %s (chỉ chữ và số, >= 8 ký tự): ' nhom7user; read -rs SMB_PW; echo
( umask 077; printf 'username = %s\npassword = %s\n' nhom7user "$SMB_PW" > ~/nhom7-lab/smb.cred )
ssh ceph1 sudo ceph smb apply -i - --password-filter-out=hidden <<EOF
- resource_type: ceph.smb.cluster
  cluster_id: nhom7-smb
  auth_mode: user
  user_group_settings:
    - {source_type: resource, ref: nhom7-smb-users}
  placement:
    hosts:
      - ceph2
  clustering: never
- resource_type: ceph.smb.usersgroups
  users_groups_id: nhom7-smb-users
  values:
    users:
      - {name: nhom7user, password: '${SMB_PW}'}
    groups: []
- resource_type: ceph.smb.share
  cluster_id: nhom7-smb
  share_id: nhom7-share
  cephfs:
    volume: cephfs
    subvolume: nhom7
    path: /
EOF
unset SMB_PW
ls -l ~/nhom7-lab/smb.cred            # -rw------- (600)
```

**Chú thích:**

- `printf …; read -rs SMB_PW; echo` — hỏi mật khẩu SMB, không hiện chữ khi gõ.
- `( umask 077; printf 'username = …\npassword = …\n' … > ~/nhom7-lab/smb.cred )` — ghi file `smb.cred` (user + mật khẩu cho `smbclient -A`); `umask 077` trong dấu ngoặc làm file mới chỉ chủ được đọc, và chỉ có tác dụng trong ngoặc.
- `ssh ceph1 sudo ceph smb apply -i - --password-filter-out=hidden <<EOF … EOF` — gửi khối YAML qua SSH cho lệnh `ceph smb apply` trên ceph1; `-i -` nghĩa là đọc khai báo từ đầu vào (khối YAML). Khai báo gồm: cụm SMB `nhom7-smb` chạy trên ceph2, user SMB, và share `nhom7-share` trỏ vào subvolume `nhom7`. `--password-filter-out=hidden` để kết quả in ra không lộ mật khẩu.
- `unset SMB_PW` — xóa biến chứa mật khẩu.
- `ls -l ~/nhom7-lab/smb.cred` — kiểm quyền file là `-rw-------` (chỉ chủ đọc/ghi).

| Trường | Ý nghĩa |
|---|---|
| `auth_mode: user` | Samba tự giữ danh sách user (standalone server), không nối Active Directory. |
| `placement.hosts: [ceph2]` | Ghim Samba vào ceph2 (F4). Samba chỉ nghe cổng 445 → mỗi host tối đa một Samba [docs]. |
| `clustering: never` | Không dùng CTDB (Samba clustered) — ngoài phạm vi; 1 instance. |
| `share_id` | Không đặt `name` riêng → tên client nhìn thấy = `nhom7-share` [docs]. |
| `cephfs.subvolume` + `path: /` | Đường dẫn tính từ gốc subvolume `nhom7` [docs]. |
| `--password-filter-out=hidden` | Output của lệnh thay mật khẩu bằng `*` [docs]. |

Kết quả mong đợi của lệnh `apply`: JSON có `"success": true` cho 3 tài nguyên. Module chỉ yêu cầu cephadm triển khai Samba **khi cụm SMB có ít nhất một share** [docs]; lúc này ceph2 bắt đầu kéo image `quay.io/samba.org/samba-server:ceph20-centos-amd64` (vài trăm MB). Làm tiếp **4.2.3** ngay (khối lệnh đó tự chờ).

> **Cách viết mệnh lệnh (imperative) tương đương** (tài liệu nhóm UC1-P3, UC1-P4), dùng khi không thích YAML. Mật khẩu nằm trên dòng lệnh: đặt **dấu cách ở đầu dòng** và kiểm `echo $HISTCONTROL` có `ignorespace` hoặc `ignoreboth` (nếu không: `export HISTCONTROL=ignoreboth` trước) để bash không ghi lệnh vào lịch sử:
> ```bash
> # @ceph1 (root)
>  ceph smb cluster create nhom7-smb user --define-user-pass="nhom7user%<mat-khau-smb>" --placement=ceph2 --clustering=never --password-filter-out=hidden
> ceph smb share create nhom7-smb nhom7-share cephfs / --subvolume=nhom7
> ```
>
> **Chú thích:**
>
> - `ceph smb cluster create …` — cách viết bằng lệnh (thay cho YAML) để tạo cụm SMB: tên cụm, kiểu xác thực `user`, user và mật khẩu, máy chạy Samba, không dùng clustering. Dấu cách ở đầu dòng giúp bash không lưu lệnh chứa mật khẩu vào lịch sử.
> - `ceph smb share create …` — tạo share `nhom7-share` trỏ vào gốc (`/`) của subvolume `nhom7`.

### 4.2.3 Vá lỗi `--ipc=shareable` của podman 3.4 (Ubuntu 22.04) — gotcha H13

**Vì sao cần?** cephadm khởi động container Samba chính với tùy chọn `--ipc=shareable`, để các container phụ (metrics, cephfs-proxy, configwatch) dùng chung vùng nhớ IPC với nó. Tùy chọn này **chỉ có từ podman 4.1**; Ubuntu 22.04 có podman **3.4.4**, nên Samba **chắc chắn** không chạy được nếu không vá: `ceph orch ls smb` mãi `RUNNING 0/1`, `ceph health detail` báo `CEPHADM_FAILED_DAEMON … smb.nhom7-smb.ceph2.… is in error state`, log trên ceph2 có `Error: unrecognized namespace mode shareable passed`. [mã nguồn `src/cephadm/cephadmlib/daemons/smb.py` nhánh `tentacle`; release notes podman 4.1.0] [đã gặp trên LAP-24 11/11]

**Cách vá:** bỏ `--ipc=shareable` khỏi file `unit.run` (script khởi động) mà cephadm sinh ra cho daemon Samba trên ceph2, rồi khởi động lại. Podman 3.4 vẫn cho các container phụ dùng chung IPC qua `--ipc=container:<tên>`; chính ghi chú trong mã nguồn cephadm viết "unsetting it works fine for podman" (bỏ đi vẫn chạy tốt với podman).

```bash
# @kali — chạy sau 4.2.2; chạy lại bao nhiêu lần cũng được
FSID=$(ssh ceph1 sudo ceph fsid)
until D=$(ssh ceph1 sudo ceph orch ps --daemon-type smb --format json 2>/dev/null | jq -r '.[0].daemon_name // empty'); [ -n "$D" ]; do
  echo "$(date +%T) chờ cephadm tạo daemon smb…"; sleep 15
done
echo "FSID=$FSID  daemon=$D"
ssh ceph2 sudo bash -s -- "$FSID" "$D" <<'EOF'
F=/var/lib/ceph/$1/$2/unit.run
until [ -f "$F" ]; do echo "chờ cephadm ghi $F…"; sleep 5; done
if podman --version | grep -qE ' (1|2|3)\.| 4\.0\.'; then
  if grep -q -- '--ipc=shareable' "$F"; then
    [ -f "$F.goc" ] || cp "$F" "$F.goc"
    sed -i 's/ --ipc=shareable//g' "$F"
    echo "Đã vá: bỏ --ipc=shareable khỏi $F"
  else
    echo "Đã vá từ trước (không còn --ipc=shareable)"
  fi
  systemctl reset-failed "ceph-$1*@$2*"
  systemctl restart "ceph-$1@$2.service"
  sleep 5
  systemctl restart "ceph-$1-sidecar@$2:*"
  sleep 5
else
  echo "$(podman --version): không cần vá"
fi
systemctl list-units --all --no-pager "ceph-$1*@$2*"
EOF
```

**Chú thích:**

- `FSID=$(ssh ceph1 sudo ceph fsid)` — lấy mã định danh (fsid) của cụm; cephadm đặt file của mọi daemon trong `/var/lib/ceph/<fsid>/`.
- Vòng `until D=$(ssh ceph1 sudo ceph orch ps --daemon-type smb --format json … | jq -r '.[0].daemon_name // empty'); [ -n "$D" ]; do … done` — cứ 15 giây hỏi cephadm tên daemon Samba (dạng `smb.nhom7-smb.ceph2.xxxxxx`), tới khi có tên thì dừng. `// empty`: chưa có daemon thì trả về chuỗi rỗng thay vì chữ `null`.
- `ssh ceph2 sudo bash -s -- "$FSID" "$D" <<'EOF' … EOF` — gửi đoạn script giữa hai dòng `EOF` sang ceph2 cho `bash` chạy bằng quyền root; `"$FSID"` và `"$D"` thành `$1`, `$2` trong script. `'EOF'` có nháy nên `$1`, `$F`… được giữ nguyên để ceph2 tự thay.
- `until [ -f "$F" ]; …` — chờ tới khi cephadm ghi xong file `unit.run` (lần đầu phải kéo xong image Samba).
- `podman --version | grep -qE ' (1|2|3)\.| 4\.0\.'` — chỉ vá khi podman cũ hơn 4.1 (1.x, 2.x, 3.x hoặc 4.0.x); podman mới thì in `không cần vá`.
- `[ -f "$F.goc" ] || cp "$F" "$F.goc"` — giữ bản gốc `unit.run.goc` (chỉ chép lần đầu) để so khi cần.
- `sed -i 's/ --ipc=shareable//g' "$F"` — xóa đúng chuỗi ` --ipc=shareable` trong file.
- `systemctl reset-failed "ceph-$1*@$2*"` — xóa trạng thái `failed` của mọi dịch vụ Samba (chính, init, sidecar). Cần bước này vì systemd đã dừng thử lại sau 5 lần hỏng (`Start request repeated too quickly`).
- `systemctl restart "ceph-$1@$2.service"` rồi `systemctl restart "ceph-$1-sidecar@$2:*"` — khởi động lại container Samba chính, chờ 5 giây, rồi các container phụ (chúng phải "bám" vào container chính đã chạy).
- `systemctl list-units --all --no-pager "ceph-$1*@$2*"` — in trạng thái các dịch vụ. Mong đợi: dịch vụ chính và 3 sidecar `loaded active running`, dịch vụ `-init@` `loaded active exited`.

<!-- -->

- Khóa SSH của bạn có passphrase thì mỗi lệnh `ssh` sẽ hỏi một lần. Chạy `eval "$(ssh-agent -s)"` rồi `ssh-add` trước để chỉ phải gõ passphrase một lần cho cả terminal.
- Bản vá **còn nguyên** khi khởi động lại VM và khi cephadm cấu hình lại daemon ("reconfig" không ghi lại `unit.run`, theo mã nguồn `deploy_daemon` của cephadm). Bản vá **mất** khi daemon được triển khai lại: `ceph orch redeploy smb.nhom7-smb`, `ceph orch daemon redeploy …`, nâng cấp Ceph, xóa rồi tạo lại cụm SMB, đổi placement. Khi đó chỉ cần chạy lại khối này. Sau mỗi lần `ceph smb apply`, kiểm `ceph orch ps --daemon-type smb`; thấy `error` thì chạy lại khối này.
- Node chạy Ubuntu 24.04 (podman 4.9.3) thì không cần bản vá này; xem D13 ở [07 – mục 5](07-operations-troubleshooting.md#5-khác-biệt-so-với-t7-tài-liệu-nhóm-và-việc-cần-cập-nhật).

### 4.2.4 Chờ Samba chạy và kiểm

```bash
# @ceph1 (root)
for i in $(seq 1 60); do ceph orch ps --daemon-type smb 2>/dev/null | grep -q running && break; sleep 10; done
ceph smb cluster ls                     # ["nhom7-smb"]
ceph smb share ls nhom7-smb        # ["nhom7-share"]
ceph orch ls smb                        # smb.nhom7-smb, PLACEMENT ceph2, RUNNING 1/1
ceph orch ps ceph2                # có smb.nhom7-smb.… running (cùng mon, mgr, mds, osd của ceph2)
```

**Chú thích:**

- Vòng `for i in $(seq 1 60); do ceph orch ps --daemon-type smb | grep -q running && break; sleep 10; done` — chờ tối đa 10 phút tới khi daemon Samba chạy (lần đầu phải tải image Samba).
- `ceph smb cluster ls`, `ceph smb share ls …` — liệt kê các cụm SMB và các share đã khai báo.
- `ceph orch ls smb` — xem service Samba chạy ở máy nào, bao nhiêu bản.
- `ceph orch ps ceph2` — liệt kê mọi daemon đang chạy trên ceph2.

<!-- -->

- `ceph orch ls` cập nhật chậm (cột `REFRESHED`): vừa xong vòng chờ mà vẫn thấy `RUNNING 0/1` thì tin `ceph orch ps --daemon-type smb` hơn (có dòng `running` là được).
- Vòng chờ hết 10 phút mà `ceph orch ps --daemon-type smb` không có dòng `running` (không có dòng nào, hoặc trạng thái `error`/`starting`): trước hết kiểm đã làm **4.2.3** (Ubuntu 22.04), rồi chẩn đoán theo [07 – mục 3.3](07-operations-troubleshooting.md#33-smb-module-smb-uc1) trước khi làm tiếp.

```bash
# @kali
ssh ceph2 "sudo podman ps --format '{{.Names}}  {{.Image}}' | grep -iE 'smb|samba|proxy'"   # Samba (+ metrics, + cephfs-proxy)
ssh ceph2 "sudo ss -tlnp | grep ':445 '"                                                      # có tiến trình nghe 445
smbclient -L //192.168.122.12 -A ~/nhom7-lab/smb.cred                                      # thấy nhom7-share (Disk)
```

**Chú thích:**

- `ssh ceph2 "sudo podman ps --format … | grep …"` — trên ceph2, liệt kê các container đang chạy (tên và image), chỉ giữ container liên quan tới Samba.
- `ssh ceph2 "sudo ss -tlnp | grep ':445 '"` — trên ceph2, kiểm có chương trình đang mở cổng TCP 445 (cổng của SMB).
- `smbclient -L //192.168.122.12 -A ~/nhom7-lab/smb.cred` — từ Kali, đăng nhập Samba bằng file `smb.cred` và liệt kê các share có trên máy đó.

**✅ Mốc kiểm F1 — ghi thử, đọc lại, so md5:**

```bash
# @kali
mkdir -p ~/nhom7-lab/demo && cd ~/nhom7-lab/demo
head -c 4M /dev/urandom > smb-test.bin
smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'put smb-test.bin; ls'
smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'get smb-test.bin smb-test-back.bin; del smb-test.bin'
md5sum smb-test.bin smb-test-back.bin      # 2 giá trị TRÙNG nhau
```

**Chú thích:**

- `mkdir -p ~/nhom7-lab/demo && cd ~/nhom7-lab/demo` — tạo và đi vào thư mục chứa file thử.
- `head -c 4M /dev/urandom > smb-test.bin` — tạo file thử 4 MB chứa dữ liệu ngẫu nhiên.
- `smbclient //192.168.122.12/nhom7-share -A … -c 'put smb-test.bin; ls'` — kết nối share `nhom7-share` trên ceph2, chạy 2 lệnh của smbclient: tải file lên (`put`) rồi liệt kê (`ls`).
- `smbclient … -c 'get smb-test.bin smb-test-back.bin; del smb-test.bin'` — tải file về với tên khác (`get`), rồi xóa file trên share (`del`).
- `md5sum smb-test.bin smb-test-back.bin` — tính mã md5 của 2 file; trùng nhau nghĩa là dữ liệu đi qua SMB rồi về lại không bị sai.

| Kết quả | Hành động |
|---|---|
| md5 trùng | **F1 đạt.** Ghi `[đã chạy dd/mm]` cho T7.14, T7.15, UC1-P2..P6 trong tài liệu nhóm. Đo RAM ceph2 (dưới đây). |
| `NT_STATUS_ACCESS_DENIED` khi `put` | Quyền subvolume — xem [07 – SMB](07-operations-troubleshooting.md#33-smb-module-smb-uc1). |
| `NT_STATUS_LOGON_FAILURE` | Sai user/mật khẩu trong `smb.cred` so với lúc `apply`. |
| `Connection refused` / không thấy share | Samba chưa chạy — `ceph orch ps --daemon-type smb`, `ceph health detail`, log ở [07](07-operations-troubleshooting.md#33-smb-module-smb-uc1). |
| Không sửa được trong ngày (mốc kiểm 1, 07/11) | Chốt lại D16 với phương án thay của F1 (CephFS qua NFS bằng module `nfs`, hoặc mount CephFS thẳng trên Kali). |

Đo RAM cho D11 (Samba, cephfs-proxy, MDS active trên ceph2):

```bash
# @ceph1 (root)
ceph orch ps ceph2 --refresh >/dev/null; sleep 60
ceph orch ps ceph2 --format json | jq -r '.[] | "\(.daemon_name)\t\(if .memory_usage then "\(.memory_usage / 1048576 | floor) MiB" else "chưa có số liệu" end)"'
```

**Chú thích:**

- `ceph orch ps ceph2 --refresh >/dev/null; sleep 60` — bắt cephadm quét lại ceph2 (kể cả RAM từng container), chờ 1 phút cho xong.
- `ceph orch ps ceph2 --format json | jq -r '…'` — lấy danh sách daemon trên ceph2 dạng JSON, in tên từng daemon kèm RAM đang dùng (đổi byte ra MiB). cephadm chưa đo được thì in `chưa có số liệu` (không in `0 MiB` gây hiểu nhầm).

<!-- -->

- **Ubuntu 22.04 (podman 3.4) + Samba: ceph2 luôn ra `chưa có số liệu`.** cephadm đo RAM bằng **một** lệnh `podman stats` cho cả host; trên ceph2 lệnh này lỗi `could not find any cgroup in "/proc/…/cgroup"` (podman 3.4 không xử lý được container phụ của Samba dùng chung PID namespace), nên mất số của mọi daemon trên ceph2 (cột `MEM USE` của `ceph orch ps` là `-`). Chỉ mất số liệu hiển thị, các daemon vẫn chạy bình thường. Đo bằng systemd ở khối dưới. [đã gặp trên LAP-24 17/11; mã nguồn `cephadmlib/container_engines.py`]

```bash
# @kali
ssh ceph2 free -h
ssh ceph2 'for u in $(systemctl list-units --plain --no-legend "ceph-*@*.service" | awk "{print \$1}"); do printf "%-45s %s\n" "${u#*@}" "$(systemctl show -p MemoryCurrent --value "$u" | numfmt --to=iec 2>/dev/null)"; done'
```

**Chú thích:**

- `ssh ceph2 free -h` — xem RAM của cả VM ceph2 (cột `available` là phần còn dùng được).
- `ssh … 'for u in $(systemctl list-units … "ceph-*@*.service" | awk …); do printf … "${u#*@}" "$(systemctl show -p MemoryCurrent --value "$u" | numfmt --to=iec …)"; done'` — trên node: liệt kê mọi dịch vụ systemd của Ceph (`ceph-<fsid>@osd.1.service`, `ceph-<fsid>-sidecar@smb.…:proxy.service`…), rồi với từng dịch vụ hỏi systemd RAM đang dùng (`MemoryCurrent`, đơn vị byte) và đổi sang dạng dễ đọc (`numfmt --to=iec`: `127M`, `1.2G`). `${u#*@}` bỏ phần `ceph-<fsid>…@` ở đầu tên cho gọn. systemd tự đếm RAM theo cgroup của từng dịch vụ nên cách này **không cần `podman stats`**.
- RAM của Samba = cộng các dòng có `smb.nhom7-smb…` (container chính và các sidecar `:proxy`, `:smbmetrics`, `:configwatch`).

Số đo lúc này là lúc **rảnh**; số dùng cho D11 là số đo ở 5.9 sau khi chạy đủ UC1–UC6.

---

## 4.3 Pool EC 2+1 cho dữ liệu RGW — tạo **trước** RGW (gotcha E2, E3, E8)

```bash
# @ceph1 (root)
ceph osd erasure-code-profile set ec21 k=2 m=1 crush-failure-domain=host
ceph osd erasure-code-profile get ec21
ceph osd pool create default.rgw.buckets.data 32 32 erasure ec21 --autoscale-mode=off
ceph osd pool application enable default.rgw.buckets.data rgw
```

**Chú thích:**

- `ceph osd erasure-code-profile set ec21 k=2 m=1 crush-failure-domain=host` — tạo "công thức" erasure coding tên `ec21`: chia dữ liệu thành 2 mảnh + 1 mảnh chẵn lẻ, mỗi mảnh đặt ở một host khác nhau.
- `ceph osd erasure-code-profile get ec21` — in lại công thức vừa tạo.
- `ceph osd pool create default.rgw.buckets.data 32 32 erasure ec21 --autoscale-mode=off` — tạo pool dữ liệu của RGW kiểu erasure theo công thức `ec21`, 32 PG cố định, tắt tự đổi PG.
- `ceph osd pool application enable default.rgw.buckets.data rgw` — đánh dấu pool này dành cho RGW (Ceph cảnh báo nếu pool chưa gắn ứng dụng).

<!-- -->

- Tạo trước RGW: nếu RGW chạy trước, nó tự tạo `default.rgw.buckets.data` kiểu **replicated**, và loại pool không đổi được sau khi tạo (E3).
- Chỉ **data pool** dùng EC; index/metadata của RGW cần omap nên phải replicated (E2) — RGW tự tạo các pool đó.

**✅ Kiểm tra**

```bash
# @ceph1 (root)
ceph osd pool ls detail | grep "'default.rgw.buckets.data'"    # erasure profile ec21 size 3 min_size 2 ... pg_num 32 ... autoscale_mode off
ceph osd pool get default.rgw.buckets.data min_size          # min_size: 2   (E1: m=1 → min_size = k)
ceph osd erasure-code-profile get ec21 | grep -E '^(k|m|crush-failure-domain)='   # k=2 m=1 crush-failure-domain=host
ceph -s                                               # HEALTH_OK, mọi PG active+clean
```

**Chú thích:**

- `ceph osd pool ls detail | grep …` — xem chi tiết pool EC: kiểu, size, min_size, số PG, chế độ autoscale.
- `ceph osd pool get … min_size` — xem số mảnh tối thiểu để pool còn đọc/ghi được.
- `ceph osd erasure-code-profile get … | grep …` — chỉ in 3 dòng k, m, failure domain của công thức.
- `ceph -s` — xem sức khỏe cụm.

---

## 4.4 RGW trên ceph1, cổng 80

```bash
# @ceph1 (root)
ceph orch apply rgw nhom7 --placement="1 ceph1" --port=80
for i in $(seq 1 30); do ceph orch ps --daemon-type rgw 2>/dev/null | grep -q running && break; sleep 10; done
```

**Chú thích:**

- `ceph orch apply rgw nhom7 --placement="1 ceph1" --port=80` — yêu cầu chạy 1 RGW (cổng S3) trên ceph1, nghe cổng 80.
- Vòng `for i …; do ceph orch ps --daemon-type rgw | grep -q running && break; sleep 10; done` — chờ tới khi RGW chạy.

<!-- -->

- `--placement="1 ceph1"`: 1 instance, ghim vào ceph1. Khi chốt D10 (2 RGW) thì dùng `"2 ceph1 ceph2"`.
- Không chỉ định realm/zone → RGW dùng zone `default`, data pool mặc định đúng là `default.rgw.buckets.data` vừa tạo.

**✅ Kiểm tra**

```bash
# @ceph1 (root)
ceph orch ls rgw                                       # rgw.nhom7, PORTS ?:80, PLACEMENT ceph1;count:1, RUNNING 1/1
radosgw-admin zone get --rgw-zone=default \
  | jq -r '.placement_pools[] | select(.key=="default-placement") | .val.storage_classes.STANDARD.data_pool'   # default.rgw.buckets.data
ceph osd pool ls detail | awk '/^pool/ {print $3, $4}'  # CHỈ default.rgw.buckets.data là erasure; còn lại replicated
curl -s -o /dev/null -w '%{http_code}\n' http://192.168.122.11   # 200 (danh sách bucket rỗng của user ẩn danh)
```

**Chú thích:**

- `ceph orch ls rgw` — xem service RGW: cổng, vị trí, số bản đang chạy.
- `radosgw-admin zone get --rgw-zone=default | jq -r '…'` — in cấu hình vùng (zone) mặc định của RGW, chỉ lấy tên pool dùng chứa dữ liệu object.
- `ceph osd pool ls detail | awk '/^pool/ {print $3, $4}'` — in tên và kiểu (replicated / erasure) của mọi pool.
- `curl -s -o /dev/null -w '%{http_code}\n' http://192.168.122.11` — gửi một yêu cầu HTTP tới RGW, chỉ in mã trả về (200 = RGW đang trả lời).

```bash
# @kali
curl -s http://192.168.122.11 | head -c 200; echo     # <?xml ...><ListAllMyBucketsResult ...><Owner><ID>anonymous</ID>...
```

**Chú thích:**

- `curl -s http://192.168.122.11 | head -c 200; echo` — xem 200 ký tự đầu của câu trả lời XML từ RGW (danh sách bucket của người dùng ẩn danh).

Dashboard: trang **Object Gateway** tự được cấu hình khi RGW do cephadm triển khai [docs].

---

## 4.5 RBD: pool, user riêng cho Kali, cấu hình client trên Kali (UC2; gotcha K1, K4, E8)

```bash
# @ceph1 (root)
ceph osd pool create rbd 8 8 replicated --autoscale-mode=off
rbd pool init rbd
ceph auth get-or-create client.kali-rbd \
  mon 'profile rbd' osd "profile rbd pool=rbd" mgr "profile rbd pool=rbd" >/dev/null
ceph auth get client.kali-rbd | grep caps          # chỉ in quyền, KHÔNG in key
```

**Chú thích:**

- `ceph osd pool create rbd 8 8 replicated --autoscale-mode=off` — tạo pool `rbd` kiểu nhân bản (3 bản sao), 8 PG cố định, tắt tự đổi PG.
- `rbd pool init rbd` — chuẩn bị pool để chứa ổ đĩa RBD.
- `ceph auth get-or-create client.kali-rbd mon '…' osd '…' mgr '…' >/dev/null` — tạo user Ceph `client.kali-rbd` chỉ có quyền dùng RBD trên pool `rbd`; `>/dev/null` để không in khóa bí mật ra màn hình.
- `ceph auth get client.kali-rbd | grep caps` — xem quyền (caps) của user, không in khóa.

<!-- -->

- `client.kali-rbd` chỉ có quyền `profile rbd` trên pool `rbd` (K1, least privilege — nối sang chủ đề UC4). **Không** chép keyring `client.admin` sang Kali.
- `>/dev/null` ở `get-or-create`: lệnh này in cả key ra màn hình.

Cấu hình client trên Kali (lấy `ceph.conf` tối giản và keyring qua SSH, không hiện key):

```bash
# @kali
sudo mkdir -p -m 755 /etc/ceph
ssh ceph1 sudo ceph config generate-minimal-conf | sudo tee /etc/ceph/ceph.conf >/dev/null
ssh ceph1 sudo ceph auth get client.kali-rbd | sudo tee /etc/ceph/ceph.client.kali-rbd.keyring >/dev/null
sudo chmod 600 /etc/ceph/ceph.client.kali-rbd.keyring
sudo chmod 644 /etc/ceph/ceph.conf
sudo mkdir -p /mnt/rbd
```

**Chú thích:**

- `sudo mkdir -p -m 755 /etc/ceph` — tạo thư mục cấu hình Ceph trên Kali.
- `ssh … sudo ceph config generate-minimal-conf | sudo tee /etc/ceph/ceph.conf >/dev/null` — trên ceph1 sinh file `ceph.conf` tối giản (mã cụm + địa chỉ 3 MON), chuyển về Kali và ghi vào `/etc/ceph/ceph.conf`.
- `ssh … sudo ceph auth get client.kali-rbd | sudo tee …keyring >/dev/null` — lấy keyring (khóa) của `client.kali-rbd` từ ceph1 và ghi vào Kali, không in ra màn hình.
- `sudo chmod 600 …keyring`, `sudo chmod 644 /etc/ceph/ceph.conf` — keyring chỉ root đọc được; `ceph.conf` ai cũng đọc được.
- `sudo mkdir -p /mnt/rbd` — tạo thư mục `/mnt/rbd` để gắn ổ RBD ở UC2.

**✅ Kiểm tra**

```bash
# @ceph1 (root)
ceph osd pool ls detail | grep "'rbd'"           # replicated size 3 min_size 2 ... pg_num 8 ... autoscale_mode off ... application rbd
```

**Chú thích:**

- `ceph osd pool ls detail | grep "'rbd'"` — xem chi tiết pool `rbd`: kiểu, số bản sao, số PG, ứng dụng `rbd`.

```bash
# @kali
cat /etc/ceph/ceph.conf                                  # [global] fsid = ... ; mon_host = [v2:192.168.122.11:3300/0,v1:...] ... đủ 3 MON
sudo ls -l /etc/ceph/                                    # keyring: -rw------- root
sudo rbd ls --id kali-rbd                           # chạy được, chưa có image (output trống)
sudo ceph osd pool create thu-quyen 8 --id kali-rbd # PHẢI bị từ chối: Error EACCES: access denied (K1)
```

**Chú thích:**

- `cat /etc/ceph/ceph.conf` — xem nội dung `ceph.conf` trên Kali.
- `sudo ls -l /etc/ceph/` — xem quyền các file trong `/etc/ceph`.
- `sudo rbd ls --id kali-rbd` — dùng user `kali-rbd` liệt kê ổ RBD trong pool `rbd`; chạy được là Kali đã nối được cụm.
- `sudo ceph osd pool create thu-quyen 8 --id kali-rbd` — cố tình làm việc vượt quyền (tạo pool) bằng user `kali-rbd`; bị từ chối là đúng, chứng minh user này chỉ có quyền tối thiểu.

`ceph.conf` liệt kê đủ 3 MON → Kali vẫn nối được cụm khi 1 MON tắt (T5.6).

---

## ✅ Kết thúc bước 04

```bash
# @ceph1 (root)
ceph -s
ceph orch ls
ceph df
```

**Chú thích:**

- `ceph -s` — tóm tắt tình trạng cụm.
- `ceph orch ls` — liệt kê mọi service và vị trí đặt của chúng.
- `ceph df` — xem dung lượng thô của cụm và dung lượng từng pool.

| Kiểm | Đạt khi |
|---|---|
| `ceph -s` | `HEALTH_OK`; `mds: 1/1 daemons up, 1 standby`; `rgw: 1 daemon active`; mọi PG `active+clean` |
| `ceph orch ls` | crash `*`, mds `ceph1;ceph2`, mgr `ceph1;ceph2`, mon `ceph1;ceph2;ceph3`, osd `<unmanaged>`, rgw `ceph1;count:1`, smb `ceph2` |
| SMB (F1) | `smbclient` ghi/đọc, md5 trùng |
| RGW | `curl http://192.168.122.11` → 200 |
| RBD | `sudo rbd ls --id kali-rbd` chạy; tạo pool bằng `kali-rbd` bị `EACCES` |

> **Phát hiện cần ghi lại** (cập nhật sơ đồ Deployment T5.5 và D11): danh sách container trên ceph2 (`podman ps`), có `cephfs-proxy`/`samba-metrics` hay không, RAM từng daemon (`ceph orch ps`), và số pool thực tế (`ceph osd pool ls`).

Tiếp theo: [05 – Client trên Kali và nghiệm thu UC1–UC6 →](05-clients-use-cases.md)
