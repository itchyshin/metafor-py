# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation group "deltamethod and se generics", translated from metafor 5.3-4 (pinned commit 0031b3e):
# deltamethod.r (deltamethod, coef.deltamethod, vcov.deltamethod), print.deltamethod.r, and se.r
# (se, se.default, se.rma).  Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under
# GPL-2.0-or-later.
"""Delta method for (functions of) model coefficients, and standard-error extractors.

Conventions of this version:

* ``fun`` with ONE parameter receives the coefficient vector (a float array); ``fun`` with p parameters
  receives the coefficients as keyword arguments named after its parameters (R: ``do.call(fun, as.list(coef))``).
  It may return a number, a 1-D sequence/array, or a dict (a named vector; its keys become the row names).
* R's ``calculus::derivative`` / ``calculus::hessian`` (finite differences, accuracy 4) are replaced by the
  same computation: calculus 1.1.0's D.num with its step sizes, weights, stencil order and R's fused multiply-add
  sums (``_fd_partial``; checked against R's own deltamethod() in test_pyfix14.py and test_pyfix15.py).
  The variance formulas for order 1, 2 and 3 follow deltamethod.r line by line.
* A ``DeltaMethod`` object holds ``tab`` (dict of columns plus ``rownames``), ``vcov``, ``level``, ``digits``
  and ``test``; ``str()`` gives R's print() output.
"""
import inspect
import math
import platform
import sys
import warnings
from ._warn import MetaforWarning

import numpy as np
from scipy import stats

from ._fma import fma as _fma
from ._print import _LEGEND, fmtp, fmtx, get_digits, symnum, table_text, vector_lines
from .rma_uni import RmaLs, RmaUni, _level
from .uni_methods import NamedVec, _Dimnamed, _with_dimnames
from .print_rma import df_lines

_EPS = np.finfo(float).eps
_ACCURACY = 4  # R: calculus default accuracy (deltamethod.r passes accuracy = 4 for higher orders)


# ---------------------------------------------------------------------------
# small R helpers
# ---------------------------------------------------------------------------

def _is_vector(x):
    """R: .is.vector(): an atomic vector that is not a matrix (numbers, 1-D sequences/arrays)."""
    if x is None or isinstance(x, dict):
        return False
    if isinstance(x, (int, float, np.integer, np.floating, str)):
        return True
    if isinstance(x, (list, tuple, np.ndarray)):
        a = np.asarray(x)
        return a.ndim <= 1 and a.dtype.kind in "biufUS"
    return False


def _all_equal_num(target, current, tol):
    """R: isTRUE(all.equal.numeric(target, current, tolerance = tol)) for finite numeric arrays."""
    t = np.ravel(np.asarray(target, dtype=float))
    c = np.ravel(np.asarray(current, dtype=float))
    out = np.isnan(t) | np.isnan(c)
    if np.any(np.isnan(t) != np.isnan(c)):
        return False
    out = out | (t == c)             # R (countEQ = FALSE): only the elements that differ enter the mean difference
    t, c = t[~out], c[~out]
    if t.size == 0:
        return True
    xy = np.sum(np.abs(t - c)) / t.size
    xn = np.sum(np.abs(t)) / t.size
    if np.isfinite(xn) and xn > tol:
        xy = xy / xn
    return bool(xy <= tol)


def _is_symmetric(m):
    """R: isSymmetric.matrix(m) (tol = 100 * eps, quick pre-test of rows 1, 2, n-1, n with tol1 = 8 * tol)."""
    n = m.shape[0]
    tol = 100 * _EPS
    if n > 1:
        for i in sorted(set([0, 1, n - 2, n - 1])):
            if not _all_equal_num(m[i, :], m[:, i], 8 * tol):
                return False
    return _all_equal_num(m, m.T, tol)


# ---------------------------------------------------------------------------
# finite differences (stand-in for calculus::derivative / calculus::hessian)
# ---------------------------------------------------------------------------

