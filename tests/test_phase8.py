from _common import *  # noqa: F401,F403
from _common import _load, _one  # noqa: F401


class Phase8Tests(unittest.TestCase):
    def test_new_setup_cards_pass_and_fail(self):
        gap = opening_gap(_load("setup_gap.json"))
        self.assertEqual(gap["plan_status"], "ready")
        self.assertEqual(gap["setup"], "opening_gap")
        self.assertEqual(_one(gap, "side")["value"], "long")
        self.assertEqual(_one(gap, "entry")["value"], 104)
        self.assertEqual(_one(gap, "invalidation")["value"], 102)
        self.assertEqual(_one(gap, "target")["value"], 108)
        self.assertEqual(_one(gap, "r_multiple")["value"], 2.0)
        back = dict(_load("setup_gap.json"))
        back["last"] = 101
        self.assertEqual(opening_gap(back)["plan_status"], "invalid")
        down = dict(_load("setup_gap.json"))
        down["open"] = 98
        down["last"] = 96
        faded = opening_gap(down)
        self.assertEqual(_one(faded, "side")["value"], "short")
        self.assertEqual(_one(faded, "entry")["value"], 96)
        self.assertEqual(_one(faded, "invalidation")["value"], 98)
        self.assertEqual(_one(faded, "target")["value"], 92)

        filled = gap_fill(_load("setup_fill.json"))
        self.assertEqual(filled["plan_status"], "ready")
        self.assertEqual(filled["setup"], "gap_fill")
        self.assertEqual(_one(filled, "side")["value"], "short")
        self.assertEqual(_one(filled, "entry")["value"], 100)
        self.assertEqual(_one(filled, "invalidation")["value"], 103)
        self.assertEqual(_one(filled, "target")["value"], 94)
        self.assertEqual(_one(filled, "r_multiple")["value"], 2.0)
        open_gap = dict(_load("setup_fill.json"))
        open_gap["last"] = 101
        self.assertEqual(gap_fill(open_gap)["plan_status"], "invalid")
        down_fill = dict(_load("setup_fill.json"))
        down_fill["open"] = 97
        down_fill["last"] = 100
        bought = gap_fill(down_fill)
        self.assertEqual(_one(bought, "side")["value"], "long")
        self.assertEqual(_one(bought, "entry")["value"], 100)
        self.assertEqual(_one(bought, "invalidation")["value"], 97)
        self.assertEqual(_one(bought, "target")["value"], 106)

        narrow = narrow_range(_load("setup_nr.json"))
        self.assertEqual(narrow["plan_status"], "ready")
        self.assertEqual(narrow["setup"], "narrow_range")
        self.assertEqual(_one(narrow, "entry")["value"], 11.5)
        self.assertEqual(_one(narrow, "invalidation")["value"], 10)
        self.assertEqual(_one(narrow, "target")["value"], 14.5)
        self.assertEqual(_one(narrow, "r_multiple")["value"], 2.0)
        inside = dict(_load("setup_nr.json"))
        inside["last"] = 10.5
        self.assertEqual(narrow_range(inside)["plan_status"], "invalid")
        tied = dict(_load("setup_nr.json"))
        tied["bars"] = [{"high": 11, "low": 10}, {"high": 14, "low": 11}, {"high": 11, "low": 10}]
        self.assertEqual(narrow_range(tied)["plan_status"], "invalid")
        bare = dict(_load("setup_nr.json"))
        bare.pop("lookback")
        self.assertNotEqual(narrow_range(bare)["plan_status"], "ready")

        trap = failed_break(_load("setup_trap.json"))
        self.assertEqual(trap["plan_status"], "ready")
        self.assertEqual(trap["setup"], "failed_break")
        self.assertEqual(_one(trap, "side")["value"], "short")
        self.assertEqual(_one(trap, "entry")["value"], 113)
        self.assertEqual(_one(trap, "invalidation")["value"], 116)
        self.assertEqual(_one(trap, "target")["value"], 107)
        self.assertEqual(_one(trap, "r_multiple")["value"], 2.0)
        held = dict(_load("setup_trap.json"))
        held["last"] = 115
        self.assertEqual(failed_break(held)["plan_status"], "invalid")
        both = dict(_load("setup_trap.json"))
        both["session_low"] = 108
        both["last"] = 111
        self.assertEqual(failed_break(both)["plan_status"], "invalid")

        momentum = price_momentum(_load("setup_momentum.json"))
        self.assertEqual(momentum["plan_status"], "ready")
        self.assertEqual(momentum["setup"], "price_momentum")
        self.assertEqual(_one(momentum, "horizon")["value"], "delivery")
        self.assertEqual(_one(momentum, "side")["value"], "long")
        self.assertEqual(_one(momentum, "entry")["value"], 120)
        self.assertEqual(_one(momentum, "invalidation")["value"], 100)
        self.assertEqual(_one(momentum, "target")["value"], 160)
        self.assertEqual(_one(momentum, "r_multiple")["value"], 2.0)
        flat = dict(_load("setup_momentum.json"))
        flat["closes"] = [100, 100, 100, 100, 100]
        self.assertEqual(price_momentum(flat)["plan_status"], "invalid")
        zero = dict(_load("setup_momentum.json"))
        zero["closes"] = [0, 0, 0, 10, 10]
        self.assertEqual(price_momentum(zero)["plan_status"], "invalid")
        no_skip = dict(_load("setup_momentum.json"))
        no_skip.pop("skip")
        self.assertNotEqual(price_momentum(no_skip)["plan_status"], "ready")

    def test_cli_demo_runs_the_new_setups(self):
        expected = {"gap": 104, "fill": 100, "nr": 11.5, "trap": 113, "momentum": 120}
        for name, entry in expected.items():
            with redirect_stdout(io.StringIO()) as buf:
                code = main(["setup", "--name", name, "--demo"])
            self.assertEqual(code, 0, name)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["plan_status"], "ready", name)
            self.assertEqual(_one(payload, "entry")["value"], entry, name)


if __name__ == "__main__":
    unittest.main()
