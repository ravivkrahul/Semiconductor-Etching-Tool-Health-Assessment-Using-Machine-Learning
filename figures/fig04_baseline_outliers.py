"""Figure 4 - how the baseline outliers disappeared: leave-one-out baseline health indices for
(a) 6 statistics with the old std floor, (b) 5 statistics (no minimum) with the floor, (c) 5 statistics with the
plain std (final method). Actual values on a linear 0-2500 axis; runs above 200 in red.
(a) and (b) are refitted here; (c) is read from results/model."""
from _style import *
import numpy as np, pandas as pd, os
from data import load
from features import build
import model as M

D, SEN = load()
F6 = build(D, SEN, ('mean', 'std', 'min', 'max', 'range', 'slope'))['train']; F5 = build(D, SEN)['train']
La, _ = M.loo_health_index(F6, floor=M.std_floor(F6))
Lb, _ = M.loo_health_index(F5, floor=M.std_floor(F5))
Lc = pd.read_csv(os.path.join(MODEL, 'baseline_loo_health_index.csv')).health_index.to_numpy()
pd.DataFrame({'baseline_run': np.arange(1, 76), 'a_6stats_floor': La, 'b_5stats_floor': Lb, 'c_5stats_plain_std': Lc}
             ).to_csv(os.path.join(MODEL, 'baseline_hi_outlier_comparison.csv'), index=False)
f, ax = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
for a, L, t in ((ax[0], La, '(a) 6 statistics, std floor'), (ax[1], Lb, '(b) no minimum, std floor'), (ax[2], Lc, '(c) no minimum, plain std (final)')):
    x = np.arange(1, 76); o = L > 200
    a.scatter(x[~o], L[~o], s=24, color=MUTED); a.scatter(x[o], L[o], s=60, color=RED, marker='D')
    for i in np.where(o)[0]: a.annotate(f'{L[i]:,.0f}', (x[i], L[i]), xytext=(7, -4), textcoords='offset points', fontsize=10, color=RED)
    a.set_ylim(0, 2500); a.set_xlabel('baseline run no.'); a.set_title(f'{t}: {o.sum()} above 200', loc='left', fontsize=12, fontweight='bold')
    for e in (25.5, 50.5): a.axvline(e, color='#c3c2b7', ls=':', lw=1)
ax[0].set_ylabel('health index')
f.tight_layout(); save(f, 'fig04_baseline_outliers.png')
