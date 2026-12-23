# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of trimfill.rma.uni(), regtest(), ranktest(), fsn(), tes(), hc.rma.uni(), hettest() and
# vif.rma() from the R package 'metafor' 5.3-4 (pinned commit 0031b3e).  Original R code Copyright (C)
# Wolfgang Viechtbauer.  Same licence (GPL-2.0-or-later).  See PROVENANCE-bias-tests.md.
"""Funnel plot asymmetry, publication bias and heterogeneity diagnostics.

Provides trimfill, regtest, ranktest, fsn, tes, hc, hettest and vif.  R errors become
``ValueError`` with R's message and R warnings become Python warnings.  As in R, ``subset=``
and ``data=`` work with vector input, and unknown arguments are disregarded with R's warning.
``vif(sim=...)`` (random permutations of the model matrix) is implemented for the location part
only.

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.
"""

import copy
import math
import warnings
from ._warn import MetaforWarning

import numpy as np
from ._rhelp import qt_exact as _qt_exact
from scipy import integrate as _sp_integrate
from scipy import special as _sp_special
from scipy import stats as _sp_stats

from ._optim import zeroin2
from .rma_uni import RmaLs, RmaUni, _level, _linpack_invcalc, _set_btt, rma_uni
from .formula_utils import keep_factor as _keep_factor
from ._warn import chkviarg as _chkviarg
from .escalc_methods import AttrArray
from ._rhelp import chkdots as _chkdots, chksubset as _chksubset, yi_attributes

try:  # classes of the other fitted models (read only)
    from .rma_mh_peto import RmaMh, RmaPeto
except Exception:  # pragma: no cover
    RmaMh = RmaPeto = ()
try:
    from .rma_mv import RmaMv
except Exception:  # pragma: no cover
    RmaMv = ()

_EPS = np.finfo(float).eps
_XMAX = np.finfo(float).max


# ----------------------------------------------------------------------------------------------------------
# small helpers
# ----------------------------------------------------------------------------------------------------------

class BiasResult:
    """Result container; attributes use R's names with '.' replaced by '_' (``res['est.fsn']`` also works)."""

    def __init__(self, cls, **kw):
        self._cls = cls
        self.__dict__.update(kw)

    def __getitem__(self, key):
        return getattr(self, key.replace(".", "_"))

    def __contains__(self, key):
        return key.replace(".", "_") in self.__dict__

    def __repr__(self):
        return "<%s %s>" % (self._cls, {k: v for k, v in self.__dict__.items() if k not in ("_cls", "fit")})


def _rclass(x):
    """R's class(x)[1] for the fitted-model classes known here."""
    if isinstance(x, RmaLs):
        return "rma.ls"
    if isinstance(x, RmaPeto):
        return "rma.peto"
    if isinstance(x, RmaMh):
        return "rma.mh"
    if isinstance(x, RmaMv):
        return "rma.mv"
    from .rma_glmm import RmaGlmm
    if isinstance(x, RmaGlmm):
        return "rma.glmm"
    if isinstance(x, RmaUni):
        m = getattr(x, "model", "rma.uni")
        if type(x).__name__ == "RmaUniTrimfill":
            return "rma.uni.trimfill"
        return m if m else "rma.uni"
    return None


def _is_rma(x):
    return _rclass(x) is not None


def _chkclass(x, must=None, notav=(), notap=()):
    cls = _rclass(x)
    cl = {"rma.ls": ["rma.ls", "rma.uni", "rma"], "rma.mh": ["rma.mh", "rma"], "rma.peto": ["rma.peto", "rma"],
          "rma.mv": ["rma.mv", "rma"], "rma.uni": ["rma.uni", "rma"], "rma.glmm": ["rma.glmm", "rma"],
          "rma.uni.trimfill": ["rma.uni.trimfill", "rma.uni", "rma"]}.get(cls, [cls])
    from .uni_methods import _is_robust
    if getattr(x, "robust", False) is True or _is_robust(x):   # R: class c("robust.rma", "rma", ...)
        cl = ["robust.rma"] + cl
    if getattr(x, "selmodel", None) is not None or type(x).__name__ == "RmaUniSelmodel":
        cl = ["rma.uni.selmodel", "rma.uni", "rma"]
    if must is not None and must not in cl:
        raise ValueError("Argument 'x' must be an object of class \"%s\"." % must)
    for bad in notap:
        if bad in cl:
            raise ValueError("Method not applicable to objects of class \"%s\"." % cl[0])
    for bad in notav:
        if bad in cl:
            raise ValueError("Method not available for objects of class \"%s\"." % cl[0])


def _nomethod(x, fn):
    """R: UseMethod() failure for the rma classes that have no method."""
    cls = _rclass(x)
    if cls in ("rma.mh", "rma.peto", "rma.mv", "rma.glmm"):
        k = "'robust.rma', 'rma', 'rma.mv'" if type(x).__name__ == "RobustRmaMv" else "'%s', 'rma'" % cls
        raise ValueError("no applicable method for '%s' applied to an object of class \"c(%s)\"" % (fn, k))
    _nomethod_vec(x, fn)


def _nomethod_vec(x, fn):
    """R: UseMethod() failure for a plain numeric vector (class "c('double', 'numeric')" or "c('integer', 'numeric')")."""
    rcls = None
    if isinstance(x, (list, tuple, np.ndarray)) and not isinstance(x, np.ma.MaskedArray) and np.ndim(x) == 1 and len(x):
        a = np.asarray(x)
        if a.dtype.kind in "iu" or (a.dtype.kind == "O" and all(isinstance(v, (int, np.integer)) and not isinstance(v, bool) for v in a)):
            rcls = "c('integer', 'numeric')"
        elif a.dtype.kind == "f" or (a.dtype.kind == "O" and all(isinstance(v, (int, float, np.number)) and not isinstance(v, bool) for v in a)):
            rcls = "c('double', 'numeric')"
    elif isinstance(x, (int, np.integer)) and not isinstance(x, bool):
        rcls = "c('integer', 'numeric')"
    elif isinstance(x, (float, np.floating)):
        rcls = "c('double', 'numeric')"
    if rcls is not None:
        raise ValueError("no applicable method for '%s' applied to an object of class \"%s\"" % (fn, rcls))


def _rmax(a, b):
    """R's max(a, b): NaN propagates."""
    if (isinstance(a, float) and math.isnan(a)) or (isinstance(b, float) and math.isnan(b)):
        return float("nan")
    return max(a, b)


def _vec(v, name="x"):
    a = np.asarray([np.nan if t is None else t for t in np.atleast_1d(v)], dtype=float) if not isinstance(v, np.ndarray) else v.astype(float)
    return a.ravel()


def _na_omit(yi, vi, ni=None, extra=None, suffix=" from the test."):
    has = np.isnan(yi) | np.isnan(vi)
    if ni is not None:
        has = has | np.isnan(ni)
    if extra is not None:
        has = has | np.isnan(extra)
    if has.any():
        n = int(has.sum())
        keep = ~has
        yi, vi = yi[keep], vi[keep]
        ni = None if ni is None else ni[keep]
        extra = None if extra is None else extra[keep]
        warnings.warn("%d %s with NAs omitted%s" % (n, "studies" if n > 1 else "study", suffix), MetaforWarning)
    return yi, vi, ni, extra



def _data_cols(data, x, vi, sei, ni):
    """R: ``x``, ``vi``, ``sei`` and ``ni`` may name variables in ``data`` (here: column names)."""
    if data is None:
        return x, vi, sei, ni

    def get(v):
        if not isinstance(v, str):
            return v
        try:
            return np.asarray(data[v])
        except (KeyError, IndexError, TypeError):
            raise ValueError("Cannot find variable '%s' in the data." % v) from None
    return get(x), get(vi), get(sei), get(ni)

def _subset_arg(subset, data):
    """R: ``.getx("subset", mf=mf, data=data)``; a string names a column of ``data``."""
    if isinstance(subset, str):
        if data is None:
            raise ValueError("Argument 'subset' is not a logical or numeric vector.")
        try:
            return np.asarray(data[subset])
        except (KeyError, IndexError, TypeError):
            raise ValueError("Cannot find variable '%s' in the data." % subset) from None
    return subset


def _apply_subset(subset, k, *arrs):
    """R: ``subset <- .chksubset(subset, k); x <- .getsubset(x, subset)`` for each vector (None stays None)."""
    if subset is None:
        return arrs
    sub = _chksubset(subset, k, "subset", stoponk0=True)
    out = []
    for a in arrs:
        if a is None:
            out.append(None)
        elif len(a) != k:
            raise ValueError("Element '%s' is not of length %d." % ("x", k))
        else:
            out.append(np.asarray(a)[sub])
    return tuple(out)


def _raw_inputs(x, vi, sei, ni=None, need_ni=False):
    if np.ndim(x) == 0 or isinstance(x, (str, dict)):
        raise ValueError("Argument 'x' must be a vector with estimates or an 'rma' model object.")
    yi = _vec(x)
    vi_ = None if vi is None else _vec(vi)
    if vi_ is None and sei is not None:
        vi_ = _vec(sei) ** 2
    return yi, vi_


def _wmean(x, w):
    return float(np.sum(x * w) / np.sum(w))


def uniroot_ext(f, lower, upper, extend_int="no", tol=_EPS ** 0.25, maxiter=1000):
    """R's uniroot() including extendInt = "yes"/"downX"/"upX" (stats/R/optimize.R); returns the root."""
    if not (lower < upper):
        raise ValueError("lower < upper  is not fulfilled")
    f_lower, f_upper = float(f(lower)), float(f(upper))
    if math.isnan(f_lower):
        raise ValueError("f.lower = f(lower) is NA")
    if math.isnan(f_upper):
        raise ValueError("f.upper = f(upper) is NA")
    Sig = {"yes": None, "downX": -1.0, "no": 0.0, "upX": 1.0}[extend_int]

    def trunc(v):
        return max(min(v, _XMAX), -_XMAX)

    fl, fu = trunc(f_lower), trunc(f_upper)
    doX = (Sig is None and fl * fu > 0) or (Sig is not None and (Sig * fl > 0 or Sig * fu < 0))
    it = 0
    if doX:
        def Delta(u):
            return 0.01 * max(1e-04, abs(u))
        if Sig is None:
            d = [Delta(lower), Delta(upper)]
            while f_lower * f_upper > 0 and (math.isfinite(lower) or math.isfinite(upper)):
                it += 1
                if it > maxiter:
                    raise ValueError("no sign change found in %d iterations" % it)
                if math.isfinite(lower):
                    ol, of = lower, f_lower
                    lower = lower - d[0]
                    f_lower = float(f(lower))
                    if math.isnan(f_lower):
                        lower, f_lower = ol, of
                        d[0] = d[0] / 4
                if math.isfinite(upper):
                    ou, of = upper, f_upper
                    upper = upper + d[1]
                    f_upper = float(f(upper))
                    if math.isnan(f_upper):
                        upper, f_upper = ou, of
                        d[1] = d[1] / 4
                d = [2 * d[0], 2 * d[1]]
        else:
            delta = Delta(lower)
            while Sig * f_lower > 0:
                it += 1
                if it > maxiter:
                    raise ValueError("no sign change found in %d iterations" % it)
                lower = lower - delta
                f_lower = float(f(lower))
                delta = 2 * delta
            delta = Delta(upper)
            while Sig * f_upper < 0:
                it += 1
                if it > maxiter:
                    raise ValueError("no sign change found in %d iterations" % it)
                upper = upper + delta
                f_upper = float(f(upper))
                delta = 2 * delta
    if not (np.sign(f_lower) * np.sign(f_upper) <= 0):
        raise ValueError("did not succeed extending the interval endpoints for f(lower) * f(upper) <= 0" if doX
                         else "f() values at end points not of opposite sign")

    def fcn(v):
        r = float(f(v))
        if not math.isfinite(r):
            return -_XMAX if r == -math.inf else _XMAX
        return r

    root, iters, prec = zeroin2(fcn, lower, upper, trunc(f_lower), trunc(f_upper), tol, int(maxiter))
    if iters < 0:
        warnings.warn(("_NOT_ converged in %d iteration%s" % (maxiter, "" if maxiter == 1 else "s")), MetaforWarning)
    return root


