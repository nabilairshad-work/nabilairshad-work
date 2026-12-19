# Reading repeated reports

Three NDMA reports each list 33,046,329 affected people. Each of the six regional figures also repeats. This establishes that the published counts stayed the same across these documents. It leaves open whether field conditions changed or the same estimate was carried forward.

## Reproduce the 23 records

Run these commands in the pakistan folder using Python 3.9+ with SQLite 3.25+.

```sh
python3 snapshots.py
python3 -m unittest -v test_snapshots
```

[reports.csv](reports.csv) records issue dates, cutoffs, units, source URLs and reported control totals. The import combines the [previously audited table](source_check.csv) with [13 additional transcriptions](additional.csv). The offline tests check consistency against those inputs. They cannot detect changes to an agency website.

| Source reviewed on 19 December 2026 | Selection | Records |
|---|---|---:|
| [NDMA 086](https://www.ndma.gov.pk/storage/sitreps/September2022/JlZ5a1ZTChToPJ1r6wD8.pdf#page=4) | 7 September, page 4, section 5, affected population | 6 |
| [NDMA 089](SOURCES.md) | 10 September, page 3, section 5, affected population | 6 |
| [NDMA 095](https://www.ndma.gov.pk/storage/sitreps/October2022/ScJvFJbmhhjvl06IDm6a.pdf#page=2) | 16 September, page 2, section 4, affected population | 6 |
| [WHO DON414](https://www.who.int/emergencies/disease-outbreak-news/item/2022-DON414) | Figure 1 and preceding paragraph, regional confirmed cases through 22 September | 4 |
| Same WHO publication | National confirmed cases through 27 September | 1 |

NDMA dates follow the printed report headings. The September 16 PDF is stored in an October directory. Each cutoff for affected people is a reporting date proxy. The underlying enumeration dates are unknown. Both WHO counts start on 1 January 2022 and were published on 13 October 2022.

## How the checks work

The SQLite primary key pairs report ID with area. The importer checks required reports and area sets, numeric counts, dates and totals. Blank WHO cells for AJ&K and GB remain absent. The [original crosswalk](SOURCES.md) still excludes Punjab from paired rankings.

SQL LAG looks back only within the same measure, geographic scope, area and period start. A cumulative decrease triggers review because agencies can revise counts. The test for this rule uses temporary synthetic values. There is no comparable pair of WHO cumulative observations here. The difference between 25,932 national cases and the earlier regional subtotal of 21,777 cannot measure new cases. Never sum successive snapshots or interpret a change in reported counts as an individual risk estimate.

## Try it

In [snapshots.csv](snapshots.csv), filter for Sindh. Find the three affected population rows and explain why two are labelled unchanged. Then find the dengue row. Its previous value is blank because there is no earlier observation of that measure for Sindh.
