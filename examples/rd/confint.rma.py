# Examples of R help page confint.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, rma_mv, confint

dat0 = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat, method="REML")

### confidence interval for the total amount of heterogeneity
rec("L17", confint(res))

### mixed-effects model with absolute latitude in the model
res = rma("yi", "vi", mods="~ ablat", data=dat)

### confidence interval for the residual amount of heterogeneity
rec("L23", confint(res))

### multilevel random-effects model
dk = load_dataset("dat.konstantopoulos2011")
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dk)

### profile plots and confidence intervals for the variance components
# (profile()/confint(res, sigma2=...) lines are in \dontrun{} in R and are not translated)

### multivariate parameterization of the model
res = rma_mv("yi", "vi", random="~ school | district", data=dk)

### profile plots and confidence intervals for the variance component and correlation
# (profile()/confint(...) lines are in \dontrun{} in R and are not translated)
