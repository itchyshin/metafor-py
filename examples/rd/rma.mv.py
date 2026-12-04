# Examples of R help page rma.mv (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, rma_mv, to_long
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

### calculate log odds ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")

dat = escalc(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
rec("L11", dat)

### fit random-effects model using rma.uni()
rec("L14", rma("yi", "vi", data=dat))

dat["trial"] = np.asarray(dat["trial"], dtype=float).astype(int)
### fit random-effects model using rma.mv()
### note: sigma^2 in this model is the same as tau^2 from the previous model
rec("L18", rma_mv("yi", "vi", random="~ 1 | trial", data=dat))

### change data into long format
dl = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(dat_bcg), append=False)
rec("L22", dl)

g = np.asarray(dl["group"]).astype(float)
### set levels/labels for group ("con" = control/non-vaccinated, "exp" = experimental/vaccinated)
dat_long = {"study": np.asarray(dl["study"]), "group": np.where(g == 2, "con", "exp").astype(object),
            "out1": np.asarray(dl["out1"], dtype=float), "out2": np.asarray(dl["out2"], dtype=float)}
rec("L26", dat_long)

### calculate log odds and corresponding sampling variances
dat_long = escalc(measure="PLO", xi="out1", mi="out2", data=dat_long)
rec("L30", dat_long)

### fit bivariate random-effects model using rma.mv()
res = rma_mv("yi", "vi", mods="~ group", random="~ group | study", struct="UN", data=dat_long)
rec("L34", res)
