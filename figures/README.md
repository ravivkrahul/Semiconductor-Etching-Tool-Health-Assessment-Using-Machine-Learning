# Figures – one script per figure of the final presentation (output in png/)

Run any script on its own (after scripts 01–06) or all of them with `run_all.py`. Shared style: `_style.py`.
Numbered as in the presentation.

| Script | Output | Shows |
|---|---|---|
| `fig01_sensor_std.py` | png/fig01_sensor_std.png | time-domain std of each sensor in the baseline; the 2 dropped sensors in red |
| `fig02_etcher_normalisation.py` | png/fig02_etcher_normalisation.png | 4 of the 164 features per etcher: raw vs per-etcher z-score |
| `fig03_reconstruction_error.py` | png/fig03_reconstruction_error.png | largest squared-error terms of HI: a typical healthy wafer and test run 12 |
| `fig04_baseline_outliers.py` | png/fig04_baseline_outliers.png | baseline HI: (a) 6 statistics + std floor, (b) 5 + floor, (c) final (plain std) |
| `fig05_test_predictions.py` | png/fig05_test_predictions.png | test HI of the 48 wafers (linear 0–300) with the threshold |
