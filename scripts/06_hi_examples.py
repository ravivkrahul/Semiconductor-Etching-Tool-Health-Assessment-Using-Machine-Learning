"""Step 6 - worked examples of the health-index calculation, as an Excel workbook with live formulas.

Two leave-one-out baseline runs: run 26 (etcher 2 run 1, the largest HI = the threshold) and run 71
(etcher 3 run 21, the former outlier). Each sheet holds, per feature: x, mean and std of the other 24
runs, z, PCA mean, z - m, rebuild, residual, squared residual and the 41 PCA loadings; under them the
41 scores and HI = sum of squared residuals. Output: results/model/HI_examples.xlsx (needs openpyxl).
"""
import _path, os
import numpy as np
from sklearn.decomposition import PCA
from openpyxl import Workbook
from openpyxl.utils import get_column_letter as CL
from openpyxl.styles import Font
from config import MODEL, ETCHERS
from data import load
from features import build
import model as M

D, SEN = load(); F = build(D, SEN); tr = F['train']; names = list(F['names']); n = len(names)
wb = Workbook(); summ = wb.active; summ.title = 'Overview'
summ.append(['Sheet', 'Baseline run', 'PCA components', 'HI (formula)', 'HI (Python)']); out = []
for e, i in ((2, 0), (3, 20)):
    run_no = (e - 1) * 25 + i + 1
    ref = np.delete(tr[e], i, 0)
    Zo = np.vstack([M.zscore(ref, ref) if k == e else M.zscore(tr[k], tr[k]) for k in ETCHERS])
    p = PCA(0.90, svd_solver='full').fit(Zo); K = p.n_components_; P = p.components_.T
    x = tr[e][i]; hi = M.health_index(p, M.zscore(x[None], ref))[0]
    ws = wb.create_sheet(f'Run {run_no}')
    ws.append(['Feature', 'x (raw)', 'μ (other 24 runs)', 'σ (other 24 runs)', 'z = (x−μ)/σ, 0 if σ=0', 'm (PCA mean)', 'z − m',
               'ẑ (rebuild)', 'e = z − ẑ', 'e²'] + [f'PC{k + 1}' for k in range(K)])
    c0 = 11; L, R = CL(c0), CL(c0 + K - 1); trow = n + 3
    for j in range(n):
        r = j + 2
        ws.append([names[j], float(x[j]), float(ref[:, j].mean()), float(ref[:, j].std()), f'=IF(D{r}=0,0,(B{r}-C{r})/D{r})',
                   float(p.mean_[j]), f'=E{r}-F{r}', f'=SUMPRODUCT({L}{r}:{R}{r},${L}${trow}:${R}${trow})+F{r}', f'=E{r}-H{r}', f'=I{r}^2']
                  + [float(v) for v in P[j]])
    ws.cell(trow, 1, 't = (z − m)·P   (41 scores)').font = Font(bold=True)
    for k in range(K):
        c = CL(c0 + k); ws.cell(trow, c0 + k, f'=SUMPRODUCT($G$2:$G${n + 1},{c}2:{c}{n + 1})')
    ws.cell(trow + 2, 1, 'HI = Σ e²').font = Font(bold=True); ws.cell(trow + 2, 10, f'=SUM(J2:J{n + 1})').font = Font(bold=True)
    for c in range(1, K + 11): ws.cell(1, c).font = Font(bold=True)
    ws.freeze_panes = 'B2'; ws.column_dimensions['A'].width = 30
    summ.append([f'Run {run_no}', f'etcher {e} run {i + 1}', K, f"='Run {run_no}'!J{trow + 2}", round(float(hi), 4)])
    out.append((run_no, hi))
for c in range(1, 6): summ.cell(1, c).font = Font(bold=True)
summ.column_dimensions['A'].width = 12; summ.column_dimensions['B'].width = 18
wb.save(os.path.join(MODEL, 'HI_examples.xlsx'))
print('HI examples:', ', '.join(f'run {r}: {h:.1f}' for r, h in out))
