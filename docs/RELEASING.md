# Daily release process

Every day of the 30-day build ends with a tagged release. Each release has a fixed shape,
so the history is easy to scan: one tag, one engineering log, and the evidence behind
every number.

## Naming

| Tag | When | Release notes |
|-----|------|---------------|
| `day-01` to `day-30` | end of each day | `notes/daily/day-NN.md` |
| `v1.0.0` | Day 30, capstone complete | `capstone/README.md` |

## End-of-day checklist

1. **Code merged to `main`** through a pull request with CI green.
2. **Benchmark report** (if the day measured anything) committed as
   `benchmarks/results/dayNN-<host>.md`, with hardware stated and produced by a
   committed script.
3. **Engineering log** written from [notes/TEMPLATE.md](../notes/TEMPLATE.md) as
   `notes/daily/day-NN.md`, with no placeholders left.
4. **README progress table** updated with a new row that links the report and the log.
5. **Skills matrix**: add evidence links in [notes/skills-matrix.md](../notes/skills-matrix.md)
   for anything the day demonstrated.
6. **Tag:** `scripts/release_day.sh NN --dry-run`, then `scripts/release_day.sh NN`.
   The release workflow re-runs the checks and publishes the GitHub Release.
7. **Announce:** post the summary using the template below and link the release.

Steps 2 to 5 can go in the same pull request as the code.

## Writing standard

The repo is public, so write every log for an engineer who has never met me:

- State the finding first, then the evidence.
- Every number names its hardware and method and links to its report.
- Negative results are reported as results, not hidden.
- Claims stay within what was measured. Leave out adjectives like "blazing" or
  "10x engineer".
- Keep the log technical. Time spent, how the day felt, and private reflection belong in
  `notes/private/`, which git ignores.

## Announcement template (LinkedIn)

Keep it under 1,300 characters, make one point, and link the release.

```text
<Hook: the finding or the surprising number, one line>

<Context, two lines: what was built and why it matters in production>

<Evidence: two or three measured numbers, with hardware>

<Lesson: one sentence another engineer can reuse>

Code, tests and full report: <release URL>

Day NN/30: building the ML systems stack from first principles.
#MLOps #MachineLearning #<topic>
```

Before posting:
- [ ] Every number appears in the linked report
- [ ] The hardware is stated
- [ ] One idea, not three
- [ ] The release link works
