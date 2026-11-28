"""Feature pipeline: SQL window functions plus a point-in-time as-of join.

Two implementations of the same contract:
  * ``build_features_sql``: set-based SQL, the one you ship.
  * ``build_features_naive``: row-by-row Python, the reference you test against and
    the bottleneck you profile on Day 1.
"""

from __future__ import annotations

import bisect
import math
import sqlite3
from collections import defaultdict
from collections.abc import Callable
from importlib import resources

from frontier.pit.synthetic import MarketData

FEATURE_COLUMNS: tuple[str, ...] = ("ret_1d", "ret_5d", "vol_20d", "earnings")
HORIZON = 5  # label = forward 5-day log return
Row = tuple[str, int, float, float, float, float, float]  # ticker, day, *features, label

_FEATURES_SQL = f"""
WITH r AS (
    SELECT ticker, trade_date, close,
           LN(close / LAG(close, 1) OVER w) AS ret_1d,
           LN(close / LAG(close, 5) OVER w) AS ret_5d,
           LN(LEAD(close, {HORIZON}) OVER w / close) AS fwd_ret
    FROM prices
    WINDOW w AS (PARTITION BY ticker ORDER BY trade_date)
),
v AS (
    SELECT *,
           SQRT(AVG(ret_1d * ret_1d) OVER (
               PARTITION BY ticker ORDER BY trade_date
               ROWS BETWEEN 19 PRECEDING AND CURRENT ROW)) AS vol_20d,
           COUNT(ret_1d) OVER (
               PARTITION BY ticker ORDER BY trade_date
               ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS n_obs
    FROM r
)
SELECT v.ticker, v.trade_date, v.ret_1d, v.ret_5d, v.vol_20d,
       -- As-of join: the latest number the market could see on trade_date.
       -- Filter on published_at (knowledge time), then pick the newest period and its
       -- newest version, so a restatement replaces the original only once published.
       (SELECT f.earnings FROM fundamentals f
         WHERE f.ticker = v.ticker AND f.published_at <= v.trade_date
         ORDER BY f.period_end DESC, f.published_at DESC LIMIT 1) AS earnings,
       v.fwd_ret
FROM v
WHERE v.n_obs = 20 AND v.ret_5d IS NOT NULL AND v.fwd_ret IS NOT NULL
"""

_ASOF_INDEX = (
    "CREATE INDEX IF NOT EXISTS ix_fund_asof ON fundamentals (ticker, period_end, published_at)"
)


def _null_safe(fn: Callable[[float], float]) -> Callable[[float | None], float | None]:
    # SQL semantics: NULL in, NULL out. LAG/LEAD at partition edges produce NULLs.
    return lambda x: None if x is None else fn(x)


def has_native_math(conn: sqlite3.Connection) -> bool:
    try:
        conn.execute("SELECT ln(2.0), sqrt(4.0)").fetchone()
    except sqlite3.OperationalError:
        return False
    return True


def connect(path: str = ":memory:", *, force_python_udfs: bool = False) -> sqlite3.Connection:
    """Open a database with the schema applied.

    SQLite >= 3.35 built with SQLITE_ENABLE_MATH_FUNCTIONS has native ln/sqrt. Otherwise we
    register Python UDFs, which cost a C-to-Python round trip per call. Measure both.
    """
    conn = sqlite3.connect(path)
    if force_python_udfs or not has_native_math(conn):
        conn.create_function("LN", 1, _null_safe(math.log), deterministic=True)
        conn.create_function("SQRT", 1, _null_safe(math.sqrt), deterministic=True)
    schema = resources.files("frontier.pit").joinpath("schema.sql").read_text()
    conn.executescript(schema)
    return conn


def load(conn: sqlite3.Connection, data: MarketData, *, index: bool = True) -> None:
    with conn:
        conn.executemany("INSERT INTO prices VALUES (?, ?, ?)", data.prices)
        conn.executemany(
            "INSERT INTO fundamentals (ticker, period_end, published_at, earnings)"
            " VALUES (?, ?, ?, ?)",
            data.fundamentals,
        )
    if index:
        create_asof_index(conn)


def create_asof_index(conn: sqlite3.Connection) -> None:
    with conn:
        conn.execute(_ASOF_INDEX)


def drop_asof_index(conn: sqlite3.Connection) -> None:
    with conn:
        conn.execute("DROP INDEX IF EXISTS ix_fund_asof")


def explain(conn: sqlite3.Connection) -> list[str]:
    """Return SQLite's query plan for the feature query, one line per node."""
    # Python's sqlite3 statement cache keys on SQL text, and a cached EXPLAIN is not
    # re-planned after DDL. Keying the text on schema_version forces a fresh plan.
    (version,) = conn.execute("PRAGMA schema_version").fetchone()
    rows = conn.execute(f"EXPLAIN QUERY PLAN /* schema v{version} */ {_FEATURES_SQL}").fetchall()
    return [str(row[-1]) for row in rows]


def build_features_sql(conn: sqlite3.Connection) -> list[Row]:
    rows = conn.execute(_FEATURES_SQL + " ORDER BY v.ticker, v.trade_date").fetchall()
    return [_finite(r) for r in rows if r[5] is not None]


def build_features_naive(conn: sqlite3.Connection) -> list[Row]:
    """Reference implementation in plain Python. Deliberately unoptimized:
    rolling volatility is recomputed from scratch for every row (O(n * window))."""
    closes: dict[str, list[tuple[int, float]]] = defaultdict(list)
    for t, d, c in conn.execute("SELECT ticker, trade_date, close FROM prices ORDER BY 1, 2"):
        closes[t].append((d, c))
    funds: dict[str, list[tuple[int, int, float]]] = defaultdict(list)
    for t, pub, p_end, eps in conn.execute(
        "SELECT ticker, published_at, period_end, earnings FROM fundamentals ORDER BY 1, 2, 3"
    ):
        funds[t].append((pub, p_end, eps))

    out: list[Row] = []
    for ticker in sorted(closes):
        series = closes[ticker]
        pubs = [pub for pub, _, _ in funds[ticker]]
        for i in range(20, len(series) - HORIZON):
            day, c = series[i]
            rets = [math.log(series[j][1] / series[j - 1][1]) for j in range(i - 19, i + 1)]
            visible = funds[ticker][: bisect.bisect_right(pubs, day)]
            if not visible:
                continue
            _, _, eps = max(visible, key=lambda f: (f[1], f[0]))
            out.append(
                (
                    ticker,
                    day,
                    rets[-1],
                    math.log(c / series[i - 5][1]),
                    math.sqrt(sum(r * r for r in rets) / 20),
                    eps,
                    math.log(series[i + HORIZON][1] / c),
                )
            )
    return out


def _finite(r: tuple[str, int, float, float, float, float, float]) -> Row:
    t, d, r1, r5, vol, eps, fwd = r
    return (t, d, float(r1), float(r5), float(vol), float(eps), float(fwd))
