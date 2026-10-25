"""Django admin chỉ để vận hành và xem nhanh dữ liệu khi phát triển.

Theo yêu cầu đề bài, phần CRUD được chấm phải là màn hình do nhóm tự dựng
(UC #14), KHÔNG được dùng admin thay cho nó.
"""

from django.contrib import admin

from ordering.models import Brand, Customer, Hub, MenuItem, Order, OrderLine, Voucher

admin.site.register([Hub, Brand, MenuItem, Customer, Voucher, Order, OrderLine])
