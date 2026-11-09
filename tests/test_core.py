from _common import *  # noqa: F401,F403
from _common import _load, _one  # noqa: F401


class UniverseTests(unittest.TestCase):
    def test_reliance_defaults_to_nse(self):
        got = resolve("reliance")
        self.assertTrue(got["ok"])
        self.assertEqual(got["exchange"], "NSE")
        self.assertEqual(got["bse_code"], "500325")
        self.assertTrue(got["verified"])

    def test_reliance_bse_keeps_the_scrip_code(self):
        got = resolve("RELIANCE", "BSE")
        self.assertEqual(got["exchange"], "BSE")
        self.assertEqual(got["bse_code"], "500325")

    def test_suffixes(self):
        self.assertEqual(resolve("TCS.NS")["exchange"], "NSE")
        self.assertEqual(resolve("TCS.BO")["exchange"], "BSE")

    def test_indexes(self):
        self.assertEqual(resolve("NIFTY")["exchange"], "NSE")
        self.assertEqual(resolve("SENSEX")["exchange"], "BSE")
        self.assertEqual(resolve("bank nifty")["symbol"], "BANKNIFTY")

    def test_us_ticker_is_refused(self):
        got = resolve("AAPL")
        self.assertFalse(got["ok"])
        self.assertEqual(got["error"], "outside_universe")

    def test_mcx_exchange_is_refused(self):
        got = resolve("CRUDEOIL", "MCX")
        self.assertFalse(got["ok"])

    def test_unknown_nse_symbol_is_unverified(self):
        got = resolve("ZYDUSLIFE")
        self.assertTrue(got["ok"])
        self.assertFalse(got["verified"])
        self.assertEqual(got["exchange"], "NSE")


class CalendarTests(unittest.TestCase):
    def test_continuous_session(self):
        now = datetime(2026, 11, 6, 10, 0, tzinfo=IST)
        self.assertEqual(session_state(now)["phase"], "continuous")

    def test_preopen_limit_window(self):
        now = datetime(2026, 11, 6, 9, 7, tzinfo=IST)
        self.assertEqual(session_state(now)["phase"], "preopen_limit")

    def test_diwali_closure(self):
        now = datetime(2026, 11, 10, 10, 0, tzinfo=IST)
        state = session_state(now)
        self.assertEqual(state["phase"], "holiday")
        self.assertIn("Balipratipada", state["name"])

    def test_muhurat_window(self):
        during = datetime(2026, 11, 8, 14, 30, tzinfo=IST)
        before = datetime(2026, 11, 8, 10, 0, tzinfo=IST)
        self.assertEqual(session_state(during)["phase"], "muhurat")
        self.assertEqual(session_state(before)["phase"], "closed")

    def test_bse_only_january_election(self):
        day = date(2026, 1, 15)
        self.assertFalse(is_trading_day(day, "BSE"))
        self.assertTrue(is_trading_day(day, "NSE"))

    def test_naive_datetime_is_ist(self):
        now = datetime(2026, 11, 6, 16, 0)
        self.assertEqual(session_state(now)["phase"], "closed")


class ExpiryTests(unittest.TestCase):
    def test_nifty_weekly_shifts_off_diwali_tuesday(self):
        got = next_expiry("NIFTY", "2026-11-06")
        self.assertEqual(got["weekly"], "2026-11-09")
        self.assertEqual(got["monthly"], "2026-11-23")

    def test_sensex_weekly_is_thursday(self):
        got = next_expiry("SENSEX", "2026-11-06")
        self.assertEqual(got["weekly"], "2026-11-12")

    def test_banknifty_has_no_weekly(self):
        got = next_expiry("BANKNIFTY", "2026-11-06")
        self.assertIsNone(got["weekly"])
        self.assertEqual(got["monthly"], "2026-11-23")

    def test_sensex_shifts_off_bakri_id(self):
        got = next_expiry("SENSEX", "2026-05-27")
        self.assertEqual(got["weekly"], "2026-05-27")

    def test_us_index_has_no_expiry_here(self):
        got = next_expiry("SPY", "2026-11-06")
        self.assertFalse(got["ok"])

    def test_stock_alias_is_not_given_a_nifty_weekly(self):
        got = next_expiry("STOCK", "2026-11-06")
        self.assertFalse(got["ok"])
        self.assertEqual(got["error"], "outside_universe")


class CostTests(unittest.TestCase):
    def test_review_is_current_on_the_snapshot_date(self):
        status = review_status(date(2026, 11, 6))
        self.assertTrue(status["ok"])

    def test_review_goes_stale(self):
        status = review_status(date(2027, 6, 1))
        self.assertFalse(status["ok"])


class SurveillanceTests(unittest.TestCase):
    def test_ban_cautions_cash_and_blocks_fo(self):
        facts = {
            "symbol": "SAIL",
            "exchange": "NSE",
            "series": "EQ",
            "fo_ban": True,
            "session_date": "2026-11-05",
            "source": "fixture:ban",
        }
        self.assertEqual(clear(facts, segment="cash")["clearance"], "caution")
        self.assertEqual(clear(facts, segment="fo")["clearance"], "blocked")

    def test_trade_for_trade(self):
        facts = {"symbol": "X", "exchange": "NSE", "series": "BE", "trade_for_trade": True}
        self.assertEqual(clear(facts)["clearance"], "caution")


