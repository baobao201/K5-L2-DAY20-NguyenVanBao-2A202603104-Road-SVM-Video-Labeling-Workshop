# Hướng dẫn lưu file trong `cvat_export/`

Tất cả file xuất từ CVAT phải dùng định dạng **CVAT for video 1.1** (`.xml`).

Các file `prelabel_clip_01.xml` đến `prelabel_clip_10.xml` là bản xuất Task 2 từ project `day20` ngày 04/12/2026 (`332` track active / `334` thẻ XML). Xem chi tiết trong [báo cáo pre-label](../prelabel_report.md#5-kết-quả-xuất-10-clip-từ-cvat).

## Danh sách file sửa tay đã hoàn thiện (`9` file)

| File XML | Vai trò / Clip | Annotator | Số track active | Kiểm tra `check_tracks.py` |
|---|---|---|---:|---|
| `lab20_clip_01_diep_v1.xml` | Overlap 1 (`clip_01`, `v1`) | Điệp | `7` | `0 QCV-21/22/24`, `46 QCV-23` |
| `lab20_clip_10_diep_v1.xml` | Overlap 2 (`clip_10`, `v1`) | Điệp | `17` | `0 QCV-21/22/24`, `89 QCV-23` |
| `lab20_clip_01_khanh_v0.xml` | Overlap 1 (`clip_01`, `v0`) | Khanh | `8` | `0 QCV-21/22/24`, `55 QCV-23` |
| `lab20_clip_01_khanh_v1.xml` | Overlap 1 (`clip_01`, `v1`) | Khanh | `6` | `0 QCV-21/22/24`, `48 QCV-23` |
| `lab20_clip_10_khanh_v0.xml` | Overlap 2 (`clip_10`, `v0`) | Khanh | `10` | `0 QCV-21/22/24`, `58 QCV-23` |
| `lab20_clip_10_khanh_v1.xml` | Overlap 2 (`clip_10`, `v1`) | Khanh | `13` | `0 QCV-21/22/24`, `60 QCV-23` |
| `lab20_clip_05_khanh.xml` | Clip riêng `clip_05` | Khanh | `3` | `0 QCV-21/22/23/24` |
| `lab20_clip_06_khanh.xml` | Clip riêng `clip_06` | Khanh | `6` | `0 QCV-21/22/23/24` *(đã sửa `S33`, `S34`)* |
| `lab20_clip_07_khanh.xml` | Clip riêng `clip_07` | Khanh | `7` | `0 QCV-21/22/24`, `15 QCV-23` *(biển gần, đã sửa `S41`, `S44`)* |

*(Còn chờ bổ sung từ các thành viên khác: `lab20_clip_02..04_kien.xml`, `lab20_clip_01/10_kien_v0/v1.xml`, `lab20_clip_08_diep.xml`, `lab20_clip_09_bao.xml` và `team-gold.xml` của Bảo).*

## Quy ước đặt tên file

- **2 Overlap clip (`clip_01` ngày & `clip_10` đêm):**
  - Round 1 (`v0`): `lab20_clip_01_kien_v0.xml`, `lab20_clip_01_khanh_v0.xml`, `lab20_clip_10_kien_v0.xml`, `lab20_clip_10_khanh_v0.xml`
  - Round 2 (`v1`): `lab20_clip_01_diep_v1.xml`, `lab20_clip_01_khanh_v1.xml`, `lab20_clip_01_kien_v1.xml`, `lab20_clip_10_diep_v1.xml`, `lab20_clip_10_khanh_v1.xml`, `lab20_clip_10_kien_v1.xml`
  - Bản chuẩn nhóm (Reviewer adjudicate): `team-gold.xml` (hoặc `team-gold_clip_01.xml`, `team-gold_clip_10.xml`)
- **8 Clip riêng (`clip_02` .. `clip_09`):**
  - `lab20_clip_02_kien.xml` .. `lab20_clip_04_kien.xml`
  - `lab20_clip_05_khanh.xml` .. `lab20_clip_07_khanh.xml`
  - `lab20_clip_08_diep.xml`, `lab20_clip_09_bao.xml`
