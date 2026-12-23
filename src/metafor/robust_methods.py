# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of robust() for rma.uni and rma.mv objects from the R package 'metafor' 5.3-4
# (robust.r, robust.rma.uni.r, robust.rma.mv.r; pinned commit 0031b3e), including the
# clubSandwich=TRUE branch.  For that branch the computations of the R package 'clubSandwich'
# 0.6.x that metafor calls (vcovCR, coef_test, conf_int, Wald_test with constrain_zero) are
# translated here as well.  Original R code Copyright (C) Wolfgang Viechtbauer (metafor) and
# James E. Pustejovsky (clubSandwich, GPL-3).  This version is distributed under GPL-2.0-or-later
# (clubSandwich parts GPL-3).  See PROVENANCE-robust-methods.md.
"""robust(): cluster-robust tests and confidence intervals for rma.uni and rma.mv models.

The core works on a plain dict ``F`` of R-named model quantities (see ``fit_from_rma``), so it can
be checked against R apart from the model fit.  ``robust_rma(x, cluster, ...)`` is the public entry
for RmaUni / RmaMv objects; robust.robust() dispatches to it.
"""

import copy
import math
import warnings
from ._warn import MetaforWarning

import numpy as np
from scipy import stats

_EPS = np.finfo(float).eps


class RobustError(ValueError):
    """An R stop() raised by robust()."""


class RobustResult(dict):
    """R-named results of robust() (keys as in R: 'ci.lb', 'QMdf', ...)."""


# ---------------------------------------------------------------- small R helpers

def _chol_upper(A):
    """R's chol(): upper triangular R with R'R = A (uses the upper triangle of A)."""
    A = np.asarray(A, dtype=float)
    U = np.triu(A)
    S = U + np.triu(A, 1).T
    L = np.linalg.cholesky(S)  # raises LinAlgError if not positive definite
    return L.T


def _chol2inv_chol(A):
    U = _chol_upper(A)
    Ui = np.linalg.inv(U)
    return Ui @ Ui.T


def _matrix_power(x, p, tol=-12):
    """clubSandwich:::matrix_power (eigen(symmetric=TRUE); eigenvalues <= 1e-12 set to 0)."""
    x = np.asarray(x, dtype=float)
    if not np.all(np.isfinite(x)):   # R's eigen(); eigh() stops here only with some LAPACK builds
        raise RobustError("infinite or missing values in 'x'")
    S = np.tril(x) + np.tril(x, -1).T  # LAPACK dsyevr in R reads the lower triangle
    val, vec = np.linalg.eigh(S)
    keep = val > 10.0 ** tol
    val_p = np.where(keep, np.power(np.where(keep, val, 1.0), p), 0.0)
    return vec @ (val_p[:, None] * vec.T)


def _solve_r(A):
    """R's solve(A) with its 'computationally singular' check (rcond < .Machine$double.eps)."""
    A = np.asarray(A, dtype=float)
    try:
        inv = np.linalg.inv(A)
    except np.linalg.LinAlgError:
        raise RobustError("Lapack routine dgesv: system is exactly singular")
    from scipy.linalg import lapack, lu_factor
    lu, _ = lu_factor(A)
    rc = lapack.dgecon(lu, np.linalg.norm(A, 1), norm="1")[0]  # R: La_solve -> dgecon("1")
    if not rc >= _EPS:
        raise RobustError("system is computationally singular: reciprocal condition number = %g" % rc)
    return inv


def _match_arg(arg, choices):
    """R's match.arg(arg, choices) for a single string (exact, then unique partial match)."""
    if arg in choices:
        return arg
    hits = [c for c in choices if isinstance(arg, str) and c.startswith(arg)]
    if len(hits) == 1 and arg != "":
        return hits[0]
    raise RobustError("'arg' should be one of " + ", ".join("“%s”" % c for c in choices))


def _pt2(t, df):
    """2 * pt(|t|, df, lower.tail=FALSE)."""
    t = np.abs(np.asarray(t, dtype=float))
    df = np.broadcast_to(np.asarray(df, dtype=float), t.shape)
    out = np.empty(t.shape)
    for i, (tt, d) in enumerate(zip(t.ravel(), df.ravel())):
        if np.isnan(tt) or np.isnan(d):
            out.flat[i] = np.nan
        elif np.isinf(d):
            out.flat[i] = 2 * stats.norm.sf(tt)
        else:
            out.flat[i] = 2 * stats.t.sf(tt, d)
    return out


def _qt_newton(p, d, upper):
    """t quantile for one finite df, equal to R's qt() to about 1e-15 relative.  scipy's quantile alone is off by up
    to 1e-11 relative (2.22813885196494 instead of R's 2.22813885198627 for p = 0.025, df = 10), which moves a
    confidence limit near zero by more than the comparison tolerance; three Newton steps on the distribution
    function, which is accurate, remove the error."""
    x = float(stats.t.isf(p, d) if upper else stats.t.ppf(p, d))
    if not math.isfinite(x):
        return x
    for _ in range(3):
        dens = float(stats.t.pdf(x, d))
        if not dens > 0:
            break
        x += (float(stats.t.sf(x, d)) - p) / dens if upper else -(float(stats.t.cdf(x, d)) - p) / dens
    return x


def _qt_upper(p, df):
    """qt(p, df, lower.tail=FALSE) (vectorised over df)."""
    df = np.atleast_1d(np.asarray(df, dtype=float))
    out = np.empty(df.shape)
    for i, d in enumerate(df):
        if np.isnan(d):
            out[i] = np.nan
        elif np.isinf(d):
            out[i] = stats.norm.isf(p)
        else:
            out[i] = _qt_newton(p, d, True)
    return out


def _qt(p, df):
    """qt(p, df) lower tail (vectorised over df)."""
    df = np.atleast_1d(np.asarray(df, dtype=float))
    out = np.empty(df.shape)
    for i, d in enumerate(df):
        if np.isnan(d):
            out[i] = np.nan
        elif np.isinf(d):
            out[i] = stats.norm.ppf(p)
        else:
            out[i] = _qt_newton(p, d, False)
    return out


def _pf_upper(F, d1, d2):
    if F is None or d1 is None or d2 is None or np.isnan(F) or np.isnan(d1) or np.isnan(d2):
        return np.nan
    if np.isinf(d2):
        return float(stats.chi2.sf(F * d1, d1))
    return float(stats.f.sf(F, d1, d2))


def _rmax0(v):
    """R's max(0, v) for a scalar (NA propagates)."""
    v = float(v)
    return np.nan if np.isnan(v) else max(0.0, v)


def _isna(v):
    if v is None:
        return True
    if isinstance(v, float):
        return math.isnan(v)
    if isinstance(v, (np.floating,)):
        return bool(np.isnan(v))
    return False


def _factor_levels(cl):
    """levels(as.factor(cl)) (sorted unique values; numbers numerically, strings as sorted())."""
    vals = list(dict.fromkeys(cl))
    from .reshape import _lsorted
    return _lsorted(vals)


def _label(v):
    if isinstance(v, (float, np.floating)) and float(v).is_integer():
        return str(int(v))
    return str(v)


def get_digits(digits, xdigits):
    """metafor:::.get.digits (without the .digits / mfopt overrides)."""
    names = ["est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het"]
    res = dict(xdigits) if isinstance(xdigits, dict) else None
    if res is None:
        res = {n: xdigits for n in names} if xdigits is not None else {n: 4 for n in names}
    if digits is not None:
        if isinstance(digits, dict):
            for nm, val in digits.items():
                hits = [n for n in res if n.startswith(nm)]
                if len(hits) == 1:
                    res[hits[0]] = val
        else:
            d0 = np.atleast_1d(digits)[0]
            res = {n: d0 for n in names}
    if "pval" in res and res["pval"] <= 1:
        res["pval"] = 2
    return res


# ---------------------------------------------------------------- the clubSandwich computations

