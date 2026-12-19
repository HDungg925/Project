# Kết quả Phiên Demo · bằng chứng chạy trên lab (18–19/12/2026)

> Phiên Demo (TODO.md): quay lại video UC1–UC6, sửa UC5/UC6, chạy lệnh kiểm của Phiên D.
> Nhãn: `[đã chạy dd/mm]` = kết quả lệnh trên LAP-24 · `[mã nguồn]` = mã Ceph tag `v20.2.5` · `[docs]` = docs Tentacle · `[video 18/11]` = thấy trong video gốc.
> Không có key, secret, mật khẩu trong file này.

## 1. Video gốc 18/11 chứa gì

Hai video gốc ở `video_demo/source/` (OBS 32.2.2, 1920×1080, 60 fps). Xác định bằng `creation_time` (ffprobe) và cắt khung hình:

| Video gốc | Dài | Nội dung |
|---|---|---|
| `2026-11-18 09-28-15.mp4` | 30:41 | UC1, UC2, UC3, UC4 tầng 1 (alice-ro), UC6 D1–D2 (quota, rate limit), UC6-V1 (ngưỡng đầy) |
| `2026-11-18 10-22-16.mp4` | 31:58 | UC5: thêm ceph4, tắt ceph3, đọc/ghi khi thiếu node, `min_size 3`, bật lại ceph3, revert `truoc-demo` |

- `uc1`–`uc3` và `uc4/uc4_source.mp4` đều có `creation_time` = 2026-11-18T02:28:15Z → cắt từ video **09-28-15** [đã chạy 18/12, ffprobe].
- `uc4_source.mp4` (119 s) thiếu 3 cảnh: alice tải về, alice ghi bị từ chối, chủ bucket ghi được (nằm ở khoảng 14:45–15:25 của video gốc). Dũng chốt 18/12: quay lại cả UC1–UC6.

Lỗi thấy trong video gốc (Dũng xác nhận 18/12):

| UC | Lỗi | Nguyên nhân |
|---|---|---|
| UC6-V1 | Ghi 6 file 200 MB đều thành công, cụm không báo đầy | Đặt ngưỡng theo số ví dụ của runbook (0.07 / 0.075 / 0.08, dành cho %USE = 6,5 %), trong khi %USE thật chỉ khoảng 1,4 %. Ghi 1,2 GB (×1,5 vì EC) chỉ lên khoảng 5 %, chưa chạm 8 % |
| UC5-V1 | `timeout: failed to run command 'aws'` | Lệnh của Kali bị gõ trong shell root của ceph1 (ceph1 không có aws cli). Câu "Không đọc được" vẫn in ra vì `\|\|` bắt mọi lỗi |
| UC4-D2, UC6-D1 | aws cli in `when calling the PutObject operation: None`, không phải `AccessDenied` / `QuotaExceeded` như runbook ghi | Cần kiểm mã HTTP thật bằng `--debug` (mục 3) |

## 2. Kiểm lab 18/12 (cả lệnh của Phiên D)

Chạy 18/12/2026 20:38 trên LAP-24, file gốc `~/nhom7-lab/kiem-1812.txt` (ngoài repo). Nhãn: **[đã chạy 18/12]**.

**Snapshot** (`virsh snapshot-list`): cả 4 VM có `s0-os-ready` (10/11 21:39), `s1-core-ready` (10/11 23:53), `truoc-demo` (18/11 10:28, chụp giữa hai video gốc).

**Cụm:** `HEALTH_OK`; 3 MON (ceph1, ceph2, ceph3); 3 OSD up/in; 111 PG `active+clean`; ceph4 tắt, chưa trong cụm; 11 daemon đều `20.2.5 tentacle`.

**RAM, vCPU từng VM** (`virsh dominfo`, cho bảng cấu hình báo cáo E3):

| VM | vCPU | RAM |
|---|---|---|
| ceph1 | 2 | 5 GiB (5 242 880 KiB) |
| ceph2 | 2 | 4,5 GiB (4 718 592 KiB) |
| ceph3 | 2 | 3,5 GiB (3 670 016 KiB) |
| ceph4 | 2 | 3 GiB (3 145 728 KiB) |

**Daemon ở node nào** (`ceph orch ps`, `ceph mgr stat`, `ceph fs status`):

| Node | Daemon |
|---|---|
| ceph1 | mon, mgr (**active** `ceph1.lntfcv`), mds (standby), osd.0, rgw `nhom7`, crash |
| ceph2 | mon, mgr (standby), mds (**active** `cephfs.ceph2.vsfezd`), osd.1, smb `nhom7-smb`, crash |
| ceph3 | mon, osd.2, crash |

