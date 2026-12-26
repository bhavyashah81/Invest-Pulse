from decimal import Decimal
from unittest import TestCase
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

from analysis_utils import news_items, position_size, positive_number


class DashboardTests(TestCase):
    def test_whole_shares_preserve_cents(self):
        self.assertEqual(position_size(0.30, 0.10), (3, Decimal("0.00")))
        self.assertEqual(position_size(100, 33.33), (3, Decimal("0.01")))

    def test_missing_prices(self):
        for value in [None, -1, 0, "NaN", "not available"]:
            self.assertIsNone(positive_number(value))
            with self.assertRaises(ValueError):
                position_size(100, value)

    def test_legacy_and_nested_headlines(self):
        rows = [{"title": "A", "link": "https://example.org/a"}, {},
                {"content": {"title": "B", "canonicalUrl": {"url": "https://example.org/b"}}}]
        self.assertEqual([label for label, _ in news_items(rows)], ["A", "B"])

    @patch("yfinance.Ticker")
    def test_app_with_fixture_quotes_and_no_social_keys(self, ticker):
        ticker.return_value.info = {"currentPrice": 40, "shortName": "Fixture"}
        ticker.return_value.history.return_value = pd.DataFrame(
            {"Close": [39.0, 40.0]}, index=pd.date_range("2025-01-01", periods=2))
        ticker.return_value.news = []
        app = AppTest.from_file("main_.py").run(timeout=25)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[-1].value, "25")
