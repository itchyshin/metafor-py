# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of the transformation functions from the R package 'metafor'
# (transf.r, metafor 5.3-4, commit 0031b3e): all 58 transf.* functions.
# Original R code Copyright (C) Wolfgang Viechtbauer; this Python translation is
# distributed under the same licence (GPL-2.0-or-later).
"""Transformation functions (``transf_*``) for meta-analysis.

Vectorised functions that transform effect sizes or proportions (Fisher's z, logit, probit,
arcsine, Freeman-Tukey, ...), back-transform them (including integral and mode
variants that account for between-study variance), or convert between effect size
measures. They mirror ``transf.*()`` in R. Values may be passed as scalars or
array-likes. Missing values propagate, and out-of-range values follow the R
behaviour (documented per function).

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later
"""

import math
import warnings
from ._warn import MetaforWarning

import numpy as np

from ._rhelp import (DBL_EPSILON, NamedVector, dnorm, optimize_max, pnorm, plogis, qlogis, qnorm,
                     r_integrate, rseq, uniroot_root)

_PI = math.pi
_NAN = float("nan")


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _ret(x, like):
    """Return a float for scalar input (as the pilot did) and an array otherwise."""
    return float(np.ravel(x)[0]) if (np.ndim(like) == 0 and np.size(x) == 1) else x


def _vec(xi):
    return np.atleast_1d(np.asarray(xi, dtype=float))


def _is_scalar_in(xi):
    return np.ndim(xi) == 0


def _nanwarn(out, *inputs):
    """R's 'NaNs produced' warning: NaN output from non-NaN input."""
    out = np.atleast_1d(out)
    ok = np.ones(out.shape, dtype=bool)
    for a in inputs:
        a = np.atleast_1d(np.asarray(a, dtype=float))
        if a.shape == out.shape:
            ok &= ~np.isnan(a)
    if np.any(np.isnan(out) & ok):
        warnings.warn("NaNs produced", MetaforWarning, stacklevel=3)


def _rec(a, n):
    a = np.atleast_1d(np.asarray(a, dtype=float))
    if len(a) == n:
        return a
    return a[np.arange(n) % len(a)]


def _is_list(targs):
    return isinstance(targs, dict)


def _dollar(lst, name):
    """R: ``lst$name`` on a list (exact, else unique partial match)."""
    if name in lst:
        return lst[name]
    hits = [k for k in lst if str(k).startswith(name)]
    if len(hits) == 1:
        return lst[hits[0]]
    return None


def _length(v):
    if v is None:
        return 0
    if isinstance(v, NamedVector):
        return len(v)
    if isinstance(v, dict):
        return len(v)
    return int(np.size(v))


def _scalar_value(v):
    """First element as float for a (length-1) R value."""
    if isinstance(v, NamedVector):
        v = v.values
    return float(np.atleast_1d(np.asarray(v, dtype=float))[0])


def _chktargsint(targs):
    """R: ``.chktargsint()`` -> dict with keys among tau2/lower/upper."""
    if _length(targs) > 3:
        raise ValueError("Length of the 'targs' argument must be <= 3.")
    if isinstance(targs, NamedVector):
        vals = targs.values
        names = targs.names
        out = {}
        for key, ch in (("tau2", "t"), ("lower", "l"), ("upper", "u")):
            sel = [vals[i] for i, nm in enumerate(names) if nm.startswith(ch)]
            if len(sel) > 0:
                out[key] = np.asarray(sel, dtype=float)
        targs = out
    elif targs is not None and not _is_list(targs):
        vals = np.atleast_1d(np.asarray(targs, dtype=float))
        targs = {k: vals[i:i + 1] for i, k in enumerate(("tau2", "lower", "upper")[:len(vals)])}
    elif _is_list(targs):
        targs = {k: np.atleast_1d(np.asarray(v, dtype=float)) for k, v in targs.items()}
    else:
        targs = {}
    if any(len(v) > 1 for v in targs.values()):
        raise ValueError("Elements of the 'targs' arguments must be scalars.")
    tau2 = _dollar(targs, "tau2")
    if tau2 is None:
        raise ValueError("Must specify a 'tau2' value via the 'targs' argument.")
    if np.isnan(tau2[0]):
        raise ValueError("missing value where TRUE/FALSE needed")
    if tau2[0] < 0:
        raise ValueError("Value of 'tau2' must be >= 0 to use an integral transformation.")
    out = {"tau2": float(tau2[0])}
    lo = _dollar(targs, "lower")
    up = _dollar(targs, "upper")
    if lo is not None:
        out["lower"] = float(lo[0])
    if up is not None:
        out["upper"] = float(up[0])
    return out


def _chktau2mode(targs, unname=False):
    """Shared start of the ``*.mode`` functions: returns the (clamped) tau2."""
    if targs is None or (_is_list(targs) and _dollar(targs, "tau2") is None):
        raise ValueError("Must specify a 'tau2' value via the 'targs' argument.")
    tau2 = _dollar(targs, "tau2") if _is_list(targs) else targs
    if isinstance(tau2, NamedVector):
        tau2 = tau2.values
    tau2 = np.atleast_1d(np.asarray(tau2, dtype=float))
    if len(tau2) > 1:
        raise ValueError("Value of 'tau2' argument must be a scalar.")
    tau2 = float(tau2[0])
    if tau2 != tau2:
        raise ValueError("missing value where TRUE/FALSE needed")
    if tau2 < 0:
        raise ValueError("Value of 'tau2' must be >= 0 to use this transformation function.")
    if tau2 < DBL_EPSILON:
        tau2 = 0.0
    return tau2


def _int_transf(xi, targs, toint, direct, lower_default, upper_default):
    """Common body of the ``*.int`` functions (R: integrate() over a normal density)."""
    t = _chktargsint(targs)
    xi = _vec(xi)
    tau2 = t["tau2"]
    if tau2 < DBL_EPSILON:
        tau2 = 0.0
    tau = math.sqrt(tau2)
    return t, xi, tau2, tau


def _mapply_integrate(xi, tau, lower, upper, toint):
    n = len(xi)
    if n == 0:
        return np.array([])
    lower = _rec(lower, n)
    upper = _rec(upper, n)
    out = np.empty(n)
    for i in range(n):
        lo, up = float(lower[i]), float(upper[i])
        if math.isinf(lo) and math.isinf(up):   # R's integrate(): two infinite limits mean the whole real line
            lo, up = -math.inf, math.inf
        try:
            out[i] = r_integrate(lambda z: float(toint(np.array([z]), xi[i], tau)[0]), lo, up)
        except Exception:
            out[i] = _NAN
    return out


def _rmax0(xi, tau):
    """R: ``max(0, xi - 10*tau)`` (NA if any element is NA)."""
    v = xi - 10 * tau
    return _NAN if np.any(np.isnan(v)) else max(0.0, float(np.max(v))) if len(v) else 0.0


def _rmin(cap, v):
    return _NAN if np.any(np.isnan(v)) else min(cap, float(np.min(v))) if len(v) else cap


def _mode_tile(vals, n):
    """tau2 == 0 branch of the ``*.mode`` functions: sapply() returns an n x n matrix that c() flattens."""
    vals = np.atleast_1d(vals)
    return np.tile(vals, n) if n > 0 else np.array([])


def _mode_apply(xi, fun):
    out = np.empty(len(xi))
    for i, x in enumerate(xi):
        try:
            out[i] = fun(float(x))
        except Exception:
            out[i] = _NAN
    return out


# ---------------------------------------------------------------------------
# correlations / Fisher's z
# ---------------------------------------------------------------------------

def transf_rtoz(xi):
    r"""Fisher's r-to-z transformation for correlation coefficients.

    Same as ``arctanh(xi)`` (R: ``transf.rtoz()``). Values outside [-1, 1] are
    first truncated to -1 or 1, so the result can be infinite.

    Parameters
    ----------
    xi : array_like or float
        Values to be transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    Notes
    -----
    The transformation is :math:`z = \frac{1}{2}\log\frac{1+r}{1-r}`.

    See Also
    --------
    transf_ztor
    transf_ztor_int
    transf_ztor_mode
    transf_r2toz

    References
    ----------
    Fisher, R. A. (1921). On the "probable error" of a coefficient of correlation deduced from a small sample. *Metron*, 1, 1-32.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_rtoz(0.5), 4)
    0.5493
    """
    xi = np.array(xi, dtype=float)
    xi = np.where(xi > 1, 1.0, np.where(xi < -1, -1.0, xi))
    with np.errstate(all="ignore"):
        return _ret(np.arctanh(xi), xi)


