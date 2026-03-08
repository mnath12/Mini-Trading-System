"""Unit tests for logger.Logger (singleton event logger)."""

import json
import tempfile
import pytest

# Reset singleton so tests get a clean Logger with temp path
import logger as logger_module
logger_module.Logger._instance = None

from logger import Logger


@pytest.fixture
def event_logger():
    """Provide a Logger instance with a temp file path."""
    Logger._instance = None
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        path = f.name
    log = Logger(path=path)
    yield log
    log.clear()
    import os
    try:
        os.unlink(path)
    except Exception:
        pass


class TestLoggerSingleton:
    def test_same_instance_returned(self, event_logger):
        log2 = Logger(path="other.json")
        assert event_logger is log2


class TestLoggerLog:
    def test_log_appends_event_with_timestamp_and_type(self, event_logger):
        event_logger.log("OrderCreated", {"symbol": "AAPL", "qty": 100})
        events = event_logger.events()
        assert len(events) == 1
        assert "timestamp" in events[0]
        assert events[0]["event_type"] == "OrderCreated"
        assert events[0]["data"] == {"symbol": "AAPL", "qty": 100}

    def test_log_multiple_events(self, event_logger):
        event_logger.log("A", {"x": 1})
        event_logger.log("B", {"y": 2})
        events = event_logger.events()
        assert len(events) == 2
        assert events[0]["event_type"] == "A"
        assert events[1]["event_type"] == "B"


class TestLoggerSave:
    def test_save_writes_json_file(self, event_logger):
        event_logger.log("Test", {"key": "value"})
        event_logger.save()
        with open(event_logger._path, encoding="utf-8") as f:
            data = json.load(f)
        assert len(data) == 1
        assert data[0]["event_type"] == "Test"
        assert data[0]["data"]["key"] == "value"


class TestLoggerClear:
    def test_clear_removes_events(self, event_logger):
        event_logger.log("X", {})
        assert len(event_logger.events()) == 1
        event_logger.clear()
        assert len(event_logger.events()) == 0
