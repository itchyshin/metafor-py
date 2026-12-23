# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of rma.uni() from the R package 'metafor' 5.3-4 (rma.uni.r,
# misc.func.hidden.r, misc.func.hidden.rma.uni.r, misc.func.hidden.rma.ls.r; pinned
# commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer.  This version is
# distributed under the same licence (GPL-2.0-or-later).  See PROVENANCE.md (section
# S2) for what is copied versus adapted.
"""rma_uni(): univariate random/fixed/mixed-effects meta-analysis and meta-regression,
including location-scale models (class RmaLs).  ``rma`` is an alias of ``rma_uni``.

Conventions that differ from R (all documented in PROVENANCE.md):
  * attribute names are the R names with '.' replaced by '_' (``ci.lb`` -> ``ci_lb``);
    ``obj["ci.lb"]`` also works;
  * ``btt`` / ``att`` integers are 1-based, exactly as R stores them (``obj.btt``);
    ``subset`` follows R: 1-based study numbers, negative numbers drop studies, or a boolean mask;
  * ``beta`` is a 1-d array, ``vb`` a p x p array;
  * ``level`` is stored as R stores it after ``.level()``: the tail probability (0.05).
"""

import contextlib
import functools
import math
import re
import sys
import warnings
from ._print import set_digits as _set_digits
from ._chksum import Rma
from ._warn import MetaforWarning

import numpy as np
from ._rhelp import qt_exact as _qt_exact
from scipy import stats

from . import _numderiv as numderiv
from . import _rlinalg as _rl
from ._optim import minimize_newton, nlminb, uniroot
from ._control import match_control as _match_control
from ._warn import chkviarg as _chkviarg, warn as _mfwarn
from .rma_util import r_make_unique, slab_has_na
from ._rhelp import chksubset as _chksubset, pandas_ni, pandas_measure

_EPS = np.finfo(float).eps


class NotImplementedInPort(NotImplementedError):
    """Raised for R functionality outside the S2 pilot slice."""


# ---------------------------------------------------------------------------
# small helpers (R: .tr, .diag, .invcalc, .is.intercept, .chkpd, .level, .set.btt, ...)
# ---------------------------------------------------------------------------

_LS_R = [False]   # rma.ls fits in R's arithmetic (D-287 S1): on only inside _ls_r_scope(); the plain path and the scoped influence functions never see it
_R_ORDER = [False]   # opt-in: R's LINPACK .invcalc and BLAS call order (see _rlinalg); on only inside _r_linalg_scope()


@contextlib.contextmanager
def _r_linalg_scope():
    """Within the block, rma_uni()'s matrix arithmetic follows R call for call (_rlinalg); the default arithmetic is unchanged."""
    saved = _R_ORDER[0]
    _R_ORDER[0] = True
    try:
        yield
    finally:
        _R_ORDER[0] = saved


def _tr(A):
    return float(np.trace(A))


def _invcalc(X, W, k):
    """solve(t(X) %*% W %*% X) via the QR decomposition (R: .invcalc)."""
    if _R_ORDER[0]:
        return _rl.invcalc(X, W, k)
    sWX = np.sqrt(W) @ X
    if _LINPACK_INVCALC and sWX.shape[0] == k and np.all(np.isfinite(sWX)):
        if sWX.shape[1] == 1 and np.any(sWX != 0):
            return _invcalc_p1(sWX)
        if sWX.shape[1] == 2:
            r = _invcalc_linpack(sWX)
            if r is not None:
                return r
    R = np.linalg.qr(sWX, mode="r")
    # relative test, as R's qr.solve() (rank from column norms): very small weights (a location-scale fit with huge
    # tau^2 values, as in profile refits at extreme alpha) scale the whole matrix down without making it singular
    rmax = np.max(np.abs(R)) if R.size else 0.0
    if not rmax > 0 or np.any(np.abs(np.diag(R)) < 1e-14 * rmax):
        raise ValueError("singular matrix 'a' in solve")
    Ri = np.linalg.inv(R)
    return Ri @ Ri.T


def _invcalc_p1(sWX):
    """R's .invcalc for a single column: tcrossprod(qr.solve(sWX, diag(k))), with qr.solve() on LINPACK dqrdc2/dqrsl (R's qr.coef) instead of LAPACK's QR.

    With one column dqrdc2 makes one Householder vector v, and Q'e_c has first element e_c[0] - v[c] / v[0] * v[0] (a fused multiply-add, as in the R build); the
    solution of R b = Q'e is divided by the (negative) norm, and tcrossprod() sums b^2 left to right. The last bits then agree with R's; LAPACK's QR gives
    another rounding, which decides the sign of x - mean(x) when all x are equal (trimfill)."""
    from . import _rlm
    from ._fma import fma
    k = sWX.shape[0]
    x = np.asfortranarray(sWX.astype(float).copy())
    qraux, _jp, _rank = _rlm._dqrdc2(x, 1e-7)
    if k == 1:
        b = np.array([1.0 / x[0, 0]])
    else:
        v = x[:, 0].copy()
        v[0] = qraux[0]
        q0 = np.array([fma(-v[c] / v[0], v[0], 1.0 if c == 0 else 0.0) for c in range(k)])
        b = q0 / x[0, 0]
    s = 0.0
    for t in b:
        s = fma(float(t), float(t), s)
    return np.array([[s]])


_LINPACK_INVCALC = False    # opt-in (trimfill's fits): LINPACK .invcalc for one and two columns, which differs from LAPACK's QR in the last bits


@contextlib.contextmanager
def _linpack_invcalc():
    """Within the block, .invcalc for one and two columns follows R's LINPACK arithmetic (see _invcalc_p1, _invcalc_linpack)."""
    global _LINPACK_INVCALC
    saved = _LINPACK_INVCALC
    _LINPACK_INVCALC = True
    try:
        yield
    finally:
        _LINPACK_INVCALC = saved


def _invcalc_linpack(sWX):
    """General R .invcalc: tcrossprod(qr.solve(sWX, diag(k))) with LINPACK dqrdc2/dqrsl; None if rank deficient."""
    from . import _rlm
    from ._fma import fma
    k, p = sWX.shape
    x = np.asfortranarray(sWX.astype(float).copy())
    qraux, jpvt, rank = _rlm._dqrdc2(x, 1e-7)
    if rank < p:
        return None
    C = np.zeros((p, k))
    for c in range(k):
        e = np.zeros(k); e[c] = 1.0
        _q, b, _r = _rlm._dqrsl(x, qraux, rank, e)
        C[jpvt[:rank], c] = b
    out = np.zeros((p, p))
    for i in range(p):
        for j in range(p):
            s = 0.0
            for c in range(k):
                s = fma(float(C[i, c]), float(C[j, c]), s)
            out[i, j] = s
    return out


def _is_intercept(x, eps=1e-08):
    return bool(np.all(np.abs(x - 1) < eps))


def _is_dummy(x, eps=1e-08):
    return bool(np.all((np.abs(x) < eps) | (np.abs(x - 1) < eps)))


def _chkpd(A, tol=_EPS):
    return not np.any(np.linalg.eigvalsh(A) <= tol)


def _chk_test_type(test):
    """R: 'test' is compared with a string: a vector stops in if(), any other non-string is an unknown option."""
    if not isinstance(test, str):
        if np.ndim(test) != 0 and len(test) > 1:
            raise ValueError("the condition has length > 1")
        raise ValueError("Unknown option specified for the 'test' argument.")


def _chk_digits(digits):
    """R: a missing 'digits' value ends in if() with this text."""
    if digits is not None and not isinstance(digits, (dict, str)) and np.ndim(digits) == 0 and np.isnan(digits):
        raise ValueError("missing value where TRUE/FALSE needed")


def _level(level):
    if level is None:
        return None
    if np.ndim(level) != 0:
        raise ValueError("Argument 'level' must specify a single value.")
    if isinstance(level, (bool, np.bool_)):
        raise ValueError("The 'level' argument must be numeric.")
    if isinstance(level, str):   # R compares the text with 0 and 100 as strings
        raise ValueError("Argument 'level' must be between 0 and 100.")
    if np.isnan(level):
        raise ValueError("missing value where TRUE/FALSE needed")
    if level > 100 or level < 0:
        raise ValueError("Argument 'level' must be between 0 and 100.")
    if level == 0:
        return 1.0
    if level >= 1:
        return (100 - level) / 100
    if level > 0.5:
        return 1 - level
    return float(level)


def _expand1(x, k):
    x = np.atleast_1d(np.asarray(x, dtype=float))
    return np.repeat(x, k) if len(x) == 1 else x


def _make_unique(names):
    out, seen = [], {}
    for n in names:
        if n in seen:
            seen[n] += 1
            out.append("%s.%d" % (n, seen[n]))
        else:
            seen[n] = 0
            out.append(n)
    return out


def _set_btt(btt, p, int_incl, xnames, fixed=False):
    """R: .set.btt (1-based indices, as in R)."""
    if btt is None:
        if p > 1:
            return list(range(2, p + 1)) if int_incl else list(range(1, p + 1))
        return [1]
    if not isinstance(btt, str) and np.asarray(btt).dtype.kind in "US" or (
            isinstance(btt, (list, tuple, np.ndarray)) and len(btt) > 0 and all(isinstance(t, str) for t in btt)):
        bl = [str(t) for t in np.atleast_1d(btt)]
        if len(bl) > 1:   # R: grep() uses the first element of a longer pattern, with this warning
            warnings.warn("argument 'pattern' has length > 1 and only the first element will be used", MetaforWarning)
        btt = bl[0]
    if isinstance(btt, str):
        if fixed:
            out = [i + 1 for i, n in enumerate(xnames) if btt in n]
        else:
            out = [i + 1 for i, n in enumerate(xnames) if re.search(btt, n)]
        if len(out) == 0:
            raise ValueError("Cannot identify coefficient(s) corresponding to the specified 'btt' string.")
        return out
    # R quirk: a logical 'btt' is rounded to 0/1 and used as numeric positions, not as a mask
    btt = np.atleast_1d(btt)
    if btt.dtype.kind == "b":
        btt = btt.astype(int)
    b = sorted(set(int(round(v)) for v in np.atleast_1d(btt).astype(float) if not np.isnan(v)))   # R: sort() drops NA
    if any(v < 0 for v in b) and any(v > 0 for v in b):
        raise ValueError("Cannot mix positive and negative 'btt' values.")
    allp = list(range(1, p + 1))
    if any(v < 0 for v in b):
        out = [v for v in allp if -v not in b]
    else:
        out = [v for v in b if 1 <= v <= p]
    if len(out) == 0:
        raise ValueError("Non-existent coefficient(s) specified via 'btt'.")
    return out


def _chol_quad(A, v):
    """t(v) %*% chol2inv(chol(A)) %*% v; NaN if A is not positive definite (R: try-error -> NA)."""
    try:
        L = np.linalg.cholesky(A)
        z = np.linalg.solve(L, v)
        return float(z @ z)
    except np.linalg.LinAlgError:
        return float("nan")
    except ValueError:
        return float("nan")


def _mad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def _lm_coef_na(X, tol=1e-7):
    """Columns that R's lm(y ~ 0 + X) would report as NA (limited pivoting, dqrdc2 rule)."""
    n, p = X.shape
    na = np.zeros(p, dtype=bool)
    basis = []
    for j in range(p):
        v = X[:, j].astype(float).copy()
        n0 = np.linalg.norm(v)
        for _ in range(2):
            for q in basis:
                v = v - q * (q @ v)
        nr = np.linalg.norm(v)
        if n0 == 0 or nr < tol * n0:
            na[j] = True
        else:
            basis.append(v / nr)
    return na


def _rank(A):
    return int(np.linalg.matrix_rank(A))


def _is_nested_int_only(X):
    k = X.shape[0]
    one = np.ones((k, 1))
    rf = max(_rank(X), _rank(one))
    rc = _rank(np.hstack([X, one]))
    return rf == rc


# ---------------------------------------------------------------------------
# formulas (a minimal model.matrix(): numeric and treatment-coded categorical terms)
# ---------------------------------------------------------------------------

def _col(data, name, arg=None):
    """A named variable of ``data``.  With ``arg`` (the argument it was given to), a missing variable stops with R's
    text from .getx()."""
    if arg is not None:
        try:
            if data is None:
                raise KeyError(name)
            return data[name]
        except (KeyError, IndexError, TypeError):
            raise ValueError("Cannot find the object/variable ('%s') specified for the '%s' argument." % (name, arg))
    if data is None:
        raise ValueError("Cannot find variable '%s' (no 'data' specified)." % name)
    try:
        v = data[name]
    except (KeyError, IndexError, TypeError):
        raise ValueError("Cannot find variable '%s' in the data." % name)
    return v


def _is_numeric_col(v):
    try:
        np.asarray(v, dtype=float)
        return True
    except (TypeError, ValueError):
        return False


def _model_matrix(rhs, data, k):
    """Return (X, names) for a formula right-hand side such as 'ablat + alloc' or 'ablat*year' (see formula_utils)."""
    from .formula_utils import model_matrix
    return model_matrix(rhs, data, k)


def _to_matrix(m, data, k, what="mods", intercept=True):
    """Turn a formula string, dict of columns, 2-d array or 1-d vector into (matrix, names, formula)."""
    if m is None:
        return None, None, None
    if isinstance(m, str):
        s = m.strip()
        if s.startswith("~"):
            s = s[1:]
        else:
            raise ValueError("A string passed as '%s' must be a formula such as '~ x1 + x2'." % what)
        try:
            X, names = _model_matrix(s, data, k)
        except Exception as e:
            if what == "mods" and type(e).__name__ == "FormulaError" and str(e) == "Empty model matrix.":   # R: ~0 gives an empty model matrix (warned later)
                return np.zeros((k, 0)), [], m
            raise
        return X, names, m
    if isinstance(m, dict) or hasattr(m, "keys"):
        names = [str(n) for n in m.keys()]
        cols = []
        for n in m.keys():
            c = np.asarray(m[n])
            if c.dtype.kind in "OUS":
                raise ValueError("Scale model matrix contains character variables." if what == "scale" else
                                 "The model matrix contains character variables.")
            cols.append(c.astype(float))
        return np.column_stack(cols), names, None
    a = np.asarray(m)
    if a.dtype.kind in "OUS":
        raise ValueError("Scale model matrix contains character variables." if what == "scale" else
                         "The model matrix contains character variables.")
    a = a.astype(float)
    if a.ndim == 1:
        a = a[:, None]
        return a, [what], None
    names = [".%d" % (j + 1) for j in range(a.shape[1])]  # R: an unnamed matrix gives .1, .2, ...
    if a.shape[1] == 1 and what != "scale":
        names = [""]                                      # R: a one-column unnamed matrix of moderators is named ""
    if what == "scale" or not intercept:
        names = ["%d" % (j + 1) for j in range(a.shape[1])]   # R: without an intercept column the names stay NULL (rows print as 1, 2, ...)
    return a, names, None


def _getsubset(x, subset):
    if x is None or subset is None:
        return x
    return x[subset]


# ---------------------------------------------------------------------------
# result classes
# ---------------------------------------------------------------------------

class FitStats(dict):
    """fit.stats: {'ML': {...}, 'REML': {...}} with rows ll, dev, AIC, BIC, AICc."""
    rows = ("ll", "dev", "AIC", "BIC", "AICc")

    def loc(self, row, col):
        return self[col][row]


class SummaryRma:
    """R: class 'summary.rma' -- the fitted model plus a print method that shows the fit statistics."""

    def __init__(self, obj, digits=None):
        from ._print import get_digits
        self.__dict__["_obj"] = obj
        self.__dict__["_digits"] = get_digits(obj.digits, digits)

    def __getattr__(self, name):
        return getattr(self.__dict__["_obj"], name)

    @property
    def digits(self):
        """R: summary.rma() stores the full named digits vector (.get.digits(digits, object$digits))."""
        return dict(self.__dict__["_digits"])

    def __getitem__(self, key):
        return self._obj[key]

    def format(self, digits=None, showfit=True, signif_stars=True, signif_legend=None, num=False):
        d = self._digits if digits is None else digits
        return self._obj.format(digits=d, showfit=showfit, signif_stars=signif_stars, signif_legend=signif_legend,
                                num=num)

    def print(self, **kw):
        import sys
        sys.stdout.write(self.format(**{k: v for k, v in kw.items() if k != "file"}))

    def __str__(self):
        return self.format()[:-1]

    __repr__ = __str__


