import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from checker import is_feasible  # noqa: E402
from dp import dp_schedule  # noqa: E402


def run(acts):
    chosen, total = dp_schedule(acts)
    assert is_feasible(chosen)
    assert total == sum(a[2] for a in chosen)
    return total


# ---- checker ----
def test_checker_overlap_detected():
    assert not is_feasible([(0, 5, 1), (4, 8, 1)])


def test_checker_touching_ok():
    assert is_feasible([(0, 4, 1), (4, 8, 1)])


def test_checker_empty_single_unsorted():
    assert is_feasible([])
    assert is_feasible([(2, 3, 1)])
    assert is_feasible([(6, 7, 1), (0, 1, 1), (3, 4, 1)])


def test_checker_nested_detected():
    assert not is_feasible([(0, 10, 1), (2, 3, 1)])


# ---- dp ----
def test_empty():
    assert run([]) == 0


def test_single():
    assert run([(3, 7, 5)]) == 5


def test_touching_both_taken():
    assert run([(0, 2, 3), (2, 4, 4)]) == 7


def test_one_heavy_beats_many_light():
    # greedy by count would take the 3 short ones (weight 3); optimum is 100
    assert run([(0, 10, 100), (0, 3, 1), (3, 6, 1), (6, 10, 1)]) == 100


def test_two_medium_beat_one_long():
    assert run([(0, 5, 3), (5, 10, 3), (0, 10, 5)]) == 6


def test_identical_activities_take_one():
    assert run([(0, 5, 4), (0, 5, 4)]) == 4


def test_zero_weight_is_fine():
    assert run([(0, 1, 0)]) == 0


def test_all_disjoint_sums_everything():
    assert run([(0, 1, 2), (2, 3, 3), (4, 5, 4)]) == 9


def test_input_not_mutated():
    acts = [(5, 6, 1), (0, 1, 1)]
    copy = list(acts)
    dp_schedule(acts)
    assert acts == copy


def test_traceback_returns_correct_set():
    chosen, total = dp_schedule([(0, 10, 100), (0, 3, 1), (3, 6, 1), (6, 10, 1)])
    assert chosen == [(0, 10, 100)] and total == 100
