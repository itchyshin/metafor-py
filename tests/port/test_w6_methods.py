# SPDX-License-Identifier: GPL-2.0-or-later
"""W6: methods of class "rma.glmm" against the R oracle (planning/w6/oracle-w6-glmm.json, real R 4.6.0, metafor 5.3.4).

Every method case of the oracle (print, summary, coef, vcov, logLik, AIC, BIC, fitstats, nobs, df.residual, formula,
model.matrix, se, residuals, predict, vif, update, labels, emmprep class; and the methods R refuses) is run on the port's
own fit of the same model.  A method output that is computed from the fit inherits the fit's gap to R (lme4's optimiser
stops early, UM.RS standard errors come from an exact Hessian, CM.EL from an exact one): the tolerance of a method case
is therefore max(1e-4, 2 * the largest gap of the fit's beta / se / vb / tau2 / fit.stats, + 1e-6).  Text of print() is
compared with the numbers masked; the exact-text rate is reported separately.

Run:  python3 tests/port/test_w6_methods.py   (prints the table per method)."""
import math
import re
import sys
import warnings

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import test_w6_cmp as C  # noqa: E402
from metafor import w6_glmm_methods as M  # noqa: E402
from metafor.rma_glmm import rma_glmm  # noqa: E402

LABEL = {
    "UM.FS.ML": "OR.bcg.UM.FS.ML", "UM.RS.ML": "OR.bcg.UM.RS.ML", "CM.AL.ML": "OR.bcg.CM.AL.ML",
    "CM.EL.ML": "OR.bcg.CM.EL.ML", "UM.FS.FE": "OR.bcg.UM.FS.FE", "CM.EL.FE": "OR.bcg.CM.EL.FE",
    "IRR.UM.FS.ML": "IRR.hart.UM.FS.ML", "IRR.CM.EL.ML": "IRR.hart.CM.EL.ML", "PLO.ML": "PLO.pritz.ML",
    "PLO.FE": "PLO.pritz.FE", "IRLN.ML": "IRLN.hart.ML", "mods.UM.FS.ML": "OR.bcg.mods-ablat.UM.FS.ML",
    "mods.CM.AL.ML": "OR.bcg.mods-ablat.CM.AL.ML", "mods.UM.FS.FE": "OR.bcg.mods-ablat.UM.FS.FE",
    "mods.CM.AL.FE": "OR.bcg.mods-ablat.CM.AL.FE", "slab": "OR.bcg.slab-author",
}
# the fit "mods.CM.EL.ML" failed in R (nlminb did not converge), so R skipped its method cases ("setup" error case)

_O = C.load_oracle()
META = _O["meta"]
DATA = {k: C.to_data(v) for k, v in META["data"].items()}
CASES = {c["id"]: c for c in _O["cases"]}
_FITS = {}


def _fit(label):
    if label not in _FITS:
        case = CASES[LABEL[label]]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            f = rma_glmm(**C.build_kwargs(case, META, DATA))
        gaps = C.compare_fit(f, case)
        keys = ("beta", "se", "vb", "tau2", "fit.stats.ML", "zval", "ci.lb", "ci.ub")
        g = max([v for k, v in gaps.items() if k in keys and not math.isinf(v)] + [0.0])
        _FITS[label] = (f, max(1e-4, 2 * g) + 1e-6)
    return _FITS[label]


def _val(o):
    v = C.dec(o)
    return v


def _num(o):
    if isinstance(o, dict) and o.get("type") == "list":
        return {n: _num(e) for n, e in zip(o.get("names") or range(len(o["elements"])), o["elements"])}
    return np.asarray(C.dec(o), dtype=float)


def _close(got, want, rtol, atol=1e-9):
    got = np.atleast_1d(np.asarray(got, dtype=float)).ravel()
    want = np.atleast_1d(np.asarray(want, dtype=float)).ravel()
    if got.shape != want.shape:
        return False, math.inf
    nan = np.isnan(want)
    if (np.isnan(got) != nan).any():
        return False, math.inf
    if nan.all():
        return True, 0.0
    d = np.abs(got[~nan] - want[~nan]) / np.maximum(np.abs(want[~nan]), atol)
    return bool(d.max() <= rtol), float(d.max())


_NUM = re.compile(r"-?\d+(?:\.\d+)?%?")