class RmaUni(Rma):
    """Fitted model of class c("rma.uni", "rma"); attribute names follow R ('.' -> '_')."""

    def __getitem__(self, key):
        return getattr(self, key.replace(".", "_"))

    def __contains__(self, key):
        return hasattr(self, key.replace(".", "_"))

    def _repr_short(self):
        return "<%s method=%s k=%d p=%d tau2=%s beta=%s>" % (
            type(self).__name__, self.method, self.k, self.p, np.array2string(np.atleast_1d(self.tau2)[:3], precision=4),
            np.array2string(self.beta, precision=4))

    def __str__(self):
        """R: print.rma.uni() output, character for character (see _print.py)."""
        return self.format()[:-1]

    def __repr__(self):
        return str(self)

    def format(self, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False):
        """Text that R's print() would write (ends with a blank line)."""
        from .print_rma import render_rma
        return render_rma(self, digits=digits, showfit=showfit, signif_stars=signif_stars,
                          signif_legend=signif_legend, num=num)

    def print(self, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False, file=None):
        import sys
        (file or sys.stdout).write(self.format(digits, showfit, signif_stars, signif_legend, num))

    def summary(self, digits=None):
        """R: summary.rma(); the returned object prints with the fit-statistics block."""
        return SummaryRma(self, digits)

    # ---- methods bound lazily to uni_methods (avoids a circular import) ----
    def _m(name):  # noqa: N805
        def method(self, *a, **k):
            from . import uni_methods
            return getattr(uni_methods, name)(self, *a, **k)
        method.__name__ = name
        return method

    predict = _m("predict")
    confint = _m("confint")
    anova = _m("anova")
    fitstats = _m("fitstats")
    logLik = _m("logLik")
    AIC = _m("AIC")
    BIC = _m("BIC")
    deviance = _m("deviance")
    leave1out = _m("leave1out")
    blup = _m("blup")
    ranef = _m("ranef")
    rstandard = _m("rstandard")
    rstudent = _m("rstudent")
    hatvalues = _m("hatvalues")
    cooks_distance = _m("cooks_distance")
    influence = _m("influence")
    dfbetas = _m("dfbetas")
    weights_ = _m("weights")
    coef = _m("coef")
    vcov = _m("vcov")
    fitted = _m("fitted")
    del _m


class RmaLs(RmaUni):
    """Location-scale model: class c("rma.ls", "rma.uni", "rma")."""


# ---------------------------------------------------------------------------
# location-scale likelihood (R: .ll.rma.ls, link="log" or "identity", optbeta=FALSE)
# ---------------------------------------------------------------------------

def _ls_tau2(alpha, Z, link):
    if _LS_R[0]:   # R: exp(c(Z %*% alpha)), libm exp
        za = _rl.mm(np.asarray(Z, float), np.asarray(alpha, float).reshape(-1, 1))[:, 0]
        if link != "log":
            return za
        return np.array([_rexp(v) for v in za])
    return np.exp(Z @ alpha) if link == "log" else Z @ alpha


def _ls_scale_cols_r(cols, is_dummy):
    """R: colMeans(), apply(, 2, sd) and apply(, 2, scale) of the scale columns (without the intercept), call for call: sums left to right,
    var() two-pass, scale() = centre by the column mean and divide by sqrt(sum(v^2) / (n - 1)); dummy columns are left as they are."""
    from ._mvlinalg import rvar as _rvar
    n, m = cols.shape
    meanZ = np.array([_rl.rsum(cols[:, j]) / n for j in range(m)])
    sdZ = np.array([math.sqrt(_rvar(cols[:, j])) for j in range(m)])
    out = np.array(cols, dtype=float, copy=True)
    for j in range(m):
        if not is_dummy[j]:
            v = cols[:, j] - meanZ[j]
            out[:, j] = v / math.sqrt(_rl.rsum(v * v) / max(1, n - 1))
    return meanZ, sdZ, out


def _rexp(v):
    try:
        return math.exp(v)
    except OverflowError:
        return math.inf


def _rlog(v):
    return math.log(v) if v > 0 else (-math.inf if v == 0 else math.nan)


def _rstandard_marginal_r(x):
    """R: rstandard.rma.uni(x)$resid and $se (type marginal, no weights) call for call in R's BLAS order."""
    k = x.k
    W = np.diag(1 / (x.vi + x.tau2))
    stXWX = _rl.invcalc(x.X, W, k)
    H = _rl.mm(_rl.mm(x.X, stXWX), _rl.crossprod(x.X, W))
    ImH = np.eye(k) - H
    ei = x.yi - _rl.xb(x.X, x.beta)
    ei = np.where(np.abs(ei) < 100 * np.finfo(float).eps, 0.0, ei)
    ve = _rl.mm(ImH, _rl.tcrossprod(np.asarray(x.M, float), ImH))
    return ei, np.sqrt(np.diag(ve))


def _ll_ls_r(par, yi, vi, X, Z, reml, REMLf, link, tau2_min=0.0, tau2_max=np.inf, beta=None):
    """R-order .ll.rma.ls (scratch experiment): R's BLAS call order, LINPACK .invcalc, libm exp/log, sum() order,
    LAPACK determinant()."""
    from . import _mvlinalg as _mvl
    k, p = X.shape
    tau2 = _ls_tau2(par, Z, link)
    if np.any(np.isnan(tau2)) or np.any(tau2 < tau2_min) or np.any(tau2 > tau2_max) or np.any(tau2 < 0):
        return np.inf
    with np.errstate(divide="ignore"):
        wi = 1 / (vi + tau2)
    W = np.diag(wi)
    if beta is None:
        try:
            stXWX = _rl.invcalc(X, W, k)
        except (ValueError, np.linalg.LinAlgError):
            return np.inf
        beta = _rl.wls_beta(stXWX, X, W, yi)
    RSS = _rl.rsum(wi * (yi - _rl.xb(X, beta)) ** 2)
    slog = _rl.rsum(np.array([_rlog(v) for v in (vi + tau2)]))
    if not reml:
        ll = -0.5 * k * math.log(2 * math.pi) - 0.5 * slog - 0.5 * RSS
    else:
        d1 = 0.5 * _mvl.det_modulus(_mvl.crossprod(np.asarray(X, float))) if REMLf else 0.0
        d2 = _mvl.det_modulus(_mvl.mm(_mvl.crossprod(np.asarray(X, float), W), np.asarray(X, float)))
        ll = -0.5 * (k - p) * math.log(2 * math.pi) + d1 + -0.5 * slog - 0.5 * d2 - 0.5 * RSS
    return -ll


def _ll_saturated(vi):
    """R: sum(dnorm(yi, mean=yi, sd=sqrt(vi), log=TRUE)), with dnorm's own arithmetic and sum()'s order, so that a
    deviance that is zero up to roundoff takes the same value as in R."""
    return _seqsum(-(0.918938533204672741780329736406 + np.log(np.sqrt(vi))))


def _seqsum(a):
    """R's sum(): plain left-to-right accumulation."""
    t = 0.0
    for v in np.ravel(a):
        t += float(v)
    return t


def _ll_ls(par, yi, vi, X, Z, reml, REMLf, link, tau2_min=0.0, tau2_max=np.inf, beta=None):
    """-1 * (restricted) log-likelihood (R: .ll.rma.ls); beta is profiled out unless it is given (optbeta=TRUE)."""
    k, p = X.shape
    if _LS_R[0]:
        return _ll_ls_r(par, yi, vi, X, Z, reml, REMLf, link, tau2_min, tau2_max, beta)
    tau2 = _ls_tau2(par, Z, link)
    if np.any(np.isnan(tau2)) or np.any(tau2 < tau2_min) or np.any(tau2 > tau2_max) or np.any(tau2 < 0):
        return np.inf
    with np.errstate(divide="ignore"):
        wi = 1 / (vi + tau2)
    W = np.diag(wi)
    if beta is None:
        try:
            stXWX = _invcalc(X, W, k)
        except (ValueError, np.linalg.LinAlgError):
            return np.inf
        beta = stXWX @ (X.T @ W) @ yi
    # R's sum() adds left to right; numpy's pairwise sum rounds differently in the last bits, which is enough to move
    # nlminb's path on a flat likelihood (tau^2 near 0 everywhere) from R's convergence 0 to false convergence (8)
    RSS = _seqsum(wi * (yi - X @ beta) ** 2)
    if not reml:
        ll = -0.5 * k * math.log(2 * math.pi) - 0.5 * _seqsum(np.log(vi + tau2)) - 0.5 * RSS
    else:
        ll = (-0.5 * (k - p) * math.log(2 * math.pi)
              + (0.5 * np.linalg.slogdet(X.T @ X)[1] if REMLf else 0.0)
              - 0.5 * np.sum(np.log(vi + tau2)) - 0.5 * np.linalg.slogdet(X.T @ W @ X)[1] - 0.5 * RSS)
    return -ll


def _r_dnorm(x, mu, sigma):
    """R: dnorm(x, mu, sigma) for scalars (nmath/dnorm.c, same branches)."""
    if math.isnan(x) or math.isnan(mu) or math.isnan(sigma):
        return x + mu + sigma
    if sigma < 0:
        return math.nan
    if not math.isfinite(sigma):
        return 0.0
    if not math.isfinite(x) and mu == x:
        return math.nan
    if sigma == 0:
        return math.inf if x == mu else 0.0
    x = (x - mu) / sigma
    if not math.isfinite(x):
        return 0.0
    x = abs(x)
    if x >= 2 * math.sqrt(sys.float_info.max):
        return 0.0
    if x < 5:
        return 0.398942280401432677939946059934 * math.exp(-0.5 * x * x) / sigma
    if x > math.sqrt(-2 * 0.693147180559945309417232121458 * (-1021 + 1 - 53)):
        return 0.0
    x1 = math.ldexp(float(round(math.ldexp(x, 16))), -16)
    x2 = x - x1
    return 0.398942280401432677939946059934 / sigma * (math.exp(-0.5 * x1 * x1) * math.exp((-0.5 * x2 - x1) * x2))


def _ll_ls_randhet(beta, alpha, omega2, yi, vi, X, Z, tau2_min=0.0, tau2_max=np.inf):
    """-1 * log-likelihood of the location-scale model with random residual heterogeneity (R: .ll.rma.ls with
    randhet=TRUE): tau2_i = exp(z_i alpha + h_i), h_i ~ N(0, omega2), integrated out per study with R's
    integrate(lower=-Inf, upper=Inf) (QUADPACK dqagi, rel.tol = abs.tol = .Machine$double.eps^0.25, 100
    subdivisions).  For omega2 <= sqrt(.Machine$double.eps) the ordinary ML likelihood at the given beta is used."""
    from scipy import integrate

    if omega2 < _EPS * 10:
        omega2 = 0.0
    tau2 = np.exp(Z @ alpha)
    if np.any(np.isnan(tau2)) or np.any(tau2 < tau2_min) or np.any(tau2 > tau2_max) or math.isnan(omega2):
        return np.inf
    if omega2 <= math.sqrt(_EPS):
        return _ll_ls(alpha, yi, vi, X, Z, False, True, "log", tau2_min, tau2_max, beta=beta)
    mu = X @ beta
    za = Z @ alpha
    so = math.sqrt(omega2)
    tol = _EPS ** 0.25
    total = 0.0
    for i in range(len(yi)):
        y_i, v_i, m_i, z_i = float(yi[i]), float(vi[i]), float(mu[i]), float(za[i])

        def intfun(h):
            e = z_i + h
            t2 = math.exp(e) if e < 709.782712893384 else math.inf  # exp() overflows to Inf in R
            v = _r_dnorm(y_i, m_i, math.sqrt(v_i + t2)) * _r_dnorm(h, 0.0, so)
            if not math.isfinite(v):
                raise FloatingPointError("non-finite function value")
            return v

        try:
            val = integrate.quad(intfun, -np.inf, np.inf, epsabs=tol, epsrel=tol, limit=100, full_output=1)[0]
        except (FloatingPointError, OverflowError):
            return -np.inf  # R: lli[i] <- Inf; break, so that sum(log(lli), na.rm=TRUE) is Inf
        total += math.log(val) if val > 0 else (-math.inf if val == 0 else math.nan)
    return -total


def _ll_ls_grad(par, yi, vi, X, Z, reml, link):
    """Analytic gradient of _ll_ls (used only to converge tightly; not in R)."""
    k, p = X.shape
    tau2 = _ls_tau2(par, Z, link)
    wi = 1 / (vi + tau2)
    W = np.diag(wi)
    stXWX = _invcalc(X, W, k)
    beta = stXWX @ (X.T @ W) @ yi
    r = yi - X @ beta
    if reml:
        P = W - W @ X @ stXWX @ X.T @ W
        dll = -0.5 * (np.diag(P) - (wi * r) ** 2)
    else:
        dll = -0.5 * (wi - (wi * r) ** 2)
    dtau = tau2 if link == "log" else np.ones(k)
    return -(Z.T @ (dll * dtau))


# ---------------------------------------------------------------------------
# rma_uni
# ---------------------------------------------------------------------------

_METHODS = ("FE", "EE", "CE", "HS", "HSk", "HE", "CO", "VC", "DL", "DLIT", "GENQ", "GENQM", "SJ", "SJIT", "PM", "MP",
            "PMM", "ML", "REML", "EB")
_FE = ("FE", "EE", "CE")


# R rma.uni(): the measures computed from a 2x2 table (ai, bi, ci, di or ai, n1i, ci, n2i)
_TABLE_2X2 = ("RR", "OR", "PETO", "RD", "AS", "PHI", "ZPHI", "YUQ", "YUY", "RTET", "ZTET", "PBIT", "OR2D", "OR2DN",
              "OR2DL", "MPRD", "MPRR", "MPOR", "MPORC", "MPPETO", "MPORM")


def _extract_yi(yi, vi, sei, data, measure, esc_args, add, to, drop00, esc_extra=None):
    """Return (yi, vi, measure, formula_string_or_None, ni) -- ni is R's attr(yi, "ni") when known."""
    formula_yi = None
    if yi is None:
        if measure == "GEN":
            # R sends this to escalc(measure="GEN"), which stops on the missing 'vi' argument
            raise ValueError('argument "vi" is missing, with no default')
        from .escalc import escalc
        d = escalc(measure, data=data, add=add, to=to, drop00=drop00, **esc_args, **(esc_extra or {}))
        return np.asarray(d.yi), d.vi, measure, None, d.ni
    if isinstance(yi, str) and "~" in yi:
        formula_yi = yi
        lhs, rhs = [s.strip() for s in yi.split("~", 1)]
        yv = np.asarray(_col(data, lhs), dtype=float)
        return yv, vi, measure, formula_yi, None
    if isinstance(yi, str):
        # R: the yi column of an escalc data frame carries the 'measure' attribute
        if measure == "GEN" and hasattr(data, "yi_name") and yi == data.yi_name and getattr(data, "measure", None):
            measure = data.measure
        elif measure == "GEN" and hasattr(data, "yi_name") and yi != data.yi_name:
            # R: every yi column of an escalc object has its own 'measure' (dat.ishak2007: y1i ... y4i)
            _m = (getattr(data[yi], "attrs", None) or {}).get("measure") if yi in data.keys() else None
            if _m:
                measure = np.atleast_1d(_m)[0]
        ni_src = data.ni if hasattr(data, "yi_name") and yi == data.yi_name else pandas_ni(data, yi)
        if measure == "GEN" and not hasattr(data, "yi_name"):
            measure = pandas_measure(data, yi) or measure
        yi = _col(data, yi, 'yi')
    else:
        # R: a vector taken from an escalc data frame (dat$yi) carries the 'measure' and 'ni' attributes
        yattrs = getattr(yi, "attrs", None) if isinstance(yi, np.ndarray) else None
        ni_src = yattrs.get("ni") if yattrs else None
        if measure == "GEN" and yattrs and yattrs.get("measure"):
            measure = np.atleast_1d(yattrs["measure"])[0]
        if yattrs is None and hasattr(yi, "to_frame") and getattr(yi, "attrs", None):
            # R: dat$yi of a bundled escalc data set (a pandas column from load_dataset()) carries 'measure' and 'ni'
            _fr = yi.to_frame()
            _fr.attrs = yi.attrs
            if measure == "GEN":
                measure = pandas_measure(_fr, yi.name) or measure
            ni_src = pandas_ni(_fr, yi.name)
        if yattrs is not None:
            yi = np.asarray(yi)
    if hasattr(yi, "yi") and hasattr(yi, "vi") and not hasattr(yi, "iloc"):  # Escalc object
        if measure == "GEN" and getattr(yi, "measure", None):
            measure = yi.measure
        return np.asarray(yi.yi, dtype=float), np.asarray(yi.vi, dtype=float), measure, None, yi.ni
    if hasattr(yi, "columns") and hasattr(yi, "iloc"):   # R: a data frame passed to 'yi'
        if yi.shape[1] == 1:
            yi = yi.iloc[:, 0]
        else:
            raise ValueError("The object/variable specified for the 'yi' argument is a data frame with multiple columns.")
    yv = np.asarray(yi)
    if yv.ndim == 2:
        if yv.shape[0] == 1 or yv.shape[1] == 1:
            yv = yv.ravel()
        else:
            raise ValueError("The object/variable specified for the 'yi' argument is a matrix with multiple rows/columns.")
    if yv.ndim > 2:
        raise ValueError("The object/variable specified for the 'yi' argument is an array.")
    if yv.dtype.kind not in "fiub":
        raise ValueError("The object/variable specified for the 'yi' argument is not numeric.")
    yv = yv.astype(float)
    return yv, vi, measure, None, ni_src


def _get_ni(ni_arg, ni_src, yi_given, data, k):
    """R: ni <- .getx("ni"); if (is.null(ni)) ni <- attr(yi, "ni"); dropped when its length is not k.
    When yi is computed from the escalc arguments, R takes attr(yi, "ni") of that result."""
    ni = None
    if yi_given and ni_arg is not None:
        ni = _col(data, ni_arg, 'ni') if isinstance(ni_arg, str) else ni_arg
    if ni is None:
        ni = ni_src
    if ni is None:
        return None
    ni = np.atleast_1d(np.asarray(ni, dtype=float))
    return ni if len(ni) == k else None


