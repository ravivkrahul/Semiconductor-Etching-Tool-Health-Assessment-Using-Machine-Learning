# Data

## raw_mat/ – original files (do not edit)
| File | Contents |
|---|---|
| `Training_DataSet/Baseline{e}DataSet.mat` | struct `Baseline{e}Run`: 25 healthy runs of etcher e; `VarName` = column names |
| `Testing_DataSet/TestCase{e}DataSet.mat` | struct `TestCase{e}Run`: test runs of etcher e (18 / 15 / 15) |
| `GroundTruth/Grouth_Truth_Etcher.xls` | sheets Baseline1–3, Test1–3: file name, health label (0/1), fault name |

Each run's `Data` matrix has columns `Time, Step_Number` and 19 sensors, about one sample per second, steps 4 and 5.

## csv/ – made by `scripts/01_convert_mat_to_csv.py`
See `csv/README.md`.
