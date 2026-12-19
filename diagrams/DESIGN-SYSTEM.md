# DESIGN-SYSTEM · Sơ đồ, slide và hình trong báo cáo

> Phiên C, 16/12/2026. Dùng chung cho Phiên D (sơ đồ), F (slide) và E (hình trong báo cáo `.docx`).
> Nhãn: **CHỐT** = nhóm đã duyệt · **ĐỀ XUẤT** = chờ duyệt.
> Hình mẫu: [`mau/mau-block.png`](mau/mau-block.png) (sơ đồ) và [`mau/mau-slide.png`](mau/mau-slide.png) (sơ đồ đặt trên slide 16:9). File nguồn `.html` nằm cùng thư mục.

## 0. Các quyết định (grill-me 16/12)

| # | Quyết định | Trạng thái |
|---|---|---|
| C1 | File slide và báo cáo được mở trên **Windows có Office** (có Cambria, Calibri, Arial, Times New Roman) | CHỐT |
| C2 | Giữ 5 màu theo loại thành phần, chỉnh mã cho đủ tương phản, thêm **1 màu nhấn** để tô phần đang nói tới | CHỐT |
| C3 | Khung slide màu **xanh than trung tính** `#1F2A44`. Bố cục giữ theo bộ Tor: slide mục tối "I.", tiêu đề "1. …", câu chốt "⟹" | CHỐT |
| C4 | Phông: tiêu đề slide Cambria, thân slide Calibri, chữ trong sơ đồ Arial, báo cáo Times New Roman theo mẫu | CHỐT |
| C5 | Phân biệt mũi tên dữ liệu (liền, đậm, đen) và mũi tên điều khiển (liền, mảnh, xanh xám) | CHỐT |
| C6 | **Chỉ vẽ cái đã làm trên lab.** Không có ký hiệu nét đứt "ngoài phạm vi". iSCSI / NVMe-oF / `rbd-wnbd` chỉ nói bằng lời hoặc một dòng chữ ở slide UC2. Nút "Internet" cũng bỏ | CHỐT |
| C7 | ceph4 (thêm ở UC5) vẽ **giống hệt** node Ceph khác, không nhãn riêng. Việc "thêm ở UC5" nói bằng lời hoặc tiêu đề slide UC5 | CHỐT (nhóm duyệt 16/12) |
| C12 | Khung nhấn giữ nguyên màu `#B45309` và **không đưa vào chú thích**: người nói chỉ vào khi trình bày | CHỐT (nhóm duyệt 16/12) |
| C8 | Báo cáo chỉ nộp file, không in, nên không cần thiết kế riêng cho in đen trắng | CHỐT |
| C9 | Phiên D vẽ bằng skill `diagram-design` (HTML/SVG, xuất PNG). Mermaid chỉ để dự phòng (mục 8) | CHỐT |
| C10 | Mọi chữ trên slide **≥ 20pt** | CHỐT |
| C11 | Cỡ chữ của sơ đồ khi đặt trên slide giữ như hình mẫu (mục 5.2: tên 34px, chữ phụ 28px, chú thích 26px). Đây là ngoại lệ của C10 | CHỐT (nhóm duyệt 16/12) |
| D9 | Use case (sơ đồ Business) vẽ bằng ô bo tròn nền trắng, viền `#1F2A44` (mục 4). (Phiên D, D9, 16/12) | CHỐT |
| D11 | Ô kết quả (403, md5 khớp) dùng loại ghi chú. Node đã tắt giữ màu loại, ghi "đã tắt", không vẽ mũi tên tới nó, không thêm màu (mục 4). (Phiên D, D11, 16/12) | CHỐT |
| D12 | Đường nối ở sơ đồ hạ tầng (mạng, ổ ảo): liền, `#5B6B82`, 2px, **không đầu mũi tên**, chú thích "Kết nối" (mục 2.4). (Phiên D, D12, 16/12) | CHỐT |
| D15 | **Không dùng dấu "·"** trong mọi sơ đồ và slide (cả chú thích, dòng chi tiết). Thay bằng dấu phẩy, dấu ":" hoặc xuống dòng (mục 3.2). (Phiên D, D15, 16/12) | CHỐT |

