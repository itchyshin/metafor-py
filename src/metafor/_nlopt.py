# SPDX-License-Identifier: LGPL-2.1-or-later
"""Pure-Python translation of NLopt 2.10.1's ``NLOPT_LN_BOBYQA`` as called by ``nloptr::nloptr()`` (nloptr 2.2.1).

Credits and sources
-------------------
* M. J. D. Powell, BOBYQA (2009), Report DAMTP 2009/NA06, University of Cambridge: the algorithm.
* NLopt (S. G. Johnson, https://github.com/stevengj/nlopt, tag v2.10.1; MIT licence): the C version of Powell's Fortran
  (converted by v2c and cleaned up by S. G. Johnson in 2009, with NLopt's stopping rules, the rescaling of 2010 and
  the default initial step).  The subroutines UPDATE, RESCUE, ALTMOV, TRSBOX, PRELIM and BOBYQB below were produced
  from the TEXT of src/algs/bobyqa/bobyqa.c by a statement-for-statement translator (planning/w5/py-nlopt-16dec/c2py.py;
  the module itself holds no compiled code).  The wrapper ``bobyqa`` and the call path of ``nlopt_optimize`` for this algorithm
  (src/api/optimize.c, src/api/options.c: nlopt_set_default_initial_step; src/util/rescale.c; src/util/stop.c: the
  stopping tests) are translated by hand.  The R side, ``nloptr::nloptr`` (Ypma, Johnson, Stamm et al.), was read from the
  installed package: two evaluations of the objective at x0 before NLopt starts and the is.nloptr() checks, status = NLopt's return code.
* Conventions: arrays are numpy float64 vectors holding the C arrays from element 0; the f2c pointer shifts
  (``--a;`` and ``a -= off;`` of each routine's prologue) are an explicit offset on every subscript, as the C reads.
  A pointer argument ``&a[k]`` is the numpy view ``a[k - off:]`` that shares memory, as in C.  Scalars passed by
  pointer are one-element lists.  Gotos are labelled segments (``_Goto``).

Arithmetic: plain IEEE double arithmetic, two roundings for a*b + c.  The bobyqa/bobyqb_/update_ code of the CRAN arm64
nloptr.so holds no fused multiply-add instruction (otool: fmadd, fmsub, fnmadd, fnmsub, fmla, fmls: 0), and a scratch C build
of the same bobyqa.c with clang -O2 -ffp-contract=off reproduced R's traces bit for bit; the port has no BLAS or libm call
other than sqrt.  So the results do not depend on the platform.

Out-of-range subscripts: when the objective is unbounded or returns NaN, the C code can reach kopt = 0 (``kopt = knew`` with
knew = 0) and then reads and writes the element before an array (vlag[0] is the last element of d in the workspace).  Every
array view here starts ``_P`` elements before the C pointer (the translated subscripts carry ``+ _P``) and the workspace has
zero padding, so such an access lands on the neighbouring workspace element as in the compiled code.  Without this, the
twelve unbounded linear test objectives (iterates near 1e77) diverged from R.
"""
import math

import numpy as np

__all__ = ["nlopt_bobyqa", "nloptr_bobyqa", "NLOPT_SUCCESS"]

NLOPT_FAILURE, NLOPT_INVALID_ARGS, NLOPT_OUT_OF_MEMORY = -1, -2, -3
NLOPT_ROUNDOFF_LIMITED, NLOPT_FORCED_STOP = -4, -5
NLOPT_SUCCESS, NLOPT_STOPVAL_REACHED = 1, 2
NLOPT_FTOL_REACHED, NLOPT_XTOL_REACHED, NLOPT_MAXEVAL_REACHED, NLOPT_MAXTIME_REACHED = 3, 4, 5, 6
HUGE_VAL = math.inf
_P = 4096     # padding of every array view (see c2py.py idx): a C subscript below the array start reads the element before it


def _div(a, b):
    """IEEE division (no ZeroDivisionError)."""
    try:
        return a / b
    except ZeroDivisionError:
        a = float(a)
        if a != a or a == 0.0:
            return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, float(b))


def _sqrt(x):
    x = float(x)
    if x < 0.0:
        return math.nan
    return math.sqrt(x)


def _min2(a, b):      # #define MIN2(a,b) ((a) <= (b) ? (a) : (b))
    return a if a <= b else b


def _max2(a, b):      # #define MAX2(a,b) ((a) >= (b) ? (a) : (b))
    return a if a >= b else b


class _Goto(Exception):
    def __init__(self, label):
        self.label = label


class _Skip(Exception):
    def __init__(self, label):
        self.label = label


class _Stop:
    """nlopt_stopping (src/util/nlopt-util.h): the fields the BOBYQA path reads."""

    def __init__(self, n, minf_max=-math.inf, ftol_rel=0.0, ftol_abs=0.0, xtol_rel=0.0, xtol_abs=None, maxeval=0, maxtime=-1.0):
        self.n = n
        self.minf_max = minf_max
        self.ftol_rel = ftol_rel
        self.ftol_abs = ftol_abs
        self.xtol_rel = xtol_rel
        self.xtol_abs = xtol_abs
        self.maxeval = maxeval
        self.maxtime = maxtime
        self.nevals = 0


def nlopt_isinf(x):
    return abs(x) >= HUGE_VAL * 0.99 or math.isinf(x)


def nlopt_stop_forced(s):
    return False


def nlopt_stop_evals(s):
    return s.maxeval > 0 and s.nevals >= s.maxeval


def nlopt_stop_time(s):
    return False          # maxtime <= 0 for every call this port makes


def nlopt_stop_ftol(s, f, oldf):
    # relstop(vold = oldf, vnew = f, reltol = ftol_rel, abstol = ftol_abs)
    vold, vnew, reltol, abstol = oldf, f, s.ftol_rel, s.ftol_abs
    if nlopt_isinf(vold):
        return 0
    return (abs(vnew - vold) < abstol or abs(vnew - vold) < reltol * (abs(vnew) + abs(vold)) * 0.5
            or (reltol > 0 and vnew == vold))


# ---------------------------------------------------------------------------------------------------------------
# generated: UPDATE, RESCUE, ALTMOV, TRSBOX, PRELIM, BOBYQB (translated from bobyqa.c by c2py.py)
# ---------------------------------------------------------------------------------------------------------------
def update_(n, npt, bmat, zmat, ndim, vlag, beta, denom, knew, w):
    zmat_dim1 = npt[0]
    zmat_offset = (1 + zmat_dim1)
    bmat_dim1 = ndim[0]
    bmat_offset = (1 + bmat_dim1)
    one = 1.0
    zero = 0.0
    nptm = ((npt[0] - n[0]) - 1)
    ztest = zero
    i__1 = npt[0]
    k = 1
    while (k <= i__1):
        i__2 = nptm
        j = 1
        while (j <= i__2):
            d__2 = ztest
            d__3 = ((d__1 := zmat[(k + (j * zmat_dim1)) - zmat_offset + _P]), abs(d__1))[-1]
            ztest = _max2(d__2, d__3)
            j = (j + 1)
        k = (k + 1)
    ztest = (ztest * 1e-20)
    i__2 = nptm
    j = 2
    while (j <= i__2):
        if (((d__1 := zmat[(knew[0] + (j * zmat_dim1)) - zmat_offset + _P]), abs(d__1))[-1] > ztest):
            d__1 = zmat[(knew[0] + zmat_dim1) - zmat_offset + _P]
            d__2 = zmat[(knew[0] + (j * zmat_dim1)) - zmat_offset + _P]
            temp = _sqrt(((d__1 * d__1) + (d__2 * d__2)))
            tempa = _div(zmat[(knew[0] + zmat_dim1) - zmat_offset + _P], temp)
            tempb = _div(zmat[(knew[0] + (j * zmat_dim1)) - zmat_offset + _P], temp)
            i__1 = npt[0]
            i__ = 1
            while (i__ <= i__1):
                temp = ((tempa * zmat[(i__ + zmat_dim1) - zmat_offset + _P]) + (tempb * zmat[(i__ + (j * zmat_dim1)) - zmat_offset + _P]))
                zmat[(i__ + (j * zmat_dim1)) - zmat_offset + _P] = ((tempa * zmat[(i__ + (j * zmat_dim1)) - zmat_offset + _P]) - (tempb * zmat[(i__ + zmat_dim1) - zmat_offset + _P]))
                zmat[(i__ + zmat_dim1) - zmat_offset + _P] = temp
                i__ = (i__ + 1)
        zmat[(knew[0] + (j * zmat_dim1)) - zmat_offset + _P] = zero
        j = (j + 1)
    i__2 = npt[0]
    i__ = 1
    while (i__ <= i__2):
        w[i__ - 1 + _P] = (zmat[(knew[0] + zmat_dim1) - zmat_offset + _P] * zmat[(i__ + zmat_dim1) - zmat_offset + _P])
        i__ = (i__ + 1)
    alpha = w[knew[0] - 1 + _P]
    tau = vlag[knew[0] - 1 + _P]
    vlag[knew[0] - 1 + _P] = (vlag[knew[0] - 1 + _P] - one)
    temp = _sqrt(denom[0])
    tempb = _div(zmat[(knew[0] + zmat_dim1) - zmat_offset + _P], temp)
    tempa = _div(tau, temp)
    i__2 = npt[0]
    i__ = 1
    while (i__ <= i__2):
        zmat[(i__ + zmat_dim1) - zmat_offset + _P] = ((tempa * zmat[(i__ + zmat_dim1) - zmat_offset + _P]) - (tempb * vlag[i__ - 1 + _P]))
        i__ = (i__ + 1)
    i__2 = n[0]
    j = 1
    while (j <= i__2):
        jp = (npt[0] + j)
        w[jp - 1 + _P] = bmat[(knew[0] + (j * bmat_dim1)) - bmat_offset + _P]
        tempa = _div(((alpha * vlag[jp - 1 + _P]) - (tau * w[jp - 1 + _P])), denom[0])
        tempb = _div((((-beta[0]) * w[jp - 1 + _P]) - (tau * vlag[jp - 1 + _P])), denom[0])
        i__1 = jp
        i__ = 1
        while (i__ <= i__1):
            bmat[(i__ + (j * bmat_dim1)) - bmat_offset + _P] = ((bmat[(i__ + (j * bmat_dim1)) - bmat_offset + _P] + (tempa * vlag[i__ - 1 + _P])) + (tempb * w[i__ - 1 + _P]))
            if (i__ > npt[0]):
                bmat[(jp + ((i__ - npt[0]) * bmat_dim1)) - bmat_offset + _P] = bmat[(i__ + (j * bmat_dim1)) - bmat_offset + _P]
            i__ = (i__ + 1)
        j = (j + 1)

