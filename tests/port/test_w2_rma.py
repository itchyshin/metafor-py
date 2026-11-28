# SPDX-License-Identifier: GPL-2.0-or-later
"""W2: compare metafor.rma_uni (all option levels) with real R metafor 5.3-4.

Oracle: planning/w2/oracle-w2-rma.json made by planning/w2/make-w2-rma.R.  A case where R raises an error
passes only if the port also raises an exception.  Tolerances: rtol 1e-8, atol 1e-10 unless a documented
override in W2_TOL (measured gap in PROVENANCE-W2-rma.md).
"""
import os
import sys
import warnings

import numpy as np
import pytest

from metafor import rma_uni

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w2_common as C  # noqa: E402

_O = C.load("rma")
DATA = _O["meta"]["data"]
RTOL, ATOL = C.RTOL, C.ATOL
W2_TOL = {}   # (case id or "*", field) -> (rtol, atol); each entry is documented in PROVENANCE-W2-rma.md
PFIELDS = C.PFIELDS


def build_args(sp):
    return C.build_args(sp, DATA)


def fit_case(sp):
    dd, kw = build_args(sp)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_uni(data=dd, **kw)


_GAP_IDS = ['mods-ablat-x-year', 'ls-alpha-fixed', 'ls-REML', 'ls-ML', 'ls-scale-only', 'ls-scale-only-ML', 'ls-scale-int', 'ls-scale-year', 'ls-scale-2', 'ls-knha', 'ls-t', 'ls-adhoc', 'ls-att', 'ls-btt', 'ls-level', 'ls-weighted-F', 'ls-weights', 'ls-subset', 'ls-na', 'ls-tau2', 'ls-beta-fixed', 'ls-intercept-F', 'ls-intercept-F-mods', 'ls-alloc', 'ls-optimizer-optim', 'ls-optimizer-nlminb', 'ls-hesspack-pracma', 'ls-skiphes']
C.OPT_GAP.update({i: (2e-3, 1e-8) for i in _GAP_IDS})   # measured max gap 6.7e-4 (se.alpha), 2.5e-5 (location part) (see PROVENANCE-W2-rma.md); ls-norm excluded on purpose


def _tol(cid, name):
    if cid in C.OPT_GAP and (cid, name) not in W2_TOL:
        return C.OPT_GAP[cid][0], (0.0 if name in PFIELDS else C.OPT_GAP[cid][1])
    return W2_TOL.get((cid, name), W2_TOL.get(("*", name), (RTOL, 0.0 if name in PFIELDS else ATOL)))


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
        return ["port raised %s: %s" % (type(e).__name__, str(e)[:200])]
    if "error" in case:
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


@pytest.mark.parametrize("case", _CASES, ids=[c["id"] for c in _CASES])
def test_rma_case(case):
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