def transf_ztor(xi):
    """Inverse of Fisher's r-to-z transformation (z-to-r).

    Same as ``tanh(xi)`` (R: ``transf.ztor()``).

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_rtoz
    transf_ztor_int
    transf_ztor_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_ztor(0.5493), 4)
    0.5
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(np.tanh(xi), xi)


def transf_ztor_int(xi, targs=None):
    r"""Integral back-transformation from Fisher's z to r.

    Averages ``tanh(z)`` over a normal distribution of z with mean ``xi`` and
    variance ``tau2``, so that the result estimates the mean (not the median)
    correlation.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed (typically the model estimate or the
        confidence interval bounds on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required)
        and optionally ``lower`` and ``upper`` (the limits of integration; see
        Notes). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The integral transformation (Igelmann et al.) of a transformation
    function :math:`h(z)` is

    .. math:: \int_{\mathrm{lower}}^{\mathrm{upper}} h(z) f(z)\, dz,

    where :math:`f(z)` is the density of a normal distribution with mean ``xi``
    and variance ``targs['tau2']``, and the limits are ``targs['lower']`` and
    ``targs['upper']``. This gives an estimate of the *mean* on the original
    scale, whereas simply back-transforming ``xi`` gives the *median*. The
    default limits are ``xi -/+ 10 * tau`` (clipped to the natural range of the
    transformed values where there is one). If ``tau2`` is 0 (or numerically
    zero), the plain back-transformation is returned.

    For this function the default limits are ``xi - 10 * tau`` and ``xi + 10 * tau``.

    See Also
    --------
    transf_ztor
    transf_ztor_mode
    transf_rtoz

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_ztor_int(0.5, targs={'tau2': 0.1}), 4)
    array([0.43])
    >>> np.round(mf.transf_ztor_int([0.2, 0.5], targs={'tau2': 0.1, 'lower': -3, 'upper': 3}), 4)
    array([0.1813, 0.43  ])
    """
    t = _chktargsint(targs)
    xv = _vec(xi)
    tau2 = t["tau2"]
    if tau2 < DBL_EPSILON:
        tau2 = 0.0
    tau = math.sqrt(tau2)
    lower = t["lower"] if "lower" in t else xv - 10 * tau
    upper = t["upper"] if "upper" in t else xv + 10 * tau
    if tau2 == 0:
        return np.tanh(xv)
    return _mapply_integrate(xv, tau, lower, upper, lambda z, x, s: np.tanh(z) * dnorm(z, x, s))


def transf_ztor_mode(xi, targs=None):
    """Mode of an atanh-normal variable (Fisher's z-to-r scale).

    Returns the mode on the correlation scale when Fisher's z is normally
    distributed with mean ``xi`` and variance ``tau2``.

    Parameters
    ----------
    xi : array_like or float
        Values (means of the normal distribution on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required,
        and a scalar >= 0). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The ``*_mode`` functions return the mode of the distribution on the
    original scale that results when the transformed values are normally
    distributed with mean ``xi`` and variance ``targs['tau2']``. The mode is found
    numerically by maximising the density of that distribution.

    See Also
    --------
    transf_ztor
    transf_ztor_int

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_ztor_mode(0.5, targs={'tau2': 0.1}), 4)
    array([0.5432])
    """
    tau2 = _chktau2mode(targs)
    tau = math.sqrt(tau2)
    xv = _vec(xi)
    if tau2 == 0:
        return _mode_tile(np.tanh(xv), len(xv))

    def one(mu):
        def f(x):
            with np.errstate(all="ignore"):
                return float(np.ravel(dnorm(math.atanh(x), mu, tau))[0] / (1 - x * x))
        return optimize_max(f, -0.9999, 0.9999)

    return _mode_apply(xv, one)


def transf_r2toz(xi):
    r"""Variance stabilizing transformation for the coefficient of determination.

    Computes :math:`z = \frac{1}{2}\log\frac{1+\sqrt{R^2}}{1-\sqrt{R^2}}`, i.e.
    ``arctanh(sqrt(xi))`` (R: ``transf.r2toz()``). Values outside [0, 1] are
    first truncated to 0 or 1.

    Parameters
    ----------
    xi : array_like or float
        Values to be transformed (R-squared values).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    Notes
    -----
    This is the transformation of Olkin and Finn (1995) with an extra factor of 1/2, for consistency with the usual r-to-z transformation.

    See Also
    --------
    transf_ztor2
    transf_rtoz

    References
    ----------
    Olkin, I., & Finn, J. D. (1995). Correlations redux. *Psychological Bulletin*, 118(1), 155-164.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_r2toz(0.25), 4)
    0.5493
    """
    xi = np.array(xi, dtype=float)
    xi = np.where(xi > 1, 1.0, np.where(xi < 0, 0.0, xi))
    with np.errstate(all="ignore"):
        return _ret(np.arctanh(np.sqrt(xi)), xi)


def transf_ztor2(xi):
    """Inverse of the R-squared variance stabilizing transformation.

    Computes ``tanh(xi) ** 2`` (R: ``transf.ztor2()``).

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_r2toz
    transf_ztor

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_ztor2(0.5493), 4)
    0.25
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(np.tanh(xi) ** 2, xi)


# ---------------------------------------------------------------------------
# exp
# ---------------------------------------------------------------------------

def transf_exp_int(xi, targs=None):
    """Integral back-transformation for the exponential (log) transformation.

    Gives the mean of a log-normal variable with log-scale mean ``xi`` and
    variance ``tau2``, i.e. ``exp(xi + tau2 / 2)``. Plain ``exp(xi)`` is the
    median.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed (typically the model estimate or the
        confidence interval bounds on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required)
        and optionally ``lower`` and ``upper`` (the limits of integration; see
        Notes). A bare number is read as ``tau2``.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    Notes
    -----
    The integral transformation averages the back-transformation over a normal distribution with mean ``xi`` and variance ``targs['tau2']``; see :func:`transf_ztor_int` for the general method.

    For the exponential transformation the integral has a closed form, so ``lower`` and ``upper`` are not used and the result is exactly ``exp(xi + tau2 / 2)``.

    See Also
    --------
    transf_exp_mode
    transf_ilogit_int

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_exp_int(0.2, targs={'tau2': 0.1}), 4)
    1.284
    """
    t = _chktargsint(targs)
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        return _ret(np.exp(xi + t["tau2"] / 2), xi)


def transf_exp_mode(xi, targs=None):
    """Mode of a log-normal variable.

    Gives ``exp(xi - tau2)``, the mode of a log-normal variable with log-scale
    mean ``xi`` and variance ``tau2``.

    Parameters
    ----------
    xi : array_like or float
        Values (means of the normal distribution on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required,
        and a scalar >= 0). A bare number is read as ``tau2``.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    Notes
    -----
    The mode is found numerically; see :func:`transf_ztor_mode` for the general description.

    See Also
    --------
    transf_exp_int

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_exp_mode(0.2, targs={'tau2': 0.1}), 4)
    1.1052
    """
    tau2 = _chktau2mode(targs)
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        return _ret(np.exp(xi - tau2), xi)


# ---------------------------------------------------------------------------
# logit
# ---------------------------------------------------------------------------

def transf_logit(xi):
    """Logit (log odds) transformation for proportions.

    Same as ``qlogis(xi)`` (R: ``transf.logit()``). Values outside [0, 1] give
    NaN with a warning.

    Parameters
    ----------
    xi : array_like or float
        Values to be transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_ilogit
    transf_probit
    transf_arcsin

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_logit(0.25), 4)
    -1.0986
    """
    xi = np.asarray(xi, dtype=float)
    out = qlogis(xi)
    _nanwarn(out, xi)
    return _ret(out, xi)


