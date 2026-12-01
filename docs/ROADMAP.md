# 30-day roadmap: ML Systems / MLOps primary, quant secondary

Each day ships one **deliverable** (code, a test, or a measured report) as a tagged
release (`day-NN`) with an engineering log in `notes/daily/`. If a deliverable slips, the log
records what happened and why. Each week ends with a pass/fail **exit criterion**. If it
fails, scope is cut and the criterion is met before the next week starts. Release process:
[RELEASING.md](RELEASING.md).

**[Q]** marks days on the quantitative research thread.

---

## Week 1 (1 - 7 Dec): data, SQL, numerics, profiling

Outcome: a dataset that provably cannot see the future, with a profile that accounts for
where the time goes.

| Day | Date   | Focus | Deliverable |
|-----|--------|-------|-------------|
| 1 | Tue 1 Dec | Skills baseline, repo tooling, Day 1 pipeline | Tooling and CI; `python -m frontier.day01` runs end to end; report committed |
| 2 | Wed 2 Dec | SQL execution: window functions, `EXPLAIN QUERY PLAN`, indexes | Make indexed SQL beat the naive loop. Hint: the correlated subquery runs once per row; rewrite the as-of join as a range join on `[published_at, next_published_at)`. Keep all tests green |
| 3 | Thu 3 Dec | Python performance: `cProfile`, `line_profiler`, NumPy vectorization, memory layout | Vectorized NumPy feature builder; benchmark vs SQL and naive; explain the result with a profile |
| 4 | Fri 4 Dec | Linear algebra for ML: matmul cost, SVD, conditioning, float32 vs float64 | Notebook-free script: SVD of the feature matrix, condition number, effect of standardization on the baseline |
| 5 | Sat 5 Dec | **[Q]** Probability and estimation: distributions, Bayes, bias/variance of estimators, bootstrap | Bootstrap confidence interval for the baseline IC. Is +0.06 real? |
| 6 | Sun 6 Dec | **[Q]** Time series and leakage: stationarity, autocorrelation, purged/embargoed CV | Walk-forward evaluation with purging replaces the single split; test that no train label overlaps test |
| 7 | Mon 7 Dec | Consolidate | Clean history, README results table, week 1 retro in notes |

**Exit criterion 1:** tests prove there is no lookahead; one implementation beats the naive
reference, explained with a profile and a query plan; the IC has a confidence interval.

---

## Week 2 (8 - 14 Dec): ML internals, transformers, evaluation

Outcome: the training stack written from scratch, verified against PyTorch, and measured.

| Day | Date | Focus | Deliverable |
|-----|------|-------|-------------|
| 8  | Tue 8 Dec  | Calculus for backprop: chain rule, Jacobians, vector-Jacobian products | Scalar autograd engine from scratch with gradient checks against finite differences |
| 9  | Wed 9 Dec  | Tensor autograd, broadcasting, numerical stability (log-sum-exp) | Tensor-level autograd on NumPy; train an MLP; match PyTorch gradients to 1e-6 |
| 10 | Thu 10 Dec  | Optimizers: SGD, momentum, Adam, AdamW, LR schedules | Implement AdamW; compare against `torch.optim.AdamW` step by step |
| 11 | Fri 11 Dec  | Attention and the transformer block; tokenization (BPE) | Decoder-only transformer in PyTorch from `nn.Linear` up; shape-annotated |
| 12 | Sat 12 Dec  | Training a small GPT; PyTorch profiler; data loader stalls | Train on a small corpus; report tokens/s, step time breakdown, loss curve |
| 13 | Sun 13 Dec | KV cache, sampling, inference cost model (FLOPs and bytes per token) | KV-cache inference; measured speedup vs no cache, compared with the analytical cost model |
| 14 | Mon 14 Dec | Evals and RAG at a working level: retrieval metrics, deterministic eval harness | Eval harness with fixed seeds and golden outputs; retrieval recall@k on a toy corpus |

**Exit criterion 2:** autograd matches PyTorch gradients; the GPT trains; the measured
KV-cache speedup is within 2x of the prediction made before measuring it.

---

## Week 3 (15 - 21 Dec): Linux performance and GPU

Outcome: every hot operation classified as compute-bound or memory-bound, with evidence.

Hardware: a local NVIDIA GPU under WSL2 where available, otherwise a cloud T4 or a rented
single GPU. Every report names the device.

| Day | Date | Focus | Deliverable |
|-----|------|-------|-------------|
| 15 | Tue 15 Dec | Processes, threads, virtual memory, page cache, syscalls | `strace` and `perf stat` on the data loader; page-cache cold vs warm read benchmark |
| 16 | Wed 16 Dec | CPU caches and memory bandwidth | Matrix traversal row vs column major; measured bandwidth vs spec |
| 17 | Thu 17 Dec | GPU architecture: SMs, warps, HBM, L2, shared memory, occupancy | Roofline for the target GPU; place matmul, softmax, layernorm on it with measured numbers |
| 18 | Fri 18 Dec | Triton: first kernels | Fused softmax in Triton; correctness test vs PyTorch; bandwidth achieved |
| 19 | Sat 19 Dec | Kernel fusion and tiling | Fused layernorm or a tiled matmul; beat or match the PyTorch op, explain the gap |
| 20 | Sun 20 Dec | Mixed precision, `torch.compile`, CUDA graphs | GPT training step: fp32 vs bf16 vs compiled; memory and throughput table |
| 21 | Mon 21 Dec | Consolidate | Benchmarks README with every result, hardware, and methodology |

**Exit criterion 3:** one custom kernel with a correctness test and a roofline-justified performance
number; a written answer to "where does the GPT step spend its time".

---

## Week 4 (22 - 30 Dec): serving, MLOps, C++/Rust hot path, capstone

Outcome: a model behind an API with the latency, reproducibility and observability a
production service needs.

| Day | Date | Focus | Deliverable |
|-----|------|-------|-------------|
| 22 | Tue 22 Dec | Inference serving: request batching, queueing, latency vs throughput | Minimal async server with dynamic batching for the GPT; p50/p95/p99 under load |
| 23 | Wed 23 Dec | Load testing and latency budgets | Load test sweep (concurrency vs p99); find the knee; document it |
| 24 | Thu 24 Dec | Rust ownership and PyO3 (or C++ RAII and pybind11) | Rewrite the slowest Python hot path (as-of join or tokenizer) as an extension; benchmark |
| 25 | Fri 25 Dec | Reproducibility: pinned envs, seeds, data versioning, experiment tracking | One command reproduces the week 2 training run and its metrics bit-for-bit on CPU |
| 26 | Sat 26 Dec | Packaging and CI/CD: Docker, multi-stage builds, CI that runs benchmarks | Container image for the server; CI job that fails on a performance regression |
| 27 | Sun 27 Dec | Observability: metrics, tracing, structured logs | Prometheus-style metrics and request traces on the server |
| 28 | Mon 28 Dec | **[Q]** Signal to execution: from IC to a backtest with costs, latency and no leakage | Backtest of the week 1 signal with transaction costs; latency of feature to decision |
| 29 | Tue 29 Dec | Capstone integration | `capstone/` runs end to end from raw data to served prediction |
| 30 | Wed 30 Dec | Write-up | Capstone report: architecture, numbers, what failed, what's next. Release `v1.0.0` |

**Exit criterion 4:** anyone can clone the repo, run one documented command, and reproduce
the headline numbers.

---

## After day 30

From month 2 the work continues at a steadier pace: one deep topic per month (distributed training and
collectives, inference engines and paged attention, or a quant research project), each ending
in a measured write-up.
