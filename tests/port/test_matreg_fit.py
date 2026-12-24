# SPDX-License-Identifier: GPL-2.0-or-later
"""matreg() against the real-R oracle planning/w5/oracle-w5-matreg.json (metafor 5.3.4).  rtol 1e-10 (atol 1e-12), error cases must raise.
Not covered (no port): print/summary text, confint, predict."""
import json
import warnings

import numpy as np

from metafor.matreg_fit import matreg

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_mv", "oracle-w5-matreg.json")
OUT = _op.output_path("out-py-matreg.json")
O = json.load(open(ORACLE))
MATS = {k: (np.array(v["mat"], dtype=float), v["names"]) for k, v in O["mats"].items()}
MEANS = np.array([1.5, -0.5, 2.0, 0.25])  # = means in make-w5-matreg.R (y, x1, x2, x3)
RT, AT = 1e-10, 1e-12


def run(c):
    s = c["spec"]
    m, nm = MATS[s["R"]]
    kw = dict(y=s["y"], R=(m, nm) if nm else m)
    if s.get("x") is not None:
        kw["x"] = s["x"]
    if s.get("n") is not None:
        kw["n"] = s["n"]
    if s.get("V") is not None:
        kw["V"] = MATS[s["V"]][0]
    for k in ("cov", "ztor", "nearpd", "level"):
        if k in s:
            kw[k] = s[k]
    if s.get("means"):
        kw["means"] = MEANS
    return matreg(**kw)


def arr(x):
    if x is None:
        return np.array([np.nan])
    return np.array([np.nan if v is None else v for v in np.ravel(x)], dtype=float) if isinstance(x, list) else np.array([x], dtype=float)


def cmp(res, c):
    worst, bad = 0.0, []
    def chk(name, got, exp):
        nonlocal worst
        g, e = arr(got).ravel(), arr(exp).ravel()
        if g.shape != e.shape:
            bad.append("%s shape %s vs %s" % (name, g.shape, e.shape)); return
        if not (np.isnan(g) == np.isnan(e)).all():
            bad.append("%s NaN pattern" % name); return
        ok = ~np.isnan(e)
        if ok.any():
            gap = float(np.max(np.abs(g[ok] - e[ok]) / np.maximum(np.abs(e[ok]), 1e-300)))
            worst = max(worst, gap)
            if not np.allclose(g[ok], e[ok], rtol=RT, atol=AT):
                bad.append("%s gap %.3g" % (name, gap))
    for k, v in c["tab"].items():
        chk("tab." + k, res["tab"][k], v)
    rn = c["rownames"] if isinstance(c["rownames"], list) else [c["rownames"]]
    assert list(res["rownames"]) == rn, (res["rownames"], rn)
    chk("vb", np.asarray(res["vb"]), c["vb"])
    for k in ("R2", "R2adj", "Fp", "QM", "QMp", "p", "df.residual", "sigma2.ml", "sigma2.reml", "nobs", "parms", "deviance"):
        if c.get(k) not in (None, {}):
            chk(k, res.get(k), c[k])
    if c.get("F") not in (None, {}):
        chk("F", np.asarray(res["F"], dtype=float), c["F"])   # R: c(value, df1, df2)
    if c.get("Fdf") not in (None, {}):
        chk("Fdf", res["Fdf"], c["Fdf"])
    if c.get("fit.stats"):
        for mth, vals in c["fit.stats"].items():
            for k, v in zip(("ll", "dev", "AIC", "BIC", "AICc"), vals):
                chk("fit.%s.%s" % (mth, k), res["fit.stats"][mth][k], v)
        chk("logLik", res.logLik(), c["logLik"]); chk("AIC", res.AIC(), c["AIC"]); chk("sigma", res.sigma(), c["sigma"])
    chk("coef", res.coef(), c["coef"])
    return worst, bad


def main():
    out, nok, nfail, nerr = {}, 0, 0, 0
    for c in O["cases"]:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                res, err = run(c), None
            except Exception as e:  # noqa: BLE001
                res, err = None, "%s: %s" % (type(e).__name__, e)
        if "error" in c:
            ok = err is not None
            msg = "R: %s | port: %s" % (c["error"], err)
            nerr += ok
        elif err is not None:
            ok, msg = False, "port error: " + err
        else:
            worst, bad = cmp(res, c)
            ok, msg = not bad, "; ".join(bad)
        nok += ok
        nfail += (not ok)
        out[c["id"]] = {"error": err} if res is None else {
            "beta": res["tab"]["beta"].tolist(), "se": res["tab"]["se"].tolist(), "vb": np.asarray(res["vb"]).tolist(), "R2": res["R2"], "error": None}
        print("%-4s %-22s %s" % ("ok" if ok else "FAIL", c["id"], "" if ok else msg))
    json.dump(out, open(OUT, "w"))
    print("matreg oracle cases: %d, matched R: %d (error cases matched: %d), NOT matched: %d" % (len(O["cases"]), nok, nerr, nfail))
    return nfail


def test_matreg_oracle():
    assert main() == 0


if __name__ == "__main__":
    main()
