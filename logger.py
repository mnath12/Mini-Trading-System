"""
Event Logger

Singleton that records order creation, state changes, and risk events
for replay and analysis. Persists to a JSON file.
"""

from datetime import datetime, timezone
import json


class Logger:
    """Singleton event logger. Logs to an in-memory buffer and can save to a JSON file."""

    _instance = None

    def __new__(cls, path: str = "events.json", *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, path: str = "events.json"):
        # Only initialize attributes on first creation (path may be ignored on later __init__)
        if not hasattr(self, "_path"):
            self._path = path
            self._events: list[dict] = []

    def log(self, event_type: str, data: dict) -> None:
        """Append an event with timestamp. data must be JSON-serializable."""
        self._events.append({
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "event_type": event_type,
            "data": data,
        })

    def save(self) -> None:
        """Write all logged events to the configured JSON file."""
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self._events, f, indent=2, ensure_ascii=False)

    def events(self) -> list[dict]:
        """Return the current list of events (e.g. for tests or inspection)."""
        return list(self._events)

    def clear(self) -> None:
        """Clear in-memory events (e.g. for tests). Does not modify the file."""
        self._events.clear()


if __name__ == "__main__":
    log = Logger(path="events.json")

    log.log("order_created", {"symbol": "AAPL", "qty": 100, "side": 1})
    log.log("state_change", {"symbol": "AAPL", "old_state": "NEW", "new_state": "ACKED"})
    log.log("state_change", {"symbol": "AAPL", "old_state": "ACKED", "new_state": "FILLED"})
    log.log("risk_event", {"action": "reject", "reason": "order size exceeds limit", "symbol": "NVDA", "qty": 600})

    log.save()
    print("Logged", len(log.events()), "events to", log._path)
