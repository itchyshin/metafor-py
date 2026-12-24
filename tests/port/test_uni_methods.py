# SPDX-License-Identifier: GPL-2.0-or-later
"""result methods (predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, rstandard,
hatvalues, fitstats, logLik/AIC/BIC, leave1out, influence ...) against real R metafor 5.3-4.

Oracle: planning/w2/oracle-w2-methods.json (make-w2-methods.R).  A call where R raised an error passes only if the
port raises too.  Fits are built with the same specs as the oracle (oracle meta$models).
"""
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import warnings

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracle_common as C  # noqa: E402
from metafor import _mv_optim, rma_mh_peto, rma_uni, transf as T, uni_methods as U  # noqa: E402

_O = C.load("methods")
DATA = _O["meta"]["data"]
MODELS = _O["meta"]["models"]
OVER = {}   # (call id or "*", path) -> (rtol, atol); documented in PROVENANCE-uni-methods.md
# Calls on location-scale fits: since 2026-11-30 the optimizer is the translation of R's nlminb(), so 63 of the 78
# call ids that needed rtol 2e-3 pass at the default tolerance (among them the two confint cases that did not pass at
# all).  The entries below are the quantities that come from the numerical Hessian of the scale part (standard errors of
# alpha and what is computed from them); the noise of that Hessian is 1e-5 to 1e-3 relative, in R as well (see
# test_rma_uni.py and PROVENANCE-rma-uni.md).  Tolerance: smallest of 1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 2e-3 that is at
# least 3 x the largest gap measured on arm64 macOS and x86-64 Linux, never above the former 2e-3
# (predict-ls-scale-only-ns ci.ub: measured 1.7e-3 and 2.6e-3, kept at 2e-3, so it fails on the second machine as before).
_HESS_OVER = {('anova-Za-Z', 'result.QS'): 0.001, ('anova-Za-Z', 'result.QSp'): 1e-05, ('anova-Za-Z', 'result.pval'): 1e-05,
              ('anova-Za-Z', 'result.se'): 0.001, ('anova-Za-Z', 'result.zval'): 0.001, ('anova-Za-Z-int', 'result.QS'): 0.002,
              ('anova-Za-Z-int', 'result.QSp'): 1e-05, ('anova-Za-Z-int', 'result.pval'): 1e-05, ('anova-Za-Z-int', 'result.se'): 0.002,
              ('anova-Za-Z-int', 'result.zval'): 0.002, ('anova-Za-Z-rhs', 'result.QS'): 0.001, ('anova-Za-Z-rhs', 'result.QSp'): 0.0001,
              ('anova-Za-Z-rhs', 'result.pval'): 0.0001, ('anova-Za-Z-rhs', 'result.se'): 0.001, ('anova-Za-Z-rhs', 'result.zval'): 0.001,
              ('anova-Za-ls', 'result.QS'): 0.001, ('anova-Za-ls', 'result.QSp'): 1e-05,
              ('predict-ls-newscale-wrong', 'result.ci.lb'): 0.0001, ('predict-ls-newscale-wrong', 'result.ci.ub'): 0.001,
              ('predict-ls-newscale-wrong', 'result.se'): 0.001, ('predict-ls-scale-only-ns', 'result.ci.lb'): 0.002,
              ('predict-ls-scale-only-ns', 'result.ci.ub'): 0.002, ('predict-ls-scale-only-ns', 'result.se'): 0.002,
              ('predict-ns-ls_ML', 'result.ci.ub'): 1e-07, ('predict-ns-ls_ML', 'result.se'): 1e-07,
              ('predict-ns-ls_REML', 'result.ci.lb'): 0.0001, ('predict-ns-ls_REML', 'result.ci.ub'): 0.002,
              ('predict-ns-ls_REML', 'result.se'): 0.001, ('predict-ns-ls_knha', 'result.ci.lb'): 0.0001,
              ('predict-ns-ls_knha', 'result.ci.ub'): 0.001, ('predict-ns-ls_knha', 'result.se'): 0.001,
              ('vcov-alpha-ls_REML', 'result'): 0.001, ('vcov-alpha-ls_scale_only', 'result'): 0.002,
              ('vcov-fixed-ls_REML', 'result.alpha'): 0.001, ('vcov-fixed-ls_scale_only', 'result.alpha'): 0.002,
              ('vcov-ls_REML', 'result.alpha'): 0.001, ('vcov-ls_scale_only', 'result.alpha'): 0.002}
OVER.update({k: (rt, C.ATOL) for k, rt in _HESS_OVER.items()})   # the default atol of this suite
_FITS = {}
_MHARGS = dict(ai="@tpos", bi="@tneg", ci="@cpos", di="@cneg")


def get_fit(name):
    if name in _FITS:
        return _FITS[name]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if name.startswith("mh_"):
            _, kw = C.build_args(dict(data="bcg", args=_MHARGS), DATA)
            f = rma_mh_peto.rma_mh(measure=name[3:], **kw)
        elif name == "peto":
            _, kw = C.build_args(dict(data="bcg", args=_MHARGS), DATA)
            f = rma_mh_peto.rma_peto(**kw)
        else:
            dd, kw = C.build_args(MODELS[name], DATA)
            f = rma_uni(data=dd, **kw)
    _FITS[name] = f
    return f