def transf_ilogit(xi):
    """Inverse logit transformation.

    Same as ``plogis(xi)``, i.e. ``1 / (1 + exp(-xi))`` (R:
    ``transf.ilogit()``).

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_logit
    transf_ilogit_int
    transf_ilogit_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_ilogit(0.5), 4)
    0.6225
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(plogis(xi), xi)


def transf_ilogit_int(xi, targs=None):
    """Integral back-transformation for the inverse logit transformation.

    Averages the inverse logit over a normal distribution with mean ``xi`` and
    variance ``tau2``, giving an estimate of the mean proportion.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed (typically the model estimate or the
        confidence interval bounds on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required)
        and optionally ``lower`` and ``upper`` (the limits of integration; see
        Notes). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The integral transformation averages the back-transformation over a normal distribution with mean ``xi`` and variance ``targs['tau2']``; see :func:`transf_ztor_int` for the general method.

    For this function the default limits are ``xi - 10 * tau`` and ``xi + 10 * tau``.

    See Also
    --------
    transf_ilogit
    transf_ilogit_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_ilogit_int(0.5, targs={'tau2': 0.2}), 4)
    array([0.6172])
    """
    t = _chktargsint(targs)
    xv = _vec(xi)
    tau2 = t["tau2"]
    if tau2 < DBL_EPSILON:
        tau2 = 0.0
    tau = math.sqrt(tau2)
    lower = t["lower"] if "lower" in t else xv - 10 * tau
    upper = t["upper"] if "upper" in t else xv + 10 * tau
    if tau2 == 0:
        return plogis(xv)
    return _mapply_integrate(xv, tau, lower, upper, lambda z, x, s: plogis(z) * dnorm(z, x, s))


def transf_ilogit_mode(xi, targs=None):
    """Mode of a logit-normal variable.

    Mode on the proportion scale when the logit is normally distributed with
    mean ``xi`` and variance ``tau2``. A distribution can be multimodal for
    large ``tau2``, in which case NaN is returned.

    Parameters
    ----------
    xi : array_like or float
        Values (means of the normal distribution on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required,
        and a scalar >= 0). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The mode is found numerically; see :func:`transf_ztor_mode` for the general description.

    See Also
    --------
    transf_ilogit
    transf_ilogit_int

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_ilogit_mode(0.5, targs={'tau2': 0.2}), 4)
    array([0.6351])
    """
    tau2 = _chktau2mode(targs)
    tau = math.sqrt(tau2)
    xv = _vec(xi)
    if tau2 == 0:
        return _mode_tile(plogis(xv), len(xv))
    xs = rseq(0.0, 1.0, 10 ** 5)

    def modefun(x, mu):
        with np.errstate(all="ignore"):
            return tau ** 2 * (2 * x - 1) + mu - qlogis(x)

    def one(mu):
        ys = modefun(xs, mu)
        with np.errstate(all="ignore"):
            d = np.diff(ys)
            sg = np.sign(d)
        nmodes = len({("nan" if np.isnan(v) else float(v)) for v in sg})
        if nmodes == 1:
            return uniroot_root(lambda z: float(modefun(np.float64(z), mu)), 0.0, 1.0)
        return _NAN

    return _mode_apply(xv, one)


# ---------------------------------------------------------------------------
# arcsine
# ---------------------------------------------------------------------------

def transf_arcsin(xi):
    """Arcsine square root transformation for proportions.

    Computes ``arcsin(sqrt(xi))`` (R: ``transf.arcsin()``). Values outside [0,
    1] give NaN with a warning.

    Parameters
    ----------
    xi : array_like or float
        Values to be transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_iarcsin
    transf_pft
    transf_logit

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_arcsin(0.25), 4)
    0.5236
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        r = np.sqrt(xi)
        out = np.arcsin(r)
    _nanwarn(out, xi)
    return _ret(out, xi)


def transf_iarcsin(xi):
    """Inverse of the arcsine square root transformation.

    Computes ``sin(xi) ** 2``. Values below 0 give 0 and values above pi/2 give
    1.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_arcsin
    transf_iarcsin_int
    transf_iarcsin_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_iarcsin(0.5236), 4)
    0.25
    """
    xi = np.asarray(xi, dtype=float)
    if np.any(np.isinf(xi)):
        warnings.warn("NaNs produced", MetaforWarning, stacklevel=2)
    with np.errstate(all="ignore"):
        zi = np.sin(xi) ** 2
    zi = np.where(xi < 0, 0.0, zi)
    zi = np.where(xi > _PI / 2, 1.0, zi)
    return _ret(zi, xi)


def transf_iarcsin_int(xi, targs=None):
    """Integral back-transformation for the inverse arcsine square root transformation.

    Averages the inverse arcsine transformation over a normal distribution with
    mean ``xi`` and variance ``tau2`` that is truncated to [0, pi/2].

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed (typically the model estimate or the
        confidence interval bounds on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required)
        and optionally ``lower`` and ``upper`` (the limits of integration; see
        Notes). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The integral transformation averages the back-transformation over a normal distribution with mean ``xi`` and variance ``targs['tau2']``; see :func:`transf_ztor_int` for the general method.

    For this function the default limits are ``max(0, xi - 10 * tau)`` and ``min(pi / 2, xi + 10 * tau)``; the normal density is rescaled to integrate to one over [0, pi/2].

    See Also
    --------
    transf_iarcsin
    transf_iarcsin_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_iarcsin_int(0.5, targs={'tau2': 0.05}), 4)
    array([0.2587])
    """
    t = _chktargsint(targs)
    xv = _vec(xi)
    tau2 = t["tau2"]
    if tau2 < DBL_EPSILON:
        tau2 = 0.0
    tau = math.sqrt(t["tau2"])  # R recomputes tau from the unclamped tau2 (no visible effect)
    lower = t["lower"] if "lower" in t else _rmax0(xv, tau)
    upper = t["upper"] if "upper" in t else _rmin(_PI / 2, xv + 10 * tau)
    if tau2 == 0:
        return np.atleast_1d(transf_iarcsin(xv))

    def toint(z, x, s):
        with np.errstate(all="ignore"):
            return np.atleast_1d(transf_iarcsin(z)) * dnorm(z, x, s) / (pnorm((_PI / 2 - x) / s) - pnorm(-x / s))

    return _mapply_integrate(xv, tau, lower, upper, toint)


def transf_iarcsin_mode(xi, targs=None):
    """Mode of an arcsine-square-root-normal variable.

    Mode on the proportion scale when the arcsine square root transformed value
    is normal with mean ``xi`` and variance ``tau2``, truncated to [0, pi/2].

    Parameters
    ----------
    xi : array_like or float
        Values (means of the normal distribution on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required,
        and a scalar >= 0). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The mode is found numerically; see :func:`transf_ztor_mode` for the general description.

    See Also
    --------
    transf_iarcsin
    transf_iarcsin_int

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_iarcsin_mode(0.5, targs={'tau2': 0.05}), 4)
    array([0.155])
    """
    tau2 = _chktau2mode(targs)
    tau = math.sqrt(tau2)
    xv = _vec(xi)
    if tau2 == 0:
        return _mode_tile(np.atleast_1d(transf_iarcsin(xv)), len(xv))

    def one(mu):
        def f(x):
            with np.errstate(all="ignore"):
                return float(np.ravel(dnorm(np.arcsin(np.sqrt(x)), mu, tau))[0] /
                             (2 * np.sqrt(x * (1 - x)) * (pnorm((_PI / 2 - mu) / tau) - pnorm(-mu / tau))))
        return optimize_max(f, 0.0, 1.0)

    return _mode_apply(xv, one)


# ---------------------------------------------------------------------------
# probit
# ---------------------------------------------------------------------------

def transf_probit(xi):
    """Probit transformation for proportions.

    Same as ``qnorm(xi)`` (R: ``transf.probit()``). Values outside [0, 1] give
    NaN with a warning.

    Parameters
    ----------
    xi : array_like or float
        Values to be transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_iprobit
    transf_logit

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_probit(0.975), 4)
    1.96
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        out = qnorm(xi)
    _nanwarn(out, xi)
    return _ret(out, xi)


def transf_iprobit(xi):
    """Inverse probit transformation.

    Same as ``pnorm(xi)``, the standard normal distribution function.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_probit
    transf_iprobit_int
    transf_iprobit_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_iprobit(1.96), 4)
    0.975
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(pnorm(xi), xi)