Khớp hình 09 (MGR active ceph1, MDS active ceph2). Placement: `mds.cephfs` = `ceph1;ceph2`, `rgw.nhom7` = `ceph1;count:1`, `smb` = `ceph2`, `osd.default` = `<unmanaged>`.

**Profile EC `ec21`** (`ceph osd erasure-code-profile get ec21`): `k=2`, `m=1`, `crush-failure-domain=host`, **`plugin=isa`**, `technique=reed_sol_van`.

- Plugin là **ISA-L**, không phải jerasure. Docs Tentacle ghi giá trị mặc định của `plugin` là `isa` [docs `rados/operations/erasure-code-profile/`].
- Với m = 1, plugin isa tính mảnh dự phòng bằng **XOR** các mảnh dữ liệu: `ErasureCodeIsaDefault::isa_encode` có nhánh `if (m == 1) isa_xor(...)` [mã nguồn `src/erasure-code/isa/ErasureCodeIsa.cc`, v20.2.5]. Vậy ý "mảnh dự phòng = XOR của 2 mảnh" ở hình 06 **đúng** với lab.

**Số liệu khác:** `min_size` pool EC = 2; ngưỡng full 0.95 / backfillfull 0.9 / nearfull 0.85 (mặc định); %USE mỗi OSD 1,29 %; quota `quota-user` bật, `max_objects: 3`; ratelimit `rl-user` bật, `max_write_ops: 5`; user RGW: `nhom7-owner`, `alice-ro`, `quota-user`, `rl-user`, `dashboard`; bucket: `nhom7-data`, `quota-test`, `rl-test`.

**Mã lỗi thật khi alice-ro ghi** (bucket policy chỉ đọc vẫn còn, `aws s3api put-object … --debug`, file gốc `~/nhom7-lab/don-1812.txt`) [đã chạy 18/12]:

```text
"PUT /nhom7-data/thu-403.txt HTTP/1.1" 403
<Code>AccessDenied</Code>
aws: [ERROR]: argument of type 'NoneType' is not a container or iterable
```

- RGW trả **đúng** `403 AccessDenied`. Dòng `None` / `NoneType` là lỗi **hiển thị của aws cli** trên Kali, không phải lỗi của Ceph. Vì vậy câu "Đạt khi … báo `AccessDenied`" trong runbook 05 không khớp với màn hình.
- Lúc quay dùng hàm `s3try` (`~/nhom7-lab/demo/demo-helpers.sh`, ngoài repo): hàm chạy lệnh aws với `--debug` rồi chỉ in một dòng `→ HTTP <mã> <mã lỗi>`.

## 3. Dọn cụm trước khi quay (18/12)

Đã dọn [đã chạy 18/12]: share SMB trống; bucket `nhom7-data` trống và đã gỡ bucket policy (UC4 quay lại từ "chưa có policy"); `quota-test` trống; ổ `nhom7-disk` tạo lại (1 GiB, trống); `HEALTH_OK`. Pool `default.rgw.buckets.data` vẫn còn 308 MiB vì object đã xóa chờ GC của RGW → chạy `radosgw-admin gc process --include-all` trước khi chụp snapshot `quay-1812`.

## 4. Quay lại UC1–UC6 (18/12)

Snapshot trước khi quay: `quay-1812` (cả 4 VM, chụp lúc cụm 3 node sạch, cờ `noout` đang bật). Quay bằng OBS, chỉ cửa sổ terminal trên Kali; mọi lệnh của ceph1 chạy qua `ssh ceph1 sudo …`. Nhãn cả mục: **[đã chạy 18/12]**, theo video gốc `video_demo/ucN/*_raw_1812.mp4`.

### 4.1 Video

| UC | Video đã biên tập | Dài | Video gốc |
|---|---|---|---|
| UC1 File | `video_demo/uc1/uc1_final.mp4` | 64 s | `uc1/uc1_raw_1812.mp4` |
| UC2 Block | `video_demo/uc2/uc2_final.mp4` | 80 s | `uc2/uc2_raw_1812.mp4` |
| UC3 Object | `video_demo/uc3/uc3_final.mp4` | 80 s | `uc3/uc3_raw_1812.mp4` |
| UC4 Phân quyền (tầng 1) | `video_demo/uc4/uc4_final.mp4` | 76 s | `uc4/uc4_raw_1812.mp4` |
| UC5 Chịu lỗi, mở rộng | `video_demo/uc5/uc5_final.mp4` | 4 phút 43 s | `uc5/uc5_raw_1812.mp4` (15 phút) |
| UC6 Quota, rate limit | `video_demo/uc6/uc6_final.mp4` | 51 s | `uc6/uc6_raw_1812.mp4` |
| UC6-V1 Cụm đầy | `video_demo/uc6/uc6v1_final.mp4` | 96 s | `uc6/uc6v1_raw_1812.mp4` |

