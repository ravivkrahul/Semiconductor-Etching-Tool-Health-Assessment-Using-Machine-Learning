"""Figure 2 - why per-etcher normalisation (4 of the 164 features): raw baseline values differ between etchers;
after z = (x - mean_e) / std_e with the 25 baseline runs of each etcher, the three etchers overlap."""
from _style import *
import os
import numpy as np, pandas as pd

b = pd.read_csv(os.path.join(FEATS, 'baseline_features.csv'))
nm = pd.read_csv(os.path.join(MODEL, 'normalisation.csv'), index_col=0)
feats = ['Pressure mean step4', 'TCP_Load mean step4', 'RF_Tuner mean step5', 'Endpt_A mean step5']
f, ax = plt.subplots(2, len(feats), figsize=(14, 5.6))
rng = np.random.default_rng(0)
for j, ft in enumerate(feats):
    for e in (1, 2, 3):
        v = b[b.etcher == e][ft].to_numpy()
        z = (v - nm.loc[ft, f'etcher{e}_mean']) / nm.loc[ft, f'etcher{e}_std']        # per-etcher z-score
        x = e + rng.uniform(-0.15, 0.15, len(v))
        ax[0, j].scatter(x, v, s=16, color=ETCH[e]); ax[1, j].scatter(x, z, s=16, color=ETCH[e])
    ax[0, j].set_title(ft, fontsize=11, fontweight='bold', loc='left')
    for i in (0, 1): ax[i, j].set_xticks([1, 2, 3]); ax[i, j].set_xticklabels(['E1', 'E2', 'E3'])
ax[0, 0].set_ylabel('raw value'); ax[1, 0].set_ylabel('per-etcher z-score')
f.tight_layout(); save(f, 'fig02_etcher_normalisation.png')
