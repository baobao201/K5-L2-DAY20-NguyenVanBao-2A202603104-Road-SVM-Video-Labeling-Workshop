# Quản lý nhóm & Phân công Lab Ngày 20: Xưởng nhãn video Road/SVM

## 1. Tổng quan nhóm & Gói dữ liệu (10 video -> ~200 frame)

- **Thành viên (4 người):** **Bảo** (Trưởng nhóm), **Kiên**, **Khanh**, **Điệp**
- **Cấu trúc dữ liệu:** 10 clip (`clip_01` .. `clip_10`), trung bình **20 frame/clip = 200 frame**:
  - **Overlap clip (`clip_01`):** 1 clip (20 frame) — Kiên & Khanh gán độc lập ở Round 1 để đo đồng thuận v0; Round 2 Điệp & Kiên sửa theo v1 để đo IAA v1, sau đó Bảo adjudicate thành `team-gold`.
  - **Clip riêng (`clip_02` .. `clip_10`):** 9 clip (180 frame) — chia đều theo vai Round 1 (Kiên 3, Khanh 3, Điệp 2, Bảo 1).
- **Lệnh `ffmpeg` cắt và tách đồng bộ (ra 20 frame/clip, ngang 1280 px, không tiếng):**
  - *Phương án A — Giữ đúng 5 fps như đề (đoạn 4 giây):*
    ```bash
    ffmpeg -ss START -t 4 -i input.mp4 -vf "fps=5,scale=1280:-2" -an -c:v libx264 -crf 20 clip_01.mp4
    ```
  - *Phương án B — Đoạn dài 10 giây @ 2 fps:*
    ```bash
    ffmpeg -ss START -t 10 -i input.mp4 -vf "fps=2,scale=1280:-2" -an -c:v libx264 -crf 20 clip_01.mp4
    ```
- **Nguồn hợp lệ & lưu ý bản quyền:**
  - Dùng `aap9002/UK-Road-DashCam` (MIT), `qutegocentric/Australian_Roads_Dashcam_Driving` thư mục `Normal` (CC BY-NC 4.0, bỏ `Crash`/`Near Crash`), hoặc dashcam Việt Nam (CC BY, ghi rõ nguồn từng clip).
  - **Không dùng WoodScape gốc** (camera không đồng bộ chuỗi liên tục), không commit video thô lên repo, ghi nguồn/license đầy đủ vào `slides/CREDITS.md` (hoặc ghi chú kèm gói nộp).

---

## 2. Phân vai & Đổi vai (Round 1 -> Round 2) + Chia 10 clip

| Thành viên | Round 1 (Kickoff – Task 5) | Clip thu thập | Clip gán Round 1 (frame) | Round 2 (Task 6 – Nộp bài) |
|---|---|---|---|---|
| **Bảo** *(Trưởng nhóm)* | Guideline Owner + Data Lead | `clip_01` (overlap, đoạn khó), `clip_02` | `clip_10` (20 frame) | **Reviewer / QA** (adjudicate `team-gold`, chấm QA mẫu >= 60 nhãn, chốt `decision.md`) |
| **Kiên** | Annotator 1 | `clip_03`, `clip_04`, `clip_05` | `clip_01` (overlap) + `clip_02`, `clip_03`, `clip_04` (80 frame) | **Annotator** (sửa độc lập `clip_01` theo v1) |
| **Khanh** | Annotator 2 | `clip_06`, `clip_07`, `clip_08` | `clip_01` (overlap) + `clip_05`, `clip_06`, `clip_07` (80 frame) | **Guideline Owner + Data Lead** (chốt `guideline_v1.pdf`, `changelog.md`, chạy `iaa_video.py` v1, gom `cvat_export/` & `present.pdf`) |
| **Điệp** | Reviewer / QA | `clip_09`, `clip_10` | `clip_08`, `clip_09` (40 frame) + kiểm chéo clip của Kiên & Khanh | **Annotator** (sửa độc lập `clip_01` theo v1 để tạo cặp Điệp vs Kiên tính IAA v1) |

---

## 3. Bảng phân công theo từng bước (Checklist tiến độ)

