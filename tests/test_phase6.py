from _common import *  # noqa: F401,F403
from _common import _load, _one  # noqa: F401


class Phase6Tests(unittest.TestCase):
    def test_setup_cards_pass_and_fail(self):
        orb = opening_range_break(_load("setup_orb.json"))
        self.assertEqual(orb["plan_status"], "ready")
        self.assertEqual(orb["setup"], "opening_range_break")
        self.assertEqual(_one(orb, "entry")["value"], 114)
        self.assertEqual(_one(orb, "invalidation")["value"], 111)
        self.assertEqual(_one(orb, "target")["value"], 120)
        self.assertEqual(_one(orb, "r_multiple")["value"], 2.0)
        inside = dict(_load("setup_orb.json"))
        inside["last"] = 112
        self.assertEqual(opening_range_break(inside)["plan_status"], "invalid")
        be = dict(_load("setup_orb.json"))
        be["series"] = "BE"
        self.assertEqual(opening_range_break(be)["plan_status"], "blocked")

        pdh = previous_day_break(_load("setup_pdh.json"))
        self.assertEqual(pdh["plan_status"], "ready")
        self.assertEqual(_one(pdh, "entry")["value"], 116)
        self.assertEqual(_one(pdh, "invalidation")["value"], 114)
        self.assertEqual(_one(pdh, "target")["value"], 120)
        self.assertEqual(_one(pdh, "r_multiple")["value"], 2.0)
        quiet = dict(_load("setup_pdh.json"))
        quiet["last"] = 112
        self.assertEqual(previous_day_break(quiet)["plan_status"], "invalid")

        held = vwap_hold(_load("setup_vwap.json"))
        self.assertEqual(held["plan_status"], "ready")
        self.assertEqual(held["setup"], "vwap_hold")
        self.assertEqual(_one(held, "entry")["value"], 114)
        self.assertEqual(_one(held, "invalidation")["value"], 112)
        self.assertEqual(_one(held, "target")["value"], 118)
        self.assertEqual(_one(held, "r_multiple")["value"], 2.0)
        under = dict(_load("setup_vwap.json"))
        under["last"] = 112
        self.assertEqual(vwap_hold(under)["plan_status"], "invalid")

        delivered = delivery_rs(_load("setup_delivery.json"))
        self.assertEqual(delivered["plan_status"], "ready")
        self.assertEqual(delivered["setup"], "delivery_rs")
        self.assertEqual(_one(delivered, "horizon")["value"], "delivery")
        self.assertEqual(_one(delivered, "entry")["value"], 112)
        self.assertEqual(_one(delivered, "invalidation")["value"], 109)
        self.assertEqual(_one(delivered, "target")["value"], 118)
        self.assertEqual(_one(delivered, "r_multiple")["value"], 2.0)
        thin = dict(_load("setup_delivery.json"))
        thin["delivery_pct"] = 40
        self.assertEqual(delivery_rs(thin)["plan_status"], "invalid")
        bare = dict(_load("setup_delivery.json"))
        bare.pop("min_delivery_pct")
        self.assertNotEqual(delivery_rs(bare)["plan_status"], "ready")

        leader = sector_leader(_load("setup_sector.json"))
        self.assertEqual(leader["plan_status"], "ready")
        self.assertEqual(leader["setup"], "sector_leader")
        self.assertEqual(_one(leader, "r_multiple")["value"], 2.0)
        other = dict(_load("setup_sector.json"))
        other["sector"] = "NIFTYAUTO"
        self.assertEqual(sector_leader(other)["plan_status"], "invalid")

        gap = post_result(_load("setup_post.json"))
        self.assertEqual(gap["plan_status"], "ready")
        self.assertEqual(gap["setup"], "post_result")
        self.assertEqual(_one(gap, "side")["value"], "long")
        self.assertEqual(_one(gap, "entry")["value"], 104)
        self.assertEqual(_one(gap, "invalidation")["value"], 100)
        self.assertEqual(_one(gap, "target")["value"], 112)
        self.assertEqual(_one(gap, "r_multiple")["value"], 2.0)
        self.assertFalse(_one(gap, "ex_date")["ok"])
        same_day = dict(_load("setup_post.json"))
        same_day["session_date"] = same_day["results_date"]
        self.assertEqual(post_result(same_day)["plan_status"], "blocked")

    def test_contract_identity_keeps_the_cash_demo_ready(self):
        cash = read_plan(_load("plan_reliance.json"))
        self.assertEqual(cash["plan_status"], "ready")
        futures = _load("plan_reliance.json")
        futures["horizon"] = "futures"
        self.assertEqual(read_plan(futures)["plan_status"], "incomplete")
        options = _load("plan_reliance.json")
        options["horizon"] = "options"
        options["expiry_date"] = "2026-11-24"
        options["lot_size"] = 250
        self.assertEqual(read_plan(options)["plan_status"], "incomplete")
        self.assertFalse(_one(read_plan(options), "option")["ok"])

    def test_morning_pass_skips_a_ticket_and_block_skips_it_too(self):
        passed = run_morning(_load("morning.json"))
        self.assertTrue(passed["ok"])
        self.assertEqual(passed["chain_status"], "gate_pass")
        self.assertFalse(any(row["field"] == "ticket" and row["ok"] for row in passed["items"]))
        blocked = _load("morning.json")
        blocked["gate"]["fo_ban"] = True
        blocked["gate"]["horizon"] = "futures"
        stopped = run_morning(blocked)
        self.assertEqual(stopped["chain_status"], "BLOCK")
        self.assertFalse(any(row["field"] == "ticket" and row["ok"] for row in stopped["items"]))

    def test_journal_review_numbers_and_open_risk(self):
        path = fixtures_dir() / "journal_review.jsonl"
        payload = review_journal(path, as_of="2026-11-06")
        self.assertEqual(_one(payload, "hit_rate")["value"], 0.5)
        self.assertEqual(_one(payload, "avg_r")["value"], 0.5)
        self.assertEqual(_one(payload, "net_after_stt_inr")["value"], 794.8)
        self.assertEqual(_one(payload, "open_risk_inr")["value"], 1000)
        self.assertEqual(_one(payload, "horizon_hit_rate")["value"], 0.5)
        self.assertEqual(_one(payload, "horizon_hit_rate")["detail"], "intraday_cash")
        self.assertEqual(_one(payload, "expiry_week_hit_rate")["detail"], "false")
        self.assertEqual(_one(payload, "expiry_week_hit_rate")["value"], 0.5)
        self.assertEqual(_one(payload, "net_after_charges_inr")["value"], 793.55)
        self.assertEqual(open_risk_inr(path), 1000)
        nets = sorted(row["value"] for row in payload["items"] if row["field"] == "trade_net_inr" and row["ok"])
        self.assertEqual(nets, [-202.45, 997.25])

    def test_outcome_stores_realized_r_and_demo_does_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "journal.jsonl"
            add_plan(
                path,
                {
                    "symbol": "RELIANCE",
                    "exchange": "NSE",
                    "id": "ORB-test",
                    "setup": "opening_range_break",
                    "planned_risk_inr": 1000,
                    "source": "fixture:journal",
                    "entry": 100,
                    "qty": 100,
                    "side": "long",
                },
                at="2026-11-06T09:20:00+05:30",
            )
            add_outcome(
                path,
                "ORB-test",
                "target_hit",
                at="2026-11-06T15:20:00+05:30",
                source="fixture:journal",
                realized_r=2,
                exit_price=110,
            )
            row = show_journal(path)["entries"][0]
            self.assertEqual(row["realized_r"], 2)
            self.assertEqual(row["exit_price"], 110)
            before = path.read_bytes()
            with redirect_stdout(io.StringIO()):
                code = main(["journal-outcome", "--demo", "--id", "ORB-test", "--outcome", "stopped", "--path", str(path)])
            self.assertEqual(code, 0)
            self.assertEqual(path.read_bytes(), before)

    def test_gate_optional_checks_skip_when_absent_and_block_when_set(self):
        passed = assess_gate(_load("gate_pass.json"))
        self.assertEqual(passed["gate"], "PASS")
        self.assertEqual(passed["reasons"], [])
        for key, value in (
            ("muhurat", True),
            ("ex_date_today", True),
            ("record_date_today", True),
            ("board_meeting_today", True),
        ):
            pack = _load("gate_pass.json")
            pack[key] = value
            decision = assess_gate(pack)
            self.assertEqual(decision["gate"], "BLOCK", key)
        distance = _load("gate_pass.json")
        distance["circuit_distance_inr"] = 1
        distance["min_circuit_distance_inr"] = 5
        self.assertEqual(assess_gate(distance)["gate"], "BLOCK")
        risk = _load("gate_pass.json")
        risk["open_risk_inr"] = 5000
        self.assertEqual(assess_gate(risk)["gate"], "BLOCK")

    def test_series_report_does_not_rewrite_the_book(self):
        book = ROOT / "data" / "symbols.json"
        before = book.read_bytes()
        report = series_report(fixtures_dir() / "series_sample.csv")
        self.assertEqual(book.read_bytes(), before)
        self.assertEqual(report["verified"], 1)
        self.assertEqual(report["unverified"], ["ZYDUSLIFE"])
        self.assertEqual(report["refused"][0]["symbol"], "SPY")

    def test_official_fixtures_parse_and_a_bad_url_stays_blank(self):
        session = "2026-11-06"
        cash = parse_official("cash_bhav", fixtures_dir() / "official_cash.csv", session, "fixture:official_cash.csv")
        self.assertEqual(_one(cash, "close", "RELIANCE")["value"], 112)
        self.assertEqual(_one(cash, "delivery_pct", "RELIANCE")["value"], 62)
        ban = parse_official("ban", fixtures_dir() / "official_ban.csv", session, "fixture:official_ban.csv")
        self.assertIs(True, _one(ban, "fo_ban", "SAIL")["value"])
        contract = parse_official("contract", fixtures_dir() / "official_contract.csv", session, "fixture:official_contract.csv")
        self.assertEqual(_one(contract, "lot_size", "NIFTY")["value"], 65)
        self.assertEqual(_one(contract, "tick_size", "NIFTY")["value"], 0.05)
        failed = fetch_official("cash_bhav", session, url="not-a-url")
        self.assertFalse(failed["ok"])
        self.assertEqual(failed["error"], "no_evidence")
        self.assertFalse(any(row["ok"] for row in failed["items"]))

    def test_backtest_drawdown_and_exchange_charge_stay_beside_the_demo_net(self):
        demo = run_backtest(_load("backtest_reliance.json"))
        self.assertEqual(_one(demo, "net_pnl_inr")["value"], 39.71)
        self.assertEqual(_one(demo, "stt_inr")["value"], 0.29)
        self.assertEqual(_one(demo, "slippage_inr")["value"], 20.0)
        self.assertEqual(_one(demo, "exchange_txn_inr")["value"], 0.07)
        self.assertEqual(_one(demo, "max_drawdown_inr")["value"], 0)
        self.assertEqual(_one(demo, "horizon_net_pnl_inr")["value"], 39.71)
        loser = _load("backtest_reliance.json")
        loser["trades"].append(
            {
                "side": "long",
                "entry": 118,
                "exit": 100,
                "qty": 10,
                "exit_time": "2026-11-24T15:25:00+05:30",
                "expiry_date": "2026-11-24",
            }
        )
        drawn = run_backtest(loser)
        self.assertGreater(_one(drawn, "max_drawdown_inr")["value"], 0)
        bse = _load("backtest_reliance.json")
        bse["exchange"] = "BSE"
        blank = run_backtest(bse)
        self.assertEqual(_one(blank, "net_pnl_inr")["value"], 39.71)
        self.assertEqual(_one(blank, "exchange_txn_inr")["value"], 0.09)

    def test_next_session_after_the_friday_result_is_muhurat(self):
        self.assertEqual(next_trading_day("2026-11-06").isoformat(), "2026-11-08")

    def test_desk_keeps_the_scan_sentence_and_routes_the_new_jobs(self):
        self.assertEqual(route_request("scan for opening range breaks")["skill"], "scanner")
        self.assertEqual(route_request("orb setup")["part"], "opening-range-break")
        self.assertEqual(route_request("opening range strategy")["part"], "opening-range-break")
        self.assertEqual(route_request("vwap on reliance")["skill"], "tape-reading")
        self.assertEqual(route_request("vwap hold")["part"], "vwap-hold")
        self.assertEqual(route_request("delivery and relative strength")["part"], "delivery-rs")
        self.assertEqual(route_request("journal")["skill"], "trade-journal")
        self.assertEqual(route_request("journal review")["skill"], "journal-review")
        self.assertEqual(route_request("previous day break")["part"], "previous-day-break")
        self.assertEqual(route_request("sector leader")["part"], "sector-leader")
        self.assertEqual(route_request("post result")["part"], "post-result")
        self.assertEqual(route_request("morning chain")["skill"], "morning-chain")
        self.assertEqual(route_request("parse the bhav copy")["skill"], "official-files")
        self.assertEqual(route_request("trading mandate")["part"], "mandate")
        self.assertEqual(route_request("investment thesis")["part"], "thesis-memo")
        self.assertEqual(route_request("short case")["part"], "short-case")
        self.assertEqual(route_request("book risk")["skill"], "book-risk")
        self.assertEqual(route_request("book risk")["command"], "book")
        self.assertEqual(route_request("session pack")["skill"], "official-files")
        self.assertEqual(route_request("session pack")["command"], "fetch")
        self.assertEqual(route_request("pair trade")["part"], "pair-note")
        self.assertEqual(route_request("investment committee")["part"], "ic-note")
        self.assertEqual(route_request("investment committee")["command"], "none")
        self.assertEqual(route_request("risk gate")["skill"], "risk-gate")
        self.assertEqual(route_request("place an order")["error"], "no_route")
        vague = route_request("what is india vix")
        self.assertEqual(vague["error"], "ambiguous")
        self.assertEqual(route_request("opening gap")["part"], "opening-gap")
        self.assertEqual(route_request("gap fill")["part"], "gap-fill")
        self.assertEqual(route_request("narrow range")["part"], "narrow-range")
        self.assertEqual(route_request("failed break")["part"], "failed-break")
        self.assertEqual(route_request("price momentum")["part"], "price-momentum")
        self.assertEqual(route_request("price momentum")["command"], "setup")
        paper = route_request("research paper")
        self.assertEqual(paper["part"], "paper-note")
        self.assertEqual(paper["command"], "none")
        self.assertEqual(route_request("hedge fund paper")["part"], "paper-note")
        self.assertEqual(route_request("paper ticket")["skill"], "paper-ticket")
        self.assertNotEqual(route_request("market research").get("skill"), "paper-note")


if __name__ == "__main__":
    unittest.main()
