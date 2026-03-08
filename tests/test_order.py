"""Unit tests for order.Order and OrderState."""

import logging
import pytest
from order import Order, OrderState


class TestOrderCreation:
    def test_init_sets_attributes_and_new_state(self):
        order = Order("AAPL", 100, 1)
        assert order.symbol == "AAPL"
        assert order.qty == 100
        assert order.side == 1
        assert order.state == OrderState.NEW


class TestOrderTransitions:
    def test_new_to_acked(self):
        order = Order("AAPL", 100, 1)
        order.transition(OrderState.ACKED)
        assert order.state == OrderState.ACKED

    def test_new_to_rejected(self):
        order = Order("NVDA", 50, 2)
        order.transition(OrderState.REJECTED)
        assert order.state == OrderState.REJECTED

    def test_acked_to_filled(self):
        order = Order("AAPL", 100, 1)
        order.transition(OrderState.ACKED)
        order.transition(OrderState.FILLED)
        assert order.state == OrderState.FILLED

    def test_acked_to_canceled(self):
        order = Order("AAPL", 100, 1)
        order.transition(OrderState.ACKED)
        order.transition(OrderState.CANCELED)
        assert order.state == OrderState.CANCELED

    def test_invalid_transition_from_filled_logs_and_keeps_state(self, caplog):
        order = Order("AAPL", 100, 1)
        order.transition(OrderState.ACKED)
        order.transition(OrderState.FILLED)
        caplog.set_level(logging.WARNING)
        order.transition(OrderState.CANCELED)
        assert order.state == OrderState.FILLED
        assert "not allowed" in caplog.text and "FILLED" in caplog.text

    def test_invalid_transition_new_to_filled_keeps_new(self):
        order = Order("AAPL", 100, 1)
        order.transition(OrderState.FILLED)
        assert order.state == OrderState.NEW

    def test_invalid_transition_acked_to_rejected_keeps_acked(self):
        order = Order("AAPL", 100, 1)
        order.transition(OrderState.ACKED)
        order.transition(OrderState.REJECTED)
        assert order.state == OrderState.ACKED


class TestOrderStateEnum:
    def test_all_states_defined(self):
        assert OrderState.NEW is not None
        assert OrderState.ACKED is not None
        assert OrderState.FILLED is not None
        assert OrderState.CANCELED is not None
        assert OrderState.REJECTED is not None
