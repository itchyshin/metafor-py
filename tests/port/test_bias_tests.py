# SPDX-License-Identifier: GPL-2.0-or-later
"""Group "bias": trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif against real R (metafor 5.3-4).

Oracle: tests/port/oracle_bias/oracle-w4-bias.json (make-w4-bias.R).  One test per R case; default rtol 1e-10.
Also writes py-w4-bias.json (our outputs) to a scratch directory and compares them with the Julia outputs
when the file named by METAFOR_JL_BIAS_JSON exists.
"""
import json
import math
import os
import warnings

import numpy as np

from metafor import rma_uni
from metafor import bias_tests as W
from metafor import transf as TF

import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oracle_paths import oracle_path, output_dir  # noqa: E402

ORACLE = oracle_path("oracle_bias", "oracle-w4-bias.json")
PYOUT = os.path.join(output_dir(), "py-w4-bias.json")
# optional cross-language comparison file (environment variable), skipped when absent
JLOUT = os.environ.get("METAFOR_JL_BIAS_JSON", "")
with open(ORACLE) as fh:
    _O = json.load(fh)
DS = _O["meta"]["datasets"]
CTL = {"threshold": 1e-12, "maxiter": 1000}
RTOL, ATOL = 1e-10, 1e-13
# per-case-prefix overrides of the pilot fits (rma.ls / rma.mv optimisers), see PROVENANCE-bias-tests.md
PREFIX_TOL = {"vif-ls": 1e-4, "vif-mv": 1e-6, "ht-k2": 0.1}
# documented per-case overrides: (case id prefix, key) -> (rtol, atol); see PROVENANCE-bias-tests.md
TOL = {("vif-bcg2DL-table", "table_est"): (1e-9, 1e-13)}  # pilot rma_uni(DL, mods) beta gap 2.9e-10
SKIP_MODEL_BUILD = {"hc-zero-vi"}  # R's error comes from rma(method="DL") itself, not from the W4 function

CASES = [c for c in _O["cases"] if c["id"] not in SKIP_MODEL_BUILD]


def arr(v):
    return np.array([np.nan if t is None else t for t in np.atleast_1d(v)], dtype=float)


def dset(name):
    D = DS[name]
    return dict(yi=arr(D["yi"]), vi=arr(D["vi"]), ni=arr(D["ni"]), mods={k: arr(v) for k, v in D["mods"].items()})


