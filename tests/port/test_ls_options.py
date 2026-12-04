# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_uni() options checked against R metafor 5.3-4 (oracle_pygap3/ls_options.json, make_ls_options.R, dat.bcg):
tau2 = Inf, and for location-scale models link="identity" (R's constrOptim), optbeta=True (with a fixed beta, with
starting values) and randhet=True (with a fixed omega2), with their printed text, R's error and warning messages, and
predict / coef / vcov / fitstats / confint / profile on such fits.

Tolerances.  Estimates, tau2, log-likelihood and fit statistics: rtol 1e-6, atol 1e-7 (largest gap measured on arm64
macOS: 2.1e-7, in a fit whose scale intercept is 99 because optbeta switches the rescaling of Z off).  Standard errors and everything computed from them come from a numerical Hessian (numDeriv, r = 8) that
amplifies the rounding noise of the likelihood; R differs from itself by up to 2.5e-3 in such fields between two BLAS
libraries, so they are held to rtol 2e-3 (largest gap measured here: 9e-5).  Printed text must have R's layout line by
line; the numbers in it are compared with the tolerance of their kind.
Two cases follow R's intent where R 5.3-4 stops with an internal error (see POSSIBLE-R-ISSUES): tau2 = Inf in a
model with one coefficient, and randhet=TRUE on a model without a scale part.
Run: python tests/port/test_ls_options.py   (also collected by pytest)."""
import json
import math
import os
import re
import warnings

import numpy as np

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_pygap3", "ls_options.json")))
D = {k: np.array(v, dtype=float) for k, v in O["data"].items()}
YI, VI = D["yi"], D["vi"]
SIM = {k: np.array(v, dtype=float) for k, v in O["simrh"].items()}   # simulated, k = 60 (make_ls_options.R)
RT, HT = 1e-6, 2e-3

EST = ("beta", "tau2", "I2", "H2", "QE", "QEp", "alpha", "fit.stats", "R2", "omega2")
HESS = ("se", "zval", "pval", "ci.lb", "ci.ub", "vb", "QM", "QMp", "se.alpha", "zval.alpha", "pval.alpha", "ci.lb.alpha",
        "ci.ub.alpha", "va", "QS", "QSp", "vcovmat", "se.omega2", "ci.lb.omega2", "ci.ub.omega2", "s2w")

CALLS = {
    "inf-mods": dict(mods="~ ablat", tau2=np.inf),
    "inf-mods-knha": dict(mods="~ ablat", tau2=np.inf, test="knha"),
    "inf-mods2-t": dict(mods="~ ablat + year", tau2=np.inf, test="t", btt=2),
    "inf-unweighted": dict(mods="~ ablat", tau2=np.inf, weighted=False),
    "id-mods": dict(mods="~ ablat", scale="~ ablat", link="identity"),
    "id-scale-year": dict(scale="~ year", link="identity", method="ML"),
    "id-scale-only": dict(scale="~ 1", link="identity"),
    "id-noscaleZ": dict(scale="~ year", link="identity", control={"scaleZ": False}),
    "id-optbeta": dict(mods="~ ablat", scale="~ year", link="identity", optbeta=True),
    "id-maxit": dict(scale="~ year", link="identity", control={"maxit": 20}),
    "id-reltol": dict(scale="~ year", link="identity", control={"reltol": 1e-12}),
    "id-alpha-min": dict(scale="~ year", link="identity", control={"alpha.min": -1, "alpha.max": 1}),
    "id-optim": dict(scale="~ year", link="identity", control={"optimizer": "optim"}),
    "id-init-neg": dict(scale="~ year", link="identity", control={"alpha.init": [-1, 0]}),
    "log-constrOptim": dict(scale="~ year", control={"optimizer": "constrOptim"}),
    "ob-mods": dict(mods="~ ablat", scale="~ ablat", optbeta=True),
    "ob-ML": dict(mods="~ ablat", scale="~ year", optbeta=True, method="ML"),
    "ob-beta-fixed": dict(mods="~ ablat", scale="~ year", optbeta=True, beta=[np.nan, -0.03]),
    "ob-knha": dict(mods="~ ablat", scale="~ year", optbeta=True, test="knha"),
    "ob-beta-init": dict(mods="~ ablat", scale="~ year", optbeta=True, control={"beta.init": [0, 0]}),
    "ob-unweighted": dict(scale="~ year", optbeta=True, weighted=False),
    "ob-weights": dict(scale="~ year", optbeta=True, weights=1 / VI),
    "ob-beta-len": dict(mods="~ ablat", scale="~ year", optbeta=True, beta=[1, 2, 3]),
    "ob-uni": dict(optbeta=True),
    "rh-scale": dict(scale="~ ablat", randhet=True),
    "rh-mods": dict(mods="~ ablat", scale="~ 1", randhet=True),
    "rh-omega2-fixed": dict(scale="~ ablat", randhet=True, omega2=0.2),
    "rh-omega2-init": dict(scale="~ ablat", randhet=True, control={"omega2.init": 0.5}),
    "rh-identity": dict(scale="~ ablat", randhet=True, link="identity"),
    "rhs-scale": dict(scale="~ x", randhet=True, _data="sim"),
    "rhs-mods": dict(mods="~ x", scale="~ x", randhet=True, _data="sim"),
    "rhs-omega2-fixed": dict(mods="~ x", scale="~ x", randhet=True, omega2=0.5, _data="sim"),
}


def num(v):
    conv = {"NA": np.nan, "NaN": np.nan, "Inf": np.inf, "-Inf": -np.inf, None: np.nan}
    return np.array([conv[a] if (a is None or isinstance(a, str)) else a for a in (v if isinstance(v, list) else [v])],
                    dtype=float)


def close(g, e, rt):
    g, e = np.asarray(g, dtype=float).ravel(order="F"), num(e)
    if g.shape != e.shape or not (np.isnan(g) == np.isnan(e)).all():
        return False
    fin = np.isfinite(e)
    return bool((g[~fin & ~np.isnan(e)] == e[~fin & ~np.isnan(e)]).all()
                and np.allclose(g[fin], e[fin], rtol=rt, atol=1e-7))


def fit(cid, record=None):
    kw = dict(CALLS[cid])
    dat = SIM if kw.pop("_data", "bcg") == "sim" else D
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = mf.rma_uni(dat["yi"], dat["vi"], data=dat, **kw)
    if record is not None:
        record.extend(str(x.message) for x in w)
    return r


def text_matches(got, exp, rt):
    """Same lines; numbers may differ by rt (relative) or one unit of the last printed digit."""
    got = [ln for ln in str(got).split("\n")]
    while got and got[0] == "":
        got.pop(0)
    while got and got[-1] == "":
        got.pop()
    exp = list(exp)
    while exp and exp[0] == "":
        exp.pop(0)
    while exp and exp[-1] == "":
        exp.pop()
    if len(got) != len(exp):
        return "line count %d vs %d" % (len(got), len(exp))
    numre = re.compile(r"^[<=(]*-?\d+\.?\d*[%),;]*$")
    for a, b in zip(got, exp):
        if a == b:
            continue
        ta, tb = a.split(), b.split()
        if len(ta) != len(tb) or len(a) != len(b):
            return "%r vs %r" % (a, b)
        for x, y in zip(ta, tb):
            if x == y:
                continue
            if not (numre.match(x) and numre.match(y)):
                return "%r vs %r" % (a, b)
            fx, fy = (float(re.sub(r"[^0-9.\-]", "", t)) for t in (x, y))
            dec = len(y.split(".")[1].rstrip("%),;")) if "." in y else 0
            if abs(fx - fy) > max(rt * abs(fy), 1.5 * 10.0 ** (-dec)):
                return "%r vs %r" % (a, b)
    return ""


def _get(r, name):
    if name == "fit.stats":
        fs = r.fit_stats
        return [fs["ML"][k] for k in fs.rows] + [fs["REML"][k] for k in fs.rows]
    return getattr(r, name.replace(".", "_"))


def check_case(cid):
    e = O["cases"][cid]
    if "error" in e:
        try:
            fit(cid)
        except Exception as err:  # noqa: BLE001
            assert str(err) == e["error"], (cid, str(err), e["error"])
            return
        raise AssertionError("%s: R stops with %r" % (cid, e["error"]))
    msgs = []
    r = fit(cid, msgs)
    ew = [e["warnings"]] if isinstance(e["warnings"], str) else list(e["warnings"])
    assert sorted(msgs) == sorted(ew), (cid, msgs, ew)
    probs = []
    for nm in EST + HESS:
        if nm in e:
            if not close(_get(r, nm), e[nm], RT if nm in EST else HT):
                probs.append("%s: %s vs %s" % (nm, np.ravel(_get(r, nm))[:6], num(e[nm])[:6]))
    assert int(r.parms) == e["parms"] and r.method == e["method"], (cid, r.parms, r.method)
    for nm in ("optbeta", "randhet", "link"):
        if nm in e:
            assert getattr(r, nm) == e[nm], (cid, nm)
    for nm in ("alpha.fix", "beta.fix"):
        if nm in e:
            assert list(np.atleast_1d(getattr(r, nm.replace(".", "_")))) == list(np.atleast_1d(e[nm])), (cid, nm)
    if "omega2.fix" in e:
        assert bool(r.omega2_fix) == e["omega2.fix"], cid
    for what, obj in (("print", r), ("summary", mf.summary(r))):
        t = text_matches(obj, e[what], HT)
        if t:
            probs.append("%s text: %s" % (what, t))
    assert not probs, (cid, probs)


def test_tau2_inf():
    for cid in ("inf-mods", "inf-mods-knha", "inf-mods2-t", "inf-unweighted"):
        check_case(cid)


def test_tau2_inf_single_coefficient_returns_the_intended_fit():
    """R 5.3-4 stops ("invalid 'nrow' value"): diag(rep(Inf, p)) with p = 1 is diag(Inf).  The fit R intends is
    the unweighted mean with an infinite variance."""
    assert O["cases"]["inf-int-only"]["error"].startswith("invalid 'nrow' value")
    r = mf.rma_uni(YI, VI, tau2=np.inf)
    assert math.isclose(float(r.beta[0]), float(np.mean(YI)), rel_tol=1e-12)
    assert np.isinf(r.se).all() and r.tau2 == np.inf and float(r.pval[0]) == 1.0
    assert "Inf" in str(r)


def test_identity_link():
    for cid in ("id-mods", "id-scale-year", "id-scale-only", "id-noscaleZ", "id-optbeta", "id-reltol", "id-optim"):
        check_case(cid)


def test_identity_link_errors():
    for cid in ("id-maxit", "id-alpha-min", "id-init-neg", "log-constrOptim"):
        check_case(cid)


def test_optbeta():
    for cid in ("ob-mods", "ob-ML", "ob-beta-fixed", "ob-knha", "ob-beta-init", "ob-uni"):
        check_case(cid)


def test_optbeta_errors():
    for cid in ("ob-unweighted", "ob-weights", "ob-beta-len"):
        check_case(cid)


def test_randhet():
    """omega2 fixed by the user: the integrated likelihood and its optimum are well defined (BCG and simulated data)."""
    for cid in ("rh-omega2-fixed", "rhs-omega2-fixed", "rh-identity"):
        check_case(cid)


def test_randhet_with_omega2_estimated():
    """With one estimate per study omega2 is hardly identified: in every data set tried, the simulated one with a
    true omega2 of 0.6 included, R's estimate ends between 2e-7 and 2e-5.  There the integrals (relative tolerance
    1e-4) are noisy, the finite-difference gradient is noise, and where nlminb stops, and whether it ends with code 0
    or with false convergence, is decided by the last bits of the likelihood (on arm64 macOS three of the five fits
    end exactly as in R, 'rhs-mods' ends at omega2 = 3e-7 where R ends at 2e-5, and 'rh-omega2-init' ends with R's
    convergence error after the same 37 iterations).  Accepted: R's fit; or a fit at the same boundary (omega2 below
    1e-3, coefficients within 1e-3, a log-likelihood not lower than R's by more than 1e-5); or R's convergence
    error."""
    outcome = {}
    for cid in ("rh-scale", "rh-mods", "rh-omega2-init", "rhs-scale", "rhs-mods"):
        e = O["cases"][cid]
        try:
            check_case(cid)
            outcome[cid] = "as R"
        except ValueError as err:
            assert str(err) == "Optimizer (nlminb) did not achieve convergence (convergence = 1).", (cid, str(err))
            outcome[cid] = "convergence error"
        except AssertionError:
            r = fit(cid)
            assert float(r.omega2) < 1e-3 and float(num(e["omega2"])[0]) < 1e-3, (cid, r.omega2)
            assert close(r.beta, e["beta"], 1e-3) and close(r.alpha, e["alpha"], 1e-3), (cid, r.beta, r.alpha)
            assert r.fit_stats["ML"]["ll"] >= float(num(e["fit.stats"])[0]) - 1e-5, (cid, r.fit_stats["ML"]["ll"])
            outcome[cid] = "same boundary"
    print("randhet with omega2 estimated:", outcome)


def test_randhet_without_scale_is_ignored_with_a_warning():
    """R 5.3-4 warns and then stops with "object 'opt.res' not found"; the warning says what is meant."""
    e = O["cases"]["rh-uni"]
    assert e["error"] == "object 'opt.res' not found"
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = mf.rma_uni(YI, VI, randhet=True)
    assert [str(x.message) for x in w] == [e["warnings"]]
    assert close(r.tau2, mf.rma_uni(YI, VI).tau2, 1e-14)


def _pred(p, e, rt):
    for nm in ("pred", "se", "ci.lb", "ci.ub", "pi.lb", "pi.ub"):
        if e.get(nm) is not None:
            assert close(p[nm], e[nm], rt), (nm, np.ravel(p[nm])[:4], num(e[nm])[:4])


def test_methods_on_identity_and_optbeta_fits():
    M = O["methods"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        rid = mf.rma_uni(YI, VI, mods="~ ablat", scale="~ ablat", data=D, link="identity")
        rid2 = mf.rma_uni(YI, VI, scale="~ year", data=D, link="identity", method="ML")
        rob = mf.rma_uni(YI, VI, mods="~ ablat", scale="~ year", data=D, optbeta=True)
        _pred(mf.predict(rid), M["predict_id"], 1e-6)
        _pred(mf.predict(rid2, newscale=[1950, 1970]), M["predict_id2_newscale"], HT)
        _pred(mf.predict(rob, newmods=[10, 30]), M["predict_ob"], HT)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        p = mf.predict(rid, newscale=[10, 30, 60, 80])
    assert M["predict_id_newscale_warn"] in [str(x.message) for x in w]
    _pred(p, M["predict_id_newscale"], 1e-6)
    for fun, key in ((mf.confint, "confint_ob_error"), (lambda x: mf.profile(x, alpha=1, progbar=False, plot=False),
                                                         "profile_ob_error")):
        try:
            fun(rob)
        except Exception as err:  # noqa: BLE001
            assert str(err) == M[key], (key, str(err))
        else:
            raise AssertionError(key)
    cf, vc = mf.coef(rob), mf.vcov(rob)
    assert close(cf["beta"], M["coef_ob"]["beta"], RT) and close(cf["alpha"], M["coef_ob"]["alpha"], RT)
    assert close(vc["beta"], M["vcov_ob"]["beta"], HT) and close(vc["alpha"], M["vcov_ob"]["alpha"], HT)
    for f_, key in ((rob, "fitstats_ob"), (rid, "fitstats_id")):
        tab = mf.fitstats(f_)
        assert close([v for col in tab.values() for v in col.values()], M[key], RT), key


if __name__ == "__main__":
    import sys
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception as err:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(err)[:1500])
    sys.exit(1 if fails else 0)
