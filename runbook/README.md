# Runbook · Ceph Unified Storage Lab (block · file · object) trên một laptop

> **NT132 · Đề tài 2 (Project 2) – Building up Storage Services and Storage Gateway** · **Nhóm 7** (UIT)
> Phiên bản runbook: **v1.2.1 · 10/11/2026** (v1.2.1: cấu hình `virsh` → `qemu:///system` dời lên bước 1.0, trước lệnh `virsh` đầu tiên; v1.2: bỏ file tham số `lab.env`, giá trị ghi thẳng trong mọi lệnh, bảng giá trị ở đầu mỗi bước; v1.1: "Chú thích" dưới mỗi khối lệnh, mục 1.2.1 dọn lab cũ) · Ceph **Tentacle 20.2.5** · Ubuntu Server **22.04 LTS** · KVM/libvirt trên Kali Linux

> **English summary.** A step-by-step, copy-paste runbook to build a 4-node **Ceph Tentacle (20.2.5)** lab on a single
> laptop (KVM/libvirt, NAT network) that serves **block (RBD)**, **file (CephFS shared over SMB by the Ceph `smb`
> mgr module)** and **object (RGW, S3 API)** from one cluster, including IAM, erasure coding 2+1, node failure,
> scale-out (adding a 4th node), quotas and rate limits. Site-specific values (names, IPs, paths, sizes) are written
> directly into every command for the authors' machine (`LAP-24`, 24 GB RAM); each step starts with a table of the
> values it uses, and README §5 lists them all with a find-and-replace guide for other machines. Commands were checked against the Ceph
> `tentacle` branch docs and source code; see the *verification status* note below before using it in production.

---

## Mục lục

| Bước | Tài liệu | Nội dung | Chạy ở đâu | Thời gian (ước lượng) |
|---|---|---|---|---|
| 0 | **README.md** (file này) | Kiến trúc, tương thích phiên bản, quy ước, bảng giá trị của lab | Kali | 15 phút |
| 1 | [01-host-setup.md](01-host-setup.md) | Kiểm phần cứng, `/data`, KVM/libvirt, mạng, IP cố định, NTP, SSH | Kali | 30–45 phút |
| 2 | [02-vm-provisioning.md](02-vm-provisioning.md) | Ubuntu cloud image + cloud-init, tạo 4 VM, snapshot `s0-os-ready` | Kali | 30–45 phút |
| 3 | [03-ceph-bootstrap.md](03-ceph-bootstrap.md) | cephadm 20.2.5, bootstrap, dashboard, thêm host, ghim MON/MGR, 3 OSD | ceph1 | 45–60 phút |
| 4 | [04-storage-services.md](04-storage-services.md) | CephFS + MDS → **SMB (module `smb`)** → pool EC 2+1 → RGW → pool RBD | ceph1, Kali | 60–90 phút |
| 5 | [05-clients-use-cases.md](05-clients-use-cases.md) | Client trên Kali (smbclient, rbd, aws cli, rclone, boto3) + chuẩn bị và nghiệm thu UC1–UC6 | Kali, ceph1 | 60–90 phút |
| 6 | [06-scale-out-node.md](06-scale-out-node.md) | Chuẩn bị `ceph4` để thêm lúc **không có Internet**; tập "thêm node" và "node chết" (UC5) | ceph4, ceph1, Kali | 45–60 phút |
| 7 | [07-operations-troubleshooting.md](07-operations-troubleshooting.md) | Tắt/bật cụm, snapshot, dọn dẹp, xử lý sự cố, khác biệt so với T7 của tài liệu nhóm | Kali, ceph1 | — |
| 8 | [08-lab-may-16gb.md](08-lab-may-16gb.md) | **Bản rút gọn, đọc riêng:** dựng lại lab 3 VM trên máy Kali 16 GB, mọi lệnh chạy từ một terminal Kali, giải thích từng lệnh, chạy lại các UC (thêm 21/12) | Kali | 5–7 giờ |

**Thứ tự bắt buộc:** 0 → 1 → 2 → 3 → 4 → 5 → 6. Trong bước 4, **SMB làm ngay sau CephFS, trước RGW** (quyết định D20, gotcha F1: module `smb` còn "under active development", phải biết sớm nó chạy được hay không).

---

## 1. Phạm vi và những gì runbook này KHÔNG làm

**Làm:** một cụm Ceph duy nhất phục vụ cả 3 kiểu lưu trữ (unified storage), đúng thiết kế đã CHỐT của nhóm (D15–D20, file `docs/cu/ngu-canh-ai-cu.md`):

