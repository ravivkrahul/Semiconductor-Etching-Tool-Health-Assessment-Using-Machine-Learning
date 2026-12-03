"""Step 5 - testing: score the 48 test runs with the saved CSV model and compare with the ground truth.

The model is read back from results/model/*.csv (no refitting), so this also checks that the stored
model is complete. Labels are used only here, for scoring.
Output: results/test/test_predictions.csv, metrics.csv, confusion_matrix.csv
"""
import _path, os
import numpy as np, pandas as pd
from config import TEST, FEATS, ETCHERS
import model as M

mod = M.load_model()
tf = pd.read_csv(os.path.join(FEATS, 'test_features.csv'))
lab = pd.read_csv(os.path.join(os.path.dirname(FEATS), '..', 'data', 'csv', 'test_labels.csv'))
hi = np.concatenate([M.score_saved(mod, tf[tf.etcher == e][mod['names']].to_numpy(), e) for e in ETCHERS])
th = mod['thr']['threshold']
y = lab.sort_values(['etcher', 'run']).label.to_numpy()
pred = (hi > th).astype(int)
out = lab.sort_values(['etcher', 'run']).reset_index(drop=True)
out.insert(0, 'test_run', np.arange(1, len(out) + 1))
out['health_index'] = hi.round(2); out['threshold'] = round(th, 2); out['ratio_to_threshold'] = (hi / th).round(3)
out['predicted'] = pred; out['correct'] = pred == y
out.to_csv(os.path.join(TEST, 'test_predictions.csv'), index=False)
tp = int(((pred == 1) & (y == 1)).sum()); tn = int(((pred == 0) & (y == 0)).sum())
fp = int(((pred == 1) & (y == 0)).sum()); fn = int(((pred == 0) & (y == 1)).sum())
prec, rec = tp / (tp + fp), tp / (tp + fn)
met = dict(threshold=th, accuracy=(tp + tn) / len(y), precision=prec, recall=rec, f1=2 * prec * rec / (prec + rec),
           TP=tp, TN=tn, FP=fp, FN=fn, highest_healthy=hi[y == 0].max(), lowest_faulty=hi[y == 1].min(),
           ratio_lowest_faulty_to_highest_healthy=hi[y == 1].min() / hi[y == 0].max())
pd.DataFrame([met]).to_csv(os.path.join(TEST, 'metrics.csv'), index=False)
pd.DataFrame([[tn, fp], [fn, tp]], index=['actual healthy', 'actual faulty'], columns=['predicted healthy', 'predicted faulty']
             ).to_csv(os.path.join(TEST, 'confusion_matrix.csv'))
for k, v in met.items(): print(f'{k:40s} {v:.4f}' if isinstance(v, float) else f'{k:40s} {v}')
print('wrong:', out.loc[~out.correct, ['test_run', 'etcher', 'run', 'fault_name', 'health_index']].to_dict('records'))
