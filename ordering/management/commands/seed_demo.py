"""Nạp dữ liệu mẫu để chạy thử: 1 hub, 1 brand, 5 món, 1 khách, 1 voucher.

Dữ liệu này CHỈ để thử nghiệm. Nó không được tính là đã có CRUD cho lớp nào —
CRUD phải do use case làm qua giao diện (rủi ro R2 trong proposal).
"""

from django.core.management.base import BaseCommand

from ordering.models import Brand, Customer, Hub, MenuItem, Voucher

ITEMS = [
    ("Phở bò tái", 55_000),
    ("Phở gà", 50_000),
    ("Bún bò Huế", 60_000),
    ("Cơm tấm sườn", 65_000),
    ("Gỏi cuốn (2 cuốn)", 30_000),
]


class Command(BaseCommand):
    help = "Nạp dữ liệu mẫu cho Iteration 1."

    def handle(self, *args, **options):
        hub, _ = Hub.objects.get_or_create(
            name="Hub Quận 7", defaults={"district": "Quận 7", "capacity_units": 20}
        )
        brand, _ = Brand.objects.get_or_create(name="Phở Sài Gòn")
        brand.hubs.add(hub)

        for name, price in ITEMS:
            MenuItem.objects.get_or_create(
                brand=brand, hub=hub, name=name, defaults={"price": price}
            )

        Customer.objects.get_or_create(
            full_name="Nguyễn Văn A",
            defaults={"customer_type": Customer.LOCAL, "phone": "0900000001"},
        )
        Voucher.objects.get_or_create(
            code="SAIGON10", defaults={"percent_off": 10, "max_discount": 20_000}
        )

        self.stdout.write(self.style.SUCCESS(
            f"Đã nạp: {Hub.objects.count()} hub, {MenuItem.objects.count()} món, "
            f"{Customer.objects.count()} khách, {Voucher.objects.count()} voucher."
        ))
