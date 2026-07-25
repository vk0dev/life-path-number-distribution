# Life Path number distribution over the 1900-2099 civil calendar

Every one of the 73,049 calendar dates from 1900-01-01 to 2099-12-31, each reduced to its Pythagorean Life Path number, plus the resulting frequency distribution.

**License:** [Creative Commons Attribution 4.0 International (CC-BY-4.0)](https://creativecommons.org/licenses/by/4.0/) · **Canonical source:** [https://numeroai.me/articles/life-path-number-distribution/](https://numeroai.me/articles/life-path-number-distribution/) ([RU](https://ai-numerolog.ru/articles/raspredelenie-chisel-zhiznennogo-puti/))

## What is in here

| File | Size | What it is |
|---|---|---|
| `life-path-dates.csv` | 1.6 MB | Row-level table: one line per calendar date with every reduced component. |
| `life-path-distribution.csv` | 0.2 KB | Aggregate: dates per Life Path number and its share. |
| `life-path-distribution.json` | 2.3 KB | Aggregate plus methodology, master-number siphon, rarest-number decomposition. |
| `datapackage.json` | 3.0 KB | Frictionless Data descriptor (field types and descriptions). |
| `reproduce.py` | 1.7 KB | Zero-dependency verifier: recomputes everything and asserts it matches. |

## Methodology

Life Path = reduce(day) + reduce(month) + reduce(digit-sum of year), then reduce the total. Master numbers 11, 22, 33 are preserved at every reduction step (Pythagorean school). No sampling, no rounding of counts: every date in the range is enumerated once and tallied once. The generator runs the same production code the calculator at numeroai.me uses (`app/services/numerology/calculator.py :: life_path_number`), so the dataset and the product can never drift apart.

The generator is open and deterministic — rerun it and the counts match to the unit.
The row-level table exists precisely so the aggregate does not have to be trusted:
group `life-path-dates.csv` by `life_path` and you must reproduce
`life-path-distribution.csv` exactly.

## What the data shows

Six numbers (1, 3, 5, 7, 8, 9) tie at exactly 11.11% of the calendar. The dips at
2 (5.00%), 4 (7.74%) and 6 (10.58%) are not noise: those digits hand part of their
dates to the master numbers 11, 22 and 33, and each digit-plus-master pair sums back
to one ninth of all dates. The rarest value is 33 — 393 dates, 0.54%.

## Scope and limits (please read before citing)

- This is a census of **calendar dates**, not of people. Real birthdays are not
  uniformly distributed across the calendar, so the share of living people holding
  each number differs from the share of dates.
- Master numbers are preserved (the Pythagorean school). A school that reduces
  11/22/33 to 2/4/6 would produce a different — equally arithmetic — table.
- The meanings attached to these numbers are a cultural tradition, not a scientific
  finding. The dataset describes the arithmetic of a reduction rule, nothing more.

## How to cite

```
Znakai (2026). Life Path number distribution over the 1900-2099 civil calendar [Data set]. CC BY 4.0. https://numeroai.me/articles/life-path-number-distribution/
```

## Related reading

- [https://numeroai.me/articles/rarest-life-path-number/](https://numeroai.me/articles/rarest-life-path-number/) — the narrative behind the rarest number
- [https://ai-numerolog.ru/articles/samoe-redkoe-chislo-zhiznennogo-puti/](https://ai-numerolog.ru/articles/samoe-redkoe-chislo-zhiznennogo-puti/) — the same story in Russian