# R's weights: calculus:::D.num's C.i(), i.e. solve(m, k) for the stencil -i.max:i.max with
# i.max = as.integer((d + accuracy - 1) / 2), as returned by R 4.6.0 (reference LAPACK) for accuracy 4.  They are not the
# exact rationals (the centre weight of the first derivative is 2.4e-16, not 0), and R's numbers are what R uses.
_R_WEIGHTS = {
    (1, 4): ("0x1.5555555555556p-4", "-0x1.5555555555556p-1", "0x1.1249249249249p-52", "0x1.5555555555554p-1",
             "-0x1.5555555555555p-4"),
    (2, 4): ("-0x1.5555555555551p-5", "0x1.5555555555552p-1", "-0x1.3fffffffffffep+0", "0x1.5555555555554p-1",
             "-0x1.5555555555555p-5"),
    (3, 4): ("0x1.5555555555556p-6", "-0x1.5555555555556p-3", "0x1.1555555555558p-2", "-0x1.5f20cc34d51c6p-54",
             "-0x1.1555555555557p-2", "0x1.5555555555555p-3", "-0x1.5555555555555p-6"),
}
# The same weights as R 4.6.1 on x86-64 Linux returns them, with the OpenBLAS the Debian/Ubuntu R is linked to.  They differ
# from the reference-LAPACK ones in the last bits, and the standard errors of flat likelihoods (fits with a selection
# parameter on the boundary) differ by 1e-3 relative through them; the weights are a property of the BLAS R is built with.
_R_WEIGHTS_LINUX = {
    (1, 4): ("0x1.5555555555554p-4", "-0x1.5555555555554p-1", "-0x1.1249249249249p-52", "0x1.5555555555556p-1",
             "-0x1.5555555555555p-4"),
    (2, 4): ("-0x1.5555555555553p-5", "0x1.5555555555553p-1", "-0x1.3ffffffffffffp+0", "0x1.5555555555555p-1",
             "-0x1.5555555555555p-5"),
    (3, 4): ("0x1.5555555555557p-6", "-0x1.5555555555557p-3", "0x1.155555555554fp-2", "0x1.44e8809e4cad2p-51",
             "-0x1.155555555555bp-2", "0x1.5555555555558p-3", "-0x1.5555555555557p-6"),
}
if sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64"):
    _R_WEIGHTS = _R_WEIGHTS_LINUX
_COEF_CACHE = {}


