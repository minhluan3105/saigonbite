"""Persistent classes -> database tables (data access layer).

Each class below is one persistent class of the domain model class diagram
(Part 2, Figure 2.1.7). Django turns each class into one table named
``ordering_<class>``; the SQL is in docs/sql/schema.sql.

Mapping decisions (report section 4.3.1):
* Generalization (Customer, Staff, Payment) is mapped with ONE table per
  hierarchy plus a type column (``customer_type``, ``role``,
  ``payment_type``). Subclass attributes are nullable/blank columns.
* HubMenuItem is the association class between Hub and MenuItem. It becomes
  its own table with two FKs and a UNIQUE (hub, menu_item) pair.
* Whole-part (Order <>- OrderLine, Order <>- OrderStatusChange) uses
  ON DELETE CASCADE; references to catalogue data use PROTECT (A-07: archive,
  never delete).

Business rules (prices, vouchers, legal status changes) live in
ordering/domain/. Model methods below never run a query.
"""

from django.conf import settings
from django.db import models

from ordering.domain.order_states import OrderStateMachine, OrderStatus
from ordering.domain.payment_rules import PaymentMethod, PaymentStatus, PaymentType


class Hub(models.Model):
    """Cloud kitchen. Cooks for delivery only and serves many brands."""

    OPEN, PAUSED, CLOSED = "OPEN", "PAUSED", "CLOSED"
    STATUS_CHOICES = [(OPEN, "Open"), (PAUSED, "Paused"), (CLOSED, "Closed")]

    hub_code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    district = models.CharField(max_length=60)
    address = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    capacity_units = models.PositiveIntegerField(
        default=20, help_text="Orders the kitchen can handle at the same time."
    )
    busy_threshold = models.DecimalField(
        max_digits=3, decimal_places=2, default=0.80, help_text="A-02: Busy at 80% load."
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=OPEN)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Brand(models.Model):
    """Online-only brand (pho, banh mi, salad...). Offered at 1..* hubs."""

    ACTIVE, ARCHIVED = "ACTIVE", "ARCHIVED"
    STATUS_CHOICES = [(ACTIVE, "Active"), (ARCHIVED, "Archived")]

    brand_code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100, unique=True)
    cuisine = models.CharField(max_length=60, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=ACTIVE)
    hubs = models.ManyToManyField(Hub, related_name="brands")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    """Dish of one brand (Brand <>- MenuItem). Price per hub is in HubMenuItem."""

    ACTIVE, ARCHIVED = "ACTIVE", "ARCHIVED"
    STATUS_CHOICES = [(ACTIVE, "Active"), (ARCHIVED, "Archived")]

    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="menu_items")
    item_code = models.CharField(max_length=12, unique=True)
    name = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120, blank=True)
    description = models.CharField(max_length=255, blank=True)
    base_price = models.PositiveIntegerField(help_text="VND, integer (A-12).")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=ACTIVE)
    hubs = models.ManyToManyField(Hub, through="HubMenuItem", related_name="menu_items")

    class Meta:
        ordering = ["brand__name", "name"]

    def __str__(self):
        return self.name


class HubMenuItem(models.Model):
    """Association class Hub--MenuItem: availability and price per hub."""

    hub = models.ForeignKey(Hub, on_delete=models.PROTECT, related_name="hub_items")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT, related_name="hub_items")
    is_available = models.BooleanField(default=True)
    price_override = models.PositiveIntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["hub", "menu_item"], name="uniq_hub_menu_item"),
        ]

    @property
    def price(self) -> int:
        """Price at this hub: the override if set, else the item's base price."""
        if self.price_override is not None:
            return self.price_override
        return self.menu_item.base_price

    def __str__(self):
        return f"{self.menu_item} @ {self.hub}"


class Customer(models.Model):
    """Customer (abstract) with LocalCustomer and Tourist in one table."""

    LOCAL, TOURIST = "LOCAL", "TOURIST"
    TYPE_CHOICES = [(LOCAL, "Local customer"), (TOURIST, "Tourist")]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                                related_name="customer")
    customer_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    preferred_language = models.CharField(max_length=2, default="vi",
                                          choices=[("vi", "Vietnamese"), ("en", "English")])
    created_at = models.DateTimeField(auto_now_add=True)
    # LocalCustomer
    phone_vn = models.CharField(max_length=15, unique=True, null=True, blank=True)
    # Tourist
    passport_no = models.CharField(max_length=30, blank=True)
    nationality = models.CharField(max_length=60, blank=True)

    def __str__(self):
        return self.full_name


class DeliveryAddress(models.Model):
    """Saved address of a customer (Customer <>- DeliveryAddress)."""

    HOME, OFFICE, HOTEL = "HOME", "OFFICE", "HOTEL"
    TYPE_CHOICES = [(HOME, "Home"), (OFFICE, "Office"), (HOTEL, "Hotel")]

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="addresses")
    label = models.CharField(max_length=40)
    address_line = models.CharField(max_length=255)
    district = models.CharField(max_length=60)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    address_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default=HOME)
    hotel_name = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return f"{self.label}: {self.address_line}, {self.district}"