| Kiểu | Thành phần Ceph | "Gateway" (dịch giao thức) | Client trên Kali | Use case |
|---|---|---|---|---|
| File | CephFS (`cephfs`) + 2 MDS | **Samba** do module `smb` triển khai (SMB2/3 → CephFS) | `smbclient` | UC1 |
| Block | RBD (pool `rbd`) | Không có gateway: `krbd` trong kernel Kali nói thẳng với MON/OSD | `rbd device map` | UC2 |
| Object | RGW (S3 API, IAM API) | **RGW** (S3/HTTP → RADOS) | aws cli, rclone, boto3, curl | UC3–UC6 |

**Không làm** (và lý do — trả lời luôn câu hỏi "tương thích MinIO / TrueNAS"):

| Thành phần | Trạng thái | Lý do |
|---|---|---|
| **TrueNAS** (NAS, ZFS, Cloud Sync) | **Bỏ** — D15, CHỐT 28/10 (thầy xác nhận) | Ceph tự cung cấp phần NAS (CephFS + SMB). Slide `.pptx` trong repo là bản cũ còn TrueNAS. |
| **MinIO gateway** | **Bỏ** — D1, CHỐT 12/10 | MinIO gỡ chế độ gateway từ `RELEASE.2022-10-29T06-21-33Z`; bản cộng đồng ngừng bảo trì, kho GitHub đã archive (04/2026). Không còn gì để "tương thích". |
| Monitoring stack (Prometheus, Grafana…) | Bỏ — D19 | Giữ RAM cho host. Dashboard của MGR vẫn dùng được. |
| Phương án B (1 VM all-in-one) | Không dựng — D20 | Dự phòng là snapshot + video. |
| Gỡ node có kế hoạch (drain), SMB clustered (CTDB), iSCSI/NVMe-oF, multisite | Ngoài phạm vi | Xem T1.2 tài liệu nhóm. |

> **Nếu thầy yêu cầu lại TrueNAS hoặc MinIO** thì đó là thay đổi thiết kế (D15/D1), không phải bước bổ sung của runbook này.

---

## 2. Kiến trúc mục tiêu

```
                         Laptop LAP-24 (Kali Linux, KVM/libvirt, 24 GB RAM, i5-12450H 12 luồng)
 ┌──────────────────────────────────────────────────────────────────────────────────────────────┐
 │ Host Kali 192.168.122.1  (client: smbclient · rbd/krbd · aws cli · rclone · boto3 · browser)  │
 │  └─ chrony = máy chủ giờ cho mạng lab        /data (ext4) = file qcow2 của 4 VM               │
 │                                 virbr0 · NAT 192.168.122.0/24                                 │
 │   ┌──────────────┬──────────────────┬──────────────┬──────────────────────────────┐            │
 │   ceph1 .11      ceph2 .12          ceph3 .13      ceph4 .14 (thêm ở UC5)                    │
 │   5 GB · 2 vCPU  4.5 GB · 2 vCPU    3.5 GB · 2 vCPU 3 GB · 2 vCPU                            │
 │   MON            MON                MON            —                                          │
 │   MGR (active)   MGR (standby)      —              —                                          │
 │   OSD.0 /dev/vdb OSD.1 /dev/vdb     OSD.2 /dev/vdb OSD.3 /dev/vdb                             │
 │   RGW :80        Samba :445         —              —                                          │
 │   MDS (standby)  MDS (active)       —              —                                          │
 │   dashboard:8443 cephfs-proxy*      —              —                                          │
 └──────────────────────────────────────────────────────────────────────────────────────────────┘
   * cephfs-proxy: container phụ cephadm tự đặt cạnh Samba khi share dùng provider mặc định (docs Tentacle).
   Mọi daemon chạy trong container podman do cephadm quản lý; mỗi VM có 2 ổ: vda (OS 20 GB) + vdb (OSD 15 GB).
```

| Pool | Loại | `pg_num` | Dùng cho |
|---|---|---|---|
| `default.rgw.buckets.data` | **EC 2+1** (profile `ec21`, failure-domain host), autoscaler **off** | 32 | Dữ liệu object (UC3–UC6) |
| Các pool RGW khác (`.rgw.root`, `default.rgw.*`) | replicated ×3, autoscaler on | tự động | Index, metadata RGW |
| `cephfs.cephfs.meta` / `cephfs.cephfs.data` | replicated ×3; data: autoscaler **off** | tự động / 16 | CephFS (UC1) |
| `rbd` | replicated ×3, autoscaler **off** | 8 | Image `nhom7-disk` (UC2) |
| `.mgr`, `.smb` (nếu module tạo) | replicated ×3 | tự động | Nội bộ |

Sơ đồ kiến trúc (vẽ lại 16/12): thư mục [`diagrams/`](../diagrams/); file giải thích từng sơ đồ: [`docs/kien-truc/`](../docs/kien-truc/).

---

## 3. Ma trận phiên bản và tương thích

> Nhãn: **[docs]** = đối chiếu tài liệu/mã nguồn Ceph nhánh `tentacle` (đọc 06/11/2026 qua GitHub) · **[đã chạy dd/mm]** = nhóm đã chạy · **[?]** = chưa kiểm chứng, runbook có bước kiểm.

