# THAY-DOI · Rà soát và thay đổi sơ đồ (Phiên D)

> Phiên D, 16/12/2026. Đầu vào cho Phiên E2 (ch.3) và F (slide).
> Nhãn trạng thái: **CHỐT** · **ĐỀ XUẤT** · **CHƯA CHỐT**. Nhãn nguồn: `[đã chạy dd/mm]` · `[docs]` · `[mã nguồn]` · `[runbook]` · `[thầy mm:ss]` · `[C#]` (quyết định trong `DESIGN-SYSTEM.md`) · `[cần kiểm]`.
> Viết tắt nguồn: **KC** = `docs/kiem-chung.md`; **DS** = `diagrams/DESIGN-SYSTEM.md`; **RB0x** = `runbook/0x-….md`; **BG** = `docs/ban-ghi-seminar-thu.md`.

## 0. Quyết định grill-me (16/12)

| # | Quyết định | Trạng thái |
|---|---|---|
| D1 | Giữ khung 5 góc nhìn (Business, Application, Integration, Infrastructure, Deployment) cho ch.3. **Không tách hình chỉ vì vượt ~9 ô**; chỉ tách khi vẽ lại vẫn khó đọc, và phải nêu lý do | CHỐT |
| D2 | Làm theo thứ tự: rà sơ đồ cũ → đề xuất sửa/vẽ lại → nhóm duyệt → mới vẽ. Hình mới chỉ có 01 (block/file/object) và 07 (cơ chế phân quyền); hình khác muốn thêm phải nêu lý do, duyệt từng hình | CHỐT |
| D3 | Hình 01 được vẽ FC/iSCSI, ghi rõ "SAN truyền thống, không phải lab". Bố cục 1 hình 3 cột + dải cuối "Ceph của nhóm có cả 3". Chỉ dựa vào ý có trong bản ghi, không trình bày như thứ tự thầy giảng | CHỐT |
| D4 | Hình 07: chỉ hình cơ chế của RGW (Ai → Policy → bucket/object), ví dụ duy nhất là alice-ro (đã chạy). Hình "3 lớp phân quyền" để sau nếu slide còn chỗ | CHỐT |
| D5 | File trong `diagrams/`: `NN-ten-ngan.html` + `NN-ten-ngan.png` (×2), không tạo thư mục con | CHỐT |
| D6 | `git mv` các `.mmd` và `-preview.png` cũ sang `docs/cu/kien-truc-0411/`; `*-explain.md` ở lại `docs/kien-truc/`, chỉ sửa "Cách đọc sơ đồ" và link; lời nói mẫu, vấn đáp để E2 | CHỐT |
| D7 | Không đặt tiêu đề trong hình (slide có tiêu đề, báo cáo có "Hình x.y") | CHỐT |
| D8 | (H1) Duyệt bảng rà soát mục 2 và đề xuất từng hình: Integration tách 3 hình, Deployment bỏ `/data`. Tổng 9 hình: 01, 02 Business, 03 Application, 04–06 Integration (UC1, UC4, UC5), 07 cơ chế phân quyền, 08 Infrastructure, 09 Deployment (còn 8 hình sau D16) | CHỐT |
| D9 | (H2) Use case vẽ ô bo tròn hai đầu, nền trắng, viền `#1F2A44`; đã thêm vào DS mục 4 | CHỐT |
| D10 | (H3) Application vẽ 1 hình trước; vẫn rối thì tách luồng dữ liệu và luồng quản trị, báo lý do | CHỐT |
| D11 | (H4) Ô kết quả dùng loại ghi chú; node đã tắt giữ màu loại, ghi "đã tắt", không mũi tên tới nó; đã thêm vào DS mục 4 | CHỐT |
| D12 | (H5) Đường "Kết nối" ở hình hạ tầng: liền, `#5B6B82`, 2px, không đầu mũi tên; đã thêm vào DS mục 2.4 | CHỐT |
| D13 | (H6) Nội dung hình 01 theo đề xuất; vẽ thử để Dũng xem và đánh giá | Thay bằng D16 |
| D14 | (H7) Đổi tên UC4 trên hình thành "UC4: Phân quyền truy cập S3"; báo cáo vẫn giải thích là mô hình IAM | CHỐT |
| D16 | (16/12, sau khi xem bản thử) **Bỏ hình 01.** Phân biệt block, file, object viết thẳng thành nội dung slide (Phiên F), mỗi kiểu một ví dụ đời thường; người nói có thể tự vẽ lên bảng (tùy chọn). Lời giải thích dùng làm nội dung trình bày. Bản thử đã xóa khỏi `diagrams/` (script sinh lại vẫn còn) | CHỐT |
| D15 | Không dùng dấu "·" trong mọi sơ đồ và slide; đã ghi vào DS mục 0, 3.2 và `TODO.md` (Q11) | CHỐT |

