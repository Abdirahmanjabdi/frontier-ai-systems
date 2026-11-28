# Capstone (built across weeks 1-4)

One system, end to end, every stage measured:

```text
raw vendor-style data ──► point-in-time store (W1) ──► features + labels, leakage-tested (W1)
        ──► model training, profiled, reproducible (W2, W3) ──► custom kernel on the hot op (W3)
        ──► batched inference service with p50/p99 and metrics (W4)
        ──► Rust/C++ extension on the slowest Python path (W4) ──► backtest with costs [Q] (W4)
```

Definition of done (day 30):
- `make reproduce` (or one documented command) rebuilds data, trains, serves and benchmarks.
- A results table where every number links to a report in `benchmarks/results/`.
- A write-up: architecture, decisions, what failed, and the next three things to build.
