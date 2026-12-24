# Examples of R help page vcov.rma (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, vcov

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### var-cov matrix of the fixed effects (i.e., the model coefficients)
rec("L16", vcov(res))
### marginal var-cov matrix of the observed log risk ratios
rec("L19", np.round(np.asarray(vcov(res, type="marginal"), dtype=float), 3))
### var-cov matrix of the fitted values
rec("L22", np.round(np.asarray(vcov(res, type="fitted"), dtype=float), 3))
### var-cov matrix of the residuals
rec("L25", np.round(np.asarray(vcov(res, type="resid"), dtype=float), 3))