| Thành phần | Phiên bản dùng | Vì sao / điều kiện tương thích | Nhãn |
|---|---|---|---|
| Host | Kali rolling, kernel 7.1.5 | Kernel ≥ 7.0 mới map được RBD với key CephX kiểu `aes256k` (K4) | [đã chạy 04/11] |
| Hypervisor | QEMU/KVM + libvirt (kho Kali), `virt-install` ≥ 4.0 | Cần `--osinfo`, `--cloud-init` | [docs virt-install] |
| OS các node | **Ubuntu Server 22.04 LTS** (cloud image) | Bảng OS của Tentacle: Ubuntu 22.04 hạng **A** + **container host H**. Release notes 20.2.5 thêm Ubuntu 24.04, nhưng 22.04 nằm trong bảng thử nghiệm từ 20.2.0 → chọn 22.04 (D13 vẫn ĐỀ XUẤT, xem bước 7) | [docs] |
| Container runtime | Podman 3.4.4 (kho Ubuntu 22.04) | Docs cephadm: "no known issues with Podman 3.0 or greater with Ceph Quincy and later". **Ngoại lệ:** service `smb` của cephadm khởi động Samba với `--ipc=shareable`, cần **podman ≥ 4.1** → phải vá ở bước 4.2.3 (gotcha H13) | [docs] [mã nguồn] [đã gặp 11/11] |
| CPU của VM | `--cpu host-passthrough` | Image Ceph/Samba dựng trên EL9 (cần **x86-64-v2**); biến thể Rocky 10 và Ceph 21 cần **x86-64-v3**. i5-12450H có AVX2 → đạt v3. CPU ảo mặc định có thể thiếu → daemon chết vì SIGILL | [docs mã nguồn] [?: base image chính xác của tag `v20.2.5`] |
| Ceph | **20.2.5 Tentacle**, image `quay.io/ceph/ceph:v20.2.5` | D4: ≥ 20.2.4 để có bản vá CVE-2025-30156 (key `aes256k`) | [docs] |
| cephadm | Bản standalone 20.2.5 (`download.ceph.com/rpm-20.2.5/el9/noarch/cephadm`) | Không dùng `apt install cephadm` của Ubuntu (ra Ceph 17) — gotcha H8 | [docs] |
| `ceph-common` trên ceph1 | 20.2.5 từ `download.ceph.com/debian-20.2.5` (`cephadm add-repo --version`) | Cùng bản với cụm; có `ceph`, `rbd`, `rados`, `radosgw-admin` | [docs mã nguồn] |
| Samba | `quay.io/samba.org/samba-server:ceph20-centos-amd64` (+ `samba-metrics`) | Ảnh mặc định của cephadm Tentacle; chỉ SMB2/SMB3 | [docs mã nguồn] |
| `ceph-common` trên Kali | 20.2.4+ds-2 (kho Kali) | Cùng dòng Tentacle, hỗ trợ `aes256k` | [đã chạy 04/11] + [?: client 20.2.4 ↔ cụm 20.2.5] |
| Client S3 | aws cli (kho Kali), rclone, `python3-boto3` | aws cli/boto3 mới bật checksum mặc định → đặt `when_required` (S1) | [docs AWS SDK] |

---

## 4. Quy ước đọc runbook

1. **Mỗi khối lệnh bắt đầu bằng dòng chú thích chỉ chỗ chạy:**
   - `# @kali` — terminal trên host Kali, user thường (dùng `sudo` khi cần), **trong bash**.
   - `# @ceph1 (root)` — đã `ssh ceph1` rồi `sudo -i`.
   - `# @cephN` — trên node khác, user `labadmin`.
   - **Ngay dưới mỗi khối lệnh có phần "Chú thích:"** giải thích từng lệnh bằng lời đơn giản: lệnh đó làm gì, các tùy chọn quan trọng nghĩa là gì. Đọc chú thích **trước khi** chạy. Dòng trong khối lệnh bắt đầu bằng `#` là ghi chú, không chạy.
