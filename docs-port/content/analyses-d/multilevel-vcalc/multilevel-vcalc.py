# Runs the display snippet and writes the numbers the page compares. Run from this folder.
import json
import numpy as np
exec(open("show_multilevel-vcalc.py").read())

def f(x):
    return [float(v) for v in np.atleast_1d(x)]

def g(m):
    ll = float(mf.logLik(m))
    return dict(beta=f(m.beta), se=f(m.se), zval=f(m.zval), pval=f(m.pval), ci_lb=f(m.ci_lb), ci_ub=f(m.ci_ub), sigma2=f(m.sigma2),
                QE=float(m.QE), k=int(m.k), ll=ll, deviance=-2 * ll, AIC=float(mf.AIC(m)), BIC=float(mf.BIC(m)))

V = np.asarray(VCV)
res = dict(item="multilevel-vcalc", language="Python",
           V=dict(diag_sum=float(np.trace(V)), sum=float(V.sum()), v11=float(V[0, 0]), v12=float(V[0, 1]), v13=float(V[0, 2])),
           models=dict(reml=g(fit), reml_remlf_false=g(fit_f)))
with open("results_Python.json", "w") as fh:
    json.dump(res, fh, indent=1)
print("ok")