class Staff(models.Model):
    """Staff (abstract) with KitchenStaff, Administrator, Manager in one table."""

    KITCHEN, ADMIN, MANAGER = "KITCHEN", "ADMIN", "MANAGER"
    ROLE_CHOICES = [(KITCHEN, "Kitchen staff"), (ADMIN, "Administrator"), (MANAGER, "Manager")]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                                related_name="staff")
    full_name = models.CharField(max_length=120)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    status = models.CharField(max_length=10, default="ACTIVE")
    # KitchenStaff: works at exactly one hub
    hub = models.ForeignKey(Hub, null=True, blank=True, on_delete=models.PROTECT,
                            related_name="staff")
    shift_role = models.CharField(max_length=40, blank=True)
    # Manager
    report_scope = models.CharField(max_length=40, blank=True)

    def __str__(self):
        return f"{self.full_name} ({self.get_role_display()})"


class Voucher(models.Model):
    """A-03: at most one voucher per order."""

    ACTIVE, INACTIVE = "ACTIVE", "INACTIVE"
    STATUS_CHOICES = [(ACTIVE, "Active"), (INACTIVE, "Inactive")]

    code = models.CharField(max_length=30, unique=True)
    percent_off = models.PositiveSmallIntegerField()
    max_discount = models.PositiveIntegerField(help_text="Cap, VND.")
    min_order_value = models.PositiveIntegerField(default=0)
    valid_from = models.DateField()
    valid_to = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=ACTIVE)

    def __str__(self):
        return self.code


class Order(models.Model):
    """Order entity. Status changes only through change_status() (state machine)."""

    order_no = models.CharField(max_length=12, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="orders")
    hub = models.ForeignKey(Hub, on_delete=models.PROTECT, related_name="orders")
    voucher = models.ForeignKey(Voucher, null=True, blank=True, on_delete=models.PROTECT,
                                related_name="orders")
    placed_at = models.DateTimeField()
    status = models.CharField(max_length=12, choices=OrderStatus.CHOICES,
                              default=OrderStatus.PLACED)
    delivery_address_text = models.CharField(max_length=255)
    distance_km = models.DecimalField(max_digits=4, decimal_places=1)
    subtotal = models.PositiveIntegerField()
    delivery_fee = models.PositiveIntegerField()
    surcharge = models.PositiveIntegerField(default=0)
    quiet_hub_discount = models.PositiveIntegerField(default=0)
    voucher_discount = models.PositiveIntegerField(default=0)
    total = models.PositiveIntegerField()
    payment_method = models.CharField(max_length=10, choices=PaymentMethod.CHOICES)
    reject_reason = models.CharField(max_length=255, blank=True)
    est_prep_minutes = models.PositiveSmallIntegerField(null=True, blank=True)
    decided_by = models.ForeignKey(Staff, null=True, blank=True, on_delete=models.PROTECT,
                                   related_name="decided_orders")

    class Meta:
        ordering = ["-placed_at"]
        indexes = [models.Index(fields=["hub", "status", "placed_at"], name="order_queue_idx")]

    def __str__(self):
        return self.order_no

    def add_line(self, hub_item: "HubMenuItem", quantity: int) -> "OrderLine":
        """Build (not save) one line, copying the hub price at order time."""
        price = hub_item.price
        return OrderLine(order=self, menu_item=hub_item.menu_item, quantity=quantity,
                         unit_price=price, line_total=price * quantity)

    def change_status(self, to: str, by: str, reason: str = "") -> "OrderStatusChange":
        """Move to a new status if the state machine allows it.

        Returns the unsaved OrderStatusChange; the repository saves both.
        Raises IllegalTransition for a move the state machine forbids.
        """
        OrderStateMachine.check_transition(self.status, to)
        change = OrderStatusChange(order=self, from_status=self.status, to_status=to,
                                   changed_by=by, reason=reason)
        self.status = to
        return change

    @property
    def is_online_payment(self) -> bool:
        return PaymentMethod.is_online(self.payment_method)


class OrderLine(models.Model):
    """One line of an order. Keeps unit_price at order time (menu prices change)."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="lines")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT, related_name="order_lines")
    quantity = models.PositiveSmallIntegerField()
    unit_price = models.PositiveIntegerField()
    line_total = models.PositiveIntegerField()
    note = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return f"{self.quantity} x {self.menu_item}"


class OrderStatusChange(models.Model):
    """History of an order: who moved it from which status to which, and why."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="history")
    from_status = models.CharField(max_length=12, blank=True, help_text="Blank = created.")
    to_status = models.CharField(max_length=12)
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.CharField(max_length=60)
    reason = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["changed_at", "id"]

    def __str__(self):
        return f"{self.order}: {self.from_status or '-'} -> {self.to_status}"


class Payment(models.Model):
    """Payment (abstract) with OnlinePayment and CashPayment in one table."""

    payment_no = models.CharField(max_length=14, unique=True)
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="payment")
    payment_type = models.CharField(max_length=10, choices=PaymentType.CHOICES)
    amount = models.PositiveIntegerField()
    status = models.CharField(max_length=12, choices=PaymentStatus.CHOICES,
                              default=PaymentStatus.PENDING)
    paid_at = models.DateTimeField(null=True, blank=True)
    # OnlinePayment
    provider = models.CharField(max_length=40, blank=True)
    method = models.CharField(max_length=10, blank=True)
    transaction_ref = models.CharField(max_length=40, blank=True)
    # CashPayment
    collected_by = models.CharField(max_length=60, blank=True)
    collected_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.payment_no} {self.status}"
