"""All changed inputs in these tests are temporary synthetic error cases."""
import csv
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from snapshots import ROOT, build, export, rows


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        for file in ('reports.csv', 'source_check.csv', 'additional.csv'):
            shutil.copy(ROOT / file, self.folder)

    def corrupt(self, before, after):
        path = self.folder / 'additional.csv'
        path.write_text(path.read_text().replace(before, after))
        with self.assertRaises((ValueError, sqlite3.IntegrityError)):
            build(self.folder)

    def test_duplicate(self):
        self.corrupt('WHO414N,Pakistan,25932', 'WHO414N,Pakistan,25932\nWHO414N,Pakistan,25932')

    def test_missing_area(self):
        self.corrupt('NDMA086,GB,51500\n', '')

    def test_blank(self):
        self.corrupt('NDMA095,GB,51500', 'NDMA095,GB,')

    def test_total(self):
        self.corrupt('25932', '25933')

    def test_scope_and_repeat(self):
        db = build(self.folder)
        self.addCleanup(db.close)
        export(db, self.folder / 'out.csv')
        out = rows(self.folder, 'out.csv')
        self.assertEqual(len(out), 23)
        self.assertEqual(sum(r['status']=='unchanged' for r in out), 12)
        self.assertEqual([r['previous_value'] for r in out if r['metric']=='confirmed_cases'], ['']*5)
        self.assertEqual(out, rows(ROOT, 'snapshots.csv'))

    def test_synthetic_cumulative_revision(self):
        db = build(self.folder)
        self.addCleanup(db.close)
        db.execute("""INSERT INTO reports SELECT 'test','2022-09-28','2022-09-28',
            period_start,metric,scope,1,url FROM reports WHERE report='WHO414N'""")
        db.execute("INSERT INTO observations VALUES ('test','Pakistan',1)")
        export(db, self.folder / 'test.csv')
        self.assertEqual(rows(self.folder,'test.csv')[-1]['status'], 'review_decrease')