def _fit(yi, vi, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_uni(yi, vi, **kw)


def _r_sqrt(v):
    """R: sqrt(v) of one number, with R's warning when a negative number gives NaN."""
    v = float(v)
    if v < 0:
        warnings.warn("NaNs produced", MetaforWarning, stacklevel=3)
        return float("nan")
    return math.sqrt(v)


def _fit_loud(yi, vi, **kw):
    """rma_uni() where R calls rma.uni() without suppressWarnings(): the warnings of the refit reach the user (numpy's own
    floating-point warnings are not R's and stay hidden)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return rma_uni(yi, vi, **kw)


# ----------------------------------------------------------------------------------------------------------
# R's RNG (Mersenne-Twister with set.seed() scrambling, inversion normals); used by hettest(boot=...)
# ----------------------------------------------------------------------------------------------------------

class RRng:
    """R's default generator: set.seed(seed); unif_rand(); rnorm() by inversion (BIG = 2^27)."""

    N, M = 624, 397

    def __init__(self, seed):
        s = int(seed) & 0xFFFFFFFF
        for _ in range(50):
            s = (69069 * s + 1) & 0xFFFFFFFF
        mt = []
        for _ in range(self.N + 1):  # dummy[0] (mti) then 624 state words
            s = (69069 * s + 1) & 0xFFFFFFFF
            mt.append(s)
        self.mt = mt[1:]
        self.mti = self.N  # FixupSeeds: dummy[0] = 624

    def _genrand(self):
        mt = self.mt
        if self.mti >= self.N:
            for kk in range(self.N - self.M):
                y = (mt[kk] & 0x80000000) | (mt[kk + 1] & 0x7FFFFFFF)
                mt[kk] = mt[kk + self.M] ^ (y >> 1) ^ (0x9908B0DF if (y & 1) else 0)
            for kk in range(self.N - self.M, self.N - 1):
                y = (mt[kk] & 0x80000000) | (mt[kk + 1] & 0x7FFFFFFF)
                mt[kk] = mt[kk + (self.M - self.N)] ^ (y >> 1) ^ (0x9908B0DF if (y & 1) else 0)
            y = (mt[self.N - 1] & 0x80000000) | (mt[0] & 0x7FFFFFFF)
            mt[self.N - 1] = mt[self.M - 1] ^ (y >> 1) ^ (0x9908B0DF if (y & 1) else 0)
            self.mti = 0
        y = mt[self.mti]
        self.mti += 1
        y ^= (y >> 11)
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= (y >> 18)
        return (y & 0xFFFFFFFF) * 2.3283064365386963e-10

    def unif_rand(self):
        i2_32m1 = 2.328306437080797e-10
        v = self._genrand()
        if v <= 0.0:
            return 0.5 * i2_32m1
        if 1.0 - v <= 0.0:
            return 1.0 - 0.5 * i2_32m1
        return v

    def norm_rand(self):
        BIG = 134217728
        u = self.unif_rand()
        u = int(BIG * u) + self.unif_rand()
        return float(_sp_special.ndtri(u / BIG))

    def rnorm(self, n, mean=0.0, sd=1.0):
        mean = np.broadcast_to(np.asarray(mean, dtype=float), (n,))
        sd = np.broadcast_to(np.asarray(sd, dtype=float), (n,))
        return np.array([mean[i] + sd[i] * self.norm_rand() for i in range(n)])


# ----------------------------------------------------------------------------------------------------------
# trimfill
# ----------------------------------------------------------------------------------------------------------

class RmaUniTrimfill(RmaUni):
    """class c("rma.uni.trimfill", "rma.uni", "rma")."""


def trimfill(x, side=None, estimator="L0", maxiter=100, verbose=False, ilim=None, **ddd):
    """Trim-and-fill method for estimating and adjusting for funnel plot asymmetry.

    Estimates the number of studies missing from a meta-analysis because of suppression of the
    most extreme results on one side of the funnel plot (Duval and Tweedie, 2000a, 2000b), imputes
    them, and refits the model to the augmented data. R: ``trimfill()``.

    The method is a nonparametric (rank-based) data augmentation technique and applies only to
    equal- or random-effects models without moderators. It is best treated as a sensitivity
    analysis for one particular form of publication bias, not as a way of obtaining a more
    "valid" pooled estimate.

    Parameters
    ----------
    x : RmaUni
        A fitted model from :func:`rma` (``rma.uni``) without moderators.
    side : {"left", "right"} or None, default None
        Side of the funnel plot on which the missing studies are imputed. If None, the side is
        chosen from the sign of the slope of the regression test (see :func:`regtest`).
    estimator : {"L0", "R0", "Q0"}, default "L0"
        Estimator of the number of missing studies. "L0" and "R0" are recommended; "R0" also
        gives a test of the null hypothesis of no missing studies on the chosen side.
    maxiter : int, default 100
        Maximum number of iterations of the trim-and-fill algorithm.
    verbose : bool, default False
        Whether to print progress of the iterative algorithm.
    ilim : array_like or None, default None
        Lower and upper limits for the imputed values (for bounded effect sizes such as
        correlations or proportions). If None, no limits are used.
    **ddd
        Further arguments passed on to the model refits (for example ``level``).

    Returns
    -------
    RmaUniTrimfill
        A fitted ``rma.uni`` object based on the augmented data, with the usual attributes
        (``beta``, ``se``, ``ci_lb``, ``ci_ub``, ``tau2``, ...) plus ``k0`` (estimated number of
        missing studies), ``se_k0`` (its standard error), ``side`` (side of imputation),
        ``p_k0`` (p-value for no missing studies, only for ``estimator="R0"``, else NaN),
        ``yi`` and ``vi`` (observed plus imputed values) and ``fill`` (boolean array, True for
        imputed studies).

    Notes
    -----
    The same model type (equal- or random-effects, estimator, weighting) as in ``x`` is used
    during trimming and for the final fit. To use a different model for the final analysis,
    refit the augmented ``yi``/``vi`` with :func:`rma`.

    References
    ----------
    Duval, S. and Tweedie, R. (2000). Trim and fill: A simple funnel-plot-based method of
    testing and adjusting for publication bias in meta-analysis. Biometrics, 56, 455-463.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
    >>> vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
    >>> res = mf.rma(yi, vi)
    >>> tf = mf.trimfill(res)
    >>> int(tf.k0), tf.side
    (3, 'left')
    >>> round(float(tf.beta[0]), 4)
    0.3456
    >>> int(tf.fill.sum())
    3

    See Also
    --------
    regtest, ranktest, fsn, funnel
    
    """
    from ._rhelp import check_flag, IF_FLAG, IF_K
    _nomethod(x, "trimfill")
    _chkclass(x, must="rma.uni", notav=("robust.rma", "rma.ls", "rma.gen", "rma.uni.selmodel"))
    if x.yi is None or x.vi is None:
        raise ValueError("Information needed for trim-and-fill method is not available in the model object.")
    if not x.int_only:
        raise ValueError("Trim-and-fill method only applicable to models without moderators.")
    ests = ["L0", "R0", "Q0"]
    m = [e for e in ests if e == estimator] or [e for e in ests if e.startswith(estimator)]
    if len(m) != 1:
        raise ValueError("'arg' should be one of “L0”, “R0”, “Q0”")
    estimator = m[0]
    if x.k == 1:
        raise ValueError("Stopped because k = 1.")

    yi = np.array(x.yi, dtype=float)
    vi = np.array(x.vi, dtype=float)
    wi = None if x.weights is None else np.array(x.weights, dtype=float)
    ni = None if getattr(x, "ni", None) is None else np.array(x.ni, dtype=float)
    ctl = x.control

    def refit(y, v, w, **extra):
        kw = dict(weights=w, method=x.method, weighted=x.weighted, control=ctl)
        kw.update(extra)
        kw.update(ddd)
        # R's pooled mean and its slope on sqrt(vi) are rounding error when all yi are equal, and only R's own arithmetic (LINPACK QR) gives their last bits
        with _linpack_invcalc():
            return _fit(y, v, **kw)

    if side is None:
        res = refit(yi, vi, wi, mods=np.sqrt(vi), skipr2=True)
        beta1 = float(np.ravel(res.beta)[1]) if np.size(res.beta) > 1 else float("nan")   # R: NA if sqrt(vi) is collinear
        if math.isnan(beta1):
            raise ValueError("missing value where TRUE/FALSE needed")
        side = "right" if beta1 < 0 else "left"
    else:
        sides = ["left", "right"]
        ms = [s for s in sides if s == side] or [s for s in sides if s.startswith(side)]
        if len(ms) != 1:
            raise ValueError("'arg' should be one of “left”, “right”")
        side = ms[0]
    if side == "right":
        yi = -1 * yi
    ix = np.argsort(yi, kind="stable")
    yi, vi = yi[ix], vi[ix]
    wi = None if wi is None else wi[ix]
    ni = None if ni is None else ni[ix]

    k = len(yi)
    k0_sav, k0, it = -1, 0, 0
    se_k0 = 0.0
    beta = 0.0
    yi_c = None
    check_flag(verbose, *IF_FLAG, **IF_K)           # R: if (verbose) cat("\n") before the loop
    while abs(k0 - k0_sav) > 0:
        k0_sav = k0
        it += 1
        if it > maxiter:
            raise ValueError("Trim and fill algorithm did not converge.")
        if not math.isfinite(k0) or k0 > k:   # R: seq_len(k - k0) with k0 = Inf
            raise ValueError("argument must be coercible to non-negative integer")
        n_t = int(k - k0)
        res = refit(yi[:n_t], vi[:n_t], None if wi is None else wi[:n_t])
        beta = float(np.ravel(res.beta)[0])
        yi_c = yi - beta
        order = np.argsort(np.abs(yi_c), kind="stable")
        rk = np.empty(k)
        rk[order] = np.arange(1, k + 1)
        yi_c_r_s = np.sign(yi_c) * rk
        if estimator == "R0":
            neg = yi_c_r_s[yi_c_r_s < 0]
            k0 = (k - (np.max(-1 * neg) if len(neg) else -np.inf)) - 1
            se_k0 = math.sqrt(2 * max(0, k0) + 2)
        if estimator == "L0":
            Sr = float(np.sum(yi_c_r_s[yi_c_r_s > 0]))
            k0 = (4 * Sr - k * (k + 1)) / (2 * k - 1)
            varSr = 1 / 24 * (k * (k + 1) * (2 * k + 1) + 10 * k0 ** 3 + 27 * k0 ** 2 + 17 * k0 - 18 * k * k0 ** 2 - 18 * k * k0 + 6 * k ** 2 * k0)
            se_k0 = 4 * _r_sqrt(varSr) / (2 * k - 1)
        if estimator == "Q0":
            Sr = float(np.sum(yi_c_r_s[yi_c_r_s > 0]))
            k0 = k - 1 / 2 - _r_sqrt(2 * k ** 2 - 4 * Sr + 1 / 4)
            varSr = 1 / 24 * (k * (k + 1) * (2 * k + 1) + 10 * k0 ** 3 + 27 * k0 ** 2 + 17 * k0 - 18 * k * k0 ** 2 - 18 * k * k0 + 6 * k ** 2 * k0)
            with np.errstate(all="ignore"):       # numpy doubles: x/0 is Inf or NaN as in R
                se_k0 = float(2 * np.float64(_r_sqrt(varSr)) / np.float64(_r_sqrt((k - 1 / 2) ** 2 - k0 * (2 * k - k0 - 1))))
        k0 = _rmax(0.0, float(np.round(k0)))  # R round(): half to even, as numpy
        se_k0 = _rmax(0.0, se_k0)
        if math.isnan(k0):
            raise ValueError("missing value where TRUE/FALSE needed")
        if verbose:
            print("Iteration: %d  missing = %d  beta = %.4f" % (it, k0, -beta if side == "right" else beta))
    k0 = int(k0)

    if k0 > 0:
        if side == "right":
            yi_c = -1 * (yi_c - beta)
        else:
            yi_c = yi_c - beta
        yi_fill = np.concatenate([np.asarray(x.yi_f, dtype=float), -1 * yi_c[k - k0:k]])
        if ilim is not None:
            ilim = sorted(ilim)
            if len(ilim) != 2:
                raise ValueError("Argument 'ilim' must be of length 2.")
            yi_fill = np.where(yi_fill < ilim[0], ilim[0], yi_fill)
            yi_fill = np.where(yi_fill > ilim[1], ilim[1], yi_fill)
        vi_fill = np.concatenate([np.asarray(x.vi_f, dtype=float), vi[k - k0:k]])
        wi_fill = None
        if wi is not None:
            wi_fill = np.concatenate([np.asarray(x.weights_f, dtype=float), wi[k - k0:k]])
        ni_f = getattr(x, "ni_f", None)
        ni_fill = None if ni is None or ni_f is None else np.concatenate([np.asarray(ni_f, dtype=float), ni[k - k0:k]])
        kw = dict(weights=wi_fill, ni=ni_fill, method=x.method, weighted=x.weighted, digits=x.digits)
        kw.update(ddd)
        with _linpack_invcalc():
            res = _fit(yi_fill, vi_fill, measure=x.measure, **kw)
        # R: res$call is the call of this refit, so update() refits the model to the filled-in data
        # (kept apart from _rcall: the public ``call`` of these results stays None)
        from .tr_rma_model_object_utilities import RmaCall
        res._refit_call = RmaCall(rma_uni, copy.deepcopy(dict(yi=yi_fill, vi=vi_fill, measure=x.measure, **kw)))
        res.fill = np.array([False] * x.k_f + [True] * k0)
        ids = list(np.asarray(x.ids).ravel())
        mx = max(ids)
        res.ids = np.array(ids + list(range(mx + 1, mx + k0 + 1)))
        old = [str(s) for s in np.asarray(x.slab).ravel()]
        if getattr(x, "slab_null", True):
            res.slab = ["Study %s" % i for i in ids] + ["Filled %d" % j for j in range(1, k0 + 1)]
        else:
            res.slab = old + ["Filled %d" % j for j in range(1, k0 + 1)]
        res.slab_null = False
    else:
        res = copy.copy(x)
        res.fill = np.zeros(k, dtype=bool)
    res.k0 = k0
    res.se_k0 = se_k0
    res.side = side
    res.k0_est = estimator
    res.k_all = x.k_all + k0
    if estimator == "R0":
        mm = np.arange(-1, k0)
        res.p_k0 = 1 - float(np.sum([math.comb(int(0 + t + 1), int(t + 1)) * 0.5 ** (0 + t + 2) for t in mm]))
    else:
        res.p_k0 = float("nan")
    res.__class__ = RmaUniTrimfill
    return res


# ----------------------------------------------------------------------------------------------------------
# regtest
# ----------------------------------------------------------------------------------------------------------

def _lm_wls(X, y, w):
    """lm(y ~ 0 + X, weights = w): coefficient table, df and the residuals, by R's own arithmetic (_rlm.lm_wfit: LINPACK dqrdc2 / dqrsl and chol2inv, as lm.wfit and
    summary.lm do; full-rank X only)."""
    from . import _rlm
    f = _rlm.lm_wfit(X, y, w)
    b, se, t, df = f["coef"], f["se"], f["t"], f["df"]
    if df == 0:     # R: summary(lm) has 0 residual df, so the standard errors, statistics and p-values are NaN
        nan = np.full(len(b), np.nan)
        return b, nan, nan, nan, df, f["residuals"]
    with np.errstate(all="ignore"):      # R: summary.lm()'s check of the residual variance against the fitted values
        fv = np.asarray(y, dtype=float) - f["residuals"]
        resvar = np.float64(np.sum(np.asarray(w, dtype=float) * f["residuals"] ** 2)) / df
        if np.isfinite(resvar) and resvar < (np.mean(fv) ** 2 + (np.var(fv, ddof=1) if len(fv) > 1 else np.nan)) * 1e-30:
            warnings.warn("essentially perfect fit: summary may be unreliable", MetaforWarning, stacklevel=3)
    p = 2 * _sp_stats.t.sf(np.abs(t), df)
    return b, se, t, p, df, f["residuals"]


def _lm_effects(X, y, w):
    """R: lm(y ~ 0 + X, weights = w)$effects, that is t(Q) %*% (sqrt(w) * y) from LINPACK's dqrdc2 / dqrsl as lm.fit() calls
    them (full-rank X, so no column is moved).  dqrdc2 applies no Householder step to the last column of a square
    system (k equal to p), so the last element keeps the sign R's own arithmetic gives it."""
    from . import _rlm
    sw = np.sqrt(np.asarray(w, dtype=float))
    A = np.asfortranarray(np.array(X, dtype=float) * sw[:, None])
    qraux, _jpvt, rank = _rlm._dqrdc2(A, 1e-7)
    return _rlm._dqrsl(A, qraux, rank, np.array(y, dtype=float) * sw)[0]


def _lm_rank(X):
    """Rank of X as R's lm(y ~ 0 + X) finds it: LINPACK dqrdc2 with tol = 1e-7, which compares the norm of each column
    after removal of the earlier ones with its own norm, so the scale of a column does not matter."""
    from . import _rlm
    X = np.array(X, dtype=float, order="F")
    if X.size == 0:
        return 0
    if not np.all(np.isfinite(X)):
        raise ValueError("NA/NaN/Inf in 'x'")        # R: lm.fit()
    return int(_rlm._dqrdc2(X, 1e-7)[2])


def _lm_rank_deficient(X, y):
    q, r = np.linalg.qr(X)
    return bool(np.any(np.abs(np.diag(r)) < 1e-7 * np.max(np.abs(np.diag(r))) if X.shape[1] else False))


def _stored_digits(x, digits):
    from .tr_r_style_printing_of_bias_heterogeneity_influence_results import stored_digits
    return stored_digits(x, digits, _is_rma(x))


def regtest(x, vi=None, sei=None, ni=None, model="rma", predictor="sei", ret_fit=False, digits=None, data=None,
            subset=None, **ddd):
    """Regression test for funnel plot asymmetry (Egger-type tests).

    Tests whether the effect size estimates are related to a chosen predictor (typically the
    standard error); a relationship implies funnel plot asymmetry, which may indicate publication
    bias. R: ``regtest()``.

    Parameters
    ----------
    x : array_like or RmaUni
        Effect size estimates, or a fitted model from :func:`rma`. If the model already includes
        moderators, the predictor is added to them, so asymmetry is tested after accounting for
        those moderators.
    vi : array_like or None, default None
        Sampling variances. Ignored (with a warning) when ``x`` is a model.
    sei : array_like or None, default None
        Standard errors (only one of ``vi`` and ``sei`` is needed). Ignored when ``x`` is a model.
    ni : array_like or None, default None
        Sample sizes; only needed when a sample-size-based predictor is used.
    model : {"rma", "lm"}, default "rma"
        "rma" fits a fixed- or mixed-effects meta-regression model; "lm" fits a weighted
        regression with a multiplicative dispersion term.
    predictor : {"sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv"}, default "sei"
        Predictor: standard error, sampling variance, sample size, inverse sample size, square
        root of the sample size, or inverse square root of the sample size.
    ret_fit : bool, default False
        Whether to also return the full fitted model (attribute ``fit``).
    digits : int or None, default None
        Number of decimal places used when printing.
    data : dict or data frame, optional
        Data in which column names given for ``x``, ``vi``, ``sei``, ``ni`` and ``subset`` are looked up
        (R: ``data``).
    subset : array_like or str, optional
        Studies to include (a boolean mask, 1-based positions, or negative positions to drop), or the
        name of such a column in ``data``. Only used with vector input; ignored with a warning when
        ``x`` is a model (R: ``subset``).
    **ddd
        Further arguments passed to the model fit: ``level``, ``method`` and ``test`` (for
        ``model="rma"`` with a vector input; when ``x`` is a model these are taken from it). Any
        other argument is disregarded with a warning, as in R.

    Returns
    -------
    BiasResult
        Object with attributes ``model``, ``predictor``, ``zval`` (the test statistic; a t value
        when the t-test is used), ``pval``, ``dfs``, ``method``, ``est`` and ``ci_lb``/``ci_ub`` (the intercept,
        a "limit estimate" of the pooled effect under infinite precision, to be interpreted
        cautiously) and ``fit`` (always kept, as in R; ``ret_fit`` only controls whether it is printed).

    Notes
    -----
    The effect size measure is whatever was used to obtain the estimates. The regression tests
    differ in the model, predictor and effect size measure used (Egger et al., 1997; Sterne and
    Egger, 2005; Peters et al., 2006; Macaskill et al., 2001).

    References
    ----------
    Egger, M., Davey Smith, G., Schneider, M. and Minder, C. (1997). Bias in meta-analysis
    detected by a simple, graphical test. BMJ, 315, 629-634.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
    >>> vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
    >>> res = mf.rma(yi, vi)
    >>> rt = mf.regtest(res)
    >>> round(float(rt.zval), 4), round(float(rt.pval), 4)
    (2.5175, 0.0118)
    >>> rt2 = mf.regtest(yi, vi=vi, model="lm")
    >>> round(float(rt2.pval), 4)  # doctest: +ELLIPSIS
    0.0...

    See Also
    --------
    ranktest, trimfill, funnel
    
    """
    dstore = _stored_digits(x, digits)
    _chkdots(ddd.keys(), ("level", "method", "test"))
    vi_arg = vi
    # R (default method): if (is.null(ni)) ni <- attr(yi, "ni"); rma.uni() then also finds 'measure' and 'slab' on yi
    yi_at = {} if _is_rma(x) else yi_attributes(x, data)
    ni_attr = yi_at.get("ni") if ni is None else None
    x, vi, sei, ni_d = _data_cols(data, x, vi, sei, ni)
    ni = ni_d
    models = ["lm", "rma"]
    mm = [s for s in models if s == model] or [s for s in models if s.startswith(model)]
    if len(mm) != 1:
        raise ValueError("'arg' should be one of “lm”, “rma”")
    model = mm[0]
    preds = ["sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv"]
    pm = [s for s in preds if s == predictor] or [s for s in preds if s.startswith(predictor)]
    if len(pm) != 1:
        raise ValueError("'arg' should be one of “sei”, “vi”, “ni”, “ninv”, “sqrtni”, “sqrtninv”")
    predictor = pm[0]
    if _is_rma(x):
        _chkclass(x, must="rma", notav=("robust.rma", "rma.glmm", "rma.mv", "rma.ls", "rma.gen", "rma.uni.selmodel"))
        if x.yi is None or x.vi is None:
            raise ValueError("Information needed to carry out the test is not available in the model object.")
        if vi is not None or sei is not None or subset is not None:
            warnings.warn("Arguments 'vi', 'sei', and 'subset' ignored when 'x' is a model object.", MetaforWarning)
        yi = np.array(x.yi, dtype=float)
        vi_ = np.array(x.vi, dtype=float)
        if ni is None:
            ni_ = None if getattr(x, "ni", None) is None else np.array(x.ni, dtype=float)
        else:
            ni_ = _vec(ni)
            if len(ni_) != x.k_all:
                raise ValueError("Length of the variable specified via 'ni' (%d) does not correspond to the size of the original dataset (%d)." % (len(ni_), x.k_all))
            sub = getattr(x, "subset", None)   # R: ni <- .getsubset(ni, x$subset)
            if sub is not None:
                ni_ = ni_[np.asarray(sub, dtype=bool)]
            ni_ = ni_[np.asarray(x.not_na_yivi if isinstance(x, RmaMh) else x.not_na, dtype=bool)]
        k = len(yi)
        p = x.p
        X = np.ones((k, 1)) if isinstance(x, RmaMh) else np.array(x.X, dtype=float)
        level = ddd.get("level", x.level)
        level = _level(level) if "level" in ddd else x.level
        method = ddd.get("method", x.method)
        test = ddd.get("test", x.test)
        weights = x.weights if not isinstance(x, RmaMh) else None
        weighted = x.weighted
        tau2 = float(np.ravel(x.tau2)[0]) if getattr(x, "tau2_fix", False) else None
        control = getattr(x, "control", {})
        vi = vi_
        ni = ni_
        # R: yi <- x$yi keeps attr(yi, "ni") (the model's ni), which rma.uni() then stores as fit$ni
        fit_ni = None if getattr(x, "ni", None) is None else np.array(x.ni, dtype=float)
        if fit_ni is not None and len(fit_ni) != k:
            fit_ni = None
        yi_at = {"measure": x.measure}      # R: also on x$yi
    else:
        yi, vi_ = _raw_inputs(x, vi, sei)
        level = _level(ddd["level"]) if "level" in ddd else 0.05
        k = len(yi)
        if vi_ is None:
            raise ValueError("Must specify the 'vi' or 'sei' argument.")
        if len(vi_) != k:
            raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")
        ni_ = None if ni is None else _vec(ni)
        if ni_ is not None and len(ni_) != k:
            raise ValueError("Length of 'yi' and 'ni' are not the same.")
        if ni_ is None and ni_attr is not None and len(ni_attr) == k:
            ni_ = ni_attr
        _chkviarg(vi_arg)   # R: .chkviarg(mf$vi) (only a column name can be checked)
        # R: attr(yi, "ni") <- ni; a subset or the removal of missing values (yi[not.na]) drops the attribute, so
        # the refit has fit$ni only when neither happened
        fit_ni = ni_
        yi, vi_, ni_ = _apply_subset(_subset_arg(subset, data), k, yi, vi_, ni_)
        k_sub = len(yi)
        yi, vi_, ni_, _ = _na_omit(yi, vi_, ni_, suffix=" from the test.")
        if subset is not None or len(yi) != k_sub:
            fit_ni, yi_at = None, {}
        vi, ni = vi_, ni_
        p = 1
        k = len(yi)
        X = np.ones((k, 1))
        method = ddd.get("method", "REML")
        test = ddd.get("test", "z")
        weights, weighted, tau2, control = None, True, None, {}
    # R: colnames(X); "ni" is also the name R gives the column for "sqrtni" and "sqrtninv"
    xnames = (list(x.X_names) if _is_rma(x) and not isinstance(x, RmaMh) else [""]) + \
        [{"sqrtni": "ni", "sqrtninv": "ni"}.get(predictor, predictor)]
    if predictor == "sei":
        with np.errstate(invalid="ignore"):
            sei_x = np.sqrt(vi)
        if np.any(np.isnan(sei_x) & ~np.isnan(vi)):     # R: sqrt() of a negative sampling variance
            warnings.warn("NaNs produced", MetaforWarning)
        X = np.column_stack([X, sei_x])
    if predictor == "vi":
        X = np.column_stack([X, vi])
    if predictor in ("ni", "ninv", "sqrtni", "sqrtninv"):
        if ni is None:
            raise ValueError("No sample size information available to use this predictor.")
        f = {"ni": lambda v: v, "ninv": lambda v: 1 / v, "sqrtni": np.sqrt, "sqrtninv": lambda v: 1 / np.sqrt(v)}[predictor]
        with np.errstate(invalid="ignore", divide="ignore"):
            ni_x = f(ni)
        if np.any(np.isnan(ni_x) & ~np.isnan(ni)):       # R: sqrt() of a negative sample size
            warnings.warn("NaNs produced", MetaforWarning)
        X = np.column_stack([X, ni_x])
    if np.any(np.isnan(X)):
        # R: lm() and the refit of the model omit studies with a missing value in the model matrix
        bad = np.isnan(X).any(axis=1)
        keep = ~bad
        if model == "rma":
            warnings.warn("%d %s with NAs omitted from model fitting." % (int(bad.sum()), "studies" if bad.sum() > 1 else "study"), MetaforWarning)
        X, yi, vi = X[keep], yi[keep], vi[keep]
        if fit_ni is not None:      # R: rma.uni() drops the same studies from its ni
            fit_ni = fit_ni[keep]
        if weights is not None and np.ndim(weights) == 1 and len(weights) == len(keep):
            weights = np.asarray(weights)[keep]
        k = len(yi)
    if _lm_rank(X) < X.shape[1]:
        raise ValueError("Model matrix no longer of full rank after addition of predictor. Cannot fit model.")
    if model == "rma":
        if isinstance(x, RmaMh):  # R: tau2=ifelse(x$tau2.fix, ...) is logical(0) for rma.mh / rma.peto
            raise ValueError("Argument 'tau2' must be a scalar.")
        # R: the columns keep their names (those of x$X, then the name of the predictor), so coef(fit) is named
        rnames = [n or "intrcpt" for n in xnames]   # (a model with a moderator called like the predictor: no names)
        fit_args = dict(weights=weights, mods=dict(zip(rnames, X.T)) if len(set(rnames)) == len(rnames) else X,
                        intercept=False, method=method, weighted=weighted, test=test, level=level, tau2=tau2,
                        control=control, **({} if fit_ni is None else {"ni": fit_ni}))
        # 'measure' goes along on yi, as in R (given as the argument, it would also change the default of 'add')
        yi_fit = yi if yi_at.get("measure") is None else AttrArray(yi, {"measure": [yi_at["measure"]]})
        if yi_at.get("slab") is not None and len(yi_at["slab"]) == k:
            fit_args["slab"] = yi_at["slab"]
        try:
            fit = _fit_loud(yi_fit, vi, **fit_args)
        except ZeroDivisionError:     # pseudo R^2 with a zero total sum of squares (all yi equal): R gives NaN, not an error
            fit = _fit(yi_fit, vi, skipr2=True, **fit_args)
        zval = float(fit.zval[p])
        pval = float(fit.pval[p])
        ddf = fit.ddf
    else:
        b, se, t, pv, df, resid = _lm_wls(X, yi, 1 / vi)
        fit = dict(coef=b, se=se, t=t, p=pv, df=df)
        # the parts of R's lm object: R names the coefficients "X" + column name (lm(yi ~ 0 + X, weights=1/vi))
        cn = ["X" + n for n in xnames]
        fitted = yi - resid       # R: z$fitted.values <- y - z$residuals
        fit.update(coefficients=dict(zip(cn, b)), residuals=resid, fitted_values=fitted,
                   effects=_lm_effects(X, yi, 1 / vi), weights=1 / vi, rank=X.shape[1], df_residual=df,
                   coef_names=cn)
        zval, pval, ddf = float(t[p]), float(pv[p]), df
    est = ci_lb = ci_ub = None
    int_col = bool(np.all(np.abs(X[:, 0] - 1) < 1e-08))
    if predictor in ("sei", "vi", "ninv", "sqrtninv") and p == 1 and int_col:
        if model == "lm":
            est = float(fit["coef"][0])
            q = _qt_exact(level / 2, ddf, lower_tail=False)
            ci_lb = est - q * float(fit["se"][0])
            ci_ub = est + q * float(fit["se"][0])
        else:
            est = float(fit.beta[0])
            ci_lb = float(fit.ci_lb[0])
            ci_ub = float(fit.ci_ub[0])
    return BiasResult("regtest", model=model, predictor=predictor, zval=zval, pval=pval, dfs=ddf, ddf=ddf,
                    method=getattr(fit, "method", None) if model == "rma" else None, digits=dstore,
                    ret_fit=ret_fit, fit=fit, est=est, ci_lb=ci_lb, ci_ub=ci_ub)


# ----------------------------------------------------------------------------------------------------------
# ranktest (Kendall's tau as in R's cor.test)
# ----------------------------------------------------------------------------------------------------------

def _ckendall_cdf(q, n):
    """R: pkendall(q, n) (nmath/kendall.c): P(T <= q) from the exact null counts, in doubles."""
    # number of permutations of 1..n with exactly j inversions (j = 0..n(n-1)/2), by the standard DP
    top = n * (n - 1) // 2
    cnt = np.zeros(top + 1)
    cnt[0] = 1.0
    for m in range(2, n + 1):
        new = np.zeros(top + 1)
        csum = np.cumsum(cnt)
        for j in range(top + 1):
            lo = j - (m - 1)
            new[j] = csum[j] - (csum[lo - 1] if lo > 0 else 0.0)
        cnt = new
    gam = math.gamma(n + 1) if n < 171 else float("inf")
    q = math.floor(q + 1e-7)
    if q < 0:
        return 0.0
    if q > top:
        return 1.0
    return float(np.sum(cnt[: int(q) + 1]) / gam)


def _kendall_test(x, y, exact=True):
    """cor.test(x, y, method = "kendall", exact = exact) two-sided: (tau, p.value)."""
    ok = ~(np.isnan(x) | np.isnan(y))  # cor.test: complete.cases(x, y)
    x, y = x[ok], y[ok]
    n = len(x)
    if n < 2:
        raise ValueError("not enough finite observations")
    ties_x = len(np.unique(x)) != n
    ties_y = len(np.unique(y)) != n
    TIES = ties_x or ties_y
    dx = np.sign(x[:, None] - x[None, :])
    dy = np.sign(y[:, None] - y[None, :])
    num = float(np.sum(dx * dy))
    den = math.sqrt(float(np.sum(dx * dx)) * float(np.sum(dy * dy)))
    r = num / den if den > 0 else float("nan")
    if not math.isfinite(r):
        return float("nan"), float("nan")
    if exact is None:
        exact = n < 50
    if exact and not TIES:
        q = round((r + 1) * n * (n - 1) / 4)
        if q > n * (n - 1) / 4:
            p = 1 - _ckendall_cdf(q - 1, n)
        else:
            p = _ckendall_cdf(q, n)
        pval = min(2 * p, 1)
    else:
        def tie_counts(v):
            _, c = np.unique(v, return_counts=True)
            return c[c > 1].astype(float)  # table(v[duplicated(v)]) + 1 over the tied values
        xt = tie_counts(x)
        yt = tie_counts(y)
        T0 = n * (n - 1) / 2
        T1 = float(np.sum(xt * (xt - 1))) / 2
        T2 = float(np.sum(yt * (yt - 1))) / 2
        S = r * math.sqrt((T0 - T1) * (T0 - T2))
        v0 = n * (n - 1) * (2 * n + 5)
        vt = float(np.sum(xt * (xt - 1) * (2 * xt + 5)))
        vu = float(np.sum(yt * (yt - 1) * (2 * yt + 5)))
        v1 = float(np.sum(xt * (xt - 1))) * float(np.sum(yt * (yt - 1)))
        v2 = float(np.sum(xt * (xt - 1) * (xt - 2))) * float(np.sum(yt * (yt - 1) * (yt - 2)))
        with np.errstate(all="ignore"):     # R: 0/0 is NaN at n = 2 (no error)
            var_S = float((v0 - vt - vu) / 18 + v1 / (2 * n * (n - 1)) + np.float64(v2) / (9 * n * (n - 1) * (n - 2)))
            z = float(np.float64(S) / np.sqrt(np.float64(var_S)))
        pval = 2 * min(_sp_stats.norm.cdf(z), _sp_stats.norm.sf(z))
    return r, pval


def ranktest(x, vi=None, sei=None, digits=None, data=None, subset=None, **ddd):
    """Rank correlation test for funnel plot asymmetry (Begg and Mazumdar).

    Tests whether the effect size estimates and their sampling variances are correlated
    (Kendall's tau); a high correlation indicates funnel plot asymmetry, which may result from
    publication bias. R: ``ranktest()``.

    Parameters
    ----------
    x : array_like or RmaUni
        Effect size estimates, or a fitted model from :func:`rma` without moderators.
    vi : array_like or None, default None
        Sampling variances. Ignored (with a warning) when ``x`` is a model.
    sei : array_like or None, default None
        Standard errors (only one of ``vi`` and ``sei`` is needed).
    digits : int or None, default None
        Number of decimal places used when printing.
    data : dict or data frame, optional
        Data in which column names given for ``x``, ``vi``, ``sei`` and ``subset`` are looked up (R: ``data``).
    subset : array_like or str, optional
        Studies to include (a boolean mask, 1-based positions, or negative positions to drop), or the
        name of such a column in ``data``. Only used with vector input; ignored with a warning when
        ``x`` is a model (R: ``subset``).
    **ddd
        Further arguments; ``exact`` (bool, default True) selects the exact p-value of
        Kendall's test when there are no ties. Any other argument is disregarded with a warning,
        as in R.

    Returns
    -------
    BiasResult
        Object with attributes ``tau`` (Kendall's rank correlation) and ``pval``.

    References
    ----------
    Begg, C. B. and Mazumdar, M. (1994). Operating characteristics of a rank correlation test
    for publication bias. Biometrics, 50, 1088-1101.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
    >>> vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
    >>> res = mf.rma(yi, vi)
    >>> rk = mf.ranktest(res)
    >>> round(float(rk.tau), 4), round(float(rk.pval), 4)
    (0.6, 0.0167)

    See Also
    --------
    regtest, trimfill
    
    """
    dstore = _stored_digits(x, digits)
    _chkdots(ddd.keys(), ("exact",))
    vi_arg = vi
    x, vi, sei, ni_d = _data_cols(data, x, vi, sei, None)
    exact = ddd.get("exact", True)
    if _is_rma(x):
        if x.yi is None or x.vi is None:
            raise ValueError("Information needed to carry out the test is not available in the model object.")
        if vi is not None or sei is not None or subset is not None:
            warnings.warn("Arguments 'vi', 'sei', and 'subset' ignored when 'x' is a model object.", MetaforWarning)
        if not x.int_only:
            raise ValueError("Test only applicable to models without moderators.")
        yi = np.array(x.yi, dtype=float)
        vi_ = np.array(x.vi, dtype=float)
    else:
        yi, vi_ = _raw_inputs(x, vi, sei)
        if vi_ is None:
            raise ValueError("Must specify the 'vi' or 'sei' argument.")
        if len(yi) != len(vi_):
            raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")
        _chkviarg(vi_arg)   # R: .chkviarg(mf$vi) (only a column name can be checked)
        yi, vi_ = _apply_subset(_subset_arg(subset, data), len(yi), yi, vi_)
        yi, vi_, _, _ = _na_omit(yi, vi_)
    with np.errstate(all="ignore"):               # R's arithmetic: 1/0 is Inf and Inf/Inf is NaN without a message
        wi = 1 / vi_
        theta = _wmean(yi, wi)
        vb = 1 / np.float64(np.sum(wi))
        vi_star = vi_ - vb
        if np.any(vi_star < 0):
            warnings.warn("NaNs produced", MetaforWarning, stacklevel=2)      # R: sqrt(vi.star)
        yi_star = (yi - theta) / np.sqrt(vi_star)
    tau, pval = _kendall_test(yi_star, vi_, exact=exact)
    if math.isnan(pval):
        tau, pval = _kendall_test(yi_star, vi_, exact=False)
    return BiasResult("ranktest", tau=tau, pval=pval, digits=dstore)


# ----------------------------------------------------------------------------------------------------------
# fsn
# ----------------------------------------------------------------------------------------------------------

def _rnd_fsn(v):
    if math.isfinite(v) and abs(v - round(v)) >= _EPS ** 0.5:
        return float(math.ceil(v))
    return float(round(v)) if math.isfinite(v) else v


def _fsn_fisher(fsnum, pi, alpha):
    k = len(pi)
    X2 = -2 * float(np.sum(np.log(np.concatenate([pi, np.full(int(fsnum), 0.5)]))))
    if k + int(fsnum) == 0:      # R: pchisq(x, df = 0, lower.tail = FALSE) is 1 for x <= 0 and 0 otherwise
        return (1.0 if X2 <= 0 else 0.0) - alpha
    return float(_sp_stats.chi2.sf(X2, df=2 * (k + int(fsnum)))) - alpha


def _fsn_scale(v, k):
    if k == 0:
        return v
    if k == 1:
        return np.zeros(1)
    return (v - v.mean()) / v.std(ddof=1)


def _fsn_gen(fsnum, yi, vi, vt, est, tau2, tau2fix, test, weighted, target, alpha, exact, method, mumiss,
             upperint, maxint, verbose=False, newest=False):
    fsnum = math.floor(fsnum)
    if fsnum > maxint:
        fsnum = maxint
    fsnum = int(fsnum)
    filler = _fsn_scale(np.linspace(-1.0, 1.0, fsnum), fsnum) if fsnum >= 2 else _fsn_scale(np.zeros(fsnum), fsnum)
    yinew = np.concatenate([yi, filler * math.sqrt(vt + tau2) + mumiss])
    vinew = np.concatenate([vi, np.full(fsnum, vt)])
    k = len(yi)
    est_fsn = tau2_fsn = pval_fsn = None
    if (exact and fsnum <= 5000):
        tmp = _fit(yinew, vinew, method=method, tau2=tau2fix, test=test, weighted=weighted)
        est_fsn = float(tmp.beta[0])
        tau2_fsn = float(np.ravel(tmp.tau2)[0])
        pval_fsn = float(tmp.pval[0])
        if target is None and mumiss != 0 and np.sign(est_fsn) == np.sign(mumiss):
            pval_fsn = 1.0
    else:
        if method in ("FE", "EE", "CE"):
            tau2_fsn = 0.0
        else:
            est_fsn = (k * est + fsnum * mumiss) / (k + fsnum)
            if tau2fix is None:
                tau2_fsn = ((k - 1) * tau2 + max(0, (fsnum - 1)) * tau2 + k * (est - est_fsn) ** 2 + fsnum * (mumiss - est_fsn) ** 2) / (k + fsnum - 1)
                if target is None:
                    tau2_fsn = max(0.0, tau2_fsn)
            else:
                tau2_fsn = tau2
        if weighted:
            est_fsn = float(np.sum(yinew / (vinew + tau2_fsn)) / np.sum(1 / (vinew + tau2_fsn)))
            zval_new = est_fsn / math.sqrt(1 / (float(np.sum(1 / (vi + tau2_fsn))) + fsnum / (vt + tau2_fsn)))
        else:
            est_fsn = float(np.mean(yinew))
            zval_new = (k + fsnum) * est_fsn / math.sqrt(float(np.sum(vi + tau2_fsn)) + fsnum * (vt + tau2_fsn))
        pval_fsn = 2 * float(_sp_stats.norm.sf(abs(zval_new)))
        if target is None and mumiss != 0 and np.sign(est_fsn * mumiss) == 1:
            pval_fsn = 1.0
    if newest:
        return dict(est_fsn=est_fsn, tau2_fsn=tau2_fsn, pval_fsn=pval_fsn)
    if target is None:
        diff = 0.0 if fsnum == maxint else pval_fsn - alpha
    else:
        diff = 0.0 if fsnum == maxint else est_fsn - target
    return diff


def fsn(x, vi=None, sei=None, type=None, alpha=0.05, target=None, method=None, exact=False, verbose=False,
        digits=None, data=None, subset=None, **ddd):
    """Fail-safe N (file drawer analysis).

    Computes the minimum number of studies averaging null results that would have to be added
    to the observed studies to overturn the conclusion of a meta-analysis (Rosenthal, Orwin,
    Rosenberg, or a general method). R: ``fsn()``.

    The fail-safe N is not an estimate of the number of missing studies; it only says how many
    studies would have to be hiding in file drawers for the finding to change.

    Parameters
    ----------
    x : array_like or RmaUni
        Effect size estimates, or a fitted model from :func:`rma` without moderators (then
        ``type="General"`` is used).
    vi : array_like or None, default None
        Sampling variances. Ignored (with a warning) when ``x`` is a model.
    sei : array_like or None, default None
        Standard errors (only one of ``vi`` and ``sei`` is needed).
    type : {"Rosenthal", "Orwin", "Rosenberg", "General"} or None, default None
        Method. If None, "Rosenthal" for a vector input and "General" for a model. Rosenthal
        reduces the one-tailed combined p-value (Stouffer's method) to ``alpha``; Orwin reduces
        the (weighted if ``vi`` is given) average to ``target``; Rosenberg reduces the p-value
        of the equal-effects pooled estimate to ``alpha``; "General" does either for a chosen
        model (``method``).
    alpha : float, default 0.05
        Target significance level (Rosenthal, Rosenberg, General).
    target : float or None, default None
        Target pooled estimate (Orwin, General). For Orwin the default is half the average
        estimate, which is arbitrary; set it to a practically irrelevant value. A target with
        the opposite sign to the observed average is sign-flipped.
    method : str or None, default None
        Model fitting method for ``type="General"`` (for example "REML" or "EE"). Default is
        "REML" or the method of the fitted model.
    exact : bool, default False
        For ``type="General"``, use exact (slower) instead of approximate (faster) calculations.
    verbose : bool, default False
        Whether to print progress of the calculations for ``type="General"``.
    digits : int or None, default None
        Number of decimal places used when printing.
    data : dict or data frame, optional
        Data in which column names given for ``x``, ``vi``, ``sei`` and ``subset`` are looked up (R: ``data``).
    subset : array_like or str, optional
        Studies to include (a boolean mask, 1-based positions, or negative positions to drop), or the
        name of such a column in ``data``. Only used with vector input; ignored with a warning when
        ``x`` is a model (R: ``subset``).
    **ddd
        Further arguments, for example ``pool`` ("stouffer" or "fisher", default "stouffer")
        and ``interval``/``tol``/``maxiter`` for the root search. Any argument R does not know
        here is disregarded with a warning, as in R.

    Returns
    -------
    BiasResult
        Object with attributes ``type``, ``fsnum`` (the fail-safe N), ``pval``, ``alpha``,
        ``target``, ``meanes`` (average estimate, Orwin) and, for ``type="General"``, ``est``,
        ``tau2`` and ``method``.

    Notes
    -----
    If the observed result is already non-significant (or already below the target), the
    fail-safe N is zero. For ``type="General"`` values above 10^7 are reported as ">1e+07".

    References
    ----------
    Rosenthal, R. (1979). The file drawer problem and tolerance for null results.
    Psychological Bulletin, 86, 638-641.

    Orwin, R. G. (1983). A fail-safe N for effect size in meta-analysis. Journal of Educational
    Statistics, 8, 157-159.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
    >>> vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
    >>> res = mf.rma(yi, vi)
    >>> mf.fsn(yi, vi).fsnum
    158.0
    >>> mf.fsn(yi, vi, type="Orwin", target=0.1).fsnum
    30.0
    >>> mf.fsn(res).type
    'General'

    See Also
    --------
    trimfill, regtest, tes
    
    """
    dstore = _stored_digits(x, digits)
    _chkdots(ddd.keys(), ("pool", "mumiss", "interval", "maxint", "tol", "maxiter", "tau2", "test", "weighted"))
    vi_arg = vi
    yi_at = {} if _is_rma(x) else yi_attributes(x, data)
    x, vi, sei, ni_d = _data_cols(data, x, vi, sei, None)
    pool = ddd.get("pool", "stouffer")
    if "pool" in ddd:
        pl = [s for s in ("stouffer", "fisher") if s.startswith(str(pool).lower())]
        if len(pl) != 1:
            raise ValueError("'arg' should be one of “stouffer”, “fisher”")
        pool = pl[0]
    mumiss = ddd.get("mumiss", 0)
    maxint = ddd.get("maxint", 10 ** 7)
    tol = ddd.get("tol", _EPS ** 0.25)
    maxiter = ddd.get("maxiter", 1000)
    est = tau2 = pval = float("nan")
    est_fsn = tau2_fsn = pval_fsn = float("nan")
    ub_sign = ""
    tau2fix = None
    is_model = _is_rma(x)
    yi_measure = (x.measure if is_model else yi_at.get("measure")) or "GEN"
    if is_model:
        _chkclass(x, must="rma", notav=("robust.rma", "rma.glmm", "rma.mv", "rma.ls", "rma.gen", "rma.uni.selmodel"))
        if not x.int_only:
            raise ValueError("Method only applicable to models without moderators.")
        if type is not None and type != "General":
            warnings.warn("Setting type='General' when using fsn() on a model object.", MetaforWarning)
        type = "General"
        if getattr(x, "weights", None) is not None:
            raise ValueError("Cannot use function on models with custom weights.")
        if vi is not None or sei is not None or subset is not None:
            warnings.warn("Arguments 'vi', 'sei', and 'subset' ignored when 'x' is a model object.", MetaforWarning)
        yi = np.array(x.yi, dtype=float)
        vi_ = np.array(x.vi, dtype=float)
    else:
        if np.ndim(x) == 0 or isinstance(x, (str, dict)):
            raise ValueError("Argument 'x' must be a vector with estimates or an 'rma' model object.")
        if type is None:
            type = "Rosenthal"
        opts = ["rosenthal", "binomial", "orwin", "rosenberg", "general"]
        hits = [o for o in opts if o.startswith(str(type).lower())]  # grep(tolower(type), type.options): regex, substring
        import re
        hits = [o for o in opts if re.search(str(type).lower(), o)]
        if not hits:
            raise ValueError("Unknown 'type' specified.")
        type = hits[0][0].upper() + hits[0][1:]
        if np.asarray(x).dtype.kind not in "biuf":
            raise ValueError("The object/variable specified for the 'x' argument is not numeric.")
        yi = _vec(x)
        vi_ = None if vi is None else _vec(vi)
        if vi_ is None and sei is not None:
            vi_ = _vec(sei) ** 2
        if type in ("Rosenthal", "Rosenberg", "General") and vi_ is None:
            raise ValueError("Must specify the 'vi' or 'sei' argument.")
        if type == "Orwin":
            w = ddd.get("weighted", None)
            if w is True and vi_ is None:
                raise ValueError("Must specify the 'vi' or 'sei' argument.")
            if w is False:
                vi_ = np.array([1.0])
            if w is None and vi_ is None:
                vi_ = np.array([1.0])
        if len(vi_) == 1 and len(yi) > 1:
            vi_ = np.repeat(vi_, len(yi))
        if len(yi) != len(vi_):
            raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")
        _chkviarg(vi_arg)   # R: .chkviarg(mf$vi) (only a column name can be checked)
        k_all = len(yi)
        yi, vi_ = _apply_subset(_subset_arg(subset, data), len(yi), yi, vi_)
        yi, vi_, _, _ = _na_omit(yi, vi_, suffix=".")
        if subset is not None or len(yi) != k_all:       # R: yi[...] drops the attributes
            yi_measure = "GEN"
    if np.any(vi_ <= 0):
        raise ValueError("Cannot use function when there are non-positive sampling variances in the data.")
    vi = vi_
    k = len(yi)
    if k == 1:
        raise ValueError("Stopped because k = 1.")
    interval = ddd.get("interval", (0, k * 50))
    qn = _sp_stats.norm
    if type == "Rosenthal" and pool == "stouffer":
        zi = yi / np.sqrt(vi)
        with np.errstate(invalid="ignore"):      # R: 0/0 is NaN when no study is left, and max(0, NaN) is NaN
            z_avg = abs(float(np.sum(zi) / np.sqrt(np.float64(k))))
        pval = float(qn.sf(z_avg))
        fsnum = _rmax(0, k * (z_avg / float(qn.isf(alpha))) ** 2 - k)
        fsnum = _rnd_fsn(fsnum)
        target = float("nan")
    if type == "Rosenthal" and pool == "fisher":
        zi = yi / np.sqrt(vi)
        pi = qn.sf(np.abs(zi))
        pval = _fsn_fisher(0, pi, 0)
        if pval >= alpha:
            fsnum = 0.0
        else:
            def ff(v):
                return _fsn_fisher(int(v) if v == int(v) else v, pi, alpha) if False else _fsn_fisher_c(v, pi, alpha)
            try:
                fsnum = uniroot_ext(ff, interval[0], interval[1], "upX", tol, maxiter)
            except ValueError:
                raise ValueError("Could not find fail-safe N using Fisher's method for pooling p-values.")
        fsnum = _rnd_fsn(fsnum)
        target = float("nan")
    if type == "Binomial":
        kpos = int(np.sum(yi > 0))
        pval = _binom_test(kpos, k, 0.5)
        if pval >= alpha:
            fsnum = 0.0
        else:
            pvalnew = pval
            fsnum = 0.0
            while pvalnew < alpha:
                fsnum += 2
                pvalnew = _binom_test(kpos + fsnum / 2, k + fsnum, 0.5)
        fsnum = _rnd_fsn(fsnum)
        target = float("nan")
    if type == "Orwin":
        wi = 1 / vi
        with np.errstate(invalid="ignore"):      # no study left: 0/0 is NaN as in R
            est = _wmean(yi, wi)
        if target is None:
            target = est / 2
        if target == 0:
            fsnum = float("inf")
        else:
            if math.isnan(np.sign(target)) or math.isnan(np.sign(est)):      # R: if (sign(target) != sign(est)) with NA
                raise ValueError("missing value where TRUE/FALSE needed")
            if np.sign(target) != np.sign(est):
                target = -1 * target
            fsnum = max(0, k * (est - target) / target)
        fsnum = _rnd_fsn(fsnum)
    if type == "Rosenberg":
        wi = 1 / vi
        with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)      # (numpy's "Mean of empty slice")
            est = _wmean(yi, wi)                 # R: NaN throughout when no study is left
            zval = float(est / np.sqrt(1 / np.sum(wi)))
            vt = float(1 / np.mean(1 / vi))
        pval = 2 * float(qn.sf(abs(zval)))
        fsnum = _rmax(0, ((float(np.sum(wi * yi)) / float(qn.isf(alpha / 2))) ** 2 - float(np.sum(wi))) * vt)
        fsnum = _rnd_fsn(fsnum)
        target = float("nan")
    if type == "General":
        if method is None:
            method = x.method if is_model else "REML"
        if is_model and isinstance(x, RmaMh):  # R: x$tau2.fix is NULL for rma.mh / rma.peto
            raise ValueError("invalid 'y' type in 'x && y'")
        if is_model and x.tau2_fix:
            tau2fix = float(np.ravel(x.tau2)[0])
        if ddd.get("tau2") is not None:
            tau2fix = ddd["tau2"]
        test = x.test if is_model else "z"
        if ddd.get("test") is not None:
            test = ddd["test"]
        if test != "z":
            exact = True
        weighted = x.weighted if is_model else True
        if ddd.get("weighted") is not None:
            weighted = bool(ddd["weighted"] is True)
        try:
            tmp = _fit_loud(yi, vi, method=method, tau2=tau2fix, test=test, weighted=weighted,   # R: try(rma(...))
                            measure=yi_measure)
        except Exception:
            raise ValueError("Could not fit random-effects model (use verbose=TRUE for more info).")
        vt = 1 / float(np.mean(1 / vi))
        est = float(tmp.beta[0])
        tau2 = float(np.ravel(tmp.tau2)[0])
        pval = float(tmp.pval[0])
        upperint = max(interval)
        gen = dict(yi=yi, vi=vi, vt=vt, est=est, tau2=tau2, tau2fix=tau2fix, test=test, weighted=weighted, alpha=alpha,
                   exact=exact, method=method, mumiss=mumiss, upperint=upperint, maxint=maxint)
        tmp2 = None
        if target is None:
            if pval >= alpha:
                fsnum = 0.0
            else:
                try:
                    fsnum = uniroot_ext(lambda v: _fsn_gen(v, target=None, **gen), interval[0], interval[1], "upX", tol, maxiter)
                except Exception:
                    raise ValueError("Could not find fail-safe N based on a random-effects model (use verbose=TRUE for more info).")
                if fsnum > maxint:
                    fsnum = maxint
                fsnum = _rnd_fsn(fsnum)
                tmp2 = _fsn_gen(fsnum, target=None, newest=True, **gen)
            target = float("nan")
        else:
            if np.sign(target) != np.sign(est):
                target = -1 * target
            if target == 0:
                fsnum = float("inf")
            elif abs(target) >= abs(est):
                fsnum = 0.0
            else:
                try:
                    fsnum = uniroot_ext(lambda v: _fsn_gen(v, target=target, **gen), interval[0], interval[1],
                                        "downX" if est > 0 else "upX", tol, maxiter)
                except Exception:
                    raise ValueError("Could not find fail-safe N based on a random-effects model (use verbose=TRUE for more info).")
                if fsnum > maxint:
                    fsnum = maxint
                fsnum = _rnd_fsn(fsnum)
                tmp2 = _fsn_gen(fsnum, target=target, newest=True, **gen)
        if fsnum == 0:
            est_fsn, tau2_fsn, pval_fsn = est, tau2, pval
        elif tmp2 is None:                        # target = 0: fsnum is Inf and R's tmp$est.fsn etc. are NULL
            est_fsn = tau2_fsn = pval_fsn = None
        else:
            est_fsn, tau2_fsn, pval_fsn = tmp2["est_fsn"], tmp2["tau2_fsn"], tmp2["pval_fsn"]
        if fsnum >= maxint:
            ub_sign = ">"
    return BiasResult("fsn", type=type, fsnum=fsnum, est=est, tau2=tau2, meanes=est, pval=pval, alpha=alpha, target=target,
                    method=method if type == "General" else None, est_fsn=est_fsn, tau2_fsn=tau2_fsn, pval_fsn=pval_fsn,
                    ub_sign=ub_sign, digits=dstore)