TRANSF = {"exp": np.exp, "transf.ztor": T.transf_ztor, "transf.ilogit": T.transf_ilogit}
FNMAP = {"predict": "predict", "confint": "confint", "anova": "anova", "coef": "coef", "vcov": "vcov", "fitted": "fitted",
         "residuals": "residuals", "weights": "weights", "ranef": "ranef", "blup": "blup", "rstandard": "rstandard",
         "rstudent": "rstudent", "hatvalues": "hatvalues", "cooks.distance": "cooks_distance", "dfbetas": "dfbetas",
         "influence": "influence", "leave1out": "leave1out", "logLik": "logLik", "deviance": "deviance", "AIC": "AIC",
         "BIC": "BIC", "fitstats": "fitstats", "df.residual": "df_residual", "nobs": "nobs"}


def port_args(args):
    kw = {}
    for k, v in args.items():
        if k in (".other", ".others"):
            continue
        if isinstance(v, dict) and ".mat" in v:
            v = np.array([[np.nan if z is None else z for z in (r if isinstance(r, list) else [r])] for r in v[".mat"]], dtype=float)
        elif k == "transf" and isinstance(v, str):
            v = TRANSF[v]
        elif isinstance(v, list):
            v = np.array([np.nan if z is None else z for z in v], dtype=float) if not (v and isinstance(v[0], str)) else v
        kw[k.replace(".", "_")] = v
    return kw


def run_call(c):
    if not isinstance(c["args"], dict):
        c["args"] = {}
    x = get_fit(c["fit"])
    fn = getattr(U, FNMAP[c["fn"]], None)
    if fn is None:
        raise NotImplementedError("uni_methods.%s does not exist" % FNMAP[c["fn"]])
    pos = [x]
    if c["args"].get(".other"):
        pos.append(get_fit(c["args"][".other"]))
    for o in c["args"].get(".others") or []:
        pos.append(get_fit(o))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fn(*pos, **port_args(c["args"]))


SKIP_KEYS = ("slab", "digits", "transf", "X", "Z", "tau2.levels", "gamma2.levels", "level")


def check_call(c):
    probs = []
    try:
        got = run_call(c)
    except Exception as e:  # noqa
        if "error" in c:
            return []
        return ["port raised %s: %s" % (type(e).__name__, str(e)[:200])]
    if "error" in c:
        return ["R raised %r but the port returned a result" % c["error"][:90]]
    exp = c.get("result")
    if exp is None:
        return probs
    C.cmp_tree(c["id"], "result", exp, got, probs, OVER, skip=SKIP_KEYS if c["fn"] in ("predict", "blup", "ranef") else ())
    return probs


_CALLS = _O["calls"]


def _matched_ls_calls():
    if not (_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG):
        return {}
    path = Path(__file__).with_name("oracle_uni") / "ls-methods-identical.json"
    reference = json.loads(path.read_text())
    assert all(DATA["bcg"][key] == values for key, values in reference["inputs"].items())
    assert all(MODELS[key] == spec for key, spec in reference["models"].items())
    return {call["id"]: call for call in reference["calls"]}


_MATCHED_LS_CALLS = _matched_ls_calls()


def _using_matched_ls_result(call):
    ref = _MATCHED_LS_CALLS.get(call["id"])
    if ref is None:
        return call
    assert all(call[key] == ref[key] for key in ("fit", "fn", "args"))
    call = deepcopy(call)
    result = call["result"]
    if call["fn"] == "predict":
        assert ref["numeric"].keys() == {"pred", "se", "ci.lb", "ci.ub"}
        for field, value in ref["numeric"].items():
            result[field][".v"] = value
    elif call["args"]:
        result["random"]["data"] = ref["numeric"]
    else:
        assert ref["numeric"].keys() == {"1", "2"}
        for key, values in ref["numeric"].items():
            result[key]["random"]["data"] = values
    return call


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_R_ORDER = bool(_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)   # R's arithmetic for rma.ls: the default on arm64 macOS with Accelerate only
_LS_OFF = {
    "predict-ls-scale-only-ns": pytest.mark.xfail(not _R_ORDER, strict=True, reason=(
        "predict() of a scale-only location-scale fit: off the R-order path (other platforms, or METAFOR_MV_RLINALG=0) the "
        "fit's vcov of alpha differs and ci.ub differs by 3.3e-3 relative; on arm64 macOS the fit is R's "
        "(oracle_uni/ls-methods-identical.json)")),
}


@pytest.mark.parametrize("call", [pytest.param(c, marks=[_LS_OFF[c["id"]]] if c["id"] in _LS_OFF else [], id=c["id"]) for c in _CALLS])
def test_method_call(call):
    probs = check_call(_using_matched_ls_result(call))
    assert not probs, "%s: %s" % (call["id"], "; ".join(probs))


if __name__ == "__main__":
    import collections
    bad = 0
    by = collections.Counter()
    for c in _CALLS:
        p = check_call(c)
        if p:
            bad += 1
            by[c["fn"]] += 1
            print("FAIL", c["id"], "|", "; ".join(p)[:260])
    print("calls", len(_CALLS), "failed", bad, dict(by))
