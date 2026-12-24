# SPDX-License-Identifier: GPL-2.0-or-later
"""Pure-Python translation of R's optim(method = "L-BFGS-B").

Translation of R 4.6.0 src/appl/lbfgsb.c (R Core Team, GPL-2 or later; f2c translation of L-BFGS-B by Zhu, Byrd,
Lu-Chen and Nocedal, Netlib) and the L-BFGS-B driver of src/appl/optim.c and fminfn/fmingr of
src/library/stats/src/optim.c.  The LINPACK routines dpofa and dtrsl (R 4.6.0 src/appl/dpofa.f, dtrsl.f) and the
reference-BLAS routines ddot, daxpy, dscal and dcopy are translated too, as scalar loops in the order the Fortran
uses (ddot is unrolled by five, as in the reference BLAS, so that the sums round the same way).

Credits.  Algorithm: C. Zhu, R. H. Byrd, P. Lu and J. Nocedal, "L-BFGS-B: Fortran subroutines for large-scale
bound-constrained optimization", ACM TOMS 23 (1997) (version 2.3 as shipped in R, with the later R changes);
R. H. Byrd, P. Lu, J. Nocedal and C. Zhu (1995), SIAM J. Sci. Comput. 16, 1190-1208.  The line search dcsrch and
dcstep are MINPACK-2 by More' and Thuente.  The C text is by the R Core Team; the f2c form is the source of
the structure kept here.

What differs from the C text
----------------------------
* Reverse communication is removed from mainlb: where the C code returns to the driver with task "FG_START",
  "FG_LNSRCH" or "NEW_X" and is re-entered at a label, this translation calls the objective/gradient callback or
  the new-iterate callback at the same place.  The inner routine lnsrlb/dcsrch keep their reverse-communication
  form (task strings and saved state in a small object), because their logic depends on it.
* Arrays are Python lists of floats (or ints), 1-based (element 0 unused), matrices flat in column-major order
  with the same leading dimensions as the C text: element (i, j) of a matrix with leading dimension ld that
  starts at list index s is list[s + (i - 1) + (j - 1) * ld].  A vector argument is (list, b0) with element i at
  list[b0 + i - 1].
* The printing routines prn1lb, prn2lb, prn3lb and all iprint output are dropped (R passes iprint = -1 unless
  trace >= 2; trace is accepted and ignored).  dpmeps is not needed (the C text uses DBL_EPSILON).
* C division by zero and sqrt of a negative number give IEEE inf/nan; the helpers _div and _sqrt do the same
  (Python would raise).  C's max/min macros (a < b ? b : a) and (a > b ? b : a) are kept as _max and _min.
* Fused multiply-add.  R 4.6.0 on arm64 macOS (Apple clang for the C, gfortran for the Fortran) contracts
  a*b + c into one rounding.  The places where the compiled code does so were read from the disassembly of
  libR.dylib (the inlined mainlb and its callees, dcstep, dpofa_) and libRblas.0.dylib (reference ddot and daxpy),
  and the same places call _fma here: the BLAS ddot (chain acc = fma(x, y, acc)) and daxpy, dpofa's s + t*t,
  every `temp += a*b` accumulation in formk and subsm, formt's ddum + theta*ss, cmprlb, cauchy's f1/f2 updates
  and p/c updates, lnsrlb's x = stp*d + t, and dcsrch/dcstep's step formulas.  With these the pure-arithmetic
  test problems reproduce R bit for bit.  On x86-64 builds without contraction the last bits of intermediate
  results can differ (the fit agrees to rounding error; iteration counts can differ in rare ill-conditioned runs).
* BLAS.  By default the reference BLAS above (R's own libRblas).  optim_lbfgsb(..., blas="veclib") calls Apple's
  vecLib ddot through ctypes instead, with each vector placed at the 16-byte alignment it has inside R's work
  block, for an R on macOS linked to vecLib (see the comment above _VECLIB_PATH; added 13 Dec 2026).
* Uninitialised value in R: when the argument check in errclb fails before any evaluation, the C driver returns
  an uninitialised `f`; this port returns nan for value in that case.
"""
import math
import warnings
from ._warn import MetaforWarning
from collections import namedtuple

import numpy as np

from ._fma import fma as _fma_impl

_EPS = 2.220446049250313e-16  # DBL_EPSILON
_INF = math.inf
_NAN = math.nan


def _fma(a, b, c):
    """Fused multiply-add a*b + c with one rounding (the compiled R code contracts these; see the module doc)."""
    try:
        return _fma_impl(a, b, c)
    except (OverflowError, ValueError):
        return a * b + c


def _max(a, b):
    return b if a < b else a


def _min(a, b):
    return b if a > b else a


def _div(a, b):
    """IEEE a / b (Python raises on a zero divisor)."""
    try:
        return a / b
    except ZeroDivisionError:
        if a != a or a == 0.0:
            return _NAN
        neg = (a < 0.0) != (math.copysign(1.0, b) < 0.0)
        return -_INF if neg else _INF


def _sqrt(a):
    return math.sqrt(a) if a >= 0.0 else _NAN


# ---------------------------------------------------------------------------------------------------------------
# BLAS (reference BLAS, unit stride only: every call in lbfgsb.c, dpofa.f and dtrsl.f has increment 1)
# Vector argument: (list, index of element 1).
# ---------------------------------------------------------------------------------------------------------------
def _ddot(n, x, ix, y, iy):
    """ddot of the BLAS selected for the current optim_lbfgsb call (see _BLAS_MODE)."""
    if _BLAS_MODE[0] == "veclib" and n > 0:
        return _veclib_ddot(n, x, ix, y, iy)
    return _ddot_ref(n, x, ix, y, iy)


# ---------------------------------------------------------------------------------------------------------------
# Apple vecLib (Accelerate) BLAS, which an R on macOS uses when libRblas is linked to it (as the R that produced
# the comparison records here: extSoftVersion()["BLAS"] is vecLib's libBLAS.dylib).  Only ddot differs from the
# reference BLAS in the calls lbfgsb.c makes (probed: daxpy is fused element by element and dscal a plain product,
# as in the reference routines above).  vecLib's ddot sums in a different order, and for n >= 5 the order depends on
# whether the second vector starts on a 16-byte boundary.  R's lbfgsb() takes every vector it passes to ddot from
# one block `wa` (S_alloc of 2mn + 4n + 11m^2 + 8m doubles, laid out as ws, wy, sy, ss, wt, wn, snd, z, r, d, t, wa
# in setulb); the block is a large R vector, whose data start on a 16-byte boundary.  So the parity of the element
# offset inside the block decides the alignment, and calling vecLib's own ddot on copies placed at the same
# parity reproduces R's sums exactly.  The work arrays of _mainlb carry their offset in the block (_RArr.roff).
# ---------------------------------------------------------------------------------------------------------------
_VECLIB_PATH = ("/System/Library/Frameworks/Accelerate.framework/Versions/A/Frameworks/vecLib.framework/Versions/A/"
                "libBLAS.dylib")
_VECLIB = []          # [ctypes function] once loaded, [None] if unavailable
_BLAS_MODE = ["reference"]


class _RArr(list):
    """A 1-based work array of _mainlb that R keeps inside its block `wa`; roff = offset (in doubles) of element 1."""
    __slots__ = ("roff",)


def veclib_available():
    """True when Apple's vecLib BLAS can be called (macOS)."""
    if not _VECLIB:
        fn = None
        try:
            import ctypes
            lib = ctypes.CDLL(_VECLIB_PATH)
            fn = lib.ddot_
            fn.restype = ctypes.c_double
        except (OSError, AttributeError):
            fn = None
        _VECLIB.append(fn)
    return _VECLIB[0] is not None


