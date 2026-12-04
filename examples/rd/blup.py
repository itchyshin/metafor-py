# Examples of R help page blup (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, blup

dat0 = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat)

### BLUPs of the true risk ratios for each study
rec("L15", blup(res, transf=np.exp))

### illustrate shrinkage of BLUPs towards the (estimated) population average
res = rma("yi", "vi", data=dat)
blups = np.asarray(blup(res)["pred"], float)
# L20-L27: the base-graphics shrinkage plot is not drawn (matplotlib is not installed in the example server's venv);
# R recorded no numbers for it. The BLUPs it plots (blups) are computed above.
