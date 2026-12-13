"""Exhaustive baseline (Abeha's module): try every subset with a bitmask.

Only for small n (the loop runs 2^n times). Used as the trusted reference.
Activity = (start, finish, weight), half-open [start, finish).
"""
import time


def exhaustive_schedule(activities, objective="weight", time_limit=None):
    """Return (chosen_list, best_value).

    objective: "weight" maximises total weight, "count" maximises number chosen.
    time_limit: seconds; raises TimeoutError if exceeded (used for the 60 s cap).
    """
    acts = list(activities)
    n = len(acts)
    if n == 0:
        return [], 0

    # conflict[i] has bit j set if activities i and j overlap.
    # [si,fi) and [sj,fj) overlap exactly when si < fj and sj < fi.
    conflict = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            if acts[i][0] < acts[j][1] and acts[j][0] < acts[i][1]:
                conflict[i] |= 1 << j
                conflict[j] |= 1 << i

    use_count = objective == "count"
    deadline = None if time_limit is None else time.perf_counter() + time_limit
    best_val, best_mask = -1, 0

    for mask in range(1 << n):                      # 2^n subsets
        if deadline is not None and (mask & 0xFFFF) == 0:
            if time.perf_counter() > deadline:
                raise TimeoutError("exhaustive search exceeded time limit")
        m = mask
        val = 0
        ok = True
        while m:                                    # up to n bits per subset
            low = m & -m
            i = low.bit_length() - 1
            if conflict[i] & mask:                  # some chosen activity overlaps i
                ok = False
                break
            val += 1 if use_count else acts[i][2]
            m ^= low
        if ok and val > best_val:
            best_val, best_mask = val, mask

    chosen = [acts[i] for i in range(n) if (best_mask >> i) & 1]
    return chosen, best_val
