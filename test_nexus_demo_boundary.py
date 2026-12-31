"""Mock-only tests for the unconnected OANDA Practice boundary prototype."""
import unittest
from datetime import datetime, timedelta, timezone

from nexus_demo_boundary import (
    DemoSetupRequired,
    PRACTICE_REST_BASE,
    parse_oanda_practice_price,
    select_oanda_practice_endpoint,
)
from nexus_safety import SafetyError


class DemoBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 31, 2, 40, tzinfo=timezone.utc)
        self.payload = {
            "instrument": "EUR_USD",
            "status": "tradeable",
            "time": self.now.isoformat().replace("+00:00", "Z"),
            "bids": [{"price": "1.0800", "liquidity": 1000}],
            "asks": [{"price": "1.0802", "liquidity": 1000}],
        }

    def test_endpoint_fixed_explicit_practice_only(self):
        self.assertEqual(select_oanda_practice_endpoint(broker="OANDA", account_mode="practice"), PRACTICE_REST_BASE)
        for broker, mode in (("", "practice"), ("OANDA", "live"), ("other", "practice")):
            with self.subTest(broker=broker, mode=mode), self.assertRaises(DemoSetupRequired):
                select_oanda_practice_endpoint(broker=broker, account_mode=mode)

    def test_valid_fixture_becomes_decimal_quote(self):
        quote = parse_oanda_practice_price(self.payload, symbol="EUR/USD", now=self.now)
        self.assertEqual(str(quote.bid), "1.0800")
        self.assertEqual(str(quote.ask), "1.0802")
        self.assertEqual(str(quote.spread), "0.0002")
        self.assertEqual(quote.source, "OANDA fxTrade Practice API")

    def test_symbol_mismatch_rejected(self):
        with self.assertRaisesRegex(SafetyError, "instrument"):
            parse_oanda_practice_price(self.payload, symbol="XAU/USD", now=self.now)

    def test_non_tradeable_status_rejected(self):
        with self.assertRaisesRegex(SafetyError, "not marked tradeable"):
            parse_oanda_practice_price(dict(self.payload, status="non-tradeable"), symbol="EUR/USD", now=self.now)

    def test_stale_quote_rejected(self):
        old = dict(self.payload, time=(self.now - timedelta(seconds=31)).isoformat())
        with self.assertRaisesRegex(SafetyError, "stale quote"):
            parse_oanda_practice_price(old, symbol="EUR/USD", now=self.now)

    def test_future_quote_rejected(self):
        future = dict(self.payload, time=(self.now + timedelta(seconds=6)).isoformat())
        with self.assertRaisesRegex(SafetyError, "future"):
            parse_oanda_practice_price(future, symbol="EUR/USD", now=self.now)

    def test_crossed_or_missing_sides_rejected(self):
        crossed = dict(self.payload, bids=[{"price": "1.09"}], asks=[{"price": "1.08"}])
        with self.assertRaisesRegex(SafetyError, "ask cannot be lower"):
            parse_oanda_practice_price(crossed, symbol="EUR/USD", now=self.now)
        missing = dict(self.payload, bids=[])
        with self.assertRaisesRegex(SafetyError, "incomplete or malformed"):
            parse_oanda_practice_price(missing, symbol="EUR/USD", now=self.now)

    def test_non_object_response_rejected(self):
        with self.assertRaisesRegex(SafetyError, "must be an object"):
            parse_oanda_practice_price([], symbol="EUR/USD", now=self.now)


if __name__ == "__main__":
    unittest.main()
