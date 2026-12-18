# September 2022 source audit

Reviewed 18 December 2026 against the two agency publications. [The reference table](source_check.csv) preserves all six NDMA rows and uses the project's shortened WHO labels. Blank cells mean the WHO breakdown supplies no separate figure. The audit checks transcription and reporting scope. The underlying agency records have not been independently validated.

## People affected by flooding

[NDMA Monsoon Daily SITREP 089](https://www.ndma.gov.pk/storage/sitreps/September2022/dbs2f0rcbBQT2PMI9COI.pdf#page=3) carries the date 10 September 2022 on page 1. Page 3, section 5 lists affected people alongside separate counts of rescues and people in camps. Only the affected population column enters this project. The report date serves as the snapshot date because this table gives no separate observation cutoff.

| NDMA label | People affected | WHO reporting area | Confirmed cases | Ranking decision |
|---|---:|---|---:|---|
| AJ&K | 53,700 | — | — | No separate WHO count |
| Balochistan | 9,182,616 | Balochistan | 3,128 | Include |
| GB | 51,500 | — | — | No separate WHO count |
| KP | 4,350,490 | Khyber Pakhtunkhwa | 5,506 | Include after expanding abbreviation |
| Punjab | 4,844,253 | Punjab including Islamabad Capital Territory | 6,255 | Exclude because WHO combines areas |
| Sindh | 14,563,770 | Sindh | 6,888 | Include |

The four rows in flood.csv account for 32,941,129 people. Adding 53,700 in AJ&K and 51,500 in GB reconciles the full NDMA table to 33,046,329. The Punjab row has no explicit Islamabad component. The report gives no basis for splitting WHO’s combined figure. Comparable here means matching reporting labels only. No boundary polygons were checked.

## Confirmed dengue cases

[WHO Disease Outbreak News DON414](https://www.who.int/emergencies/disease-outbreak-news/item/2022-DON414) was published on 13 October 2022. The paragraph immediately before Figure 1 gives the counts. Its caption covers 1 January through 22 September 2022. The four counts sum to 21,777, including cases before the floods. WHO describes 83% coverage. Its national figure of 25,932 runs through 27 September. Dividing the earlier subtotal by the later total cannot establish same-date coverage. The analysis uses neither this ratio nor their difference.

## What survives the join?

Three rows remain after excluding Punjab. These rows sum to 28,096,876 affected people and 15,522 cases. The two measures cover different populations. Dividing them would produce an invalid risk estimate. The 12-day gap measures the spacing between reporting dates. It cannot establish the time between exposure and illness.

## Repeat the audit

Run `python run.py` followed by `python verify_sources.py` in this folder. The first command rebuilds both outputs. The second compares the original September snapshot and outputs with the reviewed CSV, including ranks and exclusions. It runs offline and cannot detect later revisions to agency publications. Preserve the reference snapshot when adding new dates. Any source revision should be recorded with its date and reason.
