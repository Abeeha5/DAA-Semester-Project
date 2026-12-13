"""Unweighted activity selection (greedy by earliest finish time).

Activity = (start, finish, weight) tuple, half-open interval [start, finish).
Two activities a, b are compatible if a.finish <= b.start (touching is OK).
The weight is ignored here: this algorithm maximises the COUNT of activities.
"""


def greedy_schedule(activities):
    """Return (chosen_list, count) for a list of (start, finish, weight)."""
    # Sort by finish time; break ties by start time so the order is deterministic.
    ordered = sorted(activities, key=lambda a: (a[1], a[0]))  # O(n log n)

    chosen = []
    last_finish = None
    for act in ordered:  # single linear scan, O(n)
        start, finish = act[0], act[1]
        # '>=' because intervals are half-open: touching activities are compatible.
        if last_finish is None or start >= last_finish:
            chosen.append(act)
            last_finish = finish
    return chosen, len(chosen)