**Đổi so với bảng màu cũ (04/11):** bỏ `classDef should` (xám nét đứt) và `later` (viền đứt cho ceph4). Mã màu cam và xanh dương được làm đậm hơn một chút. Thêm màu nhấn và quy tắc mũi tên.

## 1. Nguyên tắc chung

1. **Chỉ vẽ thứ chạy thật trên lab.** Hệ quả: nét đứt không còn mang nghĩa nào, nên không dùng.
2. **Màu cho biết loại, không cho biết mức quan trọng.** Muốn chỉ chỗ đang nói thì dùng khung nhấn (mục 2.3), tối đa 2 chỗ trên một hình.
3. **Mỗi hình một ý, tối đa khoảng 9 ô.** Dày hơn thì tách làm hai (một hình tổng quan, một hình chi tiết).
4. **Nền trắng** `#FFFFFF`, trùng nền slide và trang báo cáo, nên ảnh PNG không lộ viền.
5. **Không viết tắt khó hiểu trên hình** (thầy nhắc: đừng ghi "RBD + KRBD"). Viết "driver Ceph trong nhân Linux" hoặc tên thiết bị, ví dụ `/dev/rbd0`.
6. Mũi tên chỉ đi ngang hoặc dọc, góc bo tròn, không đi chéo, không chui qua ô khác.

## 2. Màu

### 2.1 Năm loại thành phần (CHỐT)

Ô có nền nhạt, viền đậm. Chữ tên và chữ chi tiết luôn màu `#1B1B1B`. Dòng nhãn loại (CLIENT, GATEWAY…) cùng màu với viền.

| Loại | Gồm | Nền | Viền + nhãn loại |
|---|---|---|---|
| Client | Máy Kali, máy Windows dùng SMB, ứng dụng / `aws cli` | `#E8F5E9` | `#2E7D32` xanh lá |
| Gateway | RGW (S3), Samba (SMB) | `#FFE9CC` | `#C2410C` cam |
| Lõi Ceph | MON, MGR, OSD, MDS, pool, image | `#E3EEFB` | `#1E5AA8` xanh dương |
| Hạ tầng | Host Kali (KVM), VM, mạng `virbr0`, ổ `/data` | `#EEE9F7` | `#5B3FA0` tím |
| Ghi chú | Hộp chữ giải thích (nếu thật cần) | `#FFFFFF` | `#1B1B1B`, viền 1px |

### 2.2 Màu khung slide và chữ (CHỐT)

| Dùng cho | Mã |
|---|---|
| Nền slide mục lớn "I.", "II." | `#1F2A44` (chữ trắng `#FFFFFF`) |
| Tiêu đề slide nội dung, gạch dưới tiêu đề, câu chốt ⟹ | `#1F2A44` |
| Chữ thân | `#1B1B1B` |
| Chữ phụ (nguồn, chú thích ảnh) | `#5B6B82` |

### 2.3 Màu nhấn: "đang nói tới" (CHỐT)

- Khung **`#B45309`** (vàng đậm), dày 5px, cách ô 8px, bo góc 10px, **vẽ bên ngoài** ô. Ô bên trong giữ màu loại của nó, nên vẫn biết nó là client hay OSD.
- Tối đa 2 khung nhấn trên một hình. Một sơ đồ có thể dùng lại trên nhiều slide, mỗi slide nhấn một chỗ.
- Khi cần nền nhấn (ví dụ một dòng trong bảng): `#FFF4C2`.
- **Không ghi khung nhấn vào chú thích** (C12). Người xem hiểu nó qua lời người nói.
- Khung nhấn và viền gateway cùng tông ấm. Hai thứ được phân biệt bằng hình dạng: khung dày bao ngoài, khác viền mảnh của ô. Nhóm đã xem hình mẫu và giữ màu này.

