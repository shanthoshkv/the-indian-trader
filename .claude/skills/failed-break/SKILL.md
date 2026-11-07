---
name: failed-break
description: >
  Builds a failed-break card for one NSE or BSE symbol when the session
  left the previous day and the last price has come back inside. Use when
  the user asks for a failed break. NSE and BSE only.
---

# Failed break

This is a setup card. It calls trade-plan. A break that is still outside the previous day stays with previous-day-break.

Not investment advice. This is not an order.

## Steps

1. Carry `prev_high`, `prev_low`, `session_high`, `session_low`, and `last`. Carry a surveillance result.
2. An upside break that has returned below the previous high is a short. The invalidation is the session high. A downside break that has returned above the previous low is a long. The invalidation is the session low. Both sides failed is `invalid`.

```json
{
  "symbol": "RELIANCE",
  "exchange": "NSE",
  "series": "EQ",
  "session_date": "2026-11-06",
  "source": "fixture:trap",
  "prev_high": 114,
  "prev_low": 109,
  "session_high": 116,
  "session_low": 110,
  "last": 113,
  "surveillance": {"clearance": "clear", "source": "fixture:surveillance", "session_date": "2026-11-06"}
}
```

3. Run:

```
$env:PYTHONPATH = "src"
python -m indian_market.cli setup --name trap --fixture path\to\setup.json
```

`--demo` is `data/fixtures/setup_trap.json`.

## Output

```
Setup · failed_break · SYMBOL
Status: ready | blocked | invalid | incomplete
Not investment advice.

| Field | Value | Session | Source |
| --- | --- | --- | --- |

Missing: one line for each item with ok false.
```

Quote side, entry, invalidation, target, and R from the command. Do not size a card that is not `ready`.
