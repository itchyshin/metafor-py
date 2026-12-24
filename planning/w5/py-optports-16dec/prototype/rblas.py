"""ctypes access to R's BLAS (libRblas -> vecLib) for DIAGNOSIS ONLY: which BLAS bits matter to the trace."""
import ctypes as C, numpy as np
lib = C.CDLL('/Library/Frameworks/R.framework/Versions/4.6/Resources/lib/libRblas.dylib')
I = lambda v: C.byref(C.c_int(v)); Dv = lambda v: C.byref(C.c_double(v))
P = lambda a: a.ctypes.data_as(C.POINTER(C.c_double))
ch = lambda s: C.c_char_p(s.encode())
for nm in ('ddot_', 'dnrm2_'): getattr(lib, nm).restype = C.c_double
def ddot(x, y): x=np.ascontiguousarray(x,float); y=np.ascontiguousarray(y,float); return lib.ddot_(I(len(x)), P(x), I(1), P(y), I(1))
def dnrm2(x): x=np.ascontiguousarray(x,float); return lib.dnrm2_(I(len(x)), P(x), I(1))
def daxpy(a, x, y):  # returns y + a*x
    y=np.array(y,float); x=np.ascontiguousarray(x,float); lib.daxpy_(I(len(x)), Dv(a), P(x), I(1), P(y), I(1)); return y
def dscal(a, x):
    x=np.array(x,float); lib.dscal_(I(len(x)), Dv(a), P(x), I(1)); return x
def dspmv(alpha, Ap, x, beta, y, uplo='L'):
    n=len(x); y=np.array(y,float); x=np.ascontiguousarray(x,float); Ap=np.ascontiguousarray(Ap,float)
    lib.dspmv_(ch(uplo), I(n), Dv(alpha), P(Ap), P(x), I(1), Dv(beta), P(y), I(1), 1); return y
def dspr2(alpha, x, y, Ap, uplo='L'):
    n=len(x); Ap=np.array(Ap,float); x=np.ascontiguousarray(x,float); y=np.ascontiguousarray(y,float)
    lib.dspr2_(ch(uplo), I(n), Dv(alpha), P(x), I(1), P(y), I(1), P(Ap), 1); return Ap
def dspr(alpha, x, Ap, uplo='L'):
    n=len(x); Ap=np.array(Ap,float); x=np.ascontiguousarray(x,float)
    lib.dspr_(ch(uplo), I(n), Dv(alpha), P(x), I(1), P(Ap), 1); return Ap
def packL(M):
    n=M.shape[0]; return np.concatenate([M[j:,j] for j in range(n)])
def unpackL(Ap,n):
    M=np.zeros((n,n)); k=0
    for j in range(n):
        M[j:,j]=Ap[k:k+n-j]; M[j,j:]=Ap[k:k+n-j]; k+=n-j
    return M
