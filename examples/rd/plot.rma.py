# Examples of R help page plot.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, plot_rma

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit random-effects model
res = rma("yi", "vi", data=dat)
### plot results
with step("L10a"):
    plot_rma(res, qqplot=True, draw=False)   # envelope=TRUE (R default; guarded: it raised NotImplementedInPort in earlier versions)
plot_rma(res, qqplot=True, envelope=False, draw=False)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### plot results
with step("L10b"):
    plot_rma(res, qqplot=True, draw=False)
plot_rma(res, qqplot=True, envelope=False, draw=False)
