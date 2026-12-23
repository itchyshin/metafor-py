# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of matreg() from the R package 'metafor' 5.3-4 (matreg.r, methods.matreg.r; pinned commit 0031b3e).
# Original R code Copyright (C) Wolfgang Viechtbauer.  Distributed under the same licence (GPL-2.0-or-later).
"""matreg(): fit a linear regression model from a correlation or covariance matrix (R: matreg()).

``R`` is a square ndarray, or a tuple (ndarray, names) when the variables have names.  ``y`` is a 1-based
index, a variable name (R's pmatch(): exact match, else unique partial match) or a formula string
'y ~ x1 + x2'; ``x`` is a list of 1-based indices or names (default: all other variables).  Exactly one of ``V``
(var-cov matrix of the lower-triangular elements of R, column-major as in R) or ``n`` must be given.
Implemented: the model fit (n branch: t-tests / F-test / fit statistics; V branch: z-tests / QM), cov, means, ztor,
nearpd, level, coef/vcov/sigma/logLik/AIC/BIC.  Not implemented: print/summary text, confint, predict.
"""
import math
import warnings
from ._warn import MetaforWarning

import numpy as np
from scipy import stats

from .vcalc import _nearpd_corr


def _lower_idx(p, diag=False):
    """R: which(lower.tri(M, diag), arr.ind) in column-major order."""
    return [(i, j) for j in range(p) for i in range(j if diag else j + 1, p)]


def _pmatch(name, names):
    if name in names and names.count(name) == 1:
        return names.index(name)
    if name in names:
        return None
    cand = [i for i, n in enumerate(names) if n.startswith(name)]
    return cand[0] if len(cand) == 1 else None


class Matreg(dict):
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError as e:
            raise AttributeError(k) from e

    def coef(self):
        return np.asarray(self["tab"]["beta"], dtype=float)

    def vcov(self):
        return self["vb"]

    def sigma(self, REML=True):
        if self["test"] != "t":
            raise ValueError("Model does not contain a 'sigma' estimate.")
        return float(np.sqrt(self["sigma2.reml"] if REML else self["sigma2.ml"]))

    def logLik(self, REML=False):
        if self["test"] != "t":
            raise ValueError("Cannot compute log-likelihood for this type of model object.")
        return float(self["fit.stats"]["REML" if REML else "ML"]["ll"])

    def AIC(self, REML=False):
        if self["test"] != "t":
            raise ValueError("Cannot compute AIC for this type of model object.")
        return float(self["fit.stats"]["REML" if REML else "ML"]["AIC"])

    def BIC(self, REML=False):
        if self["test"] != "t":
            raise ValueError("Cannot compute BIC for this type of model object.")
        return float(self["fit.stats"]["REML" if REML else "ML"]["BIC"])


def _dimnames_of(R):
    """R: ``rownames(R)``, or ``colnames(R)`` when there are no row names.  Read from the labels of a pandas
    data frame (a default 0, 1, ... index counts as no labels, as automatic row names do in R) or from the
    dimnames of the package's own RArray."""
    def labels(ix):
        if ix is None:
            return None
        if type(ix).__name__ == "RangeIndex" and ix.start == 0 and ix.step == 1:
            return None
        return [str(v) for v in ix]
    if hasattr(R, "index") and hasattr(R, "columns"):
        return labels(R.index) or labels(R.columns)
    dn = getattr(R, "dimnames", None)
    if dn:
        for d in dn[:2]:
            if d is not None:
                return [str(v) for v in d]
    return None


def _nans_produced(out, x):
    """R's warning when sqrt() or log() makes a NaN from a number."""
    if np.any(np.isnan(out) & ~np.isnan(x)):
        warnings.warn("NaNs produced", MetaforWarning)
    return out


