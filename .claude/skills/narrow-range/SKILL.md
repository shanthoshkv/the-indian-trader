---
name: narrow-range
description: >
  Builds a narrow-range card for one NSE or BSE symbol when the latest bar
  is the unique shortest range in a lookback the user supplied. Use when
  the user asks for a narrow range. NSE and BSE only.
---

# Narrow range

This is a setup card. It calls trade-plan. The lookback comes from the pack. It is not fixed at any published count.

Not investment advice. This is not an order.

## Steps

1. Carry `bars` as high and low from oldest to newest, `lookback` of at least 2, and `last`. Carry a surveillance result.
2. The latest bar has to be the unique minimum high-low in that window. Last above that high is long, and the invalidation is that low. Last below that low is short, and the invalidation is that high.

```json
{
  "symbol": "RELIANCE",
  "exchange": "NSE",
  "series": "EQ",
  "session_date": "2026-11-06",
  "source": "fixture:nr",
  "lookback": 3,
  "last": 11.5,
  "bars": [
    {"high": 12, "low": 10},
    {"high": 14, "low": 11},
    {"high": 11, "low": 10}
  ],
  "surveillance": {"clearance": "clear", "source": "fixture:surveillance", "session_date": "2026-11-06"}
}
```

3. Run:

```
$env:PYTHONPATH = "src"
python -m indian_market.cli setup --name nr --fixture path\to\setup.json
```

`--demo` is `data/fixtures/setup_nr.json`.

## Output

```
Setup · narrow_range · SYMBOL
Status: ready | blocked | invalid | incomplete
Not investment advice.

| Field | Value | Session | Source |
| --- | --- | --- | --- |

Missing: one line for each item with ok false.
```

Quote entry, invalidation, target, and R from the command. A last price inside the narrow bar is `invalid`. A tie for the shortest range is `invalid`. Do not size a card that is not `ready`.
