# SPDX-License-Identifier: GPL-2.0-or-later
"""PYFIX18: selmodel likelihood arithmetic, Rsolnp, conv_fivenum(method="qe") skewness-test carry-over and L-BFGS-B,
against fresh R output (R 4.6.0 arm64 macOS, metafor 5.3-4, Rsolnp 2.0.1, estmeansd 1.0.1).

Oracles: oracle_pyfix18/pyfix18.json (R with its default BLAS on this Mac, Apple vecLib) and
oracle_pyfix18/pyfix18_refblas.json (the same R linked to R's reference BLAS), both made by
oracle_pyfix18/make_pyfix18.R.  Every input is new in this round.

What is checked
* selmodel continuous types (negexp, logistic two-sided, power, beta, halfnorm "less", negexppow, halfnorm ML): the
  negative log-likelihood at R's own evaluation points (optimiser and Hessian steps) equals R's value bit for bit on
  arm64 macOS, and the numDeriv Hessian at R's estimates equals R's Hessian.  Elsewhere (other libm) 1e-13 / finite.
* conv_fivenum(method="qe", test=TRUE): R's carry-over of test=TRUE after a skipped row with negative values.
* standalone Rsolnp::solnp problems (equality, inequality, bounds): solution and objective.
* L-BFGS-B (estmeansd's log-normal quantile fit, PYFIX17-VERIFY row 0): bitwise R's evaluation trace with the reference
  BLAS (48 evaluations); R with vecLib takes 57 (documented difference, not reproducible).
* stepcon fits whose solnp path depends on the BLAS: compare documented optimizer endpoints and check the
  likelihood separately at the equal-delta profile optimum. The bcg ML fit uses R's exact start values.
"""
import json
import os
import platform
import sys
import warnings

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor._selmodel as SM  # noqa: E402
import metafor._solnp as SO  # noqa: E402
from metafor import _mv_optim, _numderiv  # noqa: E402
from metafor_estmeansd._estmeansd import _qlnorm  # noqa: E402
from metafor._lbfgsb import optim_lbfgsb  # noqa: E402
from metafor._solnp import solnp  # noqa: E402
from metafor.conv import conv_fivenum  # noqa: E402
from metafor.rma_uni import rma_uni  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix18", "pyfix18.json")) as fh:
    O = json.load(fh)
with open(os.path.join(HERE, "oracle_pyfix18", "pyfix18_refblas.json")) as fh:
    OREF = json.load(fh)

BITWISE = platform.system() == "Darwin" and platform.machine() == "arm64"


def _hx(v):
    v = v if isinstance(v, list) else [v]
    return np.array([float.fromhex(t) for t in v])


def _arr(v):
    v = v if isinstance(v, list) else [v]
    return np.array([np.nan if x is None else x for x in v], dtype=float)


class _Stop(BaseException):
    pass


def _ctx_for(fn_name, res, args):
    """The likelihood context selmodel builds (captured at its first likelihood call)."""
    cap = {}
    orig = getattr(SM, fn_name)

    def grab(par, ctx, *a, **k):
        cap["ctx"] = ctx
        raise _Stop

    setattr(SM, fn_name, grab)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            SM.selmodel(res, **args)
    except _Stop:
        pass
    finally:
        setattr(SM, fn_name, orig)
    return cap["ctx"], orig


# ---- (1) continuous selection-model likelihood ---------------------------------------------------------------

LL = O["ll"]


def _ll_setup(cid):
    m = LL[cid]
    res = rma_uni(yi=np.array(m["yi"], float), vi=np.array(m["vi"], float), method=m["method"])
    ctx, llf = _ctx_for("_ll_cont", res, dict(m["args"]))
    return m, ctx, llf


def _ll_at(llf, ctx, e):
    return llf(_hx(e["par"]), ctx, e["dt"], e["tt"], float(_arr(e["tau2_arg"])[0]), _arr(e["beta_arg"]),
               _arr(e["delta_arg"]))


