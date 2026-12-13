"""Make report figures from the CSVs in data/ (Abeha's module).

  python src/plots.py      -> PNG files in results/
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "results")


def plot_runtime(df):
    d = df[df["weights"] == "uniform"]
    fams = list(d["family"].unique())
    fig, axes = plt.subplots(2, 3, figsize=(13, 7), sharex=True)
    for ax, fam in zip(axes.flat, fams):
        g = d[d["family"] == fam].groupby("n")[["greedy_ns", "dp_ns"]].median()
        ax.loglog(g.index, g["greedy_ns"] / 1e6, "o-", label="Greedy")
        ax.loglog(g.index, g["dp_ns"] / 1e6, "s-", label="Weighted DP")
        ax.set_title(fam)
        ax.set_xlabel("n (activities)")
        ax.set_ylabel("median runtime (ms)")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    fig.suptitle("Runtime vs n, by input family (uniform weights; median over seeds)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_runtime.png"), dpi=150)
    plt.close(fig)


def plot_memory(df):
    d = df[(df["weights"] == "uniform") & (df["family"] == "random_short")]
    g = d.groupby("n")[["greedy_peak_bytes", "dp_peak_bytes"]].median()
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.loglog(g.index, g["greedy_peak_bytes"] / 1e6, "o-", label="Greedy")
    ax.loglog(g.index, g["dp_peak_bytes"] / 1e6, "s-", label="Weighted DP")
    ax.set_xlabel("n (activities)")
    ax.set_ylabel("peak memory (MB, tracemalloc)")
    ax.set_title("Peak memory vs n (random_short, uniform weights)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_memory.png"), dpi=150)
    plt.close(fig)


def plot_gap(df):
    g = df.groupby(["family", "weights"])["gap_pct"].mean().unstack()
    ax = g.plot(kind="bar", figsize=(8, 4.5))
    ax.set_xlabel("input family")
    ax.set_ylabel("mean greedy gap from DP optimum (%)")
    ax.set_title("Weighted value lost by the count-maximising greedy")
    ax.legend(title="weights")
    ax.grid(True, axis="y", alpha=0.3)
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "fig_gap.png"), dpi=150)
    plt.close()


def plot_exhaustive(df):
    d = df[df["status"] == "ok"]
    fig, ax = plt.subplots(figsize=(6, 4))
    for fam, g in d.groupby("family"):
        m = g.groupby("n")["exhaustive_ns"].median()
        ax.semilogy(m.index, m / 1e6, "o-", label=fam)
    ax.set_xlabel("n (activities)")
    ax.set_ylabel("median runtime (ms, log scale)")
    ax.set_title("Exhaustive search runtime: doubles with each extra activity")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_exhaustive.png"), dpi=150)
    plt.close(fig)


def main():
    os.makedirs(OUT, exist_ok=True)
    sc = os.path.join(DATA, "scalable_results.csv")
    ex = os.path.join(DATA, "exhaustive_results.csv")
    if os.path.exists(sc):
        df = pd.read_csv(sc)
        plot_runtime(df)
        plot_memory(df)
        plot_gap(df)
    if os.path.exists(ex):
        plot_exhaustive(pd.read_csv(ex))
    print("Figures written to", OUT)


if __name__ == "__main__":
    main()
