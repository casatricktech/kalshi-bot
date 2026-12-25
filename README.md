# Kalshi Bot

A small Kalshi bot in Python that trades on paper. It scans Kalshi's daily temperature markets, subtracts the fees and shows whether buying every outcome would lock in a profit.

**No account, no API key, no orders.** The code can't place a trade, and it never asks for a key. You can check that yourself: it's under 200 lines.

New to this? Start with the [Kalshi bot guide](https://polymarket.college/kalshi-bot).

## Quick start

You need Python 3.10 or newer.

```bash
git clone https://github.com/casatricktech/kalshi-bot.git
cd kalshi-bot
pip install -r requirements.txt
python bot.py
```

Real output from December 25, 2026 (shortened):

```text
23:14:35  cost of one Yes on every range
event                    legs    price    fees     edge    sets
KXHIGHNY-26DEC26            6   1.0400  0.0411  -0.0811       4
KXHIGHCHI-26DEC26           6   1.0600  0.0490  -0.1090       1
KXHIGHMIA-26DEC26           6   1.0100  0.0423  -0.0523       1
KXHIGHLAX-26DEC25           6   1.0500  0.0048  -0.0548     225
paper trades 0, paper profit $0.00, paper cash $1000.00
```

Zero trades is the honest result. Every full set cost more than $1, so the bot bought nothing.

## How it works

Each city's temperature event has several ranges, and exactly one of them wins. One Yes on every range always pays $1. If the whole set costs less than $1 **after fees**, the difference is profit.

1. Load the open temperature events for six US cities.
2. Read the order book of every range. Kalshi shows bids only, so a No bid at 56¢ is a Yes offer at 44¢.
3. Add the prices and the taker fees: `0.07 × multiplier × price × (1 − price)` per contract.
4. If a set costs less than $1 by at least `--min-edge`, buy it on paper and log it to `paper_trades.jsonl`.

It reads from `external-api-read.kalshi.com`, the host Kalshi has used for `GET` requests since December 24, 2026. [What changed and how to move your bot](https://polymarket.college/blog/kalshi-api-read-host).

## Options

| Option | Default | What it does |
|---|---|---|
| `--loop SECONDS` | off | Keep scanning |
| `--series` | six cities | Series tickers to scan |
| `--min-edge` | 0.01 | Profit per set required after fees, in dollars |
| `--max-sets` | 100 | Most sets in one paper trade |
| `--cash` | 1000 | Paper money to start with |

**Careful with `--series`:** only use series where exactly one market must settle Yes. If none of them can win, a "full set" can pay nothing.

## Files

| File | Job |
|---|---|
| `bot.py` | The scan loop and the printed table |
| `strategy.py` | Fees, and walking the order books |
| `paper.py` | The paper account and trade log |
| `api.py` | Public market data |

Run the tests with `python -m unittest discover -s tests`.

## Limits to know about

- Paper fills assume you get every offer you see. Books are read one after another, so prices can move during a scan.
- A real bot places one order per range. If one is missed, the set is incomplete and can lose.
- Fees are calculated without Kalshi's rounding, so small real orders can cost slightly more.

## Guides

- [Kalshi bot guide: strategies, fees and order code](https://polymarket.college/kalshi-bot)
- [Fix the Kalshi API 410 Gone error](https://polymarket.college/blog/kalshi-api-410-gone)
- [Polymarket vs Kalshi fees, measured](https://polymarket.college/blog/polymarket-vs-kalshi-fees)
- Trading Polymarket too? See [polymarket-bot](https://github.com/casatricktech/polymarket-bot)

## Need a custom bot?

I build Kalshi and Polymarket bots that run on your server with your keys. [See my work and how it runs](https://polymarket.college/hire), or message me on [Telegram](https://t.me/casatrick).

Follow: [X](https://x.com/casatrick) · [Medium](https://casatrick.medium.com) · [dev.to](https://dev.to/casatrick) · [Substack](https://substack.com/@casatrick)

---

MIT license. Educational only, not financial advice. Not affiliated with Kalshi.
