-- Only regional records enter the join. Keep both names for auditing.
CREATE TEMP VIEW candidates AS
SELECT f.report AS flood_report, d.report AS dengue_report,
       f.area AS area, d.area AS who_area, x.decision,
       f.cutoff AS flood_date, d.cutoff AS dengue_cutoff, w.issued AS who_issue,
       CAST(julianday(d.cutoff)-julianday(f.cutoff) AS INTEGER) AS cutoff_days,
       CAST(julianday(w.issued)-julianday(f.cutoff) AS INTEGER) AS issue_days,
       f.value AS affected_people, d.value AS confirmed_cases
FROM timeline f
JOIN mapping x ON x.ndma_area=f.area
JOIN timeline d ON x.who_area=d.area
JOIN reports w ON w.report=d.report
WHERE f.metric='affected_people' AND d.metric='confirmed_cases'
  AND f.scope='regions' AND d.scope='regions';

-- Publication date is a diagnostic only. Both clocks exclude future reports.
CREATE TEMP VIEW eligible AS
WITH options AS (
  SELECT c.*, clock, geography, max_days,
         CASE clock WHEN 'cutoff' THEN cutoff_days ELSE issue_days END AS gap_days
  FROM candidates c CROSS JOIN scenarios
  WHERE decision='keep' AND (geography='crosswalk' OR area=who_area)
)
SELECT *, row_number() OVER (
  PARTITION BY clock,geography,max_days,dengue_report,who_area
  ORDER BY gap_days, flood_report
) AS preference
FROM options WHERE gap_days BETWEEN 0 AND max_days;

-- Count candidates before deduplication and retain one row per WHO area.
CREATE TEMP VIEW sensitivity AS
SELECT s.clock,s.geography,s.max_days,
       count(e.area) AS candidate_pairs,
       count(CASE WHEN preference=1 THEN 1 END) AS retained_areas,
       group_concat(DISTINCT CASE WHEN preference=1 THEN flood_report END) AS chosen_report,
       sum(CASE WHEN preference=1 THEN affected_people END) AS affected_people,
       sum(CASE WHEN preference=1 THEN confirmed_cases END) AS confirmed_cases
FROM scenarios s LEFT JOIN eligible e USING(clock,geography,max_days)
GROUP BY s.clock,s.geography,s.max_days;
