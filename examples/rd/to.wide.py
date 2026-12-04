# Examples of R help page to.wide (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import to_wide
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

### data in long format
dat = load_dataset("dat.senn2013")
cols = list(dat.keys())
dat = {cols[i - 1]: dat[cols[i - 1]] for i in (1, 4, 3, 2, 5, 6)}      # R: dat[c(1,4,3,2,5,6)]
rec("L11", dat)

### restructure to wide format
dat = to_wide(_cols(dat), study="study", grp="treatment", ref="placebo", grpvars=[4, 5, 6])
rec("L15", dat)

### data in long format
dat = load_dataset("dat.hasselblad1998")
rec("L19", dat)

### restructure to wide format
dat = to_wide(_cols(dat), study="study", grp="trt", ref="no_contact", grpvars=[6, 7])
rec("L23", dat)
