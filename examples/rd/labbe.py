# Examples of R help page labbe (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

# matplotlib is not installed in the server environment, so draw=False (computes the plot data, draws nothing)
### meta-analysis of log odds ratios using a random-effects model
dat = load_dataset("dat.damico2009")
res = rma(measure="OR", ai="xt", n1i="nt", ci="xc", n2i="nc", data=dat)
rec("L11", res)
### default plot with log odds on the x- and y-axis
with step("L14"): labbe(res, draw=False)
### plot with odds values on the x- and y-axis and some customization
with step("L17"): labbe(res, ci=True, pi=True, grid=True, legend=True, transf=np.exp, xlab="Odds (Control Group)", ylab="Odds (Treatment Group)", draw=False)
### plot with risk values on the x- and y-axis and some customization
with step("L21"): labbe(res, ci=True, pi=True, grid=True, legend=True, transf=lambda x: 1 / (1 + np.exp(-x)), lim=(0, 1), xlab="Risk (Control Group)", ylab="Risk (Treatment Group)", draw=False)   # transf=plogis
# the failures above come from labbe() not finding 2x2 tables for a fit made with n1i/n2i; refit with bi/di to check that labbe itself works
d2 = {k: np.asarray(dat[k], dtype=float) for k in ("xt", "nt", "xc", "nc")}
d2["bi"] = d2["nt"] - d2["xt"]; d2["di"] = d2["nc"] - d2["xc"]
res2 = rma(measure="OR", ai="xt", bi="bi", ci="xc", di="di", data=d2)
with step("L14_bi"): labbe(res2, draw=False)
