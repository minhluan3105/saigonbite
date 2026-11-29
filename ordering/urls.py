"""URLs -> controller methods. login_required = precondition 'actor is logged in'."""

from django.contrib.auth.decorators import login_required
from django.urls import path
from django.views.decorators.http import require_POST

from ordering import views
from ordering.views import kitchen_controller as kitchen
from ordering.views import order_controller as order

app_name = "ordering"

urlpatterns = [
    # UC3 Place an order -- OrderController
    path("", order.home, name="home"),
    path("hubs/<int:hub_id>/", order.get_menu, name="hub-menu"),
    path("order/quote/", login_required(order.post_quote), name="order-quote"),
    path("order/place/", login_required(require_POST(order.post_place_order)), name="order-place"),
    path("orders/", login_required(order.my_orders), name="my-orders"),
    path("orders/<str:order_no>/", login_required(order.get_order), name="order-detail"),
    # UC7 Confirm or reject an incoming order -- KitchenController
    path("kitchen/", login_required(kitchen.my_queue), name="kitchen"),
    path("kitchen/<int:hub_id>/", login_required(kitchen.get_queue), name="kitchen-queue"),
    path("kitchen/orders/<str:order_no>/confirm/",
         login_required(require_POST(kitchen.post_confirm)), name="kitchen-confirm"),
    path("kitchen/orders/<str:order_no>/reject/",
         login_required(require_POST(kitchen.post_reject)), name="kitchen-reject"),
    path("health/", views.health, name="health"),
]
