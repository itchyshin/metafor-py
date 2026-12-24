# SPDX-License-Identifier: GPL-2.0-or-later
"""PYFIX14: fresh R references (metafor 5.3-4, oracle_pyfix14/pyfix14.json made by oracle_pyfix14/make_pyfix14.R) for

1. rma_uni() location-scale options link="identity", optbeta=True, randhet=True (fixed and estimated omega2) and
   tau2=Inf, on data sets other than dat.bcg (dat.bangertdrowns2004, dat.molloy2014, dat.raudenbush1985,
   dat.hackshaw1998, dat.normand1999, dat.konstantopoulos2011);
2. rma_mv() optbeta, vccon, lambda1/lambda2 and control nearpd on dat.assink2016, dat.crede2010, dat.kalaian1996
   (with a vcalc() V matrix) and dat.konstantopoulos2011;
3. deltamethod() against R's own deltamethod() with the 'calculus' package (orders 1 to 3, vectors and model
   objects, R's error and warning texts).

Every case stores its call (data name + arguments), which is replayed here.  Compared: coefficients, standard
errors, tests and intervals, variance components, omega2, log-likelihood and fit statistics, parms, printed output,
warnings and error texts.

Tolerances (gaps measured on arm64 macOS; tolerance at least 3 x the gap):
* estimates, variance components, log-likelihood, fit statistics: rtol 1e-6 (atol 1e-7);
* standard errors and everything computed from them: rtol 2e-3 when they come from a numerical Hessian
  (location-scale scale part; optbeta; randhet), as in test_ls_options.py / test_mv_options.py, else 1e-6;
* penalised rma.mv fits (lambda1, lambda2) and fits whose optimum is flat: see EST_TOL;
* printed text: R's lines; numbers compared with the tolerance of the case or one unit of the last digit;
* deltamethod: rtol 1e-8 on everything (R and Python use the same finite-difference stencils).
Run: python tests/port/test_pyfix14.py   (also collected by pytest)."""
import json
import os
import sys
import warnings

import numpy as np

import metafor as mf
from metafor.tr_deltamethod_and_se_generics import deltamethod

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from test_ls_options import close, num, text_matches  # noqa: E402

O = json.load(open(os.path.join(HERE, "oracle_pyfix14", "pyfix14.json")))


def _col(v):
    """A JSON column: numbers (R's NA as "NA") -> float array with NaN; strings -> object array."""
    if all(isinstance(x, (int, float)) or x in ("NA", None) for x in v):
        return np.array([np.nan if x in ("NA", None) else x for x in v], dtype=float)
    return np.array(v, dtype=object)


DATA = {nm: {k: _col(v) for k, v in cols.items()} for nm, cols in O["data"].items()}
KAV = np.array(O["KAV"], dtype=float)
CASES = O["cases"]

RT, HT = 1e-6, 2e-3
EST = ("beta", "tau2", "sigma2", "rho", "gamma2", "phi", "I2", "H2", "QE", "QEp", "alpha", "fit.stats", "R2", "omega2")
SE = ("se", "zval", "pval", "ci.lb", "ci.ub", "vb", "QM", "QMp", "se.alpha", "zval.alpha", "pval.alpha", "ci.lb.alpha",
      "ci.ub.alpha", "va", "QS", "QSp", "se.omega2", "ci.lb.omega2", "ci.ub.omega2")