### Bước 0 · Thu thập 10 video, tách ~200 frame & lên CVAT
- [ ] **Bảo:** Thu thập `clip_01` (chọn đoạn có tình huống khó để tạo bất đồng thật làm overlap) và `clip_02`.
- [ ] **Kiên:** Thu thập `clip_03`, `clip_04`, `clip_05` (ưu tiên giao lộ có đèn, vạch kẻ đường).
- [ ] **Khanh:** Còn lỗi QCD-25 về nguồn. Đã thu thập `clip_06`, `clip_07`, `clip_08` (ưu tiên đoạn nhiều biển báo, đường đông).
- [ ] **Điệp:** Thu thập `clip_09`, `clip_10` (ưu tiên hẻm/vạch mờ) và kiểm tra lại nguồn, giấy phép, độ phân giải cả 10 clip.
- [ ] **Bảo:** Chạy kiểm tra đủ 10 clip (~200 frame, mỗi clip ~20 frame) và tải lên CVAT ở chế độ video (`frame step 1`, bật track + interpolation).

### Task 1 · Guideline v0 & Pilot 3 frame (20 phút)
- [ ] **Cả nhóm:** Xem nhanh 10 clip (3 phút), thống nhất chọn **4–5 lớp cốt lõi** từ Road v2.0 (`lane`, `road_curb`, `crosswalk`, `drivable`, `traffic_light`, `traffic_sign`, `stop_line`, `road_arrow`, `road_text`). *Không gán xe máy, ô tô, xe buýt, người đi bộ.*
- [ ] **Bảo:** Viết `guideline_v0` gọn trong **1 trang**: danh sách lớp, thuộc tính bắt buộc, 5 quy tắc tracking video (giữ ID, xử lý bị che, lúc bắt đầu/kết thúc track, thuộc tính đổi theo thời gian) và danh sách ca chưa rõ.
- [x] **Kiên, Khanh, Điệp:** Mỗi người gán thử 1 frame pilot khác nhau trên CVAT theo v0, ghi **>= 3 điểm mơ hồ** vào `edge_cases.csv`.

### Task 2 · Pre-label & Đánh giá (20 phút)
- [ ] **Bảo:** Chạy model pre-label tự chọn (hoặc pipeline dự phòng của coach) trên 1 clip rồi import vào CVAT.
- [ ] **Kiên:** Review 5 track đầu, đếm `accept / edit / delete / missed` và số `ID switch`.
- [x] **Khanh:** Review 5 track tiếp theo, đếm `accept / edit / delete / missed` và số `ID switch`.
- [ ] **Điệp:** Tổng hợp bảng số liệu, ghi **3 chỗ model bỏ sót** và 2 dòng lý do chọn pre-label cho Round 1 -> xuất `prelabel_report.md`.

### Task 3 · Round 1 gán độc lập (35 phút · CVAT video 1.1)
- [ ] **Kiên & Khanh:** Làm `clip_01` (overlap) **trước và ngồi tách/không trao đổi**, sau đó làm 3 clip riêng mỗi người (`clip_02..04` và `clip_05..07`). Export đúng quy ước tên: `team_clip_annotator.xml`. Bộ Khanh đã dựng lại với AI. Còn thiếu cặp Round 1 độc lập.
- [ ] **Điệp:** Gán `clip_08`, `clip_09`, xong quay sang kiểm chéo clip riêng của Kiên & Khanh và ghi lỗi theo mã QC.
- [ ] **Bảo:** Gán `clip_10`, giữ đồng hồ tiến độ, gom file export vào `cvat_export/`. *Nếu trễ quá 5 phút ở Task 3: Bảo quyết định cắt bớt clip riêng, tuyệt đối không cắt `clip_01` overlap.*

### Task 4 · Đo đồng thuận IAA v0 (20 phút)
- [ ] **Bảo:** Chạy `iaa_video.py` (hoặc tính tay trên 10 frame cách đều của `clip_01` từ Kiên & Khanh) lấy đủ 5 chỉ số: F1 theo lớp (`IoU >= 0.5`), độ lệch polyline (`<= 5 px`), Cohen's kappa thuộc tính, ID switch, flicker rate; điền 1 dòng vào tab "Bảng đồng thuận" trên Google Sheet lớp.
- [x] **Kiên, Khanh, Điệp:** Cùng đọc bảng số liệu và chốt **3 điểm đồng thuận thấp nhất** làm đầu vào Task 5.