Biên tập (Dũng duyệt kiểu 18/12): thẻ tiêu đề, dải chú thích riêng ở dưới (không che terminal), khung đỏ quanh kết quả chính, bảng "trước / sau" đặt cạnh nhau, không nhạc, chữ thường. Công cụ: `video_demo/edit/` (`dung.py` + `spec/ucN.json`, `sheet.sh`), ngoài git. Video cũ cắt từ 18/11 (`ucN_source.mp4`) vẫn để nguyên.

### 4.2 Kết quả từng UC

| UC | Kết quả chính |
|---|---|
| UC1 | `cephfs.cephfs.data` STORED **124 B → 8.0 MiB** sau khi chép `baocao.pdf` (8 MB) qua SMB; md5 file gửi và file tải về trùng (`f8f65d11…`). `smbclient -L` in thêm dòng lỗi SMB1 (Samba tắt SMB1, vô hại). MDS active lúc quay là **ceph1** (`cephfs.ceph1.guzxme`), standby ceph2 |
| UC2 | `rbd device map` ra `/dev/rbd0` (1G); mkfs + mount; md5 trùng; `df` 974M. `ss -tn`: Kali nối TCP tới MON `192.168.122.11:3300` và 3 OSD `.13:6800`, `.11:6802`, `.12:6802`, không qua iSCSI. Pool `rbd` STORED 8.9 MiB. Unmap xong danh sách trống |
| UC3 | RGW `rgw.nhom7.ceph1` cổng 80; aws cli và rclone thấy cùng `baocao.pdf`; presigned URL **200** rồi sau 60 s **403**; `file100.bin` có ETag đuôi **-13** |
| UC4 | Chưa có bucket policy: alice-ro liệt kê bucket → `403 AccessDenied` (mặc định cấm). Gắn policy: alice-ro liệt kê, tải về được; ghi → `403 AccessDenied`; `nhom7-owner` ghi cùng lệnh → `200 OK`. Tầng 2 (IAM account, group) bỏ theo quyết định 18/12 |
| UC5 | Xem 4.3 |
| UC6 | Quota `max_objects: 3`: object 1–3 `200 OK`, object 4 `403 QuotaExceeded`. Rate limit `max_write_ops: 5`: lần 1–5 `200 OK`, lần 6–10 `503 SlowDown` |
| UC6-V1 | %USE lớn nhất 0,82 % → ngưỡng 0.0122 / 0.0142 / 0.0162. File 200 MB thứ 1, 2 ghi được, **file 3 bị từ chối ngay** (không treo; aws cli in `NoneType`, mã HTTP chưa ghi `[?]`). `ceph health detail`: `HEALTH_ERR 3 full osd(s); 12 pool(s) full`, `OSD_FULL`, `POOL_FULL`. Trả ngưỡng 0.95 / 0.9 / 0.85 → `HEALTH_OK` |

### 4.3 UC5 chi tiết

| Bước | Kết quả |
|---|---|
| Trước | `ec21`: k=2, m=1, `plugin=isa`, failure domain host; `min_size: 2`. Một object của `test200.bin` ở PG `5.364b3748`, up `[2,0,1]`. 3 host, 3 OSD, TOTAL **45 GiB** |
| Thêm ceph4 (Internet vẫn bật) | `ceph orch host add ceph4` → `ceph orch device ls` thấy `/dev/vdb` 15G Available → `daemon add osd` tạo `osd.3`. OSD mới up sau **52 s**, backfill xong sau **88 s** tính từ `host add` (≤ 90 s: đủ nhanh để demo trực tiếp theo T8.1). TOTAL **60 GiB**; 4 OSD mỗi cái %USE 2,06–2,28 % |
| Tắt ngang ceph3 (`virsh destroy`) | Sau 30 s: `HEALTH_WARN`, `1/3 mons down`, `1 osds down`, `479/1626 objects degraded (29.459%)`; PG: 51 `active+undersized+degraded`, 33 `active+undersized`, 27 `active+clean` → **mọi PG vẫn active**. Quorum `ceph1,ceph2` |
| Đọc / ghi khi thiếu node | Tải `test200.bin` về: md5 `aa98cbcd…` trùng file gốc; ghi `nho-khi-thieu-node.txt` được |
| `min_size 3` (UC5-V1) | Đọc lại file: hết `timeout 25` vẫn không đọc được; `pg stat`: **25 `undersized+degraded+peered`** (không active). Trả `min_size 2` ngay |
| Bật lại ceph3 | ceph3 tắt 188 s (< 600 s). Recovery: mọi PG `active+clean` khoảng 30 s sau `virsh start ceph3`. Còn cảnh báo `CEPHADM_HOST_CHECK_FAILED` (cephadm SSH ceph3 bị timeout lúc ceph3 tắt) → `ceph cephadm check-host ceph3` + `ceph orch ps ceph3 --refresh` → `HEALTH_OK`, 3 MON, 4 OSD, 111 PG `active+clean` |

