# Examples of R help page to.table (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import to_table
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

### create tables
dat_bcg = load_dataset("dat.bcg")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(dat_bcg["author"], dat_bcg["year"])]
dat = to_table(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg), slab=slab,
               rows=["Vaccinated", "Not Vaccinated"], cols=["TB+", "TB-"])
rec("L12", dat)

### create tables
dat_hart = load_dataset("dat.hart1999")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(dat_hart["study"], dat_hart["year"])]
dat = to_table(measure="IRR", x1i="x1i", x2i="x2i", t1i="t1i", t2i="t2i", data=_cols(dat_hart), slab=slab,
               rows=["Warfarin Group", "Placebo/Control Group"])
rec("L18", dat)

### create tables
dat_normand = load_dataset("dat.normand1999")
dat = to_table(measure="MD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
               data=_cols(dat_normand), slab=dat_normand["source"], rows=["Specialized Care", "Routine Care"])
rec("L24", dat)
