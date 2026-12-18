"""Re-rank frozen cache counts when the workload mix or transfer cost changes."""
from decimal import Decimal as D, localcontext
from math import prod

from amat import BASE, load_inputs
from check_amat import delay, ranked, timings
from experiment import WORKLOADS

DIRECT = "8k1w-128k2w-128b"
FOUR_WAY = "8k1w-128k4w-128b"
TWO_WAY = "16k2w-128k2w-128b"


def relative_score(times, key, works=WORKLOADS):
    ratios = (times[key][w] / times[BASE][w] for w in works)
    return prod(ratios) ** (D(1) / len(works))


def workload_mix(configs, times):
    """Remove one kernel at a time, keeping the remaining kernels equally weighted."""
    original = ranked(configs, times)[0]
    for omitted in (None, *WORKLOADS):
        works = [w for w in WORKLOADS if w != omitted]
        order = ranked(configs, times, works)
        best = order[0]

        score = relative_score(times, best, works)
        gap = relative_score(times, original, works) / score - 1
        yield omitted, best, score, order.index(original) + 1, 100 * gap


def weight_range(times, winner, focus):
    """Vary one weight, sharing its remainder equally. Ties count as optimal."""
    lower, upper = D(0), D(1)
    for other in times:
        if other == winner:
            continue
        delta = {w: (times[winner][w] / times[other][w]).ln() for w in WORKLOADS}
        single = delta.pop(focus)
        rest = sum(delta.values()) / len(delta)
        # The log cost ratio is rest + weight * (single - rest). Require it <= 0.
        if single > 0 and rest > 0:
            raise ValueError("Expected an equal-weight winner")
        if rest > 0:
            lower = max(lower, rest / (rest - single))
        if single > 0:
            upper = min(upper, rest / (rest - single))
    return lower, upper


def bracket(configs, counts, pair, scenario, left, right):
    """Bracket one sign change for the pair and check both ranks against every candidate."""
    def difference(x):
        def product(key):
            return prod(delay(configs[key], counts[w, key], *scenario(x)) for w in WORKLOADS)
        return product(pair[0]) - product(pair[1])

    lo, hi = D(left), D(right)
    if not difference(lo) < 0 < difference(hi):
        raise ValueError(f"Expected {pair} to reverse between {lo} and {hi}")
    while hi - lo > D("1e-12"):
        mid = (lo + hi) / 2
        if difference(mid) < 0:
            lo = mid
        else:
            hi = mid
    return [(x, ranked(configs, timings(configs, counts, scenario(x)))) for x in (lo, hi)]


def main():
    configs, counts = load_inputs()
    times = timings(configs, counts, (80, 0, 0))
    print("80 ns, no extra cost | omitted | best | score | original rank | original gap")
    for omitted, best, score, rank, gap in workload_mix(configs, times):
        print(omitted or "none", best, f"{score:.8f}", rank, f"{gap:.5f}%")

    winner = ranked(configs, times)[0]
    print("Weight intervals for", winner, "with the other three equally weighted")
    for work in WORKLOADS:
        low, high = weight_range(times, winner, work)
        print(work, f"{100 * low:.5f}% to {100 * high:.5f}%")

    cases = [
        ("DRAM", (FOUR_WAY, TWO_WAY), lambda t: (t, 0, 0), "47", "48", "47.2"),
        ("L2-to-L1 refill", (DIRECT, TWO_WAY), lambda h: (80, 4, h), "0.14", "0.15", "0.1442"),
    ]
    for label, pair, scenario, left, right, probe in cases:
        print(label, "ns", *pair)
        for x, order in bracket(configs, counts, pair, scenario, left, right):
            print(f"{x:.13f}", "ranks", *(order.index(k) + 1 for k in pair), "winner", order[0])
        # Use the same near-crossover cost for every capture, including the archive.
        times = timings(configs, counts, scenario(D(probe)))
        order = ranked(configs, times)
        for key in pair:
            print("Probe", probe, "ns", key, "rank", order.index(key) + 1,
                  "score", f"{relative_score(times, key):.10f}")


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 50
        main()
