from __future__ import annotations

import cProfile
import io
import pstats
import statistics
import time
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Timing:
    """Wall-clock samples in seconds. Report the median and spread, never a single run."""

    name: str
    samples: tuple[float, ...]

    @property
    def median(self) -> float:
        return statistics.median(self.samples)

    @property
    def best(self) -> float:
        return min(self.samples)

    def __str__(self) -> str:
        spread = max(self.samples) - self.best
        n = len(self.samples)
        med = self.median * 1e3
        return f"{self.name}: median {med:.1f} ms (n={n}, spread {spread * 1e3:.1f} ms)"


def timeit[T](
    name: str, fn: Callable[[], T], *, repeat: int = 5, warmup: int = 1
) -> tuple[Timing, T]:
    """Call ``fn`` ``warmup`` times untimed, then ``repeat`` times timed."""
    if repeat < 1:
        raise ValueError("repeat must be >= 1")
    for _ in range(warmup):
        fn()
    samples = []
    for _ in range(repeat):
        start = time.perf_counter()
        result = fn()
        samples.append(time.perf_counter() - start)
    return Timing(name, tuple(samples)), result


def profile_top(fn: Callable[[], object], *, limit: int = 12, sort: str = "cumulative") -> str:
    """Run ``fn`` under cProfile and return the top ``limit`` entries as text."""
    prof = cProfile.Profile()
    prof.enable()
    fn()
    prof.disable()
    buf = io.StringIO()
    pstats.Stats(prof, stream=buf).strip_dirs().sort_stats(sort).print_stats(limit)
    return buf.getvalue()
