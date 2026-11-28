# SPDX-License-Identifier: GPL-2.0-or-later
"""W4 group "robust": compare metafor.w4_robust (robust.rma.uni / robust.rma.mv, including clubSandwich=TRUE)
with real R.

Oracle: planning/w4/oracle-w4-robust.json, made by planning/w4/make-w4-robust.R (metafor 5.3-4, clubSandwich 0.6.x).
Each R case is checked twice:
  test_core: robust_fit() on R's own fitted quantities (X, yi, beta, vb, vi, tau2, M, W) as stored in the oracle,
             so only the robust() computations are tested.
  test_e2e:  the port's own model fit (rma_uni; rma_mv with the variance components fixed at R's estimates so no
             optimiser is involved), then robust() through the public metafor.robust entry.
Default tolerance rtol 1e-10, atol 1e-12.  Overrides with the measured gap: TOL_OVERRIDE and PROVENANCE-W4-robust.md.
test_python_vs_julia compares with planning/w4/jl-w4-robust.json (written by test/port/runtests_w4_robust.jl).
"""
import json
import os
import warnings

import numpy as np

try:
    import pytest
except ImportError:  # pragma: no cover
    pytest = None

from metafor import w4_robust as w4

ORACLE = "/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w4/oracle-w4-robust.json"
JLOUT = "/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w4/jl-w4-robust.json"
PYOUT = "/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w4/py-w4-robust.json"
with open(ORACLE) as fh:
    _O = json.load(fh)
CASES = _O["cases"]
INP = _O["inputs"]
MODELS = _O["models"]
RTOL, ATOL = 1e-10, 1e-12
TOL_OVERRIDE = {}  # (case id, quantity) -> (rtol, atol)
# R's solve() stops with "computationally singular" (rcond 1.25e-16 < eps 2.2e-16) for one cluster's I - H_jj in
# CR3; that matrix is singular in exact arithmetic, and the port's rcond for it is 2.9e-16 (same LAPACK dgecon):
# a rounding-level tie that cannot be reproduced. Checked here: the port's rcond is below 1e-15. PROVENANCE-W4-robust.md.
KNOWN_MISMATCH = {"M_assmod/CS/vcov=CR3"}


def _num(z):
    if z is None:
        return np.nan
    if isinstance(z, str):
        return float(z)  # "Inf" / "-Inf"
    return z


def _arr(v):
    if v is None:
        return np.array([np.nan])
    if not isinstance(v, list):
        v = [v]
    return np.array([_num(z) for z in v], dtype=float)


def _mat(m):
    return _arr(m["data"]).reshape((m["nrow"], m["ncol"]), order="F")


def _args(case):
    a = case["args"]
    return a if isinstance(a, dict) else {}


def _cluster(case):
    a = _args(case)
    if "cluster" not in a:
        return None
    mid = case["model"]
    data = MODELS[mid]["data"] if mid in MODELS else "kon"
    data = "kon" if data == "konNA" else data
    nm = a["cluster"]
    if nm == "district[-1]":
        return INP["kon"]["district"][1:]
    return INP[data][nm]


def _nest_factors(mid):
    s = MODELS[mid]
    d = INP[s["data"]]
    if s["data"] == "kon":
        return [d["district"], ["%s/%s" % (a, b) for a, b in zip(d["district"], d["school"])]]
    if s["data"] == "assink":
        return [d["study"], ["%s/%s" % (a, b) for a, b in zip(d["study"], d["esid"])]]
    return [d["trial"]]


def _F(mid):
    if mid == "LS":
        F = _F("U_REMLmod")
        F["subclass"] = "rma.ls"
        return F
    f = MODELS[mid]["fit"]
    F = {"class": f["class"], "X": _mat(f["X"]), "yi": _arr(f["yi"]), "beta": _arr(f["beta"]), "vb": _mat(f["vb"]),
         "k": f["k"], "k.all": f["k.all"], "p": f["p"], "m": f["m"], "btt": f["btt"], "int.only": f["int.only"],
         "level": f["level"], "not.na": _arr(f["not.na"]).astype(bool), "subset": None if f.get("subset") is None
         else _arr(f["subset"]).astype(bool), "digits": f["digits"]}
    if f["class"] == "rma.mv":
        F["M"] = _mat(f["M"])
        F["W"] = None if f.get("W") is None else _mat(f["W"])
        F["nest_factors"] = _nest_factors(mid)
    else:
        F["vi"], F["tau2"], F["weighted"] = _arr(f["vi"]), _arr(f["tau2"]), f["weighted"]
        F["weights"] = None if f.get("weights") is None else _arr(f["weights"])
    return F


