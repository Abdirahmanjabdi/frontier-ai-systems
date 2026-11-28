"""The point-in-time contract, written as tests. If these pass, the pipeline cannot see
the future. If you change the pipeline, these are what you must keep green."""

from __future__ import annotations

import math
import sqlite3

import pytest

from frontier.pit import (
    FEATURE_COLUMNS,
    MarketData,
    build_features_naive,
    build_features_sql,
    connect,
    explain,
    load,
)
from frontier.pit.pipeline import HORIZON, drop_asof_index


def _visible_earnings(data: MarketData, ticker: str, day: int) -> float | None:
    seen = [f for f in data.fundamentals if f[0] == ticker and f[2] <= day]
    if not seen:
        return None
    return max(seen, key=lambda f: (f[1], f[2]))[3]


def test_sql_matches_naive_reference(conn: sqlite3.Connection) -> None:
    sql, naive = build_features_sql(conn), build_features_naive(conn)
    assert len(sql) == len(naive) > 0
    for a, b in zip(sql, naive, strict=True):
        assert a[:2] == b[:2]
        assert a[2:] == pytest.approx(b[2:], rel=1e-9, abs=1e-12)


def test_no_lookahead_in_fundamentals(conn: sqlite3.Connection, data: MarketData) -> None:
    for ticker, day, *_, eps, _label in build_features_sql(conn)[::37]:
        assert eps == _visible_earnings(data, ticker, day)


def test_restatement_only_applies_after_publication(data: MarketData) -> None:
    by_period: dict[tuple[str, int], list[tuple[int, float]]] = {}
    for t, p_end, pub, eps in data.fundamentals:
        by_period.setdefault((t, p_end), []).append((pub, eps))
    restated = [(k, sorted(v)) for k, v in by_period.items() if len(v) > 1]
    assert restated, "fixture should contain at least one restatement"

    c = connect()
    load(c, data)
    feats = {(r[0], r[1]): r[5] for r in build_features_sql(c)}
    checked = 0
    for (ticker, p_end), versions in restated:
        (_, eps0), (pub1, eps1) = versions[0], versions[1]
        newer_period = any(
            f[0] == ticker and p_end < f[1] and f[2] <= pub1 for f in data.fundamentals
        )
        if newer_period or (ticker, pub1 - 1) not in feats or (ticker, pub1) not in feats:
            continue
        assert feats[(ticker, pub1 - 1)] == eps0
        assert feats[(ticker, pub1)] == eps1
        checked += 1
    if checked == 0:
        pytest.skip("no restatement landed inside the feature window for this seed")


def test_label_is_forward_return(conn: sqlite3.Connection) -> None:
    closes = dict(((t, d), c) for t, d, c in conn.execute("SELECT * FROM prices"))
    for ticker, day, *_, label in build_features_sql(conn)[::53]:
        expected = math.log(closes[(ticker, day + HORIZON)] / closes[(ticker, day)])
        assert label == pytest.approx(expected)


def test_rows_have_full_lookback(conn: sqlite3.Connection) -> None:
    rows = build_features_sql(conn)
    assert min(r[1] for r in rows) >= 20
    assert all(len(r) == 2 + len(FEATURE_COLUMNS) + 1 for r in rows)
    assert all(math.isfinite(v) for r in rows for v in r[2:])


def test_index_changes_plan_not_results(conn: sqlite3.Connection) -> None:
    with_idx = build_features_sql(conn)
    assert any("USING INDEX ix_fund_asof" in line for line in explain(conn))
    drop_asof_index(conn)
    assert not any("ix_fund_asof" in line for line in explain(conn))
    assert build_features_sql(conn) == with_idx


def test_python_udf_fallback_matches_native(data: MarketData) -> None:
    native, udf = connect(), connect(force_python_udfs=True)
    load(native, data)
    load(udf, data)
    for a, b in zip(build_features_sql(native), build_features_sql(udf), strict=True):
        assert a[2:] == pytest.approx(b[2:], rel=1e-12)
