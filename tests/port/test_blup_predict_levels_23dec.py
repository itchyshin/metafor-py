# SPDX-License-Identifier: GPL-2.0-or-later
"""blup() / ranef() on robust(clubSandwich=True) fits with moderators, reporter() on robust fits, pi_se and
tau2_level / gamma2_level of predict() on rma_mv fits, and the warnings of robust(coef_test="naive-tp"), against live R
(metafor 5.3-4, clubSandwich), 23 Dec 2026.  Reference: oracle_blup_predict_23dec/oracle.json, made by make_oracle.R.
The variance components of the rma_mv models are fixed, so no optimiser is involved in them.
"""
import json
import os
import platform
import tempfile
import sys
import warnings

import numpy as np
import pytest

import metafor as mf

# The stored values come from R on macOS arm64. These calls are close to singular: R 5.3-4 itself (clubSandwich 0.6.1) gives
# other digits for them on x86-64 Linux (run on 23 December 2026), so they are compared on macOS arm64 only.
_MAC = sys.platform == "darwin" and platform.machine() == "arm64"
_OFF_MAC = pytest.mark.xfail(not _MAC, strict=True, reason="near-singular call: R on x86-64 Linux also differs from R on macOS arm64")
_RUN_DEPENDENT = {"bcg-abyr-Satterthwaite"}

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oracle_blup_predict_23dec")
with open(os.path.join(HERE, "oracle.json")) as fh:
    ORACLE = json.load(fh)


def _num(v):
    v = v if isinstance(v, list) else [v]
    return np.array([np.nan if z == "NA" else float(z) for z in v])


def _col(v):
    if all(isinstance(z, str) for z in v):
        try:
            return _num(v)
        except ValueError:
            return np.array(v, dtype=object)
    return np.array(v)


DATA = {nm: {k: _col(v) for k, v in cols.items()} for nm, cols in ORACLE["data"].items()}
MODS = {"abyr": "~ ablat + year", "ablat": "~ ablat", "int": None}


def _close(got, want, rtol=1e-8):
    got, want = np.asarray(got, dtype=float).ravel(), _num(want)
    assert got.shape == want.shape
    np.testing.assert_allclose(got, want, rtol=rtol, atol=1e-12, equal_nan=True)


def _run(f):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        out = f()
    return out, [str(z.message) for z in w]


def _uni(data, mods, tau2):
    D = DATA[data]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma(D["yi"], D["vi"], mods=MODS[mods], data=D, tau2=float(_num(tau2)[0]))


def _blup_id(c):
    return "%s-%s-%s" % (c["data"], c["mods"], c["coef_test"])


@pytest.mark.parametrize("case", [pytest.param(c, id=_blup_id(c), marks=_OFF_MAC if _blup_id(c) in _RUN_DEPENDENT else ())
                                  for c in ORACLE["blups"]])
def test_blup_ranef_confint_clubsandwich(case):
    res = _uni(case["data"], case["mods"], case["tau2"])
    r, _ = _run(lambda: mf.robust(res, cluster=DATA[case["data"]]["trial"], clubSandwich=True,
                                  coef_test=case["coef_test"]))
    for key, call in (("blup", lambda: mf.blup(r)), ("ranef", lambda: mf.ranef(r)),
                      ("ranef90", lambda: mf.ranef(r, level=90, transf=np.exp))):
        want = case[key]
        got, warned = _run(call)
        assert warned == want["warnings"], key
        _close(got.pred, want["pred"])
        if key != "ranef90":   # R removes se when transf is used
            _close(got.se, want["se"])
        _close(got.pi_lb, want["pi.lb"])
        _close(got.pi_ub, want["pi.ub"])
    got, warned = _run(lambda: mf.confint(r, fixed=True, random=False))
    assert warned == case["confint"]["warnings"]
    _close(got.fixed, case["confint"]["fixed"])


@pytest.mark.parametrize("clubSandwich", [True, False])
def test_reporter_refuses_robust_fits(clubSandwich):
    D = DATA["bcg"]
    res = mf.rma(D["yi"], D["vi"])
    r, _ = _run(lambda: mf.robust(res, cluster=D["trial"], clubSandwich=clubSandwich))
    with pytest.raises(ValueError, match='^Method not available for objects of class "robust.rma".$'):
        mf.reporter(r, dir=tempfile.gettempdir())


