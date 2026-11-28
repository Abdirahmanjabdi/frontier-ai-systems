# Baseline self-audit (Day 1)

Score each line 0 to 3 **honestly**, then do the probe. The probe decides the score, not
your memory of having read about it.

- 0: never done it
- 1: can follow along with docs open
- 2: can do it unaided, slowly
- 3: can do it fast, explain it, and spot when someone else gets it wrong

Spend the most hours this month on the lines that are 0 or 1 **and** sit on the primary track.

## Python and data
| Skill | Probe (do it, time-boxed) | Score |
|-------|---------------------------|-------|
| Type hints, dataclasses, generics | Make `mypy --strict` pass on a file you wrote without stubs (15 min) | |
| Profiling | Find the hottest function in `build_features_naive` with `cProfile`, then the hottest line with `line_profiler` (20 min) | |
| NumPy vectorization | Rolling 20-day volatility per ticker with no Python loop (30 min) | |
| Testing | Write a property-style test that fails if any feature uses future data (30 min) | |

## SQL and data modeling
| Skill | Probe | Score |
|-------|-------|-------|
| Window functions | Explain every `OVER` clause in `src/frontier/pit/pipeline.py` out loud (10 min) | |
| Query plans and indexes | Predict the plan change from adding `ix_fund_asof`, then check with `EXPLAIN QUERY PLAN` (10 min) | |
| Point-in-time / bitemporal | Explain valid time vs knowledge time and why a restatement must not apply before it was published (5 min) | |
| Schema design | Add a `corporate_actions` table (splits) and adjust prices point-in-time correctly, on paper (20 min) | |

## Math
| Skill | Probe | Score |
|-------|-------|-------|
| Linear algebra | Derive the FLOPs of an (m x k) @ (k x n) matmul and the bytes moved; compute arithmetic intensity (10 min) | |
| SVD / conditioning | Explain what a large condition number does to linear regression (5 min) | |
| Backprop | Derive gradients of softmax + cross-entropy by hand (20 min) | |
| Optimization | Write Adam's update from memory, including bias correction (10 min) | |
| **[Q]** Probability | Expected value and variance of the sample mean; when the CLT fails you (10 min) | |
| **[Q]** Statistics | Bootstrap a confidence interval for a correlation (20 min) | |

## ML and GenAI
| Skill | Probe | Score |
|-------|-------|-------|
| Training loop | Write a PyTorch training loop from a blank file, no reference (15 min) | |
| Attention | Write scaled dot-product attention with a causal mask, with shapes in comments (20 min) | |
| Evaluation | Name three ways a train/test split leaks on time-series data (5 min) | |
| RAG / evals | Define recall@k and how you would build a regression eval for an LLM feature (10 min) | |

## Systems
| Skill | Probe | Score |
|-------|-------|-------|
| Linux | Use `strace -c` and `perf stat` on `python -m frontier.day01` and interpret the output (20 min) | |
| Memory | Explain virtual memory, page faults and the page cache in five sentences (5 min) | |
| GPU | Explain SM, warp, shared memory, HBM, occupancy, and memory-bound vs compute-bound (10 min) | |
| C++ / Rust | Write a function that owns, borrows and returns a buffer without copying, in either language (20 min) | |
| Git / CI | Explain what the CI workflow in this repo does, step by step (5 min) | |

## Result
- Total: __ / 63
- Three weakest lines on the primary track:
  1.
  2.
  3.
- Change to the roadmap because of this audit:
