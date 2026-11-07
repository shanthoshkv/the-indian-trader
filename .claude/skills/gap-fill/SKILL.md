---
name: gap-fill
description: >
  Builds a gap-fill card for one NSE or BSE symbol when the last price has
  come back to the previous close. Use when the user asks for a gap fill.
  NSE and BSE only.
---

# Gap fill

This is a setup card. It calls trade-plan. A gap that is still open stays `invalid`. The opening-gap card owns continuation.

Not investment advice. This is not an order.

## Steps

1. Carry `prev_close`, `open`, `last`, and `min_gap_pct`. Carry a surveillance result. Do not invent the minimum.
2. A gap up that has traded back to the previous close, or through it, is a short. The invalidation is the open. A gap down that has traded back to the previous close is a long. The invalidation is the open.

```json
{
  "symbol": "RELIANCE",
  "exchange": "NSE",
  "series": "EQ",
  "session_date": "2026-11-06",
  "source": "fixture:fill",
  "prev_close": 100,
  "open": 103,
  "last": 100,
  "min_gap_pct": 1,
  "surveillance": {"clearance": "clear", "source": "fixture:surveillance", "session_date": "2026-11-06"}
}
```

3. Run:

```
$env:PYTHONPATH = "src"
python -m indian_market.cli setup --name fill --fixture path\to\setup.json
```

`--demo` is `data/fixtures/setup_fill.json`.

## Output

```
Setup · gap_fill · SYMBOL
Status: ready | blocked | invalid | incomplete
Not investment advice.

| Field | Value | Session | Source |
| --- | --- | --- | --- |

Missing: one line for each item with ok false.
```

Quote side, entry, invalidation, target, and R from the command. Do not size a card that is not `ready`.