@pytest.mark.parametrize("cid", list(LL))
def test_cont_loglik_at_r_points(cid):
    m, ctx, llf = _ll_setup(cid)
    pts = m["opt"] + m["hes"]
    assert len(pts) > 20
    nbit = 0
    for e in pts:
        v, r = _ll_at(llf, ctx, e), float.fromhex(e["value"])
        if not np.isfinite(r):
            assert v == r or (np.isnan(v) and np.isnan(r)), (cid, v, r)
            nbit += 1
            continue
        if BITWISE:
            # bitwise at all points but a few (3 of 162 in bang/negexppow, 5 of 114 in mol_ml/halfnorm), which are 1-2
            # ulps off; the remaining source is the quadrature (scipy's QUADPACK vs R's integrate.c)
            assert abs(v - r) <= 2 * np.spacing(abs(r)), (cid, e["par"], v.hex(), e["value"])
            nbit += v == r
        else:
            assert abs(v - r) <= 1e-13 * abs(r)
    if BITWISE:
        assert nbit >= 0.95 * len(pts), (nbit, len(pts))


@pytest.mark.parametrize("cid", list(LL))
def test_cont_hessian_at_r_estimates(cid):
    m, ctx, llf = _ll_setup(cid)
    h0 = m["hes"][0]
    tau2_hes, beta_hes, delta_hes = float(_arr(h0["tau2_arg"])[0]), _arr(h0["beta_arg"]), _arr(h0["delta_arg"])
    x = _hx(m["hessian_x"])
    H = _numderiv.hessian_by_pack(lambda z: llf(z, ctx, False, False, tau2_hes, beta_hes, delta_hes), x,
                                  "numDeriv", {}, r=6)
    HR = np.array(m["H"], float)
    if BITWISE:
        # equal bit for bit where the likelihood is (5 of 7 cases); 1e-10 where a few points are 1-2 ulps off
        np.testing.assert_allclose(H, HR, rtol=1e-9, atol=0)
    else:
        # numDeriv's Richardson steps (down to about 1e-4 * |x| / 32) amplify last-bit differences of the libm
        assert np.all(np.isfinite(H))


# ---- (2) conv_fivenum qe: skewness-test carry-over ------------------------------------------------------------

FV = O["fivenum"]


@pytest.mark.parametrize("key", list(FV))
def test_fivenum_qe_carryover(key):
    c = FV[key]
    inp = {k: _arr(v) for k, v in c["input"].items()}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = conv_fivenum(min=inp["min"], q1=inp["q1"], median=inp["median"], q3=inp["q3"], max=inp["max"],
                         n=inp["n"], method="qe", test=c["test"])
    for nm in ("mean", "sd"):
        e, g = _arr(c[nm]), np.asarray(r[nm], float)
        assert np.array_equal(np.isnan(e), np.isnan(g)), (key, nm, g, e)
        m = ~np.isnan(e)
        # qe goes through optim(L-BFGS-B), whose path differs between R's vecLib and the reference BLAS (see below)
        np.testing.assert_allclose(g[m], e[m], rtol=1e-6, atol=1e-12)


def test_fivenum_carryover_changes_the_answer():
    """The test=TRUE table differs from test=FALSE only through the carried-over test (rows 2 of the first case)."""
    a, b = FV["neg_sig_then_skewed/TRUE"], FV["neg_sig_then_skewed/FALSE"]
    assert a["mean"][1] is None and b["mean"][1] is not None


# ---- (3) standalone solnp -------------------------------------------------------------------------------------

