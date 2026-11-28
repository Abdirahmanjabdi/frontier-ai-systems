"""Synthetic market data with publication lag and restatements.

Real vendor data is expensive and leaky in ways you can't see. Synthetic data lets you
plant the traps (reporting lag, restatements) and then prove your pipeline avoids them.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class MarketData:
    """Rows ready for insertion: prices (ticker, day, close) and
    fundamentals (ticker, period_end, published_at, earnings)."""

    prices: list[tuple[str, int, float]]
    fundamentals: list[tuple[str, int, int, float]]


def generate(
    n_tickers: int = 50,
    n_days: int = 750,
    period: int = 63,
    seed: int = 0,
) -> MarketData:
    """Generate geometric-Brownian-motion prices and quarterly earnings.

    Earnings for a quarter ending on day ``p`` are published 20-45 days later.
    About 15% of quarters are restated 30-90 days after first publication.
    Earnings carry a small predictive signal for forward returns, so a model that
    respects point-in-time can learn something, and a leaky model learns too much.
    """
    rng = np.random.default_rng(seed)
    prices: list[tuple[str, int, float]] = []
    fundamentals: list[tuple[str, int, int, float]] = []

    for i in range(n_tickers):
        ticker = f"T{i:03d}"
        mu, sigma = rng.normal(0.0002, 0.0002), rng.uniform(0.01, 0.03)
        quality = rng.normal(0.0, 1.0, size=n_days // period + 2)
        drift = np.repeat(quality, period)[:n_days] * 0.0015
        log_ret = mu + drift + sigma * rng.standard_normal(n_days)
        close = 100.0 * np.exp(np.cumsum(log_ret))
        prices.extend((ticker, d, float(c)) for d, c in enumerate(close))

        for q, p_end in enumerate(range(period - 1, n_days, period)):
            true_eps = float(quality[q + 1] + rng.normal(0.0, 0.3))
            first_pub = p_end + int(rng.integers(20, 46))
            first_eps = true_eps + float(rng.normal(0.0, 0.2))
            fundamentals.append((ticker, p_end, first_pub, first_eps))
            if rng.random() < 0.15:
                restated_pub = first_pub + int(rng.integers(30, 91))
                fundamentals.append((ticker, p_end, restated_pub, true_eps))

    return MarketData(prices=prices, fundamentals=fundamentals)
