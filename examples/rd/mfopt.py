# Examples of R help page mfopt (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step, data
import numpy as np
from metafor import getmfopt, setmfopt

rec("L8", getmfopt())
rec("L9", getmfopt("space"))
setmfopt(space=False)
rec("L11", getmfopt())
setmfopt(space=True)
rec("L13", getmfopt())
