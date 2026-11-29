"""Controller layer: receive the request, call the domain service, pick the view.

Two controller classes, named as in the design class diagrams:
* OrderController   (UC3, Figure 3.1.5): get_menu, post_quote, post_place_order
* KitchenController (UC7, Figure 3.2.5): get_queue, post_confirm, post_reject
Controllers hold no business rule and never touch the ORM: rules are in
ordering/domain/, data access in ordering/data/.
"""

import functools

from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404, HttpResponseBadRequest, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from ordering.data.gateways import LogNotifier, SimulatedPaymentGateway
from ordering.data.repositories import (
    CustomerRepository, HubMenuItemRepository, HubRepository, MenuItemRepository,
    OrderRepository, StaffRepository, VoucherRepository,
)
from ordering.domain.order_intake import IntakeError, NotYourHub, OrderIntakeService
from ordering.domain.order_states import IllegalTransition
from ordering.domain.payment_rules import PaymentMethod
from ordering.domain.place_order import (
    DeliveryTooFar, HubTooBusy, ItemUnavailable, OrderError, PaymentDeclined, PlaceOrderService,
    PriceChanged,
)

CART = "cart"


def not_found_as_404(method):
    """A hub or order number that does not exist is a 404 page, not a server error."""
    @functools.wraps(method)
    def wrapper(*args, **kwargs):
        try:
            return method(*args, **kwargs)
        except ObjectDoesNotExist:
            raise Http404("No such hub or order.")
    return wrapper


def forbidden(request, message):
    return render(request, "ordering/forbidden.html", {"message": message}, status=403)


