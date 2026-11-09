from _common import *  # noqa: F401,F403
from _common import _load, _one  # noqa: F401


class Phase3Tests(unittest.TestCase):
    def test_fundamentals_follow_the_fiscal_year(self):
        payload = read_fundamentals(_load("fundamentals_reliance.json"))
        self.assertEqual(_one(payload, "pe")["value"], 25.0)
        self.assertEqual(_one(payload, "roe_pct")["value"], 20.0)
        self.assertEqual(_one(payload, "pledge_pct")["value"], 1.2)
        self.assertEqual(_one(payload, "shareholding_sum_pct")["value"], 100.0)
        pack = _load("fundamentals_reliance.json")
        pack["quarters"][0]["period"] = "Q1 FY2026"
        mismatched = read_fundamentals(pack)
        self.assertFalse(_one(mismatched, "period")["ok"])
        self.assertFalse(_one(mismatched, "pe")["ok"])

    def test_concall_leaves_a_missing_decline_blank(self):
        payload = read_concall(_load("concall_reliance.json"))
        self.assertTrue(_one(payload, "declined")["ok"])
        pack = _load("concall_reliance.json")
        pack["excerpts"] = [row for row in pack["excerpts"] if row["topic"] != "declined"]
        blank = read_concall(pack)
        declined = _one(blank, "declined")
        self.assertFalse(declined["ok"])
        self.assertIsNone(declined["value"])
        path = fixtures_dir() / "reliance_concall_ok.md"
        self.assertTrue(check_brief(path, "concall")["ok"])

    def test_actions_keep_the_ex_date_and_drop_an_unknown_kind(self):
        payload = read_actions(_load("actions_reliance.json"))
        self.assertEqual(_one(payload, "ex_date")["value"], "2026-11-14")
        self.assertIn("dividend", {row["value"] for row in payload["items"] if row["field"] == "corporate_action"})
        pack = _load("actions_reliance.json")
        pack["actions"].append({"kind": "merger", "headline": "Scheme", "source": "fixture:merger"})
        refused = read_actions(pack)
        self.assertTrue(any(not row["ok"] and row["field"] == "corporate_action" for row in refused["items"]))

    def test_results_calendar_is_the_watchlist_from_as_of(self):
        payload = read_results(_load("results_calendar.json"))
        self.assertEqual(_one(payload, "results_meeting", "RELIANCE")["value"], "2026-11-14")
        self.assertFalse(_one(payload, "results_meeting", "TCS")["ok"])
        self.assertNotIn("INFY", {row["symbol"] for row in payload["items"]})
        pack = _load("results_calendar.json")
        pack["watchlist"].append("TSLA")
        refused = read_results(pack)
        tsla = [row for row in refused["items"] if row["symbol"] == "TSLA"]
        self.assertTrue(tsla)
        self.assertFalse(tsla[0]["ok"])


if __name__ == "__main__":
    unittest.main()
