# Frontier AI Systems
# Frontier AI & Quantitative Systems Engineering (30-Day Intensive)

A 360-hour, first-principles engineering repository covering the mathematical, systems, machine learning, GPU, and low-latency execution stack required for senior AI engineering and quantitative systems roles.

## Core Principles
1. **First Principles Over Abstractions:** Implement algorithms, autograd, attention, and kernels from scratch before using high-level wrappers.
2. **Evidence-Based Performance:** Every optimization is backed by profilers (`cProfile`, `perf`, `strace`, PyTorch Profiler, `criterion`) and reproducible benchmarks.
3. **Production Discipline:** Strict typing (`mypy`), linting (`ruff`), automated tests (`pytest` / `cargo test`), leak-free data modeling, and clean Git history.

## Repository Architecture

```text
frontier-ai-systems/
├── week1-data-math/        # Linear algebra, calculus, probability, NumPy internals, SQL & point-in-time schemas
├── week2-ml-genai/         # Custom autograd, PyTorch internals, Transformer/KV-cache, RAG & deterministic evals
├── week3-linux-gpu/        # Linux kernel/OS profiling, memory hierarchy, roofline analysis, CUDA/Triton kernels
├── week4-cpp-rust-mlops/   # C++20 pybind11 extensions, Rust PyO3 data/parser modules, serving & observability
├── capstone/               # End-to-end low-latency AI & quantitative inference pipeline
├── benchmarks/             # Latency, throughput, and memory profiling reports
└── notes/                  # Daily engineering logs, math derivations, and post-mortems