def _mask(lines):
    return [_NUM.sub("#", s.rstrip()) for s in lines]


def run_case(case):
    """Returns (status, detail); status in 'ok', 'err_ok', 'fail', 'err_missed'."""
    fn, label = case["fn"], case.get("fit")
    if fn == "setup":
        return "skip", "R fit failed; method cases skipped in R"
    f, rtol = _fit(label)
    call = case["call"]
    out = case.get("out")
    want_err = "error" in case
    try:
        got = _call(fn, call, f, case, rtol)
    except Exception as e:  # noqa: BLE001
        if want_err:
            msg = str(case["error"]).strip()
            same = (str(e).strip() == msg) or msg.startswith(str(e).strip()[:40])
            return ("err_ok", "") if same else ("fail", "error text differs: %r vs R %r" % (str(e)[:90], msg[:90]))
        return "fail", "%s: %s" % (type(e).__name__, str(e)[:160])
    if want_err:
        return "err_missed", "R error not raised: %s" % str(case["error"])[:100]
    return got


def _call(fn, call, f, case, rtol):
    out = case.get("out")
    if fn == "print.rma.glmm":
        kw = {}
        if "showfit = TRUE" in call:
            kw["showfit"] = True
        if "digits = 1" in call:
            kw["digits"] = 1
        if "signif.stars = FALSE" in call:
            kw["signif_stars"] = False
        txt = M.render_rma_glmm(f, **kw).split("\n")
        want = case["stdout"]
        while txt and txt[-1] == "":
            txt = txt[:-1]
        w = list(want)
        while w and w[-1] == "":
            w = w[:-1]
        a, b = _mask(txt), _mask(w)
        exact = [s.rstrip() for s in txt] == [s.rstrip() for s in w]
        if a == b:
            return "ok", "exact" if exact else "masked"
        i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
        return "fail", "line %d: %r vs R %r" % (i, (txt + [""])[i], (w + [""])[i])
    if fn == "summary.rma":
        s = M.summary(f)
        ok, g = _close(s.beta, _num(out["fields"]["beta"]), rtol)
        return ("ok", "") if ok else ("fail", "beta gap %.2e" % g)
    if fn == "coef.rma":
        ok, g = _close(list(M.coef(f).values()), _num(out), rtol)
        names = list(M.coef(f).keys()) == list(C.dec(out) if False else out.get("names", []))
        return ("ok", "") if ok and names else ("fail", "coef gap %.2e names %s" % (g, names))
    if fn == "coef.summary.rma":
        t = M.coef_summary(f)
        ok, g = _close(t["estimate"], _num(out["columns"]["estimate"]), rtol)
        return ("ok", "") if ok else ("fail", "gap %.2e" % g)
    if fn == "vcov.rma":
        ok, g = _close(M.vcov(f), _num(out), rtol)
        return ("ok", "") if ok else ("fail", "gap %.2e" % g)
    if fn == "logLik.rma":
        ll = M.logLik(f)
        ok, g = _close(float(ll), _num(out), rtol)
        att = out["attributes"]
        ok2 = (ll.nall, ll.nobs, ll.df) == (att["nall"]["value"][0], att["nobs"]["value"][0], att["df"]["value"][0])
        return ("ok", "") if ok and ok2 else ("fail", "gap %.2e attrs %s" % (g, (ll.nall, ll.nobs, ll.df)))
    if fn in ("AIC.rma", "BIC.rma"):
        v = M.AIC(f) if fn == "AIC.rma" else M.BIC(f)
        ok, g = _close(v, _num(out), rtol)
        return ("ok", "") if ok else ("fail", "gap %.2e" % g)
    if fn == "fitstats.rma":
        t = M.fitstats(f)
        ok, g = _close(t["values"], _num(out), rtol)
        return ("ok", "") if ok and t["rownames"] == out["dimnames"][0] else ("fail", "gap %.2e" % g)
    if fn in ("nobs.rma", "df.residual.rma"):
        v = M.nobs(f) if fn == "nobs.rma" else M.df_residual(f)
        return ("ok", "") if v == out["value"][0] else ("fail", "%s vs R %s" % (v, out["value"][0]))
    if fn == "formula.rma":
        v = M.formula(f)
        if out["type"] == "NULL":
            return ("ok", "") if v is None else ("fail", "expected NULL, got %r" % (v,))
        return ("ok", "") if str(v).replace(" ", "") == out["value"].replace(" ", "") else ("fail", "%r vs %r" % (v, out["value"]))
    if fn == "model.matrix.rma":
        ok, g = _close(M.model_matrix(f), _num(out), 1e-12)
        return ("ok", "") if ok else ("fail", "gap %.2e" % g)
    if fn == "se.rma":
        s = M.se(f)
        ok, g = _close(list(s.values()), _num(out), rtol)
        return ("ok", "") if ok else ("fail", "gap %.2e" % g)
    if fn == "labels.rma":
        return ("ok", "") if M.labels(f) == out["value"] else ("fail", "labels differ")
    if fn == "emmprep":
        return ("ok", "") if M.emmprep_class(f) == out["value"][0] else ("fail", "class")
    if fn == "residuals.rma":
        typ = "response"
        if "pearson" in call:
            typ = "pearson"
        if "cholesky" in call:
            typ = "cholesky"
        r = M.residuals(f, type=typ)
        # residuals inherit the absolute error of beta: compare on the scale of beta
        want = _num(out)
        d = float(np.max(np.abs(np.asarray(r, float) - want))) if len(r) == len(want) else math.inf
        scale = max(1.0, float(np.max(np.abs(f.beta))))
        return ("ok", "") if d <= rtol * scale else ("fail", "abs gap %.2e (allowed %.2e)" % (d, rtol * scale))
    if fn == "predict.rma":
        return _predict(call, f, out, rtol)
    if fn == "vif.rma":
        v = M.vif(f)
        wvals = np.asarray(C.dec(out["elements"][0]["elements"][0]["columns"]["vif"]), dtype=float)
        gv = np.array([r["vif"] for r in v.vif], dtype=float)
        ok, g = _close(gv, wvals, rtol)
        return ("ok", "") if ok else ("fail", "vif gap %.2e" % g)
    if fn == "update.rma":
        g = M.update(f, level=90)
        gaps = C.compare_fit(g, case)
        bad = {k: v for k, v in gaps.items() if v > rtol and k in ("ci.lb", "ci.ub", "beta", "level")}
        return ("ok", "") if not bad else ("fail", str(bad))
    if fn in _REFUSED:
        _REFUSED[fn](f)
        return "err_missed", "no error raised"
    return "fail", "unknown method case %s" % fn


