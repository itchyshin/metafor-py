"""rma_mv(control=dict(optimizer="ucminf")) against R's rma.mv(control = list(optimizer = "ucminf")).

Oracle: tests/ucminf_r_rma_mv.json, written by tests/ucminf_make_rma_mv.R (metafor 5.3-4, ucminf 1.2.3, live R):
the error text where R stops, otherwise the fit, and every call of .ll.rma.mv that ucminf made.  The objective
calls are compared bit for bit where the BLAS is R's (see tests/test_ucminf_r.py)."""
import json
import os

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim, _ucminf

from test_ucminf_r import EXACT

ORACLE = json.load(open(os.path.join(os.path.dirname(__file__), "ucminf_r_rma_mv.json")))


def _fit(name, **ctl):
    control = dict(optimizer="ucminf")
    control.update(ctl)
    if name.startswith("kon"):
        d = mf.load_dataset("dat.konstantopoulos2011")
        kw = dict(method="ML") if name == "kon_ml" else {}
        return mf.rma_mv("yi", "vi", random="~ 1 | district/school", data=d, control=control, **kw)
    d = mf.load_dataset("dat.berkey1998")
    V = np.array(ORACLE["berkey_un"]["V"], dtype=float)
    return mf.rma_mv("yi", V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=d, control=control)


@pytest.fixture
def calls(monkeypatch):
    log = []
    orig = _ucminf.ucminf

    def spy(par, fn, control=None):
        def f(x):
            v = fn(x)
            log.append(np.append(np.array(x, dtype=float), v))
            return v
        return orig(par, f, control=control)

    monkeypatch.setattr(_ucminf, "ucminf", spy)
    return log


@pytest.mark.parametrize("name", ["kon_default"])
def test_ucminf_error_text_is_rs(name, calls):
    case = ORACLE[name]
    with pytest.raises(ValueError) as e:
        _fit(name)
    assert str(e.value) == case["error"]
    if EXACT:
        r = np.array(case["calls"], dtype=float)
        assert len(calls) == len(r) == 161
        assert all(np.array_equal(a, b) for a, b in zip(calls, r))


def test_ucminf_bad_control_is_rs_error(calls):
    with pytest.raises(ValueError) as e:
        _fit("kon_grtol", optcontrol=dict(grtol=1e-5))
    assert str(e.value) == ORACLE["kon_grtol"]["error"]
    assert len(calls) == 0


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_R_ORDER = bool(_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)   # R's arithmetic for rma.mv: the default on arm64 macOS with Accelerate only
_OFF_R_ORDER = pytest.mark.xfail(not _R_ORDER, strict=True, reason=(
    "reference recorded from R on arm64 macOS with Accelerate; off the R-order path (other platforms, or "
    "METAFOR_MV_RLINALG=0) the objective differs in the last bits and ucminf stops at a point that differs from R's by "
    "more than the 1e-10 tolerance (Linux x86-64, kon_ml: 0.057738296864 vs R 0.057738296946, 1.4e-9 relative)"))


@_OFF_R_ORDER
@pytest.mark.parametrize("name", ["kon_ml", "kon_ctl", "berkey_un"])
def test_ucminf_fit_is_rs(name, calls):
    case = ORACLE[name]
    res = _fit(name, **(dict(grtol=1e-4, stepmax=0.5) if name == "kon_ctl" else {}))
    r = np.array(case["calls"], dtype=float)
    if EXACT:
        assert len(calls) == len(r)
        assert all(np.array_equal(a, b) for a, b in zip(calls, r))
    for k in ("sigma2", "tau2", "rho", "beta", "se"):
        if case.get(k) is not None:
            np.testing.assert_allclose(np.ravel(getattr(res, k)), np.ravel(np.array(case[k], dtype=float)),
                                       rtol=1e-10, atol=1e-12)
    np.testing.assert_allclose(float(mf.logLik(res)), case["ll"], rtol=1e-10)
