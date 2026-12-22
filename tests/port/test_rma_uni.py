# SPDX-License-Identifier: GPL-2.0-or-later
"""compare metafor.rma_uni (all option levels) with real R metafor 5.3-4.

Oracle: planning/w2/oracle-w2-rma.json made by planning/w2/make-w2-rma.R.  A case where R raises an error
passes only if the port also raises an exception.  Tolerances: rtol 1e-8, atol 1e-10 unless a documented
override in ORACLE_TOL (measured gap in PROVENANCE-rma-uni.md).
"""
import json
import os
from pathlib import Path
import platform
import sys
import warnings

import numpy as np
import pytest

from metafor import _mv_optim, rma_uni

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracle_common as C  # noqa: E402

_O = C.load("rma")
DATA = _O["meta"]["data"]
RTOL, ATOL = C.RTOL, C.ATOL
ORACLE_TOL = {}   # (case id or "*", field) -> (rtol, atol); each entry is documented in PROVENANCE-rma-uni.md
PFIELDS = C.PFIELDS


def build_args(sp):
    return C.build_args(sp, DATA)


def fit_case(sp):
    dd, kw = build_args(sp)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_uni(data=dd, **kw)


# Location-scale fits (ls-*): since 2026-11-30 the optimizer is the translation of R's nlminb(), so the fitted values
# agree with R at the default tolerance (rtol 1e-8) and the former list of 28 case ids at rtol 2e-3 is gone.  What
# remains is measured (arm64 macOS and x86-64 Linux, PROVENANCE-rma-uni.md); each tolerance is the smallest of 1e-7,
# 1e-6, 1e-5, 1e-4, 1e-3, 2e-3 that is at least 3 x the largest measured gap, with the default atol:
#  * the scale-part standard errors and everything computed from them.  They come from a numerical Hessian (numDeriv,
#    r = 8) whose steps shrink with |alpha|, so the rounding noise of the likelihood enters at 1e-5 to 1e-3 relative.
#    R itself differs by up to 2.5e-3 in these fields between two BLAS libraries;
#  * ls-btt: on one of the two machines the fit stops one iteration apart from R's (largest gap 7.1e-5);
#  * ls-optimizer-optim: R's optim(), see the note further down.
# ls-norm (flat likelihood) is excluded on purpose: alpha agrees with R to 5.4e-7 (tested in test_nlminb.py), its
# Hessian-derived fields differ by 5 to 140 percent here and by 54 percent between R runs with two BLAS libraries.
_HESS_FIELDS = ("se.alpha", "zval.alpha", "pval.alpha", "ci.lb.alpha", "ci.ub.alpha", "QS", "QSp", "va")
_HESS_GAP = {'ls-ML': 1e-06, 'ls-REML': 0.001, 'ls-adhoc': 0.002, 'ls-alloc': 1e-06, 'ls-alpha-fixed': 1e-07, 'ls-att': 1e-05,
             'ls-beta-fixed': 0.001, 'ls-btt': 0.002, 'ls-hesspack-pracma': 1e-05, 'ls-intercept-F-mods': 0.001, 'ls-knha': 0.001,
             'ls-level': 0.001, 'ls-na': 0.0001, 'ls-optimizer-nlminb': 0.002, 'ls-scale-2': 1e-05, 'ls-scale-only': 0.002,
             'ls-scale-only-ML': 1e-05, 'ls-scale-year': 1e-06, 'ls-subset': 1e-06, 'ls-t': 0.001, 'ls-tau2': 0.002,
             'ls-weighted-F': 0.001, 'ls-weights': 0.001}
ORACLE_TOL.update({(i, f): (rt, 0.0 if f in PFIELDS else ATOL) for i, rt in _HESS_GAP.items() for f in _HESS_FIELDS})
ORACLE_TOL.update({("ls-scale-2", "QMp"): (1e-7, 0.0), ("ls-scale-2", "pval"): (1e-7, 0.0),      # measured 3.1e-8
                   ("mods-ablat-x-year", "QEp"): (1e-7, 0.0)})                                    # measured 1.05e-8