### Task 5 · Triage, Edge-case log & Cập nhật Guideline (20 phút)
- [ ] **Cả nhóm:** Triage trong 8 phút — phân loại từng bất đồng: `(A)` 1 người làm sai, `(B)` quy tắc mơ hồ, `(C)` quá mờ/khó nên "không gán" cũng đúng. *Chỉ (B) và (C) dẫn tới đổi guideline.*
- [ ] **Điệp:** Hoàn thiện `edge_cases.csv` đạt **>= 5 ca** (đủ clip, frame, mô tả, lựa chọn của từng người, phân loại A/B/C).
- [x] **Kiên & Khanh:** Chụp frame bằng chứng và ước lượng số track bị ảnh hưởng cho từng đề xuất.
- [ ] **Bảo:** Nộp **>= 3 Google Form** (đủ `evidence`, `current_rule`, `problem`, `proposed_rule`, `impact`; *không ghi tên cá nhân làm sai*), theo dõi coach duyệt live (cần **>= 1 form được Approve**).

### Task 6 · Round 2 (Đổi vai), QA mẫu & Quyết định (25 phút)
- [ ] **Điệp & Kiên (10'):** Sửa độc lập các track trên `clip_01` bị ảnh hưởng bởi guideline v1, export file XML bản v1.
- [ ] **Khanh:** Đã xuất bản chờ duyệt và đo lại v1. Còn thiếu IAA v0 độc lập và Coach Approve để chốt. Phân công: chốt `guideline_v1.pdf` + `changelog.md` (mỗi dòng trỏ đúng `cr_id`), chạy lại `iaa_video.py` v1 (cặp Khanh vs Điệp trên 2 overlap clip), hoàn thiện `iaa_report.md` (bảng so sánh `v0 -> v1`).
- [ ] **Bảo (10'):** Adjudicate `clip_01` thành `team-gold.xml`; lấy mẫu **>= 60 nhãn** từ clip riêng chấm vào `qc2_sheet.csv` (đủ mã QC1-01..12, QC2-13..20 và `QCV-21..24`; chạy thêm `check_tracks`/`gold_compare` nếu có); viết `decision.md` đúng mẫu 5 dòng.

### Task 7 · Slide & Present (10 phút chuẩn bị · 4 phút trình bày + 1 phút Q&A)
- [ ] **Điệp:** Điền Slide 1 (clip + bảng accept/edit/delete pre-label) & Slide 4 (2 edge case tiêu biểu + kết quả duyệt form).
- [ ] **Kiên:** Điền Slide 2 (quy trình + sơ đồ đổi vai).
- [x] **Khanh:** Điền Slide 3 (bảng đồng thuận `v0 -> v1` có số liệu cụ thể) + ghép xuất `present.pdf`.
- [ ] **Bảo:** Điền Slide 5 (quyết định Release/Hold/Rework + 1 bài học) + rà đủ 7 mục trong thư mục nộp.
- [ ] **Present (xung phong để lấy +4 điểm cộng):** Bảo trình bày Slide 2 & 5; Khanh hoặc Điệp đọc số liệu Slide 1, 3, 4; Kiên và thành viên còn lại hỗ trợ Q&A.

### Cuối buổi · Exit ticket & Retro
- [ ] **Bảo, Kiên, Khanh, Điệp:** Tự hoàn thành form cá nhân gồm 3 câu Exit ticket + 3 câu Retro.

---

## 4. Bảng sở hữu 7 sản phẩm nộp (gom chung 1 thư mục)

| STT | File / Thư mục nộp | Người chịu trách nhiệm | Tiêu chuẩn đạt |
|---|---|---|---|
| 1 | `guideline_v0.pdf`, `guideline_v1.pdf`, `changelog.md` | **Bảo** (v0) · **Khanh** (v1 + changelog) | v0 đúng 1 trang có lý do chọn 4–5 lớp; v1 kèm changelog mỗi dòng trỏ đúng `cr_id` |
| 2 | `cvat_export/` | **Kiên, Khanh, Điệp** (export XML) · **Khanh** (gom) · **Bảo** (`team-gold.xml`) | Đủ XML CVAT video 1.1 từng clip riêng, file overlap từng annotator (`team_clip_annotator.xml`) và `team-gold.xml` |
| 3 | `iaa_report.md` | **Bảo** (v0) · **Khanh** (v1 & tổng hợp) | Đủ 5 chỉ số cho cả `v0` và `v1`, giải thích được ý nghĩa và 3 điểm thấp nhất |
| 4 | `prelabel_report.md` | **Điệp** (tổng hợp từ Kiên, Khanh) | Ghi rõ model, bảng `accept / edit / delete / missed`, `ID switch`, 3 chỗ model bỏ sót |
| 5 | `edge_cases.csv` + danh sách `cr_id` | **Điệp** (`edge_cases.csv`) · **Bảo** (`cr_id` Form) | `>= 5` ca có bằng chứng clip + frame; `>= 3` Google Form đã nộp và `>= 1` được `Approve` |
| 6 | `qc2_sheet.csv` + `decision.md` | **Bảo** | `>= 60` nhãn mẫu kiểm tra, mã lỗi đúng (có `QCV-21..24`), memo đúng 5 dòng khớp quy tắc & số liệu |
| 7 | `present.pdf` | **Khanh** (ghép) · **Cả nhóm** (mỗi người 1–2 slide) | Đủ 5 slide ngắn gọn, mọi kết luận đều gắn số liệu cụ thể |

---

## 5. Luật cứng & Ngưỡng quyết định (tra nhanh)

- **Luật cứng:**
  1. Chỉ gán phần tử đường theo Road v2.0 — **không gán** xe cộ hay người đi bộ.
  2. **Không sửa guideline miệng** — mọi sửa đổi phải qua Google Form (vi phạm trừ 5 điểm).
  3. **Mọi kết luận phải kèm số liệu** (thiếu số liệu trừ 5 điểm/lần, tối đa -10 điểm).
  4. **Không accept mù pre-label** (tỉ lệ `edit = 0` hoặc `F1 > 0.95` là dấu hiệu đồng thuận giả).
- **Ngưỡng quyết định lô (`decision.md`):**
  - Mẫu `< 60` nhãn -> kiểm thêm cho đủ.
  - `>= 1` lỗi nặng -> **Rework**.
  - Lỗi chính `> 5%` số nhãn kiểm -> **Rework**.
  - Còn ca mơ hồ chưa được coach duyệt -> **Hold**.
  - Các trường hợp còn lại -> **Release**.
- **4 mã QC video mới (`QCV-21..24`):**
  - `QCV-21` (**chính**): Cùng vật thể giữ 1 ID xuyên suốt clip; không gộp 2 vật thể thành 1 ID.
  - `QCV-22` (**chính**): Không flicker — chỉ đổi thuộc tính tại đúng frame vật thể đổi thật.
  - `QCV-23` (**nhẹ**): Hình học polyline/polygon mượt, không giật `> 10 px` giữa 2 frame liền kề (không do chuyển động xe).
  - `QCV-24` (**chính**): Vòng đời track đúng lúc vào/ra khung hình; khi bị che dùng thuộc tính `occluded`.

## Rà soát sau khi thay XML của Khanh

Bảy XML mang tên Khanh được gán lại với trợ giúp AI từ frame gốc sau khi bộ cũ bị rút. Tên tệp chỉ phần việc được giao. Hai bản v0 là bản dựng lại hồi cứu từ cùng lượt rà ảnh, chưa có cặp người gán độc lập của Round 1. Bản v1 áp dụng ngưỡng chiều cao 12 px khi mở track đèn và biển.

- Task 1: [pilot dựng lại trên clip_07, CVAT frame 0](../submission/evidence/pilot-khanh-clip07-f00.jpg). Hai biển bên trái cùng cột có 2 box. Chưa có bằng chứng về buổi pilot ban đầu.
- Task 2: ID 5–9 trên clip_08 có 4 sửa và 1 xóa.
- Task 4–7: [phép đo mới](../submission/iaa_report.md), [ảnh cho cả 4 CR](../submission/cr_forms.md) và [slide](../submission/present.pdf).
- Exit ticket/Retro: chưa có biên nhận cá nhân. Câu hỏi cụ thể của Form chưa có trong repo. Retro của nhóm ở REPORT.md.
