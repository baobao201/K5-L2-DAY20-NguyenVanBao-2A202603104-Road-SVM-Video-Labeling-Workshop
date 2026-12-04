# Báo cáo đánh giá Pre-label (Task 2)

**Clip thử nghiệm** `clip_08`, giao lộ ban ngày, 20 frame ở 5 fps. Số frame trong báo cáo theo CVAT, từ `0` đến `19`. Đánh giá pilot dựa trên ảnh video và XML do model tạo trước khi sửa. Bản xuất ngày 04/12/2026 ghi lại trạng thái các task trong project `day20` trên CVAT local.

## 1. Model đã chạy

| Lớp | Model được chọn | Giới hạn quan sát được |
|---|---|---|
| `lane` | Mask2Former Swin-L Mapillary Vistas, tâm vùng sơn chuyển thành polyline | Có thể lẫn mũi tên với vạch làn hoặc tách vạch khi xe che. `style` ban đầu dùng giá trị mặc định `solid`. |
| `drivable` | Mask2Former, hợp vùng mặt đường và phần vạch sơn thành polygon | Bắt được mặt đường bên phải từ đầu clip, nhưng mép vùng vẫn khoét theo bóng xe và có đoạn nhảy. |
| `crosswalk` | Mask2Former, gộp vùng vạch qua đường và chuyển thành polygon | Có đoạn chỉ bắt một phần vạch hoặc nhận nhầm vạch ngang. |
| `traffic_light` | Mask2Former tạo box từ mask. HSV gợi ý màu khi các lần nhận liên tiếp đồng ý. | Dễ lẫn bảng đếm ngược với đầu đèn. Vùng màu nhỏ hoặc nhiều màu được đặt `unknown`. |
| `traffic_sign` | Mask2Former, box từ mask mặt trước biển báo | `group=indication` là mặc định của schema và cần đối chiếu biển thực tế. |