def _fsn_fisher_c(fsnum, pi, alpha):
    """R's .fsn.fisher() with a non-integer fsnum: rep(0.5, fsnum) truncates fsnum to an integer; df uses fsnum."""
    k = len(pi)
    n = int(fsnum)
    X2 = -2 * float(np.sum(np.log(np.concatenate([pi, np.full(n, 0.5)]))))
    return float(_sp_stats.chi2.sf(X2, df=2 * (k + fsnum))) - alpha


# ----------------------------------------------------------------------------------------------------------
# binom.test / prop.test (R's stats)
# ----------------------------------------------------------------------------------------------------------

def _binom_test(x, n, p, alternative="two.sided"):
    """R: binom.test(x, n, p, alternative)$p.value.

    scipy.stats.binomtest uses R's two-sided rule (relErr = 1 + 1e-7) and matches R 5.3-4 to ~1e-16
    (tests/test_base_functions_r.py). Like R, a non-integer x is an error.
    """
    if float(x) != int(x) or x < 0:
        raise ValueError("'x' must be nonnegative and integer")
    if not (isinstance(p, (int, float, np.floating)) and 0 <= p <= 1):   # R: binom.test(): p = NaN (vi = 0) is not in [0, 1]
        raise ValueError("'p' must be a single number between 0 and 1")
    return float(_sp_stats.binomtest(int(x), int(n), p, alternative=alternative.replace(".", "-")).pvalue)


