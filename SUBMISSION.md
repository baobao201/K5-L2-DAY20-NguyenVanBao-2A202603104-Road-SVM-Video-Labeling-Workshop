# Hướng dẫn nộp bài — Lab Ngày 20: Xưởng nhãn video Road/SVM

**Nhóm (4 người):** Bảo *(Trưởng nhóm)* · Kiên · Khanh · Điệp  
**Tài liệu quản lý & báo cáo đi kèm:** [TEAM.md](report/TEAM.md) · [REPORT.md](report/REPORT.md)

---

## 1. Cấu trúc thư mục dự án

```text
Day20/
├── .venv/                          # Python virtual environment (yt-dlp, opencv-python)
├── requirements.txt                # Danh sách thư viện Python
├── Lab_Day_20.html                 # Đề bài & rubric gốc của lớp
├── SUBMISSION.md                   # File hướng dẫn cấu trúc bài nộp (file này)
├── scripts/
│   └── extract_frames.py           # Script Python cắt 10 clip + 200 frame JPG + manifest.csv
├── data/
│   ├── SbNITwKd7l0.mp4             # Video gốc đã tải (KHÔNG commit/nộp file thô này)
│   ├── manifest.csv                # Bảng phân bổ clip_01..clip_10, timestamp, vai Round 1
│   ├── frames/clip_01..clip_10/    # 200 ảnh frame_0001.jpg..frame_0020.jpg (20 frame/clip)
│   └── clips/clip_01..clip_10.mp4  # 10 clip MP4 (5 fps, 1280px) sẵn sàng nạp lên CVAT
├── report/
│   ├── TEAM.md                     # Bảng phân công & checklist 4 thành viên
│   └── REPORT.md                   # Báo cáo tổng hợp quá trình & số liệu toàn buổi của nhóm
└── submission/                     # >>> THƯ MỤC ĐÓNG GÓI NỘP BÀI CHÍNH THỨC <<<
    ├── CREDITS.md                  # Nguồn & giấy phép video
    ├── guideline_v0.md             # (Xuất ra guideline_v0.pdf trước khi nộp)
    ├── guideline_v1.md             # (Xuất ra guideline_v1.pdf trước khi nộp)
    ├── changelog.md                # Lịch sử đổi v0 -> v1 (mỗi dòng trỏ đúng cr_id)
    ├── prelabel_report.md          # Đánh giá pre-label (accept/edit/delete/missed, 3 chỗ sót)
    ├── iaa_report.md               # Báo cáo đồng thuận v0 và v0 -> v1 (đủ 5 chỉ số)
    ├── edge_cases.csv              # >= 5 ca khó + danh sách cr_id đã gửi Form
    ├── qc2_sheet.csv               # Bảng chấm QA mẫu >= 60 nhãn (QC1, QC2, QCV-21..24)
    ├── decision.md                 # Memo quyết định Release / Hold / Rework (đúng 5 dòng)
    ├── present_outline.md          # Nội dung 5 slide (Xuất ra present.pdf trước khi nộp)
    └── cvat_export/                # File XML CVAT video 1.1 của từng clip + team-gold.xml
```

---

## 2. Môi trường Python (`.venv`) & Lệnh chạy nhanh

```powershell
# Kích hoạt môi trường ảo (PowerShell)
.\.venv\Scripts\Activate.ps1

# Hoặc chạy trực tiếp không cần kích hoạt
.\.venv\Scripts\python.exe .\scripts\extract_frames.py --input .\data\SbNITwKd7l0.mp4
```

*(Nếu cần cài lại từ đầu trên máy thành viên khác: `python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -r requirements.txt`.)*

---

## 3. Checklist 7 sản phẩm nộp trong `submission/` (theo Rubric 100đ + 10đ cộng)

- [ ] **1. Guideline (`guideline_v0.pdf`, `guideline_v1.pdf`, `changelog.md`) — 12 điểm**
  - Xuất [submission/guideline_v0.md](submission/guideline_v0.md) -> `guideline_v0.pdf` (1 trang, đủ lý do chọn 5 lớp).
  - Xuất [submission/guideline_v1.md](submission/guideline_v1.md) -> `guideline_v1.pdf`.
  - Hoàn thiện [submission/changelog.md](submission/changelog.md): mọi dòng sửa bắt buộc trỏ tới `cr_id` đã được duyệt.
- [ ] **2. Dữ liệu nhãn (`cvat_export/`) — thuộc nhóm 25 điểm kết quả nhãn**
  - Export định dạng **CVAT for video 1.1** (`.xml`).
  - Overlap `clip_01`: có file riêng của từng annotator (`v0`: Kiên, Khanh; `v1`: Điệp, Kiên) + `team-gold.xml`.
  - Clip riêng (`clip_02`..`clip_10`): đủ file XML theo phân công trong [submission/cvat_export/README.md](submission/cvat_export/README.md).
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