class OrderController:
    """UC3 Place an order. Views: templates/ordering/{hubs,menu,checkout,hub_busy,order}.html."""

    def __init__(self, service, customers, hubs, menu_items, orders):
        self.service = service
        self.customers = customers
        self.hubs = hubs
        self.menu_items = menu_items
        self.orders = orders

    # GET / -- list hubs (entry point of UC3)
    def home(self, request):
        staff = StaffRepository().for_user(request.user)
        if staff and staff.role == "KITCHEN":
            return redirect("ordering:kitchen-queue", hub_id=staff.hub_id)
        rows = []
        for hub in self.hubs.open_hubs():
            load = self.service.hub_load(hub)
            busy = self.service.is_busy(hub)
            rows.append({"hub": hub, "load_pct": round(load * 100), "busy": busy,
                         "quiet": load < self.service.pricing.quiet_load_below,
                         "brands": self.menu_items.brands_at_hub(hub.pk)})
        return render(request, "ordering/hubs.html", {"rows": rows})

    # GET /hubs/<hub_id>/?brand=<id>  -- PlaceOrderView.showMenu(items)
    @not_found_as_404
    def get_menu(self, request, hub_id):
        hub = self.hubs.get(hub_id)
        brands = self.menu_items.brands_at_hub(hub_id)
        brand = next((b for b in brands if str(b.pk) == request.GET.get("brand")),
                     brands[0] if brands else None)
        items = self.menu_items.available_at_hub(hub_id, brand.pk) if brand else []
        cart = request.session.get(CART) or {}
        qty = {}
        if cart.get("hub_id") == hub.pk:
            qty = {i["menu_item_id"]: i["quantity"] for i in cart.get("items", [])}
        return render(request, "ordering/menu.html", {
            "hub": hub, "brands": brands, "brand": brand,
            "rows": [(hi, qty.get(hi.menu_item_id, 0)) for hi in items],
            "busy": self.service.is_busy(hub),
        })

    # POST /order/quote/ (and GET to re-show) -- PlaceOrderView.showBreakdown(b)
    @not_found_as_404
    def post_quote(self, request):
        customer = self.customers.for_user(request.user)
        if customer is None:
            return forbidden(request, "Log in with a customer account to place an order.")
        if request.method == "POST" and request.POST.get("from_menu"):
            try:
                cart = {
                    "hub_id": int(request.POST["hub_id"]),
                    "brand_id": int(request.POST["brand_id"]),
                    "items": [
                        {"menu_item_id": int(k[4:]), "quantity": int(v)}
                        for k, v in request.POST.items()
                        if k.startswith("qty_") and v.strip().isdigit() and int(v) > 0
                    ],
                }
            except (KeyError, ValueError):
                return HttpResponseBadRequest("Invalid cart form.")
            request.session[CART] = cart
        cart = request.session.get(CART)
        if not cart or not cart.get("items"):
            messages.error(request, "Your cart is empty. Add at least one item.")
            if cart:
                return redirect(self._menu_url(cart))
            return redirect("ordering:home")
        return self._show_checkout(request, customer, cart, self._choices(request, customer))

    # POST /order/place/ -- PlaceOrderService.place -> showConfirmation / showHubBusy
    @not_found_as_404
    def post_place_order(self, request):
        customer = self.customers.for_user(request.user)
        if customer is None:
            return forbidden(request, "Log in with a customer account to place an order.")
        cart = request.session.get(CART)
        if not cart or not cart.get("items"):
            messages.error(request, "Your cart is empty.")
            return redirect("ordering:home")
        choices = self._choices(request, customer)
        hub = self.hubs.get(cart["hub_id"])
        try:
            km = self.service.distance_km(hub, choices["address"])
            order = self.service.place(
                customer, cart["hub_id"], cart["items"], choices["address"], km,
                choices["code"], choices["method"],
                expected_total=request.POST.get("expected_total") or None,
            )
        except HubTooBusy as exc:
            return render(request, "ordering/hub_busy.html",
                          {"hub": hub, "message": str(exc), "quieter": exc.quieter_hubs,
                           "brand_id": cart.get("brand_id")})
        except PaymentDeclined as exc:
            choices["error"] = str(exc)
            return self._show_checkout(request, customer, cart, choices)
        except ItemUnavailable as exc:
            self._drop_items(request, cart, exc.menu_item_ids)
            choices["error"] = str(exc)
            return self._show_checkout(request, customer, cart, choices)
        except PriceChanged as exc:
            choices["error"] = str(exc)
            return self._show_checkout(request, customer, cart, choices)
        except (OrderError, DeliveryTooFar) as exc:
            choices["error"] = str(exc)
            return self._show_checkout(request, customer, cart, choices)
        request.session.pop(CART, None)
        messages.success(request, f"Order {order.order_no} was placed.")
        return redirect("ordering:order-detail", order_no=order.order_no)

    # GET /orders/<order_no>/ -- PlaceOrderView.showConfirmation(order)
    @not_found_as_404
    def get_order(self, request, order_no):
        customer = self.customers.for_user(request.user)
        order = self.orders.get(order_no)
        if customer is None or order.customer_id != customer.pk:
            return forbidden(request, "This order belongs to another customer.")
        return render(request, "ordering/order.html", {
            "order": order, "lines": self.orders.lines_of(order),
            "payment": self.orders.payment_of(order), "history": self.orders.history_of(order),
        })

    # GET /orders/
    def my_orders(self, request):
        customer = self.customers.for_user(request.user)
        if customer is None:
            return forbidden(request, "Log in with a customer account.")
        return render(request, "ordering/my_orders.html",
                      {"orders": self.orders.for_customer(customer)})

    # -- helpers -----------------------------------------------------------
    def _choices(self, request, customer):
        addresses = self.customers.addresses(customer)
        data = request.POST if request.method == "POST" else {}
        address = None
        if data.get("address_id"):
            address = self.customers.address(customer, data["address_id"])
        address = address or (addresses[0] if addresses else None)
        methods = PaymentMethod.allowed_for(customer.customer_type)
        method = data.get("payment_method") if data.get("payment_method") in methods else methods[0]
        return {"addresses": addresses, "address": address, "code": data.get("voucher_code", ""),
                "methods": [(m, PaymentMethod.LABELS[m]) for m in methods], "method": method,
                "error": ""}

    def _show_checkout(self, request, customer, cart, choices):
        hub = self.hubs.get(cart["hub_id"])
        breakdown = None
        if choices["address"] is None:
            choices["error"] = choices["error"] or "Add a delivery address to your account first."
        else:
            try:
                km = self.service.distance_km(hub, choices["address"])
                breakdown = self.service.quote(cart["hub_id"], cart["items"], km, choices["code"])
            except ItemUnavailable as exc:
                self._drop_items(request, cart, exc.menu_item_ids)
                choices["error"] = str(exc)
                if cart["items"]:
                    return self._show_checkout(request, customer, cart, choices)
            except (OrderError, DeliveryTooFar) as exc:
                choices["error"] = choices["error"] or str(exc)
        return render(request, "ordering/checkout.html", {
            "hub": hub, "b": breakdown, "menu_url": self._menu_url(cart), **choices,
        })

    def _drop_items(self, request, cart, menu_item_ids):
        cart["items"] = [i for i in cart["items"] if i["menu_item_id"] not in menu_item_ids]
        request.session[CART] = cart

    @staticmethod
    def _menu_url(cart):
        return reverse("ordering:hub-menu", args=[cart["hub_id"]]) + f"?brand={cart.get('brand_id', '')}"