class _CS:
    """vcovCR() state for one model and cluster (clubSandwich:::vcov_CR, form='sandwich')."""

    def __init__(self, F, cluster, type_):
        self.F = F
        X = np.asarray(F["X"], dtype=float)
        k, p = X.shape
        self.levels = _factor_levels(cluster)
        J = len(self.levels)
        if J < 2:
            raise RobustError("Cluster-robust variance estimation will not work when the data only includes a single cluster.")
        idx = [np.array([c == lv for c in cluster]) for lv in self.levels]
        self.idx = idx
        self.J, self.N, self.p = J, k, p
        self.X_list = [X[s, :] for s in idx]
        # weightMatrix()
        if F["class"] == "rma.uni":
            vi = np.asarray(F["vi"], dtype=float)
            tau2 = float(np.atleast_1d(F["tau2"])[0])
            if F["weighted"]:
                wi = 1 / (vi + tau2) if F.get("weights") is None else np.asarray(F["weights"], dtype=float)
            else:
                wi = np.ones(k)
            self.wi_raw = wi
            w_scale = float(np.mean(wi))
            wn = wi / w_scale
            self.W_list = [np.diag(wn[s]) for s in idx]
            self.w_scale = w_scale
            self.inverse_var = F.get("weights") is None and bool(F["weighted"])
            target = [np.diag((vi + tau2)[s]) for s in idx]
        else:
            M = np.asarray(F["M"], dtype=float)
            target = [M[np.ix_(s, s)] for s in idx]
            if F.get("W") is None:
                self.W_list = [_chol2inv_chol(v) for v in target]
            else:
                Wf = np.asarray(F["W"], dtype=float)
                self.W_list = [Wf[np.ix_(s, s)] for s in idx]
            self.w_scale = 1.0
            self.inverse_var = F.get("W") is None
        self.XW_list = [x.T @ w for x, w in zip(self.X_list, self.W_list)]
        if self.inverse_var:
            self.Theta_list = [_chol2inv_chol(w) for w in self.W_list]
        else:
            self.Theta_list = target
        self.type = type_
        if type_ == "CR2":
            UWU = sum(uw @ u for uw, u in zip(self.XW_list, self.X_list))
            M_U = _matrix_power(UWU, -1)
            self.adjustments = self._CR2(M_U)
        elif type_ == "CR3":
            XWX = sum(xw @ x for xw, x in zip(self.XW_list, self.X_list))
            Mi = _chol2inv_chol(XWX)
            IH = [np.eye(x.shape[0]) - x @ Mi @ xw for x, xw in zip(self.X_list, self.XW_list)]
            self.adjustments = [_solve_r(a) for a in IH]
        elif type_ == "CR0":
            self.adjustments = None
        elif type_ == "CR1":
            self.adjustments = _rsqrt_ratio(J, J - 1)
        elif type_ == "CR1p":
            self.adjustments = _rsqrt_ratio(J, J - p)
        elif type_ == "CR1S":
            self.adjustments = _rsqrt_ratio(J * (k - 1), (J - 1) * (k - p))
        self.E_list = self._adjust(self.XW_list)
        ei = np.asarray(F["yi"], dtype=float) - X @ np.asarray(F["beta"], dtype=float)
        self.res_list = [ei[s] for s in idx]
        comps = np.column_stack([e @ r for e, r in zip(self.E_list, self.res_list)])
        v_scale = float(k)
        meat = (comps @ comps.T) * self.w_scale ** 2 / v_scale
        self.bread = self._bread()
        self.v_scale = v_scale
        self.vcov = self.bread @ meat @ self.bread / v_scale

    def _adjust(self, est):
        t, a = self.type, self.adjustments
        if t == "CR0":
            return list(est)
        if t in ("CR1", "CR1p", "CR1S"):
            return [e * a for e in est]
        return [e @ aj for e, aj in zip(est, a)]

    def _CR2(self, M_U):
        Theta_chol = [_chol_upper(th) for th in self.Theta_list]
        U_list, UW_list = self.X_list, self.XW_list
        if self.inverse_var:
            IH = [np.eye(u.shape[0]) - u @ M_U @ uw for u, uw in zip(U_list, UW_list)]
            G_list = [a @ ih @ b @ a.T for a, b, ih in zip(Theta_chol, self.Theta_list, IH)]
        else:
            H_jj = [u @ M_U @ uw for u, uw in zip(U_list, UW_list)]
            uwTwu = sum(uw @ th @ uw.T for uw, th in zip(UW_list, self.Theta_list))
            MUWTWUM = M_U @ uwTwu @ M_U
            G_list = [v @ (th - h @ th - th @ h.T + u @ MUWTWUM @ u.T) @ v.T
                      for th, h, u, v in zip(self.Theta_list, H_jj, U_list, Theta_chol)]
        return [v.T @ _matrix_power(g, -0.5) @ v for v, g in zip(Theta_chol, G_list)]

    def _bread(self):
        F = self.F
        X = np.asarray(F["X"], dtype=float)
        k = X.shape[0]
        if F["class"] == "rma.uni":
            if F["weighted"]:
                wi = self.wi_raw
                XWX = X.T @ (wi[:, None] * X)
            else:
                XWX = X.T @ X
            return _chol2inv_chol(XWX) * k
        if F.get("robust"):
            return _chol2inv_chol(sum(x.T @ w @ x for x, w in _own_blocks(F, X, _chol2inv_chol))) * k
        if F.get("W") is None:
            s2w = F.get("s2w")
            s2w = 1.0 if s2w is None else float(s2w)
            return k * np.asarray(F["vb"], dtype=float) / s2w
        Wf = np.asarray(F["W"], dtype=float)
        return _chol2inv_chol(X.T @ Wf @ X) * k

    # -- get_GH()
    def GH(self):
        M = self.bread / self.v_scale
        E_list = self.E_list
        U_list = self.X_list
        UW_list = self.XW_list
        p = self.p
        J = self.J
        M_U = self.w_scale * M
        M_U_ct = _chol_upper(M_U).T
        ME_list = [M @ e for e in E_list]
        G_list = [me @ _chol_upper(th).T for me, th in zip(ME_list, self.Theta_list)]
        if self.inverse_var:
            H = np.stack([me @ u @ M_U_ct for me, u in zip(ME_list, U_list)], axis=2)  # p x u x J
        else:
            u_ = U_list[0].shape[1]
            H = np.empty((3, p, u_, J))
            MEU = [me @ u for me, u in zip(ME_list, U_list)]
            for j in range(J):
                H[0, :, :, j] = MEU[j] @ M_U_ct
            TWU = [t @ w @ u for t, w, u in zip(self.Theta_list, self.W_list, U_list)]
            for j in range(J):
                H[1, :, :, j] = ME_list[j] @ TWU[j] @ M_U_ct
            S = sum(uw @ twu for uw, twu in zip(UW_list, TWU))
            Omega_ct = _chol_upper(M_U @ S @ M_U).T
            for j in range(J):
                H[2, :, :, j] = MEU[j] @ Omega_ct
        return G_list, H


def _P_array(G_list, H):
    """get_P_array(GH, all_terms=FALSE): J x J x p array."""
    if H.ndim == 3:
        p, u, J = H.shape
        P = np.empty((J, J, p))
        for i in range(p):
            h = H[i, :, :]  # u x J
            P[:, :, i] = -(h.T @ h)
            P[:, :, i][np.diag_indices(J)] += np.array([np.sum(g[i, :] ** 2) for g in G_list])
    else:
        _, p, u, J = H.shape
        P = np.empty((J, J, p))
        for i in range(p):
            h1, h2, h3 = H[0, i], H[1, i], H[2, i]
            uf = h1.T @ h2
            P[:, :, i] = h3.T @ h3 - uf - uf.T
            P[:, :, i][np.diag_indices(J)] += np.array([np.sum(g[i, :] ** 2) for g in G_list])
    return P


def _P_array_all(G_list, H):
    """get_P_array(GH, all_terms=TRUE): q x q x J x J array."""
    if H.ndim == 3:
        q, u, J = H.shape
        P = np.full((q, q, J, J), np.nan)
        for i in range(q):
            for j in range(i, q):
                tmp = -(H[i].T @ H[j])
                tmp[np.diag_indices(J)] += np.array([np.sum(g[i, :] * g[j, :]) for g in G_list])
                P[i, j] = tmp
                if j > i:
                    P[j, i] = tmp.T
    else:
        _, q, u, J = H.shape
        if u == 1:  # R: crossprod() of dropped vectors gives 1 x 1; diag<- then fails
            raise RobustError("replacement diagonal has wrong length")
        P = np.full((q, q, J, J), np.nan)
        for i in range(q):
            for j in range(i, q):
                tmp = H[2, i].T @ H[2, j] - H[0, i].T @ H[1, j] - H[1, i].T @ H[0, j]
                tmp[np.diag_indices(J)] += np.array([np.sum(g[i, :] * g[j, :]) for g in G_list])
                P[i, j] = tmp
                if j > i:
                    P[j, i] = tmp.T
    return P


def _satterthwaite(P):
    V = 2 * np.array([np.sum(P[:, :, i] ** 2) for i in range(P.shape[2])])
    E = np.array([np.trace(P[:, :, i]) for i in range(P.shape[2])])
    return 2 * E ** 2 / V


# ---------------------------------------------------------------- the clubSandwich computations in R's call order

