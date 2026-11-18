# 02 · Tạo 4 VM Ubuntu 22.04 bằng cloud image + cloud-init

[← 01 – Host](01-host-setup.md) · [README](README.md) · Tiếp: [03 – Dựng cụm Ceph →](03-ceph-bootstrap.md)

> **Mục tiêu:** 4 VM `ceph1`–`ceph4` đúng RAM/vCPU/ổ đĩa/IP của thiết kế, đã có sẵn mọi thứ cephadm cần
> (Python 3, systemd, Podman, LVM2, chrony — gotcha H9), lấy giờ từ host, SSH bằng khóa; snapshot `s0-os-ready`
> để quay lại khi cài Ceph hỏng. **Chạy ở:** Kali. **Thời gian:** 30–45 phút (phần lớn là chờ).

**Giá trị dùng trong bước này** — đã ghi thẳng trong các lệnh bên dưới. Bảng tổng và cách đổi giá trị: [README mục 5](README.md#5-giá-trị-của-lab-ghi-thẳng-trong-lệnh).

| Giá trị | Ý nghĩa |
|---|---|
| `~/nhom7-lab` | thư mục làm việc của lab trên Kali (chứa `cloud-init/`, `check-node.sh`, `smb.cred`, `demo/`) |
| `qemu:///system` | libvirt **của hệ thống** (nơi chứa các VM của lab): `virsh` nối tới nhờ file `~/.config/libvirt/libvirt.conf` (bước 1.0), `virt-install` ghi rõ bằng `--connect` |
| `default` | tên mạng ảo libvirt mà các VM cắm vào |
| `192.168.122.1` | IP của host Kali trong mạng lab (cổng ra Internet, máy chủ giờ cho các VM) |
| `/data/libvirt/images` | thư mục chứa file ổ đĩa (qcow2) của các VM |
| `/data/libvirt/base` | thư mục chứa image Ubuntu gốc tải về |
| `data-pool` | tên storage pool của libvirt, trỏ tới `/data/libvirt/images` |
| `ceph1` `ceph2` `ceph3` `ceph4` | tên 4 node (cũng là hostname của VM) |
| `ceph1` `ceph2` `ceph3` | 3 node dựng cụm Ceph ban đầu |
| `ceph1` | node chạy các lệnh quản trị Ceph (node bootstrap) |
| ceph1 `192.168.122.11` · ceph2 `192.168.122.12` · ceph3 `192.168.122.13` · ceph4 `192.168.122.14` | IP cố định của từng node |
| ceph1 `52:54:00:ce:00:11` · ceph2 `…:12` · ceph3 `…:13` · ceph4 `…:14` | địa chỉ MAC của từng VM (gắn với IP cố định ở bước 1.4) |
| ceph1 `5120` · ceph2 `4608` · ceph3 `3584` · ceph4 `3072` | RAM của từng VM, đơn vị MiB (ĐỀ XUẤT, chờ đo — D11) |
| `2` | số vCPU (nhân CPU ảo) của mỗi VM |
| `20` | dung lượng ổ hệ điều hành (vda) của mỗi VM, đơn vị GB |
| `15` | dung lượng ổ dữ liệu Ceph (vdb) của mỗi VM, đơn vị GB |
| `2147483648` | dung lượng swap trong mỗi VM, đơn vị byte (= 2 GiB) |
| `labadmin` | tên user đăng nhập trên mọi VM |
| `Asia/Ho_Chi_Minh` | múi giờ đặt cho các VM |
| `ubuntu22.04` | tên hệ điều hành báo cho `virt-install` (`--osinfo`) |
| `https://cloud-images.ubuntu.com/releases/jammy/release` | địa chỉ trang tải cloud image Ubuntu 22.04 |
| `ubuntu-22.04-server-cloudimg-amd64.img` | tên file cloud image Ubuntu |

**Vì sao không cài từ ISO bằng virt-manager (như T7.6 của tài liệu nhóm)?** Cài tay 4 lần qua trình cài Ubuntu dễ lệch
nhau (quên swap, quên `openssh-server`, sai hostname) và không chép-dán được. *Cloud image* là ổ đĩa Ubuntu đã cài sẵn;
*cloud-init* là chương trình trong image, đọc một file cấu hình (user-data) ở lần khởi động đầu để đặt hostname, tạo user,
gắn khóa SSH, cài gói, ghi file cấu hình. Cả 4 VM sinh ra từ cùng một mẫu → giống hệt nhau, làm lại được trong vài phút.

| VM | RAM (MiB) | vCPU | Ổ OS (vda) | Ổ OSD (vdb, để trống) | MAC | IP |
|---|---|---|---|---|---|---|
| ceph1 | 5120 | 2 | 20 GB | 15 GB | 52:54:00:ce:00:11 | 192.168.122.11 |
| ceph2 | 4608 | 2 | 20 GB | 15 GB | 52:54:00:ce:00:12 | 192.168.122.12 |
| ceph3 | 3584 | 2 | 20 GB | 15 GB | 52:54:00:ce:00:13 | 192.168.122.13 |
| ceph4 | 3072 | 2 | 20 GB | 15 GB | 52:54:00:ce:00:14 | 192.168.122.14 |

Số RAM là ĐỀ XUẤT, chờ đo (D11). Ổ là qcow2 **cấp phát mỏng**: 140 GB "danh nghĩa" nhưng chỉ chiếm chỗ thật khi có dữ liệu.

Đầu phiên: gõ `bash` , `set +H`, rồi `eval "$(ssh-agent -s)"; ssh-add` (nếu khóa SSH có passphrase) (README mục 4).

---

## 2.1 Thư mục và storage pool

```bash
# @kali
sudo mkdir -p /data/libvirt/images /data/libvirt/base
if ! virsh pool-info data-pool >/dev/null 2>&1; then
  virsh pool-define-as data-pool dir --target /data/libvirt/images
  virsh pool-build data-pool
  virsh pool-start data-pool
  virsh pool-autostart data-pool
fi
virsh pool-info data-pool | grep -E 'State|Autostart'   # running, yes
```

**Chú thích:**

- `sudo mkdir -p /data/libvirt/images /data/libvirt/base` — tạo 2 thư mục: nơi chứa ổ đĩa của VM (`/data/libvirt/images`) và nơi chứa image Ubuntu gốc (`/data/libvirt/base`).
- `if ! virsh pool-info … ; then … fi` — chỉ làm các lệnh bên trong nếu storage pool `data-pool` **chưa** có (`!` = "không"), để chạy lại không lỗi.
- `virsh pool-define-as … dir --target /data/libvirt/images` — khai báo với libvirt một pool kiểu thư mục trỏ tới `/data/libvirt/images`.
- `virsh pool-build`, `pool-start`, `pool-autostart` — chuẩn bị thư mục cho pool, bật pool, và cho pool tự bật khi khởi động máy.
- `virsh pool-info … | grep -E 'State|Autostart'` — kiểm pool đang chạy (`running`) và tự bật (`yes`).

Storage pool giúp virt-manager hiển thị và quản lý các ổ trong `/data/libvirt/images`.

---

## 2.2 Tải Ubuntu 22.04 cloud image và kiểm SHA256

```bash
# @kali
cd /data/libvirt/base
[ -f ubuntu-22.04-server-cloudimg-amd64.img ] || sudo curl -fL -o ubuntu-22.04-server-cloudimg-amd64.img https://cloud-images.ubuntu.com/releases/jammy/release/ubuntu-22.04-server-cloudimg-amd64.img
curl -fsSL https://cloud-images.ubuntu.com/releases/jammy/release/SHA256SUMS | grep " \*ubuntu-22.04-server-cloudimg-amd64.img\$" | sudo sha256sum -c -
qemu-img info /data/libvirt/base/ubuntu-22.04-server-cloudimg-amd64.img | grep -E 'file format|virtual size'
cd ~/nhom7-lab
```

**Chú thích:**

- `cd /data/libvirt/base` — đi vào thư mục chứa image gốc.
- `[ -f ubuntu-22.04-server-cloudimg-amd64.img ] || sudo curl -fL -o …` — nếu chưa có file image thì tải về từ trang của Ubuntu (`-f`: báo lỗi khi tải hỏng, `-L`: đi theo link chuyển hướng, `-o`: tên file lưu).
- `curl -fsSL …/SHA256SUMS | grep … | sudo sha256sum -c -` — tải danh sách mã kiểm tra (checksum) chính thức, lấy dòng của file image, rồi tính lại mã của file vừa tải để so; ra `OK` là file không hỏng, không bị sửa.
- `qemu-img info … | grep …` — xem định dạng (`qcow2`) và kích thước ảo của image.
- `cd ~/nhom7-lab` — quay về thư mục làm việc của lab.

**✅ Kiểm tra:** `ubuntu-22.04-server-cloudimg-amd64.img: OK`; `file format: qcow2`; `virtual size: 2.2 GiB` (khoảng). Sai checksum → xóa file, tải lại.

---

## 2.3 Tạo ổ đĩa cho 4 VM

```bash
# @kali
for n in ceph1 ceph2 ceph3 ceph4; do
  if [ -e "/data/libvirt/images/$n-os.qcow2" ] || [ -e "/data/libvirt/images/$n-osd.qcow2" ]; then
    echo "BỎ QUA $n: đã có ổ trong /data/libvirt/images (xóa tay nếu muốn tạo lại)"; continue
  fi
  sudo qemu-img convert -f qcow2 -O qcow2 /data/libvirt/base/ubuntu-22.04-server-cloudimg-amd64.img "/data/libvirt/images/$n-os.qcow2"
  sudo qemu-img resize "/data/libvirt/images/$n-os.qcow2" 20G
  sudo qemu-img create -f qcow2 "/data/libvirt/images/$n-osd.qcow2" 15G
done
virsh pool-refresh data-pool
```

**Chú thích:**

- Vòng `for n in ceph1 ceph2 ceph3 ceph4; do … done` — làm cho từng VM `ceph1`…`ceph4`.
- `if [ -e … ]; then echo "BỎ QUA …"; continue; fi` — nếu ổ của VM đó đã có thì bỏ qua VM đó (`continue` = sang VM tiếp theo), tránh ghi đè ổ cũ.
- `sudo qemu-img convert -f qcow2 -O qcow2 <image gốc> <ổ OS>` — chép image Ubuntu thành ổ hệ điều hành riêng của VM.
- `sudo qemu-img resize <ổ OS> 20G` — nới ổ OS lên 20 GB (phần tăng thêm chỉ chiếm chỗ thật khi có dữ liệu).
- `sudo qemu-img create -f qcow2 <ổ OSD> 15G` — tạo ổ trống 15 GB cho Ceph OSD.
- `virsh pool-refresh` — báo libvirt quét lại thư mục để thấy các ổ mới.

<!-- -->

- Ổ OS là **bản chép đầy đủ** của cloud image (không dùng backing file) → xóa image gốc không ảnh hưởng VM; snapshot nội bộ của qcow2 hoạt động bình thường.
- cloud-init tự nới phân vùng root ra hết 20 GB ở lần boot đầu (module `growpart`).
- Ổ OSD 15 GB **để trống hoàn toàn** — `ceph-volume` chỉ nhận ổ không có phân vùng, không có LVM, không có filesystem.

**✅ Kiểm tra:** `virsh vol-list data-pool` có 8 file `cephN-os.qcow2`, `cephN-osd.qcow2`; `qemu-img info /data/libvirt/images/ceph1-os.qcow2 | grep 'virtual size'` → `20 GiB`.

---

## 2.4 Sinh cấu hình cloud-init cho từng node

Đặt mật khẩu console (dùng khi SSH hỏng, đăng nhập qua `virsh console`). Mật khẩu chỉ được lưu dưới dạng hash SHA-512:

```bash
# @kali
printf 'Mật khẩu console cho user %s trên VM (không hiện khi gõ): ' labadmin; read -rs VM_PW; echo
VM_PW_HASH=$(printf '%s' "$VM_PW" | openssl passwd -6 -stdin); unset VM_PW
SSH_PUB=$(cat ~/.ssh/id_ed25519.pub)
echo "${VM_PW_HASH:0:3}... | ${SSH_PUB:0:20}..."      # mong đợi: $6$... | ssh-ed25519 AAAA...
```

**Chú thích:**

- `printf '…'; read -rs VM_PW; echo` — in câu hỏi rồi đọc mật khẩu bạn gõ vào biến `VM_PW`; `-s` không hiện chữ khi gõ, `-r` giữ nguyên ký tự `\`; `echo` để xuống dòng.
- `VM_PW_HASH=$(printf '%s' "$VM_PW" | openssl passwd -6 -stdin); unset VM_PW` — biến mật khẩu thành chuỗi băm SHA-512 (VM chỉ cần bản băm), rồi xóa biến chứa mật khẩu gốc.
- `SSH_PUB=$(cat ~/.ssh/id_ed25519.pub)` — đọc khóa SSH công khai của Kali vào biến, để gắn vào VM.
- `echo "${VM_PW_HASH:0:3}... | ${SSH_PUB:0:20}..."` — in vài ký tự đầu của 2 biến để kiểm đã có giá trị (không in toàn bộ).

Sinh `meta-data` + `user-data` cho 4 node:

```bash
# @kali
for n in ceph1 ceph2 ceph3 ceph4; do
  d=~/nhom7-lab/cloud-init/$n; mkdir -p "$d"
  cat > "$d/meta-data" <<EOF
instance-id: ${n}-$(date +%Y%m%d%H%M%S)
local-hostname: ${n}
EOF
  cat > "$d/user-data" <<EOF
#cloud-config
# NT132 lab · node ${n} · sinh tự động ở bước 2.4 của runbook
hostname: ${n}
manage_etc_hosts: false
timezone: Asia/Ho_Chi_Minh

users:
  - name: labadmin
    gecos: Lab admin
    groups: [sudo]
    shell: /bin/bash
    sudo: "ALL=(ALL) NOPASSWD:ALL"
    lock_passwd: false
    passwd: "${VM_PW_HASH}"
    ssh_authorized_keys:
      - "${SSH_PUB}"
ssh_pwauth: false

swap:
  filename: /swap.img
  size: 2147483648
  maxsize: 2147483648

package_update: true
package_upgrade: false
packages:
  - podman
  - catatonit
  - lvm2
  - chrony
  - python3
  - qemu-guest-agent
  - jq
  - curl

write_files:
  - path: /etc/hosts
    owner: root:root
    permissions: "0644"
    content: |
      127.0.0.1 localhost
      ::1 localhost ip6-localhost ip6-loopback
      ff02::1 ip6-allnodes
      ff02::2 ip6-allrouters
      192.168.122.11 ceph1
      192.168.122.12 ceph2
      192.168.122.13 ceph3
      192.168.122.14 ceph4
  - path: /etc/chrony/chrony.conf.lab
    owner: root:root
    permissions: "0644"
    content: |
      # NT132 lab: chi lay gio tu host Kali (gotcha S7, H4)
      server 192.168.122.1 iburst minpoll 2 maxpoll 4
      driftfile /var/lib/chrony/chrony.drift
      # buoc gio ngay khi lech > 1 s, ca sau khi laptop thuc day hoac revert snapshot
      makestep 1 -1
      rtcsync
      logdir /var/log/chrony

runcmd:
  - [cp, /etc/chrony/chrony.conf.lab, /etc/chrony/chrony.conf]
  - [systemctl, restart, chrony]
  - [touch, /etc/cloud/cloud-init.disabled]

power_state:
  mode: poweroff
  message: "cloud-init xong - VM tu tat"
  timeout: 120
  condition: true
EOF
done
ls -R ~/nhom7-lab/cloud-init
```

**Chú thích:**

- Vòng `for n in ceph1 ceph2 ceph3 ceph4; do … done` — sinh 2 file cấu hình cloud-init cho từng VM, trong thư mục `~/nhom7-lab/cloud-init/<tên-VM>/`.
- `cat > "$d/meta-data" <<EOF … EOF` — ghi file `meta-data`: mã định danh lần cài (`instance-id`, có ngày giờ) và hostname.
- `cat > "$d/user-data" <<EOF … EOF` — ghi file `user-data` (cấu hình cloud-init). Vì `EOF` không có dấu nháy, các biến như `${n}` (tên VM), `${VM_PW_HASH}`, `${SSH_PUB}` được thay bằng giá trị thật trước khi ghi. Ý nghĩa từng phần trong file: xem bảng giải thích ngay dưới.
- `ls -R ~/nhom7-lab/cloud-init` — liệt kê (cả thư mục con) để thấy đủ 8 file đã sinh.

Giải thích các điểm quan trọng:

| Mục | Vì sao |
|---|---|
| `manage_etc_hosts: false` + ghi `/etc/hosts` | Hostname phân giải ra IP thật `192.168.122.x`, **không** ra `127.0.1.1`; mọi node biết tên của nhau (T7.7). |
| `sudo: NOPASSWD` | cephadm và các vòng lặp `ssh … sudo …` từ Kali chạy không hỏi mật khẩu. Chỉ dùng cho lab. |
| `podman`, `catatonit`, `lvm2`, `chrony`, `python3` | Yêu cầu của cephadm (H9). `catatonit` là tiến trình init nhỏ mà `podman run --init` cần; cài tường minh cho chắc. |
| `chrony.conf.lab` → `runcmd cp` | Gói chrony được cài **sau** bước ghi file của cloud-init, nên ghi ra file tạm rồi chép đè sau khi cài gói. `makestep 1 -1`: luôn được bước giờ khi lệch > 1 s → giải quyết H4 (sleep/resume, revert snapshot) mà không cần `chronyc makestep` tay. |
| `touch /etc/cloud/cloud-init.disabled` | cloud-init chỉ chạy **một lần**. Tránh lần boot sau (không còn ổ cloud-init) nó coi là máy mới rồi đổi hostname/khóa SSH. |
| `power_state: poweroff` | VM **tự tắt** khi cloud-init xong → dấu hiệu rõ ràng là đã cài xong; lần bật sau, VM khởi động không còn ổ cloud-init. |

**✅ Kiểm tra cú pháp YAML** (Kali có sẵn `python3-yaml`; **không** cài gói `cloud-init` lên host Kali):

```bash
# @kali
for n in ceph1 ceph2 ceph3 ceph4; do
  python3 -c 'import sys, yaml; d = yaml.safe_load(open(sys.argv[1])); print(sys.argv[1].split("/")[-2], "OK:", d["hostname"], len(d["packages"]), "gói")' \
    ~/nhom7-lab/cloud-init/$n/user-data
done
head -1 ~/nhom7-lab/cloud-init/ceph1/user-data     # phải đúng: #cloud-config
```

**Chú thích:**

- Vòng `for … python3 -c '…'` — dùng Python đọc thử từng file `user-data` như YAML; đọc được và in `OK` nghĩa là cú pháp đúng, kèm hostname và số gói sẽ cài.
- `head -1 …/user-data` — in dòng đầu tiên của file; cloud-init chỉ nhận file nếu dòng đầu đúng là `#cloud-config`.

Mong đợi: `ceph1 OK: ceph1 8 gói` … `ceph4 OK: ceph4 8 gói`.

---

## 2.5 Tạo 4 VM bằng `virt-install`

```bash
# @kali
cd ~/nhom7-lab/cloud-init
# ceph1: 5120 MiB RAM, MAC 52:54:00:ce:00:11 (→ 192.168.122.11)
sudo virt-install --connect qemu:///system --name ceph1 --memory 5120 --vcpus 2 \
  --cpu host-passthrough --osinfo ubuntu22.04 --import \
  --disk path=/data/libvirt/images/ceph1-os.qcow2,format=qcow2,bus=virtio,discard=unmap \
  --disk path=/data/libvirt/images/ceph1-osd.qcow2,format=qcow2,bus=virtio,discard=unmap \
  --network network=default,model=virtio,mac=52:54:00:ce:00:11 \
  --cloud-init user-data=ceph1/user-data,meta-data=ceph1/meta-data \
  --graphics none --console pty,target_type=serial --noautoconsole
# ceph2: 4608 MiB RAM, MAC 52:54:00:ce:00:12 (→ 192.168.122.12)
sudo virt-install --connect qemu:///system --name ceph2 --memory 4608 --vcpus 2 \
  --cpu host-passthrough --osinfo ubuntu22.04 --import \
  --disk path=/data/libvirt/images/ceph2-os.qcow2,format=qcow2,bus=virtio,discard=unmap \
  --disk path=/data/libvirt/images/ceph2-osd.qcow2,format=qcow2,bus=virtio,discard=unmap \
  --network network=default,model=virtio,mac=52:54:00:ce:00:12 \
  --cloud-init user-data=ceph2/user-data,meta-data=ceph2/meta-data \
  --graphics none --console pty,target_type=serial --noautoconsole
# ceph3: 3584 MiB RAM, MAC 52:54:00:ce:00:13 (→ 192.168.122.13)
sudo virt-install --connect qemu:///system --name ceph3 --memory 3584 --vcpus 2 \
  --cpu host-passthrough --osinfo ubuntu22.04 --import \
  --disk path=/data/libvirt/images/ceph3-os.qcow2,format=qcow2,bus=virtio,discard=unmap \
  --disk path=/data/libvirt/images/ceph3-osd.qcow2,format=qcow2,bus=virtio,discard=unmap \
  --network network=default,model=virtio,mac=52:54:00:ce:00:13 \
  --cloud-init user-data=ceph3/user-data,meta-data=ceph3/meta-data \
  --graphics none --console pty,target_type=serial --noautoconsole
# ceph4: 3072 MiB RAM, MAC 52:54:00:ce:00:14 (→ 192.168.122.14)
sudo virt-install --connect qemu:///system --name ceph4 --memory 3072 --vcpus 2 \
  --cpu host-passthrough --osinfo ubuntu22.04 --import \
  --disk path=/data/libvirt/images/ceph4-os.qcow2,format=qcow2,bus=virtio,discard=unmap \
  --disk path=/data/libvirt/images/ceph4-osd.qcow2,format=qcow2,bus=virtio,discard=unmap \
  --network network=default,model=virtio,mac=52:54:00:ce:00:14 \
  --cloud-init user-data=ceph4/user-data,meta-data=ceph4/meta-data \
  --graphics none --console pty,target_type=serial --noautoconsole
cd ~/nhom7-lab
```

**Chú thích:**

- `cd ~/nhom7-lab/cloud-init` — đi vào thư mục chứa cấu hình cloud-init đã sinh ở 2.4, để các lệnh dưới ghi đường dẫn ngắn `ceph1/user-data`…
- Mỗi lệnh `sudo virt-install --connect qemu:///system --name cephN …` — tạo và khởi động một VM; 4 lệnh chỉ khác nhau ở **tên VM, RAM (`--memory`, MiB) và MAC**, đúng bảng đầu trang. Các dấu `\` cuối dòng nghĩa là lệnh còn tiếp ở dòng dưới; dòng bắt đầu bằng `#` là ghi chú. Ý nghĩa từng tùy chọn: xem bảng ngay dưới.
- `cd ~/nhom7-lab` — quay về thư mục làm việc của lab.
- VM tên đó đã có thì lệnh báo `Guest name 'cephN' is already in use` và không tạo gì: bỏ qua được (hoặc xóa VM cũ theo bước 1.2.1 nếu muốn tạo lại).

| Tùy chọn | Ý nghĩa |
|---|---|
| `sudo virt-install` | Chạy bằng root để file ISO cloud-init tạm nằm ở thư mục hệ thống mà QEMU đọc được (không nằm trong `~` của user). |
| `--cpu host-passthrough` | VM thấy đúng tập lệnh của CPU thật (AVX2… = **x86-64-v3**). Image Ceph/Samba được biên dịch cho x86-64-v2 trở lên; CPU ảo kiểu chung có thể thiếu → daemon chết vì lệnh không hợp lệ (SIGILL). |
| `--import` | Boot thẳng từ ổ có sẵn (cloud image), không chạy trình cài đặt. |
| `discard=unmap` | Lệnh TRIM trong VM được chuyển xuống qcow2 → file co lại được (T7.20, `fstrim`). |
| `mac=…` | Khớp DHCP reservation ở bước 1.4 → IP cố định. |
| `--cloud-init user-data=cephN/user-data,meta-data=cephN/meta-data` | Đường dẫn tính từ thư mục hiện tại (`~/nhom7-lab/cloud-init`). virt-install đóng gói thành ISO "NoCloud" và **chỉ gắn ở lần boot đầu**; cấu hình lưu lâu dài của VM không có ổ này. |
| `--graphics none --console pty,target_type=serial` | Không cần màn hình đồ họa; xem console bằng `virsh console <vm>` (thoát: `Ctrl+]`) hoặc tab console trong virt-manager. |
| Không có `--boot uefi` | Firmware BIOS mặc định → snapshot nội bộ qcow2 hoạt động (T7.19). |

Nếu báo lỗi `--osinfo … unknown`: xem tên đúng bằng `virt-install --osinfo list | grep -i ubuntu22` rồi sửa `--osinfo ubuntu22.04` trong cả 4 lệnh.

---

## 2.6 Chờ cloud-init chạy xong (VM tự tắt)

```bash
# @kali — 5–15 phút tùy tốc độ mạng (mỗi VM tải khoảng 100–200 MB gói)
until [ -z "$(virsh list --state-running --name | grep -xE 'ceph1|ceph2|ceph3|ceph4')" ]; do
  echo "$(date +%T) còn VM đang chạy, chờ tiếp…"; sleep 15
done; echo "Cả 4 VM đã tắt"
virsh list --all
```

**Chú thích:**

- `until [ -z "$(virsh list --state-running --name | grep -xE 'ceph1|ceph2|ceph3|ceph4')" ]; do … sleep 15; done` — vòng chờ: cứ 15 giây lấy danh sách VM đang chạy (`virsh list --state-running --name`), lọc đúng 4 tên `ceph1`…`ceph4` (`grep -x`: khớp cả dòng); khi danh sách rỗng (`[ -z … ]` = "chuỗi rỗng") nghĩa là cả 4 VM đã tự tắt thì dừng chờ và in `Cả 4 VM đã tắt`. Vòng này không tự dừng nếu có lỗi: quá 20 phút thì bấm `Ctrl+C` và xem bên dưới.
- `virsh list --all` — xem trạng thái các VM (mong đợi `shut off`).

Muốn xem tiến trình của một VM: `virsh console ceph1` (thoát: `Ctrl+]`).

**✅ Kiểm tra:** `Đã tắt: ceph1 ceph2 ceph3 ceph4`; `virsh list --all` thấy 4 VM `shut off`.
Quá 20 phút mà VM chưa tắt → `virsh console <vm>`, đăng nhập `labadmin` + mật khẩu console, xem `sudo tail -50 /var/log/cloud-init-output.log`.

---

## 2.7 Kiểm cấu hình lưu của VM

```bash
# @kali
for n in ceph1 ceph2 ceph3 ceph4; do
  echo "== $n"
  virsh domblklist "$n" | awk 'NR>2 && NF {print "   disk:", $1, $2}'
  virsh dumpxml "$n" | grep -oE "<cpu mode='[^']+'|<mac address='[^']+'" | sed 's/^/   /'
  virsh dominfo "$n" | grep -E 'Max memory|CPU\(s\)' | sed 's/^/   /'
done
```

**Chú thích:**

- `virsh domblklist "$n" | awk …` — liệt kê các ổ đang gắn vào VM (mong đợi chỉ còn `vda`, `vdb`).
- `virsh dumpxml "$n" | grep -oE …` — lấy từ cấu hình VM 2 thông tin: kiểu CPU (`host-passthrough`) và địa chỉ MAC.
- `virsh dominfo "$n" | grep …` — xem RAM tối đa và số vCPU của VM.

**✅ Kiểm tra** — mỗi VM: đúng 2 dòng `disk: vda …-os.qcow2` và `disk: vdb …-osd.qcow2` (**không** còn ổ cdrom cloud-init); `<cpu mode='host-passthrough'`; MAC đúng bảng trên; RAM, vCPU đúng.
Nếu vẫn còn một ổ cdrom (ví dụ `sda`): `virsh detach-disk <vm> sda --config`.

---

## 2.8 Snapshot `s0-os-ready` (điểm quay lại trước khi cài Ceph)

```bash
# @kali — chỉ chụp khi VM đang TẮT (gotcha H3)
for n in ceph1 ceph2 ceph3 ceph4; do
  virsh snapshot-create-as --domain "$n" --name s0-os-ready \
    --description "Ubuntu 22.04 + cloud-init xong, chua co Ceph"
done
virsh snapshot-list ceph1
```

**Chú thích:**

- `virsh snapshot-create-as --domain "$n" --name s0-os-ready --description "…"` — chụp "ảnh" trạng thái ổ đĩa của từng VM (đang tắt) với tên `s0-os-ready`, để sau này quay lại được.
- `virsh snapshot-list ceph1` — xem danh sách snapshot của ceph1.

Cài Ceph hỏng nặng → tắt cả 4 VM, `virsh snapshot-revert <vm> s0-os-ready` cho **cả 4**, làm lại từ bước 03 (xem [07 – mục 2](07-operations-troubleshooting.md#2-snapshot)).

---

## 2.9 Bật ceph1–ceph3 và kiểm OS

ceph4 **để tắt** tới bước 06 (giữ RAM cho host — M2).

> Vòng chờ dưới đây dùng `ssh -o BatchMode=yes` (SSH không được hỏi gì). Khóa SSH có passphrase thì phải chạy `eval "$(ssh-agent -s)"; ssh-add` trong terminal này trước (README mục 4), nếu không vòng chờ **không bao giờ dừng**.

```bash
# @kali
for n in ceph1 ceph2 ceph3; do virsh start "$n"; done
for n in ceph1 ceph2 ceph3; do
  until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true 2>/dev/null; do sleep 3; done; echo "$n: SSH OK"
done
```

**Chú thích:**

- `for n in ceph1 ceph2 ceph3; do virsh start "$n"; done` — bật 3 VM ceph1, ceph2, ceph3.
- Vòng `for n in ceph1 ceph2 ceph3; do until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true …; do sleep 3; done; …; done` — với từng VM, cứ 3 giây thử SSH vào và chạy lệnh `true` (lệnh không làm gì), tới khi vào được thì in `cephN: SSH OK`. `ConnectTimeout=3`: mỗi lần thử chờ tối đa 3 giây; `BatchMode=yes`: không hỏi mật khẩu (chỉ dùng khóa). Quá 3 phút chưa được: bấm `Ctrl+C`, xem `virsh console <vm>`.

Tạo script kiểm node (chạy trên node qua SSH, không cần chép sang):

```bash
# @kali
cat > ~/nhom7-lab/check-node.sh <<'EOF'
echo "hostname : $(hostname)"
echo "ip       : $(ip -4 -br addr show scope global | awk '{print $1, $3}' | tr '\n' ' ')"
echo "disks    : $(lsblk -dn -o NAME,SIZE,TYPE | awk '$3=="disk"{printf "%s=%s ", $1, $2}')"
echo "swap     : $(swapon --show=NAME,SIZE --noheadings | tr '\n' ' ')"
echo "time src : $(chronyc -n sources 2>/dev/null | awk '/^\^/{print $1, $2}' | tr '\n' ' ')"
echo "podman   : $(podman --version 2>/dev/null || echo THIEU)"
echo "catatonit: $(ls /usr/libexec/podman/catatonit /usr/bin/catatonit 2>/dev/null | tr '\n' ' ')"
echo "python3  : $(python3 --version 2>&1)"
echo "lvm2     : $(command -v lvcreate >/dev/null && echo ok || echo THIEU)"
echo "cpu isa  : $(/lib64/ld-linux-x86-64.so.2 --help | grep -o 'x86-64-v[0-9] (supported' | tr '\n' ' ')"
echo "cloudinit: errors=$(sudo jq -c '.v1.errors' /var/lib/cloud/data/result.json 2>/dev/null)"
echo "hosts    : $(getent hosts "$@" | awk '{printf "%s=%s ", $2, $1}')"
EOF
for n in ceph1 ceph2 ceph3; do echo "===== $n"; ssh "$n" bash -s -- ceph1 ceph2 ceph3 ceph4 < ~/nhom7-lab/check-node.sh; done
```

**Chú thích:**

- `cat > ~/nhom7-lab/check-node.sh <<'EOF' … EOF` — ghi một script nhỏ in ra các thông tin cần kiểm của node (hostname, IP, ổ đĩa, swap, nguồn giờ, podman, CPU…). `'EOF'` có dấu nháy nên các `$(…)` trong script được giữ nguyên, chỉ chạy khi script chạy trên VM.
- `ssh "$n" bash -s -- ceph1 ceph2 ceph3 ceph4 < ~/nhom7-lab/check-node.sh` — gửi nội dung script qua SSH cho bash trên VM chạy (`bash -s`: đọc lệnh từ đầu vào); phần sau `--` là danh sách tên node truyền cho script (dùng ở dòng `hosts`).

**✅ Kiểm tra** — ví dụ với ceph1 (các node khác tương tự, khác tên/IP):

```text
hostname : ceph1
ip       : enp1s0 192.168.122.11/24
disks    : vda=20G vdb=15G
swap     : /swap.img 2G
time src : ^* 192.168.122.1
podman   : podman version 3.4.4
catatonit: /usr/libexec/podman/catatonit ...
python3  : Python 3.10.12
lvm2     : ok
cpu isa  : x86-64-v3 (supported x86-64-v2 (supported
cloudinit: errors=[]
hosts    : ceph1=192.168.122.11 ceph2=192.168.122.12 ceph3=192.168.122.13 ceph4=192.168.122.14
```

| Dòng | Không đạt thì |
|---|---|
| `ip` khác `.11–.13` | Sai MAC/reservation → kiểm bước 1.4, `virsh net-dhcp-leases default`. |
| `time src` không có `^*` | Chờ 1 phút rồi chạy lại; vẫn không có → kiểm chrony trên Kali (bước 1.6), tường lửa UDP 123. |
| `catatonit` trống | `ssh <node> sudo apt install -y catatonit` (cần cho `podman run --init`). |
| `cpu isa` không có `x86-64-v3` | VM không chạy `host-passthrough` → kiểm bước 2.7. |
| `cloudinit errors` khác `[]` | Xem `sudo cat /var/log/cloud-init-output.log` trên node. |

Tên interface (`enp1s0`) có thể khác tùy loại máy ảo; không quan trọng.

---

## ✅ Kết thúc bước 02

- [ ] 4 VM đã định nghĩa, ceph4 đang tắt, ceph1–ceph3 đang chạy
- [ ] Snapshot `s0-os-ready` có trên cả 4 VM
- [ ] `check-node.sh` đạt trên ceph1–ceph3

Tiếp theo: [03 – Cài cephadm và dựng cụm 3 node →](03-ceph-bootstrap.md)
