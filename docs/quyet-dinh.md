# Quyết định kỹ thuật

| Ngày | Quyết định | Lý do | Ai |
|---|---|---|---|
| 25/10 | Python + **Django 5.2 LTS** (hỗ trợ tới 04/2028), SQLite, Django templates | Thầy cho phép dùng AI nên không cần chọn theo công nghệ đã quen; Django có sẵn ORM, migration, admin, test runner — đủ cho mọi mục đề chấm | Luân |
| 25/10 | **Monolith một ứng dụng, một database** | Đề chấm "use cases integrate in one working system"; tách service chỉ thêm việc | Luân |
| 25/10 | Ánh xạ ba lớp cố định (bảng trong README) | Rubric chấm thiết kế ba lớp; phải có quy ước trước khi vẽ sequence diagram, nếu không hình và code sẽ lệch (rủi ro R5) | Luân |
| 25/10 | **Repository** ở `ordering/data/`, không gọi `Model.objects` từ view | Để "sequence diagram có data access" vẽ được đúng như code chạy | Luân |
| 25/10 | Domain thuần, không import ORM | Kiểm được luật giá và vòng đời mà không cần database → test nhanh, dễ giải thích khi bị hỏi | Luân |
| 25/10 | Thứ tự iteration **risk-first**: #3 trước, #14 lùi tới I4 | UP nói đánh rủi ro kiến trúc sớm; để hai UC nhẹ cuối tháng 11 khi hết sức | Luân |
| 25/10 | Django admin **chỉ** để vận hành, không dùng thay UC #14 | Đề yêu cầu màn hình CRUD do nhóm tự dựng | Luân |
| 25/10 | Giá lưu bằng **số nguyên VND** | Tránh sai số số thực khi cộng dồn tiền | Luân |
| 25/10 | `unit_price` chép vào OrderLine lúc đặt | Giá menu đổi được, đơn cũ phải giữ giá tại thời điểm đặt | Luân |
