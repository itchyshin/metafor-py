# Examples of R help page vec2mat (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, data, step
import numpy as np
from metafor.tr_contrast_pair_vector_matrix_helpers import vec2mat   # not exported at top level

rec("L8", vec2mat(np.arange(1, 7), corr=False))
rec("L9", vec2mat(np.arange(0.2, 0.7001, 0.1), corr=True))
rec("L10", vec2mat(np.arange(1, 11), diag=True))
rec("L11", vec2mat(np.arange(1, 7), corr=False, dimnames=["A", "B", "C", "D"]))