def _prop_test(x, n, p, alternative, correct):
    if math.isnan(p):    # R: if (any((p <= 0) | (p >= 1))) is an if on NA
        raise ValueError("missing value where TRUE/FALSE needed")
    if not (0 < p < 1):
        raise ValueError("elements of 'p' must be in (0,1)")
    est = x / n
    yates = 0.5 if (correct) else 0.0
    delta = est - p
    yates = min(yates, abs(delta) / (1 / n))
    E = np.array([n * p, n * (1 - p)])
    obs = np.array([x, n - x])
    stat = float(np.sum((np.abs(obs - E) - yates) ** 2 / E))
    if alternative == "two.sided":
        pv = float(_sp_stats.chi2.sf(stat, 1))
    else:
        z = np.sign(est - p) * math.sqrt(stat)
        pv = float(_sp_stats.norm.cdf(z)) if alternative == "less" else float(_sp_stats.norm.sf(z))
    return stat, pv


# ----------------------------------------------------------------------------------------------------------
# tes
# ----------------------------------------------------------------------------------------------------------

def _tes_pow_r(theta, H0, sei, crit, alternative):
    """The power of each study by R's own pnorm() (nmath pnorm5), so that a p-value that sits exactly on 'tes.alpha'
    (one study, theta = H0) falls on the same side as in R."""
    from ._nmath_gamma import pnorm as _rpnorm
    mu = (np.asarray(theta, dtype=float) - H0) / sei
    out = np.empty(len(mu))
    for i, m in enumerate(mu):
        m = float(m)
        if alternative == "two.sided":
            out[i] = _rpnorm(crit, m, 1.0, False, False) + _rpnorm(-crit, m, 1.0, True, False)
        else:
            out[i] = _rpnorm(crit, m, 1.0, alternative != "greater", False)
    return out


def _tes_pow(theta, H0, sei, crit, alternative):
    mu = (np.asarray(theta, dtype=float) - H0) / sei
    if alternative == "two.sided":
        return _sp_stats.norm.sf(crit, loc=mu) + _sp_stats.norm.cdf(-crit, loc=mu)
    if alternative == "greater":
        return _sp_stats.norm.sf(crit, loc=mu)
    return _sp_stats.norm.cdf(crit, loc=mu)


def _integrate_quiet(f, lower, upper, rel_tol, subdivisions):
    """integrate(..., stop.on.error = FALSE)$value (QUADPACK qags)."""
    res = _sp_integrate.quad(f, lower, upper, epsabs=rel_tol, epsrel=rel_tol, limit=subdivisions, full_output=1)
    return res[0]


def _poisbin_pmf(pow_):
    pr = np.array([1.0])
    for pj in pow_:
        new = np.zeros(len(pr) + 1)
        new[:-1] += pr * (1 - pj)
        new[1:] += pr * pj
        pr = new
    return pr


