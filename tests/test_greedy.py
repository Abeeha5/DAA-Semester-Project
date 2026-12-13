"""Hand-checkable tests for src/greedy.py. Run with: pytest tests/"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from greedy import greedy_schedule  # noqa: E402


def feasible(chosen):
    """Temporary local checker: no two chosen intervals overlap."""
    s = sorted(chosen, key=lambda a: a[0])
    return all(s[i][1] <= s[i + 1][0] for i in range(len(s) - 1))


def run(acts):
    chosen, count = greedy_schedule(acts)
    assert feasible(chosen)
    assert count == len(chosen)
    return count


def test_empty():
    assert run([]) == 0


def test_single():
    assert run([(3, 7, 1)]) == 1


def test_touching_intervals_compatible():
    assert run([(0, 2, 1), (2, 4, 1), (4, 6, 1)]) == 3


def test_all_overlapping():
    assert run([(0, 5, 1), (1, 6, 1), (2, 7, 1)]) == 1


def test_all_disjoint():
    assert run([(0, 1, 1), (2, 3, 1), (4, 5, 1), (6, 7, 1)]) == 4


def test_nested():
    # long interval contains three short ones: best is the 3 short ones
    assert run([(0, 10, 1), (1, 2, 1), (3, 4, 1), (5, 6, 1)]) == 3


def test_tied_finish_times():
    # (0,5) and (3,5) tie on finish; then (5,8) touches. Answer: 2
    assert run([(0, 5, 1), (3, 5, 1), (5, 8, 1)]) == 2


def test_textbook_example():
    acts = [(1, 4, 1), (3, 5, 1), (0, 6, 1), (5, 7, 1), (3, 9, 1), (5, 9, 1),
            (6, 10, 1), (8, 11, 1), (8, 12, 1), (2, 14, 1), (12, 16, 1)]
    chosen, count = greedy_schedule(acts)
    assert count == 4
    assert [(a[0], a[1]) for a in chosen] == [(1, 4), (5, 7), (8, 11), (12, 16)]


def test_input_not_mutated():
    acts = [(5, 6, 1), (0, 1, 1)]
    copy = list(acts)
    greedy_schedule(acts)
    assert acts == copy