# SPDX-License-Identifier: GPL-2.0-or-later
"""Abbreviated argument names in the model-fitting functions, checked against real R (metafor 5.3-4); oracle file
oracle_pyfix5/pyfix5.json, made by oracle_pyfix5/make_pyfix5.R.

R matches a name that is not the exact name of a formal argument to the one formal argument that starts with it
(``ad=0.5`` is ``add=0.5``), stops when several formal arguments fit ("argument 7 matches multiple formal
arguments"; the number counts all arguments of the call), and leaves a name that fits none among the extra
arguments.  rma(), rma_mh(), rma_peto(), rma_glmm() and rma_mv() of the package do the same.  The stored call holds the full
names, as R's match.call() gives them.

Also here: a vector ``add`` of length 1 in rma() is stored as the number (R: ``add=c(0.5)`` is ``add=0.5``).

Tolerances: DerSimonian-Laird, Mantel-Haenszel and Peto results are closed-form, rtol 1e-9 (atol 1e-12); the
rma_mv() fit is iterative, rtol 1e-6.  Runs under pytest or as a script.
"""
import json
import os
import sys
import warnings

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor as mf  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix5", "pyfix5.json")) as fh:
    O = json.load(fh)
D = {k: (np.array(v, float) if k != "trial" else np.array(v)) for k, v in O["data"].items()}
T = dict(ai="tpos", bi="tneg", ci="cpos", di="cneg")
AS = dict(measure="AS", data=D, **T)

# name -> (function, positional arguments, keyword arguments in the order of the R call)
CALLS = {
    "as_dflt": (mf.rma, (), dict(AS, to="all", method="DL")),
    "as_add": (mf.rma, (), dict(AS, to="all", method="DL", add=0.5)),
    "as_ad": (mf.rma, (), dict(AS, to="all", method="DL", ad=0.5)),
    "as_add_len1": (mf.rma, (), dict(AS, to="all", method="DL", add=[0.5])),
    "as_add_len2": (mf.rma, (), dict(AS, to="all", method="DL", add=[0.5, 0])),
    "as_a": (mf.rma, (), dict(measure="AS", **T, data=D, a=0.5)),
    "as_add_ad": (mf.rma, (), dict(AS, to="all", method="DL", add=0, ad=0.5)),
    "as_many": (mf.rma, (), dict(meas="AS", **T, dat=D, meth="DL", lev=90, t="all", ad=0.5)),
    "as_many2": (mf.rma, (), dict(meas="AS", **T, dat=D, meth="DL", lev=90, to="all", ad=0.5)),
    "me": (mf.rma, (), dict(me="AS", **T, data=D)),
    "rd_n1_n2": (mf.rma, (), dict(measure="RD", ai="tpos", n1=D["tpos"] + D["tneg"], ci="cpos",
                                  n2=D["cpos"] + D["cneg"], data=D, method="DL")),
    "v_named": (mf.rma, (), dict(yi="yi", vi="vi", data=D, method="DL", v=False)),
    "v_pos": (mf.rma, ("yi", "vi"), dict(data=D, v=False)),
    "twice": (mf.rma, ("yi", "vi"), dict(data=D, meth="DL", metho="HE")),
    "dots": (mf.rma, ("yi", "vi"), dict(data=D, method="DL", kn=True)),
    "mods": (mf.rma, ("yi", "vi"), dict(mod="~ ablat", data=D, method="DL", int=False)),
    "mh_ad": (mf.rma_mh, (), dict(measure="OR", **T, data=D, ad=0.3, to="all")),
    "mh_add": (mf.rma_mh, (), dict(measure="OR", **T, data=D, add=0.3, to="all")),
    "mh_dflt": (mf.rma_mh, (), dict(measure="OR", **T, data=D, to="all")),
    "mh_a": (mf.rma_mh, (), dict(measure="OR", a="tpos", bi="tneg", ci="cpos", di="cneg", data=D)),
    "peto_ad": (mf.rma_peto, (), dict(**T, data=D, ad=0.3, to="all")),
    "peto_dflt": (mf.rma_peto, (), dict(**T, data=D, to="all")),
    "mv_rand": (mf.rma_mv, ("yi", "vi"), dict(rand="~ 1 | trial", dat=D, meth="ML")),
    "mv_r": (mf.rma_mv, ("yi", "vi"), dict(r="~ 1 | trial", data=D)),
}


def _run(name):
    fn, args, kw = CALLS[name]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = fn(*args, **kw)
    return res, [str(x.message) for x in w]


