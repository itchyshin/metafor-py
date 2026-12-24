"""rma_mv(control=dict(optimizer="nloptr")) against R's rma.mv(control = list(optimizer = "nloptr")).

Oracle: tests/nlopt_r_rma_mv.json, written by tests/nlopt_make_rma_mv.R (metafor 5.3-4, nloptr 2.2.1, R 4.6.0, live R): the
error text where R stops, otherwise the fit, and every call of .ll.rma.mv that nloptr made.  The objective calls are compared
bit for bit (the optimiser is plain double arithmetic; the objective is metafor's own, which is compared to R's by the fits
and the logLik).  R's .chkopt() adds algorithm = "NLOPT_LN_BOBYQA" and ftol_rel = 1e-8 when absent and .chkconv() accepts
nloptr's status 1 to 4 only."""
import json
import math
import os
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim, _nlopt

ORACLE = json.load(open(os.path.join(os.path.dirname(__file__), "nlopt_r_rma_mv.json")))
CTL = {"kon_default": {}, "kon_ml": {}, "kon_ftol": dict(ftol_rel=1e-4), "kon_xtol": dict(xtol_rel=1e-6, maxeval=500),
       "kon_bobyqa_named": dict(algorithm="NLOPT_LN_BOBYQA", ftol_rel=1e-6),
       "kon_xtolabs": dict(xtol_abs=[1e-5] * 6, xtol_rel=0, maxeval=400),
       "kon_stopval": dict(stopval=-1e9, ftol_rel=0, xtol_rel=1e-10, maxeval=300), "berkey_un": {}}


def _num(v):
    return {"NaN": math.nan, "Inf": math.inf, "-Inf": -math.inf}.get(v, v) if isinstance(v, str) else float(v)


def _fit(name, **ctl):
    control = dict(optimizer="nloptr")
    control.update(ctl)
    if name.startswith("kon"):
        d = mf.load_dataset("dat.konstantopoulos2011")
        kw = dict(method="ML") if name == "kon_ml" else {}
        return mf.rma_mv("yi", "vi", random="~ 1 | district/school", data=d, control=control, **kw)
    d = mf.load_dataset("dat.berkey1998")
    V = np.array(ORACLE["berkey_un"]["V"], dtype=float)
    return mf.rma_mv("yi", V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=d, control=control)


class _Log(list):
    ret = None


@pytest.fixture
def calls(monkeypatch):
    log, ret = _Log(), []
    orig = _nlopt.nloptr_bobyqa

    def spy(x0, fun, lb=None, ub=None, opts=None):
        def g(x):
            v = fun(x)
            log.append(np.append(np.array(x, dtype=float), v))
            return v
        r = orig(x0, g, lb, ub, opts)
        ret.append(r)
        return r

    monkeypatch.setattr(_nlopt, "nloptr_bobyqa", spy)
    log.ret = ret
    return log


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_R_ORDER = bool(_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)   # R's arithmetic for rma.mv: the default on arm64 macOS with Accelerate only
_OFF_R_ORDER = pytest.mark.xfail(not _R_ORDER, strict=True, reason=(
    "evaluation trace recorded from R on arm64 macOS with Accelerate; off the R-order path (other platforms, or "
    "METAFOR_MV_RLINALG=0) the objective differs in the last bits, so bobyqa's points differ bit for bit from the 16th "
    "evaluation on (Linux x86-64: 192 of 318 values for kon_default; kon_stopval takes 162 evaluations where R has 161)"))
_OFF_R_ORDER_IDS = {"kon_bobyqa_named", "kon_default", "kon_ftol", "kon_ml", "kon_stopval", "kon_xtol", "kon_xtolabs"}   # berkey_un agrees


@pytest.mark.parametrize("name", [pytest.param(n, marks=_OFF_R_ORDER) if n in _OFF_R_ORDER_IDS else n for n in sorted(CTL)])
def test_nloptr_fit_is_rs(name, calls):
    case = ORACLE[name]
    assert case["error"] is None
    res = _fit(name, **CTL[name])
    r = np.array([[_num(a) for a in row] for row in case["calls"]], dtype=float)
    assert len(calls) == len(r)
    # R's .ll.rma.mv is the same function of its argument, so the iterates are bit-equal to R's while the values may differ by
    # rounding of the likelihood itself; the fit's values are compared to R's below
    np.testing.assert_array_equal(np.array(calls)[:, :-1].view(np.int64), r[:, :-1].view(np.int64))
    assert calls.ret[0]["status"] == case["nloptr"]["status"]
    assert calls.ret[0]["iterations"] == case["nloptr"]["iterations"]
    for k in ("sigma2", "tau2", "rho", "beta", "se"):
        if case.get(k) is not None:
            np.testing.assert_allclose(np.ravel(getattr(res, k)), np.ravel(np.array(case[k], dtype=float)),
                                       rtol=1e-8, atol=1e-10)
    np.testing.assert_allclose(float(mf.logLik(res)), case["ll"], rtol=1e-10)


def test_nloptr_maxeval_is_rs_error(calls):
    """nloptr stops at maxeval (status 5): R's .chkconv() stops with this text."""
    with pytest.raises(ValueError) as e:
        _fit("kon_default", maxeval=20)
    assert str(e.value) == ORACLE["kon_maxeval"]["error"]
    assert len(calls) == len(ORACLE["kon_maxeval"]["calls"])


def test_nloptr_unknown_control_name_is_ignored_as_in_r(calls):
    """R passes it to nloptr, which ignores it: same fit, same calls."""
    _fit("kon_default", foo=1)
    assert ORACLE["kon_badctl"]["error"] is None and len(calls) == len(ORACLE["kon_badctl"]["calls"])


def test_nloptr_other_algorithm_is_not_implemented():
    with pytest.raises(NotImplementedError):
        _fit("kon_default", algorithm="NLOPT_LN_NELDERMEAD")


def test_nloptr_no_standin_warning():
    """nloptr's controls are honoured, so no 'stand-in' warning is given."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _fit("kon_ftol", ftol_rel=1e-4)
    assert not [x for x in w if "stand-in" in str(x.message)]