# ---------------------------------------------------------------- predict() of rma_mv fits

_KON = dict(random="~ 1 | district / school", sigma2=[0.065, 0.033])
_GH = dict(random=["~ arm | s1", "~ time | s2"], rho=0.5, phi=0.3)
_G3 = [0.01, 0.02, 0.05]


def _fit(name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if name.startswith("nog"):
            D = DATA["kon"]
            kw = dict(_KON, data=D)
            if name != "nog":
                kw["mods"] = "~ year"
            res = mf.rma_mv(D["yi"], D["vi"], **kw)
            if name == "nogrob":
                res = mf.robust(res, cluster=D["district"], clubSandwich=True)
        elif name in ("cs", "un", "unmod", "unfe"):
            D = DATA["berkey"]
            V = np.zeros((10, 10))
            for i in range(0, 10, 2):
                V[i:i + 2, i:i + 2] = np.column_stack([D["v1i"][i:i + 2], D["v2i"][i:i + 2]])
            kw = dict(random="~ outcome | trial", data=D, rho=0.6, tau2=[0.03, 0.01], struct="UN")
            if name == "cs":
                kw.update(struct="CS", tau2=0.02, rho=0.5)
            if name == "unmod":
                kw["mods"] = "~ 0 + outcome"
            if name == "unfe":
                kw["method"] = "FE"
            res = mf.rma_mv(D["yi"], V, **kw)
        else:
            D = DATA["gh"]
            struct, tau2, gamma2 = {"gh": (["HCS", "HCS"], [0.04, 0.09], _G3), "gh1": (["CS", "HCS"], 0.04, _G3),
                                    "gh11": (["CS", "CS"], 0.04, 0.02),
                                    "ghmod": (["HCS", "HCS"], [0.04, 0.09], _G3)}[name]
            kw = dict(_GH, data=D, struct=struct, tau2=tau2, gamma2=gamma2)
            if name == "ghmod":
                kw["mods"] = "~ x"
            res = mf.rma_mv(D["yi"], D["vi"], **kw)
    return res


def _args(c):
    return c["args"] or {}   # an empty list() of R is written as []


def _partial(args):
    """Partial level names (R matches them with pmatch()); this version asks for full names (not part of this test)."""
    return any(isinstance(v, str) and len(v) == 1
               for k in ("tau2.levels", "gamma2.levels") if k in args and not args.get("hetvar")
               for v in (args[k] if isinstance(args[k], list) else [args[k]]))


PRED = [c for c in ORACLE["predict"] if not _partial(_args(c))]


@pytest.mark.parametrize("case", PRED, ids=lambda c: c["model"] + "-" + json.dumps(_args(c)))
def test_predict_mv_pi_se_and_levels(case):
    res = _fit(case["model"])
    kw = {k.replace(".", "_"): v for k, v in _args(case).items()}
    want = case["result"]
    got, warned = _run(lambda: mf.predict(res, **kw))
    assert warned == want["warnings"]
    for key in ("pred", "se", "ci.lb", "ci.ub", "pi.lb", "pi.ub"):
        if key in want:
            _close(getattr(got, key.replace(".", "_")), want[key])
    pi_se = getattr(got, "pi_se", None)
    if "pi.se" in want:
        _close(pi_se, want["pi.se"])
    else:
        assert pi_se is None
    for key in ("tau2.level", "gamma2.level"):
        lev = getattr(got, key.replace(".", "_"), None)
        if key in want:
            names = want[key] if isinstance(want[key], list) else [want[key]]
            assert [str(v) for v in lev] == names
        else:
            assert lev is None


# ---------------------------------------------------------------- warnings of robust() itself

@pytest.mark.parametrize("case", ORACLE["robust_warnings"], ids=lambda c: "J%d-%s" % (c["J"], c["mods"]))
def test_robust_naive_tp_warnings(case):
    res = _uni("bcg", case["mods"], case["tau2"])
    cluster = [i % case["J"] + 1 for i in range(len(res.yi))]
    _, warned = _run(lambda: mf.robust(res, cluster=cluster, clubSandwich=True, coef_test="naive-tp"))
    assert warned == case["warnings"]
