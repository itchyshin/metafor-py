"""permutest() of a location-scale fit returns R's fields m.alpha and ddf.alpha (R: out <- list(..., m.alpha = x$m.alpha,
ddf.alpha = x$ddf.alpha, ...) in permutest.rma.ls), and the printed text uses them.

Oracle: tests/oracle_permutest_ls_malpha/oracle.json, written by make_oracle.R there (metafor 5.3-4, R 4.6.0, macOS arm64, live R,
set.seed(1234), iter = 20).  The two fields and the printed header do not depend on the draws; the p-values and the whole printed text
are compared where the fits are R's bit for bit (macOS arm64 with the R-order default), since R's draws depend on which refits fail."""
import json
import math
import os
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim as mvo
from metafor import r_rng

_H = os.path.dirname(os.path.abspath(__file__))
_O = json.load(open(os.path.join(_H, "oracle_permutest_ls_malpha", "oracle.json")))
_CASES = {   # id -> (fit arguments, permutest arguments), as given to R
    "z_default": (dict(mods="~ ablatc", scale="~ ablatc"), dict(iter=20)),
    "knha": (dict(mods="~ ablatc", scale="~ ablatc", test="knha"), dict(iter=20)),
    "two_att2": (dict(mods="~ ablatc + alloc", scale="~ ablatc + alloc"), dict(iter=20, att=2)),
    "two_default": (dict(mods="~ ablatc + alloc", scale="~ ablatc + alloc"), dict(iter=20)),
    "t_att23": (dict(mods="~ ablatc + alloc", scale="~ ablatc + alloc", test="t"), dict(iter=20, att=[2, 3])),
}
EXACT = bool(mvo._R_LINALG and mvo._DEFAULT_R_LINALG)


def _num(v):
    return np.array([float("nan") if x == "NA" else float(x) for x in v], dtype=float)


def _run(cid):
    a = np.genfromtxt(os.path.join(_H, "oracle_rmals_s1", "bcg.csv"), delimiter=",", names=True)
    d = {k: np.asarray(a[k], dtype=float) for k in a.dtype.names}
    fa, pa = _CASES[cid]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = mf.rma_uni(yi=d["yi"], vi=d["vi"], data=d, **fa)
        r_rng.set_seed(1234)
        return fit, mf.permutest(fit, **pa)


@pytest.mark.parametrize("cid", sorted(_CASES))
def test_permutest_ls_has_m_alpha_and_ddf_alpha(cid):
    c = _O[cid]
    fit, pm = _run(cid)
    assert hasattr(pm, "m_alpha"), "m_alpha: in R, absent in the port"
    assert hasattr(pm, "ddf_alpha"), "ddf_alpha: in R, absent in the port"
    assert pm.m_alpha == c["m_alpha"][0]
    assert pm["m.alpha"] == c["m_alpha"][0]
    r = _num(c["ddf_alpha"])[0]
    assert (math.isnan(pm.ddf_alpha) and math.isnan(r)) or pm.ddf_alpha == r
    assert list(np.atleast_1d(pm.att)) == c["att"]
    np.testing.assert_array_equal(np.asarray(pm.QSdf, dtype=float), _num(c["QSdf"]))


@pytest.mark.parametrize("cid", sorted(_CASES))
def test_permutest_ls_header_uses_m_alpha(cid):
    """The header line 'Test of Scale Coefficients (coefficient[s] ...)' is R's (it does not depend on the draws)."""
    _, pm = _run(cid)
    want = [ln for ln in _O[cid]["print"] if ln.startswith("Test of Scale Coefficients")]
    got = [ln for ln in str(pm).split("\n") if ln.startswith("Test of Scale Coefficients")]
    assert got == want


@pytest.mark.skipif(not EXACT, reason="R's draws depend on which permuted refits fail: compared where the fits are R's bit for bit")
@pytest.mark.parametrize("cid", sorted(_CASES))
def test_permutest_ls_values_and_print_are_rs(cid):
    c = _O[cid]
    _, pm = _run(cid)
    np.testing.assert_allclose(np.ravel(pm.pval_alpha), _num(c["pval_alpha"]), rtol=1e-12, equal_nan=True)
    np.testing.assert_allclose(np.ravel(pm.pval), _num(c["pval"]), rtol=1e-12, equal_nan=True)
    np.testing.assert_allclose(float(pm.QSp), _num(c["QSp"])[0], rtol=1e-12)
    np.testing.assert_allclose(float(pm.QMp), _num(c["QMp"])[0], rtol=1e-12)
    got = [ln.rstrip() for ln in str(pm).split("\n")]
    want = [ln.rstrip() for ln in c["print"]]
    while got and got[-1] == "":
        got.pop()
    while want and want[-1] == "":
        want.pop()
    assert got == want
