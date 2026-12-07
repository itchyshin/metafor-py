# SPDX-License-Identifier: GPL-2.0-or-later
"""py-summary cluster: two open faults from planning/w5/DAY4-python-wp5.md (section 4).

R values read from metafor 5.3-4 (R lib Rlib-5.3-4) on 2026-12-05.

1. summary.rma() stores the full named digits vector (est, se, test, pval, ci, var, sevar, fit, het).
   R: r <- rma(yi=c(.1,.3,.2,.5), vi=c(.1,.2,.3,.1)); summary(r)$digits           -> all 4
      summary(r, digits=2)$digits                                                 -> all 2
      summary(r, digits=c(est=1, se=2))$digits                                    -> est 1, se 2, rest 4
      summary(r, digits=c(se=1, fit=7))$digits                                    -> se 1, fit 7, rest 4
      rma(..., digits=3)$digits -> all 3; summary(r3, digits=c(est=1))$digits     -> est 1, rest 3
      summary(r, digits=c(1,2))$digits  -> all 1 except pval 2 (unnamed: first value to all, pval <= 1 becomes 2)
2. vcov(type="obs") of a one-study fit: R's out[not.na, not.na] drops to a bare number (class vcovmat, no dim):
      r1 <- rma(yi=0.3, vi=0.04, method="FE"); v <- vcov(r1, type="obs")
      unclass(v) = 0.04, dim(v) = NULL, is.matrix(v) = FALSE;  vcov(r1, type="fitted") likewise 0.04, no dim."""
import warnings

import numpy as np

import metafor as mf
from metafor.tr_list_rma_vcovmat import vcov_mat

NAMES = ["est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het"]
YI, VI = [.1, .3, .2, .5], [.1, .2, .3, .1]


def _dg(s):
    d = s.digits
    assert list(d.keys()) == NAMES
    return [d[n] for n in NAMES]


def _fit(**kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma(yi=YI, vi=VI, **kw)


def test_summary_digits_default():
    assert _dg(mf.summary(_fit())) == [4] * 9


def test_summary_digits_scalar():
    assert _dg(mf.summary(_fit(), digits=2)) == [2] * 9


def test_summary_digits_named():
    assert _dg(mf.summary(_fit(), digits={"est": 1, "se": 2})) == [1, 2, 4, 4, 4, 4, 4, 4, 4]
    assert _dg(mf.summary(_fit(), digits={"se": 1, "fit": 7})) == [4, 1, 4, 4, 4, 4, 4, 7, 4]


def test_summary_digits_from_fit():
    r3 = _fit(digits=3)
    assert _dg(mf.summary(r3)) == [3] * 9
    assert _dg(mf.summary(r3, digits={"est": 1})) == [1, 3, 3, 3, 3, 3, 3, 3, 3]


def test_summary_digits_mh():
    r = mf.rma_mh(ai=[5, 3, 8], bi=[20, 25, 30], ci=[9, 6, 12], di=[18, 22, 28])
    assert _dg(mf.summary(r)) == [4] * 9


def test_summary_still_forwards_fit_and_prints():
    s = mf.summary(_fit(), digits=2)
    assert s.k == 4 and "logLik" in str(s)


def test_vcov_obs_k1_bare_number():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r1 = mf.rma_uni(yi=[0.3], vi=[0.04], method="FE")
    for ty in ("obs", "fitted"):
        v = vcov_mat(r1, ty)
        assert np.ndim(v) == 0 and abs(float(v) - 0.04) < 1e-12
        assert getattr(v, "dimnames", None) is None
        assert "vcovmat" in v.cls
        w = mf.vcov(r1, type=ty)
        assert np.ndim(w) == 0 and abs(float(w) - 0.04) < 1e-12


def test_vcov_obs_k2_still_matrix():
    r = _fit()
    assert mf.vcov(r, type="obs").shape == (4, 4)
    assert vcov_mat(r, "obs").shape == (4, 4)
