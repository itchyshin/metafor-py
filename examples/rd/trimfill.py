# Examples of R help page trimfill (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, trimfill, funnel

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)

### meta-analysis of the log risk ratios using an equal-effects model
res = rma("yi", "vi", data=dat, method="EE")
taf = trimfill(res)
rec("L14", taf)
with step("L15"): funnel(taf, cex=1.2, legend={"show": "cis"})   # Python: unknown argument cex
with step("L15"): funnel(taf, legend={"show": "cis"}, draw=False)

### estimator "R0" also provides test of H0: no missing studies (on the chosen side)
taf = trimfill(res, estimator="R0")
rec("L19", taf)

### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat)
taf = trimfill(res)
rec("L24", taf)
with step("L25"): funnel(taf, cex=1.2, legend={"show": "cis"})
with step("L25"): funnel(taf, legend={"show": "cis"}, draw=False)

### the examples above are equal-equal and random-random approaches

### illustration of an equal-random approach
res = rma("yi", "vi", data=dat, method="EE")
taf = trimfill(res)
filled = {"yi": np.asarray(taf.yi, dtype=float), "vi": np.asarray(taf.vi, dtype=float), "fill": np.asarray(taf.fill)}
rec("L33", filled)
rec("L34", rma("yi", "vi", data=filled))
