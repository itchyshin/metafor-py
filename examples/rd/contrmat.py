# Examples of R help page contrmat (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import to_wide
from metafor.tr_contrast_pair_vector_matrix_helpers import contrmat  # not exported at top level in the server's copy
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

### restructure to wide format
dat = load_dataset("dat.senn2013")
names = list(dat.keys())
dat = {names[i]: dat[names[i]] for i in (0, 3, 2, 1, 4, 5)}   # dat[c(1,4,3,2,5,6)]
dat = to_wide(_cols(dat), study="study", grp="treatment", ref="placebo", grpvars=[4, 5, 6])

### add contrast matrix
dat = contrmat(dat, grp1="treatment.1", grp2="treatment.2")
rec("L16", dat)

### data in long format
dat = load_dataset("dat.hasselblad1998")

### restructure to wide format
dat = to_wide(_cols(dat), study="study", grp="trt", ref="no_contact", grpvars=[6, 7])

### add contrast matrix
dat = contrmat(dat, grp1="trt.1", grp2="trt.2", shorten=True, minlen=3)
rec("L28", dat)
