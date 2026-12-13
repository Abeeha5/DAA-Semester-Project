"""Experiment harness (Abeha's module).

  python src/experiments.py scalable   -> data/scalable_results.csv
  python src/experiments.py exhaustive -> data/exhaustive_results.csv
  python src/experiments.py scalable --quick   (small smoke run, seconds)

Timing excludes input generation. Each timed value is the median of --runs runs;
peak memory comes from one separate tracemalloc run (tracing slows code down).
"""
import argparse
import csv
import os
import platform
import statistics
import sys
import time
import tracemalloc

import generators
from checker import is_feasible
from dp import dp_schedule
from exhaustive import exhaustive_schedule
from greedy import greedy_schedule

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")


def median_ns(fn, acts, runs):
    times = []
    for _ in range(runs):
        t0 = time.perf_counter_ns()
        fn(acts)
        times.append(time.perf_counter_ns() - t0)
    return int(statistics.median(times))


def peak_bytes(fn, acts):
    tracemalloc.start()
    fn(acts)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak


def write_environment():
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "environment.txt"), "w") as fh:
        fh.write("python: %s\nplatform: %s\nmachine: %s\nprocessor: %s\ncmd: %s\n"
                 % (sys.version.replace("\n", " "), platform.platform(),
                    platform.machine(), platform.processor(), " ".join(sys.argv)))


def run_scalable(args):
    if args.quick:
        sizes, instances, runs = [100, 200, 400, 800, 1600], 2, 3
    else:
        sizes, instances, runs = [], args.instances, args.runs
        n = 100
        while n <= args.max_n:
            sizes.append(n)
            n *= 2
    families = args.families.split(",")
    weight_kinds = args.weights.split(",")

    os.makedirs(DATA, exist_ok=True)
    out = os.path.join(DATA, "scalable_results.csv")
    cols = ["family", "weights", "n", "seed", "runs", "greedy_ns", "dp_ns",
            "greedy_peak_bytes", "dp_peak_bytes", "greedy_count", "dp_count",
            "greedy_weight", "dp_weight", "gap_pct"]
    with open(out, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(cols)
        for fam in families:
            for wk in weight_kinds:
                if fam == "adverse" and wk != weight_kinds[0]:
                    continue  # adverse family fixes its own weights
                for n in sizes:
                    for k in range(instances):
                        seed = args.seed + k
                        acts = generators.make(fam, n, seed, wk)
                        g_ns = median_ns(greedy_schedule, acts, runs)
                        d_ns = median_ns(dp_schedule, acts, runs)
                        g_mem = peak_bytes(greedy_schedule, acts)
                        d_mem = peak_bytes(dp_schedule, acts)
                        g_ch, g_cnt = greedy_schedule(acts)
                        d_ch, d_w = dp_schedule(acts)
                        assert is_feasible(g_ch) and is_feasible(d_ch)
                        g_w = sum(a[2] for a in g_ch)
                        gap = 0.0 if d_w == 0 else 100.0 * (d_w - g_w) / d_w
                        wr.writerow([fam, wk, n, seed, runs, g_ns, d_ns, g_mem, d_mem,
                                     g_cnt, len(d_ch), g_w, d_w, round(gap, 4)])
                        fh.flush()
                print("done", fam, wk, flush=True)
    write_environment()
    print("Wrote", out)


def run_exhaustive(args):
    os.makedirs(DATA, exist_ok=True)
    out = os.path.join(DATA, "exhaustive_results.csv")
    top = 12 if args.quick else args.max_n
    cols = ["family", "n", "seed", "exhaustive_ns", "status", "exhaustive_weight",
            "dp_weight", "dp_match", "exhaustive_count", "greedy_count", "greedy_match"]
    with open(out, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(cols)
        for fam in args.families.split(","):
            for n in range(4, top + 1):
                for k in range(args.instances):
                    seed = args.seed + k
                    acts = generators.make(fam, n, seed, "uniform")
                    t0 = time.perf_counter_ns()
                    try:
                        _, ex_w = exhaustive_schedule(acts, "weight", args.cap)
                        ns = time.perf_counter_ns() - t0
                        _, ex_c = exhaustive_schedule(acts, "count", args.cap)
                    except TimeoutError:
                        wr.writerow([fam, n, seed, "", "timeout", "", "", "", "", "", ""])
                        continue
                    d_w = dp_schedule(acts)[1]
                    g_c = greedy_schedule(acts)[1]
                    wr.writerow([fam, n, seed, ns, "ok", ex_w, d_w, d_w == ex_w,
                                 ex_c, g_c, g_c == ex_c])
                    fh.flush()
            print("done", fam, flush=True)
    write_environment()
    print("Wrote", out)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("scalable")
    s.add_argument("--max-n", type=int, default=100000, help="largest n (doubling from 100)")
    s.add_argument("--instances", type=int, default=5)
    s.add_argument("--runs", type=int, default=10)
    s.add_argument("--seed", type=int, default=1000)
    s.add_argument("--families", default=",".join(generators.FAMILIES))
    s.add_argument("--weights", default="uniform,length,heavy")
    s.add_argument("--quick", action="store_true")
    s.set_defaults(fn=run_scalable)

    e = sub.add_parser("exhaustive")
    e.add_argument("--max-n", type=int, default=20)
    e.add_argument("--instances", type=int, default=5)
    e.add_argument("--seed", type=int, default=2000)
    e.add_argument("--cap", type=float, default=60.0, help="seconds per exhaustive run")
    e.add_argument("--families", default="random_short,random_long")
    e.add_argument("--quick", action="store_true")
    e.set_defaults(fn=run_exhaustive)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
