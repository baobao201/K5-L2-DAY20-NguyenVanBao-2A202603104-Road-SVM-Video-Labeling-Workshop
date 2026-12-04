# Báo cáo đánh giá Pre-label (Task 2)

**Người phụ trách:** Điệp (tổng hợp) · Kiên (review 5 track đầu) · Khanh (review 5 track tiếp) · Bảo (chạy model)  
**Clip thử nghiệm:** `[FILL: clip_XX (20 frame @ 5 fps)]`

---

## 1. Model Pre-label sử dụng

| Loại nhãn mục tiêu | Model đã dùng | Nguồn / Ghi chú |
|---|---|---|
| `lane`, `drivable` | `[FILL: vd YOLOP / SegFormer Mapillary / Pipeline dự phòng coach]` | `[FILL: tự chạy hay dự phòng]` |
| `traffic_light`, `traffic_sign` | `[FILL: vd YOLO COCO (traffic light, stop sign) / không dùng]` | `[FILL: ghi rõ giới hạn lớp]` |

---

## 2. Thống kê Acceptance trên 10 track đầu

| Track # | Lớp nhãn | Quyết định (`accept` / `edit` / `delete`) | Số `ID switch` trước khi sửa | Ghi chú lỗi chính |
|---|---|---|---|---|
| 1 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| 2 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| 3 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| 4 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| 5 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| 6 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| 7 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| 8 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| 9 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| 10 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |

### Tổng hợp số liệu

| Chỉ số | Số lượng | Tỉ lệ (%) |
|---|---|---|
| **Accept** (giữ nguyên) | `[FILL]` | `[FILL]%` |
| **Edit** (sửa hình học / thuộc tính) | `[FILL]` | `[FILL]%` |
| **Delete** (xóa vì sai / thừa) | `[FILL]` | `[FILL]%` |
| **Missed** (model bỏ sót, phải vẽ mới) | `[FILL]` | — |
| **Tổng ID switch trước khi sửa** | `[FILL]` | — |

---

## 3. Ba chỗ model bỏ sót tiêu biểu (đưa vào Edge Case)

1. `[FILL: Clip + Frame + mô tả vật thể bị sót và nguyên nhân (vd vạch mờ, xe che, biển phụ VN)]`
2. `[FILL: Clip + Frame + mô tả vật thể bị sót và nguyên nhân]`
3. `[FILL: Clip + Frame + mô tả vật thể bị sót và nguyên nhân]`

---

## 4. Quyết định dùng Pre-label cho Round 1 (2 dòng)

`[FILL: Dòng 1 — Nhóm quyết định dùng / không dùng pre-label nào cho lớp nào trong Round 1.]`  
`[FILL: Dòng 2 — Lý do dựa trên số liệu accept/edit/delete và công sức sửa thực tế trên CVAT.]`
