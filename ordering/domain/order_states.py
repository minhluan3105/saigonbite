"""Vòng đời đơn hàng — một nơi duy nhất quyết định trạng thái nào đi được đâu.

Đây là bản code của state machine diagram trong báo cáo (tác giả 523V0010).
Sửa ở đây thì phải sửa cả hình, và ngược lại — rủi ro R5 trong proposal là
model và code lệch nhau.

NHÁP v1 (25/10/2026): chốt lại ở D2 của Iteration 1.
"""

PLACED = "PLACED"
CONFIRMED = "CONFIRMED"
REJECTED = "REJECTED"
PREPARING = "PREPARING"
READY = "READY"
DELIVERING = "DELIVERING"
DELIVERED = "DELIVERED"
CANCELLED = "CANCELLED"
FAILED = "FAILED"

#: Trạng thái nào đi tiếp được sang trạng thái nào.
ALLOWED_TRANSITIONS = {
    PLACED: {CONFIRMED, REJECTED, CANCELLED},
    CONFIRMED: {PREPARING, CANCELLED},
    PREPARING: {READY},
    READY: {DELIVERING},
    DELIVERING: {DELIVERED, FAILED},
    DELIVERED: set(),
    REJECTED: set(),
    CANCELLED: set(),
    FAILED: set(),
}

#: AS-08 (chờ xác nhận): khách chỉ hủy được khi đơn còn ở hai trạng thái này.
CANCELLABLE_BY_CUSTOMER = {PLACED, CONFIRMED}


class IllegalTransition(Exception):
    """Chuyển trạng thái không hợp lệ theo vòng đời đơn hàng."""


def can_transition(current: str, target: str) -> bool:
    return target in ALLOWED_TRANSITIONS.get(current, set())


def check_transition(current: str, target: str) -> None:
    """Ném lỗi nếu bước chuyển không hợp lệ. Gọi hàm này trước khi ghi DB."""
    if not can_transition(current, target):
        raise IllegalTransition(f"{current} → {target} không hợp lệ")


def is_final(status: str) -> bool:
    return not ALLOWED_TRANSITIONS.get(status, set())