_rescue__LABELS = {80: 1, 120: 2, 260: 3, 350: 4}
def rescue_(n, npt, xl, xu, stop, calfun, calfun_data, xbase, xpt, fval, xopt, gopt, hq, pq, bmat, zmat, ndim, sl, su, delta, kopt, vlag, ptsaux, ptsid, w):
    beta = [0.0]
    denom = [0.0]
    knew = [0]
    xp = 0.0
    xq = 0.0
    ihp = 0
    _cur = 0
    while True:
        try:
            if _cur <= 0:
                zmat_dim1 = npt[0]
                zmat_offset = (1 + zmat_dim1)
                xpt_dim1 = npt[0]
                xpt_offset = (1 + xpt_dim1)
                bmat_dim1 = ndim[0]
                bmat_offset = (1 + bmat_dim1)
                half = 0.5
                one = 1.0
                zero = 0.0
                np = (n[0] + 1)
                sfrac = _div(half, float(np))
                nptm = (npt[0] - np)
                sumpq = zero
                winc = zero
                i__1 = npt[0]
                k = 1
                while (k <= i__1):
                    distsq = zero
                    i__2 = n[0]
                    j = 1
                    while (j <= i__2):
                        xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] = (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] - xopt[j - 1 + _P])
                        d__1 = xpt[(k + (j * xpt_dim1)) - xpt_offset + _P]
                        distsq = (distsq + (d__1 * d__1))
                        j = (j + 1)
                    sumpq = (sumpq + pq[k - 1 + _P])
                    w[(ndim[0] + k) - 1 + _P] = distsq
                    winc = _max2(winc, distsq)
                    i__2 = nptm
                    j = 1
                    while (j <= i__2):
                        zmat[(k + (j * zmat_dim1)) - zmat_offset + _P] = zero
                        j = (j + 1)
                    k = (k + 1)
                ih = 0
                i__2 = n[0]
                j = 1
                while (j <= i__2):
                    w[j - 1 + _P] = ((half * sumpq) * xopt[j - 1 + _P])
                    i__1 = npt[0]
                    k = 1
                    while (k <= i__1):
                        w[j - 1 + _P] = (w[j - 1 + _P] + (pq[k - 1 + _P] * xpt[(k + (j * xpt_dim1)) - xpt_offset + _P]))
                        k = (k + 1)
                    i__1 = j
                    i__ = 1
                    while (i__ <= i__1):
                        ih = (ih + 1)
                        hq[ih - 1 + _P] = ((hq[ih - 1 + _P] + (w[i__ - 1 + _P] * xopt[j - 1 + _P])) + (w[j - 1 + _P] * xopt[i__ - 1 + _P]))
                        i__ = (i__ + 1)
                    j = (j + 1)
                i__1 = n[0]
                j = 1
                while (j <= i__1):
                    xbase[j - 1 + _P] = (xbase[j - 1 + _P] + xopt[j - 1 + _P])
                    sl[j - 1 + _P] = (sl[j - 1 + _P] - xopt[j - 1 + _P])
                    su[j - 1 + _P] = (su[j - 1 + _P] - xopt[j - 1 + _P])
                    xopt[j - 1 + _P] = zero
                    d__1 = delta[0]
                    d__2 = su[j - 1 + _P]
                    ptsaux[((j << 1) + 1) - 3 + _P] = _min2(d__1, d__2)
                    d__1 = (-delta[0])
                    d__2 = sl[j - 1 + _P]
                    ptsaux[((j << 1) + 2) - 3 + _P] = _max2(d__1, d__2)
                    if ((ptsaux[((j << 1) + 1) - 3 + _P] + ptsaux[((j << 1) + 2) - 3 + _P]) < zero):
                        temp = ptsaux[((j << 1) + 1) - 3 + _P]
                        ptsaux[((j << 1) + 1) - 3 + _P] = ptsaux[((j << 1) + 2) - 3 + _P]
                        ptsaux[((j << 1) + 2) - 3 + _P] = temp
                    if (((d__2 := ptsaux[((j << 1) + 2) - 3 + _P]), abs(d__2))[-1] < (half * ((d__1 := ptsaux[((j << 1) + 1) - 3 + _P]), abs(d__1))[-1])):
                        ptsaux[((j << 1) + 2) - 3 + _P] = (half * ptsaux[((j << 1) + 1) - 3 + _P])
                    i__2 = ndim[0]
                    i__ = 1
                    while (i__ <= i__2):
                        bmat[(i__ + (j * bmat_dim1)) - bmat_offset + _P] = zero
                        i__ = (i__ + 1)
                    j = (j + 1)
                fbase = fval[kopt[0] - 1 + _P]
                ptsid[1 - 1 + _P] = sfrac
                i__2 = n[0]
                j = 1
                while (j <= i__2):
                    jp = (j + 1)
                    jpn = (jp + n[0])
                    ptsid[jp - 1 + _P] = (float(j) + sfrac)
                    if (jpn <= npt[0]):
                        ptsid[jpn - 1 + _P] = (_div(float(j), float(np)) + sfrac)
                        temp = _div(one, (ptsaux[((j << 1) + 1) - 3 + _P] - ptsaux[((j << 1) + 2) - 3 + _P]))
                        bmat[(jp + (j * bmat_dim1)) - bmat_offset + _P] = ((-temp) + _div(one, ptsaux[((j << 1) + 1) - 3 + _P]))
                        bmat[(jpn + (j * bmat_dim1)) - bmat_offset + _P] = (temp + _div(one, ptsaux[((j << 1) + 2) - 3 + _P]))
                        bmat[((j * bmat_dim1) + 1) - bmat_offset + _P] = ((-bmat[(jp + (j * bmat_dim1)) - bmat_offset + _P]) - bmat[(jpn + (j * bmat_dim1)) - bmat_offset + _P])
                        zmat[((j * zmat_dim1) + 1) - zmat_offset + _P] = _div(_sqrt(2.0), ((d__1 := (ptsaux[((j << 1) + 1) - 3 + _P] * ptsaux[((j << 1) + 2) - 3 + _P])), abs(d__1))[-1])
                        zmat[(jp + (j * zmat_dim1)) - zmat_offset + _P] = ((zmat[((j * zmat_dim1) + 1) - zmat_offset + _P] * ptsaux[((j << 1) + 2) - 3 + _P]) * temp)
                        zmat[(jpn + (j * zmat_dim1)) - zmat_offset + _P] = (((-zmat[((j * zmat_dim1) + 1) - zmat_offset + _P]) * ptsaux[((j << 1) + 1) - 3 + _P]) * temp)
                    else:
                        bmat[((j * bmat_dim1) + 1) - bmat_offset + _P] = _div((-one), ptsaux[((j << 1) + 1) - 3 + _P])
                        bmat[(jp + (j * bmat_dim1)) - bmat_offset + _P] = _div(one, ptsaux[((j << 1) + 1) - 3 + _P])
                        d__1 = ptsaux[((j << 1) + 1) - 3 + _P]
                        bmat[((j + npt[0]) + (j * bmat_dim1)) - bmat_offset + _P] = ((-half) * (d__1 * d__1))
                    j = (j + 1)
                if (npt[0] >= (n[0] + np)):
                    i__2 = npt[0]
                    k = (np << 1)
                    while (k <= i__2):
                        iw = int(_div((float((k - np)) - half), float(n[0])))
                        ip = ((k - np) - (iw * n[0]))
                        iq = (ip + iw)
                        if (iq > n[0]):
                            iq = (iq - n[0])
                        ptsid[k - 1 + _P] = ((float(ip) + _div(float(iq), float(np))) + sfrac)
                        temp = _div(one, (ptsaux[((ip << 1) + 1) - 3 + _P] * ptsaux[((iq << 1) + 1) - 3 + _P]))
                        zmat[(((k - np) * zmat_dim1) + 1) - zmat_offset + _P] = temp
                        zmat[((ip + 1) + ((k - np) * zmat_dim1)) - zmat_offset + _P] = (-temp)
                        zmat[((iq + 1) + ((k - np) * zmat_dim1)) - zmat_offset + _P] = (-temp)
                        zmat[(k + ((k - np) * zmat_dim1)) - zmat_offset + _P] = temp
                        k = (k + 1)
                nrem = npt[0]
                kold = 1
                knew[0] = kopt[0]
            if _cur <= 1:
                i__2 = n[0]
                j = 1
                while (j <= i__2):
                    temp = bmat[(kold + (j * bmat_dim1)) - bmat_offset + _P]
                    bmat[(kold + (j * bmat_dim1)) - bmat_offset + _P] = bmat[(knew[0] + (j * bmat_dim1)) - bmat_offset + _P]
                    bmat[(knew[0] + (j * bmat_dim1)) - bmat_offset + _P] = temp
                    j = (j + 1)
                i__2 = nptm
                j = 1
                while (j <= i__2):
                    temp = zmat[(kold + (j * zmat_dim1)) - zmat_offset + _P]
                    zmat[(kold + (j * zmat_dim1)) - zmat_offset + _P] = zmat[(knew[0] + (j * zmat_dim1)) - zmat_offset + _P]
                    zmat[(knew[0] + (j * zmat_dim1)) - zmat_offset + _P] = temp
                    j = (j + 1)
                ptsid[kold - 1 + _P] = ptsid[knew[0] - 1 + _P]
                ptsid[knew[0] - 1 + _P] = zero
                w[(ndim[0] + knew[0]) - 1 + _P] = zero
                nrem = (nrem - 1)
                if (knew[0] != kopt[0]):
                    temp = vlag[kold - 1 + _P]
                    vlag[kold - 1 + _P] = vlag[knew[0] - 1 + _P]
                    vlag[knew[0] - 1 + _P] = temp
                    update_(n, npt, bmat[bmat_offset - bmat_offset:], zmat[zmat_offset - zmat_offset:], ndim, vlag[1 - 1:], beta, denom, knew, w[1 - 1:])
                    if (nrem == 0):
                        raise _Goto(350)
                    i__2 = npt[0]
                    k = 1
                    while (k <= i__2):
                        w[(ndim[0] + k) - 1 + _P] = ((d__1 := w[(ndim[0] + k) - 1 + _P]), abs(d__1))[-1]
                        k = (k + 1)
            if _cur <= 2:
                dsqmin = zero
                i__2 = npt[0]
                k = 1
                while (k <= i__2):
                    if (w[(ndim[0] + k) - 1 + _P] > zero):
                        if ((dsqmin == zero) or (w[(ndim[0] + k) - 1 + _P] < dsqmin)):
                            knew[0] = k
                            dsqmin = w[(ndim[0] + k) - 1 + _P]
                    k = (k + 1)
                if (dsqmin == zero):
                    raise _Goto(260)
                i__2 = n[0]
                j = 1
                while (j <= i__2):
                    w[(npt[0] + j) - 1 + _P] = xpt[(knew[0] + (j * xpt_dim1)) - xpt_offset + _P]
                    j = (j + 1)
                i__2 = npt[0]
                k = 1
                while (k <= i__2):
                    sum = zero
                    if (k == kopt[0]):
                        pass
                    elif (ptsid[k - 1 + _P] == zero):
                        i__1 = n[0]
                        j = 1
                        while (j <= i__1):
                            sum = (sum + (w[(npt[0] + j) - 1 + _P] * xpt[(k + (j * xpt_dim1)) - xpt_offset + _P]))
                            j = (j + 1)
                    else:
                        ip = int(ptsid[k - 1 + _P])
                        if (ip > 0):
                            sum = (w[(npt[0] + ip) - 1 + _P] * ptsaux[((ip << 1) + 1) - 3 + _P])
                        iq = int(((float(np) * ptsid[k - 1 + _P]) - float((ip * np))))
                        if (iq > 0):
                            iw = 1
                            if (ip == 0):
                                iw = 2
                            sum = (sum + (w[(npt[0] + iq) - 1 + _P] * ptsaux[(iw + (iq << 1)) - 3 + _P]))
                    w[k - 1 + _P] = ((half * sum) * sum)
                    k = (k + 1)
                i__2 = npt[0]
                k = 1
                while (k <= i__2):
                    sum = zero
                    i__1 = n[0]
                    j = 1
                    while (j <= i__1):
                        sum = (sum + (bmat[(k + (j * bmat_dim1)) - bmat_offset + _P] * w[(npt[0] + j) - 1 + _P]))
                        j = (j + 1)
                    vlag[k - 1 + _P] = sum
                    k = (k + 1)
                beta[0] = zero
                i__2 = nptm
                j = 1
                while (j <= i__2):
                    sum = zero
                    i__1 = npt[0]
                    k = 1
                    while (k <= i__1):
                        sum = (sum + (zmat[(k + (j * zmat_dim1)) - zmat_offset + _P] * w[k - 1 + _P]))
                        k = (k + 1)
                    beta[0] = (beta[0] - (sum * sum))
                    i__1 = npt[0]
                    k = 1
                    while (k <= i__1):
                        vlag[k - 1 + _P] = (vlag[k - 1 + _P] + (sum * zmat[(k + (j * zmat_dim1)) - zmat_offset + _P]))
                        k = (k + 1)
                    j = (j + 1)
                bsum = zero
                distsq = zero
                i__1 = n[0]
                j = 1
                while (j <= i__1):
                    sum = zero
                    i__2 = npt[0]
                    k = 1
                    while (k <= i__2):
                        sum = (sum + (bmat[(k + (j * bmat_dim1)) - bmat_offset + _P] * w[k - 1 + _P]))
                        k = (k + 1)
                    jp = (j + npt[0])
                    bsum = (bsum + (sum * w[jp - 1 + _P]))
                    i__2 = ndim[0]
                    ip = (npt[0] + 1)
                    while (ip <= i__2):
                        sum = (sum + (bmat[(ip + (j * bmat_dim1)) - bmat_offset + _P] * w[ip - 1 + _P]))
                        ip = (ip + 1)
                    bsum = (bsum + (sum * w[jp - 1 + _P]))
                    vlag[jp - 1 + _P] = sum
                    d__1 = xpt[(knew[0] + (j * xpt_dim1)) - xpt_offset + _P]
                    distsq = (distsq + (d__1 * d__1))
                    j = (j + 1)
                beta[0] = ((((half * distsq) * distsq) + beta[0]) - bsum)
                vlag[kopt[0] - 1 + _P] = (vlag[kopt[0] - 1 + _P] + one)
                denom[0] = zero
                vlmxsq = zero
                i__1 = npt[0]
                k = 1
                while (k <= i__1):
                    if (ptsid[k - 1 + _P] != zero):
                        hdiag = zero
                        i__2 = nptm
                        j = 1
                        while (j <= i__2):
                            d__1 = zmat[(k + (j * zmat_dim1)) - zmat_offset + _P]
                            hdiag = (hdiag + (d__1 * d__1))
                            j = (j + 1)
                        d__1 = vlag[k - 1 + _P]
                        den = ((beta[0] * hdiag) + (d__1 * d__1))
                        if (den > denom[0]):
                            kold = k
                            denom[0] = den
                    d__3 = vlag[k - 1 + _P]
                    d__1 = vlmxsq
                    d__2 = (d__3 * d__3)
                    vlmxsq = _max2(d__1, d__2)
                    k = (k + 1)
                if (denom[0] <= (vlmxsq * 0.01)):
                    w[(ndim[0] + knew[0]) - 1 + _P] = ((-w[(ndim[0] + knew[0]) - 1 + _P]) - winc)
                    raise _Goto(120)
                raise _Goto(80)
            if _cur <= 3:
                i__1 = npt[0]
                kpt = 1
                while (kpt <= i__1):
                    try:
                        if (ptsid[kpt - 1 + _P] == zero):
                            raise _Skip(340)
                        if nlopt_stop_forced(stop):
                            return -5
                        elif nlopt_stop_evals(stop):
                            return 5
                        elif nlopt_stop_time(stop):
                            return 6
                        ih = 0
                        i__2 = n[0]
                        j = 1
                        while (j <= i__2):
                            w[j - 1 + _P] = xpt[(kpt + (j * xpt_dim1)) - xpt_offset + _P]
                            xpt[(kpt + (j * xpt_dim1)) - xpt_offset + _P] = zero
                            temp = (pq[kpt - 1 + _P] * w[j - 1 + _P])
                            i__3 = j
                            i__ = 1
                            while (i__ <= i__3):
                                ih = (ih + 1)
                                hq[ih - 1 + _P] = (hq[ih - 1 + _P] + (temp * w[i__ - 1 + _P]))
                                i__ = (i__ + 1)
                            j = (j + 1)
                        pq[kpt - 1 + _P] = zero
                        ip = int(ptsid[kpt - 1 + _P])
                        iq = int(((float(np) * ptsid[kpt - 1 + _P]) - float((ip * np))))
                        if (ip > 0):
                            xp = ptsaux[((ip << 1) + 1) - 3 + _P]
                            xpt[(kpt + (ip * xpt_dim1)) - xpt_offset + _P] = xp
                        if (iq > 0):
                            xq = ptsaux[((iq << 1) + 1) - 3 + _P]
                            if (ip == 0):
                                xq = ptsaux[((iq << 1) + 2) - 3 + _P]
                            xpt[(kpt + (iq * xpt_dim1)) - xpt_offset + _P] = xq
                        vquad = fbase
                        if (ip > 0):
                            ihp = ((ip + (ip * ip)) // 2)
                            vquad = (vquad + (xp * (gopt[ip - 1 + _P] + ((half * xp) * hq[ihp - 1 + _P]))))
                        if (iq > 0):
                            ihq = ((iq + (iq * iq)) // 2)
                            vquad = (vquad + (xq * (gopt[iq - 1 + _P] + ((half * xq) * hq[ihq - 1 + _P]))))
                            if (ip > 0):
                                iw = int((_max2(ihp, ihq) - ((i__3 := (ip - iq)), abs(i__3))[-1]))
                                vquad = (vquad + ((xp * xq) * hq[iw - 1 + _P]))
                        i__3 = npt[0]
                        k = 1
                        while (k <= i__3):
                            temp = zero
                            if (ip > 0):
                                temp = (temp + (xp * xpt[(k + (ip * xpt_dim1)) - xpt_offset + _P]))
                            if (iq > 0):
                                temp = (temp + (xq * xpt[(k + (iq * xpt_dim1)) - xpt_offset + _P]))
                            vquad = (vquad + (((half * pq[k - 1 + _P]) * temp) * temp))
                            k = (k + 1)
                        i__3 = n[0]
                        i__ = 1
                        while (i__ <= i__3):
                            d__3 = xl[i__ - 1 + _P]
                            d__4 = (xbase[i__ - 1 + _P] + xpt[(kpt + (i__ * xpt_dim1)) - xpt_offset + _P])
                            d__1 = _max2(d__3, d__4)
                            d__2 = xu[i__ - 1 + _P]
                            w[i__ - 1 + _P] = _min2(d__1, d__2)
                            if (xpt[(kpt + (i__ * xpt_dim1)) - xpt_offset + _P] == sl[i__ - 1 + _P]):
                                w[i__ - 1 + _P] = xl[i__ - 1 + _P]
                            if (xpt[(kpt + (i__ * xpt_dim1)) - xpt_offset + _P] == su[i__ - 1 + _P]):
                                w[i__ - 1 + _P] = xu[i__ - 1 + _P]
                            i__ = (i__ + 1)
                        stop.nevals += 1
                        f = calfun(n[0], w[1 - 1:], calfun_data)
                        fval[kpt - 1 + _P] = f
                        if (f < fval[kopt[0] - 1 + _P]):
                            kopt[0] = kpt
                        if nlopt_stop_forced(stop):
                            return -5
                        elif (f < stop.minf_max):
                            return 2
                        elif nlopt_stop_evals(stop):
                            return 5
                        elif nlopt_stop_time(stop):
                            return 6
                        diff = (f - vquad)
                        i__3 = n[0]
                        i__ = 1
                        while (i__ <= i__3):
                            gopt[i__ - 1 + _P] = (gopt[i__ - 1 + _P] + (diff * bmat[(kpt + (i__ * bmat_dim1)) - bmat_offset + _P]))
                            i__ = (i__ + 1)
                        i__3 = npt[0]
                        k = 1
                        while (k <= i__3):
                            sum = zero
                            i__2 = nptm
                            j = 1
                            while (j <= i__2):
                                sum = (sum + (zmat[(k + (j * zmat_dim1)) - zmat_offset + _P] * zmat[(kpt + (j * zmat_dim1)) - zmat_offset + _P]))
                                j = (j + 1)
                            temp = (diff * sum)
                            if (ptsid[k - 1 + _P] == zero):
                                pq[k - 1 + _P] = (pq[k - 1 + _P] + temp)
                            else:
                                ip = int(ptsid[k - 1 + _P])
                                iq = int(((float(np) * ptsid[k - 1 + _P]) - float((ip * np))))
                                ihq = (((iq * iq) + iq) // 2)
                                if (ip == 0):
                                    d__1 = ptsaux[((iq << 1) + 2) - 3 + _P]
                                    hq[ihq - 1 + _P] = (hq[ihq - 1 + _P] + (temp * (d__1 * d__1)))
                                else:
                                    ihp = (((ip * ip) + ip) // 2)
                                    d__1 = ptsaux[((ip << 1) + 1) - 3 + _P]
                                    hq[ihp - 1 + _P] = (hq[ihp - 1 + _P] + (temp * (d__1 * d__1)))
                                    if (iq > 0):
                                        d__1 = ptsaux[((iq << 1) + 1) - 3 + _P]
                                        hq[ihq - 1 + _P] = (hq[ihq - 1 + _P] + (temp * (d__1 * d__1)))
                                        iw = int((_max2(ihp, ihq) - ((i__2 := (iq - ip)), abs(i__2))[-1]))
                                        hq[iw - 1 + _P] = (hq[iw - 1 + _P] + ((temp * ptsaux[((ip << 1) + 1) - 3 + _P]) * ptsaux[((iq << 1) + 1) - 3 + _P]))
                            k = (k + 1)
                        ptsid[kpt - 1 + _P] = zero
                        pass
                    except _Skip as _s:
                        if _s.label != 340:
                            raise
                    pass
                    kpt = (kpt + 1)
            if _cur <= 4:
                return 1
            return
        except _Goto as _g:
            _cur = _rescue__LABELS[_g.label]

_altmov__LABELS = {100: 1, 120: 2, 200: 3}
def altmov_(n, npt, xpt, xopt, bmat, zmat, ndim, sl, su, kopt, knew, adelt, xnew, xalt, alpha, cauchy, glag, hcol, w):
    curv = [0.0]
    ggfree = [0.0]
    ksav = 0
    step = 0.0
    csave = 0.0
    ibdsav = 0
    stpsav = 0.0
    _cur = 0
    while True:
        try:
            if _cur <= 0:
                zmat_dim1 = npt[0]
                zmat_offset = (1 + zmat_dim1)
                xpt_dim1 = npt[0]
                xpt_offset = (1 + xpt_dim1)
                bmat_dim1 = ndim[0]
                bmat_offset = (1 + bmat_dim1)
                half = 0.5
                one = 1.0
                zero = 0.0
                const__ = (one + _sqrt(2.0))
                i__1 = npt[0]
                k = 1
                while (k <= i__1):
                    hcol[k - 1 + _P] = zero
                    k = (k + 1)
                i__1 = ((npt[0] - n[0]) - 1)
                j = 1
                while (j <= i__1):
                    temp = zmat[(knew[0] + (j * zmat_dim1)) - zmat_offset + _P]
                    i__2 = npt[0]
                    k = 1
                    while (k <= i__2):
                        hcol[k - 1 + _P] = (hcol[k - 1 + _P] + (temp * zmat[(k + (j * zmat_dim1)) - zmat_offset + _P]))
                        k = (k + 1)
                    j = (j + 1)
                alpha[0] = hcol[knew[0] - 1 + _P]
                ha = (half * alpha[0])
                i__2 = n[0]
                i__ = 1
                while (i__ <= i__2):
                    glag[i__ - 1 + _P] = bmat[(knew[0] + (i__ * bmat_dim1)) - bmat_offset + _P]
                    i__ = (i__ + 1)
                i__2 = npt[0]
                k = 1
                while (k <= i__2):
                    temp = zero
                    i__1 = n[0]
                    j = 1
                    while (j <= i__1):
                        temp = (temp + (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] * xopt[j - 1 + _P]))
                        j = (j + 1)
                    temp = (hcol[k - 1 + _P] * temp)
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        glag[i__ - 1 + _P] = (glag[i__ - 1 + _P] + (temp * xpt[(k + (i__ * xpt_dim1)) - xpt_offset + _P]))
                        i__ = (i__ + 1)
                    k = (k + 1)
                presav = zero
                i__1 = npt[0]
                k = 1
                while (k <= i__1):
                    try:
                        if (k == kopt[0]):
                            raise _Skip(80)
                        dderiv = zero
                        distsq = zero
                        i__2 = n[0]
                        i__ = 1
                        while (i__ <= i__2):
                            temp = (xpt[(k + (i__ * xpt_dim1)) - xpt_offset + _P] - xopt[i__ - 1 + _P])
                            dderiv = (dderiv + (glag[i__ - 1 + _P] * temp))
                            distsq = (distsq + (temp * temp))
                            i__ = (i__ + 1)
                        subd = _div(adelt[0], _sqrt(distsq))
                        slbd = (-subd)
                        ilbd = 0
                        iubd = 0
                        sumin = _min2(one, subd)
                        i__2 = n[0]
                        i__ = 1
                        while (i__ <= i__2):
                            temp = (xpt[(k + (i__ * xpt_dim1)) - xpt_offset + _P] - xopt[i__ - 1 + _P])
                            if (temp > zero):
                                if ((slbd * temp) < (sl[i__ - 1 + _P] - xopt[i__ - 1 + _P])):
                                    slbd = _div((sl[i__ - 1 + _P] - xopt[i__ - 1 + _P]), temp)
                                    ilbd = (-i__)
                                if ((subd * temp) > (su[i__ - 1 + _P] - xopt[i__ - 1 + _P])):
                                    d__1 = sumin
                                    d__2 = _div((su[i__ - 1 + _P] - xopt[i__ - 1 + _P]), temp)
                                    subd = _max2(d__1, d__2)
                                    iubd = i__
                            elif (temp < zero):
                                if ((slbd * temp) > (su[i__ - 1 + _P] - xopt[i__ - 1 + _P])):
                                    slbd = _div((su[i__ - 1 + _P] - xopt[i__ - 1 + _P]), temp)
                                    ilbd = i__
                                if ((subd * temp) < (sl[i__ - 1 + _P] - xopt[i__ - 1 + _P])):
                                    d__1 = sumin
                                    d__2 = _div((sl[i__ - 1 + _P] - xopt[i__ - 1 + _P]), temp)
                                    subd = _max2(d__1, d__2)
                                    iubd = (-i__)
                            i__ = (i__ + 1)
                        if (k == knew[0]):
                            diff = (dderiv - one)
                            step = slbd
                            vlag = (slbd * (dderiv - (slbd * diff)))
                            isbd = ilbd
                            temp = (subd * (dderiv - (subd * diff)))
                            if (abs(temp) > abs(vlag)):
                                step = subd
                                vlag = temp
                                isbd = iubd
                            tempd = (half * dderiv)
                            tempa = (tempd - (diff * slbd))
                            tempb = (tempd - (diff * subd))
                            if ((tempa * tempb) < zero):
                                temp = _div((tempd * tempd), diff)
                                if (abs(temp) > abs(vlag)):
                                    step = _div(tempd, diff)
                                    vlag = temp
                                    isbd = 0
                        else:
                            step = slbd
                            vlag = (slbd * (one - slbd))
                            isbd = ilbd
                            temp = (subd * (one - subd))
                            if (abs(temp) > abs(vlag)):
                                step = subd
                                vlag = temp
                                isbd = iubd
                            if (subd > half):
                                if (abs(vlag) < 0.25):
                                    step = half
                                    vlag = 0.25
                                    isbd = 0
                            vlag = (vlag * dderiv)
                        temp = ((step * (one - step)) * distsq)
                        predsq = ((vlag * vlag) * ((vlag * vlag) + ((ha * temp) * temp)))
                        if (predsq > presav):
                            presav = predsq
                            ksav = k
                            stpsav = step
                            ibdsav = isbd
                        pass
                    except _Skip as _s:
                        if _s.label != 80:
                            raise
                    pass
                    k = (k + 1)
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    temp = (xopt[i__ - 1 + _P] + (stpsav * (xpt[(ksav + (i__ * xpt_dim1)) - xpt_offset + _P] - xopt[i__ - 1 + _P])))
                    d__3 = su[i__ - 1 + _P]
                    d__1 = sl[i__ - 1 + _P]
                    d__2 = _min2(d__3, temp)
                    xnew[i__ - 1 + _P] = _max2(d__1, d__2)
                    i__ = (i__ + 1)
                if (ibdsav < 0):
                    xnew[(-ibdsav) - 1 + _P] = sl[(-ibdsav) - 1 + _P]
                if (ibdsav > 0):
                    xnew[ibdsav - 1 + _P] = su[ibdsav - 1 + _P]
                bigstp = (adelt[0] + adelt[0])
                iflag = 0
            if _cur <= 1:
                wfixsq = zero
                ggfree[0] = zero
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    w[i__ - 1 + _P] = zero
                    d__1 = (xopt[i__ - 1 + _P] - sl[i__ - 1 + _P])
                    d__2 = glag[i__ - 1 + _P]
                    tempa = _min2(d__1, d__2)
                    d__1 = (xopt[i__ - 1 + _P] - su[i__ - 1 + _P])
                    d__2 = glag[i__ - 1 + _P]
                    tempb = _max2(d__1, d__2)
                    if ((tempa > zero) or (tempb < zero)):
                        w[i__ - 1 + _P] = bigstp
                        d__1 = glag[i__ - 1 + _P]
                        ggfree[0] = (ggfree[0] + (d__1 * d__1))
                    i__ = (i__ + 1)
                if (ggfree[0] == zero):
                    cauchy[0] = zero
                    raise _Goto(200)
            if _cur <= 2:
                temp = ((adelt[0] * adelt[0]) - wfixsq)
                if (temp > zero):
                    wsqsav = wfixsq
                    step = _sqrt(_div(temp, ggfree[0]))
                    ggfree[0] = zero
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        if (w[i__ - 1 + _P] == bigstp):
                            temp = (xopt[i__ - 1 + _P] - (step * glag[i__ - 1 + _P]))
                            if (temp <= sl[i__ - 1 + _P]):
                                w[i__ - 1 + _P] = (sl[i__ - 1 + _P] - xopt[i__ - 1 + _P])
                                d__1 = w[i__ - 1 + _P]
                                wfixsq = (wfixsq + (d__1 * d__1))
                            elif (temp >= su[i__ - 1 + _P]):
                                w[i__ - 1 + _P] = (su[i__ - 1 + _P] - xopt[i__ - 1 + _P])
                                d__1 = w[i__ - 1 + _P]
                                wfixsq = (wfixsq + (d__1 * d__1))
                            else:
                                d__1 = glag[i__ - 1 + _P]
                                ggfree[0] = (ggfree[0] + (d__1 * d__1))
                        i__ = (i__ + 1)
                    if ((wfixsq > wsqsav) and (ggfree[0] > zero)):
                        raise _Goto(120)
                gw = zero
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    if (w[i__ - 1 + _P] == bigstp):
                        w[i__ - 1 + _P] = ((-step) * glag[i__ - 1 + _P])
                        d__3 = su[i__ - 1 + _P]
                        d__4 = (xopt[i__ - 1 + _P] + w[i__ - 1 + _P])
                        d__1 = sl[i__ - 1 + _P]
                        d__2 = _min2(d__3, d__4)
                        xalt[i__ - 1 + _P] = _max2(d__1, d__2)
                    elif (w[i__ - 1 + _P] == zero):
                        xalt[i__ - 1 + _P] = xopt[i__ - 1 + _P]
                    elif (glag[i__ - 1 + _P] > zero):
                        xalt[i__ - 1 + _P] = sl[i__ - 1 + _P]
                    else:
                        xalt[i__ - 1 + _P] = su[i__ - 1 + _P]
                    gw = (gw + (glag[i__ - 1 + _P] * w[i__ - 1 + _P]))
                    i__ = (i__ + 1)
                curv[0] = zero
                i__1 = npt[0]
                k = 1
                while (k <= i__1):
                    temp = zero
                    i__2 = n[0]
                    j = 1
                    while (j <= i__2):
                        temp = (temp + (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] * w[j - 1 + _P]))
                        j = (j + 1)
                    curv[0] = (curv[0] + ((hcol[k - 1 + _P] * temp) * temp))
                    k = (k + 1)
                if (iflag == 1):
                    curv[0] = (-curv[0])
                if ((curv[0] > (-gw)) and (curv[0] < ((-const__) * gw))):
                    scale = _div((-gw), curv[0])
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        temp = (xopt[i__ - 1 + _P] + (scale * w[i__ - 1 + _P]))
                        d__3 = su[i__ - 1 + _P]
                        d__1 = sl[i__ - 1 + _P]
                        d__2 = _min2(d__3, temp)
                        xalt[i__ - 1 + _P] = _max2(d__1, d__2)
                        i__ = (i__ + 1)
                    d__1 = ((half * gw) * scale)
                    cauchy[0] = (d__1 * d__1)
                else:
                    d__1 = (gw + (half * curv[0]))
                    cauchy[0] = (d__1 * d__1)
                if (iflag == 0):
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        glag[i__ - 1 + _P] = (-glag[i__ - 1 + _P])
                        w[(n[0] + i__) - 1 + _P] = xalt[i__ - 1 + _P]
                        i__ = (i__ + 1)
                    csave = cauchy[0]
                    iflag = 1
                    raise _Goto(100)
                if (csave > cauchy[0]):
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        xalt[i__ - 1 + _P] = w[(n[0] + i__) - 1 + _P]
                        i__ = (i__ + 1)
                    cauchy[0] = csave
            if _cur <= 3:
                return
            return
        except _Goto as _g:
            _cur = _altmov__LABELS[_g.label]

_trsbox__LABELS = {20: 1, 30: 2, 50: 3, 90: 4, 100: 5, 120: 6, 150: 7, 190: 8, 210: 9}
def trsbox_(n, npt, xpt, xopt, gopt, hq, pq, sl, su, delta, xnew, d__, gnew, xbdi, s, hs, hred, dsq, crvmin):
    isav = [0]
    temp = [0.0]
    iact = 0
    xsav = 0.0
    angbd = 0.0
    dredg = 0.0
    sredg = 0.0
    ggsav = 0.0
    dredsq = 0.0
    gredsq = 0.0
    itcsav = 0
    rdnext = 0.0
    itermax = 0
    _cur = 0
    while True:
        try:
            if _cur <= 0:
                xpt_dim1 = npt[0]
                xpt_offset = (1 + xpt_dim1)
                half = 0.5
                one = 1.0
                onemin = (-1.0)
                zero = 0.0
                iterc = 0
                nact = 0
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    xbdi[i__ - 1 + _P] = zero
                    if (xopt[i__ - 1 + _P] <= sl[i__ - 1 + _P]):
                        if (gopt[i__ - 1 + _P] >= zero):
                            xbdi[i__ - 1 + _P] = onemin
                    elif (xopt[i__ - 1 + _P] >= su[i__ - 1 + _P]):
                        if (gopt[i__ - 1 + _P] <= zero):
                            xbdi[i__ - 1 + _P] = one
                    if (xbdi[i__ - 1 + _P] != zero):
                        nact = (nact + 1)
                    d__[i__ - 1 + _P] = zero
                    gnew[i__ - 1 + _P] = gopt[i__ - 1 + _P]
                    i__ = (i__ + 1)
                delsq = (delta[0] * delta[0])
                qred = zero
                crvmin[0] = onemin
            if _cur <= 1:
                beta = zero
            if _cur <= 2:
                stepsq = zero
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    if (xbdi[i__ - 1 + _P] != zero):
                        s[i__ - 1 + _P] = zero
                    elif (beta == zero):
                        s[i__ - 1 + _P] = (-gnew[i__ - 1 + _P])
                    else:
                        s[i__ - 1 + _P] = ((beta * s[i__ - 1 + _P]) - gnew[i__ - 1 + _P])
                    d__1 = s[i__ - 1 + _P]
                    stepsq = (stepsq + (d__1 * d__1))
                    i__ = (i__ + 1)
                if (stepsq == zero):
                    raise _Goto(190)
                if (beta == zero):
                    gredsq = stepsq
                    itermax = ((iterc + n[0]) - nact)
                if ((gredsq * delsq) <= ((qred * 0.0001) * qred)):
                    raise _Goto(190)
                raise _Goto(210)
            if _cur <= 3:
                resid = delsq
                ds = zero
                shs = zero
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    if (xbdi[i__ - 1 + _P] == zero):
                        d__1 = d__[i__ - 1 + _P]
                        resid = (resid - (d__1 * d__1))
                        ds = (ds + (s[i__ - 1 + _P] * d__[i__ - 1 + _P]))
                        shs = (shs + (s[i__ - 1 + _P] * hs[i__ - 1 + _P]))
                    i__ = (i__ + 1)
                if (resid <= zero):
                    raise _Goto(90)
                temp[0] = _sqrt(((stepsq * resid) + (ds * ds)))
                if (ds < zero):
                    blen = _div((temp[0] - ds), stepsq)
                else:
                    blen = _div(resid, (temp[0] + ds))
                stplen = blen
                if (shs > zero):
                    d__1 = blen
                    d__2 = _div(gredsq, shs)
                    stplen = _min2(d__1, d__2)
                iact = 0
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    if (s[i__ - 1 + _P] != zero):
                        xsum = (xopt[i__ - 1 + _P] + d__[i__ - 1 + _P])
                        if (s[i__ - 1 + _P] > zero):
                            temp[0] = _div((su[i__ - 1 + _P] - xsum), s[i__ - 1 + _P])
                        else:
                            temp[0] = _div((sl[i__ - 1 + _P] - xsum), s[i__ - 1 + _P])
                        if (temp[0] < stplen):
                            stplen = temp[0]
                            iact = i__
                    i__ = (i__ + 1)
                sdec = zero
                if (stplen > zero):
                    iterc = (iterc + 1)
                    temp[0] = _div(shs, stepsq)
                    if ((iact == 0) and (temp[0] > zero)):
                        crvmin[0] = _min2(crvmin[0], temp[0])
                        if (crvmin[0] == onemin):
                            crvmin[0] = temp[0]
                    ggsav = gredsq
                    gredsq = zero
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        gnew[i__ - 1 + _P] = (gnew[i__ - 1 + _P] + (stplen * hs[i__ - 1 + _P]))
                        if (xbdi[i__ - 1 + _P] == zero):
                            d__1 = gnew[i__ - 1 + _P]
                            gredsq = (gredsq + (d__1 * d__1))
                        d__[i__ - 1 + _P] = (d__[i__ - 1 + _P] + (stplen * s[i__ - 1 + _P]))
                        i__ = (i__ + 1)
                    d__1 = (stplen * (ggsav - ((half * stplen) * shs)))
                    sdec = _max2(d__1, zero)
                    qred = (qred + sdec)
                if (iact > 0):
                    nact = (nact + 1)
                    xbdi[iact - 1 + _P] = one
                    if (s[iact - 1 + _P] < zero):
                        xbdi[iact - 1 + _P] = onemin
                    d__1 = d__[iact - 1 + _P]
                    delsq = (delsq - (d__1 * d__1))
                    if (delsq <= zero):
                        raise _Goto(90)
                    raise _Goto(20)
                if (stplen < blen):
                    if (iterc == itermax):
                        raise _Goto(190)
                    if (sdec <= (qred * 0.01)):
                        raise _Goto(190)
                    beta = _div(gredsq, ggsav)
                    raise _Goto(30)
            if _cur <= 4:
                crvmin[0] = zero
            if _cur <= 5:
                if (nact >= (n[0] - 1)):
                    raise _Goto(190)
                dredsq = zero
                dredg = zero
                gredsq = zero
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    if (xbdi[i__ - 1 + _P] == zero):
                        d__1 = d__[i__ - 1 + _P]
                        dredsq = (dredsq + (d__1 * d__1))
                        dredg = (dredg + (d__[i__ - 1 + _P] * gnew[i__ - 1 + _P]))
                        d__1 = gnew[i__ - 1 + _P]
                        gredsq = (gredsq + (d__1 * d__1))
                        s[i__ - 1 + _P] = d__[i__ - 1 + _P]
                    else:
                        s[i__ - 1 + _P] = zero
                    i__ = (i__ + 1)
                itcsav = iterc
                raise _Goto(210)
            if _cur <= 6:
                iterc = (iterc + 1)
                temp[0] = ((gredsq * dredsq) - (dredg * dredg))
                if (temp[0] <= ((qred * 0.0001) * qred)):
                    raise _Goto(190)
                temp[0] = _sqrt(temp[0])
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    if (xbdi[i__ - 1 + _P] == zero):
                        s[i__ - 1 + _P] = _div(((dredg * d__[i__ - 1 + _P]) - (dredsq * gnew[i__ - 1 + _P])), temp[0])
                    else:
                        s[i__ - 1 + _P] = zero
                    i__ = (i__ + 1)
                sredg = (-temp[0])
                angbd = one
                iact = 0
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    if (xbdi[i__ - 1 + _P] == zero):
                        tempa = ((xopt[i__ - 1 + _P] + d__[i__ - 1 + _P]) - sl[i__ - 1 + _P])
                        tempb = ((su[i__ - 1 + _P] - xopt[i__ - 1 + _P]) - d__[i__ - 1 + _P])
                        if (tempa <= zero):
                            nact = (nact + 1)
                            xbdi[i__ - 1 + _P] = onemin
                            raise _Goto(100)
                        elif (tempb <= zero):
                            nact = (nact + 1)
                            xbdi[i__ - 1 + _P] = one
                            raise _Goto(100)
                        d__1 = d__[i__ - 1 + _P]
                        d__2 = s[i__ - 1 + _P]
                        ssq = ((d__1 * d__1) + (d__2 * d__2))
                        d__1 = (xopt[i__ - 1 + _P] - sl[i__ - 1 + _P])
                        temp[0] = (ssq - (d__1 * d__1))
                        if (temp[0] > zero):
                            temp[0] = (_sqrt(temp[0]) - s[i__ - 1 + _P])
                            if ((angbd * temp[0]) > tempa):
                                angbd = _div(tempa, temp[0])
                                iact = i__
                                xsav = onemin
                        d__1 = (su[i__ - 1 + _P] - xopt[i__ - 1 + _P])
                        temp[0] = (ssq - (d__1 * d__1))
                        if (temp[0] > zero):
                            temp[0] = (_sqrt(temp[0]) + s[i__ - 1 + _P])
                            if ((angbd * temp[0]) > tempb):
                                angbd = _div(tempb, temp[0])
                                iact = i__
                                xsav = one
                    i__ = (i__ + 1)
                raise _Goto(210)
            if _cur <= 7:
                shs = zero
                dhs = zero
                dhd = zero
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    if (xbdi[i__ - 1 + _P] == zero):
                        shs = (shs + (s[i__ - 1 + _P] * hs[i__ - 1 + _P]))
                        dhs = (dhs + (d__[i__ - 1 + _P] * hs[i__ - 1 + _P]))
                        dhd = (dhd + (d__[i__ - 1 + _P] * hred[i__ - 1 + _P]))
                    i__ = (i__ + 1)
                redmax = zero
                isav[0] = 0
                redsav = zero
                iu = int(((angbd * 17.0) + 3.1))
                i__1 = iu
                i__ = 1
                while (i__ <= i__1):
                    angt = _div((angbd * float(i__)), float(iu))
                    sth = _div((angt + angt), (one + (angt * angt)))
                    temp[0] = (shs + (angt * (((angt * dhd) - dhs) - dhs)))
                    rednew = (sth * (((angt * dredg) - sredg) - ((half * sth) * temp[0])))
                    if (rednew > redmax):
                        redmax = rednew
                        isav[0] = i__
                        rdprev = redsav
                    elif (i__ == (isav[0] + 1)):
                        rdnext = rednew
                    redsav = rednew
                    i__ = (i__ + 1)
                if (isav[0] == 0):
                    raise _Goto(190)
                if (isav[0] < iu):
                    temp[0] = _div((rdnext - rdprev), (((redmax + redmax) - rdprev) - rdnext))
                    angt = _div((angbd * (float(isav[0]) + (half * temp[0]))), float(iu))
                cth = _div((one - (angt * angt)), (one + (angt * angt)))
                sth = _div((angt + angt), (one + (angt * angt)))
                temp[0] = (shs + (angt * (((angt * dhd) - dhs) - dhs)))
                sdec = (sth * (((angt * dredg) - sredg) - ((half * sth) * temp[0])))
                if (sdec <= zero):
                    raise _Goto(190)
                dredg = zero
                gredsq = zero
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    gnew[i__ - 1 + _P] = ((gnew[i__ - 1 + _P] + ((cth - one) * hred[i__ - 1 + _P])) + (sth * hs[i__ - 1 + _P]))
                    if (xbdi[i__ - 1 + _P] == zero):
                        d__[i__ - 1 + _P] = ((cth * d__[i__ - 1 + _P]) + (sth * s[i__ - 1 + _P]))
                        dredg = (dredg + (d__[i__ - 1 + _P] * gnew[i__ - 1 + _P]))
                        d__1 = gnew[i__ - 1 + _P]
                        gredsq = (gredsq + (d__1 * d__1))
                    hred[i__ - 1 + _P] = ((cth * hred[i__ - 1 + _P]) + (sth * hs[i__ - 1 + _P]))
                    i__ = (i__ + 1)
                qred = (qred + sdec)
                if ((iact > 0) and (isav[0] == iu)):
                    nact = (nact + 1)
                    xbdi[iact - 1 + _P] = xsav
                    raise _Goto(100)
                if (sdec > (qred * 0.01)):
                    raise _Goto(120)
            if _cur <= 8:
                dsq[0] = zero
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    d__3 = (xopt[i__ - 1 + _P] + d__[i__ - 1 + _P])
                    d__4 = su[i__ - 1 + _P]
                    d__1 = _min2(d__3, d__4)
                    d__2 = sl[i__ - 1 + _P]
                    xnew[i__ - 1 + _P] = _max2(d__1, d__2)
                    if (xbdi[i__ - 1 + _P] == onemin):
                        xnew[i__ - 1 + _P] = sl[i__ - 1 + _P]
                    if (xbdi[i__ - 1 + _P] == one):
                        xnew[i__ - 1 + _P] = su[i__ - 1 + _P]
                    d__[i__ - 1 + _P] = (xnew[i__ - 1 + _P] - xopt[i__ - 1 + _P])
                    d__1 = d__[i__ - 1 + _P]
                    dsq[0] = (dsq[0] + (d__1 * d__1))
                    i__ = (i__ + 1)
                return
            if _cur <= 9:
                ih = 0
                i__1 = n[0]
                j = 1
                while (j <= i__1):
                    hs[j - 1 + _P] = zero
                    i__2 = j
                    i__ = 1
                    while (i__ <= i__2):
                        ih = (ih + 1)
                        if (i__ < j):
                            hs[j - 1 + _P] = (hs[j - 1 + _P] + (hq[ih - 1 + _P] * s[i__ - 1 + _P]))
                        hs[i__ - 1 + _P] = (hs[i__ - 1 + _P] + (hq[ih - 1 + _P] * s[j - 1 + _P]))
                        i__ = (i__ + 1)
                    j = (j + 1)
                i__2 = npt[0]
                k = 1
                while (k <= i__2):
                    if (pq[k - 1 + _P] != zero):
                        temp[0] = zero
                        i__1 = n[0]
                        j = 1
                        while (j <= i__1):
                            temp[0] = (temp[0] + (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] * s[j - 1 + _P]))
                            j = (j + 1)
                        temp[0] = (temp[0] * pq[k - 1 + _P])
                        i__1 = n[0]
                        i__ = 1
                        while (i__ <= i__1):
                            hs[i__ - 1 + _P] = (hs[i__ - 1 + _P] + (temp[0] * xpt[(k + (i__ * xpt_dim1)) - xpt_offset + _P]))
                            i__ = (i__ + 1)
                    k = (k + 1)
                if (crvmin[0] != zero):
                    raise _Goto(50)
                if (iterc > itcsav):
                    raise _Goto(150)
                i__2 = n[0]
                i__ = 1
                while (i__ <= i__2):
                    hred[i__ - 1 + _P] = hs[i__ - 1 + _P]
                    i__ = (i__ + 1)
                raise _Goto(120)
            return
        except _Goto as _g:
            _cur = _trsbox__LABELS[_g.label]

_prelim__LABELS = {50: 1}
def prelim_(n, npt, x, xl, xu, rhobeg, stop, calfun, calfun_data, xbase, xpt, fval, gopt, hq, pq, bmat, zmat, ndim, sl, su, kopt):
    nf = [0]
    nfm = [0]
    ipt = 0
    jpt = 0
    fbeg = 0.0
    stepa = 0.0
    stepb = 0.0
    _cur = 0
    while True:
        try:
            if _cur <= 0:
                zmat_dim1 = npt[0]
                zmat_offset = (1 + zmat_dim1)
                xpt_dim1 = npt[0]
                xpt_offset = (1 + xpt_dim1)
                bmat_dim1 = ndim[0]
                bmat_offset = (1 + bmat_dim1)
                half = 0.5
                one = 1.0
                two = 2.0
                zero = 0.0
                rhosq = (rhobeg[0] * rhobeg[0])
                recip = _div(one, rhosq)
                np = (n[0] + 1)
                i__1 = n[0]
                j = 1
                while (j <= i__1):
                    xbase[j - 1 + _P] = x[j - 1 + _P]
                    i__2 = npt[0]
                    k = 1
                    while (k <= i__2):
                        xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] = zero
                        k = (k + 1)
                    i__2 = ndim[0]
                    i__ = 1
                    while (i__ <= i__2):
                        bmat[(i__ + (j * bmat_dim1)) - bmat_offset + _P] = zero
                        i__ = (i__ + 1)
                    j = (j + 1)
                i__2 = ((n[0] * np) // 2)
                ih = 1
                while (ih <= i__2):
                    hq[ih - 1 + _P] = zero
                    ih = (ih + 1)
                i__2 = npt[0]
                k = 1
                while (k <= i__2):
                    pq[k - 1 + _P] = zero
                    i__1 = (npt[0] - np)
                    j = 1
                    while (j <= i__1):
                        zmat[(k + (j * zmat_dim1)) - zmat_offset + _P] = zero
                        j = (j + 1)
                    k = (k + 1)
                nf[0] = 0
            if _cur <= 1:
                nfm[0] = nf[0]
                nfx = (nf[0] - n[0])
                nf[0] = (nf[0] + 1)
                if (nfm[0] <= (n[0] << 1)):
                    if ((nfm[0] >= 1) and (nfm[0] <= n[0])):
                        stepa = rhobeg[0]
                        if (su[nfm[0] - 1 + _P] == zero):
                            stepa = (-stepa)
                        xpt[(nf[0] + (nfm[0] * xpt_dim1)) - xpt_offset + _P] = stepa
                    elif (nfm[0] > n[0]):
                        stepa = xpt[((nf[0] - n[0]) + (nfx * xpt_dim1)) - xpt_offset + _P]
                        stepb = (-rhobeg[0])
                        if (sl[nfx - 1 + _P] == zero):
                            d__1 = (two * rhobeg[0])
                            d__2 = su[nfx - 1 + _P]
                            stepb = _min2(d__1, d__2)
                        if (su[nfx - 1 + _P] == zero):
                            d__1 = ((-two) * rhobeg[0])
                            d__2 = sl[nfx - 1 + _P]
                            stepb = _max2(d__1, d__2)
                        xpt[(nf[0] + (nfx * xpt_dim1)) - xpt_offset + _P] = stepb
                else:
                    itemp = ((nfm[0] - np) // n[0])
                    jpt = ((nfm[0] - (itemp * n[0])) - n[0])
                    ipt = (jpt + itemp)
                    if (ipt > n[0]):
                        itemp = jpt
                        jpt = (ipt - n[0])
                        ipt = itemp
                    xpt[(nf[0] + (ipt * xpt_dim1)) - xpt_offset + _P] = xpt[((ipt + 1) + (ipt * xpt_dim1)) - xpt_offset + _P]
                    xpt[(nf[0] + (jpt * xpt_dim1)) - xpt_offset + _P] = xpt[((jpt + 1) + (jpt * xpt_dim1)) - xpt_offset + _P]
                i__1 = n[0]
                j = 1
                while (j <= i__1):
                    d__3 = xl[j - 1 + _P]
                    d__4 = (xbase[j - 1 + _P] + xpt[(nf[0] + (j * xpt_dim1)) - xpt_offset + _P])
                    d__1 = _max2(d__3, d__4)
                    d__2 = xu[j - 1 + _P]
                    x[j - 1 + _P] = _min2(d__1, d__2)
                    if (xpt[(nf[0] + (j * xpt_dim1)) - xpt_offset + _P] == sl[j - 1 + _P]):
                        x[j - 1 + _P] = xl[j - 1 + _P]
                    if (xpt[(nf[0] + (j * xpt_dim1)) - xpt_offset + _P] == su[j - 1 + _P]):
                        x[j - 1 + _P] = xu[j - 1 + _P]
                    j = (j + 1)
                stop.nevals += 1
                f = calfun(n[0], x[1 - 1:], calfun_data)
                fval[nf[0] - 1 + _P] = f
                if (nf[0] == 1):
                    fbeg = f
                    kopt[0] = 1
                elif (f < fval[kopt[0] - 1 + _P]):
                    kopt[0] = nf[0]
                if (nf[0] <= ((n[0] << 1) + 1)):
                    if ((nf[0] >= 2) and (nf[0] <= (n[0] + 1))):
                        gopt[nfm[0] - 1 + _P] = _div((f - fbeg), stepa)
                        if (npt[0] < (nf[0] + n[0])):
                            bmat[((nfm[0] * bmat_dim1) + 1) - bmat_offset + _P] = _div((-one), stepa)
                            bmat[(nf[0] + (nfm[0] * bmat_dim1)) - bmat_offset + _P] = _div(one, stepa)
                            bmat[((npt[0] + nfm[0]) + (nfm[0] * bmat_dim1)) - bmat_offset + _P] = ((-half) * rhosq)
                    elif (nf[0] >= (n[0] + 2)):
                        ih = ((nfx * (nfx + 1)) // 2)
                        temp = _div((f - fbeg), stepb)
                        diff = (stepb - stepa)
                        hq[ih - 1 + _P] = _div((two * (temp - gopt[nfx - 1 + _P])), diff)
                        gopt[nfx - 1 + _P] = _div(((gopt[nfx - 1 + _P] * stepb) - (temp * stepa)), diff)
                        if ((stepa * stepb) < zero):
                            if (f < fval[(nf[0] - n[0]) - 1 + _P]):
                                fval[nf[0] - 1 + _P] = fval[(nf[0] - n[0]) - 1 + _P]
                                fval[(nf[0] - n[0]) - 1 + _P] = f
                                if (kopt[0] == nf[0]):
                                    kopt[0] = (nf[0] - n[0])
                                xpt[((nf[0] - n[0]) + (nfx * xpt_dim1)) - xpt_offset + _P] = stepb
                                xpt[(nf[0] + (nfx * xpt_dim1)) - xpt_offset + _P] = stepa
                        bmat[((nfx * bmat_dim1) + 1) - bmat_offset + _P] = _div((-(stepa + stepb)), (stepa * stepb))
                        bmat[(nf[0] + (nfx * bmat_dim1)) - bmat_offset + _P] = _div((-half), xpt[((nf[0] - n[0]) + (nfx * xpt_dim1)) - xpt_offset + _P])
                        bmat[((nf[0] - n[0]) + (nfx * bmat_dim1)) - bmat_offset + _P] = ((-bmat[((nfx * bmat_dim1) + 1) - bmat_offset + _P]) - bmat[(nf[0] + (nfx * bmat_dim1)) - bmat_offset + _P])
                        zmat[((nfx * zmat_dim1) + 1) - zmat_offset + _P] = _div(_sqrt(two), (stepa * stepb))
                        zmat[(nf[0] + (nfx * zmat_dim1)) - zmat_offset + _P] = _div(_sqrt(half), rhosq)
                        zmat[((nf[0] - n[0]) + (nfx * zmat_dim1)) - zmat_offset + _P] = ((-zmat[((nfx * zmat_dim1) + 1) - zmat_offset + _P]) - zmat[(nf[0] + (nfx * zmat_dim1)) - zmat_offset + _P])
                else:
                    ih = (((ipt * (ipt - 1)) // 2) + jpt)
                    zmat[((nfx * zmat_dim1) + 1) - zmat_offset + _P] = recip
                    zmat[(nf[0] + (nfx * zmat_dim1)) - zmat_offset + _P] = recip
                    zmat[((ipt + 1) + (nfx * zmat_dim1)) - zmat_offset + _P] = (-recip)
                    zmat[((jpt + 1) + (nfx * zmat_dim1)) - zmat_offset + _P] = (-recip)
                    temp = (xpt[(nf[0] + (ipt * xpt_dim1)) - xpt_offset + _P] * xpt[(nf[0] + (jpt * xpt_dim1)) - xpt_offset + _P])
                    hq[ih - 1 + _P] = _div((((fbeg - fval[(ipt + 1) - 1 + _P]) - fval[(jpt + 1) - 1 + _P]) + f), temp)
                if nlopt_stop_forced(stop):
                    return -5
                elif (f < stop.minf_max):
                    return 2
                elif nlopt_stop_evals(stop):
                    return 5
                elif nlopt_stop_time(stop):
                    return 6
                if (nf[0] < npt[0]):
                    raise _Goto(50)
                return 1
            return
        except _Goto as _g:
            _cur = _prelim__LABELS[_g.label]

_bobyqb__LABELS = {20: 1, 60: 2, 90: 3, 190: 4, 210: 5, 230: 6, 360: 7, 650: 8, 680: 9, 720: 10}
def bobyqb_(n, npt, x, xl, xu, rhobeg, rhoend, stop, calfun, calfun_data, minf, xbase, xpt, fval, xopt, gopt, hq, pq, bmat, zmat, ndim, sl, su, xnew, xalt, d__, vlag, w):
    adelt = [0.0]
    alpha = [0.0]
    beta = [0.0]
    cauchy = [0.0]
    crvmin = [0.0]
    delta = [0.0]
    denom = [0.0]
    dsq = [0.0]
    errbig = [0.0]
    knew = [0]
    kopt = [0]
    diffc = 0.0
    alpha = [0.0]
    adelt = [0.0]
    ratio = 0.0
    cauchy = [0.0]
    rc = 1
    _cur = 0
    while True:
        try:
            if _cur <= 0:
                zmat_dim1 = npt[0]
                zmat_offset = (1 + zmat_dim1)
                xpt_dim1 = npt[0]
                xpt_offset = (1 + xpt_dim1)
                bmat_dim1 = ndim[0]
                bmat_offset = (1 + bmat_dim1)
                half = 0.5
                one = 1.0
                ten = 10.0
                tenth = 0.1
                two = 2.0
                zero = 0.0
                np = (n[0] + 1)
                nptm = (npt[0] - np)
                nh = ((n[0] * np) // 2)
                rc2 = prelim_(n, npt, x[1 - 1:], xl[1 - 1:], xu[1 - 1:], rhobeg, stop, calfun, calfun_data, xbase[1 - 1:], xpt[xpt_offset - xpt_offset:], fval[1 - 1:], gopt[1 - 1:], hq[1 - 1:], pq[1 - 1:], bmat[bmat_offset - bmat_offset:], zmat[zmat_offset - zmat_offset:], ndim, sl[1 - 1:], su[1 - 1:], kopt)
                xoptsq = zero
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    xopt[i__ - 1 + _P] = xpt[(kopt[0] + (i__ * xpt_dim1)) - xpt_offset + _P]
                    d__1 = xopt[i__ - 1 + _P]
                    xoptsq = (xoptsq + (d__1 * d__1))
                    i__ = (i__ + 1)
                fsave = fval[1 - 1 + _P]
                if (rc2 != 1):
                    rc = rc2
                    raise _Goto(720)
                kbase = 1
                rho = rhobeg[0]
                delta[0] = rho
                nresc = stop.nevals
                ntrits = 0
                diffa = zero
                diffb = zero
                itest = 0
                nfsav = stop.nevals
            if _cur <= 1:
                if (kopt[0] != kbase):
                    ih = 0
                    i__1 = n[0]
                    j = 1
                    while (j <= i__1):
                        i__2 = j
                        i__ = 1
                        while (i__ <= i__2):
                            ih = (ih + 1)
                            if (i__ < j):
                                gopt[j - 1 + _P] = (gopt[j - 1 + _P] + (hq[ih - 1 + _P] * xopt[i__ - 1 + _P]))
                            gopt[i__ - 1 + _P] = (gopt[i__ - 1 + _P] + (hq[ih - 1 + _P] * xopt[j - 1 + _P]))
                            i__ = (i__ + 1)
                        j = (j + 1)
                    if (stop.nevals > npt[0]):
                        i__2 = npt[0]
                        k = 1
                        while (k <= i__2):
                            temp = zero
                            i__1 = n[0]
                            j = 1
                            while (j <= i__1):
                                temp = (temp + (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] * xopt[j - 1 + _P]))
                                j = (j + 1)
                            temp = (pq[k - 1 + _P] * temp)
                            i__1 = n[0]
                            i__ = 1
                            while (i__ <= i__1):
                                gopt[i__ - 1 + _P] = (gopt[i__ - 1 + _P] + (temp * xpt[(k + (i__ * xpt_dim1)) - xpt_offset + _P]))
                                i__ = (i__ + 1)
                            k = (k + 1)
            if _cur <= 2:
                trsbox_(n, npt, xpt[xpt_offset - xpt_offset:], xopt[1 - 1:], gopt[1 - 1:], hq[1 - 1:], pq[1 - 1:], sl[1 - 1:], su[1 - 1:], delta, xnew[1 - 1:], d__[1 - 1:], w[1 - 1:], w[np - 1:], w[(np + n[0]) - 1:], w[(np + (n[0] << 1)) - 1:], w[(np + (n[0] * 3)) - 1:], dsq, crvmin)
                d__1 = delta[0]
                d__2 = _sqrt(dsq[0])
                dnorm = _min2(d__1, d__2)
                if (dnorm < (half * rho)):
                    ntrits = (-1)
                    d__1 = (ten * rho)
                    distsq = (d__1 * d__1)
                    if (stop.nevals <= (nfsav + 2)):
                        raise _Goto(650)
                    d__1 = _max2(diffa, diffb)
                    errbig[0] = _max2(d__1, diffc)
                    frhosq = ((rho * 0.125) * rho)
                    if ((crvmin[0] > zero) and (errbig[0] > (frhosq * crvmin[0]))):
                        raise _Goto(650)
                    bdtol = _div(errbig[0], rho)
                    i__1 = n[0]
                    j = 1
                    while (j <= i__1):
                        bdtest = bdtol
                        if (xnew[j - 1 + _P] == sl[j - 1 + _P]):
                            bdtest = w[j - 1 + _P]
                        if (xnew[j - 1 + _P] == su[j - 1 + _P]):
                            bdtest = (-w[j - 1 + _P])
                        if (bdtest < bdtol):
                            curv = hq[((j + (j * j)) // 2) - 1 + _P]
                            i__2 = npt[0]
                            k = 1
                            while (k <= i__2):
                                d__1 = xpt[(k + (j * xpt_dim1)) - xpt_offset + _P]
                                curv = (curv + (pq[k - 1 + _P] * (d__1 * d__1)))
                                k = (k + 1)
                            bdtest = (bdtest + ((half * curv) * rho))
                            if (bdtest < bdtol):
                                raise _Goto(650)
                        j = (j + 1)
                    raise _Goto(680)
                ntrits = (ntrits + 1)
            if _cur <= 3:
                if (dsq[0] <= (xoptsq * 0.001)):
                    fracsq = (xoptsq * 0.25)
                    sumpq = zero
                    i__1 = npt[0]
                    k = 1
                    while (k <= i__1):
                        sumpq = (sumpq + pq[k - 1 + _P])
                        sum = ((-half) * xoptsq)
                        i__2 = n[0]
                        i__ = 1
                        while (i__ <= i__2):
                            sum = (sum + (xpt[(k + (i__ * xpt_dim1)) - xpt_offset + _P] * xopt[i__ - 1 + _P]))
                            i__ = (i__ + 1)
                        w[(npt[0] + k) - 1 + _P] = sum
                        temp = (fracsq - (half * sum))
                        i__2 = n[0]
                        i__ = 1
                        while (i__ <= i__2):
                            w[i__ - 1 + _P] = bmat[(k + (i__ * bmat_dim1)) - bmat_offset + _P]
                            vlag[i__ - 1 + _P] = ((sum * xpt[(k + (i__ * xpt_dim1)) - xpt_offset + _P]) + (temp * xopt[i__ - 1 + _P]))
                            ip = (npt[0] + i__)
                            i__3 = i__
                            j = 1
                            while (j <= i__3):
                                bmat[(ip + (j * bmat_dim1)) - bmat_offset + _P] = ((bmat[(ip + (j * bmat_dim1)) - bmat_offset + _P] + (w[i__ - 1 + _P] * vlag[j - 1 + _P])) + (vlag[i__ - 1 + _P] * w[j - 1 + _P]))
                                j = (j + 1)
                            i__ = (i__ + 1)
                        k = (k + 1)
                    i__3 = nptm
                    jj = 1
                    while (jj <= i__3):
                        sumz = zero
                        sumw = zero
                        i__2 = npt[0]
                        k = 1
                        while (k <= i__2):
                            sumz = (sumz + zmat[(k + (jj * zmat_dim1)) - zmat_offset + _P])
                            vlag[k - 1 + _P] = (w[(npt[0] + k) - 1 + _P] * zmat[(k + (jj * zmat_dim1)) - zmat_offset + _P])
                            sumw = (sumw + vlag[k - 1 + _P])
                            k = (k + 1)
                        i__2 = n[0]
                        j = 1
                        while (j <= i__2):
                            sum = (((fracsq * sumz) - (half * sumw)) * xopt[j - 1 + _P])
                            i__1 = npt[0]
                            k = 1
                            while (k <= i__1):
                                sum = (sum + (vlag[k - 1 + _P] * xpt[(k + (j * xpt_dim1)) - xpt_offset + _P]))
                                k = (k + 1)
                            w[j - 1 + _P] = sum
                            i__1 = npt[0]
                            k = 1
                            while (k <= i__1):
                                bmat[(k + (j * bmat_dim1)) - bmat_offset + _P] = (bmat[(k + (j * bmat_dim1)) - bmat_offset + _P] + (sum * zmat[(k + (jj * zmat_dim1)) - zmat_offset + _P]))
                                k = (k + 1)
                            j = (j + 1)
                        i__1 = n[0]
                        i__ = 1
                        while (i__ <= i__1):
                            ip = (i__ + npt[0])
                            temp = w[i__ - 1 + _P]
                            i__2 = i__
                            j = 1
                            while (j <= i__2):
                                bmat[(ip + (j * bmat_dim1)) - bmat_offset + _P] = (bmat[(ip + (j * bmat_dim1)) - bmat_offset + _P] + (temp * w[j - 1 + _P]))
                                j = (j + 1)
                            i__ = (i__ + 1)
                        jj = (jj + 1)
                    ih = 0
                    i__2 = n[0]
                    j = 1
                    while (j <= i__2):
                        w[j - 1 + _P] = (((-half) * sumpq) * xopt[j - 1 + _P])
                        i__1 = npt[0]
                        k = 1
                        while (k <= i__1):
                            w[j - 1 + _P] = (w[j - 1 + _P] + (pq[k - 1 + _P] * xpt[(k + (j * xpt_dim1)) - xpt_offset + _P]))
                            xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] = (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] - xopt[j - 1 + _P])
                            k = (k + 1)
                        i__1 = j
                        i__ = 1
                        while (i__ <= i__1):
                            ih = (ih + 1)
                            hq[ih - 1 + _P] = ((hq[ih - 1 + _P] + (w[i__ - 1 + _P] * xopt[j - 1 + _P])) + (xopt[i__ - 1 + _P] * w[j - 1 + _P]))
                            bmat[((npt[0] + i__) + (j * bmat_dim1)) - bmat_offset + _P] = bmat[((npt[0] + j) + (i__ * bmat_dim1)) - bmat_offset + _P]
                            i__ = (i__ + 1)
                        j = (j + 1)
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        xbase[i__ - 1 + _P] = (xbase[i__ - 1 + _P] + xopt[i__ - 1 + _P])
                        xnew[i__ - 1 + _P] = (xnew[i__ - 1 + _P] - xopt[i__ - 1 + _P])
                        sl[i__ - 1 + _P] = (sl[i__ - 1 + _P] - xopt[i__ - 1 + _P])
                        su[i__ - 1 + _P] = (su[i__ - 1 + _P] - xopt[i__ - 1 + _P])
                        xopt[i__ - 1 + _P] = zero
                        i__ = (i__ + 1)
                    xoptsq = zero
                if (ntrits == 0):
                    raise _Goto(210)
                raise _Goto(230)
            if _cur <= 4:
                nfsav = stop.nevals
                kbase = kopt[0]
                rc2 = rescue_(n, npt, xl[1 - 1:], xu[1 - 1:], stop, calfun, calfun_data, xbase[1 - 1:], xpt[xpt_offset - xpt_offset:], fval[1 - 1:], xopt[1 - 1:], gopt[1 - 1:], hq[1 - 1:], pq[1 - 1:], bmat[bmat_offset - bmat_offset:], zmat[zmat_offset - zmat_offset:], ndim, sl[1 - 1:], su[1 - 1:], delta, kopt, vlag[1 - 1:], w[1 - 1:], w[(n[0] + np) - 1:], w[(ndim[0] + np) - 1:])
                xoptsq = zero
                if (kopt[0] != kbase):
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        xopt[i__ - 1 + _P] = xpt[(kopt[0] + (i__ * xpt_dim1)) - xpt_offset + _P]
                        d__1 = xopt[i__ - 1 + _P]
                        xoptsq = (xoptsq + (d__1 * d__1))
                        i__ = (i__ + 1)
                if (rc2 != 1):
                    rc = rc2
                    raise _Goto(720)
                nresc = stop.nevals
                if (nfsav < stop.nevals):
                    nfsav = stop.nevals
                    raise _Goto(20)
                if (ntrits > 0):
                    raise _Goto(60)
            if _cur <= 5:
                altmov_(n, npt, xpt[xpt_offset - xpt_offset:], xopt[1 - 1:], bmat[bmat_offset - bmat_offset:], zmat[zmat_offset - zmat_offset:], ndim, sl[1 - 1:], su[1 - 1:], kopt, knew, adelt, xnew[1 - 1:], xalt[1 - 1:], alpha, cauchy, w[1 - 1:], w[np - 1:], w[(ndim[0] + 1) - 1:])
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    d__[i__ - 1 + _P] = (xnew[i__ - 1 + _P] - xopt[i__ - 1 + _P])
                    i__ = (i__ + 1)
            if _cur <= 6:
                i__1 = npt[0]
                k = 1
                while (k <= i__1):
                    suma = zero
                    sumb = zero
                    sum = zero
                    i__2 = n[0]
                    j = 1
                    while (j <= i__2):
                        suma = (suma + (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] * d__[j - 1 + _P]))
                        sumb = (sumb + (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] * xopt[j - 1 + _P]))
                        sum = (sum + (bmat[(k + (j * bmat_dim1)) - bmat_offset + _P] * d__[j - 1 + _P]))
                        j = (j + 1)
                    w[k - 1 + _P] = (suma * ((half * suma) + sumb))
                    vlag[k - 1 + _P] = sum
                    w[(npt[0] + k) - 1 + _P] = suma
                    k = (k + 1)
                beta[0] = zero
                i__1 = nptm
                jj = 1
                while (jj <= i__1):
                    sum = zero
                    i__2 = npt[0]
                    k = 1
                    while (k <= i__2):
                        sum = (sum + (zmat[(k + (jj * zmat_dim1)) - zmat_offset + _P] * w[k - 1 + _P]))
                        k = (k + 1)
                    beta[0] = (beta[0] - (sum * sum))
                    i__2 = npt[0]
                    k = 1
                    while (k <= i__2):
                        vlag[k - 1 + _P] = (vlag[k - 1 + _P] + (sum * zmat[(k + (jj * zmat_dim1)) - zmat_offset + _P]))
                        k = (k + 1)
                    jj = (jj + 1)
                dsq[0] = zero
                bsum = zero
                dx = zero
                i__2 = n[0]
                j = 1
                while (j <= i__2):
                    d__1 = d__[j - 1 + _P]
                    dsq[0] = (dsq[0] + (d__1 * d__1))
                    sum = zero
                    i__1 = npt[0]
                    k = 1
                    while (k <= i__1):
                        sum = (sum + (w[k - 1 + _P] * bmat[(k + (j * bmat_dim1)) - bmat_offset + _P]))
                        k = (k + 1)
                    bsum = (bsum + (sum * d__[j - 1 + _P]))
                    jp = (npt[0] + j)
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        sum = (sum + (bmat[(jp + (i__ * bmat_dim1)) - bmat_offset + _P] * d__[i__ - 1 + _P]))
                        i__ = (i__ + 1)
                    vlag[jp - 1 + _P] = sum
                    bsum = (bsum + (sum * d__[j - 1 + _P]))
                    dx = (dx + (d__[j - 1 + _P] * xopt[j - 1 + _P]))
                    j = (j + 1)
                beta[0] = ((((dx * dx) + (dsq[0] * (((xoptsq + dx) + dx) + (half * dsq[0])))) + beta[0]) - bsum)
                vlag[kopt[0] - 1 + _P] = (vlag[kopt[0] - 1 + _P] + one)
                if (ntrits == 0):
                    d__1 = vlag[knew[0] - 1 + _P]
                    denom[0] = ((d__1 * d__1) + (alpha[0] * beta[0]))
                    if ((denom[0] < cauchy[0]) and (cauchy[0] > zero)):
                        i__2 = n[0]
                        i__ = 1
                        while (i__ <= i__2):
                            xnew[i__ - 1 + _P] = xalt[i__ - 1 + _P]
                            d__[i__ - 1 + _P] = (xnew[i__ - 1 + _P] - xopt[i__ - 1 + _P])
                            i__ = (i__ + 1)
                        cauchy[0] = zero
                        raise _Goto(230)
                    d__1 = vlag[knew[0] - 1 + _P]
                    if (denom[0] <= (half * (d__1 * d__1))):
                        if (stop.nevals > nresc):
                            raise _Goto(190)
                        rc = -4
                        raise _Goto(720)
                else:
                    delsq = (delta[0] * delta[0])
                    scaden = zero
                    biglsq = zero
                    knew[0] = 0
                    i__2 = npt[0]
                    k = 1
                    while (k <= i__2):
                        try:
                            if (k == kopt[0]):
                                raise _Skip(350)
                            hdiag = zero
                            i__1 = nptm
                            jj = 1
                            while (jj <= i__1):
                                d__1 = zmat[(k + (jj * zmat_dim1)) - zmat_offset + _P]
                                hdiag = (hdiag + (d__1 * d__1))
                                jj = (jj + 1)
                            d__1 = vlag[k - 1 + _P]
                            den = ((beta[0] * hdiag) + (d__1 * d__1))
                            distsq = zero
                            i__1 = n[0]
                            j = 1
                            while (j <= i__1):
                                d__1 = (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] - xopt[j - 1 + _P])
                                distsq = (distsq + (d__1 * d__1))
                                j = (j + 1)
                            d__3 = _div(distsq, delsq)
                            d__1 = one
                            d__2 = (d__3 * d__3)
                            temp = _max2(d__1, d__2)
                            if ((temp * den) > scaden):
                                scaden = (temp * den)
                                knew[0] = k
                                denom[0] = den
                            d__3 = vlag[k - 1 + _P]
                            d__1 = biglsq
                            d__2 = (temp * (d__3 * d__3))
                            biglsq = _max2(d__1, d__2)
                            pass
                        except _Skip as _s:
                            if _s.label != 350:
                                raise
                        pass
                        k = (k + 1)
                    if (scaden <= (half * biglsq)):
                        if (stop.nevals > nresc):
                            raise _Goto(190)
                        rc = -4
                        raise _Goto(720)
            if _cur <= 7:
                i__2 = n[0]
                i__ = 1
                while (i__ <= i__2):
                    d__3 = xl[i__ - 1 + _P]
                    d__4 = (xbase[i__ - 1 + _P] + xnew[i__ - 1 + _P])
                    d__1 = _max2(d__3, d__4)
                    d__2 = xu[i__ - 1 + _P]
                    x[i__ - 1 + _P] = _min2(d__1, d__2)
                    if (xnew[i__ - 1 + _P] == sl[i__ - 1 + _P]):
                        x[i__ - 1 + _P] = xl[i__ - 1 + _P]
                    if (xnew[i__ - 1 + _P] == su[i__ - 1 + _P]):
                        x[i__ - 1 + _P] = xu[i__ - 1 + _P]
                    i__ = (i__ + 1)
                if nlopt_stop_forced(stop):
                    rc = -5
                elif nlopt_stop_evals(stop):
                    rc = 5
                elif nlopt_stop_time(stop):
                    rc = 6
                if (rc != 1):
                    raise _Goto(720)
                stop.nevals += 1
                f = calfun(n[0], x[1 - 1:], calfun_data)
                if (ntrits == (-1)):
                    fsave = f
                    rc = 4
                    if (fsave < fval[kopt[0] - 1 + _P]):
                        minf[0] = f
                        return rc
                    raise _Goto(720)
                if (f < stop.minf_max):
                    minf[0] = f
                    return 2
                fopt = fval[kopt[0] - 1 + _P]
                vquad = zero
                ih = 0
                i__2 = n[0]
                j = 1
                while (j <= i__2):
                    vquad = (vquad + (d__[j - 1 + _P] * gopt[j - 1 + _P]))
                    i__1 = j
                    i__ = 1
                    while (i__ <= i__1):
                        ih = (ih + 1)
                        temp = (d__[i__ - 1 + _P] * d__[j - 1 + _P])
                        if (i__ == j):
                            temp = (half * temp)
                        vquad = (vquad + (hq[ih - 1 + _P] * temp))
                        i__ = (i__ + 1)
                    j = (j + 1)
                i__1 = npt[0]
                k = 1
                while (k <= i__1):
                    d__1 = w[(npt[0] + k) - 1 + _P]
                    vquad = (vquad + ((half * pq[k - 1 + _P]) * (d__1 * d__1)))
                    k = (k + 1)
                diff = ((f - fopt) - vquad)
                diffc = diffb
                diffb = diffa
                diffa = abs(diff)
                if (dnorm > rho):
                    nfsav = stop.nevals
                if (ntrits > 0):
                    if (vquad >= zero):
                        rc = -4
                        raise _Goto(720)
                    ratio = _div((f - fopt), vquad)
                    if (ratio <= tenth):
                        d__1 = (half * delta[0])
                        delta[0] = _min2(d__1, dnorm)
                    elif (ratio <= 0.7):
                        d__1 = (half * delta[0])
                        delta[0] = _max2(d__1, dnorm)
                    else:
                        d__1 = (half * delta[0])
                        d__2 = (dnorm + dnorm)
                        delta[0] = _max2(d__1, d__2)
                    if (delta[0] <= (rho * 1.5)):
                        delta[0] = rho
                    if (f < fopt):
                        ksav = knew[0]
                        densav = denom[0]
                        delsq = (delta[0] * delta[0])
                        scaden = zero
                        biglsq = zero
                        knew[0] = 0
                        i__1 = npt[0]
                        k = 1
                        while (k <= i__1):
                            hdiag = zero
                            i__2 = nptm
                            jj = 1
                            while (jj <= i__2):
                                d__1 = zmat[(k + (jj * zmat_dim1)) - zmat_offset + _P]
                                hdiag = (hdiag + (d__1 * d__1))
                                jj = (jj + 1)
                            d__1 = vlag[k - 1 + _P]
                            den = ((beta[0] * hdiag) + (d__1 * d__1))
                            distsq = zero
                            i__2 = n[0]
                            j = 1
                            while (j <= i__2):
                                d__1 = (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] - xnew[j - 1 + _P])
                                distsq = (distsq + (d__1 * d__1))
                                j = (j + 1)
                            d__3 = _div(distsq, delsq)
                            d__1 = one
                            d__2 = (d__3 * d__3)
                            temp = _max2(d__1, d__2)
                            if ((temp * den) > scaden):
                                scaden = (temp * den)
                                knew[0] = k
                                denom[0] = den
                            d__3 = vlag[k - 1 + _P]
                            d__1 = biglsq
                            d__2 = (temp * (d__3 * d__3))
                            biglsq = _max2(d__1, d__2)
                            k = (k + 1)
                        if (scaden <= (half * biglsq)):
                            knew[0] = ksav
                            denom[0] = densav
                update_(n, npt, bmat[bmat_offset - bmat_offset:], zmat[zmat_offset - zmat_offset:], ndim, vlag[1 - 1:], beta, denom, knew, w[1 - 1:])
                ih = 0
                pqold = pq[knew[0] - 1 + _P]
                pq[knew[0] - 1 + _P] = zero
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    temp = (pqold * xpt[(knew[0] + (i__ * xpt_dim1)) - xpt_offset + _P])
                    i__2 = i__
                    j = 1
                    while (j <= i__2):
                        ih = (ih + 1)
                        hq[ih - 1 + _P] = (hq[ih - 1 + _P] + (temp * xpt[(knew[0] + (j * xpt_dim1)) - xpt_offset + _P]))
                        j = (j + 1)
                    i__ = (i__ + 1)
                i__2 = nptm
                jj = 1
                while (jj <= i__2):
                    temp = (diff * zmat[(knew[0] + (jj * zmat_dim1)) - zmat_offset + _P])
                    i__1 = npt[0]
                    k = 1
                    while (k <= i__1):
                        pq[k - 1 + _P] = (pq[k - 1 + _P] + (temp * zmat[(k + (jj * zmat_dim1)) - zmat_offset + _P]))
                        k = (k + 1)
                    jj = (jj + 1)
                fval[knew[0] - 1 + _P] = f
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    xpt[(knew[0] + (i__ * xpt_dim1)) - xpt_offset + _P] = xnew[i__ - 1 + _P]
                    w[i__ - 1 + _P] = bmat[(knew[0] + (i__ * bmat_dim1)) - bmat_offset + _P]
                    i__ = (i__ + 1)
                i__1 = npt[0]
                k = 1
                while (k <= i__1):
                    suma = zero
                    i__2 = nptm
                    jj = 1
                    while (jj <= i__2):
                        suma = (suma + (zmat[(knew[0] + (jj * zmat_dim1)) - zmat_offset + _P] * zmat[(k + (jj * zmat_dim1)) - zmat_offset + _P]))
                        jj = (jj + 1)
                    if nlopt_isinf(suma):
                        rc = -4
                        raise _Goto(720)
                    sumb = zero
                    i__2 = n[0]
                    j = 1
                    while (j <= i__2):
                        sumb = (sumb + (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] * xopt[j - 1 + _P]))
                        j = (j + 1)
                    temp = (suma * sumb)
                    i__2 = n[0]
                    i__ = 1
                    while (i__ <= i__2):
                        w[i__ - 1 + _P] = (w[i__ - 1 + _P] + (temp * xpt[(k + (i__ * xpt_dim1)) - xpt_offset + _P]))
                        i__ = (i__ + 1)
                    k = (k + 1)
                i__2 = n[0]
                i__ = 1
                while (i__ <= i__2):
                    gopt[i__ - 1 + _P] = (gopt[i__ - 1 + _P] + (diff * w[i__ - 1 + _P]))
                    i__ = (i__ + 1)
                if (f < fopt):
                    kopt[0] = knew[0]
                    xoptsq = zero
                    ih = 0
                    i__2 = n[0]
                    j = 1
                    while (j <= i__2):
                        xopt[j - 1 + _P] = xnew[j - 1 + _P]
                        d__1 = xopt[j - 1 + _P]
                        xoptsq = (xoptsq + (d__1 * d__1))
                        i__1 = j
                        i__ = 1
                        while (i__ <= i__1):
                            ih = (ih + 1)
                            if (i__ < j):
                                gopt[j - 1 + _P] = (gopt[j - 1 + _P] + (hq[ih - 1 + _P] * d__[i__ - 1 + _P]))
                            gopt[i__ - 1 + _P] = (gopt[i__ - 1 + _P] + (hq[ih - 1 + _P] * d__[j - 1 + _P]))
                            i__ = (i__ + 1)
                        j = (j + 1)
                    i__1 = npt[0]
                    k = 1
                    while (k <= i__1):
                        temp = zero
                        i__2 = n[0]
                        j = 1
                        while (j <= i__2):
                            temp = (temp + (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] * d__[j - 1 + _P]))
                            j = (j + 1)
                        temp = (pq[k - 1 + _P] * temp)
                        i__2 = n[0]
                        i__ = 1
                        while (i__ <= i__2):
                            gopt[i__ - 1 + _P] = (gopt[i__ - 1 + _P] + (temp * xpt[(k + (i__ * xpt_dim1)) - xpt_offset + _P]))
                            i__ = (i__ + 1)
                        k = (k + 1)
                    if nlopt_stop_ftol(stop, f, fopt):
                        rc = 3
                        raise _Goto(720)
                if (ntrits > 0):
                    i__2 = npt[0]
                    k = 1
                    while (k <= i__2):
                        vlag[k - 1 + _P] = (fval[k - 1 + _P] - fval[kopt[0] - 1 + _P])
                        w[k - 1 + _P] = zero
                        k = (k + 1)
                    i__2 = nptm
                    j = 1
                    while (j <= i__2):
                        sum = zero
                        i__1 = npt[0]
                        k = 1
                        while (k <= i__1):
                            sum = (sum + (zmat[(k + (j * zmat_dim1)) - zmat_offset + _P] * vlag[k - 1 + _P]))
                            k = (k + 1)
                        i__1 = npt[0]
                        k = 1
                        while (k <= i__1):
                            w[k - 1 + _P] = (w[k - 1 + _P] + (sum * zmat[(k + (j * zmat_dim1)) - zmat_offset + _P]))
                            k = (k + 1)
                        j = (j + 1)
                    i__1 = npt[0]
                    k = 1
                    while (k <= i__1):
                        sum = zero
                        i__2 = n[0]
                        j = 1
                        while (j <= i__2):
                            sum = (sum + (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] * xopt[j - 1 + _P]))
                            j = (j + 1)
                        w[(k + npt[0]) - 1 + _P] = w[k - 1 + _P]
                        w[k - 1 + _P] = (sum * w[k - 1 + _P])
                        k = (k + 1)
                    gqsq = zero
                    gisq = zero
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        sum = zero
                        i__2 = npt[0]
                        k = 1
                        while (k <= i__2):
                            sum = ((sum + (bmat[(k + (i__ * bmat_dim1)) - bmat_offset + _P] * vlag[k - 1 + _P])) + (xpt[(k + (i__ * xpt_dim1)) - xpt_offset + _P] * w[k - 1 + _P]))
                            k = (k + 1)
                        if (xopt[i__ - 1 + _P] == sl[i__ - 1 + _P]):
                            d__2 = zero
                            d__3 = gopt[i__ - 1 + _P]
                            d__1 = _min2(d__2, d__3)
                            gqsq = (gqsq + (d__1 * d__1))
                            d__1 = _min2(zero, sum)
                            gisq = (gisq + (d__1 * d__1))
                        elif (xopt[i__ - 1 + _P] == su[i__ - 1 + _P]):
                            d__2 = zero
                            d__3 = gopt[i__ - 1 + _P]
                            d__1 = _max2(d__2, d__3)
                            gqsq = (gqsq + (d__1 * d__1))
                            d__1 = _max2(zero, sum)
                            gisq = (gisq + (d__1 * d__1))
                        else:
                            d__1 = gopt[i__ - 1 + _P]
                            gqsq = (gqsq + (d__1 * d__1))
                            gisq = (gisq + (sum * sum))
                        vlag[(npt[0] + i__) - 1 + _P] = sum
                        i__ = (i__ + 1)
                    itest = (itest + 1)
                    if (gqsq < (ten * gisq)):
                        itest = 0
                    if (itest >= 3):
                        i__1 = int(_max2(npt[0], nh))
                        i__ = 1
                        while (i__ <= i__1):
                            if (i__ <= n[0]):
                                gopt[i__ - 1 + _P] = vlag[(npt[0] + i__) - 1 + _P]
                            if (i__ <= npt[0]):
                                pq[i__ - 1 + _P] = w[(npt[0] + i__) - 1 + _P]
                            if (i__ <= nh):
                                hq[i__ - 1 + _P] = zero
                            itest = 0
                            i__ = (i__ + 1)
                if (ntrits == 0):
                    raise _Goto(60)
                if (f <= (fopt + (tenth * vquad))):
                    raise _Goto(60)
                d__3 = (two * delta[0])
                d__4 = (ten * rho)
                d__1 = (d__3 * d__3)
                d__2 = (d__4 * d__4)
                distsq = _max2(d__1, d__2)
            if _cur <= 8:
                knew[0] = 0
                i__1 = npt[0]
                k = 1
                while (k <= i__1):
                    sum = zero
                    i__2 = n[0]
                    j = 1
                    while (j <= i__2):
                        d__1 = (xpt[(k + (j * xpt_dim1)) - xpt_offset + _P] - xopt[j - 1 + _P])
                        sum = (sum + (d__1 * d__1))
                        j = (j + 1)
                    if (sum > distsq):
                        knew[0] = k
                        distsq = sum
                    k = (k + 1)
                if (knew[0] > 0):
                    dist = _sqrt(distsq)
                    if (ntrits == (-1)):
                        d__1 = (tenth * delta[0])
                        d__2 = (half * dist)
                        delta[0] = _min2(d__1, d__2)
                        if (delta[0] <= (rho * 1.5)):
                            delta[0] = rho
                    ntrits = 0
                    d__2 = (tenth * dist)
                    d__1 = _min2(d__2, delta[0])
                    adelt[0] = _max2(d__1, rho)
                    dsq[0] = (adelt[0] * adelt[0])
                    raise _Goto(90)
                if (ntrits == (-1)):
                    raise _Goto(680)
                if (ratio > zero):
                    raise _Goto(60)
                if (_max2(delta[0], dnorm) > rho):
                    raise _Goto(60)
            if _cur <= 9:
                if (rho > rhoend[0]):
                    delta[0] = (half * rho)
                    ratio = _div(rho, rhoend[0])
                    if (ratio <= 16.0):
                        rho = rhoend[0]
                    elif (ratio <= 250.0):
                        rho = (_sqrt(ratio) * rhoend[0])
                    else:
                        rho = (tenth * rho)
                    delta[0] = _max2(delta[0], rho)
                    ntrits = 0
                    nfsav = stop.nevals
                    raise _Goto(60)
                if (ntrits == (-1)):
                    raise _Goto(360)
            if _cur <= 10:
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    d__3 = xl[i__ - 1 + _P]
                    d__4 = (xbase[i__ - 1 + _P] + xopt[i__ - 1 + _P])
                    d__1 = _max2(d__3, d__4)
                    d__2 = xu[i__ - 1 + _P]
                    x[i__ - 1 + _P] = _min2(d__1, d__2)
                    if (xopt[i__ - 1 + _P] == sl[i__ - 1 + _P]):
                        x[i__ - 1 + _P] = xl[i__ - 1 + _P]
                    if (xopt[i__ - 1 + _P] == su[i__ - 1 + _P]):
                        x[i__ - 1 + _P] = xu[i__ - 1 + _P]
                    i__ = (i__ + 1)
                f = fval[kopt[0] - 1 + _P]
                minf[0] = f
                return rc
            return
        except _Goto as _g:
            _cur = _bobyqb__LABELS[_g.label]