def tes(x, vi=None, sei=None, H0=0, alternative="two.sided", alpha=0.05, theta=None, tau2=None, test=None,
        tes_alternative="greater", progbar=True, tes_alpha=0.10, digits=None, data=None, subset=None, **ddd):
    """Test of excess significance (Ioannidis and Trikalinos).

    Tests whether the observed number of significant studies, O, is greater than the number
    expected, E, given the power of the studies. An overabundance of significant results may
    suggest that the set of studies is not representative of all studies conducted. R: ``tes()``.

    Parameters
    ----------
    x : array_like or RmaUni
        Effect size estimates, or a fitted model from :func:`rma`.
    vi : array_like or None, default None
        Sampling variances. Ignored when ``x`` is a model.
    sei : array_like or None, default None
        Standard errors (only one of ``vi`` and ``sei`` is needed).
    H0 : float, default 0
        Value of the effect under the null hypothesis used to test each estimate (Wald-type
        z-test).
    alternative : {"two.sided", "greater", "less"}, default "two.sided"
        Sidedness of the tests of the individual estimates.
    alpha : float, default 0.05
        Alpha level for the tests of the individual estimates.
    theta : float or None, default None
        (Average) true effect under the alternative used to compute power. If None, the
        inverse-variance weighted average of the estimates, or the value from the model.
    tau2 : float or None, default None
        Heterogeneity of the true effects. If None, homogeneity is assumed, or the value is
        taken from the model. If positive, expected power is computed by integration.
    test : {"chi2", "binom", "exact"} or None, default None
        Test of excess significance. If None, an exact test (Francis, 2013) is used when
        the computation is small enough (at most 10^6 terms), otherwise a chi-square test.
    tes_alternative : {"greater", "two.sided", "less"}, default "greater"
        Sidedness of the test of excess significance. "greater" tests excess significance,
        "less" excess non-significance, "two.sided" inconsistency of O and E in either direction.
    progbar : bool, default True
        Whether to show a progress bar (exact test only).
    tes_alpha : float, default 0.10
        Alpha level of the test of excess significance, used to find the "limit estimate".
    digits : int or None, default None
        Number of decimal places used when printing.
    data : dict or data frame, optional
        Data in which column names given for ``x``, ``vi``, ``sei`` and ``subset`` are looked up (R: ``data``).
    subset : array_like or str, optional
        Studies to include (a boolean mask, 1-based positions, or negative positions to drop), or the
        name of such a column in ``data``. Only used with vector input; ignored when ``x`` is a model,
        as in R (R: ``subset``).
    **ddd
        Further arguments, for example ``correct`` (continuity correction for the chi-square
        test), ``find_lim`` (set False to skip the limit estimate), ``tau2_lb``,
        ``rel_tol`` and ``subdivisions``. Any other argument is disregarded with a warning, as in R.

    Returns
    -------
    BiasResult
        Object with attributes ``k``, ``O``, ``E``, ``OEratio``, ``test``, ``X2``, ``pval``,
        ``power`` (power of each study), ``sig`` (significance of each study), ``theta``,
        ``theta_lim`` (limit estimate: the value of ``theta`` for which the p-value equals
        ``tes_alpha``; NaN if not computable, for example if the p-value exceeds ``tes_alpha``
        even at ``theta = H0``).

    Notes
    -----
    Significance and power are based on Wald-type tests whatever the effect size measure, which
    is adequate unless within-study sample sizes are small. This is not a test for publication
    bias as such; its usefulness has been debated (see Francis, 2013 and the commentaries).

    References
    ----------
    Ioannidis, J. P. A. and Trikalinos, T. A. (2007). An exploratory test for an excess of
    significant findings. Clinical Trials, 4, 245-253.

    Francis, G. (2013). Replication, statistical consistency, and publication bias. Journal of
    Mathematical Psychology, 57, 153-169.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
    >>> vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
    >>> res = mf.rma(yi, vi)
    >>> te = mf.tes(res, progbar=False)
    >>> int(te.O), round(float(te.E), 4), te.test
    (6, 4.843, 'exact')
    >>> round(float(te.pval), 4)
    0.3214

    See Also
    --------
    fsn, regtest, trimfill
    
    """
    dstore = _stored_digits(x, digits)
    vi_arg = vi
    x, vi, sei, ni_d = _data_cols(data, x, vi, sei, None)
    def match(v, choices):
        m = [c for c in choices if c == v] or [c for c in choices if c.startswith(v)]
        if len(m) != 1:
            raise ValueError("'arg' should be one of " + ", ".join("“%s”" % c for c in choices))
        return m[0]
    alternative = match(alternative, ["two.sided", "greater", "less"])
    tes_alternative = match(tes_alternative, ["two.sided", "greater", "less"])
    if _is_rma(x):
        _chkclass(x, must="rma", notav=("rma.glmm", "rma.mv", "robust.rma", "rma.ls", "rma.gen", "rma.uni.selmodel"))
        if x.yi is None or x.vi is None:
            raise ValueError("Information needed to carry out the test is not available in the model object.")
        if x.int_only:
            th = float(x.beta[0])
        else:
            th = (np.asarray(x.X_f) @ np.asarray(x.beta))[np.asarray(x.not_na, dtype=bool)]
        t2 = None if getattr(x, "tau2", None) is None else float(np.ravel(x.tau2)[0])
        return tes(np.array(x.yi, dtype=float), vi=np.array(x.vi, dtype=float), H0=H0, alternative=alternative, alpha=alpha,
                   theta=th, tau2=t2, test=test, tes_alternative=tes_alternative, progbar=progbar, tes_alpha=tes_alpha,
                   digits=dstore, **ddd)
    yi, vi_ = _raw_inputs(x, vi, sei)
    if vi_ is None:
        raise ValueError("Must specify the 'vi' or 'sei' argument.")
    if len(yi) != len(vi_):
        raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")
    _chkviarg(vi_arg)   # R: .chkviarg(mf$vi) (only a column name can be checked)
    subset = _subset_arg(subset, data)
    if np.ndim(alpha) != 0:
        raise ValueError("Argument 'alpha' must specify a single value.")
    if np.ndim(tes_alpha) != 0:
        raise ValueError("Argument 'tes.alpha' must specify a single value.")
    if alpha <= 0 or alpha >= 1:
        raise ValueError("Value of 'alpha' needs to be > 0 and < 1.")
    if tes_alpha <= 0 or tes_alpha >= 1:
        raise ValueError("Value of 'tes.alpha' needs to be > 0 and < 1.")
    from ._nmath_gamma import qnorm as _rqnorm      # R's qnorm() (nmath qnorm5), see _tes_pow_r
    if alternative == "two.sided":
        crit = float(_rqnorm(alpha / 2, 0.0, 1.0, False, False))
    elif alternative == "greater":
        crit = float(_rqnorm(alpha, 0.0, 1.0, False, False))
    else:
        crit = float(_rqnorm(alpha, 0.0, 1.0, True, False))
    _ok = ("correct", "rel.tol", "subdivisions", "tau2.lb", "find.lim", "rel_tol", "tau2_lb", "find_lim")
    _chkdots(ddd.keys(), _ok)
    ddd = {kk: vv for kk, vv in ddd.items() if kk in _ok}   # R does not pass unknown arguments on
    correct = ddd.get("correct", False)
    rel_tol = ddd.get("rel.tol", ddd.get("rel_tol", _EPS ** 0.25))
    subdivisions = ddd.get("subdivisions", 100)
    tau2_lb = ddd.get("tau2.lb", ddd.get("tau2_lb", 0))
    find_lim = ddd.get("find.lim", ddd.get("find_lim", True))
    k_f = len(yi)
    if np.ndim(H0) != 0 and len(np.atleast_1d(H0)) != 1:
        raise ValueError("Argument 'H0' must specify a single value.")
    H0 = float(np.ravel(H0)[0])
    if theta is None:
        single_theta, est_theta = True, True
        theta_v = np.zeros(k_f)
        theta_1 = None
    else:
        th = np.atleast_1d(np.asarray(theta, dtype=float))
        if len(th) == 1:
            single_theta, est_theta = True, False
            theta_1 = float(th[0])
            theta_v = np.repeat(th, k_f)
        else:
            single_theta, est_theta = False, False
            theta_v = th
        if len(theta_v) != k_f:
            raise ValueError("Length of 'theta' and 'yi' are not the same.")
    yi, vi_, theta_v = _apply_subset(subset, k_f, yi, vi_, theta_v)
    has = np.isnan(yi) | np.isnan(vi_) | np.isnan(theta_v)
    if has.any():
        n = int(has.sum())
        yi, vi_, theta_v = yi[~has], vi_[~has], theta_v[~has]
        warnings.warn("%d %s with NAs omitted from the test." % (n, "studies" if n > 1 else "study"), MetaforWarning)
    k = len(yi)
    if k == 0:
        raise ValueError("Stopped because k = 0.")
    sei_ = np.sqrt(vi_)
    zi = (yi - H0) / sei_
    no_tau2 = tau2 is None or tau2 <= tau2_lb
    wi = 1 / vi_ if no_tau2 else 1 / (vi_ + tau2)
    if est_theta:
        theta_1 = _wmean(yi, wi)
        theta_v = np.repeat(theta_1, k)
    if no_tau2:
        pw = _tes_pow_r(theta_v, H0, sei_, crit, alternative)
    else:
        tau = math.sqrt(tau2)
        pw = np.full(k, np.nan)
        for i in range(k):
            def fint(xx, i=i):
                return float(_tes_pow(xx, H0, sei_[i], crit, alternative)) * float(_sp_stats.norm.pdf(xx, theta_v[i], tau))
            pw[i] = _integrate_quiet(fint, theta_v[i] - 5 * tau, theta_v[i] + 5 * tau, rel_tol, subdivisions)
    if alternative == "two.sided":
        sig = np.abs(zi) >= crit
    elif alternative == "greater":
        sig = zi >= crit
    else:
        sig = zi <= crit
    E = float(np.sum(pw))
    O = int(np.sum(sig))
    if tes_alternative == "two.sided":
        js = list(range(0, k + 1))
    elif tes_alternative == "greater":
        js = list(range(O, k + 1))
    else:
        js = list(range(0, O + 1))
    if test is None:
        tot = sum(math.comb(k, j) for j in js)
        test = "exact" if tot <= 10 ** 6 else "chi2"
    else:
        test = match(test, ["chi2", "binom", "exact"])
    X2 = float("nan")
    if test == "chi2":
        X2, pval = _prop_test(O, k, E / k, tes_alternative, correct)
    if test == "binom":
        pval = _binom_test(O, k, E / k, tes_alternative)
    if test == "exact":
        prj_all = _poisbin_pmf(pw)
        prj = np.array([prj_all[j] for j in js])
        if tes_alternative == "two.sided":
            pval = float(np.sum(prj[prj <= prj[O] + _EPS ** 0.5]))
        else:
            pval = float(np.sum(prj))
        pval = min(pval, 1.0)
    theta_lim = None
    if find_lim and single_theta:
        def lim(th):
            return tes(yi, vi=vi_, H0=H0, alternative=alternative, alpha=alpha, theta=th, tau2=tau2, test=test,
                       tes_alternative=tes_alternative, progbar=False, tes_alpha=tes_alpha, **{**ddd, "find.lim": False}).pval - tes_alpha
        def solve(lo, hi, ext):
            try:
                return uniroot_ext(lim, lo, hi, ext)
            except Exception:
                return float("nan")
        if tes_alternative == "greater":
            d0 = lim(H0)
            if math.isnan(d0):    # R: 'if (diff.H0 >= 0)' on NA stops
                raise ValueError("missing value where TRUE/FALSE needed")
            if d0 >= 0:
                theta_lim = float("nan")
            elif theta_1 >= H0:
                theta_lim = solve(H0, theta_1, "upX")
            else:
                theta_lim = solve(theta_1, H0, "downX")
        if tes_alternative == "less":
            d0 = lim(H0)
            if math.isnan(d0):
                raise ValueError("missing value where TRUE/FALSE needed")
            if d0 <= 0:
                theta_lim = float("nan")
            elif theta_1 >= H0:
                theta_lim = solve(H0, theta_1, "downX")
            else:
                theta_lim = solve(theta_1, H0, "upX")
        if tes_alternative == "two.sided":
            kw = {**ddd, "find.lim": True}
            lb = tes(yi, vi=vi_, H0=H0, alternative=alternative, alpha=alpha, theta=theta_1, tau2=tau2, test=test,
                     tes_alternative="greater", progbar=False, tes_alpha=tes_alpha / 2, **kw).theta_lim
            ub = tes(yi, vi=vi_, H0=H0, alternative=alternative, alpha=alpha, theta=theta_1, tau2=tau2, test=test,
                     tes_alternative="less", progbar=False, tes_alpha=tes_alpha / 2, **kw).theta_lim
            theta_lim = [lb, ub]
    theta_out = theta_1 if single_theta else theta_v
    return BiasResult("tes", k=k, O=O, E=E, OEratio=O / E, test=test, X2=X2, pval=pval, power=pw, sig=sig, theta=theta_out,
                    theta_lim=theta_lim, tes_alternative=tes_alternative, tes_alpha=tes_alpha, digits=dstore)


# ----------------------------------------------------------------------------------------------------------
# hc (Henmi and Copas)
# ----------------------------------------------------------------------------------------------------------

def hc(object, digits=None, transf=False, targs=None, control=None, **ddd):
    """Henmi-Copas method for a random-effects model (robust to small-study effects).

    Computes a pooled estimate based on the inverse-variance weights of an equal-effects model
    (so the weights do not become more uniform as heterogeneity grows), while the heterogeneity
    (estimated by the DerSimonian-Laird estimator) is still incorporated into the standard error
    and confidence interval (Henmi and Copas, 2010). It is a sensitivity analysis for certain
    forms of publication bias. R: ``hc()`` (``hc.rma.uni``).

    Parameters
    ----------
    object : RmaUni
        A fitted ``rma.uni`` model without moderators.
    digits : int or None, default None
        Number of decimal places used when printing. If None, taken from the model.
    transf : callable or bool, default False
        Function to transform the estimate and interval bounds (for example ``np.exp``; see also
        the ``transf_*`` functions). False for no transformation.
    targs : object or None, default None
        Additional arguments required by ``transf``.
    control : dict or None, default None
        Control values for the iterative root search: ``tol`` (default
        ``eps ** 0.25``) and ``maxiter`` (default 1000).
    **ddd
        Further arguments (currently unused).

    Returns
    -------
    BiasResult
        Object with attributes ``beta``, ``se``, ``ci_lb``, ``ci_ub`` (Henmi-Copas results),
        ``beta_rma``, ``se_rma``, ``ci_lb_rma``, ``ci_ub_rma`` (from the original model),
        ``tau2`` and ``method`` (the DerSimonian-Laird heterogeneity used) and ``method_rma``.

    References
    ----------
    Henmi, M. and Copas, J. B. (2010). Confidence intervals for random effects meta-analysis
    and robustness to publication bias. Statistics in Medicine, 29, 2969-2983.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
    >>> vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
    >>> res = mf.rma(yi, vi)
    >>> h = mf.hc(res)
    >>> round(float(h.beta), 4), round(float(h.se), 4)
    (0.3906, 0.0761)
    >>> round(float(h.ci_lb), 4), round(float(h.ci_ub), 4)
    (0.2331, 0.548)

    See Also
    --------
    rma, trimfill
    
    """
    dstore = _stored_digits(object, digits)
    x = object
    _nomethod(x, "hc")
    _chkclass(x, must="rma.uni", notav=("rma.ls", "rma.gen", "rma.uni.selmodel"))
    if not x.int_only:
        raise ValueError("Method only applicable to models without moderators.")
    if x.yi is None or x.vi is None:
        raise ValueError("Information needed is not available in the model object.")
    yi = np.array(x.yi, dtype=float)
    vi = np.array(x.vi, dtype=float)
    k = len(yi)
    if k == 1:
        raise ValueError("Stopped because k = 1.")
    if not x.allvipos:
        raise ValueError("Cannot use method when one or more sampling variances are non-positive.")
    from . import transf as _tf
    _autot = [getattr(_tf, n, None) for n in ("transf_exp_int", "transf_ilogit_int", "transf_iprobit_int", "transf_ztor_int",
                                              "transf_iarcsin_int", "transf_iahw_int", "transf_iabt_int", "transf_dtocles_int",
                                              "transf_exp_mode", "transf_ilogit_mode", "transf_iprobit_mode", "transf_ztor_mode",
                                              "transf_iarcsin_mode", "transf_iahw_mode", "transf_iabt_mode")]
    if targs is None and callable(transf) and any(transf is f_ for f_ in _autot if f_ is not None):
        targs = {"tau2": float(np.ravel(x.tau2)[0])}
    level = _level(x.level)   # R: .level(x$level)
    con = dict(tol=_EPS ** 0.25, maxiter=1000, verbose=False)
    for kk, vv in (control or {}).items():
        hits = [n for n in con if n.startswith(kk)]
        if len(hits) == 1 or kk in con:
            con[kk if kk in con else hits[0]] = vv
    wi = 1 / vi
    W1 = float(np.sum(wi))
    W2 = float(np.sum(wi ** 2)) / W1
    W3 = float(np.sum(wi ** 3)) / W1
    W4 = float(np.sum(wi ** 4)) / W1
    beta = float(np.sum(wi * yi)) / W1
    Q = float(np.sum(wi * (yi - beta) ** 2))
    tau2 = max(0.0, (Q - (k - 1)) / (W1 - W2))
    vb = (tau2 * W2 + 1) / W1
    se = math.sqrt(vb)
    VR = 1 + tau2 * W2
    SDR = math.sqrt(VR)

    def EQ(r):
        return (k - 1) + tau2 * (W1 - W2) + (tau2 ** 2) * ((1 / VR ** 2) * (r ** 2) - 1 / VR) * (W3 - W2 ** 2)

    def VQ(r):
        rsq = r ** 2
        recipvr2 = 1 / VR ** 2
        return (2 * (k - 1) + 4 * tau2 * (W1 - W2) + 2 * tau2 ** 2 * (W1 * W2 - 2 * W3 + W2 ** 2)
                + 4 * tau2 ** 2 * (recipvr2 * rsq - 1 / VR) * (W3 - W2 ** 2)
                + 4 * tau2 ** 3 * (recipvr2 * rsq - 1 / VR) * (W4 - 2 * W2 * W3 + W2 ** 3)
                + 2 * tau2 ** 4 * (recipvr2 - 2 * (1 / VR ** 3) * rsq) * (W3 - W2 ** 2) ** 2)

    def finv(f):
        return (W1 / W2 - 1) * ((f ** 2) - 1) + (k - 1)

    def eqn(xx):
        def integrand(r):
            r = float(r)
            sc = VQ(SDR * r) / EQ(SDR * r)
            sh = EQ(SDR * r) ** 2 / VQ(SDR * r)
            with np.errstate(divide="ignore", invalid="ignore"):
                arg = finv(r / xx) if xx != 0 else math.inf
            val = 1.0 if math.isinf(arg) else float(_sp_special.gammainc(sh, arg / sc))
            return val * float(_sp_stats.norm.pdf(r))
        res = _sp_integrate.quad(integrand, xx, np.inf, epsabs=_EPS ** 0.25, epsrel=_EPS ** 0.25, limit=100, full_output=1)
        if len(res) > 3 and res[-1] if False else False:
            pass
        ier = res[2]["last"] if False else None
        return res[0] - level / 2

    try:
        t0 = uniroot_ext(eqn, 0.0, 2.0, "no", con["tol"], int(con["maxiter"]))
    except Exception:
        raise ValueError("Error in uniroot().")
    u0 = SDR * t0
    ci_lb = beta - u0 * se
    ci_ub = beta + u0 * se
    beta_rma, se_rma = float(x.beta[0]), float(x.se[0])
    ci_lb_rma, ci_ub_rma = float(x.ci_lb[0]), float(x.ci_ub[0])
    if callable(transf):
        if targs is None:
            f = transf
        else:
            def f(v):
                return transf(v, targs)
        beta, beta_rma = f(beta), f(beta_rma)
        se = se_rma = float("nan")
        ci_lb, ci_ub, ci_lb_rma, ci_ub_rma = f(ci_lb), f(ci_ub), f(ci_lb_rma), f(ci_ub_rma)
    ci_lb, ci_ub = min(ci_lb, ci_ub), max(ci_lb, ci_ub)
    ci_lb_rma, ci_ub_rma = min(ci_lb_rma, ci_ub_rma), max(ci_lb_rma, ci_ub_rma)
    return BiasResult("hc.rma.uni", beta=beta, se=se, ci_lb=ci_lb, ci_ub=ci_ub, beta_rma=beta_rma, se_rma=se_rma,
                    ci_lb_rma=ci_lb_rma, ci_ub_rma=ci_ub_rma, method="DL", method_rma=x.method, tau2=tau2,
                    tau2_rma=float(np.ravel(x.tau2)[0]), digits=dstore)


# ----------------------------------------------------------------------------------------------------------
# hettest
# ----------------------------------------------------------------------------------------------------------

def _re_fit_quick(yi, vi, method, threshold=1e-5, maxiter=100):
    k = len(yi)
    wi = 1 / vi
    sumwi = float(np.sum(wi))
    theta = float(np.sum(wi * yi)) / sumwi
    Q = float(np.sum(wi * (yi - theta) ** 2))
    if method == "EE":
        tau2 = 0.0
    if method == "HS":
        tau2 = max(0.0, (Q - k) / sumwi)
    if method == "HSk":
        tau2 = max(0.0, (k / (k - 1) * Q - k) / sumwi)
    if method == "HE":
        tau2 = max(0.0, float(np.var(yi, ddof=1)) - float(np.mean(vi)))
    if method in ("DL", "ML", "REML", "EB"):
        tau2 = _rmax(0.0, (Q - (k - 1)) / (sumwi - float(np.sum(wi ** 2)) / sumwi))
    if method in ("ML", "REML", "EB"):
        tau2 = _rmax(0.01, tau2)
        diff, conv, it = 1.0, 1, 1
        while True:
            if math.isnan(diff):     # R: while (NaN > threshold) stops (a vi of 0 gives an infinite weight)
                raise ValueError("missing value where TRUE/FALSE needed")
            if not diff > threshold:
                break
            if it > maxiter:
                conv = 0
                break
            tau2_old = tau2
            wi = 1 / (tau2 + vi)
            sumwi = float(np.sum(wi))
            mu = float(np.sum(wi * yi)) / sumwi
            if method == "ML":
                tau2 = float(np.sum(wi ** 2 * ((yi - mu) ** 2 - vi)) / np.sum(wi ** 2))
            if method == "REML":
                tau2 = float(np.sum(wi ** 2 * ((yi - mu) ** 2 - vi)) / np.sum(wi ** 2)) + 1 / sumwi
            if method == "EB":
                tau2 = float(np.sum(wi * (k / (k - 1) * ((yi - mu) ** 2) - vi)) / sumwi)
            tau2 = _rmax(0.0, tau2)
            diff = abs(tau2 - tau2_old)
            it += 1
        if conv == 0:
            raise ValueError("")
    wi = 1 / (tau2 + vi)
    sumwi = float(np.sum(wi))
    mu = float(np.sum(wi * yi)) / sumwi
    ldn = float(np.sum(_sp_stats.norm.logpdf(yi, loc=mu, scale=np.sqrt(vi + tau2))))
    if method == "REML":
        ll = ldn + 1 / 2 * math.log(2 * k * math.pi) - 1 / 2 * math.log(sumwi)
    else:
        method = "ML"
        ll = ldn
    return dict(beta=mu, b=mu, vb=1 / sumwi, tau2=tau2, Q=Q, k=k, ll=ll, ll_method=method, ei=yi - mu, hi=wi / sumwi)


