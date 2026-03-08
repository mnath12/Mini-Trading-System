"""
Integration: process FIX messages through parser, risk engine, and order lifecycle.
Logs order creation, state changes, and rejections; saves to events.json.
"""

from fix_parser import FixParser
from order import Order, OrderState
from risk_engine import RiskEngine
from logger import Logger

fix = FixParser()
risk = RiskEngine()
log = Logger()


def process_message(raw: str) -> None:
    """Parse one FIX message, create order, run risk check, and transition or reject."""
    try:
        msg = fix.parse(raw)
    except ValueError as e:
        log.log("OrderRejected", {"reason": str(e)})
        print("[LOG] OrderRejected →", {"reason": str(e)})
        return

    # Only process order single (35=D)
    if msg.get("35") != "D":
        return

    symbol = msg["55"]
    qty = int(msg["38"])
    side = int(msg["54"])
    order = Order(symbol, qty, side)

    log.log("OrderCreated", msg)
    print("[LOG] OrderCreated →", {k: v for k, v in msg.items() if k in ("55", "38", "54", "40", "44")})

    if not risk.check(order):
        order.transition(OrderState.REJECTED)
        log.log("OrderRejected", {"reason": "risk check failed", "symbol": symbol, "qty": qty})
        print("[LOG] OrderRejected →", {"reason": "risk check failed", "symbol": symbol, "qty": qty})
        return

    order.transition(OrderState.ACKED)
    print(f"Order {symbol} is now ACKED")

    order.transition(OrderState.FILLED)
    print(f"Order {symbol} is now FILLED")

    risk.update_position(order)
    log.log("OrderFilled", {"symbol": order.symbol, "qty": order.qty})
    print("[LOG] OrderFilled →", {"symbol": order.symbol, "qty": order.qty})


if __name__ == "__main__":
    messages = [
        "8=FIX.4.2|35=D|55=AAPL|54=1|38=500|40=2|44=150.25|10=128",
        "8=FIX.4.2|35=D|55=NVDA|54=1|38=100|40=1|10=099",
        "8=FIX.4.2|35=D|55=AAPL|54=2|38=200|40=2|44=151.00|10=130",
        "8=FIX.4.2|35=D|55=MSFT|54=1|38=75|40=2|44=420.50|10=131",
        "8=FIX.4.2|35=D|55=GOOGL|54=2|38=50|40=1|10=132",
        "8=FIX.4.2|35=D|55=NVDA|54=1|38=200|40=2|44=880.00|10=133",
        "8=FIX.4.2|35=D|55=AMZN|54=1|38=25|40=2|44=185.75|10=134",
        "8=FIX.4.2|35=D|55=TSLA|54=2|38=150|40=1|10=135",
        "8=FIX.4.2|35=D|55=AAPL|54=1|38=300|40=2|44=152.00|10=136",
        "8=FIX.4.2|35=D|55=META|54=1|38=80|40=2|44=535.25|10=137",
    ]

    for raw in messages:
        process_message(raw)
        print()

    log.save()
    print("Events saved to events.json")
