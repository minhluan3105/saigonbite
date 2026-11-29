"""Load demo data and demo accounts:  python manage.py seed_demo

* 3 hubs: Hub Quan 7 (quiet -> 10,000 VND incentive), Hub Quan 1 (normal),
  Hub Binh Thanh (capacity 5, already 4 active orders -> Busy).
* 3 brands, 11 menu items, per-hub prices/availability (HubMenuItem).
* Customers: an (local), emma (tourist), binh (local, owns background orders).
* Kitchen staff: bep.q7 (Hub Quan 7), bep.q1 (Hub Quan 1); admin (Django admin).
* Vouchers: SAIGON10 (10 %, cap 20,000, min 100,000), WELCOME20, OLD5 (expired).
Background orders are created through PlaceOrderService and
OrderIntakeService, so they obey the same rules as orders made in the UI.

Seed data is test data only: it does not count as CRUD for any class.
"""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from ordering.data.gateways import LogNotifier, SimulatedPaymentGateway
from ordering.data.repositories import (
    HubMenuItemRepository, HubRepository, MenuItemRepository, OrderRepository, VoucherRepository,
)
from ordering.domain.order_intake import OrderIntakeService
from ordering.domain.place_order import PlaceOrderService
from ordering.models import (
    Brand, Customer, DeliveryAddress, Hub, HubMenuItem, MenuItem, Order, OrderStatusChange,
    Staff, Voucher,
)

DEMO_PASSWORD = "demo1234"   # demo accounts only (README); never a real password

HUBS = [
    # code, name, district, address, lat, lon, capacity
    ("HQ7", "Hub Quận 7", "District 7", "15 Nguyễn Lương Bằng, Tân Phú, Quận 7", 10.729600, 106.721800, 20),
    ("HQ1", "Hub Quận 1", "District 1", "42 Lê Thánh Tôn, Bến Nghé, Quận 1", 10.778300, 106.702500, 20),
    ("HBT", "Hub Bình Thạnh", "Bình Thạnh", "120 Xô Viết Nghệ Tĩnh, Bình Thạnh", 10.803100, 106.711600, 5),
]

BRANDS = [
    ("PHO", "Phở Sài Gòn", "Vietnamese noodle soup", ["HQ7", "HQ1", "HBT"], [
        ("PHO-01", "Phở bò tái", "Rare beef pho", "Beef broth, rice noodles, rare beef", 55_000),
        ("PHO-02", "Phở gà", "Chicken pho", "Chicken broth, rice noodles", 50_000),
        ("PHO-03", "Bún bò Huế", "Hue spicy beef noodles", "Spicy lemongrass broth", 60_000),
        ("PHO-04", "Gỏi cuốn (2 cuốn)", "Fresh spring rolls (2)", "Shrimp, pork, herbs", 30_000),
        ("PHO-05", "Trà đá", "Iced tea", "", 5_000),
    ]),
    ("BMI", "Bánh Mì 37", "Vietnamese sandwiches", ["HQ7", "HQ1"], [
        ("BMI-01", "Bánh mì thịt nướng", "Grilled pork banh mi", "", 35_000),
        ("BMI-02", "Bánh mì ốp la", "Fried egg banh mi", "", 25_000),
        ("BMI-03", "Cà phê sữa đá", "Iced milk coffee", "", 25_000),
    ]),
    ("SLD", "Salad Xanh", "Salads and bowls", ["HQ7"], [
        ("SLD-01", "Salad gà nướng", "Grilled chicken salad", "", 79_000),
        ("SLD-02", "Bowl cá hồi", "Salmon poke bowl", "", 119_000),
        ("SLD-03", "Nước ép cam", "Orange juice", "", 35_000),
    ]),
]

# (customer username, label, address, district, lat, lon, type, hotel)
ADDRESSES = [
    ("an", "Home", "25 Đường số 9, Tân Phong, Quận 7", "District 7", 10.735500, 106.710000, "HOME", ""),
    ("an", "Office", "2 Hải Triều, Bến Nghé, Quận 1", "District 1", 10.771900, 106.704300, "OFFICE", ""),
    ("an", "Grandma", "Tỉnh lộ 8, Củ Chi", "Củ Chi", 10.973000, 106.493000, "HOME", ""),
    ("emma", "Hotel", "Rex Hotel, 141 Nguyễn Huệ, Quận 1", "District 1", 10.775800, 106.701300, "HOTEL", "Rex Hotel"),
    ("binh", "Home", "88 Đinh Bộ Lĩnh, Bình Thạnh", "Bình Thạnh", 10.806000, 106.709000, "HOME", ""),
    ("binh", "Office", "60 Nguyễn Đình Chiểu, Quận 1", "District 1", 10.785000, 106.699000, "OFFICE", ""),
]