def _quiet_invalid(fn):
    """numpy's 'invalid value' RuntimeWarnings (Inf - Inf, 0 * Inf) have no counterpart in R, which stays silent."""
    import functools

    @functools.wraps(fn)
    def inner(*a, **kw):
        with np.errstate(invalid="ignore"):
            return fn(*a, **kw)
    return inner


@_quiet_invalid
def rma_uni(yi=None, vi=None, sei=None, weights=None, mods=None, scale=None, measure="GEN", data=None,
            slab=None, subset=None, add=None, to="only0", drop00=False, intercept=True, method="REML",
            weighted=True, test="z", level=95, btt=None, att=None, tau2=None, verbose=False,
            digits=None, control=None, na_action=None, **ddd):
    """R: rma() / rma.uni().  See the module docstring for conventions.

    ``subset`` follows R: 1-based study numbers (``subset=[1, 2, 3]``), negative numbers drop studies
    (``subset=[-1]``), or a boolean mask of length k.

    Extra keyword arguments (R's ``...``): knha, dfs, i2def, r2def, skipr2, outlist, link,
    optbeta, alpha, beta, randhet, skiphes, vtype, plus the escalc data arguments
    (ai, bi, ci, di, n1i, n2i, x1i, ... ) used when ``yi`` is not given.
    ``options(na.action)`` is :func:`set_na_action` (an ``na_action`` argument is disregarded with a warning, as in R): "na.omit", "na.exclude" and "na.pass"
    drop studies with missing values (with a warning); "na.fail" stops.  residuals(), fitted(), blup(), hatvalues(),
    rstandard(), influence() and the other diagnostics read the option again at the time of their own call, as in R.
    """
    from ._rhelp import check_flag, IF_FLAG, NOT_FLAG, NOT_NA, IF_K, IF_AND_K
    from .rma_util import na_action_arg
    na_action = na_action_arg(na_action)   # R: an na.action argument is disregarded (warning); options("na.action") rules
    if na_action not in ("na.omit", "na.exclude", "na.fail", "na.pass"):
        raise ValueError("Unknown 'na.action' specified under options().")
    vi_name = vi if isinstance(vi, str) else None
    esc_names = ("ai", "bi", "ci", "di", "n1i", "n2i", "x1i", "x2i", "t1i", "t2i", "m1i", "m2i", "sd1i", "sd2i",
                 "xi", "mi", "ri", "ti", "fi", "pi", "sdi", "r2i", "mini", "maxi", "ni")
    esc_args = {k_: ddd.pop(k_) for k_ in list(ddd) if k_ in esc_names}
    allowed = {"vtype", "knha", "onlyo1", "addyi", "addvi", "correct", "cutoff", "i2def", "r2def", "skipr2", "abbrev",
               "dfs", "time", "outlist", "link", "optbeta", "alpha", "beta", "skiphes", "retopt", "randhet", "omega2",
               "pleasedonotreportI2thankyouverymuch"}
    bad = [k_ for k_ in ddd if k_ not in allowed]
    if bad:
        warnings.warn("Extra argument%s (%s) disregarded." % ("s" if len(bad) > 1 else "", ", ".join("'%s'" % b_ for b_ in bad)), MetaforWarning)

    from .escalc import _R_MEASURES as _MEASURES
    if measure not in _MEASURES:
        raise ValueError("Unknown 'measure' specified.")
    if not np.isscalar(add) and add is not None and len(np.atleast_1d(add)) >= 1:
        add = np.atleast_1d(add)[0]   # R: add[1]; a vector of length 1 is the number itself
    if add is None:
        # R: add=1/2, but 0 for these measures unless the user gave 'add' (as in escalc())
        add = 0.0 if measure in ("AS", "PHI", "ZPHI", "RTET", "ZTET", "IRSD", "PAS", "PFT", "IRS", "IRFT") else 0.5
    if not isinstance(to, str) and len(to) > 1:
        to = to[0]
    if not isinstance(method, str) and (np.ndim(method) == 0 or any(not isinstance(t, str) for t in method)):
        raise ValueError("Unknown 'method' specified.")
    _chk_digits(digits)
    methods = [method] if isinstance(method, str) else list(method)
    if methods[0] not in _METHODS:
        raise ValueError("Unknown 'method' specified.")
    if isinstance(tau2, dict) or (isinstance(tau2, (list, tuple)) and any(isinstance(t, (list, tuple, dict)) for t in tau2)):
        if len(tau2) > 1:
            raise ValueError("Argument 'tau2' must be a scalar.")
        _t0 = list(tau2.values())[0] if isinstance(tau2, dict) else tau2[0]
        _t0 = _t0[0] if isinstance(_t0, (list, tuple)) and len(_t0) == 1 else _t0
        if isinstance(_t0, float) and np.isnan(_t0):   # R: list(NA) is treated as NA
            tau2 = None
        else:
            raise ValueError("invalid 'type' (list) of argument")   # R: tau2 = list(1)
    if tau2 is not None and np.ndim(tau2) != 0 and len(np.atleast_1d(tau2)) != 1:
        raise ValueError("Argument 'tau2' must be a scalar.")
    if tau2 is not None and np.asarray(tau2).dtype.kind not in "fiub":
        raise TypeError("non-numeric argument to binary operator")   # R's own text (R fails later, in tau2 + vi)
    if tau2 is not None and np.ndim(tau2) != 0:
        tau2 = np.asarray(tau2, dtype=float).ravel()[0]
    if tau2 is not None and np.isnan(tau2):
        tau2 = None
    control = {} if not isinstance(control, dict) else control   # R ignores what is not a named list

    # test / knha
    if ddd.get("knha") is False:
        test = "z"
    if ddd.get("knha") is True:
        test = "knha"
    _chk_test_type(test)
    test = test.lower()
    if test not in ("z", "t", "knha", "hksj", "adhoc"):
        raise ValueError("Unknown option specified for the 'test' argument.")
    if test == "hksj":
        test = "knha"

    model = "rma.uni" if scale is None else "rma.ls"
    i2def = ddd.get("i2def", "1")
    r2def = ddd.get("r2def", "1")
    link = ddd.get("link", "log")
    if link not in ("log", "identity"):
        raise ValueError("'arg' should be one of “log”, “identity”")
    optbeta = ddd.get("optbeta") is True  # R: isTRUE(ddd$optbeta)
    if model == "rma.uni" and optbeta:
        warnings.warn("Argument 'optbeta' only relevant for location-scale models and hence ignored.", MetaforWarning)
        optbeta = False
    if optbeta and not weighted:
        raise ValueError("Must use 'weighted=TRUE' when 'optbeta=TRUE'.")
    check_flag(verbose, *IF_FLAG, **IF_AND_K)      # R: if (verbose > 2) / if (verbose)
    randhet = ddd.get("randhet") is True  # R: isTRUE(ddd$randhet)
    if randhet:
        if model == "rma.ls":
            if link == "identity":
                raise ValueError("Cannot use identity link when allowing for residual heteroscedasticity.")
            methods = ["ML"]  # R: method <- "ML"; optbeta <- TRUE
            optbeta = True
        else:
            warnings.warn("Argument 'randhet' only relevant for location-scale models and hence ignored.", MetaforWarning)
            randhet = False
    if model == "rma.uni" and att is not None:
        warnings.warn("Argument 'att' only relevant for location-scale models and hence ignored.", MetaforWarning)

    # ---- extract yi / vi ----
    if verbose:
        _space()
    _vmsg(verbose, "Extracting/computing the yi/vi values ...")
    esc_extra = {k_: ddd[k_] for k_ in ("vtype", "onlyo1", "addyi", "addvi", "correct", "cutoff") if k_ in ddd}
    yi_given = yi is not None
    # R: attr(yi, "slab"), the study labels given to escalc(); used below when 'slab' is not given
    slab_src = None
    if isinstance(yi, str) and hasattr(data, "yi_name") and yi == data.yi_name:
        slab_src = getattr(data, "slab", None)
    elif hasattr(yi, "yi") and hasattr(yi, "vi"):
        slab_src = getattr(yi, "slab", None)
    yi, vi_e, measure, formula_yi, ni_src = _extract_yi(yi, vi, sei, data, measure, esc_args, add, to, drop00, esc_extra)
    if vi is None:
        vi = vi_e
    if yi_given:   # R: .chkyisize(as.vector(yi), measure, cutoff); escalc() does this itself for computed yi
        from .escalc import _chkyisize
        _chkyisize(np.asarray(yi, dtype=float), measure, ddd.get("cutoff"))
    k = len(yi)
    k_all = k
    mods_from_yi = None
    if formula_yi is not None:
        mods = "~" + formula_yi.split("~", 1)[1]
        intercept = False
    if isinstance(vi, str):
        vi = _col(data, vi, 'vi')
    if isinstance(sei, str):
        sei = _col(data, sei, 'sei')
    if vi is None:
        if sei is None:
            raise ValueError("Must specify the 'vi' or 'sei' argument.")
        _sei = np.asarray(sei)
        if _sei.dtype.kind not in "fiub":
            raise ValueError("The object/variable specified for the 'sei' argument is not numeric.")
        vi = _sei.astype(float) ** 2
    _chkviarg(vi_name)
    if hasattr(vi, "columns") and hasattr(vi, "iloc"):   # R: a data frame has the length of its number of columns
        if vi.shape[1] > 1:
            raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")
        vi = vi.iloc[:, 0]
    vi = np.atleast_1d(np.asarray(vi))
    if vi.ndim > 2:
        raise ValueError("The object/variable specified for the 'vi' argument is an array.")
    if vi.dtype.kind not in "fiub":
        raise ValueError("The object/variable specified for the 'vi' argument is not numeric.")
    vi = vi.astype(float)
    if vi.ndim == 2:
        from .tr_deltamethod_and_se_generics import _is_symmetric as _r_is_symmetric      # R: isSymmetric()
        if vi.shape[0] == 1 or vi.shape[1] == 1:
            vi = vi.ravel()
        elif vi.shape[0] == vi.shape[1] and _r_is_symmetric(vi):
            if np.any(vi[~np.eye(vi.shape[0], dtype=bool)] != 0):
                warnings.warn("Using only the diagonal elements from the 'vi' argument as the sampling variances.", MetaforWarning)
            vi = np.diag(vi)
        else:
            raise ValueError("The object/variable specified for the 'vi' argument is a matrix with multiple rows/columns.")
    vi0 = bool(len(vi) == 1 and vi[0] == 0) or bool(len(vi) == k and np.all(vi[~np.isnan(vi)] == 0))
    vi = _expand1(vi, k)
    if len(vi) != k:
        raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")
    ni = _get_ni(esc_args.get("ni"), ni_src, yi_given, data, k)

    # ---- weights ----
    if isinstance(weights, str):
        weights = _col(data, weights, 'weights')
    if weights is not None:
        _vmsg(verbose, "Extracting custom weights ...")
        weights = _expand1(weights, k)
        if len(weights) != k:
            raise ValueError("Length of 'yi' and 'weights' are not the same.")
        if np.any(weights < 0):
            raise ValueError("Negative weights are not allowed.")
        if np.any(np.isinf(weights)):
            raise ValueError("Infinite weights are not allowed.")
        if optbeta:
            raise ValueError("Cannot use custom weights when 'optbeta=TRUE'.")

    # ---- mods / scale ----
    _vmsg(verbose, "Creating the model matrix ...")
    formula_mods = None
    modsM, xnames, fm = _to_matrix(mods, data, k, "mods", intercept=intercept)
    if fm is not None:
        formula_mods = fm
        intercept = False
        if modsM.shape[1] == 1 and xnames == ["intrcpt"]:
            pass
    if modsM is not None and modsM.shape[0] != k:
        raise ValueError("Number of rows in the model matrix (%d) does not match the length of the outcome vector (%d)." % (modsM.shape[0], k))
    Zm = None
    znames = None
    formula_scale = None
    if model == "rma.ls":
        Zm, znames, fs = _to_matrix(scale, data, k, "scale")
        formula_scale = fs
        if fs is not None:
            znames = ["intrcpt" if n == "intrcpt" else n for n in znames]
        if Zm.shape[0] != k:
            raise ValueError("Number of rows in the model matrix specified via the 'scale' argument (%d) does not match the length of the outcome vector (%d)." % (Zm.shape[0], k))

    # ---- subset (R's .chksubset: 1-based numbers, negative drops, or a mask) ----
    if subset is not None:
        _vmsg(verbose, "Subsetting ...")
    _vmsg(verbose, "Generating/extracting the study labels ...")
    if subset is not None:
        _vmsg(verbose, "Subsetting ...")
    ids = np.arange(1, k + 1)
    if slab is not None:
        if isinstance(slab, str):
            slab = _col(data, slab, 'slab')
        if slab_has_na(slab):
            raise ValueError("NAs in study labels.")
        slab = np.atleast_1d(np.asarray(slab))
        if len(slab) != k:
            raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the dataset (%d)." % (len(slab), k))
        slab_null = False
    elif slab_src is not None and len(slab_src) == k:   # R: a 'slab' attribute of another length is not trusted
        slab = np.asarray(slab_src)
        slab_null = False
    else:
        slab = ids.copy()
        slab_null = True
    # R: outdat.f, the 2x2 / two-group count cells after subsetting (NULL entries when not given)
    outdat_f = {}
    for nm in ("ai", "bi", "ci", "di", "x1i", "x2i", "t1i", "t2i"):
        v = esc_args.get(nm)
        if isinstance(v, str):
            v = _col(data, v)
        outdat_f[nm] = None if v is None else np.asarray(v, dtype=float)
    # R (2x2 table measures): if (is.null(bi)) bi <- n1i - ai; if (is.null(di)) di <- n2i - ci
    for cell, tot, ev in (("bi", "n1i", "ai"), ("di", "n2i", "ci")):
        tot_v = esc_args.get(tot)
        if isinstance(tot_v, str):
            tot_v = _col(data, tot_v)
        if measure in _TABLE_2X2 and outdat_f[cell] is None and outdat_f[ev] is not None and tot_v is not None:
            outdat_f[cell] = np.asarray(tot_v, dtype=float) - outdat_f[ev]
    if subset is not None:
        if isinstance(subset, str):
            subset = _col(data, subset, 'subset')
        subset = _chksubset(subset, k_all, "subset", stoponk0=True)
        outdat_f = {nm: _getsubset(v, subset) for nm, v in outdat_f.items()}
        yi = yi[subset]
        vi = vi[subset]
        weights = _getsubset(weights, subset)
        modsM = _getsubset(modsM, subset)
        Zm = _getsubset(Zm, subset)
        slab = slab[subset]
        ids = ids[subset]
        ni = _getsubset(ni, subset)
    k = len(yi)
    if len(set(slab.tolist())) != len(slab):
        slab = np.array(r_make_unique(slab.tolist()))

    # ---- NAs ----
    yi_f, vi_f, weights_f, mods_f, Z_f = yi, vi, weights, modsM, Zm
    ni_f = ni
    k_f = k
    has_na = np.isnan(yi) | np.isnan(vi)
    if modsM is not None:
        has_na |= np.isnan(modsM).any(axis=1)
    if Zm is not None:
        has_na |= np.isnan(Zm).any(axis=1)
    if weights is not None:
        has_na |= np.isnan(weights)
    not_na = ~has_na
    if has_na.any():
        _vmsg(verbose, "Handling NAs ...")
        if na_action == "na.fail":
            raise ValueError("Missing values in data.")
        yi, vi = yi[not_na], vi[not_na]
        weights = None if weights is None else weights[not_na]
        ni = None if ni is None else ni[not_na]
        modsM = None if modsM is None else modsM[not_na]
        Zm = None if Zm is None else Zm[not_na]
        k = len(yi)
        warnings.warn("%d %s with NAs omitted from model fitting." % (has_na.sum(), "studies" if has_na.sum() > 1 else "study"), MetaforWarning)
    if k < 1:
        raise ValueError("Processing terminated since k = 0.")

    # ---- non-positive sampling variances ----
    if np.any(vi <= 0):
        allvipos = False
        if not vi0:
            warnings.warn("There are outcomes with non-positive sampling variances.", MetaforWarning)
        if np.any(vi < 0):
            vi = np.where(vi < 0, 0.0, vi)
            warnings.warn("Negative sampling variances constrained to 0.", MetaforWarning)
    else:
        allvipos = True

    if k == 1 and test != "z":
        warnings.warn('Setting argument test="z" since k=1.', MetaforWarning)
        test = "z"

    check_flag(intercept, *NOT_FLAG, **NOT_NA)      # R: is.null(mods) && !intercept
    if modsM is None and not intercept:
        warnings.warn("Must either include an intercept and/or moderators in the model.\nCoerced an intercept into the model.", MetaforWarning)
        intercept = True
    if modsM is not None and modsM.shape[1] == 0:
        warnings.warn("Cannot fit model with an empty model matrix. Coerced an intercept into the model.", MetaforWarning)
        intercept = True

    if intercept:
        X = np.column_stack([np.ones(k)] + ([modsM] if modsM is not None else []))
        X_f = np.column_stack([np.ones(k_f)] + ([mods_f] if mods_f is not None else []))
        xn = ["intrcpt"] + (xnames if modsM is not None else [])
    else:
        X, X_f, xn = modsM, mods_f, list(xnames)

    coef_na = _lm_coef_na(X)
    if coef_na.any():
        warnings.warn("Redundant predictors dropped from the model.", MetaforWarning)
        X, X_f = X[:, ~coef_na], X_f[:, ~coef_na]
        xn = [n for n, c in zip(xn, coef_na) if not c]

    is_int = np.array([_is_intercept(X[:, j]) for j in range(X.shape[1])])
    if is_int.any():
        int_incl = True
        keep = np.where(~is_int)[0]
        X = np.column_stack([np.ones(k), X[:, keep]])
        X_f = np.column_stack([np.ones(k_f), X_f[:, keep]])
        xn = ["intrcpt"] + [xn[j] for j in keep]
        intercept = True
    else:
        int_incl = False
    p = X.shape[1]
    inf_lm_stop = False
    if np.any(np.isinf(yi)) and not np.any(np.isnan(vi)) and methods[0] in ("FE", "EE", "CE"):
        warnings.warn("NaNs produced", MetaforWarning)
        inf_lm_stop = p > 1   # R: the lm() call of the pseudo-R^2 (after the model fit) stops for models with moderators
    xn = _make_unique(xn)
    int_only = bool(p == 1 and _is_intercept(X[:, 0]))

    if not (int_only and k == 1):
        if methods[0] in _FE:
            if p > k:
                raise ValueError("Number of parameters to be estimated is larger than the number of observations.")
        else:
            if tau2 is not None:
                if p > k:
                    raise ValueError("Number of parameters to be estimated is larger than the number of observations.")
            elif (p + 1) > k:
                raise ValueError("Number of parameters to be estimated is larger than the number of observations.")

    btt_ = _set_btt(btt, p, int_incl, xn)
    m = len(btt_)

    # ---- control ----
    con_def = dict(verbose=False, evtol=1e-07, REMLf=True)
    if model == "rma.uni":
        con_def.update(tau2_init=None, tau2_min=0.0, tau2_max=100.0, threshold=1e-5, tol=_EPS ** 0.25,
                       ll0check=True, maxiter=100, stepadj=1)
        con_def["tau2_max"] = max(con_def["tau2_max"], 10 * _mad(yi) ** 2)
    else:
        con_def.update(beta_init=None, tau2_min=0.0, tau2_max=np.inf, alpha_init=None, alpha_min=-np.inf,
                       alpha_max=np.inf, scaleZ=True, hes_beta_fix=False, hes_alpha_fix=False, hesspack="numDeriv",
                       optimizer="nlminb", optmethod="BFGS", mfmaxit=10 ** 5, htransf=False, parallel={}, cl=None,
                       ncpus=1, omega2_init=None, hessianCtrl=None, hes_omega2_fix=False, omega2tol=1e-05)
    ctl_in = {str(k_).replace(".", "_"): v_ for k_, v_ in control.items()}
    con, unmatched = _match_control(control, con_def)
    if isinstance(con.get("tau2_min"), str):
        raise TypeError("non-numeric argument to binary operator")
    # R drops the unmatched names (rma.uni) or hands them to the optimizer (rma.ls: optcontrol).  For the default
    # optimizer of a location-scale model with a log link, nlminb(), they are honoured as in R (rel.tol, iter.max,
    # eval.max, x.tol, ...); the other optimizers are stand-ins, which cannot use them.
    if model != "rma.uni":
        _ls_opts = ("optim", "nlminb", "uobyqa", "newuoa", "bobyqa", "nloptr", "nlm", "hjk", "nmk", "mads", "ucminf",
                    "lbfgsb3c", "subplex", "BBoptim", "optimParallel", "constrOptim", "solnp", "alabama", "constrOptim.nl",
                    "auglag", "Nelder-Mead", "BFGS", "CG", "L-BFGS-B", "SANN", "Brent", "Rcgmin", "Rvmmin")
        _o = [x for x in _ls_opts if x == con["optimizer"]] or [x for x in _ls_opts if x.startswith(str(con["optimizer"]))]
        if len(_o) != 1:   # R: match.arg()
            raise ValueError("'arg' should be one of " + ", ".join("“%s”" % x for x in _ls_opts))
        con["optimizer"] = _o[0]
        if con["optimizer"] == "alabama":
            con["optimizer"] = "constrOptim.nl"
        if link == "identity":  # R: constrOptim() is the default optimizer with an identity link
            if con["optimizer"] == "nlminb":
                con["optimizer"] = "constrOptim"
            elif con["optimizer"] not in ("constrOptim", "solnp", "nloptr", "constrOptim.nl", "auglag"):
                con["optimizer"] = "constrOptim"
                _mfwarn("Can only use optimizers 'constrOptim', 'solnp', 'nloptr', 'constrOptim.nl', or 'auglag' "
                        "when link='identity' (resetting to 'constrOptim').")
            if con["optimizer"] != "constrOptim":
                # solnp, nloptr, constrOptim.nl and auglag are stand-ins here: constrOptim() reaches the same optimum
                _mfwarn("Optimizer '%s' not available; constrOptim is used instead." % con["optimizer"])
                con["optimizer"] = "constrOptim"
        elif con["optimizer"] in ("constrOptim", "constrOptim.nl", "auglag"):
            raise ValueError("Cannot use '%s' optimizer when using a log link." % con["optimizer"])
    if model != "rma.uni":
        # R: optimizer = "Nelder-Mead" / "BFGS" is optim() with that method; match.arg() on 'optmethod'
        _oms = ("Nelder-Mead", "BFGS", "CG", "L-BFGS-B", "SANN", "Brent")
        if con["optimizer"] in _oms:
            con["optmethod"], con["optimizer"] = con["optimizer"], "optim"
        if con["optmethod"] is None:
            con["optmethod"] = _oms[0]
        _om = [m_ for m_ in _oms if m_ == con["optmethod"]] or [m_ for m_ in _oms if m_.startswith(str(con["optmethod"]))]
        if len(_om) != 1:
            raise ValueError("'arg' should be one of “Nelder-Mead”, “BFGS”, “CG”, “L-BFGS-B”, “SANN”, “Brent”")
        con["optmethod"] = _om[0]
    # optim() with method "BFGS" or "Nelder-Mead" is R's routine (translated), like nlminb() and constrOptim()
    ls_optim = model != "rma.uni" and link == "log" and con["optimizer"] == "optim" and con["optmethod"] in ("BFGS", "Nelder-Mead")
    ls_nlminb = model != "rma.uni" and ((con["optimizer"] == "nlminb" and link == "log") or link == "identity" or ls_optim)
    # nlm() is R's routine too (_nlm.py); its controls are the name=value arguments R pastes into the call
    ls_nlm = model != "rma.uni" and link == "log" and con["optimizer"] == "nlm"
    # minqa::uobyqa() is R's routine too (_uobyqa.py) where it gets at least two parameters (Powell's condition; with one,
    # the Fortran reads past its arrays and the stand-in is kept); without optbeta and randhet
    ls_uobyqa = (model != "rma.uni" and link == "log" and con["optimizer"] == "uobyqa" and not optbeta and not randhet
                 and Zm is not None and np.ndim(Zm) == 2 and np.shape(Zm)[1] >= 2)
    con["optcontrol"] = dict(unmatched) if (ls_nlminb or ls_nlm or ls_uobyqa) else {}
    # R silently ignores control arguments that rma.uni() does not use (no warning)
    if verbose:
        con["verbose"] = verbose
    verbose = con["verbose"]
    dvar = _var_digits(digits)
    if model == "rma.uni":
        if con["tau2_min"] < 0 and con["tau2_min"] < -np.min(vi):
            con["tau2_min"] = -np.min(vi)
            warnings.warn("Value of 'tau2.min' constrained to -min(vi) = %.4f." % (-np.min(vi)), MetaforWarning)
    else:
        if "tau2_min" in ctl_in and con["tau2_min"] < 0:
            con["tau2_min"] = 0.0
        if ("optimizer" in ctl_in and con["optimizer"] not in ("nlminb", "constrOptim") and not ls_optim and not ls_nlm
                and not ls_uobyqa):
            # the other optimizers are stand-ins: they reach the same optimum, and nlminb() (joint with beta when
            # optbeta=TRUE) or the BFGS + Newton routine is used in their place
            warnings.warn("Optimizer '%s' not available; %s is used instead." % (
                con["optimizer"], "nlminb" if optbeta else "BFGS+Newton"), MetaforWarning)

    if not _chkpd(X.T @ X, tol=con["evtol"]):
        raise ValueError("Model matrix not of full rank. Cannot fit model.")
    vimaxmin = np.max(vi) / np.min(vi) if np.min(vi) != 0 else np.inf
    if np.isfinite(vimaxmin) and vimaxmin >= 1 / con["evtol"]:
        warnings.warn("Ratio of largest to smallest sampling variance extremely large. May not be able to obtain stable results.", MetaforWarning)

    se_tau2 = I2 = H2 = QE = QEp = np.nan
    s2w = 1.0
    level = _level(level)
    if tau2 is None and np.any(np.isinf(yi)) and not np.any(np.isnan(vi)):
        # R: an infinite yi ends in the linear algebra routines (closed-form estimators) or goes on with a warning
        if methods[0] in ("DL", "HS", "HE", "SJ", "HSk", "SJIT"):
            raise ValueError("NA/NaN/Inf in foreign function call (arg 1)")
        if methods[0] in ("PM", "MP", "EB", "DLIT", "ML", "REML"):
            raise ValueError("missing value where TRUE/FALSE needed")
    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
        ymci = _rl.center(yi)   # R: scale(yi, center = TRUE, scale = FALSE)
    else:
        with np.errstate(invalid="ignore"):
            ymci = yi - yi.mean()
    Ymc = ymci

    # =====================================================================
    # heterogeneity estimation for the standard normal-normal model
    # =====================================================================
    tau2_fix = False
    tau2_inf = False
    tau2_arg = np.nan
    ls = None
    if model == "rma.uni":
        if tau2 is not None and methods[0] not in _FE:
            tau2_fix = True
            tau2_arg = float(tau2)
            tau2_inf = tau2_arg == math.inf  # R: identical(tau2, Inf)
        if not tau2_fix and methods[0] not in _FE:
            _vmsg(verbose, "Estimating the tau^2 value ...\n")
        if tau2_inf and k > 1:  # R: the estimation loop is skipped (while (!conv && !tau2.inf)); tau2 stays Inf
            tau2_v, se_tau2 = math.inf, np.nan
            methods = [methods[0]]
        elif k == 1:  # R: method <- "k1" (all estimators skipped), tau2 <- 0 unless fixed
            tau2_v = tau2_arg if tau2_fix else 0.0
            tau2_v = max(con["tau2_min"], float(tau2_v))
            se_tau2 = np.nan
            methods = [methods[0]]
        else:
            tau2_est, se_tau2, method_used = _estimate_tau2(
                methods, yi, vi, X, k, p, con, tau2_fix, tau2_arg, allvipos, weights, ymci, Ymc, verbose, dvar)
            tau2_v = tau2_est
            methods = [method_used]
    else:
        if methods[0] not in ("ML", "REML"):
            raise ValueError("Location-scale models can only be fitted with ML or REML estimation.")
        if tau2 is not None:
            warnings.warn("Argument 'tau2' ignored for location-scale models.", MetaforWarning)
        ls = _fit_ls(yi, vi, X, Zm, znames, methods[0] == "REML", con, link, test, level, att, ddd, optbeta, randhet)
        tau2_v = ls["tau2"]
    meth = methods[0]
    if meth in _FE:
        tau2_v = 0.0

    # =====================================================================
    # model fitting, tests, confidence intervals
    # =====================================================================
    _vmsg(verbose, "\nModel fitting ...")
    with np.errstate(divide="ignore"):   # R: Inf weights, caught below
        wi = 1 / (vi + tau2_v)
    W = np.diag(wi * np.ones(k))
    M = np.diag((vi + tau2_v) * np.ones(k))
    Y = yi
    RSS_knha = None
    check_flag(weighted, *IF_FLAG, **IF_K)          # R: if (weighted)
    if weighted:
        if weights is None or test in ("knha", "adhoc"):
            if np.any(np.isinf(wi)):
                raise ValueError("Division by zero when computing the inverse variance weights.")
            if optbeta:  # R: beta and vb are not recomputed; they were estimated together with alpha
                beta, vb = ls["beta"], ls["vb"]
            elif tau2_inf:  # R: beta <- coef(lm(yi ~ 0 + X)); vb <- .diag(rep(Inf,p))
                beta = np.linalg.lstsq(X, Y, rcond=None)[0]
                vb = np.diag(np.full(p, np.inf))
            else:
                stXWX = _invcalc(X, W, k)
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    beta = _rl.wls_beta(stXWX, X, W, Y)
                else:
                    beta = stXWX @ (X.T @ W) @ Y
                vb = stXWX
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                RSS_f = _rl.rsum(wi * (yi - _rl.xb(X, beta)) ** 2)
            else:
                RSS_f = float(np.sum(wi * (yi - X @ beta) ** 2))
            RSS_knha = RSS_f
        if weights is not None:
            A = np.diag(weights)
            stXAX = _invcalc(X, A, k)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                beta = _rl.wls_beta(stXAX, X, A, Y)
            else:
                beta = stXAX @ (X.T @ A) @ Y
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                vb = _rl.mm(_rl.mm(_rl.mm(_rl.mm(_rl.mm(_rl.mm(stXAX, X.T), A), M), A), X), stXAX)   # R: left to right
            else:
                vb = stXAX @ X.T @ A @ M @ A @ X @ stXAX
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                RSS_f = _rl.rsum(wi * (yi - _rl.xb(X, beta)) ** 2)
            else:
                RSS_f = float(np.sum(wi * (yi - X @ beta) ** 2))
        if test in ("knha", "adhoc"):
            if np.isnan(RSS_knha):
                raise ValueError("missing value where TRUE/FALSE needed")   # R stops here too
            s2w = 0.0 if RSS_knha <= _EPS else RSS_knha / (k - p)
    else:
        stXX = _invcalc(X, np.eye(k), k)
        if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
            beta = _rl.mm(stXX, _rl.crossprod(X, np.asarray(Y, float).reshape(-1, 1)))[:, 0]
        else:
            beta = stXX @ (X.T @ Y)
        with np.errstate(invalid="ignore"):  # tau2 = Inf gives Inf and NaN here, as in R
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                vb = _rl.mm(_rl.mm(_rl.mm(_rl.tcrossprod(stXX, X), M), X), stXX)
            else:
                vb = (stXX @ X.T) @ M @ X @ stXX
        if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
            RSS_f = _rl.rsum(wi * (yi - _rl.xb(X, beta)) ** 2)
        else:
            RSS_f = float(np.sum(wi * (yi - X @ beta) ** 2))
        if test in ("knha", "adhoc"):
            if np.any(np.isinf(wi)):
                raise ValueError("Division by zero when computing the inverse variance weights.")
            stXWX = _invcalc(X, W, k)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                beta_knha = _rl.wls_beta(stXWX, X, W, Y)
            else:
                beta_knha = stXWX @ (X.T @ W) @ Y
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                RSS_knha = _rl.rsum(wi * (yi - _rl.xb(X, beta_knha)) ** 2)
            else:
                RSS_knha = float(np.sum(wi * (yi - X @ beta_knha) ** 2))
            if np.isnan(RSS_knha):
                raise ValueError("missing value where TRUE/FALSE needed")   # R stops here too
            s2w = 0.0 if RSS_knha <= _EPS else RSS_knha / (k - p)
    if test == "adhoc" and s2w < 1:
        s2w = 1.0
    with np.errstate(invalid="ignore"):  # tau2 = Inf: 0 * Inf, as in R
        vb = s2w * vb
    if tau2_inf:  # R: vb <- diag(rep(Inf,p)).  For p = 1 R stops here, because diag(Inf) asks for a matrix with
        vb = np.diag(np.full(p, np.inf))  # Inf rows; the p x p matrix that the code intends is returned instead

    _vmsg(verbose, "Conducting the tests of the fixed effects ...")
    if test in ("knha", "adhoc", "t"):
        ddf = ddd["dfs"] if ddd.get("dfs") is not None else k - p
    else:
        ddf = np.nan
    bsel = [b - 1 for b in btt_]
    # tau2 = Inf: chol2inv(chol(diag(Inf))) is a zero matrix in R, hence QM = 0
    QM = 0.0 if tau2_inf else _chol_quad(vb[np.ix_(bsel, bsel)], beta[bsel])
    se = np.sqrt(np.diag(vb))
    with np.errstate(divide="ignore", invalid="ignore"):     # R: x/0 is Inf or NaN without a message
        zval = beta / se
    if test in ("knha", "adhoc", "t"):
        QM = QM / m
        QMdf = (m, ddf)
        QMp = stats.f.sf(QM, QMdf[0], QMdf[1]) if QMdf[1] > 0 else np.nan
        pval = 2 * stats.t.sf(np.abs(zval), ddf) if ddf > 0 else np.full(p, np.nan)
        crit = _qt_exact(level / 2, ddf, lower_tail=False) if ddf > 0 else np.nan
    else:
        QMdf = (m, ddf)
        QMp = stats.chi2.sf(QM, QMdf[0])
        pval = 2 * stats.norm.sf(np.abs(zval))
        crit = stats.norm.isf(level / 2)
    ci_lb = beta - crit * se
    ci_ub = beta + crit * se

    # ---- heterogeneity test ----
    _vmsg(verbose, "Conducting the heterogeneity test ...")
    if allvipos:
        if k > p:
            wiF = 1 / vi
            WFE = np.diag(wiF)
            stXWX = _invcalc(X, WFE, k)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                P = _rl.P_matrix(WFE, X, stXWX)
            else:
                P = WFE - WFE @ X @ stXWX @ X.T @ WFE
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                QE = _rl.quadform(Ymc, P)
            else:
                QE = float(Ymc @ P @ Ymc)
            QE = QE if np.isnan(QE) else max(0.0, QE)   # R: pmax-style, a NaN stays NaN
            QEp = stats.chi2.sf(QE, k - p)
            if i2def == "1":
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    vt = (k - p) / _rl.rtr(P)
                else:
                    vt = (k - p) / _tr(P)
            elif i2def == "2":
                vt = 1 / np.mean(wiF)
            else:
                raise ValueError("object 'vt' not found")  # R quirk: vt is only defined for i2def 1 and 2
            if meth in _FE:
                I2 = (max(0.0, 100 * (QE - (k - p)) / QE) if QE > 0 else 0.0 if QE == 0 else np.nan)   # R: (0 - (k-p))/0 = -Inf, pmax -> 0
                H2 = QE / (k - p)
            else:
                I2 = 100 * tau2_v / (vt + tau2_v)
                H2 = tau2_v / vt + 1
        else:
            QE, QEp, I2, H2, vt = 0.0, 1.0, 0.0, 1.0, 0.0
    else:
        if not vi0:
            warnings.warn("Cannot compute %s-test, I^2, or H^2 when there are non-positive sampling variances in the data."
                          % ("Q" if int_only else "QE"), MetaforWarning)
        vt = np.nan

    # ---- fit statistics ----
    _vmsg(verbose, "Computing fit statistics and log-likelihood ...")
    q_est = 0 if model == "rma.uni" else int(ls["free"].sum()) + int(randhet and ls["omega2_free"])
    parms = ((int(ls["beta_free"].sum()) if optbeta else p)
             + ((0 if (meth in _FE or tau2_fix) else 1) if model == "rma.uni" else q_est))
    ll_ML = -0.5 * k * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi + tau2_v)) - 0.5 * RSS_f
    with np.errstate(invalid="ignore"):  # tau2 = Inf: -Inf + Inf is NaN, as in R
        ll_REML = (-0.5 * (k - p) * math.log(2 * math.pi)
                   + (np.nan if isinstance(con["REMLf"], str) else
                      0.5 * np.linalg.slogdet(X.T @ X)[1] if con["REMLf"] else 0.0)
                   - 0.5 * np.sum(np.log(vi + tau2_v)) - 0.5 * np.linalg.slogdet(X.T @ W @ X)[1] - 0.5 * RSS_f)
    if k > p:
        if allvipos:
            dev_ML = -2 * (ll_ML - _ll_saturated(vi))
        else:
            dev_ML = -2 * ll_ML
    else:
        dev_ML = 0.0
    AIC_ML = -2 * ll_ML + 2 * parms
    BIC_ML = -2 * ll_ML + parms * math.log(k)
    AICc_ML = -2 * ll_ML + 2 * parms * max(k, parms + 2) / (max(k, parms + 2) - parms - 1)
    dev_REML = -2 * (ll_REML - 0)
    AIC_REML = -2 * ll_REML + 2 * parms
    with np.errstate(divide="ignore"):
        BIC_REML = -2 * ll_REML + parms * np.log(k - p)
    AICc_REML = -2 * ll_REML + 2 * parms * max(k - p, parms + 2) / (max(k - p, parms + 2) - parms - 1)
    if randhet:  # R: ll.ML <- -opt.res$value; ll.REML <- NA_real_ (the other statistics follow from these two)
        ll_ML = -ls["optvalue"]
        ll_REML = np.nan
        if k > p:
            dev_ML = -2 * (ll_ML - _ll_saturated(vi)) if allvipos else -2 * ll_ML
        AIC_ML = -2 * ll_ML + 2 * parms
        BIC_ML = -2 * ll_ML + parms * math.log(k)
        AICc_ML = -2 * ll_ML + 2 * parms * max(k, parms + 2) / (max(k, parms + 2) - parms - 1)
        dev_REML = AIC_REML = BIC_REML = AICc_REML = np.nan
    rows = FitStats.rows
    fit_stats = FitStats(
        ML=dict(zip(rows, [float(ll_ML), float(dev_ML), float(AIC_ML), float(BIC_ML), float(AICc_ML)])),
        REML=dict(zip(rows, [float(ll_REML), float(dev_REML), float(AIC_REML), float(BIC_REML), float(AICc_REML)])))

    # ---- pseudo R^2 ----
    R2 = None
    if model == "rma.uni" and not int_only and _is_nested_int_only(X) and not ddd.get("skipr2"):
        _vmsg(verbose, "Computing R^2 ...")
        if inf_lm_stop:
            # R: lm() leaves out rows of weight 0 before it looks for infinite values; R^2 is then NaN
            lmw = np.ones(k) if not weighted else np.asarray(wi if weights is None else weights, dtype=float)
            if np.any(lmw[np.isinf(yi)] != 0):
                raise ValueError("error in evaluating the argument 'object' in selecting a method for function "
                                 "'summary': NA/NaN/Inf in 'y'")
        R2 = np.nan if inf_lm_stop else _pseudo_r2(meth, r2def, yi, vi, X, beta, tau2_v, weights, weighted, test, con, wi, k, ll_ML, ll_REML,
                        dev_ML, dev_REML, methods)
    if ddd.get("pleasedonotreportI2thankyouverymuch"):
        I2 = H2 = np.nan

    _vmsg(verbose, "Preparing the output ...")
    res = (RmaLs if model == "rma.ls" else RmaUni)()
    res.b = res.beta = beta
    res.se, res.zval, res.pval, res.ci_lb, res.ci_ub, res.vb = se, zval, pval, ci_lb, ci_ub, vb
    res.tau2, res.se_tau2, res.tau2_fix, res.tau2_f = tau2_v, se_tau2, tau2_fix, tau2_v
    res.I2, res.H2, res.R2, res.vt = I2, H2, R2, vt
    res.QE, res.QEp, res.QM, res.QMdf, res.QMp = QE, QEp, QM, QMdf, QMp
    res.k, res.k_f, res.k_eff, res.k_all, res.p, res.p_eff, res.parms = k, k_f, k, k_all, p, p, parms
    res.int_only, res.int_incl, res.intercept, res.allvipos, res.coef_na = int_only, int_incl, intercept, allvipos, coef_na
    res.yi, res.vi, res.X, res.weights, res.yi_f, res.vi_f, res.X_f, res.weights_f = yi, vi, X, weights, yi_f, vi_f, X_f, weights_f
    res.M = M
    res.ni, res.ni_f = ni, ni_f
    res.na_action = na_action
    res.ids, res.not_na, res.subset, res.slab, res.slab_null = ids, not_na, subset, slab, slab_null
    res.measure, res.method, res.model, res.weighted = measure, meth, model, weighted
    res.test, res.dfs, res.ddf, res.s2w, res.btt, res.m = test, ddf, ddf, s2w, btt_, m
    res.digits, res.level, res.control, res.verbose = _set_digits(digits), level, control, bool(con["verbose"])   # R: .set.digits(): the full named vector
    res.add, res.to, res.drop00 = add, to, drop00
    res.fit_stats = fit_stats
    res.formula_yi, res.formula_mods = formula_yi, formula_mods
    res.outdat_f = {nm: np.nan if v is None else v for nm, v in outdat_f.items()}   # R: NA when not given
    res.data = data  # R: the data frame given (R falls back to the calling frame; here None)
    res.X_names = xn
    res.beta_names = xn
    res.xnames = res.beta_names   # alias, the name rma_mv uses
    res.con = con
    res.i2def = i2def
    res.r2def = r2def
    if model == "rma.ls":
        res.alpha = ls["alpha"]
        res.va = ls["va"]
        res.se_alpha = ls["se_alpha"]
        res.zval_alpha = ls["zval_alpha"]
        res.pval_alpha = ls["pval_alpha"]
        res.ci_lb_alpha = ls["ci_lb_alpha"]
        res.ci_ub_alpha = ls["ci_ub_alpha"]
        res.alpha_fix = ~ls["free"]
        res.q = res.alphas = ls["q"]
        res.link = link
        res.Z, res.Z_f = ls["Z"], Z_f
        tf = np.full(k_f, np.nan)
        tf[not_na] = tau2_v
        res.tau2_f = tf
        res.att = ls["att"]
        res.m_alpha = ls["m_alpha"]
        res.ddf_alpha = ls["ddf_alpha"]
        res.QS, res.QSdf, res.QSp = ls["QS"], ls["QSdf"], ls["QSp"]
        res.formula_scale = formula_scale
        res.Z_int_incl, res.Z_intercept, res.Z_int_only = ls["Z_int_incl"], ls["Z_int_incl"], ls["Z_int_only"]
        res.coef_na_Z = ls["coef_na_Z"]
        res.Z_names = ls["znames"]
        res.alpha_names = ls["znames"]
        res.H = ls["H"] if ls["H"] is not None else np.nan   # R: H is NA when no scale coefficient is free
        res.randhet = randhet
        if randhet:
            res.omega2, res.omega2_fix = ls["omega2"], not ls["omega2_free"]
            res.se_omega2, res.ci_lb_omega2, res.ci_ub_omega2 = ls["se_omega2"], ls["ci_lb_omega2"], ls["ci_ub_omega2"]
        res.optbeta = optbeta
        if optbeta:
            res.vcovmat = ls["vcovmat"]
            res.beta_fix = ~ls["beta_free"]
    if verbose:
        sys.stdout.write("\n")
    return res


