"""rma_uni(scale=..., control=dict(optimizer="nlm")) against R's rma(..., scale=, control = list(optimizer = "nlm")).

Oracle: tests/oracle_rmals_nlm/oracle.json, written by make_oracle.R there (metafor 5.3-4, R 4.6.0, macOS arm64, live R, hex floats):
every call of .ll.rma.ls (those nlm made, then those of the Hessian), what nlm returned, and the fit; the error text where R stops.
R runs nlm(p=c(beta.init, alpha.init), .ll.rma.ls, <name=value of optcontrol>) and does not check nlm's code.  Where the BLAS is R's
(macOS arm64, the R-order switch on) the calls and the estimates are compared bit for bit; elsewhere alpha, beta, tau2 at 1e-4."""
import json
import os
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim as mvo
from metafor import _nlm

from test_nlm_r import EXACT as _NLM_EXACT

_H = os.path.dirname(os.path.abspath(__file__))
_O = {c["id"]: c for c in json.load(open(os.path.join(_H, "oracle_rmals_nlm", "oracle.json")))}
EXACT = bool(_NLM_EXACT and mvo._R_LINALG and mvo._DEFAULT_R_LINALG)
_NAN = float("nan")
_ARGS = {   # id -> (arguments, control entries besides the optimizer), as given to R
    "bcg_mods_ablatc_REML": (dict(mods="~ ablatc", scale="~ ablatc", method="REML"), {}),
    "bcg_ablatc_REML": (dict(scale="~ ablatc", method="REML"), {}),
    "bcg_ablatc_alloc_ML": (dict(scale="~ ablatc + alloc", method="ML"), {}),
    "d16_x1_x2_REML": (dict(scale="~ x1 + x2", method="REML"), {}),
    "bcg_iterlim3": (dict(mods="~ ablatc", scale="~ ablatc", method="REML"), dict(iterlim=3)),
    "bcg_gradtol_stepmax": (dict(mods="~ ablatc", scale="~ ablatc", method="REML"), dict(gradtol=1e-4, stepmax=0.5)),
    "bcg_ndigit_steptol": (dict(mods="~ ablatc", scale="~ ablatc", method="REML"), dict(ndigit=8, steptol=1e-8)),
    "bcg_badctl": (dict(mods="~ ablatc", scale="~ ablatc", method="REML"), dict(foo=1)),
    "bcg_optbeta": (dict(mods="~ ablatc", scale="~ ablatc", method="ML", optbeta=True), {}),
    "bcg_alpha_fixed": (dict(scale="~ ablatc", method="REML", alpha=[_NAN, 0.0]), {}),
    "bcg_alpha_bounds": (dict(scale="~ ablatc", method="REML"), dict(alpha_min=-5, alpha_max=5)),
    "bcg_knha": (dict(mods="~ ablatc", scale="~ ablatc", method="REML", test="knha"), {}),
}
_FITS = sorted(k for k in _ARGS if "error" not in _O[k])
_DATA = {}


def _h(v):
    return np.array([_NAN if x in ("NA", "NaN") else float.fromhex(x) for x in v], dtype=float)


def _csv(name):
    if name not in _DATA:
        a = np.genfromtxt(os.path.join(_H, "oracle_rmals_s1", name + ".csv"), delimiter=",", names=True, dtype=None, encoding="utf-8")
        _DATA[name] = {k: np.asarray(a[k]) for k in a.dtype.names}
    return _DATA[name]


def _fit(cid):
    args, ctl = _ARGS[cid]
    d = _csv(_O[cid]["data"])
    control = dict(optimizer="nlm")
    control.update(ctl)
    return mf.rma_uni(yi=d["yi"], vi=d["vi"], data=d, control=control, **args)


class _Log(list):
    ret = None


@pytest.fixture
def calls(monkeypatch):
    log, ret = _Log(), []
    orig = _nlm.nlm

    def spy(f, p, **kw):
        def g(x):
            log.append(np.array(x, dtype=float))
            return f(x)
        r = orig(g, p, **kw)
        ret.append(r)
        return r

    monkeypatch.setattr(_nlm, "nlm", spy)
    log.ret = ret
    return log


@pytest.mark.parametrize("cid", _FITS)
def test_ls_nlm_is_rs_nlm(cid, calls):
    """R's nlm is run once on R's vector; where the arithmetic is R's, its calls, code, iterations and minimum are R's bit for bit."""
    c = _O[cid]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _fit(cid)
    assert len(calls.ret) == 1, "nlm was not run (stand-in optimizer?)"
    r = calls.ret[0]
    assert len(r["estimate"]) == len(_h(c["nlm_estimate"]))
    if EXACT:
        Rtr = [_h(s.split(",")) for s in c["trace"][:c["ncalls_nlm"][0]]]
        n = min(len(calls), len(Rtr))
        first = next((i for i in range(n) if not np.array_equal(calls[i], Rtr[i])), None)
        assert first is None, f"call {first} of {len(Rtr)} differs: {calls[first]} vs R {Rtr[first]}"
        assert len(calls) == len(Rtr)
        assert r["code"] == c["nlm_code"][0]
        assert r["iterations"] == c["nlm_iterations"][0]
        assert r["minimum"] == _h(c["nlm_minimum"])[0]
        assert np.array_equal(r["estimate"], _h(c["nlm_estimate"]))
    else:  # pragma: no cover
        assert r["code"] in (1, 2, 3, 4, 5)


@pytest.mark.parametrize("cid", _FITS)
def test_ls_nlm_fit_is_rs(cid):
    """The fit: bit for bit where the arithmetic is R's (alpha, beta, tau2, va, H; se, zval, vb at 1e-12); alpha, beta, tau2 at 1e-4 elsewhere."""
    c = _O[cid]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = _fit(cid)
    got = dict(alpha=m.alpha, beta=m.beta, tau2=m.tau2, va=m.va, se_alpha=m.se_alpha, zval_alpha=m.zval_alpha, se=m.se, vb=m.vb, H=m.H)
    for k, v in got.items():
        r = _h(c[k])
        v = np.ravel(np.asarray(v, dtype=float), order="F")
        assert v.shape == r.shape or (k == "H" and not EXACT), k   # the opt-out path keeps the Hessian of the free coefficients only
        if EXACT and k in ("alpha", "beta", "tau2", "va", "H"):
            assert np.array_equal(v, r, equal_nan=True), f"{k}: {v} vs R {r}"
        elif EXACT:
            np.testing.assert_allclose(v, r, rtol=1e-12, atol=0, equal_nan=True, err_msg=k)
        elif k in ("alpha", "beta", "tau2") and cid != "d16_x1_x2_REML":
            # without R's arithmetic the Hessian (va, se) is not R's to more than 3 digits and the flat d16 likelihood stops elsewhere
            np.testing.assert_allclose(v, r, rtol=1e-4, atol=1e-6, equal_nan=True, err_msg=k)
    if EXACT or cid != "d16_x1_x2_REML":
        np.testing.assert_allclose(float(mf.logLik(m)), _h(c["ll"])[0], rtol=1e-12 if EXACT else 1e-8)


def test_ls_nlm_bad_control_is_rs_error(calls):
    """A control name nlm() does not have goes on to .ll.rma.ls() in R: the try-error of the optimization."""
    with pytest.raises(ValueError) as e:
        _fit("bcg_badctl")
    assert str(e.value) == _O["bcg_badctl"]["error"]
    assert len(calls) == 0


def test_ls_nlm_no_standin_warning():
    """nlm is R's routine here, so no 'not available' warning is given."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _fit("bcg_mods_ablatc_REML")
    assert not [x for x in w if "not available" in str(x.message)]
