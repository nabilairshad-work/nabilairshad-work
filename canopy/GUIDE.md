# Your first environmental machine learning experiment

Start with the results. You can do the first three steps without installing Python.

1. **Identify the label.** Each cell has a recorded cover type. The model learns from examples with known labels. This is supervised learning. A random forest combines predictions from many decision trees.
2. **Check the baseline.** Open [scores.csv](scores.csv). For Neota the majority guess gets 30.1% right. Elevation alone reaches 59.7%. How much more does the full model add? Subtract the two model accuracies and multiply by 100. You should get about 2.8 percentage points.
3. **Find a blind spot.** In [recall.csv](recall.csv) find Cache la Poudre, Terrain, cover ID 4. Compare training_cells with test_cells. What local evidence would you collect before trying again? A useful answer includes labelled cottonwood/willow observations and a separate area for independent testing.
4. **Try your own change.** Copy the folder and follow the setup in the README. In study.py change the feature line to `features = np.column_stack([data[:, 0], data[:, 2]])`. This keeps elevation and slope. Run the copy. Compare each new Terrain row with the original. Leave the seeds unchanged so the samples stay the same.
5. **Write a short interpretation.** Which area gained accuracy? Did mean recall move in the same direction? Give one reason to be cautious. This is exploratory model comparison. After repeated experiments a fresh test region would be needed for independent validation.

## Cover IDs

1. Spruce/fir
2. Lodgepole pine
3. Ponderosa pine
4. Cottonwood/willow
5. Aspen
6. Douglas-fir
7. Krummholz

## Connect this to the Pakistan atlas

The atlas concerns suitable habitat for individual species. This classifier predicts a cover category per cell. Before modelling in Pakistan, decide which question you want to answer, check georeferencing quality and sampling effort, and reserve independent geographic areas for testing. Do not apply the Colorado model directly.
