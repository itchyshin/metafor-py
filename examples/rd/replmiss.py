# Examples of R help page replmiss (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, data, step
import numpy as np
from metafor import replmiss

x = np.array([4, 2, 7, np.nan, 1, np.nan, 5])
x = replmiss(x, 0)
rec("L10", x)

x = np.array([4, 2, 7, np.nan, 1, np.nan, 5])
y = np.array([2, 3, 6, 5, 8, 1, 2])
x = replmiss(x, y)
rec("L15", x)