## 1. Lỗi chung của cả 5 sơ đồ cũ (04/11)

| # | Vấn đề | Loại | Sửa | Nguồn |
|---|---|---|---|---|
| G1 | Bảng màu cũ (`#FFE0B2/#E65100`, `#DCEBFA/#1565C0`…), có `classDef should` (xám nét đứt) | lệch design system | Dùng màu mục 2.1 của DS; bỏ `should`, `later` | [C2], DS 2.1 |
| G2 | Chữ 24–32px trên ảnh rộng ~1900–2000px → khi đặt lên slide chỉ ≈ 15pt | khó đọc | Vẽ trên khung 1280px, tên 34px / chữ phụ 28px / chú thích 26px | [C11], DS 5.2 |
| G3 | Tiêu đề nằm trong hình ("Application Architecture · …") | trùng | Bỏ | D7 |
| G4 | Chú thích là hộp chữ nhiều dòng nằm bên phải, chứa cả lời giải thích | lệch DS | Một dải ngang ở đáy, chỉ ký hiệu có trên hình | DS 4 (cuối) |
| G5 | Mọi đường cùng một kiểu (xám `#37474F`, 2px); không phân biệt dữ liệu và điều khiển | thiếu | Dữ liệu: đen 3px; điều khiển: xanh xám 2px | [C5], DS 2.4 |
| G6 | Đường cong `basis`, có đường chéo | lệch DS | Chỉ ngang/dọc, góc bo | DS 1.6 |
| G7 | Có nét đứt (Should, CHƯA CHỐT, Internet, ceph4) | trái C6, C7 | Bỏ hết | [C6], [C7] |

## 2. Rà từng sơ đồ cũ

Cột **Kết luận**: GIỮ · SAI · THIẾU · KHÓ HIỂU · LỆCH DS (đúng nội dung nhưng trái design system).

### 2.1 slide06 · Business (ai dùng, làm được gì)

| # | Chỗ trong sơ đồ cũ | Kết luận | Sửa | Nguồn kiểm |
|---|---|---|---|---|
| B-1 | 4 tác nhân: người dùng văn phòng, máy chủ cần ổ, ứng dụng/lập trình viên, quản trị viên | GIỮ | — | Khớp 6 UC trong `giai-thich-uc.md` |
| B-2 | 6 UC và tên UC | GIỮ | — | `giai-thich-uc.md`; video 18/11 [đã chạy 18/11] |
| B-3 | Mã `CAP1…CAP7`, `B1…B3` trên từng UC, chú thích giải mã B1–B3 | KHÓ HIỂU | Bỏ khỏi hình; giữ trong bảng ở ch.3 (E2) | DS 1.5 "không viết tắt khó hiểu"; người đọc chưa học đề tài (CLAUDE.md) |
| B-4 | "UC4 · Phân quyền IAM" | GIỮ (ghi chú) | Có thể đổi "UC4 · Phân quyền truy cập S3" cho người mới; chờ nhóm chọn | KC 2.1: lab dùng bucket policy theo mô hình IAM |
| B-5 | Đường nối cong cắt nhau ở phía quản trị viên (5 đường dồn về 1 ô) | KHÓ HIỂU | Vẽ lại: quản trị viên bên phải, đường thẳng, bus dọc | DS 1.6 |
| B-6 | Use case tô màu Ceph xanh | LỆCH DS (DS không có loại "use case") | Xem câu hỏi H2 ở mục 4 | DS 2.1 |
| B-7 | "Ứng dụng / lập trình viên" nối UC3, UC4, UC6 | GIỮ | — | UC4, UC6 do client S3 chạy [RB05] |

**Đề xuất:** vẽ lại (giữ nội dung, bỏ mã CAP/B, bố cục lại đường nối). 1 hình.

