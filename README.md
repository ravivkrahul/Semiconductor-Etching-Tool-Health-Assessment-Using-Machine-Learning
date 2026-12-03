# Semiconductor Etching Tool Health Assessment Using Machine Learning

LAM 9600 etcher tool health assessment (PCA health index with a leave-one-out threshold).

ENME691 Final Project 1. Complete, reproducible package: raw `.mat` data, conversion, training,
testing, every figure (one script each) and the stored PCA model as CSV.

## Method in one paragraph
For every wafer run, 17 sensors (2 near-zero sensors dropped) are summarised in etch steps 4 and 5 by
5 statistics (mean, std, max, range, slope) → 170 features, 164 after removing features that are constant in a baseline.
Each etcher is z-scored with the mean and std of its own 25 healthy baseline runs (z = 0 for a feature with zero std;
no std floor). One PCA is fitted on all 75 normalised baseline runs and keeps 90 % of the variance (41 components).
The **health index (HI)** of a run is the squared error between the run and its rebuild from those components.
The threshold is the **maximum of the leave-one-out health indices** of the 75 baseline runs: **168.8**
(baseline run 26). A test wafer with HI above it is predicted faulty.

## Result on the 48 test wafers (27 healthy, 21 faulty)
| Accuracy | Precision | Recall | F1 | Wrong |
|---|---|---|---|---|
| 1.000 | 1.000 | 1.000 | 1.000 | none – highest healthy 162.6 < threshold 168.8 < lowest faulty 173.9 |

## Folder structure
```
Semiconductor-Etching-Tool-Health-Assessment-Using-Machine-Learning/
├── run_all.py                 runs everything below in order
├── requirements.txt
├── data/
│   ├── raw_mat/               original data (kept unchanged)
│   │   ├── Training_DataSet/  Baseline{1,2,3}DataSet.mat   – 25 healthy runs per etcher
│   │   ├── Testing_DataSet/   TestCase{1,2,3}DataSet.mat   – 18 / 15 / 15 test runs
│   │   └── GroundTruth/       Grouth_Truth_Etcher.xls      – test labels (sheets Test1–Test3)
│   └── csv/                   CSV version made by scripts/01 (see data/csv/README.md)
├── src/                       library code
│   ├── config.py              every setting (sensors dropped, statistics, 90 %)
│   ├── data.py                loads the CSV dataset
│   ├── features.py            per-step statistics, constant-feature removal
│   └── model.py               z-score, PCA, health index, leave-one-out, threshold, save/load as CSV
├── scripts/                   the pipeline, run in number order
│   ├── 01_convert_mat_to_csv.py
│   ├── 02_sensor_screening.py
│   ├── 03_extract_features.py
│   ├── 04_train.py            training (see docs/TRAINING.md)
│   ├── 05_test.py             testing with the saved model only
│   └── 06_hi_examples.py      Excel workbook: full HI calculation of two baseline runs (live formulas)
├── figures/                   one script per figure  →  figures/png/  (see figures/README.md)
├── results/
│   ├── features/              sensor std table, feature matrices, dropped features
│   ├── model/                 trained model: normalisation, PCA mean / components / eigenvalues, threshold.json, HI_examples.xlsx
│   └── test/                  test predictions, metrics, confusion matrix
└── docs/TRAINING.md           step-by-step explanation of the training, with equations
```

## How to run
```
git clone https://github.com/ravivkrahul/Semiconductor-Etching-Tool-Health-Assessment-Using-Machine-Learning.git
cd Semiconductor-Etching-Tool-Health-Assessment-Using-Machine-Learning
pip install -r requirements.txt
python run_all.py
```
or step by step: `python scripts/01_convert_mat_to_csv.py`, then 02 … 06, then any `figures/fig*.py`.
Scripts can be started from any folder. A full run takes about two minutes
(most of it the leave-one-out PCA fits: training, the HI examples and the three versions in figure 4).

## Rules kept
* Only the 75 healthy baseline runs are used for training and for the threshold.
* The ground truth is read only in `scripts/05_test.py` and the figures that colour wafers by label.
* `scripts/05_test.py` scores the test runs from the CSV model files only (no refitting).

## References
* Wise et al. (1999), *J. Chemometrics* 13, 379–396 – PCA and the Q statistic on this LAM 9600 data.
* Jackson & Mudholkar (1979), *Technometrics* 21(3), 341–349 – the Q statistic (our health index).
* Jolliffe (2002), *Principal Component Analysis*, 2nd ed., Springer.
