# SPDX-License-Identifier: GPL-2.0-or-later
#
# Likelihood machinery for the translation of rma.mv() (metafor 5.3-4, pinned commit 0031b3e).
# Translated from misc.func.hidden.rma.mv.r: .con.vcov.UN, .con.vcov.UN.chol, .con.E and
# .ll.rma.mv (dense matrices only; the phylogenetic structures and UNR are not implemented; later
# work added the SP* spatial structures, GEN/GDIAG, the untransformed/Hessian mode of .con.E, the
# optimiser dispatch, and vccon, fixed beta, optbeta, the lambda penalties and nearPD).  Original R code
# Copyright (C) Wolfgang Viechtbauer; this version is distributed under the same licence
# (GPL-2.0-or-later).  See PROVENANCE.md (section S3) and PROVENANCE-rma-mv.md.
#
# R minimises -1 times the (restricted) log-likelihood with nlminb() (PORT library) over
# transformed parameters (log variances, atanh correlations, Cholesky factors for struct="UN").
# The objective below is the same function of the same parameters, and the default optimiser is
# the translation of nlminb() in _nlminb.py (same steps and same stopping point as R; the
# analytic gradient below is used only by the other optimisers and for reporting).
"""-2 log-likelihood style objective, analytic gradient and optimiser for rma_mv()."""

import contextlib
import math
import os
import platform
import sys
import warnings
from ._warn import MetaforWarning

import numpy as np

from ._optim import minimize_newton, nlminb
from . import _mvlinalg as _rl

_EPS = np.finfo(float).eps
_SP = ("SPEXP", "SPGAU", "SPLIN", "SPRAT", "SPSPH")


def _rexp(x):
    """R: exp(x) for a numeric array.  R's exp() (Rexp() in arithmetic.c) returns 1 + x for |x| <= sqrt(DBL_EPSILON) = 2^-26
    and calls the C library otherwise.  The two differ in the last bit for about 5 percent of the x near 1e-8, which occur
    in exp(-d/rho) when the range rho is in the millions; with a nearly singular marginal matrix that bit moves the
    objective by 1e-12 and nlminb() leaves R's path (22 December 2026)."""
    x = np.asarray(x, dtype=float)
    return np.where(np.abs(x) <= 1.4901161193847656e-08, 1.0 + x, np.exp(x))
_STRUCTS = ("CS", "HCS", "UN", "ID", "DIAG", "AR", "HAR", "CAR") + _SP + ("GEN", "GDIAG")


def lower_tri_idx(n):
    """Indices of R's lower.tri() in R's (column-major) order: (2,1),(3,1),...,(n,1),(3,2),..."""
    rows = [i for j in range(n) for i in range(j + 1, n)]
    cols = [j for j in range(n) for i in range(j + 1, n)]
    return np.array(rows, dtype=int), np.array(cols, dtype=int)


def con_vcov_UN(vars_, cors, vccov=False):
    """R: .con.vcov.UN(vars, cors, vccov): S %*% R %*% S, or (vccov=TRUE) the matrix with
    the variances on the diagonal and the covariances off the diagonal."""
    d = len(vars_)
    if vccov:
        G = np.zeros((d, d))
        if d > 1:
            ri, ci = lower_tri_idx(d)
            G[ri, ci] = cors
            G[ci, ri] = cors
        G[np.diag_indices(d)] = vars_
        return G
    R = np.ones((d, d))
    if d > 1:
        ri, ci = lower_tri_idx(d)
        R[ri, ci] = cors
        R[ci, ri] = cors
    S = np.diag(np.sqrt(vars_))
    return S @ R @ S


def con_vcov_UN_chol(vars_, covs):
    """R: .con.vcov.UN.chol(vars, covs): tcrossprod of the lower-triangular Cholesky factor."""
    d = len(vars_)
    L = np.zeros((d, d))
    if d > 1:
        ri, ci = lower_tri_idx(d)
        L[ri, ci] = covs
    L[np.diag_indices(d)] = vars_
    return L @ L.T


def _con_vcov_UN_chol_r(vars_, covs):
    """R's .con.vcov.UN.chol in R's call order: tcrossprod(G) is dsyrk (upper triangle, then mirrored)."""
    d = len(vars_)
    L = np.zeros((d, d))
    if d > 1:
        ri, ci = lower_tri_idx(d)
        L[ri, ci] = covs
    L[np.diag_indices(d)] = vars_
    return _rl.tcrossprod1(L)


def _con_vcov_UN_r(vars_, cors):
    """R's .con.vcov.UN (vccov = FALSE) in R's call order: S %*% R %*% S through dgemm."""
    d = len(vars_)
    R = np.ones((d, d))
    if d > 1:
        ri, ci = lower_tri_idx(d)
        R[ri, ci] = cors
        R[ci, ri] = cors
    S = np.diag(np.sqrt(vars_))
    return _rl.mm(_rl.mm(S, R), S)


def _cov2cor_r(E):
    """R's cov2cor(): Is <- sqrt(1/diag(V)); r <- Is * V * rep(Is, each = p); diag(r) <- 1."""
    Is = np.sqrt(1 / np.diag(E))
    r = (Is[:, None] * E) * Is[None, :]
    r[np.diag_indices(len(Is))] = 1.0
    return r


def _cov2cor(E):
    s = np.sqrt(np.diag(E))
    return E / np.outer(s, s)


def near_pd(x, eig_tol=1e-6, conv_tol=1e-7, posd_tol=1e-8, maxit=100):
    """R: as.matrix(Matrix::nearPD(x)$mat) with the defaults (corr=FALSE, keepDiag=FALSE, doDykstra=TRUE,
    do2eigen=TRUE, conv.norm.type="I"): Higham's (2002) alternating projections with Dykstra's correction, then the
    floor on the eigenvalues."""
    x = np.asarray(x, dtype=float)
    x = (x + x.T) / 2
    n = x.shape[1]
    D_S = np.zeros_like(x)
    X = x.copy()
    it, converged = 0, False

    def nrm(a):
        return np.max(np.sum(np.abs(a), axis=1))

    while it < maxit and not converged:
        Y = X
        R = Y - D_S
        d, Q = np.linalg.eigh(R)
        d, Q = d[::-1], Q[:, ::-1]
        pos = d > eig_tol * d[0]
        if not pos.any():
            raise ValueError("Matrix seems negative semi-definite")
        Q = Q[:, pos]
        X = (Q * d[pos]) @ Q.T
        D_S = X - R
        conv = nrm(Y - X) / nrm(Y)
        it += 1
        converged = conv <= conv_tol
    if not converged:
        warnings.warn("'nearPD()' did not converge in %d iterations" % it, MetaforWarning)
    d, Q = np.linalg.eigh(X)
    d, Q = d[::-1], Q[:, ::-1]
    Eps = posd_tol * abs(d[0])
    if d[n - 1] < Eps:
        d = np.where(d < Eps, Eps, d)
        o_diag = np.diag(X).copy()
        X = Q @ (d[:, None] * Q.T)
        D = np.sqrt(np.maximum(Eps, o_diag) / np.diag(X))
        X = D[:, None] * X * D[None, :]
    return X



def _chol_or_stop(S):
    """R: chol(S) of a (symmetrised) matrix; a failure is reported as R does inside chol2inv(chol(.))."""
    S = np.asarray(S, dtype=float)
    S = (S + S.T) / 2
    try:
        np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        n = S.shape[0]
        order = n
        for j in range(1, n + 1):
            try:
                np.linalg.cholesky(S[:j, :j])
            except np.linalg.LinAlgError:
                order = j
                break
        raise ValueError("error in evaluating the argument 'x' in selecting a method for function 'chol2inv': "
                         "the leading minor of order %d is not positive" % order)