### 2.2 slide07 · Application (phần mềm nào, nói qua giao diện nào)

| # | Chỗ trong sơ đồ cũ | Kết luận | Sửa | Nguồn kiểm |
|---|---|---|---|---|
| A-1 | Ô "rbd + krbd (ổ /dev/rbd0)" và nhãn "RBD (krbd)" | KHÓ HIỂU | "Máy Kali · ổ /dev/rbd0"; nhãn đường "giao thức Ceph trên TCP/IP" | [thầy, Phụ lục TODO ý 3] "đừng ghi RBD + KRBD"; DS 1.5 |
| A-2 | Block chỉ có mũi tên `rbd → OSD`, **thiếu** mũi tên tới MON | THIẾU (gốc của lỗi "nói thẳng ổ cứng") | Thêm Kali → MON (điều khiển, "1. lấy bản đồ cụm") và Kali → OSD (dữ liệu, "2. đọc/ghi") | KC B2, B3, 8.1 ý 6; [đã chạy 16/12] `ss -tn`: Kali→`.11:3300`, `.13:6800`, `.12:6802` (KC 7.1) |
| A-3 | Không có chữ nào cho biết block đi **qua mạng IP** | THIẾU | Ghi trên đường hoặc khung: "mạng IP 192.168.122.0/24" | KC B4, 0 ý 1; thầy hỏi 3 lần [thầy 11:37–11:53] |
| A-4 | "Client S3 → RGW: IAM API (Should)" nét đứt | SAI theo C6 (chưa làm) | Bỏ | [C6]; KC R18 (tầng 2 chưa chạy), 7.3 (`account list` rỗng) [đã chạy 16/12] |
| A-5 | "Client S3 → RGW: S3 REST (SigV4)"; "RGW → OSD: librados" | GIỮ | Nhãn ngắn: "S3 · cổng 80" | [RB04] 4.4; KC 4.1 mốc 07:19 |
| A-6 | "smbclient → Samba: SMB2/3"; "Samba → MDS: metadata"; "Samba → OSD: dữ liệu" | GIỮ | Samba→MDS là điều khiển (mảnh); Samba→OSD là dữ liệu (đậm) | KC R15 [docs `architecture/`]; [docs `mgr/smb/`] SMB2/3 |
| A-7 | Không ghi `cephfs-proxy` (container nằm giữa Samba và libcephfs) | GIỮ (bỏ qua có chủ ý) | Không vẽ: chi tiết triển khai, không đổi luồng | KC R15 ("D, tùy") [đã chạy 17/11] |
| A-8 | "ceph CLI · radosgw-admin → MON: librados" | ĐÚNG MỘT PHẦN | Giữ đường tới MON (lệnh `ceph` hỏi MON trước); không thêm chi tiết. `radosgw-admin` còn đọc/ghi thẳng OSD, nhưng không phải ý của hình | [docs `architecture/`] mọi client librados hỏi MON lấy bản đồ trước |
| A-9 | "Trình duyệt → MGR: HTTPS"; MGR "dashboard · module smb · cephadm" | GIỮ | Thêm cổng 8443 | [RB03] dashboard 8443 |
| A-10 | Ba khung client/gateway/lõi **không có tên**, nghĩa ghi ở chú thích | KHÓ HIỂU | Đặt tên khung ở mép trên ("Máy Kali", "Gateway", "Cụm Ceph") | DS 4 (khung có tên) |
| A-11 | 9 ô + 3 khung + chú thích 4 dòng; ba luồng (block, file, object) và hai luồng quản trị chồng lên nhau | KHÓ HIỂU | Vẽ lại một hình; nếu vẽ lại vẫn rối thì tách "luồng dữ liệu" (block/file/object) và "luồng quản trị" (trình duyệt, CLI). Xem H3 | D1 |
| A-12 | "RADOS · MON", "RADOS · OSD" và câu "RADOS = MON + OSD" | KHÓ HIỂU | Đặt MON, OSD (và MDS, MGR) trong khung "Cụm Ceph"; bỏ chữ RADOS khỏi ô, giải thích RADOS ở lời nói/báo cáo | DS 1.5 |

**Đề xuất:** vẽ lại 1 hình.

### 2.3 slide08 · Integration (ba luồng request)