class KitchenController:
    """UC7 Confirm or reject an incoming order. View: templates/ordering/kitchen_queue.html."""

    REASONS = ["Item sold out", "Kitchen too busy", "Hub closing soon", "Other"]

    def __init__(self, service, staff_repo, hubs, orders):
        self.service = service
        self.staff_repo = staff_repo
        self.hubs = hubs
        self.orders = orders

    # GET /kitchen/ -> own hub
    def my_queue(self, request):
        staff = self.staff_repo.for_user(request.user)
        if staff is None or staff.role != "KITCHEN":
            return forbidden(request, "Log in with a kitchen staff account.")
        return redirect("ordering:kitchen-queue", hub_id=staff.hub_id)

    # GET /kitchen/<hub_id>/ -- KitchenQueueView.showQueue(orders) / showOrder(order)
    @not_found_as_404
    def get_queue(self, request, hub_id):
        staff = self.staff_repo.for_user(request.user)
        if staff is None or staff.role != "KITCHEN" or staff.hub_id != hub_id:
            return forbidden(request, "You can only open the queue of the hub you work at.")
        return render(request, "ordering/kitchen_queue.html", {
            "hub": self.hubs.get(hub_id), "staff": staff,
            "orders": self.service.incoming(hub_id), "reasons": self.REASONS,
            "decided": self.orders.decided_at_hub(hub_id),
            "limit": self.service.confirm_limit_min,
        })

    # POST /kitchen/orders/<order_no>/confirm/ -- showResult(status)
    @not_found_as_404
    def post_confirm(self, request, order_no):
        staff = self.staff_repo.for_user(request.user)
        try:
            order = self.service.confirm(order_no, staff, request.POST.get("est_prep"))
            messages.success(request, f"{order.order_no} confirmed: ready in about "
                                      f"{order.est_prep_minutes} min. Customer notified.")
        except NotYourHub as exc:
            return forbidden(request, str(exc))
        except IllegalTransition as exc:
            messages.error(request, f"{order_no}: {exc} The queue was refreshed.")
        except IntakeError as exc:
            messages.error(request, f"{order_no}: {exc}")
        return self._back(staff)

    # POST /kitchen/orders/<order_no>/reject/ -- showResult(status)
    @not_found_as_404
    def post_reject(self, request, order_no):
        staff = self.staff_repo.for_user(request.user)
        choice = request.POST.get("reason_choice", "")
        detail = request.POST.get("reason_detail", "").strip()
        sold_out = request.POST.get("sold_out_item", "") if choice == "Item sold out" else ""
        reason = choice if choice and choice != "Other" else ""
        if sold_out:
            reason = f"{reason} ({sold_out})"
        if detail:
            reason = f"{reason}: {detail}" if reason else detail
        if choice == "Item sold out" and not sold_out:
            messages.error(request, f"{order_no}: choose which item is sold out.")
            return self._back(staff)
        try:
            order = self.service.reject(order_no, staff, reason, sold_out_item_code=sold_out)
            messages.success(request, f"{order.order_no} rejected ({order.reject_reason}). "
                                      "Customer notified.")
        except NotYourHub as exc:
            return forbidden(request, str(exc))
        except IllegalTransition as exc:
            messages.error(request, f"{order_no}: {exc} The queue was refreshed.")
        except IntakeError as exc:
            messages.error(request, f"{order_no}: {exc}")
        return self._back(staff)

    @staticmethod
    def _back(staff):
        if staff is None or staff.hub_id is None:
            return redirect("ordering:home")
        return redirect("ordering:kitchen-queue", hub_id=staff.hub_id)


# -- wiring: one instance of each class, shared by all requests -------------
hub_repo, menu_repo, order_repo = HubRepository(), MenuItemRepository(), OrderRepository()
payment_gateway, notifier = SimulatedPaymentGateway(), LogNotifier()

order_controller = OrderController(
    PlaceOrderService(hubs=hub_repo, menu_items=menu_repo, vouchers=VoucherRepository(),
                      orders=order_repo, payments=payment_gateway),
    CustomerRepository(), hub_repo, menu_repo, order_repo,
)
kitchen_controller = KitchenController(
    OrderIntakeService(orders=order_repo, hub_menu_items=HubMenuItemRepository(),
                       notifier=notifier, payments=payment_gateway),
    StaffRepository(), hub_repo, order_repo,
)


def health(request):
    """Quick check that the app and its database answer (deployment check)."""
    return JsonResponse({"status": "ok", "hubs": len(hub_repo.open_hubs()), "release": "v0.2-part3"})