def _fd_coefs(d, acc=_ACCURACY):
    """calculus:::D.num stencil offsets and weights for the d-th derivative (R: C.i(i, d) = solve(m, k), without the
    factorial, which D.num applies later)."""
    key = (d, acc)
    if key not in _COEF_CACHE:
        imax = int((d + acc - 1) // 2)
        offs = np.arange(-imax, imax + 1, dtype=float)
        if key in _R_WEIGHTS:
            w = np.array([float.fromhex(v) for v in _R_WEIGHTS[key]])
        else:
            n = len(offs)
            m = np.array([[offs[r] ** c for r in range(n)] for c in range(n)])
            k = np.zeros(n)
            k[d] = 1.0
            w = np.linalg.solve(m, k)
        _COEF_CACHE[key] = (offs, w)
    return _COEF_CACHE[key]


def _rpow(x, y):
    """R's x^y for the step sizes (R_POW: x*x for y == 2)."""
    if y == 0:
        return 1.0
    if y == 2:
        return x * x
    return math.pow(x, y)


def _fma_or_plain(a, b, c):
    try:
        return _fma(a, b, c)
    except (ValueError, OverflowError):      # Inf - Inf, overflow: what plain arithmetic gives (NaN, Inf)
        with np.errstate(all="ignore"):
            return float(np.float64(a) * np.float64(b) + np.float64(c))


def _contract(F, w):
    """einstein() over the first stencil axis of F (shape (q, n, ...)): R does this with a matrix-vector product, which
    the R build this version follows computes as a running fused multiply-add sum in stencil order."""
    F = np.moveaxis(F, 1, -1)
    flat = F.reshape(-1, F.shape[-1])
    out = np.empty(flat.shape[0])
    for r in range(flat.shape[0]):
        a = 0.0
        for j in range(flat.shape[1]):
            a = _fma_or_plain(float(flat[r, j]), float(w[j]), a)
        out[r] = a
    return out.reshape(F.shape[:-1])


def _steps(x, tot):
    """calculus 1.1.0 (D.num, stepsize=NULL): h = (eps^(1/3))^(1/sum(order)); h = |h * x| + h * (|x| < eps^(2/3))."""
    h0 = (_EPS ** (1.0 / 3.0)) ** (1.0 / tot)
    return np.abs(h0 * x) + h0 * (np.abs(x) < _EPS ** (2.0 / 3.0))


def _fd_partial(f, x, ord_, acc=_ACCURACY):
    """Mixed partial derivative d^|ord| f / prod dx_j^ord_j at x, for a vector-valued f (returns length-q array).

    Follows calculus 1.1.0's D.num as R's deltamethod() calls it: a pure derivative of one coordinate as
    derivative(..., order=d) / the diagonal of hessian() (factorial(d) / h^d times the weighted sum), a mixed second
    derivative as the cross part of hessian() (each value divided by h_i * h_j before the weighted sums, the larger
    coordinate's stencil first), and third derivatives as derivative(..., order=<vector>) (tensor-product stencil,
    first coordinate fastest, times prod(factorial(d) / h^d)).  Weights and summation order are R's, so the result
    equals R's to about 1e-14 (on arm64 macOS, where R was measured)."""
    x = np.asarray(x, dtype=float)
    ord_ = [int(d) for d in ord_]
    tot = sum(ord_)
    w_idx = [j for j, d in enumerate(ord_) if d > 0]
    h = _steps(x, tot)
    q = None

    def ev(shift_pairs):
        xx = x.copy()
        for j, o in shift_pairs:
            xx[j] = xx[j] + o * h[j]
        return np.atleast_1d(np.asarray(f(xx), dtype=float))

    if len(w_idx) == 1:                        # derivative(order=d) for one coordinate; hessian() diagonal
        j, d = w_idx[0], ord_[w_idx[0]]
        offs, wts = _fd_coefs(d, acc)
        F = np.column_stack([ev([(j, o)]) for o in offs])
        return (math.factorial(d) / _rpow(h[j], d)) * _contract(F, wts)
    if tot == 2:                               # hessian(): D.num(order=1, cross=TRUE) for the pair (i > j)
        i, j = max(w_idx), min(w_idx)
        offs, wts = _fd_coefs(1, acc)
        den = 1.0
        den *= h[i]
        den *= h[j]
        n = len(offs)
        F = None
        for b in range(n):
            for a in range(n):
                v = ev([(i, offs[a]), (j, offs[b])]) / den
                if F is None:
                    q = len(v)
                    F = np.empty((q, n, n))
                F[:, a, b] = v
        return _contract(_contract(F, wts), wts)
    # derivative(order=<vector>): tensor-product stencil, expand.grid order (first coordinate varies fastest)
    st = [_fd_coefs(ord_[j], acc) for j in w_idx]
    dims = [len(o) for o, _ in st]
    F = None
    for flat in range(int(np.prod(dims))):
        idx, r = [], flat
        for n in dims:
            idx.append(r % n)
            r //= n
        v = ev([(j, st[k][0][idx[k]]) for k, j in enumerate(w_idx)])
        if F is None:
            F = np.empty([len(v)] + dims)
        F[(slice(None),) + tuple(idx)] = v
    for _, wts in st:
        F = _contract(F, wts)
    s = 1.0
    for j, d in enumerate(ord_):
        s *= math.factorial(d) / _rpow(h[j], d)
    return s * F


# ---------------------------------------------------------------------------
# DeltaMethod object
# ---------------------------------------------------------------------------

class DeltaMethod:
    """Result of deltamethod() (R class "deltamethod")."""

    def __getitem__(self, key):
        return getattr(self, key.replace(".", "_"))

    def coef(self):
        return coef_deltamethod(self)

    def vcov(self):
        return vcov_deltamethod(self)

    def format(self, digits=None, signif_stars=True, signif_legend=None):
        return render_deltamethod(self, digits=digits, signif_stars=signif_stars, signif_legend=signif_legend)

    def __str__(self):
        return self.format()[:-1]

    def __repr__(self):
        return str(self)

    def print(self, digits=None, signif_stars=True, signif_legend=None, file=None):
        import sys
        (file or sys.stdout).write(self.format(digits, signif_stars, signif_legend))


def _is_rma_obj(x):
    from .rma_mh_peto import RmaMh
    from .rma_mv import RmaMv
    try:
        from .rma_glmm import RmaGlmm
    except Exception:  # pragma: no cover
        RmaGlmm = ()
    return isinstance(x, (RmaUni, RmaMh, RmaMv)) or (RmaGlmm and isinstance(x, RmaGlmm))


def _beta_names(x):
    n = getattr(x, "beta_names", None)
    if n is None:
        n = getattr(x, "xnames", None)
    if n is None:
        n = getattr(x, "coefnames", None)
    return [str(v) for v in n]


def _model_coef_vcov(x):
    """R: coef <- coef(x); vcov <- vcov(x); a list whose first element is 'beta' is reduced to beta."""
    from .rma_mh_peto import RmaMh
    from . import uni_methods as U
    if isinstance(x, (RmaUni, RmaMh)) and not hasattr(x, "delta"):
        cf = U.coef(x)
        vc = U.vcov(x)
    elif _is_rma_obj(x):
        cf = NamedVec(zip(_beta_names(x), np.ravel(np.asarray(x.beta, dtype=float))))
        vc = np.asarray(x.vb, dtype=float)
    else:
        try:
            cf = x.coef()
        except Exception:
            raise ValueError("Cannot extract coefficients via coef() from 'x'.")
        try:
            vc = x.vcov()
        except Exception:
            raise ValueError("Cannot extract var-cov matrix via vcov() from 'x'.")
    if isinstance(cf, dict) and not isinstance(cf, NamedVec) and len(cf) and list(cf)[0] == "beta":
        cf = cf["beta"]
    if hasattr(vc, "keys") and not isinstance(vc, np.ndarray):
        keys = list(vc.keys()) if callable(getattr(vc, "keys")) else []
        if keys and keys[0] == "beta":
            vc = vc["beta"]
    elif hasattr(vc, "beta") and not isinstance(vc, np.ndarray):
        vc = vc.beta
    return cf, vc


def _fun_params(fun):
    try:
        sig = inspect.signature(fun)
    except (TypeError, ValueError):
        return ["x"]
    return [p.name for p in sig.parameters.values()
            if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)]


