# Examples of R help page cumul (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
bcg = load_dataset("dat.bcg")
slab = [str(a) + ", " + str(int(y)) for a, y in zip(bcg["author"], bcg["year"])]
year = bcg["year"]
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)

### fit random-effects model
res = rma("yi", "vi", data=dat, digits=3)

### cumulative meta-analysis (in the order of publication year)
rec("L16", cumul(res, order=year))
rec("L17", cumul(res, order=year, transf=np.exp))

### add studies with the same publication year simultaneously
rec("L20", cumul(res, order=year, transf=np.exp, collapse=True))

### meta-analysis of the (log) risk ratios using the Mantel-Haenszel method
res = rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab, digits=3)

### cumulative meta-analysis
rec("L27", cumul(res, order=year))
rec("L28", cumul(res, order=year, transf=np.exp))

### add studies with the same publication year simultaneously
rec("L31", cumul(res, order=year, transf=np.exp, collapse=True))

### meta-analysis of the (log) odds ratios using Peto's method
res = rma_peto(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab, digits=3)

### cumulative meta-analysis
rec("L38", cumul(res, order=year))
rec("L39", cumul(res, order=year, transf=np.exp))

### add studies with the same publication year simultaneously
rec("L42", cumul(res, order=year, transf=np.exp, collapse=True))

### make the first log risk ratio missing and fit the model without study 2;
### then the variable specified via 'order' should still be of the same length
### as the original dataset; subsetting and removal of studies with missing
### values is automatically done by the cumul() function
yi = np.array(dat["yi"], dtype=float); yi[0] = np.nan
dat["yi"] = yi

# R: subset=-2 (drop study 2).  A logical mask is used here; numeric subsets are 1-based, as in R.
res = rma("yi", "vi", data=dat, subset=np.arange(13) != 1, digits=3)
rec("L50", cumul(res, transf=np.exp, order=year))
