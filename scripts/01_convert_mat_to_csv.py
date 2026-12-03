"""Step 1 - convert the original .mat files and the ground-truth .xls into CSV.

Input : data/raw_mat/Training_DataSet/Baseline{1,2,3}DataSet.mat   (25 healthy runs per etcher)
        data/raw_mat/Testing_DataSet/TestCase{1,2,3}DataSet.mat    (18 / 15 / 15 test runs)
        data/raw_mat/GroundTruth/Grouth_Truth_Etcher.xls           (test labels, sheets Test1..Test3)
Output: data/csv/etch_all_runs.csv, train_etcher{e}.csv, test_etcher{e}.csv, test_labels.csv
"""
import _path, os
import numpy as np, pandas as pd, scipy.io as sio
from config import RAW, CSV, ETCHERS

frames = []
for kind, folder, prefix in [('train', 'Training_DataSet', 'Baseline'), ('test', 'Testing_DataSet', 'TestCase')]:
    for e in ETCHERS:
        d = sio.loadmat(os.path.join(RAW, folder, f'{prefix}{e}DataSet.mat'), squeeze_me=True)
        names = [str(n) for n in d['VarName']]
        for r, rec in enumerate(np.atleast_1d(d[f'{prefix}{e}Run']), start=1):
            data = rec['Data'].item() if getattr(rec['Data'], 'dtype', None) == object else rec['Data']
            df = pd.DataFrame(np.asarray(data, float), columns=names)
            df.insert(0, 'run', r); df.insert(0, 'etcher', e); df.insert(0, 'set', kind)
            df['t_rel'] = df['Time'] - df['Time'].iloc[0]           # seconds since the run started
            frames.append(df)
all_df = pd.concat(frames, ignore_index=True)
all_df['Step_Number'] = all_df['Step_Number'].astype(int)
all_df.to_csv(os.path.join(CSV, 'etch_all_runs.csv'), index=False)
for (k, e), g in all_df.groupby(['set', 'etcher']):
    g.to_csv(os.path.join(CSV, f'{k}_etcher{e}.csv'), index=False)

# ground truth of the test runs (order in each sheet = run order in TestCase{e}DataSet.mat)
rows = []
for e in ETCHERS:
    x = pd.read_excel(os.path.join(RAW, 'GroundTruth', 'Grouth_Truth_Etcher.xls'), sheet_name=f'Test{e}', header=None)
    hdr = x.index[x[2].astype(str).str.strip() == '#'][0]
    t = x.iloc[hdr + 1:, 2:8].dropna(subset=[2])
    t.columns = ['n', 'file_number', 'file_name', 'experiment', 'label', 'fault_name']
    for _, r in t.iterrows():
        rows.append(dict(etcher=e, run=int(r.n), label=int(r.label),
                         fault_name=str(r.fault_name).strip(" '").strip(), file_name=str(r.file_name).strip(" '")))
lab = pd.DataFrame(rows)
lab.to_csv(os.path.join(CSV, 'test_labels.csv'), index=False)
print(f'{all_df.shape[0]} samples, {all_df.groupby(["set", "etcher", "run"]).ngroups} runs, '
      f'{len(lab)} test labels ({lab.label.sum()} faulty) -> {CSV}')
