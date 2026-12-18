"""Check scoring on clean data, damaged copies and both sides of each decision."""
import math
import shutil
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path

EXP = Path(__file__).resolve().parents[1] / "experiments"
sys.path.insert(0, str(EXP))
from amat import load_inputs
from check_amat import delay, ranked, timings
from experiment import WORKLOADS, read_csv, save_csv
from sensitivity import (DIRECT, FOUR_WAY, TWO_WAY, bracket, relative_score,
                         weight_range, workload_mix)


class FileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.data = Path(tmp.name) / "experiments"
        (self.data / "recorded").mkdir(parents=True)
        for name in ("configs.csv", "scan-counts.csv", "results.csv", "recorded/manifest.csv"):
            shutil.copyfile(EXP / name, self.data / name)

    def run_script(self, script):
        return subprocess.run([sys.executable, "-OB", str(EXP / script)],
                              cwd=self.data.parent, text=True, capture_output=True)

    def test_bad_inputs_preserve_both_output_files(self):
        out = [self.data / name for name in ("amat.csv", "rankings.csv")]
        for path in out:
            path.write_bytes(b"keep")
        for name, change, message in (
            ("scan-counts", "duplicate", "Duplicate scan row"),
            ("scan-counts", "remove", "Missing scan row"),
            ("scan-counts", {"dataset": "wrong"}, "Trace mismatch"),
            ("scan-counts", {"trace_id": "0"*64}, "Trace mismatch"),
            ("scan-counts", {"demand_accesses": "0"}, "Inconsistent demand"),
            ("scan-counts", {"config_id": "unknown"}, "Unexpected scan row"),
            ("configs", "duplicate", "Duplicate configuration"),
            ("results", "duplicate", "duplicate replay row"),
            ("results", "remove", "Missing replay row"),
            ("results", {"within_budget": "0"}, "Area decision mismatch"),
            ("results", {"memory_requests": "0"}, "Replay counters disagree"),
        ):
            with self.subTest(name=name, change=change):
                path = self.data / (name + ".csv")
                rows = read_csv(EXP / path.name)
                if change == "duplicate":
                    rows.append(rows[-1])
                elif change == "remove":
                    rows.pop()
                else:
                    rows[-1].update(change)
                save_csv(path, rows)
                result = self.run_script("amat.py")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertTrue(all(p.read_bytes() == b"keep" for p in out))
                shutil.copyfile(EXP / path.name, path)

    def test_clean_rebuild_and_corrupted_outputs(self):
        result = self.run_script("amat.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_script("check_amat.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name, field in (("amat.csv", "amat_ns"), ("rankings.csv", "rank")):
            target = self.data / name
            rows = read_csv(target)
            rows[0][field] = "0"
            save_csv(target, rows)
            self.assertNotEqual(self.run_script("check_amat.py").returncode, 0)
            shutil.copyfile(EXP / name, target)


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.configs, cls.counts = load_inputs()
        cls.times = timings(cls.configs, cls.counts, (80, 0, 0))

    def test_extra_costs_and_split_demand_denominator(self):
        c = dict(l1_ns="1", vc_ns="2", l2_ns="3", line_B=64)
        r = dict(l1_accesses=3, vc_queries=2, l2_accesses=1, memory_requests=1, demand_accesses=2)
        self.assertEqual(delay(c, r, 80, 4, 1), D("45"))
        self.assertEqual(delay(dict(c, line_B=128), r, 80, 4, 1), D("47.5"))

    def test_l1_controls(self):
        order = ranked(self.configs, self.times)
        for key, misses, requests, ns, rank in (
            (DIRECT, 223099, 19965, "2.006385", 1),
            ("16k1w-128k2w-128b", 189462, 19965, "2.028258", 2),
            ("8k2w-128k2w-128b", 181217, 19997, "2.088866", 19),
        ):
            row = self.counts["mvt", key]
            self.assertEqual(int(row["l1_misses"]), misses)
            self.assertEqual(int(row["memory_requests"]), requests)
            self.assertEqual(f"{self.times[key]['mvt']:.6f}", ns)
            self.assertEqual(order.index(key) + 1, rank)

    def test_archived_near_crossover_scores(self):
        for scenario, key, rank, score in (
            ((D("47.2"), 0, 0), FOUR_WAY, 3, "0.3527439086"),
            ((80, 4, D("0.1442")), DIRECT, 1, "0.3698854589"),
        ):
            times = timings(self.configs, self.counts, scenario)
            self.assertEqual(ranked(self.configs, times).index(key) + 1, rank)
            self.assertEqual(f"{relative_score(times, key):.10f}", score)

    def test_leave_one_out(self):
        rows = list(workload_mix(self.configs, self.times))
        self.assertEqual([r[3] for r in rows], [1, 8, 1, 1, 2])
        self.assertEqual(rows[1][1], TWO_WAY)
        self.assertEqual(rows[-1][1], "8k1w-128k1w-128b")

    def test_weight_limits_against_direct_weighted_products(self):
        # Cross-check the log bounds using the published ratios, not delay() again.
        ratios = {r["config_id"]: {w: float(r[w]) for w in WORKLOADS}
                  for r in read_csv(EXP / "rankings.csv")
                  if (r["memory_ns"], r["extra_ns_per_64B"], r["l1_refill_extra_ns_per_64B"])
                  == ("80", "0", "0")}
        self.assertEqual(ratios.keys(), self.configs.keys())
        for focus in WORKLOADS:
            low, high = map(float, weight_range(self.times, DIRECT, focus))
            points = [i / 1000 for i in range(1001)]
            points.extend(edge + eps for edge in (low, high) for eps in (-1e-7, 1e-7)
                          if 0 < edge + eps < 1)
            for x in points:
                def cost(k):
                    return math.prod(t ** (x if w == focus else (1-x)/3)
                                     for w, t in ratios[k].items())
                self.assertEqual(min(ratios, key=cost) == DIRECT, low <= x <= high, (focus, x))

    def test_rank_swaps_are_distinct(self):
        for pair, scenario, bounds, rank in (
            ((FOUR_WAY, TWO_WAY), lambda t: (t, 0, 0), ("47.2087", "47.2088"), 3),
            ((DIRECT, TWO_WAY), lambda h: (80, 4, h), ("0.144245", "0.144246"), 1),
        ):
            (lo, a), (hi, b) = bracket(self.configs, self.counts, pair, scenario, *bounds)
            self.assertLessEqual(hi - lo, D("1e-12"))
            self.assertEqual(a[rank - 1:rank + 1], list(pair))
            self.assertEqual(b[rank - 1:rank + 1], list(reversed(pair)))
            self.assertEqual(sum(x != y for x, y in zip(a, b)), 2)


if __name__ == "__main__":
    unittest.main()