# measured gap -> tolerance for estimates on flat or penalised optima (nlminb stops on a relative change of 1e-10)
EST_TOL = {}
# standard errors on a flat optimum: 'id-hes-HA-x2' (identity link, scale ~ I(x^2), the only id-hes case where R can
# invert the Hessian) has se.alpha 2.8e-3 from R on arm64 macOS and 1.1e-2 on Linux x86-64 (QS 2.4e-2); R's own
# se.alpha moves by 3.6e-3 when only reltol is changed from 1e-10 to 1e-12, while the estimates agree to 1e-6.  The
# standard errors of this case are a sanity check only (5e-2); its estimates and log-likelihood keep rtol 1e-6.
SE_TOL = {"id-hes-HA-x2": 5e-2}
# Deliberate difference (COMPATIBILITY.md, POSSIBLE-R-ISSUES): with vccon R 5.3-4 leaves estimated components without
# an entry in 'vccon' (here rho) out of 'parms'; the port counts every estimated quantity.  (R's parms, port's parms);
# ll and deviance are compared with R, AIC/BIC/AICc follow from the corrected count.
PARMS_CORRECTED = {"mv-vc-KA-UN": (3, 4), "mv-vc-KA-HCS": (3, 4)}


def _hessian_based(e):
    return e["fn"] == "rma" and ("alpha" in e) or bool(e["args"].get("optbeta")) or bool(e["args"].get("randhet")) \
        or "lambda1" in e["args"] or "lambda2" in e["args"]


def _args(a):
    kw = {}
    for k, v in a.items():
        if k == "tau2" and v == "Inf":
            v = np.inf
        elif k == "beta":
            v = [np.nan if x == "NA" else float(x) for x in (v if isinstance(v, list) else [v])]
        elif k == "omega2" and isinstance(v, list):
            v = np.array(v, dtype=float)
        elif k == "V":
            continue
        kw[k] = v
    return kw


def fit(cid, record=None):
    e = CASES[cid]
    d = DATA[e["data"]]
    kw = _args(e["args"])
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        if e["fn"] == "rma":
            r = mf.rma_uni(d["yi"], d["vi"], data=d, **kw)
        else:
            V = KAV if e["args"].get("V") == "KAV" else d["vi"]
            r = mf.rma_mv(d["yi"], V, data=d, **kw)
    if record is not None:
        record.extend(str(x.message) for x in w)
    return r


def _get(r, name):
    if name == "fit.stats":
        fs = r.fit_stats
        return [fs["ML"][k] for k in fs.rows] + [fs["REML"][k] for k in fs.rows]
    return getattr(r, name.replace(".", "_"))


def check_case(cid):
    """List of problems (empty when the case equals R)."""
    e = CASES[cid]
    if "error" in e:
        try:
            fit(cid)
        except Exception as err:  # noqa: BLE001
            return [] if str(err) == e["error"] else ["error %r vs R %r" % (str(err), e["error"])]
        return ["no error; R stops with %r" % e["error"]]
    msgs = []
    try:
        r = fit(cid, msgs)
    except Exception as err:  # noqa: BLE001
        return ["%s: %s" % (type(err).__name__, err)]
    ew = [e["warnings"]] if isinstance(e["warnings"], str) else list(e["warnings"])
    probs = []
    if sorted(msgs) != sorted(ew):
        probs.append("warnings %r vs R %r" % (msgs, ew))
    hrt = SE_TOL.get(cid, HT if _hessian_based(e) else RT)
    ert = EST_TOL.get(cid, RT)
    r_parms, want = PARMS_CORRECTED.get(cid, (e["parms"], e["parms"]))
    if e["parms"] != r_parms:
        probs.append("oracle parms %s, expected R's %s" % (e["parms"], r_parms))
    for nm in EST + SE:
        if nm == "fit.stats" and r_parms != want:
            if not close(np.array(_get(r, nm))[[0, 1, 5, 6]], list(num(e[nm])[[0, 1, 5, 6]]), ert):
                probs.append("fit.stats ll/dev differ")
            continue
        if nm not in e or (isinstance(e[nm], list) and len(e[nm]) == 0):
            continue
        try:
            g = _get(r, nm)
        except AttributeError:
            probs.append("%s: missing" % nm)
            continue
        if g is None:
            g = np.nan
        if not close(g, e[nm], ert if nm in EST else max(hrt, ert)):
            probs.append("%s: %s vs R %s" % (nm, np.ravel(np.asarray(g, dtype=float), order="F")[:6], num(e[nm])[:6]))
    if int(r.parms) != want:
        probs.append("parms %s vs %s" % (r.parms, want))
    t = text_matches(r, e["print"], max(hrt, EST_TOL.get(cid, 0)))
    if t:
        probs.append("print: " + t)
    return probs