class Command(BaseCommand):
    help = "Load demo data and demo accounts for UC3/UC7 (fresh database only)."

    def handle(self, *args, **options):
        if Hub.objects.exists():
            self.stdout.write(self.style.WARNING("Demo data already loaded; nothing to do."))
            return
        with transaction.atomic():
            hubs = self._catalogue()
            users = self._accounts(hubs)
            self._vouchers()
        self._background_orders(hubs, users)
        self.stdout.write(self.style.SUCCESS(
            f"Loaded {Hub.objects.count()} hubs, {Brand.objects.count()} brands, "
            f"{MenuItem.objects.count()} menu items, {Customer.objects.count()} customers, "
            f"{Staff.objects.count()} staff, {Voucher.objects.count()} vouchers, "
            f"{Order.objects.count()} orders. Demo password: {DEMO_PASSWORD}"))

    def _catalogue(self):
        hubs = {}
        for code, name, district, address, lat, lon, cap in HUBS:
            hubs[code] = Hub.objects.create(hub_code=code, name=name, district=district,
                                            address=address, latitude=lat, longitude=lon,
                                            capacity_units=cap)
        for code, name, cuisine, hub_codes, items in BRANDS:
            brand = Brand.objects.create(brand_code=code, name=name, cuisine=cuisine)
            brand.hubs.set([hubs[c] for c in hub_codes])
            for item_code, iname, name_en, desc, price in items:
                item = MenuItem.objects.create(brand=brand, item_code=item_code, name=iname,
                                               name_en=name_en, description=desc, base_price=price)
                for c in hub_codes:
                    HubMenuItem.objects.create(hub=hubs[c], menu_item=item)
        # per-hub price: District 1 rent is higher
        HubMenuItem.objects.filter(hub=hubs["HQ1"], menu_item__item_code="PHO-01").update(price_override=60_000)
        return hubs

    def _accounts(self, hubs):
        User = get_user_model()
        User.objects.create_superuser("admin", "admin@saigonbite.test", "admin1234")
        users = {}
        for username, full, ctype, email, phone, passport, nat in [
            ("an", "Nguyễn Văn An", Customer.LOCAL, "an@saigonbite.test", "0901000001", "", ""),
            ("emma", "Emma Wilson", Customer.TOURIST, "emma@saigonbite.test", None, "P1234567", "Australia"),
            ("binh", "Trần Thị Bình", Customer.LOCAL, "binh@saigonbite.test", "0901000002", "", ""),
        ]:
            user = User.objects.create_user(username, email, DEMO_PASSWORD)
            users[username] = Customer.objects.create(
                user=user, customer_type=ctype, full_name=full, email=email, phone_vn=phone,
                passport_no=passport, nationality=nat,
                preferred_language="en" if ctype == Customer.TOURIST else "vi")
        for uname, label, line, district, lat, lon, atype, hotel in ADDRESSES:
            DeliveryAddress.objects.create(customer=users[uname], label=label, address_line=line,
                                           district=district, latitude=lat, longitude=lon,
                                           address_type=atype, hotel_name=hotel)
        for username, full, hub_code in [("bep.q7", "Lê Minh Bếp", "HQ7"),
                                         ("bep.q1", "Phạm Thu Hà", "HQ1")]:
            user = User.objects.create_user(username, f"{username}@saigonbite.test", DEMO_PASSWORD)
            users[username] = Staff.objects.create(user=user, full_name=full, role=Staff.KITCHEN,
                                                   hub=hubs[hub_code], shift_role="Line cook")
        user = User.objects.create_user("quanly", "quanly@saigonbite.test", DEMO_PASSWORD)
        Staff.objects.create(user=user, full_name="Đỗ Quốc Quản", role=Staff.MANAGER,
                             report_scope="All hubs")
        return users

    def _vouchers(self):
        today = timezone.localdate()
        Voucher.objects.create(code="SAIGON10", percent_off=10, max_discount=20_000,
                               min_order_value=100_000, valid_from=today - timedelta(days=7),
                               valid_to=today + timedelta(days=60))
        Voucher.objects.create(code="WELCOME20", percent_off=20, max_discount=30_000,
                               min_order_value=0, valid_from=today - timedelta(days=7),
                               valid_to=today + timedelta(days=60))
        Voucher.objects.create(code="OLD5", percent_off=5, max_discount=10_000, min_order_value=0,
                               valid_from=today - timedelta(days=60),
                               valid_to=today - timedelta(days=1))

    def _background_orders(self, hubs, users):
        order_repo = OrderRepository()
        place = PlaceOrderService(hubs=HubRepository(), menu_items=MenuItemRepository(),
                                  vouchers=VoucherRepository(), orders=order_repo,
                                  payments=SimulatedPaymentGateway())
        intake = OrderIntakeService(orders=order_repo, hub_menu_items=HubMenuItemRepository(),
                                    notifier=LogNotifier(), payments=SimulatedPaymentGateway())
        binh = users["binh"]
        home, office = binh.addresses.order_by("id")
        item = {c: MenuItem.objects.get(item_code=c).pk for c in ("PHO-01", "PHO-02", "BMI-01")}

        def order(hub, address, lines, minutes_ago, method="CASH"):
            km = place.distance_km(hub, address)
            o = place.place(binh, hub.pk, [{"menu_item_id": item[c], "quantity": q} for c, q in lines],
                            address, km, "", method)
            when = timezone.now() - timedelta(minutes=minutes_ago)
            Order.objects.filter(pk=o.pk).update(placed_at=when)
            OrderStatusChange.objects.filter(order=o).update(changed_at=when)
            return o

        # Hub Binh Thanh: 4 active orders of capacity 5 -> Busy (A-02, 80 %)
        for i in range(4):
            order(hubs["HBT"], home, [("PHO-01", 1 + i % 2)], 30 - i * 5)
        # Hub Quan 1: 7 of 20 active (35 %) -> normal, no quiet incentive
        for i in range(7):
            order(hubs["HQ1"], office, [("PHO-02", 2), ("PHO-01", 1)], 25 - i * 3, method="VN_WALLET")
        # Hub Quan 7: one confirmed earlier, one waiting 8 minutes (Overdue in the queue)
        o = order(hubs["HQ7"], office, [("BMI-01", 2)], 40)
        intake.confirm(o.order_no, users["bep.q7"], 15)
        order(hubs["HQ7"], office, [("PHO-01", 2)], 8)
