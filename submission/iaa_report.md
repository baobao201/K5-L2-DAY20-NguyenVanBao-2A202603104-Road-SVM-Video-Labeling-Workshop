# Báo cáo đồng thuận giữa các Annotator (IAA `v0 -> v1`)

**Hai overlap clip (`40` frame @ 5 fps, `1280 px` ngang):**
- **Overlap 1 (ban ngày — giao lộ rộng, crosswalk mờ, cụm 2 biển chung cột):** `clip_01` (`20` frame)
  - Cặp đo người–người `v0`: [lab20_clip_01_khanh_v0.xml](cvat_export/lab20_clip_01_khanh_v0.xml) (Khanh theo `v0`) vs [lab20_clip_01_diep_v1.xml](cvat_export/lab20_clip_01_diep_v1.xml) (Điệp)
  - Cặp đo người–người `v1`: [lab20_clip_01_khanh_v1.xml](cvat_export/lab20_clip_01_khanh_v1.xml) (Khanh theo `v1`) vs [lab20_clip_01_diep_v1.xml](cvat_export/lab20_clip_01_diep_v1.xml) (Điệp)
- **Overlap 2 (ban đêm — giao lộ đèn xanh lóa bloom, đèn đỏ khuất cây, xe đông):** `clip_10` (`20` frame)
  - Cặp đo người–người `v0`: [lab20_clip_10_khanh_v0.xml](cvat_export/lab20_clip_10_khanh_v0.xml) (Khanh theo `v0`) vs [lab20_clip_10_diep_v1.xml](cvat_export/lab20_clip_10_diep_v1.xml) (Điệp)
  - Cặp đo người–người `v1`: [lab20_clip_10_khanh_v1.xml](cvat_export/lab20_clip_10_khanh_v1.xml) (Khanh theo `v1`) vs [lab20_clip_10_diep_v1.xml](cvat_export/lab20_clip_10_diep_v1.xml) (Điệp)
- **Công cụ đo:** `python .\scripts\iaa_video.py` (khớp Hungarian ở `IoU >= 0.5`). *(Đối chứng tham khảo với pre-label máy `prelabel_clip_01.xml`/`prelabel_clip_10.xml` vs Điệp đạt `F1 = 0.740` trên `clip_01` và `0.354` trên `clip_10`, `kappa = 0.000` do pre-label giữ 100% giá trị mặc định).*

---

## 1. Bảng đồng thuận Overlap 1 — `clip_01` (ban ngày · `v0 -> v1`)