Checkpoint `facebook/mask2former-swin-large-mapillary-vistas-panoptic`, revision `b9a3e9eb06a6477a741c98cf91cfca11e620e59d`. Pilot chạy suy luận trên cả 20 frame ở cạnh ngắn 544 px. Các clip còn lại dùng cạnh ngắn 416 px, suy luận mỗi 3 frame và ở frame cuối, rồi nội suy hình học giữa các lần nhận. [Model card](https://huggingface.co/facebook/mask2former-swin-large-mapillary-vistas-panoptic)

Thư mục [prelabels](prelabels) có 10 XML cho 200 frame và 353 track đề xuất, gồm 58 `lane`, 10 `drivable`, 29 `crosswalk`, 87 `traffic_light` và 169 `traffic_sign`. Kiểm tra cục bộ đã đối chiếu số frame, kích thước, tên lớp, hình học và giá trị thuộc tính của từng XML với MP4 và schema.

Bản so sánh YOLOP + YOLO26n-seg cục bộ cũng đã chạy đủ 10 clip cho bốn lớp vạch làn, vùng xe chạy, đèn và biển. Trên `clip_08` bản này sinh 23 track và bỏ sót phần mặt đường bên phải ở đầu clip. [YOLOP](https://github.com/hustvl/YOLOP)

## 2. Rà 10 track đầu của `clip_08`

| ID XML | Lớp | Quyết định sơ bộ | Ghi chú |
|---|---|---|---|
| 0 | `traffic_light` | `edit` | Box ở cụm đèn tối bên trái chỉ xuất hiện ở frame 0. Cần xem lại độ ôm và vòng đời. |
| 1 | `traffic_sign` | `delete` | Box khoanh bảng đỏ cạnh hàng rào, lệch khỏi cụm biển giao thông. |
| 2 | `traffic_light` | `edit` | Frame 0 ôm cả bộ đếm. Track mất sau frame 1 và đầu đèn xanh xuất hiện lại với ID 61. |
| 3 | `traffic_sign` | `edit` | Biển tròn viền đỏ bên phải cần `prohibition` và cần nối theo các frame còn thấy biển. |
| 4 | `traffic_light` | `edit` | Cùng cụm đèn đỏ ngang qua clip. Frame 0 và 9 còn `unknown` dù thấy đèn đỏ. |
| 5 | `traffic_light` | `delete` | Box frame 0 nằm trên cột, sang frame 1 nhảy qua cụm đèn khác. |
| 6 | `traffic_sign` | `edit` | Frame 0 gộp biển cấm đi ngược chiều và biển hiệu lệnh bên dưới. Box trên cần `prohibition`. |
| 7 | `traffic_sign` | `edit` | Box biển xanh bên phải ôm cả đèn xanh ở frame 0. |
| 8 | `drivable` | `edit` | Chỉnh mép vùng sát lề và xử lý các chỗ bị xe che, rõ nhất tại frame 0, 9, 19. |
| 9 | `crosswalk` | `edit` | Polygon chỉ khoanh một đoạn vạch giữa hai xe. Cần xem cả vùng vạch theo phối cảnh. |

| Chỉ số | Kết quả sơ bộ |
|---|---:|
| Giữ nguyên (`accept`) | 0/10 · 0% |
| Sửa (`edit`) | 8/10 · 80% |
| Xóa (`delete`) | 2/10 · 20% |
| Ca bỏ sót (`missed`) ghi nhận | Ít nhất 3 tại các vị trí bên dưới |
| ID switch liền frame xác nhận trước khi sửa | 1 · biển xanh bên trái đổi ID 50 → 57 ở frame 7 → 8 |

Pilot có 122 track tổng cộng. Script QC báo 1 nghi vấn QCV-21, 4 cờ QCV-22, 83 cờ QCV-23 và 0 cờ QCV-24. Ca 50 → 57 đã được đối chiếu trên ảnh. Cụm đèn xanh 2/61 có khoảng đứt do mất phát hiện, nên được ghi riêng trong nhận xét track 2.

## 3. Ba chỗ model bỏ sót

1. `clip_08`, frame 6–10, `crosswalk`. Vùng các sọc lớn ở giữa phần mặt đường trước xe chưa được bao đủ. Frame 9 chỉ bắt một mảnh bên phải gần xe máy.
2. `clip_08`, frame 0, `traffic_light`. Đầu đèn xanh ở cột bên phải chưa có box đèn riêng. Box biển xanh ID 7 chồng lên bóng đèn.
3. `clip_08`, frame 3, `lane`. Đoạn vạch trắng liền ở giữa lệch trái, kéo từ mép dưới ảnh về gần xe đen, không có polyline.

Các ca `EC-06` đến `EC-08` nằm trong [edge_cases.csv](edge_cases.csv).

## 4. Đề xuất cho Round 1

Dùng Mask2Former để lấy hình học ban đầu cho năm lớp, ưu tiên kiểm lại mép `drivable`, vạch sang đường bị đứt và các cụm đèn, biển có nhiều ID.

Vì cả 10 track mẫu đều cần sửa hoặc xóa, từng người rà toàn bộ track và thuộc tính trong CVAT trước khi xuất bản Round 1.

## 5. Kết quả xuất 10 clip từ CVAT

CVAT xuất 10 XML ở định dạng **CVAT for video 1.1**, mỗi file gồm 20 frame. Chín task dùng MP4. Task `clip_08` dùng chuỗi 20 ảnh. `clip_10` có kích thước 1280 × 718 px và các clip còn lại có kích thước 1280 × 720 px.

| Clip | `lane` | `drivable` | `crosswalk` | `traffic_light` | `traffic_sign` | Tổng track |
|---|---:|---:|---:|---:|---:|---:|
| [clip_01](cvat_export/prelabel_clip_01.xml) | 2 | 1 | 1 | 0 | 10 | 14 |
| [clip_02](cvat_export/prelabel_clip_02.xml) | 0 | 1 | 0 | 12 | 9 | 22 |
| [clip_03](cvat_export/prelabel_clip_03.xml) | 1 | 1 | 3 | 0 | 19 | 24 |
| [clip_04](cvat_export/prelabel_clip_04.xml) | 11 | 1 | 0 | 1 | 10 | 23 |
| [clip_05](cvat_export/prelabel_clip_05.xml) | 2 | 1 | 3 | 0 | 3 | 9 |
| [clip_06](cvat_export/prelabel_clip_06.xml) | 10 | 1 | 0 | 0 | 4 | 15 |
| [clip_07](cvat_export/prelabel_clip_07.xml) | 9 | 1 | 0 | 0 | 9 | 19 |
| [clip_08](cvat_export/prelabel_clip_08.xml) | 13 | 1 | 12 | 50 | 46 | 122 |
| [clip_09](cvat_export/prelabel_clip_09.xml) | 7 | 1 | 0 | 0 | 7 | 15 |
| [clip_10](cvat_export/prelabel_clip_10.xml) | 0 | 1 | 5 | 24 | 41 | 71 |
| **Tổng** | **55** | **10** | **24** | **87** | **158** | **334** |

So với 353 track do model tạo, bản CVAT có ít hơn 19 track, đều ở `clip_01` (33 → 14 thẻ `<track>` trong XML; trong đó 2 track `#8` và `#10` toàn bộ keyframe đều `outside="1"`, nên số track hoạt động thực tế của `clip_01` là **12 track** và tổng 10 clip là **332 track active**). Kiểm tra định dạng xác nhận đủ 200 frame, đúng năm lớp, hình học khớp với lớp và các giá trị thuộc tính nằm trong schema Road v2.0.

Quét [check_tracks.py](../scripts/check_tracks.py) trên các file xuất ghi nhận 4 cờ QCV-21, 4 cờ QCV-22, 333 cờ QCV-23 và 0 cờ QCV-24. `clip_01` và `clip_08` có nhiều cờ hình học QCV-23 nhất, lần lượt là 85 và 83. Các cờ là vị trí cần đối chiếu với video khi rà nhãn.

## 6. Đối chiếu sửa tay thực tế trên 2 overlap clip (`clip_01` & `clip_10`)

Chạy [prelabel_acceptance.py](../scripts/prelabel_acceptance.py) giữa XML pre-label trên CVAT và hai bản sửa tay độc lập của Điệp ([lab20_clip_01_diep_v1.xml](cvat_export/lab20_clip_01_diep_v1.xml) và [lab20_clip_10_diep_v1.xml](cvat_export/lab20_clip_10_diep_v1.xml)) cho kết quả thực tế như sau:

| Overlap clip | Phạm vi đo | Accept | Edit | Delete | Missed (model bỏ sót) | ID switch trước sửa |
|---|---|---:|---:|---:|---:|---:|
| `clip_01` (ban ngày) | 10 track đầu (`prelabel_clip_01.xml`) | `0` (`0.0%`) | `7` (`70.0%`) | `3` (`30.0%`) | `0` | `0` |
| `clip_01` (ban ngày) | Toàn bộ 12 track active (`→ 7` track sạch) | `0` (`0.0%`) | `7` (`58.3%`) | `5` (`41.7%`) | `0` | `0` |
| `clip_10` (ban đêm) | 10 track đầu (`prelabel_clip_10.xml`) | `1` (`10.0%`) | `6` (`60.0%`) | `3` (`30.0%`) | `3` (`#11 crosswalk`, `#12/#13 traffic_light`) | `1` |
| `clip_10` (ban đêm) | Toàn bộ 71 track (`→ 17` track sạch — Điệp) | `3` (`4.2%`) | `36` (`50.7%`) | `32` (`45.1%`) | `3` (`#11 crosswalk`, `#12/#13 traffic_light`) | **`25`** |
| `clip_01` (ban ngày) | Toàn bộ 12 track active (`→ 6` track sạch — Khanh) | `0` (`0.0%`) | `6` (`50.0%`) | `6` (`50.0%`) | `0` | `0` |
| `clip_10` (ban đêm) | Toàn bộ 71 track (`→ 13` track sạch — Khanh) | `0` (`0.0%`) | `32` (`45.1%`) | `39` (`54.9%`) | `2` (`#2 crosswalk`, `#4 traffic_light`) | **`21`** |
| `clip_10` (ban đêm) | Toàn bộ 71 track (`→ 16` track sạch — Bảo) | `0` (`0.0%`) | `38` (`53.5%`) | `33` (`46.5%`) | `4` (`#2 crosswalk`, `#3/#13/#14 traffic_light`) | **`26`** |
| `clip_09` (ban ngày) | Toàn bộ 15 track (`→ 5` track sạch — Bảo) | `2` (`13.3%`) | `6` (`40.0%`) | `7` (`46.7%`) | `0` | **`3`** |
| `clip_05..07` (3 clip riêng) | Gộp `9+15+19 = 43` track (`→ 16` track sạch — Khanh) | `0` (`0.0%`) | `24` (`55.8%`) | `19` (`44.2%`) | `2` (`clip_05 #1 crosswalk`, `clip_06 #2 lane`) | **`10`** (`1` / `5` / `4`) |

Kết quả thực chứng trên cảnh ban đêm `clip_10` (cả Điệp, Khanh và Bảo đều phải sửa `45.1%–53.5%`, xóa `45.1%–54.9%` và xử lý `21–26` ID switch) cùng 3 clip riêng `clip_05..07` (43 track phải sửa `55.8%`, xóa `44.2%`, `0%` accept nguyên vẹn) khẳng định pre-label học trên dữ liệu nước ngoài bị phân mảnh nghiêm trọng, chứng minh nhóm không accept mù pre-label. *(Ghi chú: file XML của Khanh ở `33a3c5a` đã gỡ tạm ở `5e7eb14` để export lại).*
