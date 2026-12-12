"""addpoly(predict(fit, level=90), predstyle='shade'/'dist'): R's predict() puts the level on pi.lb (attr 'level') and
addpoly.predict.rma reads it, so the label is 'Predictive Distribution [90% PI]' (R 4.6.0, metafor 5.3-4, BCG data, DL).
The port drew '[95% PI]' because predict() did not keep its level.  R's names(predict()) must stay unchanged."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

import metafor as mf

AI = np.array([4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27.]); BI = np.array([119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886.])
CI = np.array([11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29.]); DI = np.array([128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825.])


def _labels(level, style):
    fit = mf.rma(measure="RR", method="DL", ai=AI, bi=BI, ci=CI, di=DI)
    fo = mf.forest(fit, draw=False)
    pr = mf.predict(fit) if level is None else mf.predict(fit, level=level)
    tr = mf.addpoly(pr, rows=-1, predstyle=style, trace=fo["trace"], draw=False)["trace"]
    return [r["args"]["labels"] for r in tr.records if r["fn"] == "text" and "% PI]" in str(r["args"].get("labels"))]


@pytest.mark.parametrize("style", ["shade", "dist"])
@pytest.mark.parametrize("level,pct", [(90, "90"), (None, "95"), (80, "80")])
def test_predict_level_reaches_label(style, level, pct):
    labs = _labels(level, style)
    assert labs and all("[%s%% PI]" % pct in str(l) for l in labs)


def test_predict_names_unchanged():
    fit = mf.rma(measure="RR", method="DL", ai=AI, bi=BI, ci=CI, di=DI)
    assert list(mf.predict(fit, level=90).keys()) == ["pred", "se", "ci_lb", "ci_ub", "pi_lb", "pi_ub", "cr_lb", "cr_ub",
                                                      "slab", "digits", "method", "transf", "pred_type", "pi_dist", "pi_se"]
