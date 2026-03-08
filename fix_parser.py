"""
FIX Protocol Message Parser

Parses raw FIX tag=value messages (delimited by SOH 0x01 or pipe |)
into structured Python dictionaries and validates required fields
for orders and quotes.
"""

# Standard FIX field delimiter: SOH (Start of Heading), ASCII 0x01
SOH = "\x01"


class FixParser:
    """Parse FIX protocol messages and validate required tags."""

    # Required tags per message type (for risk engine / order handling)
    # MsgType: 35=D (Order Single), 35=S (Quote)
    ORDER_REQUIRED = ("35", "55", "54", "38", "40")  # MsgType, Symbol, Side, OrderQty, OrdType
    ORDER_LIMIT_PRICE_TAG = "44"   # Price required when OrdType=2 (Limit)
    QUOTE_REQUIRED = ("35", "55", "54")  # MsgType, Symbol, Side
    QUOTE_PRICE_TAGS = ("44", "132", "133")  # Price, BidPx, OfferPx — at least one price for quote

    def __init__(self, delimiter: str | None = None):
        """
        Args:
            delimiter: Field delimiter. If None, auto-detect: SOH if present, else '|'.
        """
        self._delimiter = delimiter

    def _get_delimiter(self, msg: str) -> str:
        if self._delimiter is not None:
            return self._delimiter
        return SOH if SOH in msg else "|"

    def parse(self, msg: str) -> dict[str, str]:
        """
        Convert a raw FIX message string into a dictionary of tag -> value.

        Supports both standard SOH (\\x01) and pipe (|) delimiters.
        Validates required tags for order (35=D) and quote (35=S) messages;
        raises ValueError if any required tag is missing.
        """
        if not msg or not msg.strip():
            raise ValueError("Empty FIX message")

        delim = self._get_delimiter(msg)
        fields = [f.strip() for f in msg.split(delim) if f.strip()]

        result: dict[str, str] = {}
        for field in fields:
            if "=" not in field:
                raise ValueError(f"Invalid FIX field (no '='): {field!r}")
            tag, _, value = field.partition("=")
            tag = tag.strip()
            value = value.strip()
            if not tag:
                raise ValueError(f"Invalid FIX field (empty tag): {field!r}")
            result[tag] = value

        self._validate(result)
        return result

    def _validate(self, msg: dict[str, str]) -> None:
        msg_type = msg.get("35")

        if msg_type == "D":  # Order Single
            self._validate_order(msg)
        elif msg_type == "S":  # Quote
            self._validate_quote(msg)
        # Other message types: no required-tag validation for now

    def _validate_order(self, msg: dict[str, str]) -> None:
        missing = [tag for tag in self.ORDER_REQUIRED if tag not in msg or msg[tag].strip() == ""]
        if missing:
            tag_names = {"35": "MsgType", "55": "Symbol", "54": "Side", "38": "OrderQty", "40": "OrdType"}
            names = [tag_names.get(t, t) for t in missing]
            raise ValueError(f"Order message missing required tag(s): {names} (tags: {missing})")

        ord_type = msg.get("40", "").strip()
        if ord_type == "2":  # Limit order
            if "44" not in msg or (msg.get("44") or "").strip() == "":
                raise ValueError("Order message with OrdType=Limit (40=2) must include Price (44)")

    def _validate_quote(self, msg: dict[str, str]) -> None:
        missing = [tag for tag in self.QUOTE_REQUIRED if tag not in msg or msg[tag].strip() == ""]
        if missing:
            tag_names = {"35": "MsgType", "55": "Symbol", "54": "Side"}
            names = [tag_names.get(t, t) for t in missing]
            raise ValueError(f"Quote message missing required tag(s): {names} (tags: {missing})")

        has_price = any(
            (msg.get(tag) or "").strip() != ""
            for tag in self.QUOTE_PRICE_TAGS
            if tag in msg
        )
        if not has_price:
            raise ValueError(
                "Quote message must include at least one price: Price (44), BidPx (132), or OfferPx (133)"
            )


if __name__ == "__main__":
    # Order (pipe-delimited). Limit orders (40=2) require Price (44).
    msg = "8=FIX.4.2|35=D|55=AAPL|54=1|38=100|40=2|44=150.25|10=128"
    print(FixParser().parse(msg))

    # Market order (40=1) — Price optional
    order_market = "8=FIX.4.2|35=D|55=AAPL|54=1|38=100|40=1|10=128"
    print("Market order:", FixParser().parse(order_market))

    # Quote message
    quote_msg = "8=FIX.4.2|35=S|55=NVDA|54=1|132=450.50|133=451.00|10=099"
    print("Quote:", FixParser().parse(quote_msg))

    # SOH-delimited (standard FIX)
    order_soh = "8=FIX.4.2" + SOH + "35=D" + SOH + "55=AAPL" + SOH + "54=1" + SOH + "38=100" + SOH + "40=2" + SOH + "44=150" + SOH + "10=128"
    print("Order (SOH):", FixParser().parse(order_soh))

    # Validation: limit order without Price (44) raises ValueError
    try:
        FixParser().parse("8=FIX.4.2|35=D|55=AAPL|54=1|38=100|40=2|10=128")
    except ValueError as e:
        print("Validation (missing Price for Limit):", e)