_rma_uni_plain = rma_uni


@contextlib.contextmanager
def _ls_r_scope():
    """The scope of an rma.ls fit in R's arithmetic: R's call order (_r_linalg_scope), nlminb's ddot/dnrm2 of vecLib (_nlminb_blas) and, where
    vecLib is there (macOS arm64), R's memory alignment of the work matrices of qr() / qr.coef() (_rlinalg.r_alloc_alignment)."""
    from . import _mv_optim as _mvo
    saved = _LS_R[0]
    _LS_R[0] = True
    try:
        with _r_linalg_scope(), _mvo._nlminb_blas(), _rl.r_alloc_alignment(_mvo._rl._lib is not None):
            yield
    finally:
        _LS_R[0] = saved


_EARLIER = [False]   # inside an rma.ls fit with randhet: nested rma_uni calls (the start fit) stay on the earlier arithmetic too


@functools.wraps(_rma_uni_plain)
def rma_uni(*a, **kw):   # noqa: F811
    """rma_uni fits run in R's arithmetic where the R-order switch is on: macOS arm64 with Accelerate by default (METAFOR_MV_RLINALG=0 opts
    out, =1 opts in elsewhere; the switch of rma_mv, see _mv_optim); everywhere else, and with the switch off, the plain function runs.
    rma.ls fits (scale given) use the full scope of _ls_r_scope (nlminb without randhet); rma.ls with randhet stays on the earlier arithmetic
    (as in py-rmals-s1-16dec: its integrated likelihood is noisy and matches R only there); every other fit uses R's call order (_r_linalg_scope)."""
    from . import _mv_optim as _mvo
    if _mvo._R_LINALG and not _LS_R[0] and not _EARLIER[0]:
        if kw.get("scale") is not None or (len(a) > 5 and a[5] is not None):
            ctl = kw.get("control") or {}
            if kw.get("randhet", False):
                _EARLIER[0] = True
                try:
                    return _rma_uni_plain(*a, **kw)
                finally:
                    _EARLIER[0] = False
            # the nlminb, nlm and uobyqa fits without randhet are emulated bit for bit; optim etc. use R's call order only
            if ctl.get("optimizer", "nlminb") in (None, "nlminb", "nlm", "uobyqa"):
                with _ls_r_scope():
                    return _rma_uni_plain(*a, **kw)
        if not _R_ORDER[0]:
            with _r_linalg_scope():
                return _rma_uni_plain(*a, **kw)
    return _rma_uni_plain(*a, **kw)


