---
name: opening-gap
description: >
  Builds an opening-gap continuation card for one NSE or BSE symbol from
  the previous close, the open, and the last price already on disk. Use
  when the user asks for an opening gap. NSE and BSE only.
---

# Opening gap

This is a setup card. It calls trade-plan. It is not the post-result card and it does not use a results date.

Not investment advice. This is not an order.

## Steps

1. Carry `prev_close`, `open`, `last`, and `min_gap_pct` from the pack. Carry a surveillance result. Do not invent the minimum.
2. The gap is the open against the previous close. Continuation needs last still beyond the open in that direction.

```json
{
  "symbol": "RELIANCE",
  "exchange": "NSE",
  "series": "EQ",
  "session_date": "2026-11-06",
  "source": "fixture:gap",
  "prev_close": 100,
  "open": 102,
  "last": 104,
  "min_gap_pct": 1,
  "surveillance": {"clearance": "clear", "source": "fixture:surveillance", "session_date": "2026-11-06"}
}
```

3. Run:

```
$env:PYTHONPATH = "src"
python -m indian_market.cli setup --name gap --fixture path\to\setup.json
```

`--demo` is `data/fixtures/setup_gap.json`.

## Output

```
Setup · opening_gap · SYMBOL
Status: ready | blocked | invalid | incomplete
Not investment advice.

| Field | Value | Session | Source |
| --- | --- | --- | --- |

Missing: one line for each item with ok false.
```

Quote entry, invalidation, target, and R from the command. A last price back through the open is `invalid`. Do not size a card that is not `ready`.
