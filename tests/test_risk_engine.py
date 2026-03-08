"""Unit tests for risk_engine.RiskEngine."""

import pytest
from order import Order, OrderState
from risk_engine import RiskEngine


class TestRiskEngineCheck:
    def test_check_within_limits_returns_true(self):
        engine = RiskEngine(max_order_size=500, max_position=1000)
        order = Order("AAPL", 100, 1)
        assert engine.check(order) is True

    def test_check_order_size_exceeds_limit_returns_false(self):
        engine = RiskEngine(max_order_size=500, max_position=1000)
        order = Order("NVDA", 600, 1)
        assert engine.check(order) is False

    def test_check_position_would_exceed_limit_returns_false(self):
        engine = RiskEngine(max_order_size=1000, max_position=200)
        order = Order("AAPL", 250, 1)
        assert engine.check(order) is False

    def test_check_after_fill_respects_position(self):
        engine = RiskEngine(max_order_size=500, max_position=300)
        o1 = Order("AAPL", 200, 1)
        assert engine.check(o1) is True
        o1.transition(OrderState.ACKED)
        o1.transition(OrderState.FILLED)
        engine.update_position(o1)
        o2 = Order("AAPL", 150, 1)
        assert engine.check(o2) is False  # 200 + 150 = 350 > 300

    def test_check_sell_reduces_position(self):
        engine = RiskEngine(max_order_size=500, max_position=1000)
        o1 = Order("AAPL", 300, 1)
        o1.transition(OrderState.ACKED)
        o1.transition(OrderState.FILLED)
        engine.update_position(o1)
        o2 = Order("AAPL", 100, 2)
        assert engine.check(o2) is True
        o2.transition(OrderState.ACKED)
        o2.transition(OrderState.FILLED)
        engine.update_position(o2)
        assert engine.get_position("AAPL") == 200

    def test_multiple_symbols_tracked_separately(self):
        engine = RiskEngine(max_order_size=100, max_position=500)
        for sym, qty in [("AAPL", 100), ("NVDA", 80)]:
            o = Order(sym, qty, 1)
            assert engine.check(o) is True
            o.transition(OrderState.ACKED)
            o.transition(OrderState.FILLED)
            engine.update_position(o)
        assert engine.get_position("AAPL") == 100
        assert engine.get_position("NVDA") == 80


class TestRiskEngineUpdatePosition:
    def test_update_position_only_when_filled(self):
        engine = RiskEngine(max_order_size=1000, max_position=2000)
        order = Order("AAPL", 100, 1)
        order.transition(OrderState.ACKED)
        engine.update_position(order)
        assert engine.get_position("AAPL") == 0
        order.transition(OrderState.FILLED)
        engine.update_position(order)
        assert engine.get_position("AAPL") == 100

    def test_get_position_returns_zero_for_unknown_symbol(self):
        engine = RiskEngine()
        assert engine.get_position("XYZ") == 0
