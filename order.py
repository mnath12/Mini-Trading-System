"""
Order Lifecycle Simulator

Represents an order's journey from creation to completion with
validated state transitions and logging of disallowed transitions.
"""

import logging
from enum import Enum, auto

logger = logging.getLogger(__name__)


class OrderState(Enum):
    NEW = auto()
    ACKED = auto()
    FILLED = auto()
    CANCELED = auto()
    REJECTED = auto()


class Order:
    """Holds order details and supports validated state transitions."""

    ALLOWED_TRANSITIONS = {
        OrderState.NEW: {OrderState.ACKED, OrderState.REJECTED},
        OrderState.ACKED: {OrderState.FILLED, OrderState.CANCELED},
        # FILLED, CANCELED, REJECTED are terminal — no outgoing transitions
    }

    def __init__(self, symbol, qty, side):
        self.symbol = symbol
        self.qty = qty
        self.side = side
        self.state = OrderState.NEW

    def transition(self, new_state: OrderState) -> None:
        """
        Transition the order to new_state if allowed; otherwise log and do nothing.
        """
        allowed = self.ALLOWED_TRANSITIONS.get(self.state, frozenset())
        if new_state in allowed:
            self.state = new_state
        else:
            logger.warning(
                "Order transition not allowed: %s -> %s (from %s only %s allowed)",
                self.state.name,
                new_state.name,
                self.state.name,
                allowed or "none (terminal state)",
            )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    order = Order(symbol="AAPL", qty=100, side=1)
    print("Initial state:", order.state.name)

    order.transition(OrderState.ACKED)
    print("After ACKED:", order.state.name)

    order.transition(OrderState.FILLED)
    print("After FILLED:", order.state.name)

    # Disallowed: FILLED is terminal
    order.transition(OrderState.CANCELED)
    print("After invalid transition:", order.state.name)
