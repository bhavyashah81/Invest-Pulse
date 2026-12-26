"""Calculations and provider data normalization independent of the dashboard."""

from decimal import Decimal, ROUND_FLOOR
from math import isfinite
from urllib.parse import urlparse


def positive_number(value):
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return value if isfinite(value) and value > 0 else None


def position_size(budget, price):
    if not positive_number(price) or not positive_number(budget):
        raise ValueError("Enter a positive budget and share price.")
    budget, price = Decimal(str(budget)), Decimal(str(price))
    shares = int((budget / price).to_integral_value(rounding=ROUND_FLOOR))
    return shares, budget - shares * price


def news_items(feed):
    for item in feed or []:
        story = item.get("content") or item
        url = (story.get("canonicalUrl") or {}).get("url") or story.get("link")
        title = story.get("title")
        if title and url and urlparse(url).scheme in {"https", "http"}:
            yield title, url
