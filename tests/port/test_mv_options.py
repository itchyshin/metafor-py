# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv() arguments that R passes through '...': vccon (equality constraints on variance components), beta (fixed
coefficients), optbeta (coefficients optimised together with the variance components) and the penalties lambda1 and
lambda2, and control nearpd=True (Matrix::nearPD), against R metafor 5.3-4 (oracle_pygap3/mv_options.json, make_mv_options.R; dat.berkey1998 and
dat.konstantopoulos2011).

Tolerances (gaps measured on arm64 macOS).  Estimates rtol 1e-6; nlminb stops when the objective changes by less
than 1e-10 relative, so on a flat optimum the estimates agree less closely than the likelihood does: the penalised
fits (lambda1, lambda2) agree to 6.4e-6 and are held to 1e-4, and 'beta-fixed-uncentred' (year not centred and its
slope fixed at 0, sigma2 = 86.5, standard error 597) to 3.4e-5, held to 2e-4.  The log-likelihood that was maximised
agrees to 1e-9; the other one (ML for a REML fit) is not at its maximum, so the fit statistics carry atol 1e-5.
With optbeta the standard errors come from a numerical Hessian over all parameters: rtol 2e-3.
Printed text: R's lines, numbers compared with the tolerance of the case.
Number of parameters ('parms', which enters AIC, BIC and AICc): R 5.3-4 leaves estimated components without an
entry in 'vccon' out of the count, and subtracts fixed components from the number of ids; the count used here is
the number of estimated quantities (see POSSIBLE-R-ISSUES).  The cases where the two counts differ are checked
against the corrected count, the others against R.
Run: python tests/port/test_mv_options.py   (also collected by pytest)."""
import json
import os
import sys
import warnings

import numpy as np

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from test_ls_options import close, num, text_matches  # noqa: E402

O = json.load(open(os.path.join(HERE, "oracle_pygap3", "mv_options.json")))
B = {k: np.array(v) for k, v in O["berkey"].items()}
K = {k: np.array(v) for k, v in O["kon"].items()}
BD = dict(yi=B["yi"].astype(float), outcome=B["outcome"], trial=B["trial"])
KD = dict(yi=K["yi"].astype(float), vi=K["vi"].astype(float), district=K["district"], school=K["school"], year=K["year"])
BV = B["V"].astype(float)
RT, HT = 1e-6, 2e-3

bk = dict(yi="yi", V=BV, random="~ outcome | trial", data=BD)
kn = dict(yi="yi", V="vi", random="~ 1 | district/school", data=KD)
CALLS = {
    "vccon-tau2": dict(bk, mods="~ outcome - 1", struct="UN", vccon={"tau2": [1, 1]}),
    "vccon-tau2-rho": dict(bk, mods="~ outcome - 1", struct="UN", vccon={"tau2": [1, 1], "rho": [1]}),
    "vccon-tau2-ML": dict(bk, mods="~ outcome - 1", struct="HCS", method="ML", vccon={"tau2": [1, 1], "rho": [1]}),
    "vccon-sigma2": dict(kn, vccon={"sigma2": [1, 1]}),
    "vccon-sigma2-free": dict(kn, vccon={"sigma2": [1, 2]}),
    "vccon-sigma2-fix": dict(kn, sigma2=[0.05, np.nan], vccon={"sigma2": [1, 1]}),
    "vccon-len": dict(kn, sigma2=[0.05, np.nan], vccon={"sigma2": [1, 1, 1]}),
    "vccon-diag": dict(bk, mods="~ outcome - 1", struct="DIAG", vccon={"tau2": [1, 1]}),
    "beta-fixed": dict(bk, mods="~ outcome - 1", struct="UN", beta=[np.nan, 0.3]),
    "beta-fixed-ML": dict(kn, mods="~ I(year - 1990)", method="ML", beta=[np.nan, 0.01]),
    "beta-fixed-uncentred": dict(kn, mods="~ year", method="ML", beta=[np.nan, 0]),
    "beta-all-fixed": dict(kn, beta=0.1),
    "beta-len": dict(kn, beta=[0.1, 0.2]),
    "optbeta": dict(bk, mods="~ outcome - 1", struct="UN", optbeta=True),
    "optbeta-ML": dict(kn, method="ML", optbeta=True),
    "optbeta-beta": dict(bk, mods="~ outcome - 1", struct="UN", optbeta=True, beta=[np.nan, 0.3]),
    "optbeta-weights": dict(kn, W=1 / KD["vi"], optbeta=True),
    "lambda2": dict(bk, mods="~ outcome", struct="UN", lambda2=5),
    "lambda1": dict(bk, mods="~ outcome", struct="UN", lambda1=2),
    "lambda12-noint": dict(bk, mods="~ outcome - 1", struct="CS", lambda1=1, lambda2=3, method="ML"),
    "init-na": dict(kn, control={"sigma2.init": [0.1, np.nan]}),
    "init-len-sigma2": dict(kn, control={"sigma2.init": [0.1, 0.2, 0.3]}),
    "init-len-tau2": dict(bk, mods="~ outcome - 1", struct="UN", control={"tau2.init": [0.1, 0.2, 0.3]}),
    "init-len-rho": dict(bk, mods="~ outcome - 1", struct="UN", control={"rho.init": [0.1, 0.2]}),
    "init-na-rho": dict(bk, mods="~ outcome - 1", struct="UN", control={"rho.init": np.nan}),
    "init-ok": dict(bk, mods="~ outcome - 1", struct="UN", control={"tau2.init": [0.1, 0.2], "rho.init": 0.3}),
    "nearpd-UN": dict(bk, mods="~ outcome - 1", struct="UN", control={"nearpd": True}),
    "nearpd-multilevel": dict(kn, control={"nearpd": True}),
    "nearpd-UN-ML-mods": dict(bk, mods="~ outcome", struct="UN", method="ML", control={"nearpd": True}),
}
# parms as R 5.3-4 reports it -> the number of estimated quantities (coefficients, components, correlations)
PARMS_CORRECTED = {"vccon-tau2": (3, 4), "vccon-sigma2-fix": (0, 1), "vccon-diag": (3, 3)}
EST = ("beta", "sigma2", "tau2", "rho", "gamma2", "phi", "QE", "QEp")
SE = ("se", "zval", "pval", "ci.lb", "ci.ub", "vb", "QM", "QMp")
HESS_CASES = ("optbeta", "optbeta-ML", "optbeta-beta", "lambda2", "lambda1", "lambda12-noint")
EST_TOL = {"lambda2": 1e-4, "lambda1": 1e-4, "lambda12-noint": 1e-4, "beta-fixed-uncentred": 2e-4}


def fit(cid):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_mv(**CALLS[cid])


def check_case(cid):
    e = O["cases"][cid]
    if "error" in e:
        try:
            fit(cid)
        except Exception as err:  # noqa: BLE001
            assert str(err) == e["error"], (cid, str(err), e["error"])
            return
        raise AssertionError("%s: R stops with %r" % (cid, e["error"]))
    r = fit(cid)
    probs = []
    for nm in EST + SE:
        rt = HT if (nm in SE and cid in HESS_CASES) else EST_TOL.get(cid, RT)
        g = getattr(r, nm.replace(".", "_"))
        if not close(g, e[nm], rt):
            probs.append("%s: %s vs %s" % (nm, np.ravel(g)[:6], num(e[nm])[:6]))
    r_parms, want = PARMS_CORRECTED.get(cid, (e["parms"], e["parms"]))
    assert e["parms"] == r_parms, (cid, e["parms"])
    if int(r.parms) != want:
        probs.append("parms %s vs %s" % (r.parms, want))
    fs = [r.fit_stats["ML"][k] for k in r.fit_stats.rows] + [r.fit_stats["REML"][k] for k in r.fit_stats.rows]
    e_fs = num(e["fit.stats"])
    idx = [0, 1, 5, 6] if r_parms != want else list(range(10))   # ll and deviance do not depend on the count
    if not np.allclose(np.array(fs)[idx], e_fs[idx], rtol=RT, atol=1e-5, equal_nan=True):
        probs.append("fit.stats: %s vs %s" % (np.array(fs)[idx], e_fs[idx]))
    assert bool(r.optbeta) == bool(e["optbeta"]), cid
    t = text_matches(r, e["print"], HT if cid in HESS_CASES else EST_TOL.get(cid, 1e-5))
    if t:
        probs.append("print text: %s" % t)
    assert not probs, (cid, probs)


def test_vccon():
    for cid in ("vccon-tau2", "vccon-tau2-rho", "vccon-tau2-ML", "vccon-sigma2", "vccon-sigma2-free", "vccon-sigma2-fix",
                "vccon-len", "vccon-diag"):
        check_case(cid)


def test_vccon_constrained_components_are_equal():
    r = fit("vccon-tau2")
    assert r.tau2[0] == r.tau2[1]
    r = fit("vccon-sigma2")
    assert r.sigma2[0] == r.sigma2[1]


def test_beta_fixed():
    for cid in ("beta-fixed", "beta-fixed-ML", "beta-fixed-uncentred", "beta-all-fixed", "beta-len"):
        check_case(cid)


def test_optbeta():
    for cid in ("optbeta", "optbeta-ML", "optbeta-beta", "optbeta-weights"):
        check_case(cid)


def test_penalties():
    for cid in ("lambda2", "lambda1", "lambda12-noint"):
        check_case(cid)


def test_starting_value_checks():
    for cid in ("init-na", "init-len-sigma2", "init-len-tau2", "init-len-rho", "init-na-rho", "init-ok"):
        check_case(cid)


def test_nearpd():
    for cid in ("nearpd-UN", "nearpd-multilevel", "nearpd-UN-ML-mods"):
        check_case(cid)


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception as err:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(err)[:1800])
    sys.exit(1 if fails else 0)