def transf_iprobit_int(xi, targs=None):
    """Integral back-transformation for the inverse probit transformation.

    Averages the standard normal distribution function over a normal
    distribution with mean ``xi`` and variance ``tau2``, giving an estimate of
    the mean proportion.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed (typically the model estimate or the
        confidence interval bounds on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required)
        and optionally ``lower`` and ``upper`` (the limits of integration; see
        Notes). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The integral transformation averages the back-transformation over a normal distribution with mean ``xi`` and variance ``targs['tau2']``; see :func:`transf_ztor_int` for the general method.

    For this function the default limits are ``xi - 10 * tau`` and ``xi + 10 * tau``.

    See Also
    --------
    transf_iprobit
    transf_iprobit_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_iprobit_int(0.5, targs={'tau2': 0.2}), 4)
    array([0.676])
    """
    t = _chktargsint(targs)
    xv = _vec(xi)
    tau2 = t["tau2"]
    if tau2 < DBL_EPSILON:
        tau2 = 0.0
    tau = math.sqrt(t["tau2"])
    lower = t["lower"] if "lower" in t else xv - 10 * tau
    upper = t["upper"] if "upper" in t else xv + 10 * tau
    if tau2 == 0:
        return pnorm(xv)
    return _mapply_integrate(xv, tau, lower, upper, lambda z, x, s: pnorm(z) * dnorm(z, x, s))


def transf_iprobit_mode(xi, targs=None):
    """Mode of a probit-normal variable.

    Mode on the proportion scale when the probit is normally distributed with
    mean ``xi`` and variance ``tau2``.

    Parameters
    ----------
    xi : array_like or float
        Values (means of the normal distribution on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required,
        and a scalar >= 0). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The mode is found numerically; see :func:`transf_ztor_mode` for the general description.

    See Also
    --------
    transf_iprobit
    transf_iprobit_int

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_iprobit_mode(0.5, targs={'tau2': 0.2}), 4)
    array([0.734])
    """
    tau2 = _chktau2mode(targs)
    tau = math.sqrt(tau2)
    xv = _vec(xi)
    if tau2 == 0:
        return _mode_tile(pnorm(xv), len(xv))

    def one(mu):
        def f(x):
            with np.errstate(all="ignore"):
                q = qnorm(x)
                return float(dnorm(q, mu, tau) / dnorm(q))
        return optimize_max(f, 0.0, 1.0)

    return _mode_apply(xv, one)


# ---------------------------------------------------------------------------
# Freeman-Tukey (proportions, incidence rates)
# ---------------------------------------------------------------------------

def _need(arg, name):
    if arg is None:
        raise ValueError('argument "%s" is missing, with no default' % name)
    return np.asarray(arg, dtype=float)


def _pft_core(xi, ni):
    with np.errstate(all="ignore"):
        x = xi * ni
        return 0.5 * (np.arcsin(np.sqrt(x / (ni + 1))) + np.arcsin(np.sqrt((x + 1) / (ni + 1))))


def transf_pft(xi, ni=None):
    r"""Freeman-Tukey (double arcsine) transformation for proportions.

    Computes :math:`z = \frac{1}{2}\left[\arcsin\sqrt{\frac{x}{n+1}} +
    \arcsin\sqrt{\frac{x+1}{n+1}}\right]`, where :math:`x = \mathrm{xi} \cdot n`
    is the number of events and :math:`n` the sample size (R: ``transf.pft()``).

    Parameters
    ----------
    xi : array_like or float
        Values to be transformed (proportions).
    ni : array_like
        Sample sizes corresponding to ``xi`` (required).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_ipft
    transf_ipft_hm
    transf_arcsin
    transf_irft

    References
    ----------
    Freeman, M. F., & Tukey, J. W. (1950). Transformations related to the angular and the square root. *Annals of Mathematical Statistics*, 21(4), 607-611.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_pft(0.25, ni=40), 4)
    0.5305
    """
    ni = _need(ni, "ni")
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        for a in (xi * ni / (ni + 1), (xi * ni + 1) / (ni + 1)):   # R: asin(sqrt()) warns outside [0, 1]
            if np.any((a < 0) | (np.sqrt(a) > 1)):
                warnings.warn("NaNs produced", MetaforWarning, stacklevel=2)
    return _ret(_pft_core(xi, ni), xi)


def _ipft_core(xi, nn):
    with np.errstate(all="ignore"):
        s = np.sin(2 * xi)
        zi = 0.5 * (1 - np.sign(np.cos(2 * xi)) * np.sqrt(1 - (s + (s - 1 / s) / nn) ** 2))
        zi = np.where(np.isnan(zi), _NAN, zi)
        zi = np.where(xi > _pft_core(1.0, nn), 1.0, zi)
        zi = np.where(xi < _pft_core(0.0, nn), 0.0, zi)
    return zi


def transf_ipft(xi, ni=None):
    r"""Inverse of the Freeman-Tukey transformation for proportions.

    Back-transformation of Miller (1978), using a separate sample size for each
    value. Values outside the possible range of the transformed proportions
    (given ``ni``) return 0 or 1.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.
    ni : array_like
        Sample sizes corresponding to ``xi`` (required).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    Notes
    -----
    With :math:`s = \sin 2z`, the back-transformed proportion is :math:`\frac{1}{2}\left[1 - \mathrm{sgn}(\cos 2z)\sqrt{1 - \left(s + \frac{s - 1/s}{n}\right)^2}\right]`.

    See Also
    --------
    transf_pft
    transf_ipft_hm

    References
    ----------
    Miller, J. J. (1978). The inverse of the Freeman-Tukey double arcsine transformation. *American Statistician*, 32(4), 138.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_ipft(0.5, ni=40), 4)
    0.2232
    """
    ni = _need(ni, "ni")
    xi = np.asarray(xi, dtype=float)
    return _ret(_ipft_core(xi, ni), xi)


def transf_ipft_hm(xi, targs=None):
    """Inverse Freeman-Tukey transformation using the harmonic mean sample size.

    Like :func:`transf_ipft`, but all values are back-transformed with the
    harmonic mean of the sample sizes given in ``targs['ni']`` (missing values
    are ignored). This is useful for back-transforming a pooled estimate (R:
    ``transf.ipft.hm()``).

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.
    targs : dict
        Dictionary with element ``ni`` (required): the sample sizes. Their harmonic mean is used for every back-transformation.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_ipft
    transf_pft

    References
    ----------
    Miller, J. J. (1978). The inverse of the Freeman-Tukey double arcsine transformation. *American Statistician*, 32(4), 138.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_ipft_hm(0.5, targs={'ni': [20, 40, 80]}), 4)
    0.2221
    """
    if targs is None or (_is_list(targs) and _dollar(targs, "ni") is None):
        raise ValueError("Must specify the sample sizes via the 'targs' argument.")
    if not _is_list(targs):
        raise ValueError("object 'ni' not found")
    ni = np.atleast_1d(np.asarray(_dollar(targs, "ni"), dtype=float))
    with np.errstate(all="ignore"):
        inv = 1.0 / ni
        nhm = 1.0 / float(np.mean(inv[~np.isnan(inv)]))
    xi = np.asarray(xi, dtype=float)
    return _ret(_ipft_core(xi, nhm), xi)