class AnalysisTests(unittest.TestCase):
    def test_quadrants(self):
        self.assertEqual(oi_quadrant(1, 1), "long_buildup")
        self.assertEqual(oi_quadrant(-1, 1), "short_buildup")
        self.assertEqual(oi_quadrant(-1, -1), "long_unwinding")
        self.assertEqual(oi_quadrant(1, -1), "short_covering")

    def test_demo_pack(self):
        import json

        pack = json.loads((fixtures_dir() / "reliance_bars.json").read_text(encoding="utf-8"))
        got = analyze(pack)
        fields = {item["field"]: item for item in got["items"]}
        self.assertEqual(fields["close"]["value"], 108.0)
        self.assertEqual(fields["delivery_pct"]["value"], 50.0)
        self.assertFalse(fields["return_20d_pct"]["ok"])
        self.assertGreater(fields["rs_vs_benchmark_pct"]["value"], 0)
        self.assertEqual(fields["fut_oi_quadrant"]["value"], "long_buildup")
        self.assertEqual(fields["close"]["source"], "fixture:nse-cm-bhavcopy")


class TapeTests(unittest.TestCase):
    def test_opening_range_excludes_the_0930_bar(self):
        import json

        pack = json.loads((fixtures_dir() / "reliance_tape.json").read_text(encoding="utf-8"))
        got = read_tape(pack)
        fields = {item["field"]: item for item in got["items"]}
        self.assertEqual(fields["tape_mode"]["value"], "session")
        self.assertEqual(fields["opening_range_high"]["value"], 109.2)
        self.assertEqual(fields["opening_range_low"]["value"], 107.6)
        self.assertEqual(fields["last_vs_vwap"]["value"], "above")
        self.assertEqual(fields["delivery_pct"]["freshness"], "previous_session")

    def test_prints_without_a_feed_stay_blank(self):
        got = read_tape({"symbol": "RELIANCE", "exchange": "NSE", "mode": "prints", "source": "none"})
        prints = next(item for item in got["items"] if item["field"] == "prints")
        self.assertFalse(prints["ok"])
        self.assertIsNone(prints["value"])


class BriefTests(unittest.TestCase):
    def test_sourced_research_passes(self):
        got = check_brief(fixtures_dir() / "reliance_research_ok.md", "research")
        self.assertTrue(got["ok"], got["problems"])

    def test_unsourced_research_fails(self):
        got = check_brief(fixtures_dir() / "reliance_research_bad.md", "research")
        self.assertFalse(got["ok"])
        self.assertTrue(any("source" in problem for problem in got["problems"]))
        self.assertTrue(any("buy" in problem.lower() for problem in got["problems"]))


class CliTests(unittest.TestCase):
    def _run(self, argv):
        with redirect_stdout(io.StringIO()):
            return main(argv)

    def test_resolve_refusal_exits_2(self):
        self.assertEqual(self._run(["resolve", "TSLA"]), 2)

    def test_analyze_demo_exits_0(self):
        self.assertEqual(self._run(["analyze", "--demo"]), 0)

    def test_analyze_without_evidence_exits_2(self):
        self.assertEqual(self._run(["analyze"]), 2)

    def test_check_brief(self):
        path = str(fixtures_dir() / "reliance_research_ok.md")
        self.assertEqual(self._run(["check-brief", path, "--kind", "research"]), 0)

    def test_phase2_and_3_demos_exit_0_and_refuse_a_missing_file(self):
        commands = (
            "premarket",
            "flows",
            "breadth",
            "rotation",
            "options",
            "levels",
            "fundamentals",
            "concall",
            "actions",
            "results",
        )
        for command in commands:
            self.assertEqual(self._run([command, "--demo"]), 0, command)
            self.assertEqual(self._run([command]), 2, command)

    def test_desk_command(self):
        self.assertEqual(self._run(["desk", "read the tape on RELIANCE"]), 0)
        self.assertEqual(self._run(["desk", "hello there"]), 2)

    def test_phase4_and_5_demos_exit_0_and_refuse_a_missing_file(self):
        commands = ("plan", "size", "gate", "scan", "backtest", "ticket", "journal-add")
        for command in commands:
            self.assertEqual(self._run([command, "--demo"]), 0, command)
            self.assertEqual(self._run([command]), 2, command)
        for command in ("morning", "journal-review", "series"):
            self.assertEqual(self._run([command, "--demo"]), 0, command)
            self.assertEqual(self._run([command]), 2, command)
        self.assertEqual(self._run(["setup", "--name", "orb", "--demo"]), 0)
        self.assertEqual(self._run(["setup", "--name", "orb"]), 2)
        self.assertEqual(self._run(["fetch", "--kind", "cash_bhav", "--demo"]), 0)
        self.assertEqual(self._run(["fetch", "--kind", "cash_bhav"]), 2)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["journal-show", "--demo"])
        self.assertEqual(code, 0)
        shown = json.loads(buf.getvalue())
        self.assertIn("Fixture journal", shown["detail"])
        self.assertEqual(shown["entries"][0]["outcome"], "open")


if __name__ == "__main__":
    unittest.main()