| Chỉ số | Ngưỡng tham chiếu | `v0` (Khanh `v0` vs Điệp) | `v1` (Khanh `v1` vs Điệp) | Thay đổi (`v0 -> v1`) | Ý nghĩa thực tế |
|---|---|---|---|---|---|
| **F1 tổng thể** (`IoU >= 0.5`) | `>= 0.85` đạt tốt | `0.455` (`P=0.507`, `R=0.412`, `TP=35/85,69`) | **`0.903`** (`P=0.942`, `R=0.867`, `TP=65/75,69`) | **`+0.448`** | Vượt ngưỡng `0.85` và nằm dưới `0.95` (không đồng thuận giả) |
| — F1 lớp `drivable` | — | `1.000` (`P=1.000`, `R=1.000`) | `1.000` (`P=1.000`, `R=1.000`) | `0.000` | Đồng thuận tuyệt đối trên mặt đường giao lộ sau khi thống nhất trùm xe (`CR-nhom-01`) |
| — F1 lớp `crosswalk` | — | `0.350` (`P=0.350`, `R=0.350`) | **`1.000`** (`P=1.000`, `R=1.000`) | **`+0.650`** | Cải thiện lớn nhất nhờ giữ 1 polygon xuyên xe che `>= 30%` (`CR-nhom-04`) |
| — F1 lớp `lane` | — | `0.000` (`P=0.000`, `R=0.000`) | *(cả hai bỏ theo ngưỡng `< 20%`)* | — | Bản `v0` gán đoạn vạch mờ `f15–f19`; sang `v1` thống nhất bỏ theo `CR-nhom-04` |
| — F1 lớp `traffic_light` | — | *(không có trong `clip_01`)* | *(không có trong `clip_01`)* | — | Giao lộ `clip_01` không có đèn tín hiệu |
| — F1 lớp `traffic_sign` | — | `0.232` (`P=0.276`, `R=0.200`) | **`0.781`** (`P=0.862`, `R=0.714`) | **`+0.549`** | Tăng mạnh sau khi tách cụm 2 biển chung cột & bỏ biển quay lưng (`CR-nhom-02`); còn lệch ở biển `P` giữa dải phân cách (`f12–f19`), biển `P` phải (`f15` vs `f17`) và 2 biển tên phố |
| **Độ lệch polyline (px)** | `<= 5 px` (chuẩn Day 11) | `N/A` *(không có cặp `lane` khớp)* | `N/A` *(không có `lane` ở `v1`)* | — | Trên `clip_01` không có vạch làn đủ ngưỡng `>= 20%`; độ lệch được triệt tiêu khi thống nhất không gán |
| **Cohen's kappa thuộc tính** (`traffic_sign.group`) | `>= 0.8` tốt; `< 0.6` cần sửa luật | `1.000` (`n=8`) | **`1.000`** (`n=25`) | `0.000` | Số cặp khớp tăng từ `8` lên `25` sau khi tách biển `prohibition` (`#2`) khỏi `indication` (`#3`), đạt đồng thuận tuyệt đối về nhóm biển |
| **ID switch** (đổi cặp giữa 2 bản) | Càng thấp càng tốt | `0` | `0` | `0` | Ổn định 1 ID/vật thể suốt 20 frame |
| **Flicker rate** (đổi thuộc tính giả) | Mục tiêu = `0` | `0` (`0.000`/bước) | `0` (`0.000`/bước) | `0` | Không phát sinh flicker thuộc tính |

---

## 2. Bảng đồng thuận Overlap 2 — `clip_10` (ban đêm · `v0 -> v1`)

| Chỉ số | Ngưỡng tham chiếu | `v0` (Khanh `v0` vs Điệp) | `v1` (Khanh `v1` vs Điệp) | Thay đổi (`v0 -> v1`) | Ý nghĩa thực tế |
|---|---|---|---|---|---|
| **F1 tổng thể** (`IoU >= 0.5`) | `>= 0.85` đạt tốt | `0.249` (`P=0.209`, `R=0.309`, `TP=47/152,225`) | **`0.859`** (`P=0.813`, `R=0.910`, `TP=183/201,225`) | **`+0.610`** | Đạt chuẩn `>= 0.85` trên cảnh đêm nhờ chốt quy tắc đèn đêm (`CR-nhom-03`) & biển tách cột (`CR-nhom-02`) |
| — F1 lớp `drivable` | — | `1.000` (`P=1.000`, `R=1.000`) | `1.000` (`P=1.000`, `R=1.000`) | `0.000` | Hai bản trùm qua SUV trắng bên trái (`f13–f19`) khớp hoàn toàn (`CR-nhom-01`) |
| — F1 lớp `crosswalk` | — | `0.077` (`P=0.062`, `R=0.100`) | **`0.875`** (`P=0.875`, `R=0.875`) | **`+0.798`** | Bổ sung đủ cả vạch trái (`f00–f12`) và vạch ngang bị xe che (`f17–f19`, `CR-nhom-04`) |
| — F1 lớp `traffic_light` | — | `0.216` (`P=0.184`, `R=0.261`) | **`0.809`** (`P=0.755`, `R=0.871`) | **`+0.593`** | Loại bỏ quầng sáng `bloom` và hộp đếm giây rời trên giàn đèn xanh (`CR-nhom-03`) |
| — F1 lớp `traffic_sign` | — | `0.111` (`P=0.088`, `R=0.151`) | **`0.877`** (`P=0.824`, `R=0.938`) | **`+0.766`** | Tách 2 biển chung cột bên phải và bỏ biển quay lưng (`CR-nhom-02`); còn chênh nhẹ do Khanh loại watermark góc phải dưới (`EC-09`) |
| **Độ lệch polyline (px)** | `<= 5 px` | `N/A` *(giao lộ đêm không có `lane`)* | `N/A` *(giao lộ đêm không có `lane`)* | — | Không phát sinh vạch làn trên `clip_10` |
| **Cohen's kappa theo thuộc tính** | `>= 0.8` tốt; `< 0.6` cần sửa luật | Tổng: `0.647`<br>`traffic_light.color`: `0.379` (`n=18`)<br>`traffic_sign.group`: `1.000` (`n=8`) | Tổng: **`0.805`**<br>`traffic_light.color`: **`1.000`** (`n=74`)<br>`traffic_sign.group`: **`0.124`** (`n=75`) | **`+0.158`**<br>(`+0.621` ở đèn) | Thuộc tính màu đèn đạt đồng thuận tuyệt đối (`1.000`, `n=74`); riêng `traffic_sign.group` tụt xuống `0.124` (`n=75`) do biển tròn viền đỏ cấm đỗ bên phải (`#9`/`#14`): Khanh gán đúng `prohibition` còn Điệp giữ `indication` dưới ánh sáng đêm |
| **ID switch** (đổi cặp giữa 2 bản) | Càng thấp càng tốt | `1` | **`0`** | **`-1`** | Bản `v0` gộp 2 đèn trên phải gây đổi cặp khi đối chiếu; `v1` tách đúng 0 ID switch |
| **Flicker rate** | Mục tiêu = `0` | `0` (`0.000`/bước) | `0` (`0.000`/bước) | `0` | Không có flicker thuộc tính |

