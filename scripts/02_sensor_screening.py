"""Step 2 - data cleaning: time-domain standard deviation of every sensor in the baseline runs.

Sensors whose readings barely move (std far below 1) carry no process information; their tiny
quantisation steps would look like huge deviations after z-scoring. The two reflected-power sensors
(RF_Btm_Rfl_Pwr, TCP_Rfl_Pwr) are dropped (config.FLAT_SENSORS).
Output: results/features/sensor_std.csv
"""
import _path, os
import numpy as np, pandas as pd
from config import FEATS, ETCHERS, FLAT_SENSORS
from data import load

D, SEN = load()
rows = []
for j, s in enumerate(SEN):
    r = {'sensor': s}
    for e in ETCHERS:
        X = np.concatenate([run[np.isin(run[:, 1], (4, 5)), 2 + j] for run in D[e]['train']])
        r[f'std_etcher{e}'] = X.std(); r[f'mean_etcher{e}'] = X.mean(); r[f'share_zero_etcher{e}'] = (X == 0).mean()
    r['dropped'] = s in FLAT_SENSORS
    rows.append(r)
t = pd.DataFrame(rows)
t = t.assign(std_avg=t[[f'std_etcher{e}' for e in ETCHERS]].mean(1))
t.sort_values('std_avg').to_csv(os.path.join(FEATS, 'sensor_std.csv'), index=False)
# samples per step in the training (baseline) runs
ss = pd.DataFrame([dict(etcher=e, run=r + 1, step4=int((run[:, 1] == 4).sum()), step5=int((run[:, 1] == 5).sum()))
                   for e in ETCHERS for r, run in enumerate(D[e]['train'])])
ss.to_csv(os.path.join(FEATS, 'samples_per_step_baseline.csv'), index=False)
print(f"samples per step (baseline): step 4 mean {ss.step4.mean():.1f} ({ss.step4.min()}-{ss.step4.max()}), step 5 mean {ss.step5.mean():.1f} ({ss.step5.min()}-{ss.step5.max()})")
print(t.sort_values('std_avg')[['sensor', 'std_avg', 'share_zero_etcher1', 'dropped']].head(6).to_string(index=False))
