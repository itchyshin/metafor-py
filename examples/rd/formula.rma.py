# Examples of R help page formula.rma (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

# no numbers recorded by R (formula output)
from metafor.tr_rma_model_object_utilities import formula_rma  # not exported at top level (formula is exported only for rma.glmm in glmm_methods)
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"),
             slab=[a + ", " + str(y) for a, y in zip(load_dataset("dat.bcg")["author"], load_dataset("dat.bcg")["year"])])
### copy BCG vaccine data into 'dat'
### calculate log risk ratios and corresponding sampling variances
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
with step("L11"): formula_rma(res, type="mods")
with step("L14"):
    res = rma("yi ~ ablat + alloc", "vi", data=dat)
    formula_rma(res, type="yi")

### mixed-effects meta-regression model
### specify moderators via 'yi' argument