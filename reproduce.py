#!/usr/bin/env python3
"""Independently recompute this dataset from scratch and verify the published files.

Standalone by design: no dependencies, no imports from the product. If this script
reproduces the shipped CSVs date for date, the dataset needs no trust — only Python.

Usage:  python3 reproduce.py
"""
import csv
import datetime as dt
from collections import Counter

MASTERS = {11, 22, 33}


def reduce_num(n, keep_master=True):
    while n > 9:
        if keep_master and n in MASTERS:
            break
        n = sum(int(d) for d in str(n))
    return n


def life_path(d):
    return reduce_num(reduce_num(d.day) + reduce_num(d.month)
                      + reduce_num(sum(int(c) for c in str(d.year))))


def main():
    day, end = dt.date(1900, 1, 1), dt.date(2099, 12, 31)
    counts, rows, step = Counter(), [], dt.timedelta(days=1)
    while day <= end:
        lp = life_path(day)
        counts[lp] += 1
        rows.append((day.isoformat(), lp))
        day += step
    print(f"recomputed {len(rows)} dates")

    with open("life-path-dates.csv", encoding="utf-8") as f:
        shipped = [(r["date"], int(r["life_path"])) for r in csv.DictReader(f)]
    assert shipped == rows, "row-level table does not match a fresh computation"
    print("row-level table matches, date for date: OK")

    with open("life-path-distribution.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lp, n = int(r["life_path"]), int(r["dates"])
            assert counts[lp] == n, f"aggregate mismatch for {lp}: {counts[lp]} vs {n}"
    assert sum(counts.values()) == len(rows)
    print("aggregate matches the row-level table: OK")
    print("\nrarest:", min(counts.items(), key=lambda kv: kv[1]))


if __name__ == "__main__":
    main()
