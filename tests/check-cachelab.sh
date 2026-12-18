#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

archive=${CACHELAB_ARCHIVE:-../cachelab-handout.tar}
if [[ ! -f $archive ]]; then
    echo "Course archive not found: $archive. Set CACHELAB_ARCHIVE=/path/to/cachelab-handout.tar" >&2
    exit 1
fi
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
tar -xf "$archive" -C "$work" --strip-components=1 \
    cachelab-handout/{test-csim,csim-ref,traces}
cp build/csim "$work/csim"
cd "$work"
chmod u+x test-csim csim-ref csim

# The driver also exits with status 0 when the simulator scores zero.
./test-csim | tee score.log
grep -Fxq 'TEST_CSIM_RESULTS=27' score.log

for name in dave yi yi2 trans long; do
    for geometry in '1 1 2' '2 2 3' '4 4 4' '5 1 5'; do
        read -r s ways b <<< "$geometry"
        args=(-s "$s" -E "$ways" -b "$b" -t "traces/$name.trace")
        rm -f .csim_results
        ./csim-ref "${args[@]}" > ref.stdout
        mv .csim_results ref.results
        ./csim "${args[@]}" > actual.stdout
        if ! diff -u ref.stdout actual.stdout || ! diff -u ref.results .csim_results; then
            printf 'FAIL %s (s E b = %s)\n' "$name" "$geometry" >&2
            exit 1
        fi
    done
done
echo 'PASS 20/20 Cache Lab comparisons (stdout and .csim_results)'
