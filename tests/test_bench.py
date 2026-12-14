import csv
import os
import tempfile
import unittest
from pathlib import Path

from bench import baselines, leaderboard, predict, score, write_checks
from bench.pairs import load_pairs, load_predictions, write_blind

HERE = Path(__file__).resolve().parent.parent
KEY = HERE / "fixtures" / "key-sample.csv"
PREDS = HERE / "fixtures" / "preds-sample.csv"


class PairsTest(unittest.TestCase):
    def test_blind_file_has_no_outcomes(self):
        pairs = load_pairs(KEY)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "blind.csv")
            write_blind(pairs, path)
            header = next(csv.reader(open(path)))
            self.assertNotIn("winner", header)
            self.assertNotIn("ratio", header)
            blind = load_pairs(path)
            self.assertTrue(all(p.winner == "" for p in blind))

    def test_segment_winners_and_series(self):
        pairs = {p.pair_id: p for p in load_pairs(KEY)}
        self.assertEqual(pairs["1"].segment_winners, {"senior": "A", "junior": "A"})
        self.assertTrue(pairs["2"].series)


class BaselineTest(unittest.TestCase):
    def test_features(self):
        f = baselines.features("7 Rust crates I use every day")
        self.assertEqual(f["numbered_list"], 1.0)
        self.assertEqual(f["first_person"], 1.0)
        self.assertEqual(f["question"], 0.0)

    def test_rule_prefers_numbered_list_over_question(self):
        p = load_pairs(KEY)[0]
        self.assertEqual(baselines.rule_score(p), "A")
        self.assertEqual(baselines.shorter_title(p), "A")

    def test_fit_is_order_symmetric(self):
        pairs = load_pairs(KEY)
        w = baselines.fit_weights(pairs)
        self.assertEqual(set(w), set(baselines.FEATURES))


class ScoreTest(unittest.TestCase):
    def test_accuracy_buckets_segments(self):
        pairs = load_pairs(KEY)
        r = score.evaluate(pairs, load_predictions(PREDS))
        self.assertEqual(r["n"], 4)
        self.assertAlmostEqual(r["acc"], 0.5)
        self.assertEqual(r["buckets"]["1.5-2x"], (0.0, 1))
        self.assertEqual(r["segments"]["senior"], (1.0, 2))
        lo, hi = r["wilson"]
        self.assertLess(lo, 0.5)
        self.assertGreater(hi, 0.5)

    def test_filters(self):
        pairs = load_pairs(KEY)
        self.assertEqual(len(score.filter_pairs(pairs, min_ratio=2.0)), 3)
        self.assertEqual(len(score.filter_pairs(pairs, exclude_series=True)), 3)

    def test_wilson_edges(self):
        self.assertEqual(score.wilson(0, 0), (0.0, 0.0))
        lo, hi = score.wilson(171, 300)
        self.assertAlmostEqual(lo, 0.513, places=2)
        self.assertAlmostEqual(hi, 0.625, places=2)

    def test_cli_markdown(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "lb.md")
            score.main(["--key", str(KEY), "--pred", f"model={PREDS}", "--baselines", "--markdown", out])
            text = open(out).read()
            self.assertIn("baseline:shorter-title", text)
            self.assertIn("| model |", text)


class PredictTest(unittest.TestCase):
    def test_title_level_hides_source(self):
        p = load_pairs(KEY)[0]
        self.assertNotIn("Example Blog", predict.build_prompt(p, "title"))
        self.assertIn("Example Blog", predict.build_prompt(p, "title_source"))

    def test_prompt_never_leaks_outcome(self):
        p = load_pairs(KEY)[2]
        prompt = predict.build_prompt(p, "title_source")
        self.assertNotIn("3.1", prompt)

    def test_parse_answer(self):
        self.assertEqual(predict.parse_answer("B"), "B")
        self.assertEqual(predict.parse_answer(" a\nbecause"), "A")
        self.assertEqual(predict.parse_answer("neither"), "")

    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "p.jsonl")
            predict.main(["--blind", str(KEY), "--level", "title", "--provider", "export", "--out", out])
            self.assertEqual(len(open(out).readlines()), 4)


class LeaderboardTest(unittest.TestCase):
    def test_runs_vote_and_consistency(self):
        with tempfile.TemporaryDirectory() as d:
            for run, preds in ((1, "ABBB"), (2, "ABBA"), (3, "BBBB")):
                with open(os.path.join(d, f"m-run{run}.csv"), "w") as f:
                    f.write("pair_id,pred\n" + "".join(f"{i + 1},{p}\n" for i, p in enumerate(preds)))
            pairs = load_pairs(KEY)
            row = next(r for r in leaderboard.rows_for(pairs, leaderboard.collect(os.path.join(d, "*-run*.csv")))
                       if r["setup"] == "m")
            self.assertEqual(row["runs"], 3)
            self.assertAlmostEqual(row["mean"], (4 + 3 + 3) / 12)
            self.assertEqual(row["vote"], 1.0)
            self.assertEqual(row["consistency"], 0.5)


class WriteChecksTest(unittest.TestCase):
    def test_checks(self):
        c = write_checks.check("Unlock 10x faster builds with our 3 seamless tricks",
                               "We made builds 3 times faster.", ["3 times faster", "Bazel"])
        self.assertIn("unlock", c["ai_tells"])
        self.assertIn("seamless", c["ai_tells"])
        self.assertIn("10x", c["oversell"])
        self.assertEqual(c["invented_numbers"], ["10"])
        self.assertEqual(c["specifics_total"], 2)


if __name__ == "__main__":
    unittest.main()
