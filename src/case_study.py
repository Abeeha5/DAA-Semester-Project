"""Case study (Abeha's module): one SEECS computer lab, one week, 50 booking requests.

Requests are realistically constructed from typical timetable slots
(3-hour lab blocks 08:30-11:30, 11:30-14:30, 14:30-17:30), plus makeup labs,
FYP demos and society events. Times are mapped to minutes since Monday 00:00.
Priority weights: lab session 10, FYP demo 9, makeup lab 7, society event 4.

Each request becomes (start, finish, weight, request_id). The 4th field is only
carried along so chosen activities can be mapped back to requests; the algorithms
use fields 0-2 only.

Run:  python src/case_study.py
"""
import csv
import os

from checker import is_feasible
from dp import dp_schedule
from exhaustive import exhaustive_schedule
from greedy import greedy_schedule

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
CAT_WEIGHT = {"lab": 10, "fyp": 9, "makeup": 7, "society": 4}

# (name, day, start, end, category)
REQUESTS = [
    ("CS-251 Lab (BSCS-13A)", "Mon", "08:30", "11:30", "lab"),
    ("CS-212 Lab (BSCS-13B)", "Mon", "08:30", "11:30", "lab"),
    ("Makeup lab CS-251", "Mon", "10:00", "12:00", "makeup"),
    ("CS-324 Lab (BSCS-12A)", "Mon", "11:30", "14:30", "lab"),
    ("CS-220 Lab (BSCS-13C)", "Mon", "11:30", "14:30", "lab"),
    ("FYP demo F-07", "Mon", "14:00", "15:00", "fyp"),
    ("FYP demo F-12", "Mon", "15:00", "16:00", "fyp"),
    ("CS-370 Lab (BSCS-11A)", "Mon", "14:30", "17:30", "lab"),
    ("ACM workshop", "Mon", "17:30", "19:30", "society"),
    ("IEEE hands-on session", "Mon", "16:00", "18:00", "society"),

    ("CS-251 Lab (BSCS-13C)", "Tue", "08:30", "11:30", "lab"),
    ("Makeup lab CS-212", "Tue", "09:30", "11:00", "makeup"),
    ("CS-324 Lab (BSCS-12B)", "Tue", "11:30", "14:30", "lab"),
    ("FYP demo F-03", "Tue", "11:00", "12:00", "fyp"),
    ("FYP demo F-09", "Tue", "12:00", "13:00", "fyp"),
    ("CS-220 Lab (BSCS-13A)", "Tue", "14:30", "17:30", "lab"),
    ("Makeup lab CS-324", "Tue", "14:00", "16:00", "makeup"),
    ("Robotics society event", "Tue", "17:30", "19:00", "society"),
    ("FYP demo F-15", "Tue", "16:00", "17:00", "fyp"),
    ("Coding contest practice", "Tue", "13:00", "15:00", "society"),

    ("CS-212 Lab (BSCS-13A)", "Wed", "08:30", "11:30", "lab"),
    ("CS-370 Lab (BSCS-11B)", "Wed", "08:30", "11:30", "lab"),
    ("FYP demo F-01", "Wed", "10:00", "11:00", "fyp"),
    ("Makeup lab CS-220", "Wed", "11:00", "13:00", "makeup"),
    ("CS-220 Lab (BSCS-13B)", "Wed", "11:30", "14:30", "lab"),
    ("FYP demo F-05", "Wed", "14:30", "15:30", "fyp"),
    ("FYP demo F-11", "Wed", "15:30", "16:30", "fyp"),
    ("CS-324 Lab (BSCS-12C)", "Wed", "14:30", "17:30", "lab"),
    ("Google DSC session", "Wed", "16:30", "18:30", "society"),
    ("Career fair resume clinic", "Wed", "13:00", "14:00", "society"),

    ("CS-251 Lab (BSCS-13B)", "Thu", "08:30", "11:30", "lab"),
    ("CS-212 Lab (BSCS-13C)", "Thu", "08:30", "11:30", "lab"),
    ("FYP demo F-02", "Thu", "09:30", "10:30", "fyp"),
    ("FYP demo F-08", "Thu", "10:30", "11:30", "fyp"),
    ("CS-324 Lab (BSCS-12A)", "Thu", "11:30", "14:30", "lab"),
    ("Makeup lab CS-370", "Thu", "13:00", "15:00", "makeup"),
    ("CS-220 Lab (BSCS-13C)", "Thu", "14:30", "17:30", "lab"),
    ("FYP demo F-14", "Thu", "14:00", "15:00", "fyp"),
    ("Debating society", "Thu", "17:30", "19:30", "society"),
    ("Linux install fest", "Thu", "15:00", "17:00", "society"),

    ("CS-251 Lab (BSCS-13A)", "Fri", "08:30", "11:30", "lab"),
    ("FYP demo F-04", "Fri", "09:00", "10:00", "fyp"),
    ("FYP demo F-10", "Fri", "10:00", "11:00", "fyp"),
    ("Makeup lab CS-251", "Fri", "10:30", "12:30", "makeup"),
    ("CS-324 Lab (BSCS-12B)", "Fri", "14:30", "17:30", "lab"),
    ("FYP demo F-06", "Fri", "14:30", "15:30", "fyp"),
    ("FYP demo F-13", "Fri", "15:30", "16:30", "fyp"),
    ("Hackathon kickoff", "Fri", "15:00", "18:00", "society"),
    ("CS-212 Lab (BSCS-13A)", "Fri", "11:30", "14:30", "lab"),
    ("Photography society meetup", "Fri", "12:00", "14:00", "society"),
]


