# Pipeline scripts – run in number order (or use ../run_all.py)

| Script | Input | Output |
|---|---|---|
| `01_convert_mat_to_csv.py` | data/raw_mat/*.mat, GroundTruth .xls | data/csv/*.csv |
| `02_sensor_screening.py` | data/csv | results/features/sensor_std.csv, samples_per_step_baseline.csv |
| `03_extract_features.py` | data/csv | results/features/{baseline,test}_features.csv, dropped_constant_features.csv |
| `04_train.py` | baseline runs only | results/model/* (normalisation, PCA, leave-one-out HI, threshold) |
| `05_test.py` | results/model/*, test features, labels | results/test/* (predictions, metrics, confusion matrix) |


`_path.py` only adds `../src` to the import path. All settings are in `../src/config.py`.
