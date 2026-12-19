"""The four LSA6 cases of tests/port/test_permutest.py (exact permutation test of an rma.ls fit of 6 studies) against LIVE R on this platform.

tests/port/test_permutest.py::test_permutest[LSA6/exact | skip.alpha | att=2 | btt=2] compare with a stored oracle (oracle-w4-permutest.json) in
which 16 of 360 location refits and 99 of 720 scale refits are NA.  Which permuted refits stop in R depends on the last bits: R 4.6.0 with
metafor 5.3-4 on macOS arm64 (vecLib) gives 16 and 97 today, and between 9 and 22 / 80 and 117 over 20 runs with the data moved by 1e-12
(tests/oracle_permutest_ls_lsa6/oracle.json, block "jitter", written by make_oracle.R there).  So the stored oracle cannot be met by any port,
and those four tests keep failing; they are not edited.  This file is the copy against live R: where the port runs rma.ls in R's arithmetic
(macOS arm64 with the R-order default) the NA rows are R's exactly, the p-values equal R's and the permutation statistics agree to 1e-12."""
import json
import os
import warnings

import numpy as np
import pytest

from metafor import _mv_optim as mvo
from metafor.permutest_location_scale import permutest_ls
from metafor.rma_uni import rma_uni

_H = os.path.dirname(os.path.abspath(__file__))
_L = json.load(open(os.path.join(_H, "oracle_permutest_ls_lsa6", "oracle.json")))
_S = json.load(open(os.path.join(_H, "port", "oracle_methods", "oracle-w4-permutest.json")))
EXACT = bool(mvo._R_LINALG and mvo._DEFAULT_R_LINALG)
_ARGS = {"LSA6/exact": dict(exact=True), "LSA6/skip.alpha": dict(exact=True, skip_alpha=True),
         "LSA6/att=2": dict(exact=True, att=[2], skip_beta=True), "LSA6/btt=2": dict(exact=True, btt=[2], skip_alpha=True)}
_FIT = []


def _h(v):
    return np.array([float("nan") if x in ("NA", "NaN") else float.fromhex(x) for x in ([v] if isinstance(v, str) else v)], dtype=float)


def _col(nm):
    return np.array([np.nan if z is None else float(z) for z in _S["inputs"]["bcg"][nm]])[:6]


def _fit():
    if not _FIT:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _FIT.append(rma_uni(_col("yi"), _col("vi"), method="ML", control=dict(threshold=1e-12, maxiter=1000), test="z", level=95,
                                mods={"ablat": _col("ablat")}, scale={"one": _col("one"), "year": _col("year")}))
    return _FIT[0]


def test_r_itself_moves():
    """The evidence in the oracle file: R's own NA counts and p-values move under a 1e-12 change of the data, by more than the stored oracle is off."""
    qs = [j["na_QS_perm"] for j in _L["jitter"]]
    qm = [j["na_QM_perm"] for j in _L["jitter"]]
    assert len(qs) == 20 and len(set(qs)) > 5 and len(set(qm)) > 5
    live = _L["cases"]["LSA6/exact"]
    stored = next(c for c in _S["cases"] if c["id"] == "LSA6/exact")["result"]
    assert live["na_QS_perm"] != sum(1 for z in stored["QS.perm"] if z is None or z == "NA")   # 97 live, 99 stored
    p = [float(_h(j["pval"])[0]) for j in _L["jitter"]]
    assert max(p) - min(p) > abs(float(_h(live["pval"])[0]) - float(stored["pval"][0]))


@pytest.mark.skipif(not EXACT, reason="which permuted refits stop depends on the last bits: compared where the rma.ls fits are R's bit for bit")
@pytest.mark.parametrize("cid", sorted(_ARGS))
def test_lsa6_is_live_r(cid):
    R = _L["cases"][cid]
    x = _fit()
    assert np.array_equal(np.ravel(x.alpha), _h(R["alpha"]), equal_nan=True) and np.array_equal(np.ravel(x.beta), _h(R["beta"]))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = permutest_ls(x, **_ARGS[cid])
    for nm, got in (("QM_perm", r.QM_perm), ("QS_perm", r.QS_perm), ("zval_perm", r.zval_perm), ("beta_perm", r.beta_perm),
                    ("zval_alpha_perm", r.zval_alpha_perm), ("alpha_perm", r.alpha_perm)):
        a = np.ravel(np.atleast_1d(np.asarray(got, dtype=float)), order="F")
        b = _h(R[nm])
        assert a.shape == b.shape, nm
        assert np.array_equal(np.isnan(a), np.isnan(b)), "%s: NA rows differ from live R (%d vs %d)" % (nm, np.isnan(a).sum(), np.isnan(b).sum())
        ok = ~np.isnan(b)
        if ok.any():
            np.testing.assert_allclose(a[ok], b[ok], rtol=1e-12, atol=0, err_msg=nm)
    for nm, got in (("pval", r.pval), ("pval_alpha", r.pval_alpha), ("QMp", r.QMp), ("QSp", r.QSp)):
        np.testing.assert_allclose(np.ravel(np.atleast_1d(np.asarray(got, dtype=float))), _h(R[nm]), rtol=1e-12, atol=0, equal_nan=True, err_msg=nm)
    assert r.exact_iter == R["exact_iter"] and r.Z_exact_iter == R["Z_exact_iter"] and r.m_alpha == R["m_alpha"]
