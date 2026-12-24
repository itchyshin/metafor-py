# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv() against R metafor 5.3-4 on the model classes used by Williams et al. (2026).

Williams, C., et al. (2026). Meta-analysis with the glmmTMB R package. Research Synthesis Methods, doi 10.1017/rsm.2026.10128,
compare glmmTMB (with its equalto() covariance) with metafor::rma.mv() on three cases: a multilevel model for dat.assink2016
(17 studies, 100 effects, V from vcalc(rho = 0.6)), a phylogenetic model with five random terms, and a bivariate unstructured
model for the BCG trials in long format.  This file checks the same model classes on SIMULATED data of the same shape (no row of a
real data set is stored).  Fixture: tests/port/data/paper_equalto_fixture.json (seed 20261130; paper_equalto_make_fixture.R);
oracle: tests/port/data/paper_equalto_oracle_r534.json (R 5.3-4, nlminb rel.tol 1e-10; paper_equalto_make_oracle.R).  R, Python and
Julia read the same fixture, so all three see identical numbers.

Cases
  assink-like   rma.mv(yi, V = vcalc(vi, cluster = study, obs = id, rho = 0.6), random = list(~1|study, ~1|id)), REML and ML:
                mu, se, zval, pval, ci, sigma2, logLik, deviance, AIC, BIC, AICc, QE.
  REMLf         the same REML fit with control = list(REMLf = FALSE): the logLik that the paper says matches glmmTMB.  R's default is
                REMLf = TRUE, and so is the default here; the ML fit does not depend on the option.
  bcg-like      bivariate UN model, random = ~ group | study, long format, REML and ML, REMLf TRUE and FALSE.
  phylo5        five random terms (experiment, ACC, species, phylo with R = correlation matrix, id) and a no-intercept factor
                moderator.  tests/test_parity_gaps_phylo_mv.py covers a two-term phylogenetic model with a near-singular R and a
                boundary variance; this case adds the multi-term structure of the paper and is not a repeat of it.
  real-data     skipped when tests/port/data/local_only/assink2016.csv is absent: checks the numbers printed in the paper for the
                real dat.assink2016.  LOCAL ONLY, never shipped (create the file with paper_equalto_export_assink_local.R).

Tolerances (largest measured gap in brackets, printed by the __main__ report): multilevel and phylogenetic fits: estimates, se, zval,
pval, ci, sigma2 rtol 1e-6 and atol 1e-8; logLik, deviance, AIC, BIC, AICc, QE rtol 1e-8.  Bivariate UN fit: beta and se rtol 5e-6
(1.6e-6), tau2 rtol 1e-5 (5.0e-6), rho rtol 5e-6 (1.2e-6): the UN likelihood is flat near its maximum, so the variance components are
the least tightly determined quantities; the fit statistics keep rtol 1e-8.  Real-data test: absolute 5e-5, the rounding of the
paper's four printed decimals (4.6e-5).