# optbeta=TRUE and randhet=TRUE (since 2026-11-30): beta, alpha, tau2, omega2 and the log-likelihood agree with R at
# the default tolerance; with optbeta the standard errors of the location part come from the same numerical Hessian
# as those of the scale part, so they carry its noise too.  Measured on arm64 macOS: ls-optbeta 8.7e-5 (scale part)
# and 1.4e-5 (location part), ls-randhet 2.6e-7; same rule as above (at least 3 x the measured gap).
# ls-hesspack-pracma: pracma::hessian() is used since 2026-11-30 (numDeriv was used before, hence the former 2e-3);
# measured 4.0e-7.
_HESS_LOC_FIELDS = ("se", "zval", "pval", "ci.lb", "ci.ub", "vb", "QM", "QMp")
ORACLE_TOL.update({("ls-optbeta", f): (1e-3, 0.0 if f in PFIELDS else ATOL) for f in _HESS_FIELDS})
ORACLE_TOL.update({("ls-optbeta", f): (1e-4, 0.0 if f in PFIELDS else ATOL) for f in _HESS_LOC_FIELDS})
ORACLE_TOL.update({("ls-randhet", f): (1e-6, 0.0 if f in PFIELDS else ATOL) for f in _HESS_FIELDS + _HESS_LOC_FIELDS})
# ls-optimizer-optim: R's optim(method="BFGS") is used since 2026-11-30 (a stand-in before, hence the former 2e-3 for
# the whole case); alpha now agrees to 2.9e-10, and only the Hessian-derived fields keep a tolerance (measured 3.6e-5).
ORACLE_TOL.update({("ls-optimizer-optim", f): (1e-3, 0.0 if f in PFIELDS else ATOL) for f in _HESS_FIELDS})
_GAP_IDS = []
C.OPT_GAP.update({i: (2e-3, 1e-8) for i in _GAP_IDS})
C.OPT_GAP.update({"ls-btt": (1e-3, 1e-8)})


def _tol(cid, name):
    if cid in C.OPT_GAP and (cid, name) not in ORACLE_TOL:
        return C.OPT_GAP[cid][0], (0.0 if name in PFIELDS else C.OPT_GAP[cid][1])
    return ORACLE_TOL.get((cid, name), ORACLE_TOL.get(("*", name), (RTOL, 0.0 if name in PFIELDS else ATOL)))


def _vec(x):
    if x is None:
        return np.array([np.nan])
    if isinstance(x, (list, tuple)):
        return np.array([np.nan if z is None else z for z in x], dtype=float)
    return np.array([x], dtype=float)


def _cmp(cid, name, got, exp, probs):
    if exp is None and (got is None or (hasattr(got, "__len__") and len(got) == 0)):
        return
    try:
        g = np.asarray(got, dtype=float).ravel(order="F")
    except Exception as e:  # noqa
        probs.append("%s: cannot convert got=%r" % (name, got)); return
    e = _vec(exp)
    if isinstance(exp, dict) and not exp:
        if got is None or np.size(got) == 0:
            return
        probs.append("%s: R has empty, got %r" % (name, got)); return
    if g.shape != e.shape:
        probs.append("%s: shape %s vs %s" % (name, g.shape, e.shape)); return
    if not (np.isnan(g) == np.isnan(e)).all():
        probs.append("%s: NaN pattern %s vs %s" % (name, g, e)); return
    ok = ~np.isnan(e)
    rt, at = _tol(cid, name)
    if not np.allclose(g[ok], e[ok], rtol=rt, atol=at):
        rel = np.max(np.abs(g[ok] - e[ok]) / np.maximum(np.abs(e[ok]), 1e-300))
        probs.append("%s: maxrel %.3g got %s want %s" % (name, rel, g[ok][:4], e[ok][:4]))


def _get(f, name):
    nm = name.replace(".", "_")
    if nm == "fit":
        return None
    return getattr(f, nm)


