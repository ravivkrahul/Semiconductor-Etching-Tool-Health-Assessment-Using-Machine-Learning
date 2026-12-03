"""Figure 5 - test health index of the 48 wafers on a linear 0-300 axis; faulty wafers above 300 are drawn
at the top with their value; orange circle = wrong prediction."""
from _style import *
import os
import numpy as np, pandas as pd
from matplotlib.lines import Line2D

pr = pd.read_csv(os.path.join(TEST, 'test_predictions.csv'))
t = pr.health_index.to_numpy(); y = pr.label.to_numpy(); th = pr.threshold.iloc[0]; w = ~pr.correct.to_numpy(); x = pr.test_run.to_numpy()
TOP = 300; off = t > TOP; tc = np.minimum(t, TOP)
f, a = plt.subplots(figsize=(13, 6))
a.scatter(x[y == 0], tc[y == 0], s=40, color=GREEN, zorder=3)
a.scatter(x[(y == 1) & ~off], tc[(y == 1) & ~off], s=60, color=RED, marker='x', linewidths=2, zorder=3)
a.scatter(x[off], np.full(off.sum(), TOP), s=70, color=RED, marker='^', zorder=3, clip_on=False)
for i in np.where(off)[0]: a.text(x[i], TOP + 6, f'{t[i]:,.0f}', rotation=90, ha='center', va='bottom', fontsize=8.5, color=RED)
a.scatter(x[w], tc[w], s=260, facecolors='none', edgecolors=ORANGE, linewidths=2.2, zorder=4)
for i in np.where((y == 1) & (t < 260))[0]:
    a.annotate(pr.fault_name[i].replace('Cl2', 'Cl₂').replace('BCl3', 'BCl₃'), (x[i], t[i]), xytext=(0, 10), textcoords='offset points', ha='center', fontsize=9, color=RED)
for i in np.where(w)[0]:
    a.annotate(f'run {x[i]} (healthy) {t[i]:.1f}', (x[i], t[i]), xytext=(12, 14), textcoords='offset points', fontsize=9.5, color=ORANGE)
a.axhline(th, color=BLUE, lw=1.8)
for e in (18.5, 33.5): a.axvline(e, color='#c3c2b7', ls=':', lw=1)
for k, e in enumerate((9.5, 26, 41)): a.text(e, 12, f'etcher {k + 1}', ha='center', color=MUTED, fontsize=10)
a.set_ylim(0, TOP); a.set_xlim(0, 49); a.set_xticks([1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 48]); a.set_xlabel('test run no.'); a.set_ylabel('health index')
h = [Line2D([], [], marker='o', ls='', color=GREEN, ms=7, label='healthy (ground truth)'), Line2D([], [], marker='x', ls='', color=RED, ms=9, mew=2, label='faulty (ground truth)'),
     Line2D([], [], marker='^', ls='', color=RED, ms=8, label='faulty, above 300 (value shown)'),
     Line2D([], [], marker='o', ls='', mfc='none', mec=ORANGE, mew=2.2, ms=14, label='predicted wrong'), Line2D([], [], color=BLUE, lw=1.8, label=f'threshold = {th:.1f}')]
f.legend(handles=h, loc='lower center', ncol=5, frameon=False, fontsize=10.5, bbox_to_anchor=(0.5, -0.06))
f.tight_layout(); save(f, 'fig05_test_predictions.png')