| # | Chỗ trong sơ đồ cũ | Kết luận | Sửa | Nguồn kiểm |
|---|---|---|---|---|
| I-1 | Luồng 1 (UC1): smbclient → Samba (ceph2) → 1. MDS tạo mục → pool metadata ×3; 2. ghi thẳng OSD chính → 2 bản sao | GIỮ | "ghi thẳng tới OSD" thêm "qua mạng"; MDS → pool metadata vẽ là MDS ghi qua OSD (giữ đơn giản: ô "pool metadata ×3") | KC R15, 4.1 mốc 09:42; pool `cephfs.cephfs.data` ×3 [RB04] |
| I-2 | Luồng 2 (UC4): xác thực SigV4 sai → 403; phân quyền không có quyền → 403 AccessDenied | GIỮ | Thêm vào nhánh "không có quyền": "mặc định cấm" (policy của alice-ro chỉ Allow `GetObject`, `ListBucket`; PUT không có dòng nào → bị cấm ngầm) | KC P1, P9 [đã chạy 18/11]; policy ở RB05 5.6 |
| I-3 | Luồng 3 (UC5): GET test200.bin → RGW → OSD chính "gom 2 mảnh, dựng lại" → OSD ceph3 ĐÃ TẮT (✕) | ĐÚNG MỘT PHẦN | "dựng lại" chỉ cần khi một trong 2 mảnh còn lại là mảnh chẵn lẻ; ghi "gom đủ 2 trong 3 mảnh" | EC k=2 m=1 [RB04 4.3]; ceph3 tắt bằng `virsh destroy`, ceph4 lúc đó còn tắt [RB06] |
| I-4 | Ô kết quả (403, md5 khớp) và node tắt tô trắng như "ghi chú"; ký hiệu "Đầu ✕" | LỆCH DS (DS chưa có ký hiệu cho "kết quả", "node tắt") | Xem H4 | DS 2.1 |
| I-5 | Ba luồng của ba UC khác nhau trong một hình; 18 ô; trên slide chữ ≈ 13pt | KHÓ HIỂU | **Tách 3 hình**, mỗi hình một luồng. Lý do: ba luồng không có ô chung, mỗi luồng dùng ở một slide UC khác nhau (UC1, UC4, UC5), và DS 1.3 "mỗi hình một ý". Không phải vì số ô | D1, DS 1.3, 9 |

**Đề xuất:** vẽ lại thành 3 hình (lý do ở I-5). Cần nhóm duyệt việc tách.

### 2.4 slide09 · Infrastructure (máy nào, mạng nào)

| # | Chỗ trong sơ đồ cũ | Kết luận | Sửa | Nguồn kiểm |
|---|---|---|---|---|
| N-1 | Nút "Internet · chỉ dùng lúc cài", nét đứt | SAI theo C6 | Bỏ | [C6] |
| N-2 | ceph4 viền đứt, "(thêm ở UC5)" | SAI theo C7 | Vẽ như node khác | [C7] |
| N-3 | Cổng OSD "6800–7300" trong ảnh preview (file `.mmd` đã sửa S1) | SAI | "6800–7568" | KC B6 [mã nguồn `ms_bind_port_max = 7568`] |
| N-4 | Nhãn "OSD 6800–7568" ở ceph1, ceph2 | THIẾU | Dải này dùng chung cho OSD, MDS, MGR → ghi "6800–7568 (OSD, MDS, MGR)" ở ceph1, ceph2; ceph3, ceph4 chỉ có OSD | [docs `network-config-ref/`] (dải cho OSD, MDS, MGR) |
| N-5 | MON 3300, 6789 ở ceph1–3; 80 S3 ở ceph1; 445 SMB ở ceph2; 8443 dashboard ở ceph1 | GIỮ | 8443 ghi "dashboard (theo MGR đang chạy)" | KC 7.2 `mon dump` [đã chạy 16/12]; RB04 4.4 (RGW ceph1:80), 4.2 (Samba ceph2) |
| N-6 | IP `.11–.14`, gateway `.1`, `192.168.122.0/24` | GIỮ | — | KC 7.1 (`192.168.122.1` → `.11`, `.12`, `.13`) [đã chạy 16/12]; RB02 bảng VM |
| N-7 | RAM VM 5 / 4.5 / 3.5 / 3 GB, 2 vCPU, đĩa 20 + 15 GB | GIỮ | Ghi đúng số cấp (MiB → GiB: 5 / 4.5 / 3.5 / 3 GiB). Bỏ dòng chú thích "đề xuất, chờ đo": đây là số đã cấp bằng `virt-install` | RB02 (`--memory 5120…`); `[cần kiểm]` `virsh dominfo` (mục 3) |
| N-8 | Host "RAM còn lại khoảng 7 GiB" | GIỮ | — | KC Phụ lục A, M2 (số đo 17/11 ≈ 7 GiB khi bật ceph4) |
| N-9 | `/data` 98 GB, VM cấp tổng 140 GB, cấp phát mỏng | GIỮ | — | RB02; `infrastructure-explain.md` (đã kiểm 04/11) |
| N-10 | VM Ceph tô màu **lõi Ceph** (xanh dương) | LỆCH DS | VM là **hạ tầng** (tím). Trong VM có thể ghi "chạy Ceph" | DS 2.1, 4 ("VM" thuộc hạ tầng) |
| N-11 | Đường nối không mũi tên (kết nối mạng, ổ ảo) | LỆCH DS (DS chỉ có dữ liệu/điều khiển) | Xem H5 | DS 2.4 |
| N-12 | Chú thích "Tím: phần cứng · Xanh: VM Ceph · Số trên đường: port" | LỆCH DS | Dải đáy | G4 |