# Cases in which R 5.3-4 stops and a fit is returned here on purpose:
#  * tau2-Inf: R stops with "invalid 'nrow' value" because diag(rep(Inf, p)) is diag(Inf) for a model with one
#    coefficient (a defect in R, see POSSIBLE-R-ISSUES; with two or more coefficients R returns the fit, which is
#    compared in test_ls_options.py);
#  * mods-matrix: the moderators are given as a dict of columns, which is this package's way to pass named columns;
#    the R call of the oracle passed a list, which R cannot use ("missing value where TRUE/FALSE needed").
FIT_WHERE_R_STOPS = ("tau2-Inf", "mods-matrix")
# ls-randhet: omega2 goes to zero (2e-7 in R), where the integrated likelihood is noisy and the last bits decide
# whether nlminb ends with code 0 or with false convergence (R's error).  On arm64 macOS the fit ends as in R and is
# compared; on x86-64 Linux nlminb ends with R's convergence error, which is accepted for this case only
# (tests/port/test_ls_options.py has the randhet cases with a fixed omega2, which are well defined).
ROUNDING_DECIDES_CONVERGENCE = ("ls-randhet",)
SCALAR_FIELDS = ("k", "k.f", "k.eff", "k.all", "p", "p.eff", "parms")
NUM_FIELDS = ("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "vb", "tau2", "se.tau2", "QE", "QEp", "QM", "QMp",
              "I2", "H2", "dfs", "ddf", "weights", "s2w", "level")
LS_FIELDS = ("alpha", "se.alpha", "zval.alpha", "pval.alpha", "ci.lb.alpha", "ci.ub.alpha", "QS", "QSp", "va")


def check_case(case):
    """Return a list of problem strings (empty = match)."""
    sp = case["spec"]
    probs = []
    try:
        f = fit_case(sp)
    except Exception as e:  # noqa
        if "error" in case:
            return []
        if case["id"] in ROUNDING_DECIDES_CONVERGENCE and str(e) == "Optimizer (nlminb) did not achieve convergence (convergence = 1).":
            return []
        return ["port raised %s: %s" % (type(e).__name__, str(e)[:200])]
    if "error" in case:
        if case["id"] in FIT_WHERE_R_STOPS:
            return [] if np.all(np.isfinite(np.asarray(f.beta, dtype=float))) else ["beta is not finite"]
        return ["R raised %r but the port returned a fit" % case["error"][:100]]
    cid = case["id"]
    for nm in SCALAR_FIELDS:
        if case.get(nm) is not None:
            try:
                if int(_get(f, nm)) != int(case[nm]):
                    probs.append("%s: %s vs %s" % (nm, _get(f, nm), case[nm]))
            except Exception as e:  # noqa
                probs.append("%s: %r" % (nm, e))
    for nm in NUM_FIELDS:
        if nm in case:
            try:
                _cmp(cid, nm, _get(f, nm), case[nm], probs)
            except AttributeError:
                probs.append("%s: attribute missing" % nm)
            except Exception as e:  # noqa
                probs.append("%s: %r" % (nm, e))
    for nm in ("QMdf",):
        if nm in case:
            try:
                _cmp(cid, nm, f.QMdf, case[nm], probs)
            except Exception as e:  # noqa
                probs.append("%s: %r" % (nm, e))
    if case.get("R2") is not None and "R2" in case:
        try:
            if case["R2"] == {}:
                if f.R2 is not None and not (np.size(f.R2) == 0):
                    probs.append("R2 should be empty")
            else:
                _cmp(cid, "R2", f.R2, case["R2"], probs)
        except Exception as e:  # noqa
            probs.append("R2: %r" % (e,))
    for nm in ("test", "method", "measure"):
        if nm == "measure" and sp["args"].get("measure") in (None, "GEN") and "ai" not in sp["args"]:
            continue   # R reads attr(yi, "measure") of an escalc column; a plain vector has none
        if case.get(nm) is not None and getattr(f, nm) != case[nm]:
            probs.append("%s: %r vs %r" % (nm, getattr(f, nm), case[nm]))
    for nm in ("weighted", "int.only", "int.incl", "slab.null"):
        if case.get(nm) is not None:
            try:
                if bool(_get(f, nm)) != bool(case[nm]):
                    probs.append("%s: %r vs %r" % (nm, _get(f, nm), case[nm]))
            except AttributeError:
                probs.append("%s: attribute missing" % nm)
    if case.get("btt") is not None:
        _cmp(cid, "btt", f.btt, case["btt"], probs)
    if case.get("coefnames") is not None:
        got = list(f.beta_names)
        exp_names = case["coefnames"] if isinstance(case["coefnames"], list) else [case["coefnames"]]
        if [str(z) for z in got] != exp_names:
            probs.append("coefnames: %r vs %r" % (got, case["coefnames"]))
    if case.get("not.na") is not None:
        if [bool(z) for z in f.not_na] != [bool(z) for z in case["not.na"]]:
            probs.append("not.na differs")
    if case.get("slab") is not None:
        if [str(z) for z in f.slab] != [str(z) for z in case["slab"]]:
            probs.append("slab: %r vs %r" % (list(f.slab)[:4], case["slab"][:4]))
    fit = case.get("fit")
    if fit:
        for col in ("ML", "REML"):
            if fit.get(col) is None:
                continue
            try:
                got = [f.fit_stats[col][r] for r in ("ll", "dev", "AIC", "BIC", "AICc")]
                _cmp(cid, "fit." + col, got, fit[col], probs)
            except Exception as e:  # noqa
                probs.append("fit.%s: %r" % (col, e))
    if f.__class__.__name__ == "RmaLs" or "alpha" in case:
        for nm in LS_FIELDS:
            if case.get(nm) is not None:
                try:
                    _cmp(cid, nm, _get(f, nm), case[nm], probs)
                except AttributeError:
                    probs.append("%s: attribute missing" % nm)
                except Exception as e:  # noqa
                    probs.append("%s: %r" % (nm, e))
        if case.get("ll") is not None:
            _cmp(cid, "ll", f.logLik(), case["ll"], probs)
    return probs


