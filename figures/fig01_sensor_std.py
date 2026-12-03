"""Figure 1 - time-domain standard deviation of each sensor in the baseline runs (log axis); dropped sensors in red."""
from _style import *
import os
import pandas as pd

t = pd.read_csv(os.path.join(FEATS, 'sensor_std.csv')).sort_values('std_avg')
f, a = plt.subplots(figsize=(8, 6.4))
a.barh(t.sensor, t.std_avg, color=[RED if d else MUTED for d in t.dropped])
for i, (v, d) in enumerate(zip(t.std_avg, t.dropped)):
    a.text(v * 1.15, i, f'{v:,.3g}', va='center', fontsize=9.5, color=RED if d else INK)
a.set_xscale('log'); a.set_xlabel('standard deviation over all baseline samples (log scale)'); a.grid(axis='y', visible=False)
a.set_title('Sensor variability in the baseline (red = dropped)', loc='left', fontweight='bold')
f.tight_layout(); save(f, 'fig01_sensor_std.png')
