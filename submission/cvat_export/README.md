# Hướng dẫn lưu file trong `cvat_export/`

Tất cả file xuất từ CVAT phải dùng định dạng **CVAT for video 1.1** (`.xml`).

Các file `prelabel_clip_01.xml` đến `prelabel_clip_10.xml` là bản xuất Task 2 từ project `day20` ngày 04/12/2026 (`332` track active / `334` thẻ XML). Xem chi tiết trong [báo cáo pre-label](../prelabel_report.md#5-kết-quả-xuất-10-clip-từ-cvat).

## Danh sách file sửa tay, bản sạch Round 2 & `team_gold` hiện có trên disk (`13` file)

| File XML | Vai trò / Clip | Người thực hiện | Số track active | Kiểm tra `check_tracks.py` |
|---|---|---|---|---|
| `lab20_clip_01_diep_v1.xml` | Overlap 1 (`clip_01`, `v1`) | Điệp | `7` | `0 QCV-21/22/24`, `46 QCV-23` |
| `team_gold_clip_01.xml` | Bản chuẩn nhóm `clip_01` | Bảo (adjudicate từ Điệp `v1`) | `7` | `0 QCV-21/22/24`, `46 QCV-23` |
| `lab20_clip_02_clean.xml` | Clip riêng `clip_02` (Round 2) | Kiên + `clean_tracks.py` | `22` | `0 QCV-21/22/24`, `11 QCV-23` |
| `lab20_clip_03_clean.xml` | Clip riêng `clip_03` (Round 2) | Kiên + `clean_tracks.py` | `21` | `0 QCV-21/22/24`, `13 QCV-23` |
| `lab20_clip_04_clean.xml` | Clip riêng `clip_04` (Round 2) | Kiên + `clean_tracks.py` | `20` | `0 QCV-21/22/24`, `29 QCV-23` |
| `lab20_clip_05_clean.xml` | Clip riêng `clip_05` (Round 2) | Khanh + `clean_tracks.py` | `9` | `0 QCV-21/22/24`, `16 QCV-23` |
| `lab20_clip_06_clean.xml` | Clip riêng `clip_06` (Round 2) | Bảo (`clean_tracks.py`, sửa `S33`, `S34`) | `12` | `0 QCV-21/22/24`, `31 QCV-23` |
| `lab20_clip_07_clean.xml` | Clip riêng `clip_07` (Round 2) | Bảo (`clean_tracks.py`, sửa `S41`) | `18` | `0 QCV-21/22/24`, `32 QCV-23` |
| `lab20_clip_08_clean.xml` | Clip riêng `clip_08` (Round 2) | Bảo (`clean_tracks.py`, sửa `S49..S54`) | `37` | `0 QCV-21/22/24`, `83 QCV-23` |
| `lab20_clip_09_bao.xml` | Clip riêng `clip_09` (review trực quan) | Bảo (`--clip09-review`) | `5` | `0 QCV-21/22/24`, `22 QCV-23` |
| `lab20_clip_10_diep_v1.xml` | Overlap 2 (`clip_10`, `v1`) | Điệp | `17` | `0 QCV-21/22/24`, `89 QCV-23` |
| `nhomX_clip_10_bao.xml` | Overlap 2 (`clip_10`, `v1`) | Bảo | `16` | `0 QCV-21/22/24`, `99 QCV-23` |
| `team_gold_clip_10.xml` | Bản chuẩn nhóm `clip_10` | Bảo (adjudicate từ Bảo `clip_10`) | `16` | `0 QCV-21/22/24`, `99 QCV-23` |

*(Ghi chú: 7 file XML của Khanh từ commit `33a3c5a` đã được Khanh gỡ tạm ở commit `5e7eb14` `"xoa clip XML sai"` để export lại; còn thiếu bản sửa tay độc lập của Kiên trên `clip_01`/`clip_10`).*

## Quy ước đặt tên file

- **2 Overlap clip (`clip_01` ngày & `clip_10` đêm):**
  - Round 1 (`v0`): `lab20_clip_01_kien_v0.xml`, `lab20_clip_01_khanh_v0.xml`, `lab20_clip_10_kien_v0.xml`, `lab20_clip_10_khanh_v0.xml`
  - Round 2 (`v1`): `lab20_clip_01_diep_v1.xml`, `lab20_clip_01_khanh_v1.xml`, `lab20_clip_01_kien_v1.xml`, `lab20_clip_10_diep_v1.xml`, `lab20_clip_10_khanh_v1.xml`, `lab20_clip_10_kien_v1.xml`
  - Bản chuẩn nhóm (Reviewer adjudicate): `team-gold.xml` (hoặc `team-gold_clip_01.xml`, `team-gold_clip_10.xml`)
- **8 Clip riêng (`clip_02` .. `clip_09`):**
  - `lab20_clip_02_kien.xml` .. `lab20_clip_04_kien.xml`
  - `lab20_clip_05_khanh.xml` .. `lab20_clip_07_khanh.xml`
  - `lab20_clip_08_diep.xml`, `lab20_clip_09_bao.xml`
