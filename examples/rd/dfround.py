# Examples of R help page dfround (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
# coef(summary(res)) in R is the coefficient table; the package has no such accessor, so build it from the fit's components
tab = RDataFrame({"estimate": np.ravel(res.beta), "se": np.asarray(res.se), "zval": np.asarray(res.zval), "pval": np.asarray(res.pval),
                  "ci.lb": np.asarray(res.ci_lb), "ci.ub": np.asarray(res.ci_ub)}, row_names=["intrcpt", "ablat", "year"])
rec("L11", tab)
with step("L12"):
    rec("L12", dfround(tab, digits=[2, 3, 2, 3, 2, 2]))
