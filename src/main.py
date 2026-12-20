"""Command-line entry point.

  python src/main.py --algorithm {greedy,dp,exhaustive} --input <file>

Input file: one activity per line, "start finish weight" (weight optional, default 1).
Blank lines and lines starting with # are ignored.
Prints algorithm, n, result, execution time, peak memory and a feasibility check.
"""
import argparse
import time
import tracemalloc

from checker import is_feasible
from dp import dp_schedule
from exhaustive import exhaustive_schedule
from greedy import greedy_schedule


def _num(text):
    try:
        return int(text)
    except ValueError:
        return float(text)


def read_input(path):
    acts = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            s, f = _num(parts[0]), _num(parts[1])
            w = _num(parts[2]) if len(parts) > 2 else 1
            if not s < f:
                raise ValueError("start must be < finish: " + line)
            acts.append((s, f, w))
    return acts


def main():
    ap = argparse.ArgumentParser(description="Activity / task scheduling")
    ap.add_argument("--algorithm", required=True, choices=["greedy", "dp", "exhaustive"])
    ap.add_argument("--input", required=True)
    ap.add_argument("--objective", choices=["weight", "count"], default="weight",
                    help="exhaustive only: what to maximise")
    ap.add_argument("--show", action="store_true", help="print the chosen activities")
    args = ap.parse_args()

    acts = read_input(args.input)
    if args.algorithm == "greedy":
        fn, label = greedy_schedule, "count"
    elif args.algorithm == "dp":
        fn, label = dp_schedule, "total weight"
    else:
        def fn(a):
            return exhaustive_schedule(a, args.objective)
        label = "count" if args.objective == "count" else "total weight"

    t0 = time.perf_counter_ns()
    chosen, value = fn(acts)
    elapsed = time.perf_counter_ns() - t0

    tracemalloc.start()                      # separate run so tracing doesn't slow timing
    fn(acts)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    print("Algorithm   :", args.algorithm)
    print("Input size n:", len(acts))
    print("Result      : %s = %s (%d activities chosen)" % (label, value, len(chosen)))
    print("Time        : %d ns" % elapsed)
    print("Peak memory : %d bytes" % peak)
    print("Feasible    :", is_feasible(chosen))
    if args.show:
        for a in sorted(chosen):
            print("  ", a)


if __name__ == "__main__":
    main()