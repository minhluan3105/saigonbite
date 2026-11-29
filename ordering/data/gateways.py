"""External services behind interfaces (A-04): PaymentGateway and Notifier.

The design class diagrams show both as <<interface>> classes in the data
access layer. A course project has no real provider, so the classes below
are local simulators; a real provider would implement the same methods.
"""

import logging
import uuid
from dataclasses import dataclass

log = logging.getLogger("saigonbite")


@dataclass(frozen=True)
class AuthResult:
    approved: bool
    ref: str = ""
    message: str = ""


class PaymentGateway:
    """Interface: authorize(amount, method) and refund(paymentNo, amount)."""

    def authorize(self, amount: int, method: str) -> AuthResult:
        raise NotImplementedError

    def refund(self, payment_no: str, amount: int) -> str:
        raise NotImplementedError


class SimulatedPaymentGateway(PaymentGateway):
    """Approves online payments up to a demo limit and declines above it.

    The limit gives the demo a repeatable way to show exception 6.3 of UC3
    (payment declined): order more than 1,000,000 VND and pay online.
    """

    limit_vnd = 1_000_000

    def authorize(self, amount, method):
        if amount > self.limit_vnd:
            return AuthResult(False, message=f"over the simulated {self.limit_vnd:,} VND limit")
        return AuthResult(True, ref=f"SIM-{uuid.uuid4().hex[:10].upper()}")

    def refund(self, payment_no, amount):
        ref = f"RF-{uuid.uuid4().hex[:8].upper()}"
        log.info("refund %s VND for %s -> %s", amount, payment_no, ref)
        return ref


class Notifier:
    """Interface: notify(customer, message)."""

    def notify(self, customer, message: str) -> None:
        raise NotImplementedError


class LogNotifier(Notifier):
    """Writes the message to the server log and keeps the last messages in memory."""

    def __init__(self):
        self.sent = []

    def notify(self, customer, message):
        self.sent.append((str(customer), message))
        del self.sent[:-50]
        log.info("notify %s: %s", customer, message)