# R's rma.mv() stops whenever nlminb() returns a convergence code other than 0.  A direct rma_mv() call departs from
# that for singular (7) and false (8) convergence (see MVLik.optimise and COMPATIBILITY.md).  The refits that profile()
# and confint() make must not: R takes a failed refit as NA (profile) or moves the search bound inwards (confint), so
# a refit rescued by the fallback optimizer gives a value where R has none.
_STRICT_NLMINB = False
# Fallback after nlminb code 7 or 8: the first BFGS + Newton run is refused when its objective (minus the restricted
# or full log-likelihood) is more than this above the objective at the nlminb end point.  Measured on macOS arm64 on
# 22 December 2026, before the rule (3420 fits: 1500 degenerate two-level fits, 1920 random fits with struct SPLIN,
# SPEXP, SPGAU, CS, AR or HCS): the fallback is entered 557 times and the first run passes the gradient test 236
# times.  With every variance component at zero (the case the fallback was added for; 86 fits) it is at most 5.7e-11
# above the nlminb end point.  With SPEXP, SPGAU, CS, AR or HCS (68 fits) it is at most 1.8e-7 above, or at least
# 0.61 above (4 fits), with nothing in between.  With SPLIN (82 fits) there is no clean hole: 58 fits lie from 9.4e-8
# to 1.15 above; 32 of them up to 2.9e-5, then 4.5e-5, 5.2e-5, 6.3e-5, 7.7e-5, and 22 fits from 2.1e-4 upwards.
# 1e-4 lies in the widest hole of that tail (7.7e-5 to 2.1e-4) and is one unit of the fourth decimal, the last one
# print() shows for the log-likelihood; for SPLIN it is a cut by size, not a line between two kinds of fit.
_FALLBACK_WORSE = 1e-4


@contextlib.contextmanager
def strict_nlminb(on=True):
    """Within the block, any nlminb convergence code other than 0 is R's error (no fallback optimizer)."""
    global _STRICT_NLMINB
    old = _STRICT_NLMINB
    _STRICT_NLMINB = bool(on)
    try:
        yield
    finally:
        _STRICT_NLMINB = old


def refit_guard(x):
    """The context for the refits profile() and confint() make of the rma_mv fit ``x``: R's strict rule, unless a
    variance component of ``x`` that was estimated is zero for practical purposes (below 1e-6 of the smallest sampling
    variance).  With a component on that boundary the likelihood of every refit is flat in it and the last bits decide
    whether nlminb returns a convergence code or singular convergence, so R's own outcome cannot be reproduced there
    (R converges in all refits of the fit 'boundary' of tests/port/oracle_tr/confint_rma_mv.json, the translation
    returns code 7 in one); those fits keep the fallback of a direct call."""
    try:
        tiny = 1e-6 * float(np.min(np.diag(np.asarray(x.V, dtype=float)))) if np.ndim(x.V) == 2 \
            else 1e-6 * float(np.min(np.asarray(x.V, dtype=float)))
        fixed = getattr(x, "vc_fix", None) or {}
        for nm in ("sigma2", "tau2", "gamma2"):
            v = np.atleast_1d(np.asarray(getattr(x, nm, np.nan), dtype=float))
            fx = fixed.get(nm)
            fx = np.zeros(len(v), dtype=bool) if fx is None else np.atleast_1d(np.asarray(fx, dtype=bool))
            used = {"sigma2": getattr(x, "withS", False), "tau2": getattr(x, "withG", False),
                    "gamma2": getattr(x, "withH", False)}[nm]
            if used and len(fx) == len(v) and np.any((v <= tiny) & ~fx):
                return strict_nlminb(False)
    except Exception:  # noqa: BLE001
        pass
    return strict_nlminb(True)


def strict_refit(x, refit):
    """``refit()``, a refit that profile() or confint() makes of the rma_mv fit ``x``, without warnings and under the rule
    of :func:`refit_guard`.  Where R's call order is not the default (see _R_LINALG), a refit that nlminb does not bring
    to convergence is done once more with it: on a flat likelihood the last bits decide between nlminb's codes 0 and 1."""
    with warnings.catch_warnings(), refit_guard(x):
        warnings.simplefilter("ignore")
        try:
            return refit()
        except ValueError as e:
            if _R_LINALG or not str(e).startswith("Optimizer (nlminb) did not achieve convergence"):
                raise
            with r_order_linalg(True):
                return refit()


# Internal switch (B2, 15 Dec 2026): compute the objective of rma.mv (.ll.rma.mv) and the starting values ('total')
# with R's own call sequence: chol()/chol2inv()/solve()/determinant() through the reference LAPACK routines R 4.6.0
# runs (translated in _mvlinalg) and every matrix product through the BLAS R uses (Accelerate on macOS), plus libm's
# tanh() for the correlations; with it, nlminb's own ddot/dnrm2 are vecLib's (_nlminb_blas).
# Default (owner ruling R-b3, 15 Dec 2026): ON on macOS arm64 when Accelerate's legacy Fortran BLAS symbols load
# (there the fits are R's to the last bit), OFF everywhere else (the NumPy path).  METAFOR_MV_RLINALG=0 opts out,
# METAFOR_MV_RLINALG=1 opts in (elsewhere the same call order through SciPy's BLAS, not R's bits).  Cost: rma_mv fits
# and the methods that refit (profile, confint, influence, vif) run about 4 to 6 times slower with the switch on.
_DEFAULT_R_LINALG = (sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
                     and _rl._lib is not None)
_R_LINALG = {"1": True, "0": False}.get(os.environ.get("METAFOR_MV_RLINALG", "").strip(), _DEFAULT_R_LINALG)


@contextlib.contextmanager
def r_order_linalg(on=True):
    """Within the block, rma_mv() uses R's call order and R's LAPACK (see _R_LINALG)."""
    global _R_LINALG
    old = _R_LINALG
    _R_LINALG = bool(on)
    try:
        yield
    finally:
        _R_LINALG = old


@contextlib.contextmanager
def _nlminb_blas():
    """With the switch on and Accelerate available (macOS), nlminb's ddot (DD7TPR) and dnrm2 (DV2NRM) are those of the
    BLAS R loads (vecLib) instead of the reference-BLAS kernels of _nlminb (owner ruling R-b2); otherwise nothing changes."""
    if not (_R_LINALG and _rl._lib is not None):
        yield
        return
    from . import _nlminb as _nb
    old = (_nb.dd7tpr, _nb.dv2nrm)
    _nb.dd7tpr, _nb.dv2nrm = _rl.nlminb_ddot, _rl.nlminb_dnrm2
    try:
        yield
    finally:
        _nb.dd7tpr, _nb.dv2nrm = old


def _tanh(r):
    """tanh() of R (libm), element by element; NumPy's vectorised tanh differs from libm in the last bit."""
    if not _R_LINALG:
        return np.tanh(r)
    return np.array([math.tanh(z) for z in np.ravel(r)], dtype=float).reshape(np.shape(r))


