# SPDX-License-Identifier: GPL-2.0-or-later
#
# The penalised iteratively reweighted least squares of lme4 2.0-1 (src/predModule.cpp: merPredD; src/respModule.cpp:
# glmResp; src/glmFamily.cpp; src/external.cpp: pwrssUpdate, internal_glmerWrkIter, glmerLaplace, glmerAGQ), GPL (>= 2),
# Copyright (C) the lme4 authors, as the CRAN binary of lme4 2.0-1 for R 4.6 on arm64 macOS computes it: Eigen 3.4.0
# (RcppEigen 0.3.4.0.2) without vectorisation of double (scalar kernels; clang contracts a*b+c inside one C++ expression
# into one fused multiply-add) and the simplicial LL' factorisation of CHOLMOD (Matrix 1.7-5).  Written for this
# package in Python; no lme4 code is called.
"""lme4's deviance functions for glmer(), operation for operation.

R's glmer() is a sequence of floating-point operations whose result depends on the last bit of every intermediate
value: its first optimiser (bobyqa) and its second (lme4's Nelder-Mead) take different steps when a function value
differs by one unit in the last place.  This module reproduces the arithmetic of the compiled lme4 code in the same
order, so that the deviance at a given parameter vector is bit-for-bit lme4's on the platform the R oracle ran on
(R 4.6.0, arm64 macOS, CRAN binaries).  Where the order of floating-point operations was taken from (all read from
the disassembly of lme4.so with its debug symbols, and from the Eigen 3.4.0 headers that it was compiled with):

* Eigen's double kernels are scalar in this build (packet size 1): every dense dot product, matrix-vector and
  matrix-matrix product is a plain left-to-right sum of rounded products (``_dot``), started from the first product,
  and ``dst += alpha * acc`` with alpha = +-1.  The sparse-dense products (``res(i) += v * x(j)``, one expression) and
  ``updateLamtUt`` are fused multiply-adds (``math.fma``), as is the inner product of Eigen's ``triangular_solve_matrix``.
* CHOLMOD factorises ``A = LamtUt LamtUt' + I`` (permuted) row by row: ``X[i] += A(i,t) F(t,k)`` (fused) over the
  observations t, then ``+ 1``, then the triangular solve of the row and ``L(k,k) = sqrt(dk)``.
* The family functions: plogis / dlogis / exp with lme4's clamps at DBL_EPSILON; the aic() of the family sums R's
  dbinom() / dpois() (R 4.6.0 nmath, metafor.r_sample and metafor._nmath_gamma) in the order of the observations with
  ``ans = fma(wt / m, d, ans)``.

Supported: binomial (logit link) and Poisson (log link) families, random-effects terms whose factor ``L`` has at most
one off-diagonal entry per row (one scalar term, or the 2 x 2 blocks of ``(group || study)`` and ``(group | study)``).
"""

import functools
import math

import numpy as np

from ._fma import fma
from . import r_sample as _rs
from . import _nmath_gamma as _ng

_EPS = 2.220446049250313e-16          # DBL_EPSILON
_ONE_M_EPS = 1.0 - _EPS
_M_LN_2PI = 1.837877066409345483560659472811
_SQRT2PI = math.sqrt(2.0 * math.pi)             # lme4: static sqrt2pi = std::sqrt(2. * PI), set at load time


def _dot(a, b):
    """Eigen's scalar dot product / GEMV row: ((a0 b0 + a1 b1) + a2 b2) + ..., each product rounded."""
    n = len(a)
    if n == 0:
        return 0.0
    s = 0.0 + float(a[0]) * float(b[0])
    for i in range(1, n):
        s = s + float(a[i]) * float(b[i])
    return s


def _seqsum(a):
    """Eigen redux sum (scalar): a0 + a1 + a2 + ... left to right."""
    n = len(a)
    if n == 0:
        return 0.0
    s = float(a[0])
    for i in range(1, n):
        s = s + float(a[i])
    return s