def _het_esttau2i(yi, vi, method, res0, mom, tau2i_init, threshold, maxiter):
    if mom:
        hi = res0["hi"]
        vari = res0["ei"] ** 2 / (1 - hi)
        return np.maximum(0, vari - vi)
    k = len(yi)
    tau2i = np.array(tau2i_init, dtype=float)
    diffs = np.full(k, 10.0)
    conv, it = 1, 1
    while np.any(diffs > threshold):
        if it > maxiter:
            conv = 0
            break
        old = tau2i.copy()
        wi = 1 / (tau2i + vi)
        sumwi = float(np.sum(wi))
        mu = float(np.sum(wi * yi)) / sumwi
        if method == "ML":
            tau2i = (yi - mu) ** 2 - vi
        else:
            tau2i = (yi - mu) ** 2 - vi + 1 / sumwi
        tau2i[tau2i < 0] = 0
        diffs = np.abs(tau2i - old)
        it += 1
    if conv == 0:
        raise ValueError("")
    return tau2i


def _het_lrt(yi, vi, method, res0, tau2i):
    k = len(yi)
    vari = tau2i + vi
    wi = 1 / vari
    mu = float(np.sum(wi * yi) / np.sum(wi))
    ll = float(np.sum(_sp_stats.norm.logpdf(yi, loc=mu, scale=np.sqrt(vari))))
    if method == "REML":
        ll += 1 / 2 * math.log(2 * k * math.pi) - 1 / 2 * math.log(float(np.sum(wi)))
    x2 = -2 * (res0["ll"] - ll)
    return dict(statistic=x2, df=k - 1, pval=float(_sp_stats.chi2.sf(x2, k - 1)))


def _het_info_REML(vari):
    wi = 1 / vari
    S = float(np.sum(wi))
    v = 1 / (math.sqrt(2) * S * vari ** 2)
    I = np.outer(v, v)
    np.fill_diagonal(I, 1 / 2 * (wi - 1 / (S * vari ** 2)) ** 2)
    return I


def _solve_r(A):
    """R: solve(A) -- also stops (like R) when A is computationally singular (LAPACK's reciprocal condition number
    below .Machine.double.eps), not only when it is exactly singular."""
    from scipy.linalg import lapack
    A = np.asarray(A, dtype=float)
    lu, _, info = lapack.dgetrf(A)
    if info > 0:
        raise np.linalg.LinAlgError("exactly singular")
    rcond, _ = lapack.dgecon(lu, np.linalg.norm(A, 1), norm="1")
    if not rcond >= np.finfo(float).eps:
        raise np.linalg.LinAlgError("system is computationally singular")
    return np.linalg.inv(A)


def _het_wald(yi, vi, method, tau2i):
    k = len(yi)
    vari = tau2i + vi
    if method == "ML":
        V = np.diag(2 * vari ** 2)
    else:
        I = _het_info_REML(vari)
        try:
            V = _solve_r(I)
        except np.linalg.LinAlgError:
            return dict(statistic=float("nan"), df=k - 1, pval=float("nan"), se_tau2i=np.full(k, np.nan))
    se_tau2i = np.sqrt(np.diag(V))
    X = np.column_stack([np.ones(k - 1), -np.eye(k - 1)]) if k > 1 else None
    X = np.hstack([np.ones((k - 1, 1)), -np.eye(k - 1)])
    d = X @ tau2i
    Vd = X @ V @ X.T
    try:
        W = _solve_r(Vd)
    except np.linalg.LinAlgError:
        return dict(statistic=float("nan"), df=k - 1, pval=float("nan"), se_tau2i=se_tau2i)
    x2 = float(d @ W @ d)
    return dict(statistic=x2, df=k - 1, pval=float(_sp_stats.chi2.sf(x2, k - 1)), se_tau2i=se_tau2i)


def _het_score(yi, vi, method, res0):
    k = len(yi)
    mu = res0["b"]
    vari = res0["tau2"] + vi
    wi = 1 / vari
    if method == "ML":
        x2 = 1 / 2 * float(np.sum((wi * (yi - mu) ** 2 - 1) ** 2))
    else:
        S = float(np.sum(wi))
        Ui = 1 / 2 * wi ** 2 * (yi - mu) ** 2 - 1 / 2 * wi + 1 / 2 * wi ** 2 / S
        I = _het_info_REML(vari)
        try:
            invI = _solve_r(I)
        except np.linalg.LinAlgError:
            return dict(statistic=float("nan"), df=k - 1, pval=float("nan"))
        # R: c(t(Ui) %*% invI %*% Ui) with the reference BLAS: a plain left-to-right multiply-add, no fused
        # multiply-add and no pairwise summation (numpy's matmul uses both).  I is close to singular for k = 2, so
        # the order of the additions decides the result.
        r = np.zeros(k)
        for l in range(k):
            r = r + invI[l, :] * Ui[l]
        x2 = 0.0
        for j in range(k):
            x2 = x2 + float(r[j] * Ui[j])
    return dict(statistic=x2, df=k - 1, pval=float(_sp_stats.chi2.sf(x2, k - 1)))


def _het_ks(v, cdf):
    k = len(v)
    v = np.sort(v)
    Fx = cdf(v)
    Dplus = float(np.max(np.arange(1, k + 1) / k - Fx))
    Dminus = float(np.max(Fx - np.arange(0, k) / k))
    return dict(statistic=max(Dplus, Dminus), df=None, pval=float("nan"))


def _het_ad(v, cdf):
    k = len(v)
    v = np.sort(v)
    Fx = cdf(v)
    Fx = np.minimum(np.maximum(Fx, _EPS), 1 - _EPS)
    A2 = -k - float(np.mean((2 * np.arange(1, k + 1) - 1) * (np.log(Fx) + np.log(1 - Fx[::-1]))))
    return dict(statistic=A2, df=None, pval=float("nan"))


def hettest(x, vi=None, sei=None, method="REML", test="score", boot=True, progbar=True, digits=None, control=None, data=None,
            subset=None, **ddd):
    """Test for heteroscedasticity of the random effects.

    The standard random-effects model assumes homoscedastic heterogeneity. This function tests
    that assumption by comparing it with a model with study-specific heterogeneity
    (tau^2_i), or by goodness-of-fit tests on Pearson residuals. R: ``hettest()``.

    Parameters
    ----------
    x : array_like or RmaUni
        Effect size estimates, or a fitted standard random-effects model (fitted with ML or REML).
    vi : array_like or None, default None
        Sampling variances. Ignored when ``x`` is a model.
    sei : array_like or None, default None
        Standard errors (only one of ``vi`` and ``sei`` is needed).
    method : {"REML", "ML"}, default "REML"
        Estimation method for a vector input; when ``x`` is a model its method is used.
    test : str or list of str, default "score"
        Test(s) to run (case insensitive). "lrt": likelihood ratio test against the saturated
        model; "wald": Wald-type test of the contrasts among the tau^2_i; "score": score test
        (needs no fit of the saturated model, and is more stable); "ksn" / "adn":
        Kolmogorov-Smirnov / Anderson-Darling test that Pearson residuals are standard normal;
        "ksx2" / "adx2": the same tests for squared residuals against chi-square(1).
    boot : bool or int, default True
        Whether to use parametric bootstrapping to obtain the p-value (the chi-square(k - 1)
        reference distribution is not correct). An integer gives the number of bootstrap samples
        (True means 1000). The KS and AD tests always use bootstrapping.
    progbar : bool, default True
        Whether to show a progress bar when bootstrapping.
    digits : int or None, default None
        Number of decimal places used when printing.
    control : dict or None, default None
        Control values for the saturated model: ``tau2i_init`` (starting values),
        ``threshold`` (convergence threshold, default 1e-8) and ``maxiter`` (default 1000).
    data : dict or data frame, optional
        Data in which column names given for ``x``, ``vi``, ``sei`` and ``subset`` are looked up (R: ``data``).
    subset : array_like or str, optional
        Studies to include (a boolean mask, 1-based positions, or negative positions to drop), or the
        name of such a column in ``data``. Only used with vector input; ignored with a warning when
        ``x`` is a model (R: ``subset``).
    **ddd
        Further arguments, for example ``seed`` (seed of the bootstrap random number
        generator, for reproducibility) and ``mom``. Any other argument is disregarded with a
        warning, as in R.

    Returns
    -------
    BiasResult
        Object with attributes ``statistic`` (test statistic(s)), ``df``, ``pval``, ``method``,
        ``test``, ``boot`` and ``tau2i`` (estimated study-specific heterogeneity values).

    Notes
    -----
    Bootstrapping fits the saturated model to each sample, which can be slow (use
    ``boot=False`` for a quick look at the statistic, or a smaller number of samples). In rare
    cases the algorithm does not converge for some bootstrap samples.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
    >>> vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
    >>> res = mf.rma(yi, vi)
    >>> ht = mf.hettest(res, test="score", boot=False)
    >>> round(float(ht.statistic[0]), 4), int(ht.df[0])
    (3.5945, 9)
    >>> round(float(ht.pval[0]), 4)  # chi-square(k - 1) p-value, only approximate
    0.936

    See Also
    --------
    rma, residuals
    
    """
    dstore = _stored_digits(x, digits)
    vi_arg = vi
    x, vi, sei, ni_d = _data_cols(data, x, vi, sei, None)
    tests = [test.lower()] if isinstance(test, str) else [t.lower() for t in test]
    for t in tests:
        if t not in ("lrt", "wald", "score", "ksn", "ksx2", "adn", "adx2"):
            raise ValueError("Unknown option specified for the 'test' argument.")
    if not isinstance(method, str):
        method = list(method)[0]
    if method not in ("ML", "REML"):
        raise ValueError("Test must be based on ML/REML estimation.")
    control = control or {}
    ntest = len(tests)
    model = ddd.get("model")
    if _is_rma(x):
        _chkclass(x, must="rma", notav=("rma.glmm", "rma.mv", "robust.rma", "rma.ls", "rma.gen", "rma.uni.selmodel"))
        if x.yi is None or x.vi is None:
            raise ValueError("Information needed to carry out the test is not available in the model object.")
        if not x.int_only:
            raise ValueError("Test only applicable to models without moderators.")
        if vi is not None or sei is not None or subset is not None:
            warnings.warn("Arguments 'vi', 'sei', and 'subset' ignored when 'x' is a model object.", MetaforWarning)
        if ddd.get("_method_given"):
            warnings.warn("Argument 'method' ignored when 'x' is a model object.", MetaforWarning)
        yi = np.array(x.yi, dtype=float)
        vi_ = np.array(x.vi, dtype=float)
        if x.method in ("ML", "REML"):
            kw = dict(ddd)
            kw["model"] = x
            return hettest(yi, vi=vi_, method=x.method, test=test, boot=boot, progbar=progbar, digits=dstore, control=control, **kw)
        warnings.warn("Model was not fitted with ML or REML estimation, but the test will be based on %s estimation." % method, MetaforWarning)
        return hettest(yi, vi=vi_, method=method, test=test, boot=boot, progbar=progbar, digits=dstore, control=control,
                       **{kk: vv for kk, vv in ddd.items() if kk != "model"})
    yi, vi_ = _raw_inputs(x, vi, sei)
    if vi_ is None:
        raise ValueError("Must specify the 'vi' or 'sei' argument.")
    if len(yi) != len(vi_):
        raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")
    _chkviarg(vi_arg)   # R: .chkviarg(mf$vi) (only a column name can be checked)
    _chkdots(ddd.keys(), ("model", "verbose", "seed", "mom", "_method_given"))
    mom = ddd.get("mom", False)
    yi, vi_ = _apply_subset(_subset_arg(subset, data), len(yi), yi, vi_)
    yi, vi_, _, _ = _na_omit(yi, vi_)
    k = len(yi)
    if k <= 1:
        raise ValueError("Stopped because k <= 1.")
    if isinstance(boot, (int, float)) and not isinstance(boot, bool):
        iter_ = int(max(1, round(boot)))
        bootv = np.ones(ntest, dtype=bool)
    else:
        iter_ = 1000
        bootv = np.full(ntest, bool(boot))
        for j, t in enumerate(tests):
            if t in ("ksn", "ksx2", "adn", "adx2"):
                bootv[j] = True
    con = dict(tau2i_init=None, threshold=1e-8, maxiter=1000)
    for kk, vv in control.items():
        hits = [n for n in con if n.startswith(kk.replace(".", "_"))]
        if hits:
            con[hits[0]] = vv
    if model is None:
        try:
            res0 = _re_fit_quick(yi, vi_, method, con["threshold"], con["maxiter"])
        except Exception:
            raise ValueError("Could not fit the null model.")
    else:
        wi0 = 1 / (vi_ + float(np.ravel(model.tau2)[0]))
        res0 = dict(beta=float(model.beta[0]), b=float(model.beta[0]), tau2=float(np.ravel(model.tau2)[0]),
                    ei=yi - float(model.beta[0]), hi=wi0 / float(np.sum(wi0)))
        res0["ll"] = float(model.fit_stats.loc("ll", method))
    if con["tau2i_init"] is None:
        init = np.full(k, res0["tau2"])
        init[init <= 0.01] = 0.01
        con["tau2i_init"] = init
    init = np.atleast_1d(np.asarray(con["tau2i_init"], dtype=float))
    if len(init) == 1:
        init = np.repeat(init, k)
    if np.any(np.isnan(init)):
        raise ValueError("No missing values allowed in 'tau2i.init'.")
    if np.any(init < 0):
        raise ValueError("Value(s) of 'tau2i.init' must be >= 0.")
    if len(init) != k:
        raise ValueError("Length of the 'tau2i.init' argument (%d) does not match the actual number of variance components (%d)." % (len(init), k))
    con["tau2i_init"] = init
    mu_hat = res0["beta"]
    vari = vi_ + res0["tau2"]
    ri = (yi - mu_hat) / np.sqrt(vari)
    if bootv.any():
        rng = RRng(ddd["seed"]) if ddd.get("seed") is not None else RRng(int(np.random.randint(0, 2 ** 31 - 1)))
        statistic_boot = np.full((iter_, ntest), np.nan)
        sim = np.empty((k, iter_))
        for b in range(iter_):
            sim[:, b] = rng.rnorm(k, mean=mu_hat, sd=np.sqrt(vari))
        sim[:, 0] = yi
    tau2i = np.full(k, np.nan)
    try:
        tau2i = _het_esttau2i(yi, vi_, method, res0, mom, con["tau2i_init"], con["threshold"], con["maxiter"])
        tau2i_err = False
    except Exception:
        tau2i_err = True
    if tau2i_err and any(t in ("lrt", "wald") for t in tests):
        raise ValueError("Could not estimate the tau^2_i values.")
    if tau2i_err:
        tau2i = np.full(k, np.nan)
    statistic = np.zeros(ntest)
    df = [None] * ntest
    pval = np.zeros(ntest)
    se_tau2i = None
    for j, t in enumerate(tests):
        if t == "lrt":
            out = _het_lrt(yi, vi_, method, res0, tau2i)
        elif t == "wald":
            out = _het_wald(yi, vi_, method, tau2i)
        elif t == "score":
            out = _het_score(yi, vi_, method, res0)
        elif t == "ksn":
            out = _het_ks(ri, _sp_stats.norm.cdf)
        elif t == "ksx2":
            out = _het_ks(ri ** 2, lambda v: _sp_stats.chi2.cdf(v, 1))
        elif t == "adn":
            out = _het_ad(ri, _sp_stats.norm.cdf)
        else:
            out = _het_ad(ri ** 2, lambda v: _sp_stats.chi2.cdf(v, 1))
        statistic[j] = out["statistic"]
        df[j] = out["df"]
        pval[j] = out["pval"]
        if t == "wald":
            se_tau2i = out["se_tau2i"]
    if (not math.isnan(statistic[-1])) and bootv.any():
        for b in range(iter_):
            try:
                r0b = _re_fit_quick(sim[:, b], vi_, method, con["threshold"], con["maxiter"])
            except Exception:
                continue
            rib = (sim[:, b] - r0b["beta"]) / np.sqrt(vi_ + r0b["tau2"])
            t2b = np.full(k, np.nan)
            if any(t in ("lrt", "wald") for t in tests):
                try:
                    t2b = _het_esttau2i(sim[:, b], vi_, method, r0b, mom, con["tau2i_init"], con["threshold"], con["maxiter"])
                except Exception:
                    continue
            for j, t in enumerate(tests):
                if bootv[j]:
                    if t == "lrt":
                        tmp = _het_lrt(sim[:, b], vi_, method, r0b, t2b)
                    elif t == "wald":
                        tmp = _het_wald(sim[:, b], vi_, method, t2b)
                    elif t == "score":
                        tmp = _het_score(sim[:, b], vi_, method, r0b)
                    elif t == "ksn":
                        tmp = _het_ks(rib, _sp_stats.norm.cdf)
                    elif t == "ksx2":
                        tmp = _het_ks(rib ** 2, lambda v: _sp_stats.chi2.cdf(v, 1))
                    elif t == "adn":
                        tmp = _het_ad(rib, _sp_stats.norm.cdf)
                    else:
                        tmp = _het_ad(rib ** 2, lambda v: _sp_stats.chi2.cdf(v, 1))
                    statistic_boot[b, j] = tmp["statistic"]
        for j in range(ntest):
            if bootv[j]:
                col = statistic_boot[:, j]
                col = col[~np.isnan(col)]
                pval[j] = float(np.mean(col > statistic[j])) if len(col) else float("nan")
    res = BiasResult("hettest", statistic=statistic, df=df, pval=pval, method=method, test=tests, boot=bootv, iter=iter_,
                   digits=dstore, tau2i=tau2i)
    if "wald" in tests:
        res.se_tau2i = se_tau2i
    if bootv.any():
        res.statistic_boot = statistic_boot
    return res


# ----------------------------------------------------------------------------------------------------------
# vif
# ----------------------------------------------------------------------------------------------------------

def _rle_runs(d):
    vals, lens = [], []
    for v in d:
        if vals and vals[-1] == v:
            lens[-1] += 1
        else:
            vals.append(v)
            lens.append(1)
    return vals, lens


def format_btt(btt):
    """R: .format.btt()."""
    btt = [int(b) for b in np.atleast_1d(btt)]
    if len(btt) > 1:
        btt = sorted(btt)
        sav = []
        while len(btt) > 0:
            d = list(np.diff(btt))
            vals, lens = _rle_runs(d)
            if len(vals) > 0 and vals[0] == 1:
                sav += [str(btt[0]), ":", str(btt[lens[0]])]
                btt = btt[lens[0] + 1:]
                sav.append(",")
            else:
                sav += [str(btt[0]), ","]
                btt = btt[1:]
        return "".join(sav[:-1])
    return str(btt[0])


def _det(A):
    A = np.atleast_2d(A)
    return 1.0 if A.size == 0 else float(np.linalg.det(A))


