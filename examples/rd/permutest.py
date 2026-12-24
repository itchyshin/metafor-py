# Examples of R help page permutest (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, permutest

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

### random-effects model
res = rma("yi", "vi", data=dat)
rec("L13", res)

# Python: the permutation tests with exact=TRUE and the plot are \dontrun in R and are not translated

### mixed-effects model with two moderators (absolute latitude and publication year)
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
rec("L24", res)

### number of iterations required for an exact permutation test
rec("L27", permutest(res, exact="i"))

### mixed-effects model with a categorical and a quantitative moderator
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
rec("L46", res)

# Python: the permutest() calls that follow are \dontrun in R and are not translated
