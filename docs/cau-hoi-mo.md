# Câu hỏi mở — đồng bộ với Assumption Log trong proposal

Chưa có câu trả lời thì giữ **Pending**, không ghi là giảng viên đã xác nhận.

| ID | Giả định đang dùng trong code | Ở đâu trong code | Trạng thái |
|---|---|---|---|
| AS-01 | Phí giao theo bậc: ≤3km 15.000 · ≤6km 25.000 · ≤10km 35.000; quá 10km từ chối | `domain/pricing.py` | Pending — câu 3 Q&A |
| AS-02 | Hub ngừng nhận đơn khi đạt 80% công suất; công suất tính theo đơn PLACED/CONFIRMED/PREPARING | `domain/place_order.py` (`Hub.busy_threshold`) | Pending — câu 3 Q&A |
| AS-03 | Mỗi đơn nhiều nhất một voucher | `domain/pricing.py` | **Case study đã xác nhận** |
| AS-04 | Thanh toán và thông báo mô phỏng sau một interface | `data/gateways.py` (từ chối online > 1.000.000 để demo) | Pending — câu 5 Q&A |
| AS-05 | #16 làm 2 báo cáo: sales + hub workload; bỏ delivery performance | chưa dựng, I5 | Pending — câu 2 Q&A |
| AS-06 | Supporting UC được phép khép CRUD matrix | — | Pending — câu 1 Q&A |
| AS-07 | Món đã có đơn tham chiếu thì archive, không xóa | `models.py` `status = ARCHIVED`, FK `PROTECT` | Pending — câu 4 Q&A |
| AS-08 | Khách chỉ hủy được khi đơn ở PLACED hoặc CONFIRMED | `domain/order_states.py` | Pending |

Thay đổi một giả định ⇒ sửa code, sửa test, sửa hình trong báo cáo, và ghi ngày
cùng người xác nhận vào Assumption Log.

Thêm 29/11 (Sprint 2): A-06 quiet-hub −10.000 khi tải < 30% và A-10 phụ phí 10.000 khi tạm tính < 50.000 nằm ở `domain/pricing.py`; A-09 quá 5 phút là Overdue ở `domain/order_intake.py`. Đều Pending.
