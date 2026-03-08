"""
Risk Check Engine

Validates orders against position and order-size limits across multiple symbols.
Call check() before acknowledging; call update_position() after a fill.
"""

import logging
from collections import defaultdict

logger = logging.getLogger(__name__)


class RiskEngine:
    """Validates orders against max_order_size and max_position per symbol."""

    # FIX Side: 1 = Buy, 2 = Sell
    SIDE_BUY = 1
    SIDE_SELL = 2

    def __init__(self, max_order_size: int = 1000, max_position: int = 2000):
        self.max_order_size = max_order_size
        self.max_position = max_position
        self._positions: dict[str, int] = defaultdict(int)  # symbol -> net position (long positive)

    def check(self, order) -> bool:
        """
        Validate an order against max_order_size and max_position.
        Call before acknowledging the order.
        Returns True if the order is allowed, False if it would exceed limits.
        """
        # Order size limit
        if order.qty > self.max_order_size:
            logger.warning(
                "Risk reject: order size %s exceeds max_order_size %s (symbol=%s)",
                order.qty,
                self.max_order_size,
                order.symbol,
            )
            return False

        # Position limit: current + delta must stay within [-max_position, +max_position]
        current = self._positions[order.symbol]
        delta = order.qty if order.side == self.SIDE_BUY else -order.qty
        new_position = current + delta

        if abs(new_position) > self.max_position:
            logger.warning(
                "Risk reject: new position %s would exceed max_position %s (symbol=%s, current=%s, delta=%s)",
                new_position,
                self.max_position,
                order.symbol,
                current,
                delta,
            )
            return False

        return True

    def update_position(self, order) -> None:
        """
        Update internal position after an order is filled.
        Call only when order.state is FILLED.
        """
        if order.state.name != "FILLED":
            logger.debug(
                "update_position called with order in state %s; no update",
                order.state.name,
            )
            return
        delta = order.qty if order.side == self.SIDE_BUY else -order.qty
        self._positions[order.symbol] += delta

    def get_position(self, symbol: str) -> int:
        """Return current net position for a symbol (long positive, short negative)."""
        return self._positions[symbol]


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    from order import Order, OrderState

    engine = RiskEngine(max_order_size=500, max_position=1000)

    # Order within limits
    o1 = Order(symbol="AAPL", qty=100, side=1)
    assert engine.check(o1) is True
    o1.transition(OrderState.ACKED)
    o1.transition(OrderState.FILLED)
    engine.update_position(o1)
    print("AAPL position after fill 100:", engine.get_position("AAPL"))

    # Order exceeding max_order_size
    o2 = Order(symbol="NVDA", qty=600, side=1)
    assert engine.check(o2) is False  # 600 > 500

    # Order that would exceed max_position
    o3 = Order(symbol="AAPL", qty=500, side=1)  # 100 + 500 = 600, ok
    assert engine.check(o3) is True
    o3.transition(OrderState.ACKED)
    o3.transition(OrderState.FILLED)
    engine.update_position(o3)
    print("AAPL position after +500:", engine.get_position("AAPL"))  # 600

    o4 = Order(symbol="AAPL", qty=500, side=1)  # 600 + 500 = 1100 > 1000
    assert engine.check(o4) is False
    print("Risk check before ACK: pass; update after FILL: pass.")
