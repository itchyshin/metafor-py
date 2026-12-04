# Examples of R help page influence.rma.uni (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### fit mixed-effects model with absolute latitude and publication year as moderators
### compute the diagnostics
inf = influence(res)
rec("L18", inf)
### plot the values
with step("L21"):
    plot_infl(inf, draw=False)   # matplotlib is not installed in the server environment: layout only
### compute Cook's distances, DFBETAS values, and hat values
rec("L24", cooks_distance(res))
rec("L25", dfbetas(res))
rec("L26", hatvalues(res))
with step("L21_uni"):   # plot_infl() needs the uni_methods influence() result (dict with 'type'); the exported influence() is the influence_diagnostics one
    from metafor import uni_methods as _um
    plot_infl(_um.influence(res), draw=False)
