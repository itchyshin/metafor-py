# Examples of R help page methods.escalc (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, getitem_escalc

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

### select rows where variable 'alloc' is equal to 'random'
rec("L12", getitem_escalc(dat, np.asarray(dat["alloc"]) == "random"))

### variables specified are automatically searched for within the object itself
rec("L15", getitem_escalc(dat, lambda c: np.asarray(c["alloc"]) == "random"))
### note: this behavior is specific to 'escalc' objects; this doesn't work for regular data frames
