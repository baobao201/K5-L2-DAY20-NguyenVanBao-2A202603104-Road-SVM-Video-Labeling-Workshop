# Changelog Guideline (v0 -> v1)

> **Quy tắc:** Mọi dòng thay đổi từ `v0` sang `v1` bắt buộc phải trỏ tới một `cr_id` đã gửi qua Google Form ([cr_forms.md](cr_forms.md)) và chờ Coach xác nhận `Approve`. Không sửa guideline miệng.

| Version | `cr_id` | Mục / Lớp thay đổi | Quy tắc cũ (`v0`) | Quy tắc mới (`v1`) | Ảnh hưởng tới nhãn đã gán (số liệu thực tế) | Người cập nhật |
|---|---|---|---|---|---|---|
| `v1.0` | `CR-nhom-01` | `drivable` (Mục 1 & 3) | Ghi chung vùng mặt đường đi được, chưa rõ xe che và làn ngược chiều | Vẽ 1 polygon cùng chiều trùm xuyên xe phía trước (không khoét lỗ); dừng ở dải phân cách/vạch tim vàng, loại làn ngược chiều & dải đỗ xe cố định | 10 track mặt đường trong 10 clip. | Khanh |
| `v1.0` | `CR-nhom-02` | `traffic_sign` (Mục 1 & 3) | Chưa chốt tách/gộp cụm nhiều biển chung cột và biển quay lưng | Mỗi biển trên cùng cột tách 1 box riêng (biển phụ = `auxiliary`); chỉ gán biển thấy rõ mặt trước `>= 12 px`, không gán biển quay lưng | Khoảng 15–20 track trong đề xuất. | Khanh |
| `v1.0` | `CR-nhom-03` | `traffic_light` (Mục 1 & 2.4) | Chưa chốt ngưỡng pixel tối thiểu, bộ đếm giây rời và quầng sáng ban đêm | Chỉ ôm vỏ cụm bóng đèn (không ôm đồng hồ đếm giây & quầng `bloom` đêm); bỏ qua đèn `< 12 px`; đèn lóa gán nhất quán `unknown` | Khoảng 12–18 track trong đề xuất. | Khanh |
| `v1.0` | `CR-nhom-04` | `crosswalk`, `lane` (Mục 2.2 & 3) | Bỏ ngỏ ngưỡng % che một phần và vạch mờ ở giao lộ rộng | Xe che `>= 30%` giữ 1 track vẽ xuyên mặt đường + `occluded=true`; khuất hoàn toàn `<= 3` frame giữ ID, `> 3` frame ngắt; vạch mờ gán khi rõ `>= 20%` | Khoảng 10–15 track trong đề xuất. | Khanh |

Bốn CR chờ Coach duyệt. Số track ảnh hưởng là ước lượng trong Form.