@np.errstate(all="ignore")     # R's arithmetic: x/0 is Inf or NaN without a message (a perfect fit has mse = 0)
def matreg(y=None, x=None, R=None, n=None, V=None, cov=False, means=None, ztor=False, nearpd=False, level=95, digits=None):
    from .rma_uni import _level
    from .robust_methods import _qt_newton
    level = _level(level)   # R: .level(level), the first check: tail probability (alpha) of a level in percent
    if R is None:
        raise ValueError("Must specify the 'R' argument.")
    names = None
    if isinstance(R, tuple):
        R, names = R
        names = [str(v) for v in names]
    else:
        names = _dimnames_of(R)
    R = np.array(R, dtype=float)
    if R.ndim != 2 or R.shape[0] != R.shape[1]:
        raise ValueError("Argument 'R' must be a square matrix.")
    p = R.shape[0]
    if p <= 1:
        raise ValueError("The 'R' matrix must be at least of size 2x2.")
    if y is None:
        raise ValueError('argument "y" is missing, with no default')
    is_formula = isinstance(y, str) and "~" in y
    if is_formula:
        lhs, rhs = [t.strip() for t in y.split("~", 1)]
        y = lhs
        x = list(dict.fromkeys(t.strip() for t in rhs.split("+")))
    elif isinstance(y, (list, tuple, np.ndarray)) and len(y) != 1:
        raise ValueError("Argument 'y' should specify a single variable.")
    elif isinstance(y, (list, tuple, np.ndarray)):
        y = y[0]
    if isinstance(y, str):
        if names is None:
            raise ValueError("'R' must have dimension names when specifying a variable name for 'y'.")
        if len(set(names)) != len(names):
            raise ValueError("Dimension names of 'R' must be unique.")
        yp = _pmatch(y, names)
        if yp is None:
            raise ValueError("Could not find variable '%s' in the 'R' matrix." % y)
        y = yp + 1
    y = int(round(y))
    if y < 1 or y > p:
        raise ValueError("Index 'y' must be >= 1 or <= %d." % p)
    if x is None and not is_formula:
        x = [i for i in range(1, p + 1) if i != y]
    x = list(x)
    if x and isinstance(x[0], str):
        if names is None:
            raise ValueError("'R' must have dimension names when specifying variable names for 'x'.")
        if len(set(names)) != len(names):
            raise ValueError("Dimension names of 'R' must be unique.")
        pos = [_pmatch(v, names) for v in x]
        if any(v is None for v in pos):
            miss = [v for v, q in zip(x, pos) if q is None]
            raise ValueError("Could not find variable%s '%s' in the 'R' matrix." % ("s" if len(miss) > 1 else "", ", ".join(miss)))
        x = [q + 1 for q in pos]
    x = [int(round(v)) for v in x]
    if len(set(x)) != len(x):
        raise ValueError("Argument 'x' should not contain duplicated elements.")
    if any(v < 1 or v > p for v in x):
        raise ValueError("Indices in 'x' must be >= 1 or <= %d." % p)
    if y in x:
        raise ValueError("Variable 'y' should not be an element of 'x'.")
    if V is None and n is None:
        raise ValueError("Either 'V' or 'n' must be specified.")
    if V is not None and n is not None:
        raise ValueError("Either 'V' or 'n' must be specified, not both.")
    if not isinstance(cov, (bool, np.bool_)):
        raise ValueError("Argument 'cov' must be either TRUE or FALSE.")
    if not isinstance(ztor, (bool, np.bool_)):
        raise ValueError("Argument 'ztor' must be either TRUE or FALSE.")
    if cov and ztor:
        raise ValueError("Cannot use a covariance matrix as input when 'ztor=TRUE'.")
    yi = y - 1
    xi = [v - 1 for v in x]
    m = len(xi)
    # R[upper.tri(R)] <- t(R)[upper.tri(R)]
    iu = np.triu_indices(p, 1)
    R[iu] = R.T[iu]
    if V is not None:
        from ._rhelp import dense
        V = np.array(dense(V), dtype=float)     # R: as.matrix(V), also of a sparse Matrix
        if V.ndim != 2 or V.shape[0] != V.shape[1]:
            raise ValueError("Argument 'V' must be a square matrix.")
        V[np.triu_indices(V.shape[0], 1)] = V.T[np.triu_indices(V.shape[0], 1)]
        s = p * (p + 1) // 2 if cov else p * (p - 1) // 2
        if V.shape[0] != s:
            raise ValueError("Dimensions of 'V' (%dx%d) do not match the number of elements in 'R' (%d)." % (V.shape[0], V.shape[1], s))
    if ztor:
        if V is not None:
            zij = np.array([R[i, j] for (i, j) in _lower_idx(p)])
            D = np.diag(2 / (np.cosh(2 * zij) + 1))
            V = D @ V @ D
        R = np.tanh(R)
        np.fill_diagonal(R, 1.0)
    if cov:
        S = R.copy()
        sd = np.sqrt(np.diag(S))
        R = S / np.outer(sd, sd)
        sdy = sd[yi]
        sdx = sd[xi]
    else:
        if np.any(np.abs(R[~np.isnan(R)]) > 1):
            raise ValueError("Argument 'R' must be a correlation matrix, but contains values outside [-1,1].")
        np.fill_diagonal(R, 1.0)
        sdy = 1.0
    Rxy = R[np.ix_(xi, [yi])]
    Rxx = R[np.ix_(xi, xi)]

    def _chol2inv(M):
        # R: chol2inv(chol(M)): LAPACK dpotrf then dpotri on the upper triangle, the lower triangle filled from the upper
        from scipy.linalg import lapack
        c, info = lapack.dpotrf(np.asarray(M, dtype=float), lower=0, clean=1)
        if info != 0:
            raise np.linalg.LinAlgError("the leading minor of order %d is not positive" % info)
        inv, info = lapack.dpotri(c, lower=0)
        if info != 0:
            raise np.linalg.LinAlgError("element (%d, %d) is zero, so the inverse cannot be computed" % (info, info))
        inv = np.triu(inv)
        return inv + np.triu(inv, 1).T
    try:
        invRxx = _chol2inv(Rxx)
    except np.linalg.LinAlgError:
        if nearpd:
            # R: message(), not warning() -- to stderr, as the port's other message() calls
            import sys
            sys.stderr.write("Cannot invert R[x,x] matrix. Using nearPD(). Treat results with caution.\n")
            Rxx = _nearpd_corr(Rxx)
            try:
                invRxx = _chol2inv(Rxx)
            except np.linalg.LinAlgError:
                raise ValueError("Still cannot invert R[x,x] matrix.")
        else:
            raise ValueError("Cannot invert R[x,x] matrix.")
    b = invRxx @ Rxy
    xnames = [names[i] for i in xi] if names is not None else ["x%d" % v for v in x]
    has_means = False
    if cov:
        if means is None:
            means = np.zeros(p)
        else:
            means = np.asarray(means, dtype=float)
            if len(means) != p:
                raise ValueError("Length of 'means' (%d) does not match the dimensions of 'R' (%dx%d)." % (len(means), p, p))
            has_means = True
    if V is None:
        if np.size(n) != 1:
            raise ValueError("Argument 'n' should be a single number.")
        n = float(np.ravel(n)[0])
        df = n - m - (1 if cov else 0)
        if df <= 0:
            raise ValueError("Cannot fit model when 'n' is equal to or less than the number of regression coefficients.")
        sse = np.float64(1 - float((b.T @ Rxy)[0, 0]))     # a numpy double: division by a zero mse gives Inf, as in R
        mse = sse / df
        vb = mse * invRxx
        R2 = 1 - sse
        R2adj = 1 - (1 - R2) * ((n - (1 if cov else 0)) / df)
        F = (R2 / m) / mse
        Fp = float(stats.f.sf(F, m, df))
        from .uni_methods import NamedVec
        F = NamedVec([("value", F), ("df1", float(m)), ("df2", float(df))])   # R: c(value=, df1=, df2=)
        mse = sdy ** 2 * (n - 1) * (1 - R2) / df
        if cov:
            b = b * sdy / sdx[:, None]
            b = np.vstack([[[means[yi] - (means[xi] @ b).item()]], b])
            xnames = ["intrcpt"] + xnames
            XtX = np.zeros((m + 1, m + 1))
            XtX[1:, 1:] = (n - 1) * S[np.ix_(xi, xi)]
            c1 = np.concatenate([[1.0], means[xi]])
            XtX = XtX + n * np.outer(c1, c1)
            try:
                invXtX = _chol2inv(XtX)
                vb = mse * invXtX
            except np.linalg.LinAlgError:
                vb = np.full((m + 1, m + 1), np.nan)
                warnings.warn("Cannot obtain var-cov matrix of the regression coefficients.", MetaforWarning)
            if not has_means:
                b[0, :] = np.nan
                vb[0, :] = np.nan
                vb[:, 0] = np.nan
        else:
            XtX = Rxx * (n - 1)
        se = _nans_produced(np.sqrt(np.diag(vb)), np.diag(vb))
        bb = b.ravel()
        tval = bb / se
        pval = 2 * stats.t.sf(np.abs(tval), df)
        crit = _qt_newton(level / 2, df, True)   # scipy t.isf can be off by ~1e-11 (df = 97, scipy 1.16); R's qt is exact
        ci_lb, ci_ub = bb - crit * se, bb + crit * se
        pe = int(np.sum(~np.isnan(bb)))
        parms = pe + 1
        deviance = mse * df
        sigma2_ml = mse * df / n
        sigma2_reml = mse
        ll_ML = -n / 2 * _nans_produced(np.log(2 * np.pi * sigma2_ml), sigma2_ml) - 0.5 * deviance / sigma2_ml
        ll_REML = (-df / 2 * _nans_produced(np.log(2 * np.pi * sigma2_reml), sigma2_reml) - 0.5 * deviance / sigma2_reml
                   - 0.5 * np.linalg.slogdet(XtX)[1])
        def _aicc(ll, nn):
            return -2 * ll + 2 * parms * max(nn, parms + 2) / (max(nn, parms + 2) - parms - 1)
        fs = {"ML": {"ll": ll_ML, "dev": deviance, "AIC": -2 * ll_ML + 2 * parms, "BIC": -2 * ll_ML + parms * np.log(n),
                     "AICc": _aicc(ll_ML, n)},
              "REML": {"ll": ll_REML, "dev": -2 * (ll_REML - 0), "AIC": -2 * ll_REML + 2 * parms,
                       "BIC": -2 * ll_REML + parms * np.log(n - pe), "AICc": _aicc(ll_REML, n - pe)}}
        res = Matreg(tab={"beta": bb, "se": se, "tval": tval, "df": np.full(len(bb), df), "pval": pval, "ci.lb": ci_lb, "ci.ub": ci_ub},
                     rownames=xnames, vb=vb, R2=R2, R2adj=R2adj, F=F, Fdf=[m, df], Fp=Fp, p=pe, df_residual=df,
                     sigma2_ml=sigma2_ml, sigma2_reml=sigma2_reml, nobs=n, parms=parms, deviance=deviance, fit_stats=fs,
                     test="t", level=level, intercept=cov, digits=4 if digits is None else digits)   # R: digits <- 4 when missing
        res["sigma2.ml"], res["sigma2.reml"], res["fit.stats"], res["df.residual"] = sigma2_ml, sigma2_reml, fs, df
        return res
    # V specified
    R2 = float((b.T @ Rxy)[0, 0])
    Udiag = False
    if cov:
        b = b * sdy / sdx[:, None]
        Rxy = S[np.ix_(xi, [yi])]
        invRxx = np.diag(1 / sdx) @ invRxx @ np.diag(1 / sdx)
        Udiag = True
    s = V.shape[0]
    U = np.full((p, p), -1, dtype=int)
    for k_, (i, j) in enumerate(_lower_idx(p, Udiag)):
        U[i, j] = k_ + 1
        U[j, i] = k_ + 1
    Uxx = U[np.ix_(xi, xi)]
    Uxy = U[np.ix_(xi, [yi])]
    uxx = set(int(v) for v in Uxx.ravel() if v > 0)
    uxy = [int(v) for v in Uxy.ravel()]
    A = np.zeros((m, s))
    for a in range(1, s + 1):
        if a in uxx:
            r, c = np.argwhere(Uxx == a)[0]
            J = np.zeros((m, m))
            J[r, c] = J[c, r] = 1.0
            A[:, a - 1] = -(invRxx @ J @ invRxx @ Rxy).ravel()
        if a in uxy:
            pos = uxy.index(a)
            A[:, a - 1] = invRxx[:, pos]
    vb = A @ V @ A.T
    if cov:
        b = np.vstack([[[means[yi] - (means[xi] @ b).item()]], b])
        xnames = ["intrcpt"] + xnames
        X = np.vstack([means[xi][None, :], np.eye(m)])
        vb = X @ vb @ X.T
        if not has_means:
            b[0, :] = np.nan
            vb[0, :] = np.nan
            vb[:, 0] = np.nan
    se = _nans_produced(np.sqrt(np.diag(vb)), np.diag(vb))
    bb = b.ravel()
    zval = bb / se
    pval = 2 * stats.norm.sf(np.abs(zval))
    crit = stats.norm.isf(level / 2)
    ci_lb, ci_ub = bb - crit * se, bb + crit * se
    try:
        if cov:
            bs, vs = b[1:, :], vb[1:, 1:]
        else:
            bs, vs = b, vb
        QM = float((bs.T @ _chol2inv(vs) @ bs)[0, 0])
    except (np.linalg.LinAlgError, ValueError):
        QM = float("nan")
    QMp = float(stats.chi2.sf(QM, m))
    return Matreg(tab={"beta": bb, "se": se, "zval": zval, "pval": pval, "ci.lb": ci_lb, "ci.ub": ci_ub}, rownames=xnames, vb=vb,
                  R2=R2, QM=QM, QMdf=[m, None], QMp=QMp, p=m, parms=m, test="z", level=level, intercept=cov, digits=4 if digits is None else digits)   # R: digits <- 4 when missing
