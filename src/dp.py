from bisect import bisect_right


def dp_schedule(activities):
    """Return (chosen_list, total_weight)."""
    n = len(activities)
    if n == 0:
        return [], 0

    ordered = sorted(activities, key=lambda a: (a[1], a[0]))      # O(n log n)
    finishes = [a[1] for a in ordered]

    # p[j]: how many activities finish at or before start of activity j.
    # bisect_right counts finishes <= start (touching is compatible).
    # All of them finish before f_j, so they sit before j: p[j] <= j-1.
    p = [0] * (n + 1)
    for j in range(1, n + 1):                                      # n * O(log n)
        p[j] = bisect_right(finishes, ordered[j - 1][0])

    opt = [0] * (n + 1)                                            # table size n+1
    for j in range(1, n + 1):                                      # O(n)
        take = ordered[j - 1][2] + opt[p[j]]
        skip = opt[j - 1]
        opt[j] = take if take > skip else skip

    chosen = []
    j = n
    while j > 0:                                                   # O(n)
        take = ordered[j - 1][2] + opt[p[j]]
        if take > opt[j - 1]:
            chosen.append(ordered[j - 1])
            j = p[j]
        else:
            j -= 1
    chosen.reverse()
    return chosen, opt[n]