2. **Mở terminal mới trên Kali là gõ ngay 3 lệnh này** (trên ceph1: `sudo -i` rồi `set +H`):
   ```bash
   # @kali — đầu MỖI cửa sổ / tab terminal
   bash                                   # chuyển sang bash (Kali mặc định là zsh)
   set +H                                 # tắt tính năng biến dấu ! thành "lệnh cũ"
   eval "$(ssh-agent -s)"; ssh-add        # chỉ cần nếu khóa SSH có passphrase: gõ passphrase 1 lần cho cả terminal
   ```

   **Chú thích:**

   - `bash` — mở chương trình bash ngay trong cửa sổ terminal đang dùng; từ đây các lệnh bạn gõ do bash đọc và chạy (gõ `exit` để quay về zsh).
   - `set +H` — tắt tính năng "history expansion" của bash, để dấu `!` trong lệnh được giữ nguyên, không bị đổi thành lệnh cũ.
   - `eval "$(ssh-agent -s)"` — chạy *ssh-agent*, chương trình giữ khóa SSH đã mở khóa trong RAM, và ghi địa chỉ của nó vào terminal này (in ra `Agent pid …`). `ssh-add` — nạp khóa `~/.ssh/id_ed25519` vào agent; khóa có passphrase thì hỏi passphrase **một lần**, từ đó mọi lệnh `ssh` trong terminal này không hỏi nữa.

   | Lệnh | Làm gì (nói đơn giản) | Bỏ qua thì chuyện gì xảy ra |
   |---|---|---|
   | `bash` | *Shell* là chương trình đọc lệnh bạn gõ rồi chạy nó. Kali mặc định dùng shell **zsh**, các VM Ubuntu dùng **bash**; hai shell hiểu một số câu lệnh **khác nhau**. Runbook viết theo bash để một cách viết chạy được ở cả Kali lẫn VM. | Một số lệnh có thể lỗi trong zsh: dòng ghi chú `# …` khi dán vào zsh có thể báo `command not found: #` (nếu zsh không bật `interactivecomments`); mẫu như `/data/iso/*.iso` không khớp file nào thì zsh báo `no matches found` và **không chạy** cả lệnh (bash thì vẫn chạy). |
   | `eval "$(ssh-agent -s)"; ssh-add` | Khóa SSH có passphrase thì mỗi lần `ssh` lại hỏi passphrase. Agent giữ khóa đã mở để `ssh` dùng lại. Khóa do bước 1.7 tạo **không** có passphrase: `ssh-add` nạp ngay, không hỏi (chạy cũng không sao). Trước bước 1.7 chưa có khóa thì `ssh-add` không nạp được gì: bỏ qua. | Mỗi lệnh `ssh` hỏi passphrase; tệ hơn, các vòng chờ dùng `ssh -o BatchMode=yes` (2.9, 6.1, khối BẬT ở 07) **chờ mãi**, vì `BatchMode=yes` cấm SSH hỏi passphrase nên SSH luôn thất bại. |
   | `set +H` | bash có tính năng *history expansion*: dấu `!` trong lệnh được hiểu là "lấy lại lệnh cũ" (`!!` = lệnh vừa chạy, `!123` = lệnh số 123 trong lịch sử). `set +H` tắt tính năng này cho terminal hiện tại. | Lệnh có dấu `!` (mật khẩu, chuỗi `#!`, câu "Xong!") bị hiểu sai: `echo "Mat khau la Abc!123"` → `bash: !123: event not found`, lệnh **không chạy**. |

   - Cả 3 lệnh **chỉ có tác dụng trong cửa sổ terminal đang mở**. Mở tab mới, đăng nhập lại, hoặc gõ `exit` (thoát bash về zsh) là mất → gõ lại.
   - Biết mình đang ở shell nào: `ps -p $$ -o comm=` → `bash` hay `zsh`.
   - Có thể đổi hẳn shell mặc định của Kali sang bash (`chsh -s /bin/bash`, đăng nhập lại), nhưng runbook chọn cách gõ `bash` mỗi lần để không thay đổi cấu hình máy.
