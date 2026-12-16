"""Compare a fresh collect.sh capture with the frozen workloads, without rewriting results."""
import argparse
from collections import Counter
from itertools import zip_longest
from pathlib import Path
from tempfile import TemporaryDirectory

from experiment import LAYOUTS, VICTIM_ENTRIES, reference_design, trace_manifest
from replay import replay, unpack


def address_changes(before, after):
    offsets = Counter()
    moved_lines = []
    for number, (a, b) in enumerate(zip_longest(before, after), 1):
        if a is None or b is None:
            raise ValueError(f"Different trace lengths at record {number}")
        if a == b:
            continue
        op_a, ref_a = a.split()
        op_b, ref_b = b.split()
        addr_a, size_a = ref_a.split(b",")
        addr_b, size_b = ref_b.split(b",")
        if op_a != op_b or size_a != size_b:
            raise ValueError(f"Different operation or width at record {number}")
        first, second = int(addr_a, 16), int(addr_b, 16)
        delta = second - first
        if delta:
            offsets[delta] += 1
        if len(moved_lines) < 5 and first // 64 != second // 64:
            moved_lines.append(number)
    return offsets, moved_lines


def compare(directory):
    fresh = {r["workload"]: r for r in trace_manifest(directory)}
    arrays, _ = reference_design()
    changed = 0
    with TemporaryDirectory() as tmp:
        old, new = Path(tmp) / "old", Path(tmp) / "new"
        for entry in trace_manifest():
            name = entry["workload"]
            other = fresh[name]
            if other["dataset"] != entry["dataset"]:
                raise ValueError(f"Different datasets for {name}")
            unpack(entry, old)
            unpack(other, new, directory)
            with old.open("rb") as a, new.open("rb") as b:
                offsets, moved_lines = address_changes(a, b)
            print(name, entry["trace_sha256"][:12], "->", other["trace_sha256"][:12],
                  f"moved={sum(offsets.values())}", f"top byte offsets={offsets.most_common(5)}",
                  f"first changed 64B start lines at records={moved_lines}")
            if not offsets:
                continue
            for layout, (one, two) in LAYOUTS.items():
                for n in VICTIM_ENTRIES:
                    args = arrays[one], arrays[two], n
                    left, right = replay(old, *args), replay(new, *args)
                    if left != right:
                        changed += 1
                        diff = [f"{k}={left[k]}->{right[k]}" for k in left if left[k] != right[k]]
                        print(f"  {layout}-v{n}", *diff)
    print(f"Changed counter rows: {changed}")
    return changed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture_dir", type=Path, help="CAPTURE_DIR printed by collect.sh")
    compare(parser.parse_args().capture_dir / "recorded")
