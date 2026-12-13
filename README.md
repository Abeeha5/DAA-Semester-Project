# DAA-Semester-Project

# CS-251 Project, Group 11, T10 Activity/Task Scheduling

Members: Laiba Durrani (468220, coordinator), Ayesha Arshad (459453), Abeha Hussain (454609)

AI assistance (Claude) used with the course instructor's written permission.

## Conventions (all modules must follow)
- Activity = tuple `(start, finish, weight)`, with start < finish and weight >= 0.
- Intervals are half-open `[start, finish)`: touching activities ARE compatible (`a.finish <= b.start`).
- Every algorithm is a function taking a list of activities and returning `(chosen_list, count_or_total_weight)`.
  Unweighted algorithms (greedy) ignore weight and return the count.
- Input file: one activity per line, `start finish weight`, whitespace separated.
- CLI: `python src/main.py --algorithm {greedy,dp,exhaustive} --input <file>`
  prints algorithm, n, result, time (ns), peak memory.
- Python 3.12. Libraries: pytest, pandas, matplotlib.
- Seeds: one master seed per experiment setting, recorded in the results CSV.

## Layout
`src/` code, `tests/` pytest tests, `data/` raw results, `results/` figures and tables, `report/` PDF report.

## Run tests
`pytest tests/`
