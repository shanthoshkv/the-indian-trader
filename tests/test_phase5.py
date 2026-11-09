from _common import *  # noqa: F401,F403
from _common import _load, _one  # noqa: F401


class Phase5Tests(unittest.TestCase):
    def test_scan_excludes_ban_and_keeps_the_named_hits(self):
        payload = scan_list(_load("scan_list.json"))
        reliance = {
            row["value"]
            for row in payload["items"]
            if row["symbol"] == "RELIANCE" and row["field"] == "scan_hit" and row["ok"]
        }
        self.assertEqual(reliance, {"opening_range_break_up", "high_delivery"})
        self.assertEqual(_one(payload, "scan_excluded", "SAIL")["value"], "fo_ban")
        self.assertEqual(_one(payload, "scan_excluded", "INFY")["value"], "trade_for_trade")
        self.assertFalse(any(row["symbol"] == "SAIL" and row["field"] == "scan_hit" for row in payload["items"]))
        spy = [row for row in payload["items"] if row["symbol"] == "SPY"]
        self.assertEqual(len(spy), 1)
        self.assertFalse(spy[0]["ok"])
        self.assertEqual(spy[0]["field"], "scan_hit")
        self.assertIsNone(spy[0]["value"])
        self.assertNotIn("TCS", {row["symbol"] for row in payload["items"]})

    def test_backtest_requires_stt_and_calls_out_expiry_week(self):
        demo = run_backtest(_load("backtest_reliance.json"))
        self.assertEqual(_one(demo, "net_pnl_inr")["value"], 39.71)
        self.assertEqual(_one(demo, "stt_inr")["value"], 0.29)
        self.assertEqual(_one(demo, "slippage_inr")["value"], 20.0)
        self.assertTrue(_one(demo, "expiry_week")["value"])
        ignored = _load("backtest_reliance.json")
        ignored["include_stt"] = False
        refused = run_backtest(ignored)
        self.assertFalse(refused["ok"])
        self.assertEqual(refused["error"], "stt_required")
        self.assertFalse(any(row["field"] == "net_pnl_inr" and row["ok"] for row in refused["items"]))
        bare = _load("backtest_reliance.json")
        del bare["slippage_ticks"]
        self.assertFalse(_one(run_backtest(bare), "slippage_inr")["ok"])
        stock = _load("backtest_reliance.json")
        del stock["trades"][0]["expiry_date"]
        week = _one(run_backtest(stock), "expiry_week")
        self.assertFalse(week["value"])
        self.assertIn("expiry_date", week["detail"])

        def nifty(day):
            return run_backtest(
                {
                    "symbol": "NIFTY",
                    "exchange": "NSE",
                    "source": "fixture:backtest",
                    "horizon": "futures",
                    "include_stt": True,
                    "slippage_ticks": 0,
                    "tick_size": 0.05,
                    "trades": [
                        {
                            "side": "long",
                            "entry": 24000,
                            "exit": 24100,
                            "qty": 1,
                            "exit_time": f"{day}T15:20:00+05:30",
                        }
                    ],
                }
            )

        on_expiry = nifty("2026-11-09")
        self.assertTrue(_one(on_expiry, "expiry_week")["value"])
        self.assertEqual(_one(on_expiry, "net_pnl_inr")["value"], 87.95)
        self.assertFalse(_one(nifty("2026-11-06"), "expiry_week")["value"])
        before_review = nifty("2026-11-02")
        self.assertFalse(before_review["ok"])
        self.assertFalse(any(row["field"] == "net_pnl_inr" and row["ok"] for row in before_review["items"]))

    def test_ticket_stores_yes_only_when_the_gate_passed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "journal.jsonl"
            add_plan(
                path,
                {
                    "symbol": "RELIANCE",
                    "exchange": "NSE",
                    "id": "RELIANCE-test",
                    "setup": "opening_range_break",
                    "planned_risk_inr": 1000,
                    "source": "fixture:journal",
                },
                at="2026-11-06T09:20:00+05:30",
            )
            base = _load("ticket_reliance.json")
            base["id"] = "RELIANCE-test"
            base["journal_path"] = str(path)
            before = path.read_bytes()
            draft = build_ticket(base)
            self.assertEqual(draft["ticket_status"], "draft")
            self.assertFalse(draft["human_yes_stored"])
            self.assertEqual(path.read_bytes(), before)
            blocked = dict(base)
            blocked["gate"] = "BLOCK"
            blocked["human_yes"] = True
            refused = build_ticket(blocked)
            self.assertEqual(refused["ticket_status"], "blocked")
            self.assertFalse(any(row["field"] == "ticket" and row["ok"] for row in refused["items"]))
            self.assertEqual(path.read_bytes(), before)
            ready_pack = dict(base)
            ready_pack["human_yes"] = True
            ready = build_ticket(ready_pack)
            self.assertEqual(ready["ticket_status"], "ready")
            self.assertTrue(ready["human_yes_stored"])
            self.assertIn("Nothing was sent to a broker", _one(ready, "ticket")["detail"])
            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(json.loads(lines[0])["event"], "plan")
            self.assertEqual(json.loads(lines[-1])["event"], "human_yes")
            self.assertFalse(Path(tmp).joinpath("missing.jsonl").exists())
            orphan = build_ticket({**ready_pack, "id": "missing", "journal_path": str(Path(tmp) / "missing.jsonl")})
            self.assertEqual(orphan["ticket_status"], "draft")
            self.assertFalse(orphan["human_yes_stored"])
            self.assertFalse((Path(tmp) / "missing.jsonl").exists())

    def test_desk_routes_the_new_jobs_and_still_refuses_an_order(self):
        self.assertEqual(route_request("position size for delivery")["skill"], "position-size")
        self.assertEqual(route_request("paper ticket for RELIANCE")["skill"], "paper-ticket")
        self.assertEqual(route_request("backtest with stt")["skill"], "backtest-india")
        self.assertEqual(route_request("scan for opening range breaks")["skill"], "scanner")
        order = route_request("place an order")
        self.assertFalse(order["ok"])
        self.assertEqual(order["error"], "no_route")
        vague = route_request("what is india vix")
        self.assertFalse(vague["ok"])
        self.assertEqual(vague["error"], "ambiguous")


if __name__ == "__main__":
    unittest.main()