def _as_atomic(val):
    """Return (values, names) of the function result, or None when it is not an atomic vector."""
    if isinstance(val, dict):
        names = [str(k) for k in val.keys()]
        try:
            v = np.asarray([float(np.asarray(e, dtype=float)) for e in val.values()], dtype=float)
        except (TypeError, ValueError):
            return None
        return v, names
    if isinstance(val, (bool, np.bool_)):
        return np.array([float(val)]), None
    if isinstance(val, (int, float, np.integer, np.floating)):
        return np.array([float(val)]), None
    if isinstance(val, np.ndarray) and val.ndim <= 1 and val.dtype.kind in "US":
        return np.atleast_1d(val), None   # a character vector is atomic in R; the gradient step then fails
    if isinstance(val, (list, tuple, np.ndarray)):
        try:
            a = np.asarray(val, dtype=float)
        except (TypeError, ValueError):
            return None
        if a.ndim > 1:
            return None
        return np.atleast_1d(a), None
    return None


_FUN_MISSING = object()   # 'fun' not given at all (R: missing(fun)); fun=None is R's fun=NULL

_NAN_FUNS = (" in sqrt", " in log", " in log2", " in log10", " in log1p")


def _r_arith(f):
    """f() under R's arithmetic: x/0, 0/0 and overflow pass without a message; a NaN made by sqrt() or log() gives
    R's warning "NaNs produced" (once for each call of these functions that makes one)."""
    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        with np.errstate(divide="ignore", over="ignore", under="ignore", invalid="warn"):
            out = f()
    for w in rec:
        msg = str(w.message)
        if issubclass(w.category, RuntimeWarning) and msg.startswith("invalid value encountered"):
            if msg.endswith(_NAN_FUNS):
                warnings.warn("NaNs produced", MetaforWarning, stacklevel=3)
        else:
            warnings.warn_explicit(w.message, w.category, w.filename, w.lineno)
    return out


