# SPDX-License-Identifier: GPL-2.0-or-later
"""Review of anova() and predict() on robust(..., clubSandwich=TRUE) fits against live R (metafor 5.3-4, clubSandwich 0.6.1), 23 Dec 2026.

oracle_cr2_review_23dec/: 8 simulated fits (random data, variance components fixed, so no optimiser is involved) chosen from
a random comparison of about 1100 anova()/predict() calls; make_cases_gen.py makes the random specification, make_oracle.R the
R results.  They fail on the code of commit 39db8751:
 - Wald_test(test = "Naive-F" or "Naive-Fp") with a non-positive df: R warns 'NaNs produced' (pf), the port did not;
 - robust(vcov = "CR1p") with as many clusters as coefficients: R's sqrt(J / (J - p)) is Inf, the port stopped with
   ZeroDivisionError;
 - robust(coef_test = "naive-tp", conf_test = ...) with J <= p, and a Satterthwaite df of 0 / 0 (a row of X of zeros):
   R warns 'NaNs produced' from robust() (pt, qt) and gives NaN without warning, the port leaked NumPy RuntimeWarnings.
Fields are compared with relative tolerance 1e-8; the printed result is compared unless R prints NaN (the port has no
NaN/NA distinction).
"""
import json
import os
import platform
import sys
import warnings

import numpy as np
import pytest

import metafor as mf

# The stored values come from R on macOS arm64. These calls are close to singular: R 5.3-4 itself (clubSandwich 0.6.1) gives
# other digits for them on x86-64 Linux (run on 23 December 2026), so they are compared on macOS arm64 only.
_MAC = sys.platform == "darwin" and platform.machine() == "arm64"
_OFF_MAC = pytest.mark.xfail(not _MAC, strict=True, reason="near-singular call: R on x86-64 Linux also differs from R on macOS arm64")
_RUN_DEPENDENT = {"s2_f2_c0_anova"}

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oracle_cr2_review_23dec")
SPEC = json.load(open(os.path.join(HERE, "spec.json")))
ORC = json.load(open(os.path.join(HERE, "oracle.json")))
FITS = {f["id"]: f for f in SPEC["fits"]}


def _col(v):
    return np.array(v, dtype=float)


def _norm(s):
    s = str(s)
    for a in "'\u2018\u2019\u201c\u201d\"":
        s = s.replace(a, "'")
    return " ".join(str(s).split())


def _arg(name, a):
    if name == "btt" and isinstance(a, list) and a and isinstance(a[0], list):
        return [list(b) for b in a]
    if name in ("newmods", "X") and isinstance(a, list):
        return np.array(a, dtype=float)
    if name == "transf":
        return getattr(np, a)
    return a


_CACHE = {}


def _fit(fid):
    if fid in _CACHE:
        return _CACHE[fid]
    f = FITS[fid]
    d = {k: _col(v) for k, v in f["data"].items()}
    d["cl2"] = np.ceil(d["cl"] / 2)
    s = f["spec"]
    kw = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if s["kind"] == "uni":
            if s["w"]:
                kw["weights"] = d["w"]
            res = mf.rma(d["yi"], d["vi"], mods=s["mods"], data=d, tau2=s["tau2"], **kw)
        else:
            if s["w"]:
                kw["W"] = d["w"]
            res = mf.rma_mv(d["yi"], d["vi"], mods=s["mods"], random="~ 1 | cl / esid" if s["nested"] else "~ 1 | cl", data=d,
                            sigma2=np.array(s["sigma2"]) if s["nested"] else np.array(s["sigma2"][:1]), **kw)
    res.parms = ORC["fits"][fid]["parms"]
    rob = dict(f["rob"])
    cl = d["cl2"] if rob.pop("cluster_other", False) else d["cl"]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            rb, err = mf.robust(res, cluster=cl, clubSandwich=True, **rob), None
        except Exception as e:  # noqa: BLE001
            rb, err = None, str(e)
    _CACHE[fid] = (rb, err, [str(z.message) for z in w])
    return _CACHE[fid]