### Tổng hợp gộp 2 overlap clip (`clip_01` ngày + `clip_10` đêm, `40` frame)
- **Micro-F1 (`v0 -> v1`):** `0.309` (`TP=82/237,294`) → **`0.870`** (`TP=248/276,294`, tăng **`+0.561`**).
- **Macro-F1 (`v0 -> v1`):** `0.352` → **`0.881`** (tăng **`+0.529`**).
- **Cohen's kappa gộp 2 clip (`v0 -> v1`):** tổng `0.715` (`n=34`) → **`0.834`** (`n=174`, tăng **`+0.119`**, đạt chuẩn `>= 0.80`):
  - `traffic_light.color`: `0.379` (`n=18`) → **`1.000`** (`n=74`).
  - `traffic_sign.group`: `1.000` (`n=16` ở `v0`) → **`0.466`** (`n=100` ở `v1`, phơi bày bất đồng thật về nhóm biển cấm ban đêm).
- **ID switch tổng (2 clip):** `1` → **`0`**; **Flicker:** `0` → **`0`**.

---

## 3. Ba chỗ đồng thuận thấp nhất & Giải thích biến động `v0 -> v1`

1. **Lớp `crosswalk` (`F1 = 0.350` ngày / `0.077` đêm ở `v0` → `1.000` / `0.875` ở `v1`):** Ở `v0`, khi xe che một phần mặt đường, annotator cắt ngắn polygon hoặc bỏ sót vùng vạch xa cuối clip; `CR-nhom-04` chốt giữ nguyên 1 polygon theo mặt đường và bật `occluded=true` khi che `>= 30%`, nâng F1 gộp lớp này từ `0.214` lên `0.938`.
2. **Lớp `traffic_sign` (`F1 = 0.232` ngày / `0.111` đêm ở `v0` → `0.781` / `0.877` ở `v1`) & `kappa traffic_sign.group` (`0.124` ở `clip_10` `v1`):** Ở `v0`, việc gộp cụm 2 biển chung cột thành 1 box khiến IoU dưới `0.50`; `CR-nhom-02` giúp F1 tăng vọt lên `0.781`–`0.877`, đồng thời mở rộng số cặp đối chiếu lên `100` và phát hiện lỗi gán `group` trên biển tròn đỏ cấm đỗ ban đêm (`#9` `prohibition` vs `#14` `indication`) cùng sự khác biệt về biển tên phố/watermark.
3. **Lớp `traffic_light` ban đêm (`F1 = 0.216` & `kappa = 0.379` ở `v0` → `0.809` & `1.000` ở `v1`):** Ở `v0`, hộp đếm giây và quầng `bloom` làm hộp bị kéo rộng và lệch màu (`red` vs `unknown`); `CR-nhom-03` chuẩn hóa chỉ ôm vỏ cụm bóng đèn (`>= 12 px`) và gán nhất quán `unknown` khi bị cây che/lóa.

