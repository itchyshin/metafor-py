"""Cases for the confidence-level checks against R metafor 5.3-4 (round 2, 22 December 2026).

``cases(l)`` returns (name, callable) pairs; every callable refits its model with ``level=l`` (or passes
``level=l`` to the method for the ``x.`` names) and returns the numbers that the R script
``oracle_round2_post/level.R`` prints under the same name.
"""
import json
import os
import warnings

import numpy as np
import pandas as pd

import metafor as mf

_HERE = os.path.dirname(os.path.abspath(__file__))
_DIR = os.path.join(_HERE, "oracle_round2_post")
_DATA = json.load(open(os.path.join(_DIR, "level_data.json")))
yh, vh, xh = (np.array([float.fromhex(h) for h in _DATA[n]]) for n in ("yh", "vh", "xh"))


def r_values():
    """name -> list of floats, or the text of R's error."""
    out = {}
    for ln in open(os.path.join(_DIR, "level_r.out")):
        f = ln.rstrip("\n").split("\t")
        if len(f) < 2:
            continue
        v = f[1].strip()
        out[f[0].strip()] = v if v.startswith("ERROR") else [float("nan") if t in ("NA", "NaN") else float(t) for t in v.split()]
    return out
k = len(yh)
LEVELS = (0, 1, 10, 40, 50, 60, 95, 99.9, 100)


def flat(v):
    out = []

    def rec(z):
        if z is None:
            out.append(np.nan)
        elif isinstance(z, (list, tuple)):
            [rec(q) for q in z]
        elif isinstance(z, np.ndarray):
            [rec(q) for q in z.ravel().tolist()]
        elif hasattr(z, "tolist") and not isinstance(z, (float, int)):
            rec(z.tolist())
        else:
            out.append(float(z))
    rec(v)
    return out


col = lambda a: np.asarray(a, float).reshape(-1, 1)
R = mf.rma_uni
T = dict(ai=[12, 5, 30, 7, 10, 3], bi=[20, 45, 12, 93, 90, 17], ci=[8, 9, 25, 10, 80, 5], di=[25, 41, 20, 90, 92, 15])
dd = pd.DataFrame({"id": np.arange(1, k + 1), "g": np.repeat([1, 2, 3, 4], 3), "a": ["a", "b", "c"] * 4})
g = lambda o, n: o[n] if isinstance(o, dict) else getattr(o, n)


def tryf(f):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return f()
    except Exception:
        return None