_REFUSED = {
    "confint.rma.glmm": lambda f: M.confint(f), "anova.rma": lambda f: M.anova(f),
    "ranef.rma.uni": lambda f: M.ranef(f), "blup.rma.uni": lambda f: M.blup(f), "weights.rma.glmm": lambda f: M.weights(f),
    "rstandard.rma.uni": lambda f: M.rstandard(f), "rstudent.rma.uni": lambda f: M.rstudent(f),
    "hatvalues.rma.uni": lambda f: M.hatvalues(f), "cooks.distance.rma.uni": lambda f: M.cooks_distance(f),
    "simulate.rma": lambda f: M.simulate(f), "qqnorm.rma.glmm": lambda f: M.qqnorm(f), "plot.rma.glmm": lambda f: M.plot(f),
    "profile.rma.uni": lambda f: M.profile(f), "permutest.rma.uni": lambda f: M.permutest(f),
    "robust.rma.uni": lambda f: M.robust(f), "fsn": lambda f: M.fsn(f), "regtest.rma": lambda f: M.regtest(f),
    "trimfill.rma.uni": lambda f: M.trimfill(f), "as.data.frame.rma": lambda f: M.as_data_frame(f),
}


def _predict(call, f, out, rtol):
    kw = {}
    m = re.search(r"newmods = matrix\((c\([^)]*\)|\d+:\d+), ncol = (\d)\)", call)
    if m:
        v = m.group(1)
        if v.startswith("c("):
            vals = [float(t) for t in v[2:-1].split(",")]
        else:
            lo, hi = v.split(":")
            vals = list(range(int(lo), int(hi) + 1))
        kw["newmods"] = np.array(vals, dtype=float).reshape(-1, int(m.group(2)), order="F")
    else:
        m = re.search(r"newmods = (c\([^)]*\)|[\d.]+)", call)
        if m:
            s_ = m.group(1)
            kw["newmods"] = [float(t) for t in s_[2:-1].split(",")] if s_.startswith("c(") else float(s_)
    if "level = 90" in call:
        kw["level"] = 90
    if "intercept = FALSE" in call:
        kw["intercept"] = False
    if "addx = TRUE" in call:
        kw["addx"] = True
    if "slab = c(" in call:
        kw["slab"] = ["a", "b"]
    if "vcov = TRUE" in call:
        kw["vcov"] = True
    if "digits" in call:
        kw["digits"] = 2
    if "transf = exp" in call:
        kw["transf"] = np.exp
    from metafor import transf as T
    if "transf.ilogit" in call:
        kw["transf"] = T.transf_ilogit
    if "tau2.levels = 1" in call:
        kw["tau2_levels"] = 1
    if "newmods2" in call:
        kw["newmods2"] = 1
    res = M.predict(f, **kw)
    ref = out["elements"][0] if "vcov = TRUE" in call else out
    bad = []
    if "vcov = TRUE" in call:
        ok, g = _close(res.vcov, _num(out["elements"][1]), rtol)
        if not ok:
            bad.append("vcov %.1e" % g)
        res = res.pred
    names = ref["names"]
    for n, e in zip(names, ref["elements"]):
        if n in ("pred", "se", "ci.lb", "ci.ub", "pi.lb", "pi.ub", "cr.lb", "cr.ub"):
            ok, g = _close(getattr(res, n.replace(".", "_")), _num(e), rtol, atol=1e-8)
            if not ok:
                bad.append("%s %.1e" % (n, g))
    return ("ok", "") if not bad else ("fail", ", ".join(bad))