SOLNP = {
    "ineq1": dict(pars=[0.5, 0.5], fun=lambda x: (x[0] - 1) ** 2 + (x[1] - 2) ** 2, ineqfun=lambda x: [x[0] + x[1]],
                  ineqLB=[0], ineqUB=[2]),
    "eq1": dict(pars=[1, 0, 0], fun=lambda x: x[0] ** 2 + 2 * x[1] ** 2 + 3 * x[2] ** 2, eqfun=lambda x: [sum(x)],
                eqB=[1]),
    "powell": dict(pars=[-2, 2, 2, -1, -1], fun=lambda x: np.exp(x[0] * x[1] * x[2] * x[3] * x[4]),
                   eqfun=lambda x: [np.sum(x ** 2), x[1] * x[2] - 5 * x[3] * x[4], x[0] ** 3 + x[1] ** 3],
                   eqB=[10, 0, -1]),
    "dec": dict(pars=[0, 0.9, 0.8, 0.7],
                fun=lambda x: (x[0] - 0.3) ** 2 + np.sum((x[1:4] - np.array([0.5, 0.9, 0.95])) ** 2) + 0.1 * np.sum(x ** 4),
                ineqfun=lambda x: -np.diff(x[1:4]), ineqLB=[0, 0], ineqUB=[1, 1]),
    "bnd": dict(pars=[-1.2, 1], fun=lambda x: 100 * (x[1] - x[0] ** 2) ** 2 + (1 - x[0]) ** 2, LB=[-2, -2],
                UB=[0.8, 2]),
    "ineqbnd": dict(pars=[1, 1, 1], fun=lambda x: (x[0] - 2) ** 2 + (x[1] - 1) ** 2 + x[2] ** 2 + x[0] * x[2],
                    ineqfun=lambda x: [x[0] * x[1], x[0] + x[2]], ineqLB=[0.5, -1], ineqUB=[1.5, 1], LB=[0, 0, -2],
                    UB=[3, 3, 2]),
}


@pytest.mark.parametrize("name", list(SOLNP))
def test_solnp_standalone(name):
    r = O["solnp"][name]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        o = solnp(**SOLNP[name])
    assert o["convergence"] == r["conv"]
    np.testing.assert_allclose(o["pars"], r["pars"], rtol=0, atol=1e-6)
    assert abs(o["values"][-1] - r["value"]) <= 1e-10 * max(1.0, abs(r["value"]))
    # the finite-difference line search reacts to last-bit differences in the linear algebra: counts within 5
    assert abs(o["nfuneval"] - r["nfun"]) <= 5


# ---- (4) L-BFGS-B: reference BLAS bitwise, vecLib documented --------------------------------------------------

def test_lbfgsb_row0_trace_matches_reference_blas_r():
    ref, vec = OREF["lbfgsb_row0"], O["lbfgsb_row0"]
    assert vec["counts"] == [57, 57] and ref["counts"] == [48, 48]       # R itself: vecLib 57, reference BLAS 48
    p, q = [1 / 1000, 0.5, 1 - 1 / 1000], [0.01, 0.5, 100]
    ev = []

    def f(th):
        v = 0.0
        for pi, qi in zip(p, q):
            t = _qlnorm(pi, float(th[0]), float(th[1])) - qi
            v += t * t
        ev.append(list(th) + [v])
        return v

    o = optim_lbfgsb(f, _hx(ref["start"]), lower=_hx(ref["lower"]), upper=_hx(ref["upper"]))
    assert list(o["counts"]) == ref["counts"] and o["message"] == ref["message"]
    if BITWISE:
        assert [list(_hx(t.split()) if isinstance(t, str) else _hx(t)) for t in ref["trace"]] == ev
        assert float(o["value"]) == float.fromhex(ref["value"])
    else:
        assert abs(float(o["value"]) - float.fromhex(ref["value"])) <= 1e-10


# ---- (5)-(7) stepcon and the BLAS ------------------------------------------------------------------------------

SC, SCREF = O["stepcon"], OREF["stepcon"]