### 2.4 Mũi tên (CHỐT)

| Loại | Nét | Màu | Ví dụ |
|---|---|---|---|
| **Dữ liệu** (đọc/ghi, tải file, đẩy object) | liền, dày 3px, đầu mũi tên đặc | `#1B1B1B` | Kali → OSD, Samba → OSD |
| **Điều khiển / metadata** (hỏi bản đồ cụm, hỏi metadata, xác thực) | liền, dày 2px | `#5B6B82` xanh xám | Kali → MON, Samba → MDS |
| **Kết nối** (chỉ sơ đồ hạ tầng: VM nối mạng, VM gắn ổ ảo). (Phiên D, D12, 16/12) | liền, dày 2px, **không đầu mũi tên** | `#5B6B82` xanh xám | ceph1 — `virbr0` |

- Khi thứ tự có ý nghĩa, đánh số bằng chữ số thường "1.", "2.", "3." ở đầu nhãn (ví dụ "1. lấy bản đồ cụm", "2. đọc/ghi dữ liệu"). **Không dùng ký tự số trong vòng tròn** (①②…).
- Nhãn viết thường, ngắn (khoảng ≤ 18 ký tự), đặt cạnh đường, có nền trắng che, cách nét 6–10px. Nhãn của mũi tên dữ liệu in đậm.
- Mũi tên hai chiều chỉ dùng khi cả hai chiều đều quan trọng.
- **Không dùng nét đứt** (C6).

### 2.5 Độ tương phản đã đo (WCAG 2.x, `[đã chạy 16/12]`)

| Cặp | Tỉ lệ | Ngưỡng |
|---|---|---|
| Chữ `#1B1B1B` trên 4 nền loại | 14.5 – 15.6 : 1 | 4.5 |
| Nhãn loại trên nền của nó: client / gateway / Ceph / hạ tầng | 4.56 / 4.38 / 5.80 / 6.62 : 1 | 3.0 (chữ đậm ≥ 18.7px) |
| Viền loại trên nền trắng | 5.0 – 7.9 : 1 | 3.0 |
| Khung nhấn `#B45309` trên trắng | 5.02 : 1 | 3.0 |
| Mũi tên điều khiển `#5B6B82` trên trắng | 5.43 : 1 | 3.0 (cũng đủ 4.5 khi làm chữ) |
| Chữ trắng trên `#1F2A44` | 14.26 : 1 | 4.5 |

Nền các loại chỉ chênh với trắng 1.1–1.2:1. Vì vậy loại được nhận ra nhờ **viền và nhãn loại**, không nhờ nền. Không được bỏ viền.

## 3. Chữ

### 3.1 Phông (CHỐT)

| Nơi | Phông | Ghi chú |
|---|---|---|
| Tiêu đề slide, số mục "I." | **Cambria** đậm | như bộ Tor |
| Thân slide, câu chốt ⟹ | **Calibri** | |
| Chữ trong sơ đồ | **Arial** | Trên Kali không có Arial, trình duyệt dùng Liberation Sans. Hai phông có cùng số đo chữ nên PNG xuất trên Kali không bị lệch |
| Lệnh, cổng, đường dẫn trên slide | **Consolas** | chỉ cho nội dung kỹ thuật |
| Báo cáo `.docx` | **Times New Roman** | theo `templates/MauBaoCao.docx` |

