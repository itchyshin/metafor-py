# Examples of R help page baujat (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
# Graphics only (R recorded no numbers for this topic).
# matplotlib is not installed in the example server's venv, so every plotting call uses draw=False (primitives are recorded in the trace only).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import rma, baujat

### copy data from Pignon et al. (2000) into 'dat'
dat = load_dataset("dat.pignon2000")

### calculate estimated log hazard ratios and sampling variances
OmE = np.asarray(dat["OmE"], float)
V = np.asarray(dat["V"], float)
yi = OmE / V
vi = 1 / V

### meta-analysis based on all 65 trials
res = rma(yi, vi, method="EE", slab=np.asarray(dat["trial"], dtype=object))

### create Baujat plot
with step("L19"):
    baujat(res, draw=False)

### some variations of the plotting symbol
with step("L22"):
    baujat(res, symbol=19, draw=False)
with step("L23"):
    baujat(res, symbol="slab", draw=False)

### label only a selection of the more 'extreme' points
with step("L26"):
    sav = baujat(res, symbol=19, xlim=(0, 20), draw=False)
    x = np.asarray(sav["x"], float)
    y = np.asarray(sav["y"], float)
    keep = (x >= 10) | (y >= 0.10)
    sav["trace"].text(x[keep], y[keep], np.asarray(sav["slab"], dtype=object)[keep], pos=1, cex=0.8)

rec("DONE", None)   # R recorded no numbers; this only (re)creates the output file so that errors are visible