@np.errstate(all="ignore")     # R's arithmetic is silent (Inf and NaN results carry no message)
def deltamethod(x, vcov=None, fun=_FUN_MISSING, order=1, level=None, H0=0, digits=None):
    """R: deltamethod(x, vcov, fun, order = 1, level, H0 = 0, digits).

    ``x`` is a coefficient vector (then ``vcov`` is required) or a fitted model; ``fun`` a function of the
    coefficients; ``order`` 1, 2 or 3 (number of Taylor terms in the variance approximation)."""
    if fun is _FUN_MISSING:
        # R has no default for 'fun'; is.function(fun) is the first use and stops with R's own text
        raise ValueError('argument "fun" is missing, with no default')
    if not callable(fun):
        raise ValueError("Argument 'fun' must be a function.")
    if order not in (1, 2, 3):
        raise ValueError("Argument 'order' must be equal to 1, 2, or 3.")

    is_model = not _is_vector(x)
    if not is_model:
        xa = np.atleast_1d(np.asarray(x))
        # character vectors are kept as is: R fails later, when 'fun' is applied
        coef = xa.copy() if xa.dtype.kind in "US" else xa.astype(float)
        if vcov is None:
            raise ValueError("Must specify the 'vcov' argument when 'x' is a vector.")
    else:
        if vcov is not None:
            warnings.warn("Argument 'vcov' ignored when 'x' is a model object.", MetaforWarning)
        cf, vcov = _model_coef_vcov(x)
        coef = np.atleast_1d(np.asarray(cf, dtype=float)).copy()

    if is_model and _is_rma_obj(x):
        xd = getattr(x, "digits", None)
        digits = get_digits(xd, digits)
        if level is None:
            level = x.level
    else:
        if digits is None:
            digits = dict(est=4, se=4, test=4, pval=4, ci=4)
        elif not isinstance(digits, dict):
            d = np.atleast_1d(digits)
            if len(d) == 1:
                d = d[0]
                digits = dict(est=d, se=d, test=d, pval=d, ci=d)
        elif len(digits) == 1:
            d = list(digits.values())[0]
            digits = dict(est=d, se=d, test=d, pval=d, ci=d)
        if level is None:
            level = 95

    if isinstance(vcov, dict):
        raise ValueError("Argument 'vcov' is not a matrix.")
    V = np.asarray(vcov, dtype=float)
    if V.ndim > 2:
        raise ValueError("Argument 'vcov' is not a matrix.")
    if V.ndim <= 1 or V.shape[0] == 1 or V.shape[1] == 1:
        V = np.diag(np.ravel(V))
    if V.shape[0] != V.shape[1]:
        raise ValueError("Argument 'vcov' must be a square matrix.")
    V = np.array(V, dtype=float)
    if not _is_symmetric(V):
        raise ValueError("Argument 'vcov' must be a symmetric matrix.")

    p = len(coef)
    pvcov = V.shape[0]
    if p != pvcov:
        raise ValueError("Length of the 'coef' vector (%d) does not match the dimensions of 'vcov' (%dx%d)."
                         % (p, pvcov, pvcov))

    args = _fun_params(fun)
    if len(args) == 1:
        def call(v):
            return _r_arith(lambda: fun(np.array(v) if np.asarray(v).dtype.kind in "US" else np.array(v, dtype=float)))
    else:
        if len(args) != p:
            raise ValueError("Number of function arguments (%d) does not match the number of coefficients (%d)."
                             % (len(args), p))

        def call(v):
            # numpy doubles, so that b1 / b2 with b2 = 0 is Inf or NaN as in R (Python floats would stop)
            return _r_arith(lambda: fun(**{a: np.float64(b) for a, b in zip(args, v)}))

    try:
        res0 = call(coef)
    except Exception:
        raise ValueError("Error when applying the function to the coefficient(s).")
    at = _as_atomic(res0)
    if at is None:
        raise ValueError("Specified function does not return an atomic vector.")
    coef_transf, tnames = at
    q = len(coef_transf)

    def f(v):
        a = _as_atomic(call(v))
        return a[0]

    try:
        grad = np.empty((q, p))
        for j in range(p):
            o = [0] * p
            o[j] = 1
            grad[:, j] = _fd_partial(f, coef, o, acc=_ACCURACY)
    except Exception:
        raise ValueError("Error when computing the gradient.")

    if order >= 2:
        try:
            Hessian = np.empty((q, p, p))
            for j in range(p):
                for k in range(j, p):
                    o = [0] * p
                    o[j] += 1
                    o[k] += 1
                    val = _fd_partial(f, coef, o, acc=4)
                    Hessian[:, j, k] = val
                    Hessian[:, k, j] = val
        except Exception:
            raise ValueError("Error when computing the Hessian.")

    if order == 3:
        Third = np.full((q, p, p, p), np.nan)
        for i in range(p):
            for j in range(i, p):
                for k in range(j, p):
                    o = np.bincount([i, j, k], minlength=p).tolist()
                    try:
                        val = _fd_partial(f, coef, o, acc=4)
                    except Exception:
                        raise ValueError("Error when computing the third-derivative tensor.")
                    if len(val) != q:
                        raise ValueError("Incorrect length of the computed third derivatives.")
                    for (a, b, c) in set([(i, j, k), (i, k, j), (j, i, k), (j, k, i), (k, i, j), (k, j, i)]):
                        Third[:, a, b, c] = val

    H0 = np.atleast_1d(np.asarray(H0, dtype=float))
    if len(H0) == 1:
        H0 = np.repeat(H0, q)
    if len(H0) != q:
        raise ValueError("Length of the 'H0' argument (%d) does not match the number of transformed coefficients (%d)."
                         % (len(H0), q))

    level = _level(level)

    if order in (1, 2):
        vcov_transf = grad @ V @ grad.T
    if order == 2:
        for a in range(q):
            for b in range(a, q):
                Ha = Hessian[a]
                Hb = Hessian[b]
                val = vcov_transf[a, b] + 1 / 2 * np.trace(Ha @ V @ Hb @ V)
                vcov_transf[a, b] = val
                vcov_transf[b, a] = val
    if order == 3:
        vcov_transf = np.full((q, q), np.nan)
        u = np.full((q, p), np.nan)
        for a in range(q):
            for k in range(p):
                u[a, k] = np.sum(Third[a, :, :, k] * V)
        K3 = np.kron(V, np.kron(V, V))
        for a in range(q):
            for b in range(a, q):
                ga = grad[a:a + 1, :]
                gb = grad[b:b + 1, :]
                Ha = Hessian[a]
                Hb = Hessian[b]
                Ta = Third[a].ravel(order="F")
                Tb = Third[b].ravel(order="F")
                term11 = (ga @ V @ gb.T).item()
                term22 = 1 / 2 * np.trace(Ha @ V @ Hb @ V)
                term13 = 1 / 2 * (ga @ V @ u[b] + gb @ V @ u[a]).item()
                term33 = float(Ta @ K3 @ Tb) / 6 + float(u[a] @ V @ u[b]) / 4
                vcov_transf[a, b] = term11 + term22 + term13 + term33
                vcov_transf[b, a] = vcov_transf[a, b]

    crit = stats.norm.isf(level / 2)
    se_transf = np.sqrt(np.diag(vcov_transf))
    ci_lb = coef_transf - crit * se_transf
    ci_ub = coef_transf + crit * se_transf
    zval = (coef_transf - H0) / se_transf
    pval = 2 * stats.norm.sf(np.abs(zval))

    res = DeltaMethod()
    res.tab = dict(rownames=list(tnames) if tnames is not None else [str(i + 1) for i in range(q)],
                   coef=coef_transf, se=se_transf, zval=zval, pval=pval, ci_lb=ci_lb, ci_ub=ci_ub)
    res.vcov_names = list(tnames) if tnames is not None else None
    res.vcov_ = vcov_transf
    res.level = level
    res.digits = digits
    res.test = "z"
    return res


