"""Public Kalshi market data. No account and no key."""
import time
from decimal import Decimal as D

import requests

# Since December 24, 2026, GET requests have their own host. Orders belong on external-api.kalshi.com.
READ = "https://external-api-read.kalshi.com/trade-api/v2"
http = requests.Session()


def get(path, **params):
    for attempt in range(5):
        r = http.get(READ + path, params=params, timeout=20)
        if r.status_code != 429:
            r.raise_for_status()
            return r.json()
        time.sleep(0.5 * 2 ** attempt)      # Kalshi sends no Retry-After
    raise RuntimeError("still rate limited: " + path)


def fee_multiplier(series):
    return D(str(get(f"/series/{series}")["series"]["fee_multiplier"]))


def events(series):
    """Open events where at most one market can settle Yes."""
    data = get("/events", series_ticker=series, status="open", with_nested_markets="true")["events"]
    return [e for e in data if e["mutually_exclusive"]]


def yes_asks(orderbook):
    """Kalshi's book holds bids only. A No bid at 56c is a Yes offer at 44c."""
    return [(1 - D(price), D(size)) for price, size in orderbook["orderbook_fp"]["no_dollars"] or []]


def asks(ticker):
    return yes_asks(get(f"/markets/{ticker}/orderbook"))
