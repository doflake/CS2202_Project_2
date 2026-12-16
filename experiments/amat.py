"""Score each workload, then rank on the equally weighted geometric mean."""
from collections import defaultdict
from math import prod

from experiment import (EXP, LAYOUTS, VICTIM_ENTRIES, WORKLOADS, read_csv,
                        save_csv, trace_manifest)

BASE = "32k8w-256k8w-64b"
# Nominal 80 ns comes from the rounded Core i7 DDR3-1333 measurement in DESIGN.md.
SCENARIOS = [(latency, 0, 0) for latency in (40, 80, 120, 160)] + [(80, 4, 0), (80, 4, 1)]


def load_inputs():
    """Reject mixed or incomplete runs before writing either score table."""
    traces = {r["workload"]: r for r in trace_manifest()}
    rows = read_csv(EXP / "configs.csv")
    if len({c["config_id"] for c in rows}) != len(rows):
        raise ValueError("Duplicate configuration in configs.csv")
    configs = {c["config_id"]: c for c in rows if c["status"] == "eligible"}
    if BASE not in configs:
        raise ValueError(f"Missing eligible baseline {BASE}")

    def check_trace(row):
        work = row["workload"]
        if (row["trace_id"] != traces[work]["trace_sha256"] or
                row["dataset"] != traces[work]["dataset"]):
            raise ValueError(f"Trace mismatch for {work} {row['config_id']}")

    counts, demands = {}, {}
    for row in read_csv(EXP / "scan-counts.csv"):
        work, key = row["workload"], row["config_id"]
        if work not in traces or key not in configs:
            raise ValueError(f"Unexpected scan row for {work} {key}")
        if (work, key) in counts:
            raise ValueError(f"Duplicate scan row for {work} {key}")
        check_trace(row)
        demand = int(row["demand_accesses"])
        if demand <= 0 or demand != demands.setdefault(work, demand):
            raise ValueError(f"Inconsistent demand count for {work} {key}")
        counts[work, key] = row
    if len(counts) != len(configs) * len(WORKLOADS):
        missing = next((w, k) for w in WORKLOADS for k in configs if (w, k) not in counts)
        raise ValueError(f"Missing scan row for {missing[0]} {missing[1]}")

    # Match the independent 0/8/16 replay, including its two over-budget controls.
    layouts = {(c["l1"], c["l2"], c["victim_entries"]): k for k, c in configs.items()}
    if len(layouts) != len(configs):
        raise ValueError("Duplicate eligible cache geometry")
    expected = {(w, *pair, str(n)) for w in WORKLOADS for pair in LAYOUTS.values()
                for n in VICTIM_ENTRIES}
    for old in read_csv(EXP / "results.csv"):
        work = old["workload"]
        geometry = old["l1"], old["l2"], old["victim_entries"]
        if (work, *geometry) not in expected:
            raise ValueError(f"Unexpected or duplicate replay row for {work} {geometry}")
        expected.remove((work, *geometry))
        check_trace(old)
        key = layouts.get(geometry)
        if old["within_budget"] != ("1" if key is not None else "0"):
            raise ValueError(f"Area decision mismatch for {work} {geometry}")
        if key is not None:
            row = counts[work, key]
            if any(row[k] != old[k] for k in row if k != "config_id"):
                raise ValueError(f"Replay counters disagree for {work} {key}")
    if expected:
        raise ValueError(f"Missing replay row for {min(expected)}")
    return configs, counts


def main():
    configs, counts = load_inputs()

    detail, ranking = [], []
    for latency, fill, refill in SCENARIOS:
        ratios = defaultdict(dict)
        scenario = dict(memory_ns=latency, extra_ns_per_64B=fill, l1_refill_extra_ns_per_64B=refill)
        for work in WORKLOADS:
            values = {}
            for key, cfg in configs.items():
                r = counts[work, key]
                cache_ns = sum(int(r[k]) * float(cfg[t]) for k, t in (
                    ("l1_accesses", "l1_ns"), ("vc_queries", "vc_ns"), ("l2_accesses", "l2_ns")))
                extra_beats = int(cfg["line_B"]) // 64 - 1
                penalty = latency + fill * extra_beats
                cache_ns += int(r["l2_accesses"]) * refill * extra_beats
                demand = int(r["demand_accesses"])
                values[key] = (cache_ns + int(r["memory_requests"]) * penalty) / demand
            for key, ns in values.items():
                ratio = ns / values[BASE]
                ratios[key][work] = ratio
                detail.append(dict(**scenario, workload=work, config_id=key, amat_ns=ns, relative_amat=ratio))
        scores = {key: prod(group.values()) ** (1 / len(WORKLOADS)) for key, group in ratios.items()}
        assert scores[BASE] == 1
        order = sorted(scores, key=lambda k: (scores[k], float(configs[k]["area_mm2"]), k))
        for rank, key in enumerate(order, start=1):
            ranking.append(dict(**scenario, rank=rank, config_id=key, area_mm2=configs[key]["area_mm2"],
                                geomean_relative_amat=scores[key], **ratios[key]))
    save_csv(EXP / "amat.csv", detail)
    save_csv(EXP / "rankings.csv", ranking)


if __name__ == "__main__":
    main()
