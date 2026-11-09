from _common import *  # noqa: F401,F403
from _common import _load, _one  # noqa: F401


class Phase2Tests(unittest.TestCase):
    def test_preopen_stays_blank_before_0900(self):
        payload = build_premarket(_load("premarket.json"))
        preopen = _one(payload, "preopen", "NIFTY")
        self.assertFalse(preopen["ok"])
        self.assertEqual(_one(payload, "weekly_expiry", "NIFTY")["value"], "2026-11-09")
        self.assertEqual(_one(payload, "weekly_expiry", "SENSEX")["value"], "2026-11-12")
        fii = _one(payload, "fii_cash_net", "FII")
        self.assertEqual(fii["freshness"], "previous_session")
        self.assertEqual(fii["session_date"], "2026-11-05")
        gift = _one(payload, "gift_nifty", "GIFTNIFTY")
        self.assertTrue(gift["ok"])
        self.assertIn("Not an NSE or BSE cash print", gift["detail"])
        self.assertEqual(gift["exchange"], "GIFT")

    def test_preopen_prints_after_0900_and_gift_cannot_be_labeled_nse(self):
        pack = _load("premarket.json")
        pack["as_of_ist"] = "2026-11-06T09:08:00+05:30"
        printed = build_premarket(pack)
        self.assertTrue(_one(printed, "preopen", "NIFTY")["ok"])
        self.assertEqual(_one(printed, "preopen", "NIFTY")["value"], 25580.0)
        pack["gift_nifty"]["exchange"] = "NSE"
        refused = build_premarket(pack)
        self.assertFalse(_one(refused, "gift_nifty")["ok"])

    def test_preopen_is_blank_on_a_holiday(self):
        pack = _load("premarket.json")
        pack["session_date"] = "2026-11-10"
        pack["as_of_ist"] = "2026-11-10T09:08:00+05:30"
        pack["preopen"]["as_of_ist"] = "2026-11-10T09:08:00+05:30"
        payload = build_premarket(pack)
        self.assertFalse(_one(payload, "preopen", "NIFTY")["ok"])

    def test_flows_keep_the_session_date_and_refuse_spy(self):
        pack = _load("flows.json")
        pack["deals"].append(
            {"kind": "bulk", "symbol": "SPY", "exchange": "NSE", "qty": 1, "price": 1, "client": "nope"}
        )
        payload = read_flows(pack)
        self.assertEqual(_one(payload, "fii_cash_net")["freshness"], "previous_session")
        self.assertTrue(_one(payload, "deal_qty", "RELIANCE")["ok"])
        spy = [row for row in payload["items"] if row["symbol"] == "SPY"]
        self.assertTrue(spy)
        self.assertFalse(spy[0]["ok"])

    def test_breadth_scores_only_fields_present(self):
        payload = read_breadth(_load("breadth.json"))
        self.assertEqual(_one(payload, "advance_decline_ratio")["value"], 1.5)
        self.assertEqual(_one(payload, "concentration")["value"], "narrow")
        self.assertFalse(_one(payload, "new_highs")["ok"])
        refused = read_breadth({"exchange": "MCX", "session_date": "2026-11-05", "source": "fixture:x"})
        self.assertEqual(refused["error"], "outside_universe")

    def test_rotation_windows(self):
        payload = read_rotation(_load("rotation.json"))
        self.assertEqual(_one(payload, "rs_5d_pct", "NIFTYIT")["value"], 7.0)
        self.assertEqual(_one(payload, "rs_5d_pct", "NIFTYAUTO")["value"], -13.0)
        self.assertFalse(_one(payload, "rs_20d_pct", "NIFTYIT")["ok"])
        self.assertFalse(_one(payload, "rs_60d_pct", "NIFTYIT")["ok"])

    def test_options_chain_does_not_invent_a_lot_or_a_strategy(self):
        payload = read_options(_load("options_nifty.json"))
        self.assertEqual(_one(payload, "put_call_ratio")["value"], 1.2)
        self.assertEqual(_one(payload, "days_to_expiry")["value"], 4)
        self.assertEqual(_one(payload, "call_oi_change_around_spot")["value"], 15)
        self.assertEqual(_one(payload, "nearest_expiry")["value"], "2026-11-09")
        self.assertNotIn("recommendation", {row["field"] for row in payload["items"]})
        pack = _load("options_nifty.json")
        del pack["lot_size"]
        blank = read_options(pack)
        self.assertFalse(_one(blank, "lot_size")["ok"])

    def test_levels_use_the_completed_session_and_the_opening_range(self):
        payload = read_levels(_load("levels_reliance.json"))
        self.assertEqual(_one(payload, "prev_high")["value"], 114)
        self.assertEqual(_one(payload, "week_high")["value"], 114)
        self.assertEqual(_one(payload, "week_low")["value"], 104)
        self.assertEqual(_one(payload, "cpr_pivot")["value"], round((114 + 109 + 112) / 3, 4))
        self.assertEqual(_one(payload, "opening_range_high")["value"], 113.0)
        self.assertEqual(_one(payload, "opening_range_low")["value"], 111.6)

    def test_desk_routes_one_skill_and_stops_when_two_match(self):
        self.assertEqual(route_request("read the tape on RELIANCE")["skill"], "tape-reading")
        self.assertEqual(route_request("fii dii cash yesterday")["skill"], "institutional-flows")
        self.assertEqual(route_request("put call ratio on nifty")["skill"], "options-positioning")
        vague = route_request("what is india vix")
        self.assertFalse(vague["ok"])
        self.assertEqual(vague["error"], "ambiguous")
        self.assertIn("premarket-brief", vague["candidates"])
        self.assertIn("options-positioning", vague["candidates"])
        self.assertEqual(route_request("hello there")["error"], "no_route")


if __name__ == "__main__":
    unittest.main()
