# CS-251 Semester Project: Group 11, T10 Activity/Task Scheduling

CS-251 Design and Analysis of Algorithms, BSCS-13ABC, Fall 2026, NUST-SEECS

| Member | Reg. No. | Contribution |
|---|---|---|
| Laiba Durrani (coordinator) | 468220 | Unweighted greedy with its correctness and complexity, repository setup, report integration, coordination |
| Ayesha Arshad | 459453 | Weighted DP (p(j), table, traceback) with its correctness and complexity, test suite, feasibility checker |
| Abeha Hussain | 454609 | Exhaustive baseline, input generators, experiment harness and plots, case-study model and validation |

## Problem

Input: `n` activities, each with start `s < f` finish and weight `w >= 0`.
Intervals are half-open `[s, f)`, so two activities that touch (`a.f == b.s`) are compatible.
Output: a set of mutually compatible activities of maximum size (unweighted) or maximum total weight (weighted).

## Implemented algorithms

| Algorithm | File | Solves |
|---|---|---|
| Unweighted greedy (sort by finish time, linear scan) | `src/greedy.py` | Maximum count |
| Weighted dynamic programming (p(j) by binary search, bottom-up table, traceback) | `src/dp.py` | Maximum total weight |
| Exhaustive bitmask search with a time cap | `src/exhaustive.py` | Either objective, small n only (the reference result) |

Supporting modules: `src/checker.py` (checks that no chosen intervals overlap), `src/generators.py` (seeded input families), `src/experiments.py` (timing and memory harness), `src/plots.py` (figures), `src/case_study.py` (SEECS lab case study), `src/main.py` (command-line entry point).

Extension: the unweighted greedy rule is also run on weighted instances, and its value is compared with the DP optimum (the "greedy gap").

## Folder layout

```
src/        source code
tests/      pytest tests and sample input (tests/sample_input.txt)
data/       raw experiment results (CSV) and environment record
results/    figures (PNG) and case-study output table (CSV)
report/     final PDF report
```

## Setup

Tested with Python 3.11.9 on Windows (see `data/environment.txt`). Run everything from the project root.

```
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
```

Libraries: pytest, pandas, matplotlib. Versions used: pytest 9.2.0, pandas 3.1.2, matplotlib 3.11.2.

## How to run

### 1. Correctness tests

```
pytest tests/
```

There are 33 tests. All of them pass.

### 2. One algorithm on one input file

```
python src/main.py --algorithm greedy     --input tests/sample_input.txt
python src/main.py --algorithm dp         --input tests/sample_input.txt
python src/main.py --algorithm exhaustive --input tests/sample_input.txt
```

Optional flags:
- `--show` prints the chosen activities.
- `--objective {weight,count}` sets what exhaustive search maximises (default: weight).

Input format: one activity per line, `start finish weight`, separated by whitespace. Lines starting with `#` are comments.

The output gives the algorithm, input size n, the result (count or total weight), the time in ns, the peak memory in bytes, and whether the chosen set is feasible.

Expected results on `tests/sample_input.txt` (n = 11):

| Algorithm | Activities chosen | Result |
|---|---|---|
| Greedy | 4 | count 4 |
| DP | 4 | total weight 20 |
| Exhaustive | 4 | total weight 20 |

### 3. Experiments (writes raw CSVs to `data/`)

```
python src/experiments.py scalable --max-n 1000000   # greedy vs DP -> data/scalable_results.csv  (long run)
python src/experiments.py exhaustive                 # exhaustive vs DP/greedy -> data/exhaustive_results.csv
python src/experiments.py scalable --quick           # small smoke test, a few seconds
```

Scalable experiment settings:
- Families: `random_short`, `random_long`, `disjoint`, `overlapping`, `nested`, `adverse`.
- Weights: `uniform`, `length` (correlated with duration), `heavy` (heavy-tailed, Pareto).
- Sizes: n = 100 doubling up to 819,200 (the last doubling step below 10^6).
- Repetitions: 5 seeded instances per setting (master seed 1000), 10 timed runs each, median reported.

Exhaustive experiment settings:
- Families: `random_short` and `random_long`.
- Sizes: n = 4 to 20.
- Repetitions: 5 instances each (master seed 2000).
- Cap: 60 s per run.

Measurement:
- Time is measured with `time.perf_counter_ns` and excludes input generation.
- Peak memory comes from a separate `tracemalloc` run.
- Each result row records its seed.

### 4. Figures (reads `data/`, writes `results/`)

```
python src/plots.py
```

Produces:

| File | Shows |
|---|---|
| `fig_runtime.png` | Runtime vs n per family |
| `fig_memory.png` | Peak memory vs n |
| `fig_gap.png` | Greedy gap from the DP optimum per family and weight scheme |
| `fig_exhaustive.png` | Exhaustive runtime vs n |

### 5. Case study

```
python src/case_study.py
```

Allocates one SEECS computer lab for a week (Mon–Fri) among 50 booking requests:
- request types: lab sessions, makeup labs, FYP demos, society events
- priority weights: lab 10, FYP demo 9, makeup lab 7, society event 4

The script prints the greedy and DP schedules and validates both against exhaustive search day by day. It then lists the requests that the count-maximising rule rejects and writes `results/case_study_bookings.csv`.

## Correctness evidence

- **Feasibility check:** every output is checked by `checker.is_feasible`, which confirms no two chosen intervals overlap.
- **Hand-checked tests:** small instances with answers worked out by hand.
- **Boundary tests:** touching intervals, tied finish times, n = 0 and n = 1, nested and all-overlapping inputs, identical activities, zero weights.
- **Input not modified:** a test confirms the algorithms leave the input list unchanged.
- **Cross-checks on random small instances** (`tests/test_crosscheck.py`):
  - DP weight equals exhaustive weight.
  - Greedy count equals exhaustive count.
  - DP with unit weights equals the greedy count.
- **Exhaustive experiment:** DP and greedy matched exhaustive search on all 170 instances (n = 4 to 20).
- **Case study:** the DP and greedy totals match exhaustive search on every day.

Correctness arguments and complexity analysis are given in the report (`report/`).

## Results summary

**Runtime and memory.** At n = 819,200 (uniform weights, median), greedy takes about 1.0–1.2 s and DP about 1.3–2.3 s. Peak memory is about 65–82 MB for both. Exhaustive search takes 0.41 s at n = 20 (median over both families; 0.29 s for `random_long`, 0.66 s for `random_short`) and roughly doubles with each added activity.

**Greedy gap.** The gap is the weighted value greedy loses compared with the DP optimum, as a mean over sizes and seeds:

| Input family | Mean gap |
|---|---|
| `disjoint` | 0% |
| `random_short` | 9–24% |
| `random_long` | 18–82% |
| `overlapping` | 13–99% |
| `nested` | 47–100% |
| `adverse` (one long heavy interval over many short light ones) | 90% |

The gap grows with overlap and with how skewed the weights are, which is where the unweighted rule stops applying.

**Case study.** Greedy and DP both accept 26 of the 50 requests. Greedy's schedule is worth 193 priority points and DP's is worth 209, so the count-maximising rule loses 16 points (7.7%). Among the requests it rejects that DP keeps are a CS-370 lab, a makeup lab and the ACM workshop.

Interpretation and figure captions are in the report.