def to_min(day, hhmm):
    h, m = hhmm.split(":")
    return DAYS.index(day) * 1440 + int(h) * 60 + int(m)


def build_activities():
    acts = []
    for rid, (name, day, st, en, cat) in enumerate(REQUESTS):
        acts.append((to_min(day, st), to_min(day, en), CAT_WEIGHT[cat], rid))
    return acts


def main():
    acts = build_activities()
    n = len(acts)
    g_chosen, g_cnt = greedy_schedule(acts)
    d_chosen, d_val = dp_schedule(acts)
    g_val = sum(a[2] for a in g_chosen)
    assert is_feasible(g_chosen) and is_feasible(d_chosen)
    g_ids = {a[3] for a in g_chosen}
    d_ids = {a[3] for a in d_chosen}

    print("Requests: %d   (one lab, Mon-Fri)" % n)
    print("Greedy (max count) : %d bookings, total priority value %d" % (g_cnt, g_val))
    print("DP (max value)     : %d bookings, total priority value %d" % (len(d_chosen), d_val))
    print("Value lost by count-maximising rule: %d (%.1f%%)" % (d_val - g_val, 100.0 * (d_val - g_val) / d_val))

    # Validation: days are independent, so the exhaustive optimum per day
    # (<= 20 requests each) must add up to the whole-week DP / greedy results.
    ex_val_total = ex_cnt_total = 0
    for d, day in enumerate(DAYS):
        day_acts = [a for a in acts if a[0] // 1440 == d]
        assert len(day_acts) <= 20
        ex_val_total += exhaustive_schedule(day_acts, "weight")[1]
        ex_cnt_total += exhaustive_schedule(day_acts, "count")[1]
    print("Validation: exhaustive per-day weight sum = %d (DP %d) -> %s"
          % (ex_val_total, d_val, "OK" if ex_val_total == d_val else "MISMATCH"))
    print("Validation: exhaustive per-day count sum  = %d (greedy %d) -> %s"
          % (ex_cnt_total, g_cnt, "OK" if ex_cnt_total == g_cnt else "MISMATCH"))

    print("\nRequests rejected by the count-maximising rule:")
    for rid in range(n):
        if rid not in g_ids:
            name, day, st, en, cat = REQUESTS[rid]
            note = "DP accepts" if rid in d_ids else "DP also rejects"
            print("  %-28s %s %s-%s %-8s w=%-2d  [%s]" % (name, day, st, en, cat, CAT_WEIGHT[cat], note))

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "results")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "case_study_bookings.csv")
    with open(path, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["id", "name", "day", "start", "end", "category", "weight",
                     "greedy_accepted", "dp_accepted"])
        for rid, (name, day, st, en, cat) in enumerate(REQUESTS):
            wr.writerow([rid, name, day, st, en, cat, CAT_WEIGHT[cat],
                         rid in g_ids, rid in d_ids])
    print("\nWrote", path)


if __name__ == "__main__":
    main()
