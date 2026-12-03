"""Load the CSV dataset (made from the .mat files by scripts/01_convert_mat_to_csv.py)."""
import os
import numpy as np
import pandas as pd
from config import CSV, ETCHERS

META = ['set', 'etcher', 'run', 'Time', 'Step_Number', 't_rel']


def load():
    """Return (D, sensors).
    D[etcher]['train'|'test'] = list of runs, each an array with columns [Time, Step_Number, sensor_1 ... sensor_19];
    D[etcher]['y'] = test labels (0 healthy, 1 faulty), D[etcher]['fault'] = fault names."""
    df = pd.read_csv(os.path.join(CSV, 'etch_all_runs.csv'))
    sensors = [c for c in df.columns if c not in META]
    lab = pd.read_csv(os.path.join(CSV, 'test_labels.csv'))
    D = {}
    for e in ETCHERS:
        d = {}
        for s in ('train', 'test'):
            g = df[(df.set == s) & (df.etcher == e)]
            d[s] = [r[['Time', 'Step_Number'] + sensors].to_numpy(float) for _, r in g.groupby('run', sort=True)]
        l = lab[lab.etcher == e].sort_values('run')
        d['y'] = l.label.to_numpy(int)
        d['fault'] = l.fault_name.tolist()
        D[e] = d
    return D, sensors