def test_r_itself_depends_on_blas():
    """Documentation of the oracle: R's own stepcon answers change with the BLAS."""
    assert abs(SC["leh/3"]["LRT.tau2"] - SCREF["leh/3"]["LRT.tau2"]) > 10
    assert abs(SC["bang/3"]["LRT.tau2"] - SCREF["bang/3"]["LRT.tau2"]) > 5
    assert abs(SC["mcd/two"]["delta"][1] - SCREF["mcd/two"]["delta"][1]) > 0.01
    assert abs(SC["cur/less"]["ll"] - SCREF["cur/less"]["ll"]) > 5e-4


def _stepcon_py(cid):
    m = SC[cid]
    res = rma_uni(yi=np.array(m["yi"], float), vi=np.array(m["vi"], float), method=m["method"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return SM.selmodel(res, **dict(m["args"]))


@pytest.mark.skipif(not BITWISE, reason="solnp path is platform-fragile; checked where the oracle was made")
@pytest.mark.parametrize("cid", ["mcd/two", "cur/less"])
def test_stepcon_profile_optimum_improves_on_r_endpoint(cid):
    m = SC[cid]
    prof = O["profile"][cid]
    fit = rma_uni(yi=np.array(m["yi"], float), vi=np.array(m["vi"], float), method=m["method"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = SM.selmodel(fit, **m["args"], delta=[1, prof["d"], prof["d"]], skiphes=True, skiphet=True)
    assert prof["ll"] > SC[cid]["ll"] + 1e-5 and prof["ll"] > SCREF[cid]["ll"] + 1e-5
    assert abs(r.ll - prof["ll"]) <= 1e-7 * abs(prof["ll"])
    assert abs(r.delta[1] - prof["d"]) <= 1e-4 and abs(r.delta[2] - prof["d"]) <= 1e-4
    if _mv_optim._R_LINALG:
        # The tiny difference in the ML start puts mcd/two on the reference-BLAS endpoint.
        endpoint = SCREF[cid] if cid == "mcd/two" else SC[cid]
        fitted = _stepcon_py(cid)
        assert abs(fitted.ll - endpoint["ll"]) <= 1e-7 * abs(endpoint["ll"])
        assert abs(fitted.delta[1] - endpoint["delta"][1]) <= 1e-4
        assert abs(fitted.delta[2] - endpoint["delta"][2]) <= 1e-4


@pytest.mark.skipif(not BITWISE, reason="the tau^2 = 0 refit is platform-fragile; checked where the oracle was made")
@pytest.mark.parametrize("cid", ["leh/3", "bang/3"])
def test_stepcon_refit_matches_backend_r_value(cid):
    r = _stepcon_py(cid)
    assert abs(r.ll - SC[cid]["ll"]) <= 1e-9 * abs(SC[cid]["ll"])
    reference = SC if _mv_optim._R_LINALG else SCREF
    want = reference[cid]["LRT.tau2"]
    assert abs(r.LRT_tau2 - want) <= 1e-4 * want


def test_stepcon_bcg_ml3_from_r_start():
    """With R's exact start values (the rma() fit differs from R's by 1-2 ulps), Python's solnp reaches R's fit."""
    b = O["bcg_ml3"]
    res = rma_uni(yi=np.array(b["yi"], float), vi=np.array(b["vi"], float), method="ML")
    assert abs(float(res.beta[0]) - _hx(b["rma_beta"])[0]) <= 4 * np.spacing(abs(_hx(b["rma_beta"])[0]))
    start = _hx(b["start"])
    orig = SO.solnp
    used = {}

    def first_from_r(pars, fun, **kw):
        if not used:
            used["x"] = True
            pars = start.copy()
        return orig(pars, fun, **kw)

    SO.solnp = first_from_r
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = SM.selmodel(res, type="stepcon", steps=[0.05, 0.5, 1])
    finally:
        SO.solnp = orig
    assert abs(r.ll - b["ll"]) <= 1e-8 * abs(b["ll"])
    # delta[3] is weakly determined near the bound delta[2] = 1 (R itself: vecLib 0.689469, reference BLAS 0.689454)
    np.testing.assert_allclose(r.delta, b["delta"], rtol=0, atol=5e-4)
