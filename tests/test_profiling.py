from frontier.profiling import profile_top, timeit


def test_timeit_returns_result_and_samples() -> None:
    timing, result = timeit("sum", lambda: sum(range(1000)), repeat=4)
    assert result == 499500
    assert len(timing.samples) == 4
    assert timing.best <= timing.median
    assert "sum: median" in str(timing)


def test_profile_top_reports_hot_function() -> None:
    def hot() -> int:
        return sum(i * i for i in range(10_000))

    assert "hot" in profile_top(hot)