def _close(got, want, rtol, what):
    got, want = np.asarray(got, float).ravel(), np.asarray(want, float).ravel()
    assert got.shape == want.shape and np.allclose(got, want, rtol=rtol, atol=1e-12), "%s: Python %s, R %s" % (what, got, want)


def test_all_oracle_cases_are_run():
    assert set(CALLS) == set(O) - {"data"}


@pytest.mark.parametrize("name", [n for n in CALLS if "error" not in O[n]])
def test_fit(name):
    exp = O[name]
    res, w = _run(name)
    rtol = 1e-6 if name.startswith("mv_") else 1e-9
    _close(res.beta, exp["beta"], rtol, "beta")
    _close(res.se, exp["se"], rtol, "se")
    _close(res.ci_lb, exp["ci.lb"], rtol, "ci.lb")       # depends on 'level' (lev=90 in two calls)
    if exp["tau2"]:
        _close(res.tau2, exp["tau2"], rtol, "tau2")
    if exp["sigma2"]:
        _close(res.sigma2, exp["sigma2"], rtol, "sigma2")
    assert res.k == exp["k"][0] and res.method == exp["method"][0]
    if exp["add"]:
        # the value itself, not a list holding it: rma(add=[0.5]) stores 0.5 as R does for add=c(0.5)
        assert np.shape(res.add) == (() if len(exp["add"]) == 1 else (len(exp["add"]),)), res.add
        _close(res.add, exp["add"], 1e-15, "add")
    # R's matched call holds the full argument names
    assert sorted(res._rcall.args) == sorted(exp["argnames"]), (sorted(res._rcall.args), exp["argnames"])
    # a name that fits no formal argument stays an extra argument: one message about it, as in R
    # (R writes the name in quotes, "Extra argument ('kn') disregarded.", and so does rma())
    assert w == exp["warnings"], (w, exp["warnings"])


@pytest.mark.parametrize("name", [n for n in CALLS if "error" in O[n]])
def test_error(name):
    with pytest.raises(TypeError) as err:
        _run(name)
    assert str(err.value) == O[name]["error"][0]


def test_abbreviated_and_full_name_give_the_same_fit():
    # R: identical results for ad=0.5 and add=0.5, and both differ from the default (add = 0 for "AS")
    assert O["as_ad"]["beta"] == O["as_add"]["beta"] != O["as_dflt"]["beta"]
    a, b, c = _run("as_ad")[0], _run("as_add")[0], _run("as_dflt")[0]
    assert float(a.beta[0]) == float(b.beta[0]) != float(c.beta[0])
    assert a.add == 0.5 and b.add == 0.5 and c.add == 0


def test_update_keeps_the_full_name():
    # the stored call has add=0.5, so update(res, add=0) replaces it (R: -0.0500501791 again, no message)
    res, _ = _run("as_ad")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        upd = mf.update(res, add=0)
    assert not w, [str(x.message) for x in w]
    _close(upd.beta, O["as_dflt"]["beta"], 1e-9, "beta after update")


def test_glmm_abbreviated_names():
    # rma_glmm() takes abbreviated names in the same way (no R values here: the abbreviated call must give the
    # fit of the call with the full names, and R's error when two formal arguments fit: 'mod' is mods or model)
    xi, ni = D["tpos"], D["tpos"] + D["tneg"]
    full = mf.rma_glmm(measure="PLO", xi=xi, ni=ni, level=90, method="EE")
    abbr = mf.rma_glmm(meas="PLO", xi=xi, ni=ni, lev=90, meth="EE")
    assert float(abbr.beta[0]) == float(full.beta[0]) and float(abbr.ci_lb[0]) == float(full.ci_lb[0])
    assert float(full.ci_lb[0]) != float(mf.rma_glmm(measure="PLO", xi=xi, ni=ni, method="EE").ci_lb[0])
    with pytest.raises(TypeError) as err:
        mf.rma_glmm(measure="PLO", xi=xi, ni=ni, mod="~ 1")
    assert str(err.value) == "argument 4 matches multiple formal arguments"


if __name__ == "__main__":
    bad = 0
    for nm in CALLS:
        try:
            (test_error if "error" in O[nm] else test_fit)(nm)
        except Exception as exc:  # noqa: BLE001
            bad += 1
            print("FAIL", nm, type(exc).__name__, str(exc)[:300])
    for t in (test_all_oracle_cases_are_run, test_abbreviated_and_full_name_give_the_same_fit, test_update_keeps_the_full_name,
              test_glmm_abbreviated_names):
        try:
            t()
        except Exception as exc:  # noqa: BLE001
            bad += 1
            print("FAIL", t.__name__, type(exc).__name__, str(exc)[:300])
    print("%d cases, %d failed" % (len(CALLS) + 4, bad))