def _kw(case):
    a = dict(_args(case))
    a.pop("cluster", None)
    a.pop("by_name", None)
    return a


def _close(cid, name, got, exp):
    got = np.atleast_1d(np.asarray(got, dtype=float)).ravel(order="F")
    exp = np.atleast_1d(np.asarray(exp, dtype=float)).ravel(order="F")
    assert got.shape == exp.shape, "%s/%s: shape %s vs %s" % (cid, name, got.shape, exp.shape)
    gn, en = np.isnan(got), np.isnan(exp)
    assert (gn == en).all(), "%s/%s: NA pattern %s vs %s" % (cid, name, got, exp)
    ok = ~en & ~np.isinf(exp)
    assert (got[np.isinf(exp)] == exp[np.isinf(exp)]).all(), "%s/%s: Inf pattern" % (cid, name)
    rt, at = TOL_OVERRIDE.get((cid, name), (RTOL, ATOL))
    np.testing.assert_allclose(got[ok], exp[ok], rtol=rt, atol=at, err_msg="%s/%s" % (cid, name))


def _g(r, key):
    v = r.get(key) if isinstance(r, dict) else getattr(r, key.replace(".", "_"))
    return v


def compare(case, r, wl=None):
    """Compare a robust() result (dict with R names) with the R case; returns the number of quantities checked."""
    cid = case["id"]
    E = case["result"]
    n = 0
    for nm in ("dfs", "ddf", "se", "zval", "pval", "ci.lb", "ci.ub", "QM", "QMdf", "QMp", "n", "s2w"):
        ev = _arr(E[nm]) if E.get(nm) is not None else np.array([np.nan])
        _close(cid, nm, _g(r, nm), ev)
        n += 1
    _close(cid, "vb", _g(r, "vb"), _mat(E["vb"]))
    m = E["meat"]
    _close(cid, "meat", _g(r, "meat"), _mat(m) if isinstance(m, dict) else _arr(m))
    _close(cid, "cluster", _g(r, "cluster"), _arr(E["cluster"]))
    for nm in ("vbest", "robumethod", "test"):
        assert _g(r, nm) == E[nm], "%s/%s: %r vs %r" % (cid, nm, _g(r, nm), E[nm])
    tcl = _g(r, "tcl")
    assert tcl["names"] == E["tcl"]["names"] and list(tcl["counts"]) == E["tcl"]["counts"], "%s/tcl" % cid
    dg = _g(r, "digits")
    assert {k_: float(v) for k_, v in dg.items()} == {k_: float(v) for k_, v in E["digits"].items()}, "%s/digits" % cid
    n += 8
    if "sandwiches" in E:
        S = _g(r, "sandwiches")
        for nm in ("coef_test", "conf_test", "wald_test"):
            assert _g(r, nm) == E[nm], "%s/%s" % (cid, nm)
        for part in ("coef_test", "conf_int"):
            for col, ev in E["sandwiches"][part].items():
                if col in ("null_value",):
                    continue
                _close(cid, part + "." + col, S[part][col], _arr(ev))
                n += 1
        wt = E["sandwiches"]["Wald_test"]
        if isinstance(wt, dict) and "Fstat" in wt:
            for col in ("Fstat", "delta", "df_num", "df_denom", "p_val"):
                if col in wt:
                    _close(cid, "Wald." + col, S["Wald_test"][col], _arr(wt[col]))
                    n += 1
        else:
            assert np.isnan(S["Wald_test"]) if not isinstance(S["Wald_test"], dict) else False, "%s/Wald NA" % cid
    if wl is not None:
        assert list(wl) == list(case["warnings"]), "%s/warnings: %s vs %s" % (cid, wl, case["warnings"])
    return n


