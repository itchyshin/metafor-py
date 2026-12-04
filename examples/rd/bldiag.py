# Examples of R help page bldiag (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import bldiag

### copy data into 'dat'
dat = load_dataset("dat.berkey1998")
v1i = np.asarray(dat["v1i"], float)
v2i = np.asarray(dat["v2i"], float)

def split_v(by, numeric):
    # R: lapply(split(dat[c("v1i","v2i")], by), as.matrix); names are the sorted unique levels
    by = np.asarray(by, dtype=object)
    levs = sorted(set(by.tolist()))
    key = (lambda l: str(int(l))) if numeric else (lambda l: str(l))
    return {key(l): np.column_stack([v1i[by == l], v2i[by == l]]) for l in levs}

### construct list with the variance-covariance matrices of the effect sizes within the studies
V = split_v(dat["trial"], True)
rec("L14", V)

### construct block diagonal matrix
Vb = bldiag(V)
rec("L18", Vb)

### if we split based on 'author', the list elements in V are in a different order than the data
V = split_v(dat["author"], False)
rec("L22", V)

### can use 'order' argument to reorder the block-diagonal matrix into the correct order
Vb = bldiag(V, order=np.asarray(dat["author"], dtype=object))
rec("L26", Vb)
