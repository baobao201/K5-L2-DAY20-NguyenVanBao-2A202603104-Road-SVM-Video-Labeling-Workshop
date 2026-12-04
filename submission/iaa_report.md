# Báo cáo đồng thuận giữa các Annotator (IAA v0 -> v1)

**Hai overlap clip (40 frame @ 5 fps, `1280 px` ngang):**
- **Overlap 1 (ban ngày — giao lộ rộng, crosswalk mờ, cụm 2 biển chung cột):** `clip_01` (`20` frame)
  - Mốc `v0` (pre-label thô vs Điệp sửa tay): `submission/prelabels/clip_01.xml` vs `submission/cvat_export/lab20_clip_01_diep_v1.xml`
  - Mốc đối chiếu `v1` (CVAT lọc track vs Điệp sửa tay): `submission/cvat_export/prelabel_clip_01.xml` vs `submission/cvat_export/lab20_clip_01_diep_v1.xml`
- **Overlap 2 (ban đêm — giao lộ đèn xanh lóa bloom, đèn đỏ khuất cây, xe đông):** `clip_10` (`20` frame)
  - Mốc đo hiện có (pre-label trên CVAT vs Điệp sửa tay): `submission/cvat_export/prelabel_clip_10.xml` vs `submission/cvat_export/lab20_clip_10_diep_v1.xml` *(chưa có bản sửa tay độc lập của annotator thứ 2 để đo cặp người–người `v1`)*
- **Công cụ đo:** `python .\scripts\iaa_video.py` (khớp Hungarian ở `IoU >= 0.5`)

---

## 1. Bảng đồng thuận Overlap 1 — `clip_01` (ban ngày · `v0 -> v1`)

| Chỉ số | Ngưỡng tham chiếu | `v0` (pre-label thô vs Điệp) | `v1` (CVAT lọc track vs Điệp) | Thay đổi (`v0 -> v1`) | Ý nghĩa thực tế |
|---|---|---|---|---|---|
| **F1 tổng thể** (`IoU >= 0.5`) | `>= 0.85` đạt tốt | `0.474` (`P=0.652`, `R=0.372`, `TP=45/121,69`) | `0.740` (`P=0.971`, `R=0.598`, `TP=67/112,69`) | **`+0.266`** | Tăng mạnh sau khi lọc bỏ track nhiễu từ pre-label, chưa đạt `0.85` do khác biệt `lane` & `traffic_sign` nhỏ |
| — F1 lớp `lane` | — | `0.000` | `0.000` | `0.000` | Pre-label có 2 track `lane` mờ giao lộ; bản Điệp bỏ qua theo ngưỡng vạch mờ (`CR-nhom-04`) |
| — F1 lớp `drivable` | — | `1.000` (`P=1.000`, `R=1.000`) | `1.000` (`P=1.000`, `R=1.000`) | `0.000` | Đồng thuận tuyệt đối trên mặt đường giao lộ |
| — F1 lớp `traffic_light` | — | *(không có trong `clip_01`)* | *(không có trong `clip_01`)* | — | Giao lộ `clip_01` không có đèn tín hiệu |
| — F1 lớp `traffic_sign` | — | `0.460` (`P=0.793`, `R=0.324`) | `0.574` (`P=0.931`, `R=0.415`) | **`+0.114`** | Precision cao (`0.931`) nhưng Recall thấp (`0.415`) do khác biệt ngưỡng biển nhỏ/quay lưng (`CR-nhom-02`) |
| — F1 lớp `crosswalk` | — | `0.100` (`P=0.100`, `R=0.100`) | `1.000` (`P=1.000`, `R=1.000`) | **`+0.900`** | Cải thiện lớn nhất khi gom chuẩn 1 polygon `crosswalk` xuyên suốt 20 frame |
| **Độ lệch polyline (px)** | `<= 5 px` (chuẩn Day 11) | `N/A` *(không có cặp `lane` khớp)* | `N/A` *(không có cặp `lane` khớp)* | — | Cần thống nhất ngưỡng gán vạch mờ qua `CR-nhom-04` |
| **Cohen's kappa thuộc tính** (`traffic_sign.group`) | `>= 0.8` tốt; `< 0.6` cần sửa luật | `0.000` (`n=23`) | `0.000` (`n=27`) | `0.000` | Bản `prelabel_clip_01.xml` giữ 100% mặc định `indication`, trong khi Điệp sửa biển cấm đỗ `#2` sang `prohibition` |
| **ID switch** (đổi cặp giữa 2 bản) | Càng thấp càng tốt | `0` | `0` | `0` | Ổn định ID trên các đối tượng đã khớp |
| **Flicker rate** (đổi thuộc tính giả) | Mục tiêu = `0` | `0` (`0.000`/bước) | `0` (`0.000`/bước) | `0` | Không phát sinh flicker ở cả hai bản |

---

## 2. Bảng đồng thuận Overlap 2 — `clip_10` (ban đêm · `prelabel_clip_10.xml` vs `lab20_clip_10_diep_v1.xml`)