def _place(vals, parity):
    """Copy vals into a fresh float64 buffer at an element whose address has the given parity in 8-byte words
    (0: on a 16-byte boundary); returns (buffer, index of that element)."""
    n = len(vals)
    buf = np.empty(n + 2)
    start = ((buf.ctypes.data // 8) + parity) % 2
    buf[start:start + n] = vals
    return buf, start


def _veclib_ddot(n, x, ix, y, iy):
    import ctypes
    px = (getattr(x, "roff", 0) + ix - 1) % 2
    py = (getattr(y, "roff", 0) + iy - 1) % 2
    bx, sx = _place(x[ix:ix + n], px)
    by, sy_ = _place(y[iy:iy + n], py)
    dp = ctypes.POINTER(ctypes.c_double)
    nn = ctypes.c_int(n)
    one = ctypes.c_int(1)
    return _VECLIB[0](ctypes.byref(nn), ctypes.cast(bx.ctypes.data + 8 * sx, dp), ctypes.byref(one),
                      ctypes.cast(by.ctypes.data + 8 * sy_, dp), ctypes.byref(one))


def _ddot_ref(n, x, ix, y, iy):
    """Reference BLAS ddot for unit strides: m = n mod 5 head loop, then groups of five, each term fused."""
    if n <= 0:
        return 0.0
    dtemp = 0.0
    m = n % 5
    if m != 0:
        for i in range(m):
            dtemp = _fma(x[ix + i], y[iy + i], dtemp)
        if n < 5:
            return dtemp
    for i in range(m, n, 5):
        dtemp = _fma(x[ix + i], y[iy + i], dtemp)
        dtemp = _fma(x[ix + i + 1], y[iy + i + 1], dtemp)
        dtemp = _fma(x[ix + i + 2], y[iy + i + 2], dtemp)
        dtemp = _fma(x[ix + i + 3], y[iy + i + 3], dtemp)
        dtemp = _fma(x[ix + i + 4], y[iy + i + 4], dtemp)
    return dtemp


def _daxpy(n, da, x, ix, y, iy):
    if n <= 0 or da == 0.0:
        return
    for i in range(n):
        y[iy + i] = _fma(da, x[ix + i], y[iy + i])


def _dscal(n, da, x, ix):
    for i in range(n):
        x[ix + i] = da * x[ix + i]


def _dcopy(n, x, ix, y, iy):
    for i in range(n):
        y[iy + i] = x[ix + i]


# ---------------------------------------------------------------------------------------------------------------
# LINPACK (R 4.6.0 src/appl/dpofa.f and dtrsl.f).  Matrix argument: (list, s, ld).
# ---------------------------------------------------------------------------------------------------------------
def _dpofa(a, s, lda, n):
    """Cholesky factor (upper, a = r'r) of the leading n x n block; returns info (0 = ok, else the failing j).
    R's version declares failure when s <= 1e-14 * abs(a(j,j))."""
    eps = 1e-14
    for j in range(1, n + 1):
        ssum = 0.0
        for k in range(1, j):
            t = a[s + (k - 1) + (j - 1) * lda] - _ddot(k - 1, a, s + (k - 1) * lda, a, s + (j - 1) * lda)
            t = t / a[s + (k - 1) + (k - 1) * lda]
            a[s + (k - 1) + (j - 1) * lda] = t
            ssum = _fma(t, t, ssum)
        ssum = a[s + (j - 1) + (j - 1) * lda] - ssum
        if ssum <= eps * abs(a[s + (j - 1) + (j - 1) * lda]):
            return j
        a[s + (j - 1) + (j - 1) * lda] = math.sqrt(ssum)
    return 0


def _dtrsl(t, ts, ldt, n, b, bs, job):
    """Solve t*x = b or trans(t)*x = b for triangular t; b overwritten.  job = 00 t lower, 01 t upper,
    10 trans(t) with t lower, 11 trans(t) with t upper.  Returns info (0 = ok, else index of a zero diagonal)."""
    for info in range(1, n + 1):
        if t[ts + (info - 1) + (info - 1) * ldt] == 0.0:
            return info
    kase = 1
    if job % 10 != 0:
        kase = 2
    if (job % 100) // 10 != 0:
        kase += 2
    if kase == 1:  # t lower, solve t*x = b
        b[bs] = b[bs] / t[ts]
        for j in range(2, n + 1):
            temp = -b[bs + j - 2]
            _daxpy(n - j + 1, temp, t, ts + (j - 1) + (j - 2) * ldt, b, bs + j - 1)
            b[bs + j - 1] = b[bs + j - 1] / t[ts + (j - 1) + (j - 1) * ldt]
    elif kase == 2:  # t upper, solve t*x = b
        b[bs + n - 1] = b[bs + n - 1] / t[ts + (n - 1) + (n - 1) * ldt]
        for jj in range(2, n + 1):
            j = n - jj + 1
            temp = -b[bs + j]
            _daxpy(j, temp, t, ts + j * ldt, b, bs)
            b[bs + j - 1] = b[bs + j - 1] / t[ts + (j - 1) + (j - 1) * ldt]
    elif kase == 3:  # t lower, solve trans(t)*x = b
        b[bs + n - 1] = b[bs + n - 1] / t[ts + (n - 1) + (n - 1) * ldt]
        for jj in range(2, n + 1):
            j = n - jj + 1
            b[bs + j - 1] = b[bs + j - 1] - _ddot(jj - 1, t, ts + j + (j - 1) * ldt, b, bs + j)
            b[bs + j - 1] = b[bs + j - 1] / t[ts + (j - 1) + (j - 1) * ldt]
    else:  # kase 4: t upper, solve trans(t)*x = b
        b[bs] = b[bs] / t[ts]
        for j in range(2, n + 1):
            b[bs + j - 1] = b[bs + j - 1] - _ddot(j - 1, t, ts + (j - 1) * ldt, b, bs)
            b[bs + j - 1] = b[bs + j - 1] / t[ts + (j - 1) + (j - 1) * ldt]
    return 0


# ---------------------------------------------------------------------------------------------------------------
# L-BFGS-B routines (all lists 1-based; matrices flat column-major with start index 1)
# ---------------------------------------------------------------------------------------------------------------
def _active(n, l, u, nbd, x, iwhere):
    """Initialise iwhere and project x onto the feasible set.  Returns (prjctd, cnstnd, boxed)."""
    prjctd = False
    cnstnd = False
    boxed = True
    for i in range(1, n + 1):
        if nbd[i] > 0:
            if nbd[i] <= 2 and x[i] <= l[i]:
                if x[i] < l[i]:
                    prjctd = True
                    x[i] = l[i]
            elif nbd[i] >= 2 and x[i] >= u[i]:
                if x[i] > u[i]:
                    prjctd = True
                    x[i] = u[i]
    for i in range(1, n + 1):
        if nbd[i] != 2:
            boxed = False
        if nbd[i] == 0:
            iwhere[i] = -1  # this variable is always free
        else:
            cnstnd = True
            if nbd[i] == 2 and u[i] - l[i] <= 0.0:
                iwhere[i] = 3  # this variable is always fixed
            else:
                iwhere[i] = 0
    return prjctd, cnstnd, boxed


def _bmv(m, sy, wt, col, v, v0, p, p0):
    """p = M v for the 2m x 2m middle matrix of the compact L-BFGS formula.  v(i) = v[v0+i-1], p likewise.
    Returns info (nonzero if dtrsl found a singular system)."""
    if col == 0:
        return 0
    vm = v0 - 1
    pm = p0 - 1
    # PART I: solve [ D^(1/2) O ; -L*D^(-1/2) J ] [p1; p2] = [v1; v2]; solve J p2 = v2 + L D^(-1) v1
    p[pm + col + 1] = v[vm + col + 1]
    for i in range(2, col + 1):
        i2 = col + i
        ssum = 0.0
        for k in range(1, i):
            ssum += sy[i + (k - 1) * m] * v[vm + k] / sy[k + (k - 1) * m]
        p[pm + i2] = v[vm + i2] + ssum
    info = _dtrsl(wt, 1, m, col, p, pm + col + 1, 11)
    if info != 0:
        return info
    # solve D^(1/2) p1 = v1
    for i in range(1, col + 1):
        p[pm + i] = v[vm + i] / math.sqrt(sy[i + (i - 1) * m])
    # PART II: solve J^T p2 = p2
    info = _dtrsl(wt, 1, m, col, p, pm + col + 1, 1)
    if info != 0:
        return info
    # p1 = -D^(-1/2) p1 + D^(-1) L' p2
    for i in range(1, col + 1):
        p[pm + i] = -p[pm + i] / math.sqrt(sy[i + (i - 1) * m])
    for i in range(1, col + 1):
        ssum = 0.0
        for k in range(i + 1, col + 1):
            ssum += sy[k + (i - 1) * m] * p[pm + col + k] / sy[i + (i - 1) * m]
        p[pm + i] += ssum
    return 0


def _hpsolb(n, t, iorder, iheap):
    """Heap sort step: puts the least element of t(1..n) in t(n) and the rest in a heap in t(1..n-1)."""
    if iheap == 0:
        # rearrange the elements t(1) to t(n) to form a heap
        for k in range(2, n + 1):
            ddum = t[k]
            indxin = iorder[k]
            i = k
            while i > 1:
                j = i // 2
                if ddum < t[j]:
                    t[i] = t[j]
                    iorder[i] = iorder[j]
                    i = j
                else:
                    break
            t[i] = ddum
            iorder[i] = indxin
    # assign to 'out' the least member of the heap and rearrange the rest to form a heap in 1..n-1
    if n > 1:
        i = 1
        out = t[1]
        indxou = iorder[1]
        ddum = t[n]
        indxin = iorder[n]
        while True:
            j = i + i
            if j <= n - 1:
                if t[j + 1] < t[j]:
                    j += 1
                if t[j] < ddum:
                    t[i] = t[j]
                    iorder[i] = iorder[j]
                    i = j
                    continue
            break
        t[i] = ddum
        iorder[i] = indxin
        t[n] = out
        iorder[n] = indxou


def _cauchy(n, x, l, u, nbd, g, iorder, iwhere, t, d, xcp, m, wy, ws, sy, wt, theta, col, head,
            wa, nint, sbgnrm, epsmch):
    """Generalized Cauchy point.  wa holds p = wa[1..2m], c = wa[2m+1..4m], wbp = wa[4m+1..6m], v = wa[6m+1..8m].
    Returns (info, nint)."""
    p0 = 1
    c0 = 2 * m + 1
    wbp0 = 4 * m + 1
    v0 = 6 * m + 1
    if sbgnrm <= 0.0:
        _dcopy(n, x, 1, xcp, 1)
        return 0, nint
    bnded = True
    nfree = n + 1
    nbreak = 0
    ibkmin = 0
    bkmin = 0.0
    col2 = col << 1
    f1 = 0.0
    tl = 0.0
    tu = 0.0
    # we set p to zero and build it up as we determine d
    for i in range(1, col2 + 1):
        wa[p0 + i - 1] = 0.0
    for i in range(1, n + 1):
        neggi = -g[i]
        if iwhere[i] != 3 and iwhere[i] != -1:
            # if x(i) is not a constant and has bounds, compute the difference between x(i) and its bounds
            if nbd[i] <= 2:
                tl = x[i] - l[i]
            if nbd[i] >= 2:
                tu = u[i] - x[i]
            xlower = nbd[i] <= 2 and tl <= 0.0
            xupper = nbd[i] >= 2 and tu <= 0.0
            iwhere[i] = 0
            if xlower:
                if neggi <= 0.0:
                    iwhere[i] = 1
            elif xupper:
                if neggi >= 0.0:
                    iwhere[i] = 2
            else:
                if abs(neggi) <= 0.0:
                    iwhere[i] = -3
        pointr = head
        if iwhere[i] != 0 and iwhere[i] != -1:
            d[i] = 0.0
        else:
            d[i] = neggi
            f1 = _fma(-neggi, neggi, f1)
            # calculate p := p - W'e_i* (g_i)
            for j in range(1, col + 1):
                wa[p0 + j - 1] = _fma(wy[i + (pointr - 1) * n], neggi, wa[p0 + j - 1])
                wa[p0 + col + j - 1] = _fma(ws[i + (pointr - 1) * n], neggi, wa[p0 + col + j - 1])
                pointr = pointr % m + 1
            if nbd[i] <= 2 and nbd[i] != 0 and neggi < 0.0:
                # x(i) + d(i) is bounded; compute t(i)
                nbreak += 1
                iorder[nbreak] = i
                t[nbreak] = tl / (-neggi)
                if nbreak == 1 or t[nbreak] < bkmin:
                    bkmin = t[nbreak]
                    ibkmin = nbreak
            elif nbd[i] >= 2 and neggi > 0.0:
                nbreak += 1
                iorder[nbreak] = i
                t[nbreak] = tu / neggi
                if nbreak == 1 or t[nbreak] < bkmin:
                    bkmin = t[nbreak]
                    ibkmin = nbreak
            else:
                # x(i) + d(i) is not bounded
                nfree -= 1
                iorder[nfree] = i
                if abs(neggi) > 0.0:
                    bnded = False
    # the indices of the nonzero components of d are now in iorder(1..nbreak) and iorder(nfree..n);
    # the smallest of the nbreak breakpoints is t(ibkmin) = bkmin
    if theta != 1.0:
        _dscal(col, theta, wa, p0 + col)
    # initialize GCP xcp = x
    _dcopy(n, x, 1, xcp, 1)
    if nbreak == 0 and nfree == n + 1:
        # d is a zero vector, return with the initial xcp as GCP
        return 0, nint
    # initialize c = W'(xcp - x) = 0
    for j in range(1, col2 + 1):
        wa[c0 + j - 1] = 0.0
    # initialize derivative f2
    f2 = -theta * f1
    f2_org = f2
    if col > 0:
        info = _bmv(m, sy, wt, col, wa, p0, wa, v0)
        if info != 0:
            return info, nint
        f2 -= _ddot(col2, wa, v0, wa, p0)
    dtm = _div(-f1, f2)
    tsum = 0.0
    nint = 1
    go_all_fixed = False  # goto L999 (skip the move of the free variables)
    if nbreak > 0:
        nleft = nbreak
        iter_ = 1
        tj = 0.0
        while True:  # L777
            # find the next smallest breakpoint; compute dt = t(nleft) - t(nleft + 1)
            tj0 = tj
            if iter_ == 1:
                # we already have the smallest breakpoint, so no heapsort yet
                tj = bkmin
                ibp = iorder[ibkmin]
            else:
                if iter_ == 2:
                    # replace the already used smallest breakpoint with the breakpoint numbered nbreak > nlast
                    if ibkmin != nbreak:
                        t[ibkmin] = t[nbreak]
                        iorder[ibkmin] = iorder[nbreak]
                # update heap structure of breakpoints (if iter = 2, initialize heap)
                _hpsolb(nleft, t, iorder, iter_ - 2)
                tj = t[nleft]
                ibp = iorder[nleft]
            dt = tj - tj0
            # if a minimizer is within this interval, locate the GCP and return
            if dtm < dt:
                break  # goto L888
            # otherwise fix one variable and reset the corresponding component of d to zero
            tsum += dt
            nleft -= 1
            iter_ += 1
            dibp = d[ibp]
            d[ibp] = 0.0
            if dibp > 0.0:
                zibp = u[ibp] - x[ibp]
                xcp[ibp] = u[ibp]
                iwhere[ibp] = 2
            else:
                zibp = l[ibp] - x[ibp]
                xcp[ibp] = l[ibp]
                iwhere[ibp] = 1
            if nleft == 0 and nbreak == n:
                # all n variables are fixed, return with xcp as GCP
                dtm = dt
                go_all_fixed = True
                break
            # update the derivative information
            nint += 1
            dibp2 = dibp * dibp
            # update f1 and f2; temporarily set f1 and f2 for col = 0
            f1 += _fma(-(theta * dibp), zibp, _fma(dt, f2, dibp2))
            f2 = _fma(-theta, dibp2, f2)
            if col > 0:
                # update c = c + dt*p
                _daxpy(col2, dt, wa, p0, wa, c0)
                # choose wbp, the row of W corresponding to the breakpoint encountered
                pointr = head
                for j in range(1, col + 1):
                    wa[wbp0 + j - 1] = wy[ibp + (pointr - 1) * n]
                    wa[wbp0 + col + j - 1] = theta * ws[ibp + (pointr - 1) * n]
                    pointr = pointr % m + 1
                # compute (wbp)Mc, (wbp)Mp, and (wbp)M(wbp)'
                info = _bmv(m, sy, wt, col, wa, wbp0, wa, v0)
                if info != 0:
                    return info, nint
                wmc = _ddot(col2, wa, c0, wa, v0)
                wmp = _ddot(col2, wa, p0, wa, v0)
                wmw = _ddot(col2, wa, wbp0, wa, v0)
                # update p = p - dibp*wbp
                _daxpy(col2, -dibp, wa, wbp0, wa, p0)
                # complete updating f1 and f2 while col > 0
                f1 = _fma(dibp, wmc, f1)
                f2 += _fma(2.0 * dibp, wmp, -(dibp2 * wmw))
            d1 = epsmch * f2_org
            if f2 < d1:
                f2 = d1
            if nleft > 0:
                dtm = _div(-f1, f2)
                continue  # repeat the loop for unsearched intervals
            elif bnded:
                f1 = 0.0
                f2 = 0.0
                dtm = 0.0
            else:
                dtm = _div(-f1, f2)
            break
    if not go_all_fixed:
        # L888
        if dtm <= 0.0:
            dtm = 0.0
        tsum += dtm
        # move free variables (the ones without breakpoints) and the variables whose breakpoints haven't been reached
        _daxpy(n, tsum, d, 1, xcp, 1)
    # L999: update c = c + dtm*p = W'(x^c - x), used in computing r = Z'(B(x^c - x) + g)
    if col > 0:
        _daxpy(col2, dtm, wa, p0, wa, c0)
    return 0, nint


def _cmprlb(n, m, x, g, ws, wy, sy, wt, z, r, wa, indx, theta, col, head, nfree, cnstnd):
    """r = -Z'B(xcp - xk) - Z'g (using wa(2m+1) = W'(xcp - x) from cauchy).  Returns info."""
    if (not cnstnd) and col > 0:
        for i in range(1, n + 1):
            r[i] = -g[i]
        return 0
    n_f = nfree
    for i in range(1, n_f + 1):
        k = indx[i]
        r[i] = _fma(-theta, z[k] - x[k], -g[k])
    info = _bmv(m, sy, wt, col, wa, 2 * m + 1, wa, 1)
    if info != 0:
        return -8
    pointr = head
    for j in range(1, col + 1):
        a1 = wa[j]
        a2 = theta * wa[col + j]
        for i in range(1, n_f + 1):
            k = indx[i]
            r[i] += _fma(wy[k + (pointr - 1) * n], a1, ws[k + (pointr - 1) * n] * a2)
        pointr = pointr % m + 1
    return 0


def _errclb(n, m, factr, l, u, nbd):
    """Check the validity of the input data.  Returns (task or None, info, k) with the last error found."""
    task = None
    info = 0
    k = 0
    if n <= 0:
        task = "ERROR: N .LE. 0"
    if m <= 0:
        task = "ERROR: M .LE. 0"
    if factr < 0.0:
        task = "ERROR: FACTR .LT. 0"
    for i in range(1, n + 1):
        if nbd[i] < 0 or nbd[i] > 3:
            task = "ERROR: INVALID NBD"
            info = -6
            k = i
        if nbd[i] == 2:
            if l[i] > u[i]:
                task = "ERROR: NO FEASIBLE SOLUTION"
                info = -7
                k = i
    return task, info, k


def _formk(n, nsub, ind, nenter, ileave, indx2, iupdat, updatd, wn, wn1, m, ws, wy, sy, theta, col, head):
    """LEL^T factorization of the indefinite matrix K.  Returns info (0, -1 or -2)."""
    ld = 2 * m  # leading dimension of wn and wn1 (2m x 2m)

    def w1(i, j):
        return i + (j - 1) * ld

    # form the lower triangular part of WN1 = [Y'ZZ'Y  L_a'+R_z'; L_a+R_z  S'AA'S]
    if updatd:
        if iupdat > m:
            # shift old part of WN1
            for jy in range(1, m):
                js = m + jy
                i2 = m - jy
                _dcopy(i2, wn1, w1(jy + 1, jy + 1), wn1, w1(jy, jy))
                _dcopy(i2, wn1, w1(js + 1, js + 1), wn1, w1(js, js))
                _dcopy(m - 1, wn1, w1(m + 2, jy + 1), wn1, w1(m + 1, jy))
        # put new rows in blocks (1,1), (2,1) and (2,2)
        pbegin = 1
        pend = nsub
        dbegin = nsub + 1
        dend = n
        iy = col
        is_ = m + col
        ipntr = head + col - 1
        if ipntr > m:
            ipntr -= m
        jpntr = head
        for jy in range(1, col + 1):
            js = m + jy
            temp1 = 0.0
            temp2 = 0.0
            temp3 = 0.0
            # compute element jy of row 'col' of Y'ZZ'Y
            for k in range(pbegin, pend + 1):
                k1 = ind[k]
                temp1 = _fma(wy[k1 + (ipntr - 1) * n], wy[k1 + (jpntr - 1) * n], temp1)
            # compute elements jy of row 'col' of L_a and S'AA'S
            for k in range(dbegin, dend + 1):
                k1 = ind[k]
                temp2 = _fma(ws[k1 + (ipntr - 1) * n], ws[k1 + (jpntr - 1) * n], temp2)
                temp3 = _fma(ws[k1 + (ipntr - 1) * n], wy[k1 + (jpntr - 1) * n], temp3)
            wn1[w1(iy, jy)] = temp1
            wn1[w1(is_, js)] = temp2
            wn1[w1(is_, jy)] = temp3
            jpntr = jpntr % m + 1
        # put new column in block (2,1)
        jy = col
        jpntr = head + col - 1
        if jpntr > m:
            jpntr -= m
        ipntr = head
        for i in range(1, col + 1):
            is_ = m + i
            temp3 = 0.0
            # compute element i of column 'col' of R_z
            for k in range(pbegin, pend + 1):
                k1 = ind[k]
                temp3 = _fma(ws[k1 + (ipntr - 1) * n], wy[k1 + (jpntr - 1) * n], temp3)
            ipntr = ipntr % m + 1
            wn1[w1(is_, jy)] = temp3
        upcl = col - 1
    else:
        upcl = col
    # modify the old parts in blocks (1,1) and (2,2) due to changes in the set of free variables
    ipntr = head
    for iy in range(1, upcl + 1):
        is_ = m + iy
        jpntr = head
        for jy in range(1, iy + 1):
            js = m + jy
            temp1 = 0.0
            temp2 = 0.0
            temp3 = 0.0
            temp4 = 0.0
            for k in range(1, nenter + 1):
                k1 = indx2[k]
                temp1 = _fma(wy[k1 + (ipntr - 1) * n], wy[k1 + (jpntr - 1) * n], temp1)
                temp2 = _fma(ws[k1 + (ipntr - 1) * n], ws[k1 + (jpntr - 1) * n], temp2)
            for k in range(ileave, n + 1):
                k1 = indx2[k]
                temp3 = _fma(wy[k1 + (ipntr - 1) * n], wy[k1 + (jpntr - 1) * n], temp3)
                temp4 = _fma(ws[k1 + (ipntr - 1) * n], ws[k1 + (jpntr - 1) * n], temp4)
            wn1[w1(iy, jy)] = wn1[w1(iy, jy)] + temp1 - temp3
            wn1[w1(is_, js)] = wn1[w1(is_, js)] - temp2 + temp4
            jpntr = jpntr % m + 1
        ipntr = ipntr % m + 1
    # modify the old parts in block (2,1)
    ipntr = head
    for is_ in range(m + 1, m + upcl + 1):
        jpntr = head
        for jy in range(1, upcl + 1):
            temp1 = 0.0
            temp3 = 0.0
            for k in range(1, nenter + 1):
                k1 = indx2[k]
                temp1 = _fma(ws[k1 + (ipntr - 1) * n], wy[k1 + (jpntr - 1) * n], temp1)
            for k in range(ileave, n + 1):
                k1 = indx2[k]
                temp3 = _fma(ws[k1 + (ipntr - 1) * n], wy[k1 + (jpntr - 1) * n], temp3)
            if is_ <= jy + m:
                wn1[w1(is_, jy)] += temp1 - temp3
            else:
                wn1[w1(is_, jy)] += -temp1 + temp3
            jpntr = jpntr % m + 1
        ipntr = ipntr % m + 1
    # form the upper triangle of WN = [D+Y'ZZ'Y/theta  -L_a'+R_z'; -L_a+R_z  S'AA'S*theta]
    m2 = m << 1
    for iy in range(1, col + 1):
        is_ = col + iy
        is1 = m + iy
        for jy in range(1, iy + 1):
            js = col + jy
            js1 = m + jy
            wn[w1(jy, iy)] = wn1[w1(iy, jy)] / theta
            wn[w1(js, is_)] = wn1[w1(is1, js1)] * theta
        for jy in range(1, iy):
            wn[w1(jy, is_)] = -wn1[w1(is1, jy)]
        for jy in range(iy, col + 1):
            wn[w1(jy, is_)] = wn1[w1(is1, jy)]
        wn[w1(iy, iy)] += sy[iy + (iy - 1) * m]
    # form the upper triangle of WN = [LL'  L^-1(-L_a'+R_z'); (-L_a+R_z)L'^-1  S'AA'S*theta]:
    # first Cholesky factor the (1,1) block of wn to get LL' with L' stored in the upper triangle of wn
    info = _dpofa(wn, 1, m2, col)
    if info != 0:
        return -1
    # then form L^-1(-L_a'+R_z') in the (1,2) block
    col2 = col << 1
    for js in range(col + 1, col2 + 1):
        _dtrsl(wn, 1, m2, col, wn, w1(1, js), 11)
    # form S'AA'S*theta + (L^-1(-L_a'+R_z'))'L^-1(-L_a'+R_z') in the upper triangle of the (2,2) block of wn
    for is_ in range(col + 1, col2 + 1):
        for js in range(is_, col2 + 1):
            wn[w1(is_, js)] += _ddot(col, wn, w1(1, is_), wn, w1(1, js))
    # Cholesky factorization of the (2,2) block of wn
    info = _dpofa(wn, w1(col + 1, col + 1), m2, col)
    if info != 0:
        return -2
    return 0


def _formt(m, wt, sy, ss, col, theta):
    """Upper half of T = theta*SS + L*D^(-1)*L' in wt, then its Cholesky factor.  Returns info (0 or -3)."""
    for j in range(1, col + 1):
        wt[1 + (j - 1) * m] = theta * ss[1 + (j - 1) * m]
    for i in range(2, col + 1):
        for j in range(i, col + 1):
            k1 = _min(i, j) - 1
            ddum = 0.0
            for k in range(1, k1 + 1):
                ddum += sy[i + (k - 1) * m] * sy[j + (k - 1) * m] / sy[k + (k - 1) * m]
            wt[i + (j - 1) * m] = _fma(theta, ss[i + (j - 1) * m], ddum)
    info = _dpofa(wt, 1, m, col)
    if info != 0:
        return -3
    return 0


def _freev(n, nfree, indx, indx2, iwhere, updatd, cnstnd, iter_):
    """Count the entering and leaving variables when iter > 0 and find the free and active sets at the GCP.
    Returns (nfree, nenter, ileave, wrk)."""
    nenter = 0
    ileave = n + 1
    if iter_ > 0 and cnstnd:
        # count the entering and leaving variables
        for i in range(1, nfree + 1):
            k = indx[i]
            if iwhere[k] > 0:
                ileave -= 1
                indx2[ileave] = k
        for i in range(nfree + 1, n + 1):
            k = indx[i]
            if iwhere[k] <= 0:
                nenter += 1
                indx2[nenter] = k
    wrk = ileave < n + 1 or nenter > 0 or updatd
    # find the index set of free and active variables at the GCP
    nfree = 0
    iact = n + 1
    for i in range(1, n + 1):
        if iwhere[i] <= 0:
            nfree += 1
            indx[nfree] = i
        else:
            iact -= 1
            indx[iact] = i
    return nfree, nenter, ileave, wrk


def _matupd(n, m, ws, wy, sy, ss, d, r, itail, iupdat, col, head, rr, dr, stp, dtd):
    """Update WS and WY and form the middle matrix in B.  Returns (itail, col, head, theta)."""
    # set pointers for matrices WS and WY
    if iupdat <= m:
        col = iupdat
        itail = (head + iupdat - 2) % m + 1
    else:
        itail = itail % m + 1
        head = head % m + 1
    # update matrices WS and WY
    _dcopy(n, d, 1, ws, 1 + (itail - 1) * n)
    _dcopy(n, r, 1, wy, 1 + (itail - 1) * n)
    # set theta = yy/ys
    theta = _div(rr, dr)
    # form the middle matrix in B: update the upper triangle of SS and the lower triangle of SY
    if iupdat > m:
        # move old information
        for j in range(1, col):
            _dcopy(j, ss, 2 + j * m, ss, 1 + (j - 1) * m)
            _dcopy(col - j, sy, (j + 1) + j * m, sy, j + (j - 1) * m)
    # add new information: the last row of SY and the last column of SS
    pointr = head
    for j in range(1, col):
        sy[col + (j - 1) * m] = _ddot(n, d, 1, wy, 1 + (pointr - 1) * n)
        ss[j + (col - 1) * m] = _ddot(n, ws, 1 + (pointr - 1) * n, d, 1)
        pointr = pointr % m + 1
    if stp == 1.0:
        ss[col + (col - 1) * m] = dtd
    else:
        ss[col + (col - 1) * m] = stp * stp * dtd
    sy[col + (col - 1) * m] = dr
    return itail, col, head, theta


def _projgr(n, l, u, nbd, x, g):
    """Infinity norm of the projected gradient (1-based lists)."""
    sbgnrm = 0.0
    for i in range(1, n + 1):
        gi = g[i]
        if nbd[i] != 0:
            if gi < 0.0:
                if nbd[i] >= 2:
                    d1 = x[i] - u[i]
                    if gi < d1:
                        gi = d1
            else:
                if nbd[i] <= 2:
                    d1 = x[i] - l[i]
                    if gi > d1:
                        gi = d1
        d1 = abs(gi)
        if sbgnrm < d1:
            sbgnrm = d1
    return sbgnrm


def _subsm(n, m, nsub, ind, l, u, nbd, x, d, ws, wy, theta, col, head, wv, wn):
    """Subspace minimization along the unconstrained Newton direction.  x is the Cauchy point on entry and the
    subspace minimizer on exit; d is the reduced gradient on entry.  wv = wa[1..2m].  Returns (info, iword)."""
    ns = nsub
    if ns <= 0:
        return 0, -1
    iword = -1  # unchanged on this path (the caller set iword = -1 before)
    # compute wv = W'Zd
    pointr = head
    for i in range(1, col + 1):
        temp1 = 0.0
        temp2 = 0.0
        for j in range(1, ns + 1):
            k = ind[j]
            temp1 = _fma(wy[k + (pointr - 1) * n], d[j], temp1)
            temp2 = _fma(ws[k + (pointr - 1) * n], d[j], temp2)
        wv[i] = temp1
        wv[col + i] = theta * temp2
        pointr = pointr % m + 1
    # compute wv := K^(-1) wv
    m2 = m << 1
    col2 = col << 1
    info = _dtrsl(wn, 1, m2, col2, wv, 1, 11)
    if info != 0:
        return info, iword
    for i in range(1, col + 1):
        wv[i] = -wv[i]
    info = _dtrsl(wn, 1, m2, col2, wv, 1, 1)
    if info != 0:
        return info, iword
    # compute d = (1/theta) d + (1/theta**2) Z'W wv
    pointr = head
    for jy in range(1, col + 1):
        js = col + jy
        for i in range(1, ns + 1):
            k = ind[i]
            d[i] += _fma(ws[k + (pointr - 1) * n], wv[js], wy[k + (pointr - 1) * n] * wv[jy] / theta)
        pointr = pointr % m + 1
    for i in range(1, ns + 1):
        d[i] /= theta
    # backtrack to the feasible region
    alpha = 1.0
    temp1 = alpha
    ibd = 0
    for i in range(1, ns + 1):
        k = ind[i]
        dk = d[i]
        if nbd[k] != 0:
            if dk < 0.0 and nbd[k] <= 2:
                temp2 = l[k] - x[k]
                if temp2 >= 0.0:
                    temp1 = 0.0
                elif dk * alpha < temp2:
                    temp1 = temp2 / dk
            elif dk > 0.0 and nbd[k] >= 2:
                temp2 = u[k] - x[k]
                if temp2 <= 0.0:
                    temp1 = 0.0
                elif dk * alpha > temp2:
                    temp1 = temp2 / dk
            if temp1 < alpha:
                alpha = temp1
                ibd = i
    if alpha < 1.0:
        dk = d[ibd]
        k = ind[ibd]
        if dk > 0.0:
            x[k] = u[k]
            d[ibd] = 0.0
        elif dk < 0.0:
            x[k] = l[k]
            d[ibd] = 0.0
    for i in range(1, ns + 1):
        x[ind[i]] = _fma(alpha, d[i], x[ind[i]])
    iword = 1 if alpha < 1.0 else 0
    return 0, iword


# ---------------------------------------------------------------------------------------------------------------
# Line search (MINPACK-2 dcsrch / dcstep) and the L-BFGS-B wrapper lnsrlb.  Reverse communication is kept.
# ---------------------------------------------------------------------------------------------------------------
class _Dcsrch:
    """Saved (static) variables of dcsrch."""
    __slots__ = ("stage", "brackt", "ginit", "gtest", "gx", "gy", "finit", "fx", "fy", "stx", "sty",
                 "stmin", "stmax", "width", "width1")

    def __init__(self):
        self.stage = 0
        self.brackt = False
        self.ginit = self.gtest = self.gx = self.gy = self.finit = self.fx = self.fy = 0.0
        self.stx = self.sty = self.stmin = self.stmax = self.width = self.width1 = 0.0


def _dcstep(stx, fx, dx, sty, fy, dy, stp, fp, dp, brackt, stpmin, stpmax):
    """Safeguarded step and interval update.  Returns the updated (stx, fx, dx, sty, fy, dy, stp, brackt)."""
    sgnd = dp * _div(dx, abs(dx))
    if fp > fx:
        # first case: a higher function value.  The minimum is bracketed.
        theta = _div((fx - fp) * 3.0, stp - stx) + dx + dp
        s = _max(_max(abs(theta), abs(dx)), abs(dp))
        d1 = _div(theta, s)
        gamm = s * _sqrt(_fma(d1, d1, -(_div(dx, s) * _div(dp, s))))
        if stp < stx:
            gamm = -gamm
        p = gamm - dx + theta
        q = gamm - dx + gamm + dp
        r = _div(p, q)
        stpc = _fma(r, stp - stx, stx)
        stpq = _fma(_div(dx, _div(fx - fp, stp - stx) + dx) / 2.0, stp - stx, stx)
        if abs(stpc - stx) < abs(stpq - stx):
            stpf = stpc
        else:
            stpf = stpc + (stpq - stpc) / 2.0
        brackt = True
    elif sgnd < 0.0:
        # second case: a lower function value and derivatives of opposite sign.  The minimum is bracketed.
        theta = _div((fx - fp) * 3.0, stp - stx) + dx + dp
        s = _max(_max(abs(theta), abs(dx)), abs(dp))
        d1 = _div(theta, s)
        gamm = s * _sqrt(_fma(d1, d1, -(_div(dx, s) * _div(dp, s))))
        if stp > stx:
            gamm = -gamm
        p = gamm - dp + theta
        q = gamm - dp + gamm + dx
        r = _div(p, q)
        stpc = _fma(r, stx - stp, stp)
        stpq = _fma(_div(dp, dp - dx), stx - stp, stp)
        if abs(stpc - stp) > abs(stpq - stp):
            stpf = stpc
        else:
            stpf = stpq
        brackt = True
    elif abs(dp) < abs(dx):
        # third case: a lower function value, derivatives of the same sign, and the magnitude of the
        # derivative decreases
        theta = _div((fx - fp) * 3.0, stp - stx) + dx + dp
        s = _max(_max(abs(theta), abs(dx)), abs(dp))
        d1 = _div(theta, s)
        d1 = _fma(d1, d1, -(_div(dx, s) * _div(dp, s)))
        gamm = 0.0 if d1 < 0 else s * math.sqrt(d1)
        if stp > stx:
            gamm = -gamm
        p = gamm - dp + theta
        q = gamm + (dx - dp) + gamm
        r = _div(p, q)
        if r < 0.0 and gamm != 0.0:
            stpc = _fma(r, stx - stp, stp)
        elif stp > stx:
            stpc = stpmax
        else:
            stpc = stpmin
        stpq = _fma(_div(dp, dp - dx), stx - stp, stp)
        if brackt:
            # a minimizer has been bracketed: take the cubic step if it is closer to stp than the secant step
            if abs(stpc - stp) < abs(stpq - stp):
                stpf = stpc
            else:
                stpf = stpq
            d1 = _fma(sty - stp, 0.66, stp)
            if stp > stx:
                stpf = _min(d1, stpf)
            else:
                stpf = _max(d1, stpf)
        else:
            # not bracketed: take the cubic step if it is farther from stp than the secant step
            if abs(stpc - stp) > abs(stpq - stp):
                stpf = stpc
            else:
                stpf = stpq
            stpf = _min(stpmax, stpf)
            stpf = _max(stpmin, stpf)
    else:
        # fourth case: a lower function value, derivatives of the same sign, and the magnitude of the
        # derivative does not decrease
        if brackt:
            theta = _div((fp - fy) * 3.0, sty - stp) + dy + dp
            s = _max(_max(abs(theta), abs(dy)), abs(dp))
            d1 = _div(theta, s)
            gamm = s * _sqrt(_fma(d1, d1, -(_div(dy, s) * _div(dp, s))))
            if stp > sty:
                gamm = -gamm
            p = gamm - dp + theta
            q = gamm - dp + gamm + dy
            r = _div(p, q)
            stpc = _fma(r, sty - stp, stp)
            stpf = stpc
        elif stp > stx:
            stpf = stpmax
        else:
            stpf = stpmin
    # update the interval which contains a minimizer
    if fp > fx:
        sty = stp
        fy = fp
        dy = dp
    else:
        if sgnd < 0.0:
            sty = stx
            fy = fx
            dy = dx
        stx = stp
        fx = fp
        dx = dp
    # compute the new step
    stp = stpf
    return stx, fx, dx, sty, fy, dy, stp, brackt


def _dcsrch(ds, f, g, stp, ftol, gtol, xtol, stpmin, stpmax, task):
    """Line search.  Returns (stp, task); f and g are the function value and directional derivative at stp."""
    if task.startswith("START"):
        # check the input arguments for errors
        if stp < stpmin:
            task = "ERROR: STP .LT. STPMIN"
        if stp > stpmax:
            task = "ERROR: STP .GT. STPMAX"
        if g >= 0.0:
            task = "ERROR: INITIAL G .GE. ZERO"
        if ftol < 0.0:
            task = "ERROR: FTOL .LT. ZERO"
        if gtol < 0.0:
            task = "ERROR: GTOL .LT. ZERO"
        if xtol < 0.0:
            task = "ERROR: XTOL .LT. ZERO"
        if stpmin < 0.0:
            task = "ERROR: STPMIN .LT. ZERO"
        if stpmax < stpmin:
            task = "ERROR: STPMAX .LT. STPMIN"
        if task.startswith("ERROR"):
            return stp, task
        # initialize local variables
        ds.brackt = False
        ds.stage = 1
        ds.finit = f
        ds.ginit = g
        ds.gtest = ftol * ds.ginit
        ds.width = stpmax - stpmin
        ds.width1 = ds.width / 0.5
        ds.stx = 0.0
        ds.fx = ds.finit
        ds.gx = ds.ginit
        ds.sty = 0.0
        ds.fy = ds.finit
        ds.gy = ds.ginit
        ds.stmin = 0.0
        ds.stmax = _fma(stp, 4.0, stp)
        return stp, "FG"
    # if psi(stp) <= 0 and f'(stp) >= 0 for some step, then the algorithm enters the second stage
    ftest = _fma(stp, ds.gtest, ds.finit)
    if ds.stage == 1 and f <= ftest and g >= 0.0:
        ds.stage = 2
    # test for warnings
    if ds.brackt and (stp <= ds.stmin or stp >= ds.stmax):
        task = "WARNING: ROUNDING ERRORS PREVENT PROGRESS"
    if ds.brackt and ds.stmax - ds.stmin <= xtol * ds.stmax:
        task = "WARNING: XTOL TEST SATISFIED"
    if stp == stpmax and f <= ftest and g <= ds.gtest:
        task = "WARNING: STP = STPMAX"
    if stp == stpmin and (f > ftest or g >= ds.gtest):
        task = "WARNING: STP = STPMIN"
    # test for convergence
    if f <= ftest and abs(g) <= gtol * (-ds.ginit):
        task = "CONVERGENCE"
    # test for termination
    if task.startswith("WARN") or task.startswith("CONV"):
        return stp, task
    # a modified function is used to predict the step during the first stage if a lower function value has been
    # obtained but the decrease is not sufficient
    if ds.stage == 1 and f <= ds.fx and f > ftest:
        fm = _fma(-stp, ds.gtest, f)
        fxm = _fma(-ds.stx, ds.gtest, ds.fx)
        fym = _fma(-ds.sty, ds.gtest, ds.fy)
        gm = g - ds.gtest
        gxm = ds.gx - ds.gtest
        gym = ds.gy - ds.gtest
        (ds.stx, fxm, gxm, ds.sty, fym, gym, stp, ds.brackt) = _dcstep(
            ds.stx, fxm, gxm, ds.sty, fym, gym, stp, fm, gm, ds.brackt, ds.stmin, ds.stmax)
        ds.fx = _fma(ds.stx, ds.gtest, fxm)
        ds.fy = _fma(ds.sty, ds.gtest, fym)
        ds.gx = gxm + ds.gtest
        ds.gy = gym + ds.gtest
    else:
        (ds.stx, ds.fx, ds.gx, ds.sty, ds.fy, ds.gy, stp, ds.brackt) = _dcstep(
            ds.stx, ds.fx, ds.gx, ds.sty, ds.fy, ds.gy, stp, f, g, ds.brackt, ds.stmin, ds.stmax)
    # decide if a bisection step is needed
    if ds.brackt:
        if abs(ds.sty - ds.stx) >= ds.width1 * 0.66:
            stp = _fma(ds.sty - ds.stx, 0.5, ds.stx)
        ds.width1 = ds.width
        ds.width = abs(ds.sty - ds.stx)
    # set the minimum and maximum steps allowed for stp
    if ds.brackt:
        ds.stmin = _min(ds.stx, ds.sty)
        ds.stmax = _max(ds.stx, ds.sty)
    else:
        ds.stmin = _fma(stp - ds.stx, 1.1, stp)
        ds.stmax = _fma(stp - ds.stx, 4.0, stp)
    # force the step to be within the bounds stpmax and stpmin
    if stp < stpmin:
        stp = stpmin
    if stp > stpmax:
        stp = stpmax
    # if further progress is not possible, let stp be the best point obtained during the search
    if (ds.brackt and (stp <= ds.stmin or stp >= ds.stmax)) or (ds.brackt and ds.stmax - ds.stmin <= xtol * ds.stmax):
        stp = ds.stx
    # obtain another function and derivative
    return stp, "FG"


class _State:
    """Variables that C keeps in statics / through pointers across mainlb <-> lnsrlb calls."""
    pass


def _lnsrlb(S, n, l, u, nbd, x, g, d, r, t, z, iter_, boxed, cnstnd):
    """Line search wrapper.  S carries f, fold, gd, gdold, stp, dnorm, dtd, xstep, stpmx, ifun, iback, nfgv,
    info, task, csave and the dcsrch state ds.  On return S.task is "FG_LNSRCH" (evaluate at x and call again)
    or "NEW_X" (line search finished), and S.info != 0 flags a failed search."""
    stpmin = 0.0
    ftol = 0.001
    gtol = 0.9
    xtol = 0.1
    if not S.task.startswith("FG_LN"):
        S.dtd = _ddot(n, d, 1, d, 1)
        S.dnorm = math.sqrt(S.dtd)
        # determine the maximum step length
        S.stpmx = 1e10
        if cnstnd:
            if iter_ == 0:
                S.stpmx = 1.0
            else:
                for i in range(1, n + 1):
                    a1 = d[i]
                    if nbd[i] != 0:
                        if a1 < 0.0 and nbd[i] <= 2:
                            a2 = l[i] - x[i]
                            if a2 >= 0.0:
                                S.stpmx = 0.0
                            elif a1 * S.stpmx < a2:
                                S.stpmx = a2 / a1
                        elif a1 > 0.0 and nbd[i] >= 2:
                            a2 = u[i] - x[i]
                            if a2 <= 0.0:
                                S.stpmx = 0.0
                            elif a1 * S.stpmx > a2:
                                S.stpmx = a2 / a1
        if iter_ == 0 and not boxed:
            d1 = _div(1.0, S.dnorm)
            S.stp = _min(d1, S.stpmx)
        else:
            S.stp = 1.0
        _dcopy(n, x, 1, t, 1)
        _dcopy(n, g, 1, r, 1)
        S.fold = S.f
        S.ifun = 0
        S.iback = 0
        S.csave = "START"
    # L556
    S.gd = _ddot(n, g, 1, d, 1)
    if S.ifun == 0:
        S.gdold = S.gd
        if S.gd >= 0.0:
            # the directional derivative >= 0.  Line search is impossible.
            S.info = -4
            return
    S.stp, S.csave = _dcsrch(S.ds, S.f, S.gd, S.stp, ftol, gtol, xtol, stpmin, S.stpmx, S.csave)
    S.xstep = S.stp * S.dnorm
    if not S.csave.startswith("CONV") and not S.csave.startswith("WARN"):
        S.task = "FG_LNSRCH"
        S.ifun += 1
        S.nfgv += 1
        S.iback = S.ifun - 1
        if S.stp == 1.0:
            _dcopy(n, z, 1, x, 1)
        else:
            for i in range(1, n + 1):
                x[i] = _fma(S.stp, d[i], t[i])
    else:
        S.task = "NEW_X"


def _mainlb(n, m, x, l, u, nbd, factr, pgtol, evalfg, newx):
    """Bound-constrained L-BFGS-B driver loop (C mainlb, with the callbacks in place of reverse communication).

    evalfg(x) -> (f, g) evaluates the objective and gradient at the 1-based list x (g is a 1-based list);
    newx() -> True stops the iteration (the driver's maxit test), the task is then "NEW_X".
    Returns (task, f, nfgv); x holds the final iterate."""
    nm = n * m
    ws = [0.0] * (nm + 1)
    wy = [0.0] * (nm + 1)
    sy = [0.0] * (m * m + 1)
    ss = [0.0] * (m * m + 1)
    wt = [0.0] * (m * m + 1)
    wn = [0.0] * (4 * m * m + 1)
    snd = [0.0] * (4 * m * m + 1)
    z = [0.0] * (n + 1)
    r = [0.0] * (n + 1)
    d = [0.0] * (n + 1)
    t = [0.0] * (n + 1)
    wa = [0.0] * (8 * m + 1)
    indx = [0] * (n + 1)
    iwhere = [0] * (n + 1)
    indx2 = [0] * (n + 1)
    g = [0.0] * (n + 1)
    # offsets of these arrays inside R's one work block (setulb's partition of wa), for the vecLib ddot
    ws, wy, sy, ss, wt, wn, snd, z, r, d, t, wa = (_RArr(a) for a in (ws, wy, sy, ss, wt, wn, snd, z, r, d, t, wa))
    off = 0
    for a, ln in ((ws, nm), (wy, nm), (sy, m * m), (ss, m * m), (wt, m * m), (wn, 4 * m * m), (snd, 4 * m * m),
                  (z, n), (r, n), (d, n), (t, n), (wa, 8 * m)):
        a.roff = off
        off += ln

    S = _State()
    S.ds = _Dcsrch()
    S.f = 0.0
    S.fold = 0.0
    S.gd = 0.0
    S.gdold = 0.0
    S.stp = 0.0
    S.dnorm = 0.0
    S.dtd = 0.0
    S.xstep = 0.0
    S.stpmx = 0.0
    S.ifun = 0
    S.iback = 0
    S.nfgv = 0
    S.info = 0
    S.task = "START"
    S.csave = ""

    epsmch = _EPS
    # initialize counters and scalars when task = 'START'
    col = 0
    head = 1
    theta = 1.0
    iupdat = 0
    updatd = False
    itail = 0
    nact = 0
    ileave = 0
    nenter = 0
    iter_ = 0
    nint = 0
    nintol = 0
    nskip = 0
    nfree = n
    tol = factr * epsmch
    info = 0
    iword = 0

    # check the input arguments for errors
    errtask, info, _k = _errclb(n, m, factr, l, u, nbd)
    if errtask is not None:
        return errtask, None, 0

    prjctd, cnstnd, boxed = _active(n, l, u, nbd, x, iwhere)

    # compute f0 and g0 (task 'FG_START')
    S.f, gnew = evalfg(x)
    for i in range(1, n + 1):
        g[i] = gnew[i]
    S.nfgv = 1
    # compute the infinity norm of the (-) projected gradient
    sbgnrm = _projgr(n, l, u, nbd, x, g)
    if sbgnrm <= pgtol:
        return "CONVERGENCE: NORM OF PROJECTED GRADIENT <= PGTOL", S.f, S.nfgv

    wrk = False
    while True:  # L222, the beginning of the loop
        iword = -1
        skip_gcp = (not cnstnd) and col > 0
        restart = False
        if skip_gcp:
            # skip the search for GCP
            _dcopy(n, x, 1, z, 1)
            wrk = updatd
            nint = 0
        else:
            # compute the Generalized Cauchy Point (GCP)
            info, nint = _cauchy(n, x, l, u, nbd, g, indx2, iwhere, t, d, z, m, wy, ws, sy, wt, theta, col,
                                 head, wa, nint, sbgnrm, epsmch)
            if info != 0:
                # singular triangular system detected; refresh the lbfgs memory and restart the iteration
                info = 0
                col = 0
                head = 1
                theta = 1.0
                iupdat = 0
                updatd = False
                continue
            nintol += nint
            # count the entering and leaving variables for iter > 0; find the index set of free and active
            # variables at the GCP
            nfree, nenter, ileave, wrk = _freev(n, nfree, indx, indx2, iwhere, updatd, cnstnd, iter_)
            nact = n - nfree
        # L333: if there are no free variables or B = theta*I, then skip the subspace minimization
        if not (nfree == 0 or col == 0):
            # subspace minimization: form the LEL^T factorization of the indefinite matrix K
            if wrk:
                info = _formk(n, nfree, indx, nenter, ileave, indx2, iupdat, updatd, wn, snd, m, ws, wy, sy,
                              theta, col, head)
            if info != 0:
                # nonpositive definiteness in Cholesky factorization; refresh the lbfgs memory and restart
                info = 0
                col = 0
                head = 1
                theta = 1.0
                iupdat = 0
                updatd = False
                continue
            # compute r = -Z'B(xcp - xk) - Z'g (using wa(2m+1) = W'(xcp - x) from cauchy)
            info = _cmprlb(n, m, x, g, ws, wy, sy, wt, z, r, wa, indx, theta, col, head, nfree, cnstnd)
            if info == 0:
                # call the direct method
                info, iword = _subsm(n, m, nfree, indx, l, u, nbd, z, r, ws, wy, theta, col, head, wa, wn)
            if info != 0:
                # singular triangular system detected; refresh the lbfgs memory and restart the iteration
                info = 0
                col = 0
                head = 1
                theta = 1.0
                iupdat = 0
                updatd = False
                continue
        # L555: line search and optimality tests; generate the search direction d := z - x
        for i in range(1, n + 1):
            d[i] = z[i] - x[i]
        S.task = "START"  # not 'FG_LN': lnsrlb initialises the search on its first call
        while True:  # L666
            S.info = info
            _lnsrlb(S, n, l, u, nbd, x, g, d, r, t, z, iter_, boxed, cnstnd)
            info = S.info
            if info != 0 or S.iback >= 20:
                # restore the previous iterate
                _dcopy(n, t, 1, x, 1)
                _dcopy(n, r, 1, g, 1)
                S.f = S.fold
                if col == 0:
                    # abnormal termination
                    if info == 0:
                        info = -9
                        # restore the actual number of f and g evaluations etc.
                        S.nfgv -= 1
                        S.ifun -= 1
                        S.iback -= 1
                    return "ERROR: ABNORMAL_TERMINATION_IN_LNSRCH", S.f, S.nfgv
                else:
                    # refresh the lbfgs memory and restart the iteration
                    if info == 0:
                        S.nfgv -= 1
                    info = 0
                    col = 0
                    head = 1
                    theta = 1.0
                    iupdat = 0
                    updatd = False
                    S.task = "RESTART_FROM_LNSRCH"
                    restart = True
                    break
            elif S.task.startswith("FG_LN"):
                # return to the driver for calculating f and g; reenter at 666
                S.f, gnew = evalfg(x)
                for i in range(1, n + 1):
                    g[i] = gnew[i]
                continue
            else:
                # calculate the quantities related to the new X
                iter_ += 1
                # compute the infinity norm of the projected (-)gradient
                sbgnrm = _projgr(n, l, u, nbd, x, g)
                break
        if restart:
            continue
        # return to the driver with task 'NEW_X'; it counts iterations and may stop (maxit)
        if newx():
            return "NEW_X", S.f, S.nfgv
        # L777: test for termination
        if sbgnrm <= pgtol:
            return "CONVERGENCE: NORM OF PROJECTED GRADIENT <= PGTOL", S.f, S.nfgv
        d1 = _max(abs(S.fold), abs(S.f))
        ddum = _max(d1, 1.0)
        if S.fold - S.f <= tol * ddum:
            # (C also sets info = -5 here when iback >= 10; it has no effect on the result)
            return "CONVERGENCE: REL_REDUCTION_OF_F <= FACTR*EPSMCH", S.f, S.nfgv
        # compute d = newx - oldx, r = newg - oldg, rr = y'y and dr = y's
        for i in range(1, n + 1):
            r[i] = g[i] - r[i]
        rr = _ddot(n, r, 1, r, 1)
        if S.stp == 1.0:
            dr = S.gd - S.gdold
            ddum = -S.gdold
        else:
            dr = (S.gd - S.gdold) * S.stp
            _dscal(n, S.stp, d, 1)
            ddum = -S.gdold * S.stp
        if dr <= epsmch * ddum:
            # skip the L-BFGS update
            nskip += 1
            updatd = False
            continue  # L888 -> L222
        # update the L-BFGS matrix
        updatd = True
        iupdat += 1
        # update matrices WS and WY and form the middle matrix in B
        itail, col, head, theta = _matupd(n, m, ws, wy, sy, ss, d, r, itail, iupdat, col, head, rr, dr, S.stp,
                                          S.dtd)
        # form the upper half of the pds T = theta*SS + L*D^(-1)*L'; store T in the upper triangle of wt;
        # Cholesky factorize T to J*J' with J' stored in the upper triangle of wt
        info = _formt(m, wt, sy, ss, col, theta)
        if info != 0:
            # nonpositive definiteness in Cholesky factorization in formt(); refresh the lbfgs memory
            info = 0
            col = 0
            head = 1
            theta = 1.0
            iupdat = 0
            updatd = False
            continue


# ---------------------------------------------------------------------------------------------------------------
# optim() driver: fminfn / fmingr / lbfgsb() and the R-level defaults
# ---------------------------------------------------------------------------------------------------------------
class Counts(tuple):
    """(function, gradient) evaluation counts; also indexable as counts["function"] / counts["gradient"]."""
    __slots__ = ()

    def __new__(cls, fn, gr):
        return super().__new__(cls, (int(fn), int(gr)))

    def __getitem__(self, k):
        if k == "function":
            return tuple.__getitem__(self, 0)
        if k == "gradient":
            return tuple.__getitem__(self, 1)
        return tuple.__getitem__(self, k)

    function = property(lambda self: tuple.__getitem__(self, 0))
    gradient = property(lambda self: tuple.__getitem__(self, 1))


_DEFAULTS = {"trace": 0, "fnscale": 1.0, "parscale": None, "ndeps": None, "maxit": 100, "REPORT": 10,
             "lmm": 5, "factr": 1e7, "pgtol": 0.0}
_IGNORED = {"abstol", "reltol", "alpha", "beta", "gamma", "warn.1d.NelderMead", "type", "tmax", "temp"}


def optim_lbfgsb(fn, par, lower=-np.inf, upper=np.inf, gr=None, control=None, blas="reference"):
    """R's optim(par, fn, gr, method = "L-BFGS-B", lower, upper, control).

    blas: the BLAS R is linked to, which decides how lbfgsb's dot products round: "reference" (R's own libRblas,
    the default build) or "veclib" (Apple's Accelerate, as in an R on macOS switched to vecLib; needs macOS).

    fn(par) takes a float ndarray and returns a scalar (or length-1 array); gr(par), if given, returns the
    gradient (length npar).  control keys: factr (1e7), pgtol (0), lmm (5), maxit (100), ndeps (1e-3 each),
    parscale (1), fnscale (1), REPORT (10), trace (accepted, ignored).
    Returns {"par", "value", "counts", "convergence", "message"} as R's optim does; counts is
    (function, gradient) with R's names.  convergence: 0 converged, 1 maxit reached, 51 warning, 52 error.
    Raises ValueError where R stops (e.g. "L-BFGS-B needs finite values of 'fn'")."""
    par0 = np.array(par, dtype=float).ravel()
    npar = par0.size
    con = dict(_DEFAULTS)
    con["parscale"] = np.ones(npar)
    con["ndeps"] = np.full(npar, 1e-3)
    if control:
        unknown = [k for k in control if k not in con and k not in _IGNORED]
        if unknown:
            warnings.warn("unknown names in control: " + ", ".join(unknown), MetaforWarning)
        for k, v in control.items():
            if k in con:
                con[k] = v
    parscale = np.array(con["parscale"], dtype=float).ravel()
    if parscale.size != npar:
        raise ValueError("'parscale' is of the wrong length")
    fnscale = float(con["fnscale"])
    maxit = int(con["maxit"])
    lmm = int(con["lmm"])
    factr = float(con["factr"])
    pgtol = float(con["pgtol"])
    nREPORT = int(con["REPORT"])
    lower_ = np.resize(np.array(lower, dtype=float).ravel(), npar) if npar > 0 else np.zeros(0)
    upper_ = np.resize(np.array(upper, dtype=float).ravel(), npar) if npar > 0 else np.zeros(0)
    ndeps = None
    if gr is None:
        ndeps = np.array(con["ndeps"], dtype=float).ravel()
        if ndeps.size != npar:
            raise ValueError("'ndeps' is of the wrong length")

    def _scalar(s):
        a = np.asarray(s, dtype=float).ravel()
        if a.size != 1:
            raise ValueError("objective function in optim evaluates to length %d not 1" % a.size)
        return float(a[0])

    def fminfn(p):
        """p: 1-based list of scaled parameters."""
        xx = np.empty(npar)
        for i in range(npar):
            if not math.isfinite(p[i + 1]):
                raise ValueError("non-finite value supplied by optim")
            xx[i] = p[i + 1] * parscale[i]
        return _scalar(fn(xx)) / fnscale

    # scaled bounds (as in C optim): lower/upper divided by parscale; nbd from finiteness
    lo = [0.0] * (npar + 1)
    up = [0.0] * (npar + 1)
    nbd = [0] * (npar + 1)
    for i in range(npar):
        lo[i + 1] = lower_[i] / parscale[i]
        up[i + 1] = upper_[i] / parscale[i]
        if not math.isfinite(lo[i + 1]):
            nbd[i + 1] = 0 if not math.isfinite(up[i + 1]) else 3
        else:
            nbd[i + 1] = 1 if not math.isfinite(up[i + 1]) else 2

    def fmingr(p):
        """Gradient at scaled 1-based p, as the 1-based list df."""
        df = [0.0] * (npar + 1)
        if gr is not None:  # analytical derivatives
            xx = np.empty(npar)
            for i in range(npar):
                if not math.isfinite(p[i + 1]):
                    raise ValueError("non-finite value supplied by optim")
                xx[i] = p[i + 1] * parscale[i]
            s = np.asarray(gr(xx), dtype=float).ravel()
            if s.size != npar:
                raise ValueError("gradient in optim evaluated to length %d not %d" % (s.size, npar))
            for i in range(npar):
                df[i + 1] = s[i] * parscale[i] / fnscale
        else:  # numerical derivatives (usebounds = 1: bounded central difference)
            xx = np.array([p[i + 1] * parscale[i] for i in range(npar)])
            for i in range(npar):
                pi = p[i + 1]
                eps = float(ndeps[i])
                epsused = eps
                tmp = pi + eps
                if tmp > up[i + 1]:
                    tmp = up[i + 1]
                    epsused = tmp - pi
                xx[i] = tmp * parscale[i]
                val1 = _scalar(fn(xx.copy())) / fnscale
                tmp = pi - eps
                if tmp < lo[i + 1]:
                    tmp = lo[i + 1]
                    eps = pi - tmp
                xx[i] = tmp * parscale[i]
                val2 = _scalar(fn(xx.copy())) / fnscale
                df[i + 1] = _div(val1 - val2, epsused + eps)
                if not math.isfinite(df[i + 1]):
                    raise ValueError("non-finite finite-difference value [%d]" % (i + 1))
                xx[i] = pi * parscale[i]
        return df

    x = [0.0] + [float(par0[i] / parscale[i]) for i in range(npar)]
    if npar == 0:  # not handled in setulb
        val = fminfn(x)
        return {"par": par0.copy(), "value": val * fnscale, "counts": Counts(1, 0), "convergence": 0,
                "message": "NOTHING TO DO"}
    if nREPORT <= 0:
        raise ValueError('REPORT must be > 0 (method = "L-BFGS-B")')

    state = {"iter": 0, "fail": 0}

    def evalfg(xl):
        f = fminfn(xl)
        if not math.isfinite(f):
            raise ValueError("L-BFGS-B needs finite values of 'fn'")
        return f, fmingr(xl)

    def newx():
        state["iter"] += 1
        if state["iter"] > maxit:
            state["fail"] = 1
            return True
        return False

    if blas not in ("reference", "veclib"):
        raise ValueError("blas must be 'reference' or 'veclib'")
    if blas == "veclib" and not veclib_available():
        raise RuntimeError("Apple's vecLib BLAS is not available on this system")
    saved = _BLAS_MODE[0]
    _BLAS_MODE[0] = blas
    try:
        task, f, nfgv = _mainlb(npar, lmm, x, lo, up, nbd, factr, pgtol, evalfg, newx)
    finally:
        _BLAS_MODE[0] = saved
    fail = state["fail"]
    if fail == 0:
        if task.startswith("CONV"):
            fail = 0
        elif task.startswith("WARN"):
            fail = 51
        else:  # ERROR, or "some other condition that is not supposed to happen"
            fail = 52
    if f is None:
        f = _NAN  # uninitialised in the C driver when errclb fails
    return {"par": np.array([x[i + 1] * parscale[i] for i in range(npar)]), "value": f * fnscale,
            "counts": Counts(nfgv, nfgv), "convergence": fail, "message": task}
