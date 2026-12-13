"""Seeded input generators (Abeha's module).

Every generator returns a shuffled list of (start, finish, weight) integer tuples
and is fully determined by (n, seed, weights), so experiments are reproducible.
"""
import random

WEIGHT_KINDS = ("uniform", "length", "heavy")


def _weight(kind, duration, rng):
    if kind == "uniform":                 # independent of length
        return rng.randint(1, 10)
    if kind == "length":                  # correlated with duration
        return max(1, round(duration * rng.uniform(0.8, 1.2)))
    if kind == "heavy":                   # heavy-tailed (Pareto), capped
        return min(10 ** 6, max(1, int(rng.paretovariate(1.2))))
    raise ValueError("unknown weight kind: " + kind)


def _finish(items, rng):
    rng.shuffle(items)
    return items


def random_short(n, seed, weights="uniform"):
    """Random intervals with short durations: sparse overlap."""
    rng = random.Random(seed)
    horizon = 10 * n
    out = []
    for _ in range(n):
        s = rng.randint(0, horizon)
        d = rng.randint(1, 10)
        out.append((s, s + d, _weight(weights, d, rng)))
    return out


def random_long(n, seed, weights="uniform"):
    """Random intervals with long durations: dense overlap."""
    rng = random.Random(seed)
    horizon = 10 * n
    max_d = max(10, 2 * n)
    out = []
    for _ in range(n):
        s = rng.randint(0, horizon)
        d = rng.randint(1, max_d)
        out.append((s, s + d, _weight(weights, d, rng)))
    return out


def disjoint(n, seed, weights="uniform"):
    """All activities pairwise disjoint (with gaps)."""
    rng = random.Random(seed)
    out = [(3 * i, 3 * i + 2, _weight(weights, 2, rng)) for i in range(n)]
    return _finish(out, rng)


def overlapping(n, seed, weights="uniform"):
    """All activities share a common point: at most one can be chosen."""
    rng = random.Random(seed)
    out = [(i, n + 1 + i, _weight(weights, n + 1, rng)) for i in range(n)]
    return _finish(out, rng)


def nested(n, seed, weights="uniform"):
    """Each interval strictly contains the next: at most one can be chosen."""
    rng = random.Random(seed)
    out = [(i, 2 * n - i, _weight(weights, 2 * (n - i), rng)) for i in range(n)]
    return _finish(out, rng)


def adverse(n, seed, weights="uniform"):
    """One long high-weight interval over n-1 short light ones.

    Greedy (count) picks all n-1 short ones (total weight n-1);
    the optimum is the single long interval (weight 10*(n-1)).
    The `weights` argument is ignored: this family fixes its own weights.
    """
    rng = random.Random(seed)
    k = max(1, n - 1)
    out = [(2 * i, 2 * i + 1, 1) for i in range(k)] if n > 1 else []
    out.append((0, 2 * k, 10 * k))
    return _finish(out, rng)


FAMILIES = {
    "random_short": random_short,
    "random_long": random_long,
    "disjoint": disjoint,
    "overlapping": overlapping,
    "nested": nested,
    "adverse": adverse,
}


def make(family, n, seed, weights="uniform"):
    return FAMILIES[family](n, seed, weights)
