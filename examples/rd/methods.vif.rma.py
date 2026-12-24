# Examples of R help page methods.vif.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, vif
from metafor.bias_tests import as_data_frame_vif  # not exported at top level


### copy data into 'dat'
def _vif_named(sav, by):
    """The package stores sav['vif'] as a list of dicts; R has a list named by coefficient name (by='coefname') or by
    coefficient index (by='coefs'). Rebuild R's layout so that the numbers can be compared."""
    out = {"vifs": sav["vifs"], "bttspec": sav["bttspec"]}
    for d in sav["vif"]:
        out["vif$" + (d["coefname"] if by == "coefname" else d["coefs"])] = d
    return out

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ ablat + year + alloc", data=dat)

### get variance inflation factors for all individual coefficients
sav = vif(res)
rec("L19", _vif_named(sav, "coefname"))
### turn object into a regular data frame
rec("L22", as_data_frame_vif(sav))

### get VIFs for ablat and year and the generalized VIF for alloc
sav = vif(res, btt=["ablat", "alloc", "year"])
rec("L26", _vif_named(sav, "coefs"))
### turn object into a regular data frame
rec("L29", as_data_frame_vif(sav))
