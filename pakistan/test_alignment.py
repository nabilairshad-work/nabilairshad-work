import tempfile
import unittest
from pathlib import Path
from alignment import ROOT, analyse, build, export, rows


class AlignmentTests(unittest.TestCase):
    def setUp(self):
        self.db = build()
        self.addCleanup(self.db.close)
        analyse(self.db)

    def result(self, days, geography='crosswalk', clock='cutoff'):
        return self.db.execute("""SELECT candidate_pairs, retained_areas, chosen_report,
            affected_people, confirmed_cases FROM sensitivity
            WHERE max_days=? AND geography=? AND clock=?""", (days, geography, clock)).fetchone()

    def test_inclusive_thresholds(self):
        for days, count in [(0, 0), (5, 0), (6, 3), (11, 3), (12, 6), (14, 6), (15, 9)]:
            with self.subTest(days=days):
                self.assertEqual(self.result(days)[0], count)
        self.assertEqual(self.result(5), (0, 0, None, None, None))

    def test_repeated_reports(self):
        for days in (6, 7, 12, 15, 36):
            self.assertEqual(self.result(days)[1:], (3, 'NDMA095', 28096876, 15522))

    def test_geography(self):
        self.assertEqual(self.result(7, 'literal'), (2, 2, 'NDMA095', 23746386, 10016))
        self.assertEqual(set(self.db.execute('SELECT DISTINCT area,dengue_report FROM eligible')),
                         {(a, 'WHO414R') for a in ('KP', 'Balochistan', 'Sindh')})

    def test_clock(self):
        self.assertEqual(self.result(26, clock='issue')[1], 0)
        self.assertEqual(self.result(27, clock='issue')[1], 3)

    def test_original_pair(self):
        original = {(r['area'], int(r['affected']), int(r['cases'])) for r in rows(ROOT, 'comparison.csv')}
        self.assertEqual(set(self.db.execute("""SELECT area, affected_people, confirmed_cases
            FROM candidates WHERE decision='keep' AND flood_report='NDMA089' AND cutoff_days=12""")), original)

    def test_future_report_excluded(self):
        self.db.execute("UPDATE reports SET cutoff='2022-09-23' WHERE report='NDMA095'")
        self.assertEqual(self.result(7)[1], 0)
        self.assertEqual(self.result(12)[2], 'NDMA089')

    def test_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            export(self.db, Path(tmp))
            for file in ('sensitivity.csv', 'candidates.csv'):
                self.assertEqual(rows(ROOT, file), rows(Path(tmp), file))
        self.assertEqual(len(rows(ROOT, 'sensitivity.csv')), 56)
