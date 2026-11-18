# 01 · Chuẩn bị host Kali: KVM/libvirt, mạng, IP cố định, NTP, SSH

[← README](README.md) · Tiếp: [02 – Tạo VM →](02-vm-provisioning.md)

> **Mục tiêu:** host Kali sẵn sàng chạy 4 VM: có KVM, libvirt, mạng NAT `192.168.122.0/24` với IP cố định theo MAC,
> host làm máy chủ giờ cho mạng lab, khóa SSH để vào VM, và các client (SMB, RBD, S3) cài sẵn khi còn Internet.
> **Chạy ở:** host Kali. **Thời gian:** 30–45 phút.

**Giá trị dùng trong bước này** — đã ghi thẳng trong các lệnh bên dưới. Bảng tổng và cách đổi giá trị: [README mục 5](README.md#5-giá-trị-của-lab-ghi-thẳng-trong-lệnh).

| Giá trị | Ý nghĩa |
|---|---|
| `~/nhom7-lab` | thư mục làm việc của lab trên Kali (tạo ở 1.0; chứa `cloud-init/`, `check-node.sh`, `smb.cred`, `demo/`) |
| `qemu:///system` | libvirt **của hệ thống** (nơi chứa các VM của lab): `virsh` nối tới nhờ file `~/.config/libvirt/libvirt.conf` (bước 1.0), `virt-install` ghi rõ bằng `--connect` |
| `default` | tên mạng ảo libvirt mà các VM cắm vào |
| `192.168.122.0/24` | dải địa chỉ IP của mạng lab |
| `/data` | phân vùng chứa toàn bộ ổ đĩa ảo |
| `/data/libvirt/images` | thư mục chứa file ổ đĩa (qcow2) của các VM |
| `data-pool` | tên storage pool của libvirt, trỏ tới `/data/libvirt/images` |
| `ceph1` `ceph2` `ceph3` `ceph4` | tên 4 node (cũng là hostname của VM) |
| ceph1 `192.168.122.11` · ceph2 `192.168.122.12` · ceph3 `192.168.122.13` · ceph4 `192.168.122.14` | IP cố định của từng node |
| ceph1 `52:54:00:ce:00:11` · ceph2 `…:12` · ceph3 `…:13` · ceph4 `…:14` | địa chỉ MAC của từng VM (gắn với IP cố định ở bước 1.4) |
| `labadmin` | tên user đăng nhập trên mọi VM |

**Ôn nhanh khái niệm**

| Khái niệm | Ý nghĩa ngắn |
|---|---|
| KVM | Module trong kernel Linux biến CPU có VT-x thành hypervisor; QEMU dùng nó để chạy VM gần tốc độ thật. |
| libvirt / `virsh` | Lớp quản lý VM, mạng ảo, ổ ảo. `qemu:///system` = các VM của hệ thống (khác `qemu:///session` của riêng user — gotcha H6). |
| Mạng `default` của libvirt | Bridge `virbr0` + dnsmasq (DHCP, DNS) + NAT ra Internet qua host. Host là `.1`. |
| DHCP reservation | dnsmasq luôn cấp cùng một IP cho cùng một địa chỉ MAC → IP của VM không đổi (gotcha H5). |
| chrony | Dịch vụ đồng bộ giờ (NTP). Ceph MON báo lỗi khi giờ các node lệch > 0,05 s; S3 từ chối request lệch > 15 phút (S7). |

Đầu phiên: mở terminal, gõ `bash` , `set +H`, rồi `eval "$(ssh-agent -s)"; ssh-add` (nếu khóa SSH có passphrase) (README mục 4).

---

## 1.0 Thư mục làm việc và chọn libvirt hệ thống cho `virsh` (một lần, trước mọi lệnh `virsh`)

```bash
# @kali
mkdir -p ~/nhom7-lab
mkdir -p ~/.config/libvirt
echo 'uri_default = "qemu:///system"' > ~/.config/libvirt/libvirt.conf
```

**Chú thích:**

- `mkdir -p ~/nhom7-lab` — tạo thư mục `nhom7-lab` trong thư mục home của bạn (`~`); các file của lab trên Kali (cấu hình cloud-init, script kiểm node, file mật khẩu SMB, file demo) sẽ nằm ở đây. `-p`: không báo lỗi nếu thư mục đã có.
- `mkdir -p ~/.config/libvirt` và `echo 'uri_default = "qemu:///system"' > ~/.config/libvirt/libvirt.conf` — tạo file cấu hình libvirt của **user bạn**, đặt mặc định cho `virsh` (và virt-manager) nối vào libvirt **của hệ thống** `qemu:///system`, nơi có mạng `default` và các VM của lab. Không có file này, `virsh` chạy không `sudo` sẽ nối vào `qemu:///session` (libvirt riêng của user, gần như trống): `virsh list --all` **không thấy VM nào**, `virsh net-dumpxml default` báo `Network not found` (gotcha H6). Làm một lần là đủ, có tác dụng với mọi terminal (cả bash lẫn zsh). Máy chưa cài libvirt thì file này chỉ nằm chờ, không sao.

---

## 1.1 Kiểm phần cứng (LAP-24 đã kiểm 04/11; chạy lại để chắc)

```bash
# @kali
lscpu | grep -E 'Model name|^CPU\(s\)|Virtualization'
grep -Ec '(vmx|svm)' /proc/cpuinfo                       # > 0 = có VT-x/AMD-V
/lib64/ld-linux-x86-64.so.2 --help | grep -E 'x86-64-v[234]'   # mức tập lệnh CPU host hỗ trợ
free -h
```

**Chú thích:**

- `lscpu | grep -E '…'` — `lscpu` in thông tin CPU; dấu `|` chuyển kết quả sang `grep`, `grep` chỉ giữ dòng tên CPU, số luồng và kiểu hỗ trợ ảo hóa.
- `grep -Ec '(vmx|svm)' /proc/cpuinfo` — đếm số dòng có cờ `vmx` (Intel VT-x) hoặc `svm` (AMD-V) trong thông tin CPU; lớn hơn 0 là CPU chạy được máy ảo.
- `/lib64/ld-linux-x86-64.so.2 --help | grep …` — hỏi trình nạp thư viện của Linux xem CPU đạt "mức tập lệnh" x86-64 nào (v2, v3…); image Ceph cần ít nhất v2.
- `free -h` — xem RAM tổng / đang dùng / còn trống; `-h` hiển thị dạng dễ đọc (GiB, MiB).

**✅ Kiểm tra** — mong đợi trên LAP-24: `Model name: 12th Gen Intel(R) Core(TM) i5-12450H`, `CPU(s): 12`, `Virtualization: VT-x`; số đếm `vmx` > 0; dòng `x86-64-v3 (supported, searched)`; `Mem: total` khoảng 23 GiB.
Không có VT-x → bật *Intel Virtualization Technology* trong BIOS. Không có `x86-64-v2 (supported…)` → CPU quá cũ cho image Ceph 20.x.

---

## 1.2 Phân vùng `/data` (gotcha H1, H2; Q5, Q10)

```bash
# @kali
df -hT /data                         # Type = ext4
findmnt /data                        # có dòng = đang mount
grep -E '[[:space:]]/data[[:space:]]' /etc/fstab   # có dòng = tự mount khi khởi động
sudo du -sh /data/* 2>/dev/null      # xem đang có gì
virsh list --all; virsh pool-list --all   # VM / storage pool cũ (nếu có)
```

**Chú thích:**

- `df -hT /data` — xem dung lượng phân vùng chứa `/data` và kiểu filesystem (cột Type).
- `findmnt /data` — kiểm `/data` có đang được gắn (mount) vào hệ thống không; có dòng kết quả là đang mount.
- `grep … /etc/fstab` — tìm `/data` trong `/etc/fstab` (file liệt kê các phân vùng tự gắn khi khởi động máy).
- `sudo du -sh /data/*` — đo mỗi thư mục/file trong `/data` chiếm bao nhiêu chỗ; `2>/dev/null` giấu thông báo lỗi.
- `virsh list --all; virsh pool-list --all` — liệt kê mọi VM (cả VM đang tắt) và mọi storage pool mà libvirt đang biết; dấu `;` để chạy 2 lệnh liền nhau.

**✅ Kiểm tra:** `ext4`, có trong fstab, **còn trống ≥ 70 GB** (cụm dùng thật khoảng 25–40 GB + snapshot; giữ `/data` < 80% — H2).

Nếu `/data` chưa có trong fstab: `sudo blkid` lấy UUID, thêm dòng `UUID=<uuid> /data ext4 defaults 0 2` vào `/etc/fstab`, `sudo mount -a`, rồi khởi động lại một lần để chắc.

Đã từng thử dựng VM trên `/data` (Q10 — nhóm coi `/data` trống khi dựng lab)? → làm **1.2.1** trước khi đi tiếp.

### 1.2.1 Dọn lab cũ (chỉ khi từng thử dựng VM trước đây)

**Vì sao phải dọn?** Đồ cũ chiếm chỗ `/data`, và nếu **trùng tên/IP** với lab mới thì các bước sau hỏng một cách khó hiểu:

| Đồ cũ còn sót | Hậu quả nếu không dọn |
|---|---|
| VM tên `ceph1`… | Bước 2.5 báo `Guest name 'ceph1' is already in use` → VM mới không được tạo |
| File `cephN-os.qcow2`, `cephN-osd.qcow2` trong `/data/libvirt/images` | Bước 2.3 bỏ qua, VM mới dùng nhầm ổ cũ |
| DHCP reservation `.11–.14` gắn với MAC cũ | Bước 1.4 báo lỗi trùng; VM mới không nhận đúng IP |
| Lease DHCP của MAC cũ trên `.11–.14` | dnsmasq không cấp IP đã đặt trước cho VM mới tới khi lease cũ hết hạn |
| Khóa SSH cũ của `ceph1`… trong `~/.ssh/known_hosts` | `ssh` báo `REMOTE HOST IDENTIFICATION HAS CHANGED` và từ chối kết nối |
| Dòng `ceph1`… tự thêm trong `/etc/hosts` | Tên trỏ sai IP |

Mở terminal bằng `bash` (README mục 4) và **làm bước 1.0 trước**: `virsh uri` phải in `qemu:///system`. Nếu in `qemu:///session` thì các lệnh dưới sẽ không thấy VM cũ và báo `Network not found: no network with matching name 'default'`. Nếu `virsh` báo lỗi quyền (`Permission denied`: chưa vào nhóm `libvirt` — bước 1.3), thêm `sudo` trước `virsh`.

**A. Xem có gì (chưa xóa gì cả)**

```bash
# @kali
virsh list --all
for vm in $(virsh list --all --name); do
  echo "== $vm"
  virsh domblklist "$vm" --details | awk 'NR>2 && NF {print "   " $2 "\t" $3 "\t" $4}'
  virsh snapshot-list "$vm" --name 2>/dev/null | sed '/^$/d; s/^/   snapshot: /'
done
virsh pool-list --all --details
sudo du -sh /data/* /data/libvirt/* 2>/dev/null
```

**Chú thích:**

- `virsh list --all` — liệt kê mọi VM, cả VM đang tắt.
- Vòng `for vm in $(virsh list --all --name); do … done` — lặp qua từng tên VM: `virsh domblklist --details` in các ổ của VM (loại `disk` hay `cdrom`, tên ổ, đường dẫn file), `awk` bỏ 2 dòng tiêu đề; `virsh snapshot-list --name` in tên các snapshot của VM.
- `virsh pool-list --all --details` — liệt kê các storage pool (thư mục libvirt quản lý ổ ảo) kèm trạng thái, dung lượng.
- `sudo du -sh /data/* /data/libvirt/*` — xem từng thư mục trong `/data` và `/data/libvirt` chiếm bao nhiêu chỗ.

Ghi lại tên các VM **cũ của lab Ceph** cần xóa (có thể cả VM `truenas` của thiết kế cũ). **Không** xóa VM của môn khác hay của Project 1.

**B. Xóa VM cũ cùng ổ đĩa của chính nó** (không hoàn tác được)

```bash
# @kali — SỬA dòng dưới cho đúng tên VM cũ đã thấy ở bước A
OLD_VMS="ceph1 ceph2 ceph3"
for vm in $OLD_VMS; do
  echo "===== $vm"
  FILES=$(virsh domblklist "$vm" --details | awk '$2=="disk" {print $4}')
  TARGETS=$(virsh domblklist "$vm" --details | awk '$2=="disk" {print $3}' | paste -sd,)
  virsh destroy "$vm" 2>/dev/null
  virsh undefine "$vm" --managed-save --snapshots-metadata --nvram ${TARGETS:+--storage "$TARGETS"}
  for f in $FILES; do sudo test -e "$f" && echo "   CÒN file (xóa tay ở bước C): $f"; done
done
virsh list --all
```

**Chú thích:**

- `OLD_VMS="…"` — ghi danh sách tên VM cũ cần xóa vào một biến; **phải sửa** cho đúng tên đã thấy ở bước A.
- `FILES=$(… awk '$2=="disk" {print $4}')` — lấy đường dẫn file của các ổ đĩa thật (bỏ qua ổ cdrom/ISO) để kiểm lại sau khi xóa.
- `TARGETS=$(… | paste -sd,)` — lấy tên các ổ đĩa (vda, vdb…) rồi nối bằng dấu phẩy, thành `vda,vdb`.
- `virsh destroy "$vm"` — tắt ngay VM (như rút điện) nếu nó đang chạy; VM đã tắt thì lệnh báo lỗi, `2>/dev/null` giấu lỗi đó.
- `virsh undefine "$vm" … --storage "$TARGETS"` — xóa VM khỏi libvirt: `--managed-save` xóa trạng thái đã lưu, `--snapshots-metadata` xóa snapshot, `--nvram` xóa file firmware UEFI (nếu có), `--storage vda,vdb` xóa các ổ đĩa đó.
- `for f in $FILES; do sudo test -e "$f" && echo …; done` — kiểm từng file ổ đĩa: nếu vẫn còn (libvirt không tự xóa được) thì in ra để bạn xóa tay.
- `virsh list --all` — xem lại: VM cũ không còn trong danh sách.

<!-- -->

- `--storage vda,vdb…`: chỉ xóa các **ổ đĩa** (device `disk`) của VM, **không** xóa file ISO gắn ở ổ cdrom (khác `--remove-all-storage`, lệnh này xóa cả ISO nếu ISO nằm trong một storage pool).
- `--snapshots-metadata`: xóa luôn các snapshot của VM. `--nvram`: cần khi VM cũ dùng firmware UEFI (virt-manager hay chọn mặc định); VM dùng BIOS thì không ảnh hưởng.
- Ổ đĩa nằm ngoài storage pool thì libvirt không tự xóa: vòng lặp in `CÒN file …` để bạn xóa tay ở bước C.

**C. Xóa file còn sót** — xem trước, xóa **từng file** (`rm -i` hỏi lại `y/n`)

```bash
# @kali
sudo ls -la /data /data/libvirt /data/libvirt/images 2>/dev/null
# Ví dụ — thay bằng đường dẫn thật đã thấy:
#   sudo rm -i /data/libvirt/images/ceph1-os.qcow2
# ISO cài Ubuntu cũ (runbook dùng cloud image, không cần ISO) — dời ra khỏi /data hoặc xóa:
#   mkdir -p ~/iso && sudo mv /data/iso/*.iso ~/iso/ && sudo chown "$USER": ~/iso/*.iso
```

**Chú thích:**

- `sudo ls -la …` — liệt kê chi tiết (kích thước, chủ sở hữu, kể cả file ẩn) các thư mục trong `/data`.
- Các dòng bắt đầu bằng `#` là **ví dụ, không tự chạy**: bỏ dấu `#` và sửa đường dẫn khi muốn dùng.
- `sudo rm -i <file>` — xóa file; `-i` hỏi lại `y/n` trước khi xóa từng file.
- `mkdir -p ~/iso && sudo mv /data/iso/*.iso ~/iso/ && sudo chown "$USER": ~/iso/*.iso` — tạo thư mục `~/iso`, dời file ISO sang đó, rồi đổi chủ file thành user của bạn.

Trong `/data/libvirt/images` **không được còn** file nào tên `ceph1-os.qcow2`… `ceph4-osd.qcow2`.

**D. Storage pool cũ**

```bash
# @kali
virsh pool-list --all --details
virsh pool-dumpxml data-pool 2>/dev/null | grep '<path>'    # data-pool trỏ /data/libvirt/images thì GIỮ (bước 2.1 dùng lại)
# Pool khác trỏ vào thư mục cũ không dùng nữa: gỡ khai báo (KHÔNG xóa file trong thư mục)
#   virsh pool-destroy <ten-pool>; virsh pool-undefine <ten-pool>
```

**Chú thích:**

- `virsh pool-list --all --details` — liệt kê các storage pool.
- `virsh pool-dumpxml data-pool | grep '<path>'` — xem pool `data-pool` đang trỏ tới thư mục nào.
- `virsh pool-destroy` rồi `virsh pool-undefine` (dòng ví dụ) — dừng pool rồi xóa khai báo pool khỏi libvirt; file trong thư mục vẫn còn nguyên.

Không đụng tới pool `default` (`/var/lib/libvirt/images`).

**E. DHCP reservation và lease cũ của các IP `192.168.122.11`–`.14`**

```bash
# @kali — xóa mọi reservation đang dùng IP hoặc tên của lab (bước 1.4 sẽ tạo lại đúng MAC mới)
virsh net-dumpxml default | grep "<host " | grep -E "ip='192\.168\.122\.1[1-4]'|name='ceph[1-4]'" | sed 's/^ *//' | while IFS= read -r line; do
  echo "Xóa reservation cũ: $line"
  virsh net-update default delete ip-dhcp-host "$line" --live --config </dev/null
done
virsh net-dhcp-leases default
```

**Chú thích:**

- `virsh net-dumpxml default | grep "<host " | grep -E "…"` — in cấu hình mạng `default`, chỉ giữ các dòng reservation (`<host …/>`) có IP `192.168.122.11`–`.14` hoặc tên `ceph1`–`ceph4`. Trong mẫu tìm kiếm, `\.` là dấu chấm thật, `[1-4]` là một chữ số từ 1 tới 4, `|` nghĩa là "hoặc".
- `sed 's/^ *//'` — xóa khoảng trắng ở đầu dòng.
- `while IFS= read -r line; do … done` — đọc từng dòng tìm được; `virsh net-update … delete ip-dhcp-host "$line"` xóa reservation đó (`--live`: có hiệu lực ngay, `--config`: lưu lâu dài); `</dev/null` không cho `virsh` đọc lẫn vào danh sách dòng.
- `virsh net-dhcp-leases` — liệt kê các IP mà DHCP đang cho máy mượn (lease), kèm MAC và giờ hết hạn.

<!-- -->

- Mạng `default` đang tắt thì `--live` báo lỗi → chạy lại vòng lặp, bỏ `--live`.
- Nếu `net-dhcp-leases` còn dòng có IP `.11–.14` của **MAC cũ**: dnsmasq sẽ không cấp IP đó cho VM mới tới khi lease hết hạn (cột *Expiry Time*, thường ≤ 1 giờ). Cách đơn giản nhất là chờ qua giờ đó (các bước 1.3–1.8 cũng mất khoảng thời gian tương tự). Không muốn chờ và **không có VM nào đang chạy**: `virsh net-destroy default; sudo rm -f /var/lib/libvirt/dnsmasq/virbr0.status; virsh net-start default` (file `.status` là danh sách lease của libvirt cho bridge `virbr0`) [?: chưa chạy thử].

**F. Khóa SSH cũ và dòng cũ trong `/etc/hosts`**

```bash
# @kali
for h in ceph1 ceph2 ceph3 ceph4 192.168.122.11 192.168.122.12 192.168.122.13 192.168.122.14; do ssh-keygen -R "$h" >/dev/null 2>&1; done
grep -nwE 'ceph1|ceph2|ceph3|ceph4' /etc/hosts      # xem dòng cũ (nếu có)
for n in ceph1 ceph2 ceph3 ceph4; do sudo sed -i "/[[:space:]]$n\$/d" /etc/hosts; done    # xóa; bước 1.5 ghi lại đúng
```

**Chú thích:**

- `ssh-keygen -R "$h"` — xóa khóa SSH đã nhớ của máy `$h` khỏi `~/.ssh/known_hosts`; chạy cho cả tên (`ceph1`…) và IP (`192.168.122.11`…); `>/dev/null 2>&1` giấu thông báo.
- `grep -nwE "ceph1|ceph2|…" /etc/hosts` — tìm dòng có tên node trong `/etc/hosts`; `-n` in số dòng, `-w` chỉ khớp trọn từ.
- `sudo sed -i "/[[:space:]]$n\$/d" /etc/hosts` — xóa các dòng kết thúc bằng tên node (ví dụ `… ceph1`); `-i` sửa thẳng vào file.

**G. (Nếu từng cấu hình client Ceph trên Kali)** `ls -la /etc/ceph/`: `ceph.conf` và keyring của cụm cũ sẽ bị ghi đè ở bước 4.5; keyring khác thì xóa bằng `sudo rm -i`. Nếu từng map ổ RBD: `sudo rbd device list` phải trống (ổ còn map tới cụm đã mất làm lệnh trên Kali bị treo — K2).

**✅ Kiểm tra sau khi dọn**

```bash
# @kali
virsh list --all                                                    # không còn VM cũ của lab
for n in ceph1 ceph2 ceph3 ceph4; do ls "/data/libvirt/images/$n-os.qcow2" "/data/libvirt/images/$n-osd.qcow2" 2>/dev/null; done   # không in gì
virsh net-dumpxml default | grep "<host "                    # không còn dòng nào dùng IP .11–.14
df -h /data                                                   # còn trống >= 70 GB
```

**Chú thích:**

- `virsh list --all` — kiểm không còn VM cũ.
- `ls "/data/libvirt/images/$n-os.qcow2" …` — thử liệt kê các file ổ đĩa mà VM mới sẽ dùng; không in gì nghĩa là chưa có file trùng tên.
- `virsh net-dumpxml … | grep "<host "` — xem các reservation còn lại.
- `df -h /data` — xem `/data` còn trống bao nhiêu.

---

## 1.3 Cài KVM, libvirt, virt-install

```bash
# @kali
sudo apt update
sudo apt install -y qemu-system-x86 qemu-utils libvirt-daemon-system libvirt-clients \
                    virtinst virt-manager xorriso curl jq openssl
sudo usermod -aG libvirt,kvm "$USER"
sudo systemctl enable --now libvirtd
```

**Chú thích:**

- `sudo apt update` — tải danh sách gói phần mềm mới nhất từ kho của Kali (chưa cài gì).
- `sudo apt install -y …` — cài các gói: `qemu-system-x86` (chạy VM), `qemu-utils` (lệnh `qemu-img` tạo ổ ảo), `libvirt-daemon-system` và `libvirt-clients` (dịch vụ quản lý VM và lệnh `virsh`), `virtinst` (lệnh `virt-install`), `virt-manager` (giao diện đồ họa), `xorriso` (tạo file ISO), `curl` (tải file), `jq` (đọc dữ liệu JSON), `openssl`. `-y` tự trả lời "yes"; dấu `\` ở cuối dòng nghĩa là lệnh còn tiếp ở dòng dưới.
- `sudo usermod -aG libvirt,kvm "$USER"` — thêm user của bạn vào 2 nhóm `libvirt`, `kvm` để dùng `virsh` không cần `sudo` (`-a`: thêm vào, không xóa các nhóm cũ).
- `sudo systemctl enable --now libvirtd` — bật dịch vụ libvirt ngay bây giờ (`--now`) và cho nó tự chạy mỗi khi khởi động máy (`enable`).

<!-- -->

- `xorriso`: `virt-install --cloud-init` cần `xorrisofs` (hoặc `genisoimage`) để đóng gói dữ liệu cloud-init thành ISO.
- **Không** `apt full-upgrade` trong 1–2 tuần trước demo (H7): Kali là bản rolling.
- Nếu `libvirtd.service` không tồn tại (libvirt bản mới chạy kiểu daemon tách module): `sudo systemctl enable --now virtqemud.socket virtnetworkd.socket virtstoraged.socket`.

**Đăng xuất rồi đăng nhập lại** (hoặc khởi động lại) để nhóm `libvirt`, `kvm` có hiệu lực. Sau đó mở terminal mới, gõ `bash`, `set +H`, rồi `eval "$(ssh-agent -s)"; ssh-add` (nếu khóa SSH có passphrase).

**✅ Kiểm tra**

```bash
# @kali
id -nG | tr ' ' '\n' | grep -xE 'libvirt|kvm'   # in ra 2 dòng: libvirt, kvm
virsh uri                                         # qemu:///system
virsh list --all                                  # chạy được, không cần sudo
sudo virt-host-validate qemu | grep -E 'hardware virtualization|/dev/kvm'   # PASS
virt-install --version                            # >= 4.0
```

**Chú thích:**

- `id -nG | tr ' ' '\n' | grep -xE 'libvirt|kvm'` — liệt kê các nhóm của user, mỗi nhóm một dòng, rồi chỉ giữ 2 nhóm cần kiểm.
- `virsh uri` — cho biết `virsh` đang nối tới libvirt nào (phải là `qemu:///system`, nhờ file đã tạo ở bước 1.0; ra `qemu:///session` → làm lại bước 1.0).
- `virsh list --all` — thử liệt kê VM mà không cần `sudo`.
- `sudo virt-host-validate qemu | grep …` — tự kiểm máy có đủ điều kiện chạy VM bằng KVM không (ảo hóa phần cứng, thiết bị `/dev/kvm`).
- `virt-install --version` — xem phiên bản `virt-install`.

---

## 1.4 Mạng `default` và IP cố định theo MAC (gotcha H5)

```bash
# @kali
virsh net-autostart default
virsh net-info default | grep -q '^Active:.*yes' || virsh net-start default
virsh net-dumpxml default | grep -E "<ip |<range "
```

**Chú thích:**

- `virsh net-autostart` — cho mạng ảo `default` tự bật mỗi khi khởi động máy.
- `virsh net-info … | grep -q '^Active:.*yes' || virsh net-start …` — kiểm mạng đã bật chưa (`grep -q` chỉ kiểm, không in); nếu chưa (`||` = "nếu lệnh trước thất bại thì chạy lệnh sau") thì bật lên.
- `virsh net-dumpxml … | grep -E "<ip |<range "` — in cấu hình mạng, chỉ giữ dòng IP của host và dải IP mà DHCP cấp.

<!-- -->

- Báo `Network not found: no network with matching name 'default'`: trước hết `virsh uri` phải là `qemu:///system` (không phải thì làm bước 1.0). Đã đúng mà vẫn báo lỗi nghĩa là libvirt hệ thống **chưa khai báo** mạng `default` (ví dụ đã xóa nó khi thử lab cũ): `virsh net-define /usr/share/libvirt/networks/default.xml` (file mẫu của gói `libvirt-daemon-config-network`: bridge `virbr0`, `192.168.122.1/24`, DHCP `.2–.254`) rồi chạy lại khối lệnh trên.

Mong đợi: `<ip address='192.168.122.1' netmask='255.255.255.0'>` và `<range start='192.168.122.2' end='192.168.122.254'/>`. Subnet khác → phải đổi mọi IP `192.168.122.x` trong runbook cho khớp (xem README mục 5, phần "Đổi giá trị").

Gắn IP cố định cho 4 MAC đã định trước (MAC sẽ được đặt cho VM ở bước 02, nên làm reservation trước khi tạo VM):

```bash
# @kali
virsh net-update default add-last ip-dhcp-host "<host mac='52:54:00:ce:00:11' name='ceph1' ip='192.168.122.11'/>" --live --config
virsh net-update default add-last ip-dhcp-host "<host mac='52:54:00:ce:00:12' name='ceph2' ip='192.168.122.12'/>" --live --config
virsh net-update default add-last ip-dhcp-host "<host mac='52:54:00:ce:00:13' name='ceph3' ip='192.168.122.13'/>" --live --config
virsh net-update default add-last ip-dhcp-host "<host mac='52:54:00:ce:00:14' name='ceph4' ip='192.168.122.14'/>" --live --config
```

**Chú thích:**

- Mỗi dòng `virsh net-update default add-last ip-dhcp-host "<host mac='…' name='…' ip='…'/>" --live --config` — thêm vào DHCP của mạng `default` một luật "máy có MAC này luôn nhận IP này": ceph1 ↔ `52:54:00:ce:00:11` ↔ `192.168.122.11`, tương tự ceph2–ceph4 (`.12`–`.14`). `add-last`: thêm vào cuối danh sách; `--live`: có hiệu lực ngay; `--config`: vẫn còn sau khi khởi động lại máy.
- Chạy lại lần 2 thì mỗi dòng báo lỗi `there is an existing dhcp host entry … that matches`: nghĩa là luật **đã có**, bỏ qua được.

**✅ Kiểm tra**

```bash
# @kali
virsh net-dumpxml default | grep "<host "     # 4 dòng: mac 52:54:00:ce:00:1x ↔ ip .11–.14
virsh net-dhcp-leases default                  # không có máy LẠ đang giữ .11–.14
```

**Chú thích:**

- `virsh net-dumpxml … | grep "<host "` — xem các reservation vừa tạo.
- `virsh net-dhcp-leases` — xem IP đang được cho mượn, để chắc không có máy lạ đang giữ `.11–.14`.

Nếu một IP `.11–.14` đang bị máy khác giữ (lease cũ), tắt máy đó hoặc đổi IP của node đó trong toàn bộ runbook (README mục 5, phần "Đổi giá trị").

---

## 1.5 Tên máy trên Kali (`/etc/hosts`)

```bash
# @kali
sudo sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' /etc/hosts
sudo tee -a /etc/hosts <<'EOF'
# BEGIN nhom7-lab
192.168.122.11 ceph1
192.168.122.12 ceph2
192.168.122.13 ceph3
192.168.122.14 ceph4
# END nhom7-lab
EOF
```

**Chú thích:**

- `sudo sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' /etc/hosts` — xóa khối cũ do runbook ghi (từ dòng `# BEGIN` tới dòng `# END`), để chạy lại không bị trùng.
- `sudo tee -a /etc/hosts <<'EOF' … EOF` — nối vào cuối `/etc/hosts` khối mới gồm dòng mở `# BEGIN`, 4 dòng `IP tên-máy`, dòng đóng `# END` (`tee -a` ghi thêm vào file bằng quyền root và in ra màn hình; `'EOF'` có nháy nên nội dung được ghi nguyên văn).

**✅ Kiểm tra:** `getent hosts ceph1 ceph4` → `192.168.122.11 ceph1` và `192.168.122.14 ceph4`.

---

## 1.6 Host Kali làm máy chủ giờ cho mạng lab (gotcha S7, H4)

Demo không có Internet → VM không lấy giờ từ Internet được. Cho host Kali phát giờ; các VM lấy giờ từ `192.168.122.1` (cấu hình ở bước 02).

```bash
# @kali
sudo apt install -y chrony      # trên Debian/Kali, gói này thay thế systemd-timesyncd: bình thường
grep -E '^[[:space:]]*(confdir|sourcedir)' /etc/chrony/chrony.conf    # phải có: confdir /etc/chrony/conf.d
sudo mkdir -p /etc/chrony/conf.d
sudo tee /etc/chrony/conf.d/nhom7-lab.conf >/dev/null <<EOF
# NT132 lab: phát giờ cho các VM (gotcha S7, H4)
allow 192.168.122.0/24
# Khi host mất Internet (lúc demo) vẫn phát giờ của chính host
local stratum 10
EOF
sudo systemctl enable chrony
sudo systemctl restart chrony
```

**Chú thích:**

- `sudo apt install -y chrony` — cài chrony (dịch vụ đồng bộ giờ).
- `grep -E '…(confdir|sourcedir)' /etc/chrony/chrony.conf` — kiểm file cấu hình chính có đọc thêm thư mục `conf.d` không.
- `sudo mkdir -p /etc/chrony/conf.d` — tạo thư mục cấu hình phụ (nếu chưa có).
- `sudo tee /etc/chrony/conf.d/nhom7-lab.conf >/dev/null <<EOF … EOF` — ghi file cấu hình phụ: `allow 192.168.122.0/24` (cho các VM hỏi giờ host) và `local stratum 10` (mất Internet vẫn phát giờ của chính máy); `>/dev/null` để không in nội dung ra màn hình.
- `sudo systemctl enable chrony` rồi `restart chrony` — cho chrony tự chạy khi khởi động máy, rồi khởi động lại để đọc cấu hình mới.

Nếu dòng `grep` không in `confdir /etc/chrony/conf.d`: chép 2 dòng `allow …` và `local stratum 10` vào cuối `/etc/chrony/chrony.conf` thay vì tạo file trong `conf.d`.

**✅ Kiểm tra**

```bash
# @kali
chronyc tracking | grep -E 'Reference ID|Stratum|Leap status'   # Leap status: Normal
sudo ss -ulpn | grep -E ':123[[:space:]]'                       # chronyd lắng nghe UDP 123
timedatectl | grep -E 'synchronized|NTP service'                # synchronized: yes ; NTP service: active
```

**Chú thích:**

- `chronyc tracking | grep …` — xem host đang lấy giờ từ đâu, cấp độ (stratum) và trạng thái đồng bộ.
- `sudo ss -ulpn | grep ':123…'` — liệt kê các cổng UDP đang mở và chương trình mở nó; thấy cổng 123 của `chronyd` là host đã phát giờ.
- `timedatectl | grep …` — xem hệ thống có báo đồng hồ đã đồng bộ không.

Nếu Kali có bật tường lửa (ufw / nftables tự cấu hình): mở UDP 123 trên `virbr0`, ví dụ `sudo ufw allow in on virbr0 to any port 123 proto udp`. Kali mặc định không bật tường lửa.

---

## 1.7 Khóa SSH và cấu hình SSH tới các node

```bash
# @kali
[ -f ~/.ssh/id_ed25519 ] || ssh-keygen -t ed25519 -N '' -f ~/.ssh/id_ed25519 -C kali@nhom7-lab
mkdir -p ~/.ssh && chmod 700 ~/.ssh && touch ~/.ssh/config && chmod 600 ~/.ssh/config
sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' ~/.ssh/config
cat >> ~/.ssh/config <<EOF
# BEGIN nhom7-lab
Host ceph1 ceph2 ceph3 ceph4
    User labadmin
    IdentityFile ~/.ssh/id_ed25519
    StrictHostKeyChecking accept-new
    ServerAliveInterval 30
# END nhom7-lab
EOF
```

**Chú thích:**

- `[ -f ~/.ssh/id_ed25519 ] || ssh-keygen …` — nếu chưa có khóa SSH thì tạo cặp khóa mới kiểu ed25519, không đặt mật khẩu cho khóa (`-N ''`); `-C` là ghi chú gắn vào khóa.
- `mkdir -p ~/.ssh && chmod 700 ~/.ssh && touch ~/.ssh/config && chmod 600 ~/.ssh/config` — tạo thư mục `.ssh` và file cấu hình SSH, đặt quyền chỉ chủ được dùng (SSH bắt buộc như vậy).
- `sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' ~/.ssh/config` — xóa khối cấu hình cũ của lab (nếu có).
- `cat >> ~/.ssh/config <<EOF … EOF` — nối thêm khối cấu hình: khi gõ `ssh ceph1`…`ceph4` thì tự đăng nhập bằng user `labadmin`, dùng khóa `id_ed25519`, tự nhận khóa của máy mới ở lần đầu, và gửi tín hiệu giữ kết nối mỗi 30 giây.

<!-- -->

- Khóa riêng `~/.ssh/id_ed25519` không đặt passphrase để các vòng lặp `ssh` chạy không hỏi; chấp nhận được với lab trên máy cá nhân. Muốn có passphrase thì dùng `ssh-agent`.
- **Khóa đã có từ trước và có passphrase** (lệnh trên không tạo khóa mới nếu file đã có; dấu hiệu: `ssh` hỏi `Enter passphrase for key …`): ở mỗi terminal mới chạy `eval "$(ssh-agent -s)"` rồi `ssh-add` (gõ passphrase một lần). Nếu không, các vòng chờ `until ssh -o BatchMode=yes …` (2.9, 6.1, khối BẬT ở 07) sẽ **chờ mãi**, vì `BatchMode=yes` không cho SSH hỏi passphrase.
- `StrictHostKeyChecking accept-new`: lần đầu tự nhận khóa của VM; nếu sau này khóa đổi (tạo lại VM) SSH sẽ chặn → `ssh-keygen -R ceph1`.

**✅ Kiểm tra:** `ssh -G ceph1 | grep -E '^(user|hostname) '` → `user labadmin`, `hostname ceph1`.

---

## 1.8 Cài sẵn client cho UC1–UC6 (khi còn Internet)

Cần 5 chương trình client: `smbclient` (UC1), `ceph-common` (UC2), và 3 client S3 `awscli`, `rclone`, `python3-boto3` (UC3–UC6). Kho của Kali là bản *rolling* nên **có lúc một gói tạm thời không có** (ví dụ báo `Package 'rclone' has no installation candidate`). Vì vậy: xem kho có gói nào (1.8.1), cài các gói có sẵn, gói nào thiếu thì cài bản chính thức của nhà phát triển (1.8.2, 1.8.3).

> **Lưu ý:** `apt install` gặp **một** gói không có thì **dừng cả lệnh, không cài gói nào**. Nếu bạn đã chạy lệnh cũ và bị lỗi `rclone`, các gói còn lại cũng **chưa** được cài → làm lại từ 1.8.1.

### 1.8.1 Xem kho Kali có gói nào, rồi cài các gói có sẵn

```bash
# @kali
sudo apt update
for p in smbclient ceph-common awscli python3-boto3 rclone unzip; do
  printf '%-14s %s\n' "$p" "$(apt-cache policy "$p" | awk '/Candidate:/ {print $2}')"
done
```

**Chú thích:**

- `sudo apt update` — tải lại danh sách gói mới nhất của kho Kali.
- Vòng `for p in …; do … done` — với từng gói: `apt-cache policy` hỏi kho có bản nào để cài, `awk` lấy dòng `Candidate:` (bản sẽ được cài), `printf` in tên gói và bản đó thành 2 cột.

Kết quả: mỗi gói một dòng. Có số phiên bản (ví dụ `ceph-common    20.2.4+ds-2`) là kho **có**; `(none)` là kho **không có** → cài theo 1.8.2 (`rclone`) hoặc 1.8.3 (`awscli`).

Cài các gói **có sẵn** (mặc định là tất cả trừ `rclone`; bỏ thêm khỏi dòng lệnh gói nào vừa thấy `(none)`):

```bash
# @kali
sudo apt install -y smbclient ceph-common awscli python3-boto3 unzip
```

**Chú thích:**

- `sudo apt install -y smbclient ceph-common awscli python3-boto3 unzip` — cài các chương trình client từ kho Kali: `smbclient` (dùng share SMB, UC1), `ceph-common` (lệnh `rbd`, `ceph` cho UC2), `awscli` và `python3-boto3` (2 cách nói chuyện với S3, UC3–UC6), `unzip` (giải nén file `.zip`, cần cho 1.8.2, 1.8.3).

### 1.8.2 `rclone`: cài bản chính thức từ rclone.org (khi kho Kali không có)

rclone phát hành sẵn một file chạy duy nhất cho Linux. Tải bản mới nhất, **kiểm mã SHA256** rồi mới cài vào `/usr/local/bin`:

```bash
# @kali
cd "$(mktemp -d)"
RV=$(curl -fsSL https://downloads.rclone.org/version.txt | awk '{print $2}'); echo "Bản rclone mới nhất: $RV"
curl -fLO "https://downloads.rclone.org/$RV/rclone-$RV-linux-amd64.zip"
curl -fsSL "https://downloads.rclone.org/$RV/SHA256SUMS" | grep " rclone-$RV-linux-amd64.zip\$" | sha256sum -c - \
  && unzip -q "rclone-$RV-linux-amd64.zip" \
  && sudo install -m 755 "rclone-$RV-linux-amd64/rclone" /usr/local/bin/rclone
cd ~/nhom7-lab
rclone version | head -1
```

**Chú thích:**

- `cd "$(mktemp -d)"` — tạo một thư mục tạm mới (tên ngẫu nhiên trong `/tmp`) và đi vào đó, để file tải về không lẫn với file khác.
- `RV=$(curl … version.txt | awk '{print $2}')` — hỏi trang rclone bản mới nhất là bản nào (file `version.txt` chứa dạng `rclone v1.xx.y`), lấy phần số phiên bản lưu vào biến `RV` rồi in ra.
- `curl -fLO "…/rclone-$RV-linux-amd64.zip"` — tải file zip rclone cho Linux 64-bit (`-O`: giữ nguyên tên file như trên mạng).
- `curl … SHA256SUMS | grep … | sha256sum -c -` — tải danh sách mã kiểm tra chính thức, lấy dòng của file zip, rồi tính lại mã của file vừa tải để so; ra `OK` là file không hỏng, không bị sửa.
- `&& unzip -q …` — **chỉ khi** kiểm mã đạt (`&&`) mới giải nén (`-q`: không in danh sách file).
- `&& sudo install -m 755 …/rclone /usr/local/bin/rclone` — chép file chạy `rclone` vào `/usr/local/bin` (thư mục chứa chương trình tự cài, mọi user đều gọi được), quyền 755 = ai cũng chạy được, chỉ root sửa được.
- `cd ~/nhom7-lab` — quay về thư mục làm việc của lab.
- `rclone version | head -1` — kiểm rclone đã chạy được (in dòng phiên bản).

<!-- -->

- Kiểm mã báo `FAILED` hoặc không in gì → **không cài**; xóa thư mục tạm, chạy lại cả khối (có thể file tải bị lỗi mạng).
- Cách ngắn hơn trên trang rclone (`curl https://rclone.org/install.sh | sudo bash`) cũng cài được, nhưng chạy thẳng một script tải từ mạng bằng quyền root; runbook chọn cách tải file + kiểm mã ở trên.
- rclone cài kiểu này **không** tự cập nhật theo `apt`; muốn lên bản mới thì chạy lại khối lệnh.

### 1.8.3 `awscli`: cài AWS CLI v2 chính thức (chỉ khi 1.8.1 báo `awscli` là `(none)`)

```bash
# @kali
cd "$(mktemp -d)"
curl -fsSLo awscliv2.zip "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip"
unzip -q awscliv2.zip
sudo ./aws/install
cd ~/nhom7-lab
aws --version
```

**Chú thích:**

- `cd "$(mktemp -d)"` — tạo và đi vào một thư mục tạm mới.
- `curl -fsSLo awscliv2.zip "…"` — tải bộ cài AWS CLI v2 chính thức của AWS, lưu thành `awscliv2.zip` (`-o`: tên file lưu).
- `unzip -q awscliv2.zip` — giải nén ra thư mục `aws/`.
- `sudo ./aws/install` — chạy bộ cài: chép AWS CLI vào `/usr/local/aws-cli` và tạo lệnh `aws` trong `/usr/local/bin`.
- `cd ~/nhom7-lab` — quay về thư mục làm việc của lab.
- `aws --version` — kiểm lệnh `aws` đã chạy được.

### 1.8.4 Kiểm tra cả 5 client

**✅ Kiểm tra**

```bash
# @kali
smbclient --version                       # Version 4.x
apt-cache policy ceph-common | sed -n 2p  # Installed: 20.2.4+ds-2 (hoặc mới hơn, cùng dòng 20.2.x) — K4
uname -r                                  # >= 7.0 (LAP-24: 7.1.5) — K4
modinfo rbd >/dev/null && echo "có module rbd"
aws --version                             # aws-cli/2.x hoặc 1.x mới (cần >= 2.13 / 1.29 để đọc endpoint_url trong profile)
rclone version | head -1
python3 -c 'import boto3, botocore; print("boto3", boto3.__version__, "botocore", botocore.__version__)'
```

**Chú thích:**

- `smbclient --version` — xem phiên bản smbclient.
- `apt-cache policy ceph-common | sed -n 2p` — xem bản `ceph-common` đã cài (lấy dòng thứ 2 của kết quả).
- `uname -r` — xem phiên bản kernel đang chạy.
- `modinfo rbd >/dev/null && echo "có module rbd"` — kiểm kernel có module `rbd` (dùng để map ổ RBD) không.
- `aws --version`, `rclone version | head -1` — xem phiên bản aws cli và rclone (`head -1`: chỉ lấy dòng đầu).
- `python3 -c 'import boto3, botocore; print(…)'` — chạy một dòng Python để thử nạp thư viện boto3 và in phiên bản.

<!-- -->

- `rclone version` báo `command not found` → chưa làm 1.8.2. `command -v rclone` cho biết rclone đang nằm ở đâu (cài theo 1.8.2 là `/usr/local/bin/rclone`).
- `aws --version` ra bản quá cũ (dưới 2.13 với v2, dưới 1.29 với v1): cài AWS CLI v2 theo 1.8.3 (bản cài ở `/usr/local/bin` được dùng trước bản của `apt`), hoặc dùng tạm `--endpoint-url http://192.168.122.11` trong mỗi lệnh (bước 05 có hướng dẫn).
- `ceph-common` **không** cần cùng bản vá với cụm (20.2.4 ↔ 20.2.5 cùng dòng Tentacle), nhưng **phải ≥ 20.2.4** để hiểu key `aes256k` (K4).

---

## 1.9 Không cho laptop ngủ trong thời gian dựng lab và demo (gotcha M4)

Laptop sleep → VM đứng, giờ lệch. Cách chắc nhất (tắt hẳn sleep/hibernate cho tới khi tự bật lại):

```bash
# @kali — tắt
sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
# @kali — sau khi xong đồ án, bật lại
# sudo systemctl unmask sleep.target suspend.target hibernate.target hybrid-sleep.target
```

**Chú thích:**

- `sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target` — khóa các chế độ ngủ của hệ thống: máy không tự sleep/hibernate được nữa.
- `sudo systemctl unmask …` (dòng ghi chú, chưa chạy) — mở khóa lại khi đã xong đồ án.

Thêm trong *Xfce Power Manager*: "When laptop lid is closed" → *Switch off display* (cả lúc cắm sạc và lúc dùng pin).

---

## ✅ Kết thúc bước 01

| Kiểm | Lệnh | Đạt khi |
|---|---|---|
| libvirt | `virsh list --all` | chạy không cần sudo |
| Mạng | `virsh net-dumpxml default \| grep -c "<host "` | `4` |
| Tên | `getent hosts ceph1` | `192.168.122.11 ceph1` |
| Giờ | `sudo ss -ulpn \| grep -c ':123 '` | ≥ `1` |
| Client | `apt-cache policy ceph-common \| sed -n 2p` | `20.2.4+…` trở lên |

Tiếp theo: [02 – Tạo 4 VM bằng cloud image + cloud-init →](02-vm-provisioning.md)