- Cả 5 phông có sẵn trong Office trên Windows. Bộ Tor viết tiếng Việt bằng Cambria và hiển thị đúng. Các phông còn lại theo hiểu biết chung là đủ dấu tiếng Việt, nhưng chưa kiểm trên máy nhóm `[cần kiểm]`: mở slide ở Phiên F trên Windows và xem các chữ "ỗ ữ ặ ỹ".
- Máy Kali không có Cambria / Calibri / Consolas, nên xem trước `.pptx` trên Kali sẽ bị thay phông. Kết quả cuối phải xem trên Windows. Cách kiểm khi dựng slide ở Phiên F: mở `.pptx` trên Windows, *File → Info*, xem không có cảnh báo thiếu phông.
- Ký tự ⟹ (U+27F9): Calibri có thể không có ký tự này, PowerPoint sẽ lấy từ phông khác `[cần kiểm]`. Cách kiểm: gõ ⟹ trong một ô Calibri trên Windows. Nếu hiện ô vuông thì đặt riêng ký tự đó sang Cambria Math.

### 3.2 Nội dung trong một ô sơ đồ

Ba dòng, căn trái, lề 16px:

1. **Nhãn loại**: chữ in hoa, đậm, màu viền. Dùng `CLIENT`, `GATEWAY`, `LÕI CEPH`, hoặc tên vai trò thay nhãn chung khi đã rõ (`OSD`, `MON`, `MDS`). Ô hạ tầng dùng `HẠ TẦNG` / `VM` / `MẠNG`.
2. **Tên**: đậm, ngắn (Máy Kali, RGW, ceph1).
3. **Chi tiết kỹ thuật** (tùy chọn): cổng, thiết bị, lệnh. Ví dụ `6800–7568`, `ổ /dev/rbd0`, `S3, cổng 80`.

Không dùng dấu "·" trong chữ của sơ đồ và slide. Nối hai ý bằng dấu phẩy (`S3, cổng 80`), dấu ":" (`UC4: Phân quyền truy cập S3`) hoặc xuống dòng. (Phiên D, D15, 16/12)

## 4. Ký hiệu từng thành phần

| Thành phần | Cách vẽ |
|---|---|
| Máy Kali, ứng dụng, máy Windows | Ô **client** |
| RGW, Samba | Ô **gateway**, dòng 3 ghi giao thức + cổng (`S3, cổng 80`, `SMB, cổng 445`) |
| MON, MGR, OSD, MDS | Ô **lõi Ceph**. Nhiều OSD cùng loại: vẽ mỗi node một ô nếu số node là ý chính (UC2, UC5). Nếu không, gộp thành một ô "OSD × 8" |
| ceph4 | Ô lõi Ceph **giống hệt** node khác, không nhãn riêng (C7) |
| Host Kali, VM, mạng | **Khung hạ tầng** bao quanh các ô bên trong: nền `#EEE9F7` mờ 45%, viền tím 2px, bo 8px, tên khung đặt trên mép trên. Nếu chỉ đứng riêng (không chứa gì) thì vẽ như ô thường màu hạ tầng |
| Pool, image, bucket | Ô lõi Ceph, có thể lồng trong khung "Cụm Ceph" |
| Phần đang nói tới | Khung nhấn bao ngoài (2.3), không có trong chú thích |
| Use case (sơ đồ Business) | Ô bo tròn hẳn hai đầu (rx = nửa chiều cao), nền `#FFFFFF`, viền `#1F2A44` 2.5px, tên đậm `#1B1B1B`. Chú thích ghi "Use case". (Phiên D, D9, 16/12) |
| Kết quả (403, md5 khớp) | Ô **ghi chú** (trắng, viền 1px `#1B1B1B`), đặt cuối luồng. (Phiên D, D11, 16/12) |
| Node đã tắt (ceph3 ở UC5) | Giữ màu loại, dòng chi tiết ghi "đã tắt", không vẽ mũi tên tới nó. Không thêm màu, không dấu ✕. (Phiên D, D11, 16/12) |
| iSCSI, NVMe-oF, `rbd-wnbd`, Internet | **Không vẽ** (C6) |

Chú thích (legend) đặt thành **một dải ngang ở đáy hình**, không chèn giữa các ô. Chỉ liệt kê những ký hiệu có trên hình đó. Trên slide, nếu nhiều sơ đồ liền nhau dùng cùng ký hiệu, có thể chỉ để legend ở sơ đồ đầu tiên.

