"""Payment vocabulary and rules shared by UC3 (authorize) and UC7 (refund).

A-04: the payment provider is simulated behind PaymentGateway
      (ordering/data/gateways.py).
A-05: local customers pay by VN e-wallet or ATM card, tourists by
      international card; both may pay cash on delivery.
Pure Python: no Django import.
"""


class PaymentMethod:
    CASH = "CASH"
    VN_WALLET = "VN_WALLET"
    ATM_CARD = "ATM_CARD"
    INTL_CARD = "INTL_CARD"
    CHOICES = [
        (CASH, "Cash on delivery"), (VN_WALLET, "VN e-wallet"),
        (ATM_CARD, "ATM card"), (INTL_CARD, "International card"),
    ]
    LABELS = dict(CHOICES)

    #: A-05, keyed by Customer.customer_type
    ALLOWED = {
        "LOCAL": (CASH, VN_WALLET, ATM_CARD),
        "TOURIST": (CASH, INTL_CARD),
    }

    @classmethod
    def allowed_for(cls, customer_type: str):
        return cls.ALLOWED.get(customer_type, (cls.CASH,))

    @classmethod
    def is_online(cls, method: str) -> bool:
        return method != cls.CASH


class PaymentType:
    ONLINE = "ONLINE"
    CASH = "CASH"
    CHOICES = [(ONLINE, "Online payment"), (CASH, "Cash payment")]


class PaymentStatus:
    PENDING = "PENDING"        # cash, waiting for delivery
    AUTHORIZED = "AUTHORIZED"  # online, money held by the provider
    DECLINED = "DECLINED"      # online, provider refused
    REFUNDED = "REFUNDED"      # online, order rejected after authorization
    VOIDED = "VOIDED"          # cash, order will not be delivered
    PAID = "PAID"
    CHOICES = [(s, s.title()) for s in (PENDING, AUTHORIZED, DECLINED, REFUNDED, VOIDED, PAID)]