RESULTS = {}


def run_all():
    if RESULTS:
        return RESULTS
    for cid, case in CASES.items():
        if case["fn"] in ("rma.glmm", "setup") or "fit" not in case:
            continue
        try:
            RESULTS[cid] = (run_case(case), case["fn"])
        except Exception as e:  # noqa: BLE001
            RESULTS[cid] = (("fail", "%s: %s" % (type(e).__name__, str(e)[:120])), case["fn"])
    return RESULTS


def _group(fn_prefixes):
    r = run_all()
    return {k: v for k, v in r.items() if v[1] in fn_prefixes}


def _check(group):
    bad = {k: v[0][1] for k, v in group.items() if v[0][0] not in ("ok", "err_ok", "skip")}
    assert not bad, "%d failing: %s" % (len(bad), dict(list(bad.items())[:8]))


def test_print_summary():
    _check(_group({"print.rma.glmm", "summary.rma"}))


def test_accessors():
    _check(_group({"coef.rma", "coef.summary.rma", "vcov.rma", "logLik.rma", "AIC.rma", "BIC.rma", "fitstats.rma",
                   "nobs.rma", "df.residual.rma", "formula.rma", "model.matrix.rma", "se.rma", "labels.rma",
                   "emmprep"}))


def test_residuals_predict_vif_update():
    _check(_group({"residuals.rma", "predict.rma", "vif.rma", "update.rma"}))


def test_refused_methods_raise_with_R_text():
    _check(_group(set(_REFUSED) | {"confint.rma.glmm"}))


def report(file=sys.stdout):
    r = run_all()
    by = {}
    for cid, ((st, det), fn) in r.items():
        by.setdefault(fn, []).append((cid, st, det))
    file.write("%-26s %5s %5s %5s %5s\n" % ("method (R fn)", "cases", "match", "R-err", "FAIL"))
    tot = [0, 0, 0, 0]
    for fn, rows in sorted(by.items()):
        n = len(rows)
        ok = sum(s == "ok" for _, s, _ in rows)
        eo = sum(s == "err_ok" for _, s, _ in rows)
        bad = [(c, s, d) for c, s, d in rows if s not in ("ok", "err_ok", "skip")]
        file.write("%-26s %5d %5d %5d %5d\n" % (fn, n, ok, eo, len(bad)))
        for c, s, d in bad:
            file.write("    UNMATCHED %s [%s] %s\n" % (c, s, d))
        tot = [tot[0] + n, tot[1] + ok, tot[2] + eo, tot[3] + len(bad)]
    file.write("%-26s %5d %5d %5d %5d\n" % ("TOTAL", *tot))


if __name__ == "__main__":
    report()
