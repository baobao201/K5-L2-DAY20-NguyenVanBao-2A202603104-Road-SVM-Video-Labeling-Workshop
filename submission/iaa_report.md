# Đối chiếu nhãn trên hai clip overlap

Bảy XML mang tên Khanh được gán lại với trợ giúp AI từ frame gốc sau khi bộ cũ bị rút. Tên tệp chỉ phần việc được giao. Hai bản v0 là bản dựng lại hồi cứu từ cùng lượt rà ảnh, chưa có cặp người gán độc lập của Round 1. Bản v1 áp dụng ngưỡng chiều cao 12 px khi mở track đèn và biển.

Trên 40 frame, so bản Khanh có trợ giúp AI với XML v1 của Điệp: F1 clip_01 = 0.577, clip_10 = 0.484, micro-F1 = 0.512 (136 cặp khớp). Chưa có IAA v0 độc lập để tính mức tăng.

## Ket qua IAA: `lab20_clip_01_khanh_v1.xml` vs `lab20_clip_01_diep_v1.xml`

| Chi so | Gia tri | Nguong tham chieu |
|---|---|---|
| **F1 tong the** | `0.577` (P=0.681, R=0.500, TP=47/94,69) | >= 0.85 tot |
| — F1 `crosswalk` | `0.150` (P=0.150, R=0.150) | — |
| — F1 `drivable` | `1.000` (P=1.000, R=1.000) | — |
| — F1 `traffic_sign` | `0.578` (P=0.828, R=0.444) | — |
| **Do lech polyline (px)** | N/A | <= 5.0 px |
| **Cohen's kappa thuoc tinh (tong)** | `1.000` | >= 0.80 tot; < 0.60 sua luat |
| — kappa `traffic_sign.group` | `1.000` (n=24) | — |
| **ID switch (doi cap giua 2 nguoi)** | `0` | Cang thap cang tot |
| **Flicker (dao chieu thuoc tinh)** | A: `0` (0.000/buoc, raw=0) · B: `0` (0.000/buoc, raw=0) | Muc tieu = 0 |

### Top 3 diem dong thuan thap nhat
1. F1 lop `crosswalk` = 0.150
2. F1 lop `traffic_sign` = 0.578
3. F1 lop `drivable` = 1.000


## Ket qua IAA: `lab20_clip_10_khanh_v1.xml` vs `lab20_clip_10_diep_v1.xml`

| Chi so | Gia tri | Nguong tham chieu |
|---|---|---|
| **F1 tong the** | `0.484` (P=0.396, R=0.622, TP=89/143,225) | >= 0.85 tot |
| — F1 `crosswalk` | `0.000` (P=0.000, R=0.000) | — |
| — F1 `drivable` | `1.000` (P=1.000, R=1.000) | — |
| — F1 `traffic_light` | `0.342` (P=0.255, R=0.521) | — |
| — F1 `traffic_sign` | `0.575` (P=0.484, R=0.710) | — |
| **Do lech polyline (px)** | N/A | <= 5.0 px |
| **Cohen's kappa thuoc tinh (tong)** | `0.564` | >= 0.80 tot; < 0.60 sua luat |
| — kappa `traffic_light.color` | `1.000` (n=25) | — |
| — kappa `traffic_sign.group` | `0.091` (n=44) | — |
| **ID switch (doi cap giua 2 nguoi)** | `0` | Cang thap cang tot |
| **Flicker (dao chieu thuoc tinh)** | A: `0` (0.000/buoc, raw=0) · B: `0` (0.000/buoc, raw=0) | Muc tieu = 0 |

### Top 3 diem dong thuan thap nhat
1. F1 lop `crosswalk` = 0.000
2. kappa `traffic_sign.group` = 0.091
3. F1 lop `traffic_light` = 0.342


## Ba bất đồng cần rà trên video

1. Crosswalk ban đêm: 0/13 quan sát phía Khanh khớp IoU ≥ 0,5. Mở vùng vạch bên trái và thời điểm xe che.
2. Crosswalk ban ngày: 3/20 cặp khớp. Rà hai mép vùng vạch khi camera rẽ và vạch trượt khỏi cạnh dưới.
3. Đèn ban đêm: 25 cặp khớp trên 48 quan sát phía Khanh và 98 phía Điệp. Kiểm riêng hộp đếm giây, đèn người đi bộ và phạm vi hộp đèn.

Tái lập từ gốc dự án bằng `python scripts/iaa_video.py --a submission/cvat_export/lab20_clip_10_khanh_v1.xml --b submission/cvat_export/lab20_clip_10_diep_v1.xml`. Thay cả hai số clip bằng `01` để đo cảnh ngày.

## Đối chiếu trên `clip_10` (Điệp vs Bảo & `team_gold_clip_10.xml`)

- **Đo `iaa_video.py` trên `clip_10` (`lab20_clip_10_diep_v1.xml` vs `nhomX_clip_10_bao.xml`):**
  - **F1 tổng thể (`IoU >= 0.5`):** **`0.683`** (`P = 0.647`, `R = 0.724`, `TP = 163/225, 252`) — từng lớp: `drivable = 1.000`, `traffic_sign = 0.804` (`P=0.818, R=0.791`), `traffic_light = 0.558` (`P=0.513, R=0.612`), `crosswalk = 0.512` (`P=0.407, R=0.688`).
  - **Cohen's kappa thuộc tính (tổng):** **`0.508`** — trong đó `traffic_light.color = 0.164` (`n=60`: Điệp gán `unknown` cho đèn phụ khuất/mờ, Bảo gán `red`) và `traffic_sign.group = 0.211` (`n=72`: Bảo gán thêm `prohibition` cho biển `#8`).
  - **ID switch / Flicker:** `0` / `0` (`0` lỗi chính `QCV-21/22/24`).
- **So với `team_gold_clip_10.xml` (`gold_compare.py`):**
  - `lab20_clip_10_diep_v1.xml`: `F1 = 0.683` (`6.8/13` điểm theo thang tuyến tính `0.50 -> 0.85`), `kappa = 0.508`, `ID switch = 0`.
  - `nhomX_clip_10_bao.xml`: `F1 = 1.000` (`13.0/13` điểm), `kappa = 1.000`, `ID switch = 0`.

## Hành động tiếp theo để chốt Round 2
- Đã có [nhomX_clip_10_bao.xml](cvat_export/nhomX_clip_10_bao.xml), [team_gold_clip_01.xml](cvat_export/team_gold_clip_01.xml), [team_gold_clip_10.xml](cvat_export/team_gold_clip_10.xml), bộ 7 XML gán lại của Khanh và `submission/code/`.
- Khi hoàn thiện duyệt hình học cho bộ Khanh và Kiên nộp `lab20_clip_01_kien_v1.xml`, `lab20_clip_10_kien_v1.xml`, chạy lại:
  - `.\.venv\Scripts\python.exe .\scripts\gold_compare.py --gold .\submission\cvat_export\team_gold_clip_10.xml --preds .\submission\cvat_export\lab20_clip_10_diep_v1.xml .\submission\cvat_export\nhomX_clip_10_bao.xml .\submission\cvat_export\lab20_clip_10_khanh_v1.xml --qc-csv .\submission\qc2_sheet.csv --edge-cases-csv .\submission\edge_cases.csv`
