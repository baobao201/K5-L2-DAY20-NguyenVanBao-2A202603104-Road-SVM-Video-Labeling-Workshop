# Tổng hợp Form Đề Xuất Cập Nhật Guideline (Task 5)

> **Quy tắc bắt buộc:** Nhóm nộp tối thiểu **3 Google Form** (phân loại **B** hoặc **C** từ Triage) và cần **>= 1 form được Coach `Approve`**. Không ghi tên thành viên làm sai vào form. Ghi lại toàn bộ nội dung đã gửi tại đây để đối chiếu `changelog.md` và Slide 4.

## Bảng theo dõi nhanh

| `cr_id` | Người đề xuất | Bằng chứng (`evidence`) | Tóm tắt quy tắc mới | Kết quả Coach |
|---|---|---|---|---|
| `CR-nhom-01` | Bảo | `clip_02 f01–f20`, `clip_03 f01–f20` | `drivable` vẽ trùm xuyên xe cùng chiều (không khoét lỗ), không lấy làn ngược chiều & dải đỗ xe cố định | `[FILL: Approve / Need info / Reject]` |
| `CR-nhom-02` | Bảo | `clip_01 f01–f10`, `clip_08 f01–f05` | Tách riêng từng box cho mỗi `traffic_sign` trên cùng cột; không gán biển quay lưng hoàn toàn (`back-facing`) | `[FILL: Approve / Need info / Reject]` |
| `CR-nhom-03` | Bảo | `clip_08 f01–f04`, `clip_10 f01–f20` | `traffic_light` chỉ ôm cụm bóng đèn (không ôm bộ đếm giây rời), ngưỡng `>= 12 px`, ban đêm không ôm quầng sáng `bloom` | `[FILL: Approve / Need info / Reject]` |
| `CR-nhom-04` | Bảo | `clip_01 f01–f12`, `clip_08 f04–f11` | `crosswalk`/`lane` bị xe che `>= 30%` diện tích hoặc mất dấu `<= 3` frame -> giữ nguyên ID + `occluded=true`; `> 3` frame mới ngắt | `[FILL: Approve / Need info / Reject]` |

---

## Chi tiết từng Form đã gửi

### Form 1 — `CR-nhom-01`
- **`team` / `proposer`:** Nhóm Bảo–Kiên–Khanh–Điệp / Bảo
- **`evidence`:** `clip_02 f01–f20` (taxi và xe buýt che phần lớn mặt đường cùng chiều, dải phân cách cứng bên trái) và `clip_03 f01–f20` (đường 2 chiều có vạch đôi vàng liền chia làn ngược chiều)
- Ảnh đối chiếu: [CR-01](evidence/case1_clip02_clip03_blurred.jpg)
- **`current_rule`:** `guideline_v0.md` mục 1 chỉ ghi chung chung `drivable` bao vùng mặt đường đi được, chưa quy định rõ cách xử lý xe che mặt đường và ranh giới với làn ngược chiều.
- **`problem`:** Hai cách hiểu khác nhau làm lệch mạnh IoU vùng `drivable`: một bên vẽ 1 polygon trùm xuyên qua xe phía trước và dừng ở dải phân cách/vạch tim vàng; bên còn lại khoét vòng quanh đuôi xe (theo mask pre-label) hoặc vẽ tràn sang làn ngược chiều.
- **`proposed_rule`:** Gán `drivable` theo nguyên tắc *"mặt đường cùng chiều đi được nếu đường trống"* (đồng bộ Road v1.0 Day 11): vẽ 1 polygon mượt (6–12 đỉnh) bao tất cả các làn cùng chiều, **vẽ trùm xuyên qua xe cộ phía trước** (không khoét lỗ quanh xe, cạnh trên dừng theo đường mặt đường ước lượng từ 2 bên lề). **Không bao gồm** làn ngược chiều (dừng tại mép dải phân cách cứng hoặc tim vạch vàng), vỉa hè, vùng sau cọc/rào và dải đỗ xe cố định sát lề.
- **`impact`:** Lớp `drivable` — ảnh hưởng toàn bộ `10/10` track `drivable` (200 frame), cần nắn lại các đoạn bị pre-label khoét theo bóng/đuôi xe.
- **`status`:** `[FILL: Approve / Reject / Need info]`
- **`coach_note`:** `[FILL: nhận xét của Coach]`

### Form 2 — `CR-nhom-02`
- **`team` / `proposer`:** Nhóm Bảo–Kiên–Khanh–Điệp / Bảo
- **`evidence`:** `clip_01 f01–f10` (cột bên phải gắn chồng 2 biển: cấm đỗ + chỉ dẫn người đi bộ sang ngang), `clip_08 f01–f05` (cột bên trái gắn chồng 2 biển cấm + hiệu lệnh) và các biển quay lưng (`back-facing`) dọc tuyến phố.
- Ảnh đối chiếu: [CR-02](evidence/case2_clip01_clip08_blurred.jpg)
- **`current_rule`:** `guideline_v0.md` mục 1 và mục 3 bỏ ngỏ cách gán cụm nhiều biển gắn chung một cột và chưa quy định có gán biển quay lưng không (schema `cvat_labels.json` không có thuộc tính `facing` và `group` chỉ có 5 giá trị `prohibition / warning / mandatory / indication / auxiliary`).
- **`problem`:** Một người tách riêng từng biển trên cột và bỏ qua biển quay lưng; người khác gộp 1 box cho cả cụm biển (theo lỗi pre-label `clip_08` ID 6) hoặc kẻ box đoán đại `group` cho biển quay lưng làm giảm F1 và Cohen's kappa thuộc tính `group`.
- **`proposed_rule`:** (1) Mỗi biển báo riêng biệt gắn trên cùng một cột phải có **1 `track` box độc lập** với `group` cố định suốt track (biển phụ nằm dưới có box riêng `group=auxiliary`). (2) **Chỉ gán** biển có mặt trước hướng về camera đủ rõ để nhận diện đúng 1 trong 5 nhóm `group` (cao `>= 12 px`); **không gán** biển quay lưng hoàn toàn (`back-facing`) không đọc được mặt trước.
- **`impact`:** Lớp `traffic_sign` — ước lượng ảnh hưởng ~`15–20` track trên `clip_01`, `clip_02`, `clip_08`, `clip_10` (tách cụm biển bị gộp và xóa box quay lưng).
- **`status`:** `[FILL: Approve / Reject / Need info]`
- **`coach_note`:** `[FILL: nhận xét của Coach]`

