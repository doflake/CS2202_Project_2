#!/usr/bin/env bash
set -euo pipefail

simulator=${1:?Usage: bash tests/check-reference.sh /path/to/csim-ref}
simulator=$(cd -- "$(dirname -- "$simulator")" && pwd)/$(basename -- "$simulator")
test_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
run_dir=$(mktemp -d)
trap 'rm -f "$run_dir/.csim_results"; rmdir "$run_dir"' EXIT
cd -- "$run_dir"

check() {
    local trace=$1 sets=$2 ways=$3 block=$4 hits=$5 misses=$6 evictions=$7 actual
    local expected="hits:$hits misses:$misses evictions:$evictions"
    rm -f .csim_results
    actual=$("$simulator" -s "$sets" -E "$ways" -b "$block" -t "$test_dir/$trace")
    if [[ "$actual" != "$expected" ]]; then
        printf 'FAIL %s: expected %s, got %s\n' "$trace" "$expected" "$actual" >&2
        return 1
    fi
    if ! printf '%s %s %s\n' "$hits" "$misses" "$evictions" | cmp - .csim_results; then
        printf 'FAIL %s: incorrect or missing .csim_results\n' "$trace" >&2
        return 1
    fi
    printf 'PASS %s: %s\n' "$trace" "$actual"
}

check direct.trace 1 1 2 3 4 2
check conflict.trace 1 1 2 0 4 3
check lru.trace 1 2 2 2 4 2
check capacity.trace 1 2 2 0 6 2
check instruction-only.trace 1 1 2 0 0 0
