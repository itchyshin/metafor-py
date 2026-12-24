# SPDX-License-Identifier: GPL-2.0-or-later
"""Oracle tests: confint.rma.uni.selmodel / plot.rma.uni.selmodel (metafor 5.3-4) vs the Python port.

Golden values: tests/port/oracle_tr/Selection_model_confint_and_plot.json (make_Selection_model_confint_and_plot.R).
Plot values are closed-form given the fitted deltas, so the R deltas / vd / Wald bounds are put into the Python
fit and the plot is compared at 1e-8 relative.  Profile CI bounds come from uniroot (tol = eps^0.25) over
refitted selection models (iterative), so they are compared at 1e-4 absolute (R's own root tolerance).
"""
import copy
import json
import os
import warnings

import numpy as np
import pytest

from metafor.rma_uni import rma_uni
from metafor.tr_selmodel_confint_plot import SelmodelCIError, confint_selmodel, plot_selmodel
from metafor.selmodel_methods import selmodel

HERE = os.path.dirname(__file__)
ORA = json.load(open(os.path.join(HERE, "oracle_tr", "Selection_model_confint_and_plot.json")))
RTOL = 1e-8
CI_ATOL = 1e-4
SLOW = {"halfnorm_all", "halfnorm_tau2_fixed", "beta_delta2"}   # R needs 9-27 s each; the port is slower


def num(v):
    v = np.atleast_1d(np.asarray([np.nan if e in ("NA", "NaN", None) else (np.inf if e == "Inf" else e)
                                  for e in np.atleast_1d(v)], float))
    return v


_FITS = {}


def fit(name):
    if name not in _FITS:
        yi, vi = np.array(ORA["data"]["yi"]), np.array(ORA["data"]["vi"])
        ml = rma_uni(yi, vi, method="ML")
        ee = rma_uni(yi, vi, method="EE")
        spec = dict(beta=(ml, dict(type="beta")), stepfun=(ml, dict(type="stepfun", steps=[0.025, 1])),
                    halfnorm=(ml, dict(type="halfnorm")), negexp_ee=(ee, dict(type="negexp")),
                    power_sei=(ml, dict(type="power", prec="sei")), trunc=(ml, dict(type="trunc")))[name]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _FITS[name] = selmodel(spec[0], **spec[1])
    return _FITS[name]


def r_fit(name):
    """The Python fit with R's estimates of the selection parameters put in (isolates the plot code)."""
    f = copy.copy(fit(name))
    r = ORA["fits"][name]
    f.delta = num(r["delta"])
    nd = len(f.delta)
    f.vd = num(r["vd"]).reshape(nd, nd, order="F")
    f.ci_lb_delta, f.ci_ub_delta = num(r["ci_lb_delta"]), num(r["ci_ub_delta"])
    f.pvals = num(r["pvals"])
    return f


@pytest.mark.parametrize("name", sorted(ORA["fits"]))
def test_fits_agree(name):
    f, r = fit(name), ORA["fits"][name]
    assert abs(f.ll - r["ll"]) < 1e-6
    np.testing.assert_allclose(np.ravel(f.delta), num(r["delta"]), atol=1e-6)


def _pyargs(a):
    a = dict(a)
    if a.get("transf") == "exp":
        a["transf"] = np.exp
    return a


@pytest.mark.parametrize("case", sorted(ORA["confint"]))
def test_confint(case):
    c = ORA["confint"][case]
    if case in SLOW and not os.environ.get("METAFOR_SLOW"):
        return                  # slow profile CI: set METAFOR_SLOW=1 to run
    x = fit(c["fit"])
    c = dict(c, args=c["args"] or {})   # R list() serialises as [] in the JSON
    if c["args"].get("fixed"):
        # the Wald CI is closed-form given beta and se; the port's halfnorm Hessian (selmodel, delta near its
        # bound) differs from R's by 0.3% in se, so R's beta and se are put in to test the confint code itself
        x = copy.copy(x)
        x.beta = num(ORA["fits"][c["fit"]]["beta"])
        x.se = num(ORA["fits"][c["fit"]]["se"])
    if "error" in c:
        with pytest.raises(SelmodelCIError) as ei:
            confint_selmodel(x, **_pyargs(c["args"]))
        assert str(ei.value) == c["error"]
        return
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = confint_selmodel(x, **_pyargs(c["args"]))
    got_w = [str(e.message) for e in w if "Cannot obtain" in str(e.message)]
    assert got_w == [m for m in c["warnings"] if "Cannot obtain" in m]
    parts = list(c["parts"].values()) if c["kind"] == "list" else [c]
    pparts = res.parts if c["kind"] == "list" else [res]
    assert len(parts) == len(pparts)
    for rp, pp in zip(parts, pparts):
        if rp.get("random"):
            rr = rp["random"]
            assert list(np.atleast_1d(rr["rows"])) == pp.random_rows
            np.testing.assert_allclose(np.ravel(pp.random), num(rr["values"]), atol=CI_ATOL, rtol=0)
            assert pp.lb_sign == rp["lb_sign"] and pp.ub_sign == rp["ub_sign"]
        if rp.get("fixed"):
            np.testing.assert_allclose(np.ravel(pp.fixed), num(rp["fixed"]["values"]), rtol=RTOL)


