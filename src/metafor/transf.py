# SPDX-License-Identifier: GPL-2.0-or-later
#
# Port of the transformation functions from the R package 'metafor'
# (transf.r, metafor 5.3-4, commit 0031b3e): all 58 transf.* functions.
# Original R code Copyright (C) Wolfgang Viechtbauer; this Python port is
# distributed under the same licence (GPL-2.0-or-later).
"""transf_* functions (R: transf.logit, transf.ilogit, transf.rtoz, ..., transf.dtomd)."""

import math
import warnings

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
        warnings.warn("NaNs produced", stacklevel=3)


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
        try:
            out[i] = r_integrate(lambda z: float(toint(np.array([z]), xi[i], tau)[0]), float(lower[i]), float(upper[i]))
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
    """Fisher r-to-z; values outside [-1, 1] are truncated first (as in R)."""
    xi = np.array(xi, dtype=float)
    xi = np.where(xi > 1, 1.0, np.where(xi < -1, -1.0, xi))
    with np.errstate(all="ignore"):
        return _ret(np.arctanh(xi), xi)


def transf_ztor(xi):
    """Inverse Fisher transformation, tanh."""
    xi = np.asarray(xi, dtype=float)
    return _ret(np.tanh(xi), xi)


def transf_ztor_int(xi, targs=None):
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
    xi = np.array(xi, dtype=float)
    xi = np.where(xi > 1, 1.0, np.where(xi < 0, 0.0, xi))
    with np.errstate(all="ignore"):
        return _ret(np.arctanh(np.sqrt(xi)), xi)


def transf_ztor2(xi):
    xi = np.asarray(xi, dtype=float)
    return _ret(np.tanh(xi) ** 2, xi)


# ---------------------------------------------------------------------------
# exp
# ---------------------------------------------------------------------------

def transf_exp_int(xi, targs=None):
    t = _chktargsint(targs)
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        return _ret(np.exp(xi + t["tau2"] / 2), xi)


def transf_exp_mode(xi, targs=None):
    tau2 = _chktau2mode(targs)
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        return _ret(np.exp(xi - tau2), xi)


# ---------------------------------------------------------------------------
# logit
# ---------------------------------------------------------------------------

def transf_logit(xi):
    """R: qlogis(xi).  Maps [0,1] to (-Inf, Inf); outside gives NaN (with a warning)."""
    xi = np.asarray(xi, dtype=float)
    out = qlogis(xi)
    _nanwarn(out, xi)
    return _ret(out, xi)


def transf_ilogit(xi):
    """R: plogis(xi)."""
    xi = np.asarray(xi, dtype=float)
    return _ret(plogis(xi), xi)


def transf_ilogit_int(xi, targs=None):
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
        d = np.diff(ys)
        with np.errstate(all="ignore"):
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
    """Arcsine square root transformation, asin(sqrt(xi))."""
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        r = np.sqrt(xi)
        out = np.arcsin(r)
    _nanwarn(out, xi)
    return _ret(out, xi)


def transf_iarcsin(xi):
    """Inverse of transf_arcsin; below 0 gives 0, above pi/2 gives 1 (as in R)."""
    xi = np.asarray(xi, dtype=float)
    if np.any(np.isinf(xi)):
        warnings.warn("NaNs produced", stacklevel=2)
    with np.errstate(all="ignore"):
        zi = np.sin(xi) ** 2
    zi = np.where(xi < 0, 0.0, zi)
    zi = np.where(xi > _PI / 2, 1.0, zi)
    return _ret(zi, xi)


def transf_iarcsin_int(xi, targs=None):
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
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        out = qnorm(xi)
    _nanwarn(out, xi)
    return _ret(out, xi)


def transf_iprobit(xi):
    xi = np.asarray(xi, dtype=float)
    return _ret(pnorm(xi), xi)


def transf_iprobit_int(xi, targs=None):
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
    ni = _need(ni, "ni")
    xi = np.asarray(xi, dtype=float)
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
    ni = _need(ni, "ni")
    xi = np.asarray(xi, dtype=float)
    return _ret(_ipft_core(xi, ni), xi)


def transf_ipft_hm(xi, targs=None):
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
    xi = np.asarray(xi, dtype=float)
    zi = xi * xi
    zi = np.where(xi < 0, 0.0, zi)
    return _ret(zi, xi)


def _irft_core(xi, ti):
    with np.errstate(all="ignore"):
        return 0.5 * (np.sqrt(xi) + np.sqrt(xi + 1 / ti))


def transf_irft(xi, ti=None):
    ti = _need(ti, "ti")
    xi = np.asarray(xi, dtype=float)
    return _ret(_irft_core(xi, ti), xi)


def transf_iirft(xi, ti=None):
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
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        zi = 1 - np.power(1 - xi, 1 / 3)
    return _ret(zi, xi)


def transf_iahw(xi):
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        zi = 1 - (1 - xi) ** 3
    zi = np.where(xi > 1, 1.0, zi)
    zi = np.where(xi < 0, 0.0, zi)
    return _ret(zi, xi)


def transf_iahw_int(xi, targs=None):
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
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        zi = -np.log(1 - xi)
    _nanwarn(zi, xi)
    return _ret(zi, xi)