**Đề xuất:** sửa (giữ bố cục cây: laptop → host → virbr0 → 4 VM), vẽ lại bằng diagram-design. 1 hình.

### 2.5 slide10 · Deployment (phần mềm nào chạy ở máy nào)

| # | Chỗ trong sơ đồ cũ | Kết luận | Sửa | Nguồn kiểm |
|---|---|---|---|---|
| P-1 | ceph1: MON, MGR active + dashboard, RGW :80, MDS standby, OSD.0, công cụ CLI | GIỮ | — | RB03 (mon, mgr placement), RB04 4.4 (RGW `--placement="1 ceph1"`), 4.1 (MDS ceph1;ceph2); KC 7.2 (`osd.0` ở `.11`) |
| P-2 | ceph2: MON, MGR standby, Samba :445, MDS active, OSD.1 | GIỮ | — | RB04 4.2 (Samba ceph2), 4.1 (MDS active nên ở ceph2); KC 7.2 (`osd.1` ở `.12`) |
| P-3 | ceph2: "RGW :80 nếu chốt D10" xám nét đứt | SAI theo C6 (chưa làm) | Bỏ | [C6]; `ceph versions`: 1 RGW [đã chạy 16/12, KC 7.2] |
| P-4 | ceph3: MON, OSD.2 | GIỮ | — | KC 7.2 (`osd.2` ở `.13`, `mon.ceph3`) |
| P-5 | ceph4 khung viền đứt "thêm ở UC5", đường tới pool nét đứt | SAI theo C7, C6 | ceph4 vẽ như node khác: OSD.3 | [C7]; RB06 |
| P-6 | "MGR active", "MDS active" cố định ở ceph1/ceph2 | ĐÚNG MỘT PHẦN | Giữ (đúng lúc demo). Việc "active có thể chuyển sang node khác" để lời nói và báo cáo ghi, không đưa lên hình | `deployment-explain.md` mục "Không được nói"; `[cần kiểm]` lúc chụp: `ceph mgr stat`, `ceph fs status` |
| P-7 | Hình trụ `/data` + 4 mũi tên "2 file" xuống từng VM | KHÓ HIỂU, trùng Infrastructure | Bỏ khỏi Deployment (đã có ở Infrastructure); mũi tên này không phải luồng dữ liệu hay điều khiển | DS 2.4 (không có loại mũi tên "là ổ của"); góc nhìn Deployment = phần mềm ở đâu |
| P-8 | Pool: "EC 2+1 cho data RGW; pool khác (RGW, CephFS, rbd) replicated ×3" | GIỮ | — | RB04 4.3 (chỉ `default.rgw.buckets.data` là erasure) |
| P-9 | Hộp ghi chú "Daemon phụ cephadm tự thêm (crash): [kiểm bằng ceph orch ps]" | KHÓ HIỂU / chưa kiểm | Bỏ khỏi hình (chi tiết không cần cho người mới); nếu E2 cần thì kiểm `ceph orch ps` | RB06: ceph4 "mong đợi chỉ crash"; `[cần kiểm]` |
| P-10 | Chú thích 8 dòng gồm "Nét đứt xám = CHƯA CHỐT", "Khung viền đứt = node UC5" | SAI theo C6, C7 | Dải đáy | G4, G7 |
| P-11 | 17 ô | — | Vẽ lại dạng 4 cột (mỗi node một cột, daemon xếp dọc). Không tách: đọc ngang so sánh 4 node chính là ý của hình | D1 |

