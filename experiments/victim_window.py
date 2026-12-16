"""Find the VC size that rescues half of the non-compulsory L1 misses.

Probe counts only. No area or access time is assumed for uncalibrated sizes.
"""
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from experiment import EXP, LAYOUTS, VICTIM_ENTRIES, read_csv, reference_design, trace_manifest
from replay import replay, unpack


def half_size(hits, repeated, limit=512):
    """First size reaching half, or None when the target is undefined or out of range."""
    if not repeated or 2 * hits(limit) < repeated:
        return None
    # Fixed L1 stream: a smaller LRU victim list is a prefix of each larger one.
    low, high = 0, limit
    while high - low > 1:
        mid = (low + high) // 2
        if 2 * hits(mid) >= repeated:
            high = mid
        else:
            low = mid
    return high


def probe(trace, entry, arrays, layout, controls):
    work = entry["workload"]
    l1, l2 = LAYOUTS[layout]

    @lru_cache(None)
    def sample(n):
        return replay(trace, arrays[l1], arrays[l2], n)

    for n in VICTIM_ENTRIES:
        saved = controls[work, f"{layout}-v{n}"]
        if (saved["trace_id"] != entry["trace_sha256"] or
                any(int(saved[k]) != v for k, v in sample(n).items())):
            raise ValueError(f"Stale control for {work} {layout}-v{n}")

    repeat = sample(0)["l1_capacity"] + sample(0)["l1_conflict"]
    size = half_size(lambda n: sample(n)["vc_hits"], repeat)
    print(work, layout, f"repeat={repeat}", f"hits16={sample(16)['vc_hits']}", end=" ")
    if not repeat:
        print("no repeat misses")
    elif size is None:
        print("N>512", f"hits512={sample(512)['vc_hits']}")
    else:
        lo, hi = sample(size - 1), sample(size)
        print(f"N={size}", f"hits(N-1,N)={lo['vc_hits']},{hi['vc_hits']}",
              f"memory(0,N)={sample(0)['memory_requests']},{hi['memory_requests']}")


def main():
    arrays, _ = reference_design()
    rows = read_csv(EXP / "results.csv")
    controls = {(r["workload"], r["config_id"]): r for r in rows}
    if len(rows) != len(controls):
        raise ValueError("Duplicate workload/configuration in results.csv")
    with TemporaryDirectory() as tmp:
        trace = Path(tmp) / "kernel.trace"
        for entry in trace_manifest():
            unpack(entry, trace)
            for layout in LAYOUTS:
                probe(trace, entry, arrays, layout, controls)


if __name__ == "__main__":
    main()
