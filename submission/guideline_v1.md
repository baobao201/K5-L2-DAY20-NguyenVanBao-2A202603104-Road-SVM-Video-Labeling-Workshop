# Guideline v1 — Road v2.0 (Bản cập nhật sau Triage & Coach Approve)

**Phiên bản:** `v1` · **Ngày:** 2026-12-04 · **Guideline Owner (Round 2):** Khanh  
**Tham chiếu thay đổi:** [changelog.md](changelog.md) & [cr_forms.md](cr_forms.md) (`CR-nhom-01..04`; bản `v1` đã áp dụng cho 2 overlap clip và `clip_05..07`, chờ Coach bấm `Approve` chính thức trên Sheet lớp).

---

## 1. Lớp nhãn cốt lõi (giữ nguyên 5 lớp từ v0)

> **Quy tắc loại trừ:** Chỉ gán phần tử đường theo Road v2.0. **KHÔNG gán** xe máy, ô tô, xe buýt, xe tải, người đi bộ, người đi xe đạp.

| Lớp nhãn | Hình học | Thuộc tính bắt buộc | Ghi chú cập nhật từ `v0 -> v1` |
|---|---|---|---|
| `lane` | Polyline | `style` (`solid`/`dashed`/`double`/`blurred`), `color` (`white`/`yellow`), `occluded` | Siết ngưỡng nối qua đoạn xe che (`>= 30%` bật `occluded`, khuất hoàn toàn `<= 3` frame giữ ID) và ngưỡng vạch mờ `>= 20%` (`CR-nhom-04`) |
| `drivable` | Polygon | `occluded` | Vẽ trùm xuyên qua xe cùng chiều (không khoét lỗ), loại trừ làn ngược chiều, vỉa hè & dải đỗ xe cố định (`CR-nhom-01`) |
| `traffic_light` | Box | `color` (`red`/`yellow`/`green`/`off`/`unknown`), `occluded` | Chỉ ôm vỏ cụm bóng đèn (bỏ đồng hồ đếm giây rời & quầng sáng đêm `bloom`), ngưỡng tối thiểu `>= 12 px` (`CR-nhom-03`) |
| `traffic_sign` | Box | `group` (`prohibition`/`warning`/`mandatory`/`indication`/`auxiliary`, *tĩnh*), `occluded` | Tách riêng từng biển gắn trên cùng cột; không gán biển quay lưng (`back-facing`) không đọc được mặt trước (`CR-nhom-02`) |
| `crosswalk` | Polygon | `occluded` | Giữ 1 polygon nguyên vẹn theo mặt đường khi xe che một phần, bật `occluded=true` khi che `>= 30%` (`CR-nhom-04`) |

---

## 2. Năm quy tắc video tracking (đã siết từ Triage)

1. **Ổn định ID (`QCV-21`):** Giữ nguyên **1 `track_id` duy nhất** cho mỗi phần tử đường suốt clip; tách riêng từng biển trên cùng một cột (`CR-nhom-02`) và không chia mảnh `crosswalk`/`lane` khi bị xe che (`CR-nhom-04`).
2. **Xử lý bị che khuất (`QCV-24`):**
   - Bị che một phần **`>= 30%`** nhưng còn thấy hai đầu/suy được quỹ đạo -> giữ nguyên `track_id`, vẽ xuyên theo mặt đường và bật `occluded = true` (`CR-nhom-04`).
   - Khuất hoàn toàn **`<= 3` frame** liên tiếp -> giữ nguyên ID + `occluded = true`; khuất hoàn toàn **`> 3` frame** -> bấm `Outside` kết thúc track cũ, mở track mới khi xuất hiện lại (`CR-nhom-04`).
3. **Điểm bắt đầu & kết thúc track (`QCV-24`):**
   - Bắt đầu track khi vật thể hiện rõ **`>= 20%`** và đạt kích thước tối thiểu **`>= 12 px`** chiều cao với `traffic_light` / `traffic_sign` (`CR-nhom-02`, `CR-nhom-03`).
   - Kết thúc ngay bằng `Outside` (`O`) tại frame vật thể rời khỏi khung hình.
4. **Đổi thuộc tính theo thời gian (`QCV-22`):**
   - `traffic_sign.group` là thuộc tính **tĩnh**, giữ nguyên suốt track.
   - `traffic_light.color` chỉ đổi đúng frame ngoài đời đổi thật; khi ngược sáng/lóa đêm (`clip_10`) không chắc màu thì đặt nhất quán `unknown` suốt đoạn bị lóa (`CR-nhom-03`).
5. **Hình học mượt giữa các frame (`QCV-23`):** Dùng keyframe + nội suy CVAT; không để đỉnh/box giật `> 10 px` nếu không do chuyển động thật của xe; sai lệch polyline mục tiêu `<= 5 px`; `drivable` ưu tiên 6–12 đỉnh mượt (`CR-nhom-01`).

---

## 3. Quy tắc bổ sung từ Edge Case Registry được duyệt

- **`CR-nhom-01` (`drivable`):** Vẽ 1 polygon bao tất cả các làn cùng chiều theo nguyên tắc *"đi được nếu đường trống"*, **trùm xuyên qua xe cộ phía trước** (không khoét lỗ quanh xe, cạnh trên dừng theo mặt đường ước lượng từ 2 bên lề); **không bao gồm** làn ngược chiều (dừng tại mép dải phân cách cứng hoặc tim vạch vàng), vỉa hè và dải đỗ xe cố định sát lề.
- **`CR-nhom-02` (`traffic_sign`):** Mỗi biển trên cùng cột có 1 box riêng (biển phụ bên dưới gán `group=auxiliary`). Chỉ gán biển có mặt trước hướng về camera cao `>= 12 px`; **không gán** biển quay lưng (`back-facing`) không đọc được mặt trước.
- **`CR-nhom-03` (`traffic_light`):** Box chỉ ôm sát cụm vỏ bóng đèn, loại trừ cột treo, đồng hồ đếm giây rời và quầng sáng ban đêm (`bloom` ở `clip_10`). Bỏ qua đèn xa `< 12 px`; đèn lóa không rõ màu gán `unknown` nhất quán.
- **`CR-nhom-04` (`crosswalk` & `lane`):** Khi xe che một phần `>= 30%`, giữ nguyên 1 track vẽ xuyên theo mặt đường và bật `occluded=true`; khuất hoàn toàn `<= 3` frame giữ ID, `> 3` frame ngắt track. Vạch mờ chỉ gán khi còn rõ `>= 20%` chiều dài vệt sơn.
