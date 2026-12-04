# Báo cáo tổng hợp Lab Ngày 20 — Xưởng nhãn video Road/SVM

## 1. Thông tin chung & Phân vai

- **Lớp / Bài học:** AI20K K5 · L2–L3 · Lab Ngày 20
- **Nhóm (4 thành viên):** **Bảo** *(Trưởng nhóm)* · **Kiên** · **Khanh** · **Điệp**
- **Ngày thực hiện:** 2026-12-04

| Thành viên | Vai Round 1 (Kickoff – Task 5) | Clip gán Round 1 | Vai Round 2 (Task 6 – Nộp bài) |
|---|---|---|---|
| **Bảo** *(Trưởng nhóm)* | Guideline Owner + Data Lead | `clip_09` (20 frame) | **Reviewer / QA** (`team-gold`, `qc2_sheet.csv`, `decision.md`, `QCD-25..27`) |
| **Kiên** | Annotator 1 | `clip_01`, `clip_10` (overlap) + `clip_02`, `clip_03`, `clip_04` (100 frame) | **Annotator** (sửa độc lập `clip_01`, `clip_10` theo v1) |
| **Khanh** | Annotator 2 | `clip_01`, `clip_10` (overlap) + `clip_05`, `clip_06`, `clip_07` (100 frame) | **Guideline Owner + Data Lead** (`guideline_v1`, `changelog`, IAA v1, `present.pdf`) |
| **Điệp** | Reviewer / QA | `clip_08` (20 frame) + kiểm chéo | **Annotator** (sửa độc lập `clip_01`, `clip_10` theo v1) |

---

## 2. Dữ liệu thu thập & Tiền xử lý

- **Video nguồn:**
  - *Ban ngày (`clip_01`..`clip_09`):* `SbNITwKd7l0.mp4` (*POV Driving in Cau Giay District, Hanoi*, kênh `Raw Hanoi Sounds`, `578.47 s`).
  - *Ban đêm (`clip_10`):* `bandem.mp4` (`1918×1078` -> resize rộng `1280 px`, `11.97 s`).
- **Quy trình tách frame bằng Python ([extract_frames.py](../scripts/extract_frames.py)):**
  - Trích xuất **10 clip** (`clip_01`..`clip_10`, gồm **2 overlap clip** `clip_01` ngày + `clip_10` đêm và **8 clip riêng**), mỗi clip dài `4.0 s` ở tốc độ `5 fps` -> **20 frame/clip**, tổng cộng **200 frame** (`1280 px` ngang).
  - Lưu ảnh JPG (`data/frames/clip_XX/frame_0001.jpg`..`frame_0020.jpg`), MP4 H.264 không tiếng (`data/clips/clip_XX.mp4`), lưới ảnh xem nhanh ([contact_sheet.jpg](../submission/contact_sheet.jpg)), bảng nguồn ([sources.csv](../submission/sources.csv)) và bảng phân bổ ([data/manifest.csv](../data/manifest.csv)).

---

## 3. Kết quả theo từng giai đoạn

### 3.1. Guideline v0 -> v1 (Task 1 & Task 5)
- **5 lớp cốt lõi được chọn (Road v2.0):** `lane`, `drivable`, `traffic_light`, `traffic_sign`, `crosswalk` (không gán xe cộ, người đi bộ).
- **Lý do chọn:** Phù hợp bối cảnh đường phố Cầu Giấy đông xe máy, nhiều ngã tư có đèn/biển báo và vạch qua đường hay bị che khuất.
- **Tóm tắt thay đổi `v0 -> v1` (xem chi tiết [changelog.md](../submission/changelog.md)):**
  - Số ca trong `edge_cases.csv`: `[FILL: >= 5]` ca
  - Số Google Form đã nộp: `[FILL: >= 3]` form (`cr_id`: `[FILL: CR-nhom-01, ...]`)
  - Kết quả Coach duyệt: `[FILL: X Approve / Y Need info / Z Reject]`

### 3.2. Đánh giá Pre-label (Task 2 — [prelabel_report.md](../submission/prelabel_report.md))

- **Model và clip thử nghiệm.** Mask2Former Swin-L Mapillary Vistas chạy trên 20 frame của `clip_08`. Kết quả dưới đây dựa trên 10 track đầu trong XML model.

| Accept | Edit | Delete | Missed | ID switch (trước sửa) |
|---|---|---|---|---|
| 0 (0%) | 8 (80%) | 2 (20%) | Ít nhất 3 | 1 ca liền frame đã xác nhận |

- **Ba ca bỏ sót.** Vùng vạch sang đường giữa mặt đường ở frame 6–10, cụm đèn xanh bên phải ở frame 0 và vạch trắng liền lệch trái ở frame 3 của `clip_08`.
- **Bản xuất CVAT.** 10 XML theo định dạng CVAT for video 1.1, gồm 200 frame và 334 track. `clip_01` có 14 track so với 33 track trong đầu ra của model. [Thư mục xuất CVAT](../submission/cvat_export)
- **Đề xuất cho Round 1.** Dùng Mask2Former để lấy hình học ban đầu cho năm lớp. Rà lại toàn bộ track, ưu tiên mép vùng xe chạy, vạch sang đường và vòng đời track đèn, biển.

### 3.3. Đồng thuận giữa các Annotator — IAA `v0 -> v1` (Task 4 & Task 6 — [iaa_report.md](../submission/iaa_report.md))

| Chỉ số (`clip_01` overlap) | `v0` (Kiên–Khanh) | `v1` (Điệp–Kiên) | Thay đổi |
|---|---|---|---|
| F1 (`IoU >= 0.5`) | `[FILL]` | `[FILL]` | `[FILL]` |
| Độ lệch polyline (px) | `[FILL]` | `[FILL]` | `[FILL]` |
| Cohen's kappa thuộc tính | `[FILL]` | `[FILL]` | `[FILL]` |
| ID switch | `[FILL]` | `[FILL]` | `[FILL]` |
| Flicker rate | `[FILL]` | `[FILL]` | `[FILL]` |

- **3 điểm đồng thuận thấp nhất ở v0:** `[FILL]`

### 3.4. QA mẫu & Quyết định lô (Task 6 — [qc2_sheet.csv](../submission/qc2_sheet.csv) & [decision.md](../submission/decision.md))
- **Số mẫu kiểm tra:** `[FILL: >= 60]` nhãn từ clip riêng + đối chiếu `team-gold.xml`.
- **Tổng hợp lỗi:** Lỗi nặng: `[FILL]` · Lỗi chính: `[FILL]` (`[FILL]%`) · Lỗi nhẹ: `[FILL]`.
- **Quyết định cuối cùng:** **`[FILL: Release / Hold / Rework]`** — Lý do: `[FILL]`.
- **Rủi ro còn lại:** `[FILL]`.

---

## 4. Bài học & Retro cuối buổi

1. **Chỉ số bất ngờ nhất với nhóm & lý do:** `[FILL]`
2. **Quy tắc đổi nhiều nhất giữa `v0` và `v1`:** `[FILL]`
3. **Nếu có thêm 1 giờ, nhóm sẽ cải thiện gì:** `[FILL]`
