# Generative AI Usage Log

Đề bài mục 9: mỗi lần dùng AI ghi một dòng — công cụ và ngày, mục đích, tóm tắt
prompt, giữ gì / đổi gì, kiểm bằng cách nào. Giữ nguyên prompt và output đầy đủ
để nộp trong 48 giờ nếu được yêu cầu. Hình và văn bản do AI sinh phải gắn nhãn.
Chủ sở hữu use case phải tự giải thích được mọi model nộp dưới tên mình.

| Ngày | Công cụ | Mục đích | Tóm tắt prompt | Giữ / đổi | Kiểm bằng cách nào | Ai |
|---|---|---|---|---|---|---|
| 25/10 | Claude (Opus) | Dựng bộ khung Django cho Iteration 1: cấu trúc ba lớp, models nháp v1, luật giá, state machine, seed, 10 test | "Dựng sẵn repo và Django skeleton cho Iteration 1" kèm bối cảnh đề bài và proposal | Giữ toàn bộ cấu trúc; models và state machine đánh dấu **nháp v1**, sẽ chốt lại ở D2–D3 sau khi tự làm domain model | Chạy `manage.py check` (0 issue), `manage.py test` (10/10 pass), mở 3 trang trên trình duyệt thấy dữ liệu thật | Luân |
| 29/11 | Claude (Opus 5.5, Claude Code) | Sprint 2 / Part 3: refactor code to the final DCDs and sequence diagrams of UC3 and UC7; persistent classes from the final domain model; controllers, views, seed data, 15 test cases from post-conditions; SQL export and test-report scripts | "Implement UC3 and UC7 to match the Part 2 design (class/method names traceable from the sequence diagrams), three layers kept apart, tests from post-conditions, export SQL and evidence" with the Part 2 models and lecturer's Chapter 12/13 as context | Kept the three-layer structure of 25/10; rewrote models (12 classes), domain services, repositories, controllers and templates; differences from the design listed in `docs/design-to-code.md` §4 | `manage.py test ordering` 15/15 pass on a fresh DB; walked UC3 → UC7 in Chrome with screenshots; read the diff | Luân (owner must review and be able to explain) |

> Dòng tiếp theo thêm ngay lúc dùng AI, không để cuối kỳ dựng lại lịch sử.