def _r_order():
    """True where the clubSandwich computations run in R's own arithmetic: inside rma_uni._r_linalg_scope(), or where the R-order switch of
    the package is on (_mv_optim._R_LINALG: macOS arm64 with Accelerate by default, METAFOR_MV_RLINALG=0 opts out, =1 opts in elsewhere)."""
    from . import _mv_optim as _mvo
    from .rma_uni import _R_ORDER
    return bool(_R_ORDER[0] or _mvo._R_LINALG)


def _cs_class():
    return _CSR if _r_order() else _CS


def _mm(*ms):
    """R: m1 %*% m2 %*% ... (left to right; dgemv / dgemm as R's matprod chooses)."""
    from . import _mvlinalg as _ml
    out = ms[0]
    for m in ms[1:]:
        out = _ml.mm(out, m)
    return out


def _t(a):
    return np.ascontiguousarray(np.asarray(a, dtype=float).T)


def _rchol(A):
    """R: chol(A) (reference LAPACK DPOTRF on the upper triangle)."""
    from . import _mvlinalg as _ml
    try:
        return _ml.chol(A)
    except _ml.RLinAlgError as e:
        raise np.linalg.LinAlgError(str(e))


def _rchol2inv_chol(A):
    from . import _mvlinalg as _ml
    try:
        return _ml.chol2inv(_ml.chol(A))
    except _ml.RLinAlgError as e:
        raise np.linalg.LinAlgError(str(e))


def _rsum(x):
    """R: sum(x), accumulated left to right in R's (column-major) element order."""
    s = 0.0
    for v in np.ravel(np.asarray(x, dtype=float), order="F").tolist():
        s += v
    return s


def _radd(ms):
    """R: Reduce("+", list)."""
    out = ms[0]
    for m in ms[1:]:
        out = out + m
    return out


def _reigen_sym(x):
    """R: eigen(x, symmetric = TRUE): La_rs = LAPACK dsyevr(jobv 'V', range 'A', uplo 'L', abstol 0) with the optimal workspace, values and
    vectors then reversed (decreasing order).  R calls its own reference LAPACK; here it is the LAPACK SciPy links (Accelerate on macOS), the
    same routine: equal to R to the last bit for the small matrices tried, to a few ulp of the largest eigenvalue otherwise."""
    from scipy.linalg import lapack
    a = np.asfortranarray(np.asarray(x, dtype=float))
    n = a.shape[0]
    if not np.all(np.isfinite(a)):
        raise ValueError("infinite or missing values in 'x'")
    lw, liw, info = lapack.dsyevr_lwork(n, lower=1)
    w, z, m, isuppz, info = lapack.dsyevr(a, compute_v=1, range="A", lower=1, abstol=0.0, lwork=int(lw), liwork=int(liw))
    if info != 0:
        raise np.linalg.LinAlgError("error code %d from Lapack routine 'dsyevr'" % info)
    return w[::-1].copy(), np.ascontiguousarray(z[:, ::-1])


def _rpow(x, p):
    """R: x^p for doubles (R_pow: x * x for p == 2, libm pow otherwise; NaN where pow has no real value)."""
    if p == 2:
        return x * x
    try:
        return math.pow(x, p)
    except (ValueError, OverflowError, ZeroDivisionError):
        return float(np.float_power(x, p)) if x >= 0 else float("nan")


def _rmatrix_power(x, p, tol=-12):
    """clubSandwich:::matrix_power in R's call order: vectors %*% (ifelse(values > 10^tol, values^p, 0) * t(vectors))."""
    val, vec = _reigen_sym(x)
    thr = math.pow(10.0, tol)
    val_p = np.array([_rpow(v, p) if v > thr else 0.0 for v in val.tolist()])
    return _mm(vec, val_p[:, None] * _t(vec))


class _CSR(_CS):
    """_CS with every step in R's call order (clubSandwich 0.6.0 vcov_CR, CR2, CR3, bread, get_GH): products left to right through the BLAS
    R loads, chol() / chol2inv() / solve() as reference LAPACK does them, eigen() through dsyevr, mean() and sum() as R accumulates them."""

    def __init__(self, F, cluster, type_):
        from . import _mvlinalg as _ml
        self.F = F
        X = np.asarray(F["X"], dtype=float)
        k, p = X.shape
        self.levels = _factor_levels(cluster)
        J = len(self.levels)
        if J < 2:
            raise RobustError("Cluster-robust variance estimation will not work when the data only includes a single cluster.")
        idx = [np.array([c == lv for c in cluster]) for lv in self.levels]
        self.idx = idx
        self.J, self.N, self.p = J, k, p
        self.X_list = [X[s, :] for s in idx]
        # weightMatrix()
        if F["class"] == "rma.uni":
            vi = np.asarray(F["vi"], dtype=float)
            tau2 = float(np.atleast_1d(F["tau2"])[0])
            if F["weighted"]:
                wi = 1 / (vi + tau2) if F.get("weights") is None else np.asarray(F["weights"], dtype=float)
            else:
                wi = np.ones(k)
            self.wi_raw = wi
            w_scale = _ml.rmean(wi)
            wn = wi / w_scale
            self.W_list = [np.diag(wn[s]) for s in idx]
            self.w_scale = w_scale
            self.inverse_var = F.get("weights") is None and bool(F["weighted"])
            target = [np.diag((vi + tau2)[s]) for s in idx]
        else:
            M = np.asarray(F["M"], dtype=float)
            target = [M[np.ix_(s, s)] for s in idx]
            if F.get("W") is None:
                self.W_list = [_rchol2inv_chol(v) for v in target]
            else:
                Wf = np.asarray(F["W"], dtype=float)
                self.W_list = [Wf[np.ix_(s, s)] for s in idx]
            self.w_scale = 1.0
            self.inverse_var = F.get("W") is None
        self.XW_list = [_mm(_t(x), w) for x, w in zip(self.X_list, self.W_list)]
        if self.inverse_var:
            self.Theta_list = [_rchol2inv_chol(w) for w in self.W_list]
        else:
            self.Theta_list = target
        self.type = type_
        if type_ == "CR2":
            UWU = _radd([_mm(uw, u) for uw, u in zip(self.XW_list, self.X_list)])
            M_U = _rmatrix_power(UWU, -1)
            self.UWU, self.M_U = UWU, M_U
            self.adjustments = self._CR2(M_U)
        elif type_ == "CR3":
            XWX = _radd([_mm(xw, x) for xw, x in zip(self.XW_list, self.X_list)])
            Mi = _rchol2inv_chol(XWX)
            IH = [np.eye(x.shape[0]) - _mm(x, Mi, xw) for x, xw in zip(self.X_list, self.XW_list)]
            self.adjustments = [self._solve(a) for a in IH]
        elif type_ == "CR0":
            self.adjustments = None
        elif type_ == "CR1":
            self.adjustments = _rsqrt_ratio(J, J - 1)
        elif type_ == "CR1p":
            self.adjustments = _rsqrt_ratio(J, J - p)
        elif type_ == "CR1S":
            self.adjustments = _rsqrt_ratio(J * (k - 1), (J - 1) * (k - p))
        self.E_list = self._adjust(self.XW_list)
        ei = np.asarray(F["yi"], dtype=float) - _mm(X, np.asarray(F["beta"], dtype=float).reshape(-1, 1))[:, 0]
        ei[np.abs(ei) < 100 * _EPS] = 0.0   # residuals.rma
        self.res_list = [ei[s] for s in idx]
        comps = np.column_stack([_mm(e, r.reshape(-1, 1))[:, 0] for e, r in zip(self.E_list, self.res_list)])
        v_scale = float(k)
        meat = _ml.tcrossprod1(comps) * (self.w_scale * self.w_scale) / v_scale
        self.bread = self._bread()
        self.v_scale = v_scale
        self.vcov = _mm(self.bread, meat, self.bread) / v_scale

    @staticmethod
    def _solve(a):
        """R: solve(a) (DGESV on the identity), with the checks and messages of _solve_r."""
        from . import _mvlinalg as _ml
        _solve_r(a)   # singular / computationally singular: the same errors as before
        return _ml.solve(a, np.eye(a.shape[0]))

    def _adjust(self, est):
        t, a = self.type, self.adjustments
        if t == "CR0":
            return list(est)
        if t in ("CR1", "CR1p", "CR1S"):
            return [e * a for e in est]
        return [_mm(e, aj) for e, aj in zip(est, a)]

    def _CR2(self, M_U):
        Theta_chol = [_rchol(th) for th in self.Theta_list]
        U_list, UW_list = self.X_list, self.XW_list
        if self.inverse_var:
            IH = [np.eye(u.shape[0]) - _mm(u, M_U, uw) for u, uw in zip(U_list, UW_list)]
            G_list = [_mm(a, ih, b, _t(a)) for a, b, ih in zip(Theta_chol, self.Theta_list, IH)]
        else:
            H_jj = [_mm(u, M_U, uw) for u, uw in zip(U_list, UW_list)]
            uwTwu = _radd([_mm(uw, th, _t(uw)) for uw, th in zip(UW_list, self.Theta_list)])
            MUWTWUM = _mm(M_U, uwTwu, M_U)
            G_list = [_mm(v, th - _mm(h, th) - _mm(th, _t(h)) + _mm(u, MUWTWUM, _t(u)), _t(v))
                      for th, h, u, v in zip(self.Theta_list, H_jj, U_list, Theta_chol)]
        self.G_list = G_list
        return [_mm(_t(v), _rmatrix_power(g, -0.5), v) for v, g in zip(Theta_chol, G_list)]

    def _bread(self):
        from . import _mvlinalg as _ml
        F = self.F
        X = np.asarray(F["X"], dtype=float)
        k = X.shape[0]
        if F["class"] == "rma.uni":
            if F["weighted"]:
                XWX = _ml.crossprod(X, self.wi_raw[:, None] * X)
            else:
                XWX = _ml.crossprod(X)
            return _rchol2inv_chol(XWX) * k
        if F.get("robust"):
            return _rchol2inv_chol(_radd([_mm(_t(x), w, x) for x, w in _own_blocks(F, X, _rchol2inv_chol)])) * k
        if F.get("W") is None:
            s2w = F.get("s2w")
            s2w = 1.0 if s2w is None else float(s2w)
            return k * np.asarray(F["vb"], dtype=float) / s2w
        Wf = np.asarray(F["W"], dtype=float)
        return _rchol2inv_chol(_mm(_t(X), Wf, X)) * k

    def GH(self):
        M = self.bread / self.v_scale
        E_list = self.E_list
        U_list = self.X_list
        UW_list = self.XW_list
        p = self.p
        J = self.J
        M_U = self.w_scale * M
        M_U_ct = _t(_rchol(M_U))
        ME_list = [_mm(M, e) for e in E_list]
        G_list = [_mm(me, _t(_rchol(th))) for me, th in zip(ME_list, self.Theta_list)]
        if self.inverse_var:
            H = np.stack([_mm(me, u, M_U_ct) for me, u in zip(ME_list, U_list)], axis=2)  # p x u x J
        else:
            u_ = U_list[0].shape[1]
            H = np.empty((3, p, u_, J))
            MEU = [_mm(me, u) for me, u in zip(ME_list, U_list)]
            for j in range(J):
                H[0, :, :, j] = _mm(MEU[j], M_U_ct)
            TWU = [_mm(t, w, u) for t, w, u in zip(self.Theta_list, self.W_list, U_list)]
            for j in range(J):
                H[1, :, :, j] = _mm(ME_list[j], TWU[j], M_U_ct)
            S = _radd([_mm(uw, twu) for uw, twu in zip(UW_list, TWU)])
            Omega_ct = _t(_rchol(_mm(M_U, S, M_U)))
            for j in range(J):
                H[2, :, :, j] = _mm(MEU[j], Omega_ct)
        return G_list, H


