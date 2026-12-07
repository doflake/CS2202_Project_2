# CS2202 Project 2 — P3: Designing a Memory Hierarchy

Course project for **CS2202: Principles of Computer Systems** (Team of 3, Track **P3: Designing a Memory Hierarchy**).

## Core Objective
Given memory traces from a set of PolyBench/C programs and a fixed hardware area budget (Intel Core i7 L1d 32 KiB 8-way + L2 256 KiB 8-way from Lec 11, computed via CACTI at a fixed technology node), design and evaluate L1/L2 cache configurations and enhancements to minimize **AMAT**.

## Required Tasks
1. **Cache Simulator & Validation**: Single-level configurable `(S, E, B)` LRU write-allocate simulator matching `csim-ref` exactly on Cache Lab traces; extend to two levels and cross-check against `valgrind --tool=cachegrind --cache-sim=yes`.
2. **3C Miss Classification**: Classify every miss into Compulsory, Capacity, or Conflict via a same-capacity fully-associative LRU reference.
3. **Workload Analysis**: Trace at least 4 PolyBench/C programs (covering matrix computation, stencils, and irregular access patterns such as `floyd-warshall` / `nussinov`) using `valgrind --tool=lackey --trace-mem=yes` and analyze their 3C breakdown.
4. **Design Space Exploration & Sensitivity Analysis**: Explore L1/L2 configurations within the CACTI area budget, compute AMAT, explain why bigger/more associative is not always better, and run main-memory latency sensitivity analysis.
5. **One Enhancement**: Implement and evaluate one of: next-line prefetching, stride prefetching, or a victim cache (area counted against the budget), explained via 3C breakdown.

## Repository Structure (Handout Section 8)
```text
CS2202_Project_2/
├── README.md
├── docs/              # Course handout & P3 starter guide
├── src/               # Cache simulator, 3C analyzer, enhancement, CACTI helpers
├── tests/             # csim-ref / cachegrind validation & edge-case tests
├── experiments/       # run.sh (one-command reproduction) & results.csv
├── report.pdf         # Final report (due Jan 4)
└── slides.pdf         # 8-min presentation slides
```

## Notes
- Valgrind (`lackey` / `cachegrind`) and `csim-ref` require **Linux x86-64** (e.g., WSL2 / Ubuntu / x86 Linux container or server).
- Keep clean Git commit history and record 5–10 key AI prompts (including failures/rejections) for the final report.
