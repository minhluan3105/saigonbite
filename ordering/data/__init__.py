"""Lớp DATA ACCESS — chỗ duy nhất chạm vào ORM.

models.py khai báo bảng; repositories.py là các object truy cập dữ liệu mà
sequence diagram "có data access" sẽ vẽ. View và domain không tự gọi
MenuItem.objects.filter(...) — gọi qua repository ở đây.
"""