def transf_isqrt(xi):
    """Inverse of the square root transformation.

    Squares the values; negative values give 0.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_irft
    transf_iirft

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> mf.transf_isqrt(3.0)
    9.0
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(over="ignore"):
        zi = xi * xi
    zi = np.where(xi < 0, 0.0, zi)
    return _ret(zi, xi)


def _irft_core(xi, ti):
    with np.errstate(all="ignore"):
        return 0.5 * (np.sqrt(xi) + np.sqrt(xi + 1 / ti))


def transf_irft(xi, ti=None):
    r"""Freeman-Tukey transformation for incidence rates.

    Computes :math:`z = \frac{1}{2}\left(\sqrt{x} + \sqrt{x + 1/t}\right)`,
    where :math:`x` is the incidence rate and :math:`t` the person-time at risk
    (R: ``transf.irft()``).

    Parameters
    ----------
    xi : array_like or float
        Values to be transformed (incidence rates).
    ti : array_like
        Person-times at risk corresponding to ``xi`` (required).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_iirft
    transf_pft

    References
    ----------
    Freeman, M. F., & Tukey, J. W. (1950). Transformations related to the angular and the square root. *Annals of Mathematical Statistics*, 21(4), 607-611.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_irft(0.05, ti=100), 4)
    0.2343
    """
    ti = _need(ti, "ti")
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        for a in (xi, xi + 1 / np.asarray(ti, dtype=float)):   # R: sqrt() warns for a negative value
            if np.any(a < 0):
                warnings.warn("NaNs produced", MetaforWarning, stacklevel=2)
    return _ret(_irft_core(xi, ti), xi)


def transf_iirft(xi, ti=None):
    """Inverse of the Freeman-Tukey transformation for incidence rates.

    Returns the incidence rate (not the number of events). Values below the
    lower limit of the transformation, ``transf_irft(0, ti)``, return 0.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.
    ti : array_like
        Person-times at risk corresponding to ``xi`` (required).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_irft

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_iirft(0.25, ti=100), 4)
    0.0576
    """
    ti = _need(ti, "ti")
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        zi = (1 / ti - 8 * xi ** 2 + 16 * ti * xi ** 4) / (16 * xi ** 2 * ti)
        zi = np.where(np.isnan(zi), _NAN, zi)
        zi = np.where(xi < _irft_core(0.0, ti), 0.0, zi)
        zi = np.where(zi <= DBL_EPSILON, 0.0, zi)
    return _ret(zi, xi)


# ---------------------------------------------------------------------------
# alpha (Cronbach): Hakstian-Whalen and Bonett
# ---------------------------------------------------------------------------

def transf_ahw(xi):
    r"""Hakstian-Whalen transformation of coefficient alpha.

    Computes :math:`1 - (1 - \alpha)^{1/3}`. This differs from Hakstian and
    Whalen (1976) only in that the result is an increasing function of alpha (R:
    ``transf.ahw()``).

    Parameters
    ----------
    xi : array_like or float
        Values to be transformed (alpha values).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_iahw
    transf_abt

    References
    ----------
    Hakstian, A. R., & Whalen, T. E. (1976). A k-sample significance test for independent alpha coefficients. *Psychometrika*, 41(2), 219-231.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_ahw(0.8), 4)
    0.4152
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        zi = 1 - np.power(1 - xi, 1 / 3)
        zi = np.where(np.isneginf(1 - xi), _NAN, zi)   # R: (-Inf)^(1/3) is NaN
    return _ret(zi, xi)


def transf_iahw(xi):
    """Inverse of the Hakstian-Whalen transformation.

    Computes :math:`1 - (1 - z)^3`. Values above 1 give 1 and values below 0
    give 0.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_ahw
    transf_iahw_int
    transf_iahw_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_iahw(0.4152), 4)
    0.8
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        zi = 1 - (1 - xi) ** 3
    zi = np.where(xi > 1, 1.0, zi)
    zi = np.where(xi < 0, 0.0, zi)
    return _ret(zi, xi)


def transf_iahw_int(xi, targs=None):
    """Integral back-transformation for the Hakstian-Whalen transformation.

    Averages the inverse Hakstian-Whalen transformation over a normal
    distribution with mean ``xi`` and variance ``tau2`` truncated to [0, 1].
    (The R help page lists this function twice; it is the integral version of
    ``transf_iahw``.)

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed (typically the model estimate or the
        confidence interval bounds on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required)
        and optionally ``lower`` and ``upper`` (the limits of integration; see
        Notes). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The integral transformation averages the back-transformation over a normal distribution with mean ``xi`` and variance ``targs['tau2']``; see :func:`transf_ztor_int` for the general method.

    For this function the default limits are ``max(0, xi - 10 * tau)`` and ``min(1, xi + 10 * tau)``; the normal density is rescaled to integrate to one over [0, 1].

    See Also
    --------
    transf_iahw
    transf_iahw_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_iahw_int(0.4, targs={'tau2': 0.01}), 4)
    array([0.766])
    """
    t = _chktargsint(targs)
    xv = _vec(xi)
    tau2 = t["tau2"]
    if tau2 < DBL_EPSILON:
        tau2 = 0.0
    tau = math.sqrt(tau2)
    lower = t["lower"] if "lower" in t else _rmax0(xv, tau)
    upper = t["upper"] if "upper" in t else _rmin(1.0, xv + 10 * tau)
    if tau2 == 0:
        return np.atleast_1d(transf_iahw(xv))

    def toint(z, x, s):
        with np.errstate(all="ignore"):
            return np.atleast_1d(transf_iahw(z)) * dnorm(z, x, s) / (pnorm((1 - x) / s) - pnorm(-x / s))

    return _mapply_integrate(xv, tau, lower, upper, toint)


def transf_iahw_mode(xi, targs=None):
    """Mode of a Hakstian-Whalen-transformed normal variable.

    Mode on the alpha scale when the Hakstian-Whalen transformed value is normal
    with mean ``xi`` and variance ``tau2``, truncated to [0, 1].

    Parameters
    ----------
    xi : array_like or float
        Values (means of the normal distribution on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required,
        and a scalar >= 0). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The mode is found numerically; see :func:`transf_ztor_mode` for the general description.

    See Also
    --------
    transf_iahw
    transf_iahw_int

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_iahw_mode(0.4, targs={'tau2': 0.01}), 4)
    array([0.82])
    """
    tau2 = _chktau2mode(targs)
    tau = math.sqrt(tau2)
    xv = _vec(xi)
    if tau2 == 0:
        return _mode_tile(np.atleast_1d(transf_iahw(xv)), len(xv))

    def one(mu):
        def f(x):
            with np.errstate(all="ignore"):
                return float(np.ravel(dnorm(1 - np.power(1 - x, 1 / 3), mu, tau))[0] /
                             (3 * np.power(1 - x, 2 / 3) * (pnorm((1 - mu) / tau) - pnorm(-mu / tau))))
        return optimize_max(f, 0.0, 1.0)

    return _mode_apply(xv, one)


def transf_abt(xi):
    r"""Bonett transformation of coefficient alpha.

    Computes :math:`-\log(1 - \alpha)`. This differs from Bonett (2002) only in
    that the result is an increasing function of alpha (R: ``transf.abt()``).
    Values above 1 give NaN with a warning.

    Parameters
    ----------
    xi : array_like or float
        Values to be transformed (alpha values).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_iabt
    transf_ahw

    References
    ----------
    Bonett, D. G. (2002). Sample size requirements for testing and estimating coefficient alpha. *Journal of Educational and Behavioral Statistics*, 27(4), 335-340.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_abt(0.8), 4)
    1.6094
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        zi = -np.log(1 - xi)
    _nanwarn(zi, xi)
    return _ret(zi, xi)


