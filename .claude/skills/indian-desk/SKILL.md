---
name: indian-desk
description: "Routes an Indian market question to the skill that owns it. Use when the job is unnamed. Scope: NSE and BSE equity, indices, and their F&O only."
---

# Indian desk

This skill picks a skill. It does not answer the market question.

Not investment advice. No order is placed.

## Steps

1. Run:

```
$env:PYTHONPATH = "src"
python -m indian_market.cli desk "the user question"
```

2. When `ok` is true, open the named skill and follow it. Use its command when `command` is not `none`. A `none` command has no calculator. Follow that skill and do not invent a subcommand. Book risk uses `book`. Do not compute the figure in this skill. When `part` is present, open that reference inside the named skill (`setup-card` or `book-notes`). The paper note does not download a paper.
3. When `error` is `ambiguous`, ask which of `candidates` the user wants. Do not pick one.
4. When `error` is `no_route`, say this pack does not have that job. Do not draft an order. A journal line, a scan row, or a ticket exists only when that skill's command wrote it.
5. A symbol `resolve` marks `outside_universe` stops here. Say NSE and BSE only.

The router is a hint. If the user already named a skill, use that skill.