def _get(res, name):
    if isinstance(res, dict) and name in res:
        return res[name]
    for nm in (name.replace(".", "_"), name + "_"):
        if hasattr(res, nm):
            return getattr(res, nm)
        if isinstance(res, dict) and nm in res:
            return res[nm]
    raise KeyError(name)


def _compare(res, rres, path="", skip=()):
    diffs = []
    for nm, rv in rres.items():
        if nm in ("digits", "class") or nm in skip:
            continue
        try:
            pv = _get(res, nm)
        except KeyError:
            diffs.append("%s%s: missing" % (path, nm))
            continue
        if "sub" in rv:
            diffs += _compare(pv, rv["sub"], path + nm + ".", skip)
        elif "chr" in rv:
            if isinstance(pv, dict) and ".rownames" in pv:
                pv = [z for k, v in pv.items() if k != ".rownames" for z in v]
            pv = [str(z) for z in np.atleast_1d(np.asarray(pv, dtype=object)).ravel()]
            if [_norm(z) for z in pv] != [_norm(z) for z in rv["chr"]]:
                diffs.append("%s%s: %r vs R %r" % (path, nm, pv, rv["chr"]))
        else:
            a = np.asarray(pv, dtype=float).ravel(order="F") if not isinstance(pv, (bool, np.bool_)) else np.array([float(pv)])
            r = np.array([np.nan if z is None else float(z) for z in (rv["num"] if "num" in rv else rv["data"])])
            if a.shape != r.shape:
                diffs.append("%s%s: shape %s vs R %s" % (path, nm, a.shape, r.shape))
                continue
            for x, y in zip(a, r):
                if (np.isnan(x) and np.isnan(y)) or x == y:
                    continue
                if not (abs(x - y) <= 1e-8 * max(abs(x), abs(y)) or abs(x - y) < 1e-14):
                    diffs.append("%s%s: %.17g vs R %.17g" % (path, nm, x, y))
                    break
    return diffs


@pytest.mark.parametrize("fid", list(FITS))
def test_robust_fit_warnings(fid):
    orc = ORC["fits"][fid]
    rb, err, ws = _fit(fid)
    if "robust_error" in orc:
        assert err is not None and _norm(err) == _norm(orc["robust_error"])
        return
    assert err is None, err
    assert [_norm(z) for z in ws] == [_norm(z) for z in orc["rob_warnings"]]
    assert np.allclose(rb.beta, [float(z) if z is not None else np.nan for z in orc["beta"]], rtol=1e-8, equal_nan=True)


@pytest.mark.parametrize("case", [pytest.param(c, id=c["id"], marks=_OFF_MAC if c["id"] in _RUN_DEPENDENT else ()) for c in SPEC["cases"]])
def test_against_r(case):
    orc = ORC["results"][case["id"]]
    rb, err, _ = _fit(case["fit"])
    if rb is None:
        pytest.skip("robust() stops, see test_robust_fit_warnings")
    kw = {k.replace(".", "_"): _arg(k, v) for k, v in case["args"].items()}
    fn = mf.anova if case["fun"] == "anova" else mf.predict
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            res, err = fn(rb, **kw), None
        except Exception as e:  # noqa: BLE001
            res, err = None, str(e)
    ws = [_norm(z.message) for z in w]
    if "error" in orc:
        assert err is not None and _norm(err) == _norm(orc["error"])
        return
    assert err is None, err
    assert ws == [_norm(z) for z in orc["warnings"]]
    skip = {"pi.se"} if case["args"].get("predtype") == "simple" and FITS[case["fit"]]["spec"]["kind"] == "mv" else set()
    diffs = _compare(res, orc["result"], skip=skip)
    assert not diffs, "\n".join(diffs)
    rp = [z.rstrip() for z in orc["print"]]
    if not any("NaN" in z for z in rp) and "transf" not in case["args"]:
        assert [z.rstrip() for z in str(res).split("\n")] == rp
