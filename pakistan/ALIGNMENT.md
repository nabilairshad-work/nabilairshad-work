# Why a seven-day rule gives two answers

The original analysis used the 10 September NDMA report and WHO’s 22 September regional cutoff. The 12-day gap ruled out every pair at seven days. Adding the 16 September report brings the gap down to six days. The three eligible provinces now pass the same rule even though their published counts are unchanged.

[Source register](reports.csv) · [Geographic decisions](SOURCES.md) · [Candidate records](candidates.csv) · [All 56 scenarios](sensitivity.csv)

## How many rows should a join retain?

For each WHO regional row, consider every eligible NDMA snapshot on or before the reference date. Include the endpoint of the chosen window. Keep the closest prior or same-day snapshot per WHO reporting area, breaking any tie by report ID. This answers which available report was closest. The dates of the underlying flood assessments remain unknown.

| Maximum gap | Eligible NDMA dates in September | Candidate pairs after geographic checks | Distinct areas retained |
|---|---|---:|---:|
| 0–5 days | None | 0 | 0 |
| 6–11 days | 16 | 3 | 3 |
| 12–14 days | 10, 16 | 6 | 3 |
| 15 days or more | 7, 10, 16 | 9 | 3 |

At 15 days, summing all nine pairs would count each regional dengue figure three times. After selecting one report per area, the three WHO rows total 15,522 cases. The three NDMA rows separately total 28,096,876 people. Empty totals in the CSV indicate that no match passed the rule.

## Which decisions change coverage?

- **Date definition.** WHO published its article on 13 October, 21 days after the regional cutoff. Switching from cutoff to publication moves the shortest gap from 6 to 27 days. The issue-date scenario measures document timing. The national count through 27 September stays outside both regional joins.
- **Name matching.** A literal match retains Sindh and Balochistan at seven days. Expanding KP to Khyber Pakhtunkhwa restores 5,506 cases and 4,350,490 affected people to their respective summaries. This change reflects geographic coverage alone.
- **Boundary mismatch.** All scenarios exclude Punjab because the WHO row includes Islamabad. The candidate file retains the mismatch for inspection. AJ&K and GB lack separate WHO rows and remain in the [source audit](source_check.csv).

These illustrative windows test the reporting system. Only one regional dengue cutoff is available. The case counts accumulate from January, and three repeated population estimates add no evidence of when exposure occurred. The data cannot establish a disease trend, a transmission lag, causation or individual risk.

## Reproduce and inspect

Run from the pakistan directory with the standard Python library and SQLite versions described in [the import notes](SNAPSHOTS.md).

```sh
python3 alignment.py
python3 -m unittest -v test_snapshots test_alignment
```

[Python](alignment.py) rebuilds the checked database and [SQL](alignment.sql) creates the candidate, eligibility and summary views. The 56 scenarios combine 14 selected windows with two date definitions and two geographic rules. The original comparison stays separate.

**Exercise.** Filter sensitivity.csv to cutoff and crosswalk. Compare 7, 14 and 15 days. Explain why the candidate count rises while the selected report and totals stay fixed. Then change geography to literal and identify the missing area in candidates.csv.
