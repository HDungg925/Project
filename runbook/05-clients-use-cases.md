# 05 · Client trên Kali và nghiệm thu UC1–UC6

[← 04 – Dịch vụ lưu trữ](04-storage-services.md) · [README](README.md) · Tiếp: [06 – Thêm node ceph4 →](06-scale-out-node.md)

> **Mục tiêu:** cấu hình client S3 (aws cli, rclone, boto3) trên Kali, làm toàn bộ phần **chuẩn bị** (`UCx-Pn`) của
> 6 use case và chạy **nghiệm thu** từng UC bằng đúng các lệnh demo (`UCx-Dn`) của tài liệu nhóm T6. UC5 phần thêm node
> và node chết tập ở bước 06. **Chạy ở:** Kali (chủ yếu) và ceph1. **Thời gian:** 60–90 phút.

> **Muốn hiểu vì sao chạy từng lệnh?** Giải thích 6 use case cho người mới (thuật ngữ, lý do từng lệnh, dashboard, câu hỏi thường gặp): [docs/giai-thich-uc.md](../docs/giai-thich-uc.md).

**Giá trị dùng trong bước này** — đã ghi thẳng trong các lệnh bên dưới. Bảng tổng và cách đổi giá trị: [README mục 5](README.md#5-giá-trị-của-lab-ghi-thẳng-trong-lệnh).

| Giá trị | Ý nghĩa |
|---|---|
| `~/nhom7-lab` | thư mục làm việc của lab trên Kali (chứa `cloud-init/`, `check-node.sh`, `smb.cred`, `demo/`) |
| `ceph1` `ceph2` `ceph3` | 3 node dựng cụm Ceph ban đầu |
| `ceph1` | node chạy các lệnh quản trị Ceph (node bootstrap) |
| ceph1 `192.168.122.11` · ceph2 `192.168.122.12` · ceph3 `192.168.122.13` · ceph4 `192.168.122.14` | IP cố định của từng node |
| `cephfs` | tên hệ thống file CephFS |
| `nhom7-share` | tên share SMB mà client nhìn thấy |
| `ceph2` | máy chạy Samba (gateway SMB), IP `192.168.122.12` |
| `default.rgw.buckets.data` | pool chứa dữ liệu object của RGW (pool EC) |
| `nhom7` | tên service RGW trong cephadm (daemon tên `rgw.nhom7…`) |
| `http://192.168.122.11` | địa chỉ S3 mà client gọi tới (= RGW trên ceph1) |
| `us-east-1` | region khai báo cho client S3 |
| `nhom7-data` | bucket chính dùng cho UC3–UC6 |
| `rbd` | pool chứa ổ đĩa RBD |
| `nhom7-disk` | tên ổ đĩa RBD cấp cho Kali (UC2) |
| `1024` | dung lượng ổ RBD, đơn vị MB (= 1 GiB) |
| `kali-rbd` | user Ceph riêng của Kali (đầy đủ: `client.kali-rbd`) |
| `/mnt/rbd` | thư mục trên Kali để gắn ổ RBD |

Kịch bản demo đầy đủ, thời lượng và checklist buổi báo cáo: tài liệu nhóm **T6, T8**. Bước này chỉ bảo đảm mọi UC **chạy được**.

Đầu phiên trên Kali: gõ `bash` , `set +H`, rồi `eval "$(ssh-agent -s)"; ssh-add` (nếu khóa SSH có passphrase) (README mục 4).

---

## 5.0 File mẫu dùng chung

```bash
# @kali
mkdir -p ~/nhom7-lab/demo && cd ~/nhom7-lab/demo
[ -f baocao.pdf ] || head -c 8M /dev/urandom > baocao.pdf     # nên thay bằng 1 file PDF thật vài MB
echo test > nho.txt
[ -f file100.bin ] || dd if=/dev/urandom of=file100.bin bs=1M count=100 status=none
[ -f test200.bin ] || dd if=/dev/urandom of=test200.bin bs=1M count=200 status=none
md5sum test200.bin | tee test200.md5                           # UC5-P2: ghi lại md5
ls -lh
```

**Chú thích:**

- `mkdir -p ~/nhom7-lab/demo && cd ~/nhom7-lab/demo` — tạo và đi vào thư mục chứa file mẫu cho các UC.
- `[ -f baocao.pdf ] || head -c 8M /dev/urandom > baocao.pdf` — nếu chưa có `baocao.pdf` thì tạo một file giả 8 MB chứa dữ liệu ngẫu nhiên (có thể thay bằng file PDF thật).
- `echo test > nho.txt` — tạo file nhỏ chứa chữ `test`.
- `[ -f file100.bin ] || dd if=/dev/urandom of=file100.bin bs=1M count=100 status=none` — nếu chưa có thì tạo file 100 MB ngẫu nhiên (`dd` chép 100 khối, mỗi khối 1 MB; `status=none` không in tiến trình); tương tự với `test200.bin` (200 MB).
- `md5sum test200.bin | tee test200.md5` — tính mã md5 của `test200.bin`, vừa in ra màn hình vừa lưu vào file `test200.md5` để so ở UC5.
- `ls -lh` — liệt kê file trong thư mục kèm kích thước dễ đọc.

---

## 5.1 Profile aws cli và hàm tạo user RGW (gotcha S1, S4)

Mọi profile dùng chung endpoint RGW, region `us-east-1`, path-style, checksum `when_required`:

```bash
# @kali
mkdir -p ~/.aws && chmod 700 ~/.aws
touch ~/.aws/config ~/.aws/credentials && chmod 600 ~/.aws/config ~/.aws/credentials
sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' ~/.aws/config
{
  echo "# BEGIN nhom7-lab"
  for p in nhom7-owner alice-ro quota-user rl-user; do
    printf '[profile %s]\nregion = %s\nendpoint_url = %s\nrequest_checksum_calculation = when_required\nresponse_checksum_validation = when_required\ns3 =\n    addressing_style = path\n\n' \
      "$p" us-east-1 http://192.168.122.11
  done
  echo "# END nhom7-lab"
} >> ~/.aws/config
cat ~/.aws/config
```

**Chú thích:**

- `mkdir -p ~/.aws && chmod 700 ~/.aws` — tạo thư mục cấu hình của aws cli, chỉ chủ được vào.
- `touch ~/.aws/config ~/.aws/credentials && chmod 600 …` — tạo 2 file (nếu chưa có) và đặt quyền chỉ chủ đọc/ghi: `config` chứa cấu hình, `credentials` chứa key.
- `sed -i '/# BEGIN nhom7-lab/,/# END nhom7-lab/d' ~/.aws/config` — xóa khối cấu hình cũ của lab (nếu có), để chạy lại không trùng.
- Khối `{ … } >> ~/.aws/config` — ghi thêm vào cuối file một khối gồm 4 profile (`nhom7-owner`, `alice-ro`, `quota-user`, `rl-user`); mỗi profile ghi: region `us-east-1`, địa chỉ RGW (`endpoint_url`), tắt checksum mặc định (`when_required`) và kiểu địa chỉ path-style.
- `cat ~/.aws/config` — xem nội dung file để kiểm.

Hàm `rgw_user <uid> "<tên hiển thị>"`: tạo user trên RGW (nếu chưa có) rồi đưa access key/secret key **thẳng** vào `~/.aws/credentials` — key không hiện trên màn hình, không nằm trong lịch sử lệnh:

```bash
# @kali — định nghĩa lại hàm này mỗi khi mở terminal mới
rgw_user() {
  local uid="$1" name="$2" json
  ssh ceph1 sudo radosgw-admin user info --uid="$uid" >/dev/null 2>&1 \
    || ssh ceph1 sudo radosgw-admin user create --uid="$uid" --display-name="'$name'" >/dev/null
  json=$(ssh ceph1 sudo radosgw-admin user info --uid="$uid") || return 1
  aws configure set aws_access_key_id     "$(jq -r '.keys[0].access_key' <<<"$json")" --profile "$uid"
  aws configure set aws_secret_access_key "$(jq -r '.keys[0].secret_key' <<<"$json")" --profile "$uid"
  echo "$uid: key đã nằm trong ~/.aws/credentials (profile $uid)"
}
```

**Chú thích:**

- `rgw_user() { … }` — định nghĩa hàm `rgw_user`, gọi bằng `rgw_user <tên-user> "<tên hiển thị>"`.
- `ssh … radosgw-admin user info … || ssh … radosgw-admin user create …` — trên ceph1: nếu user S3 chưa có (lệnh `info` thất bại) thì tạo mới (`||` = "nếu lệnh trước thất bại thì chạy lệnh sau"); `>/dev/null` để không in key.
- `json=$(ssh … radosgw-admin user info …)` — lấy thông tin user (dạng JSON, có access key và secret key) vào biến, không in ra.
- `aws configure set aws_access_key_id … --profile "$uid"` — dùng `jq` lấy access key trong JSON và ghi vào `~/.aws/credentials`, đúng profile cùng tên user; dòng sau làm tương tự với secret key.
- `echo …` — báo đã ghi key xong.

**✅ Kiểm tra aws cli dùng đúng endpoint** (làm ở 5.5, ngay sau khi có user `nhom7-owner`): `aws s3 ls --profile nhom7-owner` chạy **không lỗi**.
Nếu báo `InvalidAccessKeyId` hoặc nhắc tới `amazonaws.com`: aws cli quá cũ, không đọc `endpoint_url` trong profile và đang gọi sang AWS thật → thêm `--endpoint-url http://192.168.122.11` vào mọi lệnh `aws`, hoặc cập nhật aws cli (bước 1.8).

---

## 5.2 rclone (client S3 thứ hai) và script presigned URL (boto3)

rclone đọc key từ chính profile aws `nhom7-owner` (`env_auth` + `profile`), không chép key thêm lần nữa:

```bash
# @kali
mkdir -p ~/.config/rclone && touch ~/.config/rclone/rclone.conf && chmod 600 ~/.config/rclone/rclone.conf
sed -i '/^\[ceph\]$/,/^$/d' ~/.config/rclone/rclone.conf
cat >> ~/.config/rclone/rclone.conf <<EOF
[ceph]
type = s3
provider = Ceph
env_auth = true
profile = nhom7-owner
endpoint = http://192.168.122.11
region = us-east-1
force_path_style = true

EOF
rclone config show ceph
```

**Chú thích:**

- `mkdir -p ~/.config/rclone && touch …rclone.conf && chmod 600 …` — tạo thư mục và file cấu hình của rclone, chỉ chủ đọc/ghi.
- `sed -i '/^\[ceph\]$/,/^$/d' …` — xóa khối `[ceph]` cũ (từ dòng `[ceph]` tới dòng trống kế tiếp), nếu có.
- `cat >> … <<EOF … EOF` — thêm khối `[ceph]`: kiểu S3, nhà cung cấp Ceph, lấy key từ profile aws `nhom7-owner` (`env_auth = true`, `profile = …`), địa chỉ RGW, region, kiểu path-style.
- `rclone config show ceph` — in cấu hình remote `ceph` để kiểm.

Script tạo presigned URL (dùng ở UC3-D3; key lấy từ profile, script không chứa bí mật):

```bash
# @kali
cat > ~/nhom7-lab/demo/presign.py <<'EOF'
"""Tạo presigned URL (GET) cho một object trên Ceph RGW.

Dùng: AWS_PROFILE=nhom7-owner S3_ENDPOINT=http://192.168.122.11 python3 presign.py <bucket> <key> [giay]
Key/secret lấy từ ~/.aws/credentials theo AWS_PROFILE; script không chứa bí mật nào.
"""
import os
import sys

import boto3
from botocore.config import Config

bucket = sys.argv[1] if len(sys.argv) > 1 else "nhom7-data"
key = sys.argv[2] if len(sys.argv) > 2 else "baocao.pdf"
expires = int(sys.argv[3]) if len(sys.argv) > 3 else 60          # gotcha S5: hạn ngắn

cfg = {"signature_version": "s3v4", "s3": {"addressing_style": "path"}}
try:   # botocore >= 1.36: tắt checksum mặc định (gotcha S1)
    config = Config(**cfg, request_checksum_calculation="when_required",
                    response_checksum_validation="when_required")
except TypeError:   # botocore cũ: không có 2 tùy chọn này, cũng không bật checksum mặc định
    config = Config(**cfg)

session = boto3.Session(profile_name=os.environ.get("AWS_PROFILE", "nhom7-owner"))
s3 = session.client("s3",
                    endpoint_url=os.environ.get("S3_ENDPOINT", "http://192.168.122.11"),
                    region_name=os.environ.get("S3_REGION", "us-east-1"),
                    config=config)
print(s3.generate_presigned_url("get_object",
                                Params={"Bucket": bucket, "Key": key},
                                ExpiresIn=expires))
EOF
```

**Chú thích:**

- `cat > ~/nhom7-lab/demo/presign.py <<'EOF' … EOF` — ghi script Python `presign.py` vào thư mục demo (`'EOF'` có nháy nên nội dung giữ nguyên, không thay biến).
- Script làm gì: đọc tên bucket, tên object và số giây hiệu lực từ dòng lệnh (mặc định `nhom7-data`, `baocao.pdf`, 60 giây); dùng thư viện boto3 với key trong profile aws; tạo một đường link tải (presigned URL) có chữ ký, ai có link đều tải được cho tới khi hết hạn; in link ra màn hình.

---

## 5.3 UC1 – File: SMB trên CephFS

Phần chuẩn bị UC1-P1..P6 (CephFS, subvolume, cụm SMB, share, `smbclient -L`) **đã làm ở bước 4.1–4.2**.

```bash
# @ceph1 (root) — UC1-P7: số liệu "trước" để so ở UC1-D3
ceph df | grep -E 'POOL|cephfs'
```

**Chú thích:**

- `ceph df | grep -E 'POOL|cephfs'` — xem dung lượng các pool, chỉ giữ dòng tiêu đề và các pool của CephFS (để so "trước – sau").

**Nghiệm thu (= UC1-D1→D3):**

```bash
# @kali
cd ~/nhom7-lab/demo
smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'put baocao.pdf; ls'                    # UC1-D1
smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'get baocao.pdf baocao-tai-ve.pdf'      # UC1-D2
md5sum baocao.pdf baocao-tai-ve.pdf                                                    # TRÙNG nhau
```

**Chú thích:**

- `cd ~/nhom7-lab/demo` — đi vào thư mục có file mẫu.
- `smbclient //192.168.122.12/nhom7-share -A … -c 'put baocao.pdf; ls'` — đăng nhập share `nhom7-share` trên ceph2 (`192.168.122.12`) bằng file `smb.cred`, tải `baocao.pdf` lên rồi liệt kê file trên share.
- `smbclient … -c 'get baocao.pdf baocao-tai-ve.pdf'` — tải file từ share về Kali với tên mới.
- `md5sum baocao.pdf baocao-tai-ve.pdf` — so mã md5 của file gốc và file tải về; trùng nhau là dữ liệu nguyên vẹn.

```bash
# @ceph1 (root) — UC1-D3
ceph fs status cephfs       # MDS active; pool data có dữ liệu
ceph df | grep -E 'POOL|cephfs'     # STORED của cephfs.cephfs.data tăng khoảng 8 MiB so với UC1-P7
```

**Chú thích:**

- `ceph fs status cephfs` — xem MDS đang active và dung lượng các pool CephFS.
- `ceph df | grep …` — xem lại dung lượng pool CephFS; cột STORED tăng chứng tỏ file đã nằm trong Ceph.

**✅ Đạt khi:** md5 trùng; MDS active; STORED tăng. Khi demo dùng `-A smb.cred` thì **không phải gõ mật khẩu** (giảm rủi ro ghi ở T8.1).
Dọn sau khi tập: `smbclient //192.168.122.12/nhom7-share -A ~/nhom7-lab/smb.cred -c 'del baocao.pdf'; rm -f baocao-tai-ve.pdf`.

---

## 5.4 UC2 – Block: RBD (mức ngắn; gotcha K1–K4)

```bash
# @ceph1 (root) — UC2-P1
rbd create --size 1024 rbd/nhom7-disk      # 1024 MB = 1 GiB, cấp phát mỏng
rbd info rbd/nhom7-disk | grep -E 'size|features'
```

**Chú thích:**

- `rbd create --size 1024 rbd/nhom7-disk` — tạo ổ đĩa ảo RBD `nhom7-disk` 1 GiB trong pool `rbd` (cấp phát mỏng: chưa chiếm chỗ cho tới khi ghi).
- `rbd info … | grep -E 'size|features'` — xem kích thước và các tính năng của ổ.

**Nghiệm thu (= UC2-D1→D2, keyring chỉ root đọc được nên `rbd` chạy với sudo):**

```bash
# @kali
cd ~/nhom7-lab/demo
sudo rbd ls --id kali-rbd                                      # nhom7-disk
sudo rbd info rbd/nhom7-disk --id kali-rbd             # size 1 GiB
DEV=$(sudo rbd device map rbd/nhom7-disk --id kali-rbd); echo "$DEV"   # /dev/rbd0
lsblk "$DEV"
sudo mkfs.ext4 -q "$DEV"
sudo mount "$DEV" /mnt/rbd
sudo cp baocao.pdf /mnt/rbd/ && sync
md5sum baocao.pdf /mnt/rbd/baocao.pdf                              # TRÙNG nhau
df -h /mnt/rbd
```

**Chú thích:**

- `cd ~/nhom7-lab/demo` — đi vào thư mục có file mẫu.
- `sudo rbd ls --id kali-rbd` — dùng user `kali-rbd` liệt kê các ổ RBD trong pool `rbd`.
- `sudo rbd info … --id …` — xem thông tin ổ `nhom7-disk`.
- `DEV=$(sudo rbd device map … --id …); echo "$DEV"` — "cắm" ổ RBD vào Kali như một ổ cứng thật (thường là `/dev/rbd0`), lưu tên thiết bị vào biến `DEV` và in ra.
- `lsblk "$DEV"` — xem thiết bị mới như một ổ đĩa 1G.
- `sudo mkfs.ext4 -q "$DEV"` — định dạng (format) ổ bằng filesystem ext4; `-q` in ít thông báo.
- `sudo mount "$DEV" /mnt/rbd` — gắn ổ vào thư mục `/mnt/rbd` để dùng như một thư mục bình thường.
- `sudo cp baocao.pdf /mnt/rbd/ && sync` — chép file vào ổ, `sync` ép ghi hết dữ liệu xuống ổ ngay.
- `md5sum …` — so md5 của file gốc và file trên ổ RBD.
- `df -h /mnt/rbd` — xem dung lượng ổ đã gắn.

```bash
# @ceph1 (root)
ceph df | grep -E "POOL|^rbd "                                  # pool rbd có STORED > 0
```

**Chú thích:**

- `ceph df | grep -E "POOL|^rbd "` — xem dung lượng pool `rbd` (STORED > 0 là dữ liệu đã nằm trong Ceph).

**Ngay sau UC2 — gỡ ổ (K2)**, nếu không lệnh trên Kali có thể treo khi cụm có sự cố hoặc bị tắt:

```bash
# @kali
sudo umount /mnt/rbd
sudo rbd device unmap "$DEV"
sudo rbd device list                                                 # trống
```

**Chú thích:**

- `sudo umount /mnt/rbd` — gỡ ổ khỏi thư mục `/mnt/rbd`.
- `sudo rbd device unmap "$DEV"` — "rút" ổ RBD khỏi Kali.
- `sudo rbd device list` — liệt kê các ổ RBD đang cắm; trống là đã gỡ hết.

**✅ Đạt khi:** `/dev/rbd0` xuất hiện, format + mount + ghi được, md5 trùng, pool `rbd` có dữ liệu.
`rbd device map` lỗi feature (K3): `dmesg | tail`; tạo lại image với `--image-feature layering`.

**UC2-P3 — trước buổi demo**, tạo lại image để UC2-D1 bắt đầu từ ổ trống (và `mkfs` không hỏi xác nhận):

```bash
# @ceph1 (root)
rbd rm rbd/nhom7-disk && rbd create --size 1024 rbd/nhom7-disk
```

**Chú thích:**

- `rbd rm rbd/nhom7-disk && rbd create …` — xóa ổ RBD cũ (cả dữ liệu trong đó) rồi tạo lại ổ trống cùng tên, để buổi demo bắt đầu từ ổ mới.

---

## 5.5 UC3 – Object: một endpoint S3, nhiều client

```bash
# @kali — UC3-P1, UC3-P2
rgw_user nhom7-owner "Nhom 7 owner"
aws s3 mb s3://nhom7-data --profile nhom7-owner
aws s3 ls --profile nhom7-owner                                      # thấy nhom7-data
```

**Chú thích:**

- `rgw_user nhom7-owner "Nhom 7 owner"` — gọi hàm ở mục 5.1: tạo user S3 `nhom7-owner` trên RGW và ghi key vào profile aws cùng tên.
- `aws s3 mb s3://nhom7-data --profile nhom7-owner` — tạo bucket `nhom7-data` (`mb` = make bucket).
- `aws s3 ls --profile nhom7-owner` — liệt kê các bucket của user.

**Nghiệm thu (= UC3-D1→D4):**

```bash
# @kali
cd ~/nhom7-lab/demo
# UC3-D1: aws cli
aws s3 cp baocao.pdf s3://nhom7-data/ --profile nhom7-owner
aws s3 ls s3://nhom7-data/ --profile nhom7-owner
# UC3-D2: client thứ hai, cùng endpoint, cùng bucket
rclone ls ceph:nhom7-data
# UC3-D3: presigned URL hạn 60 giây
URL=$(AWS_PROFILE=nhom7-owner S3_ENDPOINT=http://192.168.122.11 python3 presign.py nhom7-data baocao.pdf 60)
curl -s -o /dev/null -w '%{http_code}\n' "$URL"                      # 200
# UC3-D4: multipart (aws cli tự chia part 8 MiB khi file > 8 MiB)
aws s3 cp file100.bin s3://nhom7-data/ --profile nhom7-owner
aws s3api head-object --bucket nhom7-data --key file100.bin --profile nhom7-owner --query ETag --output text   # "...-13"
# Sau >= 60 giây kể từ lúc tạo URL:
curl -s -o /dev/null -w '%{http_code}\n' "$URL"                      # 403 (URL hết hạn)
```

**Chú thích:**

- `aws s3 cp baocao.pdf s3://nhom7-data/ …` — tải file lên bucket bằng aws cli.
- `aws s3 ls s3://nhom7-data/ …` — liệt kê object trong bucket.
- `rclone ls ceph:nhom7-data` — liệt kê cùng bucket bằng chương trình thứ hai (rclone), qua cùng địa chỉ RGW.
- `URL=$(AWS_PROFILE=… S3_ENDPOINT=… python3 presign.py …)` — chạy script tạo link tải có hạn 60 giây, lưu link vào biến `URL`.
- `curl -s -o /dev/null -w '%{http_code}\n' "$URL"` — thử tải bằng link (không cần key), chỉ in mã HTTP: 200 là tải được; chạy lại sau 60 giây sẽ ra 403 vì link hết hạn.
- `aws s3 cp file100.bin …` — tải file 100 MB lên; aws cli tự chia thành nhiều phần (multipart upload).
- `aws s3api head-object … --query ETag --output text` — xem mã ETag của object; có đuôi `-13` nghĩa là được tải lên thành 13 phần.

**✅ Đạt khi:** aws cli và rclone thấy cùng object; presigned URL 200 rồi 403; ETag của `file100.bin` có hậu tố `-13` (100 MiB / 8 MiB = 13 part; S3: ETag multipart không phải md5).

<details>
<summary><b>UC3-S1 (Should, D14 chưa chốt): versioning trên bucket riêng <code>nhom7-ver</code></b></summary>

```bash
# @kali
aws s3 mb s3://nhom7-ver --profile nhom7-owner
aws s3api put-bucket-versioning --bucket nhom7-ver --versioning-configuration Status=Enabled --profile nhom7-owner
echo "ban 1" > ghichu.txt && aws s3 cp ghichu.txt s3://nhom7-ver/ --profile nhom7-owner
echo "ban 2" > ghichu.txt && aws s3 cp ghichu.txt s3://nhom7-ver/ --profile nhom7-owner
aws s3api list-object-versions --bucket nhom7-ver --prefix ghichu.txt --profile nhom7-owner \
  --query 'Versions[].[VersionId,IsLatest,LastModified]' --output table
V1=$(aws s3api list-object-versions --bucket nhom7-ver --prefix ghichu.txt --profile nhom7-owner \
  --query 'Versions[?IsLatest==`false`].VersionId' --output text)
aws s3api get-object --bucket nhom7-ver --key ghichu.txt --version-id "$V1" ban-cu.txt --profile nhom7-owner >/dev/null
cat ban-cu.txt                                                      # ban 1
```

**Chú thích:**

- `aws s3 mb s3://nhom7-ver …` — tạo bucket riêng để thử versioning.
- `aws s3api put-bucket-versioning … Status=Enabled` — bật lưu nhiều phiên bản cho bucket.
- `echo "ban 1" > ghichu.txt && aws s3 cp …` (2 dòng) — tải lên 2 lần cùng tên file với nội dung khác nhau (lần sau ghi đè lần trước).
- `aws s3api list-object-versions … --output table` — liệt kê mọi phiên bản của `ghichu.txt` thành bảng.
- `V1=$(aws s3api list-object-versions … --query '…' …)` — lấy mã của phiên bản cũ (phiên bản có `IsLatest` = false, tức không phải bản mới nhất).
- `aws s3api get-object … --version-id "$V1" ban-cu.txt` — tải đúng phiên bản cũ về file `ban-cu.txt`.
- `cat ban-cu.txt` — xem nội dung: ra `ban 1` chứng tỏ bản cũ vẫn lấy lại được sau khi bị ghi đè.

Không bật versioning trên `nhom7-data` (không tắt hẳn được, chỉ "Suspended"; bản cũ làm lệch số liệu `ceph df` của UC5).
</details>

---

## 5.6 UC4 – IAM: user chỉ-đọc bằng bucket policy (tầng 1, Must)

```bash
# @kali — UC4-P1, UC4-P2
cd ~/nhom7-lab/demo
rgw_user alice-ro "Alice read-only"
cat > policy-ro.json <<EOF
{"Version": "2012-10-17",
 "Statement": [{
   "Sid": "ReadOnlyAlice",
   "Effect": "Allow",
   "Principal": {"AWS": ["arn:aws:iam:::user/alice-ro"]},
   "Action": ["s3:GetObject", "s3:ListBucket"],
   "Resource": ["arn:aws:s3:::nhom7-data", "arn:aws:s3:::nhom7-data/*"]}]}
EOF
jq . policy-ro.json >/dev/null && echo "JSON hợp lệ"
aws s3api put-bucket-policy --bucket nhom7-data --policy file://policy-ro.json --profile nhom7-owner
aws s3api get-bucket-policy --bucket nhom7-data --profile nhom7-owner --query Policy --output text | jq -c '.Statement[].Principal'
```

**Chú thích:**

- `rgw_user alice-ro "Alice read-only"` — tạo user S3 `alice-ro` và ghi key vào profile cùng tên.
- `cat > policy-ro.json <<EOF … EOF` — ghi file chính sách (bucket policy) dạng JSON: cho phép user `alice-ro` chỉ đọc (`GetObject`) và liệt kê (`ListBucket`) bucket `nhom7-data`.
- `jq . policy-ro.json >/dev/null && echo "JSON hợp lệ"` — dùng `jq` đọc thử file; đọc được là cú pháp JSON đúng.
- `aws s3api put-bucket-policy … --policy file://policy-ro.json` — chủ bucket gắn chính sách này vào bucket.
- `aws s3api get-bucket-policy … | jq -c '.Statement[].Principal'` — đọc lại chính sách đã gắn, chỉ in phần "áp dụng cho ai" (Principal).

Principal dạng `arn:aws:iam:::user/<uid>` = user thường, tenant rỗng (gotcha R6).

**Nghiệm thu (= UC4-D1→D2):**

```bash
# @kali
aws s3 ls s3://nhom7-data/ --profile alice-ro                                  # UC4-D1: liệt kê được
aws s3 cp s3://nhom7-data/baocao.pdf /tmp/alice-doc.pdf --profile alice-ro     # đọc được
aws s3 cp nho.txt s3://nhom7-data/ --profile alice-ro                          # UC4-D2: AccessDenied (403)
aws s3 cp nho.txt s3://nhom7-data/ --profile nhom7-owner                       # cùng lệnh, chủ bucket: thành công
rm -f /tmp/alice-doc.pdf
```

**Chú thích:**

- `aws s3 ls … --profile alice-ro` — alice-ro liệt kê bucket: được phép.
- `aws s3 cp "s3://…/baocao.pdf" /tmp/alice-doc.pdf --profile alice-ro` — alice-ro tải file về: được phép.
- `aws s3 cp nho.txt "s3://…/" --profile alice-ro` — alice-ro thử ghi: bị từ chối `AccessDenied`, đúng ý đồ.
- `aws s3 cp nho.txt … --profile nhom7-owner` — cùng lệnh nhưng bằng chủ bucket: ghi được (để so sánh).
- `rm -f /tmp/alice-doc.pdf` — xóa file tạm vừa tải về.

**✅ Đạt khi:** D1 thành công; D2 bị từ chối (RGW trả `403 AccessDenied`); `nhom7-owner` ghi được.

> **Sửa 18/12 (Phiên Demo):** aws cli trên Kali **không in** chữ `AccessDenied` mà in `… PutObject operation: None` hoặc `aws: [ERROR]: argument of type 'NoneType' is not a container or iterable`. Đây là lỗi hiển thị của aws cli; RGW vẫn trả đúng `403` + `<Code>AccessDenied</Code>` [đã chạy 18/12, `--debug`]. Muốn thấy mã lỗi trên màn hình: chạy lệnh với `--debug 2>&1 | grep -oE '"PUT [^"]*" [0-9]{3}|<Code>[^<]*</Code>'`, hoặc dùng hàm `s3try` (in một dòng `→ HTTP 403 AccessDenied`) ở `docs/demo-ket-qua.md` mục 2.

<details>
<summary><b>Tầng 2 (Should): IAM Accounts + group — [docs Tentacle accounts], chưa chạy</b></summary>

```bash
# @ceph1 (root)
ACCOUNT_ID=$(radosgw-admin account create --account-name=nhom7 | jq -r '.id')
echo "$ACCOUNT_ID"                                                        # RGW + 17 chữ số
radosgw-admin user create --uid=nhom7-root --display-name=nhom7-root \
  --account-id="$ACCOUNT_ID" --account-root --gen-secret --gen-access-key >/dev/null
```

**Chú thích:**

- `ACCOUNT_ID=$(radosgw-admin account create --account-name=nhom7 | jq -r '.id')` — tạo một "account" IAM trên RGW và lưu mã account (dạng `RGW` + 17 chữ số) vào biến.
- `echo "$ACCOUNT_ID"` — in mã account để kiểm.
- `radosgw-admin user create --uid=nhom7-root … --account-root --gen-secret --gen-access-key >/dev/null` — tạo user quản trị (root) của account đó, có key riêng; không in key.

```bash
# @kali — thêm profile nhom7-root vào ~/.aws/config như 5.1 rồi lấy key:
rgw_user nhom7-root "nhom7-root"
aws iam create-group --group-name readonly --profile nhom7-root
# iam-ro.json: identity policy (KHÔNG có Principal) cho s3:GetObject, s3:ListBucket trên bucket của account
aws iam put-group-policy --group-name readonly --policy-name ro --policy-document file://iam-ro.json --profile nhom7-root
aws iam create-user --user-name bob --profile nhom7-root
aws iam add-user-to-group --group-name readonly --user-name bob --profile nhom7-root
```

**Chú thích:**

- `rgw_user nhom7-root "nhom7-root"` — ghi key của user `nhom7-root` vào profile aws cùng tên (user đã có nên chỉ lấy key).
- `aws iam create-group --group-name readonly …` — tạo nhóm `readonly` trong account.
- `aws iam put-group-policy … --policy-document file://iam-ro.json` — gắn chính sách chỉ-đọc (file `iam-ro.json` bạn tự viết) cho nhóm.
- `aws iam create-user --user-name bob …` — tạo user `bob` trong account.
- `aws iam add-user-to-group --group-name readonly --user-name bob …` — cho `bob` vào nhóm `readonly`, nên `bob` có quyền của nhóm.

User của account mặc định **không có quyền nào** cho tới khi được gắn policy (R5). Chi tiết: tài liệu nhóm UC4.
</details>

---

## 5.7 UC5 – Chuẩn bị (thêm node và node chết tập ở bước 06)

```bash
# @ceph1 (root) — UC5-P1
ceph osd pool get default.rgw.buckets.data min_size        # min_size: 2
```

**Chú thích:**

- `ceph osd pool get default.rgw.buckets.data min_size` — xem số mảnh tối thiểu để pool EC còn đọc/ghi được (mong đợi 2).

```bash
# @kali — UC5-P2, UC5-P3
cd ~/nhom7-lab/demo
cat test200.md5
aws s3 cp test200.bin s3://nhom7-data/ --profile nhom7-owner
aws s3 ls s3://nhom7-data/ --profile nhom7-owner --human-readable
```

**Chú thích:**

- `cd ~/nhom7-lab/demo; cat test200.md5` — đi vào thư mục demo và xem lại mã md5 đã ghi của `test200.bin`.
- `aws s3 cp test200.bin s3://nhom7-data/ …` — tải file 200 MB lên bucket để dùng ở UC5.
- `aws s3 ls … --human-readable` — liệt kê object với kích thước dễ đọc.

```bash
# @ceph1 (root) — xem trước UC5-D1, D2
rados -p default.rgw.buckets.data ls | head -5              # chọn MỘT tên có thật (E6)
ceph osd map default.rgw.buckets.data "<tên-object-vừa-chọn>"  # up/acting: 3 OSD = 2 mảnh data + 1 mảnh parity
ceph df                                              # USED / STORED của pool EC ≈ 1.5
```

**Chú thích:**

- `rados -p default.rgw.buckets.data ls | head -5` — liệt kê 5 object RADOS đầu tiên trong pool dữ liệu RGW (mỗi file S3 được lưu thành một hoặc nhiều object RADOS).
- `ceph osd map default.rgw.buckets.data "<tên-object-vừa-chọn>"` — cho biết object đó nằm ở PG nào và trên những OSD nào (3 OSD = 2 mảnh dữ liệu + 1 mảnh chẵn lẻ). Thay `<tên-object-vừa-chọn>` bằng một tên in ra ở dòng trên.
- `ceph df` — so USED (chỗ thật bị chiếm) với STORED (dữ liệu người dùng) của pool EC: tỉ lệ khoảng 1,5.

---

## 5.8 UC6 – Thresholds & Limits

```bash
# @kali — tạo user + bucket TRƯỚC khi bật giới hạn (tạo bucket cũng là 1 thao tác ghi)
rgw_user quota-user "Quota demo"
rgw_user rl-user "Rate limit demo"
aws s3 mb s3://quota-test --profile quota-user
aws s3 mb s3://rl-test --profile rl-user
```

**Chú thích:**

- `rgw_user quota-user "Quota demo"`, `rgw_user rl-user "Rate limit demo"` — tạo 2 user S3 dùng để thử quota và rate limit, ghi key vào profile cùng tên.
- `aws s3 mb s3://quota-test --profile quota-user`, `aws s3 mb s3://rl-test --profile rl-user` — mỗi user tạo một bucket của mình.

```bash
# @ceph1 (root)
# Quota: mỗi bucket của quota-user tối đa 3 object (R3: quota theo bucket)
radosgw-admin quota set --quota-scope=bucket --uid=quota-user --max-objects=3
radosgw-admin quota enable --quota-scope=bucket --uid=quota-user
radosgw-admin user info --uid=quota-user | jq '.bucket_quota'          # enabled: true, max_objects: 3
# Rate limit: rl-user tối đa 5 thao tác ghi mỗi phút, trên MỖI RGW (R2)
radosgw-admin ratelimit set --ratelimit-scope=user --uid=rl-user --max-write-ops=5
radosgw-admin ratelimit enable --ratelimit-scope=user --uid=rl-user
radosgw-admin ratelimit get --ratelimit-scope=user --uid=rl-user       # max_write_ops: 5, enabled: true
```

**Chú thích:**

- `radosgw-admin quota set --quota-scope=bucket --uid=quota-user --max-objects=3` — đặt giới hạn: mỗi bucket của `quota-user` chứa tối đa 3 object.
- `radosgw-admin quota enable …` — bật giới hạn đó (chỉ `set` thì chưa có hiệu lực).
- `radosgw-admin user info --uid=quota-user | jq '.bucket_quota'` — xem lại cấu hình quota của user.
- `radosgw-admin ratelimit set --ratelimit-scope=user --uid=rl-user --max-write-ops=5` — đặt giới hạn tốc độ: `rl-user` được tối đa 5 lần ghi mỗi phút (trên mỗi RGW).
- `radosgw-admin ratelimit enable …` — bật giới hạn tốc độ.
- `radosgw-admin ratelimit get …` — xem lại cấu hình giới hạn tốc độ.

**Nghiệm thu (= UC6-D1→D2):**

```bash
# @kali
cd ~/nhom7-lab/demo
# UC6-D1: object thứ 4 phải bị từ chối
for i in 1 2 3 4; do
  aws s3 cp nho.txt "s3://quota-test/k$i.txt" --profile quota-user >/dev/null 2>&1 && echo "$i OK" || echo "$i BỊ TỪ CHỐI"
done
aws s3 cp nho.txt s3://quota-test/k9.txt --profile quota-user          # xem mã lỗi: QuotaExceeded
# UC6-D2: vượt 5 lần ghi/phút → 503 SlowDown; tắt retry để thấy lỗi ngay (S6)
for i in $(seq 1 10); do
  AWS_MAX_ATTEMPTS=1 aws s3api put-object --bucket rl-test --key "k$i" --body nho.txt --profile rl-user >/dev/null 2>&1 \
    && echo "$i OK" || echo "$i FAIL"
done
```

**Chú thích:**

- `cd ~/nhom7-lab/demo` — đi vào thư mục demo.
- Vòng `for i in 1 2 3 4; do aws s3 cp nho.txt "s3://quota-test/k$i.txt" … && echo "$i OK" || echo "$i BỊ TỪ CHỐI"; done` — tải lên 4 object; in `OK` nếu thành công, `BỊ TỪ CHỐI` nếu thất bại (mong đợi object thứ 4 bị chặn).
- `aws s3 cp nho.txt s3://quota-test/k9.txt …` — thử thêm một lần và để lỗi hiện ra, xem mã lỗi `QuotaExceeded`.
- Vòng `for i in $(seq 1 10); do AWS_MAX_ATTEMPTS=1 aws s3api put-object … ; done` — ghi 10 lần liên tiếp bằng `rl-user`; `AWS_MAX_ATTEMPTS=1` tắt việc aws cli tự thử lại khi lỗi, để thấy ngay các lần bị chặn (`FAIL`, lỗi 503).

**✅ Đạt khi:** D1: 3 dòng OK, dòng 4 `BỊ TỪ CHỐI`; D2: khoảng 5 dòng OK đầu rồi FAIL. Xem mã lỗi cụ thể: chạy lại một lệnh với `--debug` (mong đợi 403 `QuotaExceeded`, 503 `SlowDown`).

Dọn sau khi tập (checklist T8.3: `quota-test` phải rỗng; `rl-user` không dùng trong phút trước demo):

```bash
# @kali
aws s3 rm s3://quota-test --recursive --profile quota-user
aws s3 rm s3://rl-test --recursive --profile rl-user
```

**Chú thích:**

- `aws s3 rm s3://quota-test --recursive …` — xóa mọi object trong bucket `quota-test` (`--recursive`: xóa hết bên trong); dòng sau làm tương tự với `rl-test`.

<details>
<summary><b>UC6-V1 (Must, quay video): ngưỡng đầy của cụm — làm SAU CÙNG (E9)</b></summary>

Chỉ làm khi `ceph -s` là `HEALTH_OK` và không có recovery/backfill (không làm trong lúc tập UC5).

```bash
# @ceph1 (root)
ceph osd df                                    # cột %USE của từng OSD
ceph osd dump | grep ratio                     # mặc định: full 0.95, backfillfull 0.9, nearfull 0.85
# Tính 3 ngưỡng từ %USE lớn nhất X (đơn vị %): X+0.4 %, X+0.6 %, X+0.8 % — KHÔNG chép số ví dụ
X=$(ceph osd df -f json | jq '[.nodes[].utilization] | max'); echo "%USE lớn nhất: $X %"
read NF BF FU < <(python3 -c "x=$X/100; print(round(x+0.004,4), round(x+0.006,4), round(x+0.008,4))"); echo "$NF $BF $FU"
ceph osd set-nearfull-ratio $NF
ceph osd set-backfillfull-ratio $BF
ceph osd set-full-ratio $FU
```

> **Sửa 18/12 (Phiên Demo):** bản cũ ghi thẳng `0.07 / 0.075 / 0.08` (số ví dụ cho X = 6,5 %). Lab thật chỉ có X ≈ 0,8–1,4 %, nên ngày 18/11 ghi 6 file 200 MB vẫn không chạm ngưỡng 8 % và UC6-V1 "không chặn" [video 18/11]. Với ngưỡng tính từ X như trên (mỗi file 200 MB làm mỗi OSD tăng khoảng 0,65 % vì EC 2+1 trên 3 OSD 15 GiB), file thứ 3 bị từ chối, cụm báo `HEALTH_ERR … OSD_FULL: 3 full osd(s)` [đã chạy 18/12]. RGW **từ chối ngay** (aws cli in `NoneType`), không treo; mã lỗi HTTP cụ thể chưa ghi `[?]`.

**Chú thích:**

- `ceph osd df` — xem mỗi OSD đã dùng bao nhiêu phần trăm (cột %USE).
- `ceph osd dump | grep ratio` — xem 3 ngưỡng đầy hiện tại của cụm.
- `X=$(ceph osd df -f json | jq …)` — lấy %USE lớn nhất trong các OSD; dòng `read NF BF FU …` tính 3 ngưỡng X+0,4 %, X+0,6 %, X+0,8 % (dạng tỉ lệ, ví dụ 0.0122).
- `ceph osd set-nearfull-ratio $NF`, `set-backfillfull-ratio $BF`, `set-full-ratio $FU` — hạ 3 ngưỡng xuống ngay trên mức đang dùng để cụm nhanh chóng bị coi là "đầy"; giữ thứ tự nearfull < backfillfull < full.

```bash
# @kali — ghi tới khi bị chặn
for i in 1 2 3 4 5 6; do aws s3 cp test200.bin "s3://nhom7-data/full-$i.bin" --profile nhom7-owner || break; done
```

**Chú thích:**

- Vòng `for i in 1 2 3 4 5 6; do aws s3 cp test200.bin "s3://…/full-$i.bin" … || break; done` — tải file 200 MB lên liên tục cho tới khi bị chặn (`|| break`: lỗi thì dừng vòng lặp).

```bash
# @ceph1 (root)
ceph health detail                             # OSD_FULL / POOL_FULL
# KHÔI PHỤC NGAY về mặc định:
ceph osd set-nearfull-ratio 0.85
ceph osd set-backfillfull-ratio 0.90
ceph osd set-full-ratio 0.95
ceph osd dump | grep ratio
```

**Chú thích:**

- `ceph health detail` — xem cảnh báo đầy (`OSD_FULL`, `POOL_FULL`).
- `ceph osd set-nearfull-ratio 0.85`, `set-backfillfull-ratio 0.90`, `set-full-ratio 0.95` — trả 3 ngưỡng về giá trị mặc định ngay sau khi demo.
- `ceph osd dump | grep ratio` — kiểm lại 3 ngưỡng đã về mặc định.

```bash
# @kali — xóa file thử
for i in 1 2 3 4 5 6; do aws s3 rm "s3://nhom7-data/full-$i.bin" --profile nhom7-owner; done
```

**Chú thích:**

- Vòng `for i in 1 2 3 4 5 6; do aws s3 rm "s3://…/full-$i.bin" …; done` — xóa các file thử vừa tải lên.

</details>

<details>
<summary><b>UC6-S1 (Should): <code>rgw_max_put_size</code></b></summary>

```bash
# @ceph1 (root)
ceph config set client.rgw rgw_max_put_size 104857600                  # 100 MiB
ceph config get client.rgw rgw_max_put_size                             # 104857600 (giá trị đã lưu)
ceph orch restart rgw.nhom7                                    # R4: chắc chắn RGW nạp giá trị mới; chờ RGW running lại
```

**Chú thích:**

- `ceph config set client.rgw rgw_max_put_size 104857600` — giới hạn một lần tải lên đơn lẻ (không chia phần) tối đa 100 MiB.
- `ceph config get client.rgw rgw_max_put_size` — xem giá trị đã lưu.
- `ceph orch restart rgw.nhom7` — khởi động lại RGW để chắc chắn nó dùng giá trị mới.

```bash
# @kali
dd if=/dev/urandom of=big150.bin bs=1M count=150 status=none
aws s3api put-object --bucket nhom7-data --key big150.bin --body big150.bin --profile nhom7-owner   # bị từ chối (EntityTooLarge)
aws s3 cp big150.bin s3://nhom7-data/ --profile nhom7-owner                                         # multipart: thành công
```

**Chú thích:**

- `dd if=/dev/urandom of=big150.bin bs=1M count=150 status=none` — tạo file thử 150 MB.
- `aws s3api put-object … --body big150.bin …` — tải lên bằng một lần PUT duy nhất: bị từ chối vì lớn hơn 100 MiB.
- `aws s3 cp big150.bin …` — tải lên bằng `aws s3 cp` (tự chia nhiều phần, mỗi phần nhỏ hơn giới hạn): thành công.

Khôi phục: `ceph config rm client.rgw rgw_max_put_size` rồi `ceph orch restart rgw.nhom7`.
</details>

---

## 5.9 Đo RAM thật (D11) và dọn dẹp

```bash
# @ceph1 (root)
ceph orch ps --refresh >/dev/null; sleep 60
ceph orch ps --format json | jq -r '.[] | [.hostname, .daemon_name, (if .memory_usage then "\(.memory_usage / 1048576 | floor) MiB" else "chưa có số liệu" end)] | @tsv' | sort
```

**Chú thích:**

- `ceph orch ps --refresh >/dev/null; sleep 60` — bắt cephadm quét lại mọi host (kể cả RAM từng container), chờ 1 phút cho xong.
- `ceph orch ps --format json | jq -r '…' | sort` — lấy danh sách mọi daemon dạng JSON, in mỗi daemon một dòng gồm máy, tên daemon, RAM đang dùng (MiB), rồi sắp xếp theo tên máy. cephadm chưa đo được daemon nào thì in `chưa có số liệu` (không in `0 MiB` gây hiểu nhầm); khi đó chờ thêm rồi chạy lại dòng này. Riêng ceph2 trên Ubuntu 22.04 có Samba thì **luôn** là `chưa có số liệu` (lỗi `podman stats`, xem 4.2.4): lấy số của ceph2 từ khối dưới.

```bash
# @kali
for n in ceph1 ceph2 ceph3; do echo -n "$n: "; ssh "$n" free -h | awk '/^Mem/ {print "used", $3, "/", $2}'; done
for n in ceph1 ceph2 ceph3; do
  echo "===== $n"
  ssh "$n" 'for u in $(systemctl list-units --plain --no-legend "ceph-*@*.service" | awk "{print \$1}"); do printf "%-45s %s\n" "${u#*@}" "$(systemctl show -p MemoryCurrent --value "$u" | numfmt --to=iec 2>/dev/null)"; done'
done
free -h
```

**Chú thích:**

- Vòng `for n in ceph1 ceph2 ceph3; do echo -n "$n: "; ssh "$n" free -h | awk …; done` — vào từng VM bằng SSH, xem RAM đã dùng / tổng RAM của VM đó.
- `ssh … 'for u in $(systemctl list-units … "ceph-*@*.service" | awk …); do printf … "${u#*@}" "$(systemctl show -p MemoryCurrent --value "$u" | numfmt --to=iec …)"; done'` — trên từng node: liệt kê mọi dịch vụ systemd của Ceph (`ceph-<fsid>@osd.1.service`, `ceph-<fsid>-sidecar@smb.…:proxy.service`…), rồi với từng dịch vụ hỏi systemd RAM đang dùng (`MemoryCurrent`, đơn vị byte) và đổi sang dạng dễ đọc (`numfmt --to=iec`: `127M`, `1.2G`). `${u#*@}` bỏ phần `ceph-<fsid>…@` ở đầu tên cho gọn. systemd tự đếm RAM theo cgroup của từng dịch vụ nên cách này **không cần `podman stats`**.
- RAM của Samba = cộng các dòng có `smb.nhom7-smb…` (container chính và các sidecar `:proxy`, `:smbmetrics`, `:configwatch`).
- `free -h` — xem RAM của chính host Kali.

Ghi các số vào D11 (file AI mục 3.2). Đo lại lúc backfill/recovery ở bước 06 (E11).

---

## ✅ Kết thúc bước 05

| UC | Đạt |
|---|---|
| UC1 | `smbclient` put/get, md5 trùng, STORED `cephfs.cephfs.data` tăng |
| UC2 | map/format/mount/ghi, md5 trùng, đã unmap |
| UC3 | aws cli + rclone cùng thấy object; presigned 200 → 403; ETag `-13` |
| UC4 | `alice-ro` đọc được, ghi bị AccessDenied |
| UC5 (chuẩn bị) | `test200.bin` đã upload, md5 đã ghi; `min_size 2` |
| UC6 | object thứ 4 bị từ chối; ghi thứ 6+ trong 1 phút bị 503 |

Tiếp theo: [06 – Chuẩn bị ceph4, tập "thêm node" và "node chết" →](06-scale-out-node.md)