Run: PYTHONPATH=src python tests/test_paper_equalto_regression.py   (or pytest)
"""
import json
import os
import warnings

import matplotlib
import numpy as np

matplotlib.use("Agg")

import metafor as mf  # noqa: E402

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "port", "data")
with open(os.path.join(HERE, "paper_equalto_fixture.json")) as _f:
    FX = json.load(_f)
with open(os.path.join(HERE, "paper_equalto_oracle_r534.json")) as _f:
    OR = json.load(_f)

CTL = {"optimizer": "nlminb", "rel.tol": 1e-10}   # the same optimizer setting as the R oracle
GAPS = {}       # largest relative gap to the R oracle, by quantity
GAPS_ABS = {}   # real-data test: absolute gap to the printed number
_CACHE = {}


def _quiet(fn, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fn(*a, **kw)


def _close(name, got, exp, rtol, atol=0.0):
    got, exp = np.ravel(np.asarray(got, float)), np.ravel(np.asarray(exp, float))
    np.testing.assert_allclose(got, exp, rtol=rtol, atol=atol, err_msg=name)
    GAPS[name] = max(GAPS.get(name, 0.0), float(np.max(np.abs(got - exp) / np.maximum(np.abs(exp), 1e-300))))


def _check(f, o, method, tag, rtol=1e-6, atol=1e-8):
    _close(tag + " beta", f.beta, o["beta"], rtol, atol)
    _close(tag + " se", f.se, o["se"], rtol, atol)
    _close(tag + " zval", f.zval, o["zval"], rtol, atol)
    _close(tag + " pval", f.pval, o["pval"], rtol, atol)
    _close(tag + " ci_lb", f.ci_lb, o["ci.lb"], rtol, atol)
    _close(tag + " ci_ub", f.ci_ub, o["ci.ub"], rtol, atol)
    if o["sigma2"] is not None:
        _close(tag + " sigma2", f.sigma2, o["sigma2"], rtol, atol)
    _close(tag + " QE", f.QE, o["QE"], 1e-8)
    assert f.k == o["k"] and f.QEdf == o["QEdf"]
    st = f.fit_stats[method]
    for key in ("ll", "dev", "AIC", "BIC", "AICc"):
        _close(tag + " " + key, st[key], o[key], 1e-8)


def _assink(method, remlf):
    key = ("assink", method, remlf)
    if key not in _CACHE:
        A = FX["assink"]
        V = _quiet(mf.vcalc, "vi", cluster="study", obs="id", data=A, rho=0.6)
        _close("assink sum(V)", np.sum(V), OR["vcv_sum"], 1e-12)
        _CACHE[key] = _quiet(mf.rma_mv, "yi", V, random=["~ 1 | study", "~ 1 | id"], data=A, method=method,
                             control=dict(CTL, REMLf=remlf))
    return _CACHE[key]


def _bcg(method, remlf):
    key = ("bcg", method, remlf)
    if key not in _CACHE:
        B = {k: np.array(v, dtype=object if k == "group" else float) for k, v in FX["bcg"].items()}
        _CACHE[key] = _quiet(mf.rma_mv, "yi", "vi", mods="~ group - 1", random="~ group | study", struct="UN", data=B,
                             method=method, control=dict(CTL, REMLf=remlf))
    return _CACHE[key]


def _phylo5(remlf):
    key = ("phylo5", remlf)
    if key not in _CACHE:
        P = FX["phylo"]
        D = {k: np.array(P[k], dtype=float if k in ("yi", "vi") else object)
             for k in ("yi", "vi", "species", "phylo", "ACC", "experiment", "Nfixing", "id")}
        Rm = np.array(P["R"], dtype=float)
        _CACHE[key] = _quiet(mf.rma_mv, "yi", "vi", mods="~ Nfixing - 1",
                             random=["~ 1 | experiment", "~ 1 | ACC", "~ 1 | species", "~ 1 | phylo", "~ 1 | id"],
                             R={"phylo": (Rm, P["Rnames"])}, data=D, method="REML", control=dict(CTL, REMLf=remlf))
    return _CACHE[key]


def test_assink_like_multilevel_reml_default_remlf():
    f = _assink("REML", True)
    _check(f, OR["assink-REML-REMLfTRUE"], "REML", "assink REML")
    assert f.k == 100 and list(np.ravel(f.s_nlevels)) == [17, 100]


def test_assink_like_multilevel_ml():
    _check(_assink("ML", True), OR["assink-ML-REMLfTRUE"], "ML", "assink ML")


def test_remlf_default_is_true_and_matches_r():
    """R default is REMLf = TRUE; REMLf = FALSE drops 0.5 * log|X'X| from the REML logLik and leaves the estimates unchanged."""
    from metafor.rma_mv import _CON_DEFAULTS
    assert _CON_DEFAULTS["REMLf"] is True
    t, fl = _assink("REML", True), _assink("REML", False)
    o_t, o_f = OR["assink-REML-REMLfTRUE"], OR["assink-REML-REMLfFALSE"]
    _check(fl, o_f, "REML", "assink REML REMLf=FALSE")
    # the two logLik values differ by 0.5 * log(X'X) = 0.5 * log(k) for an intercept-only model
    _close("REMLf ll difference", t.fit_stats["REML"]["ll"] - fl.fit_stats["REML"]["ll"], 0.5 * np.log(100), 1e-8)
    _close("REMLf sigma2 unchanged", fl.sigma2, t.sigma2, 1e-6, 1e-8)
    # ML does not depend on the option
    _close("ML ll, REMLf TRUE vs FALSE", _assink("ML", False).fit_stats["ML"]["ll"], _assink("ML", True).fit_stats["ML"]["ll"], 1e-10)
    _close("R: ML ll, REMLf TRUE vs FALSE", OR["assink-ML-REMLfFALSE"]["ll"], OR["assink-ML-REMLfTRUE"]["ll"], 1e-10)
    assert abs(o_t["ll"] - o_f["ll"] - 0.5 * np.log(100)) < 1e-6


def test_bcg_like_bivariate_unstructured():
    for method, remlf, name in (("REML", True, "bcg-UN-REML-REMLfTRUE"), ("REML", False, "bcg-UN-REML-REMLfFALSE"),
                                ("ML", True, "bcg-UN-ML-REMLfTRUE")):
        f, o = _bcg(method, remlf), OR[name]
        # R orders factor levels vacc, ctrl (set explicitly); align Python's order by the coefficient name
        order = [i for i, n in enumerate(f.beta_names) if "vacc" in str(n)] + [i for i, n in enumerate(f.beta_names) if "ctrl" in str(n)]
        assert len(order) == 2
        _close(name + " beta", np.ravel(f.beta)[order], o["beta"], 5e-6, 1e-8)
        _close(name + " se", np.ravel(f.se)[order], o["se"], 5e-6, 1e-8)
        _close(name + " QE", f.QE, o["QE"], 1e-8)
        st = f.fit_stats[method]
        for key in ("ll", "dev", "AIC", "BIC", "AICc"):
            _close(name + " " + key, st[key], o[key], 1e-8)
        # tau2 (one per group, same order) and rho; the UN likelihood is flat in these, so tau2 gets rtol 1e-5 (measured 5.0e-6)
        _close(name + " tau2", np.ravel(f.tau2)[order], o["tau2"], 1e-5, 1e-8)
        _close(name + " rho", f.rho, o["rho"], 5e-6, 1e-8)