class Term:
    """One '~ inner | outer' term (R: the G or the H part)."""

    def __init__(self, struct, Z1, Z2, levels_r, values, v_arg, r_arg, cholesky, Dmat=None):
        if struct not in _STRUCTS:
            raise NotImplementedError("struct='%s' is not implemented (supported: %s)." % (struct, ", ".join(_STRUCTS)))
        self.struct = struct
        self.Z1 = Z1
        self.Z2 = Z2
        self.levels_r = np.asarray(levels_r, dtype=bool)
        self.values = values
        self.Dmat = Dmat
        self.v_arg = np.asarray(v_arg, dtype=float)
        self.r_arg = np.asarray(r_arg, dtype=float)
        self.cholesky = bool(cholesky)
        self.nv = len(self.v_arg)
        self.nr = len(self.r_arg)
        self.ZZ2 = Z2 @ Z2.T
        self.nearpd = False  # R: control$nearpd (Matrix::nearPD on the UN / GEN matrix)

    def E(self, vpar, rpar, vctransf=True, vccov=False, cholesky=None):
        """R: .con.E(..., nearpd=FALSE).  Returns (v, r, E).  ``vctransf=False`` is the
        'Hessian' mode (parameters on the natural scale, clipped); ``vccov=True`` additionally
        means that for UN/GEN the r values are covariances."""
        st = self.struct
        chol = self.cholesky if cholesky is None else bool(cholesky)
        v_arg, r_arg = self.v_arg, self.r_arg
        v = np.array(vpar, dtype=float)
        r = np.array(rpar, dtype=float)
        sp = st in _SP
        if not chol:
            with np.errstate(over="ignore"):
                if vctransf:
                    v = np.where(np.isnan(v_arg), np.exp(v), v_arg)
                    if st == "CAR":
                        r = np.where(np.isnan(r_arg), 1.0 / (1.0 + np.exp(-r)), r_arg)
                    elif sp:
                        r = np.where(np.isnan(r_arg), np.exp(r), r_arg)
                    else:
                        r = np.where(np.isnan(r_arg), _tanh(r), r_arg)
                else:
                    v = np.where(np.isnan(v_arg), v, v_arg)
                    r = np.where(np.isnan(r_arg), r, r_arg)
                    v[v < 0] = 0.0
                    if st == "CAR":
                        r[r < 0] = 0.0
                        r[r > 1] = 1.0
                    if sp:
                        r[r < 0] = 0.0
                    if st != "CAR" and not sp and not vccov:
                        r[r < -1] = -1.0
                        r[r > 1] = 1.0
            v = np.where(v <= _EPS * 10, 0.0, v)
        n = self.Z1.shape[1]
        if st == "CS":
            E = np.full((n, n), r[0] * v[0])
            E[np.diag_indices(n)] = v[0]
        elif st == "HCS":
            C = np.full((n, n), r[0])
            C[np.diag_indices(n)] = 1.0
            S = np.diag(np.sqrt(v))
            E = S @ C @ S
            E[np.diag_indices(n)] = v
        elif st in ("UN", "GEN"):
            rl = _R_LINALG
            if chol:
                E = _con_vcov_UN_chol_r(v, r) if rl else con_vcov_UN_chol(v, r)
                v = np.diag(E).copy()
                r = (_cov2cor_r(E) if rl else _cov2cor(E))[lower_tri_idx(n)] if n > 1 else r
                v[~np.isnan(v_arg)] = v_arg[~np.isnan(v_arg)]
                if n > 1:
                    r[~np.isnan(r_arg)] = r_arg[~np.isnan(r_arg)]
            E = _con_vcov_UN_r(v, r) if (rl and not vccov) else con_vcov_UN(v, r, vccov)
            if self.nearpd:
                E = near_pd(E)
                v = np.diag(E).copy()
                r = _cov2cor(E)[lower_tri_idx(n)] if n > 1 else r
        elif st == "GDIAG":
            E = np.diag(v)
        elif st in ("ID", "DIAG"):
            E = np.diag(v) if st == "DIAG" else np.diag(np.full(n, v[0]))
        elif st in ("AR", "HAR", "CAR"):
            if n > 1:
                if st == "CAR":
                    C = r[0] ** np.abs(np.subtract.outer(self.values, self.values))
                else:
                    C = r[0] ** np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
            else:
                C = np.eye(1)
            vv = v if st == "HAR" else np.full(n, v[0])
            S = np.diag(np.sqrt(vv))
            E = S @ C @ S
            E[np.diag_indices(n)] = vv
        elif sp:
            D = self.Dmat
            with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
                if st == "SPEXP":
                    Rm = _rexp(-D / r[0])
                elif st == "SPGAU":
                    Rm = _rexp(-D ** 2 / r[0] ** 2)
                elif st == "SPLIN":
                    Rm = (1 - D / r[0]) * (D < r[0])
                elif st == "SPRAT":
                    Rm = 1 - (D / r[0]) ** 2 / (1 + (D / r[0]) ** 2)
                else:  # SPSPH
                    Rm = (1 - 1.5 * D / r[0] + 0.5 * (D / r[0]) ** 3) * (D < r[0])
                E = v[0] * Rm * self.ZZ2
        if np.any(self.levels_r) and st not in _SP and st not in ("GEN", "GDIAG"):
            E[self.levels_r, :] = 0.0
            E[:, self.levels_r] = 0.0
        return v, r, E

    def M_part(self, E):
        # R (.ll.rma.mv): (Z.G1 %*% G %*% t(Z.G1)) * tcrossprod(Z.G2).  With the R-order switch on, the two products go
        # through R's matprod (_rl.mm): for GEN / GDIAG the inner model matrix holds a numeric covariate, so the
        # summation order of the product decides the last bits of M (an ill-conditioned M, as for a slope on year,
        # turns those bits into a different nlminb path)
        if _R_LINALG:
            return _rl.mm(_rl.mm(self.Z1, E), np.ascontiguousarray(self.Z1.T)) * self.ZZ2
        return (self.Z1 @ E @ self.Z1.T) * self.ZZ2



