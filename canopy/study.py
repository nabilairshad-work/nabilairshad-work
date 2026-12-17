"""Compare forest classifiers on identical held-out wilderness areas."""
import csv
import gzip
import hashlib
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import recall_score

URL = "https://archive.ics.uci.edu/static/public/31/covertype.zip"
SHA = "89a975c2457cd48e824238ae43c5a3cb762e42c4b4078d9b44a4514055105f6d"
AREAS = ["Rawah", "Neota", "Comanche Peak", "Cache la Poudre"]
OUT = Path(__file__).resolve().parent


def read_data():
    raw = Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(URL, timeout=120).read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Source changed. Inspect the UCI archive before proceeding.")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        data = np.loadtxt(io.BytesIO(gzip.decompress(archive.read("covtype.data.gz"))),
                          delimiter=",", dtype=np.int32)
    assert data.shape == (581012, 55)
    flags = data[:, 10:14]
    assert np.all((flags == 0) | (flags == 1)) and np.all(flags.sum(axis=1) == 1)
    assert set(data[:, -1]) == set(range(1, 8))
    # Circular encoding keeps north-facing slopes at 359 and 1 degrees close.
    angle = np.deg2rad(data[:, 1])
    features = np.column_stack([data[:, 0], np.sin(angle), np.cos(angle), data[:, 2:5]])
    return features, flags.argmax(axis=1), data[:, -1]


def study():
    x, groups, y = read_data()
    rows, detail = [], []
    for i, area in enumerate(AREAS):
        test = np.flatnonzero(groups == i)
        train = np.random.default_rng(42+i).choice(np.flatnonzero(groups != i), 40000, replace=False)
        assert not np.intersect1d(train, test).size
        assert set(groups[train]) == set(range(4)) - {i}
        labels = np.unique(y[test])
        for name, width in [('Majority', 0), ('Elevation', 1), ('Terrain', x.shape[1])]:
            if width:
                model = RandomForestClassifier(n_estimators=60, min_samples_leaf=5,
                                               random_state=42, n_jobs=2)
                model.fit(x[train, :width], y[train])
                pred = model.predict(x[test, :width])
            else:
                pred = np.full(len(test), np.bincount(y[train]).argmax())
            recalls = recall_score(y[test], pred, labels=labels, average=None)
            rows.append([area, name, len(test), round(np.mean(pred == y[test]), 5),
                         round(recalls.mean(), 5)])
            for label, score in zip(labels, recalls):
                detail.append([area, name, label, sum_count(y[train], label),
                               sum_count(y[test], label), round(score, 5)])
    assert sum(row[2] for row in rows[::3]) == len(y)
    for file, header, records in [
        ('scores.csv', 'area,model,test_cells,accuracy,mean_recall', rows),
        ('recall.csv', 'area,model,cover_id,training_cells,test_cells,recall', detail)]:
        with (OUT / file).open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header.split(','))
            writer.writerows(records)


def sum_count(values, label):
    return int(np.count_nonzero(values == label))


if __name__ == '__main__':
    study()