_CASES = _O["cases"]
_MATCHED_LS_FILES = {
    "ls-norm": "oracle-e1-ls-norm-live.json",
    "ls-scale-int": "oracle-e1-ls-scale-int-live.json",
    "ls-intercept-F": "oracle-p100-ls-intercept-F-live.json",
}


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
_R_ORDER = bool(_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)   # R's arithmetic for rma.ls: the default on arm64 macOS with Accelerate only
_LS_OFF = {
    "ls-norm": pytest.mark.xfail(not _R_ORDER, strict=True, reason=(
        "location-scale fit with a nearly unidentified scale coefficient (se.alpha about 4.5e4): off the R-order path (other "
        "platforms, or METAFOR_MV_RLINALG=0) the optimiser stops at alpha -24.16167229 where R has -24.16168301 and se.alpha "
        "differs by 4 percent; on arm64 macOS the fit is R's (oracle_uni/oracle-e1-ls-norm-live.json)")),
    "ls-scale-int": pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
        "reference recorded from R on arm64 macOS; on x86-64 the location-scale fit stops a little elsewhere and ci.ub.alpha "
        "differs by 1.2e-8 relative, above the tolerance")),
}


@pytest.mark.parametrize("case", [pytest.param(c, marks=[_LS_OFF[c["id"]]] if c["id"] in _LS_OFF else [], id=c["id"]) for c in _CASES])
def test_rma_case(case, monkeypatch):
    filename = _MATCHED_LS_FILES.get(case["id"])
    if filename and _mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG:
        path = Path(__file__).with_name("oracle_uni") / filename
        reference = C._walk(json.loads(path.read_text()))
        matched, = reference["cases"]
        assert matched["id"] == case["id"] and matched["spec"] == case["spec"]
        assert matched.keys() == case.keys()
        # Fit the inputs serialized with this pinned R result.
        dataset = matched["spec"]["data"]
        monkeypatch.setitem(DATA, dataset, reference["meta"]["data"][dataset])
        case = matched
    probs = check_case(case)
    assert not probs, "%s: %s" % (case["id"], "; ".join(probs))


if __name__ == "__main__":
    bad = 0
    for c in _CASES:
        p = check_case(c)
        if p:
            bad += 1
            print("FAIL", c["id"], "|", "; ".join(p)[:300])
    print("cases", len(_CASES), "failed", bad)
