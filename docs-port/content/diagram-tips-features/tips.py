# Generated from tips_spec.py. Runs every Python tip snippet and prints one result line per tip.
import math, traceback, warnings
warnings.simplefilter("ignore")
import metafor
print("@@ version python metafor", getattr(metafor, "__version__", "dev"))

# ---- column-names
CODE = 'import metafor as mf\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nout = [dat["yi"][0], dat["vi"][0]]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'column-names', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'column-names', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- effect-size-measure
CODE = 'import metafor as mf\nbcg = mf.load_dataset("dat.bcg")\nout = [float(mf.rma("yi", "vi", data=mf.escalc(m, ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)).beta[0])\n       for m in ["RR", "OR", "RD"]]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'effect-size-measure', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'effect-size-measure', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- tau2-estimator
CODE = 'import metafor as mf\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nout = [mf.rma("yi", "vi", data=dat, method=m).tau2 for m in ["DL", "REML", "ML", "PM", "EB", "HE"]]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'tau2-estimator', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'tau2-estimator', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- moderator-formula
CODE = 'import metafor as mf\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nres = mf.rma("yi", "vi", mods="~ ablat", data=dat)\nout = list(res.beta) + [res.QMp]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'moderator-formula', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'moderator-formula', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- categorical-moderator
CODE = 'import metafor as mf\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nout = list(mf.rma("yi", "vi", mods="~ factor(alloc) - 1", data=dat).beta)\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'categorical-moderator', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'categorical-moderator', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- subset-one-based
CODE = 'import metafor as mf\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nres = mf.rma("yi", "vi", data=dat, subset=[1, 2, 3, 4, 5])\nout = [res.k, res.beta[0]]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'subset-one-based', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'subset-one-based', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- missing-values
CODE = 'import metafor as mf\nimport numpy as np\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nyi = np.array(dat["yi"], dtype=float); yi[1] = np.nan\nres = mf.rma(yi, dat["vi"])\nout = [res.k, res.beta[0]]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'missing-values', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'missing-values', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- knapp-hartung
CODE = 'import metafor as mf\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nres = mf.rma("yi", "vi", data=dat, test="knha")\nout = [res.ci_lb[0], res.ci_ub[0]]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'knapp-hartung', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'knapp-hartung', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- predict-transf
CODE = 'import metafor as mf\nimport numpy as np\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nres = mf.rma("yi", "vi", data=dat)\np = mf.predict(res, transf=np.exp)\nout = [p.pred[0], p.ci_lb[0], p.ci_ub[0], p.pi_lb[0], p.pi_ub[0]]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'predict-transf', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'predict-transf', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- plotting
CODE = 'import matplotlib.pyplot as plt\nimport metafor as mf\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nres = mf.rma("yi", "vi", data=dat)\nlay = mf.forest(res)\nplt.savefig("forest.png")\nout = [len(lay["rows"]), lay["xlim"][0], lay["xlim"][1]]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'plotting', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'plotting', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- optimizers
CODE = 'import metafor as mf\nd = mf.load_dataset("dat.konstantopoulos2011")\ndef m(**kw): return list(mf.rma_mv("yi", "vi", random="~ 1 | district/school", data=d, **kw).sigma2)\nout = m(control=dict(optimizer="nlminb")) + m(control=dict(optimizer="optim", optmethod="BFGS"))\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'optimizers', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'optimizers', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- cluster-robust
CODE = 'import metafor as mf\nd = mf.load_dataset("dat.konstantopoulos2011")\nres = mf.rma_mv("yi", "vi", random="~ 1 | district/school", data=d)\nout = list(mf.robust(res, cluster=d["district"]).se)\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'cluster-robust', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'cluster-robust', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- moving-r-script
CODE = 'import metafor as mf\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nres = mf.rma_uni("yi", "vi", data=dat, method="DL", test="knha", level=90)\nout = [res.tau2, res.I2, res.ci_lb[0], res.ci_ub[0]]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'moving-r-script', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'moving-r-script', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- funnel-asymmetry
CODE = 'import metafor as mf\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nres = mf.rma("yi", "vi", data=dat)\nout = [mf.regtest(res).pval, mf.trimfill(res).k0]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'funnel-asymmetry', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'funnel-asymmetry', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])

# ---- leave-one-out
CODE = 'import metafor as mf\ndat = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))\nres = mf.rma("yi", "vi", data=dat)\nest = list(mf.leave1out(res)["estimate"])\nout = [min(est), max(est)]\nprint(*out)'
ns = {}
try:
    exec(CODE, ns)
    print("@@", 'leave-one-out', *["%.10g" % float(v) for v in ns["out"]])
except Exception as e:
    print("@@", 'leave-one-out', "ERROR", type(e).__name__, str(e).replace("\n", " ")[:300])
