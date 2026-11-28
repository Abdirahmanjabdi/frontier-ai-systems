# Day 01: The fast path wasn't the fast path

Date: 2026-11-28 · Hours (deep): __ · Gate progress: week 1, tooling + pipeline

## What I set out to do
Pick the track, audit my baseline, and stand up one end-to-end mini-project: a point-in-time
SQL pipeline, a PyTorch baseline, and one profiled bottleneck.

## What I built
- Track: ML Systems / MLOps primary, quant secondary.
- Tooling: ruff, mypy --strict, pytest, GitHub Actions CI.
- `frontier.pit`: bitemporal SQLite schema (valid time vs publication time, restatements),
  synthetic market data, SQL feature pipeline with an as-of join, and a pure-Python reference.
- `frontier.baseline`: PyTorch MLP with a time split, 5-day embargo, train-only normalization,
  and information coefficient.
- Tests that fail if a feature can see the future.

## What I measured
Fill in from your own run: `python -m frontier.day01 --report benchmarks/results/day01-$(hostname).md`

| What | Reference (cloud) | My laptop | How measured |
|------|-------------------|-----------|--------------|
| Naive Python feature build | ~129 ms | | median of 3, 50 tickers x 750 days |
| SQL, no as-of index | ~984 ms | | same |
| SQL, with as-of index | ~139 ms | | same |
| Baseline test IC | +0.065 | | 20 epochs, seed 0 |

## What surprised me
- The row-by-row Python loop was about as fast as the indexed SQL query, and faster than it
  on the reference run. The correlated subquery runs once per output row.
- Python's sqlite3 statement cache returned a stale `EXPLAIN QUERY PLAN` after `DROP INDEX`.
  The fix keys the statement text on `PRAGMA schema_version`.

## What broke / what I don't understand yet
-

## Tomorrow
Rewrite the as-of join so indexed SQL beats the naive loop, with every test still green.

---

## LinkedIn draft

> I expected SQL to crush a Python for-loop. On day 1 it lost.
>
> I'm spending the month before my graduate AI engineer role building ML systems from first
> principles, and posting what I measure. Day 1: a point-in-time feature pipeline, where
> each feature may only use data the market could actually see on that date (earnings are
> published weeks after the quarter ends, and sometimes restated).
>
> Same contract, tested against each other:
> • naive Python loop: <your number> ms
> • SQL, no index: <your number> ms
> • SQL, with an as-of index: <your number> ms
>
> The index was worth ~7x. It still didn't beat the loop: a correlated subquery runs once per
> output row. Tomorrow I rewrite it as a range join.
>
> Bonus bug: Python's sqlite3 statement cache served a stale query plan after I dropped the
> index. Measure the thing, then measure the measurement.
>
> Code and tests: <repo link>
>
> Day 1/30. #MLOps #MachineLearning #DataEngineering
