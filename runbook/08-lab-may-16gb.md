# 08 · Dựng lại lab trên máy Kali 16 GB (bản rút gọn, 3 VM)

[← README](README.md) · Viết 21/12/2026 cho người chưa dựng lab lần nào.

> **Mục tiêu:** tự dựng trên máy Kali của mình một cụm Ceph Tentacle 20.2.5 gồm 3 VM (ceph1, ceph2, ceph3), phục vụ đủ 3 kiểu lưu trữ (file, block, object), rồi tự chạy lại các use case (UC) đã quay trong video.
> **Chạy ở:** mọi lệnh gõ trong **một terminal Kali**. Lệnh cho VM được gửi qua SSH, không phải chuyển qua lại giữa các máy.
> **Thời gian:** khoảng 5–7 giờ, chia nhiều buổi được (mục H1 chỉ cách tắt và bật cụm giữa các buổi). **Cần Internet** từ phần B tới hết phần E.

**Độ tin cậy.** Các lệnh lấy từ runbook 01–07 và những lệnh đã chạy trên lab thực hiện chính (ngày 18/12). Riêng **mức RAM** của 3 VM và việc **chỉ dùng 3 VM** là điểm mới cho máy 16 GB, **chưa chạy thử** `[dự kiến]`. Thấy VM thiếu RAM thì xem mục H4.

---

## Mục lục

