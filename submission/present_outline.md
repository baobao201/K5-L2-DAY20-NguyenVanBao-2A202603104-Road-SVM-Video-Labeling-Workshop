# Khuôn Present 5 Slide (4 phút trình bày + 1 phút Q&A)

> **Quy tắc:** Mỗi slide chỉ giữ vài dòng ngắn + 1 bảng hoặc biểu đồ nhỏ. Mọi kết luận bắt buộc kèm số liệu thật. Xuất ra `present.pdf` trước khi nộp. Ảnh đưa lên slide đã làm mờ biển số xe và mặt người (`QCD-26`).

---

## Slide 1 — Dữ liệu & Pre-label *(Phụ trách: Điệp)*
- **Bộ dữ liệu (10 clip × 20 frame = 200 frame @ 5 fps, rộng `1280 px`):** 9 clip ban ngày Cầu Giấy từ `SbNITwKd7l0.mp4` (`Standard YouTube License` — đang bị cờ `QCD-25`) + 1 clip ban đêm `bandem.mp4` (`clip_10`, overlap 2 — chờ bổ sung chủ sở hữu/giấy phép). Chưa có clip tự quay/CC được xác nhận; các đoạn rung/mờ và đầu-đuôi video gốc đã được loại khi cắt bằng `extract_frames.py`.
- **Model pre-label:** `Mask2Former Swin-L Mapillary Vistas` (353 track thô / 10 clip → 334 thẻ XML / 332 track active xuất CVAT).

| Phép đo pre-label | Accept | Edit | Delete | Missed | ID switch trước sửa |
|---|---:|---:|---:|---:|---:|
| Pilot `clip_08` (10 track đầu) | `0` (`0.0%`) | `8` (`80.0%`) | `2` (`20.0%`) | `>= 3` | `1` (`#50→#57` f7→f8) |
| Review `clip_01` (10 track đầu / 12 active) | `0` (`0.0%`) | `7` (`70.0%` / `58.3%`) | `3` (`30.0%` / `41.7%`) | `0` | `0` |
| Review đêm `clip_10` (10 đầu / 71 track) | `1` (`10.0%`) / `3` (`4.2%`) | `6` (`60.0%`) / `36` (`50.7%`) | `3` (`30.0%`) / `32` (`45.1%`) | `3` (`crosswalk` + 2 đèn xanh) | `1` / **`25`** |

- **3 điểm model bỏ sót tiêu biểu (`clip_08`):** `crosswalk` giữa đường (`f6–f10`), `traffic_light` xanh phải (`f0`), `lane` trắng liền lệch trái (`f3`). Cảnh đêm `clip_10` sót thêm 2 cụm đèn xanh suốt 20 frame (`#12`, `#13`) và 1 `crosswalk` (`#11`).

---

## Slide 2 — Quy trình & Phân vai *(Phụ trách: Kiên)*
- **Vòng đời thực hiện:** Thu thập 200 frame → Guideline v0 → Pre-label Mask2Former (10 clip) → Round 1 độc lập → IAA v0 → Triage 9 ca + 4 Form CR → Guideline v1 → Round 2 (đổi vai) + QA 72 nhãn & QCD-25..27 → Quyết định `Rework`.

| Thành viên | Round 1 (Kickoff – Task 5) | Round 2 (Task 6 – Nộp bài, đổi vai) |
|---|---|---|
| **Bảo** *(Trưởng nhóm)* | Guideline Owner + Data Lead (`clip_09`, cắt 10 clip, `guideline_v0`) | Reviewer / QA (`team-gold`, nộp 4 Form CR, chốt `decision.md`) |
| **Kiên** | Annotator 1 (chạy pre-label 10 clip + `clip_01`, `clip_10`, `clip_02..04`) | Annotator (sửa độc lập `clip_01`, `clip_10` theo v1) |
| **Khanh** | Annotator 2 (`clip_01`, `clip_10`, `clip_05..07`) | Guideline Owner + Data Lead (`guideline_v1`, `changelog`, `present.pdf`) |
| **Điệp** | Reviewer / QA (`clip_08`, `prelabel_report.md`, `edge_cases.csv`, chấm 72 mẫu `qc2_sheet.csv`) | Annotator (hoàn thành sửa tay `lab20_clip_01_diep_v1.xml` & `lab20_clip_10_diep_v1.xml`) |

---

