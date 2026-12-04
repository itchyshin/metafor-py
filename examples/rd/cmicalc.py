# Examples of R help page cmicalc (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor.tr_contrast_pair_vector_matrix_helpers import cmicalc  # not exported at top level in the server's copy

### copy dataset to dat
dat = dict(load_dataset("dat.furukawa2003"))

### calculate the bias correction factor for each study
dat["mi"] = np.asarray(dat["Ne"], float) + np.asarray(dat["Nc"], float) - 2
dat["cmi"] = cmicalc(dat["mi"])
rec("L15", dat)
