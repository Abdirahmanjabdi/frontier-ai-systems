from __future__ import annotations

import sqlite3

import pytest

from frontier.pit import build_features_sql
from frontier.pit.pipeline import HORIZON

torch = pytest.importorskip("torch")

from frontier.baseline import time_split, train  # noqa: E402


def test_time_split_has_embargo_and_no_overlap(conn: sqlite3.Connection) -> None:
    rows = build_features_sql(conn)
    tr, te = time_split(rows)
    assert max(r[1] for r in tr) + HORIZON < min(r[1] for r in te)
    assert len(tr) > len(te) > 0


def test_train_is_deterministic(conn: sqlite3.Connection) -> None:
    rows = build_features_sql(conn)
    a, b = train(rows, epochs=2, seed=3), train(rows, epochs=2, seed=3)
    assert a == b
    assert a.test_mse > 0
    assert -1.0 <= a.test_ic <= 1.0
