# Examples of R help page to.long (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import to_long
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

dat_bcg = load_dataset("dat.bcg")
### convert data to long format
rec("L9", dat_bcg)
dat_long = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg))
rec("L11", dat_long)

### extra long format
dat = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg), vlong=True)
rec("L15", dat)

### select variables to append
dat_long = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg), append=["author", "year"])
rec("L20", dat_long)
dat_long = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg), append=[2, 3])
rec("L23", dat_long)

### convert data to long format
dat_hart = load_dataset("dat.hart1999")
dat_long = to_long(measure="IRR", x1i="x1i", x2i="x2i", t1i="t1i", t2i="t2i", data=_cols(dat_hart),
                   var_names=["id", "group", "events", "ptime"])
rec("L28", dat_long)

### convert data to long format
dat_normand = load_dataset("dat.normand1999")
dat_long = to_long(measure="MD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
                   data=_cols(dat_normand), var_names=["id", "group", "mean", "sd", "n"])
rec("L34", dat_long)