def _rP_array(G_list, H):
    """_P_array in R's call order (crossprod() of one matrix is dsyrk, of two is dgemm; rowSums() and diag<- as R does them)."""
    from . import _mvlinalg as _ml
    from . import _rlinalg as _rl
    if H.ndim == 3:
        p, u, J = H.shape
        P = np.empty((J, J, p))
        for i in range(p):
            P[:, :, i] = -_ml.crossprod(H[i, :, :])
    else:
        _, p, u, J = H.shape
        P = np.empty((J, J, p))
        for i in range(p):
            if u == 1:
                uf = _rl.tcrossprod(H[0, i].reshape(-1, 1), H[1, i].reshape(-1, 1))
                P[:, :, i] = _ml.tcrossprod1(H[2, i].reshape(-1, 1)) - uf - uf.T
            else:
                uf = _ml.crossprod(H[0, i], H[1, i])
                P[:, :, i] = _ml.crossprod(H[2, i]) - uf - uf.T
    for i in range(p):
        P[:, :, i][np.diag_indices(J)] += np.array([_rsum(g[i, :] * g[i, :]) for g in G_list])
    return P


def _rP_array_all(G_list, H):
    """_P_array_all in R's call order."""
    from . import _mvlinalg as _ml
    from . import _rlinalg as _rl
    if H.ndim == 3:
        q, u, J = H.shape
        P = np.full((q, q, J, J), np.nan)
        for i in range(q):
            for j in range(i, q):
                if u == 1:
                    tmp = -_rl.tcrossprod(H[i].reshape(-1, 1), H[j].reshape(-1, 1))
                else:
                    tmp = -_ml.crossprod(H[i], H[j])
                tmp[np.diag_indices(J)] += np.array([_rsum(g[i, :] * g[j, :]) for g in G_list])
                P[i, j] = tmp
                if j > i:
                    P[j, i] = tmp.T
    else:
        _, q, u, J = H.shape
        if u == 1:  # R: crossprod() of dropped vectors gives 1 x 1; diag<- then fails
            raise RobustError("replacement diagonal has wrong length")
        P = np.full((q, q, J, J), np.nan)
        for i in range(q):
            for j in range(i, q):
                tmp = _ml.crossprod(H[2, i], H[2, j]) - _ml.crossprod(H[0, i], H[1, j]) - _ml.crossprod(H[1, i], H[0, j])
                tmp[np.diag_indices(J)] += np.array([_rsum(g[i, :] * g[j, :]) for g in G_list])
                P[i, j] = tmp
                if j > i:
                    P[j, i] = tmp.T
    return P


def _rsatterthwaite(P):
    """Satterthwaite_df in R's call order: 2 * sum(diag(x))^2 / (2 * sum(x^2))."""
    V = 2 * np.array([_rsum(P[:, :, i] * P[:, :, i]) for i in range(P.shape[2])])
    E = np.array([_rsum(np.diag(P[:, :, i])) for i in range(P.shape[2])])
    return 2 * (E * E) / V


def _p_array(cs):
    return (_rP_array if isinstance(cs, _CSR) else _P_array)(*cs.GH())


def _sattdf(cs, P):
    return (_rsatterthwaite if isinstance(cs, _CSR) else _satterthwaite)(P)


def _colmajor(A, mask):
    """R: A[mask] for arrays (elements in column-major order)."""
    return np.ravel(A, order="F")[np.ravel(mask, order="F")]


def _uniroot_r(f, lower, upper, tol=_EPS ** 0.25, maxiter=1000):
    """R's uniroot(f, c(lower, upper))$root.  R truncates f(lower), f(upper) to +-DBL_MAX before calling
    zeroin2 (this version in _optim.uniroot passes them unchanged, which matters when f(upper) is Inf)."""
    from ._optim import zeroin2
    dmax = np.finfo(float).max
    fl, fu = f(lower), f(upper)
    if np.isnan(fl) or np.isnan(fu):
        raise ValueError("f.lower = f(lower) is NA" if np.isnan(fl) else "f.upper = f(upper) is NA")
    fl, fu = max(min(fl, dmax), -dmax), max(min(fu, dmax), -dmax)
    if np.sign(fl) * np.sign(fu) > 0:
        raise ValueError("f() values at end points not of opposite sign")

    def fcn(x):  # zeroin.c fcn2: non-finite values replaced
        v = float(f(x))
        if not math.isfinite(v):
            return -dmax if v == -math.inf else dmax
        return v
    return zeroin2(fcn, lower, upper, fl, fu, tol, int(maxiter))[0]


def _saddlepoint_pval(t, Q, eps=1e-10):
    if abs(t) < eps:
        return np.nan, 1.0
    S = np.tril(Q) + np.tril(Q, -1).T
    eig = np.maximum(0, np.linalg.eigvalsh(S)[::-1])
    g = np.concatenate([[1.0], -t ** 2 * eig / np.sum(eig)])

    def s_eq(s):
        with np.errstate(divide="ignore"):
            return float(np.sum(g / (1 - 2 * g * s)))

    if t ** 2 < 1:
        lo, hi = 1 / (2 * np.min(g)), 0.0
    else:
        lo, hi = 0.0, 1 / (2 * np.max(g))
    s = _uniroot_r(s_eq, lo, hi)
    if abs(s) > 0.01:
        r = np.sign(s) * math.sqrt(np.sum(np.log(1 - 2 * g * s)))
        q = s * math.sqrt(2 * np.sum(g ** 2 / (1 - 2 * g * s) ** 2))
        pv = 1 - stats.norm.cdf(r) - stats.norm.pdf(r) * (1 / r - 1 / q)
    else:
        pv = 0.5 - np.sum(g ** 3) / (3 * math.sqrt(math.pi) * np.sum(g ** 2) ** 1.5)
    return s, float(pv)


