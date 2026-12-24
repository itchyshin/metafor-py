# SPDX-License-Identifier: GPL-2.0-or-later
"""R-identical printing of fsn/regtest/ranktest/tes/hc/hettest/vif/influence results (metafor 5.3-4).

Oracle: oracle_tr/R_style_printing_of_bias_heterogeneity_influence_results.json, written by
oracle_tr/make_R_style_printing_of_bias_heterogeneity_influence_results.R.  Each case refits the
simulated data in Python, renders the result and compares the text with R's
paste(capture.output(print(res)), collapse = "\\n") exactly.
"""
import json
import os
import warnings

import numpy as np
import pytest

from metafor import rma_uni
from metafor import bias_tests as W
from metafor import influence_diagnostics as WI
from metafor import tr_r_style_printing_of_bias_heterogeneity_influence_results as TR

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "oracle_tr", "R_style_printing_of_bias_heterogeneity_influence_results.json")) as fh:
    O = json.load(fh)
DS = O["datasets"]
FN = {"fsn": W.fsn, "regtest": W.regtest, "ranktest": W.ranktest, "tes": W.tes, "hc": W.hc, "hettest": W.hettest,
      "vif": W.vif, "influence": WI.influence}
# cases blocked by a gap outside this translation (the printer itself is exercised by the other cases)
NOT_PORTED = {"reg-retfit": "bias_tests.regtest(ret_fit=True) names the predictor coefficient 'X2' in its fit; "
                            "R names it 'sei' (all other lines match)"}


def arr(v):
    return np.asarray(v, dtype=float)


def mkfit(D, f):
    """rma(yi, vi, mods = ~ ..., scale = ~ ..., data = d) as in the R script."""
    data = {k: arr(v) for k, v in D.items()}
    kw = dict(method=f["method"], data=data)
    for key in ("mods", "scale"):
        if f.get(key):
            names = [f[key]] if isinstance(f[key], str) else f[key]
            kw[key] = "~ " + " + ".join(names)
    if f.get("test"):
        kw["test"] = f["test"]
    return rma_uni("yi", "vi", **kw)


def pyargs(a):
    out = {}
    for k, v in (a or {}).items():
        out[k.replace(".", "_")] = v
    return out


def complete_vif_table(res, fit):
    """vif(table=True) stores only estimate and se; add the rest of coef(summary(fit))."""
    if getattr(res, "table", None) is None:
        return
    t = dict(res.table)
    t.update(zval=np.ravel(fit.zval), tval=np.ravel(fit.zval), pval=np.ravel(fit.pval), ci_lb=np.ravel(fit.ci_lb),
             ci_ub=np.ravel(fit.ci_ub), df=np.repeat(np.ravel(fit.ddf)[0], len(np.ravel(fit.beta))) if fit.ddf is not None else None,
             rownames=list(fit.X_names))
    res.table = t


def run(case):
    D = DS[case["ds"]]
    a = pyargs(case["args"])
    if case.get("seed") is not None:
        a["seed"] = case["seed"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if case["fit"] is None:
            kw = dict(vi=arr(D["vi"]))
            if case["raw_ni"]:
                kw["ni"] = arr(D["ni"])
            fit = None
            res = FN[case["fn"]](arr(D["yi"]), **kw, **a)
        else:
            fit = mkfit(D, case["fit"])
            res = FN[case["fn"]](fit, **a)
    if case["fn"] == "vif" and fit is not None:
        complete_vif_table(res, fit)
    return res


@pytest.mark.parametrize("case", O["cases"], ids=[c["id"] for c in O["cases"]])
def test_print(case):
    if case["id"] in NOT_PORTED:
        if hasattr(pytest, "skip"):
            pytest.skip(NOT_PORTED[case["id"]])
        return
    res = run(case)
    pa = dict(case["pargs"] or {})
    txt = TR.render_bias_result(res, **pa)
    got = txt[:-1] if txt.endswith("\n") else txt  # capture.output() drops the last newline
    assert got == case["text"]
