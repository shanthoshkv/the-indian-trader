from _common import *  # noqa: F401,F403
from _common import _load, _one  # noqa: F401


class Phase4Tests(unittest.TestCase):
    def test_plan_r_and_a_wrong_side(self):
        payload = read_plan(_load("plan_reliance.json"))
        self.assertEqual(payload["plan_status"], "ready")
        self.assertEqual(_one(payload, "r_multiple")["value"], 2.0)
        pack = _load("plan_reliance.json")
        pack["invalidation"] = 120
        invalid = read_plan(pack)
        self.assertEqual(invalid["plan_status"], "invalid")
        self.assertFalse(_one(invalid, "r_multiple")["ok"])
        pack["side"] = "buy"
        incomplete = read_plan(pack)
        self.assertEqual(incomplete["plan_status"], "incomplete")
        self.assertFalse(_one(incomplete, "r_multiple")["ok"])

    def test_size_floors_to_the_lot_and_reads_the_charge_sheet(self):
        payload = size_position(_load("size_reliance.json"))
        self.assertEqual(_one(payload, "quantity")["value"], 333)
        self.assertEqual(_one(payload, "stt_inr")["value"], 9.32)
        self.assertFalse(_one(payload, "stamp_inr")["ok"])
        self.assertIsNone(_one(payload, "stamp_inr")["value"])
        self.assertFalse(_one(payload, "gst_inr")["ok"])
        pack = _load("size_reliance.json")
        pack["lot_size"] = 10
        pack["brokerage_inr"] = 20
        sized = size_position(pack)
        self.assertEqual(_one(sized, "quantity")["value"], 330)
        self.assertEqual(_one(sized, "exchange_txn_inr")["value"], 2.27)
        self.assertEqual(_one(sized, "gst_inr")["value"], 4.01)
        blocked = _load("size_reliance.json")
        blocked["horizon"] = "futures"
        blocked["fo_ban"] = True
        refused = size_position(blocked)
        self.assertFalse(_one(refused, "quantity")["ok"])
        self.assertIsNone(_one(refused, "quantity")["value"])
        stale = _load("size_reliance.json")
        stale["as_of"] = "2027-06-01"
        blank = size_position(stale)
        self.assertEqual(_one(blank, "quantity")["value"], 333)
        self.assertFalse(_one(blank, "stt_inr")["ok"])

    def test_gate_pass_and_block(self):
        passed = assess_gate(_load("gate_pass.json"))
        self.assertTrue(passed["ok"])
        self.assertEqual(passed["gate"], "PASS")
        self.assertEqual(passed["reasons"], [])
        cash_expiry = _load("gate_pass.json")
        cash_expiry["expiry_day"] = True
        self.assertEqual(assess_gate(cash_expiry)["gate"], "PASS")
        blocked = {
            "symbol": "RELIANCE",
            "exchange": "NSE",
            "source": "fixture:gate",
            "horizon": "futures",
            "clearance": "blocked",
            "fo_ban": True,
            "near_circuit": True,
            "results_day": True,
            "expiry_day": True,
            "r_multiple": 0.5,
            "min_r": 2,
            "daily_loss_inr": 5000,
            "daily_loss_limit_inr": 5000,
            "planned_trades": 3,
            "max_planned_trades": 3,
            "data_as_of_ist": "2026-11-06T09:00:00+05:30",
            "now_ist": "2026-11-06T12:00:00+05:30",
            "max_age_minutes": 30,
            "costs_as_of": "2027-06-01",
        }
        decision = assess_gate(blocked)
        self.assertTrue(decision["ok"])
        self.assertEqual(decision["gate"], "BLOCK")
        text = " ".join(decision["reasons"])
        for phrase in (
            "clearance is blocked",
            "F&O ban",
            "near the circuit",
            "results day",
            "expires in the session",
            "below the minimum",
            "Daily loss",
            "plan cap",
            "minutes",
            "stale",
        ):
            self.assertIn(phrase, text)

    def test_journal_is_append_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "journal.jsonl"
            pack = {
                "symbol": "RELIANCE",
                "exchange": "NSE",
                "id": "RELIANCE-test",
                "setup": "opening_range_break",
                "planned_risk_inr": 1000,
                "source": "fixture:journal",
                "horizon": "intraday_cash",
            }
            written = add_plan(path, pack, at="2026-11-06T09:20:00+05:30")
            self.assertTrue(written["ok"])
            first = path.read_text(encoding="utf-8")
            later = add_outcome(path, pack["id"], "target_hit", at="2026-11-06T15:30:00+05:30", source="fixture:journal")
            self.assertTrue(later["ok"])
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith(first))
            self.assertEqual(text.splitlines()[0], first.splitlines()[0])
            self.assertEqual(later["entries"][0]["outcome"], "target_hit")
            before = path.read_bytes()
            unknown = add_outcome(path, "missing", "stopped")
            self.assertFalse(unknown["ok"])
            self.assertEqual(unknown["error"], "unknown_id")
            rejected = add_outcome(path, pack["id"], "buy")
            self.assertFalse(rejected["ok"])
            self.assertEqual(rejected["error"], "bad_input")
            self.assertEqual(path.read_bytes(), before)
            sample = show_journal(fixtures_dir() / "journal_sample.jsonl")
            self.assertEqual(sample["entries"][0]["outcome"], "open")
            self.assertEqual(sample["entries"][0]["setup"], "opening_range_break")


if __name__ == "__main__":
    unittest.main()