| Phần | Làm gì | Thời gian | Xong thì có gì |
|---|---|---|---|
| [0. Đọc trước](#0-đọc-trước) | Lab gồm những gì, khác lab thực hiện chính ở đâu, cách đọc lệnh | 15 phút | Biết mình sắp dựng cái gì |
| [A. Kiểm máy](#a-kiểm-máy-có-chạy-được-máy-ảo-không) | CPU có ảo hóa không, có KVM không, đủ RAM, đĩa không | 15 phút | Biết máy dựng được hay không |
| [B. Chuẩn bị Kali](#b-chuẩn-bị-kali) | Cài KVM, mạng ảo, máy chủ giờ, khóa SSH, các chương trình client | 45 phút | Kali sẵn sàng chạy VM |
| [C. Tạo 3 VM](#c-tạo-3-vm) | Tạo ceph1, ceph2, ceph3 từ ảnh Ubuntu có sẵn | 40 phút | 3 VM Ubuntu chạy, SSH được, snapshot `s0-os-ready` |
| [D. Dựng cụm Ceph](#d-dựng-cụm-ceph) | Cài Ceph, tạo cụm 3 MON, 2 MGR, 3 OSD, mở dashboard | 60 phút | Cụm `HEALTH_OK`, dashboard đăng nhập được |
| [E. Dịch vụ lưu trữ](#e-dịch-vụ-lưu-trữ-và-chuẩn-bị-cho-các-uc) | CephFS + SMB, pool EC + RGW (S3), RBD, các user, client | 90 phút | Đủ 3 kiểu lưu trữ, snapshot `lab-san-sang` |
| [F. Chạy các UC](#f-chạy-các-use-case) | UC1, UC2, UC3, UC4, UC6, UC6-V1, UC5b | 60–90 phút | Tự thấy lại kết quả như video |
| [G. Tùy chọn: UC5a](#g-tùy-chọn-uc5a-thêm-node-ceph4) | Thêm máy thứ 4 khi cụm đang chạy | 30 phút | Chỉ làm khi máy còn dư RAM |
| [H. Vận hành và sự cố](#h-vận-hành-và-xử-lý-sự-cố) | Tắt, bật cụm, quay về snapshot, lỗi hay gặp | (tra khi cần) | |
| [Phụ lục](#phụ-lục-các-giá-trị-của-lab) | Bảng tên, IP, user dùng trong lab | | |

---

## 0. Đọc trước

### 0.1 Lab gồm những gì

```
                    Máy Kali của bạn (host, 16 GB RAM)
 ┌────────────────────────────────────────────────────────────────────┐
 │ Kali 192.168.122.1: chạy KVM, phát giờ cho VM, là "máy khách"       │
 │ (smbclient, rbd, aws cli, rclone) và mở dashboard bằng trình duyệt  │
 │                  mạng ảo virbr0: 192.168.122.0/24                   │
 │   ┌─────────────────┬─────────────────┬─────────────────┐           │
 │   ceph1 .11          ceph2 .12          ceph3 .13                     │
 │   4,5 GiB, 2 vCPU    4 GiB, 2 vCPU      3 GiB, 2 vCPU                 │
 │   MON, MGR active    MON, MGR dự phòng  MON                          │
 │   MDS, OSD.0         MDS, OSD.1         OSD.2                        │
 │   RGW (S3) cổng 80   Samba (SMB) 445                                 │
 │   dashboard 8443                                                     │
 └────────────────────────────────────────────────────────────────────┘
```

| Từ | Nghĩa ngắn |
|---|---|
| **VM** | Máy ảo: một máy tính giả chạy bên trong máy Kali |
| **KVM, libvirt, `virsh`** | KVM giúp Linux chạy VM nhanh; libvirt quản lý VM; `virsh` là lệnh điều khiển libvirt |
| **MON** | Giữ "bản đồ cụm". Cần quá nửa số MON (2 trên 3) còn sống thì cụm mới chạy, gọi là **quorum** |
| **MGR** | Tiến trình quản lý: chạy dashboard và cephadm |
| **OSD** | Một tiến trình cho một ổ đĩa, nơi dữ liệu thật sự nằm |
| **MDS** | Giữ "mục lục" của CephFS: tên file, thư mục, quyền |
| **RGW** | Cổng S3 của Ceph (object) |
| **Samba** | Cổng SMB (thư mục chia sẻ kiểu Windows), cất file vào CephFS |
| **pool, PG** | Pool là vùng chứa có chính sách riêng (3 bản sao hay EC). PG là nhóm nhỏ trong pool, Ceph dùng để chia dữ liệu lên các OSD |
| **cephadm** | Công cụ cài Ceph: mỗi tiến trình Ceph chạy trong một container (podman) |
| **snapshot** | "Ảnh chụp" ổ đĩa của VM; làm hỏng thì quay về đúng lúc chụp |

### 0.2 Khác lab thực hiện chính ở đâu và vì sao

| | Lab thực hiện chính | Lab này | Vì sao |
|---|---|---|---|
| RAM máy host | 24 GB | 16 GB | Máy của bạn |
| Số VM | 4 (ceph4 thêm ở UC5) | 3; ceph4 chỉ là tùy chọn ở phần G | 4 VM cần 16 GiB, bằng toàn bộ RAM máy, Kali không còn chỗ chạy |
| RAM từng VM | 5 / 4,5 / 3,5 GiB | 4,5 / 4 / 3 GiB | Tổng 11,5 GiB, chừa khoảng 4 GB cho Kali và trình duyệt |
| Cách gõ lệnh | Mở shell root trên ceph1, chuyển qua lại với Kali | Mọi lệnh gõ trên Kali, lệnh cho ceph1 viết dạng `ssh ceph1 sudo …` | Một terminal duy nhất, khó gõ nhầm máy (lỗi đã gặp ngày 18/11) |
| Chuẩn bị ceph4 chạy không cần Internet (runbook 06) | Có | Bỏ | Tốn thời gian, chỉ cần cho buổi demo thật |
| UC4 tầng 2 (IAM group) | Không làm | Không làm | Nhóm chốt bỏ ngày 18/12 |

Tên máy, IP, tên pool, tên bucket **giữ đúng như lab thực hiện chính**, nên lệnh trong video và trong tài liệu nhóm dùng lại được.

### 0.3 Cách đọc lệnh trong file này

- Mọi khối lệnh **chạy trong terminal Kali**. Dòng đầu mỗi khối ghi `# @kali`.
- `ssh ceph1 sudo <lệnh>`: chạy `<lệnh>` trên ceph1 bằng quyền root rồi in kết quả về Kali.
- Khối bắt đầu bằng `ssh ceph1 sudo bash -s <<'EOF'` và kết thúc bằng dòng `EOF`: **cả đoạn ở giữa** được gửi sang ceph1 và chạy bằng root. Chép và dán **cả khối, kể cả dòng `EOF` cuối**.
- Ngay dưới mỗi khối có **Chú thích**: lệnh làm gì và vì sao phải chạy. Đọc trước khi dán.
- **Kết quả đúng** ghi sau dấu ✅. Ra khác thì dừng lại, xem mục H5 trước khi làm tiếp.
- Phần sau dấu `#` ở cuối dòng là ghi chú, không chạy.

**Mỗi lần mở terminal mới**, gõ 3 lệnh này trước:

```bash
# @kali
bash
set +H
eval "$(ssh-agent -s)"; ssh-add
```

**Chú thích:**

- `bash`: Kali mặc định dùng shell zsh. File này viết theo bash, giống trong VM, nên chuyển sang bash để lệnh chạy đúng (zsh hiểu một số ký tự khác).
- `set +H`: tắt tính năng biến dấu `!` thành "lệnh cũ". Không tắt thì mật khẩu hay chuỗi có `!` làm lệnh hỏng.
- `eval "$(ssh-agent -s)"; ssh-add`: nạp khóa SSH vào bộ nhớ. Khóa tạo ở B7 không có mật khẩu nên lệnh không hỏi gì. Trước bước B7 chưa có khóa thì lệnh báo lỗi, bỏ qua được.

**Quan sát trên dashboard.** Từ phần D trở đi, mở dashboard (giao diện web của Ceph) bên cạnh terminal. Sau mỗi bước có dòng 👀 chỉ chỗ nên nhìn. Nhìn terminal và dashboard cùng lúc giúp hiểu lệnh vừa chạy đã thay đổi gì trong cụm. Tên mục trên menu có thể hơi khác tùy bản; tìm mục gần nghĩa nhất.

---

## A. Kiểm máy có chạy được máy ảo không

> **Phần này làm gì:** kiểm CPU có hỗ trợ ảo hóa, Kali có chạy thẳng trên máy thật, RAM và đĩa có đủ không. **Xong thì có gì:** biết chắc máy dựng được lab, trước khi tốn thời gian cài.

```bash
# @kali
systemd-detect-virt
lscpu | grep -E 'Model name|^CPU\(s\)|Virtualization'
grep -Ec '(vmx|svm)' /proc/cpuinfo
ls -l /dev/kvm
/lib64/ld-linux-x86-64.so.2 --help | grep -E 'x86-64-v[234]'
free -h
df -h /
```

**Chú thích:**

- `systemd-detect-virt`: cho biết Kali đang chạy trên máy thật (`none`) hay bên trong một máy ảo khác (`oracle`, `vmware`, `kvm`…). Lab cần Kali **cài thẳng trên máy thật**: Kali chạy trong VirtualBox hay VMware thì phải chạy "máy ảo trong máy ảo", rất chậm và thường không chạy được.
- `lscpu | grep …`: in tên CPU, số luồng và kiểu ảo hóa (`VT-x` của Intel, `AMD-V` của AMD).
- `grep -Ec '(vmx|svm)' /proc/cpuinfo`: đếm cờ ảo hóa của CPU. Lớn hơn 0 là CPU có ảo hóa **và** đang được bật trong BIOS.
- `ls -l /dev/kvm`: file `/dev/kvm` là "cửa" để chương trình dùng KVM. Có file này là kernel đã nạp KVM.
- `/lib64/ld-linux-x86-64.so.2 --help | grep …`: hỏi CPU đạt "mức tập lệnh" nào. Ceph 20 được biên dịch cho mức **x86-64-v2** trở lên; CPU thấp hơn thì tiến trình Ceph chết ngay khi chạy.
- `free -h`, `df -h /`: xem RAM và chỗ trống trên đĩa.

✅ **Kết quả đúng:**

| Dòng | Phải thấy | Không đạt thì |
|---|---|---|
| `systemd-detect-virt` | `none` | Kali đang chạy trong máy ảo: cần cài Kali thẳng lên máy (dual-boot) |
| Số đếm `vmx`/`svm` | lớn hơn 0 | Vào BIOS bật ảo hóa (xem dưới), rồi chạy lại |
| `/dev/kvm` | có file, kiểu `crw-rw----+ 1 root kvm` | Bật ảo hóa trong BIOS; vẫn không có thì `sudo modprobe kvm_intel` (Intel) hoặc `sudo modprobe kvm_amd` (AMD) |
| Mức tập lệnh | có dòng `x86-64-v2 (supported, searched)` | CPU quá cũ cho Ceph 20, không dựng được |
| `CPU(s)` | từ 4 trở lên | 3 VM dùng 6 vCPU; máy 4 luồng vẫn chạy nhưng chậm |
| RAM `total` | khoảng 15 GiB trở lên | Ít hơn thì không đủ cho 3 VM |
| Đĩa `/` còn trống (`Avail`) | 60 GB trở lên | Dọn bớt, hoặc dùng phân vùng khác (xem B3) |

**Bật ảo hóa trong BIOS** (khi số đếm bằng 0): khởi động lại máy, bấm phím vào BIOS (thường là `F2`, `F10`, `Del` hoặc `Esc`, tùy hãng). Tìm mục tên **Intel Virtualization Technology**, **Intel VT-x**, **SVM Mode** hoặc **AMD-V**, thường nằm trong *Advanced* hoặc *CPU Configuration*. Chuyển sang **Enabled**, lưu (thường `F10`), khởi động lại vào Kali rồi chạy lại khối trên.

---

## B. Chuẩn bị Kali

> **Phần này làm gì:** cài phần mềm chạy VM, tạo mạng ảo có IP cố định cho từng VM, cho Kali phát giờ cho các VM, tạo khóa SSH, cài các chương trình client cho UC. **Xong thì có gì:** Kali sẵn sàng tạo VM. **Cần Internet.**

### B1. Cài KVM và libvirt

```bash
# @kali
sudo apt update
sudo apt install -y qemu-system-x86 qemu-utils libvirt-daemon-system libvirt-clients \
                    virtinst virt-manager xorriso curl jq openssl
sudo usermod -aG libvirt,kvm "$USER"
sudo systemctl enable --now libvirtd
mkdir -p ~/nhom7-lab ~/.config/libvirt
echo 'uri_default = "qemu:///system"' > ~/.config/libvirt/libvirt.conf
```

**Chú thích:**

- `sudo apt install -y …`: cài QEMU (chạy VM), `qemu-utils` (lệnh `qemu-img` tạo ổ ảo), libvirt và `virsh` (quản lý VM), `virtinst` (lệnh `virt-install` tạo VM), `virt-manager` (giao diện đồ họa, để xem VM nếu muốn), `xorriso` (đóng gói cấu hình cho VM lần đầu khởi động), `curl`, `jq` (đọc dữ liệu JSON), `openssl`.
- `sudo usermod -aG libvirt,kvm "$USER"`: cho user của bạn vào nhóm `libvirt` và `kvm`, để dùng `virsh` không cần `sudo`.
- `sudo systemctl enable --now libvirtd`: bật dịch vụ libvirt ngay và cho nó tự chạy mỗi lần khởi động máy.
- `mkdir -p ~/nhom7-lab`: thư mục làm việc của lab trên Kali. Mọi file của lab (cấu hình VM, file mật khẩu SMB, file thử) nằm ở đây.
- Dòng `echo 'uri_default = …'`: bắt `virsh` luôn nối vào libvirt **của hệ thống**, nơi chứa VM của lab. Không có dòng này, `virsh` chạy không `sudo` sẽ nhìn vào một libvirt riêng của user, trống trơn, và báo "không thấy VM", "không thấy mạng default".

**Đăng xuất rồi đăng nhập lại** để nhóm mới có hiệu lực. Mở terminal mới, gõ 3 lệnh đầu terminal ở mục 0.3, rồi kiểm:

```bash
# @kali
id -nG | tr ' ' '\n' | grep -xE 'libvirt|kvm'
virsh uri
sudo virt-host-validate qemu | grep -E 'hardware virtualization|/dev/kvm'
```

✅ In ra 2 dòng `libvirt`, `kvm`; `virsh uri` ra `qemu:///system`; 2 dòng kiểm đều `PASS`.

Nếu báo không có `libvirtd.service`: `sudo systemctl enable --now virtqemud.socket virtnetworkd.socket virtstoraged.socket` (libvirt bản mới tách dịch vụ thành nhiều phần).

### B2. Thư mục chứa ổ đĩa ảo `/data`

Lab thực hiện chính để ổ VM trong phân vùng riêng `/data`. Trên máy của bạn, chỉ cần một thư mục tên `/data` nằm trên phân vùng còn **60 GB trở lên**.

```bash
# @kali
df -h /
sudo mkdir -p /data/libvirt/images /data/libvirt/base
df -h /data
```

**Chú thích:**

- `df -h /`: xem phân vùng gốc còn trống bao nhiêu.
- `sudo mkdir -p /data/libvirt/images /data/libvirt/base`: tạo 2 thư mục. `images` chứa ổ đĩa của các VM, `base` chứa ảnh Ubuntu gốc tải về. Dùng đúng đường dẫn này để mọi lệnh phía sau chạy được mà không phải sửa.

✅ `df -h /data` còn trống (`Avail`) từ 60 GB. Ổ VM là kiểu **cấp dần** (thin): 3 VM khai báo tổng 105 GB nhưng chỉ chiếm chỗ thật khi có dữ liệu, khoảng 30–40 GB kể cả snapshot.

> Nếu máy có phân vùng khác rộng hơn (ví dụ gắn ở `/home`), có thể tạo `/data` là đường dẫn trỏ sang đó: `sudo mkdir -p /home/data && sudo ln -s /home/data /data`, rồi chạy lại lệnh `mkdir` ở trên.

### B3. Mạng ảo và IP cố định cho từng VM

```bash
# @kali
virsh net-autostart default
virsh net-info default | grep -q '^Active:.*yes' || virsh net-start default
virsh net-dumpxml default | grep -E "<ip |<range "
for i in 1 2 3 4; do
  virsh net-update default add-last ip-dhcp-host "<host mac='52:54:00:ce:00:1$i' name='ceph$i' ip='192.168.122.1$i'/>" --live --config
done
virsh net-dumpxml default | grep "<host "
```

**Chú thích:**

- `virsh net-autostart default` và dòng `net-start`: bật mạng ảo `default` (do libvirt tạo sẵn) và cho nó tự bật khi khởi động máy. Mạng này có cầu nối `virbr0`, cấp IP tự động (DHCP) và cho VM ra Internet qua Kali.
- `virsh net-dumpxml default | grep …`: xem dải IP của mạng.
- Vòng `for i in 1 2 3 4`: thêm 4 luật DHCP "máy có địa chỉ MAC này luôn nhận IP này": ceph1 nhận `.11`, ceph2 `.12`, ceph3 `.13`, ceph4 `.14`. **Vì sao cần IP cố định:** Ceph ghi IP của từng máy vào bản đồ cụm; IP đổi sau mỗi lần khởi động là cụm hỏng. ceph4 được giữ chỗ sẵn cho phần G, không tốn gì.

✅ Dòng `<ip address='192.168.122.1' …>`; 4 dòng `<host mac='52:54:00:ce:00:1x' name='cephx' ip='192.168.122.1x'/>`.

- Báo `Network not found … 'default'`: chạy `virsh net-define /usr/share/libvirt/networks/default.xml` rồi chạy lại khối.
- Báo `there is an existing dhcp host entry`: luật đã có từ lần chạy trước, bỏ qua được.
- Dải IP không phải `192.168.122.x`: mạng của bạn khác, phải đổi mọi IP trong file này. Hỏi người đã dựng lab trước khi làm tiếp.

### B4. Tên máy trên Kali

```bash
# @kali
sudo sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' /etc/hosts
printf '# BEGIN nhom7-lab\n192.168.122.11 ceph1\n192.168.122.12 ceph2\n192.168.122.13 ceph3\n192.168.122.14 ceph4\n# END nhom7-lab\n' | sudo tee -a /etc/hosts
getent hosts ceph1
```

**Chú thích:**

- Dòng `sed`: xóa khối cũ (nếu từng chạy), để chạy lại không bị trùng.
- Dòng `printf … | sudo tee -a /etc/hosts`: ghi thêm vào `/etc/hosts` 4 dòng "IP tên-máy". Nhờ vậy gõ `ssh ceph1` thay vì nhớ IP.

✅ `192.168.122.11  ceph1`.

### B5. Kali phát giờ cho các VM

```bash
# @kali
sudo apt install -y chrony
sudo mkdir -p /etc/chrony/conf.d
printf 'allow 192.168.122.0/24\nlocal stratum 10\n' | sudo tee /etc/chrony/conf.d/nhom7-lab.conf
grep -E '^[[:space:]]*confdir' /etc/chrony/chrony.conf
sudo systemctl enable chrony && sudo systemctl restart chrony
sudo ss -ulpn | grep -E ':123[[:space:]]'
```

**Chú thích:**

- **Vì sao cần:** Ceph báo lỗi khi giờ giữa các MON lệch quá 0,05 giây, và S3 từ chối yêu cầu khi giờ lệch quá 15 phút. Cho mọi VM lấy giờ từ cùng một nguồn là Kali thì giờ luôn khớp, kể cả khi mất Internet.
- `allow 192.168.122.0/24`: cho các VM hỏi giờ Kali. `local stratum 10`: mất Internet vẫn phát giờ của chính Kali.
- `grep … confdir`: kiểm file cấu hình chính có đọc thư mục `conf.d`. Không in ra dòng `confdir /etc/chrony/conf.d` thì chép 2 dòng `allow …` và `local stratum 10` vào cuối `/etc/chrony/chrony.conf`.
- `ss -ulpn | grep ':123'`: xem chrony đã mở cổng UDP 123 (cổng giờ).

✅ Có dòng `chronyd` nghe cổng `:123`.

### B6. Khóa SSH để vào các VM

```bash
# @kali
[ -f ~/.ssh/id_ed25519 ] || ssh-keygen -t ed25519 -N '' -f ~/.ssh/id_ed25519 -C kali@nhom7-lab
mkdir -p ~/.ssh && chmod 700 ~/.ssh && touch ~/.ssh/config && chmod 600 ~/.ssh/config
sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' ~/.ssh/config
printf '# BEGIN nhom7-lab\nHost ceph1 ceph2 ceph3 ceph4\n    User labadmin\n    IdentityFile ~/.ssh/id_ed25519\n    StrictHostKeyChecking accept-new\n    ServerAliveInterval 30\n# END nhom7-lab\n' >> ~/.ssh/config
ssh -G ceph1 | grep -E '^(user|hostname) '
```

**Chú thích:**

- Dòng `ssh-keygen`: nếu chưa có khóa SSH thì tạo một cặp khóa (khóa riêng giữ trên Kali, khóa công khai sẽ gắn vào VM). Không đặt mật khẩu cho khóa (`-N ''`) để các vòng lệnh tự động không bị hỏi.
- Dòng `printf … >> ~/.ssh/config`: khi gõ `ssh ceph1` thì tự dùng user `labadmin` và khóa vừa tạo, tự nhận khóa của VM ở lần đầu, giữ kết nối sống (gửi tín hiệu mỗi 30 giây, quan trọng vì có lệnh chạy vài phút).
- Khóa đã có từ trước và **có** mật khẩu: lệnh không tạo khóa mới. Khi đó mỗi terminal phải chạy `eval "$(ssh-agent -s)"; ssh-add` (mục 0.3), nếu không các vòng chờ phía sau sẽ chờ mãi.

✅ `user labadmin`, `hostname ceph1`.

### B7. Cài các chương trình client cho UC

```bash
# @kali
sudo apt update
for p in smbclient ceph-common awscli python3-boto3 rclone unzip; do
  printf '%-14s %s\n' "$p" "$(apt-cache policy "$p" | awk '/Candidate:/ {print $2}')"
done
```

**Chú thích:** xem kho Kali có những gói nào. Mỗi gói một dòng: có số phiên bản là có, `(none)` là không có. Kho Kali thay đổi liên tục nên có lúc thiếu một gói (hay gặp nhất là `rclone`).

Cài các gói **có** (bỏ khỏi dòng dưới gói nào vừa thấy `(none)`; `apt` gặp một gói không có là dừng cả lệnh):

```bash
# @kali
sudo apt install -y smbclient ceph-common awscli python3-boto3 rclone unzip
```

**Chú thích:** `smbclient` cho UC1 (thư mục chia sẻ SMB); `ceph-common` cho UC2 (lệnh `rbd` gắn ổ đĩa); `awscli`, `python3-boto3`, `rclone` là 3 chương trình nói giao thức S3 cho UC3–UC6.

Nếu `rclone` là `(none)`, cài bản chính thức (tải về, kiểm mã SHA256 rồi mới cài):

```bash
# @kali
cd "$(mktemp -d)"
RV=$(curl -fsSL https://downloads.rclone.org/version.txt | awk '{print $2}'); echo "$RV"
curl -fLO "https://downloads.rclone.org/$RV/rclone-$RV-linux-amd64.zip"
curl -fsSL "https://downloads.rclone.org/$RV/SHA256SUMS" | grep " rclone-$RV-linux-amd64.zip\$" | sha256sum -c - \
  && unzip -q "rclone-$RV-linux-amd64.zip" && sudo install -m 755 "rclone-$RV-linux-amd64/rclone" /usr/local/bin/rclone
cd ~/nhom7-lab
```

Nếu `awscli` là `(none)`, cài AWS CLI v2:

```bash
# @kali
cd "$(mktemp -d)" && curl -fsSLo awscliv2.zip "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" && unzip -q awscliv2.zip && sudo ./aws/install
cd ~/nhom7-lab
```

Kiểm cả 5:

```bash
# @kali
smbclient --version
apt-cache policy ceph-common | sed -n 2p
modinfo rbd >/dev/null && echo "có module rbd"
aws --version
rclone version | head -1
python3 -c 'import boto3; print("boto3", boto3.__version__)'
```

✅ Mọi dòng in ra phiên bản, không báo lỗi. `ceph-common` phải từ **20.2.4** trở lên: bản thấp hơn không hiểu kiểu khóa `aes256k` của cụm Tentacle. `aws` từ 2.13 (hoặc 1.29) trở lên.

### B8. Không cho laptop ngủ

```bash
# @kali
sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
```

**Chú thích:** laptop ngủ thì các VM đứng hình và giờ bị lệch, cụm báo lỗi khi thức dậy. Lệnh này khóa chế độ ngủ. Học xong muốn bật lại: thay `mask` bằng `unmask`. Trong cài đặt nguồn điện, chọn "đóng nắp thì chỉ tắt màn hình".

---

## C. Tạo 3 VM

> **Phần này làm gì:** tải ảnh Ubuntu 22.04 dựng sẵn (cloud image), tạo 3 VM từ đó. Lần khởi động đầu, chương trình cloud-init trong ảnh tự đặt tên máy, tạo user, gắn khóa SSH, cài phần mềm Ceph cần, rồi **tự tắt VM** để báo đã xong. **Xong thì có gì:** 3 VM Ubuntu giống hệt nhau, đúng IP, SSH được, snapshot `s0-os-ready`. **Cần Internet.**

### C1. Tải ảnh Ubuntu và tạo ổ đĩa

```bash
# @kali
if ! virsh pool-info data-pool >/dev/null 2>&1; then
  virsh pool-define-as data-pool dir --target /data/libvirt/images
  virsh pool-build data-pool; virsh pool-start data-pool; virsh pool-autostart data-pool
fi
cd /data/libvirt/base
[ -f ubuntu-22.04-server-cloudimg-amd64.img ] || sudo curl -fL -o ubuntu-22.04-server-cloudimg-amd64.img https://cloud-images.ubuntu.com/releases/jammy/release/ubuntu-22.04-server-cloudimg-amd64.img
curl -fsSL https://cloud-images.ubuntu.com/releases/jammy/release/SHA256SUMS | grep " \*ubuntu-22.04-server-cloudimg-amd64.img\$" | sudo sha256sum -c -
for n in ceph1 ceph2 ceph3; do
  if [ -e "/data/libvirt/images/$n-os.qcow2" ]; then echo "BỎ QUA $n: đã có ổ"; continue; fi
  sudo qemu-img convert -f qcow2 -O qcow2 ubuntu-22.04-server-cloudimg-amd64.img "/data/libvirt/images/$n-os.qcow2"
  sudo qemu-img resize "/data/libvirt/images/$n-os.qcow2" 20G
  sudo qemu-img create -f qcow2 "/data/libvirt/images/$n-osd.qcow2" 15G
done
virsh pool-refresh data-pool; cd ~/nhom7-lab
virsh vol-list data-pool
```

**Chú thích:**

- Khối `if … pool-define-as …`: khai báo thư mục `/data/libvirt/images` với libvirt (gọi là storage pool), để libvirt và virt-manager quản lý các ổ trong đó. Chỉ làm khi chưa có.
- Dòng `curl -fL -o …img`: tải ảnh Ubuntu 22.04 dựng sẵn (khoảng 700 MB). Đây là ổ đĩa Ubuntu đã cài xong, không phải đĩa cài đặt, nên khỏi phải bấm qua trình cài 3 lần.
- Dòng `sha256sum -c -`: so mã kiểm tra với trang chính thức của Ubuntu. `OK` là file không hỏng, không bị sửa.
- Vòng `for n in ceph1 ceph2 ceph3`: mỗi VM có 2 ổ. Ổ `-os` (20 GB) chép từ ảnh Ubuntu, chứa hệ điều hành. Ổ `-osd` (15 GB) **để trống hoàn toàn**: Ceph chỉ nhận ổ chưa có gì để biến thành OSD.

✅ `ubuntu-22.04-server-cloudimg-amd64.img: OK`; `vol-list` có 6 file `ceph1-os.qcow2`, `ceph1-osd.qcow2`… `ceph3-osd.qcow2`.

### C2. Viết cấu hình lần khởi động đầu (cloud-init)

Đặt mật khẩu cho user `labadmin` trong VM. Mật khẩu chỉ dùng khi SSH hỏng, phải đăng nhập bằng màn hình console của VM:

```bash
# @kali
printf 'Mật khẩu console cho user labadmin trên VM (không hiện khi gõ): '; read -rs VM_PW; echo
VM_PW_HASH=$(printf '%s' "$VM_PW" | openssl passwd -6 -stdin); unset VM_PW
SSH_PUB=$(cat ~/.ssh/id_ed25519.pub)
echo "${VM_PW_HASH:0:3}... | ${SSH_PUB:0:20}..."
```

**Chú thích:**

- `read -rs VM_PW`: đọc mật khẩu bạn gõ, không hiện chữ trên màn hình.
- `openssl passwd -6`: biến mật khẩu thành chuỗi băm (VM chỉ cần bản băm để kiểm), rồi `unset` xóa mật khẩu gốc khỏi bộ nhớ terminal.
- `SSH_PUB=$(cat ~/.ssh/id_ed25519.pub)`: đọc khóa SSH **công khai** để gắn vào VM.
- Dòng `echo`: chỉ in vài ký tự đầu để kiểm đã có giá trị. ✅ `$6$... | ssh-ed25519 AAAA...`

Sinh cấu hình cho 4 máy (ceph4 chỉ dùng nếu làm phần G). **Chạy trong cùng terminal** với khối trên, vì cần 2 biến vừa tạo:

```bash
# @kali
for n in ceph1 ceph2 ceph3 ceph4; do
  d=~/nhom7-lab/cloud-init/$n; mkdir -p "$d"
  printf 'instance-id: %s-%s\nlocal-hostname: %s\n' "$n" "$(date +%Y%m%d%H%M%S)" "$n" > "$d/meta-data"
  cat > "$d/user-data" <<EOF
#cloud-config
hostname: ${n}
manage_etc_hosts: false
timezone: Asia/Ho_Chi_Minh
users:
  - name: labadmin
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
packages: [podman, catatonit, lvm2, chrony, python3, qemu-guest-agent, jq, curl]
write_files:
  - path: /etc/hosts
    permissions: "0644"
    content: |
      127.0.0.1 localhost
      ::1 localhost ip6-localhost ip6-loopback
      192.168.122.11 ceph1
      192.168.122.12 ceph2
      192.168.122.13 ceph3
      192.168.122.14 ceph4
  - path: /etc/chrony/chrony.conf.lab
    permissions: "0644"
    content: |
      server 192.168.122.1 iburst minpoll 2 maxpoll 4
      driftfile /var/lib/chrony/chrony.drift
      makestep 1 -1
      rtcsync
runcmd:
  - [cp, /etc/chrony/chrony.conf.lab, /etc/chrony/chrony.conf]
  - [systemctl, restart, chrony]
  - [touch, /etc/cloud/cloud-init.disabled]
power_state:
  mode: poweroff
  timeout: 120
  condition: true
EOF
done
for n in ceph1 ceph2 ceph3 ceph4; do
  python3 -c 'import sys,yaml; d=yaml.safe_load(open(sys.argv[1])); print(d["hostname"], "OK,", len(d["packages"]), "gói")' ~/nhom7-lab/cloud-init/$n/user-data
done
```

**Chú thích:** với mỗi máy, ghi 2 file cấu hình vào `~/nhom7-lab/cloud-init/<tên-máy>/`. Vòng cuối dùng Python đọc thử để chắc cú pháp đúng. Ý nghĩa các phần quan trọng:

| Phần | Vì sao |
|---|---|
| `users: labadmin`, `ssh_authorized_keys`, `ssh_pwauth: false` | Tạo user `labadmin`, chỉ cho SSH bằng khóa của Kali, không cho đoán mật khẩu qua mạng |
| `sudo: NOPASSWD` | Lệnh `ssh ceph1 sudo …` chạy không bị hỏi mật khẩu. Chỉ dùng cho lab |
| `swap` 2 GiB | VM thiếu RAM trong chốc lát thì dùng tạm đĩa, không bị tắt tiến trình ngay. Quan trọng vì RAM của lab này thấp |
| `packages: podman, catatonit, lvm2, chrony, python3` | Những thứ cephadm cần trên mỗi máy |
| `/etc/hosts` | Các VM biết tên và IP của nhau |
| `chrony.conf.lab` → `runcmd cp` | Chỉ lấy giờ từ Kali (`192.168.122.1`). `makestep 1 -1`: giờ lệch hơn 1 giây là chỉnh ngay, kể cả sau khi quay về snapshot |
| `cloud-init.disabled` | cloud-init chỉ chạy một lần, lần khởi động sau không đổi gì nữa |
| `power_state: poweroff` | Cài xong VM **tự tắt**: dấu hiệu rõ ràng là đã xong |

✅ `ceph1 OK, 8 gói` … `ceph4 OK, 8 gói`.

### C3. Tạo 3 VM

```bash
# @kali
cd ~/nhom7-lab/cloud-init
for spec in ceph1:4608 ceph2:4096 ceph3:3072; do
  n=${spec%%:*}; ram=${spec##*:}; i=${n#ceph}
  sudo virt-install --connect qemu:///system --name "$n" --memory "$ram" --vcpus 2 \
    --cpu host-passthrough --osinfo ubuntu22.04 --import \
    --disk path=/data/libvirt/images/$n-os.qcow2,format=qcow2,bus=virtio,discard=unmap \
    --disk path=/data/libvirt/images/$n-osd.qcow2,format=qcow2,bus=virtio,discard=unmap \
    --network network=default,model=virtio,mac=52:54:00:ce:00:1$i \
    --cloud-init user-data=$n/user-data,meta-data=$n/meta-data \
    --graphics none --console pty,target_type=serial --noautoconsole
done
cd ~/nhom7-lab
```

**Chú thích:**

- Vòng `for spec in ceph1:4608 …`: tạo lần lượt 3 VM; phần sau dấu `:` là RAM tính bằng MiB (4608 = 4,5 GiB, 4096 = 4 GiB, 3072 = 3 GiB). `${spec%%:*}` lấy tên máy, `${spec##*:}` lấy số RAM, `${n#ceph}` lấy số thứ tự để ghép MAC.
- **Vì sao chia RAM như vậy:** ceph1 gánh nhiều nhất (MON, MGR đang chạy dashboard, MDS, OSD, RGW); ceph2 có MON, MGR dự phòng, MDS, OSD, Samba; ceph3 chỉ có MON và OSD. Mỗi OSD được đặt mục tiêu 2 GiB RAM (mục D3) `[dự kiến]`.
- `--cpu host-passthrough`: VM thấy đúng tập lệnh của CPU thật. CPU ảo kiểu chung có thể thiếu tập lệnh mà Ceph cần, tiến trình sẽ chết với lỗi "Illegal instruction".
- `--import`: khởi động thẳng từ ổ có sẵn, không chạy trình cài.
- `discard=unmap`: khi xóa dữ liệu trong VM, file ổ trên Kali có thể co lại.
- `mac=52:54:00:ce:00:1$i`: đúng MAC đã giữ chỗ ở B3, nên VM nhận đúng IP cố định.
- `--cloud-init …`: gắn cấu hình C2 vào lần khởi động đầu.
- `--graphics none … --noautoconsole`: không mở cửa sổ màn hình; xem bằng `virsh console ceph1` nếu cần (thoát bằng `Ctrl+]`).

Báo `--osinfo … unknown`: chạy `virt-install --osinfo list | grep -i ubuntu22`, thay `ubuntu22.04` bằng tên in ra.

### C4. Chờ cài xong (VM tự tắt) rồi chụp snapshot

```bash
# @kali — thường 5–15 phút
until [ -z "$(virsh list --state-running --name | grep -xE 'ceph1|ceph2|ceph3')" ]; do
  echo "$(date +%T) còn VM đang cài, chờ tiếp…"; sleep 15
done; echo "Cả 3 VM đã tự tắt"
for n in ceph1 ceph2 ceph3; do virsh domblklist "$n" | awk 'NR>2 && NF {print "'$n'", $1, $2}'; done
for n in ceph1 ceph2 ceph3; do virsh snapshot-create-as --domain "$n" --name s0-os-ready --description "Ubuntu xong, chua co Ceph"; done
```

**Chú thích:**

- Vòng `until …`: cứ 15 giây xem còn VM nào đang chạy; cả 3 tự tắt là cloud-init đã cài xong.
- Vòng `domblklist`: mỗi VM chỉ còn 2 ổ `vda`, `vdb`. Nếu còn ổ thứ ba (ví dụ `sda`, là ổ cấu hình lần đầu), gỡ bằng `virsh detach-disk <vm> sda --config`.
- Vòng `snapshot-create-as … s0-os-ready`: chụp "ảnh" ổ đĩa lúc Ubuntu đã sẵn sàng, chưa có Ceph. Cài Ceph hỏng thì quay về đây (mục H3), khỏi tạo lại VM. **Chỉ chụp khi VM đang tắt.**

✅ Mỗi VM 2 dòng `vda …-os.qcow2`, `vdb …-osd.qcow2`; 3 dòng `Domain snapshot s0-os-ready created`.

Quá 20 phút mà chưa tắt: `virsh console ceph1`, đăng nhập `labadmin` bằng mật khẩu ở C2, xem `sudo tail -50 /var/log/cloud-init-output.log`.

### C5. Bật 3 VM và kiểm

```bash
# @kali
for n in ceph1 ceph2 ceph3; do virsh start "$n"; done
for n in ceph1 ceph2 ceph3; do
  until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true 2>/dev/null; do sleep 3; done; echo "$n: SSH OK"
done
cat > ~/nhom7-lab/check-node.sh <<'EOF'
echo "hostname : $(hostname)"
echo "ip       : $(ip -4 -br addr show scope global | awk '{print $3}')"
echo "disks    : $(lsblk -dn -o NAME,SIZE,TYPE | awk '$3=="disk"{printf "%s=%s ", $1, $2}')"
echo "ram      : $(free -h | awk '/^Mem/ {print $2}')  swap: $(swapon --show=SIZE --noheadings)"
echo "time src : $(chronyc -n sources 2>/dev/null | awk '/^\^/{print $1, $2}' | tr '\n' ' ')"
echo "podman   : $(podman --version 2>/dev/null || echo THIEU)"
echo "cpu isa  : $(/lib64/ld-linux-x86-64.so.2 --help | grep -o 'x86-64-v[0-9] (supported' | tr '\n' ' ')"
EOF
for n in ceph1 ceph2 ceph3; do echo "===== $n"; ssh "$n" bash -s < ~/nhom7-lab/check-node.sh; done
```

**Chú thích:**

- Vòng `until ssh … true`: cứ 3 giây thử SSH vào VM (chạy lệnh `true`, không làm gì) tới khi vào được. `BatchMode=yes`: không cho SSH hỏi gì; khóa có mật khẩu mà chưa `ssh-add` thì vòng này chờ mãi.
- File `check-node.sh`: script nhỏ in các thông tin cần kiểm của một máy. `ssh "$n" bash -s < …` gửi script sang VM để chạy, không cần chép file.

✅ Ví dụ ceph1:

```text
hostname : ceph1
ip       : 192.168.122.11/24
disks    : vda=20G vdb=15G
ram      : 4.3Gi  swap: 2G
time src : ^* 192.168.122.1
podman   : podman version 3.4.4
cpu isa  : x86-64-v3 (supported x86-64-v2 (supported
```

| Không đạt | Làm gì |
|---|---|
| IP không phải `.11`/`.12`/`.13` | MAC không khớp luật DHCP: xem lại B3, `virsh domiflist ceph1` |
| `time src` không có `^*` | Chờ 1 phút rồi chạy lại; vẫn không có thì kiểm chrony trên Kali (B5) |
| `cpu isa` không có `x86-64-v2` | VM không chạy `host-passthrough`: xem lại C3 |

---

## D. Dựng cụm Ceph

> **Phần này làm gì:** cài công cụ cephadm đúng bản 20.2.5 lên ceph1, tạo cụm (bootstrap), thêm ceph2 và ceph3, chạy 3 MON, 2 MGR, 3 OSD. **Xong thì có gì:** cụm `HEALTH_OK` và dashboard đăng nhập được. **Cần Internet** (mỗi VM tải image Ceph khoảng 1,5 GB).

### D1. Cài cephadm và kéo image Ceph về ceph1

```bash
# @kali
ssh ceph1 sudo bash -s <<'EOF'
set -e
curl -fsSL -o /root/cephadm https://download.ceph.com/rpm-20.2.5/el9/noarch/cephadm
chmod +x /root/cephadm
/root/cephadm add-repo --version 20.2.5
/root/cephadm install cephadm ceph-common
ceph --version
podman pull quay.io/ceph/ceph:v20.2.5
cephadm check-host
EOF
```

**Chú thích:**

- `ssh ceph1 sudo bash -s <<'EOF' … EOF`: gửi cả đoạn ở giữa sang ceph1 và chạy bằng root. `set -e`: một lệnh lỗi là dừng ngay, không chạy tiếp lệnh sau trên nền hỏng.
- `curl … /root/cephadm`: tải công cụ cephadm **đúng bản 20.2.5** từ trang chính thức của Ceph. Không dùng `apt install cephadm` của Ubuntu: kho Ubuntu 22.04 chỉ có Ceph 17, bản cũ.
- `add-repo --version 20.2.5` rồi `install cephadm ceph-common`: thêm kho gói Ceph 20.2.5 và cài các lệnh `ceph`, `rbd`, `radosgw-admin` lên ceph1.
- `podman pull quay.io/ceph/ceph:v20.2.5`: tải image container Ceph. Mọi tiến trình Ceph sẽ chạy từ image này.
- `cephadm check-host`: cephadm tự kiểm ceph1 có đủ điều kiện chưa (podman, systemd, lvm, giờ, tên máy).

✅ `ceph version 20.2.5 (…) tentacle (stable)`; cuối cùng là `Host looks OK`.

### D2. Tạo cụm (bootstrap)

Đặt mật khẩu dashboard: **chỉ chữ và số, từ 8 ký tự**:

```bash
# @kali — mất 3–8 phút
printf 'Mật khẩu dashboard cho user admin (không hiện khi gõ): '; read -rs DASH_PW; echo
ssh ceph1 "sudo cephadm --image quay.io/ceph/ceph:v20.2.5 bootstrap --mon-ip 192.168.122.11 --skip-monitoring-stack --initial-dashboard-user admin --initial-dashboard-password $(printf %q "$DASH_PW") --dashboard-password-noupdate" 2>&1 | grep -iv password
unset DASH_PW
```

**Chú thích:**

- `cephadm … bootstrap`: tạo cụm Ceph mới trên ceph1. Chạy MON và MGR đầu tiên, tạo khóa SSH riêng của cụm, ghi file cấu hình `/etc/ceph/ceph.conf` và khóa quản trị.
- `--image …v20.2.5`: ghim bản Ceph cho cả cụm.
- `--mon-ip 192.168.122.11`: IP của MON đầu tiên. Ceph suy ra mạng của cụm là `192.168.122.0/24`.
- `--skip-monitoring-stack`: không cài Prometheus, Grafana. Bộ này tốn khoảng 1–2 GB RAM, máy 16 GB không đủ chỗ. Dashboard vẫn chạy, chỉ thiếu biểu đồ hiệu năng.
- `--initial-dashboard-password $(printf %q "$DASH_PW")`: đặt mật khẩu dashboard. `printf %q` bọc mật khẩu cho an toàn khi gửi qua SSH.
- `| grep -iv password`: bootstrap in lại mật khẩu ở cuối; dòng này **giấu** mọi dòng có chữ "password" để mật khẩu không hiện trên màn hình.
- `unset DASH_PW`: xóa mật khẩu khỏi bộ nhớ terminal.

✅ Gần cuối có `Bootstrap complete.` Kiểm cụm:

```bash
# @kali
ssh ceph1 sudo ceph -s
ssh ceph1 sudo ceph versions
ssh ceph1 sudo ceph mgr services
```

✅ `ceph -s`: 1 mon, 1 mgr. Cảnh báo `OSD count 0 < osd_pool_default_size 3` là **bình thường lúc này** (chưa có ổ nào). `ceph versions` toàn `20.2.5`. `mgr services` in `{"dashboard": "https://192.168.122.11:8443/"}`.

### D3. Mở dashboard và đặt RAM cho OSD, MDS

```bash
# @kali
xdg-open https://192.168.122.11:8443/ >/dev/null 2>&1 &
ssh ceph1 sudo bash -s <<'EOF'
ceph config set osd osd_memory_target_autotune false
ceph config set osd osd_memory_target 2147483648
ceph config set mds mds_cache_memory_limit 536870912
ceph config dump | grep -E 'osd_memory_target|mds_cache_memory_limit'
EOF
```

**Chú thích:**

- `xdg-open …`: mở dashboard bằng trình duyệt. Trình duyệt cảnh báo chứng chỉ tự ký: chọn *Advanced*, rồi *Accept the risk*. Đăng nhập `admin` với mật khẩu vừa đặt. Chỉ mở **một tab** dashboard để đỡ tốn RAM.
- `osd_memory_target_autotune false`: tắt việc cephadm tự tính RAM cho OSD. Trên VM nhỏ, nó có thể tính ra số quá thấp.
- `osd_memory_target 2147483648`: mỗi OSD cố giữ RAM quanh **2 GiB**. Đây là mục tiêu, không phải trần: lúc chép bù dữ liệu, OSD có thể dùng nhiều hơn.
- `mds_cache_memory_limit 536870912`: bộ nhớ đệm của MDS tối đa 512 MiB, cho vừa VM nhỏ.
- **Phải đặt trước khi tạo OSD và MDS**, để chúng chạy với số này ngay từ đầu.

👀 **Dashboard:** trang Overview (Tổng quan) có 1 host, cảnh báo vàng vì chưa có OSD.

### D4. Cho cephadm vào được ceph2, ceph3

cephadm điều khiển các máy khác bằng SSH với user root và khóa riêng của cụm (`/etc/ceph/ceph.pub`). Ubuntu không cho root đăng nhập bằng mật khẩu, nên chép khóa của cụm sang ceph2, ceph3 qua Kali:

```bash
# @kali
CEPH_PUB=$(ssh ceph1 sudo cat /etc/ceph/ceph.pub)
echo "${CEPH_PUB:0:30}..."
for n in ceph2 ceph3; do
  ssh "$n" "sudo install -d -m 700 /root/.ssh && sudo touch /root/.ssh/authorized_keys && sudo chmod 600 /root/.ssh/authorized_keys && (sudo grep -qxF '$CEPH_PUB' /root/.ssh/authorized_keys || echo '$CEPH_PUB' | sudo tee -a /root/.ssh/authorized_keys >/dev/null) && echo $n: OK"
done
ssh ceph1 sudo ceph cephadm check-host ceph2 192.168.122.12
ssh ceph1 sudo ceph cephadm check-host ceph3 192.168.122.13
```

**Chú thích:**

- `CEPH_PUB=$(ssh ceph1 sudo cat /etc/ceph/ceph.pub)`: đọc khóa công khai của cụm từ ceph1 về Kali. ✅ `echo` in `ssh-rsa AAAA...` hoặc `ssh-ed25519 AAAA...`; in ra trống thì dừng, xem lại D2.
- Vòng `for n in ceph2 ceph3`: trên mỗi máy, tạo thư mục `/root/.ssh` và file `authorized_keys` đúng quyền, rồi thêm khóa của cụm (nếu chưa có). Nhờ vậy cephadm trên ceph1 vào được ceph2, ceph3 bằng root.
- `ceph cephadm check-host …`: cephadm thử SSH vào máy đó và kiểm điều kiện.

✅ `ceph2: OK`, `ceph3: OK`; rồi `ceph2 (192.168.122.12) ok`, `ceph3 (192.168.122.13) ok`.

### D5. Thêm ceph2, ceph3 và ghim MON, MGR

```bash
# @kali — vòng chờ thường 2–5 phút
ssh ceph1 sudo bash -s <<'EOF'
ceph orch host add ceph2 192.168.122.12
ceph orch host add ceph3 192.168.122.13
ceph orch apply mon --placement="ceph1 ceph2 ceph3"
ceph orch apply mgr --placement="ceph1 ceph2"
until [ "$(ceph quorum_status | jq '.quorum_names | length')" = 3 ] && [ "$(ceph mgr stat | jq '.num_standby')" = 1 ]; do
  echo "$(date +%T) chờ: MON $(ceph quorum_status | jq -c '.quorum_names'), MGR dự phòng $(ceph mgr stat | jq '.num_standby')"; sleep 15
done; echo "Đủ 3 MON + 2 MGR"
ceph orch host ls
EOF
```

**Chú thích:**

- `ceph orch host add …`: đưa ceph2, ceph3 vào cụm. Từ đây cephadm quản lý 2 máy này.
- `ceph orch apply mon --placement="ceph1 ceph2 ceph3"`: chạy MON đúng trên 3 máy này. **Vì sao 3 MON:** cần quá nửa MON đồng ý thì cụm mới chạy. Có 3 MON thì tắt 1 máy vẫn còn 2, vẫn quá nửa (UC5b dựa vào điều này).
- `ceph orch apply mgr --placement="ceph1 ceph2"`: 2 MGR, một chạy, một dự phòng.
- **Vì sao ghi tên máy cụ thể:** để mặc định thì cephadm tự chọn chỗ, sơ đồ của nhóm sẽ không còn đúng.
- Vòng `until …`: lệnh `apply` trả về ngay, nhưng cephadm làm việc dần dần ở chế độ chạy nền (tải image về ceph2, ceph3 rồi mới dựng). Vòng này cứ 15 giây kiểm tới khi đủ 3 MON và 1 MGR dự phòng. Quá 10 phút: bấm `Ctrl+C`, xem `ssh ceph1 sudo ceph health detail`.

✅ `Đủ 3 MON + 2 MGR`; `host ls` có 3 host.

👀 **Dashboard:** menu Cluster, mục Hosts: 3 host. Mục Monitors: 3 MON trong quorum.

### D6. Tạo 3 OSD

```bash
# @kali
ssh ceph1 sudo bash -s <<'EOF'
for i in $(seq 1 12); do [ "$(ceph orch device ls --refresh -f json | jq '[.[].devices[] | select(.path=="/dev/vdb" and .available)] | length')" = 3 ] && break; sleep 10; done
ceph orch device ls
for n in ceph1 ceph2 ceph3; do ceph orch daemon add osd "$n:/dev/vdb"; done
ceph orch set-unmanaged osd.default || true
ceph osd tree
EOF
```

**Chú thích:**

- Vòng `for i in $(seq 1 12)`: chờ tối đa 2 phút tới khi cephadm thấy ổ `/dev/vdb` trống trên cả 3 máy.
- `ceph orch daemon add osd "$n:/dev/vdb"`: biến ổ `/dev/vdb` của từng máy thành một OSD (Ceph xóa trắng ổ và dùng làm nơi lưu dữ liệu).
- `ceph orch set-unmanaged osd.default`: cấm cephadm **tự** biến ổ trống của máy mới thành OSD. Nhờ vậy ở phần G (thêm ceph4), bước "tạo OSD" vẫn là một bước riêng, nhìn thấy được. Báo không tìm thấy service thì bỏ qua.

✅ `ceph osd tree`: 3 host, `osd.0`, `osd.1`, `osd.2` đều `up`. Kiểm sức khỏe:

```bash
# @kali
ssh ceph1 sudo ceph -s
```

✅ `HEALTH_OK`; `mon: 3 daemons, quorum ceph1,ceph2,ceph3`; `mgr: ceph1…(active), standbys: ceph2…`; `osd: 3 osds: 3 up, 3 in`.

👀 **Dashboard:** Cluster, mục OSDs: 3 OSD; trang Overview chuyển **xanh** (HEALTH_OK), dung lượng tổng khoảng 45 GiB.

---

## E. Dịch vụ lưu trữ và chuẩn bị cho các UC

> **Phần này làm gì:** dựng 3 kiểu lưu trữ trên cùng một cụm: **file** (CephFS, chia sẻ ra ngoài bằng Samba), **object** (pool EC 2+1 và RGW nói giao thức S3), **block** (pool `rbd`). Sau đó cài cấu hình client trên Kali và tạo sẵn các user, bucket mà các UC cần. **Xong thì có gì:** lab đủ để chạy UC1–UC6, snapshot `lab-san-sang`. **Cần Internet** (image Samba).

### E1. CephFS và 2 MDS (cho UC1)

```bash
# @kali
ssh ceph1 sudo bash -s <<'EOF'
ceph fs volume create cephfs "ceph1 ceph2"
sleep 60
ceph osd pool set cephfs.cephfs.data pg_autoscale_mode off
ceph osd pool set cephfs.cephfs.data pg_num 16
ceph fs status cephfs
EOF
```

**Chú thích:**

- `ceph fs volume create cephfs "ceph1 ceph2"`: tạo hệ thống file CephFS tên `cephfs`. Lệnh tự tạo 2 pool (`cephfs.cephfs.meta` chứa mục lục, `cephfs.cephfs.data` chứa nội dung file) và chạy 2 MDS trên ceph1, ceph2: một **active**, một **dự phòng** (MDS active hỏng thì MDS dự phòng lên thay).
- `pg_autoscale_mode off`, `pg_num 16`: cố định số PG của pool dữ liệu. Để Ceph tự đổi thì số PG có thể đổi giữa chừng, làm cụm bận dời dữ liệu đúng lúc đang tập.

✅ `fs status`: một dòng `active`, một dòng `standby`. MDS nào active (ceph1 hay ceph2) đổi theo từng lần khởi động; không sao.

👀 **Dashboard:** menu File, mục File Systems: `cephfs` với 1 MDS active, 1 standby.

### E2. Chia sẻ SMB bằng module `smb` (cho UC1)

```bash
# @kali
ssh ceph1 sudo bash -s <<'EOF'
ceph mgr module enable smb
for i in $(seq 1 30); do ceph smb cluster ls >/dev/null 2>&1 && break; sleep 5; done
ceph fs subvolume create cephfs nhom7 --mode=0777
ceph fs subvolume getpath cephfs nhom7
EOF
```

**Chú thích:**

- `ceph mgr module enable smb`: bật module `smb` của MGR. Module này nhận khai báo "cụm SMB, user, share" rồi nhờ cephadm chạy container Samba.
- Vòng `for i …`: chờ module sẵn sàng trả lời.
- `ceph fs subvolume create cephfs nhom7 --mode=0777`: tạo thư mục `nhom7` do Ceph quản lý, sẽ đem chia sẻ. Quyền `0777` vì user SMB trong container Samba không phải root, quyền mặc định sẽ không cho ghi. Ai được vào share thì vẫn do Samba kiểm bằng user và mật khẩu.

✅ In đường dẫn kiểu `/volumes/_nogroup/nhom7/<mã>`.

Khai báo cụm SMB, user và share. Mật khẩu SMB **chỉ chữ và số, từ 8 ký tự**:

```bash
# @kali
printf 'Mật khẩu SMB cho user nhom7user: '; read -rs SMB_PW; echo
( umask 077; printf 'username = nhom7user\npassword = %s\n' "$SMB_PW" > ~/nhom7-lab/smb.cred )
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
ls -l ~/nhom7-lab/smb.cred
```

**Chú thích:**

- `( umask 077; printf … > ~/nhom7-lab/smb.cred )`: ghi user và mật khẩu vào file `smb.cred` chỉ chủ đọc được. Khi chạy UC1, `smbclient -A smb.cred` đọc file này nên **không phải gõ mật khẩu trước người xem**.
- `ssh ceph1 sudo ceph smb apply -i - … <<EOF … EOF`: gửi khai báo dạng YAML sang ceph1. Mật khẩu đi qua đường SSH, không nằm trong file hay lịch sử lệnh nào trên ceph1. Khai báo gồm:
  - cụm SMB `nhom7-smb`, kiểu user riêng của Samba (`auth_mode: user`), **chạy trên ceph2**, một bản (`clustering: never`);
  - user `nhom7user`;
  - share `nhom7-share` trỏ vào subvolume `nhom7`.
- `--password-filter-out=hidden`: kết quả in ra thay mật khẩu bằng dấu `*`.

✅ Kết quả có `"success": true`; file `smb.cred` có quyền `-rw-------`. Lúc này ceph2 bắt đầu tải image Samba (vài trăm MB).

**Vá lỗi podman cũ (bắt buộc với Ubuntu 22.04).** cephadm chạy Samba với tùy chọn `--ipc=shareable`, mà tùy chọn này chỉ có từ podman 4.1. Ubuntu 22.04 có podman 3.4, nên Samba **chắc chắn** không chạy nếu không vá. Khối dưới bỏ tùy chọn đó khỏi script khởi động của Samba rồi chạy lại (đã gặp và vá trên lab thực hiện chính):

```bash
# @kali — chạy lại bao nhiêu lần cũng được
FSID=$(ssh ceph1 sudo ceph fsid)
until D=$(ssh ceph1 sudo ceph orch ps --daemon-type smb --format json 2>/dev/null | jq -r '.[0].daemon_name // empty'); [ -n "$D" ]; do
  echo "$(date +%T) chờ cephadm tạo daemon smb…"; sleep 15
done
echo "FSID=$FSID  daemon=$D"
ssh ceph2 sudo bash -s -- "$FSID" "$D" <<'EOF'
F=/var/lib/ceph/$1/$2/unit.run
until [ -f "$F" ]; do echo "chờ cephadm ghi $F…"; sleep 5; done
if grep -q -- '--ipc=shareable' "$F"; then
  [ -f "$F.goc" ] || cp "$F" "$F.goc"
  sed -i 's/ --ipc=shareable//g' "$F"; echo "Đã vá"
else
  echo "Đã vá từ trước"
fi
systemctl reset-failed "ceph-$1*@$2*"
systemctl restart "ceph-$1@$2.service"; sleep 5
systemctl restart "ceph-$1-sidecar@$2:*"; sleep 5
systemctl list-units --all --no-pager "ceph-$1*@$2*"
EOF
```

**Chú thích:**

- `FSID=$(ssh ceph1 sudo ceph fsid)`: mã định danh của cụm; file của mọi tiến trình Ceph nằm trong `/var/lib/ceph/<fsid>/`.
- Vòng `until D=$(…)`: chờ tới khi cephadm tạo xong tiến trình Samba và lấy tên của nó (dạng `smb.nhom7-smb.ceph2.xxxxxx`).
- Khối `ssh ceph2 sudo bash -s …`: trên ceph2, chờ file `unit.run` (script khởi động) xuất hiện, giữ một bản gốc `unit.run.goc`, xóa chữ ` --ipc=shareable`, rồi khởi động lại Samba và các container phụ của nó.
- Bản vá còn nguyên khi khởi động lại VM. Mất khi Samba bị triển khai lại (chạy lại `ceph smb apply`, nâng cấp Ceph): chỉ cần chạy lại khối này.

✅ Bảng cuối: dịch vụ chính và các `sidecar` là `loaded active running`, dịch vụ `-init@` là `loaded active exited`.

Kiểm SMB chạy thật: ghi thử, đọc lại, so mã md5:

```bash
# @kali
for i in $(seq 1 60); do ssh ceph1 sudo ceph orch ps --daemon-type smb 2>/dev/null | grep -q running && break; sleep 10; done
smbclient -L //192.168.122.12 -A ~/nhom7-lab/smb.cred
mkdir -p ~/nhom7-lab/demo && cd ~/nhom7-lab/demo
head -c 4M /dev/urandom > smb-test.bin
smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'put smb-test.bin; get smb-test.bin smb-test-back.bin; del smb-test.bin'
md5sum smb-test.bin smb-test-back.bin
```

**Chú thích:**

- Vòng `for i …`: chờ tối đa 10 phút tới khi Samba ở trạng thái `running`.
- `smbclient -L //192.168.122.12 -A …`: đăng nhập Samba trên ceph2 bằng file `smb.cred`, liệt kê các share.
- `head -c 4M /dev/urandom > smb-test.bin`: tạo file thử 4 MB ngẫu nhiên.
- `smbclient … -c 'put …; get …; del …'`: tải file lên share, tải về với tên khác, rồi xóa trên share.
- `md5sum`: tính "dấu vân tay" của 2 file.

✅ `-L` liệt kê `nhom7-share  Disk`. Dòng `Unable to connect with SMB1` là **bình thường**: Samba đã tắt bản giao thức cũ SMB1 cho an toàn. Hai mã md5 **trùng nhau**.

| Lỗi | Nghĩa | Làm gì |
|---|---|---|
| `NT_STATUS_LOGON_FAILURE` | Sai user hoặc mật khẩu | Mật khẩu trong `smb.cred` khác lúc `apply`: chạy lại khối khai báo |
| `NT_STATUS_ACCESS_DENIED` khi `put` | Thiếu quyền ghi | Subvolume chưa có `--mode=0777`: xem lại đầu E2 |
| `Connection refused`, không thấy share | Samba chưa chạy | Chạy lại khối vá; xem `ssh ceph1 sudo ceph health detail` |

👀 **Dashboard:** File: mục SMB (nếu có) thấy cụm `nhom7-smb`; Cluster → Hosts → ceph2 có thêm tiến trình `smb`.

### E3. Pool EC 2+1 cho dữ liệu S3 (tạo trước RGW)

```bash
# @kali
ssh ceph1 sudo bash -s <<'EOF'
ceph osd erasure-code-profile set ec21 k=2 m=1 crush-failure-domain=host
ceph osd pool create default.rgw.buckets.data 32 32 erasure ec21 --autoscale-mode=off
ceph osd pool application enable default.rgw.buckets.data rgw
ceph osd erasure-code-profile get ec21
ceph osd pool get default.rgw.buckets.data min_size
EOF
```

**Chú thích:**

- `erasure-code-profile set ec21 k=2 m=1 crush-failure-domain=host`: tạo "công thức" erasure coding (EC). Mỗi phần dữ liệu cắt thành **2 mảnh** (`k=2`) và tính thêm **1 mảnh dự phòng** (`m=1`), 3 mảnh đặt trên **3 máy khác nhau** (`host`). Mất 1 máy thì vẫn ghép lại được từ 2 mảnh còn lại. So với chép 3 bản đầy đủ (dùng được 1/3 dung lượng), EC 2+1 dùng được 2/3.
- `pool create default.rgw.buckets.data … erasure ec21`: tạo pool chứa dữ liệu object theo công thức trên, 32 PG cố định.
- **Vì sao tạo trước RGW:** RGW khi chạy lần đầu tự tạo pool này kiểu chép 3 bản, và kiểu pool không đổi được sau khi tạo.
- `application enable … rgw`: đánh dấu pool dành cho RGW (không đánh dấu thì Ceph cảnh báo).

✅ Profile có `k=2`, `m=1`, `crush-failure-domain=host`, `plugin=isa`; `min_size: 2` (còn 2 trong 3 mảnh là vẫn đọc, ghi được).

### E4. RGW: cổng S3 trên ceph1, cổng 80

```bash
# @kali
ssh ceph1 sudo bash -s <<'EOF'
ceph orch apply rgw nhom7 --placement="1 ceph1" --port=80
for i in $(seq 1 30); do ceph orch ps --daemon-type rgw 2>/dev/null | grep -q running && break; sleep 10; done
ceph orch ps --daemon-type rgw
EOF
curl -s -o /dev/null -w 'HTTP %{http_code}\n' http://192.168.122.11
```

**Chú thích:**

- `ceph orch apply rgw nhom7 --placement="1 ceph1" --port=80`: chạy 1 RGW trên ceph1, nghe cổng 80. RGW là cổng S3: nhận yêu cầu S3 qua HTTP rồi cất dữ liệu vào pool vừa tạo.
- Vòng chờ: tới khi RGW ở trạng thái `running`.
- `curl … http://192.168.122.11`: gửi thử một yêu cầu HTTP tới RGW từ Kali.

✅ `rgw.nhom7.ceph1…  running`; `HTTP 200`.

👀 **Dashboard:** menu Object: mục Gateways (hoặc Daemons) có 1 RGW trên ceph1. Mục Object chỉ hiện dữ liệu khi RGW đã chạy.

### E5. RBD: pool, user riêng cho Kali, cấu hình client (cho UC2)

```bash
# @kali
ssh ceph1 sudo bash -s <<'EOF'
ceph osd pool create rbd 8 8 replicated --autoscale-mode=off
rbd pool init rbd
ceph auth get-or-create client.kali-rbd mon 'profile rbd' osd 'profile rbd pool=rbd' mgr 'profile rbd pool=rbd' >/dev/null
ceph auth get client.kali-rbd | grep caps
rbd create --size 1024 rbd/nhom7-disk
EOF
sudo mkdir -p -m 755 /etc/ceph /mnt/rbd
ssh ceph1 sudo ceph config generate-minimal-conf | sudo tee /etc/ceph/ceph.conf >/dev/null
ssh ceph1 sudo ceph auth get client.kali-rbd | sudo tee /etc/ceph/ceph.client.kali-rbd.keyring >/dev/null
sudo chmod 600 /etc/ceph/ceph.client.kali-rbd.keyring
sudo rbd ls --id kali-rbd
sudo ceph osd pool create thu-quyen 8 --id kali-rbd
```

**Chú thích:**

- `pool create rbd 8 8 replicated`: tạo pool `rbd` kiểu chép 3 bản, 8 PG. `rbd pool init rbd`: chuẩn bị pool để chứa ổ đĩa ảo.
- `auth get-or-create client.kali-rbd …`: tạo user Ceph `kali-rbd` **chỉ được dùng ổ đĩa trong pool `rbd`**. Đây là nguyên tắc "cấp quyền tối thiểu": lộ khóa này thì kẻ gian cũng chỉ đụng được pool `rbd`. `>/dev/null` để khóa không in ra màn hình. **Không** chép khóa quản trị `client.admin` sang Kali.
- `rbd create --size 1024 rbd/nhom7-disk`: tạo ổ đĩa ảo 1 GiB cho UC2. Ổ cấp dần, chưa chiếm chỗ cho tới khi ghi.
- 2 dòng `ssh ceph1 … | sudo tee …`: lấy về Kali file cấu hình tối giản (mã cụm và địa chỉ 3 MON) và khóa của `kali-rbd`, ghi vào `/etc/ceph/` mà không in ra màn hình. `chmod 600`: chỉ root đọc được khóa.
- `sudo rbd ls --id kali-rbd`: thử dùng user `kali-rbd` liệt kê ổ đĩa.
- `sudo ceph osd pool create thu-quyen 8 --id kali-rbd`: **cố tình** làm việc vượt quyền (tạo pool) để chứng minh user này bị giới hạn.

✅ `caps` chỉ có `profile rbd`; `rbd ls` in `nhom7-disk`; lệnh tạo pool **phải bị từ chối** với `Error EACCES: access denied`.

👀 **Dashboard:** menu Block, mục Images: `nhom7-disk` 1 GiB.

### E6. Cấu hình client S3 trên Kali và file dùng chung

Tạo file mẫu cho các UC:

```bash
# @kali
cd ~/nhom7-lab/demo
[ -f baocao.pdf ] || head -c 8M /dev/urandom > baocao.pdf
echo test > nho.txt
[ -f file100.bin ] || dd if=/dev/urandom of=file100.bin bs=1M count=100 status=none
[ -f test200.bin ] || dd if=/dev/urandom of=test200.bin bs=1M count=200 status=none
md5sum test200.bin | tee test200.md5
ls -lh
```

**Chú thích:** `baocao.pdf` (8 MB, có thể thay bằng một file PDF thật) dùng cho UC1–UC4; `nho.txt` là file nhỏ cho UC4, UC6; `file100.bin` (100 MB) cho phần multipart của UC3; `test200.bin` (200 MB) cho UC5b và UC6-V1. `md5sum … | tee test200.md5` lưu "dấu vân tay" của file 200 MB để so ở UC5b.

Khai báo 4 profile cho aws cli (một profile là một bộ cấu hình gắn với một user S3):

```bash
# @kali
mkdir -p ~/.aws && chmod 700 ~/.aws
touch ~/.aws/config ~/.aws/credentials && chmod 600 ~/.aws/config ~/.aws/credentials
sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' ~/.aws/config
{
  echo "# BEGIN nhom7-lab"
  for p in nhom7-owner alice-ro quota-user rl-user; do
    printf '[profile %s]\nregion = us-east-1\nendpoint_url = http://192.168.122.11\nrequest_checksum_calculation = when_required\nresponse_checksum_validation = when_required\ns3 =\n    addressing_style = path\n\n' "$p"
  done
  echo "# END nhom7-lab"
} >> ~/.aws/config
```

**Chú thích:**

- `endpoint_url = http://192.168.122.11`: gửi yêu cầu S3 tới RGW trên ceph1, không phải tới Amazon.
- `region = us-east-1`: S3 bắt buộc có region; RGW chấp nhận giá trị này.
- `addressing_style = path`: viết địa chỉ dạng `http://IP/tên-bucket`, vì lab không có tên miền cho từng bucket.
- `…checksum… = when_required`: aws cli bản mới tự thêm một loại mã kiểm tra mà RGW có thể không nhận; tắt đi để tránh lỗi.

Tạo file hàm dùng chung. **Mỗi terminal mới** phải nạp lại file này bằng lệnh `source`:

```bash
# @kali
cat > ~/nhom7-lab/lab-helpers.sh <<'EOF'
# Tạo user S3 trên RGW (nếu chưa có) rồi ghi key thẳng vào ~/.aws/credentials, không in key ra màn hình.
rgw_user() {
  local uid="$1" name="$2" json
  ssh ceph1 sudo radosgw-admin user info --uid="$uid" >/dev/null 2>&1 \
    || ssh ceph1 sudo radosgw-admin user create --uid="$uid" --display-name="'$name'" >/dev/null
  json=$(ssh ceph1 sudo radosgw-admin user info --uid="$uid") || return 1
  aws configure set aws_access_key_id     "$(jq -r '.keys[0].access_key' <<<"$json")" --profile "$uid"
  aws configure set aws_secret_access_key "$(jq -r '.keys[0].secret_key' <<<"$json")" --profile "$uid"
  echo "$uid: key đã nằm trong ~/.aws/credentials"
}
# Chạy một lệnh aws và in mã HTTP thật mà RGW trả về (aws cli có lúc in "NoneType" thay cho lỗi 403).
s3try() {
  local out st code
  out=$("$@" --debug 2>&1)
  st=$(grep -oE '"(GET|PUT|POST|HEAD|DELETE) [^"]*" [0-9]{3}' <<<"$out" | tail -1 | awk '{print $NF}')
  code=$(grep -oE '<Code>[^<]*</Code>' <<<"$out" | tail -1 | sed -E 's#</?Code>##g')
  if [ -n "$st" ] && [ "$st" -lt 300 ]; then echo "→ HTTP $st OK"; else echo "→ HTTP ${st:-?} ${code:-lỗi}"; fi
}
EOF
source ~/nhom7-lab/lab-helpers.sh
```

**Chú thích:**

- `rgw_user <user> "<tên>"`: trên ceph1, tạo user S3 nếu chưa có; lấy access key và secret key (dạng JSON) về Kali rồi ghi **thẳng** vào `~/.aws/credentials` đúng profile cùng tên. Key không hiện trên màn hình, không nằm trong lịch sử lệnh.
- `s3try <lệnh aws …>`: chạy lệnh aws kèm `--debug`, lọc ra mã HTTP và mã lỗi mà RGW thật sự trả về, in một dòng như `→ HTTP 403 AccessDenied`. **Vì sao cần:** aws cli trên Kali có lúc in lỗi 403 thành chữ khó hiểu `NoneType` hoặc `None`. Đây là lỗi hiển thị của aws cli, không phải của Ceph (đã kiểm bằng `--debug` ngày 18/12).

Cấu hình rclone (chương trình S3 thứ hai) và script tạo link tải tạm:

```bash
# @kali
mkdir -p ~/.config/rclone && touch ~/.config/rclone/rclone.conf && chmod 600 ~/.config/rclone/rclone.conf
sed -i '/^\[ceph\]$/,/^$/d' ~/.config/rclone/rclone.conf
printf '[ceph]\ntype = s3\nprovider = Ceph\nenv_auth = true\nprofile = nhom7-owner\nendpoint = http://192.168.122.11\nregion = us-east-1\nforce_path_style = true\n\n' >> ~/.config/rclone/rclone.conf
cat > ~/nhom7-lab/demo/presign.py <<'EOF'
"""Tạo link tải tạm (presigned URL) cho một object. Key lấy từ profile aws, script không chứa bí mật."""
import os, sys
import boto3
from botocore.config import Config
bucket, key = sys.argv[1], sys.argv[2]
expires = int(sys.argv[3]) if len(sys.argv) > 3 else 60
cfg = {"signature_version": "s3v4", "s3": {"addressing_style": "path"}}
try:
    config = Config(**cfg, request_checksum_calculation="when_required", response_checksum_validation="when_required")
except TypeError:
    config = Config(**cfg)
s3 = boto3.Session(profile_name=os.environ.get("AWS_PROFILE", "nhom7-owner")).client(
    "s3", endpoint_url=os.environ.get("S3_ENDPOINT", "http://192.168.122.11"), region_name="us-east-1", config=config)
print(s3.generate_presigned_url("get_object", Params={"Bucket": bucket, "Key": key}, ExpiresIn=expires))
EOF
```

**Chú thích:**

- Khối `[ceph]` của rclone: kiểu S3, nhà cung cấp Ceph, **lấy key từ profile aws `nhom7-owner`** (`env_auth`, `profile`), nên không phải chép key lần nữa.
- `presign.py`: script Python dùng thư viện boto3 tạo một đường link có chữ ký và hạn dùng (mặc định 60 giây). Ai có link đều tải được object, không cần key, cho tới khi hết hạn.

### E7. Tạo user, bucket và giới hạn cho các UC

```bash
# @kali
source ~/nhom7-lab/lab-helpers.sh
rgw_user nhom7-owner "Nhom 7 owner"
rgw_user alice-ro "Alice read-only"
rgw_user quota-user "Quota demo"
rgw_user rl-user "Rate limit demo"
aws s3 mb s3://nhom7-data --profile nhom7-owner
aws s3 mb s3://quota-test --profile quota-user
aws s3 mb s3://rl-test --profile rl-user
rclone lsd ceph:
ssh ceph1 sudo bash -s <<'EOF'
radosgw-admin quota set --quota-scope=bucket --uid=quota-user --max-objects=3
radosgw-admin quota enable --quota-scope=bucket --uid=quota-user
radosgw-admin ratelimit set --ratelimit-scope=user --uid=rl-user --max-write-ops=5
radosgw-admin ratelimit enable --ratelimit-scope=user --uid=rl-user
radosgw-admin user info --uid=quota-user | jq -c '.bucket_quota | {enabled, max_objects}'
radosgw-admin ratelimit get --ratelimit-scope=user --uid=rl-user
EOF
```

**Chú thích:**

- 4 lệnh `rgw_user`: tạo 4 user S3. `nhom7-owner` là chủ bucket chính; `alice-ro` là người chỉ được đọc (UC4); `quota-user` và `rl-user` để thử giới hạn (UC6).
- `aws s3 mb …`: mỗi user tạo bucket của mình (`mb` = make bucket). **Tạo bucket trước khi bật giới hạn**, vì tạo bucket cũng tính là một lần ghi.
- `rclone lsd ceph:`: kiểm rclone thấy bucket qua cùng địa chỉ.
- `quota set … --max-objects=3` rồi `quota enable`: mỗi bucket của `quota-user` chứa tối đa 3 object. Chỉ `set` thì chưa có hiệu lực, phải `enable`.
- `ratelimit set … --max-write-ops=5` rồi `ratelimit enable`: `rl-user` được ghi tối đa 5 lần mỗi phút. Giới hạn được đếm riêng trên từng RGW; lab chỉ có 1 RGW nên đúng 5.
- **Chưa gắn luật cho alice-ro**: UC4 bắt đầu từ trạng thái "chưa có luật" để thấy mặc định là cấm.

✅ 4 dòng `key đã nằm trong ~/.aws/credentials`; 3 dòng `make_bucket`; `rclone lsd` thấy `nhom7-data`; quota `{"enabled":true,"max_objects":3}`; ratelimit có `"max_write_ops": 5` và `"enabled": true`.

👀 **Dashboard:** Object, mục Users: 4 user (thêm user `dashboard` do dashboard tự tạo); mục Buckets: 3 bucket.

### E8. Tắt cụm và chụp snapshot `lab-san-sang`

Đây là điểm quay về quan trọng nhất: cụm đủ dịch vụ, chưa chạy UC nào. Chạy UC xong muốn làm lại từ đầu thì quay về đây (mục H3).

```bash
# @kali
sudo rbd device list
ssh ceph1 sudo ceph osd set noout
for n in ceph3 ceph2 ceph1; do virsh shutdown "$n"; done
until [ -z "$(virsh list --state-running --name | grep -xE 'ceph1|ceph2|ceph3')" ]; do echo "$(date +%T) chờ VM tắt…"; sleep 10; done; echo "Đã tắt"
for n in ceph1 ceph2 ceph3; do virsh snapshot-create-as --domain "$n" --name lab-san-sang --description "Du dich vu, chua chay UC"; done
```

**Chú thích:**

- `sudo rbd device list`: phải trống. Còn ổ RBD đang gắn vào Kali mà tắt cụm thì lệnh trên Kali có thể treo.
- `ceph osd set noout`: bật cờ `noout`. Khi các máy lần lượt tắt, Ceph không coi OSD là hỏng nên không bắt đầu dời dữ liệu đi chỗ khác.
- `virsh shutdown`: tắt máy đúng cách (như bấm nút nguồn), tắt ceph3 trước, ceph1 sau cùng.
- `snapshot-create-as … lab-san-sang`: chụp cả 3 VM khi đã tắt hẳn. **Luôn chụp và quay về cả 3 VM cùng lúc**: quay về lẻ một máy làm các máy lệch trạng thái nhau, cụm hỏng.

Bật lại để chạy UC: dùng khối **BẬT** ở mục H1. Snapshot được chụp lúc cờ `noout` đang bật, khối BẬT tự bỏ cờ này.

---

## F. Chạy các use case

> **Phần này làm gì:** tự chạy lại các UC như trong video. Mỗi UC gồm: câu chuyện, lệnh, kết quả đúng, chỗ nhìn trên dashboard. **Thứ tự nên làm:** UC1 → UC2 → UC3 → UC4 → UC6 → UC6-V1 → UC5b. UC5b làm cuối vì tắt một máy. Số liệu ghi "(18/12)" là kết quả trên lab thực hiện chính; lab này dùng cùng cỡ ổ nên số sẽ gần giống.

### F0. Đầu mỗi buổi chạy UC

```bash
# @kali
bash
set +H
eval "$(ssh-agent -s)"; ssh-add
sudo -v
source ~/nhom7-lab/lab-helpers.sh
cd ~/nhom7-lab/demo
ssh ceph1 sudo ceph -s
sudo rbd device list
```

**Chú thích:** `sudo -v` nhập mật khẩu sudo trước, để lúc chạy UC không bị hỏi giữa chừng. `source …` nạp 2 hàm `rgw_user`, `s3try`. ✅ `ceph -s` ra `HEALTH_OK`, 3 MON, 3 OSD; `rbd device list` trống.

### F1. UC1: File, chia sẻ SMB trên CephFS

**Câu chuyện:** nhân viên chép file vào thư mục chung trên mạng, như ổ mạng của công ty. File thật ra nằm trong cụm Ceph.

```bash
# @kali
ssh ceph1 sudo ceph fs status cephfs
ssh ceph1 sudo ceph df | grep -E 'POOL|cephfs'
smbclient -L //192.168.122.12 -A ~/nhom7-lab/smb.cred
smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'put baocao.pdf; ls'
smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'get baocao.pdf baocao-tai-ve.pdf'
md5sum baocao.pdf baocao-tai-ve.pdf
ssh ceph1 sudo ceph df | grep -E 'POOL|cephfs'
```

**Chú thích:** `fs status` xem MDS active và dự phòng. `ceph df` lần 1 ghi dung lượng **trước**. `smbclient` liệt kê share, tải `baocao.pdf` lên rồi tải về với tên khác. `md5sum` so hai file. `ceph df` lần 2 ghi dung lượng **sau**.

✅ md5 **trùng**; cột STORED của `cephfs.cephfs.data` tăng khoảng 8 MiB (18/12: 124 B lên 8.0 MiB). Dòng lỗi SMB1 là bình thường.
**Hiểu được gì:** Kali chỉ nói SMB với Samba trên ceph2; Samba cất file vào CephFS. Dung lượng pool tăng đúng cỡ file, chứng tỏ file nằm trong Ceph.
👀 **Dashboard:** File → File Systems → `cephfs`: dung lượng pool data tăng.

Dọn: `smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'del baocao.pdf'; rm -f baocao-tai-ve.pdf`

### F2. UC2: Block, ổ đĩa RBD gắn vào Kali

**Câu chuyện:** máy chủ hết ổ, cụm Ceph "cho mượn" một ổ 1 GiB qua mạng; Kali thấy như vừa cắm thêm ổ cứng.

```bash
# @kali
sudo rbd ls --id kali-rbd
DEV=$(sudo rbd device map rbd/nhom7-disk --id kali-rbd); echo "$DEV"
lsblk "$DEV"
sudo mkfs.ext4 -q "$DEV" && sudo mount "$DEV" /mnt/rbd
sudo cp baocao.pdf /mnt/rbd/ && sync
md5sum baocao.pdf /mnt/rbd/baocao.pdf
df -h /mnt/rbd
sudo ss -tn '( dport = :3300 or ( dport >= :6800 and dport <= :7568 ) )'
ssh ceph1 sudo ceph df | grep -E 'POOL|^rbd '
sudo umount /mnt/rbd && sudo rbd device unmap "$DEV" && sudo rbd device list
```

**Chú thích:**

- `rbd device map …`: "cắm" ổ RBD vào Kali; kernel Linux tạo thiết bị `/dev/rbd0`, hệ điều hành coi như một ổ cứng.
- `mkfs.ext4`, `mount`: ổ còn trống nên định dạng ext4 như ổ mới mua, rồi gắn vào thư mục `/mnt/rbd`.
- `cp … && sync`: chép file vào ổ; `sync` ép ghi hết xuống ổ ngay, không để trong bộ nhớ đệm.
- `ss -tn '( dport = :3300 or … :6800–7568 )'`: liệt kê kết nối TCP từ Kali tới cổng của MON (3300) và OSD (6800 trở lên). **Đây là bằng chứng ổ nối qua mạng IP** bằng giao thức riêng của Ceph, không qua iSCSI hay Fibre Channel.
- Dòng cuối: gỡ ổ ra. **Bắt buộc**, nếu không lệnh trên Kali có thể treo khi cụm có sự cố hoặc bị tắt.

✅ `/dev/rbd0`, `lsblk` thấy `disk 1G`; md5 trùng; `df` khoảng 974M (ext4 giữ một phần để quản lý); `ss` có kết nối tới `192.168.122.11:3300` và 3 OSD; pool `rbd` có STORED khoảng 9 MiB; `rbd device list` cuối cùng trống.
**Hiểu được gì:** Kali lấy bản đồ cụm từ MON, rồi đọc ghi **thẳng** với các OSD. User `kali-rbd` chỉ được dùng pool `rbd`.
👀 **Dashboard:** Block → Images → `nhom7-disk`: phần đã dùng tăng.

Làm lại UC2 lần sau: tạo lại ổ trống để `mkfs` không hỏi xác nhận: `ssh ceph1 sudo rbd rm rbd/nhom7-disk && ssh ceph1 sudo rbd create --size 1024 rbd/nhom7-disk`.

### F3. UC3: Object, một địa chỉ S3 cho nhiều chương trình

**Câu chuyện:** ứng dụng cất file vào "kho" qua giao thức S3 (giống Amazon S3); nhiều chương trình khác nhau dùng chung một kho.

```bash
# @kali
ssh ceph1 sudo ceph orch ps --daemon-type rgw
aws s3 cp baocao.pdf s3://nhom7-data/ --profile nhom7-owner
aws s3 ls s3://nhom7-data/ --profile nhom7-owner
rclone ls ceph:nhom7-data
URL=$(AWS_PROFILE=nhom7-owner python3 presign.py nhom7-data baocao.pdf 60); T_URL=$(date +%s); echo "${URL%%\?*}?…(chữ ký, hạn 60 giây)"
curl -s -o /dev/null -w 'HTTP %{http_code}\n' "$URL"
aws s3 cp file100.bin s3://nhom7-data/ --profile nhom7-owner
aws s3api head-object --bucket nhom7-data --key file100.bin --profile nhom7-owner --query ETag --output text
while [ $(( $(date +%s) - T_URL )) -lt 62 ]; do sleep 1; done; curl -s -o /dev/null -w 'HTTP %{http_code}\n' "$URL"
```

**Chú thích:**

- `aws s3 cp`, `aws s3 ls`: chương trình thứ nhất (aws cli của Amazon) tải file lên và liệt kê.
- `rclone ls ceph:nhom7-data`: chương trình thứ hai (rclone, của nhóm khác) trỏ cùng địa chỉ, thấy đúng object đó. Lợi ích của chuẩn chung S3: chương trình nào nói S3 cũng dùng được Ceph.
- Dòng `URL=$(… presign.py …)`: tạo link tải tạm hạn 60 giây. `echo "${URL%%\?*}?…"` chỉ in phần đường dẫn; phần chữ ký sau dấu `?` chứa mã access key nên **không in**.
- `curl … "$URL"`: tải bằng link, không cần key.
- `aws s3 cp file100.bin`: file lớn hơn 8 MB thì aws cli tự chia thành nhiều phần 8 MB (multipart). Mạng chập chờn thì chỉ gửi lại phần lỗi.
- `head-object … ETag`: xem mã ETag của object. Đuôi `-13` nghĩa là ghép từ 13 phần (100 chia 8 bằng 12,5, làm tròn lên 13).
- Dòng `while … -lt 62 …`: chờ đủ 60 giây kể từ lúc tạo link rồi thử lại.

✅ aws cli và rclone thấy cùng `baocao.pdf`; link: lần đầu `HTTP 200`, sau 60 giây `HTTP 403`; ETag đuôi `-13`.
**Hiểu được gì:** một địa chỉ cho mọi chương trình S3. Link tạm tự hết hiệu lực. Mốc 8 MB là mặc định của aws cli, không phải giới hạn của Ceph.
👀 **Dashboard:** Object → Buckets → `nhom7-data`: số object và dung lượng tăng.

### F4. UC4: Phân quyền, alice-ro chỉ được đọc

**Câu chuyện:** luật phân quyền trả lời 3 câu: *ai*, *được làm gì*, *trên cái gì*. **Mặc định là cấm**: ai cần gì thì cấp đúng cái đó.

```bash
# @kali
s3try aws s3 ls s3://nhom7-data/ --profile alice-ro
cat > policy-ro.json <<'EOF'
{"Version": "2012-10-17",
 "Statement": [{
   "Sid": "ReadOnlyAlice",
   "Effect": "Allow",
   "Principal": {"AWS": ["arn:aws:iam:::user/alice-ro"]},
   "Action": ["s3:GetObject", "s3:ListBucket"],
   "Resource": ["arn:aws:s3:::nhom7-data", "arn:aws:s3:::nhom7-data/*"]}]}
EOF
aws s3api put-bucket-policy --bucket nhom7-data --policy file://policy-ro.json --profile nhom7-owner
aws s3 ls s3://nhom7-data/ --profile alice-ro
aws s3 cp s3://nhom7-data/baocao.pdf /tmp/alice.pdf --profile alice-ro
s3try aws s3api put-object --bucket nhom7-data --key alice.txt --body nho.txt --profile alice-ro
s3try aws s3api put-object --bucket nhom7-data --key owner.txt --body nho.txt --profile nhom7-owner
rm -f /tmp/alice.pdf
```

**Chú thích:**

- Dòng đầu: chưa có luật, alice-ro thử liệt kê bucket.
- File `policy-ro.json` (bucket policy, viết theo chuẩn của Amazon S3): `Principal` là *ai* (user `alice-ro`); `Action` là *được làm gì* (`GetObject` = đọc object, `ListBucket` = liệt kê); `Resource` là *trên cái gì* (bucket `nhom7-data` và mọi object trong đó).
- `put-bucket-policy … --profile nhom7-owner`: chỉ chủ bucket mới gắn được luật lên bucket của mình.
- 2 lệnh tiếp: alice-ro liệt kê và tải về sau khi có luật.
- 2 dòng `s3try … put-object`: cùng một lệnh ghi, lần lượt bằng alice-ro và bằng chủ bucket.

✅ Chưa có luật: `→ HTTP 403 AccessDenied`. Có luật: alice-ro liệt kê và tải được; alice-ro ghi `→ HTTP 403 AccessDenied`; chủ bucket ghi `→ HTTP 200 OK`.
**Hiểu được gì:** có key đúng (biết là ai) chưa chắc được làm. Luật không nhắc tới "ghi" nên áp dụng mặc định là cấm. Chủ bucket ghi được vì người tạo bucket có toàn quyền trên bucket của mình; luật chỉ nói về alice-ro.
👀 **Dashboard:** Object → Buckets → `nhom7-data`: xem chi tiết, có phần policy (nếu bản dashboard hiển thị).

Làm lại UC4 từ đầu: gỡ luật bằng `aws s3api delete-bucket-policy --bucket nhom7-data --profile nhom7-owner`.

### F5. UC6: Giới hạn (quota và rate limit)

**Câu chuyện:** kho dùng chung thì phải có giới hạn: không ai được cất quá nhiều (quota), không ai được ghi quá nhanh làm chậm người khác (rate limit).

```bash
# @kali — không dùng rl-user trong 1 phút trước khi chạy (giới hạn đếm theo phút)
ssh ceph1 sudo radosgw-admin user info --uid=quota-user | jq -c '.bucket_quota | {enabled, max_objects}'
for i in 1 2 3 4; do echo -n "object $i: "; s3try aws s3api put-object --bucket quota-test --key k$i.txt --body nho.txt --profile quota-user; done
ssh ceph1 sudo radosgw-admin ratelimit get --ratelimit-scope=user --uid=rl-user
for i in $(seq 1 10); do echo -n "lần ghi $i: "; AWS_MAX_ATTEMPTS=1 s3try aws s3api put-object --bucket rl-test --key k$i --body nho.txt --profile rl-user; done
```

**Chú thích:** vòng 1 ghi 4 object vào bucket chỉ cho 3 object. Vòng 2 ghi 10 lần liên tiếp bằng user chỉ được 5 lần ghi mỗi phút; `AWS_MAX_ATTEMPTS=1` tắt việc aws cli tự thử lại, để thấy ngay lần bị chặn.

✅ Object 1–3 `→ HTTP 200 OK`, object 4 `→ HTTP 403 QuotaExceeded`. Lần ghi 1–5 `200 OK`, lần 6–10 `→ HTTP 503 SlowDown` ("chậm lại").
**Hiểu được gì:** vượt quota là 403, vượt tốc độ là 503, hai mã khác nhau. Sang phút sau thì rl-user ghi được lại.
👀 **Dashboard:** Object → Users → `quota-user`, `rl-user`: xem phần quota và rate limit (nếu bản dashboard hiển thị).

Dọn (để lần sau chạy lại được): `aws s3 rm s3://quota-test --recursive --profile quota-user; aws s3 rm s3://rl-test --recursive --profile rl-user`

### F6. UC6-V1: Cụm đầy thì chặn ghi

**Câu chuyện:** ổ đầy mà vẫn cho ghi thì dễ hỏng cả dữ liệu cũ. Ceph có 3 ngưỡng: **nearfull 85 %** (cảnh báo), **backfillfull 90 %** (ngừng dời dữ liệu tới ổ đó), **full 95 %** (chặn ghi). Làm đầy thật 45 GiB thì quá lâu, nên **hạ ngưỡng xuống sát mức đang dùng** để mô phỏng. Chỉ làm khi `ceph -s` là `HEALTH_OK`.

```bash
# @kali
ssh ceph1 sudo ceph osd df
ssh ceph1 sudo ceph osd dump | grep ratio
X=$(ssh ceph1 sudo ceph osd df -f json | jq '[.nodes[].utilization] | max'); echo "%USE lớn nhất: $X %"
read NF BF FU < <(python3 -c "x=$X/100; print(round(x+0.004,4), round(x+0.006,4), round(x+0.008,4))"); echo "nearfull=$NF backfillfull=$BF full=$FU"
ssh ceph1 sudo ceph osd set-nearfull-ratio $NF; ssh ceph1 sudo ceph osd set-backfillfull-ratio $BF; ssh ceph1 sudo ceph osd set-full-ratio $FU
for i in 1 2 3 4 5 6; do timeout 30 aws s3api put-object --bucket nhom7-data --key full-$i.bin --body test200.bin --profile nhom7-owner >/dev/null && echo "file $i: ghi được" || { echo "file $i: BỊ CHẶN"; break; }; sleep 5; done
ssh ceph1 sudo ceph health detail | head -8
ssh ceph1 sudo ceph osd set-full-ratio 0.95; ssh ceph1 sudo ceph osd set-backfillfull-ratio 0.90; ssh ceph1 sudo ceph osd set-nearfull-ratio 0.85
ssh ceph1 sudo ceph osd dump | grep ratio
sleep 15; ssh ceph1 sudo ceph health
```

**Chú thích:**

- `ceph osd df`: cột `%USE` là phần trăm đã dùng của từng OSD.
- Dòng `X=…`: lấy `%USE` của **OSD đầy nhất**. Ngưỡng tính theo ổ đầy nhất, không phải trung bình: một ổ chạm "full" là cả pool bị chặn ghi.
- Dòng `read NF BF FU …`: tính 3 ngưỡng mới cao hơn X lần lượt 0,4 %, 0,6 %, 0,8 %. **Không chép số cố định**: ngày 18/11, nhóm dùng số ví dụ cao hơn mức đang dùng nhiều nên cụm không bao giờ chạm ngưỡng.
- 3 lệnh `set-…-ratio`: đặt ngưỡng mới, giữ thứ tự nearfull < backfillfull < full.
- Vòng `for i …`: ghi liên tiếp file 200 MB (mỗi file làm mỗi OSD đầy thêm khoảng 0,65 %) tới khi bị chặn. `timeout 30`: lệnh bị treo quá 30 giây cũng coi là bị chặn.
- 3 lệnh `set-…-ratio` sau: **trả ngưỡng về mặc định ngay**. Quên bước này thì cụm báo đầy mãi, mọi UC khác ghi không được.

✅ (18/12) %USE khoảng 0,82 %, ngưỡng 1,22 / 1,42 / 1,62 %; file 1, 2 ghi được, **file 3 bị chặn**; `health detail` báo `HEALTH_ERR … OSD_FULL`; trả ngưỡng xong thì `HEALTH_OK`.
**Hiểu được gì:** ổ không đầy thật, chỉ là hạ ngưỡng để mô phỏng. Ceph thà từ chối ghi còn hơn để ổ tràn. HEALTH_ERR ở đây là đúng thiết kế.
👀 **Dashboard:** trang Overview chuyển **đỏ** lúc chặn ghi, rồi về xanh; Cluster → OSDs xem cột dùng của từng OSD.

Dọn và giải phóng chỗ:

```bash
# @kali
for i in 1 2 3 4 5 6; do aws s3 rm s3://nhom7-data/full-$i.bin --profile nhom7-owner 2>/dev/null; done
ssh ceph1 sudo radosgw-admin gc process --include-all
```

**Chú thích:** xóa các file thử. RGW không xóa dữ liệu ngay mà để "dọn rác" (gc) chạy sau; `gc process --include-all` bắt dọn ngay để trả lại chỗ trống.

### F7. UC5b: Tắt ngang một máy, dữ liệu vẫn còn

**Câu chuyện:** một máy "mất điện" đột ngột. Cụm vẫn đọc, ghi được; máy quay lại thì Ceph tự chép bù. **Chỉ tắt ceph3**: ceph1 có RGW (cổng S3), ceph2 có Samba; tắt 2 máy đó thì UC khác ngừng chạy. Đây là UC5b trong video; lab này làm với 3 máy và kết quả giống video, vì cụm chịu lỗi được là nhờ EC 2+1 và 3 MON, không nhờ máy thứ tư.

Phần 1: ghi lại trạng thái ban đầu.

```bash
# @kali
cat test200.md5
aws s3 cp test200.bin s3://nhom7-data/ --profile nhom7-owner
ssh ceph1 sudo bash -s <<'EOF'
ceph osd erasure-code-profile get ec21 | grep -E '^(k|m|crush-failure-domain)='
ceph osd pool get default.rgw.buckets.data min_size
OBJ=$(rados -p default.rgw.buckets.data ls | head -1); ceph osd map default.rgw.buckets.data "$OBJ"
EOF
```

**Chú thích:** tải file 200 MB lên. `ceph osd map …` cho biết một mảnh của file nằm ở PG nào, trên 3 OSD nào (`up [a,b,c]`): 3 mảnh, 3 OSD, 3 máy khác nhau.

✅ `k=2`, `m=1`, `crush-failure-domain=host`; `min_size: 2`; `up ([x,y,z], …)` gồm 3 OSD khác nhau.

Phần 2: tắt ngang ceph3.

```bash
# @kali
virsh destroy ceph3; T_D=$(date +%s)
sleep 30
ssh ceph1 sudo ceph -s
ssh ceph1 sudo ceph osd tree | grep -E 'host|down'
ssh ceph1 sudo ceph quorum_status | jq -r '.quorum_names | join(",")'
aws s3 cp s3://nhom7-data/test200.bin ./tai-ve.bin --profile nhom7-owner
md5sum tai-ve.bin; cat test200.md5
aws s3 cp nho.txt s3://nhom7-data/nho-khi-thieu-node.txt --profile nhom7-owner
```

**Chú thích:**

- `virsh destroy ceph3`: tắt ngay ceph3 như rút điện, không tắt đúng cách. `T_D=$(date +%s)`: ghi lại giờ tắt để tính mốc 10 phút.
- `sleep 30`: chờ cụm phát hiện máy đã mất.
- `ceph -s`, `osd tree`, `quorum_status`: xem cảnh báo, OSD nào down, MON nào còn trong quorum.
- `aws s3 cp …tai-ve.bin` rồi `md5sum`: tải lại file khi thiếu ceph3; Ceph ghép dữ liệu từ 2 mảnh còn lại.
- Dòng cuối: ghi file mới khi thiếu một máy.

✅ `HEALTH_WARN`: thiếu 1 MON, 1 OSD; dữ liệu `degraded` (thiếu mảnh) nhưng các PG vẫn **active**; `osd.2 … down`; quorum `ceph1,ceph2`; md5 file tải về **trùng** file gốc; ghi file mới **được**.
**Hiểu được gì:** HEALTH_WARN là cảnh báo, không phải hỏng. Còn 2 mảnh (đủ `min_size 2`) nên vẫn đọc ghi. Còn 2/3 MON, vẫn quá nửa, nên cụm vẫn điều khiển được.
👀 **Dashboard:** Overview chuyển **vàng**; Cluster → Hosts: ceph3 offline; Cluster → OSDs: `osd.2` down; Monitors: 2/3 trong quorum.

Phần 3: bật lại ceph3 **trước mốc 10 phút**.

```bash
# @kali
echo "ceph3 đã tắt $(( $(date +%s) - T_D )) giây"
virsh start ceph3
until ssh ceph1 sudo ceph health 2>/dev/null | grep -q HEALTH_OK; do ssh ceph1 sudo ceph pg stat; sleep 10; done
ssh ceph1 sudo ceph -s
```

**Chú thích:**

- **Vì sao trước 10 phút:** Ceph mặc định chờ 600 giây (`mon_osd_down_out_interval`) rồi mới coi OSD là mất hẳn ("out") và tìm chỗ khác để dựng lại mảnh thiếu. Lab chỉ có 3 máy, mà mỗi mảnh phải ở một máy khác nhau, nên không có chỗ để dựng lại: dữ liệu thiếu mảnh tới khi ceph3 quay lại `[dự kiến]`. Bật lại sớm thì Ceph chỉ chép bù phần ghi trong lúc ceph3 vắng.
- Vòng `until …`: cứ 10 giây in tình trạng PG cho tới khi cụm về `HEALTH_OK`.

✅ Khoảng 30 giây sau khi ceph3 khởi động xong, mọi PG `active+clean`; `HEALTH_OK`, 3 MON, 3 OSD.

Vòng chờ **không dừng** dù mọi PG đã `active+clean`: xem `ssh ceph1 sudo ceph health detail`. Nếu thấy `CEPHADM_HOST_CHECK_FAILED` (lúc ceph3 tắt, cephadm SSH vào không được; cảnh báo này không liên quan dữ liệu), bấm `Ctrl+C` rồi:

```bash
# @kali
ssh ceph1 sudo ceph cephadm check-host ceph3 192.168.122.13
ssh ceph1 sudo ceph orch ps ceph3 --refresh
sleep 30; ssh ceph1 sudo ceph health
```

✅ `ceph3 (192.168.122.13) ok`, rồi `HEALTH_OK`. Không dùng `ceph mgr fail` để xóa cảnh báo này (lệnh đó đổi MGR active sang ceph2, dashboard đổi địa chỉ).

**Thử thêm (giống video gốc, tùy chọn):** khi ceph3 đang tắt, đổi `min_size` thành 3 rồi thử đọc file: đọc bị treo, vì Ceph đòi đủ 3 mảnh mới phục vụ. Nhớ **trả về 2 ngay**:

```bash
# @kali — chỉ làm khi ceph3 đang tắt
ssh ceph1 sudo ceph osd pool set default.rgw.buckets.data min_size 3
timeout 25 aws s3 cp s3://nhom7-data/test200.bin /tmp/treo.bin --profile nhom7-owner --cli-read-timeout 10 || echo "Không đọc được: thiếu mảnh so với min_size 3"
ssh ceph1 sudo ceph pg stat
ssh ceph1 sudo ceph osd pool set default.rgw.buckets.data min_size 2
```

✅ Đọc không xong trong 25 giây; `pg stat` có PG `peered` (không active, ngừng phục vụ). Đây là lý do pool EC 2+1 để `min_size 2`.

Chạy UC xong, muốn làm lại từ đầu: quay về snapshot `lab-san-sang` (mục H3).

---

## G. Tùy chọn: UC5a, thêm node ceph4

> **Chỉ làm khi:** máy còn dư RAM. ceph4 cần thêm 2,5 GiB, tổng 4 VM là 14 GiB, Kali chỉ còn khoảng 2 GB. **Đóng hết ứng dụng khác**, kể cả trình duyệt (xem dashboard thì mở đúng 1 tab). Máy treo thì phải tắt nguồn cứng, có thể làm hỏng cụm. Không chắc thì xem video UC5a thay vì làm. `[dự kiến]`

> **Phần này làm gì:** tạo VM ceph4, thêm vào cụm khi cụm đang chạy, tạo OSD mới, xem Ceph tự dời một phần dữ liệu sang. **Xong thì có gì:** cụm 4 node, dung lượng tăng từ 45 lên 60 GiB. Xong thì quay về 3 node bằng snapshot.

### G1. Chụp snapshot và tạo ceph4

```bash
# @kali
free -h
ssh ceph1 sudo ceph osd set noout
for n in ceph3 ceph2 ceph1; do virsh shutdown "$n"; done
until [ -z "$(virsh list --state-running --name | grep -xE 'ceph1|ceph2|ceph3')" ]; do sleep 10; done; echo "Đã tắt"
for n in ceph1 ceph2 ceph3; do virsh snapshot-create-as --domain "$n" --name truoc-uc5a; done
sudo qemu-img convert -f qcow2 -O qcow2 /data/libvirt/base/ubuntu-22.04-server-cloudimg-amd64.img /data/libvirt/images/ceph4-os.qcow2
sudo qemu-img resize /data/libvirt/images/ceph4-os.qcow2 20G
sudo qemu-img create -f qcow2 /data/libvirt/images/ceph4-osd.qcow2 15G
cd ~/nhom7-lab/cloud-init
sudo virt-install --connect qemu:///system --name ceph4 --memory 2560 --vcpus 2 \
  --cpu host-passthrough --osinfo ubuntu22.04 --import \
  --disk path=/data/libvirt/images/ceph4-os.qcow2,format=qcow2,bus=virtio,discard=unmap \
  --disk path=/data/libvirt/images/ceph4-osd.qcow2,format=qcow2,bus=virtio,discard=unmap \
  --network network=default,model=virtio,mac=52:54:00:ce:00:14 \
  --cloud-init user-data=ceph4/user-data,meta-data=ceph4/meta-data \
  --graphics none --console pty,target_type=serial --noautoconsole
cd ~/nhom7-lab
until [ "$(virsh domstate ceph4)" = "shut off" ]; do echo "$(date +%T) ceph4 đang cài…"; sleep 15; done
virsh snapshot-create-as --domain ceph4 --name truoc-uc5a
```

**Chú thích:**

- `free -h`: xem Kali còn bao nhiêu RAM trống (cột `available`). Dưới 3 GB thì đừng làm tiếp.
- Tắt cụm có `noout` rồi chụp `truoc-uc5a` cho 3 VM: điểm quay về cụm 3 node sau khi thử xong.
- 3 lệnh `qemu-img` và `virt-install`: tạo ceph4 giống C1, C3, với RAM 2560 MiB (2,5 GiB). ceph4 chỉ chạy OSD (không MON, không MGR) nên cần ít RAM nhất. Cấu hình cloud-init của ceph4 đã sinh sẵn ở C2.
- Vòng `until … "shut off"`: chờ cloud-init cài xong, ceph4 tự tắt. Chụp `truoc-uc5a` cho cả ceph4.

### G2. Bật cụm và ceph4, thêm ceph4 vào cụm

Bật 3 VM của cụm bằng khối **BẬT** ở mục H1, chờ `HEALTH_OK`. Rồi:

```bash
# @kali
virsh start ceph4
until ssh -o ConnectTimeout=3 -o BatchMode=yes ceph4 true 2>/dev/null; do sleep 3; done; echo "ceph4: SSH OK"
CEPH_PUB=$(ssh ceph1 sudo cat /etc/ceph/ceph.pub)
ssh ceph4 "sudo install -d -m 700 /root/.ssh && sudo touch /root/.ssh/authorized_keys && sudo chmod 600 /root/.ssh/authorized_keys && (sudo grep -qxF '$CEPH_PUB' /root/.ssh/authorized_keys || echo '$CEPH_PUB' | sudo tee -a /root/.ssh/authorized_keys >/dev/null) && echo ceph4: OK"
ssh ceph1 sudo ceph df | grep -A2 'RAW STORAGE'
ssh ceph1 sudo bash -s <<'EOF'
T0=$(date +%s)
ceph orch host add ceph4 192.168.122.14
for i in $(seq 1 18); do ceph orch device ls ceph4 --refresh -f json | jq -e '.[].devices[] | select(.path=="/dev/vdb" and .available)' >/dev/null && break; sleep 10; done
ceph orch daemon add osd ceph4:/dev/vdb
until [ "$(ceph osd stat -f json | jq .num_up_osds)" -eq 4 ]; do sleep 5; done
echo "OSD mới chạy sau $(( $(date +%s) - T0 )) giây"
ceph osd tree
sleep 5
while ceph pg stat | grep -qE 'backfill|recover|peering|remapped|misplaced|degraded|activating'; do ceph pg stat; sleep 10; done
echo "Dời dữ liệu xong sau $(( $(date +%s) - T0 )) giây"
ceph osd df
ceph df | grep -A2 'RAW STORAGE'
EOF
```

**Chú thích:**

- Khối chép `CEPH_PUB` sang ceph4: giống D4, cho cephadm vào được ceph4.
- `ceph df | grep -A2 'RAW STORAGE'`: ghi tổng dung lượng **trước** khi thêm (khoảng 45 GiB).
- `ceph orch host add ceph4 …`: đưa ceph4 vào cụm khi cụm đang chạy.
- Vòng `for i …`: chờ cephadm thấy ổ `/dev/vdb` trống trên ceph4 (cephadm phải tải image Ceph về ceph4 trước, cần Internet).
- `ceph orch daemon add osd ceph4:/dev/vdb`: tạo OSD mới (`osd.3`). Bước này tách riêng nhờ D6 đã đặt OSD ở chế độ "không tự quản".
- Vòng `while ceph pg stat | grep -qE 'backfill|…'`: Ceph tự tính lại vị trí, dời **một phần** dữ liệu sang OSD mới cho đều (backfill). Trong lúc dời, cụm vẫn phục vụ bình thường.

✅ (18/12) OSD mới chạy sau khoảng 52 giây; dời xong sau khoảng 88 giây; `osd tree` có host `ceph4` với `osd.3 up`; `osd df` có 4 OSD; tổng dung lượng từ 45 GiB lên 60 GiB. Trên máy yếu hơn có thể chậm hơn.
**Hiểu được gì:** thêm máy là thêm dung lượng mà không phải dừng hệ thống. 60 GiB là dung lượng **thô**; với EC 2+1, phần dùng được khoảng 2/3.
👀 **Dashboard:** Cluster → Hosts: thêm ceph4; Cluster → OSDs: thêm `osd.3`; Overview: dung lượng tăng, lúc dời dữ liệu có thể hiện vàng tạm thời.

### G3. Quay về cụm 3 node

```bash
# @kali
for n in ceph1 ceph2 ceph3 ceph4; do virsh destroy "$n" 2>/dev/null; done
for n in ceph1 ceph2 ceph3 ceph4; do virsh snapshot-revert "$n" truoc-uc5a; done
```

**Chú thích:** ceph4 giờ là thành viên thật của cụm; gỡ ra đúng cách mất nhiều bước. Cách đơn giản là quay cả 4 VM về `truoc-uc5a`. ceph4 về trạng thái "đã cài Ubuntu, chưa vào cụm" và để tắt. Sau đó bật cụm bằng khối **BẬT** ở H1 (snapshot chụp lúc có `noout`, khối BẬT tự bỏ cờ).

---

## H. Vận hành và xử lý sự cố

### H1. Tắt và bật cụm mỗi buổi

Quy tắc: gỡ ổ RBD trên Kali trước, đặt `noout`, tắt VM; lúc bật lại chờ mọi OSD chạy rồi mới bỏ `noout`.

**TẮT**

```bash
# @kali
sudo rbd device list
ssh ceph1 sudo ceph osd set noout
for n in ceph4 ceph3 ceph2 ceph1; do [ "$(virsh domstate "$n" 2>/dev/null)" = "running" ] && virsh shutdown "$n"; done
until [ -z "$(virsh list --state-running --name | grep -xE 'ceph1|ceph2|ceph3|ceph4')" ]; do echo "$(date +%T) chờ VM tắt…"; sleep 15; done; echo "Đã tắt"
```

**Chú thích:** `rbd device list` phải trống (còn ổ thì `sudo umount /mnt/rbd; sudo rbd device unmap /dev/rbd0`). `noout`: Ceph không dời dữ liệu khi các máy tắt. Tắt máy đúng cách theo thứ tự ngược, ceph1 sau cùng. **Đừng tắt laptop khi VM còn chạy**: VM bị tắt ngang như mất điện.

**BẬT**

```bash
# @kali
for n in ceph1 ceph2 ceph3; do virsh start "$n"; done
for n in ceph1 ceph2 ceph3; do until ssh -o ConnectTimeout=3 -o BatchMode=yes "$n" true 2>/dev/null; do sleep 3; done; echo "$n: SSH OK"; done
until ssh ceph1 sudo ceph osd stat -f json 2>/dev/null | jq -e '.num_osds > 0 and .num_up_osds == .num_osds' >/dev/null; do sleep 15; done; echo "Mọi OSD đã up"
ssh ceph1 sudo ceph osd unset noout
until ssh ceph1 sudo ceph health 2>/dev/null | grep -q '^HEALTH_OK'; do sleep 15; done; echo "HEALTH_OK"
ssh ceph1 sudo ceph -s
ssh ceph1 sudo ceph mgr services
```

**Chú thích:** bật 3 VM, chờ SSH được, chờ **mọi** OSD chạy rồi mới bỏ `noout` (bỏ sớm thì Ceph có thể dời dữ liệu oan). Chờ `HEALTH_OK`. `mgr services` in địa chỉ dashboard hiện tại: dashboard đi theo MGR active, có thể là ceph1 hoặc ceph2.

✅ `HEALTH_OK` sau 2–5 phút. Quá 10 phút: `Ctrl+C`, xem `ssh ceph1 sudo ceph health detail` và mục H5.

### H2. Snapshot có những bản nào

| Snapshot | Chụp ở | Trạng thái | Dùng khi |
|---|---|---|---|
| `s0-os-ready` | C4 | Ubuntu sẵn sàng, chưa có Ceph | Dựng Ceph hỏng, làm lại từ phần D |
| `lab-san-sang` | E8 | Đủ dịch vụ, chưa chạy UC | Chạy UC xong muốn làm lại từ đầu |
| `truoc-uc5a` | G1 | Như lúc trước khi thử UC5a | Quay về 3 node sau UC5a |

### H3. Quay về một snapshot

```bash
# @kali
SNAP=lab-san-sang
sudo rbd device list
for n in ceph1 ceph2 ceph3; do virsh destroy "$n" 2>/dev/null; done
for n in ceph1 ceph2 ceph3; do virsh snapshot-revert "$n" "$SNAP"; done
```

**Chú thích:** đặt tên snapshot vào biến `SNAP` (đổi thành `s0-os-ready` nếu cần). `virsh destroy`: tắt ngay mọi VM; trạng thái hiện tại **bị bỏ**. `snapshot-revert`: đưa **cả 3 VM** về đúng lúc chụp. Sau đó bật cụm bằng khối BẬT ở H1. Quay về `s0-os-ready` thì không có cụm Ceph, chỉ cần `virsh start` rồi làm lại từ phần D.

Máy bị tắt ngang (mất điện, tắt laptop khi VM còn chạy): cứ quay về `lab-san-sang` là chắc nhất. Trước khi revert, xem `virsh dominfo ceph1 | grep -i 'managed save'`; nếu là `yes` thì chạy `virsh managedsave-remove ceph1` (làm cho cả 3 VM).

### H4. VM thiếu RAM

**Dấu hiệu:** lệnh `ceph` chậm hẳn, một tiến trình Ceph cứ khởi động lại, `ceph health detail` có `RECENT_CRASH` hay `CEPHADM_FAILED_DAEMON`.

```bash
# @kali
free -h
for n in ceph1 ceph2 ceph3; do echo -n "$n: "; ssh "$n" free -h | awk '/^Mem/ {print "dùng", $3, "/", $2, " còn", $7}'; done
for n in ceph1 ceph2 ceph3; do echo "== $n"; ssh "$n" "sudo journalctl -k --no-pager | grep -iE 'out of memory|oom-kill' | tail -3"; done
```

**Chú thích:** dòng đầu xem RAM của Kali; vòng 2 xem RAM của từng VM; vòng 3 tìm dấu vết kernel giết tiến trình vì hết RAM (OOM).

**Tăng RAM cho một VM** (ví dụ ceph3 lên 3,5 GiB). Tắt cụm bằng khối TẮT ở H1 trước, rồi:

```bash
# @kali
virsh setmaxmem ceph3 3584M --config
virsh setmem ceph3 3584M --config
virsh dominfo ceph3 | grep -i memory
```

**Chú thích:** đổi RAM tối đa và RAM cấp cho VM; `--config` lưu vào cấu hình, có hiệu lực từ lần bật sau. Tổng RAM 3 VM nên giữ dưới khoảng 12,5 GiB để Kali còn chỗ chạy. Giảm RAM thì làm ngược lại.

### H5. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Vòng chờ `until ssh … BatchMode=yes …` chạy mãi | Khóa SSH có mật khẩu mà terminal chưa `ssh-add`; hoặc VM chưa khởi động xong | `Ctrl+C`, chạy `eval "$(ssh-agent -s)"; ssh-add`, chạy lại. Vẫn vậy: `virsh list --all`, `virsh console ceph1` |
| `virsh list --all` trống, `Network not found` | `virsh` đang nối nhầm libvirt riêng của user | Xem lại dòng `uri_default` ở B1; `virsh uri` phải ra `qemu:///system` |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | Tạo lại VM nên khóa của VM đổi | `ssh-keygen -R ceph1` (và `ssh-keygen -R 192.168.122.11`) |
| aws cli in `NoneType` hoặc `None` thay vì lỗi | Lỗi hiển thị của aws cli; RGW thật ra trả 403 | Dùng `s3try` (E6) để thấy mã thật |
| `noout flag(s) set` sau khi bật cụm | Quên bỏ cờ | `ssh ceph1 sudo ceph osd unset noout` |
| `CEPHADM_HOST_CHECK_FAILED` sau khi bật lại một máy | cephadm chưa kiểm lại máy đó | `ssh ceph1 sudo ceph cephadm check-host ceph3 192.168.122.13` (đổi tên, IP cho đúng máy) |
| `MON_CLOCK_SKEW`, hoặc S3 báo `RequestTimeTooSkewed` | Giờ lệch | Kali: `chronyc tracking`. Mỗi VM: `ssh ceph1 chronyc -n sources` phải có `^* 192.168.122.1`. Ép chỉnh: `for n in ceph1 ceph2 ceph3; do ssh "$n" sudo chronyc makestep; done` |
| `OSD_FULL`, `OSD_NEARFULL` mãi | Quên trả ngưỡng sau UC6-V1 | 3 lệnh trả ngưỡng ở cuối F6 |
| `RECENT_CRASH` | Có tiến trình từng chết (thường do thiếu RAM) | Xem H4; xử lý xong: `ssh ceph1 sudo ceph crash archive-all` |
| `MDS_INSUFFICIENT_STANDBY` | Một máy có MDS đang tắt | Bật lại máy đó |
| Samba không chạy, `smbclient` báo `Connection refused` | Bản vá podman bị mất (Samba được triển khai lại) | Chạy lại khối vá ở E2 |
| Lệnh trên Kali treo khi cụm tắt | Còn ổ RBD gắn vào Kali | `sudo umount -l /mnt/rbd; sudo rbd device unmap -o force /dev/rbd0` |
| Dashboard không mở | MGR active chuyển sang ceph2 | `ssh ceph1 sudo ceph mgr services` lấy địa chỉ mới |
| Tiến trình Ceph chết, log có `Illegal instruction` | VM không dùng `host-passthrough` | `virsh dumpxml ceph1 \| grep "cpu mode"`; sửa bằng `virsh edit ceph1` khi VM tắt |

**Nguyên tắc khi gặp lỗi:** đọc `ssh ceph1 sudo ceph health detail` trước. Xem tiến trình nào không chạy: `ssh ceph1 sudo ceph orch ps | grep -v running`. Xem nhật ký của cephadm: `ssh ceph1 sudo ceph log last cephadm`. Hỏng nặng ở phần D hoặc E: quay về `s0-os-ready` (H3) làm lại, thường nhanh hơn sửa.

---

## Phụ lục: các giá trị của lab

| Giá trị | Ý nghĩa |
|---|---|
| `~/nhom7-lab` | Thư mục làm việc trên Kali: `cloud-init/`, `check-node.sh`, `lab-helpers.sh`, `smb.cred`, `demo/` |
| `/data/libvirt/images` | Nơi chứa ổ đĩa của các VM |
| `ceph1` `.11`, `ceph2` `.12`, `ceph3` `.13`, `ceph4` `.14` | Tên và IP (`192.168.122.x`) của từng VM |
| `52:54:00:ce:00:11` … `:14` | MAC của từng VM, gắn với IP cố định |
| `labadmin` | User đăng nhập trong mọi VM |
| `https://192.168.122.11:8443/`, user `admin` | Dashboard (đổi theo MGR active, xem `ceph mgr services`) |
| `cephfs`, subvolume `nhom7` | Hệ thống file CephFS và thư mục đem chia sẻ |
| `//192.168.122.12/nhom7-share`, user `nhom7user` | Share SMB trên ceph2 |
| `default.rgw.buckets.data`, profile `ec21` | Pool EC 2+1 chứa dữ liệu S3 |
| `http://192.168.122.11` | Địa chỉ S3 (RGW trên ceph1, cổng 80) |
| `nhom7-owner`, `alice-ro`, `quota-user`, `rl-user` | 4 user S3 (key nằm trong `~/.aws/credentials`, không in ra) |
| `nhom7-data`, `quota-test`, `rl-test` | 3 bucket |
| pool `rbd`, ổ `nhom7-disk`, user `client.kali-rbd` | Block (UC2); khóa nằm ở `/etc/ceph/ceph.client.kali-rbd.keyring` |

**Không bao giờ** dán mật khẩu, access key, secret key hay nội dung file keyring vào tài liệu, tin nhắn hay ảnh chụp màn hình. Khi cần chia sẻ kết quả lệnh, che các dòng đó trước.

Đọc thêm: giải thích 6 UC cho người mới [`docs/giai-thich-uc.md`](../docs/giai-thich-uc.md); hướng dẫn thuyết trình demo [`docs/huong-dan-demo.md`](../docs/huong-dan-demo.md); runbook đầy đủ của lab thực hiện chính [01](01-host-setup.md) đến [07](07-operations-troubleshooting.md).
