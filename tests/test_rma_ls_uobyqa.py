"""rma.ls with control optimizer="uobyqa" against R (metafor 5.3-4, minqa 1.2.8): the BCG location-scale fit.

Oracle: tests/uobyqa_oracle.json (tests/uobyqa_make_oracle.R, macOS arm64).  R's se.alpha comes from numDeriv's
Hessian with r = 8, which moves by about 1e-5 (relative) when the end point of the optimiser moves by one unit in
the last place, so only R's own optimiser in R's arithmetic reproduces it: on macOS arm64 with the R-order switch
on (the default there) the fit equals R's to the bit, and every point the optimiser evaluates is R's."""
import json
import os
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor
from metafor import _mv_optim, _uobyqa
from metafor._bobyqa import FUSED

O = json.load(open(os.path.join(os.path.dirname(__file__), "uobyqa_oracle.json")))
EXACT = FUSED and _mv_optim._R_LINALG


def _h(v):
    return np.array([float.fromhex(s) for s in ([v] if isinstance(v, str) else v)])


def _dat():
    b = O["bcg"]
    return pd.DataFrame(dict(yi=_h(b["yi"]), vi=_h(b["vi"]), ablatc=np.array(b["ablatc"], dtype=float)))


def _fit(**control):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = metafor.rma(yi="yi", vi="vi", mods="~ ablatc", scale="~ ablatc", data=_dat(), method="REML", control=control)
    return r, [str(x.message) for x in w]


def _check(r, ref):
    got = dict(alpha=np.ravel(r.alpha), se_alpha=np.ravel(r.se_alpha), beta=np.ravel(r.beta), se=np.ravel(r.se))
    want = dict(alpha=_h(ref["alpha"]), se_alpha=_h(ref["se.alpha"]), beta=_h(ref["beta"]), se=_h(ref["se"]))
    for k in got:
        if EXACT:
            assert got[k].tolist() == want[k].tolist(), k
        else:  # pragma: no cover - other platforms, or METAFOR_MV_RLINALG=0: the numDeriv Hessian is the limit
            np.testing.assert_allclose(got[k], want[k], rtol=1e-3 if k == "se_alpha" else 1e-5)


def test_bcg_uobyqa_equals_r():
    r, msgs = _fit(optimizer="uobyqa")
    assert not any("not available" in m for m in msgs)
    _check(r, O["ls_uobyqa"])


def test_bcg_uobyqa_control_equals_r():
    r, _ = _fit(optimizer="uobyqa", rhobeg=0.3, rhoend=1e-7)
    _check(r, O["ls_uobyqa_rho"])


@pytest.mark.skipif(not EXACT, reason="bitwise only in R's arithmetic on arm64")
def test_bcg_uobyqa_evaluates_r_points(monkeypatch):
    seen = []
    orig = _uobyqa.minqa_uobyqa

    def spy(fn, par, **kw):
        def f2(x):
            v = fn(x)
            seen.append([float(t) for t in x] + [float(v)])
            return v
        return orig(f2, par, **kw)

    monkeypatch.setattr(_uobyqa, "minqa_uobyqa", spy)
    _fit(optimizer="uobyqa")
    xs = [list(_h(x)) for x in O["ls_trace"]["x"]]
    fs = list(_h(O["ls_trace"]["f"]))
    assert len(seen) == len(xs)
    for k, (s, x, f) in enumerate(zip(seen, xs, fs)):
        assert s == x + [f], "call %d" % (k + 1)


def test_nlminb_fit_unchanged():
    r, _ = _fit()
    _check(r, O["ls_nlminb"])


def test_one_scale_coefficient_keeps_stand_in():
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = metafor.rma(yi="yi", vi="vi", mods="~ ablatc", scale="~ 1", data=_dat(), method="REML",
                        control=dict(optimizer="uobyqa"))
    assert any("not available" in str(x.message) for x in w)
    assert np.isfinite(np.ravel(r.alpha)).all()