def test_phylogenetic_five_random_terms():
    for remlf, name in ((True, "phylo5-REML-REMLfTRUE"), (False, "phylo5-REML-REMLfFALSE")):
        f, o = _phylo5(remlf), OR[name]
        _check(f, o, "REML", name)
        assert list(np.ravel(f.s_nlevels)) == [14, 9, 24, 24, 72]


def test_scale_with_random_effect_term_is_not_supported():
    """R: rma(scale = ~ 1 | g) does not fit a random effect in the scale model.  It hands '1 | g' to model.matrix() as a logical
    expression, drops the redundant column with a warning and returns an ordinary location-scale model with an intercept-only scale
    model.  Python refuses the term instead of mis-parsing it, which is the safer behaviour; neither supports random effects there."""
    s = OR["scale_re"]
    assert s["model_class"] == "rma.ls" and s["alpha_names"] == "intrcpt" and "Redundant predictors" in s["warnings"]
    d = {"yi": [0.1 * i for i in range(10)], "vi": [0.2] * 10, "g": [1, 2, 3, 4, 5] * 2}
    try:
        r = _quiet(mf.rma_uni, "yi", "vi", scale="~ 1 | g", data=d)
    except Exception as e:  # noqa: BLE001  any error is acceptable; a silent random-effect fit would not be
        assert "|" in str(e) or "formula" in str(e).lower()
    else:  # if it ever mimics R, it must be an intercept-only scale model
        assert len(r.alpha) == 1


# ---------------------------------------------------------------------------------------------------------------------------
# LOCAL ONLY: the real dat.assink2016, checked against the numbers printed in the paper.  Skipped when the file is absent.
# ---------------------------------------------------------------------------------------------------------------------------
LOCAL = os.path.join(HERE, "local_only", "assink2016.csv")


def _skip(msg):
    try:
        import pytest
        pytest.skip(msg)
    except ImportError:
        print("SKIP", msg)


def test_real_assink2016_matches_printed_paper_numbers():
    if not os.path.exists(LOCAL):
        return _skip("local-only data file absent (create it with tests/port/data/paper_equalto_export_assink_local.R)")
    import csv
    with open(LOCAL) as fh:
        rows = list(csv.DictReader(fh))
    A = {k: np.array([float(r[k]) for r in rows]) for k in ("study", "id", "yi", "vi")}
    assert len(rows) == 100 and len(set(A["study"])) == 17
    V = mf.vcalc("vi", cluster="study", obs="id", data=A, rho=0.6)
    f = _quiet(mf.rma_mv, "yi", V, random=["~ 1 | study", "~ 1 | id"], data=A, method="REML", control=CTL)
    tol = 5e-5   # four printed decimals
    exp = {"mu": 0.3678, "se": 0.0965, "zval": 3.8097, "pval": 0.0001, "ci_lb": 0.1786, "ci_ub": 0.5570, "s1": 0.0807, "s2": 0.1545,
           "ll": -72.7667, "dev": 145.5334, "AIC": 151.5334, "BIC": 159.3188, "AICc": 151.7861, "QE": 745.4385}
    st = f.fit_stats["REML"]
    got = {"mu": f.beta[0], "se": f.se[0], "zval": f.zval[0], "pval": f.pval[0], "ci_lb": f.ci_lb[0], "ci_ub": f.ci_ub[0],
           "s1": f.sigma2[0], "s2": f.sigma2[1], "ll": st["ll"], "dev": st["dev"], "AIC": st["AIC"], "BIC": st["BIC"],
           "AICc": st["AICc"], "QE": f.QE}
    for k, v in exp.items():
        assert abs(got[k] - v) <= tol, (k, got[k], v)
        GAPS_ABS["real assink " + k] = abs(got[k] - v)
    # the paper: metafor's REML logLik equals glmmTMB's only with REMLf = FALSE
    g = _quiet(mf.rma_mv, "yi", V, random=["~ 1 | study", "~ 1 | id"], data=A, method="REML", control=dict(CTL, REMLf=False))
    assert g.fit_stats["REML"]["ll"] < st["ll"] and abs(g.fit_stats["REML"]["ll"] - (st["ll"] - 0.5 * np.log(100))) < 1e-6


if __name__ == "__main__":
    for n, fn in sorted(globals().items()):
        if n.startswith("test_") and callable(fn):
            fn()
            print("PASS", n)
    print("largest relative gaps to the R oracle:")
    for k, v in sorted(GAPS.items(), key=lambda kv: -kv[1])[:10]:
        print("  %-45s %.2e" % (k, v))
    if GAPS_ABS:
        print("real data, largest absolute gap to the printed number: %.2e" % max(GAPS_ABS.values()))
