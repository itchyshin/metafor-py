# SPDX-License-Identifier: GPL-2.0-or-later
"""conv_fivenum(method = "qe", "bc", "mln", "blue") against fresh R output (metafor 5.3-4, estmeansd 1.0.1,
metaBLUE 1.0.0); oracle oracle_pyfix17/pyfix17_fivenum.json, made by oracle_pyfix17/make_pyfix17_fivenum.R.

* "blue" (metaBLUE::BLUE_s) is deterministic.
* "bc" and "mln" are Monte Carlo: with the same seed= the port draws the same R random numbers (Mersenne-Twister,
  Inversion), so the estimates equal R's to rounding.
* "qe" is deterministic (optim L-BFGS-B, translated); R's qgamma/qbeta are scipy stand-ins, so the gamma and beta
  objective values agree to about 1e-7 relative or better, and R's qbeta accuracy warnings (which make estmeansd drop
  the beta fit) are not reproduced: the beta value is then present in Python where R has NA.  The selected
  distribution and the reported means and SDs equal R's in every case here.
"""
import json
import math
import os
import sys
import warnings

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor as mf  # noqa: E402
import metafor_estmeansd._estmeansd as em  # noqa: E402
from metafor._metablue import blue_s  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix17", "pyfix17_fivenum.json")) as fh:
    O = json.load(fh)

TAB = {k: np.array([np.nan if v is None else v for v in vals], float) for k, vals in O["tab"].items()}
COLS = ("min", "q1", "median", "q3", "max", "n")
RTOL = {"blue": 1e-12, "bc": 1e-12, "mln": 1e-12, "qe": 1e-10}
ORDER = ["normal", "log-normal", "gamma", "weibull", "beta"]


def _a(v):
    v = v if isinstance(v, list) else [v]
    return np.array([np.nan if x is None else x for x in v], dtype=float)


def _close(got, exp, rtol, what):
    got = np.atleast_1d(np.asarray(got, float))
    exp = _a(exp)
    assert got.shape == exp.shape, what
    assert np.array_equal(np.isnan(got), np.isnan(exp)), "%s: NA pattern %s vs %s" % (what, got, exp)
    m = ~np.isnan(exp)
    np.testing.assert_allclose(got[m], exp[m], rtol=rtol, atol=rtol, err_msg=what)


@pytest.mark.parametrize("case", O["cases"], ids=["%s-test%s" % (c["method"], c["test"]) for c in O["cases"]])
def test_conv_fivenum_table(case):
    rows = case["rows"]
    kw = {k: TAB[k][rows] for k in COLS}
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        out = mf.conv_fivenum(**kw, method=case["method"], test=case["test"], seed=1234)
    assert [str(x.message) for x in w] == case["warnings"]
    _close(out["mean"], case["mean"], RTOL[case["method"]], "mean")
    _close(out["sd"], case["sd"], RTOL[case["method"]], "sd")
    ca = out.col_attrs["mean"]
    assert ca["dist"] == case["dist"]
    assert [None if s is None else bool(s) for s in ca["sig"]] == case["sig"]


@pytest.mark.parametrize("rc", O["rowcases"], ids=["%s-seed%s-row%d" % (r["method"], r["seed"], r["row"])
                                                   for r in O["rowcases"]])
def test_conv_fivenum_seeds(rc):
    kw = {k: TAB[k][[rc["row"]]] for k in COLS}
    out = mf.conv_fivenum(**kw, method=rc["method"], seed=rc["seed"])
    _close(out["mean"], rc["mean"], 1e-12, "mean")
    _close(out["sd"], rc["sd"], 1e-12, "sd")


def test_seed_stream_continues_like_r():
    # without seed= the stream continues: two calls after one set_seed equal R's two calls after one set.seed
    from metafor import r_rng
    r1 = [r for r in O["rowcases"] if r["method"] == "bc" and r["seed"] == 42 and r["row"] == 0][0]
    r_rng.set_seed(42)
    a = mf.conv_fivenum(min=[1.0], median=[5.0], max=[20.0], n=[50], method="bc")
    assert abs(float(a["mean"][0]) - r1["mean"]) < 1e-12 * abs(r1["mean"])
    b = mf.conv_fivenum(min=[1.0], median=[5.0], max=[20.0], n=[50], method="bc")
    assert float(b["mean"][0]) != float(a["mean"][0])