rma = rma_uni


# ---------------------------------------------------------------------------
# tau^2 estimators (R: the `while (!conv && !tau2.inf)` block of rma.uni)
# ---------------------------------------------------------------------------

def _rmax(*a):
    """R's max() on scalars: NA/NaN propagates (Python's max() drops a NaN that is not the first argument)."""
    v = [float(x) for x in a]
    return float("nan") if any(math.isnan(x) for x in v) else max(v)


def _negmarg(tau2, vi):
    """R's ``if (any(tau2 + vi < 0))``: TRUE -> True; NA without any TRUE -> R's ``if`` error (e.g. yi = Inf)."""
    m = np.asarray(tau2 + vi, dtype=float)
    if np.any(m < 0):
        return True
    if np.any(np.isnan(m)):
        raise ValueError("missing value where TRUE/FALSE needed")
    return False


def _QE_func(tau2val, Y, vi, X, k, objective, verbose=False, dvar=4):
    """R: .QE.func."""
    if _negmarg(tau2val, vi):
        raise ValueError("Some marginal variances are negative.")
    W = np.diag(1 / (vi + tau2val))
    stXWX = _invcalc(X, W, k)
    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
        P = _rl.P_matrix(W, X, stXWX)
    else:
        P = W - W @ X @ stXWX @ X.T @ W
    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
        out = _rl.quadform(Y, P) - objective
    else:
        out = float(Y @ P @ Y) - objective
    if verbose:
        sys.stdout.write("tau2 = %s   RSS - objective = %s \n" % (_fmtv(tau2val, dvar, width=dvar + 4),
                                                                   _fmtv(out, dvar, flag=" ")))
    return out


def _GENQ_func(tau2val, P, vi, Q, level, k, p, getlower):
    """R: .GENQ.func (uses CompQuadForm::farebrother, translated in _farebrother.py)."""
    from ._farebrother import farebrother
    S = np.diag(np.sqrt(vi + tau2val))
    lam = np.linalg.eigvalsh(S @ P @ S)[::-1]  # R: eigen(symmetric=TRUE) sorts decreasingly
    Qq = farebrother(Q, lam[:k - p])["Qq"]
    return Qq - level if getlower else (1 - Qq) - level


def _fmtv(x, d, width=0, flag=""):
    """R: fmtx(x, digits) for one value (formatC(format = "f"))."""
    if x is None or np.isnan(x):
        return "NA"
    return ("%" + flag + (str(width) if width else "") + "." + str(int(d)) + "f") % x


def _vline_iter(it, tau2, d):
    """R: paste("Iteration", formatC(iter, width=5, flag="-", ...), "tau^2 =", fmtx(tau2), "\n")."""
    sys.stdout.write("Iteration %-5d tau^2 = %s \n" % (it, _fmtv(tau2, d)))


def _space():
    """R: .space() -- a blank line on stdout."""
    sys.stdout.write("\n")


def _vmsg(verbose, msg):
    """R: if (verbose > 1) message(msg) -- stage messages go to stderr."""
    if verbose is not None and verbose > 1:
        sys.stderr.write(msg + "\n")


def _var_digits(digits):
    """R: digits[["var"]] after .set.digits() (default 4)."""
    if digits is None:
        return 4
    if isinstance(digits, dict):
        return int(digits.get("var", 4))
    d = np.atleast_1d(digits)
    if d.dtype.kind in "OUS":
        return 4
    return int(d[0]) if len(d) == 1 else int(d[5]) if len(d) > 5 else 4


def _rsqrt(x):
    """R: sqrt(), NaN (not an error) for a negative or NaN argument."""
    return math.sqrt(x) if x >= 0 else math.nan