def _rsqrt_ratio(a, b):
    """R: sqrt(a / b) for doubles: a / 0 is Inf or NaN, and the root of a negative number is NaN with the warning
    'NaNs produced'."""
    r = _fdiv(a, b)
    if r < 0:
        warnings.warn("NaNs produced", MetaforWarning)
        return float("nan")
    return math.sqrt(r)


def _fdiv(a, b):
    """R's a / b for doubles: x / 0 is Inf or NaN, not an error."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return float(np.float64(a) / np.float64(b))


def _hotelling(Q, q, nu):
    delta = max((nu - q + 1) / nu, 0) if not np.isnan(nu) else np.nan
    df = nu - q + 1
    Fstat = delta * Q / q
    pv = _pf_upper(Fstat, q, df) if df > 0 else np.nan
    return {"Fstat": Fstat, "delta": delta, "df_num": q, "df_denom": df, "p_val": pv}


def _wald_testing(C, beta, cs, test):
    """clubSandwich:::Wald_testing for one constraint matrix C (q x p), null constant 0."""
    if np.isnan(cs.vcov).any():      # e.g. type "CR1p" with as many coefficients as clusters: R's chol() (or eigen()) stops
        raise RobustError("Variance-covariance matrix of the contrast is not positive definite. The test cannot be computed.")
    q = C.shape[0]
    G_list, H = cs.GH()
    J = cs.J
    p = cs.p
    vcov = cs.vcov
    ro = isinstance(cs, _CSR)   # R's call order (see _CSR)
    if ro and test in ("HTA", "HTB", "HTZ", "EDF", "EDT"):
        G_list = [_mm(C, g) for g in G_list]
        if H.ndim == 3:
            H = np.stack([_mm(C, H[:, :, j]) for j in range(H.shape[2])], axis=2)
        else:
            Hn = np.empty((3, q, H.shape[2], H.shape[3]))
            for i in range(3):
                for j in range(H.shape[3]):
                    Hn[i, :, :, j] = _mm(C, H[i, :, :, j])
            H = Hn
        P = _rP_array_all(G_list, H)
        Omega = np.array([[_rsum(np.diag(P[a, b])) for b in range(q)] for a in range(q)])
        Om = _rmatrix_power(Omega, -0.5)
    elif test in ("HTA", "HTB", "HTZ", "EDF", "EDT"):
        G_list = [C @ g for g in G_list]
        if H.ndim == 3:
            H = np.stack([C @ H[:, :, j] for j in range(H.shape[2])], axis=2)
        else:
            Hn = np.empty((3, q, H.shape[2], H.shape[3]))
            for i in range(3):
                for j in range(H.shape[3]):
                    Hn[i, :, :, j] = C @ H[i, :, :, j]
            H = Hn
        P = _P_array_all(G_list, H)
        Omega = np.array([[np.trace(P[a, b]) for b in range(q)] for a in range(q)])
        Om = _matrix_power(Omega, -0.5)
    try:
        inv_v = _rchol2inv_chol(_mm(C, vcov, _t(C))) if ro else _chol2inv_chol(C @ vcov @ C.T)
    except np.linalg.LinAlgError:
        raise RobustError("Variance-covariance matrix of the contrast is not positive definite. The test cannot be computed.")
    Cb = C @ beta
    if ro:
        Cb = _mm(C, beta.reshape(-1, 1))
        Q = float(_mm(_t(Cb), inv_v, Cb)[0, 0])
        Cb = Cb[:, 0]
    else:
        Q = float(Cb @ inv_v @ Cb)
    if test == "chi-sq":
        return {"Fstat": Q / q, "delta": 1.0, "df_num": q, "df_denom": np.inf, "p_val": float(stats.chi2.sf(Q, q))}
    if test in ("Naive-F", "Naive-Fp"):
        ddf = J - 1 if test == "Naive-F" else J - p
        if ddf <= 0 and not np.isnan(Q):
            warnings.warn("NaNs produced", MetaforWarning)   # R: pf() with df2 <= 0 gives NaN with this warning
        return {"Fstat": Q / q, "delta": 1.0, "df_num": q, "df_denom": ddf, "p_val": _pf_upper(Q / q, q, ddf)}
    # B_jk[s, t, j, k] = (Om P[,,j,k] Om)[s, t]
    if ro:
        B = np.empty(P.shape)
        for j in range(P.shape[2]):
            for kk in range(P.shape[3]):
                B[:, :, j, kk] = _mm(Om, P[:, :, j, kk], Om)
        _S = _rsum
    else:
        B = np.einsum("sa,abjk,bt->stjk", Om, P, Om)
        _S = np.sum
    if test in ("HTA", "HTB"):
        Cov = np.full((q, q, q, q), np.nan)
        for s in range(q):
            for t in range(s + 1):
                for u in range(s + 1):
                    vmax = t if u == s else u
                    for v in range(vmax + 1):
                        temp = _S(B[s, v] * B[t, u]) + _S(B[s, u] * B[t, v])
                        for a, b, c, d in ((s, t, u, v), (s, t, v, u), (t, s, u, v), (t, s, v, u),
                                           (u, v, s, t), (u, v, t, s), (v, u, s, t), (v, u, t, s)):
                            Cov[a, b, c, d] = temp
        Var = np.array([[Cov[s, t, s, t] for t in range(q)] for s in range(q)])
        if test == "HTA":
            nu = _fdiv(2 * _S(Var), _S(Cov * Cov if ro else Cov ** 2))
        else:
            lower_arr = np.zeros((q, q, q, q), dtype=bool)
            for s in range(q):
                for t in range(s + 1):
                    for u in range(s + 1):
                        vmax = t if u == s else u
                        for v in range(vmax + 1):
                            lower_arr[s, t, u, v] = True
            low = np.tril(np.ones((q, q), dtype=bool))
            nu = _fdiv(2 * _S(Var.T[low.T] if ro else Var[low]), _S(_colmajor(Cov, lower_arr) ** 2 if ro else Cov[lower_arr] ** 2))
        return _hotelling(Q, q, nu)
    if test == "HTZ":
        Var = np.empty((q, q))
        for s in range(q):
            for t in range(s + 1):
                temp = _S(B[s, t] * B[t, s]) + _S(B[s, s] * B[t, t])
                Var[s, t] = Var[t, s] = temp
        nu = _fdiv(q * (q + 1), _S(Var))
        return _hotelling(Q, q, nu)
    # EDF / EDT
    A = Om @ C @ vcov @ C.T @ Om.T
    if np.allclose(A, A.T, rtol=0, atol=100 * _EPS * max(1.0, np.max(np.abs(A)))):
        vals, vecs = np.linalg.eigh(np.tril(A) + np.tril(A, -1).T)
        vals, vecs = vals[::-1], vecs[:, ::-1]
    else:
        vals, vecs = np.linalg.eig(A)
        o = np.argsort(-np.abs(vals))
        vals, vecs = vals[o].real, vecs[:, o].real
    Xv = vecs.T @ Om  # rows x
    df_eig = np.empty(q)
    for r in range(q):
        x = Xv[r]
        df_eig[r] = 1 / np.sum(np.einsum("a,abjk,b->jk", x, P, x) ** 2)
    if test == "EDF":
        df4 = np.maximum(df_eig, 4.1)
        EQ = np.sum(df4 / (df4 - 2))
        VQ = 2 * np.sum(df4 ** 2 * (df4 - 1) / ((df4 - 2) ** 2 * (df4 - 4)))
        if q * VQ > 2 * EQ ** 2:
            delta = (EQ ** 2 * (q - 2) + 2 * q * VQ) / (EQ * (VQ + EQ ** 2))
            df = 4 + 2 * EQ ** 2 * (q + 2) / (q * VQ - 2 * EQ ** 2)
        else:
            delta, df = q / EQ, np.inf
        Fstat = delta * Q / q
        return {"Fstat": Fstat, "delta": delta, "df_num": q, "df_denom": df, "p_val": _pf_upper(Fstat, q, df)}
    t_j = (vecs.T @ Om @ C @ beta) / np.sqrt(vals)
    a_j = df_eig - 0.5
    b_j = 48 * a_j ** 2
    c_j = np.sqrt(a_j * np.log(1 + t_j ** 2 / df_eig))
    z_j = c_j + (c_j ** 3 + 3 * c_j) / b_j - (4 * c_j ** 7 + 33 * c_j ** 5 + 240 * c_j ** 3 + 855 * c_j) / \
        (10 * b_j ** 2 + 8 * b_j * c_j ** 4 + 1000 * b_j)
    Fstat = float(np.mean(z_j ** 2))
    return {"Fstat": Fstat, "delta": 1.0, "df_num": q, "df_denom": np.inf, "p_val": float(stats.chi2.sf(Fstat * q, q))}


# ---------------------------------------------------------------- anova() and predict() on clubSandwich fits

_CS_FAIL = (RobustError, np.linalg.LinAlgError, ValueError, ZeroDivisionError, FloatingPointError)


def is_clubsandwich(x):
    """R: inherits(x, "robust.rma") && x$robumethod == "clubSandwich"."""
    return type(x).__name__.startswith("Robust") and getattr(x, "robumethod", None) == "clubSandwich" \
        and getattr(getattr(x, "robust_result", None), "cs", None) is not None


def _cs_of(x):
    return x.robust_result.cs


def _contrast_P(cs, C):
    """clubSandwich::linear_contrast(): the P array of the contrasts C (q x p), as get_GH() followed by the
    transformations of G and H and get_P_array().  For a model with weights (H is a 4-d array) the transformation of H is
    array_multiply() applied to the wrong dimension: it stops, except for a single coefficient, where it recycles."""
    ro = isinstance(cs, _CSR)
    mm = _mm if ro else (lambda a, b: a @ b)
    q = C.shape[0]
    G_list, H = cs.GH()
    G_list = [mm(C, g) for g in G_list]
    if H.ndim == 3:
        H = np.stack([mm(C, H[:, :, j]) for j in range(H.shape[2])], axis=2)
    else:
        if H.shape[1] != 1:
            raise RobustError("non-conformable arguments")
        Hn = np.empty((3, q, 1, H.shape[3]))
        for i in range(3):
            Hn[i, :, 0, :] = (C[:, 0] * H[i, 0, 0, 0])[:, None]
        H = Hn
    return (_rP_array if ro else _P_array)(G_list, H)


def linear_contrast(cs, beta, C, test, level=0.95, p_values=False):
    """clubSandwich::linear_contrast() for the vcovCR state ``cs`` of a fit with coefficients ``beta``: a dict with Est,
    SE, df, CI_L, CI_U (and p_val).  Warnings are issued as R's are."""
    if level <= 0 or level >= 1:
        raise RobustError("Confidence level must be between 0 and 1.")
    C = np.atleast_2d(np.asarray(C, dtype=float))
    beta = np.asarray(beta, dtype=float).ravel()
    p = len(beta)
    if test == "saddlepoint":
        raise RobustError("test = 'saddlepoint' is not currently supported  because saddlepoint confidence intervals "
                          "do not have a closed-form solution.")
    ro = isinstance(cs, _CSR)
    q = C.shape[0]
    est = _mm(C, beta.reshape(-1, 1))[:, 0] if ro else C @ beta
    vcc = _mm(C, cs.vcov, _t(C)) if ro else C @ cs.vcov @ C.T
    d = np.diag(vcc)
    if np.any(d < 0):
        warnings.warn("NaNs produced", MetaforWarning)
    with np.errstate(invalid="ignore"):
        SE = np.sqrt(d)
    J = cs.J
    if test == "Satterthwaite":
        with np.errstate(divide="ignore", invalid="ignore"):   # R: 0/0 is NaN, without a warning
            df = _sattdf(cs, _contrast_P(cs, C))
    else:
        df = np.full(q, {"z": np.inf, "naive-t": J - 1.0, "naive-tp": float(J - p)}[test])
    if np.any((df <= 0) & ~np.isnan(df)):
        warnings.warn("NaNs produced", MetaforWarning)   # R: qt() of a non-positive df
    crit = _qt(1 - (1 - level) / 2, df)
    out = {"Est": est, "SE": SE, "df": df, "CI_L": est - SE * crit, "CI_U": est + SE * crit}
    if p_values:
        with np.errstate(divide="ignore", invalid="ignore"):
            t = est / SE
        if np.any((df <= 0) & ~np.isnan(df) & ~np.isnan(t)):
            warnings.warn("NaNs produced", MetaforWarning)   # R: pt() of a non-positive df
        out["p_val"] = _pt2(t, np.where(df <= 0, np.nan, df))
    return out


