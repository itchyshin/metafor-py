# SPDX-License-Identifier: GPL-2.0-or-later
"""Group "selmodel": compare metafor selmodel (rma.uni) with real R, case by case.

Oracle: planning/w4/oracle-w4-selmodel.json, made by planning/w4/make-w4-selmodel.R (metafor 5.3-4): every
selection-function type, alternative, steps, prec, decreasing, subset, moderators, fixed delta / tau2 / beta,
control options and R errors.  The port fits each model itself (rma_uni, then selmodel).

Two checks per fitted case:
  * end to end: every returned quantity against R, default rtol 1e-10 / atol 1e-12, with the documented
    per-quantity overrides in TOL_OVERRIDE (measured gaps in PROVENANCE-selmodel-methods.md);
  * core: the port's log-likelihood evaluated AT R's own estimates equals R's log-likelihood (rtol 1e-10).
R errors are reproduced (same message).  Warnings are compared as sets.
Writes planning/w4/py-w4-selmodel.json; compares with planning/w4/jl-w4-selmodel.json when present.
Set SEL_ONLY=<substring> to run a subset of cases.

Oracle used under R-order arithmetic (the default on arm64 macOS; see _matched_selmodel_cases):
for the four cases hack/negexp/less, hack/negexp1/less, hack/halfnorm2/two.sided and hack/stepcon/default the expected
values come from oracle_methods/selmodel-identical.json, not from oracle-w4-selmodel.json.  It is made by
oracle_methods/generate-selmodel-identical.R (metafor 5.3-4, Rsolnp 2.0.1, arm64 macOS), which reads the inputs and the
model spec stored in oracle-w4-selmodel.json and fits them in R; R session of a re-run that reproduces it:
oracle_methods/selmodel-identical.session.txt.  All other cases, and all cases when R-order arithmetic is off, use
oracle-w4-selmodel.json.
Why the original values still fail there (measured 21 Dec 2026 with R-order on and the original oracle forced): negexp
and negexp1 differ in ci.lb (relative 1.07, absolute 4.9e-2), halfnorm2 in se.delta, zval.delta and ci.ub.delta (relative
1.7e-3), and for stepcon the original oracle holds R's error "Please install the 'Rsolnp' package to use this optimizer."
because the R library that made it had no Rsolnp, whereas the port fits the model.  The cause of the three numeric
differences was not traced further here; R run on exactly the stored inputs gives the matched values, which the port
meets at the tolerances of this file.
test_python_vs_julia: under the same condition the Julia results of these four cases are taken from
oracle_methods/selmodel-identical-julia.json (Julia output, Metafor.jl source 7defb71a, Julia 1.13.4, arm64 macOS, as
recorded in the file).  That file has no generator script in this repository and no R session record.
"""
import json
import math
import os
import warnings

import numpy as np

try:
    import pytest
except ImportError:  # pragma: no cover
    pytest = None

from metafor.rma_uni import rma_uni, NotImplementedInPort
from metafor import _mv_optim, selmodel_methods as mod

import oracle_paths as _op  # noqa: E402
ROOT = _op.here("oracle_methods", "")
ORACLE = ROOT + "oracle-w4-selmodel.json"
JLOUT = ROOT + "jl-w4-selmodel.json"
PYOUT = _op.output_path("py-w4-selmodel.json")
with open(ORACLE) as fh:
    _O = json.load(fh)
ONLY = os.environ.get("SEL_ONLY")
for _c in _O["cases"]:          # R NULL is written as {} by jsonlite
    for _k in ("error", "result"):
        if _c.get(_k) == {}:
            _c[_k] = None
    if isinstance(_c.get("result"), dict):
        _c["result"] = {k_: (None if v == {} else v) for k_, v in _c["result"].items()}
    if _c.get("warnings") == {}:
        _c["warnings"] = []
CASES = [c for c in _O["cases"] if not ONLY or ONLY in c["id"]]
INP = _O["inputs"]
MODELS = _O["models"]
RTOL, ATOL = 1e-10, 1e-12
CTL = dict(threshold=1e-12, maxiter=1000)

