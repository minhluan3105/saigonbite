# SaigonBite — Online Food Delivery Hub Platform (OFDH)

Đồ án học phần **Requirements Analysis and Design (RAD)**, Sem01_2627, Team XX.
Võ Minh Luân — 523V0010 · Nguyễn Khánh Duy — 523K0036.

> Trạng thái: **bộ khung Iteration 1**, dựng ngày 25/10/2026. Chưa có use case nào
> hoàn chỉnh. Models và state machine là **nháp v1**, chốt lại ở D2–D3 của I1.

## Chạy thử

Cần **Python 3.11** trở lên (3.9 không chạy được Django 5.2).

```sh
git clone <repo> saigonbite && cd saigonbite
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo
.venv/bin/python manage.py runserver
```

Mở http://localhost:8000 — thấy danh sách hub thì chạy đúng.
Kiểm nhanh bằng máy khác: http://localhost:8000/health/

```sh
.venv/bin/python manage.py test     # 10 test, phải PASS hết
```

## Ba lớp — bảng ánh xạ để viết báo cáo

Đề bài chấm thiết kế ba lớp (view · controller · domain · data access). Django
không tự có tên đó, nên nhóm quy ước cố định như sau. **Sequence diagram và
design class diagram phải ghi đúng tên class/method có thật trong các tệp này.**

| Lớp trong báo cáo | Trong mã nguồn | Được phép làm gì |
|---|---|---|
| View (presentation) | `ordering/templates/ordering/*.html`, `forms.py` | Hiện dữ liệu, nhận nhập liệu |
| Controller | `ordering/views.py`, `ordering/urls.py` | Nhận request, gọi service, chọn template. **Không chứa luật nghiệp vụ, không gọi ORM** |
| Domain | `ordering/domain/` — `pricing.py`, `order_states.py`, `order_service.py` | Toàn bộ luật: giá, voucher, chuyển trạng thái. **Không import model Django** (trừ service cần transaction) |
| Data access | `ordering/data/repositories.py`, `ordering/models.py` | Chỗ duy nhất chạm ORM. `models.py` là bảng DB, repository là object truy cập |

ORM không thay cho phần DB mapping của báo cáo: vẫn phải nộp bảng, PK/FK,
migration và SQL xuất ra từ migration.

## Cấu trúc

```
config/            settings, urls gốc
ordering/
  models.py        persistent classes → bảng (data access)
  data/            repository (data access)
  domain/          luật nghiệp vụ, không phụ thuộc Django ORM
  views.py         controller
  urls.py
  templates/       view
  tests/           test_pricing · test_order_states · test_place_order
  management/commands/seed_demo.py
docs/              quyết định, câu hỏi mở, AI usage log, checkpoint
```

## Use case và chủ sở hữu

| # | Use case | Nhóm | Chủ sở hữu | Iteration |
|---|---|---|---|---|
| 3 | Place an order | (a) ordering | Luân — 523V0010 | I1–I2 |
| 7 | Confirm or reject an incoming order | (b) fulfilment | Luân — 523V0010 | I3 |
| 14 | Manage brands and menu items | (c) CRUD | Duy — 523K0036 | I4 |
| 16 | Produce management reports | (d) report | Duy — 523K0036 | I5 |

Mốc: 31/10 slice chạy · 08/11 #3+#7 tích hợp · 13/11 đủ 4 UC · 15/11 bản Part 2.

## Quy ước làm việc

- Mỗi người commit phần việc của mình. Đề yêu cầu **hơn 10 commit có ý nghĩa**
  mỗi người, chủ yếu ở UC của mình (mục 8 của Requirements).
- Thêm một persistent class mới ⇒ điền luôn bốn ô C/R/U/D của nó trong CRUD matrix.
- Dữ liệu seed **không** được tính là đã có CRUD.
- Dùng AI thì ghi vào `docs/ai-usage-log.md` ngay lúc dùng, không để cuối kỳ dựng lại.
