"""Django admin: operations and quick data inspection during development only.

The graded CRUD screens (UC14) must be team-built pages, not this admin.
"""

from django.contrib import admin

from ordering.models import (
    Brand, Customer, DeliveryAddress, Hub, HubMenuItem, MenuItem, Order, OrderLine,
    OrderStatusChange, Payment, Staff, Voucher,
)

admin.site.register([Hub, Brand, MenuItem, HubMenuItem, Customer, DeliveryAddress, Staff,
                     Voucher, Order, OrderLine, OrderStatusChange, Payment])
