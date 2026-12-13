def is_feasible(chosen):
    """True if no two chosen activities overlap."""
    ordered = sorted(chosen, key=lambda a: (a[0], a[1]))  # O(k log k)
    for a in ordered:
        if not a[0] < a[1]:
            return False  # malformed interval
    # After sorting by start, it is enough to compare neighbours:
    # if f_i <= s_{i+1} for every consecutive pair, no earlier interval can
    # reach a later one because starts are non-decreasing.
    for i in range(len(ordered) - 1):
        if ordered[i][1] > ordered[i + 1][0]:
            return False
    return True
