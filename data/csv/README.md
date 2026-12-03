# CSV dataset (generated from ../raw_mat by scripts/01_convert_mat_to_csv.py)

| File | Contents |
|---|---|
| `etch_all_runs.csv` | every sample of every run: `set, etcher, run, Time, Step_Number, <19 sensors>, t_rel` |
| `train_etcher{1,2,3}.csv` | 25 healthy baseline runs per etcher (training) |
| `test_etcher{1,2,3}.csv` | 18 / 15 / 15 test runs per etcher |
| `test_labels.csv` | ground truth: `etcher, run, label (0 healthy, 1 faulty), fault_name, file_name` |

`t_rel` = seconds since the run started. Sensor names follow the original files
(`BCI3_Flow` = BCl₃ flow, `CI2_Flow` = Cl₂ flow). Use `test_labels.csv` only to score results.
