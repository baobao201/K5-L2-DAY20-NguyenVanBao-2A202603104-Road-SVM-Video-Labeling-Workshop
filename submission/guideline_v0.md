# Guideline v0 — Road v2.0 (Nhóm 4 người: Bảo, Kiên, Khanh, Điệp)

**Phiên bản:** `v0` · **Ngày:** 2026-12-04 · **Guideline Owner (Round 1):** Bảo  
**Phạm vi dữ liệu:** 10 clip (20 frame/clip = 200 frame @ 5 fps) trích từ video POV lái xe tại Cầu Giấy, Hà Nội.

---

## 1. Lớp nhãn cốt lõi đã chọn (5 lớp) & Lý do

> **Quy tắc loại trừ bắt buộc:** Chỉ gán **phần tử đường**. **KHÔNG gán** xe máy, ô tô, xe buýt, xe tải, người đi bộ, người đi xe đạp.

| Lớp nhãn | Hình học | Thuộc tính bắt buộc | Lý do chọn cho bộ clip Cầu Giấy, Hà Nội |
|---|---|---|---|
| `lane` | Polyline | `style` (`solid` / `dashed` / `double` / `blurred`), `color` (`white` / `yellow`), `occluded` (`true`/`false`) | Phân tách làn rõ ràng trong mật độ xe máy dày; dễ phát hiện lệch hình học & ID switch |
| `drivable` | Polygon | `occluded` (`true`/`false`) | Xác định vùng mặt đường đi được ngay cả ở đoạn hẻm, giao lộ hoặc chỗ vạch kẻ mờ |
| `traffic_light` | Box | `color` (`red` / `yellow` / `green` / `off` / `unknown`), `occluded` (`true`/`false`) | Kiểm soát tính nhất quán thuộc tính theo thời gian (`flicker rate`) tại các ngã tư |
| `traffic_sign` | Box | `group` (`prohibition` / `warning` / `mandatory` / `indication` / `auxiliary`), `occluded` (`true`/`false`) | Biển báo Việt Nam phong phú, nhiều ca biển cũ/khuất cây giúp kiểm định đồng thuận tốt |
| `crosswalk` | Polygon | `occluded` (`true`/`false`) | Dễ bị xe che từng phần tại ngã tư, phù hợp kiểm tra quy tắc nối track & `occluded` |

---

## 2. Năm quy tắc bắt buộc cho gán nhãn video (Tracking)

1. **Ổn định ID (Track Identity):** Một phần tử đường giữ nguyên **1 `track_id` duy nhất** xuyên suốt từ lúc xuất hiện đến lúc ra khỏi khung hình. Tuyệt đối không gộp 2 vật thể khác nhau vào 1 ID (`QCV-21`).
2. **Xử lý bị che khuất (`occluded`):** Khi vạch, vạch qua đường, đèn hoặc biển bị xe khác che một phần hoặc tạm mất tối đa `<= 3` frame liên tiếp nhưng chắc chắn vẫn là cùng vật thể -> **giữ nguyên `track_id`** và bật `occluded = true` ở các frame bị che (`QCV-24`). Nếu bị che `> 3` frame hoặc không chắc -> kết thúc track cũ, mở track mới và ghi vào `edge_cases.csv`.
3. **Điểm bắt đầu & kết thúc track:** Bắt đầu track tại frame đầu tiên vật thể nhìn thấy rõ tối thiểu `>= 20%` kích thước/độ dài nhận diện được; kết thúc ngay khi vật thể hoàn toàn ra khỏi khung hình (không kéo lê track rỗng).
4. **Đổi thuộc tính theo thời gian (Chống Flicker):** Thuộc tính (đặc biệt `color` của `traffic_light`) **chỉ đổi tại đúng frame xảy ra thay đổi thật** ngoài thực tế. Cấm đổi qua lại giữa các frame liền kề khi không có thay đổi thật (`QCV-22`).
5. **Hình học mượt giữa các frame:** Dùng keyframe + nội suy (interpolation) của CVAT. Điểm điều khiển polyline/polygon không được nhảy giật `> 10 px` giữa 2 frame liền kề nếu xe không rung/lắc mạnh (`QCV-23`); sai lệch polyline giữa 2 annotator mục tiêu `<= 5 px`.

---

## 3. Vùng không gán & Danh sách ca chưa rõ (Pilot & Triage)

- **Vùng không gán (bắt buộc loại trừ):** Dòng chữ thời gian/tốc độ/tọa độ GPS in trên hình dashcam, phần nắp capo/gạt mưa/viền kính của xe gắn camera, vết bẩn/phản chiếu trên kính lái, và logo watermark nhỏ ở góc dưới bên phải của `clip_10`. Không gán xe máy, ô tô, xe buýt, người đi bộ (chỉ bật `occluded` trên phần tử đường bị che).
- **4 ca chưa rõ cần theo dõi ở Pilot & Triage:**
  1. **Vạch kẻ mờ / đứt đoạn:** Khi nào vẫn nối `lane` theo quỹ đạo dự đoán, khi nào bỏ qua?
  2. **Xe máy đi thành hàng che gần hết `crosswalk` / `lane`:** Ngưỡng % bị che để bật `occluded = true` hay ngắt track?
  3. **Cụm nhiều biển gắn chung cột hoặc biển quay lưng (`back-facing`):** Tách hay gộp box? Có gán biển quay lưng không?
  4. **Đèn tín hiệu xa / ngược sáng / quầng sáng ban đêm (`bloom`):** Ngưỡng kích thước tối thiểu (px) và phạm vi ôm hộp đếm giây?