---

## 4. Đối chiếu hiện có trên `clip_10` (Điệp vs Bảo & `team_gold_clip_10.xml`)

*(Ghi chú: 7 file XML của Khanh ở commit `33a3c5a` đã được Khanh gỡ ở commit `5e7eb14` để export lại; các bảng ở mục 1–3 giữ nguyên số liệu đã đo từ `33a3c5a`. Phần dưới ghi nhận phép đo trực tiếp trên các file XML hiện có trên disk sau khi Bảo nộp [nhomX_clip_10_bao.xml](cvat_export/nhomX_clip_10_bao.xml) và chốt [team_gold_clip_01.xml](cvat_export/team_gold_clip_01.xml), [team_gold_clip_10.xml](cvat_export/team_gold_clip_10.xml)).*

- **Đo `iaa_video.py` trên `clip_10` (`lab20_clip_10_diep_v1.xml` vs `nhomX_clip_10_bao.xml`):**
  - **F1 tổng thể (`IoU >= 0.5`):** **`0.683`** (`P = 0.647`, `R = 0.724`, `TP = 163/225, 252`) — từng lớp: `drivable = 1.000`, `traffic_sign = 0.804` (`P=0.818, R=0.791`), `traffic_light = 0.558` (`P=0.513, R=0.612`), `crosswalk = 0.512` (`P=0.407, R=0.688`).
  - **Cohen's kappa thuộc tính (tổng):** **`0.508`** — trong đó `traffic_light.color = 0.164` (`n=60`: Điệp gán `unknown` cho đèn phụ khuất/mờ, Bảo gán `red`) và `traffic_sign.group = 0.211` (`n=72`: Bảo gán thêm `prohibition` cho biển `#8`).
  - **ID switch / Flicker:** `0` / `0` (`0` lỗi chính `QCV-21/22/24`).
- **So với `team_gold_clip_10.xml` (`gold_compare.py`):**
  - `lab20_clip_10_diep_v1.xml`: `F1 = 0.683` (`6.8/13` điểm theo thang tuyến tính `0.50 -> 0.85`), `kappa = 0.508`, `ID switch = 0`.
  - `nhomX_clip_10_bao.xml`: `F1 = 1.000` (`13.0/13` điểm), `kappa = 1.000`, `ID switch = 0`.

## 5. Hành động tiếp theo để chốt Round 2
- Đã hoàn tất [nhomX_clip_10_bao.xml](cvat_export/nhomX_clip_10_bao.xml), [team_gold_clip_01.xml](cvat_export/team_gold_clip_01.xml), [team_gold_clip_10.xml](cvat_export/team_gold_clip_10.xml) và đóng gói `submission/code/`.
- Khi Khanh re-export bộ XML mới và Kiên hoàn thiện `lab20_clip_01_kien_v1.xml`, `lab20_clip_10_kien_v1.xml`, chạy lại:
  - `.\.venv\Scripts\python.exe .\scripts\gold_compare.py --gold .\submission\cvat_export\team_gold_clip_10.xml --preds .\submission\cvat_export\lab20_clip_10_diep_v1.xml .\submission\cvat_export\nhomX_clip_10_bao.xml --qc-csv .\submission\qc2_sheet.csv --edge-cases-csv .\submission\edge_cases.csv`
