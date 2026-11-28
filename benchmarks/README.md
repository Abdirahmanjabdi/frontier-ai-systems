# Benchmarks

Rules for every result in `results/`:

1. Produced by a script in this repo, with the exact command in the report.
2. Hardware, OS and library versions stated.
3. Median of at least 3 runs after a warm-up, with spread. Never a single run.
4. The fast version passes the same correctness tests as the slow reference.
5. Dated filenames, never overwritten: `dayNN-<host>.md`.

| Day | Benchmark | Report |
|-----|-----------|--------|
| 1 | Point-in-time feature build: naive Python vs SQL vs indexed SQL | [day01-reference-cloud.md](results/day01-reference-cloud.md) |
