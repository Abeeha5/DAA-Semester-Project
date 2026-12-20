"""Cross-checks between the three algorithms (from the proposal's correctness plan).

  - DP == exhaustive (weight) on random small instances
  - greedy count == exhaustive count
  - DP with unit weights == greedy count
  - boundary cases and generator sanity
Run: pytest tests/
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import generators  # noqa: E402
from checker import is_feasible  # noqa: E402
from dp import dp_schedule  # noqa: E402
from exhaustive import exhaustive_schedule  # noqa: E402
from greedy import greedy_schedule  # noqa: E402


def small_random(seed, n=8):
    """Tiny horizon on purpose: forces many touching intervals and tied finishes."""
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        s = rng.randint(0, 6)
        out.append((s, s + rng.randint(1, 4), rng.randint(0, 9)))
    return out


def test_dp_matches_exhaustive_weight():
    for seed in range(300):
        acts = small_random(seed)
        _, dp_w = dp_schedule(acts)
        ex_chosen, ex_w = exhaustive_schedule(acts, "weight")
        assert dp_w == ex_w, (seed, acts)
        assert is_feasible(ex_chosen)


def test_greedy_count_matches_exhaustive_count():
    for seed in range(300):
        acts = small_random(seed)
        g_chosen, g_cnt = greedy_schedule(acts)
        _, ex_cnt = exhaustive_schedule(acts, "count")
        assert g_cnt == ex_cnt, (seed, acts)
        assert is_feasible(g_chosen)


def test_dp_unit_weights_matches_greedy():
    for seed in range(300):
        acts = [(s, f, 1) for s, f, _ in small_random(seed, n=12)]
        _, dp_w = dp_schedule(acts)
        _, g_cnt = greedy_schedule(acts)
        assert dp_w == g_cnt, (seed, acts)


def test_greedy_is_not_optimal_on_weighted_instance():
    acts = [(0, 10, 100), (0, 3, 1), (3, 6, 1), (6, 10, 1)]
    g_chosen, g_cnt = greedy_schedule(acts)
    _, dp_w = dp_schedule(acts)
    assert g_cnt == 3 and sum(a[2] for a in g_chosen) == 3
    assert dp_w == 100


def test_exhaustive_boundaries():
    assert exhaustive_schedule([], "weight") == ([], 0)
    assert exhaustive_schedule([(0, 1, 7)], "weight")[1] == 7
    assert exhaustive_schedule([(0, 2, 1), (2, 4, 1)], "count")[1] == 2  # touching


def test_exhaustive_timeout():
    acts = [(i, i + 1, 1) for i in range(22)]
    try:
        exhaustive_schedule(acts, "weight", time_limit=0.0)
    except TimeoutError:
        return
    raise AssertionError("expected TimeoutError")


def test_all_families_agree_on_small_n():
    for family in generators.FAMILIES:
        for wkind in generators.WEIGHT_KINDS:
            for n in (1, 2, 5, 10):
                acts = generators.make(family, n, seed=n, weights=wkind)
                assert len(acts) == n
                assert all(a[0] < a[1] for a in acts)
                _, dp_w = dp_schedule(acts)
                _, ex_w = exhaustive_schedule(acts, "weight")
                assert dp_w == ex_w, (family, wkind, n)


def test_generators_are_reproducible():
    assert generators.make("random_long", 50, 3, "heavy") == generators.make("random_long", 50, 3, "heavy")


def test_adverse_family_shows_gap():
    acts = generators.make("adverse", 11, 1)
    g_chosen, g_cnt = greedy_schedule(acts)
    _, dp_w = dp_schedule(acts)
    assert g_cnt == 10 and sum(a[2] for a in g_chosen) == 10
    assert dp_w == 100


def test_disjoint_overlapping_nested_counts():
    assert greedy_schedule(generators.make("disjoint", 20, 1))[1] == 20
    assert greedy_schedule(generators.make("overlapping", 20, 1))[1] == 1
    assert greedy_schedule(generators.make("nested", 20, 1))[1] == 1