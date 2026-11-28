# Day 1 report (reference run, cloud container: rerun on your own machine)

- Python 3.13.18 on x86_64, Linux
- 50 tickers x 750 days = 37,500 price rows, 641 fundamental rows (incl. restatements)

## Feature build: same contract, four measurements

- naive python: median 128.7 ms (n=3, spread 21.2 ms)
- sql, no as-of index: median 984.3 ms (n=3, spread 58.1 ms)
- sql, with as-of index: median 139.2 ms (n=3, spread 4.7 ms)
- sql, with index, Python UDFs for ln/sqrt: median 195.6 ms (n=3, spread 43.6 ms)
- Native SQLite math available: True
- Indexed SQL vs naive Python: 0.92x (>1 means SQL wins)
- Index effect alone: 7.1x
- Python UDF penalty: 1.41x

### Query plan without index
```
CO-ROUTINE v
CO-ROUTINE (subquery-5)
CO-ROUTINE r
CO-ROUTINE (subquery-6)
CO-ROUTINE (subquery-7)
SCAN prices
SCAN (subquery-7)
SCAN (subquery-6)
SCAN r
USE TEMP B-TREE FOR ORDER BY
SCAN (subquery-5)
SCAN v
CORRELATED SCALAR SUBQUERY 3
SCAN f
USE TEMP B-TREE FOR ORDER BY
```
### Query plan with index
```
CO-ROUTINE v
CO-ROUTINE (subquery-5)
CO-ROUTINE r
CO-ROUTINE (subquery-6)
CO-ROUTINE (subquery-7)
SCAN prices
SCAN (subquery-7)
SCAN (subquery-6)
SCAN r
USE TEMP B-TREE FOR ORDER BY
SCAN (subquery-5)
SCAN v
CORRELATED SCALAR SUBQUERY 3
SEARCH f USING INDEX ix_fund_asof (ticker=?)
```

## Where the naive version spends its time (cProfile, cumulative)
```
1888553 function calls in 0.433 seconds

   Ordered by: cumulative time
   List reduced from 14 to 8 due to restriction <8>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.001    0.001    0.433    0.433 day01.py:73(<lambda>)
        1    0.183    0.183    0.432    0.432 pipeline.py:124(build_features_naive)
    32613    0.069    0.000    0.117    0.000 {built-in method builtins.sum}
   790226    0.068    0.000    0.068    0.000 {built-in method math.log}
    32613    0.032    0.000    0.049    0.000 {built-in method builtins.max}
   684873    0.048    0.000    0.048    0.000 pipeline.py:153(<genexpr>)
   208555    0.017    0.000    0.017    0.000 pipeline.py:146(<lambda>)
    70754    0.007    0.000    0.007    0.000 {method 'append' of 'list' objects}
```

## PyTorch baseline (time split, 5-day embargo)

- train rows 25,713, test rows 6,650, epochs 20
- train MSE 2.159e-03, test MSE 2.142e-03
- test IC +0.0648
- train: median 1397.3 ms (n=1, spread 0.0 ms)