class MVLik:
    """-1 * (restricted) log-likelihood of an rma.mv model as a function of the packed
    transformed parameter vector ``par`` = [sigma2 | tau2 | rho | gamma2 | phi] (only the
    components that are in the model)."""

    def __init__(self, Y, V, X, D_S, sigma2_arg, G, H, reml, REMLf=True):
        self.Y = Y
        self.V = V
        self.X = X
        self.k, self.p = X.shape
        self.D_S = D_S or []
        self.sigma2_arg = np.asarray(sigma2_arg, dtype=float) if D_S else np.zeros(0)
        self.G = G
        self.H = H
        self.reml = reml
        self.REMLf = REMLf
        self.ns = len(self.D_S)
        self.layout = []
        pos = 0
        self.s_sl = slice(pos, pos + self.ns)
        pos += self.ns
        self.g_v_sl = self.g_r_sl = self.h_v_sl = self.h_r_sl = None
        if G is not None:
            self.g_v_sl = slice(pos, pos + G.nv)
            pos += G.nv
            self.g_r_sl = slice(pos, pos + G.nr)
            pos += G.nr
        if H is not None:
            self.h_v_sl = slice(pos, pos + H.nv)
            pos += H.nv
            self.h_r_sl = slice(pos, pos + H.nr)
            pos += H.nr
        self.npar = pos
        self.free = self._free_mask()
        # R's '...' arguments of rma.mv(): vccon (equality constraints: components with the same id are set to their
        # mean), beta (fixed coefficients, NaN = estimated), optbeta (the coefficients are optimised together with
        # the variance components) and the penalties lambda1 (lasso) and lambda2 (ridge) on the coefficients
        self.vccon = None
        self.nearpd = False   # R: control$nearpd (Matrix::nearPD on the marginal var-cov matrix M)
        self.beta_arg = None
        self.optbeta = False
        self.lambda1 = 0.0
        self.lambda2 = 0.0
        self.intercept = True

    # ------------------------------------------------------------------
    def _free_mask(self):
        m = np.zeros(self.npar, dtype=bool)
        m[self.s_sl] = np.isnan(self.sigma2_arg)
        for T, vs, rs in ((self.G, self.g_v_sl, self.g_r_sl), (self.H, self.h_v_sl, self.h_r_sl)):
            if T is None:
                continue
            if T.cholesky:
                anynan = bool(np.any(np.isnan(T.v_arg)) or np.any(np.isnan(T.r_arg)))
                m[vs] = anynan
                m[rs] = anynan
            else:
                m[vs] = np.isnan(T.v_arg)
                m[rs] = np.isnan(T.r_arg)
        return m

    def _sigma2(self, par, vctransf=True):
        v = par[self.s_sl]
        if vctransf:
            with np.errstate(over="ignore"):
                s = np.where(np.isnan(self.sigma2_arg), np.exp(v), self.sigma2_arg)
        else:
            s = np.where(np.isnan(self.sigma2_arg), v, self.sigma2_arg)
            s = np.where(s < 0, 0.0, s)
        return np.where(s <= _EPS * 10, 0.0, s)

    @staticmethod
    def _con_mean(v, ids):
        """R: for (id in unique(ids)) v[ids == id] <- mean(v[ids == id])."""
        v = np.array(v, dtype=float)
        for g in np.unique(ids):
            sel = ids == g
            v[sel] = np.mean(v[sel])
        return v

    def build(self, par, vctransf=True, vccov=False, chol=(None, None)):
        """Return (M, parts) with parts holding sigma2, tau2, rho, G, gamma2, phi, H."""
        M = self.V.copy()
        parts = {}
        vccon = self.vccon or {}
        if self.ns:
            s = self._sigma2(par, vctransf)
            if vccon.get("sigma2") is not None:
                s = self._con_mean(s, vccon["sigma2"])
            parts["sigma2"] = s
            for j in range(self.ns):
                M = M + s[j] * self.D_S[j]
        for name, T, vs, rs, (nv, nr, nE), ch in (("G", self.G, self.g_v_sl, self.g_r_sl, ("tau2", "rho", "G"), chol[0]),
                                                   ("H", self.H, self.h_v_sl, self.h_r_sl, ("gamma2", "phi", "H"), chol[1])):
            if T is None:
                continue
            v, r, E = T.E(par[vs], par[rs], vctransf=vctransf, vccov=vccov, cholesky=ch)
            if vccon.get(nv) is not None or vccon.get(nr) is not None:
                # R: average within the ids, then .con.E() again on the natural scale (cholesky=FALSE, vctransf=FALSE)
                if vccon.get(nv) is not None:
                    v = self._con_mean(v, vccon[nv])
                if vccon.get(nr) is not None:
                    r = self._con_mean(r, vccon[nr])
                v, r, E = T.E(v, r, vctransf=False, vccov=vccov, cholesky=False)
            parts[nv], parts[nr], parts[nE] = v, r, E
            M = M + T.M_part(E)
        if self.nearpd:
            M = near_pd(M)
        return M, parts

    # ------------------------------------------------------------------
    def _solve(self, M):
        if not np.all(np.isfinite(M)):
            return None
        try:
            L = np.linalg.cholesky(M)
        except np.linalg.LinAlgError:
            return None
        Li = np.linalg.inv(L)
        W = Li.T @ Li
        W = (W + W.T) / 2
        logdetM = 2.0 * np.sum(np.log(np.diag(L)))
        return W, logdetM

    def _beta_and_rss(self, beta, W, beta_par):
        """R: beta is taken from the parameter vector when optbeta=TRUE, fixed coefficients replace the estimates,
        and the penalty lambda1 * sum(|beta|) + lambda2 * sum(beta^2) (without the intercept) is added to the RSS."""
        if beta_par is not None:
            beta = np.asarray(beta_par, dtype=float)
        if self.beta_arg is not None:
            beta = np.where(np.isnan(self.beta_arg), beta, self.beta_arg)
        r = self.Y - self.X @ beta
        RSS = float(r @ W @ r)
        if beta_par is not None and (self.lambda1 > 0 or self.lambda2 > 0):
            b = beta[1:] if self.intercept else beta
            RSS += float(self.lambda1 * np.sum(np.abs(b)) + self.lambda2 * (b @ b))
        return beta, RSS

    def fit(self, par, A=None, dofit=True, beta_par=None):
        """R: .ll.rma.mv(dofit=TRUE).  Returns dict(beta, vb, M, llvals, parts)."""
        M, parts = self.build(par)
        if _R_LINALG and A is None:
            return self._fit_r(M, parts, beta_par)
        sol = self._solve(M)
        if sol is None:
            raise ValueError("Final variance-covariance matrix is not positive definite.")
        W, logdetM = sol
        X, Y, k, p = self.X, self.Y, self.k, self.p
        XWX = X.T @ W @ X
        stXWX = np.linalg.inv(XWX)
        stXWX = (stXWX + stXWX.T) / 2
        if A is None:
            beta = stXWX @ (X.T @ W @ Y)
            vb = stXWX
        else:
            XAX = X.T @ A @ X
            _chol_or_stop(XAX)      # R: chol2inv(chol(crossprod(X, A) %*% X)) stops if it is not positive definite
            stXAX = np.linalg.inv(XAX)
            stXAX = (stXAX + stXAX.T) / 2
            beta = stXAX @ (X.T @ A @ Y)
            vb = stXAX @ X.T @ A @ M @ A @ X @ stXAX
        beta, RSS = self._beta_and_rss(beta, W, beta_par)
        ll_ml = -0.5 * k * np.log(2 * np.pi) - 0.5 * logdetM - 0.5 * RSS
        ld_xwx = np.linalg.slogdet(XWX)[1]
        ld_xx = np.linalg.slogdet(X.T @ X)[1]
        ll_reml = (-0.5 * (k - p) * np.log(2 * np.pi) + (0.5 * ld_xx if self.REMLf else 0.0)
                   - 0.5 * logdetM - 0.5 * ld_xwx - 0.5 * RSS)
        return dict(beta=beta, vb=vb, M=M, llvals=(ll_ml, ll_reml), parts=parts)

    def _negll_r(self, M, beta_par):
        """.ll.rma.mv(dofit=FALSE) after M, in R's call order with R's LAPACK (_mvlinalg)."""
        if not np.all(np.isfinite(M)):
            return np.inf
        try:
            W = _rl.chol2inv(_rl.chol(M))                       # W <- try(chol2inv(chol(M)))
            X, Y, k, p = self.X, self.Y.reshape(-1, 1), self.k, self.p
            XWX = _rl.mm(_rl.mm(X.T, W), X)                    # as.matrix(t(X) %*% W %*% X)
            stXWX = _rl.chol2inv(_rl.chol(XWX))
        except _rl.RLinAlgError:
            return np.inf
        cXW = _rl.crossprod(X, W)
        if beta_par is not None:
            beta = np.asarray(beta_par, dtype=float).reshape(-1, 1)
        else:
            beta = _rl.mm(_rl.mm(stXWX, cXW), Y)                # stXWX %*% crossprod(X, W) %*% Y
        if self.beta_arg is not None:
            beta = np.where(np.isnan(self.beta_arg).reshape(-1, 1), beta, self.beta_arg.reshape(-1, 1))
        r = Y - _rl.mm(X, beta)
        RSS = float(_rl.mm(_rl.mm(r.T, W), r)[0, 0])          # t(Y - X %*% beta) %*% W %*% (Y - X %*% beta)
        if beta_par is not None and (self.lambda1 > 0 or self.lambda2 > 0):
            b = beta[1:, 0] if self.intercept else beta[:, 0]
            RSS = RSS + float(self.lambda1 * np.sum(np.abs(b)) + self.lambda2 * float(_rl.crossprod(b)[0, 0]))
        ldM = _rl.det_modulus(M)
        if self.reml:
            ll = -1 / 2 * (k - p) * math.log(2 * math.pi)
            ll = ll + (1 / 2 * _rl.det_modulus(_rl.crossprod(X)) if self.REMLf else 0.0)
            ll = ll + -1 / 2 * ldM
            ll = ll - 1 / 2 * _rl.det_modulus(_rl.mm(cXW, X))
            ll = ll - 1 / 2 * RSS
        else:
            ll = -1 / 2 * k * math.log(2 * math.pi) - 1 / 2 * ldM - 1 / 2 * RSS
        return -1 * ll

    def _fit_r(self, M, parts, beta_par):
        """.ll.rma.mv(dofit=TRUE, A=NULL) in R's call order (see _negll_r)."""
        if not np.all(np.isfinite(M)):
            raise ValueError("Final variance-covariance matrix is not positive definite.")
        try:
            try:
                W = _rl.chol2inv(_rl.chol(M))
            except _rl.RLinAlgError:
                raise ValueError("Final variance-covariance matrix is not positive definite.")
            X, Y, k, p = self.X, self.Y.reshape(-1, 1), self.k, self.p
            stXWX = _rl.chol2inv(_rl.chol(_rl.mm(_rl.mm(X.T, W), X)))
            cXW = _rl.crossprod(X, W)
            beta = _rl.mm(_rl.mm(stXWX, cXW), Y)[:, 0]
            beta, _ = self._beta_and_rss(beta, W, beta_par)
            bcol = np.asarray(beta, dtype=float).reshape(-1, 1)
            r = Y - _rl.mm(X, bcol)
            RSS = float(_rl.mm(_rl.mm(r.T, W), r)[0, 0])
            if beta_par is not None and (self.lambda1 > 0 or self.lambda2 > 0):
                b = bcol[1:, 0] if self.intercept else bcol[:, 0]
                RSS = RSS + float(self.lambda1 * np.sum(np.abs(b)) + self.lambda2 * float(_rl.crossprod(b)[0, 0]))
            ldM = _rl.det_modulus(M)
            ll_ml = -1 / 2 * k * math.log(2 * math.pi) - 1 / 2 * ldM - 1 / 2 * RSS
            ll_reml = -1 / 2 * (k - p) * math.log(2 * math.pi)
            ll_reml = ll_reml + (1 / 2 * _rl.det_modulus(_rl.crossprod(X)) if self.REMLf else 0.0)
            ll_reml = ll_reml + -1 / 2 * ldM - 1 / 2 * _rl.det_modulus(_rl.mm(cXW, X)) - 1 / 2 * RSS
        except _rl.RLinAlgError as e:
            raise ValueError(str(e)) from None
        return dict(beta=np.asarray(beta, dtype=float), vb=stXWX, M=M, llvals=(ll_ml, ll_reml), parts=parts)

    def negll(self, par, vctransf=True, vccov=False, chol=(None, None), beta_par=None):
        """R: .ll.rma.mv(dofit=FALSE) (returns -1 * llval; Inf if M is not positive definite)."""
        M, _ = self.build(par, vctransf, vccov, chol)
        if _R_LINALG:
            return self._negll_r(M, beta_par)
        sol = self._solve(M)
        if sol is None:
            return np.inf
        W, logdetM = sol
        X, Y, k, p = self.X, self.Y, self.k, self.p
        XWX = X.T @ W @ X
        try:
            Lx = np.linalg.cholesky(XWX)
        except np.linalg.LinAlgError:
            return np.inf
        beta = np.linalg.solve(XWX, X.T @ W @ Y)
        beta, RSS = self._beta_and_rss(beta, W, beta_par)
        if self.reml:
            ld_xwx = 2.0 * np.sum(np.log(np.diag(Lx)))
            ll = (-0.5 * (k - p) * np.log(2 * np.pi) + (0.5 * np.linalg.slogdet(X.T @ X)[1] if self.REMLf else 0.0)
                  - 0.5 * logdetM - 0.5 * ld_xwx - 0.5 * RSS)
        else:
            ll = -0.5 * k * np.log(2 * np.pi) - 0.5 * logdetM - 0.5 * RSS
        return -float(ll)

    # ------------------------------------------------------------------
    def _dE(self, T, vs, rs, par, which):
        """d vec(E) / d par[idx] by a 4-point central difference (E is a small matrix)."""
        out = []
        sl = vs if which == "v" else rs
        idx = range(sl.start, sl.stop)
        for i in idx:
            h = 1e-3 * max(1.0, abs(par[i]))
            E_ = []
            for c in (2.0, 1.0, -1.0, -2.0):
                pp = par.copy()
                pp[i] += c * h
                E_.append(T.E(pp[vs], pp[rs])[2])
            out.append((-E_[0] + 8 * E_[1] - 8 * E_[2] + E_[3]) / (12 * h))
        return out

    def grad(self, par):
        """Analytic gradient of negll (REML or ML) w.r.t. the packed parameter vector."""
        M, parts = self.build(par)
        sol = self._solve(M)
        g = np.zeros(self.npar)
        if sol is None:
            return g
        W, _ = sol
        X, Y = self.X, self.Y
        XWX = X.T @ W @ X
        vb = np.linalg.inv(XWX)
        beta = vb @ (X.T @ W @ Y)
        u = W @ (Y - X @ beta)
        if self.reml:
            WX = W @ X
            P = W - WX @ vb @ WX.T
        else:
            P = W

        def dll(dM):
            return -0.5 * float(np.sum(P * dM)) + 0.5 * float(u @ dM @ u)

        if self.ns:
            s = parts["sigma2"]
            for j in range(self.ns):
                if np.isnan(self.sigma2_arg[j]) and s[j] > 0:
                    g[self.s_sl.start + j] = -dll(s[j] * self.D_S[j])
        for T, vs, rs in ((self.G, self.g_v_sl, self.g_r_sl), (self.H, self.h_v_sl, self.h_r_sl)):
            if T is None:
                continue
            for which, sl in (("v", vs), ("r", rs)):
                if not np.any(self.free[sl]):
                    continue
                dEs = self._dE(T, vs, rs, par, which)
                for off, dE in enumerate(dEs):
                    i = sl.start + off
                    if self.free[i]:
                        g[i] = -dll(T.M_part(dE))
        return g

    # ------------------------------------------------------------------
    def _r_start(self, par0):
        """R's starting vector c(sigma2.init, tau2.init, rho.init, gamma2.init, phi.init): a group that is not in the
        model is a single 0.  Returns (start, pos) with start[pos] == par0."""
        start, pos = [], []
        for present, sl in ((self.ns > 0, self.s_sl), (self.G is not None, self.g_v_sl), (self.G is not None, self.g_r_sl),
                            (self.H is not None, self.h_v_sl), (self.H is not None, self.h_r_sl)):
            vals = par0[sl] if present else np.zeros(0)
            if len(vals) == 0:
                start.append(0.0)
                continue
            pos += list(range(len(start), len(start) + len(vals)))
            start += list(vals)
        return np.array(start, dtype=float), np.array(pos, dtype=int)

    def optimise_optbeta(self, par0, optcontrol=None):
        """R: nlminb(start=c(rep(0,p), sigma2.init, tau2.init, rho.init, gamma2.init, phi.init), .ll.rma.mv, ...,
        optbeta=TRUE) followed by .chkconv().  Returns (beta, par, fun, x): the coefficients, the packed variance
        parameters, the objective as a function of R's whole vector, and that vector at the optimum (for the
        Hessian from which R takes the variances of the coefficients)."""
        par0 = np.asarray(par0, dtype=float).copy()
        fr = np.where(self.free)[0]
        start_vc, pos = self._r_start(par0)
        p = self.p

        def fun(x):
            pp = par0.copy()
            if len(fr):
                pp[fr] = x[p:][pos][fr]
            return self.negll(pp, beta_par=x[:p])

        with _nlminb_blas():
            res = nlminb(np.concatenate([np.zeros(p), start_vc]), fun, control=optcontrol, fun="rma.mv")
        x = np.asarray(res["par"], dtype=float)
        par = par0.copy()
        if len(fr):
            par[fr] = x[p:][pos][fr]
        return x[:p].copy(), par, fun, x

    def optimise(self, par0, optimizer="nlminb", optmethod="BFGS", optcontrol=None):
        """Minimise negll over the free parameters.  Returns (par, info).

        ``optimizer`` follows R's control$optimizer.  The default ('nlminb') is the translation of R's nlminb()
        (PORT library, module _nlminb.py) and honours ``optcontrol`` as R does; it stops where R stops and raises
        R's error when the convergence code is not 0, with one deliberate difference from R (COMPATIBILITY.md):
        after singular (7) or false (8) convergence the fit is retried with BFGS + Newton and a warning is given.
        The retry starts at the original values, then at the nlminb endpoint if necessary.  The first run is refused
        when it is more than _FALLBACK_WORSE (1e-4) worse than the nlminb endpoint; the second run is accepted only
        when it is at least as good as the first run and the nlminb endpoint.  The other optimizers are same-family scipy routines that
        run to the optimum (see PROVENANCE-rma-mv.md for the per-optimizer status)."""
        par0 = np.asarray(par0, dtype=float).copy()
        fr = np.where(self.free)[0]
        if len(fr) == 0:
            return par0, dict(converged=True, gnorm=0.0, nfree=0, optimizer=optimizer, engine="none")

        def embed(x):
            pp = par0.copy()
            pp[fr] = x
            return pp

        def fun(x):
            v = self.negll(embed(x))
            return v if np.isfinite(v) else 1e300

        def jac(x):
            return self.grad(embed(x))[fr]

        if not np.isfinite(self.negll(par0)):
            # R: .ll.rma.mv() is -Inf at the starting values.  nlminb() and most other optimizers return, and the final
            # evaluation stops; optim() stops inside the optimizer (a try-error)
            if optimizer in ("Nelder-Mead", "BFGS", "CG", "L-BFGS-B", "SANN", "Brent") or \
                    (optimizer == "optim"):
                raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(rma.mv) for more "
                                 "details on the optimization routines.")
            raise ValueError("Final variance-covariance matrix is not positive definite.")
        x0 = par0[fr]
        if optimizer in ("Nelder-Mead", "BFGS", "CG", "L-BFGS-B"):
            optmethod, optimizer = optimizer, "optim"
        if optimizer == "nlminb":
            # R: nlminb(start=c(sigma2.init, tau2.init, rho.init, gamma2.init, phi.init), .ll.rma.mv, control=optcontrol)
            # followed by .chkconv().  R keeps every component in the vector: a fixed one stays (the objective ignores
            # it) and a term that is not in the model contributes a single 0.  The same vector is used here, so the
            # optimizer takes the same steps; an objective value is reused when only ignored entries change.
            start, pos = self._r_start(par0)
            cache = {}

            def fun_r(x):
                xf = x[pos][fr]
                key = xf.tobytes()
                if key not in cache:
                    cache[key] = self.negll(embed(xf))   # Inf when the marginal matrix is not positive definite
                return cache[key]

            no_grad = self.vccon is not None or self.nearpd
            with _nlminb_blas():
                res = nlminb(start, fun_r, control=optcontrol, fun="rma.mv", check=no_grad)
            if no_grad:  # the analytic gradient below does not know about the constraints or about nearPD()
                x = res["par"][pos][fr]
                return embed(x), dict(converged=True, gnorm=np.nan, nfree=len(fr), optimizer="nlminb", engine="nlminb",
                                      convergence=res["convergence"], message=res["message"],
                                      iterations=res["iterations"], evaluations=res["evaluations"])
            if res["convergence"] != 0:
                # Singular (7) or false (8) convergence: on a flat likelihood (a variance component at zero, for
                # example) the last bits of the objective decide whether nlminb returns one of these codes or a
                # convergence code, so R stops with an error in some such fits and not in others.  Any other code
                # (iteration or evaluation limit) is an error, as in R.
                code = res["iv1"]
                if code not in (7, 8) or _STRICT_NLMINB:
                    raise ValueError("Optimizer (nlminb) did not achieve convergence (convergence = %d)." % res["convergence"])
                def feasible(x):
                    # The line search replaces an invalid objective with a finite penalty.
                    with np.errstate(all="ignore"):
                        return np.all(np.isfinite(x)) and np.isfinite(self.negll(embed(x)))

                def retry(start):
                    x, f = minimize_newton(fun, start, jac)
                    ok = np.isfinite(f) and feasible(x)
                    gn = float(np.max(np.abs(jac(x)))) if ok else np.inf
                    return x, gn, (float(f) if ok else np.inf)

                # R may stop here. First try the original start, then try the last feasible PORT iterate.
                x, gn, f1 = retry(x0)
                retry_start = "the starting values"
                endpoint = res["par"][pos][fr]
                # The first run can stop at a stationary point that is worse than the point nlminb had reached
                # (several local optima; R stops with its error in such fits).  It is refused when its objective is
                # more than _FALLBACK_WORSE above the objective at the nlminb end point.
                if gn < 1e-5 and feasible(endpoint) and f1 > float(fun(endpoint)) + _FALLBACK_WORSE:
                    gn = np.inf
                if not gn < 1e-5:
                    if not np.array_equal(endpoint, x0) and feasible(endpoint):
                        retry_start = "the final nlminb iterate"
                        x, gn, f2 = retry(endpoint)
                        # The second run can stop at a stationary point that is worse than the end of the first run
                        # (several local optima).  Such a point is not returned: the result must be at least as good
                        # as every point seen (1e-11: the rounding the Newton steps of the retry may add).
                        best = min(f1, float(fun(endpoint)))
                        if not f2 <= best + 1e-11 * max(1.0, abs(best)):
                            gn = np.inf
                warnings.warn("nlminb returned convergence code %d (%s). R may stop with an error in this situation "
                              "('Optimizer (nlminb) did not achieve convergence'); this fit instead retried with the "
                              "BFGS + Newton optimizer from %s. This often happens when a variance "
                              "component is at or near zero. Check the estimates, or try another optimizer or starting "
                              "values." % (code, "singular convergence" if code == 7 else "false convergence", retry_start),
                              MetaforWarning)
                if not gn < 1e-5:
                    raise ValueError("Optimizer (nlminb) did not achieve convergence (convergence = %d)." % res["convergence"])
                return embed(x), dict(converged=True, gnorm=gn, nfree=len(fr), optimizer="nlminb",
                                      engine="BFGS+Newton (fallback, after nlminb code %d)" % code,
                                      convergence=0, nlminb_code=code, nlminb_message=res["message"])
            x = res["par"][pos][fr]
            return embed(x), dict(converged=True, gnorm=float(np.max(np.abs(jac(x)))), nfree=len(fr), optimizer="nlminb",
                                  engine="nlminb", convergence=res["convergence"], message=res["message"],
                                  iterations=res["iterations"], evaluations=res["evaluations"])
        if optimizer == "optim" and optmethod in ("Nelder-Mead", "BFGS", "L-BFGS-B"):
            # R: optim(par=c(sigma2.init, tau2.init, rho.init, gamma2.init, phi.init), .ll.rma.mv, method=optmethod,
            # control=optcontrol) followed by .chkconv().  The routines are the translations of nmmin() and vmmin()
            # (R's src/appl/optim.c) and of lbfgsb.c (_lbfgsb.optim_lbfgsb, no bounds) with optim()'s finite-difference
            # gradient; the vector is R's (see nlminb above).
            from ._lbfgsb import optim_lbfgsb
            from ._selmodel import _sel_optim_bfgs, _sel_optim_nm

            start, pos = self._r_start(par0)
            ctl = {str(k_).replace("_", "."): v_ for k_, v_ in dict(optcontrol or {}).items()}
            if "fnscale" in ctl or "parscale" in ctl:
                raise NotImplementedError("optim control arguments 'fnscale' and 'parscale' are not implemented.")
            keys = ("maxit", "reltol", "abstol") + (("ndeps",) if optmethod == "BFGS" else ())
            kw = {k_: (float(np.ravel(v_)[0]) if k_ != "maxit" else int(v_)) for k_, v_ in ctl.items() if k_ in keys}
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    if optmethod == "L-BFGS-B":
                        lkeys = ("maxit", "factr", "pgtol", "lmm", "ndeps", "REPORT", "trace")
                        res = optim_lbfgsb(lambda z: self.negll(embed(np.asarray(z, dtype=float)[pos][fr])), start,
                                           control={k_: v_ for k_, v_ in ctl.items() if k_ in lkeys})
                    else:
                        res = (_sel_optim_bfgs if optmethod == "BFGS" else _sel_optim_nm)(
                            lambda z: self.negll(embed(z[pos][fr])), start, **kw)
            except (RuntimeError, ArithmeticError, np.linalg.LinAlgError, ValueError):
                raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(rma.mv) for more "
                                 "details on the optimization routines.") from None
            if res["convergence"] != 0:
                raise ValueError("Optimizer (optim) did not achieve convergence (convergence = %d)." % res["convergence"])
            x = np.asarray(res["par"], dtype=float)[pos][fr]
            no_grad = self.vccon is not None or self.nearpd
            return embed(x), dict(converged=True, gnorm=np.nan if no_grad else float(np.max(np.abs(jac(x)))),
                                  nfree=len(fr), optimizer="optim", engine="optim %s" % optmethod, convergence=0,
                                  counts=res["counts"])
        if optimizer == "ucminf":
            # R: ucminf::ucminf(par=c(sigma2.init, tau2.init, rho.init, gamma2.init, phi.init), .ll.rma.mv,
            # control=optcontrol) followed by .chkconv(): convergence must be 1 or 2.  The routine is the translation
            # of ucminf 1.2.3 (_ucminf.py) on R's whole vector (see nlminb above).  An error inside the call (an
            # unknown control name, for example) is R's try-error.
            from . import _ucminf

            start, pos = self._r_start(par0)
            try:
                res = _ucminf.ucminf(start, lambda z: self.negll(embed(np.asarray(z, dtype=float)[pos][fr])),
                                     control=optcontrol)
            except (RuntimeError, ArithmeticError, np.linalg.LinAlgError, ValueError):
                raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(rma.mv) for more "
                                 "details on the optimization routines.") from None
            if res["convergence"] not in (1, 2):
                raise ValueError("Optimizer (ucminf::ucminf) did not achieve convergence (convergence = %d)."
                                 % res["convergence"])
            x = np.asarray(res["par"], dtype=float)[pos][fr]
            no_grad = self.vccon is not None or self.nearpd
            return embed(x), dict(converged=True, gnorm=np.nan if no_grad else float(np.max(np.abs(jac(x)))),
                                  nfree=len(fr), optimizer="ucminf", engine="ucminf", convergence=res["convergence"],
                                  message=res["message"], info=res["info"])
        if optimizer == "nlm":
            # R: nlm(p=c(sigma2.init, tau2.init, rho.init, gamma2.init, phi.init), .ll.rma.mv, <name=value of optcontrol>)
            # with no convergence check in .chkconv(); par <- estimate, value <- minimum.  The routine is the translation
            # of nlm() (_nlm.py: optif9 of R's uncmin.c and the interface of optimize.c) on R's whole vector (see nlminb
            # above).  A control name nlm() does not know goes on to .ll.rma.mv() in R and is its try-error.
            from . import _nlm

            start, pos = self._r_start(par0)
            try:
                kw = _nlm_args(optcontrol)
                res = _nlm.nlm(lambda z: self.negll(embed(np.asarray(z, dtype=float)[pos][fr])), start, **kw)
            except (RuntimeError, ArithmeticError, np.linalg.LinAlgError, ValueError):
                raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(rma.mv) for more "
                                 "details on the optimization routines.") from None
            x = np.asarray(res["estimate"], dtype=float)[pos][fr]
            no_grad = self.vccon is not None or self.nearpd
            return embed(x), dict(converged=True, gnorm=np.nan if no_grad else float(np.max(np.abs(jac(x)))),
                                  nfree=len(fr), optimizer="nlm", engine="nlm", convergence=res["code"],
                                  iterations=res["iterations"])
        if optimizer == "nloptr":
            # R: nloptr::nloptr(x0=c(sigma2.init, tau2.init, rho.init, gamma2.init, phi.init), .ll.rma.mv, opts=optcontrol)
            # with .chkopt() adding algorithm="NLOPT_LN_BOBYQA" and ftol_rel=1e-8 when absent, then .chkconv(): the status
            # must be 1 to 4.  The routine is the translation of NLopt 2.10.1's BOBYQA behind nloptr 2.2.1 (_nlopt.py) on R's
            # whole vector (see nlminb above).  Other NLopt algorithms are not translated.
            from . import _nlopt

            oc = dict(optcontrol or {})
            alg = oc.pop("algorithm", "NLOPT_LN_BOBYQA")
            if alg != "NLOPT_LN_BOBYQA":
                raise NotImplementedError("nloptr algorithm '%s' is not implemented (only NLOPT_LN_BOBYQA)." % alg)
            oc.setdefault("ftol_rel", 1e-8)
            start, pos = self._r_start(par0)
            try:
                res = _nlopt.nloptr_bobyqa(start, lambda z: float(self.negll(embed(np.asarray(z, dtype=float)[pos][fr]))),
                                           opts=oc)
            except (RuntimeError, ArithmeticError, np.linalg.LinAlgError, ValueError):
                raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(rma.mv) for more "
                                 "details on the optimization routines.") from None
            if not (1 <= res["status"] <= 4):
                raise ValueError("Optimizer (nloptr::nloptr) did not achieve convergence (status = %d)." % res["status"])
            x = np.asarray(res["solution"], dtype=float)[pos][fr]
            no_grad = self.vccon is not None or self.nearpd
            return embed(x), dict(converged=True, gnorm=np.nan if no_grad else float(np.max(np.abs(jac(x)))),
                                  nfree=len(fr), optimizer="nloptr", engine="nloptr NLOPT_LN_BOBYQA", convergence=res["status"],
                                  iterations=res["iterations"])
        if optimizer in ("hjk", "nmk", "mads"):
            # R: dfoptim::<optimizer>(par=c(sigma2.init, tau2.init, rho.init, gamma2.init, phi.init), .ll.rma.mv,
            # control=optcontrol) followed by .chkconv(): hjk and nmk must return convergence 0; mads must return a final
            # mesh size ("convergence") of at most optcontrol$tol, which .chkopt() sets to 1e-6 (and trace to FALSE)
            # when absent.  The routines are the translation of dfoptim 2023.1.0 (_dfoptim.py) on R's whole vector (see
            # nlminb above).  An error inside the call (an unknown control name, for example) is R's try-error; R's
            # warnings are suppressed there (suppressWarnings) unless verbose.  hjk() draws from R's global random
            # number stream (sample.int), mads() seeds it itself (control$seed, 1138).
            from . import _dfoptim
            from ._rhelp import r_as_character_num as _r_as_character_num

            start, pos = self._r_start(par0)
            optcontrol = dict(optcontrol or {})
            if optimizer == "mads":
                optcontrol.setdefault("trace", False)
                optcontrol.setdefault("tol", 1e-06)
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", _dfoptim.DfoptimWarning)
                    res = getattr(_dfoptim, optimizer)(
                        start, lambda z: self.negll(embed(np.asarray(z, dtype=float)[pos][fr])), control=optcontrol)
            except (RuntimeError, ArithmeticError, np.linalg.LinAlgError, ValueError):
                raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(rma.mv) for more "
                                 "details on the optimization routines.") from None
            if optimizer == "mads":
                bad = res["convergence"] > optcontrol["tol"]
            else:
                bad = res["convergence"] != 0
            if bad:
                raise ValueError("Optimizer (dfoptim::%s) did not achieve convergence (convergence = %s)."
                                 % (optimizer, _r_as_character_num(res["convergence"])))
            x = np.asarray(res["par"], dtype=float)[pos][fr]
            no_grad = self.vccon is not None or self.nearpd
            return embed(x), dict(converged=True, gnorm=np.nan if no_grad else float(np.max(np.abs(jac(x)))),
                                  nfree=len(fr), optimizer=optimizer, engine="dfoptim::%s" % optimizer,
                                  convergence=res["convergence"], feval=res["feval"])
        from scipy import optimize
        if optimizer == "optim":
            if optmethod == "Nelder-Mead":
                x, ok = _simplex(fun, x0)
                engine = "scipy Nelder-Mead"
            else:
                opts = {"BFGS": dict(gtol=1e-9, maxiter=10000), "CG": dict(gtol=1e-9, maxiter=10000),
                        "L-BFGS-B": dict(ftol=1e-15, gtol=1e-10, maxiter=10000, maxfun=100000)}.get(optmethod)
                if opts is None:
                    raise NotImplementedError("optmethod='%s' is not implemented." % optmethod)
                res = optimize.minimize(fun, x0, jac=jac, method=optmethod, options=opts)
                x, ok = res.x, bool(res.success) or float(np.max(np.abs(jac(res.x)))) < 1e-5
                if not ok and optmethod == "BFGS" and res.status == 2 and np.isfinite(res.fun):
                    # The line search found no further decrease ("precision loss").  R's optim(method="BFGS") handles
                    # this by restarting from the steepest-descent direction and returns convergence 0 when the restart
                    # does not lower the function by more than reltol * (|f| + reltol).  The same rule is applied here.
                    reltol = float((optcontrol or {}).get("reltol", np.sqrt(_EPS)))
                    for _ in range(5):
                        f_old = float(res.fun)
                        res = optimize.minimize(fun, res.x, jac=jac, method="BFGS", options=opts)
                        x = res.x
                        if res.success or abs(f_old - float(res.fun)) <= reltol * (abs(f_old) + reltol):
                            ok = np.isfinite(res.fun)
                            break
                engine = "scipy %s (analytic gradient)" % optmethod
        elif optimizer == "optimParallel":
            res = optimize.minimize(fun, x0, jac=jac, method="L-BFGS-B",
                                    options=dict(ftol=1e-15, gtol=1e-10, maxiter=10000, maxfun=100000))
            x, ok = res.x, bool(res.success) or float(np.max(np.abs(jac(res.x)))) < 1e-5
            engine = "scipy L-BFGS-B (stand-in for optimParallel)"
        elif optimizer in ("uobyqa", "newuoa", "bobyqa"):
            try:
                res = optimize.minimize(fun, x0, method="COBYQA", options=dict(final_tr_radius=1e-10, maxiter=100000))
                engine = "scipy COBYQA (stand-in for %s)" % optimizer
            except Exception:  # pragma: no cover - scipy without COBYQA
                res = optimize.minimize(fun, x0, method="Powell", options=dict(xtol=1e-10, ftol=1e-14, maxiter=100000))
                engine = "scipy Powell (stand-in for %s)" % optimizer
            x, ok = res.x, bool(res.success)
        elif optimizer == "subplex":
            x, ok = _simplex(fun, x0)
            engine = "scipy Nelder-Mead (stand-in for subplex)"
        else:
            raise NotImplementedError("optimizer='%s' is not implemented." % optimizer)
        gn = float(np.max(np.abs(jac(x))))
        if not ok:
            raise ValueError("Optimizer (%s) did not achieve convergence." % optimizer)
        return embed(x), dict(converged=True, gnorm=gn, nfree=len(fr), optimizer=optimizer, engine=engine)