# ---------------------------------------------------------------------------------------------------------------
# hand translation: bobyqa() of bobyqa.c, nlopt_compute_rescaling / rescale / unscale (rescale.c)
# ---------------------------------------------------------------------------------------------------------------
def _compute_rescaling(n, dx):
    s = np.ones(n)
    if n == 1:
        return s
    i = 1
    while i < n and dx[i] == dx[i - 1]:
        i += 1
    if i < n:                # unequal initial steps, rescale to make equal to dx[0]
        for i in range(1, n):
            s[i] = dx[i] / dx[0]
    return s


def bobyqa(n, npt, x, xl, xu, dx, stop, f):
    """NLopt's bobyqa(): returns (nlopt_result, minf).  x (numpy, length n) is overwritten with the solution."""
    n_c, npt_c = [n], [npt]
    minf = [0.0]
    s = _compute_rescaling(n, dx)
    for j in range(n):
        if s[j] == 0 or not (abs(s[j]) <= 1.7976931348623157e308):
            return NLOPT_INVALID_ARGS, minf[0]
    x[:] = x / s                       # nlopt_rescale(n, s, x, x)
    xs = np.zeros(n)
    sxl = np.asarray(xl, float) / s
    sxu = np.asarray(xu, float) / s
    for i in range(n):                 # nlopt_reorder_bounds
        if sxl[i] > sxu[i]:
            sxl[i], sxu[i] = sxu[i], sxl[i]
    rhobeg = [abs(dx[0] / s[0])]       # equals all other dx[i] after rescaling
    rhoend = [stop.xtol_rel * rhobeg[0]]
    if stop.xtol_abs is not None:
        for j in range(n):
            if rhoend[0] < stop.xtol_abs[j] / abs(s[j]):
                rhoend[0] = stop.xtol_abs[j] / abs(s[j])
    np_ = n + 1
    if npt < n + 2 or npt > (n + 2) * np_ // 2:
        return NLOPT_INVALID_ARGS, minf[0]
    ndim = npt + n
    ixb = 1
    ixp = ixb + n
    ifv = ixp + n * npt
    ixo = ifv + npt
    igo = ixo + n
    ihq = igo + n
    ipq = ihq + n * np_ // 2
    ibmat = ipq + npt
    izmat = ibmat + ndim * n
    isl = izmat + npt * (npt - np_)
    isu = isl + n
    ixn = isu + n
    ixa = ixn + n
    id_ = ixa + n
    ivl = id_ + n
    iw = ivl + ndim
    w0 = np.zeros((npt + 5) * (npt + n) + 3 * n * (n + 5) // 2)
    # w = w0 - 1 in C: w[i] is w0[i - 1]; the loop below uses 1-based j on xu, xl, x (each shifted by --)
    for j in range(1, n + 1):
        temp = sxu[j - 1] - sxl[j - 1]
        if temp < rhobeg[0] + rhobeg[0]:
            return NLOPT_INVALID_ARGS, minf[0]     # insufficient space between the bounds
        jsl = isl + j - 1
        jsu = jsl + n
        w0[jsl - 1] = sxl[j - 1] - x[j - 1]
        w0[jsu - 1] = sxu[j - 1] - x[j - 1]
        if w0[jsl - 1] >= -rhobeg[0]:
            if w0[jsl - 1] >= 0.0:
                x[j - 1] = sxl[j - 1]
                w0[jsl - 1] = 0.0
                w0[jsu - 1] = temp
            else:
                x[j - 1] = sxl[j - 1] + rhobeg[0]
                w0[jsl - 1] = -rhobeg[0]
                d1 = sxu[j - 1] - x[j - 1]
                w0[jsu - 1] = _max2(d1, rhobeg[0])
        elif w0[jsu - 1] <= rhobeg[0]:
            if w0[jsu - 1] <= 0.0:
                x[j - 1] = sxu[j - 1]
                w0[jsl - 1] = -temp
                w0[jsu - 1] = 0.0
            else:
                x[j - 1] = sxu[j - 1] - rhobeg[0]
                d1 = sxl[j - 1] - x[j - 1]
                d2 = -rhobeg[0]
                w0[jsl - 1] = _min2(d1, d2)
                w0[jsu - 1] = rhobeg[0]

    def rescale_fun(nn, xv, data):     # rescale_fun of bobyqa.c: nlopt_unscale then the user function
        xs[:] = xv[_P:_P + nn] * s
        return f(xs.copy())

    _pad = np.zeros(2 * _P)
    xP = np.concatenate((_pad[:_P], x, _pad[_P:]))          # views start _P elements before the C pointer
    xlP = np.concatenate((_pad[:_P], sxl, _pad[_P:]))
    xuP = np.concatenate((_pad[:_P], sxu, _pad[_P:]))
    W = np.zeros(len(w0) + 2 * _P)
    W[_P:_P + len(w0)] = w0
    ret = bobyqb_(n_c, npt_c, xP, xlP, xuP, rhobeg, rhoend, stop, rescale_fun, None, minf,
                  W[ixb - 1:], W[ixp - 1:], W[ifv - 1:], W[ixo - 1:], W[igo - 1:], W[ihq - 1:], W[ipq - 1:],
                  W[ibmat - 1:], W[izmat - 1:], [ndim], W[isl - 1:], W[isu - 1:], W[ixn - 1:], W[ixa - 1:],
                  W[id_ - 1:], W[ivl - 1:], W[iw - 1:])
    x[:] = xP[_P:_P + n]
    x[:] = x * s                       # nlopt_unscale(n, s, x, x)
    return ret, minf[0]


def _default_initial_step(x, lb, ub):
    """nlopt_set_default_initial_step (src/api/options.c)."""
    n = len(x)
    dx = np.zeros(n)
    for i in range(n):
        step = HUGE_VAL
        if not nlopt_isinf(ub[i]) and not nlopt_isinf(lb[i]) and (ub[i] - lb[i]) * 0.25 < step and ub[i] > lb[i]:
            step = (ub[i] - lb[i]) * 0.25
        if not nlopt_isinf(ub[i]) and ub[i] - x[i] < step and ub[i] > x[i]:
            step = (ub[i] - x[i]) * 0.75
        if not nlopt_isinf(lb[i]) and x[i] - lb[i] < step and x[i] > lb[i]:
            step = (x[i] - lb[i]) * 0.75
        if nlopt_isinf(step):
            if not nlopt_isinf(ub[i]) and abs(ub[i] - x[i]) < abs(step):
                step = (ub[i] - x[i]) * 1.1
            if not nlopt_isinf(lb[i]) and abs(x[i] - lb[i]) < abs(step):
                step = (x[i] - lb[i]) * 1.1
        if nlopt_isinf(step) or step == 0.0 or (step != 0.0 and abs(step) < 2.2250738585072014e-308):
            step = x[i]
        if nlopt_isinf(step) or step == 0.0:
            step = 1.0
        dx[i] = step
    return dx


def nlopt_bobyqa(x0, fun, lb=None, ub=None, xtol_rel=0.0, ftol_rel=0.0, ftol_abs=0.0, xtol_abs=None, maxeval=0,
                 stopval=-math.inf, dx=None):
    """nlopt_optimize() for NLOPT_LN_BOBYQA (no constraints, minimisation): returns (status, x, minf, numevals)."""
    x = np.array(x0, dtype=float)
    n = len(x)
    lb = np.full(n, -HUGE_VAL) if lb is None else np.asarray(lb, float)
    ub = np.full(n, HUGE_VAL) if ub is None else np.asarray(ub, float)
    for i in range(n):
        if lb[i] > ub[i] or x[i] < lb[i] or x[i] > ub[i]:
            return NLOPT_INVALID_ARGS, x, HUGE_VAL, 0
    stop = _Stop(n, stopval, ftol_rel, ftol_abs, xtol_rel, None if xtol_abs is None else np.asarray(xtol_abs, float), maxeval)
    dx = _default_initial_step(x, lb, ub) if dx is None else np.asarray(dx, float)
    with np.errstate(all="ignore"):
        ret, minf = bobyqa(n, 2 * n + 1, x, lb, ub, dx, stop, fun)
    return ret, x, minf, stop.nevals


def nloptr_bobyqa(x0, fun, lb=None, ub=None, opts=None):
    """nloptr::nloptr(x0, fun, lb, ub, opts = list(algorithm = "NLOPT_LN_BOBYQA", ...)) for this algorithm.  The R function
    evaluates the objective twice at x0 before NLopt starts (is.list(eval_f(x0)) and is.nloptr()); the defaults of
    nloptr.get.default.options are xtol_rel 1e-4, ftol_rel 0, ftol_abs 0, xtol_abs rep(0, n), maxeval 100, stopval -Inf.
    Returns dict(status, solution, objective, iterations)."""
    opts = dict(opts or {})
    x0 = np.array(x0, dtype=float)
    n = len(x0)
    lbc = np.full(n, -HUGE_VAL) if lb is None else np.asarray(lb, float)      # is.nloptr(): the checks run in this order
    ubc = np.full(n, HUGE_VAL) if ub is None else np.asarray(ub, float)
    fun(x0.copy())                     # nloptr(): is.list(eval_f(x0, ...)), before any check
    if np.isnan(x0).any():
        raise ValueError("x0 contains NA")
    if (x0 < lbc).any():
        raise ValueError("at least one element in x0 < lb")
    if (x0 > ubc).any():
        raise ValueError("at least one element in x0 > ub")
    f0 = fun(x0.copy())                # is.nloptr(): f0 <- eval_f(x0)
    if f0 != f0:
        raise ValueError("objective in x0 returns NA")
    xtol_abs = opts.get("xtol_abs", np.zeros(n))
    status, x, minf, nev = nlopt_bobyqa(
        x0, fun, lb, ub, xtol_rel=opts.get("xtol_rel", 1e-4), ftol_rel=opts.get("ftol_rel", 0.0),
        ftol_abs=opts.get("ftol_abs", 0.0), xtol_abs=xtol_abs, maxeval=int(opts.get("maxeval", 100)),
        stopval=opts.get("stopval", -math.inf))
    return dict(status=status, solution=x, objective=minf, iterations=nev)
