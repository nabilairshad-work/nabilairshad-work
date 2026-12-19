"""Rebuild the reviewed reporting snapshots using only the Python standard library."""
import csv
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REGIONS = {'AJ&K', 'GB', 'KP', 'Balochistan', 'Punjab', 'Sindh'}
WHO = {'Khyber Pakhtunkhwa', 'Punjab including Islamabad', 'Balochistan', 'Sindh'}
EXPECTED = {'NDMA086': '07', 'NDMA089': '10', 'NDMA095': '16',
            'WHO414R': '22', 'WHO414N': '27'}


def rows(folder, name):
    with (folder / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def build(folder=ROOT):
    db = sqlite3.connect(':memory:')
    db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE reports(report TEXT PRIMARY KEY, issued TEXT, cutoff TEXT,
          period_start TEXT, metric TEXT, scope TEXT, control INTEGER, url TEXT,
          UNIQUE(metric,scope,cutoff));
        CREATE TABLE observations(report TEXT REFERENCES reports, area TEXT,
          value INTEGER NOT NULL CHECK(value>=0), PRIMARY KEY(report,area));
        CREATE VIEW timeline AS
          SELECT report, cutoff, metric, scope, area, value,
            lag(value) OVER (PARTITION BY metric,scope,area,period_start ORDER BY cutoff)
              AS previous_value
          FROM reports JOIN observations USING(report);
    """)
    coverage = {}
    for r in rows(folder, 'reports.csv'):
        key = r['report']
        flood = key.startswith('NDMA')
        national = key == 'WHO414N'
        coverage[key] = REGIONS if flood else ({'Pakistan'} if national else WHO)
        require(r['metric'] == ('affected_people' if flood else 'confirmed_cases')
                and r['scope'] == ('national' if national else 'regions'), 'scope or unit')
        require(r['cutoff'] == '2022-09-' + EXPECTED[key], 'cutoff')
        require(r['issued'] == (r['cutoff'] if flood else '2022-10-13'), 'issue date')
        require(r['period_start'] == ('' if flood else '2022-01-01'), 'period')
        require(date.fromisoformat(r['cutoff']) <= date.fromisoformat(r['issued']), 'dates')
        require(r['url'].startswith('https://'), 'source')
        db.execute("""INSERT INTO reports VALUES
            (:report,:issued,:cutoff,:period_start,:metric,:scope,:control,:url)""", r)
    require(coverage.keys() == EXPECTED.keys(), 'missing report')

    def add(key, area, value):
        require(value and value.isdecimal(), f'{key} {area} missing or invalid count')
        db.execute('INSERT INTO observations VALUES (?,?,?)', (key, area, int(value)))

    for r in rows(folder, 'source_check.csv'):
        add('NDMA089', r['ndma_area'], r['affected_people'])
        if r['who_area']:
            add('WHO414R', r['who_area'], r['confirmed_cases'])
        else:
            require(r['confirmed_cases'] == '', 'unassigned WHO value')
    for r in rows(folder, 'additional.csv'):
        add(r['report'], r['area'], r['value'])

    for key, expected in coverage.items():
        actual = dict(db.execute('SELECT area,value FROM observations WHERE report=?', (key,)))
        require(actual.keys() == expected, key + ' incomplete geography')
        total, = db.execute('SELECT control FROM reports WHERE report=?', (key,)).fetchone()
        require(sum(actual.values()) == total, key + ' total mismatch')
    return db


def export(db, path):
    result = db.execute("""SELECT *, CASE
        WHEN previous_value IS NULL THEN 'first'
        WHEN metric='confirmed_cases' AND value<previous_value THEN 'review_decrease'
        WHEN value=previous_value THEN 'unchanged'
        ELSE 'changed' END AS status FROM timeline ORDER BY cutoff,area""")
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow([field[0] for field in result.description])
        writer.writerows(result)


if __name__ == '__main__':
    database = build()
    export(database, ROOT / 'snapshots.csv')
    database.close()
