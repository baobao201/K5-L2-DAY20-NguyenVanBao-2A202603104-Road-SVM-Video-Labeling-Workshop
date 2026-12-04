# Hướng dẫn lưu file trong `cvat_export/`

Tất cả file xuất từ CVAT phải dùng định dạng **CVAT for video 1.1** (`.xml`).

Các file `prelabel_clip_01.xml` đến `prelabel_clip_10.xml` là bản xuất Task 2 từ project `day20` ngày 04/12/2026. Xem số track và kết quả quét QC trong [báo cáo pre-label](../prelabel_report.md#5-kết-quả-xuất-10-clip-từ-cvat).

## Quy ước đặt tên file

- **Overlap clip (`clip_01`):**
  - Round 1 (`v0`): `nhomX_clip_01_kien_v0.xml`, `nhomX_clip_01_khanh_v0.xml`
  - Round 2 (`v1`): `nhomX_clip_01_diep_v1.xml`, `nhomX_clip_01_kien_v1.xml`
  - Bản chuẩn nhóm (Reviewer adjudicate): `team-gold.xml`
- **Clip riêng (`clip_02` .. `clip_10`):**
  - `nhomX_clip_02_kien.xml` .. `nhomX_clip_04_kien.xml`
  - `nhomX_clip_05_khanh.xml` .. `nhomX_clip_07_khanh.xml`
  - `nhomX_clip_08_diep.xml`, `nhomX_clip_09_diep.xml`
  - `nhomX_clip_10_bao.xml`

*(Thay `nhomX` bằng tên/mã nhóm của lớp.)*