## 5. Cỡ chữ

### 5.1 Slide (16:9, 13.333 × 7.5 in) · CHỐT C10

Tham khảo bộ Tor (`ref/Slide_antoanmang_Tor.pptx`). Mức sàn chung: **không chữ nào dưới 20pt**.

| Phần | Cỡ | Tor dùng |
|---|---|---|
| Slide mục: số "I." | 110pt, Cambria đậm, trắng trên `#1F2A44` | 110pt |
| Slide mục: tên mục | 48pt | 48pt |
| Tiêu đề slide nội dung "1. …" | 36pt, Cambria đậm, `#1F2A44` | 36pt |
| Câu chốt "⟹ …" | 24pt, đậm, `#1F2A44` | 21pt |
| Thân, gạch đầu dòng | 20–24pt | 18–22pt |
| Chú thích ảnh, nguồn, số trang | 20pt, `#5B6B82` | 15–17pt |

Hệ quả: mỗi slide chỉ chứa được khoảng 4–5 dòng thân. Nội dung dày thì tách slide (đúng tinh thần "mỗi slide một ý").

### 5.2 Sơ đồ (khung vẽ rộng 1280 px) · CHỐT C11

Mọi sơ đồ vẽ trên khung rộng **1280 px** (cao tùy, slide thường 1280 × 600). Cùng một file dùng được cho cả slide lẫn báo cáo.

| Chữ trong sơ đồ | Cỡ vẽ | Trên slide (rộng 12.25 in) | Trong báo cáo (rộng 16 cm) |
|---|---|---|---|
| Tên ô | 34px đậm | ≈ 23pt | ≈ 12pt |
| Nhãn loại, dòng chi tiết, nhãn mũi tên, tên khung | 28px | ≈ 19pt | ≈ 10pt |
| Chú thích (legend) | 26px | ≈ 18pt | ≈ 9pt |

- Không có chữ nào dưới 26px. Sơ đồ cũ (Mermaid 04/11) khi đặt lên slide chỉ khoảng 15pt.
- Nhóm chọn giữ cỡ này (16/12), không nâng lên 30px. Chữ phụ trong sơ đồ khoảng 18–19pt trên slide, thấp hơn mức 20pt của chữ slide. Đây là ngoại lệ đã chấp nhận.
- Đặt sơ đồ lên slide **rộng hết vùng nội dung** (≈ 12.25 in, lề 0.54 in mỗi bên), không thu nhỏ hơn.
- Chữ nhỏ không đọc được thì sơ đồ quá dày. Tách hình, đừng giảm cỡ chữ.

### 5.3 Hình trong báo cáo `.docx` (A4 dọc, Times New Roman)

- Chèn ảnh rộng **16 cm** (vừa lề trang mẫu). Với khung 1280 px, chữ nhỏ nhất ≈ 9pt, tên ô ≈ 12pt.
- Chú thích "Hình x.y: …" đặt dưới hình, theo style của mẫu (Times New Roman, 12–13pt) `[cần kiểm style caption trong mẫu ở Phiên E]`.
- Hình cao hơn nửa trang thì xoay ngang trang hoặc tách hình.

## 6. Bố cục slide (dùng ở Phiên F)

| Kiểu slide | Bố cục |
|---|---|
| Slide mục lớn | Nền `#1F2A44`. Số "I." 110pt trắng bên trái, tên mục 48pt bên phải hoặc dưới |
| Slide nội dung | Nền trắng. Tiêu đề "1. …" 36pt sát trên trái, gạch dưới `#1F2A44` dày 3pt. Thân hoặc hình ở giữa. Câu chốt ⟹ ở đáy |
| Slide có sơ đồ | Như slide nội dung, hình rộng hết vùng nội dung (xem `mau/mau-slide.png`) |

