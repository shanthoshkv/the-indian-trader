"""Shared imports and helpers for the split test files."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date, datetime
from pathlib import Path

import _path  # noqa: F401

from indian_market.actions import read_actions, read_results
from indian_market.analysis import analyze, oi_quadrant
from indian_market.backtest import run_backtest
from indian_market.book import read_book
from indian_market.breadth import read_breadth
from indian_market.briefs import check_brief
from indian_market.concall import read_concall
from indian_market.desk import route_request
from indian_market.flows import read_flows
from indian_market.fundamentals import read_fundamentals
from indian_market.gate import assess_gate
from indian_market.journal import add_outcome, add_plan, open_risk_inr, review_journal, show_journal
from indian_market.levels import read_levels
from indian_market.options_book import read_options
from indian_market.plan import read_plan
from indian_market.premarket import build_premarket
from indian_market.rotation import read_rotation
from indian_market.scanner import scan_list
from indian_market.sizing import size_position
from indian_market.ticket import build_ticket
from indian_market.calendar_in import IST, calendar_status, is_trading_day, next_trading_day, session_state
from indian_market.cli import main
from indian_market.costs import charge_rate, review_status, stamp_rate
from indian_market.expiry import next_expiry
from indian_market.paths import fixtures_dir, repo_root
from indian_market.surveillance import clear
from indian_market.tape import read_tape
from indian_market.morning import run_morning
from indian_market.official import fetch_official, parse_official
from indian_market.session_pack import build_session_pack
from indian_market.strategies import (
    delivery_rs,
    failed_break,
    gap_fill,
    narrow_range,
    opening_gap,
    opening_range_break,
    post_result,
    previous_day_break,
    price_momentum,
    sector_leader,
    vwap_hold,
)
from indian_market.universe import resolve, series_report

ROOT = repo_root()


def _load(name):
    return json.loads((fixtures_dir() / name).read_text(encoding="utf-8"))


def _one(payload, field, symbol=None):
    rows = [
        row
        for row in payload["items"]
        if row["field"] == field and (symbol is None or row["symbol"] == symbol)
    ]
    if len(rows) != 1:
        raise AssertionError(f"{field} {symbol}: {rows}")
    return rows[0]
