# SPDX-License-Identifier: GPL-2.0-or-later
"""W2: result methods (predict, confint, anova, coef, vcov, fitted, residuals, weights, ranef, blup, rstandard,
hatvalues, fitstats, logLik/AIC/BIC, leave1out, influence ...) against real R metafor 5.3-4.

Oracle: planning/w2/oracle-w2-methods.json (make-w2-methods.R).  A call where R raised an error passes only if the
port raises too.  Fits are built with the same specs as the oracle (oracle meta$models).
"""
import os
import sys
import warnings

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w2_common as C  # noqa: E402
from metafor import rma_mh_peto, rma_uni, transf as T, uni_methods as U  # noqa: E402

_O = C.load("methods")
DATA = _O["meta"]["data"]
MODELS = _O["meta"]["models"]
OVER = {}   # (call id or "*", path) -> (rtol, atol); documented in PROVENANCE-W2-methods.md
_GAP_IDS = ['confint-ls_REML', 'confint-fixed-ls_REML', 'confint-alpha1-ls_REML', 'confint-alpha2-ls_REML', 'confint-ls_ML', 'confint-fixed-ls_ML', 'confint-alpha1-ls_ML', 'confint-alpha2-ls_ML', 'confint-ls_scale_only', 'confint-fixed-ls_scale_only', 'confint-alpha1-ls_scale_only', 'confint-alpha2-ls_scale_only'] + ['predict-ls_REML', 'predict-nm-ls_REML', 'predict-nmns-ls_REML', 'predict-ns-ls_REML', 'predict-nmns-exp-ls_REML', 'predict-nmns-addx-ls_REML', 'predict-nmns-pitype-ls_REML', 'predict-ls_ML', 'predict-nm-ls_ML', 'predict-nmns-ls_ML', 'predict-ns-ls_ML', 'predict-nmns-exp-ls_ML', 'predict-nmns-addx-ls_ML', 'predict-nmns-pitype-ls_ML', 'predict-ls_knha', 'predict-nm-ls_knha', 'predict-nmns-ls_knha', 'predict-ns-ls_knha', 'predict-nmns-exp-ls_knha', 'predict-nmns-addx-ls_knha', 'predict-nmns-pitype-ls_knha', 'predict-ls-scale-only', 'predict-ls-scale-only-ns', 'predict-ls-newscale-wrong', 'predict-ls-intercept0', 'coef-ls_REML', 'vcov-ls_REML', 'fitted-ls_REML', 'vcov-fixed-ls_REML', 'vcov-beta-ls_REML', 'vcov-obs-ls_REML', 'vcov-fitted-ls_REML', 'vcov-resid-ls_REML', 'vcov-marginal-ls_REML', 'vcov-alpha-ls_REML', 'residuals-response-ls_REML', 'residuals-rstandard-ls_REML', 'residuals-pearson-ls_REML', 'residuals-cholesky-ls_REML', 'weights-diagonal-ls_REML', 'weights-matrix-ls_REML', 'coef-ls_scale_only', 'vcov-ls_scale_only', 'fitted-ls_scale_only', 'vcov-fixed-ls_scale_only', 'vcov-beta-ls_scale_only', 'vcov-obs-ls_scale_only', 'vcov-fitted-ls_scale_only', 'vcov-resid-ls_scale_only', 'vcov-marginal-ls_scale_only', 'vcov-alpha-ls_scale_only', 'residuals-response-ls_scale_only', 'residuals-rstandard-ls_scale_only', 'residuals-pearson-ls_scale_only', 'residuals-cholesky-ls_scale_only', 'weights-diagonal-ls_scale_only', 'weights-matrix-ls_scale_only', 'anova-omni-ls_REML', 'anova-btt1-ls_REML', 'anova-btt2-ls_REML', 'anova-btt23-ls_REML', 'anova-btt-adjust-ls_REML', 'anova-btt-digits-ls_REML', 'anova-omni-ls_knha', 'anova-btt1-ls_knha', 'anova-btt2-ls_knha', 'anova-btt23-ls_knha', 'anova-btt-adjust-ls_knha', 'anova-btt-digits-ls_knha', 'anova-Za-ls', 'anova-Za-Z', 'anova-Za-Z-rhs', 'anova-Za-Z-int', 'anova-ls-X-mat']
C.OPT_GAP.update({i: (2e-3, 1e-8) for i in _GAP_IDS})   # measured max gap 1.6e-3   # R nlminb vs port optimum; measured in PROVENANCE-W2-methods.md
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


@pytest.mark.parametrize("call", _CALLS, ids=[c["id"] for c in _CALLS])
def test_method_call(call):
    probs = check_call(call)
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
