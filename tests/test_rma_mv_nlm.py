"""rma_mv(control=dict(optimizer="nlm")) against R's rma.mv(control = list(optimizer = "nlm")).

Oracle: tests/nlm_r_rma_mv.json, written by tests/nlm_make_rma_mv.R (metafor 5.3-4, R 4.6.0, live R): the error text
where R stops, otherwise the fit, and every call of .ll.rma.mv that nlm made.  The objective calls are compared bit for
bit where the BLAS is R's (see tests/test_nlm_r.py).  R does not check nlm's code (an unconverged nlm still gives a fit)."""
import json
import os

import numpy as np
import pytest

import metafor as mf
from metafor import _nlm

from test_nlm_r import EXACT

ORACLE = json.load(open(os.path.join(os.path.dirname(__file__), "nlm_r_rma_mv.json")))
CTL = {"kon_default": {}, "kon_ml": {}, "kon_iter": dict(iterlim=3), "kon_ctl": dict(gradtol=1e-4, stepmax=0.5),
       "kon_digits": dict(ndigit=8, steptol=1e-8), "berkey_un": {}}


def _fit(name, **ctl):
    control = dict(optimizer="nlm")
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
    orig = _nlm.nlm

    def spy(f, p, **kw):
        def g(x):
            v = f(x)
            log.append(np.append(np.array(x, dtype=float), v))
            return v
        r = orig(g, p, **kw)
        ret.append(r)
        return r

    monkeypatch.setattr(_nlm, "nlm", spy)
    log.ret = ret
    return log


@pytest.mark.parametrize("name", sorted(CTL))
def test_nlm_fit_is_rs(name, calls):
    case = ORACLE[name]
    assert case["error"] is None
    res = _fit(name, **CTL[name])
    r = np.array(case["calls"], dtype=float)
    if EXACT:
        assert len(calls) == len(r)
        assert all(np.array_equal(a, b) for a, b in zip(calls, r))
        assert calls.ret[0]["code"] == case["nlm"]["code"]
        assert calls.ret[0]["iterations"] == case["nlm"]["iterations"]
        assert calls.ret[0]["minimum"] == case["nlm"]["minimum"]
    for k in ("sigma2", "tau2", "rho", "beta", "se"):
        if case.get(k) is not None:
            np.testing.assert_allclose(np.ravel(getattr(res, k)), np.ravel(np.array(case[k], dtype=float)),
                                       rtol=1e-8, atol=1e-10)
    np.testing.assert_allclose(float(mf.logLik(res)), case["ll"], rtol=1e-10)


def test_nlm_bad_control_is_rs_error(calls):
    with pytest.raises(ValueError) as e:
        _fit("kon_default", foo=1)
    assert str(e.value) == ORACLE["kon_badctl"]["error"]
    assert len(calls) == 0


def test_nlm_no_standin_warning():
    """nlm's controls are honoured, so no 'stand-in' warning is given."""
    import warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _fit("kon_ctl", **CTL["kon_ctl"])
    assert not [x for x in w if "stand-in" in str(x.message)]