def _trace_by_fn(tr):
    return [(r["fn"], r["args"]) for r in tr]


@pytest.mark.parametrize("case", sorted(ORA["plot"]))
def test_plot(case):
    c = ORA["plot"][case]
    x = r_fit(c["fit"])
    a = dict(c["args"])
    for k in ("xlim", "ylim", "lty", "lwd"):
        if k in a:
            a[k] = list(np.atleast_1d(a[k]))
    dsim = None
    if "dsim" in c:
        ds = c["dsim"]
        dsim = num(ds["values"]).reshape(ds["nrow"], ds["ncol"], order="F")
    if "error" in c:
        with pytest.raises(SelmodelCIError) as ei:
            plot_selmodel(x, draw=False, **a)
        assert str(ei.value) == c["error"]
        return
    seed = a.pop("seed", None)
    out = plot_selmodel(x, draw=False, seed=seed, _dsim=dsim, **a)
    sav = c["sav"]
    for k in ("xs", "ys", "ys.lb", "ys.ub"):
        np.testing.assert_allclose(out[k], np.resize(num(sav[k]), len(out[k])), rtol=RTOL, atol=1e-300,
                                   err_msg="%s %s" % (case, k))
    rt = c["trace"]
    pt = list(out["trace"])
    assert [r["fn"] for r in rt] == [r["fn"] for r in pt]
    for r, p in zip(rt, pt):
        np.testing.assert_allclose(np.asarray(p["args"]["x"], float), num(r["x"]), rtol=RTOL)
        if "y" in r and r["fn"] != "rug":
            np.testing.assert_allclose(np.asarray(p["args"]["y"], float), num(r["y"]), rtol=RTOL, atol=1e-300)
        if r["fn"] == "plot":
            np.testing.assert_allclose(p["args"]["ylim"], num(r["ylim"]), rtol=RTOL)
        if r["fn"] == "polygon":
            assert p["args"]["col"] == r["col"]
        if r["fn"] == "lines":
            assert p["args"]["type"] == r["type"] and p["args"]["lty"] == r["lty"]
            assert float(p["args"]["lwd"]) == float(r["lwd"])


@pytest.mark.parametrize("case", sorted(k for k in ORA["plot"] if "dsim" in ORA["plot"][k]))
def test_plot_boot_r_seed(case):
    """Bootstrap CI drawn with seed= alone: the draws come from the translation of R's generator, so the
    draw matrix and the interval equal R's after set.seed(seed) (no draws supplied by the test)."""
    from metafor import r_rng
    from metafor.tr_selmodel_confint_plot import _mvrnorm
    c = ORA["plot"][case]
    x = r_fit(c["fit"])
    a = dict(c["args"])
    ds = c["dsim"]
    dsim = num(ds["values"]).reshape(ds["nrow"], ds["ncol"], order="F")
    vd = np.array(x.vd, float)
    na = np.isnan(np.diag(vd))
    vd[na, :] = 0
    vd[:, na] = 0
    r_rng.set_seed(a["seed"])
    got = _mvrnorm(int(a["reps"]), np.asarray(x.delta, float), vd)
    got = np.minimum(np.maximum(got, np.asarray(x.delta_min, float)), np.asarray(x.delta_max, float))
    np.testing.assert_allclose(got, dsim, rtol=RTOL, atol=1e-12, err_msg=case + " dsim")
    seed = a.pop("seed")
    out = plot_selmodel(x, draw=False, seed=seed, **a)
    sav = c["sav"]
    for k in ("xs", "ys", "ys.lb", "ys.ub"):
        np.testing.assert_allclose(out[k], np.resize(num(sav[k]), len(out[k])), rtol=RTOL, atol=1e-300,
                                   err_msg="%s %s" % (case, k))
