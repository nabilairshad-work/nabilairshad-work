CREATE TABLE crosswalk(flood_name TEXT PRIMARY KEY, who_name TEXT UNIQUE, comparable INTEGER);
INSERT INTO crosswalk VALUES
('Sindh','Sindh',1),('KP','Khyber Pakhtunkhwa',1),
('Balochistan','Balochistan',1),('Punjab','Punjab including Islamabad',0);

CREATE VIEW audit AS
SELECT f.area, d.area AS who_area, f.as_of AS flood_date,d.as_of AS dengue_date,
 CAST(julianday(d.as_of)-julianday(f.as_of) AS INTEGER) AS gap_days,
 f.affected,d.cases,c.comparable
FROM crosswalk c LEFT JOIN flood f ON f.area=c.flood_name
LEFT JOIN dengue d ON d.area=c.who_name;

CREATE VIEW comparison AS
SELECT *,rank() over(order by affected desc) AS flood_rank,
rank() over(order by cases desc) AS dengue_rank
FROM audit WHERE comparable=1;