def transf_iabt(xi):
    r"""Inverse of the Bonett transformation.

    Computes :math:`1 - \exp(-z)`. Values below 0 give 0.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_abt
    transf_iabt_int
    transf_iabt_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_iabt(1.6094), 4)
    0.8
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        zi = 1 - np.exp(-xi)
    zi = np.where(np.isnan(zi), _NAN, zi)
    zi = np.where(xi < 0, 0.0, zi)
    return _ret(zi, xi)


def transf_iabt_int(xi, targs=None):
    """Integral back-transformation for the Bonett transformation.

    Averages the inverse Bonett transformation over a normal distribution with
    mean ``xi`` and variance ``tau2`` truncated to values above 0.

    Parameters
    ----------
    xi : array_like or float
        Values to be back-transformed (typically the model estimate or the
        confidence interval bounds on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required)
        and optionally ``lower`` and ``upper`` (the limits of integration; see
        Notes). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The integral transformation averages the back-transformation over a normal distribution with mean ``xi`` and variance ``targs['tau2']``; see :func:`transf_ztor_int` for the general method.

    For this function the default limits are ``max(0, xi - 10 * tau)`` and ``xi + 10 * tau``; the normal density is rescaled to integrate to one over positive values.

    See Also
    --------
    transf_iabt
    transf_iabt_mode

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_iabt_int(1.2, targs={'tau2': 0.1}), 4)
    array([0.6834])
    """
    t = _chktargsint(targs)
    xv = _vec(xi)
    tau2 = t["tau2"]
    if tau2 < DBL_EPSILON:
        tau2 = 0.0
    tau = math.sqrt(tau2)
    lower = t["lower"] if "lower" in t else _rmax0(xv, tau)
    upper = t["upper"] if "upper" in t else xv + 10 * tau
    if tau2 == 0:
        return np.atleast_1d(transf_iabt(xv))

    def toint(z, x, s):
        with np.errstate(all="ignore"):
            return np.atleast_1d(transf_iabt(z)) * dnorm(z, x, s) / pnorm(x / s)

    return _mapply_integrate(xv, tau, lower, upper, toint)


def transf_iabt_mode(xi, targs=None):
    """Mode of a Bonett-transformed normal variable.

    Mode on the alpha scale when the Bonett transformed value is normal with
    mean ``xi`` and variance ``tau2``, truncated to positive values.

    Parameters
    ----------
    xi : array_like or float
        Values (means of the normal distribution on the transformed scale).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required,
        and a scalar >= 0). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The mode is found numerically; see :func:`transf_ztor_mode` for the general description.

    See Also
    --------
    transf_iabt
    transf_iabt_int

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_iabt_mode(1.2, targs={'tau2': 0.1}), 4)
    array([0.7275])
    """
    tau2 = _chktau2mode(targs)
    tau = math.sqrt(tau2)
    xv = _vec(xi)
    if tau2 == 0:
        return _mode_tile(np.atleast_1d(transf_iabt(xv)), len(xv))

    def one(mu):
        def f(x):
            with np.errstate(all="ignore"):
                return float(np.ravel(dnorm(-np.log(1 - x), mu, tau))[0] / ((1 - x) * pnorm(mu / tau)))
        return optimize_max(f, 0.0, 1.0)

    return _mode_apply(xv, one)


# ---------------------------------------------------------------------------
# standardized mean difference <-> other effect sizes
# ---------------------------------------------------------------------------

def transf_dtou1(xi):
    r"""Standardized mean difference to Cohen's U1 (proportion of non-overlap).

    Cohen's U1 is :math:`(2\Phi(|d|/2) - 1) / \Phi(|d|/2)`. It is 0 when d = 0
    and approaches 1 as d grows. Assumes normally distributed data in the two
    groups with equal variances but possibly different means.

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtou2
    transf_dtou3
    transf_dtoovl

    References
    ----------
    Cohen, J. (1988). *Statistical power analysis for the behavioral sciences* (2nd ed.). Lawrence Erlbaum.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtou1(0.5), 4)
    0.3297
    """
    xi = np.asarray(xi, dtype=float)
    u2i = pnorm(np.abs(xi) / 2)
    return _ret((2 * u2i - 1) / u2i, xi)


def transf_dtou2(xi):
    r"""Standardized mean difference to Cohen's U2.

    Cohen's U2 is :math:`\Phi(d/2)`: the proportion in the first group that
    exceeds the same proportion in the second group. It is 0.5 when d = 0 and
    approaches 1 as d grows. Assumes normally distributed data in the two groups
    with equal variances but possibly different means.

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtou1
    transf_dtou3

    References
    ----------
    Cohen, J. (1988). *Statistical power analysis for the behavioral sciences* (2nd ed.). Lawrence Erlbaum.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtou2(0.5), 4)
    0.5987
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(pnorm(xi / 2), xi)


def transf_dtou3(xi):
    r"""Standardized mean difference to Cohen's U3.

    Cohen's U3 is :math:`\Phi(d)`: the proportion of individuals in the first
    group above the mean of the second group. It is 0.5 when d = 0 and
    approaches 1 as d grows. Assumes normally distributed data in the two groups
    with equal variances but possibly different means.

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtou1
    transf_dtou2

    References
    ----------
    Cohen, J. (1988). *Statistical power analysis for the behavioral sciences* (2nd ed.). Lawrence Erlbaum.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtou3(0.5), 4)
    0.6915
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(pnorm(xi), xi)


def transf_dtoovl(xi):
    r"""Standardized mean difference to the overlapping coefficient.

    Computes :math:`2\Phi(-|d|/2)` (Inman & Bradley, 1989). Assumes normally
    distributed data in the two groups with equal variances but possibly
    different means. Note that 1 - U1 is not the same as the overlapping
    coefficient (Grice & Barrett, 2014).

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtou1

    References
    ----------
    Inman, H. F., & Bradley Jr, E. L. (1989). The overlapping coefficient as a measure of agreement between probability distributions and point estimation of the overlap of two normal densities. *Communications in Statistics, Theory and Methods*, 18(10), 3851-3874.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtoovl(0.5), 4)
    0.8026
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(2 * pnorm(-np.abs(xi) / 2), xi)


def transf_dtocles(xi):
    r"""Standardized mean difference to the common language effect size.

    Computes :math:`\Phi(d/\sqrt{2})`, the probability that a randomly sampled
    individual from the first group has a higher value than one from the second
    group (also called the probability of superiority; McGraw & Wong, 1992). It
    is 0.5 when d = 0.

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_clestod
    transf_dtocles_int
    transf_dtocliffd

    References
    ----------
    McGraw, K. O., & Wong, S. P. (1992). A common language effect size statistic. *Psychological Bulletin*, 111(2), 361-365.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtocles(0.5), 4)
    0.6382
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(pnorm(xi / math.sqrt(2)), xi)


def transf_clestod(xi):
    r"""Common language effect size to standardized mean difference.

    Inverse of :func:`transf_dtocles`: computes
    :math:`\sqrt{2}\,\Phi^{-1}(\mathrm{xi})`. Values outside [0, 1] give NaN
    with a warning.

    Parameters
    ----------
    xi : array_like or float
        Common language effect sizes (probabilities in [0, 1]).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtocles

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_clestod(0.6382), 4)
    0.5001
    """
    xi = np.asarray(xi, dtype=float)
    if np.any(~np.isnan(xi) & ((xi < 0) | (xi > 1))):
        warnings.warn("NaNs produced", MetaforWarning, stacklevel=2)
    with np.errstate(all="ignore"):
        out = qnorm(xi) * math.sqrt(2)
    return _ret(out, xi)


def transf_dtocles_int(xi, targs=None):
    """Integral transformation of standardized mean differences to the common language effect size.

    Averages the common language effect size over a normal distribution of d
    with mean ``xi`` and variance ``tau2``.

    Parameters
    ----------
    xi : array_like or float
        Values to be transformed (for example, a random-effects estimate of d).
    targs : dict, optional
        Dictionary with element ``tau2`` (the between-study variance, required)
        and optionally ``lower`` and ``upper`` (the limits of integration; see
        Notes). A bare number is read as ``tau2``.

    Returns
    -------
    numpy.ndarray
        The back-transformed values (one per element of ``xi``).

    Notes
    -----
    The integral transformation averages the back-transformation over a normal distribution with mean ``xi`` and variance ``targs['tau2']``; see :func:`transf_ztor_int` for the general method.

    For this function the default limits are ``xi - 10 * tau`` and ``xi + 10 * tau``.

    See Also
    --------
    transf_dtocles

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> np.round(mf.transf_dtocles_int(0.5, targs={'tau2': 0.1}), 4)
    array([0.635])
    """
    t = _chktargsint(targs)
    xv = _vec(xi)
    tau2 = t["tau2"]
    if tau2 < DBL_EPSILON:
        tau2 = 0.0
    tau = math.sqrt(tau2)
    lower = t["lower"] if "lower" in t else xv - 10 * tau
    upper = t["upper"] if "upper" in t else xv + 10 * tau
    if tau2 == 0:
        return np.atleast_1d(transf_dtocles(xv))
    return _mapply_integrate(xv, tau, lower, upper,
                             lambda z, x, s: np.atleast_1d(transf_dtocles(z)) * dnorm(z, x, s))


def transf_dtocliffd(xi):
    r"""Standardized mean difference to Cliff's delta.

    Computes :math:`2\Phi(d/\sqrt{2}) - 1`, i.e. twice the common language
    effect size minus one.

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtocles

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtocliffd(0.5), 4)
    0.2763
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(2 * pnorm(xi / math.sqrt(2)) - 1, xi)