def cs_wald_test(x, C, beta, msg):
    """clubSandwich::Wald_test(x, vcov = x$vb, test = x$wald_test, constraints = C) as anova.rma() calls it: (QM, QMdf,
    QMp) with QM = max(0, Fstat); a failure stops with ``msg``."""
    try:
        w = _wald_testing(np.asarray(C, dtype=float), np.asarray(beta, dtype=float).ravel(), _cs_of(x), x.wald_test)
    except _CS_FAIL:
        raise RobustError(msg)
    return _rmax0(w["Fstat"]), (w["df_num"], w["df_denom"]), w["p_val"]


def cs_anova_X(x, X, rhs_given):
    """The 'X' branch of anova.rma() for a clubSandwich fit: a dict with Xb, se, zval, pval, ddf, QM, QMdf, QMp."""
    m = X.shape[0]
    beta = np.asarray(x.beta, dtype=float).ravel()
    try:
        lc = linear_contrast(_cs_of(x), beta, X, x.coef_test, p_values=True)
    except _CS_FAIL:
        raise RobustError("Could not obtain the cluster-robust test(s) (use verbose=TRUE for more details).")
    if rhs_given:
        warnings.warn("Cannot use 'rhs' argument for 'robust.rma' objects based on 'clubSandwich'.", MetaforWarning)
    with np.errstate(divide="ignore", invalid="ignore"):
        zval = lc["Est"] / lc["SE"]
    QM = QMp = np.nan
    QMdf = np.nan
    if np.linalg.matrix_rank(X) == m:
        QM, QMdf, QMp = cs_wald_test(x, X, beta, "Could not obtain the cluster-robust omnibus Wald test "
                                                  "(use verbose=TRUE for more details).")
    return {"Xb": lc["Est"], "se": lc["SE"], "zval": zval, "pval": lc["p_val"], "ddf": lc["df"],
            "QM": QM, "QMdf": QMdf, "QMp": QMp}


def cs_predict_ci(x, X_new, lvl):
    """The confidence interval block of predict.rma() for a clubSandwich fit: (pred, se, vpred, ddf, test) with the
    degrees of freedom of the linear contrasts and x$test as R sets it."""
    if x.coef_test == "saddlepoint":
        raise RobustError("Cannot use method when saddlepoint correction was used.")
    try:
        lc = linear_contrast(_cs_of(x), np.asarray(x.beta, dtype=float).ravel(), X_new, x.coef_test, level=1 - lvl)
    except _CS_FAIL:
        raise RobustError("Could not obtain the linear contrast(s) (use verbose=TRUE for more details).")
    test = {"z": "z", "naive-t": "t", "naive-tp": "t", "Satterthwaite": "t"}[x.coef_test]
    return lc["Est"], lc["SE"], lc["SE"] ** 2, lc["df"], test


def _own_blocks(F, X, chol2inv):
    """clubSandwich:::findCluster.rma.mv() and weightMatrix.rma.mv(): the rows of X and the weight matrix of each level of
    the random effect with the fewest levels."""
    facs = F.get("nest_factors") or []
    if not facs:
        raise RobustError("No clustering variable specified.")
    own = min(facs, key=lambda f: len(set(f)))
    if not _nested_ok(own, facs):
        raise RobustError("Random effects are not nested within clustering")
    out = []
    for lv in _factor_levels(own):
        s = np.array([c == lv for c in own])
        w = (chol2inv(np.asarray(F["M"], dtype=float)[np.ix_(s, s)]) if F.get("W") is None
             else np.asarray(F["W"], dtype=float)[np.ix_(s, s)])
        out.append((X[s, :], w))
    return out


def _nested_ok(cluster, facs):
    """clubSandwich:::test_nested: every level of each random-effects factor sits in one cluster."""
    for fac in facs:
        seen = {}
        for f, c in zip(fac, cluster):
            if f in seen and seen[f] != c:
                return False
            seen[f] = c
    return True


# ---------------------------------------------------------------- robust()

_OKDOTS = ("vcov", "coef_test", "conf_test", "wald_test", "verbose")


def robust_fit(F, cluster=None, adjust=True, clubSandwich=False, digits=None, **ddd):
    """robust_fit_() with R's arithmetic for the clubSandwich branch: 0/0 and x/0 give NaN and Inf without NumPy's own
    warnings (R's 'NaNs produced' warnings are issued explicitly)."""
    if clubSandwich:
        with np.errstate(all="ignore"):
            return _robust_fit(F, cluster, adjust=adjust, clubSandwich=clubSandwich, digits=digits, **ddd)
    return _robust_fit(F, cluster, adjust=adjust, clubSandwich=clubSandwich, digits=digits, **ddd)


