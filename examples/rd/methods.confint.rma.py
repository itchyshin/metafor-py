# Examples of R help page methods.confint.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, rma_mv, vcalc, confint
from metafor.tr_list_rma_vcovmat import as_data_frame  # not exported at top level
from metafor.tr_confint_rma_mv import confint_rma_mv  # not exported at top level; confint() rejects rma.mv fits

### copy data into 'dat'
dat = load_dataset("dat.bcg")
### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat)
### fit random-effects model
res = rma("yi", "vi", data=dat)

### get 95% CI for tau^2, tau, I^2, and H^2
sav = confint(res)
rec("L20", sav)
### turn object into a regular data frame
rec("L23", as_data_frame(sav))

### multivariate model (Berkey et al. 1998)
### copy data into 'dat'
dat = load_dataset("dat.berkey1998")
### construct the block diagonal var-cov matrix of the estimates based on variables v1i and v2i
V = vcalc(vi=1, cluster="author", rvars=["v1i", "v2i"], data=dat)
### fit multivariate model
res = rma_mv("yi", V, mods="~ 0 + outcome", random="~ outcome | trial", struct="UN", data=dat)
### get 95% CI for variance components and correlation
sav = confint_rma_mv(res)
rec("L38", sav)
### turn object into a regular data frame
rec("L41", as_data_frame(sav))
