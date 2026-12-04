# Hướng dẫn gán nhãn chi tiết (Annotation Guideline) — Lab Ngày 20

**Áp dụng cho:** Bảo · Kiên · Khanh · Điệp  
**Dữ liệu:** 10 clip (`clip_01`..`clip_10`, 20 frame/clip = 200 frame @ 5 fps, `1280×720`) từ video POV Cầu Giấy (`SbNITwKd7l0`).  
**Quan hệ với file nộp bài:** File này là bản hướng dẫn thao tác đầy đủ để cả nhóm dùng chung khi gán trên CVAT. Khi nộp bài sử dụng bản tóm tắt 1 trang [submission/guideline_v0.md](submission/guideline_v0.md) và bản cập nhật sau duyệt Form [submission/guideline_v1.md](submission/guideline_v1.md).

---

## 1. Phạm vi & Quy tắc loại trừ bắt buộc

- **Chỉ gán 5 lớp phần tử đường cốt lõi (Road v2.0):** `lane`, `drivable`, `traffic_light`, `traffic_sign`, `crosswalk`.
- **TUYỆT ĐỐI KHÔNG gán:** xe máy, ô tô, xe buýt, xe tải, người đi bộ, người đi xe đạp.
- **Không chấp nhận mù pre-label:** Nếu dùng pre-label từ Task 2, phải tự kiểm và sửa từng track trên CVAT (tỉ lệ `edit = 0` hoặc `F1 > 0.95` sẽ bị coi là đồng thuận giả).

---

## 2. Thiết lập & Thao tác chuẩn trên CVAT

1. **Tạo Task:** Upload clip từ `data/clips/clip_XX.mp4` với **`frame step = 1`** (mỗi clip đúng 20 frame).
2. **Nạp nhãn đồng nhất:** Vào mục **Labels -> Raw**, copy toàn bộ nội dung [submission/cvat_labels.json](submission/cvat_labels.json) dán vào để tránh gõ sai tên lớp hoặc tên thuộc tính.
3. **Bắt buộc vẽ dạng `Track` (KHÔNG vẽ `Shape` rời từng frame):**
   - Dùng **keyframe + interpolation** để CVAT nội suy mượt giữa các frame.
   - Bật **`Occluded` (phím tắt `Q`)** ở các frame vật thể bị che một phần hoặc mất dấu tạm thời `<= 3` frame.
   - Bật **`Outside` (phím tắt `O`)** ngay tại frame vật thể hoàn toàn rời khỏi khung hình (không kéo track rỗng sang các frame sau).
4. **Export:** Luôn chọn định dạng **`CVAT for video 1.1`** (`.xml`).

---

## 3. Hướng dẫn chi tiết 5 lớp nhãn

| Lớp | Hình học | Thuộc tính (`cvat_labels.json`) | Quy chuẩn vẽ & gán thuộc tính |
|---|---|---|---|
| `lane` | `polyline` | `style` (`solid` / `dashed` / `double` / `blurred`, *mutable*)<br>`color` (`white` / `yellow`, *mutable*) | Chấm các đỉnh dọc theo **tâm vạch sơn** từ gần ra xa (thường 4–8 điểm, tăng mật độ ở đoạn cong). Mục tiêu lệch giữa hai annotator `<= 5 px`. Nếu vạch mờ từng đoạn ngắn vẫn nối theo quỹ đạo thực tế và giữ cùng `track_id`. |
| `drivable` | `polygon` | *(không có thuộc tính riêng, dùng `Occluded` nếu cần)* | Bao toàn bộ phần mặt đường xe lưu thông được; bám sát mép vỉa hè, dải phân cách hoặc chân tường/lề đường. Tránh vẽ viền răng cưa, ưu tiên 6–12 đỉnh mượt. |
| `traffic_light` | `rectangle` | `color` (`red` / `yellow` / `green` / `off` / `unknown`, *mutable*) | Kẻ box **ôm sát cụm hộp đèn** (không ôm cột đỡ hay giá treo). Chỉ đổi `color` tại đúng frame đèn chuyển màu ngoài thực tế; nếu lóa nắng/xa không nhìn rõ màu thì chọn `unknown`. |
| `traffic_sign` | `rectangle` | `group` (`prohibition` / `warning` / `mandatory` / `indication` / `auxiliary`, *static*) | Kẻ box **ôm sát viền biển báo** (không ôm cột). Thuộc tính `group` cố định xuyên suốt track. Nhóm biển Việt Nam: cấm (`prohibition`), nguy hiểm (`warning`), hiệu lệnh (`mandatory`), chỉ dẫn (`indication`), biển phụ (`auxiliary`). |
| `crosswalk` | `polygon` | *(không có thuộc tính riêng, dùng `Occluded` nếu cần)* | Bao gọn vùng các vạch sơn sang đường dành cho người đi bộ (thường 4 đỉnh theo hình thang phối cảnh). Khi xe máy chạy đè qua làm che một phần, giữ nguyên polygon theo mặt đường và bật `Occluded`. |