def _robust_fit(F, cluster=None, adjust=True, clubSandwich=False, digits=None, **ddd):
    """robust.rma.uni / robust.rma.mv on a dict F of R-named model quantities.

    F keys: class ('rma.uni' or 'rma.mv'), X, yi, beta, vb, k, k.all, p, m, btt (1-based), int.only,
    level, not.na, subset, digits; rma.uni: vi, tau2, weighted, weights; rma.mv: M, W, and
    'nest_factors' (list of random-effects grouping vectors, for clubSandwich's nesting check).
    ``cluster`` must have the length of the original data (k.all).  Returns (RobustResult, warnings).
    """
    wlist = []
    if F["class"] == "rma.uni" and F.get("subclass") in ("rma.ls", "rma.gen", "rma.uni.selmodel"):
        raise RobustError('Method not available for objects of class "%s".' % F["subclass"])
    if F.get("yi") is None or F.get("X") is None:
        raise RobustError("Information needed for the method is not available in the model object.")
    if cluster is None:
        raise RobustError("Must specify the 'cluster' variable.")
    digits = get_digits(digits, F.get("digits"))
    from .rma_uni import _level
    level = _level(F["level"])
    extra = [k_ for k_ in ddd if k_ not in _OKDOTS]
    if extra:
        msg = "Extra argument%s(%s) disregarded." % ("s " if len(extra) > 1 else " ", ", ".join("'%s'" % e for e in extra))
        wlist.append(msg)
        warnings.warn(msg, MetaforWarning)
    cluster = list(np.asarray(cluster, dtype=object).tolist())
    if len(cluster) != F["k.all"]:
        raise RobustError("Length of the variable specified via 'cluster' (%d) does not correspond to the size of the "
                          "original dataset (%d)." % (len(cluster), F["k.all"]))
    if F.get("subset") is not None:
        sub = np.asarray(F["subset"])
        if sub.dtype == bool or set(np.unique(sub).tolist()) <= {0, 1, 0.0, 1.0} and len(sub) == len(cluster):
            cluster = [c for c, s in zip(cluster, sub) if s]
        else:
            cluster = [cluster[int(i) - 1] for i in sub]
    nn = np.asarray(F["not.na"]).astype(bool)
    if len(cluster) != len(nn):     # R: a trimfill() result of a fit with 'subset', whose k.all counts the excluded studies
        raise RobustError("subscript out of bounds")
    cluster = [c for c, s in zip(cluster, nn) if s]
    if any(_isna(c) for c in cluster):
        raise RobustError("No missing values allowed in 'cluster' variable.")
    if len(cluster) == 0:
        raise RobustError("Cannot find 'cluster' variable (or it has zero length).")
    n = len(set(cluster))
    p = int(F["p"])
    dfs = n - p
    if not clubSandwich and dfs <= 0:
        raise RobustError("Number of clusters (%d) must be larger than the number of fixed effects (%d)." % (n, p))
    X = np.asarray(F["X"], dtype=float)
    yi = np.asarray(F["yi"], dtype=float)
    beta = np.asarray(F["beta"], dtype=float).ravel()
    k = X.shape[0]
    btt = [int(b) - 1 for b in np.atleast_1d(F["btt"])]
    m = int(F["m"])
    res = RobustResult()

    if clubSandwich:
        vt = _match_arg(ddd.get("vcov", "CR2"), ["CR0", "CR1", "CR1p", "CR1S", "CR2", "CR3"])
        ct = _match_arg(ddd.get("coef_test", "Satterthwaite"), ["z", "naive-t", "naive-tp", "Satterthwaite", "saddlepoint"])
        if ddd.get("conf_test") is None:
            cft = ct
            if cft == "saddlepoint":
                cft = "Satterthwaite"
                msg = "Cannot use 'saddlepoint' for conf_test() - using 'Satterthwaite' instead."
                wlist.append(msg)
                warnings.warn(msg, MetaforWarning)
        else:
            cft = _match_arg(ddd["conf_test"], ["z", "naive-t", "naive-tp", "Satterthwaite"])
        wt = _match_arg(ddd.get("wald_test", "HTZ"), ["chi-sq", "Naive-F", "Naive-Fp", "HTA", "HTB", "HTZ", "EDF", "EDT"])
        try:
            if F["class"] == "rma.mv":
                if F.get("withR"):
                    raise RobustError("vcovCR.rma.mv() does not work with fixed correlation matrices in the R argument.")
                if not _nested_ok(cluster, F.get("nest_factors") or []):
                    raise RobustError("Random effects are not nested within clustering variable.")
            cs = _cs_class()(F, cluster, vt)
        except (RobustError, np.linalg.LinAlgError, ValueError):
            raise RobustError("Could not obtain the cluster-robust variance-covariance matrix (use verbose=TRUE for more details).")
        vb = cs.vcov
        J = cs.J
        try:
            if np.any(np.diag(vb) < 0):
                warnings.warn("NaNs produced", MetaforWarning)   # R: sqrt() of a negative variance
            SE = np.sqrt(np.diag(vb))
            tstat = beta / SE
            P = None
            if ct in ("Satterthwaite", "saddlepoint"):
                P = _p_array(cs)
            coef = {"beta": beta.copy(), "SE": SE, "null_value": np.zeros(p), "tstat": tstat}
            if ct == "z":
                coef["df_z"] = np.full(p, np.inf)
                coef["p_z"] = _pt2(tstat, np.inf)
            elif ct == "naive-t":
                coef["df_t"] = np.full(p, J - 1.0)
                coef["p_t"] = _pt2(tstat, J - 1)
            elif ct == "naive-tp":
                coef["df_tp"] = np.full(p, J - float(p))
                coef["p_tp"] = _pt2(tstat, J - p)
            elif ct == "Satterthwaite":
                coef["df_Satt"] = _sattdf(cs, P)
                coef["p_Satt"] = _pt2(tstat, coef["df_Satt"])
            else:
                sp = [_saddlepoint_pval(tstat[i], P[:, :, i]) for i in range(p)]
                coef["saddlepoint"] = np.array([s for s, _ in sp])
                coef["p_saddle"] = np.array([pv for _, pv in sp])
            if ct != "z" and ct != "saddlepoint":
                dfv = np.asarray(coef.get("df_t", coef.get("df_tp", coef.get("df_Satt"))), dtype=float)
                if np.any((dfv <= 0) & ~np.isnan(dfv) & ~np.isnan(tstat)):
                    warnings.warn("NaNs produced", MetaforWarning)   # R: pt() with a non-positive df
        except (np.linalg.LinAlgError, ValueError):
            raise RobustError("Could not obtain the cluster-robust tests (use verbose=TRUE for more details).")
        try:
            clevel = 1 - level
            if cft == "Satterthwaite":
                P2 = P if P is not None else _p_array(cs)
                dfc = _sattdf(cs, P2)
            else:
                dfc = np.full(p, {"z": np.inf, "naive-t": J - 1.0, "naive-tp": J - float(p)}[cft])
            if np.any((dfc <= 0) & ~np.isnan(dfc)):
                warnings.warn("NaNs produced", MetaforWarning)   # R: qt() with a non-positive df
            crit = _qt(1 - (1 - clevel) / 2, dfc)
            conf = {"beta": beta.copy(), "SE": SE, "df": dfc, "CI_L": beta - SE * crit, "CI_U": beta + SE * crit}
        except (np.linalg.LinAlgError, ValueError):
            raise RobustError("Could not obtain the cluster-robust confidence intervals (use verbose=TRUE for more details).")
        if F["int.only"]:
            wald = np.nan
        else:
            try:
                C = np.eye(p)[btt, :]
                wald = _wald_testing(C, beta, cs, wt)
                wald = {"test": wt, **wald}
            except (RobustError, np.linalg.LinAlgError, ValueError, ZeroDivisionError, FloatingPointError):
                msg = "Could not obtain the cluster-robust omnibus Wald test (use verbose=TRUE for more details)."
                wlist.append(msg)
                warnings.warn(msg, MetaforWarning)
                wald = {"Fstat": np.nan, "df_num": np.nan, "df_denom": np.nan}
        se = SE
        zval = np.where(np.isinf(tstat), np.nan, tstat)
        pval = {"z": coef.get("p_z"), "naive-t": coef.get("p_t"), "naive-tp": coef.get("p_tp"),
                "Satterthwaite": coef.get("p_Satt"), "saddlepoint": coef.get("p_saddle")}[ct]
        dfs = {"z": coef.get("df_z"), "naive-t": coef.get("df_t"), "naive-tp": coef.get("df_tp"),
               "Satterthwaite": coef.get("df_Satt"), "saddlepoint": np.array([np.nan])}[ct]
        dfs = np.asarray(dfs, dtype=float)
        ci_lb, ci_ub = conf["CI_L"], conf["CI_U"]
        if F["int.only"]:
            QM = _rmax0(zval[0] ** 2)
            QMdf = [1.0, float(dfs[0])]
            QMp = float(pval[0])
        else:
            QM = _rmax0(wald["Fstat"])
            QMdf = [float(wald["df_num"]), _rmax0(wald["df_denom"])]
            QMp = wald.get("p_val")
        res.cs = cs   # kept for anova() and predict(), which recompute their tests from it as R does
        res["sandwiches"] = {"coef_test": coef, "conf_int": conf, "Wald_test": wald}
        res["coef_test"], res["conf_test"], res["wald_test"] = ct, cft, wt
        vbest = vt
        meat = np.nan
        cluster_o = cluster
    else:
        ocl = sorted(range(k), key=lambda i: cluster[i])  # order(): stable
        ocl = np.array(ocl, dtype=int)
        Xo = X[ocl, :]
        if F["class"] == "rma.uni":
            if F["weighted"]:
                if F.get("weights") is None:
                    wi = 1 / (np.asarray(F["vi"], dtype=float) + float(np.atleast_1d(F["tau2"])[0]))
                    wi = wi[ocl]
                    bread = np.asarray(F["vb"], dtype=float) @ (Xo.T * wi[None, :])
                else:
                    from .rma_uni import _invcalc
                    A = np.asarray(F["weights"], dtype=float)[ocl]
                    stXAX = _invcalc(Xo, np.diag(A), k)
                    bread = stXAX @ (Xo.T * A[None, :])
            else:
                from .rma_uni import _invcalc
                stXX = _invcalc(Xo, np.eye(k), k)
                bread = stXX @ Xo.T
        else:
            if F.get("W") is None:
                try:
                    W = _chol2inv_chol(np.asarray(F["M"], dtype=float)[np.ix_(ocl, ocl)])
                except np.linalg.LinAlgError:
                    raise RobustError("Cannot invert marginal var-cov matrix.")
                bread = np.asarray(F["vb"], dtype=float) @ Xo.T @ W
            else:
                A = np.asarray(F["W"], dtype=float)[np.ix_(ocl, ocl)]
                stXAX = _chol2inv_chol(Xo.T @ A @ Xo)
                bread = stXAX @ Xo.T @ A
        ei = (yi - X @ beta)[ocl]
        cl_o = [cluster[i] for i in ocl]
        meat_o = np.zeros((k, k))
        for lv in dict.fromkeys(cl_o):
            s = np.array([c == lv for c in cl_o])
            meat_o[np.ix_(s, s)] = np.outer(ei[s], ei[s])
        vb = bread @ meat_o @ bread.T
        vbest = "CR0"
        if adjust is True:
            vb = (n / dfs) * vb
            vbest = "CR1"
        if isinstance(adjust, str) and adjust in ("Stata", "Stata1"):
            vb = (n / (n - 1) * (k - 1) / (k - p)) * vb
            vbest = "CR1.S1"
        if isinstance(adjust, str) and adjust == "Stata2":
            vb = (n / (n - 1)) * vb
            vbest = "CR1.S2"
        is0 = np.diag(vb) < 100 * _EPS
        vb[is0, :] = np.nan
        vb[:, is0] = np.nan
        se = np.sqrt(np.diag(vb))
        zval = beta / se
        pval = _pt2(zval, dfs)
        crit = _qt_upper(level / 2, dfs)[0]
        ci_lb, ci_ub = beta - crit * se, beta + crit * se
        try:
            QM = float(beta[btt] @ _chol2inv_chol(vb[np.ix_(btt, btt)]) @ beta[btt])
        except np.linalg.LinAlgError:
            QM = np.nan
        if np.isnan(QM):
            msg = "Could not obtain the cluster-robust omnibus Wald test."
            wlist.append(msg)
            warnings.warn(msg, MetaforWarning)
        QM = QM / m
        QMdf = [float(m), float(dfs)]
        QMp = _pf_upper(QM, m, dfs)
        meat = np.full((k, k), np.nan)
        meat[np.ix_(ocl, ocl)] = meat_o
        cluster_o = cl_o
        dfs = float(dfs)

    levs = _factor_levels(cluster_o)
    res.update({"digits": digits, "ddf": dfs, "dfs": dfs, "vb": vb, "se": se, "zval": zval, "pval": pval,
                "ci.lb": ci_lb, "ci.ub": ci_ub, "QM": QM, "QMdf": QMdf, "QMp": QMp, "n": n,
                "tcl": {"names": [_label(lv) for lv in levs], "counts": [sum(1 for c in cluster_o if c == lv) for lv in levs]},
                "test": "t", "vbest": vbest, "s2w": 1.0,
                "robumethod": "clubSandwich" if clubSandwich else "default", "cluster": cluster, "meat": meat})
    return res, wlist