def _cov2cor(V):
    d = np.sqrt(np.diag(V))
    r = V / np.outer(d, d)
    np.fill_diagonal(r, 1.0)   # R's cov2cor() sets the diagonal to exactly 1, also where diag(V) is NA, NaN or not positive
    return r


def _nonempty(v):
    """A correlation vector as an argument; the empty one of a 1 x 1 GEN matrix is passed as NA (nothing to estimate)."""
    v = np.atleast_1d(np.asarray(v, dtype=float))
    return v if v.size else np.array([np.nan])


def _mv_fixed_M(x, base, sigma2, Rkw):
    """Marginal variance-covariance matrix of the model of ``x`` with all variance components fixed (``sigma2``
    as given, the others at their estimates) and the known correlation matrices given by ``Rkw``."""
    from .rma_mv import rma_mv
    kw = dict(base)
    kw.update(Rkw)
    kw.update(sigma2=sigma2,
              tau2=np.atleast_1d(np.asarray(x.tau2, dtype=float)) if x.withG else None,
              rho=_nonempty(x.rho) if x.withG else None,
              gamma2=np.atleast_1d(np.asarray(x.gamma2, dtype=float)) if x.withH else None,
              phi=_nonempty(x.phi) if x.withH else None)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tmp = rma_mv(np.array(x.yi, dtype=float), x.V, mods=np.array(x.X, dtype=float), **kw)
    return np.asarray(tmp.M, dtype=float)


def _snap_to_values(T, A, Rscale):
    """Replace each element of ``T`` (a rescaled known correlation matrix recovered with rounding error) by the
    nearest value that rescaling ``A`` (the matrix as supplied) with ``Rscale`` can produce. Returns the
    snapped matrix and the largest change, or (None, inf) if no rescaling of ``A`` matches."""
    Ap = np.asarray(A, dtype=float)
    if Rscale in ("cor", "cor0"):
        sd = np.sqrt(np.diag(Ap))
        Ap = Ap / np.outer(sd, sd)
    u = np.unique(Ap)
    if Rscale in ("none", "cor"):
        sets = [u]
    else:
        # the minimum is taken over the rows/columns with data; all of them when the dimensions agree
        mins = [u[0]] if T.shape[0] == Ap.shape[0] else list(u)
        sets = [np.unique((u[u >= m] - m) / (1 - m)) if Rscale == "cor0" else np.unique(u[u >= m] - m)
                for m in mins if not (Rscale == "cor0" and m == 1)]
    best, besterr = None, np.inf
    for vals in sets:
        pos = np.clip(np.searchsorted(vals, T), 1, max(len(vals) - 1, 1))
        lo, hi = vals[pos - 1], vals[np.minimum(pos, len(vals) - 1)]
        S = np.where(np.abs(T - lo) <= np.abs(hi - T), lo, hi)
        err = float(np.max(np.abs(S - T)))
        if err < besterr:
            best, besterr = S, err
    return best, besterr


def _mv_known_R(x, base):
    """R: the ``R=x$R, Rscale=x$Rscale`` arguments of the rma.mv refits in .compvif() and .compvifsim(). In R,
    ``x$R`` holds the known correlation matrices after they were put into the order of the levels of the
    grouping variable (by their row/column names) and rescaled. The fitted model here keeps the matrices in the
    order in which they were supplied, so the matrix in level order is taken from the stored row/column names
    when available, from the supplied order when that reproduces the marginal variance-covariance matrix of
    the fit, and otherwise from the marginal variance-covariance matrix itself. Raises NotImplementedError when
    none of these identifies the matrix (so that no refit is ever based on a wrongly ordered matrix)."""
    cached = getattr(x, "_vif_known_R", None)
    if cached is not None:
        return cached
    jR = [j for j, Rj in enumerate(x.R) if Rj is not None]
    names = getattr(x, "R_names", None)
    if names is not None and all(names[j] is not None for j in jR):
        out = dict(R={x.s_names[j]: (np.asarray(x.R[j], dtype=float), list(names[j])) for j in jR}, Rscale=x.Rscale)
        x._vif_known_R = out
        return out
    sigma2 = np.atleast_1d(np.asarray(x.sigma2, dtype=float)).copy()
    fixed = np.atleast_1d(np.asarray(x.vc_fix["sigma2"], dtype=bool))
    M = np.asarray(x.M, dtype=float)
    tol = 1e-8 * float(np.max(np.abs(M)))
    mats = {j: np.asarray(x.R[j], dtype=float) for j in jR}

    def seen(j):   # does the matrix of term j leave a trace in M that is well above the comparison tolerance?
        return sigma2[j] * float(np.max(np.abs(mats[j]))) > 1e3 * tol

    def exchangeable(A):   # equal diagonal and equal off-diagonal elements: the same matrix in any order
        off = A[~np.eye(A.shape[0], dtype=bool)]
        return bool(np.all(np.diag(A) == A[0, 0]) and (off.size == 0 or np.all(off == off[0])))

    # (a) rows/columns supplied in the order of the levels (always so when the matrix had no names)
    out = None
    nolabel = [j for j in jR if exchangeable(mats[j]) and mats[j].shape[0] >= len(x.s_levels_f[j])]
    for j in nolabel:
        n = len(x.s_levels_f[j])
        mats[j] = mats[j][:n, :n]
    if all(mats[j].shape[0] == len(x.s_levels_f[j]) for j in jR):
        cand = dict(R={x.s_names[j]: (mats[j], [str(l_) for l_ in x.s_levels_f[j]]) for j in jR}, Rscale=x.Rscale)
        # a component fixed at 0 stays 0 in every refit, so its matrix has no influence
        testable = all(seen(j) or j in nolabel or (fixed[j] and sigma2[j] == 0) for j in jR)
        try:
            ok = testable and float(np.max(np.abs(_mv_fixed_M(x, base, sigma2, cand) - M))) <= tol
        except Exception:
            ok = False
        if ok:
            out = cand
    # (b) one known correlation matrix with a positive variance component: M - M[sigma2_j = 0] = sigma2_j Z R Z'
    if out is None and len(jR) == 1 and seen(jR[0]):
        j = jR[0]
        s0 = sigma2.copy()
        s0[j] = 0.0
        try:
            D = (M - _mv_fixed_M(x, base, s0, {})) / sigma2[j]
            first = np.argmax(np.asarray(x.Z_S[j], dtype=float) != 0, axis=0)   # a row of each level
            T, err = _snap_to_values(D[np.ix_(first, first)], mats[j], x.Rscale)
            if T is not None and err <= 1e-6 * max(1.0, float(np.max(np.abs(T)))):
                cand = dict(R={x.s_names[j]: (T, [str(l_) for l_ in x.s_levels[j]])}, Rscale="none")
                if float(np.max(np.abs(_mv_fixed_M(x, base, sigma2, cand) - M))) <= tol:
                    out = cand
        except Exception:
            out = None
    if out is None:
        raise NotImplementedError("Cannot refit the model: the order of the rows/columns of the known correlation "
                                  "matrix (argument 'R') relative to the levels of the grouping variable could not "
                                  "be determined from the fitted model.")
    x._vif_known_R = out
    return out


def _mv_refit_kwargs(x):
    """Arguments of the rma.mv refit used by R's .compvif / .compvifsim: the model's own data, weights, random
    part, structures, fixed variance components (ifelse(vc.fix, value, NA)), known correlation matrices ``R``
    with ``Rscale``, ``sparse``, ``dist`` and ``control``."""
    from .influence_diagnostics import _mv_data, _vc_or_nan
    vf = x.vc_fix
    kw = dict(W=x.W, random=x.random, struct=x.struct, intercept=False, data=_mv_data(x), method=x.method,
              test=x.test, dfs=x.dfs, level=x.level,
              sigma2=_vc_or_nan(vf["sigma2"], x.sigma2) if x.withS else None,
              tau2=_vc_or_nan(vf["tau2"], x.tau2) if x.withG else None,
              rho=_vc_or_nan(vf["rho"], x.rho) if x.withG else None,
              gamma2=_vc_or_nan(vf["gamma2"], x.gamma2) if x.withH else None,
              phi=_vc_or_nan(vf["phi"], x.phi) if x.withH else None,
              sparse=getattr(x, "sparse", False), control=x.control)
    if getattr(x, "dist", None) is not None:
        kw["dist"] = x.dist
    if getattr(x, "withR", False):
        kw.update(_mv_known_R(x, kw))
    return kw


def _mv_refit(x, Xnew):
    """R: the rma.mv() call inside .compvif() for reestimate=TRUE (moderator matrix replaced by Xnew)."""
    from .rma_mv import rma_mv
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_mv(np.array(x.yi, dtype=float), x.V, mods=Xnew, **_mv_refit_kwargs(x))


def _compvif(j, btt, vcov, xintercept, intercept, spec=None, colnames=None, obj=None, coef="beta"):
    x = obj
    bj = list(btt[j])
    if x is None:
        if xintercept and not intercept:
            vcov = vcov[1:, 1:]
            bj = [b - 1 for b in bj]
            bj = [b for b in bj if b > 0]
        with np.errstate(all="ignore"):
            rb = _cov2cor(vcov)
        ix = [b - 1 for b in bj]
        rest = [i for i in range(rb.shape[0]) if i not in ix]
        gvif = _det(rb[np.ix_(ix, ix)]) * _det(rb[np.ix_(rest, rest)]) / _det(rb)
    else:
        if xintercept and not intercept:
            bj = [b for b in bj if b > 1]
        if coef == "beta":
            Xbtt = np.array(x.X, dtype=float)[:, [b - 1 for b in bj]]
            Zbtt = getattr(x, "Z", None)
            if xintercept and not intercept and not (bj == [1]):
                Xbtt = np.column_stack([np.ones(Xbtt.shape[0]), Xbtt])
        else:
            Xbtt = np.array(x.X, dtype=float)
            Zbtt = np.array(x.Z, dtype=float)[:, [b - 1 for b in bj]]
            if xintercept and not intercept and not (bj == [1]):
                Zbtt = np.column_stack([np.ones(Zbtt.shape[0]), Zbtt])
        tmp = None
        try:
            if _rclass(x) in ("rma.uni",):
                tmp = _fit(np.array(x.yi, dtype=float), np.array(x.vi, dtype=float), weights=x.weights, mods=Xbtt, intercept=False,
                           method=x.method, weighted=x.weighted, test=x.test, level=x.level,
                           tau2=(float(np.ravel(x.tau2)[0]) if x.tau2_fix else None), control=x.control, skipr2=True)
            elif _rclass(x) == "rma.ls":
                tmp = _fit(np.array(x.yi, dtype=float), np.array(x.vi, dtype=float), weights=x.weights, mods=Xbtt, intercept=False,
                           scale=Zbtt, link=x.link, method=x.method, weighted=x.weighted, test=x.test, level=x.level,
                           control=x.control)
            else:
                tmp = _mv_refit(x, Xbtt)
        except Exception:
            tmp = None
        if tmp is None:
            gvif = float("nan")
        else:
            V = np.array(x.vb if coef == "beta" else x.va, dtype=float)
            Vt = np.array(tmp.vb if coef == "beta" else tmp.va, dtype=float)
            ix = [b - 1 for b in bj]
            if xintercept and not intercept:
                gvif = _det(V[np.ix_(ix, ix)]) / _det(Vt[1:, 1:])
            else:
                gvif = _det(V[np.ix_(ix, ix)]) / _det(Vt)
    m = len(bj)
    gsif = gvif ** (1 / (2 * m))
    if x is None and xintercept and not intercept:
        bj = [b + 1 for b in bj]
    coefname = colnames[bj[0] - 1] if len(bj) == 1 else ""
    return dict(spec=format_btt(spec[j]), coefs=format_btt(bj), coefname=coefname, m=m, vif=gvif, sif=gsif)


def _vif_block(x, spec_in, spec_missing, p, int_incl, xnames, intercept_flag, xintercept, vcov, coef, fixed, intercept, reestimate):
    if spec_missing:
        spec_in = [list(range(2, p + 1))] if False else (list(range(2, p + 1)) if (xintercept and not intercept) else list(range(1, p + 1)))
        spec_list = [[v] for v in spec_in]
    else:
        spec_list = spec_in
        if isinstance(spec_list, str):
            spec_list = [spec_list]
        if not isinstance(spec_list, (list, tuple)) or (len(spec_list) and not isinstance(spec_list[0], (list, tuple, str)) and False):
            spec_list = [spec_list]
        if isinstance(spec_list, (list, tuple)) and len(spec_list) and all(isinstance(v, str) for v in spec_list):
            spec_list = [[v] for v in spec_list]
        elif isinstance(spec_list, (list, tuple)) and len(spec_list) and not isinstance(spec_list[0], (list, tuple, str)):
            spec_list = [list(spec_list)]
        else:
            spec_list = [([v] if isinstance(v, str) else (list(v) if isinstance(v, (list, tuple)) else [v])) for v in spec_list]
    spec_fmt = []
    btt = []
    for s in spec_list:
        sv = s[0] if (len(s) == 1 and isinstance(s[0], str)) else s
        if isinstance(sv, str):
            btt.append(_set_btt(sv, p, int_incl, xnames, fixed=fixed))
            spec_fmt.append([sv])
        elif len(s) > 0 and all(isinstance(v, str) for v in s):
            btt.append(_set_btt(list(s) if False else s, p, int_incl, xnames, fixed=fixed) if False else _set_btt_names(s, xnames, fixed))
            spec_fmt.append(None)
        else:
            btt.append(_set_btt([int(v) for v in s], p, int_incl, xnames, fixed=fixed))
            spec_fmt.append([int(v) for v in s])
    if xintercept and not intercept and any(len(b) == 1 and b[0] == 1 for b in btt):
        raise ValueError("Cannot compute VIF(s) for the specified 'btt' argument.")
    obj = x if reestimate else None
    res = []
    for j in range(len(btt)):
        sp = [spec_fmt[j] if spec_fmt[j] is not None else btt[j]] if False else None
        res.append(_compvif(j, btt, vcov, xintercept, intercept, spec=[(s if s is not None else btt[i]) if not isinstance(s, str) else btt[i] for i, s in enumerate(spec_fmt)] if False else _spec_numeric(spec_fmt, btt), colnames=xnames, obj=obj, coef=coef))
    return res, btt


def _spec_numeric(spec_fmt, btt):
    """R's `spec` is the user's btt list before .set.btt: strings print as quoted? .format.btt(paste0(btt)) of a
    character spec gives the string itself, numeric gives the number format."""
    return [(s if s is not None else btt[i]) for i, s in enumerate(spec_fmt)]


def _set_btt_names(names, xnames, fixed):
    out = []
    for nm in names:
        out += _set_btt(nm, len(xnames), True, xnames, fixed=fixed)
    return sorted(set(out))


def _fmt_spec(s):
    """.format.btt(spec[[j]]): a character spec is returned as is; a numeric vector is collapsed."""
    if isinstance(s, str):
        return s
    if isinstance(s, (list, tuple)) and len(s) and all(isinstance(v, str) for v in s):
        return str(s[0]) if len(s) == 1 else ",".join(s)
    return format_btt(s)


def _uni_klass(x):
    from . import uni_methods as _um
    return _um._klass(x)


def _is_robust_(x):
    return type(x).__name__.startswith("Robust")


