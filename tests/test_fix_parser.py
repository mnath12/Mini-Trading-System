"""Unit tests for fix_parser.FixParser."""

import pytest
from fix_parser import FixParser, SOH


class TestFixParserParse:
    """Tests for FixParser.parse()."""

    def test_parse_order_pipe_delimited(self):
        raw = "8=FIX.4.2|35=D|55=AAPL|54=1|38=100|40=2|44=150.25|10=128"
        result = FixParser().parse(raw)
        assert result["8"] == "FIX.4.2"
        assert result["35"] == "D"
        assert result["55"] == "AAPL"
        assert result["54"] == "1"
        assert result["38"] == "100"
        assert result["40"] == "2"
        assert result["44"] == "150.25"
        assert result["10"] == "128"

    def test_parse_market_order_no_price(self):
        raw = "8=FIX.4.2|35=D|55=AAPL|54=1|38=100|40=1|10=128"
        result = FixParser().parse(raw)
        assert result["40"] == "1"
        assert "44" not in result or result.get("44", "").strip() == ""

    def test_parse_quote_with_bid_offer(self):
        raw = "8=FIX.4.2|35=S|55=NVDA|54=1|132=450.50|133=451.00|10=099"
        result = FixParser().parse(raw)
        assert result["35"] == "S"
        assert result["55"] == "NVDA"
        assert result["132"] == "450.50"
        assert result["133"] == "451.00"

    def test_parse_soh_delimited(self):
        raw = "8=FIX.4.2" + SOH + "35=D" + SOH + "55=AAPL" + SOH + "54=1" + SOH + "38=100" + SOH + "40=2" + SOH + "44=150" + SOH + "10=128"
        result = FixParser().parse(raw)
        assert result["55"] == "AAPL"
        assert result["38"] == "100"

    def test_parse_explicit_delimiter(self):
        parser = FixParser(delimiter="|")
        raw = "8=FIX.4.2|35=D|55=MSFT|54=2|38=50|40=1|10=000"
        result = parser.parse(raw)
        assert result["55"] == "MSFT"
        assert result["54"] == "2"


class TestFixParserValidation:
    """Tests for validation (ValueError when required tags missing)."""

    def test_empty_message_raises(self):
        with pytest.raises(ValueError, match="Empty FIX message"):
            FixParser().parse("")
        with pytest.raises(ValueError, match="Empty FIX message"):
            FixParser().parse("   ")

    def test_limit_order_without_price_raises(self):
        raw = "8=FIX.4.2|35=D|55=AAPL|54=1|38=100|40=2|10=128"
        with pytest.raises(ValueError, match="must include Price \\(44\\)"):
            FixParser().parse(raw)

    def test_order_missing_required_tag_raises(self):
        raw = "8=FIX.4.2|35=D|55=AAPL|54=1|38=100|10=128"  # missing 40
        with pytest.raises(ValueError, match="missing required tag"):
            FixParser().parse(raw)

    def test_quote_missing_side_raises(self):
        raw = "8=FIX.4.2|35=S|55=NVDA|132=100|133=101|10=099"
        with pytest.raises(ValueError, match="missing required tag"):
            FixParser().parse(raw)

    def test_quote_without_any_price_raises(self):
        raw = "8=FIX.4.2|35=S|55=NVDA|54=1|10=099"
        with pytest.raises(ValueError, match="at least one price"):
            FixParser().parse(raw)

    def test_invalid_field_no_equals_raises(self):
        raw = "8=FIX.4.2|35=D|55=AAPL|54=1|38=100|40=2|44=150|10=128|BADFIELD"
        with pytest.raises(ValueError, match="Invalid FIX field"):
            FixParser().parse(raw)
