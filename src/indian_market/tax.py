"""Tax heads for closed journal rows. Business income stays blank without the user's slab rate."""

from __future__ import annotations

import json
from datetime import date, timedelta
from typing import Any

from indian_market.evidence import evidence, missing
from indian_market.paths import data_dir
from indian_market.records import as_date

_HEAD = {"intraday_cash": "speculative_business", "futures": "non_speculative_business", "options": "non_speculative_business"}


def _sheet(on: date) -> dict | None:
    sheet = json.loads((data_dir() / "tax.json").read_text(encoding="utf-8"))
    stale = date.fromisoformat(sheet["last_reviewed"]) + timedelta(days=sheet["review_horizon_days"])
    return None if on > stale else sheet


def head_for(row: dict[str, Any], days_over: int = 365) -> str | None:
    horizon = row.get("horizon")
    if horizon != "delivery":
        return _HEAD.get(horizon)
    if not row.get("logged_at_ist") or not row.get("outcome_at_ist"):
        return None
    held = (as_date(row["outcome_at_ist"]) - as_date(row["logged_at_ist"])).days
    return "ltcg_equity" if held > days_over else "stcg_equity"


def tax_lines(scored: list[tuple[dict[str, Any], float]], as_of: str | None, slab_rate: float | None = None) -> list[dict[str, Any]]:
    """scored is (row, net after STT). One financial year is assumed; set-off and carry-forward are not applied."""
    # ponytail: single-FY, no loss set-off; split by FY when journals span April.
    on = as_date(as_of) if as_of else date.today()
    sheet = _sheet(on)
    base = dict(symbol="NSE", exchange="NSE", session_date=as_of, as_of_ist=None, source="data/tax.json", freshness="filing")
    if sheet is None:
        return [missing(symbol="NSE", exchange="NSE", field="tax_inr", source="data/tax.json", detail="Tax sheet review is stale. No rate applied.")]
    days_over = sheet["ltcg_equity"]["holding_days_over"]
    heads: dict[str, float] = {}
    for row, net in scored:
        head = head_for(row, days_over)
        if head is None:
            return [missing(symbol="NSE", exchange="NSE", field="tax_inr", source="data/tax.json", detail=f"{row.get('id')} has no tax head. Delivery rows need logged_at_ist and outcome_at_ist.")]
        heads[head] = heads.get(head, 0.0) + net
    items = []
    for head, net in sorted(heads.items()):
        items.append(evidence(field=f"{head}_inr", value=round(net, 2), unit="INR", detail="Net after STT in this head.", **base))
        if head == "stcg_equity":
            rule = sheet["stcg_equity"]
            tax = max(net, 0) * rule["rate"]
        elif head == "ltcg_equity":
            rule = sheet["ltcg_equity"]
            tax = max(net - rule["exemption_inr"], 0) * rule["rate"]
        elif slab_rate is not None:
            rule = {"source": "user slab rate"}
            tax = max(net, 0) * slab_rate
        else:
            items.append(missing(symbol="NSE", exchange="NSE", field=f"{head}_tax_inr", source="data/tax.json", detail="Business income is taxed at the user's slab. Pass --slab-rate."))
            continue
        items.append(evidence(field=f"{head}_tax_inr", value=round(tax, 2), unit="INR", detail=f"{rule['source']}. Before cess and surcharge. No set-off applied.", **base))
    return items