_NLM_ARGS = {"hessian": bool, "typsize": None, "fscale": float, "print.level": int, "ndigit": int, "gradtol": float,
             "stepmax": float, "steptol": float, "iterlim": int, "check.analyticals": bool}


def _nlm_args(optcontrol):
    """R pastes the entries of optcontrol into the call as name=value (numbers with 15 significant digits) and nlm()
    takes those it has as arguments; any other name is passed on to the objective, which does not know it (an error)."""
    out = {}
    for k, v in dict(optcontrol or {}).items():
        name = str(k).replace("_", ".")
        if name not in _NLM_ARGS:
            raise ValueError("unused argument (%s = %s)" % (k, v))
        if np.ndim(v) != 0:
            raise NotImplementedError("optimizer 'nlm': a vector-valued control argument ('%s') is not implemented." % k)
        if isinstance(v, (bool, np.bool_)):
            v = bool(v)
        elif isinstance(v, (int, np.integer)):
            v = int(v)
        else:
            v = float("%.15g" % float(v))  # as.character() of a double
        if name == "check.analyticals":
            continue  # no gradient attribute: nothing to check
        out[name.replace(".", "_")] = v
    return out


def _simplex(fun, x0):
    """Nelder-Mead to a tight tolerance (restarted once)."""
    from scipy import optimize

    x = np.asarray(x0, dtype=float)
    ok = False
    for _ in range(3):
        res = optimize.minimize(fun, x, method="Nelder-Mead",
                                options=dict(xatol=1e-10, fatol=1e-13, maxiter=40000, maxfev=40000, adaptive=True))
        x, ok = res.x, bool(res.success)
    return x, ok
