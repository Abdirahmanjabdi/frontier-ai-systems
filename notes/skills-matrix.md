# Skills matrix

The skills this month targets, each paired with a concrete probe: a small, time-boxed
task that either works or doesn't. The **Evidence** column links to the commit, test or
report that demonstrates the skill. It is filled in as the month goes on, so anyone
reading the repo can check the claim.

Self-assessment scores are kept out of the repository on purpose. A link to working code
says more than a number.

## Python and data
| Skill | Probe | Evidence |
|-------|-------|----------|
| Typed Python | `mypy --strict` passes on all package code | [CI](../.github/workflows/ci.yml) |
| Profiling | Find the hottest function and line in `build_features_naive` with `cProfile` and `line_profiler` | Day 1 report (function level) |
| NumPy vectorization | Rolling 20-day volatility per ticker with no Python loop | |
| Testing | A test that fails if any feature uses future data | [tests/test_pit.py](../tests/test_pit.py) |

## SQL and data modeling
| Skill | Probe | Evidence |
|-------|-------|----------|
| Window functions | Features built with `LAG`, `LEAD` and framed `AVG` windows | [pipeline.py](../src/frontier/pit/pipeline.py) |
| Query plans and indexes | Predict the plan change from an index, then verify with `EXPLAIN QUERY PLAN` | Day 1 report |
| Bitemporal modeling | Restatements apply only from their publication date | [schema.sql](../src/frontier/pit/schema.sql), restatement test |
| Schema evolution | Add corporate actions (splits) with point-in-time price adjustment | |

## Mathematics
| Skill | Probe | Evidence |
|-------|-------|----------|
| Linear algebra | FLOPs, bytes moved and arithmetic intensity of a matmul | |
| Conditioning | Effect of the feature matrix's condition number on the baseline | |
| Backpropagation | Softmax plus cross-entropy gradients derived and checked numerically | |
| Optimization | AdamW implemented and matched against `torch.optim.AdamW` | |
| [Q] Probability | Bootstrap confidence interval for the information coefficient | |
| [Q] Time series | Purged walk-forward evaluation with an embargo | |

## ML and GenAI
| Skill | Probe | Evidence |
|-------|-------|----------|
| Training loops | Deterministic PyTorch training with a time split and embargo | [baseline/train.py](../src/frontier/baseline/train.py) |
| Attention | Causal scaled dot-product attention with shape annotations | |
| Inference | KV cache with measured vs predicted speedup | |
| Evaluation | Deterministic eval harness with golden outputs; retrieval recall@k | |

## Systems
| Skill | Probe | Evidence |
|-------|-------|----------|
| Linux performance | `strace -c` and `perf stat` on the pipeline, interpreted | |
| Memory hierarchy | Measured bandwidth vs spec; row-major vs column-major traversal | |
| GPU | Roofline placement of matmul, softmax and layernorm | |
| Kernels | A Triton kernel with a correctness test and achieved bandwidth | |
| Native code | Rust (PyO3) or C++ (pybind11) extension on a Python hot path | |
| Serving | Batched inference with p50/p99 under load | |
| CI/CD | Tests, types, lint and a performance regression gate in CI | [CI](../.github/workflows/ci.yml) |
