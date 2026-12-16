"""Audit both AMAT tables from integer counts with independent decimal arithmetic."""
from decimal import Decimal as D, localcontext
from math import prod

from amat import BASE, SCENARIOS, load_inputs
from experiment import EXP, WORKLOADS, read_csv

SCENARIO_FIELDS = ("memory_ns", "extra_ns_per_64B", "l1_refill_extra_ns_per_64B")


def delay(c, r, memory, extra, refill):
    beats = int(c["line_B"]) // 64 - 1
    return (D(c["l1_ns"]) * int(r["l1_accesses"])
            + D(c["vc_ns"]) * int(r["vc_queries"])
            + (D(c["l2_ns"]) + beats * refill) * int(r["l2_accesses"])
            + (memory + beats * extra) * int(r["memory_requests"])) / int(r["demand_accesses"])


def timings(configs, counts, scenario):
    return {key: {w: delay(c, counts[w, key], *scenario) for w in WORKLOADS}
            for key, c in configs.items()}


def ranked(configs, times, works=WORKLOADS):
    # Normalization and the geometric root are common to every candidate.
    return sorted(configs, key=lambda k: (prod(times[k][w] for w in works),
                                         D(configs[k]["area_mm2"]), k))


def indexed(filename, labels):
    rows = read_csv(EXP / filename)
    entries = {tuple(r[f] for f in SCENARIO_FIELDS + labels): r for r in rows}
    if len(entries) != len(rows):
        raise ValueError(f"Duplicate key in {filename}")
    return entries


def close(actual, expected, label):
    observed = D(actual)
    if not observed.is_finite() or abs(observed - expected) > D("1e-12"):
        raise ValueError(f"{label}: expected {expected}, got {actual}")
    return abs(observed - expected)


def verify(configs, counts):
    details = indexed("amat.csv", ("config_id", "workload"))
    ranks = indexed("rankings.csv", ("config_id",))
    checked, worst = 0, D(0)
    for scenario in SCENARIOS:
        times = timings(configs, counts, scenario)
        for rank, key in enumerate(ranked(configs, times), 1):
            index = (*map(str, scenario), key)
            row = ranks.pop(index, None)
            if not row or int(row["rank"]) != rank or row["area_mm2"] != configs[key]["area_mm2"]:
                raise ValueError(f"Missing or incorrect rank/area for {index}")
            ratios = []
            for work in WORKLOADS:
                label = (*index, work)
                detail = details.pop(label, None)
                if not detail:
                    raise ValueError(f"Missing AMAT for {label}")
                ns = times[key][work]
                ratio = ns / times[BASE][work]
                worst = max(worst, close(detail["amat_ns"], ns, label))
                close(detail["relative_amat"], ratio, label)
                close(row[work], ratio, label)
                ratios.append(ratio)
            close(row["geomean_relative_amat"], prod(ratios) ** (D(1) / len(ratios)), index)
            checked += 1
    if details or ranks:
        raise ValueError("Unexpected rows outside the eligible design/scenario grid")
    print(f"Checked {checked * len(WORKLOADS)} AMAT values and {checked} ranks. "
          f"Max absolute AMAT difference = {worst:.6E} ns")


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 50
        verify(*load_inputs())
