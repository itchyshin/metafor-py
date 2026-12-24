# Three-level model: schools nested in districts (Konstantopoulos 2011 data)
import json, numpy as np
import metafor as mf

dat = mf.load_dataset("dat.konstantopoulos2011")
yi, vi = dat["yi"], dat["vi"]

def f(x):
    return [float(v) for v in np.atleast_1d(x)]

def g(m, mv=True):
    o = dict(beta=f(m.beta), se=f(m.se), ci_lb=f(m.ci_lb), ci_ub=f(m.ci_ub), QE=float(m.QE), k=int(m.k),
             ll=float(mf.logLik(m)), AIC=float(mf.AIC(m)), BIC=float(mf.BIC(m)))
    if mv:
        o["sigma2"] = f(m.sigma2); o["s_nlevels"] = [int(v) for v in m.s_nlevels]
    else:
        o["tau2"] = float(m.tau2)
    return o

res = dict(item="multilevel", language="Python", models={})
res["models"]["uni_reml"] = g(mf.rma_uni(yi, vi, data=dat), False)
res["models"]["mv_reml"] = g(mf.rma_mv(yi, vi, random="~ 1 | district/school", data=dat))
res["models"]["mv_ml"] = g(mf.rma_mv(yi, vi, random="~ 1 | district/school", data=dat, method="ML"))
dat["yearc"] = dat["year"] - 1976
res["models"]["mv_reml_year"] = g(mf.rma_mv(yi, vi, mods="~ yearc", random="~ 1 | district/school", data=dat))
with open("multilevel/results_Python.json", "w") as fh:
    json.dump(res, fh, indent=1)
print("ok")
