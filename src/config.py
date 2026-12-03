"""All settings of the pipeline in one place."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # package folder
RAW = os.path.join(ROOT, 'data', 'raw_mat')                             # original .mat / .xls files
CSV = os.path.join(ROOT, 'data', 'csv')                                 # converted CSV dataset
RESULTS = os.path.join(ROOT, 'results')
MODEL = os.path.join(RESULTS, 'model')                                  # trained model, stored as CSV
FEATS = os.path.join(RESULTS, 'features')
TEST = os.path.join(RESULTS, 'test')
FIGS = os.path.join(ROOT, 'figures', 'png')
for d in (CSV, MODEL, FEATS, TEST, FIGS):
    os.makedirs(d, exist_ok=True)

ETCHERS = (1, 2, 3)
STEPS = (4, 5)                                   # the two etch steps that are recorded
FLAT_SENSORS = ('RF_Btm_Rfl_Pwr', 'TCP_Rfl_Pwr')  # reflected-power sensors, ~0 all the time -> dropped
STATS = ('mean', 'std', 'max', 'range', 'slope')  # minimum removed: range = max - min already holds it
CONST_TOL = 1e-9                                 # a feature with std <= this in any etcher is dropped
PCA_VARIANCE = 0.90                              # keep principal components up to 90 % of the variance
# Normalisation: z = (x - mean) / std of the reference baseline runs; a feature whose std is 0 in the
# reference runs gets z = 0 (it cannot show a deviation). No std floor.
# Threshold: the maximum of the 75 leave-one-out baseline health indices.
