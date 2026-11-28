from __future__ import annotations

import sqlite3
from collections.abc import Iterator

import pytest

from frontier.pit import MarketData, connect, generate, load


@pytest.fixture(scope="session")
def data() -> MarketData:
    return generate(n_tickers=8, n_days=400, seed=7)


@pytest.fixture
def conn(data: MarketData) -> Iterator[sqlite3.Connection]:
    c = connect()
    load(c, data)
    yield c
    c.close()
