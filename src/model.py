"""Health-index model: per-etcher z-score -> PCA (90 % variance) -> squared reconstruction error.

z = (x - mu_e) / sigma_e   (mean and std of the baseline runs of the same etcher; z = 0 where sigma_e = 0)
HI(z) = || z - z_hat ||^2,  z_hat = (z - m) P P^T + m,  P = retained principal directions (164 x 41).
Threshold = maximum of the leave-one-out health indices of the 75 baseline runs.
"""
import os, json
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from config import ETCHERS, PCA_VARIANCE, MODEL


def zscore(X, ref, floor=None):
    """Standardise X with the mean and std of the reference runs of the same etcher.
    floor=None (used by the pipeline): plain std, and z = 0 for a feature whose std is 0.
    floor=array: old variant, divisor = max(std, floor) (kept only to reproduce the comparison figure)."""
    mu, sd = ref.mean(0), ref.std(0)
    if floor is not None:
        return (X - mu) / np.maximum(sd, floor)
    with np.errstate(divide='ignore', invalid='ignore'):
        z = (X - mu) / np.where(sd > 0, sd, np.nan)
    return np.nan_to_num(z, nan=0.0)


def std_floor(train, share=0.10):
    """Old variant only: 10 % of the median per-etcher std of each feature."""
    return share * np.median([train[e].std(0) for e in ETCHERS], 0)


def health_index(pca, Z):
    """Squared error between each run and its rebuild from the retained principal components."""
    Zhat = pca.transform(Z) @ pca.components_ + pca.mean_
    return ((Z - Zhat) ** 2).sum(1)


def fit(train, var=PCA_VARIANCE):
    """Train on all 75 baseline runs: per-etcher statistics + one common PCA (used for the test wafers)."""
    Zb = np.vstack([zscore(train[e], train[e]) for e in ETCHERS])
    pca = PCA(var, svd_solver='full').fit(Zb)
    return dict(pca=pca, Zb=Zb, mu={e: train[e].mean(0) for e in ETCHERS}, sd={e: train[e].std(0) for e in ETCHERS})


def loo_health_index(train, var=PCA_VARIANCE, floor=None):
    """Leave-one-out: for each baseline run i, rebuild etcher statistics and PCA without it, then score it."""
    hi, ks = [], []
    for e in ETCHERS:
        for i in range(len(train[e])):
            ref = np.delete(train[e], i, 0)
            Zo = np.vstack([zscore(ref, ref, floor) if k == e else zscore(train[k], train[k], floor) for k in ETCHERS])
            p = PCA(var, svd_solver='full').fit(Zo)
            hi.append(health_index(p, zscore(train[e][i:i + 1], ref, floor))[0]); ks.append(p.n_components_)
    return np.array(hi), np.array(ks)


def threshold(hi):
    """Threshold = maximum of the leave-one-out baseline health indices (other statistics for reference)."""
    return dict(rule='maximum of the leave-one-out baseline health indices', threshold=float(hi.max()),
                baseline_run_of_max=int(hi.argmax()) + 1, mean=float(hi.mean()), median=float(np.median(hi)),
                std=float(hi.std()))


# ---------- saving and loading the trained model as plain CSV files ----------
def save(m, names, thr):
    n = list(names)
    pd.DataFrame({'feature': n}).to_csv(os.path.join(MODEL, 'feature_names.csv'), index=False)
    pd.DataFrame({f'etcher{e}_mean': m['mu'][e] for e in ETCHERS} | {f'etcher{e}_std': m['sd'][e] for e in ETCHERS},
                 index=n).rename_axis('feature').to_csv(os.path.join(MODEL, 'normalisation.csv'))
    p = m['pca']
    pd.DataFrame({'pca_mean': p.mean_}, index=n).rename_axis('feature').to_csv(os.path.join(MODEL, 'pca_mean.csv'))
    pd.DataFrame(p.components_.T, index=n, columns=[f'PC{i + 1}' for i in range(p.n_components_)]
                 ).rename_axis('feature').to_csv(os.path.join(MODEL, 'pca_components.csv'))
    full = PCA(svd_solver='full').fit(m['Zb'])
    ev = full.explained_variance_
    ev = ev[ev > 1e-9 * ev[0]]                     # numerically non-zero eigenvalues only
    pd.DataFrame({'component': np.arange(1, len(ev) + 1), 'eigenvalue': ev, 'variance_share': ev / ev.sum(),
                  'cumulative_share': np.cumsum(ev) / ev.sum(), 'kept': np.arange(1, len(ev) + 1) <= p.n_components_}
                 ).to_csv(os.path.join(MODEL, 'pca_eigenvalues.csv'), index=False)
    json.dump(thr | dict(n_components=int(p.n_components_), n_features=len(n), variance_kept=PCA_VARIANCE),
              open(os.path.join(MODEL, 'threshold.json'), 'w'), indent=2)


def load_model():
    nm = pd.read_csv(os.path.join(MODEL, 'normalisation.csv'), index_col=0)
    P = pd.read_csv(os.path.join(MODEL, 'pca_components.csv'), index_col=0).to_numpy().T      # k x features
    mean = pd.read_csv(os.path.join(MODEL, 'pca_mean.csv'), index_col=0)['pca_mean'].to_numpy()
    thr = json.load(open(os.path.join(MODEL, 'threshold.json')))
    return dict(norm=nm, P=P, mean=mean, thr=thr, names=list(nm.index))


def normalise_saved(model, X, etcher):
    nm = model['norm']; mu = nm[f'etcher{etcher}_mean'].to_numpy(); sd = nm[f'etcher{etcher}_std'].to_numpy()
    with np.errstate(divide='ignore', invalid='ignore'):
        z = (X - mu) / np.where(sd > 0, sd, np.nan)
    return np.nan_to_num(z, nan=0.0)


def score_saved(model, X, etcher):
    """Health index of raw feature rows X of one etcher, using only the saved CSV model."""
    Z = normalise_saved(model, X, etcher)
    T = (Z - model['mean']) @ model['P'].T             # scores on the kept components
    Zhat = T @ model['P'] + model['mean']               # rebuild
    return ((Z - Zhat) ** 2).sum(1)
