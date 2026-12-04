# AI20K Lab Ngày 20 — Xưởng nhãn video Road/SVM

**Nhóm 4 thành viên:** Bảo *(Trưởng nhóm)* · Kiên · Khanh · Điệp  
**Dữ liệu:** 10 clip (`clip_01`..`clip_10`), 20 frame/clip = **200 frame** (`1280×720 @ 5 fps`) trích từ video POV Cầu Giấy (`SbNITwKd7l0`).

---

## 1. Tài liệu điều phối & nộp bài

- Hướng dẫn gán nhãn chi tiết (đọc trước khi mở CVAT): [GUIDELINE.md](GUIDELINE.md)
- Phân công & checklist từng người: [report/TEAM.md](report/TEAM.md)
- Báo cáo tổng hợp buổi lab: [report/REPORT.md](report/REPORT.md)
- Hướng dẫn & checklist gói nộp: [SUBMISSION.md](SUBMISSION.md)
- Bảng phân bổ 10 clip & 200 frame: [data/manifest.csv](data/manifest.csv)
- Thư mục nộp chính thức: [submission/](submission/)

---

## 2. Cài đặt nhanh môi trường Python (`.venv`)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## 3. Tạo Task trên CVAT

1. Tạo task mới, upload các clip từ `data/clips/clip_01.mp4` .. `clip_10.mp4` với `frame step = 1`.
2. Ở phần **Labels -> Raw**, copy toàn bộ nội dung [submission/cvat_labels.json](submission/cvat_labels.json) dán vào để đồng bộ 100% tên lớp (`lane`, `drivable`, `traffic_light`, `traffic_sign`, `crosswalk`) và thuộc tính.
3. Khi export từ CVAT luôn chọn định dạng **CVAT for video 1.1** (`.xml`) và đặt tên theo [submission/cvat_export/README.md](submission/cvat_export/README.md).

---

## 4. Bộ lệnh Python chạy trong buổi lab

```powershell
# 0. Tự kiểm tra toàn bộ bộ script trên dữ liệu tổng hợp
.\.venv\Scripts\python.exe .\scripts\selftest.py

# 1. Tách clip, frame, contact_sheet.jpg & sources.csv từ các video nguồn
.\.venv\Scripts\python.exe .\scripts\extract_frames.py --inputs .\data\SbNITwKd7l0.mp4 .\data\bandem.mp4

# 1b. Kiểm tra QCD-25 (nguồn/license) & QCD-27 (đủ 20 frame, rộng 1280px, không trùng)
.\.venv\Scripts\python.exe .\scripts\check_data.py

# 2. Task 2: Đo pre-label acceptance (accept / edit / delete / missed + ID switch)
.\.venv\Scripts\python.exe .\scripts\prelabel_acceptance.py --pre pre.xml --post post.xml

# 3. Task 4 & 6: Đo đồng thuận IAA (F1, polyline px, kappa, ID switch, flicker)
.\.venv\Scripts\python.exe .\scripts\iaa_video.py --a kien_v0.xml --b khanh_v0.xml

# 4. Task 6: Quét tự động lỗi QCV-21..24 trên một file XML
.\.venv\Scripts\python.exe .\scripts\check_tracks.py --input clip_02.xml --clip-id clip_02 --reviewer Bao

# 5. Task 6: So sánh với team-gold.xml và chốt Release / Hold / Rework từ qc2_sheet.csv
.\.venv\Scripts\python.exe .\scripts\gold_compare.py --gold .\submission\cvat_export\team_gold_clip_10.xml --preds .\submission\cvat_export\lab20_clip_10_diep_v1.xml .\submission\cvat_export\nhomX_clip_10_bao.xml --qc-csv .\submission\qc2_sheet.csv --edge-cases-csv .\submission\edge_cases.csv

# 6. Hậu kiểm & đóng gói đủ 9 mục + frames/ vào drive_upload/ để nộp Google Drive lớp
.\.venv\Scripts\python.exe .\scripts\clean_tracks.py --input .\submission\cvat_export\prelabel_clip_08.xml --output .\submission\cvat_export\lab20_clip_08_clean.xml
.\.venv\Scripts\python.exe .\scripts\package_drive.py
```

## 5. Chạy model pre-label

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-prelabel.txt
.\.venv\Scripts\python.exe .\scripts\prelabel.py --clips clip_08 --sample-every 1 --short-edge 544 --output-dir .\.venv\prelabel-pilot
.\.venv\Scripts\python.exe .\scripts\prelabel.py
```

Lệnh mặc định dùng checkpoint Mask2Former Mapillary Vistas, chạy model mỗi 3 frame và nội suy hình học ở giữa. Lần đầu cần mạng để tải trọng số. Trên máy đã tải model, thêm `--checkpoint .\.venv\prelabel-model` để đọc trọng số cục bộ. Kết quả 10 clip nằm trong [submission/prelabels](submission/prelabels), mỗi XML ứng với một MP4 và đánh số frame từ `0` đến `19`.

Để dùng YOLOP và model đèn, biển đã lưu trên máy, thêm `--yolop .\.venv\prelabel-model\yolop-640-640.onnx --detector .\.venv\prelabel-model\traffic-sign-light.pt --sample-every 1` và chỉ định `--output-dir` riêng. Tổ hợp này hỗ trợ bốn lớp `lane`, `drivable`, `traffic_light` và `traffic_sign`.

Trong CVAT, tạo task video với `frame step = 1` và [schema Road v2.0](submission/cvat_labels.json), rồi nạp XML đúng clip theo định dạng CVAT 1.1. Kiểm lại hình học, ID, `Occluded`, `Outside`, kiểu vạch, màu đèn và nhóm biển trước khi xuất bài nộp. Ghi kết quả pilot vào [báo cáo Task 2](submission/prelabel_report.md). [Đặc tả CVAT 1.1](https://docs.cvat.ai/docs/dataset_management/formats/format-cvat/)

## 6. Nạp 10 clip theo lô vào CVAT local

Dùng một project đã có schema Road v2.0. Với CVAT 2.81.0, chạy lệnh dưới đây và thay `1` bằng ID ở cuối URL của project.

```powershell
.\.venv\Scripts\python.exe -m pip install cvat-sdk==2.81.0
.\.venv\Scripts\python.exe .\scripts\import_prelabels_cvat.py --project-id 1
```

Nhập tài khoản CVAT local một lần tại terminal. Lệnh đối chiếu nhãn và số frame, tạo task MP4 còn thiếu và nạp XML vào các task chưa có nhãn.