def transf_dtobesd(xi):
    r"""Standardized mean difference to the binomial effect size display.

    Gives the proportion of individuals in the first group scoring above the
    median of the combined scores, :math:`0.5 + r/2` with :math:`r =
    d/\sqrt{d^2+4}` (Rosenthal & Rubin, 1982). The proportion in the second
    group is one minus this value.

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtorpb

    References
    ----------
    Rosenthal, R., & Rubin, D. B. (1982). A simple, general purpose display of magnitude of experimental effect. *Journal of Educational Psychology*, 74(2), 166-169.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtobesd(0.5), 4)
    0.6213
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        rpbi = xi / np.sqrt(xi ** 2 + 4)
    return _ret(0.50 + rpbi / 2, xi)


def transf_dtomd(xi, targs=None):
    """Standardized mean difference to raw mean difference.

    Multiplies ``xi`` by the standard deviation given in ``targs``.

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).
    targs : dict or float
        Dictionary with element ``sd`` (required): the known standard deviation. A bare number is read as ``sd``.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtocles

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> mf.transf_dtomd(0.5, targs={'sd': 15})
    7.5
    >>> mf.transf_dtomd(0.5, targs=15)
    7.5
    """
    if targs is None or (_is_list(targs) and _dollar(targs, "sd") is None):
        raise ValueError("Must specify a standard deviation value via the 'targs' argument.")
    sd = _dollar(targs, "sd") if _is_list(targs) else targs
    if isinstance(sd, NamedVector):
        sd = sd.values
    sd = np.atleast_1d(np.asarray(sd, dtype=float))
    if len(sd) != 1:
        raise ValueError("Specify a single standard deviation value via the 'targs' argument.")
    xi = np.asarray(xi, dtype=float)
    with np.errstate(over="ignore"):
        return _ret(xi * float(sd[0]), xi)


def _hi(xi, n1i, n2i, msg_xi):
    if n1i is None or n2i is None:
        return 4.0, None, None
    n1i = np.atleast_1d(np.asarray(n1i, dtype=float))
    n2i = np.atleast_1d(np.asarray(n2i, dtype=float))
    if len(n1i) != len(n2i):
        raise ValueError("Length of 'n1i' does not match the length of 'n2i'.")
    if len(n1i) != np.size(xi):
        raise ValueError(msg_xi)
    mi = n1i + n2i - 2
    with np.errstate(all="ignore"):
        hi = mi / n1i + mi / n2i
    return hi, n1i, n2i


def transf_dtorpb(xi, n1i=None, n2i=None):
    r"""Standardized mean difference to point-biserial correlation.

    Without group sizes (equal sizes assumed) uses the approximation
    :math:`r_{pb} = d/\sqrt{d^2 + 4}`. With ``n1i`` and ``n2i`` uses the exact
    formula :math:`r_{pb} = d/\sqrt{d^2 + h}`, with :math:`h = m/n_1 + m/n_2`
    and :math:`m = n_1 + n_2 - 2` (Jacobs & Viechtbauer, 2017).

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).
    n1i : array_like, optional
        Sample sizes of the first group. If ``n1i`` or ``n2i`` is None, equal group sizes are assumed.
    n2i : array_like, optional
        Sample sizes of the second group.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_rpbtod
    transf_dtorbis
    transf_rtorpb

    References
    ----------
    Jacobs, P., & Viechtbauer, W. (2017). Estimation of the biserial correlation and its sampling variance for use in meta-analysis. *Research Synthesis Methods*, 8(2), 161-180.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtorpb(0.5), 4)
    0.2425
    >>> round(mf.transf_dtorpb(0.5, n1i=10, n2i=40), 4)
    0.2
    """
    hi, _, _ = _hi(xi, n1i, n2i, "Length of 'n1i' and 'n2i' does not match the length of 'xi'.")
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        out = xi / np.sqrt(xi ** 2 + hi)
    return _ret(out, xi)


def transf_dtorbis(xi, n1i=None, n2i=None):
    r"""Standardized mean difference to biserial correlation.

    Like :func:`transf_dtorpb`, but the point-biserial correlation is then
    converted to a biserial correlation, :math:`r_{bis} =
    \frac{\sqrt{p(1-p)}}{f(z_p)} r_{pb}`, with :math:`p = n_1/(n_1+n_2)` and
    :math:`f(z_p)` the standard normal density at the point :math:`z_p` where
    :math:`P(Z > z_p) = p` (Jacobs & Viechtbauer, 2017). With no group sizes, p
    = 0.5.

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).
    n1i : array_like, optional
        Sample sizes of the first group. If ``n1i`` or ``n2i`` is None, equal group sizes are assumed.
    n2i : array_like, optional
        Sample sizes of the second group.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_rtod
    transf_dtorpb
    transf_rpbtorbis

    References
    ----------
    Jacobs, P., & Viechtbauer, W. (2017). Estimation of the biserial correlation and its sampling variance for use in meta-analysis. *Research Synthesis Methods*, 8(2), 161-180.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtorbis(0.5), 4)
    0.304
    >>> round(mf.transf_dtorbis(0.5, n1i=10, n2i=40), 4)
    0.2858
    """
    hi, a, b = _hi(xi, n1i, n2i, "Lengths of 'n1i' and 'n2i' do not match the length of 'xi'.")
    if a is None:
        a = b = 1.0
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        rpbi = xi / np.sqrt(xi ** 2 + hi)
        pi = a / (a + b)
        out = np.sqrt(pi * (1 - pi)) / dnorm(qnorm(pi)) * rpbi
    return _ret(out, xi)


def _pi_arg(pi, xi):
    if pi is None:
        return 0.5
    pi = np.atleast_1d(np.asarray(pi, dtype=float))
    if len(pi) == 1:
        pi = np.repeat(pi, np.size(xi))
    if np.size(xi) != len(pi):
        raise ValueError("Length of 'xi' does not match the length of 'pi'.")
    return pi


def _check_pi(pi):
    p = np.atleast_1d(pi)
    p = p[~np.isnan(p)]
    if np.any((p < 0) | (p > 1)):
        raise ValueError("One or more 'pi' values are < 0 or > 1.")


def transf_rpbtorbis(xi, pi=None):
    r"""Point-biserial correlation to biserial correlation.

    Computes :math:`r_{bis} = \frac{\sqrt{p(1-p)}}{f(z_p)} r_{pb}` as described
    for :func:`transf_dtorbis`.

    Parameters
    ----------
    xi : array_like or float
        Point-biserial correlations.
    pi : array_like or float, optional
        Proportion of individuals in the first of the two groups created by the dichotomization (a single value or one per element of ``xi``). If None, 0.5 is used (dichotomization at the median).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_rtorpb
    transf_dtorbis

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_rpbtorbis(0.3), 4)
    0.376
    >>> round(mf.transf_rpbtorbis(0.3, pi=0.2), 4)
    0.4286
    """
    xi = np.asarray(xi, dtype=float)
    pi = _pi_arg(pi, xi)
    _check_pi(pi)
    with np.errstate(all="ignore"):
        out = np.sqrt(pi * (1 - pi)) / dnorm(qnorm(pi)) * xi
    return _ret(out, xi)


def transf_rtorpb(xi, pi=None):
    """Pearson correlation to point-biserial correlation.

    Gives the point-biserial correlation implied by a Pearson correlation when
    one of the two variables is dichotomized. This is the inverse of
    :func:`transf_rpbtorbis`.

    Parameters
    ----------
    xi : array_like or float
        Product-moment correlations (the biserial correlations).
    pi : array_like or float, optional
        Proportion of individuals in the first of the two groups created by the dichotomization (a single value or one per element of ``xi``). If None, 0.5 is used (dichotomization at the median).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_rpbtorbis
    transf_rtod

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_rtorpb(0.4), 4)
    0.3192
    >>> round(mf.transf_rtorpb(0.4, pi=0.2), 4)
    0.28
    """
    xi = np.asarray(xi, dtype=float)
    pi = _pi_arg(pi, xi)
    _check_pi(pi)
    with np.errstate(all="ignore"):
        out = xi * dnorm(qnorm(pi)) / np.sqrt(pi * (1 - pi))
    return _ret(out, xi)


def transf_rtod(xi, n1i=None, n2i=None):
    """Pearson correlation to standardized mean difference.

    Gives the standardized mean difference implied by a Pearson correlation when
    one of the two variables is dichotomized into groups of sizes ``n1i`` and
    ``n2i`` (equal sizes if not given). This is the inverse of
    :func:`transf_dtorbis`.

    Parameters
    ----------
    xi : array_like or float
        Product-moment correlations (the biserial correlations).
    n1i : array_like, optional
        Sample sizes of the first group. If either is None, equal group sizes are assumed.
    n2i : array_like, optional
        Sample sizes of the second group.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtorbis
    transf_rtorpb
    transf_rpbtod

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_rtod(0.4), 4)
    0.6735
    >>> round(mf.transf_rtod(0.4, n1i=10, n2i=40), 4)
    0.7143
    """
    hi, a, b = _hi(xi, n1i, n2i, "Lengths of 'n1i' and 'n2i' do not match the length of 'xi'.")
    if a is None:
        a = b = 1.0
    a_ = np.atleast_1d(a)
    b_ = np.atleast_1d(b)
    neg = np.concatenate([a_ < 0, b_ < 0])
    if np.any(neg[~np.isnan(np.concatenate([a_, b_]))]):
        raise ValueError("One or more values specified via the 'n1i' or 'n2i' arguments are negative.")
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        pi = a / (a + b)
        rpbi = xi * dnorm(qnorm(pi)) / np.sqrt(pi * (1 - pi))
        out = np.sqrt(hi) * rpbi / np.sqrt(1 - rpbi ** 2)
        if np.any(1 - rpbi ** 2 < 0):   # R: sqrt() warns for a negative value
            warnings.warn("NaNs produced", MetaforWarning, stacklevel=2)
    return _ret(out, xi)


def transf_rpbtod(xi, n1i=None, n2i=None):
    """Point-biserial correlation to standardized mean difference.

    Inverse of :func:`transf_dtorpb`.

    Parameters
    ----------
    xi : array_like or float
        Point-biserial correlations.
    n1i : array_like, optional
        Sample sizes of the first group. If either is None, equal group sizes are assumed.
    n2i : array_like, optional
        Sample sizes of the second group.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtorpb
    transf_rtod

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_rpbtod(0.3), 4)
    0.629
    >>> round(mf.transf_rpbtod(0.3, n1i=10, n2i=40), 4)
    0.7703
    """
    hi, _, _ = _hi(xi, n1i, n2i, "Lengths of 'n1i' and 'n2i' do not match the length of 'xi'.")
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        out = np.sqrt(hi) * xi / np.sqrt(1 - xi ** 2)
        if np.any(1 - xi ** 2 < 0):
            warnings.warn("NaNs produced", MetaforWarning, stacklevel=2)
    return _ret(out, xi)


def _pc_arg(pc, xi):
    if pc is None:
        raise ValueError('argument "pc" is missing, with no default')
    pc = np.atleast_1d(np.asarray(pc, dtype=float))
    if len(pc) == 1:
        pc = np.repeat(pc, np.size(xi))
    if np.size(xi) != len(pc):
        raise ValueError("Length of 'xi' does not match the length of 'pc'.")
    # R: if (any(pc < 0) || any(pc > 1)) -- `||` on an NA gives the base-R error
    na = np.isnan(pc)
    lo = bool(np.any(pc[~na] < 0))
    hi = bool(np.any(pc[~na] > 1))
    if not lo and not hi and np.any(na):
        raise ValueError("missing value where TRUE/FALSE needed")
    if lo or hi:
        raise ValueError("The control group risk 'pc' must be between 0 and 1.")
    return pc


def transf_lnortord(xi, pc=None):
    r"""Log odds ratio to risk difference.

    Assuming a control group risk ``pc``, computes :math:`\mathrm{RD} =
    \frac{pc\, e^{x}}{1 - pc + pc\, e^{x}} - pc`.

    Parameters
    ----------
    xi : array_like or float
        Log odds ratios.
    pc : array_like or float
        Control group risk, between 0 and 1 (a single value or one per element of ``xi``; required).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_lnortorr

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_lnortord(0.7, pc=0.2), 4)
    0.1349
    """
    xi = np.asarray(xi, dtype=float)
    pc = _pc_arg(pc, xi)
    with np.errstate(all="ignore"):
        out = np.exp(xi) * pc / (1 - pc + pc * np.exp(xi)) - pc
    return _ret(out, xi)


def transf_lnortorr(xi, pc=None):
    r"""Log odds ratio to risk ratio.

    Assuming a control group risk ``pc``, computes the risk ratio :math:`e^{x} /
    (pc\,(e^{x} - 1) + 1)`. Note that this gives the risk ratio, not the log
    risk ratio.

    Parameters
    ----------
    xi : array_like or float
        Log odds ratios.
    pc : array_like or float
        Control group risk, between 0 and 1 (a single value or one per element of ``xi``; required).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_lnortord

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_lnortorr(0.7, pc=0.2), 4)
    1.6743
    """
    xi = np.asarray(xi, dtype=float)
    pc = _pc_arg(pc, xi)
    with np.errstate(all="ignore"):
        out = np.exp(xi) / (pc * (np.exp(xi) - 1) + 1)
    return _ret(out, xi)


def transf_lnortod_norm(xi):
    """Log odds ratio to standardized mean difference (normal distributions).

    Computes ``xi / 1.65`` (Cox & Snell, 1989).

    Parameters
    ----------
    xi : array_like or float
        Log odds ratios.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtolnor_norm
    transf_lnortod_logis

    References
    ----------
    Cox, D. R., & Snell, E. J. (1989). *Analysis of binary data* (2nd ed.). Chapman & Hall.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_lnortod_norm(0.7), 4)
    0.4242
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(xi / 1.65, xi)


