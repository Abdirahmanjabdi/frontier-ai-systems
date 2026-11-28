# Frontier AI Systems

[![ci](https://github.com/Abdirahmanjabdi/frontier-ai-systems/actions/workflows/ci.yml/badge.svg)](https://github.com/Abdirahmanjabdi/frontier-ai-systems/actions/workflows/ci.yml)

A 30-day public build of the ML systems stack, from first principles. It covers
point-in-time data, training internals, GPU kernels, and production inference. Every
claim comes with a test, and every performance number comes with the script that
produced it.

**Focus:** ML Systems and MLOps, with a quantitative research thread that runs
throughout (probability, time series, leakage-free evaluation).
**Window:** 28 Nov to 27 Dec 2026, one tagged release per day.

## Progress

| Day | Date   | Deliverable | Evidence | Release |
|-----|--------|-------------|----------|---------|
| 1   | 28 Nov | Point-in-time SQLite pipeline, PyTorch baseline, profiled bottleneck | [report](benchmarks/results/day01-reference-cloud.md) · [log](notes/daily/day-01.md) | `day-01` |

The full 30-day plan, with daily deliverables and weekly exit criteria, is in
[docs/ROADMAP.md](docs/ROADMAP.md).

## Engineering standards

1. **First principles before frameworks.** Autograd, attention, the as-of join and at
   least one GPU kernel are built from scratch and tested against the library version.
2. **Measured, not asserted.** Each result in `benchmarks/results/` states its hardware
   and reports the median of repeated runs, along with the command that reproduces it.
3. **Correctness is enforced by tests.** Point-in-time and no-leakage rules are encoded
   in `tests/`. An optimized implementation has to pass the same tests as the
   reference.
4. **Production discipline.** `ruff`, `mypy --strict` and `pytest` run in CI on every
   push. Commits are small and the messages explain why.
5. **Honest reporting.** Negative results are kept. When an optimization loses, the
   report says so and explains why.

## Plan at a glance

| Week | Dates          | Theme | Exit criterion |
|------|----------------|-------|----------------|
| 1 | 28 Nov to 4 Dec  | Data, SQL, numerics, profiling | Leakage-tested pipeline; profiled speedup over a reference; IC with a confidence interval |
| 2 | 5 to 11 Dec      | Training internals | Autograd that matches PyTorch gradients; small GPT with a KV cache; measured vs predicted speedup |
| 3 | 12 to 18 Dec     | Linux performance and GPU | Roofline analysis; a tested Triton kernel benchmarked against PyTorch |
| 4 | 19 to 27 Dec     | Serving, MLOps, native extensions | Batched inference service with p50/p99 under load; Rust or C++ hot path; reproducible capstone |

## Day 1 result

On the reference run, a row-by-row Python loop beat the indexed SQL query (0.92x),
even though the as-of index on its own gave a 7x speedup. The cause is a correlated
subquery that runs once per output row. Rewriting it as a range join is the Day 2
deliverable. A second finding: Python's `sqlite3` statement cache returned a stale
`EXPLAIN QUERY PLAN` after `DROP INDEX`. The fix keys the statement on
`PRAGMA schema_version`. See the
[report](benchmarks/results/day01-reference-cloud.md).

## Repository layout

```text
frontier-ai-systems/
├── src/frontier/
│   ├── pit/          # point-in-time SQLite pipeline: schema, synthetic data, features
│   ├── baseline/     # PyTorch baseline: time split, embargo, information coefficient
│   ├── profiling/    # timing and cProfile helpers
│   └── day01.py      # Day 1 end-to-end run
├── tests/            # contracts: no lookahead, SQL matches reference, determinism
├── benchmarks/       # methodology; results/ holds dated, reproducible reports
├── capstone/         # the end-to-end system the month builds toward
├── docs/             # roadmap and release process (RELEASING.md)
├── scripts/          # release tooling
└── notes/daily/      # one engineering log per day
```

New modules (`autograd/`, `gpt/`, `kernels/`, `serving/`, `rust/`) are added on the
day they first contain working, tested code.

## Reproduce

Requires Python 3.12 or later.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu   # or a CUDA build
pip install -e ".[dev]"

ruff check . && ruff format --check . && mypy && pytest
python -m frontier.day01 --report benchmarks/results/day01-$(hostname).md
```

## License

MIT. See [LICENSE](LICENSE).
