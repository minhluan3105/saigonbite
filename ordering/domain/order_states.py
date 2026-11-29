"""OrderStateMachine: the one place that decides which status may follow which.

Code version of the Order state machine diagram (Part 2, Figure 2.2.1-iv,
author 523V0010), shared by UC3 (creates PLACED) and UC7 (PLACED ->
CONFIRMED / REJECTED). If the diagram changes, this table changes too.
Pure Python: no Django import, so it is tested without a database.
"""


class OrderStatus:
    PLACED = "PLACED"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"
    PREPARING = "PREPARING"
    READY = "READY"
    DELIVERING = "DELIVERING"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"

    CHOICES = [(s, s.title()) for s in (
        PLACED, CONFIRMED, REJECTED, PREPARING, READY, DELIVERING, DELIVERED, CANCELLED, FAILED)]

    #: A-02: orders that occupy kitchen capacity (hub load).
    ACTIVE = (PLACED, CONFIRMED, PREPARING)


class IllegalTransition(Exception):
    """The requested status change is not allowed by the Order state machine."""


class OrderStateMachine:
    S = OrderStatus

    #: allowed: Map<Status, Status[*]> (attribute in the design class diagram)
    allowed = {
        S.PLACED: {S.CONFIRMED, S.REJECTED, S.CANCELLED},
        S.CONFIRMED: {S.PREPARING, S.CANCELLED},
        S.PREPARING: {S.READY},
        S.READY: {S.DELIVERING},
        S.DELIVERING: {S.DELIVERED, S.FAILED},
        S.DELIVERED: set(),
        S.REJECTED: set(),
        S.CANCELLED: set(),
        S.FAILED: set(),
    }

    @classmethod
    def can_transition(cls, current: str, target: str) -> bool:
        return target in cls.allowed.get(current, set())

    @classmethod
    def check_transition(cls, current: str, target: str) -> None:
        """Raise IllegalTransition if current -> target is not allowed."""
        if not cls.can_transition(current, target):
            raise IllegalTransition(f"Order is {current}; it cannot become {target}.")

    @classmethod
    def is_final(cls, status: str) -> bool:
        return not cls.allowed.get(status, set())
