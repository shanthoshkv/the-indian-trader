from _common import *  # noqa: F401,F403
from _common import _load, _one  # noqa: F401

import re

SKILLS = ROOT / ".claude" / "skills"


class SkillLayoutTests(unittest.TestCase):
    def test_every_skill_has_valid_frontmatter(self):
        dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir())
        self.assertEqual(len(dirs), 30)
        total = 0
        for folder in dirs:
            text = (folder / "SKILL.md").read_text(encoding="utf-8")
            self.assertLess(len(text.splitlines()), 500, folder.name)
            head = text.split("---")[1]
            name = re.search(r"^name: (.+)$", head, re.M).group(1).strip()
            desc = re.search(r'^description: "(.+)"$', head, re.M)
            self.assertEqual(name, folder.name)
            self.assertIsNotNone(desc, f"{folder.name}: description must be one quoted line")
            self.assertLessEqual(len(desc.group(1)), 200, folder.name)
            total += len(desc.group(1))
        self.assertLess(total, 6000, "Skill listing budget")

    def test_merged_skill_references_exist(self):
        for folder in ("setup-card", "book-notes"):
            text = (SKILLS / folder / "SKILL.md").read_text(encoding="utf-8")
            for ref in re.findall(r"`(references/[\w-]+\.md)`", text):
                self.assertTrue((SKILLS / folder / ref).is_file(), ref)


class RouteEvalTests(unittest.TestCase):
    def test_routes_match_evals(self):
        evals = json.loads((ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"]
        for case in evals:
            got = route_request(case["prompt"])
            for key, value in case["expect"].items():
                self.assertEqual(got.get(key), value, case["prompt"])


class AdditionTests(unittest.TestCase):
    def test_tax_heads_and_slab(self):
        path = fixtures_dir() / "journal_review.jsonl"
        blank = review_journal(path, as_of="2026-11-09")
        self.assertFalse(_one(blank, "speculative_business_tax_inr")["ok"])
        taxed = review_journal(path, as_of="2026-11-09", slab_rate=0.3)
        net = _one(taxed, "speculative_business_inr")["value"]
        self.assertEqual(_one(taxed, "speculative_business_tax_inr")["value"], round(max(net, 0) * 0.3, 2))

    def test_ltcg_exemption(self):
        from indian_market.tax import tax_lines

        row = {"id": "D1", "horizon": "delivery", "logged_at_ist": "2025-01-01", "outcome_at_ist": "2026-03-01"}
        payload = {"items": tax_lines([(row, 225000.0)], "2026-11-09")}
        self.assertEqual(_one(payload, "ltcg_equity_tax_inr")["value"], 12500.0)
        short = dict(row, logged_at_ist="2026-01-01")
        payload = {"items": tax_lines([(short, 1000.0)], "2026-11-09")}
        self.assertEqual(_one(payload, "stcg_equity_tax_inr")["value"], 200.0)

    def test_margin_only_from_the_pack(self):
        pack = _load("size_reliance.json")
        pack.update(horizon="futures", lot_size=250, risk_inr=50000)
        self.assertFalse(_one(size_position(pack), "margin_inr")["ok"])
        pack.update(margin_per_lot_inr=100000, capital_inr=50000)
        line = _one(size_position(pack), "margin_inr")
        self.assertTrue(line["ok"])
        self.assertIn("Exceeds capital_inr", line["detail"])

    def test_market_events_need_a_source(self):
        payload = read_results(_load("results_calendar.json"))
        events = [row for row in payload["items"] if row["field"] == "market_event"]
        self.assertEqual([row["ok"] for row in events], [True, False])

    def test_listing_day_flag(self):
        result = clear({"symbol": "X", "exchange": "NSE", "listing_day": True})
        self.assertEqual(result["clearance"], "caution")

    def test_morning_save_writes_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "today" / "morning.json"
            with redirect_stdout(io.StringIO()) as out:
                main(["morning", "--demo", "--save", str(target)])
            self.assertEqual(target.read_text(encoding="utf-8"), out.getvalue())


if __name__ == "__main__":
    unittest.main()
