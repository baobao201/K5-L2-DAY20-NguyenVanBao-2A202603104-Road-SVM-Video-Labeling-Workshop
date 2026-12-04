# Báo cáo tổng hợp Lab Ngày 20 — Xưởng nhãn video Road/SVM

## 1. Thông tin chung & Phân vai

- **Lớp / Bài học:** AI20K K5 · L2–L3 · Lab Ngày 20
- **Nhóm (4 thành viên):** **Bảo** *(Trưởng nhóm)* · **Kiên** · **Khanh** · **Điệp**
- **Ngày thực hiện:** 2026-12-04

| Thành viên | Vai Round 1 (Kickoff – Task 5) | Clip gán Round 1 | Vai Round 2 (Task 6 – Nộp bài) |
|---|---|---|---|
| **Bảo** *(Trưởng nhóm)* | Guideline Owner + Data Lead | `clip_09` (20 frame) | **Reviewer / QA** (`nhomX_clip_10_bao.xml`, `lab20_clip_09_bao.xml`, `clip_02..08_clean.xml`, `team_gold_clip_01/10.xml`, `qc2_sheet.csv`, `decision.md`, `package_drive.py`, `QCD-25..27`) |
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
  - Số ca trong `edge_cases.csv`: `9` ca (`EC-01..EC-09`: 1 loại A, 6 loại B, 1 loại C, 1 loại D)
  - Số Google Form đã soạn/nộp: `4` form (`cr_id`: `CR-nhom-01`, `CR-nhom-02`, `CR-nhom-03`, `CR-nhom-04`)
  - Kết quả Coach duyệt: `Đang chờ Coach cập nhật trạng thái (4 Pending — chưa chốt Release)`

### 3.2. Đánh giá Pre-label (Task 2 — [prelabel_report.md](../submission/prelabel_report.md))

- **Model và clip thử nghiệm.** Mask2Former Swin-L Mapillary Vistas chạy trên 20 frame của `clip_08`. Kết quả dưới đây dựa trên 10 track đầu trong XML model.

| Accept | Edit | Delete | Missed | ID switch (trước sửa) |
|---|---|---|---|---|
| 0 (0%) | 8 (80%) | 2 (20%) | Ít nhất 3 | 1 ca liền frame đã xác nhận |

- **Ba ca bỏ sót.** Vùng vạch sang đường giữa mặt đường ở frame 6–10, cụm đèn xanh bên phải ở frame 0 và vạch trắng liền lệch trái ở frame 3 của `clip_08`.
- **Bản xuất CVAT.** Đầy đủ 10 XML pre-label (`prelabel_clip_01..10.xml`, 200 frame), các bản sửa tay (`lab20_clip_01_diep_v1.xml`, `lab20_clip_10_diep_v1.xml`, `nhomX_clip_10_bao.xml`, `lab20_clip_09_bao.xml`), 7 bản sửa sạch lỗi tracking (`lab20_clip_02..08_clean.xml`) và `team_gold_clip_01.xml`, `team_gold_clip_10.xml` trong [Thư mục xuất CVAT](../submission/cvat_export) (`100%` file sạch đạt `0` lỗi `QCV-21/22/24`).
- **Đối chiếu sửa tay trên `clip_10` & `clip_09`:** `clip_10` Điệp (`4.2%` accept, `50.7%` edit, `45.1%` delete, `3` missed, `25` ID switch); `clip_10` Bảo (`0.0%` accept, `53.5%` edit, `46.5%` delete, `4` missed, `26` ID switch); `clip_09` Bảo (`2` accept `13.3%`, `6` edit `40.0%`, `7` delete `46.7%`, `0` missed, `3` ID switch).
- **Đề xuất cho Round 1.** Dùng Mask2Former để lấy hình học ban đầu cho năm lớp. Rà lại toàn bộ track, ưu tiên mép vùng xe chạy, vạch sang đường và vòng đời track đèn, biển.

### 3.3. Đồng thuận giữa các Annotator — IAA `v0 -> v1` (Task 4 & Task 6 — [iaa_report.md](../submission/iaa_report.md))

| Chỉ số (Khanh vs Điệp trên 2 overlap clip) | `clip_01` `v0` | `clip_01` `v1` | `clip_10` `v0` | `clip_10` `v1` | Gộp 2 clip (`v0 -> v1`) |
|---|---|---|---|---|---|
| F1 (`IoU >= 0.5`) | `0.455` | **`0.903`** (`+0.448`) | `0.249` | **`0.859`** (`+0.610`) | Micro **`0.309 → 0.870`** (`+0.561`) |
| Độ lệch polyline (px) | `N/A` (`lane F1=0`) | `N/A` *(bỏ `< 20%`)* | `N/A` *(không có `lane`)* | `N/A` *(không có `lane`)* | Macro `0.352 → 0.881` |
| Cohen's kappa theo thuộc tính | `1.000` (`n=8`) | `1.000` (`n=25`) | `0.647` (`đèn 0.379`) | **`0.805`** (`đèn 1.000`) | **`0.715 → 0.834`** (`biển 0.124` đêm) |
| ID switch (cặp đối chiếu) | `0` | `0` | `1` *(25 nội bộ pre-label)* | **`0`** | **`1 → 0`** |
| Flicker rate | `0` (`0.000`/bước) | `0` (`0.000`/bước) | `0` (`0.000`/bước) | `0` (`0.000`/bước) | `0` |

