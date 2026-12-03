"""Feature extraction: 5 statistics of every kept sensor in step 4 and in step 5."""
import numpy as np
from config import STEPS, STATS, FLAT_SENSORS, ETCHERS, CONST_TOL


def _slope(X, t):
    """Least-squares slope of each sensor against time in seconds (units per second)."""
    return np.polyfit(t, X, 1)[0] if len(X) > 2 else np.zeros(X.shape[1])


STAT_FUN = {
    'mean': lambda X, t: X.mean(0),               # operating level of the step
    'std': lambda X, t: X.std(0),                 # fluctuation within the step
    'min': lambda X, t: X.min(0),                 # (not used: range = max - min)
    'max': lambda X, t: X.max(0),                 # peaks, e.g. start-up overshoot
    'range': lambda X, t: X.max(0) - X.min(0),    # total swing inside the step
    'slope': _slope,                              # drift across the step
}


def kept_sensors(all_sensors):
    return [s for s in all_sensors if s not in FLAT_SENSORS]


def feature_names(sensors, stats=STATS):
    return [f'{s} {st} step{k}' for k in STEPS for st in stats for s in sensors]


def run_features(run, cols, stats=STATS):
    """One feature vector for one wafer run (columns of run: Time, Step_Number, sensors)."""
    out = []
    for k in STEPS:
        m = run[:, 1] == k
        X = run[m][:, cols]
        t = run[m, 0] - run[m, 0][0] if m.any() else np.zeros(1)
        if len(X) == 0:                                  # a step without samples -> zeros
            X, t = np.zeros((1, len(cols))), np.zeros(1)
        out += [STAT_FUN[s](X, t) for s in stats]
    return np.concatenate(out)


def build(D, all_sensors, stats=STATS):
    """Feature matrices for every etcher; drops features that are constant in any etcher's baseline."""
    sens = kept_sensors(all_sensors)
    cols = [2 + all_sensors.index(s) for s in sens]
    names = np.array(feature_names(sens, stats))
    tr = {e: np.array([run_features(r, cols, stats) for r in D[e]['train']]) for e in ETCHERS}
    te = {e: np.array([run_features(r, cols, stats) for r in D[e]['test']]) for e in ETCHERS}
    keep = np.all([tr[e].std(0) > CONST_TOL for e in ETCHERS], 0)
    return dict(train={e: v[:, keep] for e, v in tr.items()}, test={e: v[:, keep] for e, v in te.items()},
                names=names[keep], dropped=names[~keep], sensors=sens, all_names=names)