# ---------------------------------------------------------------- adapters for this version's model objects

def fit_from_rma(x):
    """Build the dict F that robust_fit() reads from an RmaUni / RmaMv object of this version."""
    from .rma_mv import RmaMv
    g = lambda nm, d=None: getattr(x, nm, d)  # noqa: E731
    F = {"X": g("X"), "yi": g("yi"), "beta": g("beta"), "vb": g("vb"), "k": g("k"), "k.all": g("k_all"),
         "p": g("p"), "m": g("m"), "btt": g("btt"), "int.only": g("int_only"), "level": g("level"),
         "not.na": g("not_na"), "subset": g("subset"), "digits": g("digits"), "s2w": g("s2w")}
    if isinstance(x, RmaMv):
        F["class"] = "rma.mv"
        # clubSandwich: bread() of a robust.rma object is not its vcov(), which is the robust one, but the inverse of the
        # sum of t(X) W X over the clusters of the model (its outermost random effect)
        F["robust"] = type(x).__name__.startswith("Robust")
        F["M"], F["W"], F["withR"] = g("M"), g("W"), g("withR", False)
        facs = []
        if g("withG") and g("mf_g") is not None:
            facs.append(list(np.asarray(x.mf_g["outer"]).tolist()))
        if g("withH") and g("mf_h") is not None:
            facs.append(list(np.asarray(x.mf_h["outer"]).tolist()))
        if g("withS") and g("Z_S") is not None:
            for Z in x.Z_S:
                facs.append(list(np.argmax(np.asarray(Z), axis=1).tolist()))
        F["nest_factors"] = facs
    else:
        F["class"] = "rma.uni"
        cls = type(x).__name__
        F["subclass"] = {"RmaLs": "rma.ls", "RmaGen": "rma.gen", "RmaUniSelmodel": "rma.uni.selmodel"}.get(cls)
        F["vi"], F["tau2"], F["weighted"], F["weights"] = g("vi"), g("tau2"), g("weighted", True), g("weights")
    return F


def robust_rma(x, cluster=None, adjust=True, clubSandwich=False, digits=None, **ddd):
    """R: robust(x, cluster, adjust, clubSandwich, digits, ...) for RmaUni and RmaMv objects.

    ``cluster``: a column name of ``x.data`` or a vector with one value per row of the original data.
    Returns a copy of ``x`` (class RobustRmaUni / RobustRmaMv) whose attributes are replaced as in R.
    """
    if isinstance(cluster, str):
        data = getattr(x, "data", None)
        if data is None or cluster not in data:
            # R: .getx("cluster", mf=mf, data=x$data), the same text with or without data in the fit
            raise RobustError("Cannot find the object/variable ('%s') specified for the 'cluster' argument." % cluster)
        cluster = data[cluster]
    F = fit_from_rma(x)
    r, _ = robust_fit(F, cluster, adjust=adjust, clubSandwich=clubSandwich, digits=digits, **ddd)
    out = copy.copy(x)
    from .rma_mv import RmaMv, RobustRmaMv
    out.__class__ = RobustRmaMv if isinstance(x, RmaMv) else _robust_uni_class()
    for key, val in r.items():
        setattr(out, key.replace(".", "_"), val)
    out.robust_result = r
    return out


_RU = None


def _robust_uni_class():
    global _RU
    if _RU is None:
        from .rma_uni import RmaUni

        class RobustRmaUni(RmaUni):
            """c("robust.rma", "rma", "rma.uni")."""
        _RU = RobustRmaUni
    return _RU