| Chỉ số | Ngưỡng tham chiếu | Kết quả `clip_10` (pre-label vs Điệp sửa tay) | Ý nghĩa thực tế |
|---|---|---|---|
| **F1 tổng thể** (`IoU >= 0.5`) | `>= 0.85` đạt tốt | `0.354` (`P=0.391`, `R=0.324`, `TP=88/272,225`) | Thấp hơn rõ rệt so với cảnh ban ngày do pre-label sinh 71 track phân mảnh (Điệp rút về 17 track sạch) |
| — F1 lớp `drivable` | — | `1.000` (`P=1.000`, `R=1.000`) | Vùng mặt đường chính khớp tốt |
| — F1 lớp `crosswalk` | — | `0.182` (`P=0.188`, `R=0.176`) | Pre-label cắt vỡ thành 5 mảnh và bỏ sót 1 vùng vạch cuối clip |
| — F1 lớp `traffic_light` | — | `0.164` (`P=0.153`, `R=0.176`) | Thấp nhất: pre-label bị quầng sáng đêm (`bloom`) và bỏ sót 2 cụm đèn xanh chính suốt 20 frame (`#12`, `#13`) |
| — F1 lớp `traffic_sign` | — | `0.415` (`P=0.549`, `R=0.333`) | Pre-label nhận nhầm nhiều biển nhỏ/biển quảng cáo sáng đèn đêm |
| **Độ lệch polyline (px)** | `<= 5 px` | `N/A` *(giao lộ đêm không có `lane`)* | — |
| **Cohen's kappa theo từng thuộc tính** | `>= 0.8` tốt; `< 0.6` cần sửa luật | `traffic_light.color`: **`0.000`** (`n=15`)<br>`traffic_sign.group`: **`0.000`** (`n=50`)<br>*(gộp toàn cục: `0.734` do hai tập nhãn khác tên)* | Bản pre-label để 100% `traffic_sign.group=indication` và `traffic_light.color=unknown` trên các cặp khớp, trong khi Điệp sửa sang `prohibition` và `green` |
| **ID switch** (đổi cặp giữa 2 bản) | Càng thấp càng tốt | `0` *(nhưng pre-label có **25 ID switch** nội bộ trước sửa)* | Bản sửa tay của Điệp gom sạch 71 track vỡ về 17 track ổn định |
| **Flicker rate** | Mục tiêu = `0` | `0` (`0.000`/bước) | Không có flicker thuộc tính |

### Tổng hợp gộp 2 overlap clip (`clip_01` ngày + `clip_10` đêm, 40 frame)
- **Micro-F1 (2 overlap clip):** `0.387` (`TP=133/393,294`) → **`0.457`** (`TP=155/384,294`, tăng `+0.070`).
- **Macro-F1 (trung bình 2 clip):** `0.414` → **`0.547`** (tăng `+0.133`).
- **Kappa theo thuộc tính:** `0.000` trên cả `traffic_sign.group` và `traffic_light.color` do file đối chiếu chưa được annotator thứ 2 sửa thuộc tính thủ công.

---

## 3. Ba chỗ đồng thuận thấp nhất (đầu vào Task 5 Triage)

1. **Lớp `lane` ở `clip_01` (`F1 = 0.000`) & `traffic_light` ban đêm ở `clip_10` (`F1 = 0.164`):** Giao lộ rộng có vạch mờ (`clip_01 f01–f20`) và đèn ban đêm bị quầng `bloom` / khuất cây (`clip_10 f01–f20`) gây chênh lệch lớn nhất → lập `CR-nhom-03` & `CR-nhom-04`.
2. **Thuộc tính `traffic_sign.group` (`kappa = 0.000`, `n = 27` ở `clip_01` & `n = 50` ở `clip_10`) và `traffic_light.color` (`kappa = 0.000`, `n = 15` ở `clip_10`):** File pre-label giữ nguyên giá trị mặc định (`indication`/`unknown`), bắt buộc rà thủ công toàn bộ thuộc tính theo QCVN 41 → lập `CR-nhom-02` & `CR-nhom-03`.
3. **Lớp `crosswalk` ban đêm (`F1 = 0.182` ở `clip_10`) và `traffic_sign` (`F1 = 0.574` ở `clip_01`, `0.415` ở `clip_10`):** Khác biệt về ngưỡng kích thước tối thiểu `>= 12 px`, tách cụm biển và nối polygon qua xe che → lập `CR-nhom-02` & `CR-nhom-04`.

---

## 4. Nhận xét cải thiện & Hành động tiếp theo

- Hai bản sửa tay độc lập của Điệp (`lab20_clip_01_diep_v1.xml` và `lab20_clip_10_diep_v1.xml`) đã hoàn tất cho **cả 2 overlap clip** với **0 lỗi chính (`QCV-21/22/24`)**, `0 ID switch` và `0 flicker`.
- Tuy nhiên nhóm vẫn **thiếu bản sửa tay độc lập của annotator thứ 2 (Kiên/Khanh)** cho `clip_01` và `clip_10` cũng như file `team-gold.xml` của Bảo, nên chưa đo được IAA người–người thực sự và điểm F1 so với `team-gold` → khớp với quyết định **`Rework`** tại [decision.md](decision.md).
- Khi Kiên/Khanh xuất `lab20_clip_01_kien_v1.xml` và `lab20_clip_10_kien_v1.xml`, chạy lại:
  - `python .\scripts\iaa_video.py --a .\submission\cvat_export\lab20_clip_01_kien_v1.xml --b .\submission\cvat_export\lab20_clip_01_diep_v1.xml`
  - `python .\scripts\iaa_video.py --a .\submission\cvat_export\lab20_clip_10_kien_v1.xml --b .\submission\cvat_export\lab20_clip_10_diep_v1.xml`
