"""BLAS backend for the ucminf prototype through scipy.linalg.blas (this venv's scipy 1.18.1 is built on Accelerate,
the same vecLib that R's libRblas uses here)."""
import numpy as np
from scipy.linalg import blas as SB
def ddot(x, y): return float(SB.ddot(np.asarray(x, float), np.asarray(y, float)))
def dnrm2(x): return float(SB.dnrm2(np.asarray(x, float)))
def daxpy(a, x, y): return SB.daxpy(np.asarray(x, float), np.array(y, float), a=a)
def dscal(a, x): return SB.dscal(a, np.array(x, float))
def dspmv(alpha, Ap, x, beta, y): return SB.dspmv(len(x), alpha, np.asarray(Ap, float), np.asarray(x, float), beta=beta, y=np.array(y, float), lower=1)
def dspr2(alpha, x, y, Ap): return SB.dspr2(len(x), alpha, np.asarray(x, float), np.asarray(y, float), np.array(Ap, float), lower=1)