def _acc(P, split):
    """Accumulator of Eigen's scalar gebp kernel over the depth (axis 0) of rounded products P: with ``split`` (the
    1pX4 micro kernel: a full group of 4 result columns) even and odd k of the depth peeled by 8 go to two
    accumulators that are added before the remaining k; otherwise (1pX1) left to right."""
    d = P.shape[0]
    if d == 0:
        return np.zeros(P.shape[1:])
    if not split:
        return np.add.accumulate(P, axis=0)[-1]
    pk = (d // 8) * 8
    if pk == 0:
        return np.add.accumulate(P, axis=0)[-1]
    C = np.add.accumulate(P[0:pk:2], axis=0)[-1]
    D = np.add.accumulate(P[1:pk:2], axis=0)[-1]
    C = C + D
    for k in range(pk, d):
        C = C + P[k]
    return C


@functools.lru_cache(maxsize=None)
def _split_cols(size):
    """For the triangular rank update of Eigen 3.4 (general_matrix_matrix_triangular_product, mr = 1, nr = 4, block
    size 4, mc = 4 * floor(size / 4) when size > 4): which result entries (i <= j, upper; or i >= j, lower) come from a
    1pX4 kernel call (split accumulators).  Returns a boolean size x size matrix S with S[i, j] for i <= j (upper)."""
    S = np.zeros((size, size), bool)
    mc = size
    if mc > 4:
        mc = (mc // 4) * 4
    for i2 in range(0, size, mc):
        amc = min(i2 + mc, size) - i2
        for j in range(0, amc, 4):
            bs = min(4, amc - j)
            full = bs == 4
            for c in range(bs):                       # rows above the diagonal block (gebp_kernel1, cols = bs)
                for r in range(0, j):
                    S[i2 + r, i2 + j + c] = full
            for c in range(bs):                       # diagonal buffer (rows = cols = bs)
                for r in range(0, c + 1):
                    S[i2 + j + r, i2 + j + c] = full
        ncols = size - (i2 + amc)                     # gebp right of the block: groups of 4 columns
        for c in range(ncols):
            full = c < (ncols // 4) * 4
            for r in range(amc):
                S[i2 + r, i2 + amc + c] = full
    return S


def _gram_upper(A):
    """selfadjointView<Upper>().rankUpdate(A'): G(i, j) = sum_k A(k, i) A(k, j) as Eigen accumulates it; returned
    as the full symmetric matrix (the lower part mirrors the upper one, as LLT::compute(SelfAdjointView) does)."""
    d, n = A.shape
    P = A[:, :, None] * A[:, None, :]
    G1 = _acc(P, True)
    G0 = _acc(P, False)
    S = _split_cols(n)
    G = np.where(S, G1, G0) if S.any() else G0
    G = np.triu(G)
    return G + np.triu(G, 1).T


_vfma = np.frompyfunc(fma, 3, 1)


def _rowdot(A, x):
    """Eigen's GEMV rows (scalar): for every row r of A, ((A[r,0] x[0] + A[r,1] x[1]) + ...), products rounded."""
    if A.shape[1] == 0:
        return np.zeros(A.shape[0])
    return np.add.accumulate(A * x[None, :], axis=1)[:, -1]


def _cumsum_last(P, axis):
    """Left-to-right sums along ``axis`` of an array of rounded products (numpy add.accumulate is sequential)."""
    if P.shape[axis] == 0:
        return np.zeros(np.delete(P.shape, axis))
    return np.take(np.add.accumulate(P, axis=axis), -1, axis=axis)



def _cdiv(a, b):
    """a / b as C++ computes it for doubles: Inf or NaN for a zero divisor, Inf on overflow, without an exception or
    a warning (pwrssUpdate divides by a penalised deviance that is exactly zero for some tables, and its first pass
    divides the largest double)."""
    a, b = float(a), float(b)
    if b == 0.0:
        if a == 0.0 or a != a:
            return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, b)
    return a / b


class Lme4Glmm:
    """merPredD + glmResp of one glmer() model, with lme4's PIRLS and deviance functions.

    fam: 'binomial' or 'poisson'; y: response (proportions for binomial); weights: prior weights (binomial: trials);
    n: glmResp's n (binomial: trials); offset: base offset; X: N x p fixed-effects matrix (lme4's column order);
    zt: (p, i, x) of the CSC matrix Zt (q x N); lam: (p, i) of the CSC pattern of Lambdat (q x q); lind: 0-based
    theta index of each stored entry of Lambdat; theta0: start of theta; perm: CHOLMOD's fill-reducing permutation
    (L's row k is row perm[k] of LamtUt)."""

    def __init__(self, fam, y, weights, n, offset, X, zt, lam, lind, theta0, perm=None, link=None):
        self.fam = fam
        self.link = link or ("logit" if fam == "binomial" else "log")
        self.y = np.asarray(y, float).copy()
        self.weights = np.asarray(weights, float).copy()
        self.n = np.asarray(n, float).copy()
        self.baseoff = np.asarray(offset, float).copy()
        self.offset = self.baseoff.copy()
        self.X = np.asarray(X, float)
        self.N, self.p = self.X.shape
        self.zt_p, self.zt_i = [int(v) for v in zt[0]], [int(v) for v in zt[1]]
        self.zt_x = [float(v) for v in zt[2]]
        self.q = None
        self.lam_p, self.lam_i = [int(v) for v in lam[0]], [int(v) for v in lam[1]]
        self.q = len(self.lam_p) - 1
        self.lind = [int(v) for v in lind]
        self.lam_x = [0.0] * len(self.lam_i)
        self.theta = np.asarray(theta0, float).copy()
        self._set_lam()
        q, N = self.q, self.N
        self.perm = list(range(q)) if perm is None else [int(v) for v in perm]
        self.iperm = [0] * q
        for k, v in enumerate(self.perm):
            self.iperm[v] = k
        # LamtUt = Lambdat * Ut: column j's pattern = union over the rows k of Ut(:, j) of Lambdat(:, k), sorted
        self.lut_rows = []
        for j in range(N):
            rows = set()
            for pz in range(self.zt_p[j], self.zt_p[j + 1]):
                kk = self.zt_i[pz]
                for pl in range(self.lam_p[kk], self.lam_p[kk + 1]):
                    rows.add(self.lam_i[pl])
            self.lut_rows.append(sorted(rows))
        self.lut_x = [[0.0] * len(r) for r in self.lut_rows]
        self.ut_x = list(self.zt_x)
        # A1 = LamtUt(perm, :): for each permuted row k the observations t (ascending) with A1(k, t) != 0, and for
        # each observation t the permuted rows (ascending) of its column
        self.a1_col = []
        for j in range(N):
            self.a1_col.append(sorted((self.iperm[i], idx) for idx, i in enumerate(self.lut_rows[j])))
        self.a1_row = [[] for _ in range(q)]
        for j in range(N):
            for kp, idx in self.a1_col[j]:
                self.a1_row[kp].append((j, idx))
        # symbolic pattern of L (permuted): row k's off-diagonal columns i < k
        pat = [set() for _ in range(q)]
        for k in range(q):
            for t, _ in self.a1_row[k]:
                for i, _ in self.a1_col[t]:
                    if i < k:
                        pat[k].add(i)
        for k in range(q):                     # fill: L(k, i) != 0 and L(j, i) != 0 (i < j < k) -> L(k, j) != 0
            changed = True
            while changed:
                changed = False
                for i in sorted(pat[k]):
                    for j in range(i + 1, k):
                        if i in pat[j] and j not in pat[k]:
                            pat[k].add(j)
                            changed = True
        self.lpat = [sorted(s) for s in pat]
        if any(len(s) > 1 for s in self.lpat):
            raise NotImplementedError("random-effects structure with more than one off-diagonal entry per row of L")
        self.lcol = [[] for _ in range(q)]           # rows r > i with L(r, i) != 0
        for k in range(q):
            for i in self.lpat[k]:
                self.lcol[i].append(k)
        self.L = np.zeros((q, q))
        self.ldL2 = 0.0
        self.V = np.zeros((N, self.p))
        self.VtV = np.zeros((self.p, self.p))
        self.RZX = np.zeros((q, self.p))
        self.RX = np.zeros((self.p, self.p))           # Eigen LLT, lower factor
        self.Utr = np.zeros(q)
        self.Vtr = np.zeros(self.p)
        self.delu = np.zeros(q)
        self.delb = np.zeros(self.p)
        self.u0 = np.zeros(q)
        self.beta0 = np.zeros(self.p)
        self.Xwts = np.ones(N)
        self.eta = np.zeros(N)
        self.mu = np.zeros(N)
        self._dens_init()
        self.updateLamtUt()

    # ---------------------------------------------------------------------------------------- glmResp / family
    def _dens_init(self):
        y, w, n = self.y, self.weights, self.n
        if self.fam == "binomial":
            m = n if np.any(n > 1) else w
            self._m = np.rint(m)                     # glm::Round (frinti: to nearest, ties to even)
            self._yy = np.rint(m * y)
            self._wm = np.where(self._m <= 0, 0.0, w / np.where(self._m <= 0, 1.0, self._m))
            self._lc0, self._lf = [], []
            for x, nn in zip(self._yy.tolist(), self._m.tolist()):
                if 0 < x < nn:
                    self._lc0.append(_rs._stirlerr(nn) - _rs._stirlerr(x) - _rs._stirlerr(nn - x))
                    self._lf.append(_M_LN_2PI + math.log(x) + math.log1p(-x / nn))
                else:
                    self._lc0.append(None)
                    self._lf.append(None)
        else:
            self._yi = [float(v) for v in y.tolist()]

    def linkinv(self, eta):
        with np.errstate(all="ignore"):
            if self.link == "logit":
                return np.maximum(np.minimum(1.0 / (1.0 + np.exp(-eta)), _ONE_M_EPS), _EPS)   # plogis, clamped
            if self.link == "log":
                return np.maximum(np.exp(eta), _EPS)                             # boundexp
            return np.array(eta, float, copy=True)                               # identity

    def linkfun(self, mu):
        """R's family()$linkfun (mkRespMod: updateMu(linkfun(mustart)))."""
        with np.errstate(all="ignore"):
            if self.link == "logit":
                return np.log(mu / (1.0 - mu))
            if self.link == "log":
                return np.log(mu)
            return np.array(mu, float, copy=True)

    def muEta(self):
        with np.errstate(all="ignore"):
            if self.link == "logit":
                e = np.exp(-np.abs(self.eta))                                   # dlogis(eta, 0, 1)
                f = 1.0 + e
                return np.maximum(e / (f * f), _EPS)
            if self.link == "log":
                return np.maximum(np.exp(self.eta), _EPS)
            return np.ones(len(self.eta))

    def variance(self):
        if self.fam == "binomial":
            return np.maximum(self.mu * (1.0 - self.mu), _EPS)
        return self.mu

    def updateMu(self, gamma):
        self.eta = self.offset + gamma
        self.mu = self.linkinv(self.eta)

    def sqrtWrkWt(self):
        with np.errstate(all="ignore"):
            return np.sqrt(self.weights / self.variance()) * self.muEta()

    def wtWrkResp(self):
        with np.errstate(all="ignore"):
            wr = (self.y - self.mu) / self.muEta()
            return ((self.eta - self.offset) + wr) * self.sqrtWrkWt()

    def devResid(self):
        y, mu, w = self.y, self.mu, self.weights
        with np.errstate(all="ignore"):
            if self.fam == "binomial":
                a = np.where(y == 0, 0.0, y * np.log(np.where(y == 0, 1.0, y / mu)))
                omy, omm = 1.0 - y, 1.0 - mu
                b = np.where(omy == 0, 0.0, omy * np.log(np.where(omy == 0, 1.0, omy / omm)))
                return (w + w) * (a + b)
            a = np.where(y == 0, 0.0, y * np.log(np.where(y == 0, 1.0, y / mu)))
            return (w + w) * (a - (y - mu))

    def resDev(self):
        return _seqsum(self.devResid())

    def aic(self):
        ans = 0.0
        mu = self.mu.tolist()
        if self.fam == "binomial":
            for i in range(self.N):
                d = self._dbinom_log(i, mu[i])
                ans = fma(float(self._wm[i]), d, ans)
        else:
            for i in range(self.N):
                d = _ng.dpois_raw(self._yi[i], mu[i], True) if self._yi[i] >= 0 else -math.inf
                ans = fma(d, float(self.weights[i]), ans)
        return -2.0 * ans

    def _dbinom_log(self, i, p):
        x, n = float(self._yy[i]), float(self._m[i])
        if math.isnan(p) or p < 0 or p > 1:
            return math.nan                              # dbinom(): ML_WARN_return_NAN
        q = 1.0 - p
        if p == 0:
            return 0.0 if x == 0 else -math.inf
        if q == 0:
            return 0.0 if x == n else -math.inf
        if x == 0:
            if n == 0:
                return 0.0
            return n * math.log(q) if p > q else n * math.log1p(-p)
        if x == n:
            return n * math.log1p(-q) if p > q else n * math.log(p)
        if x < 0 or x > n:
            return -math.inf
        lc = self._lc0[i] - _rs._bd0(x, n * p) - _rs._bd0(n - x, n * q)
        return fma(-0.5, self._lf[i], lc)            # lc - 0.5*lf (dbinom.c:118, one fused operation)

    # ---------------------------------------------------------------------------------------- merPredD
    def _set_lam(self):
        for k, li in enumerate(self.lind):
            self.lam_x[k] = float(self.theta[li])

    def setTheta(self, theta):
        self.theta = np.asarray(theta, float).copy()
        self._set_lam()

    def updateLamtUt(self):
        """LamtUt(i, j) = sum_k Lambdat(i, k) Ut(k, j), each step one fused multiply-add (predModule.cpp:84)."""
        for j in range(self.N):
            rows = self.lut_rows[j]
            vals = [0.0] * len(rows)
            for pz in range(self.zt_p[j], self.zt_p[j + 1]):
                kk = self.zt_i[pz]
                yv = self.ut_x[pz]
                for pl in range(self.lam_p[kk], self.lam_p[kk + 1]):
                    idx = rows.index(self.lam_i[pl])
                    vals[idx] = fma(self.lam_x[pl], yv, vals[idx])
            self.lut_x[j] = vals

    def _a1(self, t, idx):
        return self.lut_x[t][idx]

    def factorize(self):
        """CHOLMOD simplicial LL' of LamtUt LamtUt' + I in permuted order (cholmod_rowfac)."""
        q = self.q
        L = np.zeros((q, q))
        for k in range(q):
            X = {}
            for t, idxk in self.a1_row[k]:
                fx = self._a1(t, idxk)
                for i, idxi in self.a1_col[t]:
                    if i <= k:
                        X[i] = fma(self._a1(t, idxi), fx, X.get(i, 0.0))
            dk = X.get(k, 0.0) + 1.0
            for i in self.lpat[k]:
                yv = X.get(i, 0.0) / L[i, i]
                for r in self.lcol[i]:
                    if r < k and r in X:
                        X[r] = fma(-L[r, i], yv, X[r])
                dk = fma(-yv, yv, dk)
                L[k, i] = yv
            if not dk > 0:
                raise FloatingPointError("CHOLMOD factorization failed (not positive definite)")
            L[k, k] = math.sqrt(dk)
        self.L = L
        s = 0.0
        for k in range(q):                              # Matrix's chm_factor_ldetL2 for an LL' factor
            s = s + math.log(L[k, k] * L[k, k])
        self.ldL2 = s

    def updateL(self):
        self.updateLamtUt()
        self.factorize()

    def updateXwts(self, sqrtXwt):
        w = np.asarray(sqrtXwt, float)
        self.Xwts = w.copy()
        self.V = w[:, None] * self.X
        wl = w.tolist()
        for j in range(self.N):
            for pz in range(self.zt_p[j], self.zt_p[j + 1]):
                self.ut_x[pz] = self.zt_x[pz] * wl[j]
        self._rx_valid = False                           # VtV, RZX, RX: computed by updateDecomp / on demand
        self.updateL()

    def _lsolve(self, x):
        """CHOLMOD_L on a permuted vector (in place)."""
        L = self.L
        for j in range(self.q):
            yv = x[j] / L[j, j]
            x[j] = yv
            for r in self.lcol[j]:
                x[r] = fma(-L[r, j], yv, x[r])

    def _ltsolve(self, x):
        L = self.L
        for j in range(self.q - 1, -1, -1):
            yv = x[j]
            for r in self.lcol[j]:
                yv = fma(-L[r, j], x[r], yv)
            x[j] = yv / L[j, j]

    def updateDecomp(self, lazy=False):
        """merPredD::updateDecomp: updateL (unchanged inputs since updateXwts: the same factor, not recomputed),
        RZX = L^-1 P LamtUt V and RX = chol(VtV - RZX' RZX).  With ``lazy`` (solveU follows, which uses neither)
        RZX and RX are computed only when unsc() asks for them; their values are the same."""
        if lazy:
            self._rx_valid = False
            return
        self._decomp_rx()

    def _decomp_rx(self):
        q, p, N = self.q, self.p, self.N
        RZX = np.zeros((q, p))
        if p > 0:
            V = self.V
            rows_of = [[] for _ in range(q)]                 # LamtUt row i: (observation j, value) with j ascending
            for j in range(N):
                for idx, i in enumerate(self.lut_rows[j]):
                    rows_of[i].append((j, self.lut_x[j][idx]))
            C = np.zeros((q, p))
            for i in range(q):
                t = None
                for j, v in rows_of[i]:
                    if t is None:
                        t = v * V[j]                          # fma(v, V(j, c), 0): one rounding
                    else:
                        t = _vfma(v, V[j], t).astype(float)
                if t is not None:
                    C[i] = t
            Xp = [C[self.perm[k]].copy() for k in range(q)]  # CHOLMOD_P, then CHOLMOD_L on all columns
            L = self.L
            for j in range(q):
                Xp[j] = Xp[j] / L[j, j]
                for r in self.lcol[j]:
                    Xp[r] = _vfma(-L[r, j], Xp[j], Xp[r]).astype(float)
            RZX = np.array(Xp).reshape(q, p)
            self.RZX = RZX
            self.VtV = _gram_upper(V)
            # VtVdown = VtV (upper) - RZX' RZX ; Eigen LLT (lower) of its selfadjoint view
            self.RX = self._llt(self.VtV - _gram_upper(RZX))
        else:
            self.RZX = RZX
            self.VtV = np.zeros((0, 0))
            self.RX = np.zeros((0, 0))
        self._rx_valid = True

    def _ensure_rx(self):
        if not getattr(self, "_rx_valid", False):
            self._decomp_rx()

    @staticmethod
    def _llt(A):
        """Eigen 3.4 llt_inplace<Lower>::unblocked (size < 32)."""
        m = A.copy()
        n = m.shape[0]
        if n >= 32:
            raise NotImplementedError("Eigen's blocked LLT (p >= 32)")
        for k in range(n):
            rs = n - k - 1
            x = m[k, k]
            if k > 0:
                x = x - _dot(m[k, :k], m[k, :k])
            if not x > 0:
                raise FloatingPointError("Downdated VtV is not positive definite")
            x = math.sqrt(x)
            m[k, k] = x
            if k > 0 and rs > 0:
                m[k + 1:, k] = m[k + 1:, k] - _rowdot(m[k + 1:, :k], m[k, :k].copy())
            if rs > 0:
                m[k + 1:, k] = m[k + 1:, k] / x
        return np.tril(m)

    def updateRes(self, wtres, utr_only=False):
        wt = np.asarray(wtres, float)
        V = self.V
        if not utr_only:
            self.Vtr = _rowdot(V.T, wt) if self.p else np.zeros(0)
        q = self.q
        utr = [0.0] * q
        wl = wt.tolist()
        for j in range(self.N):
            rows, vals, wj = self.lut_rows[j], self.lut_x[j], wl[j]
            for idx, i in enumerate(rows):
                utr[i] = fma(vals[idx], wj, utr[i])
        self.Utr = np.array(utr)

    def _psolve_full(self, b):
        """CHOLMOD_A (P, L, Lt, Pt) on a vector."""
        x = [b[self.perm[k]] for k in range(self.q)]
        self._lsolve(x)
        self._ltsolve(x)
        out = [0.0] * self.q
        for k in range(self.q):
            out[self.perm[k]] = x[k]
        return np.array(out)

    def solve(self):
        q, p = self.q, self.p
        d = (self.Utr - self.u0).tolist()
        x = [d[self.perm[k]] for k in range(q)]
        self._lsolve(x)                                                  # x = cu (permuted order)
        if p > 0:
            RZX = self.RZX
            t = self.Vtr.copy()
            t = t - _rowdot(RZX.T, np.array(x))                        # t = Vtr; t -= RZX' cu (row-major GEMV)
            t = self._lower_solve(self.RX, t)
            t = self._upper_solve(self.RX, t)
            self.delb = t
            x = (np.array(x) - _rowdot(RZX, t)).tolist()                # cu -= RZX delb (col-major GEMV)
        self._ltsolve(x)
        out = [0.0] * q
        for k in range(q):
            out[self.perm[k]] = x[k]
        self.delu = np.array(out)

    def solveU(self):
        self.delb = np.zeros(self.p)
        self.delu = self._psolve_full((self.Utr - self.u0).tolist())

    @staticmethod
    def _lower_solve(Lm, b):
        """Eigen triangular_solve_vector<OnTheLeft, Lower, ColMajor> (panels of 8)."""
        x = [float(v) for v in b]
        n = len(x)
        PW = 8
        for pi in range(0, n, PW):
            apw = min(n - pi, PW)
            for k in range(apw):
                i = pi + k
                if x[i] != 0.0:
                    x[i] = x[i] / Lm[i, i]
                    for s in range(i + 1, pi + apw):
                        x[s] = x[s] - x[i] * Lm[s, i]
            if pi + apw < n:
                xs = np.array(x)
                upd = xs[pi + apw:] - _rowdot(Lm[pi + apw:, pi:pi + apw], xs[pi:pi + apw])
                x[pi + apw:] = upd.tolist()
        return np.array(x)

    @staticmethod
    def _upper_solve(Lm, b):
        """Eigen triangular_solve_vector<OnTheLeft, Upper, RowMajor> with U = L' (panels of 8 from the bottom)."""
        x = [float(v) for v in b]
        n = len(x)
        PW = 8
        pi = n
        while pi > 0:
            apw = min(pi, PW)
            if n - pi > 0:
                xs = np.array(x)
                upd = xs[pi - apw:pi] - _rowdot(Lm[pi:n, pi - apw:pi].T, xs[pi:n])
                x[pi - apw:pi] = upd.tolist()
            for k in range(apw):
                i = pi - k - 1
                s = i + 1
                if k > 0:
                    x[i] = x[i] - _dot(Lm[s:s + k, i], x[s:s + k])
                if x[i] != 0.0:
                    x[i] = x[i] / Lm[i, i]
            pi -= PW
        return np.array(x)

    def beta(self, f):
        return self.beta0 + f * self.delb

    def u(self, f):
        return self.u0 + f * self.delu

    def b(self, f):
        uu = self.u(f).tolist()
        out = [0.0] * self.q
        for k in range(self.q):                                         # Lambdat' u: row k of Lambdat' = column k
            tmp = 0.0
            for pl in range(self.lam_p[k], self.lam_p[k + 1]):
                tmp = fma(self.lam_x[pl], uu[self.lam_i[pl]], tmp)
            out[k] = tmp
        return out

    def linPred(self, f):
        bb = self.beta(f)
        X = self.X
        res = _cumsum_last(X * bb[None, :], 1) if self.p else np.zeros(self.N)
        res = 0.0 + res
        bv = self.b(f)
        out = res.tolist()
        for j in range(self.N):                                         # Zt' b
            tmp = 0.0
            for pz in range(self.zt_p[j], self.zt_p[j + 1]):
                tmp = fma(self.zt_x[pz], bv[self.zt_i[pz]], tmp)
            out[j] = out[j] + tmp
        return np.array(out)

    def sqrL(self, f):
        uu = self.u(f)
        return _dot(uu, uu)

    def _rxi(self):
        self._ensure_rx()
        return self._rxi0()

    def _rxi0(self):
        """RXi = RX^-T: Eigen triangular_solve_matrix<OnTheLeft, Upper, RowMajor> of the identity (panels of 4,
        inner products fused, gebp updates of the rows above the panel)."""
        p = self.p
        Lm = self.RX
        O = np.eye(p)
        SPW = 4                                      # max(mr, nr) of the scalar gebp kernel
        size = p
        k1 = 0
        while k1 < size:
            apw = min(size - k1, SPW)
            for k in range(apw):
                i = size - k1 - k - 1
                s = i + 1
                a = 1.0 / Lm[i, i]
                for j in range(p):
                    bb = 0.0
                    for i3 in range(k):
                        bb = fma(Lm[s + i3, i], O[s + i3, j], bb)       # tri(i, s+i3) = U(i, .) = L(., i)
                    O[i, j] = (O[i, j] - bb) * a
            length_target = size - k1 - apw
            start_block = size - k1 - apw
            if length_target > 0:
                for r in range(length_target):
                    for j in range(p):
                        acc = _dot(Lm[start_block:start_block + apw, r], O[start_block:start_block + apw, j])
                        O[r, j] = O[r, j] + (-1.0) * acc
            k1 += SPW
        return O

    def unsc(self):
        """pp$unsc() as far as optwrap() uses it (its diagonal, bit for bit): RXi RXi' (Eigen rank update, Lower)."""
        p = self.p
        U = self._rxi()
        S = _split_cols(p)                              # Lower rank update: the diagonal blocks are those of Upper
        P = U.T[:, :, None] * U.T[:, None, :]
        diag = np.where(np.diag(S), np.diag(_acc(P, True)), np.diag(_acc(P, False)))
        out = np.zeros((p, p))
        np.fill_diagonal(out, diag)
        return out

    def unsc_full(self):
        """The whole of pp$unsc() (off-diagonal entries summed as the Upper rank update would; vcov fallback)."""
        U = self._rxi()
        G = _gram_upper(U.T)
        np.fill_diagonal(G, np.diag(self.unsc()))
        return G

    # ---------------------------------------------------------------------------------------- external.cpp
    def wrkIter(self, uOnly):
        self.updateXwts(self.sqrtWrkWt())
        self.updateDecomp(lazy=uOnly)
        self.updateRes(self.wtWrkResp(), utr_only=uOnly)
        if uOnly:
            self.solveU()
        else:
            self.solve()
        self.updateMu(self.linPred(1.0))
        return self.resDev() + self.sqrL(1.0)

    def pwrssUpdate(self, uOnly, tol=1e-7, maxit=100):
        oldpdev = np.finfo(float).max
        cvgd = False
        for _ in range(maxit):
            olddelu, olddelb = self.delu.copy(), self.delb.copy()
            pdev = self.wrkIter(uOnly)
            if abs(_cdiv(oldpdev - pdev, pdev)) < tol:
                cvgd = True
                break
            if math.isnan(pdev) or pdev > oldpdev:
                k = 0
                while k < 20 and (math.isnan(pdev) or pdev > oldpdev):     # maxstephalfit = 20 (external.cpp)
                    self.delu = (olddelu + self.delu) * 0.5
                    if not uOnly:
                        self.delb = (olddelb + self.delb) * 0.5
                    self.updateMu(self.linPred(1.0))
                    pdev = self.resDev() + self.sqrL(1.0)
                    k += 1
                if math.isnan(pdev) or (pdev - oldpdev) > tol:
                    raise FloatingPointError("(maxstephalfit) PIRLS step-halvings failed to reduce deviance in pwrssUpdate")
            oldpdev = pdev
        if not cvgd:
            raise FloatingPointError("pwrssUpdate did not converge in (maxit) iterations")

    def laplace(self):
        return (self.ldL2 + self.sqrL(1.0)) + self.aic()

    def glmerLaplace(self, uOnly, tol=1e-7, maxit=100):
        self.pwrssUpdate(uOnly, tol, maxit)
        return self.laplace()

    def glmerAGQ(self, fac, GQ, tol=1e-7, maxit=100):
        """glmerAGQ (external.cpp 413-459, as compiled): fac: 0-based level of each observation; GQ: rows (z, w,
        ldnorm) of GHrule().  The nodes are evaluated with pp's u0 set to z * sd and u(1) = u0 + delu; at the end u0
        is set to zero and the mean updated at linPred(1)."""
        self.pwrssUpdate(True, tol, maxit)

        def devc(uu, dres):
            ans = (uu * uu).tolist()
            for i, f in enumerate(fac):
                ans[f] = dres[i] + ans[f]
            return ans
        devc0 = devc(self.u(1.0), self.devResid().tolist())
        q = self.q
        sd = 1.0 / np.diag(self.L)                  # simplicial LL' of a diagonal: L->x is the diagonal
        mult = [0.0] * q
        for z, w, ld in GQ:
            if z == 0:
                mult = [m + w for m in mult]
            else:
                self.u0 = sd * z
                self.updateMu(self.linPred(1.0))
                dk = devc(self.u(1.0), self.devResid().tolist())
                mult = [mult[i] + (math.exp((dk[i] - devc0[i]) * -0.5 - ld) * w) / _SQRT2PI for i in range(q)]
        self.u0 = np.zeros(q)
        self.updateMu(self.linPred(1.0))
        pr = mult[0]
        for i in range(1, q):
            pr = pr * mult[i]
        s = _seqsum(devc0) + self.ldL2
        return fma(math.log(pr), -2.0, s)

    # ---------------------------------------------------------------------------------------- R level
    def init_from_mustart(self, mustart, nAGQinit=0, tol=1e-7, maxit=100):
        """mkRespMod (updateMu(linkfun(mustart))) and mkGlmerDevfun's glmerLaplace; sets lp0."""
        self.updateMu(self.linkfun(np.asarray(mustart, float)))
        self.glmerLaplace(nAGQinit > 0, tol, maxit)
        self.lp0 = self.linPred(1.0)

    def dev0(self, theta, tol=1e-7, maxit=100):
        """The nAGQ = 0 deviance function of mkdevfun()."""
        self.updateMu(self.lp0)
        self.setTheta(theta)
        return self.glmerLaplace(False, tol, maxit)

    def set_stage2(self, nAGQ, fac=None, GQ=None):
        """updateGlmerDevfun(): lp0 <- pp$linPred(1), baseOffset, GQmat, fac."""
        self.lp0 = self.linPred(1.0)
        self.baseoff = self.offset.copy()
        self.nAGQ, self.fac, self.GQ = int(nAGQ), fac, GQ

    def devn(self, pars, Xoff, tol=1e-7, maxit=100):
        """The nAGQ >= 1 deviance function of mkdevfun(); Xoff(spars) gives pp$X %*% spars as R computes it."""
        pars = np.asarray(pars, float)
        nth = len(self.theta)
        self.offset = self.baseoff.copy()
        self.updateMu(self.lp0)
        self.setTheta(pars[:nth])
        spars = pars[nth:]
        self.offset = self.baseoff.copy() if len(spars) == 0 else self.baseoff + Xoff(spars)
        if self.nAGQ < 2:
            return self.glmerLaplace(True, tol, maxit)
        return self.glmerAGQ(self.fac, self.GQ, tol, maxit)
