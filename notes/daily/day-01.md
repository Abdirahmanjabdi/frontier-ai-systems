# Day 01: The obvious fast path wasn't the fast path

**Date:** 2026-12-01 · **Release:** `day-01` · **Roadmap:** week 1, tooling and Day 1 pipeline

## Objective
Set the direction for the month (ML Systems and MLOps first, quantitative research as a
second thread), set up production tooling, and build one end-to-end mini-project: a
point-in-time SQL data pipeline, a PyTorch baseline, and one profiled bottleneck.

## What shipped
- **Tooling:** `ruff`, `mypy --strict`, `pytest` with coverage, and GitHub Actions CI on
  Python 3.12 and 3.13, including an end-to-end smoke run.
- **`frontier.pit`:** a bitemporal SQLite schema that separates the period a number
  describes from the date it was published, and models restatements. It comes with
  synthetic market data containing 20 to 45 day reporting lags and restatements, a SQL
  feature pipeline (window functions plus an as-of join), and a pure-Python reference
  implementation.
- **`frontier.baseline`:** a PyTorch MLP with a time-ordered split, a 5-day embargo between
  train and test, and normalization fitted on train only. It reports MSE and the
  information coefficient (IC).
- **Tests (11):**
  - SQL output matches the reference implementation.
  - No feature uses data published after its date.
  - A restatement takes effect only from its publication date.
  - Labels are true forward returns.
  - An index changes the query plan but not the results.
  - Training is deterministic.

## Results
Reference run: cloud container, x86_64, Python 3.13, SQLite 3.53, 50 tickers x 750 days.
Median of 3 runs.

| Implementation | Median time |
|----------------|-------------|
| Pure-Python loop | 129 ms |
| SQL, no as-of index | 984 ms |
| SQL, with as-of index | 139 ms |
| SQL, with index, Python UDFs for `ln`/`sqrt` | 196 ms |

Baseline: 25.7k train rows and 6.7k test rows. Test IC is +0.065 for a single seed and a
single split, with no confidence interval yet.

Full report: [day01-reference-cloud.md](../../benchmarks/results/day01-reference-cloud.md)

## Analysis
- The index is worth about 7x. Without it, every output row scans the whole fundamentals
  table (`SCAN f`). With it, each lookup is an index search
  (`SEARCH f USING INDEX ix_fund_asof`).
- Even with the index, the SQL query doesn't beat the Python loop. The as-of lookup is a
  correlated scalar subquery that runs once for each of about 32k rows, while the Python
  version does one sorted scan per ticker. The fix is set-based: precompute each
  fundamental's visibility interval and join on a range.
- Python's `sqlite3` statement cache returned a stale `EXPLAIN QUERY PLAN` after
  `DROP INDEX`. The cache is keyed on the SQL text, and a cached EXPLAIN is not re-planned
  after a schema change. Keying the statement on `PRAGMA schema_version` fixes it, and a
  test now covers it.

## Open questions
- How much of the SQL time is the correlated subquery and how much is the three window
  passes? Next step: time each CTE separately.
- An IC of +0.065 on one split is not evidence of a signal. It needs a bootstrap interval
  and walk-forward validation (days 5 and 6).

## Next
Day 2: rewrite the as-of join as a range join so indexed SQL beats the reference loop,
with every test still passing.