def mkmodel(D, m):
    kw = dict(method=m["method"], control=CTL)
    if m.get("mods"):
        names = [m["mods"]] if isinstance(m["mods"], str) else m["mods"]
        kw["mods"] = {n: D["mods"][n] for n in names}
    for n in ("test", "weighted", "level", "tau2"):
        if m.get(n) is not None:
            kw[n] = m[n]
    if m.get("weights") is not None:
        kw["weights"] = 1 / D["vi"] if m["weights"] == "vi" else m["weights"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_uni(D["yi"], D["vi"], **kw)


def tf_fun(name):
    return {"exp": np.exp, "neg": lambda v: -v, "transf.exp.int": TF.transf_exp_int, "transf.ilogit": TF.transf_ilogit,
            "transf.ztor": TF.transf_ztor}[name]


def pyargs(a, list_args):
    out = {}
    for k, v in (a or {}).items():
        k2 = k.replace("tes.alternative", "tes_alternative").replace("tes.alpha", "tes_alpha").replace("ret.fit", "ret_fit")
        if k in (list_args or []) and isinstance(v, list):
            v = [list(t) if isinstance(t, list) else [t] for t in v]
        out[k2] = v
    return out


def build(case):
    """Return (callable x, kwargs) mirroring exec() in make-w4-bias.R."""
    fn, ds = case["fn"], case["ds"]
    mdl, extra = case["model"], (case["extra"] or {})
    a = pyargs(case["args"], case.get("list_args"))
    if ds == "kon" or (mdl and "kind" in mdl):
        return None
    D = dset(ds)
    if mdl is None:
        x = D["yi"]
        r = {"sei": np.sqrt(D["vi"])} if extra.get("sei") else {"vi": D["vi"]}
        if fn == "regtest" or extra.get("ni"):
            r["ni"] = D["ni"]
        if fn == "fsn" and extra.get("vi1") is not None:
            r = {"vi": np.array([extra["vi1"]], dtype=float)}
        if fn == "fsn" and extra.get("novi"):
            r = {}
        if fn == "tes" and extra.get("theta_vec") is not None:
            wm = float(np.sum(D["yi"] / D["vi"]) / np.sum(1 / D["vi"]))
            a["theta"] = np.repeat(wm, len(D["yi"]))
        kw = {**r, **a}
    else:
        x = mkmodel(D, mdl)
        kw = dict(a)
        if fn == "regtest" and (mdl.get("ni") or extra.get("model_ni") or ds in ("bcg", "egger", "hine", "mol", "bcg_na")):
            kw["ni"] = D["ni"]
        if fn == "hettest" and "method" in kw:
            kw["_method_given"] = True
    if fn == "hc" and isinstance(kw.get("transf"), str):
        kw["transf"] = tf_fun(kw["transf"])
    if fn == "ranktest" and "exact" in kw:
        kw["exact"] = kw["exact"]
    return x, kw


def vif_models(case):
    """Models for the rma.mv / rma.ls / rma.mh vif cases (needs the other groups' fits)."""
    return None


def lst(v):
    return None if v is None else [None if (isinstance(t, float) and math.isnan(t)) else t for t in np.atleast_1d(v).tolist()]


def extract(fn, r):
    if fn == "trimfill":
        return dict(k0=r.k0, se_k0=r.se_k0, side=r.side, k0_est=r.k0_est, p_k0=lst(r.p_k0), k_all=r.k_all, fill=lst(r.fill),
                    yi=lst(r.yi_f), vi=lst(r.vi_f), ids=lst(r.ids), slab=[str(s) for s in r.slab], k=r.k, beta=lst(r.beta),
                    se=lst(r.se), zval=lst(r.zval), pval=lst(r.pval), ci_lb=lst(r.ci_lb), ci_ub=lst(r.ci_ub),
                    tau2=lst(r.tau2), QE=lst(r.QE), I2=lst(r.I2), H2=lst(r.H2))
    if fn == "regtest":
        d = dict(model=r.model, predictor=r.predictor, zval=lst(r.zval), pval=lst(r.pval), dfs=lst(r.dfs), ddf=lst(r.ddf),
                 method=r.method, est=lst(r.est), ci_lb=lst(r.ci_lb), ci_ub=lst(r.ci_ub))
        if r.model == "rma":
            d.update(fit_beta=lst(r.fit.beta), fit_se=lst(r.fit.se), fit_tau2=lst(r.fit.tau2))
        else:
            d.update(fit_beta=lst(r.fit["coef"]), fit_se=lst(r.fit["se"]))
        return d
    if fn == "ranktest":
        return dict(tau=lst(r.tau), pval=lst(r.pval))
    if fn == "fsn":
        return dict(type=r.type, fsnum=lst(r.fsnum), est=lst(r.est), tau2=lst(r.tau2), meanes=lst(r.meanes), pval=lst(r.pval),
                    alpha=r.alpha, target=lst(r.target), method=r.method, est_fsn=lst(r.est_fsn), tau2_fsn=lst(r.tau2_fsn),
                    pval_fsn=lst(r.pval_fsn), ub_sign=r.ub_sign)
    if fn == "tes":
        return dict(k=r.k, O=r.O, E=lst(r.E), OEratio=lst(r.OEratio), test=r.test, X2=lst(r.X2), pval=lst(r.pval),
                    power=lst(r.power), sig=lst(r.sig), theta=lst(r.theta), theta_lim=lst(r.theta_lim),
                    tes_alternative=r.tes_alternative, tes_alpha=r.tes_alpha)
    if fn == "hc":
        return dict(beta=lst(r.beta), se=lst(r.se), ci_lb=lst(r.ci_lb), ci_ub=lst(r.ci_ub), beta_rma=lst(r.beta_rma),
                    se_rma=lst(r.se_rma), ci_lb_rma=lst(r.ci_lb_rma), ci_ub_rma=lst(r.ci_ub_rma), method=r.method,
                    method_rma=r.method_rma, tau2=lst(r.tau2), tau2_rma=lst(r.tau2_rma))
    if fn == "hettest":
        d = dict(statistic=lst(r.statistic), df=lst([np.nan if t is None else t for t in r.df]), pval=lst(r.pval), method=r.method,
                 test=list(r.test), boot=lst(r.boot), iter=r.iter, tau2i=lst(r.tau2i),
                 se_tau2i=lst(getattr(r, "se_tau2i", None)))
        sb = getattr(r, "statistic_boot", None)
        d["statistic_boot"] = None if sb is None else [lst(sb[:, j]) for j in range(sb.shape[1])]
        return d
    raise KeyError(fn)


def norm_key(k):
    return k.replace(".", "_")


def compare(exp, got, tol_key, cid, path=""):
    """Return a list of mismatch strings."""
    bad = []
    if isinstance(exp, dict):
        for k, v in exp.items():
            k2 = norm_key(k)
            if k2 not in got:
                if v is not None:
                    bad.append("%s missing" % (path + k2))
                continue
            bad += compare(v, got[k2], k2, cid, path + k2 + ".")
        return bad
    if exp is None:
        gl = got if isinstance(got, list) else [got]
        if all(t is None or (isinstance(t, float) and not math.isfinite(t)) for t in gl):
            return bad
        return ["%s expected NULL got %r" % (path, got)]
    if isinstance(exp, list) and exp and isinstance(exp[0], list):
        for i, (e, g) in enumerate(zip(exp, got)):
            bad += compare(e, g, tol_key, cid, "%s[%d]." % (path, i))
        return bad
    e = exp if isinstance(exp, list) else [exp]
    g = got if isinstance(got, list) else [got]
    if len(e) != len(g):
        return ["%s length %d vs %d" % (path, len(e), len(g))]
    rt, at = TOL.get((cid, tol_key), TOL.get(("*", tol_key), (RTOL, ATOL)))
    for pre, v in PREFIX_TOL.items():
        if cid.startswith(pre):
            rt = max(rt, v)
    for i, (a, b) in enumerate(zip(e, g)):
        if isinstance(a, str) or isinstance(b, str) or isinstance(a, bool) or isinstance(b, bool):
            if str(a).lower() != str(b).lower():
                bad.append("%s[%d] %r vs %r" % (path, i, a, b))
            continue
        if a is None or b is None:
            if a is None and isinstance(b, float) and not math.isfinite(b):
                continue
            if not (a is None and b is None):
                # R's NA vs NaN both serialise to null here
                bad.append("%s[%d] %r vs %r" % (path, i, a, b))
            continue
        if not abs(a - b) <= at + rt * abs(a):
            bad.append("%s[%d] R=%r got=%r (rel %.2e)" % (path, i, a, b, abs(a - b) / max(abs(a), 1e-300)))
    return bad


def run_case(case):
    """Returns (out dict or None, error string or None, warnings list)."""
    fn = case["fn"]
    b = build(case)
    if b is None:
        return None, "SKIPPED", []
    x, kw = b
    ws = []
    try:
        with warnings.catch_warnings(record=True) as wr:
            warnings.simplefilter("always")
            if fn == "ranktest":
                kw = {k: v for k, v in kw.items()}
            r = getattr(W, fn)(x, **kw)
        ws = [str(w.message) for w in wr]
    except Exception as e:  # noqa
        return None, str(e), ws
    return extract(fn, r), None, ws


# R-specific messages whose text differs only in quoting style
def _same_err(a, b):
    f = lambda s: (s or "").replace("“", "'").replace("”", "'").replace("‘", "'").replace("’", "'").replace('"', "'")
    return f(a) == f(b)


PYRES = {}
NOTIMPL = []
KNOWN_NOTIMPL = []  # cases that R handles and this package does not yet (none at present)
NOMODEL_UNSUPPORTED = {"vif"}  # handled in vif part below


def _check(case):
    fn = case["fn"]
    if fn == "vif" or (case["model"] and "kind" in case["model"]):
        return _check_vif_or_other(case)
    out, err, ws = run_case(case)
    PYRES[case["id"]] = dict(out=out, error=err, warnings=ws)
    if case["error"] is not None:
        assert err is not None, "R errored (%s) but port did not" % case["error"]
        assert _same_err(case["error"], err), "error text: R=%r port=%r" % (case["error"], err)
        return
    assert err is None, "port raised %r" % err
    if fn == "hettest" and any(case["args"].get("boot", True) is not False for _ in [0]) and not (case["args"] or {}).get("seed") is not None \
            and (case["model"] is not None and "kind" in case["model"]):
        pass
    exp = case["out"]
    skipk = set()
    if fn == "hettest" and (case["model"] or {}).get("kind") in ("mh", "peto"):
        skipk = {"pval", "statistic_boot"}
    exp = {k: v for k, v in exp.items() if norm_key(k) not in skipk}
    bad = compare(exp, out, None, case["id"])
    # warnings: every R warning text must appear among ours
    for w in ([case["warnings"]] if isinstance(case["warnings"], str) else case["warnings"]):
        if "omitted from model fitting" in w:  # raised by rma() while building the model, not by the W4 function
            continue
        if not any(w[:40] == (p or "")[:40] for p in ws):
            bad.append("missing warning: %r (got %r)" % (w, ws))
    assert not bad, " ; ".join(bad[:6]) + (" (+%d more)" % (len(bad) - 6) if len(bad) > 6 else "")


BCG = dict(
    ai=[4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27],
    bi=[119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886],
    ci=[11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29],
    di=[128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825])


def kon_data():
    K = _O["meta"]["kon"]
    return dict(yi=K["yi"], vi=K["vi"], district=K["district"], school=K["school"], year=K["year"], yearc=K["yearc"])


def special_model(kind, ds):
    from metafor import rma_mh, rma_peto
    from metafor.rma_mv import rma_mv
    if kind in ("mh", "peto"):
        f = rma_mh if kind == "mh" else rma_peto
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return f(ai=BCG["ai"], bi=BCG["bi"], ci=BCG["ci"], di=BCG["di"])
    if kind.startswith("mv"):
        mods = {"mv1": "~ yearc", "mv2": "~ yearc + I(yearc^2)", "mv2ml": "~ yearc + I(yearc^2)"}[kind]
        kd = kon_data()
        kd["I(yearc^2)"] = [t * t for t in kd["yearc"]]
        meth = "ML" if kind == "mv2ml" else "REML"
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return rma_mv("yi", "vi", mods=mods, random="~ 1 | district/school", data=kd, method=meth)
    D = dset("bcg")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if kind == "ls1":
            return rma_uni(D["yi"], D["vi"], mods={"ablat": D["mods"]["ablat"], "year": D["mods"]["year"]},
                           scale={"ablat": D["mods"]["ablat"]}, method="REML", control=CTL)
        return rma_uni(D["yi"], D["vi"], mods={"ablat": D["mods"]["ablat"]},
                       scale={"ablat": D["mods"]["ablat"], "year": D["mods"]["year"]}, method="REML", control=CTL)


def vextract(r):
    def one(v):
        return dict(spec=dict(zip(v.names, [i["spec"] for i in v.vif])), coefs=[i["coefs"] for i in v.vif], coefname=[i["coefname"] for i in v.vif],
                    m=[i["m"] for i in v.vif], vif=lst(v.vifs), sif=[i["sif"] for i in v.vif], names=list(v.names),
                    bttspec=getattr(v, "bttspec", None), attspec=getattr(v, "attspec", None),
                    table_est=lst(v.table["estimate"]) if hasattr(v, "table") else None,
                    table_se=lst(v.table["se"]) if hasattr(v, "table") else None)
    if hasattr(r, "alpha") and r.alpha is not None and hasattr(r, "beta") and isinstance(r.beta, W.BiasResult):
        return dict(beta=one(r.beta), alpha=one(r.alpha))
    return one(r)


def _check_vif_or_other(case):
    fn = case["fn"]
    mdl = case["model"]
    a = pyargs(case["args"], case.get("list_args"))
    if mdl is not None and "kind" in mdl:
        x = special_model(mdl["kind"], case["ds"])
    else:
        x = mkmodel(dset(case["ds"]), mdl)
    kw = dict(a)
    ws = []
    try:
        with warnings.catch_warnings(record=True) as wr:
            warnings.simplefilter("always")
            r = getattr(W, fn)(x, **kw)
        ws = [str(w.message) for w in wr]
        out = vextract(r) if fn == "vif" else extract(fn, r)
        err = None
    except NotImplementedError as e:
        PYRES[case["id"]] = dict(out=None, error="NOTIMPL", warnings=[])
        NOTIMPL.append(case["id"])
        return
    except Exception as e:  # noqa
        out, err = None, str(e)
    PYRES[case["id"]] = dict(out=out, error=err, warnings=ws)
    if case["error"] is not None:
        assert err is not None, "R errored (%s) but port did not (%s)" % (case["error"], case["id"])
        assert _same_err(case["error"], err), "error text: R=%r port=%r" % (case["error"], err)
        return
    assert err is None, "port raised %r" % err
    exp = case["out"]
    skipk = {"pval", "statistic_boot"} if fn == "hettest" else set()
    exp = {k: v for k, v in exp.items() if norm_key(k) not in skipk}
    bad = compare(exp, out, None, case["id"])
    assert not bad, " ; ".join(bad[:6])


def _ids():
    return [c["id"] for c in CASES]


@pytest.mark.parametrize("case", CASES, ids=_ids())
def test_case(case):
    _check(case)


def test_zz_write_and_compare_julia():
    with open(PYOUT, "w") as fh:
        json.dump(PYRES, fh)
    # a case that raises NotImplementedError is not a pass: list it, and fail on any that is not a known gap
    print("NOT IMPLEMENTED in Python: %d" % len(NOTIMPL), NOTIMPL)
    assert sorted(NOTIMPL) == sorted(KNOWN_NOTIMPL), "unexpected NotImplementedError cases: %s" % sorted(set(NOTIMPL) ^ set(KNOWN_NOTIMPL))
    if not (JLOUT and os.path.exists(JLOUT)):
        print("SKIP: no cross-language file (set METAFOR_JL_BIAS_JSON)")
        return
    with open(JLOUT) as fh:
        J = json.load(fh)
    bad = []
    n = 0
    for cid, pr in PYRES.items():
        if pr["out"] is None or cid not in J or J[cid].get("out") is None:
            continue
        n += 1
        diff = compare(J[cid]["out"], pr["out"], None, cid)
        # 'spec' is a named list in R; Python keeps a dict, Julia a vector of specs (representation only)
        diff = [d for d in diff if not d.startswith("spec") and ".spec" not in d]
        if cid.startswith("vif-mv2"):  # Julia test builder labels the squared term yearc2
            diff = [d for d in diff if not (d.startswith("coefname") or d.startswith("names"))]
        if fn_hettest_random(cid):
            diff = [d for d in diff if not d.startswith("pval") and "statistic_boot" not in d]
        if diff:
            bad.append("%s: %s" % (cid, "; ".join(diff[:3])))
    print("NOT IMPLEMENTED in Python (counted as skipped): %d" % len(NOTIMPL), NOTIMPL)
    print("python vs julia: %d cases compared, %d differ" % (n, len(bad)))
    assert not bad, "\n".join(bad[:15])


def fn_hettest_random(cid):
    return cid.startswith("hettest-rma.")
