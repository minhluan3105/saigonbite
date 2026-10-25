"""Lớp DATA ACCESS — ánh xạ persistent class sang bảng.

NHÁP v1 (25/10/2026). Chốt lại ở D2 sau khi xong domain model, và mỗi lần
thêm một lớp persistent ở đây thì phải điền luôn bốn ô C/R/U/D của nó trong
CRUD matrix — đó là rủi ro R2 trong proposal.

Quy ước: lớp này CHỈ khai báo cấu trúc và ràng buộc. Mọi luật nghiệp vụ
(giá, voucher, chuyển trạng thái) nằm ở ordering/domain/, không nằm ở đây.
"""

from django.db import models


class Hub(models.Model):
    """Bếp mây. Chỉ nấu để giao, mỗi hub phục vụ nhiều brand."""

    name = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    capacity_units = models.PositiveIntegerField(
        default=20, help_text="Sức chứa bếp, tính bằng số đơn đang xử lý được cùng lúc."
    )
    is_archived = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.district})"


class Brand(models.Model):
    """Thương hiệu chỉ tồn tại trên mạng (phở, bánh mì, salad...)."""

    name = models.CharField(max_length=100, unique=True)
    hubs = models.ManyToManyField(Hub, related_name="brands")
    is_archived = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    """Món của một brand tại một hub. Giá và tình trạng còn hàng theo từng hub."""

    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="menu_items")
    hub = models.ForeignKey(Hub, on_delete=models.PROTECT, related_name="menu_items")
    name = models.CharField(max_length=120)
    price = models.PositiveIntegerField(help_text="VND, số nguyên.")
    is_available = models.BooleanField(default=True)
    is_archived = models.BooleanField(
        default=False, help_text="AS-07: lưu trữ chứ không xóa, vì đơn cũ còn tham chiếu."
    )

    class Meta:
        unique_together = [("brand", "hub", "name")]

    def __str__(self):
        return f"{self.name} — {self.brand} @ {self.hub.name}"


class Customer(models.Model):
    """Khách địa phương hoặc khách du lịch — thông tin đăng ký khác nhau."""

    LOCAL = "LOCAL"
    TOURIST = "TOURIST"
    TYPE_CHOICES = [(LOCAL, "Local customer"), (TOURIST, "Foreign tourist")]

    full_name = models.CharField(max_length=120)
    customer_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default=LOCAL)
    phone = models.CharField(max_length=20, blank=True, help_text="Bắt buộc với khách địa phương.")
    email = models.EmailField(blank=True, help_text="Bắt buộc với khách du lịch.")
    passport_no = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return self.full_name


class Voucher(models.Model):
    """AS-03 (case study xác nhận): mỗi đơn dùng nhiều nhất một voucher."""

    code = models.CharField(max_length=30, unique=True)
    percent_off = models.PositiveSmallIntegerField()
    max_discount = models.PositiveIntegerField(help_text="Trần giảm giá, VND.")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.code


class Order(models.Model):
    """Đơn hàng. Trạng thái do ordering/domain/order_states.py quyết định,
    không sửa trực tiếp trường status từ view."""

    PLACED = "PLACED"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"
    PREPARING = "PREPARING"
    READY = "READY"
    DELIVERING = "DELIVERING"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"
    STATUS_CHOICES = [
        (PLACED, "Placed"), (CONFIRMED, "Confirmed"), (REJECTED, "Rejected"),
        (PREPARING, "Preparing"), (READY, "Ready"), (DELIVERING, "Delivering"),
        (DELIVERED, "Delivered"), (CANCELLED, "Cancelled"), (FAILED, "Failed"),
    ]

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="orders")
    hub = models.ForeignKey(Hub, on_delete=models.PROTECT, related_name="orders")
    voucher = models.ForeignKey(Voucher, null=True, blank=True, on_delete=models.PROTECT)
    delivery_address = models.CharField(max_length=255)
    distance_km = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=PLACED)
    reject_reason = models.CharField(max_length=255, blank=True)
    subtotal = models.PositiveIntegerField(default=0)
    delivery_fee = models.PositiveIntegerField(default=0)
    discount = models.PositiveIntegerField(default=0)
    total = models.PositiveIntegerField(default=0)
    placed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.pk} — {self.status}"


class OrderLine(models.Model):
    """Một dòng trong đơn. Giữ unit_price tại thời điểm đặt, vì giá menu đổi được."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="lines")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    quantity = models.PositiveSmallIntegerField()
    unit_price = models.PositiveIntegerField()
    line_total = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.quantity} × {self.menu_item.name}"
