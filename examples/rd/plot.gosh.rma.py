# Examples of R help page plot.gosh.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma

### only the model fit runs in R: gosh() and plot() are inside \dontrun{} (65535 models), so they are not translated
### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=load_dataset("dat.egger2001"))
### meta-analysis of all trials including ISIS-4 using an equal-effects model
res = rma("yi", "vi", data=dat, method="EE")

### fit FE model to all possible subsets (65535 models)