def _run_core(case):
    F = _F(case["model"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return w4.robust_fit(F, _cluster(case), **_kw(case))


PY_RESULTS = {}


def _store(cid, r):
    if r is None:
        PY_RESULTS[cid] = None
        return
    keep = {}
    for nm in ("dfs", "se", "zval", "pval", "ci.lb", "ci.ub", "QM", "QMdf", "QMp"):
        keep[nm] = [None if not np.isfinite(v) else float(v) for v in np.atleast_1d(np.asarray(r[nm], dtype=float)).ravel()]
    keep["vb"] = [None if not np.isfinite(v) else float(v) for v in np.asarray(r["vb"], dtype=float).ravel(order="F")]
    PY_RESULTS[cid] = keep


def _ids(c):
    return c["id"]


def _param(f):
    return pytest.mark.parametrize("case", CASES, ids=[_ids(c) for c in CASES])(f) if pytest else f


def _known_mismatch(case):
    F = _F(case["model"])
    seen = []
    orig = w4._solve_r

    def spy(A):
        from scipy.linalg import lapack, lu_factor
        lu, _ = lu_factor(A)
        seen.append(lapack.dgecon(lu, np.linalg.norm(A, 1), norm="1")[0])
        return orig(A)
    w4._solve_r = spy
    try:
        w4._CS(F, [c for c in _cluster(case)], "CR3")
    finally:
        w4._solve_r = orig
    assert min(seen) < 1e-15, "%s: smallest rcond %g" % (case["id"], min(seen))
    PY_RESULTS[case["id"]] = None


@_param
def test_core(case):
    if case["id"] in KNOWN_MISMATCH:
        return _known_mismatch(case)
    if case["error"] is not None:
        try:
            _run_core(case)
        except w4.RobustError as e:
            assert str(e) == case["error"], "%s: error %r vs R %r" % (case["id"], str(e), case["error"])
            PY_RESULTS[case["id"]] = None
            return
        raise AssertionError("%s: R raised %r, port did not" % (case["id"], case["error"]))
    r, wl = _run_core(case)
    _store(case["id"], r)
    compare(case, r, wl)


# ---------------------------------------------------------------- end to end (port fits)

_FITS = {}


def _port_fit(mid):
    if mid in _FITS:
        return _FITS[mid]
    from metafor import rma_mv, rma_uni
    s = MODELS[mid]
    f = s["fit"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if f["class"] == "rma.uni":
            d = dict(INP["kon"])
            d = {k_: _arr(v) for k_, v in d.items()}
            yi, vi = d["yi"], d["vi"]
            if s["data"] == "konNA":
                yi, vi = d["yiNA"], d["viNA"]
            mods = None
            if s.get("mods"):
                mm = s["mods"] if isinstance(s["mods"], list) else [s["mods"]]
                mods = np.column_stack([d[m] for m in mm])
            kw = dict(method=s["method"])
            if s.get("test"):
                kw["test"] = s["test"]
            if s.get("weights") == "invvi":
                kw["weights"] = 1 / d["vi"]
            if s.get("weighted") is False:
                kw["weighted"] = False
            if s.get("subset"):
                kw["subset"] = d["district"] != 11
            if s.get("level"):
                kw["level"] = s["level"]
            if s.get("btt"):
                kw["btt"] = s["btt"]
            x = rma_uni(yi, vi, mods=mods, data=d, **kw)
        else:
            d = INP[s["data"]]
            fixed = {"sigma2": _arr(f["sigma2"])}
            if s["data"] == "kon":
                D = {k_: _arr(v) for k_, v in d.items()}
                kw = {}
                if s.get("W"):
                    kw["W"] = np.diag(1 / D["vi"])
                x = rma_mv("yi", "vi", mods="~ yearc" if s.get("mods") else None, random="~ 1 | district/school",
                           data=D, **kw, **fixed)
            elif s["data"] == "assink":
                D = {k_: (np.array(v, dtype=object) if k_ == "deltype" else _arr(v)) for k_, v in d.items() if k_ != "V"}
                x = rma_mv("yi", _mat(d["V"]), mods="~ deltype" if s.get("mods") else None, random="~ 1 | study/esid",
                           data=D, **fixed)
            else:
                D = {k_: (np.array(v, dtype=object) if k_ == "outcome" else _arr(v)) for k_, v in d.items() if k_ != "V"}
                fixed = {"tau2": _arr(f["tau2"]), "rho": _arr(f["rho"])}
                x = rma_mv("yi", _mat(d["V"]), mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=D,
                           **fixed)
    _FITS[mid] = x
    return x


E2E = [c for c in CASES if c["model"] != "LS"]


@(pytest.mark.parametrize("case", E2E, ids=[_ids(c) for c in E2E]) if pytest else (lambda f: f))
def test_e2e(case):
    from metafor import robust
    if case["id"] in KNOWN_MISMATCH:
        return
    x = _port_fit(case["model"])
    cl = _cluster(case)
    kw = _kw(case)
    if _args(case).get("by_name"):
        # R finds 'district' in the data the model was fitted with; the port's rma_uni does not keep
        # 'data', so it is attached here (robust() then looks the name up in x.data)
        cl = "district"
        x = __import__("copy").copy(x)
        x.data = {"district": _arr(INP["kon"]["district"])}
    try:
        with warnings.catch_warnings(record=True) as wrec:
            warnings.simplefilter("always")
            r = robust(x, cl, **kw) if cl is not None else robust(x, None, **kw)
    except w4.RobustError as e:
        assert case["error"] is not None and str(e) == case["error"], "%s: %r vs R %r" % (case["id"], str(e), case["error"])
        return
    assert case["error"] is None, "%s: R raised %r, port did not" % (case["id"], case["error"])
    compare(case, r.robust_result)
    rw = [str(w.message) for w in wrec if str(w.message) in case["warnings"]]
    assert rw == case["warnings"], "%s: warnings %s vs %s" % (case["id"], rw, case["warnings"])


def test_pilot_robust_mv_default():
    """The pilot robust() (clubSandwich=False, rma.mv) on the port's fits, against R, for every non-CS mv case."""
    from metafor import robust as robust_mod
    pilot = __import__('metafor.robust', fromlist=['x'])._pilot_robust_mv
    nchk = 0
    for case in CASES:
        if not case["model"].startswith("M_") or _args(case).get("clubSandwich") or case["error"] is not None:
            continue
        x = _port_fit(case["model"])
        kw = _kw(case)
        kw.pop("digits", None)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = pilot(x, _cluster(case), **kw)
        E = case["result"]
        for nm, ev in (("se", E["se"]), ("pval", E["pval"]), ("ci_lb", E["ci.lb"]), ("QM", E["QM"]), ("QMp", E["QMp"])):
            _close(case["id"], "pilot." + nm, getattr(r, nm), _arr(ev))
        nchk += 1
    assert nchk > 0


def test_python_vs_julia():
    # write the Python core results for the Julia side, then compare with Julia's if present
    for c in CASES:
        if c["id"] in KNOWN_MISMATCH:
            PY_RESULTS[c["id"]] = None
            continue
        if c["id"] not in PY_RESULTS:
            try:
                r, _ = _run_core(c)
                _store(c["id"], r)
            except w4.RobustError:
                PY_RESULTS[c["id"]] = None
    with open(PYOUT, "w") as fh:
        json.dump(PY_RESULTS, fh)
    if not os.path.exists(JLOUT):
        print("SKIP test_python_vs_julia: %s not found (run the Julia suite first)" % JLOUT)
        return
    with open(JLOUT) as fh:
        J = json.load(fh)
    bad = []
    nc = 0
    for cid, pr in PY_RESULTS.items():
        jr = J.get(cid, "missing")
        if jr == "missing":
            bad.append(cid + ": missing in Julia")
            continue
        if (pr is None) != (jr is None):
            bad.append(cid + ": error in one language only")
            continue
        if pr is None:
            continue
        nc += 1
        for nm, pv in pr.items():
            a = np.array([np.nan if v is None else v for v in pv], dtype=float)
            b = np.array([np.nan if v is None else v for v in jr[nm]], dtype=float)
            if a.shape != b.shape or not np.allclose(a, b, rtol=RTOL, atol=ATOL, equal_nan=True):
                bad.append("%s/%s" % (cid, nm))
    print("python vs julia: %d non-error cases compared, %d problems" % (nc, len(bad)))
    assert not bad, bad[:10]
