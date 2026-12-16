"""Run from the repository root after make, using only the standard library."""
import gzip
import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from compare_captures import address_changes
from experiment import WORKLOADS, trace_manifest
from replay import replay, unpack
from victim_window import half_size


class CaptureTests(unittest.TestCase):
    def test_existing_output_is_never_reused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for subdir in ("recorded", "traces"):
                target = root / subdir / subdir
                target.mkdir(parents=True)
                sentinel = target / "keep"
                sentinel.write_bytes(b"control")
                env = dict(os.environ, CAPTURE_DIR=str(target.parent),
                           POLYBENCH_ARCHIVE=str(root / "missing.tar.gz"))
                proc = subprocess.run(["bash", "experiments/collect.sh"], env=env,
                                      capture_output=True, text=True)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn("Refusing to overwrite", proc.stderr)
                self.assertEqual(sentinel.read_bytes(), b"control")
                self.assertEqual(list(target.parent.iterdir()), [target])

    def test_duplicate_workload(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "manifest.csv"
            path.write_text("workload\n" + "\n".join((*WORKLOADS, WORKLOADS[0])) + "\n")
            with self.assertRaises(ValueError):
                trace_manifest(path.parent)

    def test_unpacked_bytes_and_record_count(self):
        data = b" L 0,4\n M 8,8\n"
        entry = dict(workload="tiny", records="2", trace_sha256=hashlib.sha256(data).hexdigest())
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tiny.trace.gz").write_bytes(gzip.compress(data))
            dest = root / "output"
            unpack(entry, dest, root)
            self.assertEqual(dest.read_bytes(), data)
            for wrong in (dict(records="1"), dict(trace_sha256="0"*64)):
                with self.assertRaises(ValueError):
                    unpack({**entry, **wrong}, dest, root)

    def test_address_shifts_do_not_hide_other_changes(self):
        original = [b" L 1000,4\n", b" M 0,8\n"]
        self.assertEqual(address_changes(original, original), ({}, []))
        self.assertEqual(address_changes(original, [b" L 0,4\n", b" M 40,8\n"]),
                         ({-4096: 1, 64: 1}, [1, 2]))
        self.assertEqual(address_changes([b" L 30,4\n"], [b" L 20,4\n"]), ({-16: 1}, []))
        for other in (original[:1], original * 2, [b" S 1000,4\n"], [b" L 1000,8\n"]):
            with self.assertRaises(ValueError):
                address_changes(original, other)


class VictimTests(unittest.TestCase):
    def test_half_includes_ties_but_excludes_unreachable_targets(self):
        self.assertEqual(half_size(lambda n: n, 4, 2), 2)
        self.assertEqual(half_size(lambda n: n, 5, 3), 3)
        self.assertIsNone(half_size(lambda n: n, 5, 2))
        self.assertIsNone(half_size(lambda n: n, 0))

    def test_three_colliding_lines_need_two_slots(self):
        l1 = dict(capacity_B=8, line_B=4, cacti_associativity=1)
        l2 = dict(capacity_B=16, line_B=4, cacti_associativity=2)
        with tempfile.TemporaryDirectory() as tmp:
            trace = Path(tmp) / "probe.trace"
            trace.write_bytes(b" L 0,1\n L 8,1\n L 10,1\n L 0,1\n")
            rows = [replay(trace, l1, l2, n) for n in range(4)]
        self.assertEqual([r["vc_hits"] for r in rows], [0, 0, 1, 1])
        repeat = rows[0]["l1_misses"] - rows[0]["l1_compulsory"]
        self.assertEqual(repeat, 1)
        self.assertEqual(half_size(lambda n: rows[n]["vc_hits"], repeat, 3), 2)


if __name__ == "__main__":
    unittest.main()