def _estimate_tau2(methods, yi, vi, X, k, p, con, tau2_fix, tau2_arg, allvipos, weights, ymci, Ymc, verbose=False,
                   dvar=4):
    methods = list(methods)
    se_tau2 = np.nan
    tau2 = None
    conv = False
    while not conv:
        if len(methods) == 0:
            raise ValueError("Unknown 'method' specified.")
        m0 = methods[0]
        conv = True
        change = con["threshold"] + 1
        it = 0
        PV = trPV = trP = P = None
        wi = None
        tau2_0 = None
        if m0 in ("HS", "HSk"):
            if not allvipos:
                raise ValueError("%s estimator cannot be used when there are non-positive sampling variances in the data." % m0)
            wi = 1 / vi
            W = np.diag(wi)
            stXWX = _invcalc(X, W, k)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                P = _rl.P_matrix(W, X, stXWX)
            else:
                P = W - W @ X @ stXWX @ X.T @ W
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                RSS = _rl.quadform(Ymc, P)
            else:
                RSS = float(Ymc @ P @ Ymc)
            if m0 == "HS":
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    tau2 = tau2_arg if tau2_fix else (RSS - k) / _rl.rsum(wi)
                else:
                    tau2 = tau2_arg if tau2_fix else (RSS - k) / np.sum(wi)
            else:
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    tau2 = tau2_arg if tau2_fix else (k / (k - p) * RSS - k) / _rl.rsum(wi)
                else:
                    tau2 = tau2_arg if tau2_fix else (k / (k - p) * RSS - k) / np.sum(wi)
        if m0 in ("HE", "CO", "VC", "ML", "REML", "EB"):
            stXX = _invcalc(X, np.eye(k), k)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                P = np.eye(k) - _rl.mm(X, _rl.tcrossprod(stXX, X))
            else:
                P = np.eye(k) - X @ (stXX @ X.T)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                RSS = _rl.quadform(Ymc, P)
            else:
                RSS = float(Ymc @ P @ Ymc)
            V = np.diag(vi)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                PV = _rl.mm(P, V)
            else:
                PV = P @ V
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                trPV = _rl.rtr(PV)
            else:
                trPV = _tr(PV)
            tau2 = tau2_arg if tau2_fix else (RSS - trPV) / (k - p)
        if m0 == "DL":
            if not allvipos:
                raise ValueError("DL estimator cannot be used when there are non-positive sampling variances in the data.")
            wi = 1 / vi
            W = np.diag(wi)
            stXWX = _invcalc(X, W, k)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                P = _rl.P_matrix(W, X, stXWX)
            else:
                P = W - W @ X @ stXWX @ X.T @ W
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                RSS = _rl.quadform(Ymc, P)
            else:
                RSS = float(Ymc @ P @ Ymc)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                trP = _rl.rtr(P)
            else:
                trP = _tr(P)
            tau2 = tau2_arg if tau2_fix else (RSS - (k - p)) / trP
        if m0 == "DLIT":
            tau2 = 0.0 if con["tau2_init"] is None else con["tau2_init"]
            while change > con["threshold"]:
                if verbose:
                    _vline_iter(it, tau2, dvar)
                it += 1
                old2 = tau2
                wi = 1 / (vi + tau2)
                if _negmarg(tau2, vi):
                    raise ValueError("Some marginal variances are negative.")
                if np.any(np.isinf(wi)):
                    raise ValueError("Division by zero when computing the inverse variance weights.")
                W = np.diag(wi)
                stXWX = _invcalc(X, W, k)
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    P = _rl.P_matrix(W, X, stXWX)
                else:
                    P = W - W @ X @ stXWX @ X.T @ W
                V = np.diag(vi)
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    trP = _rl.rtr(P)
                else:
                    trP = _tr(P)
                with np.errstate(invalid="ignore"):   # vi = Inf: 0 * Inf is NaN without a message, as in R
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        trPV = _rl.rtr(_rl.mm(P, V))
                    else:
                        trPV = _tr(P @ V)
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    RSS = _rl.quadform(Ymc, P)
                else:
                    RSS = float(Ymc @ P @ Ymc)
                tau2 = tau2_arg if tau2_fix else (RSS - trPV) / trP
                if tau2 < con["tau2_min"]:
                    tau2 = con["tau2_min"]
                change = abs(old2 - tau2)
                if it > con["maxiter"]:
                    conv = False
                    break
                if math.isnan(change):   # R: 'while (change > con$threshold)' with change = NA (e.g. vi = Inf)
                    raise ValueError("missing value where TRUE/FALSE needed")
            if not conv:
                if len(methods) == 1:
                    raise ValueError("Iterative DL estimator did not converge.")
                if verbose:
                    _mfwarn("Iterative DL estimator did not converge.")
        if m0 == "GENQ":
            if weights is None:
                raise ValueError("Must specify the 'weights' argument when method='GENQ'.")
            A = np.diag(weights)
            stXAX = _invcalc(X, A, k)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                P = _rl.P_matrix(A, X, stXAX)
            else:
                P = A - A @ X @ stXAX @ X.T @ A
            V = np.diag(vi)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                PV = _rl.mm(P, V)
            else:
                PV = P @ V
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                trP = _rl.rtr(P)
            else:
                trP = _tr(P)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                trPV = _rl.rtr(PV)
            else:
                trPV = _tr(PV)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                RSS = _rl.quadform(Ymc, P)
            else:
                RSS = float(Ymc @ P @ Ymc)
            tau2 = tau2_arg if tau2_fix else (RSS - trPV) / trP
        if m0 == "GENQM":
            if weights is None:
                raise ValueError("Must specify the 'weights' argument when method='GENQM'.")
            A = np.diag(weights)
            stXAX = _invcalc(X, A, k)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                P = _rl.P_matrix(A, X, stXAX)
            else:
                P = A - A @ X @ stXAX @ X.T @ A
            V = np.diag(vi)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                PV = _rl.mm(P, V)
            else:
                PV = P @ V
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                trP = _rl.rtr(P)
            else:
                trP = _tr(P)
            if not tau2_fix:
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    RSS = _rl.quadform(Ymc, P)
                else:
                    RSS = float(Ymc @ P @ Ymc)
                if _GENQ_func(con["tau2_min"], P, vi, RSS, 0, k, p, True) > 0.5:
                    tau2 = con["tau2_min"]
                else:
                    if _GENQ_func(con["tau2_max"], P, vi, RSS, 0, k, p, True) < 0.5:
                        conv = False
                        if len(methods) == 1:
                            raise ValueError("Value of 'tau2.max' too low. Try increasing 'tau2.max' or switch to another 'method'.")
                        if verbose:
                            _mfwarn("Value of 'tau2.max' too low. Try increasing 'tau2.max' or switch to another 'method'.")
                    else:
                        try:
                            tau2 = uniroot(lambda t: _GENQ_func(t, P, vi, RSS, 0.5, k, p, False),
                                           interval=(con["tau2_min"], con["tau2_max"]), tol=con["tol"],
                                           maxiter=con["maxiter"])["root"]
                        except ValueError:
                            conv = False
                            if len(methods) == 1:
                                raise ValueError("Error in iterative search for tau^2 using uniroot().")
                            if verbose:
                                _mfwarn("Error in iterative search for tau^2 using uniroot().")
            else:
                tau2 = tau2_arg
        if m0 == "SJ":
            tau2_0 = con["tau2_init"] if con["tau2_init"] is not None else float(np.var(ymci, ddof=1) * (k - 1) / k)
            wi = 1 / (vi + tau2_0)
            W = np.diag(wi)
            stXWX = _invcalc(X, W, k)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                P = _rl.P_matrix(W, X, stXWX)
            else:
                P = W - W @ X @ stXWX @ X.T @ W
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                RSS = _rl.quadform(Ymc, P)
            else:
                RSS = float(Ymc @ P @ Ymc)
            V = np.diag(vi)
            if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                PV = _rl.mm(P, V)
            else:
                PV = P @ V
            tau2 = tau2_arg if tau2_fix else tau2_0 * RSS / (k - p)
        if m0 == "SJIT":
            tau2 = con["tau2_init"] if con["tau2_init"] is not None else float(np.var(ymci, ddof=1) * (k - 1) / k)
            tau2_0 = tau2
            while change > con["threshold"]:
                if verbose:
                    _vline_iter(it, tau2, dvar)
                it += 1
                old2 = tau2
                wi = 1 / (vi + tau2)
                W = np.diag(wi)
                stXWX = _invcalc(X, W, k)
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    P = _rl.P_matrix(W, X, stXWX)
                else:
                    P = W - W @ X @ stXWX @ X.T @ W
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    RSS = _rl.quadform(Ymc, P)
                else:
                    RSS = float(Ymc @ P @ Ymc)
                V = np.diag(vi)
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    PV = _rl.mm(P, V)
                else:
                    PV = P @ V
                tau2 = tau2_arg if tau2_fix else tau2 * RSS / (k - p)
                change = abs(old2 - tau2)
                if it > con["maxiter"]:
                    conv = False
                    break
            if not conv:
                if len(methods) == 1:
                    raise ValueError("Iterative SJ estimator did not converge.")
                if verbose:
                    _mfwarn("Iterative SJ estimator did not converge.")
        if m0 in ("PM", "MP", "PMM"):
            if not allvipos:
                raise ValueError("%s estimator cannot be used when there are non-positive sampling variances in the data." % m0)
            target = stats.chi2.ppf(0.5, k - p) if m0 == "PMM" else k - p
            if not tau2_fix:
                if _QE_func(con["tau2_min"], Ymc, vi, X, k, 0) < target:
                    tau2 = con["tau2_min"]
                else:
                    if _QE_func(con["tau2_max"], Ymc, vi, X, k, 0) > target:
                        conv = False
                        if len(methods) == 1:
                            raise ValueError("Value of 'tau2.max' too low. Try increasing 'tau2.max' or switch to another 'method'.")
                        if verbose:
                            _mfwarn("Value of 'tau2.max' too low. Try increasing 'tau2.max' or switch to another 'method'.")
                    else:
                        try:
                            tau2 = uniroot(lambda t: _QE_func(t, Ymc, vi, X, k, target, verbose, dvar),
                                           interval=(con["tau2_min"], con["tau2_max"]), tol=con["tol"],
                                           maxiter=con["maxiter"])["root"]
                        except ValueError:
                            conv = False
                            if len(methods) == 1:
                                raise ValueError("Error in iterative search for tau^2 using uniroot().")
                            if verbose:
                                _mfwarn("Error in iterative search for tau^2 using uniroot().")
            else:
                tau2 = tau2_arg
        if m0 in ("ML", "REML", "EB"):
            if con["tau2_init"] is None:
                tau2 = _rmax(0.0, tau2, con["tau2_min"])
            else:
                tau2 = con["tau2_init"]
            while change > con["threshold"]:
                if verbose:
                    _vline_iter(it, tau2, dvar)
                it += 1
                old2 = tau2
                wi = 1 / (vi + tau2)
                if _negmarg(tau2, vi):
                    raise ValueError("Some marginal variances are negative.")
                if np.any(np.isinf(wi)):
                    raise ValueError("Division by zero when computing the inverse variance weights.")
                W = np.diag(wi)
                stXWX = _invcalc(X, W, k)
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    P = _rl.P_matrix(W, X, stXWX)
                else:
                    P = W - W @ X @ stXWX @ X.T @ W
                if m0 == "ML":
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        PP = _rl.mm(P, P)
                    else:
                        PP = P @ P
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        adj = (_rl.quadform(Ymc, PP) - _rl.rsum(wi)) / _rl.rsum(wi ** 2)
                    else:
                        adj = (float(Ymc @ PP @ Ymc) - np.sum(wi)) / np.sum(wi ** 2)
                if m0 == "REML":
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        PP = _rl.mm(P, P)
                    else:
                        PP = P @ P
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        adj = (_rl.quadform(Ymc, PP) - _rl.rtr(P)) / _rl.rtr(PP)
                    else:
                        adj = (float(Ymc @ PP @ Ymc) - _tr(P)) / _tr(PP)
                if m0 == "EB":
                    with np.errstate(divide="ignore", invalid="ignore"):    # R: x/0 is Inf or NaN (k equal to p), not an error
                        if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                            adj = (np.float64(_rl.quadform(Ymc, P)) * k / np.float64(k - p) - k) / _rl.rsum(wi)
                        else:
                            adj = (np.float64(Ymc @ P @ Ymc) * k / np.float64(k - p) - k) / np.sum(wi)
                adj = adj * con["stepadj"]
                if np.isnan(adj):
                    adj = 0.0
                # R halves 'adj' until tau2 + adj reaches tau2.min even when tau2 is fixed (the result is then discarded);
                # with k equal to p and rounding noise of the other sign, adj is -Inf and R's loop never ends, so it is skipped
                while not tau2_fix and tau2 + adj < con["tau2_min"]:
                    adj = adj / 2
                tau2 = tau2_arg if tau2_fix else tau2 + adj
                change = abs(old2 - tau2)
                if it > con["maxiter"]:
                    conv = False
                    break
            if not conv:
                if len(methods) == 1:
                    raise ValueError("Fisher scoring algorithm did not converge. See 'help(rma)' for possible remedies.")
                if verbose:
                    _mfwarn("Fisher scoring algorithm did not converge. See 'help(rma)' for possible remedies.")
            if conv and m0 in ("ML", "REML") and con["ll0check"] and allvipos and not tau2_fix:
                wi0 = 1 / vi
                W0 = np.diag(wi0)
                stXWX0 = _invcalc(X, W0, k)
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    b0 = _rl.wls_beta(stXWX0, X, W0, Ymc)
                else:
                    b0 = stXWX0 @ (X.T @ W0) @ Ymc
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    RSS0 = _rl.rsum(wi0 * (ymci - _rl.xb(X, b0)) ** 2)
                else:
                    RSS0 = float(np.sum(wi0 * (ymci - X @ b0) ** 2))
                if m0 == "ML":
                    ll0 = -0.5 * k * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi)) - 0.5 * RSS0
                else:
                    ll0 = (-0.5 * (k - p) * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi))
                           - 0.5 * np.linalg.slogdet(X.T @ W0 @ X)[1] - 0.5 * RSS0)
                wi1 = 1 / (vi + tau2)
                if _negmarg(tau2, vi):
                    raise ValueError("Some marginal variances are negative.")
                if np.any(np.isinf(wi1)):
                    raise ValueError("Division by zero when computing the inverse variance weights.")
                W1 = np.diag(wi1)
                stXWX1 = _invcalc(X, W1, k)
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    b1 = _rl.wls_beta(stXWX1, X, W1, Ymc)
                else:
                    b1 = stXWX1 @ (X.T @ W1) @ Ymc
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    RSS1 = _rl.rsum(wi1 * (ymci - _rl.xb(X, b1)) ** 2)
                else:
                    RSS1 = float(np.sum(wi1 * (ymci - X @ b1) ** 2))
                if m0 == "ML":
                    ll1 = -0.5 * k * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi + tau2)) - 0.5 * RSS1
                else:
                    ll1 = (-0.5 * (k - p) * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi + tau2))
                           - 0.5 * np.linalg.slogdet(X.T @ W1 @ X)[1] - 0.5 * RSS1)
                # R: 'if (ll0 - ll > con$tol && tau2 > con$threshold)'; NA && TRUE is NA, which stops R's 'if'
                # (vi = Inf gives ll0 = ll = -Inf and so NaN); NA && FALSE is FALSE
                lldiff = float(ll0) - float(ll1)
                if math.isnan(lldiff) and tau2 > con["threshold"]:
                    raise ValueError("missing value where TRUE/FALSE needed")
                if lldiff > con["tol"] and tau2 > con["threshold"]:
                    warnings.warn("Fisher scoring algorithm may have gotten stuck at a local maximum.\n"
                                  "Setting tau^2 = 0. Check the profile likelihood plot with profile().", MetaforWarning)
                    tau2 = 0.0
            if conv:
                wi = 1 / (vi + tau2)
                if _negmarg(tau2, vi):
                    raise ValueError("Some marginal variances are negative.")
                if np.any(np.isinf(wi)):
                    raise ValueError("Division by zero when computing the inverse variance weights.")
                W = np.diag(wi)
                stXWX = _invcalc(X, W, k)
                if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                    P = _rl.P_matrix(W, X, stXWX)
                else:
                    P = W - W @ X @ stXWX @ X.T @ W
        if conv:
            tau2 = _rmax(con["tau2_min"], float(tau2) if tau2 is not None else con["tau2_min"])
            if not np.isnan(tau2) and np.any(tau2 + vi < 0):
                raise ValueError("Some marginal variances are negative.")
            if verbose and m0 in ("ML", "REML", "EB"):
                _vline_iter(it, tau2, dvar)
                sys.stdout.write("Fisher scoring algorithm converged after %d iterations.\n" % it)
            t2 = _rmax(tau2, 0)
            kp = np.float64(k - p)   # R arithmetic: 0 residual df gives Inf/NaN (e.g. k = p with tau2 fixed)
            with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
                if m0 == "HS":
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        se_tau2 = np.sqrt(1 / np.float64(_rl.rsum(wi)) ** 2 * (2 * (k - p) + 4 * t2 * _rl.rtr(P) + 2 * t2 ** 2 * _rl.rsum(P * P)))
                    else:
                        se_tau2 = np.sqrt(1 / np.float64(np.sum(wi)) ** 2 * (2 * (k - p) + 4 * t2 * _tr(P) + 2 * t2 ** 2 * np.sum(P * P)))
                if m0 == "HSk":
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        se_tau2 = k / kp * np.sqrt(1 / np.float64(_rl.rsum(wi)) ** 2 * (2 * (k - p) + 4 * t2 * _rl.rtr(P) + 2 * t2 ** 2 * _rl.rsum(P * P)))
                    else:
                        se_tau2 = k / kp * np.sqrt(1 / np.float64(np.sum(wi)) ** 2 * (2 * (k - p) + 4 * t2 * _tr(P) + 2 * t2 ** 2 * np.sum(P * P)))
                if m0 in ("HE", "CO", "VC"):
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        se_tau2 = np.sqrt(1 / kp ** 2 * (2 * _rl.rsum(PV * PV.T) + 4 * t2 * trPV + 2 * t2 ** 2 * (k - p)))
                    else:
                        se_tau2 = np.sqrt(1 / kp ** 2 * (2 * np.sum(PV * PV.T) + 4 * t2 * trPV + 2 * t2 ** 2 * (k - p)))
                if m0 == "DL":
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        se_tau2 = np.sqrt(1 / np.float64(trP) ** 2 * (2 * (k - p) + 4 * t2 * trP + 2 * t2 ** 2 * _rl.rsum(P * P)))
                    else:
                        se_tau2 = np.sqrt(1 / np.float64(trP) ** 2 * (2 * (k - p) + 4 * t2 * trP + 2 * t2 ** 2 * np.sum(P * P)))
                if m0 in ("GENQ", "GENQM"):
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        se_tau2 = np.sqrt(1 / np.float64(trP) ** 2 * (2 * _rl.rsum(PV * PV.T) + 4 * t2 * _rl.rsum(PV * P) + 2 * t2 ** 2 * _rl.rsum(P * P)))
                    else:
                        se_tau2 = np.sqrt(1 / np.float64(trP) ** 2 * (2 * np.sum(PV * PV.T) + 4 * t2 * np.sum(PV * P) + 2 * t2 ** 2 * np.sum(P * P)))
                if m0 == "SJ":
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        se_tau2 = np.sqrt(tau2_0 ** 2 / kp ** 2 * (2 * _rl.rsum(PV * PV.T) + 4 * t2 * _rl.rsum(PV * P) + 2 * t2 ** 2 * _rl.rsum(P * P)))
                    else:
                        se_tau2 = np.sqrt(tau2_0 ** 2 / kp ** 2 * (2 * np.sum(PV * PV.T) + 4 * t2 * np.sum(PV * P) + 2 * t2 ** 2 * np.sum(P * P)))
                if m0 == "ML":
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        se_tau2 = np.sqrt(2 / np.float64(_rl.rsum(wi ** 2)))
                    else:
                        se_tau2 = np.sqrt(2 / np.float64(np.sum(wi ** 2)))
                if m0 == "REML":
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        se_tau2 = np.sqrt(2 / np.float64(_rl.rsum(P * P)))
                    else:
                        se_tau2 = np.sqrt(2 / np.float64(np.sum(P * P)))
                if m0 in ("EB", "PM", "MP", "PMM", "DLIT", "SJIT"):
                    wi = 1 / (vi + tau2)
                    if _R_ORDER[0]:  # R's LINPACK .invcalc and BLAS call order (scoped: influence diagnostics only)
                        se_tau2 = np.sqrt(2 * k ** 2 / kp / np.float64(_rl.rsum(wi)) ** 2)
                    else:
                        se_tau2 = np.sqrt(2 * k ** 2 / kp / np.float64(np.sum(wi)) ** 2)
            return tau2, se_tau2, m0
        else:
            methods = methods[1:]
    return tau2, se_tau2, methods[0]


