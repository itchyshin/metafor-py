# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_glmm(model="UM.FS", drop00=False) when a study has no events, or only events, in both groups.

Such a study has no finite study effect.  R fits the model with glmer() all the same, and so does this package: the
same sequence of steps on the same data.  Until 22 December 2026 the exact maximum of the likelihood was returned
instead, with a covariance matrix from a finite-difference Hessian that included the flat study effect; the standard
error was then wrong by anything from one percent to nine orders of magnitude (table or-k3-all-events: R
0.3781976019, this package 0.000362367292), depended on the order of the studies, and the call could end in
"Singular matrix".

Oracle: tests/port/data/glmm_umfs_keep00_r534.json (make_glmm_umfs_keep00_oracle.R; R 4.6.0, metafor 5.3-4,
lme4 2.0-1, macOS arm64).  The counts are integers and R's results are stored as hexadecimal doubles, so both sides
work from the same numbers.  Measures OR and IRR, one to three such studies, each table in both study orders, with
and without a moderator, z and t tests, nAGQ 7 and 1, methods ML and FE.

QE.Wld comes from the saturated glm(), whose coefficient for such a study runs off to infinity.  On three of the 15
tables R's own QE.Wld moves by 1.2e-5 to 5.1e-5 (relative) when the studies are reversed; there the comparison
allows three times R's own movement (the largest gap here is 2.2 times, table irr-k5-two-mod reversed: R
3.082896, this package 3.082545), elsewhere 1e-6.

The exact maximum is still what package="glmmTMB" returns.  R's glmmTMB was not available for a comparison, so the
last test only asks that this path gives a finite standard error near glmer()'s and the same one in both orders
(table or-k6-all-events ended in "Singular matrix" before).

Run:  python3 -m pytest tests/port/test_glmm_umfs_keep00_r.py"""
import json
import os
import warnings

import numpy as np
import pytest

from metafor import _glmm_lme4 as L
from metafor.rma_glmm import rma_glmm

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "data", "glmm_umfs_keep00_r534.json")) as _fh:
    O = json.load(_fh)
CASES = [k for k in O if k != "session"]
H = float.fromhex


def _fit(nm):
    d = O[nm]
    kw = {k: (np.array(v, dtype=float).reshape(-1, 1) if k == "mods" else v[0] if k == "measure" else v)
          for k, v in d["d"].items()}
    kw.update({k: v[0] for k, v in dict(d["a"] or {}).items()})
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = rma_glmm(model="UM.FS", drop00=False, **kw)
    return d, res, [str(x.message) for x in w]


def _vec(d, key):
    return np.array([H(z) for z in d["r"][key]])


def _r_order_gap(nm, key):
    """Relative change of R's own result when the studies are given in reverse order."""
    a = _vec(O[nm], key)
    b = _vec(O[nm[:-4] if nm.endswith("-rev") else nm + "-rev"], key)
    return float(np.max(np.abs(a - b) / np.abs(a)))


def test_every_table_has_a_study_without_a_finite_study_effect():
    assert len(CASES) == 30
    for nm in CASES:
        d = O[nm]["d"]
        if d["measure"][0] == "OR":
            flat = [(a + c == 0) or (b + e == 0) for a, b, c, e in zip(d["ai"], d["bi"], d["ci"], d["di"])]
        else:
            flat = [a + c == 0 for a, c in zip(d["x1i"], d["x2i"])]
        assert 1 <= sum(flat) <= 3
    assert abs(H(O["or-k3-all-events"]["r"]["se"][0]) - 0.3781976019) < 1e-10


@pytest.mark.skipif(not L._EXACT, reason="R's values are matched on the exact glmer path (default on macOS arm64) only")
@pytest.mark.parametrize("nm", CASES)
def test_umfs_with_a_kept_double_zero_study_equals_r(nm):
    d, res, _ = _fit(nm)
    assert res.k == d["k"][0]
    for key, got, rtol in (("beta", res.beta, 1e-9), ("se", res.se, 1e-9), ("zval", res.zval, 1e-9),
                           ("ci.lb", res.ci_lb, 1e-9), ("ci.ub", res.ci_ub, 1e-9), ("pval", res.pval, 1e-8),
                           ("QM", res.QM, 1e-9), ("QMp", res.QMp, 1e-8), ("QE.LRT", res.QE_LRT, 1e-8),
                           ("QE.Wld", res.QE_Wld, max(1e-6, 3 * _r_order_gap(nm, "QE.Wld")))):
        np.testing.assert_allclose(np.ravel(got), _vec(d, key), rtol=rtol, err_msg=key)
    np.testing.assert_allclose(res.tau2, _vec(d, "tau2")[0], rtol=1e-9, atol=1e-12, err_msg="tau2")


@pytest.mark.parametrize("nm", [c for c in CASES if not c.endswith("-rev")])
def test_the_standard_error_does_not_depend_on_the_study_order(nm):
    """Holds on every platform: R moves by at most 3e-5 (relative) when the studies are reversed."""
    _, a, _ = _fit(nm)
    _, b, _ = _fit(nm + "-rev")
    np.testing.assert_allclose(np.ravel(a.se), np.ravel(b.se), rtol=1e-3)
    np.testing.assert_allclose(np.ravel(a.beta), np.ravel(b.beta), rtol=1e-3, atol=1e-6)


@pytest.mark.skipif(not L._EXACT, reason="off the exact glmer path the maximum of the likelihood is returned, and said so")
@pytest.mark.parametrize("nm", CASES)
def test_no_message_about_the_maximum_of_the_likelihood(nm):
    _, _, msgs = _fit(nm)
    assert not [m for m in msgs if "maximum of the likelihood" in m]


@pytest.mark.parametrize("nm", ["or-k3-all-events", "or-k6-all-events", "or-k8-het-one", "irr-k6-one"])
def test_the_exact_maximum_leaves_the_flat_study_effect_out_of_the_hessian(nm):
    d = O[nm]
    out = []
    for n in (nm, nm + "-rev"):
        kw = {k: (v[0] if k == "measure" else v) for k, v in O[n]["d"].items()}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out.append(rma_glmm(model="UM.FS", drop00=False, control=dict(package="glmmTMB"), **kw))
    a, b = out
    assert np.all(np.isfinite(a.se)) and np.all(np.isfinite(b.se))
    np.testing.assert_allclose(a.se, b.se, rtol=1e-6)
    np.testing.assert_allclose(a.se, _vec(d, "se"), rtol=2e-3)      # nAGQ = 1 against glmer()'s nAGQ = 7
