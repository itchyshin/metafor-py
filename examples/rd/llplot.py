# Examples of R help page llplot (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

# matplotlib is not installed in the server environment, so draw=False (computes the likelihood matrix, draws nothing)
### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### draw likelihood functions
with step("L12"): llplot(measure="GEN", yi="yi", vi="vi", data=dat, lwd=1, refline=float("nan"), xlim=(-3, 2), draw=False)
# L15 (llplot with measure="OR" on dat.collins1985a) fails in R itself (BiasedUrn package not installed): not translated

### create plot (Figure 2 in van Houwelingen, Zwinderman, & Stijnen, 1993)