def _vif_sim_beta(x, btt, intercept, reestimate, nsim, seed):
    """R: .compvifsim(coef = "beta") for l = 1..nsim: refit the model with randomly permuted moderators and compute
    the (G)VIFs of the permuted design. Returns the nsim x len(btt) matrix and the permutation type."""
    import re
    from . import r_rng as _rr
    from .formula_utils import model_matrix_rhs
    k = int(x.k)
    X = np.asarray(x.X, dtype=float)
    data = getattr(x, "data", None)
    fm = getattr(x, "formula_mods", None)
    use_data = data is not None and fm is not None
    is_mv = _rclass(x) == "rma.mv"
    if use_data:
        rhs = fm if isinstance(fm, str) else str(fm)
        names = [t for t in dict.fromkeys(re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", rhs.split("~")[-1]))
                 if t in data]
        if is_mv:
            # R: data[x$subset, ][x$not.na, ] (rma.mv keeps the subsetted study numbers in x$ids)
            from .influence_diagnostics import _mv_data
            mvd = _mv_data(x)
            cols = {nm: _keep_factor(data, nm, np.asarray(mvd[nm])) for nm in names}
        else:
            sub = getattr(x, "subset", None)
            not_na = np.asarray(x.not_na, dtype=bool)
            cols = {}
            for nm in names:
                v = np.asarray(data[nm])
                if sub is not None:
                    v = v[np.asarray(sub)]
                cols[nm] = _keep_factor(data, nm, v[not_na])
    is_ls = isinstance(x, RmaLs)
    if is_mv:
        # R: rma.mv(yi, V, W, mods = Xperm, random, struct, intercept = FALSE, data = x$mf.r, method, test, dfs,
        # level, R, Rscale, sigma2/tau2/rho/gamma2/phi = ifelse(vc.fix, value, NA), sparse, dist, vccon, control)
        from .rma_mv import rma_mv
        mv_kw = _mv_refit_kwargs(x)
    out = np.full((nsim, len(btt)), np.nan)
    if seed is None:
        _rr.set_seed(int(np.random.randint(0, 2 ** 31 - 1)))
    for l in range(1, nsim + 1):
        if seed is not None:
            _rr.set_seed(int(seed) + l)
        if use_data:
            perm = {nm: cols[nm][_rr.sample_perm(k)] for nm in names}
            Xperm, _ = model_matrix_rhs(rhs.split("~")[-1], perm, k)
        else:
            Xperm = np.column_stack([X[_rr.sample_perm(k), j] for j in range(X.shape[1])])
        try:
            if is_mv:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    tmp = rma_mv(np.array(x.yi, dtype=float), x.V, mods=Xperm, **mv_kw)
            else:
                kw = dict(weights=x.weights, mods=Xperm, intercept=False, method=x.method, weighted=x.weighted,
                          test=x.test, level=x.level, control=x.control)
                if is_ls:
                    kw.update(scale=np.asarray(x.Z, dtype=float), link=x.link, skiphes=False)
                else:
                    kw.update(tau2=(float(np.ravel(x.tau2)[0]) if x.tau2_fix else None), skipr2=True)
                tmp = _fit(np.array(x.yi, dtype=float), np.array(x.vi, dtype=float), **kw)
        except Exception:
            continue
        cna = np.asarray(tmp.coef_na, dtype=bool)
        if cna.any():
            out[l - 1] = [np.inf if any((i + 1) in b for i in np.flatnonzero(cna)) else np.nan for b in btt]
            continue
        V = np.array(tmp.vb, dtype=float)
        obj = tmp if reestimate else None
        if is_mv and "R" in mv_kw:
            tmp._vif_known_R = dict(R=mv_kw["R"], Rscale=mv_kw["Rscale"])   # R: tmp$R (same matrices as x$R)
        out[l - 1] = [_compvif(j, btt, V, x.intercept, intercept, spec=[[0]] * len(btt),
                               colnames=list(tmp.beta_names), obj=obj, coef="beta")["vif"] for j in range(len(btt))]
    return out, ("data" if use_data else "X")


def _vif_sim_alpha(x, att, intercept, reestimate, nsim, seed):
    """R: .compvifsim(coef = "alpha") for l = 1..nsim: refit the location-scale model with randomly permuted scale
    variables and compute the (G)VIFs of the permuted scale design. Returns the nsim x len(att) matrix and the
    permutation type ("data": the variables of the scale formula are permuted; "X": the columns of Z are)."""
    import re
    from . import r_rng as _rr
    from .formula_utils import model_matrix_rhs
    k = int(x.k)
    Z = np.asarray(x.Z, dtype=float)
    data = getattr(x, "data", None)
    fs = getattr(x, "formula_scale", None)
    use_data = data is not None and fs is not None
    if use_data:
        rhs = fs if isinstance(fs, str) else str(fs)
        names = [t for t in dict.fromkeys(re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", rhs.split("~")[-1])) if t in data]
        sub = getattr(x, "subset", None)
        not_na = np.asarray(x.not_na, dtype=bool)
        cols = {}
        for nm in names:
            v = np.asarray(data[nm])
            if sub is not None:
                v = v[np.asarray(sub)]
            cols[nm] = _keep_factor(data, nm, v[not_na])
    alpha_fix = np.asarray(getattr(x, "alpha_fix", np.zeros(int(x.q), dtype=bool)), dtype=bool)
    kw = dict(weights=x.weights, mods=np.asarray(x.X, dtype=float), intercept=False, link=x.link, method=x.method,
              weighted=x.weighted, test=x.test, level=x.level, control=x.control, skiphes=False)
    if alpha_fix.any():
        kw["alpha"] = np.where(alpha_fix, np.asarray(x.alpha, dtype=float), np.nan)
    if getattr(x, "optbeta", False):
        kw["optbeta"] = True
        if np.any(np.asarray(getattr(x, "beta_fix", False), dtype=bool)):
            kw["beta"] = np.where(np.asarray(x.beta_fix, dtype=bool), np.asarray(x.beta, dtype=float), np.nan)
    out = np.full((nsim, len(att)), np.nan)
    if seed is None:
        _rr.set_seed(int(np.random.randint(0, 2 ** 31 - 1)))
    for l in range(1, nsim + 1):
        if seed is not None:
            _rr.set_seed(int(seed) + l)
        if use_data:
            perm = {nm: cols[nm][_rr.sample_perm(k)] for nm in names}
            Zperm, _ = model_matrix_rhs(rhs.split("~")[-1], perm, k)
        else:
            Zperm = np.column_stack([Z[_rr.sample_perm(k), j] for j in range(Z.shape[1])])
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tmp = _fit(np.array(x.yi, dtype=float), np.array(x.vi, dtype=float), scale=Zperm, **kw)
        except Exception:
            continue
        cna = np.asarray(getattr(tmp, "coef_na_Z", np.zeros(Zperm.shape[1], dtype=bool)), dtype=bool)
        if cna.any():
            out[l - 1] = [np.inf if any((i + 1) in b for i in np.flatnonzero(cna)) else np.nan for b in att]
            continue
        V = np.array(tmp.va, dtype=float)
        obj = tmp if reestimate else None
        out[l - 1] = [_compvif(j, att, V, x.Z_intercept, intercept, spec=[[0]] * len(att),
                               colnames=list(tmp.Z_names), obj=obj, coef="alpha")["vif"] for j in range(len(att))]
    return out, ("data" if use_data else "X")


def _vif_sim_prop(vifs, simmat):
    """R: apply(vifs >= t(vif.sim), 1, mean, na.rm=TRUE).  A simulated value that is missing (the refit failed) is
    left out of the mean; a missing (G)VIF, or a column with no simulated value at all, gives NaN."""
    prop = np.full(simmat.shape[1], np.nan)
    for j in range(simmat.shape[1]):
        ok = ~np.isnan(simmat[:, j])
        if ok.any() and not np.isnan(vifs[j]):
            prop[j] = np.mean(vifs[j] >= simmat[ok, j])
    return prop


def _vif_coef_table(x, sfx, names):
    """R: coef(summary(x), type="beta" / "alpha"): estimate, se, zval (or tval and df), pval, ci.lb, ci.ub, with the
    coefficient names as ``rownames``.  ``sfx`` is "" for the location and "_alpha" for the scale coefficients."""
    def col(nm):
        v = getattr(x, nm + sfx, None)
        return None if v is None else np.array(np.ravel(v), dtype=float)
    est = np.array(np.ravel(x.alpha if sfx else x.beta), dtype=float)
    out = dict(estimate=est, se=col("se"))
    if x.test in ("knha", "adhoc", "t"):
        out["tval"] = col("zval")
        ddf = getattr(x, "ddf" + sfx, None)
        out["df"] = None if ddf is None else np.broadcast_to(np.array(np.ravel(ddf), dtype=float), est.shape).copy()
    else:
        out["zval"] = col("zval")
    out.update(pval=col("pval"), ci_lb=col("ci_lb"), ci_ub=col("ci_ub"), rownames=list(names))
    return out


def _vif_sim_is_logical(sim):
    a = np.asarray(sim) if isinstance(sim, (list, tuple, np.ndarray)) else sim
    return isinstance(a, (bool, np.bool_)) or (isinstance(a, np.ndarray) and a.dtype.kind == "b")


def _vif_sim_n(sim):
    """R: if (is.logical(sim)) sim <- ifelse(isTRUE(sim), 1000, 0) else { sim <- round(sim); if (sim <= 1) stop(...) }.
    A logical vector (or NA) is not isTRUE, so it means 'no simulation'; a string or NULL stops in round()."""
    if _vif_sim_is_logical(sim):
        a = np.ravel(np.asarray(sim))
        return 1000 if (a.size == 1 and bool(a[0])) else 0
    a = np.ravel(np.asarray(sim)) if isinstance(sim, (list, tuple, np.ndarray)) else None
    if a is not None and a.dtype.kind not in "iuf" or sim is None or isinstance(sim, str):
        raise ValueError("non-numeric argument to mathematical function")
    if a is None:
        a = np.asarray([sim], float)
    a = np.where(np.isnan(a.astype(float)), np.nan, np.round(a.astype(float)))
    if a.size == 0:
        raise ValueError("argument is of length zero")
    if a.size > 1:
        raise ValueError("the condition has length > 1")
    if np.isnan(a[0]):
        raise ValueError("missing value where TRUE/FALSE needed")
    if a[0] <= 1:
        raise ValueError("Argument 'sim' must be >= 2.")
    return int(a[0])


def vif(x, btt=None, att=None, table=False, reestimate=False, sim=False, progbar=True, seed=None, parallel="no",
        ncpus=1, cl=None, digits=None, **ddd):
    """Variance inflation factors for meta-regression models.

    Computes (generalized) variance inflation factors for the coefficients of a model with
    moderators, to examine multicollinearity among the moderators. R: ``vif()``.

    The VIF of coefficient j is Var[b_j] / Var[b'_j], where b'_j is the estimate if the other
    moderators were not in the model. Its square root is the standard error inflation factor
    (SIF). For sets of coefficients that belong together (dummy variables of a factor,
    polynomials, splines), pass them via ``btt``: this gives the generalized VIF (GVIF; Fox and
    Monette, 1992) and its GSIF = GVIF ** (1 / (2 m)) for m coefficients. Location-scale models
    can also be examined for the scale coefficients (``att``).

    Parameters
    ----------
    x : RmaUni
        A fitted model with moderators (for a model with one moderator the VIF is always 1).
    btt : int, str, list or None, default None
        Indices (or a list of such sets) of the coefficients for which a GVIF is computed; a
        string is matched against the coefficient names. If None, VIFs of the individual
        coefficients are computed.
    att : int, str, list or None, default None
        Same as ``btt`` for the scale coefficients of a location-scale model.
    table : bool, default False
        Whether to add the VIFs to the coefficient table (only when ``btt``/``att`` is None).
    reestimate : bool, default False
        Whether to refit the model when removing the other moderators, which accounts for the
        effect on residual heterogeneity (more accurate, slower). Works for ``rma.uni``,
        ``rma.ls`` and ``rma.mv`` fits. A failed refit gives a missing (G)VIF. For ``rma.mv`` fits
        with known correlation matrices (``R``), the refits use the matrices in the order of the
        levels of the grouping variable, as R does; ``NotImplementedError`` is raised when that
        order cannot be identified from the fit (a matrix with row/column names not in level
        order whose variance component is estimated as zero, or several such matrices).
    sim : bool or int, default False
        Whether to simulate the distribution of each (G)VIF under independence by refitting the
        model with randomly permuted moderators (``True`` gives 1000 iterations, an integer of 2
        or more sets the number). Results are stored in ``sim`` and the proportion of simulated
        values at or below the observed (G)VIF in ``prop``. Available for location (``btt``)
        coefficients of ``rma.uni``, ``rma.ls`` and ``rma.mv`` fits (including ``rma.mv`` fits with
        known correlation matrices via ``R``) and for the scale coefficients (``att``) of location-scale fits.
    progbar : bool, default True
        Only relevant for ``sim``.
    seed : int or None, default None
        Only relevant for ``sim``.
    parallel : {"no", "snow", "multicore"}, default "no"
        R's choice of parallel back end for the simulation. The simulated data sets are fitted one after the
        other here whatever the value; with a ``seed`` the result is the same as R's in every mode, because
        simulation ``l`` starts from ``seed + l``.
    ncpus : int, default 1
        Number of processes R would use (checked as in R, not used).
    cl : object or None, default None
        R's cluster object (accepted, not used).
    digits : int or None, default None
        Number of decimal places used when printing.
    **ddd
        Further arguments: ``fixed`` and ``intercept`` (bool).

    Returns
    -------
    BiasResult
        Object with attributes ``vif`` (list of dicts with ``spec``, ``coefs``, ``coefname``,
        ``m``, ``vif`` and ``sif``), ``vifs`` (array of the VIF/GVIF values) and ``names``. For
        location-scale models with both parts, ``beta`` and ``alpha`` components are returned.

    Notes
    -----
    There is no firm cutoff for a "large" VIF; values of 5 or 10 are sometimes suggested but are
    essentially arbitrary.

    References
    ----------
    Fox, J. and Monette, G. (1992). Generalized collinearity diagnostics. Journal of the
    American Statistical Association, 87, 178-183.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.45, 0.62, 0.30, 0.81, 0.12, 0.55, 0.95, 0.20, 0.70, 0.38]
    >>> vi = [0.02, 0.05, 0.03, 0.09, 0.04, 0.06, 0.12, 0.015, 0.10, 0.07]
    >>> mods = np.column_stack([[0.1, 0.5, 0.9, 0.4, 0.3, 0.8, 0.2, 0.7, 0.6, 1.0], np.arange(1.0, 11.0)])
    >>> res = mf.rma(yi, vi, mods=mods)
    >>> v = mf.vif(res)
    >>> v.names
    ['X1', 'X2']
    >>> np.round(v.vifs, 4)
    array([1.3986, 1.3986])
    >>> round(float(v.vif[0]["sif"]), 4)
    1.1826
    >>> mf.vif(res, btt=[2, 3]).vif[0]["m"]
    2

    See Also
    --------
    rma, vcov
    
    """
    dstore = _stored_digits(x, digits)
    _nomethod_vec(x, "vif")
    if not _is_rma(x):
        raise ValueError("Argument 'x' must be an object of class \"rma\".")
    from ._rhelp import check_flag, AND_FLAG, AND_K, LEN0
    is_ls = isinstance(x, RmaLs)
    vif_loc = not x.int_only
    vif_scale = bool(is_ls and not getattr(x, "Z_int_only", False))
    if not vif_loc and not vif_scale:
        raise ValueError("VIFs not applicable to intercept-only models.")
    _chkdots(ddd.keys(), ("fixed", "intercept", "time", "LB", "joinb", "joina"))
    fixed = bool(ddd.get("fixed", False))
    intercept = bool(ddd.get("intercept", False))
    # R: match.arg(parallel, c("no", "snow", "multicore")); ncpus must be >= 1 when a parallel back end is asked for
    _par = [c_ for c_ in ("no", "snow", "multicore") if isinstance(parallel, str) and parallel and c_.startswith(parallel)]
    if len(_par) != 1:
        raise ValueError("'arg' should be one of “no”, “snow”, “multicore”")
    parallel = _par[0]
    if parallel == "no" and ncpus > 1:
        parallel = "snow"
    if parallel == "snow" and ncpus < 2:
        parallel = "no"
    sim_n = _vif_sim_n(sim)
    if not _vif_sim_is_logical(sim) and sim_n <= 1:
        parallel = "no"
    if parallel != "no" and int(ncpus) < 1:
        raise ValueError("Argument 'ncpus' must be >= 1.")
    check_flag(progbar, "invalid argument type", "the condition has length > 1", empty=LEN0)   # R: if (!progbar)
    if sim_n >= 2:
        cls_ = _uni_klass(x)
        if cls_ == "glmm":
            raise ValueError("Cannot use 'sim' with models of class 'rma.glmm'.")
        if _is_robust_(x):
            raise ValueError("Cannot use 'sim' with models of class 'robust.rma'.")
        if cls_ == "sel":
            raise ValueError("Cannot use 'sim' with models of class 'rma.uni.selmodel'.")
    check_flag(reestimate, *AND_FLAG, empty=LEN0, empty_chr=AND_K["empty_chr"])      # R: reestimate && inherits(x, ...)
    if _rclass(x) == "rma.mv" and getattr(x, "withR", False) and (reestimate or sim_n >= 2):
        _mv_refit_kwargs(x)   # resolve the known correlation matrices once; fails here if they cannot be identified
    bttmiss = btt is None
    attmiss = att is None
    if not attmiss and not is_ls:
        raise ValueError("Argument 'att' only relevant for location-scale models.")

    def block(spec_in, missing, p, int_incl, names, xint, V, coef):
        if missing:
            spec_list = [[v] for v in (range(2, p + 1) if (xint and not intercept) else range(1, p + 1))]
        else:
            s = spec_in
            if isinstance(s, str):
                s = [s]
            elif isinstance(s, (list, tuple)) and len(s) and all(isinstance(v, str) for v in s):
                s = [[v] for v in s]
            elif isinstance(s, (list, tuple)) and any(isinstance(v, (list, tuple)) for v in s):
                s = [list(v) if isinstance(v, (list, tuple)) else [v] for v in s]
            elif isinstance(s, (list, tuple, np.ndarray, int, float)):
                s = [list(np.atleast_1d(s))]
            spec_list = [([v] if isinstance(v, str) else list(v)) if not isinstance(v, list) else v for v in s]
            spec_list = [[w for w in v] for v in spec_list]
        bl = []
        spec_str = []
        for sp in spec_list:
            if len(sp) and isinstance(sp[0], str):
                bl.append(_set_btt_names(sp, names, fixed) if len(sp) > 1 else _set_btt(sp[0], p, int_incl, names, fixed=fixed))
                spec_str.append(sp[0] if len(sp) == 1 else ",".join(sp))
            else:
                ints = [int(v) for v in sp]
                bl.append(_set_btt(ints, p, int_incl, names, fixed=fixed))
                spec_str.append(format_btt(ints))
        if xint and not intercept and any(len(b) == 1 and b[0] == 1 for b in bl):
            raise ValueError("Cannot compute VIF(s) for the specified '%s' argument." % ("btt" if coef == "beta" else "att"))
        obj = x if reestimate else None
        items = []
        for j in range(len(bl)):
            it = _compvif(j, bl, V, xint, intercept, spec=[[0]] * len(bl), colnames=names, obj=obj, coef=coef)
            it["spec"] = spec_str[j]
            items.append(it)
        block.last_btt = bl
        return items

    out = {}
    res_loc = None
    if vif_loc:
        names = list(getattr(x, "X_names", None) or getattr(x, "xnames", None) or getattr(x, "beta_names", None) or ["X%d" % (i + 1) for i in range(x.p)])
        items = block(btt, bttmiss, x.p, x.int_incl, names, x.intercept, np.array(x.vb, dtype=float), "beta")
        res_loc = BiasResult("vif.rma", vif=items, vifs=np.array([i["vif"] for i in items]),
                           names=[i["coefname"] for i in items] if bttmiss else [i["coefs"] for i in items],
                           bttspec=not bttmiss, digits=dstore)
        check_flag(table, *AND_FLAG, **AND_K)             # R: table && bttmiss
        if table and bttmiss:
            res_loc.table = _vif_coef_table(x, "", names)
            res_loc.test = x.test
        sim_loc = sim_n
        if np.all(res_loc.vifs[~np.isnan(res_loc.vifs)] == 1):
            sim_loc = 0
        if sim_n >= 2 and np.any(np.asarray(x.coef_na, dtype=bool)):
            warnings.warn("Cannot use 'sim' when some redundant predictors were dropped from the model.", MetaforWarning)
            sim_loc = 0
        if sim_loc >= 2:
            simmat, simtype = _vif_sim_beta(x, block.last_btt, intercept, reestimate, sim_loc, seed)
            res_loc.sim = simmat
            res_loc.sim_type = simtype
            res_loc.prop = _vif_sim_prop(res_loc.vifs, simmat)
        res = res_loc
    if vif_scale:
        names = list(getattr(x, "Z_names", None) or ["Z%d" % (i + 1) for i in range(x.q)])
        items = block(att, attmiss, x.q, x.Z_int_incl, names, x.Z_intercept, np.array(x.va, dtype=float), "alpha")
        res_s = BiasResult("vif.rma", vif=items, vifs=np.array([i["vif"] for i in items]),
                         names=[i["coefname"] for i in items] if attmiss else [i["coefs"] for i in items],
                         attspec=not attmiss, digits=dstore)
        check_flag(table, *AND_FLAG, **AND_K)             # R: table && attmiss
        if table and attmiss:
            res_s.table = _vif_coef_table(x, "_alpha", names)
            res_s.test = x.test
        sim_scale = sim_n
        if np.all(res_s.vifs[~np.isnan(res_s.vifs)] == 1):
            sim_scale = 0
        if sim_n >= 2 and np.any(np.asarray(getattr(x, "coef_na_Z", False), dtype=bool)):
            warnings.warn("Cannot use 'sim' when some redundant predictors were dropped from the model.", MetaforWarning)
            sim_scale = 0
        if sim_scale >= 2:
            simmat, simtype = _vif_sim_alpha(x, block.last_btt, intercept, reestimate, sim_scale, seed)
            res_s.sim = simmat
            res_s.sim_type = simtype
            res_s.prop = _vif_sim_prop(res_s.vifs, simmat)
        res = BiasResult("vif.rma", beta=res_loc, alpha=res_s) if vif_loc else res_s
    return res


def as_data_frame_vif(x):
    """R: as.data.frame.vif.rma(): dict of columns (spec dropped when all specifications are numeric)."""
    if getattr(x, "_cls", None) != "vif.rma":
        raise ValueError("Argument 'x' must be an object of class \"vif.rma\".")
    if hasattr(x, "alpha") and x.alpha is not None:
        return dict(beta=as_data_frame_vif(x.beta), alpha=as_data_frame_vif(x.alpha))
    tab = dict(spec=[v["spec"] for v in x.vif], coefs=[v["coefs"] for v in x.vif], m=[v["m"] for v in x.vif],
               vif=[v["vif"] for v in x.vif], sif=[v["sif"] for v in x.vif])
    if all(s[:1] in list("123456789") for s in tab["spec"]):
        del tab["spec"]
    tab["rownames"] = None if getattr(x, "bttspec", False) or getattr(x, "attspec", False) else list(x.names)
    return tab
