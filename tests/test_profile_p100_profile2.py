# SPDX-License-Identifier: GPL-2.0-or-later
"""profile() against live R metafor 5.3-4 (lane py-p100-profile2-20dec): parallel / ncpus checks, the drawing of
profile(..., plot=TRUE) (axis labels included, one panel per component) and the rma.mv GEN fit whose objective
depends on the summation order of Z.G1 %*% G %*% t(Z.G1).  R values: tests/profile2_r_oracle.json (a subset of the
lane's oracle, same inputs written with 17 significant digits).  Tolerance as in the lane: relative 1e-6 plus
absolute 1e-8 for numbers; text, errors and the sequence of graphics calls exact."""
import json
import math
import os
import platform
import sys
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "profile2_r_oracle.json")))
CASES = {c["id"]: c for c in O["cases"]}
MODELS = {m["id"]: m for m in O["models"]}


def _num(z):
    return np.nan if z is None or z == "NA" else float(z)


def _col(v):
    if any(isinstance(z, str) and z not in ("NA",) for z in v):
        return np.array(v, dtype=object)
    return np.array([_num(z) for z in v])


DATA = {k: {c: _col(v) for c, v in d.items()} for k, d in O["datasets"].items() if k != ".VB"}
VB = np.array(O["datasets"][".VB"]["v"][".mat"], dtype=float)
_FITS = {}


def fit(mid):
    if mid not in _FITS:
        m = MODELS[mid]
        kw = {k: (VB if v == ".VB" else v) for k, v in m["args"].items()}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if m["kind"] == "sel":
                _FITS[mid] = mf.selmodel(fit(m["base"]), **kw)
            elif m["kind"] == "uni":
                d = DATA[m["data"]]
                _FITS[mid] = mf.rma_uni(d["yi"], d["vi"], data=d, **kw)
            else:
                d = DATA[m["data"]]
                V = kw.pop("V", None)
                _FITS[mid] = mf.rma_mv(d["yi"], d["vi"] if V is None else V, data=d, **kw)
    return _FITS[mid]


def close(a, b):
    a, b = np.asarray([_num(z) for z in np.ravel(np.asarray(a, dtype=object))]), np.asarray([_num(z) for z in b])
    assert a.shape == b.shape
    assert np.array_equal(np.isnan(a), np.isnan(b))
    ok = ~np.isnan(b)
    assert np.all(np.abs(a[ok] - b[ok]) <= 1e-8 + 1e-6 * np.abs(b[ok])), (a, b)


def run(cid, **extra):
    c = CASES[cid]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.profile(fit(c["fit"]), **c["args"], **extra)


@pytest.mark.parametrize("cid", ["U_REML/profile-par-mc0", "V_nest/profile-par-mc0", "U_REML/profile-par-bad"])
def test_parallel_arguments_stop_as_in_r(cid):
    with pytest.raises(ValueError) as e:
        run(cid)
    assert " ".join(str(e.value).split()) == " ".join(CASES[cid]["error"].split())


@pytest.mark.parametrize("fn,mid,arg", [(mf.profile_rma_ls, "L_re", {}), (mf.profile_selmodel, "S_step05", {})])
def test_ncpus_check_ls_and_selmodel(fn, mid, arg):
    with pytest.raises(ValueError, match="Argument 'ncpus' must be >= 1."):
        fn(fit(mid), steps=4, progbar=False, parallel="multicore", ncpus=0)


@pytest.mark.parametrize("cid", ["U_REML/profile-par-snow1", "U_REML/profile-par-no-ncpus2"])
def test_parallel_switches_give_rs_profile(cid):
    res = run(cid)
    close(res["ll"], CASES[cid]["out"]["ll"]["v"])
    close(res["tau2"], CASES[cid]["out"]["tau2"]["v"])


def _cmp_trace(rtr, ptr):
    assert [t["fn"] for t in rtr] == [t["fn"] for t in ptr]
    for x, y in zip(rtr, ptr):
        for k, rv in x["args"].items():
            pv = y["args"].get(k)
            if rv is None:
                assert pv is None, (x["fn"], k)
            elif isinstance(rv, dict):
                assert pv == rv[".expr"], (x["fn"], k)
            elif isinstance(rv, str):
                assert pv == rv, (x["fn"], k, pv, rv)
            else:
                close(pv, rv if isinstance(rv, list) else [rv])
        assert set(y["args"]) <= set(x["args"])
        if x.get("usr") is not None:
            close(y["usr"], x["usr"])


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
_LS_PROFILE = pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
    "reference recorded from R on arm64 macOS; elsewhere the rma.ls fit behind this profile stops at a slightly different "
    "alpha, and the profile grid drawn from it differs by 3.8e-6 at its ends, above the 1e-6 relative tolerance"))


@pytest.mark.parametrize("cid", ["U_REML/pplot", "V_nest/pplot", "V_nest/pplot-cline", "V_bk_CS/pplot",
                                 pytest.param("L_re/pplot", marks=_LS_PROFILE), "S_step05/pplot"])
def test_profile_plot_true_draws_as_r(cid):
    c = CASES[cid]
    pargs = c["pargs"] if isinstance(c["pargs"], dict) else {}
    res = run(cid, draw=False, **pargs)
    _cmp_trace(c["trace"], res["plot"]["trace"].to_json())


def test_profile_plot_true_keeps_restricted_label_per_panel():
    # R: profile(<REML rma.mv>, plot=TRUE) draws each component from its own object ("Restricted Log-Likelihood");
    # plot(profile(x)) on the whole object reads "Log-Likelihood" (plot_profile follows that path)
    res = run("V_nest/pplot", draw=False)
    ylabs = [t["args"]["ylab"] for t in res["plot"]["trace"].to_json() if t["fn"] == "plot"]
    assert ylabs == ["Restricted Log-Likelihood"] * 2
    whole = mf.plot_profile({k: v for k, v in res.items() if k != "plot"}, draw=False)
    assert [t["args"]["ylab"] for t in whole["trace"].to_json() if t["fn"] == "plot"] == ["Log-Likelihood"] * 2


def test_profile_plot_true_refline_reaches_every_panel():
    res = run("V_nest/pplot", draw=False, refline=False)
    assert [t["fn"] for t in res["plot"]["trace"].to_json()] == ["plot", "points"] * 2


def test_profile_plot_false_has_no_drawing():
    c = CASES["V_nest/pplot"]
    args = dict(c["args"], plot=False)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = mf.profile(fit("V_nest"), **args)
    assert "plot" not in res


@pytest.mark.skipif(not _mv_optim._R_LINALG, reason="R's arithmetic order is on only on macOS arm64 with Accelerate")
def test_gen_slope_profile_matches_r():
    # struct GEN with a slope on year: M is ill-conditioned, so the summation order of Z.G1 %*% G %*% t(Z.G1) decides
    # nlminb's path; R's fit converges, and two refits of the profile stop in R (NA in ll)
    c = CASES["V_slope/profile"]
    res = run("V_slope/profile")
    for key, rv in c["out"].items():
        if key.startswith("[[") and rv["t"] == "num" and "$" not in key[6:]:
            j = int(key[2]) - 1
            close(res["parts"][j][key.split("$", 1)[1]], rv["v"])
    assert math.isnan(res["parts"][0]["ll"][3]) and math.isnan(res["parts"][0]["ll"][5])
