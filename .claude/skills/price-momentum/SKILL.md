---
name: price-momentum
description: >
  Builds a delivery card for one NSE or BSE symbol from that symbol's own
  closes, a lookback, and a skip the user supplied. Use when the user asks
  for price momentum. NSE and BSE only.
---

# Price momentum

This is a setup card. It calls trade-plan. It does not rank a list and it does not scan the market.

Not investment advice. This is not an order.

## Steps

1. Carry `closes` from oldest to newest, `lookback`, `skip`, and `min_return_pct`. Carry a surveillance result. Do not assume a skip of one month. Do not assume a lookback.
2. The window ends `skip` closes before the last close and starts `lookback` closes before that. A return at or beyond the minimum is long. A return at or beyond the minimum the other way is short. The horizon is delivery. Entry is the last close. Invalidation is the close at the start of the window.

```json
{
  "symbol": "RELIANCE",
  "exchange": "NSE",
  "series": "EQ",
  "session_date": "2026-11-06",
  "source": "fixture:momentum",
  "closes": [100, 100, 100, 120, 120],
  "lookback": 2,
  "skip": 1,
  "min_return_pct": 10,
  "surveillance": {"clearance": "clear", "source": "fixture:surveillance", "session_date": "2026-11-06"}
}
```

3. Run:

```
$env:PYTHONPATH = "src"
python -m indian_market.cli setup --name momentum --fixture path\to\setup.json
```

`--demo` is `data/fixtures/setup_momentum.json`.

## Output

```
Setup · price_momentum · SYMBOL
Status: ready | blocked | invalid | incomplete
Not investment advice.

| Field | Value | Session | Source |
| --- | --- | --- | --- |

Missing: one line for each item with ok false.
```

Quote horizon, side, entry, invalidation, target, and R from the command. A return inside the minimum is `invalid`. A start close of zero is `invalid`. Do not size a card that is not `ready`. A foreign paper is not this card. Open `paper-note` for the citation.
