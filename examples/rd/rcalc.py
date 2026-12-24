# Examples of R help page rcalc (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import rcalc, blsplit
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

### copy data into 'dat' and examine the first 12 rows
dat = load_dataset("dat.craft2003")

### construct dataset and var-cov matrix of the correlations
tmp = rcalc("ri ~ var1 + var2 | study", ni="ni", data=_cols(dat))
V = tmp["V"]
dat = tmp["dat"]

### examine data and var-cov matrix for study 1
rec("L21", dat)
rec("L22", blsplit(V, dat["study"], np.round, [4])["1"])

### examine data and var-cov matrix for study 6
rec("L25", dat)
rec("L26", blsplit(V, dat["study"], np.round, [4])["6"])

### examine data and var-cov matrix for study 17
rec("L29", dat)
rec("L30", blsplit(V, dat["study"], np.round, [4])["17"])

############################################################################
### copy data into 'dat' and examine the first 12 rows
dat = load_dataset("dat.craft2003")
rec("L36", dat)

# Python: cormat() fills the lower triangle column-wise as R does and mirrors it to the upper triangle;
# the row and column names (perf, acog, asom, conf) of R1 and R3 are not set
low = [(i, j) for j in range(4) for i in range(j + 1, 4)]
def cormat(vals):
    R = np.eye(4)
    for (i, j), v in zip(low, vals):
        R[i, j] = v; R[j, i] = v
    return R

### restructure data from study 1 into a correlation matrix
R1 = cormat(np.asarray(dat["ri"], dtype=float)[np.asarray(dat["study"]) == 1])
rec("L43", R1)

### restructure data from study 3 into a correlation matrix
R3 = cormat(np.asarray(dat["ri"], dtype=float)[np.asarray(dat["study"]) == 3])
rec("L50", R3)

### an example where a correlation matrix is passed to rcalc()
rec("L53", rcalc(R1, ni=142))

### an example where a list of correlation matrices is passed to rcalc()
tmp = rcalc({"1": R1, "3": R3}, ni=[142, 37])
V = tmp["V"]
dat = tmp["dat"]

### examine data and var-cov matrix for study 1
rec("L61", dat)
rec("L62", blsplit(V, dat["id"], np.round, [4])["1"])

### examine data and var-cov matrix for study 3
rec("L65", dat)
rec("L66", blsplit(V, dat["id"], np.round, [4])["3"])
