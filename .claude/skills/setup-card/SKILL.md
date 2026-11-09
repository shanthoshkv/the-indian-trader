---
name: setup-card
description: "Builds one NSE/BSE setup card (ORB, previous-day break, VWAP hold, gap, gap fill, narrow range, failed break, momentum, delivery-RS, sector leader, post-result) via trade-plan."
---

# Setup card

One card for one symbol. It calls trade-plan. It does not scan a list; a scan stays with scanner. Not investment advice. This is not an order.

## Pick the setup

Open the reference for the setup the user named and follow it. Each one has the pack fields, the command, and the output.

| User asks for | `--name` | Reference |
| --- | --- | --- |
| Opening range break, ORB | `orb` | `references/opening-range-break.md` |
| Previous day high or low break | `pdh` | `references/previous-day-break.md` |
| VWAP hold | `vwap` | `references/vwap-hold.md` |
| Delivery and relative strength | `delivery` | `references/delivery-rs.md` |
| Sector leader | `sector` | `references/sector-leader.md` |
| Post-result gap | `post` | `references/post-result.md` |
| Opening gap continuation | `gap` | `references/opening-gap.md` |
| Gap fill | `fill` | `references/gap-fill.md` |
| Narrow range | `nr` | `references/narrow-range.md` |
| Failed break | `trap` | `references/failed-break.md` |
| Price momentum | `momentum` | `references/price-momentum.md` |

No setup named: ask which one. Do not pick for the user.

```
$env:PYTHONPATH = "src"
python -m indian_market.cli setup --name NAME --fixture path\to\setup.json
```

A card that is not `ready` is not sized.
