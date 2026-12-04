# Examples of R help page update.rma (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, rma_glmm
from metafor.tr_rma_model_object_utilities import fit_call, update_rma   # top-level export missing in the running server

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)

### fit random-effects model (method="REML" is default); fit_call() registers the call for update_rma()
res = fit_call(rma, "yi", "vi", data=dat, digits=3)
rec("L13", res)

### fit mixed-effects model with two moderators (absolute latitude and publication year)
res = update_rma(res, "~ ablat + year")   # Python: R update() is update_rma()
rec("L17", res)

### remove 'year' moderator
res = update_rma(res, "~ . - year")
rec("L21", res)

### fit model with ML estimation
rec("L24", update_rma(res, method="ML"))

### example with rma.glmm()
with step("L27"): res = fit_call(rma_glmm, measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, digits=3)
with step("L28"):
    res = update_rma(res, mods="~ ablat")
    rec("L29", res)

### fit conditional model with approximate likelihood
with step("L32"): rec("L32", update_rma(res, model="CM.AL"))