def transf_lnortod_logis(xi):
    """Log odds ratio to standardized mean difference (logistic distributions).

    Computes ``xi * sqrt(3) / pi`` (Chinn, 2000).

    Parameters
    ----------
    xi : array_like or float
        Log odds ratios.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_dtolnor_logis
    transf_lnortod_norm

    References
    ----------
    Chinn, S. (2000). A simple method for converting an odds ratio to effect size for use in meta-analysis. *Statistics in Medicine*, 19(22), 3127-3131.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_lnortod_logis(0.7), 4)
    0.3859
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(math.sqrt(3) / _PI * xi, xi)


def transf_dtolnor_norm(xi):
    """Standardized mean difference to log odds ratio (normal distributions).

    Computes ``xi * 1.65`` (Cox & Snell, 1989).

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_lnortod_norm
    transf_dtolnor_logis

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtolnor_norm(0.5), 4)
    0.825
    """
    xi = np.asarray(xi, dtype=float)
    return _ret(xi * 1.65, xi)


def transf_dtolnor_logis(xi):
    """Standardized mean difference to log odds ratio (logistic distributions).

    Computes ``xi * pi / sqrt(3)`` (Chinn, 2000).

    Parameters
    ----------
    xi : array_like or float
        Standardized mean differences (Cohen's d).

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_lnortod_logis
    transf_dtolnor_norm

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_dtolnor_logis(0.5), 4)
    0.9069
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(over="ignore"):
        return _ret(xi / math.sqrt(3) * _PI, xi)


def transf_lnortortet_pearson(xi):
    r"""Log odds ratio to tetrachoric correlation (Pearson's approximation).

    Computes :math:`\cos\left(\pi / (1 + \sqrt{\mathrm{OR}})\right)` with
    :math:`\mathrm{OR} = e^{x}` (Pearson, 1900).

    Parameters
    ----------
    xi : array_like or float
        Log odds ratios.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_lnortortet_digby

    References
    ----------
    Pearson, K. (1900). Mathematical contributions to the theory of evolution. VII. On the correlation of characters not quantitatively measurable. *Philosophical Transactions of the Royal Society A*, 195, 1-47.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_lnortortet_pearson(0.7), 4)
    0.2688
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        out = np.cos(_PI / (1 + np.sqrt(np.exp(xi))))
    return _ret(out, xi)


def transf_lnortortet_digby(xi):
    r"""Log odds ratio to tetrachoric correlation (Digby's approximation).

    Computes :math:`(\mathrm{OR}^{3/4} - 1)/(\mathrm{OR}^{3/4} + 1)` with
    :math:`\mathrm{OR} = e^{x}` (Digby, 1983).

    Parameters
    ----------
    xi : array_like or float
        Log odds ratios.

    Returns
    -------
    float or numpy.ndarray
        The transformed values (a float for scalar input, an array otherwise).

    See Also
    --------
    transf_lnortortet_pearson

    References
    ----------
    Digby, P. G. N. (1983). Approximating the tetrachoric correlation coefficient. *Biometrics*, 39(3), 753-757.

    Examples
    --------
    >>> import metafor as mf
    >>> import numpy as np
    >>> round(mf.transf_lnortortet_digby(0.7), 4)
    0.2566
    """
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        e = np.power(np.exp(xi), 0.75)
        out = (e - 1) / (e + 1)
    return _ret(out, xi)
