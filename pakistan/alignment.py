"""Rebuild sensitivity tables from the checked September inputs."""
import csv
from itertools import product
from snapshots import ROOT, build, rows, require

WINDOWS = (0, 5, 6, 7, 11, 12, 14, 15, 21, 26, 27, 30, 33, 36)


def analyse(db):
    mapping = rows(ROOT, 'source_check.csv')
    expected = {'AJ&K': ('', 'no_who_row'), 'GB': ('', 'no_who_row'),
                'Sindh': ('Sindh', 'keep'), 'Balochistan': ('Balochistan', 'keep'),
                'KP': ('Khyber Pakhtunkhwa', 'keep'),
                'Punjab': ('Punjab including Islamabad', 'scope_mismatch')}
    require({r['ndma_area']: (r['who_area'], r['decision']) for r in mapping} == expected,
            'Review any change in geographic scope before running the sensitivity analysis')
    db.execute('CREATE TEMP TABLE mapping(ndma_area TEXT PRIMARY KEY, who_area TEXT, decision TEXT)')
    db.executemany('INSERT INTO mapping VALUES(:ndma_area,:who_area,:decision)', mapping)
    db.execute('CREATE TEMP TABLE scenarios(clock TEXT, geography TEXT, max_days INTEGER)')
    db.executemany('INSERT INTO scenarios VALUES(?,?,?)',
                   product(('cutoff', 'issue'), ('crosswalk', 'literal'), WINDOWS))
    db.executescript((ROOT / 'alignment.sql').read_text(encoding='utf-8'))
    require(db.execute('SELECT count(*) FROM candidates').fetchone()[0] == 12,
            'Expected three NDMA reports and four WHO regional labels')


def export(db, folder):
    for name, order in [('candidates', 'flood_date,area'), ('sensitivity', 'clock,geography,max_days')]:
        result = db.execute(f'SELECT * FROM {name} ORDER BY {order}')
        with (folder / (name + '.csv')).open('w', encoding='utf-8', newline='') as stream:
            out = csv.writer(stream, lineterminator='\n')
            out.writerow([field[0] for field in result.description])
            out.writerows(result)


if __name__ == '__main__':
    database = build()
    analyse(database)
    export(database, ROOT)
    database.close()