Lỗi UC5 ngày 18/11 chỉ là bước `min_size 3` chạy nhầm máy (mục 1); các bước còn lại ngày 18/11 đã đạt (md5 trùng, ceph3 tắt 319 s) [video 18/11].

Sau khi quay, cụm còn 4 node (ceph4 là thành viên thật). Quay về 3 node: revert `quay-1812` (runbook 06 cuối mục 6.5, đổi tên snapshot) rồi `ceph osd unset noout`.

### 4.4 Khác với sơ đồ, tài liệu (để phiên chính kiểm)

- **Hình 09 / `docs/giai-thich-so-do.md` hình 09:** MDS active **đổi theo lần khởi động**: 20:38 ở ceph2, sau khi revert `quay-1812` (21:00) ở ceph1. Nên ghi "1 MDS active, 1 dự phòng (ceph1, ceph2)", không gắn cứng ceph2. MGR active vẫn ở ceph1 suốt buổi.
- **Hình 06:** profile `ec21` dùng plugin **isa** (ISA-L), mảnh dự phòng m = 1 tính bằng XOR (mục 2) → ý XOR trên hình đúng; lời giải thích nên ghi tên plugin thay vì "Reed–Solomon của jerasure" nếu có.
- **Runbook 05:** câu "Đạt khi … báo `AccessDenied`" và ngưỡng UC6-V1 ghi số ví dụ → đã sửa 18/12 (mục sửa ghi ngay trong runbook). Runbook 06: thêm cách xử lý `CEPHADM_HOST_CHECK_FAILED`.
- **UC4 tầng 2:** không làm (quyết định 18/12) → hình 07, hình Application giữ nguyên.

## 5. Ảnh dashboard: role và quyền (19/12)

Hình dự phòng cho câu hỏi "bao nhiêu role, bao nhiêu quyền" (Phiên G đề nghị). Trước đó cụm đã revert `quay-1812` và `ceph osd unset noout`, về 3 node [đã chạy 19/12].

| Ảnh | Nội dung |
|---|---|
| `slides/src/anh/dashboard-roles.png` | Trang Roles: **9 role hệ thống** (administrator, block-manager, cephfs-manager, cluster-manager, ganesha-manager, pool-manager, read-only, rgw-manager, smb-manager), cột System Role đều có dấu tích [đã chạy 19/12] |
| `slides/src/anh/dashboard-role-administrator.png` | Chi tiết role `administrator`: **19 scope** × 4 quyền (Read, Create, Update, Delete), đều có dấu tích. Scope: cephfs, config-opt, dashboard-settings, grafana, hosts, iscsi, log, manager, monitor, nfs-ganesha, nvme-of, osd, pool, prometheus, rbd-image, rbd-mirroring, rgw, smb, user [đã chạy 19/12]. Ghép từ 3 ảnh chụp màn hình vì bảng dài, không sửa nội dung |

- Khớp `ceph dashboard ac-role-show` chạy 16/12 (`kiem-chung.md` mục 2.2, 7.3).
- Bản Tentacle không có mục User management trong menu Administration bên trái; mở thẳng địa chỉ `https://<IP MGR active>:8443/#/user-management/roles`. Địa chỉ MGR active lấy bằng `ssh ceph1 sudo ceph mgr services` (chạy trên Kali).
- Khi trả lời: 9 role, 19 scope là RBAC của **dashboard**. Kho S3 (RGW) không có role dựng sẵn mà dùng policy (`kiem-chung.md` mục 2).
