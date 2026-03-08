"""Integration tests for main.process_message."""

import main


class TestProcessMessage:
    """Use main.log (the logger process_message writes to) so tests see the same instance."""

    def test_process_valid_order_adds_created_and_filled_events(self):
        main.log.clear()
        raw = "8=FIX.4.2|35=D|55=AAPL|54=1|38=100|40=2|44=150.25|10=128"
        main.process_message(raw)
        events = main.log.events()
        assert len(events) >= 2
        types = [e["event_type"] for e in events]
        assert "OrderCreated" in types
        assert "OrderFilled" in types

    def test_process_invalid_message_logs_rejection(self):
        main.log.clear()
        raw = "8=FIX.4.2|35=D|55=AAPL|54=1|38=100|40=2|10=128"  # limit without 44
        main.process_message(raw)
        events = main.log.events()
        assert len(events) == 1
        assert events[0]["event_type"] == "OrderRejected"
        assert "reason" in events[0]["data"]

    def test_process_quote_ignored_no_events(self):
        main.log.clear()
        raw = "8=FIX.4.2|35=S|55=NVDA|54=1|132=100|133=101|10=099"
        main.process_message(raw)
        # process_message only handles 35=D; quote is ignored, no OrderCreated
        events = main.log.events()
        assert len(events) == 0

    def test_process_message_risk_reject_logs_rejected(self):
        main.log.clear()
        # Use a huge order so risk check fails (default max_order_size=1000)
        raw = "8=FIX.4.2|35=D|55=AAPL|54=1|38=2000|40=1|10=128"
        main.process_message(raw)
        events = main.log.events()
        assert len(events) == 2  # OrderCreated + OrderRejected
        assert events[0]["event_type"] == "OrderCreated"
        assert events[1]["event_type"] == "OrderRejected"
        assert "risk check failed" in events[1]["data"].get("reason", "")
