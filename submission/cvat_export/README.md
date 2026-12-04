# Hướng dẫn lưu file trong `cvat_export/`

Tất cả file xuất từ CVAT phải dùng định dạng **CVAT for video 1.1** (`.xml`).

Các file `prelabel_clip_01.xml` đến `prelabel_clip_10.xml` là bản xuất Task 2 từ project `day20` ngày 04/12/2026. Xem số track và kết quả quét QC trong [báo cáo pre-label](../prelabel_report.md#5-kết-quả-xuất-10-clip-từ-cvat).

Các file sửa tay đã hoàn thiện hiện có trong thư mục này:
- `lab20_clip_01_diep_v1.xml` (Overlap 1 ban ngày — Điệp sửa tay, 7 track sạch, 0 lỗi chính)
- `lab20_clip_10_diep_v1.xml` (Overlap 2 ban đêm — Điệp sửa tay, 17 track sạch, 0 lỗi chính)

## Quy ước đặt tên file

- **2 Overlap clip (`clip_01` ngày & `clip_10` đêm):**
  - Round 1 (`v0`): `lab20_clip_01_kien_v0.xml`, `lab20_clip_01_khanh_v0.xml`, `lab20_clip_10_kien_v0.xml`, `lab20_clip_10_khanh_v0.xml`
  - Round 2 (`v1`): `lab20_clip_01_diep_v1.xml`, `lab20_clip_01_kien_v1.xml`, `lab20_clip_10_diep_v1.xml`, `lab20_clip_10_kien_v1.xml`
  - Bản chuẩn nhóm (Reviewer adjudicate): `team-gold.xml` (hoặc `team-gold_clip_01.xml`, `team-gold_clip_10.xml`)
- **8 Clip riêng (`clip_02` .. `clip_09`):**
  - `lab20_clip_02_kien.xml` .. `lab20_clip_04_kien.xml`
  - `lab20_clip_05_khanh.xml` .. `lab20_clip_07_khanh.xml`
  - `lab20_clip_08_diep.xml`, `lab20_clip_09_bao.xml`
