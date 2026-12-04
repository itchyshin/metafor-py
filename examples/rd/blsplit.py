# Examples of R help page blsplit (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import vcalc, blsplit

def cov2cor(m):
    m = np.asarray(m, float)
    d = np.sqrt(np.diag(m))
    return m / np.outer(d, d)

def first2(d):
    # R: x[1:2]; R names are the cluster values ("1", "2"); relabel in case the package keys them as "1.0"
    return {str(int(float(k))): v for k, v in list(d.items())[:2]}

### copy data into 'dat'
dat = load_dataset("dat.assink2016")

### assume that the effect sizes within studies are correlated with rho=0.6
V = vcalc("vi", cluster="study", obs="esid", data=dat, rho=0.6)

### split V matrix into list of sub-matrices
Vs = blsplit(V, cluster=np.asarray(dat["study"], float))
rec("L16", first2(Vs))
rec("L17", {k: cov2cor(v) for k, v in first2(Vs).items()})

### illustrate the use of the fun and args arguments
rec("L20", first2(blsplit(V, cluster=np.asarray(dat["study"], float), fun=cov2cor)))
rec("L21", first2(blsplit(V, cluster=np.asarray(dat["study"], float), fun=np.round, args=[3])))
