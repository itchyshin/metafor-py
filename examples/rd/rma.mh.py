# Examples of R help page rma.mh (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import rma_mh

dat_bcg = load_dataset("dat.bcg")
### meta-analysis of the (log) odds ratios using the Mantel-Haenszel method
rec("L9", rma_mh(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg))
### meta-analysis of the (log) risk ratios using the Mantel-Haenszel method
rec("L12", rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg))
