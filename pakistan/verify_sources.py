"""Offline regression check against the manually reviewed September 2022 reports."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(folder=HERE):
    def keyed(file, field='area'):
        with (folder / file).open(encoding='utf-8', newline='') as stream:
            rows = list(csv.DictReader(stream))
        index = {row[field]: row for row in rows}
        require(len(index) == len(rows) and all(index), f'{file}: duplicate or blank key')
        return index

    reference = keyed('source_check.csv', 'ndma_area')
    require(set(reference) == {'AJ&K', 'GB', 'Punjab', 'Sindh', 'KP', 'Balochistan'}, 'NDMA coverage')
    require(sum(int(r['affected_people']) for r in reference.values()) == 33046329, 'NDMA total')
    matched = {k: v for k, v in reference.items() if v['who_area']}
    require(set(reference) - set(matched) == {'GB', 'AJ&K'}, 'unmatched regions')
    for key in set(reference) - set(matched):
        row = reference[key]
        require(row['confirmed_cases'] == '' and row['decision'] == 'no_who_row', key)
    require(sum(int(r['confirmed_cases']) for r in matched.values()) == 21777, 'WHO subtotal')
    flood = keyed('flood.csv')
    dengue = keyed('dengue.csv')
    audit = keyed('audit.csv')
    kept = keyed('comparison.csv')
    require(flood.keys() == matched.keys() == audit.keys(), 'flood or audit coverage')
    require(len(dengue) == 4 and set(dengue) == {r['who_area'] for r in matched.values()}, 'WHO coverage')
    require(set(kept) == {'Sindh', 'KP', 'Balochistan'}, 'ranking coverage')
    for area, ref in matched.items():
        name = ref['who_area']
        f, d = flood[area], dengue[name]
        require(f['as_of'] == '2022-09-10' and d['as_of'] == '2022-09-22', area + ' reporting dates')
        require(f['affected'] == ref['affected_people'] and d['cases'] == ref['confirmed_cases'],
                area + ' source counts')
        require(ref['decision'] == ('keep' if area in kept else 'scope_mismatch'), area + ' scope')
        expected = dict(area=area, who_area=name, flood_date=f['as_of'], dengue_date=d['as_of'],
                        gap_days='12', affected=f['affected'], cases=d['cases'], comparable=str(int(area in kept)))
        require(audit[area] == expected, area + ' crosswalk')
        if area in kept:
            for column, rank in [('affected', 'flood_rank'), ('cases', 'dengue_rank')]:
                expected[rank] = str(1 + sum(int(audit[k][column]) > int(expected[column]) for k in kept))
            require(kept[area] == expected, area + ' ranking')
    print('NDMA 33,046,329 | WHO 21,777 | 4 paired rows | 3 eligible for ranking')


if __name__ == '__main__':
    verify()