def transf_iabt(xi):
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        zi = 1 - np.exp(-xi)
    zi = np.where(np.isnan(zi), _NAN, zi)
    zi = np.where(xi < 0, 0.0, zi)
    return _ret(zi, xi)


def transf_iabt_int(xi, targs=None):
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
    xi = np.asarray(xi, dtype=float)
    u2i = pnorm(np.abs(xi) / 2)
    return _ret((2 * u2i - 1) / u2i, xi)


def transf_dtou2(xi):
    xi = np.asarray(xi, dtype=float)
    return _ret(pnorm(xi / 2), xi)


def transf_dtou3(xi):
    xi = np.asarray(xi, dtype=float)
    return _ret(pnorm(xi), xi)


def transf_dtoovl(xi):
    xi = np.asarray(xi, dtype=float)
    return _ret(2 * pnorm(-np.abs(xi) / 2), xi)


def transf_dtocles(xi):
    xi = np.asarray(xi, dtype=float)
    return _ret(pnorm(xi / math.sqrt(2)), xi)


def transf_clestod(xi):
    xi = np.asarray(xi, dtype=float)
    if np.any(~np.isnan(xi) & ((xi < 0) | (xi > 1))):
        warnings.warn("NaNs produced", stacklevel=2)
    with np.errstate(all="ignore"):
        out = qnorm(xi) * math.sqrt(2)
    return _ret(out, xi)


def transf_dtocles_int(xi, targs=None):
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
    xi = np.asarray(xi, dtype=float)
    return _ret(2 * pnorm(xi / math.sqrt(2)) - 1, xi)


def transf_dtobesd(xi):
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        rpbi = xi / np.sqrt(xi ** 2 + 4)
    return _ret(0.50 + rpbi / 2, xi)


def transf_dtomd(xi, targs=None):
    if targs is None or (_is_list(targs) and _dollar(targs, "sd") is None):
        raise ValueError("Must specify a standard deviation value via the 'targs' argument.")
    sd = _dollar(targs, "sd") if _is_list(targs) else targs
    if isinstance(sd, NamedVector):
        sd = sd.values
    sd = np.atleast_1d(np.asarray(sd, dtype=float))
    if len(sd) != 1:
        raise ValueError("Specify a single standard deviation value via the 'targs' argument.")
    xi = np.asarray(xi, dtype=float)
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
    hi, _, _ = _hi(xi, n1i, n2i, "Length of 'n1i' and 'n2i' does not match the length of 'xi'.")
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        out = xi / np.sqrt(xi ** 2 + hi)
    return _ret(out, xi)


def transf_dtorbis(xi, n1i=None, n2i=None):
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
    xi = np.asarray(xi, dtype=float)
    pi = _pi_arg(pi, xi)
    _check_pi(pi)
    with np.errstate(all="ignore"):
        out = np.sqrt(pi * (1 - pi)) / dnorm(qnorm(pi)) * xi
    return _ret(out, xi)


def transf_rtorpb(xi, pi=None):
    xi = np.asarray(xi, dtype=float)
    pi = _pi_arg(pi, xi)
    _check_pi(pi)
    with np.errstate(all="ignore"):
        out = xi * dnorm(qnorm(pi)) / np.sqrt(pi * (1 - pi))
    return _ret(out, xi)


def transf_rtod(xi, n1i=None, n2i=None):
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
    return _ret(out, xi)


def transf_rpbtod(xi, n1i=None, n2i=None):
    hi, _, _ = _hi(xi, n1i, n2i, "Lengths of 'n1i' and 'n2i' do not match the length of 'xi'.")
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        out = np.sqrt(hi) * xi / np.sqrt(1 - xi ** 2)
        if np.any(1 - xi ** 2 < 0):
            warnings.warn("NaNs produced", stacklevel=2)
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
    xi = np.asarray(xi, dtype=float)
    pc = _pc_arg(pc, xi)
    with np.errstate(all="ignore"):
        out = np.exp(xi) * pc / (1 - pc + pc * np.exp(xi)) - pc
    return _ret(out, xi)


def transf_lnortorr(xi, pc=None):
    xi = np.asarray(xi, dtype=float)
    pc = _pc_arg(pc, xi)
    with np.errstate(all="ignore"):
        out = np.exp(xi) / (pc * (np.exp(xi) - 1) + 1)
    return _ret(out, xi)


def transf_lnortod_norm(xi):
    xi = np.asarray(xi, dtype=float)
    return _ret(xi / 1.65, xi)


def transf_lnortod_logis(xi):
    xi = np.asarray(xi, dtype=float)
    return _ret(math.sqrt(3) / _PI * xi, xi)


def transf_dtolnor_norm(xi):
    xi = np.asarray(xi, dtype=float)
    return _ret(xi * 1.65, xi)


def transf_dtolnor_logis(xi):
    xi = np.asarray(xi, dtype=float)
    return _ret(xi / math.sqrt(3) * _PI, xi)


def transf_lnortortet_pearson(xi):
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        out = np.cos(_PI / (1 + np.sqrt(np.exp(xi))))
    return _ret(out, xi)


def transf_lnortortet_digby(xi):
    xi = np.asarray(xi, dtype=float)
    with np.errstate(all="ignore"):
        e = np.power(np.exp(xi), 0.75)
        out = (e - 1) / (e + 1)
    return _ret(out, xi)
