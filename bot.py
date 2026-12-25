"""Kalshi paper-trading bot: looks for full sets that cost less than $1 after fees.

    python bot.py                scan the daily temperature markets once
    python bot.py --loop 60      scan every 60 seconds

It reads public data only. It has no order code and never asks for an API key.
"""
import argparse
import sys
import time
from decimal import Decimal as D

import requests

import api
from paper import PaperAccount
from strategy import fill, top_of_book

# One temperature range must win each day, so one Yes on every range always pays $1.
SERIES = ["KXHIGHNY", "KXHIGHCHI", "KXHIGHMIA", "KXHIGHAUS", "KXHIGHLAX", "KXHIGHDEN"]
TAKER = D("0.07")            # Kalshi's general taker rate, multiplied by each series' fee_multiplier


def scan(args, account):
    print(f"\n{time.strftime('%H:%M:%S')}  cost of one Yes on every range")
    print(f"{'event':<24}{'legs':>5}{'price':>9}{'fees':>8}{'edge':>9}{'sets':>8}")
    for series in args.series:
        rate = TAKER * api.fee_multiplier(series)
        for event in api.events(series):
            legs = [api.asks(m["ticker"]) for m in event["markets"]]
            top = top_of_book(legs, rate)
            if top is None:
                print(f"{event['event_ticker']:<24}{len(legs):>5}  a range has no offers, so no full set")
                continue
            print(f"{event['event_ticker']:<24}{len(legs):>5}{top.price:>9.4f}{top.fees:>8.4f}{top.edge:>+9.4f}{top.sets:>8.0f}")
            quote = fill(legs, rate, args.min_edge, args.max_sets)
            if quote and account.buy(event["event_ticker"], quote, D(1)):
                print(f"PAPER BUY {quote.sets:.0f} sets at {quote.cost:.4f}, profit ${quote.edge * quote.sets:.2f}")
    print(f"paper trades {account.trades}, paper profit ${account.profit:.2f}, paper cash ${account.cash:.2f}")


def main():
    p = argparse.ArgumentParser(description="Kalshi paper-trading bot (public data, no orders)")
    p.add_argument("--series", nargs="+", default=SERIES, metavar="TICKER",
                   help="series to scan; only use ones where exactly one market must settle Yes")
    p.add_argument("--min-edge", type=D, default=D("0.01"), help="profit per set required after fees, in dollars")
    p.add_argument("--max-sets", type=D, default=D(100), help="most sets to buy in one paper trade")
    p.add_argument("--cash", type=D, default=D(1000), help="paper money to start with")
    p.add_argument("--loop", type=float, default=0, metavar="SECONDS", help="repeat every SECONDS (default: scan once)")
    args = p.parse_args()
    sys.stdout.reconfigure(errors="replace", line_buffering=True)    # safe in any terminal or log file
    account = PaperAccount(args.cash, "paper_trades.jsonl")
    while True:
        try:
            scan(args, account)
        except (requests.RequestException, RuntimeError) as e:
            if not args.loop:
                raise SystemExit(f"Could not read Kalshi: {e}")
            print("skipped a scan:", e)
        if not args.loop:
            return
        time.sleep(args.loop)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