def cases(l):
    out = []

    def P(name, fn):
        out.append((name.rstrip("."), fn))
    parts = lambda u: [np.asarray(z.random)[0, 1:3] for z in u.parts]
    f = tryf(lambda: R(yh, vh, level=l)); fm = tryf(lambda: R(yh, vh, mods=col(xh), level=l))
    P("fit", lambda: [f.ci_lb, f.ci_ub, f.tau2])
    P("predict", lambda: (lambda q: [q.ci_lb, q.ci_ub, q.pi_lb, q.pi_ub])(mf.predict(f)))
    P("predictm", lambda: (lambda q: [q.ci_lb, q.ci_ub, q.pi_lb, q.pi_ub])(mf.predict(fm, newmods=3)))
    P("confint", lambda: np.asarray(mf.confint(f).random)[0, 1:3])
    P("confintfix", lambda: np.asarray(mf.confint(f, fixed=True, random=False).fixed).ravel())
    P("blup", lambda: (lambda q: [q.pi_lb[4], q.pi_ub[4]])(mf.blup(f)))
    P("ranef", lambda: (lambda q: [q.pi_lb[4], q.pi_ub[4]])(mf.ranef(f)))
    P("cumul", lambda: (lambda q: [q.ci_lb[4], q.ci_ub[4]])(mf.cumul(f)))
    P("l1o", lambda: (lambda q: [q.ci_lb[4], q.ci_ub[4]])(mf.leave1out(f)))
    P("regtest", lambda: (lambda q: [q.est, q.ci_lb, q.ci_ub])(mf.regtest(f)))
    P("regtestlm", lambda: (lambda q: [q.est, q.ci_lb, q.ci_ub])(mf.regtest(f, model="lm")))
    P("trimfill", lambda: (lambda q: (lambda u: [q.k0, q.ci_lb, q.ci_ub, u.ci_lb, u.pi_lb])(mf.predict(q)))(mf.trimfill(f)))
    P("hc", lambda: (lambda q: [q.ci_lb, q.ci_ub])(mf.hc(f)))
    P("robust.", lambda: (lambda q: (lambda u: [q.ci_lb, q.ci_ub, u.ci_lb, u.pi_lb])(mf.predict(q)))(mf.robust(f, cluster=np.arange(1, k + 1))))
    P("robustm", lambda: (lambda q: (lambda u: [q.ci_lb, q.ci_ub, u.ci_lb, u.pi_lb])(mf.predict(q, newmods=3)))(mf.robust(fm, cluster=dd["g"].values, clubSandwich=False)))
    P("coefsum", lambda: [fm.ci_lb, fm.ci_ub])
    P("permci.", lambda: (lambda q: [q.ci_lb, q.ci_ub])(mf.permutest(fm, exact=False, iter=30, seed=1)))
    P("permci2", lambda: (lambda q: [q.ci_lb, q.ci_ub])(mf.permutest(fm, exact=False, iter=30, permci=2, seed=1)))
    P("delta", lambda: (lambda q: [q.tab["ci_lb"], q.tab["ci_ub"]])(mf.deltamethod(fm, fun=lambda b1, b2: b1 + 2 * b2)))
    P("forest.", lambda: (lambda q: [g(q, "xlim"), g(q, "alim"), g(q, "at")])(mf.forest(f)))
    P("forestcu", lambda: (lambda q: [g(q, "xlim"), g(q, "alim"), g(q, "at")])(mf.forest(mf.cumul(f))))
    lsf = lambda: R("yh", "vh", scale="~ xh", data=dict(yh=yh, vh=vh, xh=xh), level=l)
    P("ls.", lambda: (lambda q: [q.ci_lb, q.ci_ub, q.ci_lb_alpha, q.ci_ub_alpha])(lsf()))
    P("lspred", lambda: (lambda q: (lambda u, w: [u.ci_lb, u.ci_ub, w.ci_lb[0], w.pi_lb[0]])(mf.predict(q, newscale=3), mf.predict(q)))(lsf()))
    P("lsconfint", lambda: np.asarray(mf.confint(lsf(), alpha=2).random)[0, 1:3])
    P("mh", lambda: (lambda q: [q.ci_lb, q.ci_ub, mf.predict(q).ci_lb, mf.cumul(q).ci_lb[2], mf.leave1out(q).ci_lb[2], np.asarray(mf.confint(q).fixed).ravel()])(mf.rma_mh(level=l, **T)))
    P("peto", lambda: (lambda q: [q.ci_lb, q.ci_ub, mf.predict(q).ci_lb, mf.cumul(q).ci_lb[2], mf.leave1out(q).ci_lb[2], np.asarray(mf.confint(q).fixed).ravel()])(mf.rma_peto(level=l, **T)))
    mv = lambda **kw: mf.rma_mv(yh, vh, random="~1|id", data=dd, level=l, **kw)
    P("mv.fit", lambda: (lambda q: [q.ci_lb, q.ci_ub])(mv()))
    P("mv.predict.", lambda: (lambda u: [u.ci_lb, u.ci_ub, u.pi_lb, u.pi_ub])(mf.predict(mv())))
    P("mv.confint.", lambda: np.asarray(mf.confint(mv()).random)[0, 1:3])
    P("mv.confintfix", lambda: np.asarray(mf.confint(mv(), fixed=True, random=False).fixed).ravel())
    P("mv.ranef", lambda: (lambda u: [u.pi_lb[4], u.pi_ub[4]])(mf.ranef(mv())["id"]))
    P("mv.robust", lambda: (lambda u: (lambda w: [u.ci_lb, u.ci_ub, w.ci_lb, w.pi_lb])(mf.predict(u)))(mf.robust(mv(), cluster=dd["id"].values)))
    P("mv.predictm", lambda: (lambda q: (lambda u: [q.ci_lb, q.ci_ub, u.ci_lb, u.ci_ub, u.pi_lb, u.pi_ub])(mf.predict(q, newmods=3)))(mv(mods=col(xh))))
    P("mv.forest", lambda: (lambda q: [g(q, "xlim"), g(q, "alim"), g(q, "at")])(mf.forest(mv())))
    mv2 = lambda **kw: mf.rma_mv(yh, vh, random="~a|g", struct="CS", data=dd, level=l, **kw)
    P("mv2.predict", lambda: (lambda u: [u.ci_lb, u.ci_ub, u.pi_lb, u.pi_ub])(mf.predict(mv2())))
    P("mv2.confint.tau2", lambda: np.asarray(mf.confint(mv2(), tau2=1).random)[0, 1:3])
    P("mv2.confint.rho", lambda: np.asarray(mf.confint(mv2(), rho=1).random)[0, 1:3])
    P("mv2.confint.all", lambda: parts(mf.confint(mv2())))
    mv3 = lambda **kw: mf.rma_mv(yh, vh, random=["~1|g", "~1|id"], data=dd, level=l, **kw)
    P("mv3.confint.s1", lambda: np.asarray(mf.confint(mv3(), sigma2=1).random)[0, 1:3])
    P("mv3.confint.s2", lambda: np.asarray(mf.confint(mv3(), sigma2=2).random)[0, 1:3])
    P("mv3.predict", lambda: (lambda u: [u.ci_lb, u.ci_ub, u.pi_lb, u.pi_ub])(mf.predict(mv3())))
    sel = lambda: mf.selmodel(f, type="stepfun", steps=[.05, 1])
    P("sel.", lambda: (lambda q: [q.ci_lb, q.ci_ub, q.ci_lb_delta[1], q.ci_ub_delta[1], mf.predict(q).ci_lb])(sel()))
    P("selconf", lambda: np.asarray(mf.confint(sel(), tau2=True).random)[0, 1:3])
    Rm = np.array([[1, .3, .4], [.3, 1, .2], [.4, .2, 1]])
    P("matreg.", lambda: (lambda q: [q.tab["ci.lb"], q.tab["ci.ub"]])(mf.matreg(1, [2, 3], R=Rm, n=50, level=l)))
    P("matregconf", lambda: (lambda u: [np.asarray(u.tab)[:, 1], np.asarray(u.tab)[:, 2]])(mf.confint(mf.matreg(1, [2, 3], R=Rm, n=50, level=l))))
    P("sumesc", lambda: (lambda q: [np.asarray(q["ci.lb"])[:2], np.asarray(q["ci.ub"])[:2]])(mf.summary(mf.escalc(measure="GEN", yi=yh, vi=vh), level=l)))
    P("wald", lambda: (lambda q: [q["yi"], q["vi"]])(mf.conv_wald(out=[.5, .6], ci_lb=[.3, .2], ci_ub=[.7, .9], n=[10, 20], level=l)))
    f0 = R(yh, vh); m0 = mf.rma_mv(yh, vh, random="~1|id", data=dd)
    P("x.predict", lambda: (lambda q: [q.ci_lb, q.ci_ub, q.pi_lb, q.pi_ub])(mf.predict(f0, level=l)))
    P("x.confint", lambda: np.asarray(mf.confint(f0, level=l).random)[0, 1:3])
    P("x.blup", lambda: (lambda q: [q.pi_lb[4], q.pi_ub[4]])(mf.blup(f0, level=l)))
    P("x.ranef", lambda: (lambda q: [q.pi_lb[4], q.pi_ub[4]])(mf.ranef(f0, level=l)))
    P("x.mv.predict", lambda: (lambda u: [u.ci_lb, u.ci_ub, u.pi_lb, u.pi_ub])(mf.predict(m0, level=l)))
    P("x.mv.confint", lambda: np.asarray(mf.confint(m0, level=l).random)[0, 1:3])
    P("x.mv.ranef", lambda: (lambda u: [u.pi_lb[4], u.pi_ub[4]])(mf.ranef(m0, level=l)["id"]))
    P("x.regtest", lambda: (lambda q: [q.est, q.ci_lb, q.ci_ub])(mf.regtest(f0, level=l)))
    P("x.forest", lambda: (lambda q: [g(q, "xlim"), g(q, "alim"), g(q, "at")])(mf.forest(f0, level=l)))
    P("selconf.all", lambda: parts(mf.confint(sel())))
    P("lsconf.all", lambda: parts(mf.confint(lsf())))
    P("mv2.ranef", lambda: (lambda u: [u.pi_lb[4], u.pi_ub[4]])(list(mf.ranef(mv2()).values())[0]))
    P("predicttr", lambda: (lambda q: [q.ci_lb, q.ci_ub, q.pi_lb, q.pi_ub])(mf.predict(f, transf=np.exp)))
    P("x.sel.confint", lambda: parts(mf.confint(mf.selmodel(f0, type="stepfun", steps=[.05, 1]), level=l)))
    P("x.ls.confint", lambda: parts(mf.confint(R("yh", "vh", scale="~ xh", data=dict(yh=yh, vh=vh, xh=xh)), level=l)))
    P("x.mv2.confint", lambda: parts(mf.confint(mf.rma_mv(yh, vh, random="~a|g", struct="CS", data=dd), level=l)))
    P("x.delta", lambda: (lambda q: [q.tab["ci_lb"], q.tab["ci_ub"]])(mf.deltamethod(f0, fun=lambda b1: np.exp(b1), level=l)))
    P("x.robpred", lambda: (lambda u: [u.ci_lb, u.pi_lb])(mf.predict(mf.robust(m0, cluster=dd["id"].values), level=l)))
    return out
