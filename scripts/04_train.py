"""Step 4 - training (only the 75 healthy baseline runs are used; no labels).

 1. Per-etcher z-score: each feature is centred and scaled with the mean and std of the
    25 baseline runs of the same etcher (etchers differ in level and spread); z = 0 where the std is 0.
 2. PCA on the 75 normalised runs together: eigen-decomposition of the covariance matrix,
    keep the leading components that explain 90 % of the variance.
 3. Health index (HI) of a run = squared error between the run and its rebuild from those components.
 4. Leave-one-out: each baseline run is scored by a model that never saw it
    (etcher statistics and PCA refitted on the other 74 runs) -> 75 fresh health indices.
 5. Threshold = maximum of the 75 leave-one-out health indices (the worst healthy run).
Output: results/model/*.csv (normalisation, PCA mean, PCA components, eigenvalues, ),
        results/model/threshold.json, results/model/baseline_loo_health_index.csv, results/model/training_log.txt
"""
import _path, os
import numpy as np, pandas as pd
from config import MODEL, ETCHERS, PCA_VARIANCE
from data import load
from features import build
import model as M

D, SEN = load()
F = build(D, SEN)
m = M.fit(F['train'])
loo, ks = M.loo_health_index(F['train'])
thr = M.threshold(loo)
M.save(m, F['names'], thr)
nb = len(loo)
pd.DataFrame({'baseline_run': range(1, nb + 1), 'etcher': np.repeat(ETCHERS, [len(F['train'][e]) for e in ETCHERS]),
              'etcher_run': np.concatenate([np.arange(1, len(F['train'][e]) + 1) for e in ETCHERS]),
              'health_index': loo, 'components_in_loo_model': ks}).to_csv(os.path.join(MODEL, 'baseline_loo_health_index.csv'), index=False)
p = m['pca']
log = [f"baseline runs            : {nb} ({', '.join(str(len(F['train'][e])) for e in ETCHERS)} per etcher)",
       f"features                 : {len(F['names'])}",
       f"PCA components (>= {PCA_VARIANCE:.0%}): {p.n_components_}  (cumulative share {p.explained_variance_ratio_.sum():.3f})",
       f"leave-one-out fits       : {nb}, components per fit {ks.min()}-{ks.max()}",
       f"baseline HI              : mean {thr['mean']:.1f}, median {thr['median']:.1f}, max {loo.max():.1f}, runs above 200: {(loo > 200).sum()}",
       f"threshold                : maximum = {thr['threshold']:.1f} (baseline run {thr['baseline_run_of_max']})"]
open(os.path.join(MODEL, 'training_log.txt'), 'w').write('\n'.join(log) + '\n')
print('\n'.join(log))