**Đề xuất:** vẽ lại 1 hình.

## 3. Cần kiểm trên lab (nhóm chạy; Claude không vào lab)

Chỉ đọc, không in key. Chạy để chắc số trên hình đúng lúc chụp:

```bash
# @kali (host): RAM và vCPU đã cấp cho từng VM (N-7)
for n in ceph1 ceph2 ceph3 ceph4; do echo "== $n"; virsh -c qemu:///system dominfo "$n" | grep -E 'Max memory|CPU\(s\)'; done
```

```bash
# @ceph1, trong `cephadm shell`: daemon nào ở node nào (P-1…P-5, P-9), MGR/MDS active (P-6)
ceph orch ps --format json | jq -r '.[] | "\(.hostname)\t\(.daemon_type)\t\(.daemon_id)\t\(.status_desc)"' | sort
ceph mgr stat
ceph fs status cephfs | head -5
```

## 4. Bảng thay đổi khi vẽ (điền sau khi vẽ)

_Đã duyệt 16/12 (D8–D15). Vẽ xong, Dũng duyệt cả 8 hình 16–18/12 (hình 01 bỏ theo D16)._

- 16/12: Phiên D sửa thẳng `DESIGN-SYSTEM.md` (phiên chính cho phép): thêm D9, D11, D12, D15 vào mục 0; mục 2.4 thêm đường "Kết nối"; mục 3.2 bỏ "·"; mục 4 thêm use case, ô kết quả, node đã tắt. Bỏ "·" trong `mau/mau-block.html`, `mau/mau-slide.html` và xuất lại 2 PNG mẫu.

### 4.1 Các hình đã vẽ (16/12, chờ nhóm duyệt từng hình; hình 01 đã bỏ theo D16)

Mỗi hình có `NN-ten.html` (nguồn SVG) và `NN-ten.png` (2560 px, xuất bằng Chrome headless ×2). Cả 8 file qua `self_check.py --offline` và `verify_geometry.py` (0 lỗi), không có dấu "·", đã mở PNG xem lại.

