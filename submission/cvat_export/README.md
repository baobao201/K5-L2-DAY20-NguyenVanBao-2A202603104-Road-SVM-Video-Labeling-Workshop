# Hướng dẫn lưu file trong `cvat_export/`

Tất cả file xuất từ CVAT phải dùng định dạng **CVAT for video 1.1** (`.xml`).

Các file `prelabel_clip_01.xml` đến `prelabel_clip_10.xml` là bản xuất Task 2 từ project `day20` ngày 04/12/2026 (`332` track active / `334` thẻ XML). Xem chi tiết trong [báo cáo pre-label](../prelabel_report.md#5-kết-quả-xuất-10-clip-từ-cvat).

## Danh sách file sửa tay & bản chuẩn nhóm hiện có trên disk (`12` file)

| File XML | Vai trò / Clip | Người tạo | Số track active | Kiểm tra `check_tracks.py` |
|---|---|---|---|---|
| `lab20_clip_01_diep_v1.xml` | Overlap 1 (`clip_01`, `v1`) | Điệp | `7` | `0 QCV-21/22/24`, `46 QCV-23` |
| `team_gold_clip_01.xml` | Bản chuẩn nhóm `clip_01` | Bảo (adjudicate từ Điệp `v1`) | `7` | `0 QCV-21/22/24`, `46 QCV-23` |
| `lab20_clip_10_diep_v1.xml` | Overlap 2 (`clip_10`, `v1`) | Điệp | `17` | `0 QCV-21/22/24`, `89 QCV-23` |
| `nhomX_clip_10_bao.xml` | Overlap 2 (`clip_10`, `v1`) | Bảo | `16` | `0 QCV-21/22/24`, `99 QCV-23` |
| `team_gold_clip_10.xml` | Bản chuẩn nhóm `clip_10` | Bảo (adjudicate từ Bảo `clip_10`) | `16` | `0 QCV-21/22/24`, `99 QCV-23` |
| `lab20_clip_01_khanh_v0.xml` | Overlap hồi cứu (`clip_01`) | Khanh (AI hỗ trợ) | `7` | `QCV-21/22/23/24 = 0/0/64/0` |
| `lab20_clip_01_khanh_v1.xml` | Overlap `v1` (`clip_01`) | Khanh (AI hỗ trợ) | `7` | `QCV-21/22/23/24 = 0/0/64/0` |
| `lab20_clip_05_khanh.xml` | Clip riêng (`clip_05`) | Khanh (AI hỗ trợ) | `3` | `QCV-21/22/23/24 = 0/0/10/0` |
| `lab20_clip_06_khanh.xml` | Clip riêng (`clip_06`) | Khanh (AI hỗ trợ) | `6` | `QCV-21/22/23/24 = 0/0/15/0` |
| `lab20_clip_07_khanh.xml` | Clip riêng (`clip_07`) | Khanh (AI hỗ trợ) | `6` | `QCV-21/22/23/24 = 0/0/34/0` |
| `lab20_clip_10_khanh_v0.xml` | Overlap hồi cứu (`clip_10`) | Khanh (AI hỗ trợ) | `9` | `QCV-21/22/23/24 = 0/0/54/0` |
| `lab20_clip_10_khanh_v1.xml` | Overlap `v1` (`clip_10`) | Khanh (AI hỗ trợ) | `9` | `QCV-21/22/23/24 = 0/0/54/0` |

Bảy XML mang tên Khanh được gán lại với trợ giúp AI từ frame gốc sau khi bộ cũ ở `33a3c5a` bị rút tại `5e7eb14`. Tên tệp chỉ phần việc được giao. Hai bản v0 là bản dựng lại hồi cứu từ cùng lượt rà ảnh, chưa có cặp người gán độc lập của Round 1. Bản v1 áp dụng ngưỡng chiều cao 12 px khi mở track đèn và biển.

*(Còn chờ bổ sung từ Kiên và clip riêng `clip_02..04, 08..09` của các thành viên khác).*

## Quy ước đặt tên file

- **2 Overlap clip (`clip_01` ngày & `clip_10` đêm):**
  - Round 1 (`v0`): `lab20_clip_01_kien_v0.xml`, `lab20_clip_01_khanh_v0.xml`, `lab20_clip_10_kien_v0.xml`, `lab20_clip_10_khanh_v0.xml`
  - Round 2 (`v1`): `lab20_clip_01_diep_v1.xml`, `lab20_clip_01_khanh_v1.xml`, `lab20_clip_01_kien_v1.xml`, `lab20_clip_10_diep_v1.xml`, `lab20_clip_10_khanh_v1.xml`, `lab20_clip_10_kien_v1.xml`
  - Bản chuẩn nhóm (Reviewer adjudicate): `team-gold.xml` (hoặc `team-gold_clip_01.xml`, `team-gold_clip_10.xml`)
- **8 Clip riêng (`clip_02` .. `clip_09`):**
  - `lab20_clip_02_kien.xml` .. `lab20_clip_04_kien.xml`
  - `lab20_clip_05_khanh.xml` .. `lab20_clip_07_khanh.xml`
  - `lab20_clip_08_diep.xml`, `lab20_clip_09_bao.xml`
