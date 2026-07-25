#!/usr/bin/env python3
"""Independently recompute this dataset from scratch and verify EVERY published number.

Standalone by design: no dependencies, no imports from the product. This script does
not merely spot-check — it re-derives every figure the dataset and its accompanying
write-ups state (both reduction orders, every share, the master-number siphon, and
the full decomposition of the rarest number) and asserts each one against the shipped
files. If any published number were wrong, this exits non-zero.

Usage:  python3 reproduce.py
"""
import csv
import datetime as dt
import json
from collections import Counter

MASTERS = {11, 22, 33}
ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33]
START, END = 1900, 2099


def reduce_num(n, keep_master=True):
    while n > 9:
        if keep_master and n in MASTERS:
            break
        n = sum(int(d) for d in str(n))
    return n


def parts(d):
    return reduce_num(d.day), reduce_num(d.month), reduce_num(sum(int(c) for c in str(d.year)))


def life_path(d):
    a, b, c = parts(d)
    return reduce_num(a + b + c)


def life_path_all_digits(d):
    """The other mainstream order: sum all eight digits of the date, then reduce."""
    return reduce_num(sum(int(c) for c in d.strftime("%Y%m%d")))


def pct(n, total):
    return round(100.0 * n / total, 4)


def main():
    day, end = dt.date(START, 1, 1), dt.date(END, 12, 31)
    step = dt.timedelta(days=1)
    counts, alt_counts = Counter(), Counter()
    rows, lp33 = [], []
    while day <= end:
        a, b, c = parts(day)
        lp, alt = life_path(day), life_path_all_digits(day)
        counts[lp] += 1
        alt_counts[alt] += 1
        rows.append([day.isoformat(), a, b, c, a + b + c, lp, alt])
        if lp == 33:
            lp33.append(day)
        day += step
    total = len(rows)
    print("recomputed %d dates" % total)

    # 1. row-level table, every column
    with open("life-path-dates.csv", encoding="utf-8") as f:
        shipped = [[r["date"], int(r["day_reduced"]), int(r["month_reduced"]),
                    int(r["year_reduced"]), int(r["parts_sum"]), int(r["life_path"]),
                    int(r["life_path_all_digits"])] for r in csv.DictReader(f)]
    assert shipped == rows, "row-level table does not match a fresh computation"
    print("row-level table, all 7 columns, matches date for date: OK")

    # 2. aggregate counts and shares
    with open("life-path-distribution.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lp, n, share = int(r["life_path"]), int(r["dates"]), float(r["share_pct"])
            assert counts[lp] == n, "aggregate mismatch for %d" % lp
            assert abs(share - pct(n, total)) < 1e-9, "share mismatch for %d" % lp
    assert sum(counts.values()) == total
    print("aggregate counts and shares match: OK")

    # 3. both reduction orders
    with open("life-path-by-reduction-order.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lp = int(r["life_path"])
            assert counts[lp] == int(r["dates_component_wise"]), "order table (component) %d" % lp
            assert alt_counts[lp] == int(r["dates_all_digits"]), "order table (all-digits) %d" % lp
    print("reduction-order table matches both orders: OK")

    # 4. the JSON: siphon, master group, rarest decomposition, sensitivity block
    with open("life-path-distribution.json", encoding="utf-8") as f:
        j = json.load(f)
    assert j["total_dates"] == total
    for e in j["distribution"]:
        assert counts[e["life_path"]] == e["dates"]
        assert abs(e["share_pct"] - pct(e["dates"], total)) < 1e-9
    for s in j["siphon"]:
        b, m = s["reduced_digit"], s["master"]
        assert s["reduced_digit_dates"] == counts[b] and s["master_dates"] == counts[m]
        assert s["sum"] == counts[b] + counts[m], "siphon sum %d+%d" % (b, m)
    masters = counts[11] + counts[22] + counts[33]
    assert abs(j["master_numbers_group_pct"] - round(100.0 * masters / total, 2)) < 1e-9
    print("siphon pairs and master-number group match: OK")

    fam22 = [d for d in lp33 if d.day == 22]
    surge_years = sorted({d.year for d in lp33
                          if reduce_num(sum(int(c) for c in str(d.year))) == 22})
    famsurge = [d for d in lp33 if d.year in surge_years]
    famnov = [d for d in lp33 if d.month == 11]
    fam = j["rarest"]["families"]
    assert j["rarest"]["dates"] == counts[33] == len(lp33)
    assert fam["day_of_month_22"] == len(fam22)
    assert fam["year_digit_surge"] == len(famsurge)
    assert fam["month_november"] == len(famnov)
    assert fam["union"] == len(set(fam22) | set(famsurge) | set(famnov))
    assert fam["surge_years"] == surge_years
    # the three families are disjoint: their sizes must add up to the union exactly
    assert len(fam22) + len(famsurge) + len(famnov) == fam["union"], "families are not disjoint"
    print("rarest-number decomposition matches, families provably disjoint: OK")

    sens = j["reduction_order_sensitivity"]["orders"]
    for lp in ORDER:
        assert sens["component_wise"]["counts"][str(lp)] == counts[lp]
        assert sens["all_digits_at_once"]["counts"][str(lp)] == alt_counts[lp]
    s33 = j["reduction_order_sensitivity"]
    assert abs(s33["rarest_33_component_wise_pct"] - pct(counts[33], total)) < 1e-9
    assert abs(s33["rarest_33_all_digits_pct"] - pct(alt_counts[33], total)) < 1e-9
    assert abs(s33["rarest_33_ratio"] - round(alt_counts[33] / counts[33], 2)) < 1e-9
    disagree = sum(1 for r in rows if r[5] != r[6])
    assert disagree == 10374, "orders disagree on %d dates, expected 10374" % disagree
    print("reduction-order sensitivity block and the %.1f%% disagreement rate match: OK"
          % (100.0 * disagree / total))

    # 5. the derived figures that the write-ups quote but no table stores.
    #    Without these the "every published number is asserted" claim would be false.
    for y in surge_years:
        n = sum(1 for d in lp33 if d.year == y)
        assert n == 27, "surge year %d holds %d dates, expected 27" % (y, n)
    assert 27 * len(surge_years) == len(famsurge)
    nov11 = sorted(d.year for d in famnov if d.day == 11)
    nov29 = sorted(d.year for d in famnov if d.day == 29)
    assert len(nov11) == 12 and len(nov29) == 12 and len(nov11) + len(nov29) == len(famnov)
    assert nov11 == [1901, 1910, 2009, 2018, 2027, 2036, 2045, 2054, 2063, 2072, 2081, 2090]
    c20 = [d for d in lp33 if d.year < 2000]
    c21 = [d for d in lp33 if d.year >= 2000]
    n20 = sum(1 for r in rows if r[0] < "2000")
    p20, p21 = 100.0 * len(c20) / n20, 100.0 * len(c21) / (total - n20)
    assert abs(p20 - 0.775) < 0.001 and abs(p21 - 0.301) < 0.001, (p20, p21)
    assert round(counts[9] / counts[33], 2) == 20.65
    assert counts[2] < counts[11], "Life Path 2 must be rarer than the master 11"
    print("derived figures (27 per surge year, Nov 12+12, century shares, ratios): OK")

    # 6. the mod-9 identity the write-ups lean on, checked on every date.
    for r, d in zip(rows, (dt.date(START, 1, 1) + dt.timedelta(days=i) for i in range(total))):
        assert r[5] % 9 == r[4] % 9, "mod-9 identity fails on %s" % r[0]
    print("mod-9 identity holds on all %d dates: OK" % total)

    print()
    print("rarest under component-wise order : %d dates (%.2f%%)"
          % (counts[33], 100.0 * counts[33] / total))
    print("rarest under all-digits order     : %d dates (%.2f%%)"
          % (alt_counts[33], 100.0 * alt_counts[33] / total))
    print("every published number verified.")


if __name__ == "__main__":
    main()