def test_errors_and_warnings():
    E = O["errors"]
    with pytest.raises(ValueError, match=r"^Cannot use method with non-positive values \(found in row 1\)\.$"):
        mf.conv_fivenum(min=[0.0], median=[2.0], max=[5.0], n=[20], method="bc")
    assert E["bc_nonpos"] == "Cannot use method with non-positive values (found in row 1)."
    with pytest.raises(ValueError, match="non-positive"):
        mf.conv_fivenum(min=[-1.0], median=[2.0], max=[5.0], n=[20], method="mln")
    for m in (["qe", "bc"], ["blue", "luo"]):
        with pytest.raises(ValueError) as ei:
            mf.conv_fivenum(min=[1.0], median=[2.0], max=[5.0], n=[20], method=m)
        assert str(ei.value) == E["mixed"]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        mf.conv_fivenum(min=[1.0], median=[2.0], max=[5.0], n=[20], method="blue", dist="lnorm")
    assert [str(x.message) for x in w] == [E["lnorm_switch"]]


def _args(d):
    i, S = d["row"], d["scenario"]
    g = {k: float(TAB[k][i]) for k in COLS}
    a = dict(mn=g["min"], q1=g["q1"], md=g["median"], q3=g["q3"], mx=g["max"], n=g["n"])
    if S == "S1":
        a["q1"] = a["q3"] = math.nan
    if S == "S2":
        a["mn"] = a["mx"] = math.nan
    return a


DIRECT = [d for d in O["direct"] if d["blue"]["mu"] is not None]


@pytest.mark.parametrize("d", DIRECT, ids=["row%d" % d["row"] for d in DIRECT])
def test_direct_blue_and_qe(d):
    a = _args(d)
    X = [v for v in (a["mn"], a["q1"], a["md"], a["q3"], a["mx"]) if v == v]
    mu, sg = blue_s(X, a["n"], d["scenario"])
    _close(mu, d["blue"]["mu"], 1e-12, "BLUE mu")
    _close(sg, d["blue"]["sigma"], 1e-12, "BLUE sigma")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        q = em.qe_mean_sd(**a)
    assert q["selected_dist"] == d["qe"]["dist"]
    _close(q["est_mean"], d["qe"]["mean"], 1e-10, "qe mean")
    _close(q["est_sd"], d["qe"]["sd"], 1e-10, "qe sd")
    rv = _a(d["qe"]["values"])
    pv = np.array([q["values"][k] for k in ORDER])
    # normal, log-normal, Weibull: same q-functions as R (bitwise qnorm), so 1e-10; gamma: scipy stand-in
    # (one case 1.1e-7, a different L-BFGS-B stop); beta: R often NA after qbeta warnings (not reproduced)
    for j, tol in ((0, 1e-10), (1, 1e-10), (3, 1e-10), (2, 2e-7)):
        assert np.isnan(pv[j]) == np.isnan(rv[j]), (ORDER[j], pv[j], rv[j])
        if not np.isnan(rv[j]):
            assert abs(pv[j] - rv[j]) <= tol * max(abs(rv[j]), 1e-300) + 1e-30, (ORDER[j], pv[j], rv[j])
    if not np.isnan(rv[4]):
        assert abs(pv[4] - rv[4]) <= 1e-7 * abs(rv[4]) + 1e-30


@pytest.mark.parametrize("d", O["direct"], ids=["row%d" % d["row"] for d in O["direct"]])
def test_direct_bc_mln_parameters(d):
    from metafor import r_rng
    a = _args(d)
    for nm, fun in (("bc", em.bc_mean_sd), ("mln", em.mln_mean_sd)):
        ref = d[nm]
        r_rng.set_seed(7)
        if ref.get("error"):
            with pytest.raises(Exception):
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    fun(**a)
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = fun(**a)
        for k in ("location", "scale", "shape"):
            _close(r[k], ref[k], 1e-12, "%s %s" % (nm, k))
        _close(r["est_mean"], ref["mean"], 1e-12, nm + " mean")
        _close(r["est_sd"], ref["sd"], 1e-12, nm + " sd")