### Form 3 — `CR-nhom-03`
- **`team` / `proposer`:** Nhóm Bảo–Kiên–Khanh–Điệp / Bảo
- **`evidence`:** `clip_08 f01–f04` (hộp đồng hồ đếm giây gắn sát cụm đèn xanh trên cao, pre-label ID 2 ôm gộp cả bộ đếm) và `clip_10 f01–f20` (cảnh ban đêm `bandem.mp4`: đèn xanh giữa đường bị quầng sáng `bloom` nhòe viền, đèn xa nhỏ `< 12 px`).
- Ảnh đối chiếu: [CR-03](evidence/CR-03-den-va-bo-dem.jpg)
- **`current_rule`:** `guideline_v0.md` mục 1 yêu cầu ôm sát cụm hộp đèn và chọn `unknown` khi lóa/xa, nhưng chưa chốt ngưỡng pixel tối thiểu, cách xử lý đồng hồ đếm giây rời và quầng sáng ban đêm (`bloom`).
- **`problem`:** Annotator bất đồng về phạm vi box (ôm hay không ôm bộ đếm giây; kéo theo quầng sáng đêm hay ôm lõi hộp đèn) và cố đoán màu cho đèn xa nhỏ `< 12 px` gây tăng `flicker rate` (`QCV-22`).
- **`proposed_rule`:** (1) Box `traffic_light` chỉ ôm sát **vỏ cụm hộp bóng đèn**, không ôm cột treo và không ôm hộp đồng hồ đếm giây rời bên cạnh; ở cảnh ban đêm (`clip_10`) ôm gọn lõi vỏ hộp đèn ước lượng, không kéo rộng theo quầng sáng `bloom`. (2) **Không gán** đèn ở xa có chiều cao hộp `< 12 px` không nhận diện rõ cấu trúc đèn. (3) Với đèn `>= 12 px` bị ngược sáng/lóa không xác định chắc màu, đặt nhất quán `color=unknown` suốt đoạn bị lóa để tránh flicker.
- **`impact`:** Lớp `traffic_light` — ước lượng ảnh hưởng ~`12–18` track trên `clip_02`, `clip_08`, `clip_10`.
- **`status`:** `[FILL: Approve / Reject / Need info]`
- **`coach_note`:** `[FILL: nhận xét của Coach]`

### Form 4 — `CR-nhom-04`
- **`team` / `proposer`:** Nhóm Bảo–Kiên–Khanh–Điệp / Bảo
- **`evidence`:** `clip_01 f01–f12` (ô tô và xe máy chạy ngang che từng phần `crosswalk`), `clip_08 f04` (vạch trắng bị xe che đứt đoạn) và `clip_08 f07–f11` (xe máy đi thành hàng che giữa vạch `crosswalk`).
- Ảnh đối chiếu: [CR-04](evidence/CR-04-vach-bi-che.jpg)
- **`current_rule`:** `guideline_v0.md` mục 2 quy định giữ ID khi bị che `<= 3` frame, nhưng mục 3 bỏ ngỏ ngưỡng phần trăm bị che khi xe đè một phần lên `crosswalk` hoặc `lane` liên tục qua nhiều frame.
- **`problem`:** Khi xe máy đi đè qua giữa `crosswalk` hoặc `lane`, một người giữ nguyên 1 polygon/polyline xuyên qua xe và bật `occluded=true`, người khác cắt thành 2 mảnh rời hai bên xe hoặc ngắt thành track mới làm tăng `ID switch` (`QCV-21`) và giảm IoU.
- **`proposed_rule`:** (1) Khi xe che **một phần** `crosswalk` hoặc `lane` nhưng vẫn thấy hai đầu hoặc suy ra chắc chắn quỹ đạo mặt đường: **giữ nguyên 1 `track_id`**, nối hình học xuyên theo mặt đường và bật `occluded=true` tại các frame bị che **`>= 30%`** diện tích/độ dài. (2) Khi vật bị che **hoàn toàn (`100%`)** trong `<= 3` frame liên tiếp -> giữ nguyên ID + `occluded=true`; nếu khuất hoàn toàn **`> 3` frame** -> kết thúc track cũ (`outside=true`) và mở track mới khi xuất hiện lại. (3) Với vạch sơn mờ tại giao lộ rộng, chỉ gán `lane` khi còn nhìn rõ tối thiểu `>= 20%` chiều dài vệt sơn thực tế.
- **`impact`:** Lớp `crosswalk` và `lane` — ước lượng ảnh hưởng ~`10–15` track trên `clip_01`, `clip_06`, `clip_08`, `clip_10`.
- **`status`:** `[FILL: Approve / Reject / Need info]`
- **`coach_note`:** `[FILL: nhận xét của Coach]`