Màu loại (mục 2.1) chỉ dùng trong sơ đồ. Khung slide chỉ dùng `#1F2A44`, trắng, đen, xám `#5B6B82`, cộng màu nhấn khi cần.

## 7. Cách làm cho Phiên D

1. Bắt đầu từ `mau/mau-block.html` (đã có màu, phông, đầu mũi tên, legend). Đổi `<title>`, `<desc>` và id cho mỗi hình.
2. Skill `diagram-design` mặc định dùng màu cam đơn sắc và phông Geist. Khi skill hỏi "customize style guide", chọn dán token theo mục 2–3 của file này. Riêng phông Arial thì dùng chế độ `Font source: system`.
3. Kiểm hình bằng 2 script của skill, chạy từ thư mục skill (`~/.claude/plugins/cache/diagram-design/diagram-design/<phiên bản>/skills/diagram-design`) trên host Kali:

   ```bash
   python3 scripts/self_check.py --offline <file.html>
   python3 scripts/verify_geometry.py <file.html>
   ```

4. Xuất PNG ×2 trên host Kali. Script `export_png.py` của skill **lỗi trên máy này** (Playwright đóng kết nối, `[đã chạy 16/12]`), nên dùng Chrome headless. Tách thẻ `<svg>` ra file `wrap.html` có `svg{width:1280px;height:<cao>px}` rồi chạy:

   ```bash
   google-chrome --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
     --window-size=1280,600 --screenshot=out.png file://$PWD/wrap.html
   ```

5. Mở PNG xem lại: chữ đè nhau, nhãn xa đường, mũi tên chui qua ô.

## 8. Mermaid dự phòng

Chỉ dùng khi cần vẽ nhanh. Cùng mã màu, không có `should`/`later`:

```text
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "Arial, sans-serif", "fontSize": "28px", "lineColor": "#1B1B1B"}}}%%
classDef client  fill:#E8F5E9,stroke:#2E7D32,stroke-width:2.5px,color:#1B1B1B
classDef gateway fill:#FFE9CC,stroke:#C2410C,stroke-width:2.5px,color:#1B1B1B
classDef ceph    fill:#E3EEFB,stroke:#1E5AA8,stroke-width:2.5px,color:#1B1B1B
classDef infra   fill:#EEE9F7,stroke:#5B3FA0,stroke-width:2.5px,color:#1B1B1B
classDef note    fill:#FFFFFF,stroke:#1B1B1B,stroke-width:1px,color:#1B1B1B
classDef focus   stroke:#B45309,stroke-width:5px
%% Mũi tên dữ liệu:     linkStyle N stroke:#1B1B1B,stroke-width:3px
%% Mũi tên điều khiển:  linkStyle N stroke:#5B6B82,stroke-width:2px
```

## 9. Hình mẫu

`mau/mau-block.*` chỉ để minh họa ký hiệu, **không phải sơ đồ chính thức**. Phiên D vẽ lại sơ đồ block theo `docs/kiem-chung.md` mục 8.1.

Hình mẫu thể hiện: client có khung nhấn, gateway, lõi Ceph, khung hạ tầng, mũi tên dữ liệu và điều khiển có đánh số, legend dải đáy.

Để đủ ký hiệu, hình mẫu gộp hai luồng (ổ block và S3) vào một hình nên **khó đọc**. Sơ đồ thật phải **mỗi hình một luồng**. Ví dụ, hình UC2 chỉ có Kali → MON và Kali → OSD, không có ứng dụng S3 và RGW.

`mau/mau-slide.png` được chụp trên Kali, nên tiêu đề hiện bằng phông thay thế (Liberation Serif), không phải Cambria. Cỡ chữ vẫn đúng.

Nhóm đã duyệt (16/12):

- [x] Nhãn "+UC5" cho ceph4: bỏ (C7) — 16/12
- [x] Cỡ chữ sơ đồ trên slide: giữ như mẫu (C11) — 16/12
- [x] Khung nhấn: giữ màu, bỏ khỏi chú thích (C12) — 16/12