| Hình | Thay cho | Thay đổi chính so với bản cũ | Mã rà soát |
|---|---|---|---|
| ~~`01-block-file-object`~~ | (mới, **đã bỏ theo D16**) | 3 cột block, file, object; block ghi "SAN truyền thống, không phải lab", nối FC hoặc iSCSI; object "lấy theo tên, mở rộng tới hàng PB" (không ghi "tìm nhanh nhờ metadata", KC O4); dải cuối "Ceph của nhóm có cả 3" có khung nhấn. **Bản thử, chờ Dũng đánh giá** | D3, D13; BG [00:17–05:03] |
| `02-business` (**Dũng duyệt 16/12**) | slide06 | Bỏ mã CAP, B1–B3; UC4 đổi "Phân quyền truy cập S3"; UC5 bỏ chữ EC: "Chịu lỗi, thêm node" (Dũng chọn 16/12); use case ô bo tròn trắng; quản trị viên bên phải nối bằng bus dọc, không đường cắt nhau. Tên use case 30px (thay 34px) để giữ nguyên tên UC3 | B-1…B-7, D9, D14 |
| `03-application` (**Dũng duyệt 18/12**) | slide07 | Thêm Kali → MON "1. lấy bản đồ cụm" và "2. đọc/ghi qua mạng IP" thẳng tới OSD; bỏ "rbd + krbd", bỏ "IAM API (Should)", bỏ chữ RADOS; khung "Cụm Ceph" có tên; dữ liệu đậm, điều khiển mảnh. Vẽ 1 hình vẫn đọc được, không tách (D10). 18/12: "Máy Kali" đổi "Máy chủ Kali" cho khớp tác nhân "Máy chủ" ở hình 02 (Dũng đề xuất) | A-1…A-12 |
| `04-luong-uc1-smb` (**Dũng duyệt 18/12**) | slide08 luồng 1 | Tách riêng; bước 1 (MDS) mảnh, bước 2 "ghi dữ liệu thẳng tới OSD"; ô kết quả "file có 3 bản, mỗi bản một OSD" | I-1, I-5 |
| `05-luong-uc4-phan-quyen` (**Dũng duyệt 18/12**) | slide08 luồng 2 | Tách riêng; nhánh 403 ghi "mặc định cấm"; nhánh "có Allow" ghi GET, LIST được phép; ví dụ alice-ro PUT nho.txt | I-2, I-5; RB05 |
| `06-luong-uc5-chiu-loi` (**Dũng duyệt 18/12**) | slide08 luồng 3 | Tách riêng; "gom đủ 2 trong 3 mảnh" thay "dựng lại"; ceph3 giữ màu OSD, ghi "đã tắt", không mũi tên ✕ | I-3, I-4, D11 |
| `07-co-che-phan-quyen` (**Dũng duyệt 18/12**) | (mới) | 4 phần của một dòng luật (Principal, Action, Resource, Effect); 2 chỗ gắn (bucket policy có khung nhấn vì nhóm đã dùng; IAM policy cho user, group); ví dụ alice-ro; luật chung "không có Allow là cấm, Deny thắng Allow". Group chỉ là một loại "Ai", không vẽ như kết quả lab (TODO Q10; group sẽ chạy ở Phiên G). 18/12 theo Dũng: bỏ khung nhấn ở bucket policy; "Deny thắng Allow" đổi "Deny > Allow" | D4; KC 2.3 P1–P4 |
| `08-infrastructure` (**Dũng duyệt 18/12**) | slide09 | Bỏ Internet; ceph4 như node khác; 6800–7568 kèm "(OSD, MDS, MGR)" ở ceph1, ceph2; VM màu hạ tầng; cổng ghi trong ô VM; đường "Kết nối" không đầu mũi tên; bỏ "đề xuất, chờ đo". 18/12 theo Dũng: trên hình chỉ giữ địa chỉ và cổng (IP ghi đủ, host 192.168.122.1); bỏ RAM, vCPU, đĩa, /data 98 GB, cấp phát mỏng, RAM trống; khung ghi "Laptop i5-12450H, RAM 24 GB". Các số bỏ đi chuyển sang báo cáo (E3) | N-1…N-12, D12 |
| `09-deployment` (**Dũng duyệt 18/12**) | slide10 | 4 cột, mỗi node một cột; bỏ RGW ceph2, bỏ `/data` và mũi tên "2 file", bỏ ghi chú crash; pool là ô dưới cùng. 18/12 theo Dũng: tên cột kèm địa chỉ IP ghi đủ (dòng ngay dưới tên máy) | P-1…P-11 |

### 4.2 Chỗ hình mới dùng ký hiệu chưa ghi trong DS

| Chỗ | Cách vẽ | Lý do |
|---|---|---|
| `02-business`: đường "Tác nhân dùng use case" | kiểu "Kết nối" của D12 (không đầu mũi tên) | Quan hệ dùng, không phải dữ liệu hay điều khiển; D12 ghi "chỉ sơ đồ hạ tầng", nên đây là mở rộng. Cần nhóm duyệt |
| `07-co-che-phan-quyen`: ô 4 phần của policy | màu gateway, chú thích "Phần của policy (RGW đọc)" | Policy do RGW đọc và áp dụng; không có loại "khái niệm" trong DS |
| `05-luong-uc4-phan-quyen`: chú thích "Request" | mũi tên dữ liệu | Trong hình này mũi tên là đường đi của request, không có dữ liệu file |

### 4.3 Còn cần kiểm

- RAM, vCPU trên hình 08 lấy từ runbook 02 (`--memory`, `--vcpus`). Kiểm số đang cấp bằng lệnh ở mục 3 (`virsh dominfo`).
- "MGR active" ở ceph1, "MDS active" ở ceph2 trên hình 09 đúng lúc demo theo runbook. Lúc chụp slide, kiểm bằng `ceph mgr stat`, `ceph fs status` (mục 3).
- Nguồn hình nằm trong file `.html`; script sinh hình ở scratchpad của Phiên D **đã mất (18/12)**. Sửa hình thì sửa thẳng `.html` rồi xuất lại PNG theo DS mục 7.
