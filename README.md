# Frontier AI Systems

A 30-day, measured, test-first build toward **ML Systems / MLOps engineering**, with
**quantitative research** as a deliberate second thread. Day 1 is 28 Nov 2026. Day 30 is
27 Dec 2026. The graduate AI engineer role starts in January, and this repo is what I walk
in with.

## The bet

Frontier labs and top quant firms pay for people who can make a model **correct, fast and
operable** at scale. That skill set compounds with an AI engineering job from week one, and
it is the shortest honest path to lead MLOps, ML infrastructure at a frontier lab, and the
data and execution side of quant.

So the track is:

| Priority  | Track                          | What it means here                                                      |
|-----------|--------------------------------|-------------------------------------------------------------------------|
| Primary   | ML Systems / MLOps             | training and inference pipelines, profiling, kernels, serving, CI, observability |
| Secondary | Quant (dev + research)         | probability, time series, point-in-time data, leakage-free evaluation, IC |
| Exposure  | GenAI application layer        | attention, RAG, evals: enough to build and evaluate, not to specialize  |

Breadth is not the goal. **One serious system, end to end, with numbers** is the goal.

## Reality check

- Mastery of any one of these domains takes years. One month buys correct mental models,
  working code, and a public record of measured results. That is enough to stand out on day
  one of a graduate role, and it is not enough to coast.
- 360 hours is 12 hours a day. Treat it as a ceiling. Plan 9 to 10 deep hours, one half day
  off a week, and sleep. Burnout on day 12 costs more than a lighter day 6.
- Compensation follows scope, and scope follows a track record of shipped, measured systems.
  This repo is the start of that record, not a shortcut around it.

## Rules

1. **First principles before wrappers.** Build autograd, attention, the as-of join and a
   kernel yourself once. Then use the library and know what it does.
2. **No number without a measurement.** Every performance claim links to a script in
   `benchmarks/` and a report in `benchmarks/results/`. Median of several runs, hardware stated.
3. **Correctness is a test, not a feeling.** Point-in-time and no-leakage rules live in
   `tests/`. A faster implementation must pass the same tests as the slow reference.
4. **Production discipline.** `ruff`, `mypy --strict`, `pytest` and CI on every push. Small
   commits with messages that say why.
5. **Post what you measured, daily.** Each LinkedIn post comes from that day's log in
   `notes/daily/`: one claim, one number, one thing that surprised you.

## Roadmap (summary)

Full day-by-day plan with exit criteria: [docs/ROADMAP.md](docs/ROADMAP.md).

| Week | Dates          | Theme                                   | Exit artifact                                                    |
|------|----------------|-----------------------------------------|------------------------------------------------------------------|
| 1    | 28 Nov - 4 Dec | Data, SQL, numerics, profiling          | point-in-time pipeline + PyTorch baseline, profiled and tested    |
| 2    | 5 - 11 Dec     | ML internals: autograd, transformer, evals | from-scratch autograd; small GPT with KV cache; tokens/s measured |
| 3    | 12 - 18 Dec    | Linux performance + GPU                 | roofline analysis; a Triton kernel beating the PyTorch baseline   |
| 4    | 19 - 27 Dec    | Serving, MLOps, C++/Rust hot path       | batched inference service with p50/p99, Rust or C++ extension, capstone write-up |

## Layout

```text
frontier-ai-systems/
├── src/frontier/
│   ├── pit/          # point-in-time SQLite pipeline: schema, synthetic data, features
│   ├── baseline/     # PyTorch baseline: time split, embargo, IC
│   ├── profiling/    # timing and cProfile helpers
│   └── day01.py      # Day 1 end-to-end run
├── tests/            # the contracts: no lookahead, SQL == reference, determinism
├── benchmarks/       # benchmark notes; results/ holds dated reports
├── capstone/         # the end-to-end system this month builds toward
├── docs/ROADMAP.md   # 30-day plan with daily deliverables and weekly gates
└── notes/            # baseline audit, daily logs (each one doubles as a LinkedIn draft)
```

Later weeks add `src/frontier/autograd/`, `src/frontier/gpt/`, `kernels/`, `serving/` and
`rust/` as they are built. Nothing is scaffolded before it has code in it.

## Run it

Python 3.12+ (Ubuntu 24.04 in WSL ships 3.12).

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu   # or the CUDA build
pip install -e ".[dev]"

ruff check . && ruff format --check . && mypy && pytest
python -m frontier.day01 --report benchmarks/results/day01-$(hostname).md
```

## Day 1 finding, already

On the reference machine the hand-written Python loop **beats** the indexed SQL query
(about 0.9x), and the as-of index alone is worth about 7x. The "obvious" fast path was not
the fast path. Day 1's job is to find out why on your machine and fix it. See
[benchmarks/results/day01-reference-cloud.md](benchmarks/results/day01-reference-cloud.md).