def _chk_dm(x, arg="object"):
    if not isinstance(x, DeltaMethod):
        raise TypeError("Argument '%s' must be an object of class \"deltamethod\"." % arg)


def coef_deltamethod(object, **ddd):
    """R: coef.deltamethod(): the transformed coefficients, named by the row names of the table."""
    _chk_dm(object)
    return NamedVec(zip(object.tab["rownames"], np.asarray(object.tab["coef"], dtype=float)))


def vcov_deltamethod(object, **ddd):
    """R: vcov.deltamethod(): var-cov matrix of the transformed coefficients (names when fun returned names)."""
    _chk_dm(object)
    m = np.array(object.vcov_, dtype=float)
    return _with_dimnames(m, object.vcov_names) if object.vcov_names is not None else m


# ---------------------------------------------------------------------------
# print.deltamethod
# ---------------------------------------------------------------------------

def render_deltamethod(x, digits=None, signif_stars=True, signif_legend=None):
    """Text that R's print.deltamethod() writes (with the blank lines of .space())."""
    _chk_dm(x, "x")
    if signif_legend is None:
        signif_legend = signif_stars
    xd = x.digits
    d = dict(xd) if isinstance(xd, dict) else get_digits(xd)
    if digits is not None:
        d = get_digits(d, digits) if isinstance(digits, dict) else get_digits(None, int(np.atleast_1d(digits)[0]))
    elif "pval" in d and d["pval"] <= 1:
        d["pval"] = 2
    t = x.tab
    names = ["estimate", "se", "zval", "pval", "ci.lb", "ci.ub"]
    cols = [fmtx(t["coef"], d["est"]), fmtx(t["se"], d["se"]), fmtx(t["zval"], d["test"]),
            fmtp(t["pval"], d["pval"]), fmtx(t["ci_lb"], d["ci"]), fmtx(t["ci_ub"], d["ci"])]
    if signif_stars:
        names = names + [""]
        cols = cols + [symnum(t["pval"])]
    out = ["\n"]
    if len(t["coef"]) == 1:
        out.append(table_text(vector_lines(names, [c[0] for c in cols], gap=2)))
    else:
        out.append(table_text(df_lines(list(t["rownames"]), names, cols, gap=2)))
    if signif_legend:
        out.append("\n---\nSignif. codes:  " + _LEGEND + "\n")
    out.append("\n")
    return "".join(out)