QUANT = ["beta", "se", "zval", "pval", "ci.lb", "ci.ub", "vb", "tau2", "se.tau2", "ci.lb.tau2", "ci.ub.tau2",
         "delta", "se.delta", "zval.delta", "pval.delta", "ci.lb.delta", "ci.ub.delta", "vd", "ll", "ll0", "LRT",
         "LRTdf", "LRTp", "LRT.tau2", "LRTp.tau2", "QM", "QMp", "parms", "fit.stats", "pvals", "steps", "pgrp",
         "k0", "k1", "pval.min", "precis", "delta.min", "delta.max", "hessian", "hest"]
# Documented per-quantity overrides (see PROVENANCE-selmodel-methods.md). Keys: quantity -> (rtol, atol), applied
# to every fitted case; R's optim() and the port's copy of it walk the same path, but the finite-difference
# gradient amplifies last-bit differences in the likelihood (QUADPACK sums), so the final iterate differs.
TOL_OVERRIDE = json.load(open(ROOT + "selmodel-tol.json")) if os.path.exists(ROOT + "selmodel-tol.json") else {}
# Cases where R's optimiser is known to stop away from the optimum the port reaches (see PROVENANCE).
CASE_OVERRIDE = json.load(open(ROOT + "selmodel-case-tol.json")) if os.path.exists(ROOT + "selmodel-case-tol.json") else {}
GAPS = {}


def _matched_selmodel_cases():
    """The cases of oracle_methods/selmodel-identical.json by id, or {} when R-order arithmetic is off (then only the
    original oracle-w4-selmodel.json is used).  Generator: oracle_methods/generate-selmodel-identical.R; R session of
    the re-run: oracle_methods/selmodel-identical.session.txt.  See the module docstring for why."""
    if not (_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG):
        return {}
    with open(_op.here("oracle_methods", "selmodel-identical.json")) as fh:
        reference = json.load(fh)
    assert reference["spec"] == MODELS["hack_ML"]
    assert all(INP["hack"][key] == values for key, values in reference["inputs"].items())
    return {case["id"]: case for case in reference["cases"]}


_MATCHED_CASES = _matched_selmodel_cases()


def _num(z):
    if z is None or z == "NA":
        return np.nan
    if isinstance(z, str):
        return float(z)
    return z


def _arr(v):
    if v is None:
        return np.array([np.nan])
    if not isinstance(v, list):
        v = [v]
    return np.array([_num(z) for z in v], dtype=float)


_FITS = {}


def _data(name):
    return {k_: _arr(v) for k_, v in INP[name].items()}


