# Canopy | Can a forest classifier travel?

**Environmental machine learning · Northern Colorado · Spatial validation**

Would a model trained in three wilderness areas recognise forest cover in a fourth? This question connects GIS mapping to a practical decision about field surveys. Which cover types could a model overlook when applied in a new landscape?

**The clearest failure was cottonwood/willow.** All 2,747 labelled cells occurred in Cache la Poudre. When that area was held out, neither trained forest could predict this class. For a new survey, check whether local cover types are represented in training data before relying on model output.

[Beginner walkthrough](GUIDE.md) · [Python analysis](study.py) · [Area scores](scores.csv) · [Class recall](recall.csv)

## What changes when we add terrain features?

Accuracy is the percentage of correctly classified cells. Each row is a separate test, with that entire area excluded from training.

| Test area | Majority guess | Elevation only | Full terrain | Change from elevation |
|---|---:|---:|---:|---:|
| Rawah | 56.1% | 70.1% | 69.0% | −1.0 pp |
| Neota | 30.1% | 59.7% | 62.5% | +2.8 pp |
| Comanche Peak | 49.4% | 61.2% | 62.3% | +1.1 pp |
| Cache la Poudre | 8.2% | 56.5% | 42.2% | −14.3 pp |

Differences are in percentage points, computed before display rounding. Adding features improved accuracy in two areas. The largest decline occurred in Cache la Poudre. Missing cottonwood/willow examples affected both models and cannot by themselves explain that difference.

In Rawah, the terrain model recognised only 0.13% of aspen cells despite 69% overall accuracy. The choice of metric matters if the survey prioritises uncommon habitats.

## Study design

- Each observation is a 30 × 30 m cell. The target is one of seven recorded forest cover types. This is classification of historical observations, not a forecast.
- Each fold draws 40,000 cells without replacement from the other three areas, with a fixed seed. All three methods use the same split. Each of the 581,012 cells is tested once per method.
- The baseline always predicts the most common training class. Both random forests use 60 trees and at least five training cells per leaf. The larger model adds slope, aspect encoded as sine and cosine, and horizontal and vertical distance to water. Area identifiers are used only for splitting.
- Mean recall averages the fraction correctly identified for each class present in the test area, including classes absent from training. The class mix varies by area. Compare methods within rows.
- Four areas and one training sample per fold limit generalisation. Nearby cells can be correlated. The dataset lacks coordinates for testing distance buffers. Results do not establish causal drivers or suitability for Pakistan.

## Reproduce

Use Python 3.12 in a fresh environment. From this folder run

```sh
python -m pip install -r requirements.txt
python study.py
```

The script verifies the archive checksum and regenerates both CSVs. For offline use after installing dependencies, download the [UCI archive](https://archive.ics.uci.edu/static/public/31/covertype.zip) and run `python study.py /path/to/covertype.zip`.

**Source** · Blackard, J. (1998). [Covertype](https://doi.org/10.24432/C50K5N). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The tables are derived results. Original data are downloaded separately.

**Project credit** · A learning project for Nabila Irshad’s environmental science portfolio. ChatGPT designed and ran the initial analysis and prepared the code and documentation.