---

## 4. Năm quy tắc Tracking Video & Bốn mã QC (`QCV-21..24`)

1. **Ổn định ID (`QCV-21` — lỗi chính):** Một phần tử đường giữ nguyên **1 `track_id` duy nhất** suốt clip; không tách nhầm thành track mới và tuyệt đối không gộp hai vật thể khác nhau vào một ID.
2. **Chống Flicker thuộc tính (`QCV-22` — lỗi chính):** Không để thuộc tính nhảy qua lại `A -> B -> A` giữa các frame liền kề khi thực tế không đổi; thuộc tính tĩnh (`traffic_sign.group`) không được đổi giữa chừng.
3. **Hình học mượt (`QCV-23` — lỗi nhẹ):** Không để đỉnh polygon/polyline hay box nhảy giật **`> 10 px`** giữa hai frame liền kề nếu không do xe lắc mạnh. Hãy chỉnh lại các keyframe trung gian thay vì để nội suy lệch.
4. **Vòng đời track & `Occluded` (`QCV-24` — lỗi chính):**
   - Bắt đầu track khi vật thể hiện rõ `>= 20%`; kết thúc bằng `Outside` khi ra khỏi khung.
   - Nếu bị xe che khuất hoàn toàn **`<= 3` frame** và chắc chắn là cùng vật thể -> giữ nguyên ID và bật `Occluded = true` ở các frame bị che.
   - Nếu bị che **`> 3` frame** hoặc không chắc chắn -> kết thúc track cũ, tạo track mới khi xuất hiện lại và ghi nhận vào `submission/edge_cases.csv`.
5. **Độc lập trên overlap clip (`clip_01`):** Trong Round 1, **Kiên** và **Khanh** làm `clip_01` hoàn toàn độc lập, không trao đổi trước Task 5 để đảm bảo số liệu IAA trung thực.

---

## 5. Quy trình xử lý ca khó & Cập nhật Guideline (`v0 -> v1`)

- **Cấm sửa guideline miệng** (vi phạm bị trừ 5 điểm). Mọi điểm mơ hồ đều phải đi qua quy trình:
  1. Ghi nhận ca khó vào [submission/edge_cases.csv](submission/edge_cases.csv) (`clip_id`, `frame_range`, mô tả, lựa chọn từng người).
  2. Tại **Task 5 (Triage)**, phân loại ca bất đồng thành:
     - `(A)` Một người làm sai -> giữ nguyên luật, người sai tự sửa.
     - `(B)` Quy tắc mơ hồ -> lập đề xuất sửa guideline.
     - `(C)` Frame quá mờ/khó -> chốt quy tắc "không gán" hoặc ngưỡng tối thiểu.
  3. Bảo điền **>= 3 Google Form** (lưu lại ở [submission/cr_forms.md](submission/cr_forms.md)), đính kèm `evidence` (clip + frame), không ghi tên cá nhân làm sai.
  4. Khi Coach bấm **`Approve`** (cần >= 1 form được duyệt), Khanh cập nhật [submission/guideline_v1.md](submission/guideline_v1.md) và [submission/changelog.md](submission/changelog.md) (mỗi dòng sửa trỏ đúng `cr_id`).

---

## 6. Quy ước tên file & Tự kiểm trước khi bàn giao

Đặt file XML export trong [submission/cvat_export](submission/cvat_export) đúng mẫu:
- Overlap `clip_01`: `nhomX_clip_01_kien_v0.xml`, `nhomX_clip_01_khanh_v0.xml`, `nhomX_clip_01_diep_v1.xml`, `nhomX_clip_01_kien_v1.xml`, `team-gold.xml`.
- Clip riêng: `nhomX_clip_XX_<ten>.xml` (theo phân công trong [report/TEAM.md](report/TEAM.md)).

Trước khi nộp file XML cho Reviewer, tự chạy kiểm tra lỗi `QCV-21..24`:
```powershell
.\.venv\Scripts\python.exe .\scripts\check_tracks.py --input .\submission\cvat_export\<ten_file>.xml --clip-id clip_XX --reviewer <Ten>
```
