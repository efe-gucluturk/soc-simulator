import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import soc  # noqa: E402

SC = soc.load_scenarios(Path(__file__).resolve().parent.parent / "scenarios.json")


class Tests(unittest.TestCase):
    def test_bundled_scenarios_valid_and_balanced(self):
        self.assertGreaterEqual(len(SC), 24)
        kinds = {s["karar"] for s in SC}
        self.assertEqual(kinds, {"ESCALATE", "FALSE_POSITIVE"})

    def test_parse_answer(self):
        self.assertEqual(soc.parse_answer(" e "), "ESCALATE")
        self.assertEqual(soc.parse_answer("fp"), "FALSE_POSITIVE")
        self.assertIsNone(soc.parse_answer("belki"))

    def test_grade(self):
        s = {"karar": "ESCALATE"}
        self.assertEqual(soc.grade(s, "ESCALATE", False), 2)
        self.assertEqual(soc.grade(s, "ESCALATE", True), 1)
        self.assertEqual(soc.grade(s, "FALSE_POSITIVE", False), 0)

    def test_perfect_run(self):
        # seed ile sıra sabit; cevapları sıraya göre ver
        import random
        order = SC[:]
        random.Random(1).shuffle(order)
        answers = "\n".join("E" if s["karar"] == "ESCALATE" else "F" for s in order) + "\n"
        score, n = soc.run(SC, io.StringIO(answers), io.StringIO(), seed=1)
        self.assertEqual((score, n), (2 * len(SC), len(SC)))

    def test_hint_reduces_score_and_bad_input_reprompts(self):
        import random
        first = SC[:]
        random.Random(1).shuffle(first)
        a = "E" if first[0]["karar"] == "ESCALATE" else "F"
        score, n = soc.run(SC, io.StringIO(f"?\nxx\n{a}\nQ\n"), io.StringIO(), seed=1)
        self.assertEqual((score, n), (1, 1))

    def test_eof_ends_cleanly(self):
        self.assertEqual(soc.run(SC, io.StringIO(""), io.StringIO(), seed=1), (0, 0))

    def test_deeply_nested_json_is_error_not_crash(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "deep.json"
            p.write_text("[" * 100000 + "]" * 100000)
            self.assertEqual(soc.main(["--senaryo", str(p)]), 2)

    def test_invalid_scenarios_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.json"
            p.write_text(json.dumps([{"id": 1}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                soc.load_scenarios(p)
            p.write_text(json.dumps(SC + [SC[0]]), encoding="utf-8")
            with self.assertRaises(ValueError):
                soc.load_scenarios(p)


if __name__ == "__main__":
    unittest.main()