- **3 điểm đồng thuận thấp nhất:** (1) `crosswalk` (`0.350/0.077` → `1.000/0.875`) do `v0` cắt ngắn vùng bị xe che; (2) `traffic_sign` (`0.232/0.111` → `0.781/0.877`) & `kappa traffic_sign.group = 0.124` ở `clip_10` `v1` do bất đồng biển cấm đỗ `#9/#14` ban đêm; (3) `traffic_light` đêm (`F1 0.216`, `kappa 0.379` → `0.809`, `1.000`) do quầng `bloom` và hộp đếm giây.
- **Đối chiếu thêm trên `clip_10` với [nhomX_clip_10_bao.xml](../submission/cvat_export/nhomX_clip_10_bao.xml) & `team_gold_clip_10.xml`:** cặp Điệp vs Bảo đạt `F1 = 0.683`, `kappa = 0.508` (`traffic_light.color = 0.164`, `traffic_sign.group = 0.211`), `0 ID switch`, `0 flicker` (`gold_compare.py` vs `team_gold_clip_10.xml`: Điệp `0.683` [`6.8/13`], Bảo `1.000` [`13.0/13`]). *(Lưu ý: 7 XML của Khanh ở `33a3c5a` đã gỡ tạm ở `5e7eb14` để export lại).*

### 3.4. QA mẫu & Quyết định lô (Task 6 — [qc2_sheet.csv](../submission/qc2_sheet.csv) & [decision.md](../submission/decision.md))
- **Số mẫu kiểm tra:** `80` nhãn (`72` mẫu `clip_02..10` của Điệp + `8` mẫu `S73..S80` trên `nhomX_clip_10_bao.xml` của Bảo, đã tái kiểm sau khi chạy [clean_tracks.py](../scripts/clean_tracks.py) & `lab20_clip_09_bao.xml`) + 3 dòng kiểm dữ liệu `QCD-25..27`.
- **Tổng hợp lỗi sau xử lý Round 2:** Lỗi nặng nhãn: `0` · Lỗi chính: **`0.00%`** (`0/80`, đã xử lý dứt điểm toàn bộ `9` lỗi `QCV-21/22/24` ở `clip_06..08`) · Lỗi nhẹ: `3` (`QCV-23`) · Dữ liệu QCD: `1 lỗi nặng (QCD-25)`, `QCD-26 PASS` (đã làm mờ biển số), `QCD-27 PASS`.
- **Quyết định cuối cùng:** **`Rework`** — Lý do: chất lượng nhãn đã đạt ngưỡng (`0.00% <= 5%` lỗi chính), nhưng vẫn giữ `Rework` theo đúng quy tắc vì còn `1` lỗi nặng dữ liệu `QCD-25` và `7` ca biên B/C trong `edge_cases.csv` chờ Coach duyệt.
- **Rủi ro còn lại:** Đã hoàn tất sạch `QCV-21/22/24` trên toàn bộ 10 clip và đóng gói thư mục nộp Drive (`drive_upload/` qua [package_drive.py](../scripts/package_drive.py)); chỉ còn thiếu video nguồn hợp lệ thay thế `Standard YouTube License` cho `QCD-25`, xác nhận Coach duyệt `CR-nhom-01..04`, và cảnh trời mưa/hẻm nhỏ.

---

## 4. Bài học & Retro cuối buổi

1. **Chỉ số bất ngờ nhất với nhóm & lý do:** Trên pre-label, `Cohen's kappa = 0.000` (cả `traffic_sign.group` và `traffic_light.color`) dù `drivable` đạt `F1 = 1.000`, và ở cảnh đêm `clip_10` model tạo tới **71 track / 25 ID switch** (phải xóa 45.1% và sửa 50.7%). Khi gán nhãn người thật độc lập (`Khanh vs Điệp`), chuẩn hóa `v0 -> v1` nâng `F1 micro` từ `0.309 -> 0.870` và `kappa` gộp từ `0.715 -> 0.834`, nhưng vẫn làm lộ điểm bất đồng `traffic_sign.group kappa = 0.124` trên `clip_10` — cho thấy F1 hình học không phản ánh hết chất lượng thuộc tính và tracking theo thời gian.
2. **Quy tắc đổi nhiều nhất giữa `v0` và `v1`:** Quy tắc phạm vi vùng `drivable` (`CR-nhom-01`: trùm xuyên xe cùng chiều, dừng cứng tại dải phân cách/vạch đôi vàng), quy tắc tách cụm biển + loại biển quay lưng (`CR-nhom-02`), và quy tắc đèn đêm không ôm quầng sáng `bloom` / bộ đếm giây (`CR-nhom-03`).
3. **Nếu thu thập lại dữ liệu, nhóm sẽ thay đổi gì (nguồn, loại cảnh, cách chọn overlap clip):** (a) **Nguồn:** Mỗi thành viên tự quay hoặc xin camera hành trình có xác nhận đồng ý đủ **10 video khác nhau** (hoặc lọc đúng YouTube Creative Commons CC BY) để đạt `QCD-25 PASS` ngay từ Task 0 thay vì cắt 9 clip từ 1 video `Standard YouTube License`; (b) **Loại cảnh:** Bổ sung ít nhất 2 clip **hẻm nhỏ/không vạch** và 1 clip trời mưa/mặt đường ướt cho đủ 4 loại cảnh bắt buộc; (c) **Overlap clip:** Giữ chiến lược chọn 2 clip tương phản (1 giao lộ ban ngày có vạch mờ/biển chồng + 1 giao lộ ban đêm lóa đèn), nhưng cắt sớm để cả 2 annotator hoàn thành độc lập trước khi đo IAA.