3. **Kiểm tra sau mỗi công đoạn:** khối **✅ Kiểm tra** ghi lệnh và **kết quả mong đợi**. Chưa đạt thì **không** sang bước sau; xem [07 – Xử lý sự cố](07-operations-troubleshooting.md#3-xử-lý-sự-cố).
4. **Bí mật không bao giờ nằm trong lệnh, tài liệu hay lịch sử shell.** Mật khẩu được hỏi bằng `read -rs`; key S3 đi thẳng từ `radosgw-admin` vào `~/.aws/credentials` mà không in ra màn hình. Không dán keyring, key, mật khẩu vào chat AI.
5. **Idempotent khi có thể:** chạy lại một khối lệnh không làm hỏng trạng thái: hoặc lệnh có kiểm "đã có chưa" trước khi tạo, hoặc lệnh tự báo lỗi kiểu "đã tồn tại" mà không thay đổi gì (phần Chú thích ghi rõ lỗi nào bỏ qua được).
6. Mã tham chiếu `Dx`, `Qx`, gotcha `F/S/R/E/H/M/K/N…`, `UCx-Pn/Dn` khớp với `docs/cu/ngu-canh-ai-cu.md` và `docs/tai-lieu-nhom.md`.

---

## 5. Giá trị của lab (ghi thẳng trong lệnh)

Từ v1.2, runbook **không dùng file tham số**: mọi lệnh đã ghi sẵn giá trị thật (tên máy, IP, đường dẫn, tên bucket…), nên đọc lệnh là biết nó làm gì với cái gì, chép–dán là chạy, không phải `source` gì trước. Đầu mỗi bước 01–07 có bảng **"Giá trị dùng trong bước này"**; mục này gom tất cả lại. Giá trị là của máy **LAP-24** (Kali, 24 GB RAM, mạng libvirt `default` = `192.168.122.0/24`).

### 5.1 Bảng tổng

**Host Kali, mạng, thư mục**

| Giá trị | Ý nghĩa | Dùng ở bước |
|---|---|---|
| `~/nhom7-lab` | thư mục làm việc của lab trên Kali (chứa `cloud-init/`, `check-node.sh`, `smb.cred`, `demo/`) | 01, 02, 04, 05, 06 |
| `qemu:///system` | libvirt **của hệ thống** (nơi chứa các VM của lab): `virsh` nối tới nhờ file `~/.config/libvirt/libvirt.conf` (bước 1.0), `virt-install` ghi rõ bằng `--connect` | 01, 02 |
| `default` | tên mạng ảo libvirt mà các VM cắm vào | 01, 02, 07 |
| `192.168.122.0/24` | dải địa chỉ IP của mạng lab | 01 |
| `192.168.122.1` | IP của host Kali trong mạng lab (cổng ra Internet, máy chủ giờ cho các VM) | 02 |
| `/data` | phân vùng chứa toàn bộ ổ đĩa ảo | 01, 07 |
| `/data/libvirt/images` | thư mục chứa file ổ đĩa (qcow2) của các VM | 01, 02, 07 |
| `/data/libvirt/base` | thư mục chứa image Ubuntu gốc tải về | 02, 07 |
| `data-pool` | tên storage pool của libvirt, trỏ tới `/data/libvirt/images` | 01, 02 |

**Máy ảo**

| Giá trị | Ý nghĩa | Dùng ở bước |
|---|---|---|
| `ceph1` `ceph2` `ceph3` `ceph4` | tên 4 node (cũng là hostname của VM) | 01, 02, 06, 07 |
| `ceph1` `ceph2` `ceph3` | 3 node dựng cụm Ceph ban đầu | 02, 03, 05, 06, 07 |
| `ceph4` | node thêm vào cụm ở UC5 (scale-out) | 06 |
| `ceph1` | node chạy các lệnh quản trị Ceph (node bootstrap) | 02, 03, 04, 05, 06, 07 |
| ceph1 `192.168.122.11` · ceph2 `192.168.122.12` · ceph3 `192.168.122.13` · ceph4 `192.168.122.14` | IP cố định của từng node | 01, 02, 03, 04, 05, 06, 07 |
| ceph1 `52:54:00:ce:00:11` · ceph2 `…:12` · ceph3 `…:13` · ceph4 `…:14` | địa chỉ MAC của từng VM (gắn với IP cố định ở bước 1.4) | 01, 02, 07 |
| ceph1 `5120` · ceph2 `4608` · ceph3 `3584` · ceph4 `3072` | RAM của từng VM, đơn vị MiB (ĐỀ XUẤT, chờ đo — D11) | 02 |
| `2` | số vCPU (nhân CPU ảo) của mỗi VM | 02 |
| `20` | dung lượng ổ hệ điều hành (vda) của mỗi VM, đơn vị GB | 02 |
| `15` | dung lượng ổ dữ liệu Ceph (vdb) của mỗi VM, đơn vị GB | 02 |
| `2147483648` | dung lượng swap trong mỗi VM, đơn vị byte (= 2 GiB) | 02 |
| `labadmin` | tên user đăng nhập trên mọi VM | 01, 02 |
| `Asia/Ho_Chi_Minh` | múi giờ đặt cho các VM | 02 |
| `ubuntu22.04` | tên hệ điều hành báo cho `virt-install` (`--osinfo`) | 02 |
| `https://cloud-images.ubuntu.com/releases/jammy/release` | địa chỉ trang tải cloud image Ubuntu 22.04 | 02 |
| `ubuntu-22.04-server-cloudimg-amd64.img` | tên file cloud image Ubuntu | 02, 07 |

**Ceph lõi**

| Giá trị | Ý nghĩa | Dùng ở bước |
|---|---|---|
| `20.2.5` | phiên bản Ceph được cài (D4) | 03 |
| `quay.io/ceph/ceph:v20.2.5` | image container Ceph mà mọi daemon chạy | 03 |
| `/dev/vdb` | ổ đĩa trong mỗi VM dùng làm OSD | 03, 06 |
| `2147483648` | mức RAM mục tiêu cho mỗi OSD, đơn vị byte (= 2 GiB) | 03 |
| `ceph1` `ceph2` `ceph3` | các máy chạy MON | 03 |
| `ceph1` `ceph2` | các máy chạy MGR | 03 |

**File: CephFS + SMB (UC1)**

| Giá trị | Ý nghĩa | Dùng ở bước |
|---|---|---|
| `cephfs` | tên hệ thống file CephFS | 04, 05, 07 |
| `ceph1` `ceph2` | các máy chạy MDS (của CephFS) | 04 |
| `536870912` | giới hạn bộ nhớ đệm của MDS, đơn vị byte (= 512 MiB) | 03, 04 |
| `16` | số PG cố định của pool dữ liệu CephFS | 04 |
| `nhom7` | tên subvolume CephFS được chia sẻ qua SMB | 04, 07 |
| `nhom7-smb` | tên cụm SMB (khái niệm của module `smb`) | 04, 07 |
| `nhom7-share` | tên share SMB mà client nhìn thấy | 04, 05, 07 |
| `ceph2` | máy chạy Samba (gateway SMB), IP `192.168.122.12` | 04, 05, 07 |
| `nhom7user` | tên user đăng nhập share SMB (mật khẩu không ghi trong runbook) | 04 |

**Object: RGW, S3 (UC3–UC6)**

| Giá trị | Ý nghĩa | Dùng ở bước |
|---|---|---|
| `ec21` (k=`2`, m=`1`) | "công thức" erasure coding: 2 mảnh dữ liệu + 1 mảnh chẵn lẻ | 04 |
| `default.rgw.buckets.data` | pool chứa dữ liệu object của RGW (pool EC) | 04, 05, 06 |
| `32` | số PG cố định của pool dữ liệu RGW | 04 |
| `nhom7` | tên service RGW trong cephadm (daemon tên `rgw.nhom7…`) | 04, 05 |
| `ceph1` | máy chạy RGW (gateway S3) | 04 |
| `80` | cổng mà RGW lắng nghe | 04 |
| `http://192.168.122.11` | địa chỉ S3 mà client gọi tới (= RGW trên ceph1) | 04, 05 |
| `us-east-1` | region khai báo cho client S3 | 05 |
| `nhom7-data` | bucket chính dùng cho UC3–UC6 | 05, 06 |

**Block: RBD (UC2)**

| Giá trị | Ý nghĩa | Dùng ở bước |
|---|---|---|
| `rbd` | pool chứa ổ đĩa RBD | 04, 05 |
| `8` | số PG cố định của pool `rbd` | 04 |
| `nhom7-disk` | tên ổ đĩa RBD cấp cho Kali (UC2) | 05 |
| `1024` | dung lượng ổ RBD, đơn vị MB (= 1 GiB) | 05 |
| `kali-rbd` | user Ceph riêng của Kali (đầy đủ: `client.kali-rbd`) | 04, 05, 07 |
| `/mnt/rbd` | thư mục trên Kali để gắn ổ RBD | 04, 05, 07 |

Trong lệnh chỉ còn vài **biến tạm** mà lệnh tự tạo lúc chạy, vì không biết trước giá trị: mật khẩu đã băm `VM_PW_HASH`, khóa SSH `SSH_PUB` / `CEPH_PUB`, mật khẩu SMB `SMB_PW`, tên thiết bị RBD `DEV` (thường là `/dev/rbd0`), tên image Ceph theo digest `IMG`, presigned URL `URL`… Phần Chú thích của từng khối lệnh giải thích các biến này.

### 5.2 Đổi giá trị (khi cần)

| Tình huống | Chuỗi cần tìm | Sửa ở bước |
|---|---|---|
| Đổi RAM VM sau khi đo (D11) | `--memory 5120` (ceph1), `--memory 4608`, `--memory 3584`, `--memory 3072` | 02 (4 lệnh `virt-install` và bảng đầu bước). VM đã tạo rồi thì đổi khi VM tắt: `virsh setmaxmem <vm> <MiB>M --config` rồi `virsh setmem <vm> <MiB>M --config` |
| Lùi bản Ceph 20.2.5 → 20.2.4 (D4) | `20.2.5` | 03 (và các bảng giá trị). Bước 06 kéo image theo digest của cụm nên tự đúng |
| Một IP `.11–.14` bị máy khác dùng | ví dụ `192.168.122.13` | mọi file 01–07 — làm **trước** bước 1.4 |
| Mạng libvirt không phải `192.168.122.0/24` | `192.168.122.` | mọi file 01–07 — làm **trước** bước 1.4 |
| Đổi tên user đăng nhập VM | `labadmin` | 01 (cấu hình SSH), 02 (cloud-init) — làm **trước** bước 1.7 |
| Phân vùng chứa VM không phải `/data` | `/data` | 01, 02, 07 |

Cách tìm–thay an toàn:

1. **Xem trước** mọi chỗ có chuỗi, ví dụ `grep -rn '20\.2\.5' runbook/` (trong mẫu tìm, `\.` là dấu chấm thật).
2. **Thay bằng VS Code:** mở thư mục repo, bấm `Ctrl+Shift+H` (Replace in Files), ô *files to include* gõ `runbook`, gõ chuỗi cũ và chuỗi mới, xem lại từng chỗ rồi bấm *Replace All*. Hoặc bằng lệnh, ví dụ `sed -i 's/20\.2\.5/20.2.4/g' runbook/*.md`, rồi chạy lại bước 1 để kiểm.
3. Chỉ thay hàng loạt các giá trị **dài và duy nhất** (IP, số phiên bản, đường dẫn). Giá trị ngắn như `2`, `80`, `ceph1` xuất hiện với nhiều nghĩa khác nhau → sửa tay từng chỗ theo bảng trên.

> **Dùng runbook cho máy khác (mã nguồn mở):** đổi các giá trị trong bảng 5.1 cho hợp máy của bạn bằng cách tìm–thay ở trên, **trước khi** bắt đầu bước 01.

### 5.3 Thư mục làm việc `~/nhom7-lab` trên Kali

`~` là thư mục home của user Kali đang gõ lệnh (ví dụ `/home/<user-Kali>`). Thư mục tạo ở bước 1.0:

| Đường dẫn | Tạo ở bước | Chứa gì |
|---|---|---|
| `~/nhom7-lab/cloud-init/` | 2.4 | cấu hình cloud-init (`user-data`, `meta-data`) của 4 VM |
| `~/nhom7-lab/check-node.sh` | 2.9 | script kiểm node |
| `~/nhom7-lab/smb.cred` | 4.2.2 | user + **mật khẩu** SMB (quyền 600) — bí mật |
| `~/nhom7-lab/demo/` | 4.2.4, 5.0 | file mẫu cho UC1–UC6, `presign.py`, `policy-ro.json` |

Thư mục này **không** nằm trong repo git. `.gitignore` của repo vẫn chặn `smb.cred` phòng khi lỡ chép vào repo.

---

## 6. Checklist tổng (đánh dấu khi xong)

- [ ] **01** Host: VT-x, `/data` ext4 trong fstab và còn trống ≥ 60 GB, libvirt chạy, mạng `default` active, 4 DHCP reservation, chrony phát giờ cho `192.168.122.0/24`, khóa SSH
- [ ] **02** 4 VM Ubuntu 22.04 tự tắt sau cloud-init; không còn ổ cloud-init; snapshot `s0-os-ready`; ceph1–ceph3 SSH được, giờ lấy từ `192.168.122.1`, CPU đạt x86-64-v3
- [ ] **03** `ceph versions` toàn 20.2.5; key `aes256k`; dashboard mở được; 3 host, 3 MON (ceph1–3), 2 MGR (ceph1, ceph2), 3 OSD up/in; `HEALTH_OK`
- [ ] **04** CephFS 1 active + 1 standby; **Samba trên ceph2, `smbclient -L` thấy share** (mốc kiểm F1); pool EC 32 PG `min_size 2`; RGW trả HTTP 200 ở cổng 80; pool `rbd` + user `client.kali-rbd`
- [ ] **05** UC1–UC6 nghiệm thu đạt; đo RAM (`free -h`, `ceph orch ps`) và ghi vào D11
- [ ] **06** ceph4 có image Ceph đúng digest + khóa SSH của cụm; tập thêm node lúc ngắt Internet; đo thời gian backfill; revert về 3 node
- [ ] **07** Snapshot `truoc-demo` (cả 4 VM tắt, ceph4 chưa vào cụm); quy trình tắt/bật đã tập

---

## 7. Trạng thái kiểm chứng của runbook (đọc trước khi dùng)

| Phần | Đã kiểm thế nào (ngoài LAP-24) | Còn phải chạy trên LAP-24 |
|---|---|---|
| Lệnh Ceph (cephadm, `ceph orch`, `ceph fs`, `ceph smb`, `radosgw-admin`, `rbd`) | 06/11: đối chiếu docs + mã nguồn nhánh `tentacle` (chữ ký lệnh trong `MonCommands.h`, module `orchestrator`, `smb`, `cephadm`); khai báo `smb` theo mẫu test QA chính thức `qa/suites/orch/cephadm/smb` | **Toàn bộ** (không có KVM để dựng cụm Ceph thật) |
| cloud-init (bước 02) | 06/11: `cloud-init schema` hợp lệ; **boot thật** Ubuntu 22.04 cloud image (QEMU) với user-data sinh từ runbook: hostname, `/etc/hosts`, swap 2 GB, đủ gói (podman 3.4.4, catatonit…), chrony trỏ về host, VM tự tắt, cloud-init tự vô hiệu, `errors: []`. 10/11 (v1.2): sinh lại từ khối lệnh mới → giống hệt bản 06/11 trừ dòng ghi chú đầu file; `cloud-init schema` hợp lệ cả 4 node | Boot trên KVM của Kali, lấy giờ từ `192.168.122.1` |
| `virt-install` (bước 02) | 10/11 (v1.2): chạy nguyên văn 4 lệnh mới (chỉ đổi sang driver `test:///default --print-xml` và thư mục ổ đĩa thử) với virt-install 4.1: đúng RAM 5120/4608/3584/3072 MiB, 2 vCPU, MAC `…:11`–`…:14`, `host-passthrough`, 2 ổ virtio, mạng `default`; đường dẫn cloud-init tương đối (`ceph1/user-data`…) đọc đúng | Chạy với `qemu:///system` |
| Client S3 (bước 05) | 06/11: aws cli 1.46, boto3 1.43, rclone 1.60 chạy các khối lệnh UC3–UC6 với S3 giả lập (moto). 10/11 (v1.2): chạy lại 5.0–5.2 + UC3 (profile/endpoint, path-style, rclone, presigned URL → `200`, ETag multipart `-13`, versioning) | Quota, rate limit, AccessDenied thật (S3 giả lập không thực thi) |
| Bỏ `lab.env` (v1.2) | 10/11: chạy **mọi** khối lệnh 01–07 của bản v1.1 (có `lab.env`) và bản v1.2 với lệnh giả lập, ghi lại từng lệnh + tham số + dữ liệu đưa vào: **03–07 giống hệt**; 01, 02 chỉ khác ở chỗ cố ý đổi (thêm 1.0: thư mục lab + `libvirt.conf`; bỏ kiểm "đã có chưa" trước `net-update`/`virt-install`; bỏ 2.10). Bảng "Giá trị dùng trong bước này" đối chiếu tự động với lệnh trong từng file | — |
| Bản vá Samba cho podman 3.4 (4.2.3, H13) | 11/11: nguyên nhân lấy từ log thật trên LAP-24 (`unrecognized namespace mode shareable`), đối chiếu mã nguồn cephadm `tentacle` và release notes podman 4.1; khối vá chạy thử với `unit.run` mẫu, `systemctl`/`podman` giả lập (vá đúng 1 chỗ, chạy lại không vá trùng, bỏ qua khi podman ≥ 4.1) | Chạy thật trên ceph2 rồi làm mốc kiểm F1 |
| Mọi khối lệnh bash | `bash -n` + `shellcheck` (141 khối; 1 cảnh báo SC2087 ở 4.2.2 là có chủ ý: `$SMB_PW` phải được thay trên Kali); 65 link nội bộ + anchor đều đúng | — |

- Khi nhóm chạy xong một bước, đổi nhãn trong tài liệu nhóm (T6, T7) thành `[đã chạy dd/mm]`. Các điểm còn **[?]** đều có bước kiểm ngay trong runbook.
- Danh sách khác biệt so với T7 của tài liệu nhóm: [07 – mục 5](07-operations-troubleshooting.md#5-khác-biệt-so-với-t7-tài-liệu-nhóm-và-việc-cần-cập-nhật).

## 8. Tài liệu tham khảo chính

- cephadm install / host / OSD / MON / RGW / SMB service: <https://docs.ceph.com/en/tentacle/cephadm/>
- Module `smb` (File System Shares Over SMB): <https://docs.ceph.com/en/tentacle/mgr/smb/>
- CephFS volumes & subvolumes: <https://docs.ceph.com/en/tentacle/cephfs/fs-volumes/>
- Pools, erasure code: <https://docs.ceph.com/en/tentacle/rados/operations/pools/> · <https://docs.ceph.com/en/tentacle/rados/operations/erasure-code/>
- RGW admin (quota, rate limit), accounts: <https://docs.ceph.com/en/tentacle/radosgw/admin/> · <https://docs.ceph.com/en/tentacle/radosgw/account/>
- CephX `aes256k`, CVE-2025-30156: <https://docs.ceph.com/en/tentacle/rados/configuration/auth-config-ref/>
- Tentacle release notes (20.2.5): <https://docs.ceph.com/en/latest/releases/tentacle/>
- OS recommendations: <https://docs.ceph.com/en/tentacle/start/os-recommendations/>
- cloud-init: <https://cloudinit.readthedocs.io/> · virt-install(1): <https://github.com/virt-manager/virt-manager/blob/main/man/virt-install.rst>

## Đóng góp và giấy phép

- Báo lỗi / đề xuất: mở issue, ghi rõ bước (ví dụ `04 – 4.2.3`), lệnh đã chạy, output lỗi (**xóa key, mật khẩu trước khi dán**).
- Repo **chưa có file LICENSE**. Trước khi công khai, nhóm chọn giấy phép (gợi ý cho tài liệu: CC BY 4.0). Ceph, Samba, Ubuntu là thương hiệu của chủ sở hữu tương ứng.