# ---------------------------------------------------------------------------
# pseudo R^2
# ---------------------------------------------------------------------------

def _wls_adj_r2(y, X, w):
    """summary(lm(y ~ X, weights=w))$adj.r.squared where X already holds an intercept column."""
    n = len(y)
    sw = np.sqrt(w)
    beta, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    rss = float(np.sum(w * (y - X @ beta) ** 2))
    ybar = float(np.sum(w * y) / np.sum(w))
    tss = float(np.sum(w * (y - ybar) ** 2))
    rank = _rank(X)
    if rank == 1:   # R's summary.lm(): an intercept-only fit (also any fit with one study) has adj.r.squared 0
        return 0.0
    r2 = 1 - rss / tss
    if n == rank:   # R: 0/0 (NaN), and max(0, NaN) is NaN
        return np.nan
    return 1 - (1 - r2) * (n - 1) / (n - rank)


def _pseudo_r2(meth, r2def, yi, vi, X, beta, tau2, weights, weighted, test, con, wi, k, ll_ML, ll_REML, dev_ML,
               dev_REML, methods):
    if meth in _FE:
        if np.var(yi, ddof=1) == 0:
            return 0.0
        if weighted:
            w = wi if weights is None else weights
            _r = 100 * _wls_adj_r2(yi, X, w)
        else:
            _r = 100 * _wls_adj_r2(yi, X, np.ones(k))
        return np.nan if np.isnan(_r) else max(0.0, _r)
    if r2def in ("1", "1v", "3", "3v", "5", "6", "7", "8"):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                res0 = rma_uni(yi, vi, weights=weights, method=methods, weighted=weighted, test=test,
                               control=con, skipr2=True, verbose=bool(con["verbose"]))
        except Exception:
            return np.nan
        tau2_RE = res0.tau2
        if tau2_RE == 0 and r2def in ("1", "3"):
            R2 = 0.0
        else:
            ll0 = res0.fit_stats["REML" if res0.method == "REML" else "ML"]["ll"]
            if res0.method == "ML":
                ll0 = res0.fit_stats["ML"]["ll"]
            ll1 = ll_ML if meth == "ML" else ll_REML
            lls = ((dev_ML if meth == "ML" else dev_REML) + 2 * ll1) / 2
            vx = np.var(X @ beta, ddof=1)
            if r2def == "1":
                R2 = (tau2_RE - tau2) / tau2_RE
            elif r2def == "1v":
                R2 = (tau2_RE - tau2) / (tau2_RE + 1 / np.mean(1 / vi))
            elif r2def == "3":
                R2 = vx / tau2_RE
            elif r2def == "3v":
                R2 = vx / (tau2_RE + 1 / np.mean(1 / vi))
            elif r2def == "5":
                R2 = 1 - ll1 / ll0
            elif r2def == "6":
                R2 = 1 - (math.exp(ll0) / math.exp(ll1)) ** (2 / k)
            elif r2def == "7":
                R2 = (1 - (math.exp(ll0) / math.exp(ll1)) ** (2 / k)) / (1 - math.exp(ll0) ** (2 / k))
            else:
                R2 = (ll1 - ll0) / (lls - ll0)
        return max(0.0, 100 * R2)
    fit = X @ beta
    vx = np.var(fit, ddof=1)
    if r2def == "2":
        R2 = vx / (vx + tau2)
    elif r2def == "2v":
        R2 = vx / (vx + tau2 + 1 / np.mean(1 / vi))
    elif r2def == "4":
        R2 = np.corrcoef(yi, fit)[0, 1] ** 2
    elif r2def == "4w":
        w = 1 / (vi + tau2) if weights is None else weights
        w = w / w.sum()
        my, mf = np.sum(w * yi), np.sum(w * fit)
        cov = np.sum(w * (yi - my) * (fit - mf))
        R2 = cov ** 2 / (np.sum(w * (yi - my) ** 2) * np.sum(w * (fit - mf) ** 2))
    else:
        raise ValueError("Unknown 'r2def'.")
    return max(0.0, 100 * R2)


# ---------------------------------------------------------------------------
# location-scale models (R: block "parameter estimation for location-scale models")
# ---------------------------------------------------------------------------

def _constr_optim(theta, f, ui, control=None, mu=1e-04, outer_iterations=100, outer_eps=1e-05):
    """R: constrOptim(theta, f, grad=NULL, ui=ui, ci=0, control=control), the adaptive logarithmic barrier around
    optim(method="Nelder-Mead"), for the linear constraints ui %*% theta >= 0.  Returns dict(par, value,
    convergence, outer_iterations) with R's convergence codes (7: barrier iterations exhausted, 11: the objective
    increased at an outer iteration, otherwise the code of the last optim() call)."""
    from ._selmodel import _sel_optim_nm

    ctl = {str(k_).replace("_", "."): v_ for k_, v_ in dict(control or {}).items()}
    if "fnscale" in ctl or "parscale" in ctl:
        raise NotImplementedInPort("optim control arguments 'fnscale' and 'parscale' are not implemented for constrOptim.")
    # the Nelder-Mead settings are used; R's optim() only warns about names it does not know and ignores them
    ctl = {k_: v_ for k_, v_ in ctl.items() if k_ in ("maxit", "reltol", "abstol", "alpha", "beta", "gamma")}
    theta = np.asarray(theta, dtype=float)

    def barrier(th, th_old):
        ui_th = ui @ th
        if np.any(ui_th < 0):
            return np.nan
        gi_old = ui @ th_old
        with np.errstate(divide="ignore", invalid="ignore"):
            terms = gi_old * np.log(ui_th) - ui_th
        bar = 0.0
        for t_ in terms:  # R: sum(), accumulated in order
            bar += t_
        if not math.isfinite(bar):
            bar = -math.inf
        return f(th) - mu * bar

    if np.any(ui @ theta <= 0):
        raise ValueError("initial value is not in the interior of the feasible region")
    obj = f(theta)
    r = barrier(theta, theta)
    a = None
    i = 0
    for i in range(1, outer_iterations + 1):
        obj_old, r_old, theta_old = obj, r, theta
        a = _sel_optim_nm(lambda th: barrier(th, theta_old), theta_old, **ctl)
        r = a["value"]
        if math.isfinite(r) and math.isfinite(r_old) and abs(r - r_old) < (0.001 + abs(r)) * outer_eps:
            break
        theta = a["par"]
        obj = f(theta)
        if obj > obj_old:
            break
    conv = a["convergence"]
    if i == outer_iterations:
        conv = 7
    if obj > obj_old:
        conv = 11
    return dict(par=a["par"], value=f(a["par"]), convergence=conv, outer_iterations=i)


