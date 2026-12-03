"""Figure 3 - what the health index adds up: squared reconstruction error of each feature for one
typical healthy test wafer and the faulty test wafer with the lowest HI (test run 12); the 12 largest terms are shown."""
from _style import *
import os
import numpy as np, pandas as pd
import model as M

mod = M.load_model()
tf = pd.read_csv(os.path.join(FEATS, 'test_features.csv')); pr = pd.read_csv(os.path.join(TEST, 'test_predictions.csv'))
h = pr[pr.label == 0].sort_values('health_index').iloc[len(pr[pr.label == 0]) // 2]     # median healthy wafer
fz = pr[pr.label == 1].sort_values('health_index').iloc[0]                             # faulty wafer with the lowest HI
f, ax = plt.subplots(1, 2, figsize=(14, 5), sharex=True)
for a, r, col in zip(ax, (h, fz), (GREEN, RED)):
    e = int(r.etcher); X = tf[(tf.etcher == e) & (tf.etcher_run == r.run)][mod['names']].to_numpy()
    Z = M.normalise_saved(mod, X, e)
    Zh = ((Z - mod['mean']) @ mod['P'].T) @ mod['P'] + mod['mean']
    err = pd.Series(((Z - Zh) ** 2)[0], index=mod['names']).sort_values()[-12:]
    a.barh(err.index, err.values, color=col); a.grid(axis='y', visible=False); a.tick_params(axis='y', labelsize=9.5)
    lab = 'actual healthy' if r.label == 0 else 'actual faulty'
    a.set_title(f'Test run {int(r.test_run)} ({lab}): HI = {r.health_index:.1f}', loc='left', fontweight='bold')
    a.set_xlabel('squared reconstruction error of the feature')
f.tight_layout(); save(f, 'fig03_reconstruction_error.png')