## Slide 3 — Đồng thuận `v0 -> v1` trên 2 Overlap Clip *(Phụ trách: Khanh)*
- **Công cụ:** `iaa_video.py` (Hungarian `IoU >= 0.5`) trên **40 frame** (`clip_01` ngày + `clip_10` đêm).

| Chỉ số | `clip_01` `v0` (thô vs Điệp) | `clip_01` `v1` (CVAT vs Điệp) | `clip_10` đêm (CVAT vs Điệp) | Gộp 2 overlap clip (micro) |
|---|---:|---:|---:|---:|
| **F1 (`IoU >= 0.5`)** | `0.474` | `0.740` (`+0.266`) | `0.354` | `0.387 → 0.457` (`+0.070`) |
| — `drivable` / `crosswalk` | `1.000` / `0.100` | `1.000` / `1.000` | `1.000` / `0.182` | Hình học `drivable` luôn `1.000` |
| — `traffic_light` / `traffic_sign` | N/A / `0.460` | N/A / `0.574` | `0.164` / `0.415` | Thấp nhất ở đèn đêm & biển nhỏ |
| **Độ lệch polyline (px)** | `N/A` (`lane F1=0`) | `N/A` (`lane F1=0`) | `N/A` (không có `lane`) | Cần chốt ngưỡng vạch mờ `CR-nhom-04` |
| **Cohen's kappa (từng thuộc tính)** | `0.000` (`n=23`) | `0.000` (`n=27`) | `0.000` (`color n=15`, `group n=50`) | Pre-label giữ 100% giá trị mặc định |
| **ID switch / Flicker** | `0` / `0` | `0` / `0` | `0` (25 ID switch trước sửa) / `0` | Ổn định sau sửa tay |

---

## Slide 4 — Edge Case tiêu biểu & Duyệt Form *(Phụ trách: Điệp)*
- **Tổng hợp:** `9` ca có bằng chứng trong `edge_cases.csv` (`EC-01..EC-09`: 1 loại A, 6 loại B, 1 loại C, 1 loại D); đã soạn `4` Form đề xuất (`CR-nhom-01..04`); trạng thái Coach hiện tại: **chờ xác nhận duyệt (`Pending`)** — cần ≥ 1 `Approve` trước khi chốt chính thức `v1`.
- **Case 1 (`CR-nhom-01`, `clip_02 & clip_03 f01–f20`):** Bất đồng `drivable` khoét quanh xe & tràn làn ngược chiều → Đề xuất: vẽ 1 polygon trùm xuyên xe cùng chiều, dừng cứng tại dải phân cách/vạch đôi vàng *(Ảnh bằng chứng đã làm mờ toàn bộ biển số xe theo `QCD-26`: `submission/evidence/case1_clip02_clip03_blurred.jpg`)*.
- **Case 2 (`CR-nhom-02`, `clip_01 f01–f10 & clip_08 f01–f05`):** Bất đồng gộp cụm 2 biển chung cột & đoán `group` biển quay lưng → Đề xuất: tách từng box `>= 12 px` riêng và không gán biển `back-facing` *(Ảnh bằng chứng đã làm mờ: `submission/evidence/case2_clip01_clip08_blurred.jpg`)*.

---

## Slide 5 — Quyết định lô & Bài học *(Phụ trách: Bảo)*
- **QA mẫu (`qc2_sheet.csv`):** `72` nhãn kiểm (`≥ 60`) · Lỗi nặng nhãn: `0` · Lỗi chính: **`12.50%`** (`9/72`: `4 QCV-21`, `4 QCV-22`, `1 QCV-24` ở `clip_06..08`) · Lỗi nhẹ: `4` (`QCV-23`) · Lỗi dữ liệu QCD: **`1 nặng (QCD-25)`**, `QCD-26 PASS`, `QCD-27 PASS`.
- **Quyết định:** **`Rework`** — Vi phạm ngưỡng `>= 1` lỗi nặng (`QCD-25`), tỉ lệ lỗi chính `12.50% > 5%`, còn `7` ca biên B/C chờ Coach duyệt và chưa có bản sửa tay độc lập của annotator thứ 2 + `team-gold.xml`.
- **1 bài học cốt lõi:** Trên cảnh đêm Việt Nam (`clip_10`), pre-label tạo tới **71 track / 25 ID switch** và giữ mặc định `100%` thuộc tính `traffic_sign.group=indication` (`kappa = 0.000`) dù `drivable F1 = 1.000` — chứng minh F1 hình học không đủ, bắt buộc review thủ công + kiểm đủ `QCD-25..27` trước khi Release.
