#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
command -v zstd >/dev/null || { echo 'Install zstd to restore the recaptured traces.' >&2; exit 1; }
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
make -s build/csim
python3 -B experiments/check_amat.py
python3 -B experiments/sensitivity.py
cp -R Makefile src experiments "$work/"
for sample in experiments/recaptures/20??-??-??; do
    date=$(basename "$sample")
    echo "Replaying $date"
    dst="$work/experiments/recorded"
    cp "$sample/manifest.csv" "$dst/"
    for kernel in gemm jacobi-2d nussinov mvt; do
        gzip -dc "experiments/recorded/$kernel.trace.gz" > "$work/base.trace"
        zstd -qd --patch-from="$work/base.trace" -c "$sample/$kernel.trace.zst" |
            gzip -n -1 > "$dst/$kernel.trace.gz"
    done

    # Validate both input hashes and compare operations and widths before scoring.
    python3 -B experiments/compare_captures.py "$work/experiments"
    (cd "$work" && bash experiments/run.sh && python3 -B experiments/check_amat.py &&
        python3 -B experiments/sensitivity.py)
    cmp experiments/configs.csv "$work/experiments/configs.csv"
    cp "$work/experiments/rankings.csv" "$work/$date.csv"
done

PYTHONPATH=experiments python3 -B - "$work" <<'PY'
import sys
from pathlib import Path

from amat import SCENARIOS
from check_amat import SCENARIO_FIELDS
from experiment import EXP, read_csv, save_csv


def by_scenario(path):
    groups = {}
    for row in read_csv(path):
        scenario = tuple(int(row[f]) for f in SCENARIO_FIELDS)
        groups.setdefault(scenario, {})[row["config_id"]] = row
    return groups


work = Path(sys.argv[1])
archive = by_scenario(EXP / "rankings.csv")
summary = []
for path in sorted(work.glob("20??-??-??.csv")):
    replay = by_scenario(path)
    for scenario in SCENARIOS:
        old, new = archive[scenario], replay[scenario]
        if old.keys() != new.keys():
            raise ValueError(f"Different candidates in {path.stem} {scenario}")
        first = min(old, key=lambda k: int(old[k]["rank"]))
        best, second = sorted(new, key=lambda k: int(new[k]["rank"]))[:2]
        moves = [abs(int(old[k]["rank"]) - int(new[k]["rank"])) for k in old]
        summary.append(dict(capture=path.stem, **dict(zip(SCENARIO_FIELDS, scenario)),
                            archived_winner=first, archived_score=f"{float(old[first]['geomean_relative_amat']):.8f}",
                            winner=best, score=f"{float(new[best]['geomean_relative_amat']):.8f}",
                            runner_up=second, changed_ranks=sum(m > 0 for m in moves), max_rank_shift=max(moves)))
save_csv(work / "stability.csv", summary)
PY
diff -u experiments/recaptures/stability.csv "$work/stability.csv"
cat "$work/stability.csv"
