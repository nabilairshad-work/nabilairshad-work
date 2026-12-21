# Project history

## 2026-12-21 · Offline report matching dashboard

ChatGPT built the standalone [dashboard](dashboard.html), generator and Playwright check. Offline Chromium tests covered all 56 scenarios, keyboard selection, totals, empty results and horizontal page overflow at 320, 390 and 1024 pixels. Screen reader testing remains outstanding. The underlying data and analysis are unchanged.

## 2026-12-20 · Timing and geography

ChatGPT implemented and tested [56 matching scenarios](ALIGNMENT.md) using the existing source register. The outputs distinguish candidate pairs from retained areas, compare issue and cutoff dates and measure the effect of expanding KP. No source values changed.

## 2026-12-19 · Dated aggregate import

ChatGPT reviewed two additional NDMA reports and the national WHO figure, added 13 dated records, implemented the Python and SQLite import and tested the output. The original comparison is unchanged. See [validation notes](SNAPSHOTS.md).

## 2026-12-18 · Source audit

ChatGPT checked the original NDMA and WHO publications, transcribed the [reference rows](source_check.csv), documented [scope and dates](SOURCES.md) and implemented the offline verifier. The eight existing counts and three provincial rankings were retained. No additional observation dates were introduced.
