# Hướng dẫn nộp bài — Lab Ngày 20: Xưởng nhãn video Road/SVM

**Nhóm (4 người):** Bảo *(Trưởng nhóm)* · Kiên · Khanh · Điệp  
**Tài liệu quản lý & báo cáo đi kèm:** [TEAM.md](report/TEAM.md) · [REPORT.md](report/REPORT.md)

---

## 1. Cấu trúc thư mục dự án

```text
Day20/
├── .venv/                          # Python virtual environment (yt-dlp, opencv-python)
├── requirements.txt                # Danh sách thư viện Python
├── README.md                       # Hướng dẫn nhanh cho cả nhóm (cài venv, CVAT, lệnh CLI)
├── Lab_Day_20.html                 # Đề bài & rubric gốc của lớp
├── SUBMISSION.md                   # File hướng dẫn cấu trúc bài nộp (file này)
├── scripts/
│   ├── cvat_xml.py                 # Parser XML CVAT 1.1 + hàm IoU / polyline / Hungarian / kappa
│   ├── extract_frames.py           # Cắt 10 clip + 200 frame JPG + contact_sheet.jpg + sources.csv + manifest.csv
│   ├── check_data.py               # Kiểm tra quy cách dữ liệu (QCD-27) & nguồn/license (QCD-25)
│   ├── iaa_video.py                # Đo IAA (F1, polyline px, kappa, ID switch, flicker)
│   ├── prelabel_acceptance.py      # Đếm accept / edit / delete / missed + ID switch pre-label
│   ├── check_tracks.py             # Quét tự động QCV-21..24
│   ├── clean_tracks.py             # Sửa tự động QCV-21/22/24 & tạo bản sạch clip_02..09
│   ├── gold_compare.py             # So team-gold + kiểm ngưỡng Release / Hold / Rework
│   ├── package_drive.py            # Đóng gói trọn bộ 9 mục + frames/ vào drive_upload/
│   └── selftest.py                 # Tự kiểm tra toàn bộ pipeline script
├── data/
│   ├── SbNITwKd7l0.mp4, bandem.mp4 # Video gốc (được .gitignore bỏ qua, KHÔNG nộp)
│   ├── manifest.csv                # Bảng phân bổ clip_01..clip_10, timestamp, vai Round 1
│   ├── contact_sheets/             # Contact sheet 5x4 (chỉ lưu local / Drive lớp, không push Git)
│   ├── frames/clip_01..clip_10/    # 200 ảnh JPG (chỉ lưu local / Drive lớp, không push Git)
│   └── clips/clip_01..clip_10.mp4  # 10 clip MP4 (chỉ lưu local / Drive lớp, không push Git)
├── report/
│   ├── TEAM.md                     # Bảng phân công & checklist 4 thành viên
│   └── REPORT.md                   # Báo cáo tổng hợp quá trình & số liệu toàn buổi của nhóm
└── submission/                     # >>> THƯ MỤC ĐÓNG GÓI NỘP BÀI CHÍNH THỨC <<<
    ├── CREDITS.md                  # Nguồn & giấy phép video
    ├── sources.csv                 # Bảng nguồn, giấy phép, loại cảnh từng clip (QCD-25)
    ├── contact_sheet.jpg           # Lưới tổng hợp 10 clip x 4 frame mẫu (đã làm mờ biển số)
    ├── cvat_labels.json            # Schema 5 lớp + thuộc tính dán thẳng vào CVAT Raw
    ├── guideline_v0.md / .pdf      # Guideline bản đầu (1 trang)
    ├── guideline_v1.md / .pdf      # Guideline sau duyệt Form
    ├── changelog.md                # Lịch sử đổi v0 -> v1 (mỗi dòng trỏ đúng cr_id)
    ├── cr_forms.md                 # Bản ghi các Google Form đề xuất cập nhật (CR-nhom-01..04)
    ├── prelabel_report.md          # Đánh giá pre-label (accept/edit/delete/missed, 3 chỗ sót)
    ├── iaa_report.md               # Báo cáo đồng thuận v0 và v0 -> v1 (đủ 5 chỉ số)
    ├── edge_cases.csv              # >= 5 ca khó + danh sách cr_id đã gửi Form
    ├── qc2_sheet.csv               # Bảng chấm QA mẫu >= 60 nhãn (QC1, QC2, QCV-21..24, QCD-25..27)
    ├── decision.md                 # Memo quyết định Release / Hold / Rework (đúng 5 dòng)
    ├── present_outline.md          # Nội dung 5 slide
    ├── present.pdf                 # Bản PDF 5 slide trình bày
    ├── evidence/                   # Ảnh bằng chứng đã làm mờ biển số (QCD-26)
    ├── code/                       # Toàn bộ script Python của nhóm (mục 7.9)
    └── cvat_export/                # File XML CVAT video 1.1 của từng clip + team_gold_clip_01/10.xml
```

---

## 2. Môi trường Python (`.venv`) & Lệnh chạy nhanh

```powershell
# Kích hoạt môi trường ảo (PowerShell)
.\.venv\Scripts\Activate.ps1

# Tự kiểm tra toàn bộ bộ script trên dữ liệu tổng hợp
.\.venv\Scripts\python.exe .\scripts\selftest.py

# Tách frame/clip từ nhiều video nguồn + sinh contact_sheet.jpg + sources.csv
.\.venv\Scripts\python.exe .\scripts\extract_frames.py --inputs .\data\SbNITwKd7l0.mp4 .\data\bandem.mp4

# Kiểm tra quy cách dữ liệu (QCD-27) và nguồn/giấy phép (QCD-25)
.\.venv\Scripts\python.exe .\scripts\check_data.py

# Đo Pre-label acceptance / IAA / QC video / So team-gold
.\.venv\Scripts\python.exe .\scripts\prelabel_acceptance.py --pre pre.xml --post post.xml
.\.venv\Scripts\python.exe .\scripts\iaa_video.py --a ann1.xml --b ann2.xml
.\.venv\Scripts\python.exe .\scripts\check_tracks.py --input clip.xml
.\.venv\Scripts\python.exe .\scripts\clean_tracks.py --input pre.xml --output clean.xml
.\.venv\Scripts\python.exe .\scripts\gold_compare.py --gold team-gold.xml --preds ann1.xml ann2.xml --qc-csv .\submission\qc2_sheet.csv --edge-cases-csv .\submission\edge_cases.csv
.\.venv\Scripts\python.exe .\scripts\package_drive.py
```

