"""Leave-one-out diagnostics of an rma.uni fit with the uncentred moderators ablat + year (dat.bcg, log RR, REML) against R 4.6.0 / metafor 5.3-4.

The design matrix has a column of years near 1970, so X'WX is badly conditioned (condition number about 1e9).  R computes its inverse with
.invcalc() = qr.solve() on LINPACK's dqrdc2/dqrsl, and anything that rounds an input or an intermediate result differently moves rstandard(),
rstudent(), influence() and cooks.distance() by 1e-10 to 1e-7 relative.  The oracle was written with 17 significant digits (every number is
the exact double R held); before 13 December 2026 it was written with 15 and these six cases failed at 1.4e-10 to 6.8e-8.
Tolerance as in the comparison lane: |port - R| <= 1e-12 + 1e-10 |R|.
"""
import json
import os
import platform
import sys

import numpy as np
import pytest

import metafor as mf

_H = os.path.dirname(os.path.abspath(__file__))
_O = json.load(open(os.path.join(_H, "oracle_r21_infl", "reml_mods_bcg.json")))
_CASES = {c["id"].split("/")[-1]: c for c in _O["cases"]}
_RN = {"cook_d": "cook.d", "cov_r": "cov.r", "tau2_del": "tau2.del", "QE_del": "QE.del"}


@pytest.fixture(scope="module")
def fit():
    a = {k: np.array(v, dtype=float) for k, v in _O["inputs"].items()}
    return mf.rma_uni(a["yi"], a["vi"], mods={"ablat": a["ablat"], "year": a["year"]}, method="REML", measure="RR")


def _flat(v, path=""):
    if hasattr(v, "to_dict") and not isinstance(v, dict):
        v = v.to_dict()
    if type(v).__name__ == "NamedVec":
        v = list(v.values())
    if isinstance(v, dict):
        if "nrow" in v and "data" in v:
            return _flat(v["data"], path)
        out = {}
        for k, x in v.items():
            if str(k).startswith("_") or x is None:
                continue
            out.update(_flat(x, path + "." + _RN.get(k, k)))
        return out
    if isinstance(v, np.ndarray) and v.ndim == 2:
        v = v.ravel(order="F")
    if isinstance(v, (list, tuple, np.ndarray)):
        if len(v) and any(isinstance(z, (str, np.str_)) for z in v):
            return {}
        return {"%s[%d]" % (path, i): (np.nan if z is None else float(z)) for i, z in enumerate(v)}
    if isinstance(v, (bool, np.bool_, int, float, np.floating)):
        return {path: float(v)}
    return {}


def _check(got, case):
    exp = case["result"]
    if not isinstance(exp, dict):
        exp = {"": exp}
        got = {"": got}
    e = _flat({k: v for k, v in exp.items() if k != "data"})
    g = _flat(got)
    n = 0
    for k, ev in e.items():
        if k not in g:
            continue   # elements the port does not return (slab, digits, ...)
        gv = g[k]
        assert np.isnan(ev) == np.isnan(gv), k
        if not np.isnan(ev):
            assert abs(gv - ev) <= 1e-12 + 1e-10 * abs(ev), "%s: port %r, R %r" % (k, gv, ev)
        n += 1
    assert n > 0


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
_ILL_COND = pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
    "reference recorded from R on arm64 macOS; X'WX has condition number about 1e9 (uncentred year), so the other rounding "
    "of x86-64 (no fused multiply-add, another BLAS) moves the leave-one-out statistics by 1e-10 to 1e-9 relative, above "
    "the 1e-10 tolerance (x86-64: rstandard resid[4] -0.07150482993460 vs R -0.07150482994930)"))


@_ILL_COND
def test_rstandard_marginal(fit):
    _check(mf.rstandard(fit, type="marginal"), _CASES["rstandard-marg"])


@_ILL_COND
def test_rstandard_conditional(fit):
    _check(mf.rstandard(fit, type="conditional"), _CASES["rstandard-cond"])


@_ILL_COND
def test_rstudent(fit):
    _check(mf.rstudent(fit), _CASES["rstudent"])


@_ILL_COND
def test_influence(fit):
    _check(mf.influence(fit), _CASES["influence"])


@_ILL_COND
def test_influence_btt2(fit):
    _check(mf.influence(fit, btt=2), _CASES["influence-btt2"])


@_ILL_COND
def test_cooks_distance(fit):
    _check(mf.cooks_distance(fit), _CASES["cooks"])
