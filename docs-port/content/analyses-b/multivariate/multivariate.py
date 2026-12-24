# Multivariate model with a given sampling variance-covariance matrix (Berkey et al. 1998 data)
import json, numpy as np
import metafor as mf

dat = mf.load_dataset("dat.berkey1998")
blocks = [np.array(dat.loc[dat["trial"] == t, ["v1i", "v2i"]]) for t in dat["trial"].unique()]
V = mf.bldiag(*blocks)
yi = dat["yi"]
# separate year slope for each outcome, written with explicit columns
dat["yearc_AL"] = (dat["year"] - 1983) * (dat["outcome"] == "AL")
dat["yearc_PD"] = (dat["year"] - 1983) * (dat["outcome"] == "PD")

def f(x):
    return [float(v) for v in np.atleast_1d(x)]

def g(m):
    return dict(beta=f(m.beta), se=f(m.se), ci_lb=f(m.ci_lb), ci_ub=f(m.ci_ub), QE=float(m.QE), k=int(m.k),
                ll=float(mf.logLik(m)), AIC=float(mf.AIC(m)), BIC=float(mf.BIC(m)),
                tau2=f(m.tau2), rho=f(m.rho), G=np.asarray(m.G).tolist(), vcov_beta=np.asarray(m.vb).tolist())

def fit(mods, struct, method):
    return mf.rma_mv(yi, V, mods=mods, random="~ outcome | trial", struct=struct, data=dat, method=method)

res = dict(item="multivariate", language="Python", models={})
res["V_diag_sum"] = float(np.trace(np.asarray(V))); res["V_dim"] = list(np.asarray(V).shape)
un_ml = fit("~ 0 + outcome", "UN", "ML")
cs_ml = fit("~ 0 + outcome", "CS", "ML")
res["models"]["un_ml"] = g(un_ml)
res["models"]["un_reml"] = g(fit("~ 0 + outcome", "UN", "REML"))
res["models"]["cs_ml"] = g(cs_ml)
res["models"]["un_ml_year"] = g(fit("~ 0 + outcome + yearc_AL + yearc_PD", "UN", "ML"))
# the same kind of model with V built by vcalc from the variances and an assumed correlation of 0.5
V2 = mf.vcalc(dat["vi"], dat["trial"], obs=dat["outcome"], rho=0.5)
m2 = mf.rma_mv(yi, V2, mods="~ 0 + outcome", random="~ outcome | trial", struct="UN", data=dat, method="ML")
res["models"]["un_ml_vcalc"] = g(m2); res["models"]["un_ml_vcalc"]["V_sum"] = float(np.asarray(V2).sum())
a = mf.anova(un_ml, cs_ml)
res["lrt_cs_vs_un"] = dict(LRT=float(a.LRT), pval=float(a.pval))
with open("multivariate/results_Python.json", "w") as fh:
    json.dump(res, fh, indent=1)
print("ok")
