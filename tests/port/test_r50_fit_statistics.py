# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.0-1 cross-check: fit statistics (AIC, BIC, logLik, deviance, nobs, df_residual, fitted) against
oracle_r50/fit_statistics.json (metafor 5.0-1, R 4.6.0; make_fit_statistics.R; simulated data only).
Tolerance 1e-8 relative (atol 1e-12); nothing loosened, failures are recorded and listed.  No pytest needed:
run `python tests/port/test_r50_fit_statistics.py` (also collected by pytest as one test per fit/statistic)."""
import json
import os
import warnings

import numpy as np

from metafor import rma_uni, rma_mv, rma_mh, rma_peto, uni_methods as U
from metafor.matreg_fit import matreg

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_r50", "fit_statistics" + os.environ.get("METAFOR_ORACLE_SUFFIX", "") + ".json")))
IN, OUT = O["inputs"], O["outputs"]
RT, AT = 1e-8, 1e-12

D = {k: np.array([r[k] for r in IN["dat"]], dtype=float) for k in ("yi", "vi", "mod1", "mod2", "study", "grp")}
T = {k: np.array([r[k] for r in IN["tab"]], dtype=float) for k in ("ai", "bi", "ci", "di")}
D["study"] = D["study"].astype(int)
D["grp"] = D["grp"].astype(int)
M12 = np.column_stack([D["mod1"], D["mod2"]])


def build(name):
    kw = dict(yi=D["yi"], vi=D["vi"])
    if name == "rma_FE":
        return rma_uni(method="FE", **kw)
    if name == "rma_REML":
        return rma_uni(method="REML", **kw)
    if name == "rma_ML":
        return rma_uni(method="ML", **kw)
    if name == "rma_REML_mods":
        return rma_uni(method="REML", mods=M12, **kw)
    if name == "rma_ML_mods":
        return rma_uni(method="ML", mods=M12, **kw)
    if name == "rma_FE_mods":
        return rma_uni(method="FE", mods=D["mod1"].reshape(-1, 1), **kw)
    if name == "rma_mv":
        return rma_mv("yi", "vi", random="~ 1 | study", data=D, method="REML")
    if name == "rma_mv_ML":
        return rma_mv("yi", "vi", mods="~ mod1", random=["~ 1 | grp", "~ 1 | study"], data=D, method="ML")
    if name == "rma_mh":
        return rma_mh(ai=T["ai"], bi=T["bi"], ci=T["ci"], di=T["di"])
    if name == "rma_peto":
        return rma_peto(ai=T["ai"], bi=T["bi"], ci=T["ci"], di=T["di"])
    raise KeyError(name)


def flt(x):
    return float(np.asarray(x, dtype=float).ravel()[0])


def ll_parts(x):
    """logLik may be a float or an object carrying value/df."""
    if isinstance(x, (int, float, np.floating)):
        return float(x), None
    v = getattr(x, "value", None)
    df = getattr(x, "df", None)
    return (float(v) if v is not None else flt(x)), (None if df is None else float(df))


def getters(f):
    return dict(AIC=lambda: U.AIC(f), BIC=lambda: U.BIC(f), logLik=lambda: U.logLik(f),
                deviance=lambda: U.deviance(f), nobs=lambda: U.nobs(f), df_residual=lambda: U.df_residual(f),
                fitted=lambda: U.fitted(f))


def close(g, e):
    g, e = np.asarray(g, dtype=float).ravel(), np.asarray(e, dtype=float).ravel()
    if g.shape != e.shape:
        return False, "shape %s vs %s" % (g.shape, e.shape)
    gap = float(np.max(np.abs(g - e) / np.maximum(np.abs(e), 1e-300))) if g.size else 0.0
    return bool(np.allclose(g, e, rtol=RT, atol=AT)), "max rel gap %.3g" % gap


def check_one(fit_name, stat):
    """Returns (ok, message)."""
    exp = OUT[fit_name]
    if fit_name == "matreg":
        r = matreg(y="y", x=["x1", "x2"], R=(np.array(IN["R"], dtype=float), ["y", "x1", "x2"]), n=IN["n_matreg"])
        got = {"AIC": r.AIC, "BIC": r.BIC, "logLik": r.logLik}[stat]()
    else:
        got = getters(build(fit_name))[stat]()
    e = exp.get(stat)
    if stat == "logLik":
        v, df = ll_parts(got)
        ok, msg = close(v, e["value"])
        if df is not None and df != e["df"]:
            return False, "logLik df %s vs %s" % (df, e["df"])
        if df is None:
            msg += " (df attr not exposed; value only)"
        return ok, msg
    return close(got, e)


CASES = [(n, s) for n, v in OUT.items() for s in (("AIC", "BIC", "logLik") if n == "matreg" else
         ("AIC", "BIC", "logLik", "deviance", "nobs", "df_residual", "fitted"))]


def test_fit_statistics():
    import pytest
    bad = []
    for n, s in CASES:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                ok, msg = check_one(n, s)
            except Exception as ex:  # noqa: BLE001
                ok, msg = False, "%s: %s" % (type(ex).__name__, ex)
        if not ok:
            bad.append("%s.%s %s" % (n, s, msg))
    assert not bad, "\n".join(bad)


def main():
    npass, nfail, fails = 0, 0, []
    for n, s in CASES:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                ok, msg = check_one(n, s)
            except Exception as ex:  # noqa: BLE001
                ok, msg = False, "%s: %s" % (type(ex).__name__, ex)
        print("%-4s %-14s %-12s %s" % ("ok" if ok else "FAIL", n, s, msg))
        if ok:
            npass += 1
        else:
            nfail += 1
            fails.append("%s.%s: %s" % (n, s, msg))
    print("\nR 5.0-1 fit_statistics: %d passed, %d failed of %d" % (npass, nfail, npass + nfail))
    for f in fails:
        print("  FAILED", f)


if __name__ == "__main__":
    main()