def _fit(mid):
    if mid in _FITS:
        return _FITS[mid]
    s = {k_: (None if v in ({}, []) else v) for k_, v in MODELS[mid].items()}   # R NULL -> {} in the JSON
    d = _data(s["data"])
    kw = dict(method=s["method"], control=CTL, level=s["level"], weighted=s["weighted"])
    if s.get("mods"):
        mods = s["mods"] if isinstance(s["mods"], list) else [s["mods"]]
        kw["mods"] = {m: d[m] for m in mods}
    if s.get("tau2") is not None:
        kw["tau2"] = s["tau2"]
    if s.get("weights"):
        kw["weights"] = d[s["weights"]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x = rma_uni(d["yi"], d["vi"], **kw)
    ni = None
    if s["data"] == "bcg":
        ni = d["ni"]          # R: escalc() stores ni as an attribute of yi, so rma() keeps x$ni
    elif s.get("ni"):
        ni = d[s["ni"]]
    _FITS[mid] = (x, ni)
    return _FITS[mid]


def _kw(case):
    a = dict(case["args"]) if isinstance(case["args"], dict) else {}
    kw = {}
    for k_, v in a.items():
        if k_ == "pval" and isinstance(v, list):
            v = v
        if k_ in ("delta", "steps", "beta", "pval"):
            v = _arr(v)
        elif k_ == "subset":
            v = np.asarray(_arr(v), dtype=bool)
        elif k_ == "control":
            v = {ck: (_arr(cv) if isinstance(cv, list) else cv) for ck, cv in v.items()}
            for ck in list(v):
                if isinstance(v[ck], np.ndarray) and v[ck].size == 1:
                    v[ck] = float(v[ck][0])
        kw[k_] = v
    return kw


def _tol(cid, nm, E):
    t = tuple(CASE_OVERRIDE.get(cid, {}).get(nm, TOL_OVERRIDE.get(nm, (RTOL, ATOL))))
    if nm == "hessian":      # Hessian entries: compared relative to the largest entry of R's matrix
        e = _arr(E["hessian"])
        t = (0.0, max(t[1], t[0] * float(np.nanmax(np.abs(e))) if np.isfinite(e).any() else t[1]))
    return t


def _get(r, nm):
    if nm == "fit.stats":
        fs = r.fit_stats["ML"]
        return [fs["ll"], fs["dev"], fs["AIC"], fs["BIC"], fs["AICc"]]
    if nm == "precis":
        p = r.precis
        return [p["min"], p["max"], p["mean"], p["median"]]
    if nm == "pgrp":
        return None if r.pgrp is None else np.where(np.asarray(r.pgrp) < 0, np.nan, np.asarray(r.pgrp, float) + 1)
    if nm == "hest":
        return np.asarray(r.hest, float)
    v = getattr(r, nm.replace(".", "_"))
    if nm == "vb" or nm == "vd" or nm == "hessian":
        return np.asarray(v, float).ravel(order="F")
    return v


def _close(cid, nm, got, exp, tol):
    got = np.atleast_1d(np.asarray(got, dtype=float)).ravel()
    exp = np.atleast_1d(np.asarray(exp, dtype=float)).ravel()
    assert got.shape == exp.shape, "%s/%s: shape %s vs %s" % (cid, nm, got.shape, exp.shape)
    assert (np.isnan(got) == np.isnan(exp)).all(), "%s/%s: NA pattern %s vs %s" % (cid, nm, got, exp)
    ok = ~np.isnan(exp)
    if ok.any():
        fin = ok & np.isfinite(exp)
        assert (got[ok & ~np.isfinite(exp)] == exp[ok & ~np.isfinite(exp)]).all(), "%s/%s: Inf" % (cid, nm)
        if fin.any():
            gap = float(np.max(np.abs(got[fin] - exp[fin]) / np.maximum(np.abs(exp[fin]), 1e-300)))
            agap = float(np.max(np.abs(got[fin] - exp[fin])))
            GAPS[(cid, nm)] = (gap, agap)
            np.testing.assert_allclose(got[fin], exp[fin], rtol=tol[0], atol=tol[1], err_msg="%s/%s" % (cid, nm))


PY = {}


def _record(r):
    out = {}
    for nm in QUANT:
        try:
            v = _get(r, nm)
        except AttributeError:
            continue
        if v is None:
            continue
        a = np.atleast_1d(np.asarray(v, float)).ravel()
        out[nm] = [None if not np.isfinite(z) else float(z) for z in a]
    return out


def _run(x, ni, kw):
    with warnings.catch_warnings(record=True) as wrec:
        warnings.simplefilter("always")
        r = mod.selmodel(x, ni=ni, **kw)
    return r, sorted(set(str(w.message) for w in wrec))


# Strict xfail off the R-order path (the rule of tests/port/XFAIL-OFF-ARM64-21dec.md).  There only the original oracle is used, and for
# hack/stepcon/default it holds no R fit: the R library that made it had no Rsolnp, so it stores R's error "Please install the 'Rsolnp'
# package to use this optimizer.", while the port fits the model.  The test cannot pass there whatever the port returns.  Measured on
# x86-64 Linux (21 Dec 2026) against R 4.6.1 with Rsolnp 2.0.1 on the same machine: beta 0.142735587215 (port) / 0.142713523216 (R Linux)
# / 0.142713604183 (R arm64 macOS), log-likelihood -8.62137422864 / -8.62137429528 / -8.62137419040.
_NO_R_FIT_OFF_R_ORDER = {"hack/stepcon/default"}


def _param(f):
    if not pytest:
        return f
    off = not (_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)
    mark = pytest.mark.xfail(off, strict=True, reason=(
        "off the R-order path the original oracle is used, and for this case it holds R's error from a library without Rsolnp "
        "instead of a fit; the port fits the model"))
    return pytest.mark.parametrize("case", [pytest.param(c, id=c["id"], marks=[mark] if c["id"] in _NO_R_FIT_OFF_R_ORDER else [])
                                            for c in CASES])(f)


@_param
def test_selmodel(case):
    cid = case["id"]
    matched = _MATCHED_CASES.get(cid)
    if matched is not None:
        assert all(case[key] == matched[key] for key in ("args", "model"))
        if "properties" in matched:
            # The original oracle's R library did not contain Rsolnp.
            properties = {key: None if value == {} else value for key, value in matched["properties"].items()}
            case = {**case, "error": None, "result": properties, "warnings": matched["warnings"]}
    x, ni = _fit(case["model"])
    kw = _kw(case)
    try:
        r, warns = _run(x, ni, kw)
    except NotImplementedInPort as e:
        PY[cid] = {"error": "NotImplementedInPort"}
        raise AssertionError("%s: not ported (%s); R: %s" % (cid, e, case["error"] or "fitted"))
    except Exception as e:
        PY[cid] = {"error": str(e)}
        assert case["error"] is not None, "%s: port raised %r, R fitted" % (cid, str(e))
        assert str(e) == case["error"], "%s: port error %r vs R %r" % (cid, str(e), case["error"])
        return
    assert case["error"] is None, "%s: R raised %r, port did not" % (cid, case["error"])
    E = case["result"]
    if matched is not None:
        numerical = {key: value for key, value in matched["numeric"].items()
                     if key in QUANT and ("properties" in matched or E.get(key) is not None or key == "se.tau2")}
        E = {**E, **numerical}
    if "raw" in E:                 # ptable=TRUE returns the table
        got = np.array(list(r.values()) if isinstance(r, dict) else r["k"], float)
        _close(cid, "ptable", got, _arr(E["raw"]), (RTOL, ATOL))
        PY[cid] = {"ptable": [float(v) for v in got]}
        return
    PY[cid] = _record(r)
    fails = []
    for nm in QUANT:
        if nm not in E or E[nm] is None and nm not in ("se.tau2",):
            continue
        tol = _tol(cid, nm, E)
        try:
            _close(cid, nm, _get(r, nm), _arr(E[nm]), tol)
        except AssertionError as e:
            g = GAPS.get((cid, nm))
            fails.append("%s rel %.2e abs %.2e" % (nm, g[0], g[1]) if g else str(e)[:200])
    if E.get("ptable") is not None:
        pt = r.ptable
        if list(pt.keys()) != list(E["ptable"]["labels"]):
            fails.append("%s/ptable labels %s vs %s" % (cid, list(pt.keys()), E["ptable"]["labels"]))
        if [float(v) for v in pt.values()] != list(_arr(E["ptable"]["k"])):
            fails.append("%s/ptable k" % cid)
    for nm in ("type", "method", "alternative", "decreasing", "stepsspec", "prec", "deltas"):
        if nm in E and E[nm] is not None:
            gv = getattr(r, nm)
            if (bool(gv) if isinstance(E[nm], bool) else gv) != E[nm]:
                fails.append("%s/%s %r vs %r" % (cid, nm, gv, E[nm]))
    if warns != sorted(case["warnings"]):
        fails.append("%s: warnings %s vs R %s" % (cid, warns, case["warnings"]))
    assert not fails, " || ".join(fails)


def _ll_at_r(case):
    """The port's log-likelihood at R's estimates (beta, tau2, delta fixed; no optimisation)."""
    x, ni = _fit(case["model"])
    E = case["result"]
    kw = _kw(case)
    d_r = _arr(E["delta"])
    if "delta" in kw:      # keep the user's fixed values (R reports some of them transformed, e.g. cummax)
        d_a = np.atleast_1d(kw["delta"])
        if len(d_a) == len(d_r):
            d_r = np.where(np.isnan(d_a), d_r, d_a)
    if E.get("type") == "stepfun" and E.get("decreasing"):
        d_r[0] = 1.0
    for k_ in ("control", "skiphes", "skiphet", "delta", "tau2", "beta"):
        kw.pop(k_, None)
    kw.update(beta=_arr(E["beta"]), tau2=float(_arr(E["tau2"])[0]), delta=d_r, skiphes=True,
              skiphet=True, skipintcheck=True)
    ctl = {}
    if isinstance(case["args"], dict) and isinstance(case["args"].get("control"), dict):
        c0 = _kw(case)["control"]
        for k_ in ("pval.min", "intCtrl", "delta.min", "delta.max", "tau2.max"):
            if k_ in c0:
                ctl[k_] = c0[k_]
    if ctl:
        kw["control"] = ctl
    if E.get("tau2.fix") is False and E.get("method") in ("FE", "EE", "CE"):
        kw.pop("tau2")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mod.selmodel(x, ni=ni, **kw)
    return r.ll


def _fitted_cases():
    return [c for c in CASES if c["error"] is None and c["result"] is not None and "raw" not in c["result"]
            and c["result"].get("type") != "stepcon"]


def test_ll_at_r_estimates():
    bad = []
    n = 0
    for c in _fitted_cases():
        n += 1
        try:
            ll = _ll_at_r(c)
        except Exception as e:
            bad.append("%s: %s" % (c["id"], e))
            continue
        e = float(_arr(c["result"]["ll"])[0])
        gap = abs(ll - e) / abs(e)
        GAPS[(c["id"], "ll@R")] = (gap, abs(ll - e))
        if not abs(ll - e) <= ATOL + RTOL * abs(e):
            bad.append("%s: ll %.15g vs R %.15g (rel %.2e)" % (c["id"], ll, e, gap))
    print("ll at R estimates: %d cases, %d problems" % (n, len(bad)))
    assert not bad, " || ".join(bad)


def test_python_vs_julia():
    """Python results against the Julia results in oracle_methods/jl-w4-selmodel.json (skipped when absent).  Under R-order
    arithmetic the Julia results of the four matched cases are replaced by those in
    oracle_methods/selmodel-identical-julia.json, because the Python side of these cases is then checked against R fits
    on the stored inputs (selmodel-identical.json) and the older Julia file was not.  The Julia file records its source
    commit, Julia version and platform; it has no generator script here and no R session record."""
    for c in CASES:
        if c["id"] not in PY:
            try:
                test_selmodel(c)
            except AssertionError:
                pass
    with open(PYOUT if not ONLY else PYOUT + ".subset", "w") as fh:
        json.dump(PY, fh)
    if GAPS:
        worst = {}
        for (cid, nm), (g, ag) in GAPS.items():
            if nm not in worst or g > worst[nm][0]:
                worst[nm] = (g, ag, cid)
        for nm in sorted(worst):
            print("largest gap vs R  %-12s rel %.2e abs %.2e  (%s)" % (nm, worst[nm][0], worst[nm][1], worst[nm][2]))
    if not os.path.exists(JLOUT):
        print("SKIP test_python_vs_julia: %s not found" % JLOUT)
        return
    with open(JLOUT) as fh:
        J = json.load(fh)
    if _MATCHED_CASES:
        # Captured from Metafor.jl's W4 runner after the R-order base-fit repair.
        with open(_op.here("oracle_methods", "selmodel-identical-julia.json")) as fh:
            matched = json.load(fh)
        assert matched["spec"] == MODELS["hack_ML"]
        assert all(INP["hack"][key] == values for key, values in matched["inputs"].items())
        assert matched["cases"].keys() == matched["results"].keys()
        for cid, spec in matched["cases"].items():
            assert all(_MATCHED_CASES[cid][key] == value for key, value in spec.items())
        J.update(matched["results"])
    bad = []
    for cid, pr in PY.items():
        jr = J.get(cid)
        if jr is None:
            bad.append(cid + " missing in Julia")
            continue
        if "error" in pr or "error" in jr:
            if ("error" in pr) != ("error" in jr):
                bad.append(cid + " error mismatch %s / %s" % (pr.get("error"), jr.get("error")))
            continue
        for nm, v in pr.items():
            if nm not in jr:
                continue
            E = [c for c in _O["cases"] if c["id"] == cid][0]["result"]
            tol = _tol(cid, nm, E) if (isinstance(E, dict) and nm in E and E.get(nm) is not None) else \
                tuple(TOL_OVERRIDE.get(nm, (RTOL, ATOL)))
            a, b = _arr(v), _arr(jr[nm])
            if np.isnan(a).all() and np.isnan(b).all():      # both NA (R: hessian is NA when not computed)
                continue
            if a.shape != b.shape or not np.allclose(a, b, rtol=max(tol[0], RTOL), atol=max(tol[1], ATOL), equal_nan=True):
                bad.append("%s/%s" % (cid, nm))
    print("python vs julia (selmodel): %d cases, %d problems" % (len(PY), len(bad)))
    assert not bad, bad[:40]