def _run(ids):
    bad = {cid: p for cid in ids if (p := check_case(cid))}
    assert not bad, bad


def _ids(prefix):
    return [c for c in CASES if c.startswith(prefix)]


def test_identity_link():
    assert len(_ids("id-")) >= 5
    _run(_ids("id-"))


def test_optbeta():
    assert len(_ids("ob-")) >= 5
    _run(_ids("ob-"))


def test_randhet():
    assert len(_ids("rh-")) >= 5
    _run(_ids("rh-"))


def test_tau2_inf():
    assert len(_ids("inf-")) >= 5
    _run(_ids("inf-"))


def test_mv_optbeta():
    _run(_ids("mv-ob-"))


def test_mv_vccon():
    _run(_ids("mv-vc-"))


def test_mv_lambda():
    _run(_ids("mv-l"))


def test_mv_nearpd():
    _run(_ids("mv-np-"))


# ---------------------------------------------------------------------------
# deltamethod against R's own deltamethod() (calculus 1.1.0)
# ---------------------------------------------------------------------------

_I = O["dm_inputs"]
B2, V2 = np.array(_I["b2"], float), np.array(_I["V2"], float).reshape(2, 2)
B3, V3 = np.array(_I["b3"], float), np.array(_I["V3"], float).reshape(3, 3)


def _sigmoid(x):
    return 1 / (1 + np.exp(-x))


def _dm_models():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        BD, MO, KO = DATA["BD"], DATA["MO"], DATA["KO"]
        return dict(
            BD=mf.rma_uni(BD["yi"], BD["vi"], mods="~ length + wic", data=BD),
            MO=mf.rma_uni(MO["yi"], MO["vi"], mods="~ meanage", data=MO, method="ML", level=90),
            KO=mf.rma_mv(KO["yi"], KO["vi"], mods="~ I(year - 1990)", random="~ 1 | district/school", data=KO))


DM_CALLS = {
    "v_exp1": lambda M: deltamethod(0.5, 0.04, fun=lambda x: np.exp(x)),
    "v_ratio": lambda M: deltamethod(B2, V2, fun=lambda a, b: a / b),
    "v_two_out": lambda M: deltamethod(B2, V2, fun=lambda a, b: [a + b, a * b]),
    "v_vecarg": lambda M: deltamethod(B3, V3, fun=lambda x: [np.sum(x), x[0] * x[1] / x[2]]),
    "v_logit_o2": lambda M: deltamethod(B2, V2, fun=lambda a, b: _sigmoid(a + b), order=2),
    "v_pow_o3": lambda M: deltamethod(B2, V2, fun=lambda a, b: [a ** 3 * b, np.exp(a) / (1 + b ** 2)], order=3),
    "v_three_o2": lambda M: deltamethod(B3, V3, fun=lambda a, b, c: [a * b * c, np.log(a) + c ** 2], order=2),
    "v_three_o3": lambda M: deltamethod(B3, V3, fun=lambda a, b, c: a * np.exp(b) / c, order=3),
    "v_H0_level": lambda M: deltamethod(B2, V2, fun=lambda a, b: [a - b, a * b], H0=[1, 0], level=80),
    "v_named": lambda M: deltamethod(B2, V2, fun=lambda a, b: {"sum": a + b, "prod": a * b}),
    "v_digits": lambda M: deltamethod(B2, V2, fun=lambda a, b: np.sqrt(a ** 2 + b ** 2), digits=2),
    "m_BD": lambda M: deltamethod(M["BD"], fun=lambda b0, b1, b2: [b1 / b2, b0 + 10 * b1]),
    "m_MO_o2": lambda M: deltamethod(M["MO"], fun=lambda b0, b1: np.tanh(b0 + 30 * b1), order=2),
    "m_KO": lambda M: deltamethod(M["KO"], fun=lambda x: np.exp(x)),
    "m_KO_o3": lambda M: deltamethod(M["KO"], fun=lambda b0, b1: np.exp(b0 + 5 * b1), order=3),
    "m_vcov_warn": lambda M: deltamethod(M["MO"], vcov=np.eye(2), fun=lambda b0, b1: b0 * b1),
    "e_nargs": lambda M: deltamethod(B2, V2, fun=lambda a, b, c: a),
    "e_order": lambda M: deltamethod(B2, V2, fun=lambda a, b: a, order=4),
    "e_asym": lambda M: deltamethod(B2, np.array([[1.0, 3.0], [2.0, 4.0]]), fun=lambda a, b: a),
    "e_dim": lambda M: deltamethod(B3, V2, fun=lambda x: x),
    "e_H0": lambda M: deltamethod(B2, V2, fun=lambda a, b: [a, b], H0=[1, 2, 3]),
}
DM_RT = 1e-8


