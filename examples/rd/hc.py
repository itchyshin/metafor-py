# Examples of R help page hc (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=load_dataset("dat.lee2004"))
rec("L10", dat)
### meta-analysis based on log odds ratios
res = rma("yi", "vi", data=dat)
rec("L14", res)
### funnel plot as in Henmi and Copas (2010)
with step("L17"):
    funnel(res, yaxis="seinv", refline=0, xlim=(-3, 3), ylim=(0.5, 3.5), steps=7, digits=1, back="white", draw=False)   # matplotlib is not installed in the server: layout only
### use method by Henmi and Copas (2010) as a sensitivity analysis
rec("L21", hc(res))
### back-transform results to odds ratio scale
rec("L24", hc(res, transf=np.exp))