def _fit_ls(yi, vi, X, Z, znames, reml, con, link, test, level, att, ddd, optbeta=False, randhet=False):
    k, p = X.shape
    alpha_in = ddd.get("alpha")
    Zorig = Z
    coef_na_Z = _lm_coef_na(Z)
    znames = list(znames)
    if coef_na_Z.any():
        warnings.warn("Redundant predictors dropped from the scale model.", MetaforWarning)
        Z = Z[:, ~coef_na_Z]
        znames = [n for n, c in zip(znames, coef_na_Z) if not c]
    is_int = np.array([_is_intercept(Z[:, j]) for j in range(Z.shape[1])])
    if is_int.any():
        Z_int_incl = True
        keep = np.where(~is_int)[0]
        Z = np.column_stack([np.ones(k), Z[:, keep]])
        znames = ["intrcpt"] + [znames[j] for j in keep]
    else:
        Z_int_incl = False
    q = Z.shape[1]
    znames = _make_unique(znames)
    if not _chkpd(Z.T @ Z, tol=con["evtol"]):
        raise ValueError("Model matrix for scale part of the model not of full rank. Cannot fit model.")
    Z_int_only = bool(q == 1 and _is_intercept(Z[:, 0]))

    # R: checks on the 'alpha' argument (NA = estimate, number = fixed)
    if alpha_in is None or np.all(np.isnan(np.atleast_1d(np.asarray(alpha_in, dtype=float)))):
        alpha_arg = np.full(q, np.nan)
    else:
        alpha_arg = np.atleast_1d(np.asarray(alpha_in, dtype=float))
        if np.any(np.isinf(alpha_arg)):
            raise ValueError("Infinite values in 'alpha' argument not allowed.")
        if len(alpha_arg) == 1:
            alpha_arg = np.repeat(alpha_arg, q)
        if len(alpha_arg) != q:
            raise ValueError("Length of the 'alpha' argument (%d) does not match the actual number of parameters (%d)." % (len(alpha_arg), q))
    free = np.isnan(alpha_arg)

    # R: checks on the 'beta' argument (only with optbeta=TRUE; NA = estimate, number = fixed)
    beta_arg = np.full(p, np.nan)
    if optbeta:
        beta_in = ddd.get("beta")
        if beta_in is not None and not np.all(np.isnan(np.atleast_1d(np.asarray(beta_in, dtype=float)))):
            beta_arg = np.atleast_1d(np.asarray(beta_in, dtype=float))
            if len(beta_arg) == 1:
                beta_arg = np.repeat(beta_arg, p)
            if len(beta_arg) != p:
                raise ValueError("Length of the 'beta' argument (%d) does not match the actual number of parameters (%d)." % (len(beta_arg), p))
    beta_free = np.isnan(beta_arg)

    # R: checks on the 'omega2' argument (only with randhet=TRUE; NA = estimate)
    omega2_arg = np.nan
    if ddd.get("omega2") is not None and not np.all(np.isnan(np.atleast_1d(np.asarray(ddd["omega2"], dtype=float)))):
        if np.size(ddd["omega2"]) != 1:
            raise ValueError("Length of the 'omega2' argument must be 1.")
        omega2_arg = float(np.ravel(ddd["omega2"])[0])
    omega2_free = math.isnan(omega2_arg)

    mZ = None
    Zsave = Z
    if (not Z_int_only) and Z_int_incl and con["scaleZ"] and free[0] and np.all(np.isinf(np.atleast_1d(con["alpha_min"]))) \
            and np.all(np.isinf(np.atleast_1d(con["alpha_max"]))) and not optbeta:
        is_d = np.array([_is_dummy(Z[:, j]) for j in range(q)])
        if _LS_R[0]:
            meanZ, sdZ, Zs_cols = _ls_scale_cols_r(Z[:, 1:], is_d[1:])
        else:
            meanZ = Z[:, 1:].mean(axis=0)
            sdZ = Z[:, 1:].std(axis=0, ddof=1)
        mZ = np.zeros((q, q))
        mZ[0, 0] = 1
        mZ[0, 1:] = -1 * np.where(is_d[1:], 0.0, meanZ / sdZ)
        for j in range(1, q):
            mZ[j, j] = 1.0 if is_d[j] else 1 / sdZ[j - 1]
        Zs = Z.copy()
        if _LS_R[0]:
            Zs[:, 1:] = Zs_cols
        else:
            for j in range(1, q):
                if not is_d[j]:
                    Zs[:, j] = (Z[:, j] - meanZ[j - 1]) / sdZ[j - 1]
        Z = Zs
        if not free.all():
            alpha_arg = np.diag(np.linalg.inv(mZ)) * alpha_arg

    # starting values
    _vmsg(con["verbose"], "Extracting/computing the initial values ...")
    fit = None
    if len(yi) == 1 and Z_int_only:   # R: k = 1 with an intercept-only scale model skips the starting values
        con["alpha_init"] = -10000.0 if link == "log" else 1e-05
    if con["alpha_init"] is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = rma_uni(yi, vi, mods=_cols_dict(X), intercept=False, method="HE", skipr2=True)
            if _LS_R[0]:
                resid, sei = _rstandard_marginal_r(fit)
            else:
                from .uni_methods import rstandard
                tmp = rstandard(fit)
                resid, sei = tmp["resid"], tmp["se"]
            if link == "log":
                _lg = np.array([_rlog(v_) for v_ in resid ** 2]) if _LS_R[0] else np.log(resid ** 2)
                fit0 = rma_uni(_lg, 4 / resid ** 2 * sei ** 2, mods=_cols_dict(Z), intercept=False, method="FE")
            else:
                fit0 = rma_uni(resid ** 2, sei ** 2, mods=_cols_dict(Z), intercept=False, method="FE")
        alpha_init = fit0.beta.copy()
        if link == "identity":
            if np.any(Z @ alpha_init < 0):
                is_int_now = np.array([_is_intercept(Z[:, j]) for j in range(q)])
                alpha_init = np.where(is_int_now, fit.tau2 + 0.01, 0.0)
            if np.any(Z @ alpha_init < 0):
                raise ValueError("Unable to find suitable starting values for the scale parameters.")
    else:
        alpha_init = np.atleast_1d(np.asarray(con["alpha_init"], dtype=float))
        if mZ is not None:
            if len(alpha_init) != mZ.shape[0]:   # R: solve(mZ, alpha.init) is non-conformable before the length check
                raise ValueError("non-conformable arguments")
            alpha_init = np.linalg.solve(mZ, alpha_init)
        if link == "identity" and len(alpha_init) == q and np.any(Z @ alpha_init < 0):
            raise ValueError("Starting values for the scale parameters lead to one or more negative tau^2 values.")
        if optbeta:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = rma_uni(yi, vi, mods=_cols_dict(X), intercept=False, method="HE", skipr2=True)
    if len(alpha_init) != q:
        raise ValueError("Length of the 'alpha.init' argument (%d) does not match the actual number of parameters (%d)." % (len(alpha_init), q))
    if np.any(np.isnan(alpha_init)):
        raise ValueError("No missing values allowed in 'alpha.init'.")
    beta_init = np.zeros(0)
    if optbeta:
        if con["beta_init"] is None:
            beta_init = np.asarray(fit.beta, dtype=float).copy()
        else:
            beta_init = np.atleast_1d(np.asarray(con["beta_init"], dtype=float))
            if len(beta_init) != p:
                raise ValueError("Length of the 'beta.init' argument (%d) does not match the actual number of parameters (%d)." % (len(beta_init), p))
            if np.any(np.isnan(beta_init)):
                raise ValueError("No missing values allowed in 'beta.init'.")

    if con.get("omega2_init") is None:
        omega2_init = math.log(0.1)
    else:
        if np.size(con["omega2_init"]) != 1:
            raise ValueError("Argument 'omega2.init' should specify a single value.")
        o_init = float(np.ravel(con["omega2_init"])[0])
        if math.isnan(o_init):
            raise ValueError("No missing value allowed in 'omega2.init'.")
        if o_init <= 0:
            raise ValueError("Value of 'omega2.init' must be > 0.")
        omega2_init = math.log(o_init)

    # R: alpha.min / alpha.max (expanded to q; both bounds or neither); a bounded coefficient is optimised on the
    # logit scale, alpha = lb + (ub - lb) / (1 + exp(-x)) (R: .mapfun.alpha / .mapinvfun.alpha)
    a_min = _expand1(np.atleast_1d(np.asarray(con["alpha_min"], dtype=float)), q)
    a_max = _expand1(np.atleast_1d(np.asarray(con["alpha_max"], dtype=float)), q)
    if len(a_min) != q:
        raise ValueError("Length of the 'alpha.min' argument (%d) does not match the actual number of parameters (%d)." % (len(a_min), q))
    if len(a_max) != q:
        raise ValueError("Length of the 'alpha.max' argument (%d) does not match the actual number of parameters (%d)." % (len(a_max), q))
    if np.any(np.isinf(a_min) != np.isinf(a_max)):
        raise ValueError("Constraints on the scale coefficients must be placed on both the lower and upper bound.")
    if link == "identity" and (np.any(a_min != -np.inf) or np.any(a_max != np.inf)):
        raise ValueError("Cannot use constraints on scale coefficients when using an identity link.")
    bnd = np.isfinite(a_min) & np.isfinite(a_max)
    alpha_init = np.minimum(np.maximum(alpha_init, a_min), a_max)
    with np.errstate(divide="ignore"):
        x_init = np.where(bnd, np.log((alpha_init - a_min) / np.where(bnd, a_max - alpha_init, 1.0)), alpha_init)
    fb = bnd[free]
    lo_f, hi_f = a_min[free], a_max[free]

    def _map(x):
        with np.errstate(over="ignore"):
            return np.where(fb, lo_f + (hi_f - lo_f) / (1 + np.exp(-x)), x)

    def _full(a):
        v = alpha_arg.copy()
        v[free] = a
        return v

    def fun(a):
        return _ll_ls(_full(a), yi, vi, X, Z, reml, con["REMLf"], link, con["tau2_min"], con["tau2_max"])

    def jac(a):
        return _ll_ls_grad(_full(a), yi, vi, X, Z, reml, link)[free]

    def _map_all(x):
        with np.errstate(over="ignore", invalid="ignore"):
            return np.where(bnd, a_min + (a_max - a_min) / (1 + np.exp(-x)), x)

    npb = p if optbeta else 0  # R: par = c(beta, alpha) with optbeta=TRUE, c(alpha) otherwise

    def fun_full(par, transf, omega2_transf=True, omega2_fixed=None):
        """R: .ll.rma.ls(par, ..., alpha.arg=alpha, beta.arg=beta, omega2.arg=omega2, alpha.transf=transf,
        omega2.transf=omega2_transf, optbeta=optbeta, randhet=randhet); par = c(beta, alpha, omega2)."""
        par = np.asarray(par, dtype=float)
        if randhet:
            om = par[-1]
            if omega2_transf:
                om = math.exp(om) if om < 709.782712893384 else math.inf
            ofix = omega2_arg if omega2_fixed is None else omega2_fixed
            if not math.isnan(ofix):
                om = ofix
            par = par[:-1]
        a = _map_all(par[npb:]) if transf else par[npb:]
        a = np.where(free, a, alpha_arg)
        b = np.where(beta_free, par[:npb], beta_arg) if optbeta else None
        if randhet:
            return _ll_ls_randhet(b, a, om, yi, vi, X, Z, con["tau2_min"], con["tau2_max"])
        return _ll_ls(a, yi, vi, X, Z, reml, con["REMLf"], link, con["tau2_min"], con["tau2_max"], beta=b)

    _vmsg(con["verbose"], "Estimating the scale parameters ...\n")
    beta_s = None
    optvalue = omega2 = np.nan
    r_optim = link == "log" and con["optimizer"] == "optim" and con["optmethod"] in ("BFGS", "Nelder-Mead")
    r_nlm = link == "log" and con["optimizer"] == "nlm"
    r_uobyqa = link == "log" and con["optimizer"] == "uobyqa" and not optbeta and not randhet

    def _run_nlm(f, p0):
        """R: nlm(p=c(beta.init, alpha.init[, omega2.init]), .ll.rma.ls, ..., <name=value of optcontrol>) inside try(suppressWarnings());
        .chkconv() has no convergence check for nlm (any code gives a fit) and sets par <- estimate, value <- minimum.  The routine
        is the translation of R's nlm (_nlm.py).  A control name nlm() does not have goes on to .ll.rma.ls() in R: its try-error."""
        from . import _nlm
        from ._mv_optim import _nlm_args
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                res_ = _nlm.nlm(f, p0, **_nlm_args(con.get("optcontrol")))
        except (ValueError, RuntimeError, ArithmeticError, np.linalg.LinAlgError):
            raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(rma) for more "
                             "details on the optimization routines.") from None
        return dict(par=np.asarray(res_["estimate"], dtype=float), objective=float(res_["minimum"]), convergence=res_["code"],
                    iterations=res_["iterations"])

    if optbeta or link == "identity" or r_optim:
        start = np.concatenate([beta_init, x_init, [omega2_init] if randhet else []])
        if r_nlm:
            opt = _run_nlm(lambda x: fun_full(x, True), start)
        elif r_optim:
            # R: optim(par=c(beta.init, alpha.init), .ll.rma.ls, method=optmethod, control=optcontrol) and .chkconv();
            # the routines are the translations of vmmin() and nmmin() with optim()'s finite-difference gradient
            from ._selmodel import _sel_optim_bfgs, _sel_optim_nm

            ctl = {str(k_).replace("_", "."): v_ for k_, v_ in dict(con.get("optcontrol") or {}).items()}
            if "fnscale" in ctl or "parscale" in ctl:
                raise NotImplementedInPort("optim control arguments 'fnscale' and 'parscale' are not implemented.")
            keys = ("maxit", "reltol", "abstol") + (("ndeps",) if con["optmethod"] == "BFGS" else ())
            okw = {k_: (int(v_) if k_ == "maxit" else float(np.ravel(v_)[0])) for k_, v_ in ctl.items() if k_ in keys}
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    opt = (_sel_optim_bfgs if con["optmethod"] == "BFGS" else _sel_optim_nm)(
                        lambda x: fun_full(x, True), start, **okw)
            except (ValueError, RuntimeError, ArithmeticError, np.linalg.LinAlgError):
                raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(rma) for more "
                                 "details on the optimization routines.") from None
            if opt["convergence"] != 0:
                raise ValueError("Optimizer (optim) did not achieve convergence (convergence = %d)." % opt["convergence"])
            opt["objective"] = opt["value"]
        elif link == "log":  # R: nlminb(start=c(beta.init, alpha.init), .ll.rma.ls, ...) and .chkconv()
            opt = nlminb(start, lambda x: fun_full(x, True), control=con.get("optcontrol"), fun="rma")
        else:  # R: constrOptim(theta=c(beta.init, alpha.init), f=.ll.rma.ls, grad=NULL, ui=cbind(X0,Z), ci=rep(0,k))
            ui = np.column_stack([np.zeros((k, npb)), Z])
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    opt = _constr_optim(start, lambda x: fun_full(x, True), ui, control=con.get("optcontrol"))
            except (ValueError, RuntimeError, ArithmeticError, np.linalg.LinAlgError):
                raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(rma) for more "
                                 "details on the optimization routines.") from None
            if opt["convergence"] != 0:
                raise ValueError("Optimizer (constrOptim) did not achieve convergence (convergence = %d)." % opt["convergence"])
        par = np.asarray(opt["par"], dtype=float)
        optvalue = float(opt["objective"]) if link == "log" else float(opt["value"])
        if randhet:
            if omega2_free:
                lnomega2 = float(par[-1])
            elif omega2_arg > 0:
                lnomega2 = math.log(omega2_arg)
            else:   # R: log(omega2.arg) gives -Inf for 0 and NaN with "NaNs produced" for a negative value
                lnomega2 = -math.inf if omega2_arg == 0 else math.nan
                if omega2_arg < 0:
                    warnings.warn("NaNs produced", MetaforWarning)
            omega2 = math.exp(lnomega2) if omega2_free else omega2_arg
            par = par[:-1]
        a_free = _map_all(par[npb:])[free]
        if optbeta:
            beta_s = np.where(beta_free, par[:npb], beta_arg)
    elif free.any() and link == "log" and con["optimizer"] == "nlminb":
        # R: nlminb(start=alpha.init, .ll.rma.ls, ..., control=optcontrol) followed by .chkconv().  As in R, the
        # optimizer works on all q coefficients (a fixed one stays in the vector and the objective ignores it) and on
        # the transformed scale for bounded ones; no gradient is supplied (nlminb takes finite differences).
        def fun_r(x):
            return fun(_map_all(x)[free])

        opt = nlminb(x_init, fun_r, control=con.get("optcontrol"), fun="rma")
        a_free = _map_all(opt["par"])[free]
    elif free.any() and r_nlm:
        # R: nlm(p=alpha.init, .ll.rma.ls, ...) on all q coefficients, like nlminb() above
        opt = _run_nlm(lambda x: fun(_map_all(np.asarray(x, dtype=float))[free]), x_init)
        a_free = _map_all(opt["par"])[free]
    elif free.any() and r_uobyqa and len(x_init) >= 2:
        # R: minqa::uobyqa(par=alpha.init, .ll.rma.ls, ..., control=optcontrol) inside try(suppressWarnings()) on all q
        # coefficients, then .chkconv(): ierr must be 0.  The routine is the translation of minqa's UOBYQA (_uobyqa.py);
        # control names minqa does not have are ignored (its warning is suppressed), 'iprint' only prints.
        from . import _uobyqa
        octl = {str(k_).replace(".", "_"): v_ for k_, v_ in dict(con.get("optcontrol") or {}).items()}
        ukw = {k_: (int(octl[k_]) if k_ == "maxfun" else float(octl[k_])) for k_ in ("rhobeg", "rhoend", "maxfun")
               if octl.get(k_) is not None}
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                opt = _uobyqa.minqa_uobyqa(lambda x: fun(_map_all(np.asarray(x, dtype=float))[free]), x_init, **ukw)
        except (ValueError, RuntimeError, ArithmeticError, np.linalg.LinAlgError):
            raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(rma) for more "
                             "details on the optimization routines.") from None
        if opt["ierr"] != 0:
            raise ValueError("Optimizer (minqa::uobyqa) did not achieve convergence (ierr = %d)." % opt["ierr"])
        a_free = _map_all(opt["par"])[free]
    elif free.any():
        if fb.any():
            def fun_t(x):
                return fun(_map(x))

            def jac_t(x):
                with np.errstate(over="ignore"):
                    s_ = 1 / (1 + np.exp(-x))
                return jac(_map(x)) * np.where(fb, (hi_f - lo_f) * s_ * (1 - s_), 1.0)

            x_free, _ = minimize_newton(fun_t, x_init[free], jac_t)
            a_free = _map(x_free)
        else:
            a_free, _ = minimize_newton(fun, alpha_init[free], jac)
    else:
        a_free = np.array([])
    alpha_s = _full(a_free)

    # Hessian in the (possibly rescaled) alpha parametrisation.  R: numDeriv::hessian(func=.ll.rma.ls, x=hesspars,
    # method.args=con$hessianCtrl, ...) with hesspars = c(alpha): all q coefficients (a fixed one stays in the vector
    # and the likelihood ignores it), r = 8 unless hessianCtrl sets it, and then H[hest, hest]
    H = None
    H_all = None
    hc = con.get("hessianCtrl")  # R: r = 8 for numDeriv, h = .Machine$double.eps^(1/4) for pracma, unless given
    if not ddd.get("skiphes"):
        numderiv.match_hesspack(con["hesspack"], allow_calculus=True)
    hest = np.concatenate([beta_free[:npb], free])  # R: c(is.na(beta.hes), is.na(alpha.hes))
    omega2_hes = omega2_arg
    if randhet:  # R: omega2 is held fixed in the Hessian when it is (almost) zero: omega2 < con$omega2tol
        if con.get("hes_omega2_fix") or omega2 < con.get("omega2tol", 1e-05):
            omega2_hes = omega2
        hest = np.concatenate([hest, [math.isnan(omega2_hes)]])
    npo = 1 if randhet else 0
    if not ddd.get("skiphes") and hest.any():
        _vmsg(con["verbose"], "\nComputing the Hessian ...")
        if randhet and con.get("htransf"):
            raise NotImplementedInPort("control htransf=TRUE is not implemented.")
        if optbeta:
            H = numderiv.hessian_by_pack(lambda x: fun_full(x, False, False, omega2_hes),
                                         np.concatenate([beta_s, alpha_s, [omega2] if randhet else []]),
                                         con["hesspack"], hc, allow_calculus=True)[np.ix_(hest, hest)]
        else:
            H_all = numderiv.hessian_by_pack(lambda a: fun(a[free]), alpha_s, con["hesspack"], hc, allow_calculus=True)
            H = H_all[np.ix_(free, free)]
    vcovmat = np.full((npb + q + npo, npb + q + npo), np.nan)
    if H is not None:
        try:
            if _LS_R[0]:   # R: chol2inv(chol(H[hest, hest])) through R's own LAPACK (DPOTRF, DPOTRI)
                from . import _mvlinalg as _mvl
                try:
                    iH = _mvl.chol2inv(_mvl.chol(H))
                except _mvl.RLinAlgError:
                    raise np.linalg.LinAlgError from None
            else:
                L = np.linalg.cholesky(H)
                Li = np.linalg.inv(L)
                iH = Li.T @ Li
            if np.any(np.isnan(iH)) or np.any(np.isinf(iH)):
                raise np.linalg.LinAlgError
            vcovmat[np.ix_(hest, hest)] = iH
        except np.linalg.LinAlgError:
            warnings.warn("Error when trying to invert the Hessian.", MetaforWarning)
    vcov_full = vcovmat
    vb_opt = vcovmat[:npb, :npb]
    se_omega2 = ci_lb_omega2 = ci_ub_omega2 = np.nan
    if randhet:
        vo = vcovmat[-1, -1]
        vo = vo if math.isnan(vo) else max(0.0, vo)  # R: max(0, vo), NA when the variance is not available
        se_omega2 = math.sqrt(vo) if not math.isnan(vo) else np.nan
        crit_o = stats.norm.isf(level / 2)
        ci_lb_omega2 = omega2 - crit_o * se_omega2
        ci_ub_omega2 = omega2 + crit_o * se_omega2
        ci_lb_omega2 = ci_lb_omega2 if math.isnan(ci_lb_omega2) else max(0.0, ci_lb_omega2)
    vcovmat = vcovmat[npb:npb + q, npb:npb + q].copy()
    _beps = 10 * _EPS ** 0.25
    if np.any(alpha_s <= a_min + _beps) or np.any(alpha_s >= a_max - _beps):
        _mfwarn("One or more 'alpha' estimates are (almost) equal to their lower or upper bound.\n"
                "Treat results with caution (or consider adjusting 'alpha.min' and/or 'alpha.max').")
    va = vcovmat
    alpha = alpha_s
    if mZ is not None:
        alpha = _rl.mm(mZ, alpha_s.reshape(-1, 1))[:, 0] if _LS_R[0] else mZ @ alpha_s
        va[~free, :] = 0.0   # R: va[!hest,] <- 0 and va[,!hest] <- 0 before scaling back (NA again just below), so
        va[:, ~free] = 0.0   # a fixed coefficient does not turn the variances of the estimated ones into NA
        va = _rl.mm(_rl.mm(mZ, va), mZ.T) if _LS_R[0] else mZ @ va @ mZ.T
        Z = Zsave
    va[~free, :] = np.nan
    va[:, ~free] = np.nan
    att_ = _set_btt(att, q, Z_int_incl, znames)
    m_alpha = len(att_)
    asel = [a_ - 1 for a_ in att_]
    if test in ("knha", "adhoc", "t"):
        ddf_alpha = k - q
    else:
        ddf_alpha = np.nan
    QS = _chol_quad(va[np.ix_(asel, asel)], alpha[asel])
    se_alpha = np.sqrt(np.diag(va))
    zval_alpha = alpha / se_alpha
    if test in ("knha", "adhoc", "t"):
        QS = QS / m_alpha
        QSdf = (m_alpha, ddf_alpha)
        QSp = stats.f.sf(QS, QSdf[0], QSdf[1]) if QSdf[1] > 0 else np.nan
        pval_alpha = 2 * stats.t.sf(np.abs(zval_alpha), ddf_alpha) if ddf_alpha > 0 else np.full(q, np.nan)
        crit_alpha = _qt_exact(level / 2, ddf_alpha, lower_tail=False) if ddf_alpha > 0 else np.nan
    else:
        QSdf = (m_alpha, ddf_alpha)
        QSp = stats.chi2.sf(QS, QSdf[0])
        pval_alpha = 2 * stats.norm.sf(np.abs(zval_alpha))
        crit_alpha = stats.norm.isf(level / 2)
    tau2 = _ls_tau2(alpha, Z, link)
    return dict(alpha=alpha, va=va, se_alpha=se_alpha, zval_alpha=zval_alpha, pval_alpha=pval_alpha,
                ci_lb_alpha=alpha - crit_alpha * se_alpha, ci_ub_alpha=alpha + crit_alpha * se_alpha,
                q=q, free=free, att=att_, m_alpha=m_alpha, ddf_alpha=ddf_alpha, QS=QS, QSdf=QSdf, QSp=QSp,
                Z=Z, Z_int_incl=Z_int_incl, Z_int_only=Z_int_only, znames=znames, H=(H_all if (_LS_R[0] and H_all is not None) else H), tau2=tau2,
                coef_na_Z=coef_na_Z, beta=beta_s, vb=vb_opt, vcovmat=vcov_full, beta_free=beta_free,
                optvalue=optvalue, omega2=omega2, omega2_free=omega2_free, se_omega2=se_omega2,
                ci_lb_omega2=ci_lb_omega2, ci_ub_omega2=ci_ub_omega2)


def _cols_dict(M):
    return {"c%d" % j: M[:, j] for j in range(M.shape[1])}
