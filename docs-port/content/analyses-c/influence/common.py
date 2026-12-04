# Shared set-up for the Python scripts: write results as JSON.
import json, math
import numpy as np
import metafor as m

def _clean(x):
    if x is None:
        return None
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)):
        return [_clean(v) for v in np.ravel(np.asarray(x, dtype=object))] if isinstance(x, np.ndarray) else [_clean(v) for v in x]
    try:
        f = float(x)
    except (TypeError, ValueError):
        return str(x)
    return None if math.isnan(f) or math.isinf(f) else f

def grab(r):
    """The numbers every page compares, taken from a fitted rma.uni model."""
    out = dict(b=r.beta, se=r.se, stat=r.zval, pval=r.pval, ci_lb=r.ci_lb,
               ci_ub=r.ci_ub, tau2=r.tau2, se_tau2=getattr(r, "se_tau2", None),
               I2=r.I2, H2=r.H2, QE=r.QE, QEp=r.QEp, QM=r.QM, QMp=r.QMp,
               R2=getattr(r, "R2", None), k=r.k)
    return out

def save_json(obj, path):
    with open(path, "w") as f:
        json.dump(_clean(obj), f, indent=1)
