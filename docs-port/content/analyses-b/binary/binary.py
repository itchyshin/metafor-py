# Binary-data methods on a 2x2 data set (BCG vaccine trials, 13 studies)
import json, numpy as np
import metafor as mf

dat = mf.load_dataset("dat.bcg")
args = dict(ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"])

def grab(m):
    out = dict(beta=[float(x) for x in np.atleast_1d(m.beta)], se=float(np.atleast_1d(m.se)[0]),
               zval=float(np.atleast_1d(m.zval)[0]), pval=float(np.atleast_1d(m.pval)[0]),
               ci_lb=float(np.atleast_1d(m.ci_lb)[0]), ci_ub=float(np.atleast_1d(m.ci_ub)[0]),
               QE=float(m.QE), QEp=float(m.QEp), k=int(m.k))
    for a, b in (("MH", "MH"), ("MHp", "MHp"), ("TA", "TA"), ("TAp", "TAp")):
        v = getattr(m, a, None)
        if v is not None and np.isfinite(v):
            out[b] = float(v)
    return out

res = dict(item="binary", language="Python", models={})
d_or = mf.escalc("OR", data=dat, **args)
d_rr = mf.escalc("RR", data=dat, **args)
res["models"]["iv_or"] = grab(mf.rma_uni(d_or["yi"], d_or["vi"], method="FE"))
res["models"]["mh_or"] = grab(mf.rma_mh(measure="OR", **args))
res["models"]["peto"]  = grab(mf.rma_peto(**args))
res["models"]["iv_rr"] = grab(mf.rma_uni(d_rr["yi"], d_rr["vi"], method="FE"))
res["models"]["mh_rr"] = grab(mf.rma_mh(measure="RR", **args))
# beta is stored as a vector in every language so that all result files share one shape
with open("binary/results_Python.json", "w") as fh:
    json.dump(res, fh, indent=1)
print("ok")
