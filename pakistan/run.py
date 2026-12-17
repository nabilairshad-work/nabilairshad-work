"""Run from any directory with Python 3.9+ and SQLite 3.25+."""
import csv, sqlite3, os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
db=sqlite3.connect(':memory:')
for table,metric in [('flood','affected'),('dengue','cases')]:
    db.execute(f'CREATE TABLE {table}(area TEXT PRIMARY KEY, as_of TEXT NOT NULL, {metric} INTEGER NOT NULL CHECK({metric}>=0))')
    with open(table+'.csv',newline='') as f:
        rows=csv.DictReader(f)
        for row in rows:
            db.execute(f'INSERT INTO {table} VALUES (?,?,?)',(row['area'],row['as_of'],int(row[metric])))
    assert db.execute(f'SELECT count(*) FROM {table}').fetchone()==(4,)
db.executescript(Path('compare.sql').read_text())
assert db.execute('SELECT count(*),sum(cases) FROM audit WHERE gap_days=12').fetchone()==(4,21777)
assert db.execute('SELECT count(*) FROM comparison').fetchone()==(3,)
for view in ['audit','comparison']:
    result=db.execute(f'SELECT * FROM {view} ORDER BY affected DESC')
    with open(view+'.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow([col[0] for col in result.description])
        out.writerows(result)
for tolerance in (7,14):
    n=db.execute('SELECT count(*) FROM comparison WHERE abs(gap_days)<=?',(tolerance,)).fetchone()[0]
    print(f'{tolerance} days: {n} comparable pairs')
