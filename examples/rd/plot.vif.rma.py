# Examples of R help page plot.vif.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import rma

### only the model fit runs in R: vif(sim=TRUE) and plot() are inside \dontrun{}, so they are not translated
### copy data from Bangert-Drowns et al. (2004) into 'dat'
dat = load_dataset("dat.bangertdrowns2004")
### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ length + wic + feedback + info + pers + imag + meta", data=dat)

### use the simulation approach to analyze the size of the VIFs