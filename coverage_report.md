# Coverage Report

**Mini Trading System** — Test and coverage summary.

---

## Test Session Summary

| Item | Value |
|------|--------|
| Platform | win32 |
| Python | 3.13.9 |
| Pytest | 8.4.2 |
| **Tests collected** | 37 |
| **Tests passed** | 37 |
| **Tests failed** | 0 |
| **Duration** | ~0.13s |

---

## Coverage Summary

| Module | Statements | Missed | Coverage | Missing lines |
|--------|------------|--------|----------|----------------|
| fix_parser.py | 67 | 13 | **81%** | 57, 104–123 |
| logger.py | 29 | 7 | **76%** | 51–59 |
| main.py | 41 | 6 | **85%** | 55–73 |
| order.py | 31 | 9 | **71%** | 55–68 |
| risk_engine.py | 50 | 20 | **60%** | 80–108 |
| **TOTAL** | **218** | **55** | **75%** | — |

---

## Tests by Module

### fix_parser (11 tests)
- `test_parse_order_pipe_delimited`
- `test_parse_market_order_no_price`
- `test_parse_quote_with_bid_offer`
- `test_parse_soh_delimited`
- `test_parse_explicit_delimiter`
- `test_empty_message_raises`
- `test_limit_order_without_price_raises`
- `test_order_missing_required_tag_raises`
- `test_quote_missing_side_raises`
- `test_quote_without_any_price_raises`
- `test_invalid_field_no_equals_raises`

### logger (5 tests)
- `test_same_instance_returned`
- `test_log_appends_event_with_timestamp_and_type`
- `test_log_multiple_events`
- `test_save_writes_json_file`
- `test_clear_removes_events`

### main (4 tests)
- `test_process_valid_order_adds_created_and_filled_events`
- `test_process_invalid_message_logs_rejection`
- `test_process_quote_ignored_no_events`
- `test_process_message_risk_reject_logs_rejected`

### order (9 tests)
- `test_init_sets_attributes_and_new_state`
- `test_new_to_acked`, `test_new_to_rejected`
- `test_acked_to_filled`, `test_acked_to_canceled`
- `test_invalid_transition_from_filled_logs_and_keeps_state`
- `test_invalid_transition_new_to_filled_keeps_new`
- `test_invalid_transition_acked_to_rejected_keeps_acked`
- `test_all_states_defined`

### risk_engine (8 tests)
- `test_check_within_limits_returns_true`
- `test_check_order_size_exceeds_limit_returns_false`
- `test_check_position_would_exceed_limit_returns_false`
- `test_check_after_fill_respects_position`
- `test_check_sell_reduces_position`
- `test_multiple_symbols_tracked_separately`
- `test_update_position_only_when_filled`
- `test_get_position_returns_zero_for_unknown_symbol`

---

## Regenerating This Report

Run tests with coverage and optional JSON report:

```bash
python -m pytest tests/ -v --cov=fix_parser --cov=order --cov=risk_engine --cov=logger --cov=main --cov-report=term-missing --cov-report=json:coverage.json --no-cov-on-fail
```

Coverage JSON is written to `coverage.json` for tooling or custom reports.