def print_deltamethod(x, digits=None, signif_stars=True, signif_legend=None, file=None):
    import sys
    (file or sys.stdout).write(render_deltamethod(x, digits, signif_stars, signif_legend))


# ---------------------------------------------------------------------------
# se generic
# ---------------------------------------------------------------------------

def se(object, **ddd):
    """R: se(object, ...): standard errors of the model coefficients (se.rma for rma objects, se.default else)."""
    if _is_rma_obj(object):
        return se_rma(object, **ddd)
    return se_default(object, **ddd)


def se_default(object, **ddd):
    """R: se.default(): square roots of the diagonal of vcov(object)."""
    msg = "Default method for extracting the standard errors does not work for such model objects."
    try:
        if hasattr(object, "vcov"):
            vb = object.vcov(**ddd)
        else:     # R: vcov() of a model without a vcov method of its own (for example rma.mh, rma.peto)
            from .uni_methods import vcov as _vcov
            vb = _vcov(object, **ddd)
    except Exception:
        raise ValueError(msg)
    if isinstance(vb, _Dimnamed):
        names = vb.names
        vb = np.asarray(vb)
    else:
        names = None
    if not isinstance(vb, np.ndarray) or vb.ndim != 2 or vb.shape[0] != vb.shape[1]:
        raise ValueError(msg)
    out = np.sqrt(np.diag(np.asarray(vb, dtype=float)))
    return NamedVec(zip(names, out)) if names is not None else out


def se_rma(object, type=None, **ddd):
    """R: se.rma(); location-scale models give dict(beta=, alpha=), selection models dict(beta=, delta=);
    ``type`` = "beta", "alpha" or "delta" returns only that part."""
    if not _is_rma_obj(object):
        raise TypeError("Argument 'object' must be an object of class \"rma\".")
    from .rma_mh_peto import RmaMh
    sev = np.ravel(np.asarray(object.se, dtype=float))
    # R: names(ses) <- rownames(object$beta); rma.mh / rma.peto store beta without row names
    ses = sev.copy() if isinstance(object, RmaMh) else NamedVec(zip(_beta_names(object), sev))
    if type == "beta":
        return ses
    if isinstance(object, RmaLs):
        ses = {"beta": ses}
        ses["alpha"] = NamedVec(zip([str(n) for n in object.alpha_names],
                                    np.ravel(np.asarray(object.se_alpha, dtype=float))))
        if type == "alpha":
            return ses["alpha"]
    from ._selmodel import RmaUniSelmodel
    if isinstance(object, RmaUniSelmodel):
        ses = {"beta": ses}
        sd = np.ravel(np.asarray(object.se_delta, dtype=float))
        nd = len(np.ravel(object.delta))
        dn = ["delta"] if nd == 1 else ["delta.%d" % (i + 1) for i in range(nd)]
        ses["delta"] = NamedVec(zip(dn, sd))
        if type == "delta":
            return ses["delta"]
    return ses
