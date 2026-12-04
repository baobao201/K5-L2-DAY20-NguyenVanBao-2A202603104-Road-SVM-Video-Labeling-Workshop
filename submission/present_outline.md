# Khuôn Present 5 Slide (4 phút trình bày + 1 phút Q&A)

> **Quy tắc:** Mỗi slide chỉ giữ vài dòng ngắn + 1 bảng hoặc biểu đồ nhỏ. Mọi kết luận bắt buộc kèm số liệu. Xuất ra `present.pdf` trước khi nộp.

---

## Slide 1 — Clip & Pre-label *(Phụ trách: Điệp)*
- **Bộ dữ liệu:** 10 clip (200 frame @ 5 fps, 1280×720) từ video POV Cầu Giấy, Hà Nội (`SbNITwKd7l0`).
- **Model pre-label:** `[FILL: tên model]`

| Accept | Edit | Delete | Missed | ID switch (trước sửa) |
|---|---|---|---|---|
| `[FILL]` (`[FILL]%`) | `[FILL]` (`[FILL]%`) | `[FILL]` (`[FILL]%`) | `[FILL]` | `[FILL]` |

- **3 điểm model bỏ sót:** `[FILL: 1 dòng ngắn gọn]`

---

## Slide 2 — Quy trình & Phân vai *(Phụ trách: Kiên)*
- **Vòng đời thực hiện:** Guideline v0 -> Pre-label -> Round 1 độc lập -> IAA v0 -> Triage + Form -> Guideline v1 -> Round 2 (đổi vai) + QA -> Quyết định.

| Thành viên | Round 1 | Round 2 (Đổi vai) |
|---|---|---|
| **Bảo** (Trưởng nhóm) | Guideline Owner + Data Lead | Reviewer / QA (`team-gold`, `qc2`, `decision`) |
| **Kiên** | Annotator 1 (`clip_01` + 3 clip) | Annotator (`clip_01` theo v1) |
| **Khanh** | Annotator 2 (`clip_01` + 3 clip) | Guideline Owner + Data Lead (`v1`, `changelog`, IAA v1) |
| **Điệp** | Reviewer / QA (`clip_08–09` + chéo) | Annotator (`clip_01` theo v1) |

---

## Slide 3 — Đồng thuận `v0 -> v1` *(Phụ trách: Khanh)*
- **Overlap clip:** `clip_01` (20 frame).

| Chỉ số | `v0` (Kiên–Khanh) | `v1` (Điệp–Kiên) | Chênh lệch |
|---|---|---|---|
| F1 (`IoU >= 0.5`) | `[FILL]` | `[FILL]` | `[FILL]` |
| Độ lệch polyline (px) | `[FILL]` | `[FILL]` | `[FILL]` |
| Cohen's kappa | `[FILL]` | `[FILL]` | `[FILL]` |
| ID switch | `[FILL]` | `[FILL]` | `[FILL]` |
| Flicker rate | `[FILL]` | `[FILL]` | `[FILL]` |

---

## Slide 4 — Edge Case tiêu biểu & Duyệt Form *(Phụ trách: Điệp)*
- **Tổng hợp:** `[FILL: >= 5]` ca trong `edge_cases.csv`; đã gửi `[FILL: >= 3]` Google Form; Coach duyệt: `[FILL]` Approve / `[FILL]` Need info / `[FILL]` Reject.
- **Case 1 (`[FILL: cr_id]`, `[FILL: clip + frame]`):** Bất đồng `[FILL]` -> Quy tắc mới: `[FILL]` *(Status: Approve)*.
- **Case 2 (`[FILL: cr_id]`, `[FILL: clip + frame]`):** Bất đồng `[FILL]` -> Quy tắc mới: `[FILL]` *(Status: `[FILL]`)*.

---

## Slide 5 — Quyết định lô & Bài học *(Phụ trách: Bảo)*
- **QA mẫu (`qc2_sheet.csv`):** `[FILL: >= 60]` nhãn kiểm · Lỗi nặng: `[FILL]` · Lỗi chính: `[FILL]%` · Lỗi nhẹ: `[FILL]`.
- **Quyết định:** **`[FILL: Release / Hold / Rework]`** — `[FILL: 1 câu lý do khớp ngưỡng QC]`.
- **1 bài học cốt lõi của nhóm:** `[FILL: 1 câu ngắn gắn với số liệu thực tế]`.
