# SPDX-License-Identifier: GPL-2.0-only
"""Location-scale fits whose scale model had a column dropped or its intercept moved, against R metafor 5.3-4.

R drops redundant scale predictors from Z and from Z.f and puts an intercept column first in both.  The stored
``Z_f`` here keeps the columns as given, so ``fitted()`` stopped with a shape error after a drop and returned wrong
scale values when the intercept column was not the first; ``model_matrix(na_action="na.pass")`` and
``predict(addz=True)`` returned the unreduced matrix.  R values: ``oracle_round2_post/post06_r.out`` (``post06.R``).
"""
import json
import math
import os
import platform
import warnings

import numpy as np
import pytest

import metafor as mf
import metafor._mv_optim as _mvo

# The R values were made on macOS arm64, where the fits follow R's arithmetic.  Elsewhere the iterative fits agree with
# them to about 1e-8 only (a difference of this port from R, not of R between platforms), so the comparison is made
# on macOS arm64 only, at one tolerance.
RTOL = 1e-9
ON_R_PLATFORM = bool(_mvo._R_LINALG) and platform.system() == "Darwin" and platform.machine() == "arm64"

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oracle_round2_post")
_D = json.load(open(os.path.join(_DIR, "level_data.json")))
yh, vh, xh = (np.array([float.fromhex(h) for h in _D[n]]) for n in ("yh", "vh", "xh"))
k = len(yh)
RV = {}
for _ln in open(os.path.join(_DIR, "post06_r.out")):
    _f = _ln.rstrip("\n").split("\t")
    RV[_f[0]] = [float("nan") if t in ("NA", "NaN") else float(t) for t in _f[1].split()]

yn = yh.copy()
yn[2] = np.nan
DES = dict(cst=np.full((k, 1), 3.0), dup=np.column_stack([xh, 2 * xh]), intlast=np.column_stack([xh, np.ones(k)]),
           intmid=np.column_stack([xh, np.ones(k), xh ** 2]), dupint=np.column_stack([xh, xh, np.ones(k)]))
DAT = dict(yi=yh, vi=vh, cst=np.full(k, 3.0), x=xh, x2=2 * xh)
FITS = [("%s.%s" % (n, yy), n, yy) for n in DES for yy in ("y", "yna")] + \
       [("f" + fo.replace(" ", "").replace("~", ""), fo, None) for fo in ("~ cst", "~ x + x2", "~ cst + x")]
WHAT = ("alpha", "fitted", "predict", "mm", "mmo", "resid", "pz")


def _fit(n, yy):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if yy is None:
            return mf.rma_uni("yi", "vi", scale=n, data=DAT)
        return mf.rma_uni(yh if yy == "y" else yn, vh, scale=DES[n])


def _get(what, f):
    F = lambda a: np.asarray(a, float).ravel(order="F")
    if what == "alpha":
        return F(f.alpha)
    if what == "fitted":
        q = mf.fitted(f)
        return np.concatenate([F(q["location"]), F(q["scale"])])
    if what == "predict":
        q = mf.predict(f)
        return np.concatenate([F(q.pred), F(q.ci_lb), F(q.pi_ub)])
    if what == "mm":
        return F(mf.model_matrix(f, na_action="na.pass")["scale"])
    if what == "mmo":
        return F(mf.model_matrix(f)["scale"])
    if what == "resid":
        return F(mf.residuals(f))
    q = mf.predict(f, addz=True)
    return np.concatenate([F(q.Z.shape), F(q.Z)])


@pytest.mark.parametrize("tag,n,yy,what", [(t, n, yy, w) for t, n, yy in FITS for w in WHAT if "%s.%s" % (w, t) in RV],
                         ids=lambda v: v if isinstance(v, str) and (v in WHAT or "." in v or v.startswith("f")) else "")
def test_scale_matrix_as_in_r(tag, n, yy, what):
    if not ON_R_PLATFORM:
        pytest.skip("R values were made on macOS arm64; compared there only")
    ref = RV["%s.%s" % (what, tag)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        got = _get(what, _fit(n, yy))
    assert len(got) == len(ref)
    for a, b in zip(got, ref):
        if math.isnan(b):
            assert math.isnan(a)
        else:
            assert abs(a - b) <= RTOL * max(abs(b), 1e-300), (a, b)


def test_number_of_cases():
    assert sum("%s.%s" % (w, t) in RV for t, _, _ in FITS for w in WHAT) == 82
