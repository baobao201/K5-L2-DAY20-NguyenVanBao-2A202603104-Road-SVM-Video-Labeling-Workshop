# Guideline v1 — Road v2.0 (Bản cập nhật sau Triage & Coach Approve)

**Phiên bản:** `v1` · **Ngày:** 2026-12-04 · **Guideline Owner (Round 2):** Khanh  
**Tham chiếu thay đổi:** Xem [changelog.md](changelog.md) (mỗi quy tắc mới phải trỏ tới `cr_id` đã được coach `Approve`).

---

## 1. Lớp nhãn cốt lõi (giữ nguyên từ v0)

> **Quy tắc loại trừ:** Không gán xe máy, ô tô, xe buýt, xe tải, người đi bộ, người đi xe đạp.

| Lớp nhãn | Hình học | Thuộc tính bắt buộc | Ghi chú cập nhật từ `v0 -> v1` |
|---|---|---|---|
| `lane` | Polyline | `style`, `color`, `occluded` | `[FILL: ghi rõ cập nhật theo cr_id hoặc "Không đổi"]` |
| `drivable` | Polygon | `occluded` | `[FILL: ghi rõ cập nhật theo cr_id hoặc "Không đổi"]` |
| `traffic_light` | Box | `color`, `occluded` | `[FILL: ghi rõ cập nhật theo cr_id hoặc "Không đổi"]` |
| `traffic_sign` | Box | `group`, `occluded` | `[FILL: ghi rõ cập nhật theo cr_id hoặc "Không đổi"]` |
| `crosswalk` | Polygon | `occluded` | `[FILL: ghi rõ cập nhật theo cr_id hoặc "Không đổi"]` |

---

## 2. Năm quy tắc video tracking (đã siết từ Triage)

1. **Ổn định ID:** `[FILL: giữ nguyên hoặc cập nhật theo cr_id]`
2. **Xử lý bị che khuất (`occluded`):** `[FILL: chốt rõ số frame tối đa giữ ID và ngưỡng % bị che theo cr_id]`
3. **Điểm bắt đầu & kết thúc track:** `[FILL: chốt kích thước/độ rõ tối thiểu (vd box >= 12x12 px) theo cr_id]`
4. **Đổi thuộc tính theo thời gian:** `[FILL: quy tắc gán unknown khi đèn lóa/xa theo cr_id]`
5. **Hình học mượt giữa các frame:** `[FILL: giữ mượt <= 10 px jump, polyline <= 5 px deviation]`

---

## 3. Quy tắc bổ sung từ Edge Case Registry được duyệt

- `[FILL: CR-nhom-01]` — `[FILL: mô tả quy tắc cụ thể, kiểm tra được]`
- `[FILL: CR-nhom-02]` — `[FILL: mô tả quy tắc cụ thể, kiểm tra được]`
- `[FILL: CR-nhom-03]` — `[FILL: mô tả quy tắc cụ thể, kiểm tra được]`
