"""Day 1 end to end: synthetic data -> point-in-time SQL features -> PyTorch baseline -> profile.

python -m frontier.day01 --tickers 50 --days 750 --report benchmarks/results/day01.md
"""

from __future__ import annotations

import argparse
import platform
import sys
from pathlib import Path

from frontier.pit import build_features_naive, build_features_sql, connect, explain, generate, load
from frontier.pit.pipeline import create_asof_index, has_native_math
from frontier.profiling import profile_top, timeit


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tickers", type=int, default=50)
    ap.add_argument("--days", type=int, default=750)
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--report", type=Path, default=None, help="write a markdown report here")
    args = ap.parse_args(argv)

    data = generate(args.tickers, args.days, seed=args.seed)
    conn = connect()
    load(conn, data, index=False)
    lines = [
        "# Day 1 report",
        "",
        f"- Python {platform.python_version()} on {platform.machine()}, {platform.system()}",
        f"- {args.tickers} tickers x {args.days} days = {len(data.prices):,} price rows, "
        f"{len(data.fundamentals):,} fundamental rows (incl. restatements)",
        "",
        "## Feature build: same contract, four measurements",
        "",
    ]

    t_naive, naive = timeit("naive python", lambda: build_features_naive(conn), repeat=3)
    plan_noidx = explain(conn)
    t_noidx, _ = timeit("sql, no as-of index", lambda: build_features_sql(conn), repeat=3)
    create_asof_index(conn)
    plan_idx = explain(conn)
    t_idx, feats = timeit("sql, with as-of index", lambda: build_features_sql(conn), repeat=3)
    assert len(feats) == len(naive), "implementations disagree on row count"

    udf_conn = connect(force_python_udfs=True)
    load(udf_conn, data, index=True)
    t_udf, _ = timeit(
        "sql, with index, Python UDFs for ln/sqrt", lambda: build_features_sql(udf_conn), repeat=3
    )

    lines += [f"- {t}" for t in (t_naive, t_noidx, t_idx, t_udf)]
    lines += [
        f"- Native SQLite math available: {has_native_math(udf_conn)}",
        f"- Indexed SQL vs naive Python: {t_naive.median / t_idx.median:.2f}x (>1 means SQL wins)",
        f"- Index effect alone: {t_noidx.median / t_idx.median:.1f}x",
        f"- Python UDF penalty: {t_udf.median / t_idx.median:.2f}x",
        "",
        "### Query plan without index",
        "```",
        *plan_noidx,
        "```",
        "### Query plan with index",
        "```",
        *plan_idx,
        "```",
        "",
        "## Where the naive version spends its time (cProfile, cumulative)",
        "```",
        profile_top(lambda: build_features_naive(conn), limit=8).strip(),
        "```",
        "",
    ]

    try:
        from frontier.baseline import train
    except ImportError:
        lines.append("_PyTorch not installed; skipped baseline (`pip install -e '.[ml]'`)._")
    else:
        t_train, m = timeit(
            "train", lambda: train(feats, epochs=args.epochs, seed=args.seed), repeat=1, warmup=0
        )
        lines += [
            "## PyTorch baseline (time split, 5-day embargo)",
            "",
            f"- train rows {m.n_train:,}, test rows {m.n_test:,}, epochs {m.epochs}",
            f"- train MSE {m.train_mse:.3e}, test MSE {m.test_mse:.3e}",
            f"- test IC {m.test_ic:+.4f}",
            f"- {t_train}",
        ]

    report = "\n".join(lines) + "\n"
    print(report)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
