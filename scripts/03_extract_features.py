"""Step 3 - feature extraction.

17 sensors x 5 statistics (mean, std, max, range, slope) x 2 steps = 170 features per run.
Features that are constant (std <= 1e-9) in the baseline of any etcher are dropped -> 164.
Output: results/features/baseline_features.csv, test_features.csv, dropped_constant_features.csv
"""
import _path, os
import numpy as np, pandas as pd
from config import FEATS, ETCHERS
from data import load
from features import build

D, SEN = load()
F = build(D, SEN)
info_b = [(e, r + 1) for e in ETCHERS for r in range(len(F['train'][e]))]
info_t = [(e, r + 1) for e in ETCHERS for r in range(len(F['test'][e]))]
b = pd.DataFrame(np.vstack([F['train'][e] for e in ETCHERS]), columns=F['names'])
b.insert(0, 'etcher_run', [i[1] for i in info_b]); b.insert(0, 'etcher', [i[0] for i in info_b])
b.to_csv(os.path.join(FEATS, 'baseline_features.csv'), index=False)
t = pd.DataFrame(np.vstack([F['test'][e] for e in ETCHERS]), columns=F['names'])
t.insert(0, 'etcher_run', [i[1] for i in info_t]); t.insert(0, 'etcher', [i[0] for i in info_t])
t.to_csv(os.path.join(FEATS, 'test_features.csv'), index=False)
pd.DataFrame({'feature': F['dropped'], 'reason': 'std <= 1e-9 in at least one etcher baseline'}
             ).to_csv(os.path.join(FEATS, 'dropped_constant_features.csv'), index=False)
print(f"{len(F['sensors'])} sensors -> {len(F['all_names'])} features -> {len(F['names'])} after dropping {len(F['dropped'])} constant")
