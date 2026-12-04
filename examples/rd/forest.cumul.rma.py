# Examples of R help page forest.cumul.rma (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

# matplotlib is not installed in the server environment, so every plot call uses draw=False (layout only, nothing drawn)
from metafor.forest_plot import forest_cumul   # not exported at top level; expects the cumul_plot.cumul() result
from metafor.cumul_plot import cumul as cumul_plot_data
### calculate log risk ratios and corresponding sampling variances
bcg = load_dataset("dat.bcg")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(bcg["author"], bcg["year"])]
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)
res = rma("yi", "vi", data=dat, slab=slab)
### fit random-effects model
### draw cumulative forest plots
x = cumul(res, order=bcg["year"])   # exported cumul (influence-diagnostics version)
with step("L17"): forest(x, draw=False)
with step("L18"): forest(x, xlim=(-4, 2.5), alim=(-2, 1), steps=7, draw=False)
# the exported forest() does not take a cumul object; the plot-module version of cumul and the cumul forest function are tried as well
x3 = cumul_plot_data(res, order=bcg["year"])
with step("L17_w3"): forest_cumul(x3, draw=False)
with step("L18_w3"): forest_cumul(x3, xlim=(-4, 2.5), alim=(-2, 1), steps=7, draw=False)
# Mantel-Haenszel
res = rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)
### meta-analysis of the (log) risk ratios using the Mantel-Haenszel method
### draw cumulative forest plot
x = cumul(res, order=bcg["year"])
with step("L26"): forest(x, xlim=(-4, 2.5), alim=(-2, 1), steps=7, draw=False)
x3 = cumul_plot_data(res, order=bcg["year"])
with step("L26_w3"): forest_cumul(x3, xlim=(-4, 2.5), alim=(-2, 1), steps=7, draw=False)
