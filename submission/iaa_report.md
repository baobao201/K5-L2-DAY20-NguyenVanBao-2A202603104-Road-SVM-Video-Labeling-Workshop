# Báo cáo đồng thuận giữa các Annotator (IAA v0 -> v1)

**Overlap clip:** `clip_01` (20 frame @ 5 fps)  
**Cặp đo Round 1 (v0):** Kiên vs Khanh (phụ trách đo: Bảo)  
**Cặp đo Round 2 (v1):** Điệp vs Kiên (phụ trách đo: Khanh)  
**Công cụ đo:** `[FILL: iaa_video.py / tính tay trên 10 frame cách đều]`

---

## 1. Bảng so sánh đồng thuận `v0` -> `v1`

| Chỉ số | Ngưỡng tham chiếu | Kết quả `v0` | Kết quả `v1` | Thay đổi (`v0 -> v1`) | Ý nghĩa thực tế |
|---|---|---|---|---|---|
| **F1 tổng thể** (`IoU >= 0.5`) | >= 0.85 đạt tốt | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| — F1 lớp `lane` | — | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| — F1 lớp `drivable` | — | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| — F1 lớp `traffic_light` | — | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| — F1 lớp `traffic_sign` | — | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| — F1 lớp `crosswalk` | — | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| **Độ lệch polyline (px)** | <= 5 px (chuẩn Day 11) | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| **Cohen's kappa thuộc tính** (`color`, `style`, `group`) | >= 0.8 tốt; < 0.6 cần sửa luật | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| **ID switch** (số lần đổi ID) | Càng thấp càng tốt | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |
| **Flicker rate** (đổi thuộc tính giả) | Mục tiêu = 0 | `[FILL]` | `[FILL]` | `[FILL]` | `[FILL]` |

---

## 2. Ba chỗ đồng thuận thấp nhất ở `v0` (đầu vào Task 5 Triage)

1. **`[FILL: Lớp / Thuộc tính 1]`** — Chỉ số `v0`: `[FILL]` · Vị trí (`clip_01 fXX–fYY`): `[FILL]` · Nguyên nhân dự đoán: `[FILL]`
2. **`[FILL: Lớp / Thuộc tính 2]`** — Chỉ số `v0`: `[FILL]` · Vị trí (`clip_01 fXX–fYY`): `[FILL]` · Nguyên nhân dự đoán: `[FILL]`
3. **`[FILL: Lớp / Thuộc tính 3]`** — Chỉ số `v0`: `[FILL]` · Vị trí (`clip_01 fXX–fYY`): `[FILL]` · Nguyên nhân dự đoán: `[FILL]`

---

## 3. Nhận xét cải thiện sau khi cập nhật Guideline `v1`

- `[FILL: Tóm tắt ngắn bằng số liệu vì sao F1/kappa tăng hoặc ID switch/flicker giảm từ v0 sang v1.]`
- `[FILL: Đã điền tab "Bảng đồng thuận" trên Google Sheet lớp lúc: HH:MM.]`