*(Nếu cần cài lại từ đầu trên máy thành viên khác: `python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -r requirements.txt`.)*

---

## 3. Checklist 7 sản phẩm nộp trong `submission/` (theo Rubric 100đ + 10đ cộng)

- [ ] **1. Guideline (`guideline_v0.pdf`, `guideline_v1.pdf`, `changelog.md`) — 12 điểm**
  - Xuất [submission/guideline_v0.md](submission/guideline_v0.md) -> `guideline_v0.pdf` (1 trang, đủ lý do chọn 5 lớp).
  - Xuất [submission/guideline_v1.md](submission/guideline_v1.md) -> `guideline_v1.pdf`.
  - Hoàn thiện [submission/changelog.md](submission/changelog.md): mọi dòng sửa bắt buộc trỏ tới `cr_id` đã được duyệt.
- [ ] **2. Dữ liệu nhãn (`cvat_export/`) — thuộc nhóm 22 điểm chất lượng nhãn**
  - Export định dạng **CVAT for video 1.1** (`.xml`).
  - Overlap `clip_01` & `clip_10`: đã có `lab20_clip_01_diep_v1.xml`, `lab20_clip_10_diep_v1.xml`, `nhomX_clip_10_bao.xml`, `team_gold_clip_01.xml`, `team_gold_clip_10.xml` (xem chi tiết tại [submission/cvat_export/README.md](submission/cvat_export/README.md)).
  - Thư mục `submission/code/`: đã đóng gói toàn bộ script Python theo mục 7.9 của đề bài.
- [ ] **3. Báo cáo đồng thuận ([submission/iaa_report.md](submission/iaa_report.md)) — 13 điểm**
  - Đủ 5 chỉ số cho cả `v0` và `v1`: F1 (`IoU >= 0.5`), độ lệch polyline (px), Cohen's kappa, ID switch, flicker rate; kèm 3 điểm đồng thuận thấp nhất.
  - Đã điền tab **"Bảng đồng thuận"** trên Google Sheet lớp.
- [ ] **4. Báo cáo Pre-label ([submission/prelabel_report.md](submission/prelabel_report.md))**
  - Đủ bảng `accept / edit / delete / missed` trên 10 track đầu, `ID switch` trước sửa, 3 chỗ model bỏ sót, 2 dòng lý do chọn pre-label.
- [ ] **5. Edge cases & Form ([submission/edge_cases.csv](submission/edge_cases.csv)) — 15 điểm**
  - Có `>= 5` dòng có bằng chứng `clip_id + frame_range` và phân loại A/B/C.
  - Đã gửi `>= 3` Google Form cập nhật guideline (đủ `evidence`, `current_rule`, `problem`, `proposed_rule`, `impact`), trong đó **>= 1 form được Coach `Approve`**.
- [ ] **6. QA & Quyết định ([submission/qc2_sheet.csv](submission/qc2_sheet.csv), [submission/decision.md](submission/decision.md)) — 15 điểm (+ kết quả nhãn)**
  - Chấm đủ **`>= 60` nhãn** trong `qc2_sheet.csv`, dùng đúng mã lỗi: `QC1-01..12`, `QC2-13..20` và 4 mã video `QCV-21..24`.
  - Memo [submission/decision.md](submission/decision.md) giữ đúng mẫu 5 dòng, quyết định khớp ngưỡng: `<60` kiểm thêm · `>=1` lỗi nặng -> **Rework** · lỗi chính `>5%` -> **Rework** · còn ca mơ hồ chưa duyệt -> **Hold** · còn lại -> **Release**.
- [ ] **7. Slide trình bày (`present.pdf`) — 10 điểm (+ tối đa 10 điểm cộng present)**
  - Điền [submission/present_outline.md](submission/present_outline.md) đủ 5 slide ngắn gọn, mọi kết luận gắn số liệu -> xuất ra `submission/present.pdf`.
- [ ] **Lưu ý tránh trừ điểm:** Không nộp video thô `SbNITwKd7l0.mp4`; không sửa guideline miệng (`-5đ`); mọi kết luận thiếu số liệu bị `-5đ/lần` (tối đa `-10đ`). Làm đủ Exit ticket (7đ) + Retro (3đ) cuối giờ.

---

## 4. Tra nhanh 4 mã QC video mới (`QCV-21`..`QCV-24`)

| Mã | Nhóm | Nội dung kiểm tra | Mức độ |
|---|---|---|---|
| `QCV-21` | ID | Cùng vật thể giữ 1 ID xuyên suốt clip; không gộp hai vật thể thành 1 ID | **Chính** |
| `QCV-22` | Thuộc tính | Không flicker: chỉ đổi thuộc tính khi vật thể đổi thật ngoài thực tế | **Chính** |
| `QCV-23` | Hình học | Polyline/polygon không giật `> 10 px` giữa hai frame liền kề (không do chuyển động xe) | **Nhẹ** |
| `QCV-24` | Vòng đời track | Track bắt đầu/kết thúc đúng lúc vào/ra khung; bị che dùng `occluded = true` | **Chính** |
