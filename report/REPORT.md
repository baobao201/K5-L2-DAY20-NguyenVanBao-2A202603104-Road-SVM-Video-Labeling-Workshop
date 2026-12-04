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
  - Số ca trong `edge_cases.csv`: `9` ca (`EC-01..EC-09`: 1 loại A, 6 loại B, 1 loại C, 1 loại D)
  - Số Google Form đã soạn/nộp: `4` form (`cr_id`: `CR-nhom-01`, `CR-nhom-02`, `CR-nhom-03`, `CR-nhom-04`)
  - Kết quả Coach duyệt: `Đang chờ Coach cập nhật trạng thái (4 Pending — chưa chốt Release)`

### 3.2. Đánh giá Pre-label (Task 2 — [prelabel_report.md](../submission/prelabel_report.md))

- **Model và clip thử nghiệm.** Mask2Former Swin-L Mapillary Vistas chạy trên 20 frame của `clip_08`. Kết quả dưới đây dựa trên 10 track đầu trong XML model.

| Accept | Edit | Delete | Missed | ID switch (trước sửa) |
|---|---|---|---|---|
| 0 (0%) | 8 (80%) | 2 (20%) | Ít nhất 3 | 1 ca liền frame đã xác nhận |

- **Ba ca bỏ sót.** Vùng vạch sang đường giữa mặt đường ở frame 6–10, cụm đèn xanh bên phải ở frame 0 và vạch trắng liền lệch trái ở frame 3 của `clip_08`.
- **Bản xuất CVAT.** 10 XML theo định dạng CVAT for video 1.1, gồm 200 frame và 334 track. `clip_01` có 14 track so với 33 track trong đầu ra của model. [Thư mục xuất CVAT](../submission/cvat_export)
- **Đề xuất cho Round 1.** Dùng Mask2Former để lấy hình học ban đầu cho năm lớp. Rà lại toàn bộ track, ưu tiên mép vùng xe chạy, vạch sang đường và vòng đời track đèn, biển.

### 3.3. Đồng thuận giữa các Annotator — IAA `v0 -> v1` (Task 4 & Task 6 — [iaa_report.md](../submission/iaa_report.md))

| Chỉ số (2 overlap clip: `clip_01` ngày + `clip_10` đêm) | `clip_01` `v0` (thô vs Điệp) | `clip_01` `v1` (CVAT vs Điệp) | `clip_10` đêm (CVAT vs Điệp) | Gộp 2 clip (micro) |
|---|---|---|---|---|
| F1 (`IoU >= 0.5`) | `0.474` | `0.740` (`+0.266`) | `0.354` | `0.387 → 0.457` (`+0.070`) |
| Độ lệch polyline (px) | `N/A` (`lane F1=0`) | `N/A` (`lane F1=0`) | `N/A` (không có `lane`) | — |
| Cohen's kappa theo thuộc tính | `0.000` (`n=23`) | `0.000` (`n=27`) | `0.000` (`color n=15`, `group n=50`) | `0.000` |
| ID switch (cặp đối chiếu) | `0` | `0` | `0` *(25 ID switch trước sửa)* | `0` |
| Flicker rate | `0` (`0.000`/bước) | `0` (`0.000`/bước) | `0` (`0.000`/bước) | `0` |

- **3 điểm đồng thuận thấp nhất:** (1) `lane` ở `clip_01` (`F1 = 0.000`) & `traffic_light` ban đêm ở `clip_10` (`F1 = 0.164`); (2) thuộc tính `traffic_sign.group` & `traffic_light.color` (`kappa = 0.000`) do bản pre-label giữ 100% giá trị mặc định; (3) `crosswalk` đêm (`F1 = 0.182`) và `traffic_sign` (`F1 = 0.574` ngày / `0.415` đêm) do khác biệt ngưỡng biển nhỏ/quay lưng.

### 3.4. QA mẫu & Quyết định lô (Task 6 — [qc2_sheet.csv](../submission/qc2_sheet.csv) & [decision.md](../submission/decision.md))
- **Số mẫu kiểm tra:** `72` nhãn (`8` mẫu/clip trên `clip_02..clip_09` + 8 mẫu trên bản sửa tay `lab20_clip_10_diep_v1.xml`, `reviewer = Diep`) + 3 dòng kiểm dữ liệu `QCD-25..27`.
- **Tổng hợp lỗi:** Lỗi nặng nhãn: `0` · Lỗi chính: `9` (`12.50%`, gồm `4 QCV-21`, `4 QCV-22`, `1 QCV-24` ở `clip_06..08`) · Lỗi nhẹ: `4` (`QCV-23`) · Dữ liệu QCD: `1 lỗi nặng (QCD-25)`, `QCD-26 PASS` (đã làm mờ biển số), `QCD-27 PASS`.
- **Quyết định cuối cùng:** **`Rework`** — Lý do: có 1 lỗi nặng `QCD-25`, tỉ lệ lỗi chính `12.50%` vượt ngưỡng `5%`, còn `7` ca biên B/C trong `edge_cases.csv` chờ Coach duyệt và thiếu XML sửa tay của annotator thứ 2 + `team-gold.xml`.
- **Rủi ro còn lại:** Các clip riêng (`clip_02..09`) còn ở trạng thái pre-label chưa rà hết thuộc tính `traffic_sign.group` (`607/607` mặc định `indication`); chưa thay 9 clip `Standard YouTube License` và điền nguồn thật cho `clip_10`; chưa phủ cảnh hẻm nhỏ hoặc trời mưa.

---

## 4. Bài học & Retro cuối buổi

1. **Chỉ số bất ngờ nhất với nhóm & lý do:** `Cohen's kappa = 0.000` (cả `traffic_sign.group` và `traffic_light.color`) dù `drivable` đạt `F1 = 1.000`, và trên cảnh đêm `clip_10` model tạo tới **71 track / 25 ID switch** (phải xóa 45.1% và sửa 50.7%) — cho thấy F1 hình học không phản ánh đúng chất lượng thuộc tính và tracking theo thời gian.
2. **Quy tắc đổi nhiều nhất giữa `v0` và `v1`:** Quy tắc phạm vi vùng `drivable` (`CR-nhom-01`: trùm xuyên xe cùng chiều, dừng cứng tại dải phân cách/vạch đôi vàng), quy tắc tách cụm biển + loại biển quay lưng (`CR-nhom-02`), và quy tắc đèn đêm không ôm quầng sáng `bloom` / bộ đếm giây (`CR-nhom-03`).
3. **Nếu thu thập lại dữ liệu, nhóm sẽ thay đổi gì (nguồn, loại cảnh, cách chọn overlap clip):** (a) **Nguồn:** Mỗi thành viên tự quay hoặc xin camera hành trình có xác nhận đồng ý đủ **10 video khác nhau** (hoặc lọc đúng YouTube Creative Commons CC BY) để đạt `QCD-25 PASS` ngay từ Task 0 thay vì cắt 9 clip từ 1 video `Standard YouTube License`; (b) **Loại cảnh:** Bổ sung ít nhất 2 clip **hẻm nhỏ/không vạch** và 1 clip trời mưa/mặt đường ướt cho đủ 4 loại cảnh bắt buộc; (c) **Overlap clip:** Giữ chiến lược chọn 2 clip tương phản (1 giao lộ ban ngày có vạch mờ/biển chồng + 1 giao lộ ban đêm lóa đèn), nhưng cắt sớm để cả 2 annotator hoàn thành độc lập trước khi đo IAA.