def check_dm(cid, M):
    e = O["dm"][cid]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = DM_CALLS[cid](M)
        except Exception as err:  # noqa: BLE001
            if "error" in e and str(err) == e["error"]:
                return []
            return ["error %r vs R %r" % (str(err), e.get("error"))]
    if "error" in e:
        return ["no error; R stops with %r" % e["error"]]
    probs = []
    msgs = [str(x.message) for x in w]
    ew = [e["warnings"]] if isinstance(e["warnings"], str) else list(e["warnings"])
    if msgs != ew:
        probs.append("warnings %r vs R %r" % (msgs, ew))
    tab = r.tab
    for nm, key in (("coef", "coef"), ("se", "se"), ("zval", "zval"), ("pval", "pval"), ("ci.lb", "ci_lb"),
                    ("ci.ub", "ci_ub")):
        g = np.asarray(tab[key], dtype=float)
        ex = num(e[nm])
        if not (g.shape == ex.shape and np.allclose(g, ex, rtol=DM_RT, atol=1e-12)):
            probs.append("%s: %s vs R %s (max rel %.2e)" % (nm, g, ex, np.max(np.abs(g - ex) / np.maximum(np.abs(ex), 1e-300))))
    g = np.asarray(r.vcov_, dtype=float).ravel()
    ex = num(e["vcov"])
    if not (g.shape == ex.shape and np.allclose(g, ex, rtol=DM_RT, atol=1e-12)):
        probs.append("vcov: %s vs R %s" % (g, ex))
    names = e["names"] if isinstance(e["names"], list) else ([e["names"]] if e["names"] is not None else None)
    if names is not None and list(tab["rownames"]) != names:
        probs.append("names %r vs R %r" % (list(tab["rownames"]), names))
    t = text_matches(r, e["print"], DM_RT)
    if t:
        probs.append("print: " + t)
    return probs


def test_deltamethod_against_r_calculus():
    M = _dm_models()
    assert len(DM_CALLS) >= 10 and set(DM_CALLS) == set(O["dm"])
    bad = {cid: p for cid in DM_CALLS if (p := check_dm(cid, M))}
    assert not bad, bad


if __name__ == "__main__":
    tot = 0
    for cid in CASES:
        p = check_case(cid)
        tot += bool(p)
        print("%-18s %s" % (cid, "ok" if not p else "FAIL " + " | ".join(p)[:900]))
    M = _dm_models()
    for cid in DM_CALLS:
        p = check_dm(cid, M)
        tot += bool(p)
        print("%-18s %s" % (cid, "ok" if not p else "FAIL " + " | ".join(p)[:900]))
    print("failing cases:", tot)
