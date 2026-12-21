# Pakistan in September 2022 | Flood impacts and dengue reporting

Portfolio study prepared by Nabila Irshad with AI assistance for code, analysis and presentation. Independent exercise, unaffiliated with the reporting agencies.

[Source audit and geographic decisions](SOURCES.md) · [Project history](CHANGELOG.md)

## Offline dashboard

[Download dashboard.html](https://raw.githubusercontent.com/nabilairshad-work/nabilairshad-work/main/pakistan/dashboard.html) and open the saved file in a browser with JavaScript enabled. If the browser displays source code, use Save As and keep the .html extension. The data and controls work offline. Opening agency links requires internet access.

Try 7, 14 and 15 days with the case cutoff and expanded KP name. Watch the candidate pairs rise while the retained count stays fixed. Switch to publication date to see why no match qualifies at 15 days.

Rebuild with `python3 alignment.py` followed by `python3 build_dashboard.py`. The generator embeds candidates.csv, reports.csv and sensitivity.csv. For the optional offline browser check, install Python Playwright and its Chromium browser, then run `python3 check_dashboard.py`. Set CHROMIUM_PATH to use a local Chromium executable instead.

## Matching sensitivity

[Why a seven-day rule gives two answers](ALIGNMENT.md) · [Results table](sensitivity.csv)

The original 10 September report gives zero matches at seven days. Including 16 September gives three. Choosing the closest eligible report keeps repeated snapshots from multiplying the same WHO counts.

## Additional reporting dates

[Browse the 23 records](snapshots.csv) · [Report register](reports.csv) · [Import and validation notes](SNAPSHOTS.md)

NDMA reported the same affected population in all six regions on 7, 10 and 16 September. The dates document repeated reporting. The two WHO cutoffs cover different geographic scopes. The original comparison below remains fixed to 10 and 22 September.

## Question
Can the two official summaries be joined by province and reporting date? Which areas rank highest on each count?

## Reproduce offline
Unzip the folder and run `python3 run.py` (Windows: `py run.py`). Requires Python 3.9+ with SQLite 3.25+ and no extra packages. The script rebuilds audit.csv and comparison.csv. The PDF is a fixed presentation of these results.

Run `python3 verify_sources.py` after rebuilding the tables to check all eight counts, reporting dates, geographic matches and ranks against the reviewed snapshot.

1. Inspect the two input CSVs. Each contains one observation per reporting area. Values were manually transcribed from the sources below. Verify against the original tables before extending.
2. Read compare.sql. A crosswalk links KP to Khyber Pakhtunkhwa. Punjab is retained in audit.csv for inspection only because the WHO total includes Islamabad. Missing matches fail the checks. The code assumes one snapshot per source and rejects duplicate area names.
3. Inspect comparison.csv. Rank 1 means the largest count among the three retained areas. Sindh ranks first for both. Balochistan and KP reverse order. For the original 10 September snapshot alone, a maximum gap of 7 days leaves zero pairs and 14 days leaves three. These illustrative cutoffs test report compatibility only.
4. Try changing the tolerance in run.py to 11 and 12. Explain why all three pairs switch together. Run without Python's -O flag so assertions stay active.

## Sources and scope
- [Pakistan NDMA, Daily SITREP 089, 10 September 2022](https://www.ndma.gov.pk/storage/sitreps/September2022/dbs2f0rcbBQT2PMI9COI.pdf#page=3), affected population column, four selected provinces. Use the date inside the report.
- [WHO, Disease Outbreak News DON414, 13 October 2022](https://www.who.int/emergencies/disease-outbreak-news/item/2022-DON414), provincial breakdown as of 22 September, 21,777 cases. Do not mix with the national total dated 27 September.

Counts refer to different populations and reporting periods. Never divide cases by people affected. There are no individual links, exposure dates or incidence rates. Province totals conceal district variation. Testing and reporting coverage may differ. Weekly district data, stable boundaries and population denominators would be needed to examine temporal patterns.
