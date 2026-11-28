# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of trimfill.rma.uni(), regtest(), ranktest(), fsn(), tes(), hc.rma.uni(), hettest() and
# vif.rma() from the R package 'metafor' 5.3-4 (pinned commit 0031b3e).  Original R code Copyright (C)
# Wolfgang Viechtbauer.  Same licence (GPL-2.0-or-later).  See PROVENANCE-W4-bias.md.
"""W4 (diagnostics and bias): trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif.

Each function follows R's code line by line.  R errors become ``ValueError`` with R's message, R warnings
become ``warnings.warn`` with R's text.  Not ported: the ``subset`` argument, ``data=`` look-ups by name,
plotting/printing, ``vif(sim=...)`` (random permutations of the model matrix; R's ``sample()``).
"""

import copy
import math
import warnings

import numpy as np
from scipy import integrate as _sp_integrate
from scipy import special as _sp_special
from scipy import stats as _sp_stats

from ._optim import zeroin2
from .rma_uni import RmaLs, RmaUni, _level, _set_btt, rma_uni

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

class W4Result:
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
          "rma.mv": ["rma.mv", "rma"], "rma.uni": ["rma.uni", "rma"],
          "rma.uni.trimfill": ["rma.uni.trimfill", "rma.uni", "rma"]}.get(cls, [cls])
    robust = getattr(x, "robust", False) is True
    if robust:
        cl = ["robust.rma"] + cl
    if getattr(x, "selmodel", None) is not None or type(x).__name__ == "RmaUniSelmodel":
        cl = ["rma.uni.selmodel"] + cl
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
    if cls in ("rma.mh", "rma.peto", "rma.mv"):
        raise ValueError("no applicable method for '%s' applied to an object of class \"c('%s', 'rma')\"" % (fn, cls))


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
        warnings.warn("%d %s with NAs omitted%s" % (n, "studies" if n > 1 else "study", suffix))
    return yi, vi, ni, extra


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
        warnings.warn("_NOT_ converged in %d iterations" % maxiter)
    return root


def _fit(yi, vi, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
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
    """R: trimfill.rma.uni()."""
    _nomethod(x, "trimfill")
    _chkclass(x, must="rma.uni", notav=("robust.rma", "rma.ls", "rma.gen", "rma.uni.selmodel"))
    if x.yi is None or x.vi is None:
        raise ValueError("Information needed for trim-and-fill method is not available in the model object.")
    if not x.int_only:
        raise ValueError("Trim-and-fill method only applicable to models without moderators.")
    ests = ["L0", "R0", "Q0"]
    m = [e for e in ests if e == estimator] or [e for e in ests if e.startswith(estimator)]
    if len(m) != 1:
        raise ValueError("'arg' should be one of ‘L0’, ‘R0’, ‘Q0’")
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
        return _fit(y, v, **kw)

    if side is None:
        res = refit(yi, vi, wi, mods=np.sqrt(vi), skipr2=True)
        side = "right" if res.beta[1] < 0 else "left"
    else:
        sides = ["left", "right"]
        ms = [s for s in sides if s == side] or [s for s in sides if s.startswith(side)]
        if len(ms) != 1:
            raise ValueError("'arg' should be one of ‘left’, ‘right’")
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
    while abs(k0 - k0_sav) > 0:
        k0_sav = k0
        it += 1
        if it > maxiter:
            raise ValueError("Trim and fill algorithm did not converge.")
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
            with np.errstate(all="ignore"):
                se_k0 = 4 * float(np.sqrt(varSr)) / (2 * k - 1)
        if estimator == "Q0":
            Sr = float(np.sum(yi_c_r_s[yi_c_r_s > 0]))
            with np.errstate(all="ignore"):
                k0 = k - 1 / 2 - float(np.sqrt(2 * k ** 2 - 4 * Sr + 1 / 4))
                varSr = 1 / 24 * (k * (k + 1) * (2 * k + 1) + 10 * k0 ** 3 + 27 * k0 ** 2 + 17 * k0 - 18 * k * k0 ** 2 - 18 * k * k0 + 6 * k ** 2 * k0)
                se_k0 = 2 * float(np.sqrt(varSr)) / float(np.sqrt((k - 1 / 2) ** 2 - k0 * (2 * k - k0 - 1)))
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
        kw = dict(weights=wi_fill, method=x.method, weighted=x.weighted, digits=x.digits)
        kw.update(ddd)
        res = _fit(yi_fill, vi_fill, measure=x.measure, **kw)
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
    """lm(y ~ 0 + X, weights = w): coefficient table and df (full-rank X only)."""
    W = np.diag(w)
    XtWX = X.T @ W @ X
    inv = np.linalg.inv(XtWX)
    b = inv @ X.T @ W @ y
    r = y - X @ b
    df = len(y) - X.shape[1]
    s2 = float(np.sum(w * r ** 2) / df)
    se = np.sqrt(s2 * np.diag(inv))
    t = b / se
    p = 2 * _sp_stats.t.sf(np.abs(t), df)
    return b, se, t, p, df


def _lm_rank_deficient(X, y):
    q, r = np.linalg.qr(X)
    return bool(np.any(np.abs(np.diag(r)) < 1e-7 * np.max(np.abs(np.diag(r))) if X.shape[1] else False))


def regtest(x, vi=None, sei=None, ni=None, model="rma", predictor="sei", ret_fit=False, digits=None, **ddd):
    """R: regtest.rma() / regtest.default().  Extra keywords (R's ``...``): level, method, test."""
    models = ["lm", "rma"]
    mm = [s for s in models if s == model] or [s for s in models if s.startswith(model)]
    if len(mm) != 1:
        raise ValueError("'arg' should be one of ‘lm’, ‘rma’")
    model = mm[0]
    preds = ["sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv"]
    pm = [s for s in preds if s == predictor] or [s for s in preds if s.startswith(predictor)]
    if len(pm) != 1:
        raise ValueError("'arg' should be one of ‘sei’, ‘vi’, ‘ni’, ‘ninv’, ‘sqrtni’, ‘sqrtninv’")
    predictor = pm[0]
    if _is_rma(x):
        _chkclass(x, must="rma", notav=("robust.rma", "rma.glmm", "rma.mv", "rma.ls", "rma.gen", "rma.uni.selmodel"))
        if x.yi is None or x.vi is None:
            raise ValueError("Information needed to carry out the test is not available in the model object.")
        if vi is not None or sei is not None:
            warnings.warn("Arguments 'vi', 'sei', and 'subset' ignored when 'x' is a model object.")
        yi = np.array(x.yi, dtype=float)
        vi_ = np.array(x.vi, dtype=float)
        if ni is None:
            ni_ = None if getattr(x, "ni", None) is None else np.array(x.ni, dtype=float)
        else:
            ni_ = _vec(ni)
            if len(ni_) != x.k_all:
                raise ValueError("Length of the variable specified via 'ni' (%d) does not correspond to the size of the original dataset (%d)." % (len(ni_), x.k_all))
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
        yi, vi_, ni_, _ = _na_omit(yi, vi_, ni_, suffix=" from the test.")
        vi, ni = vi_, ni_
        p = 1
        k = len(yi)
        X = np.ones((k, 1))
        method = ddd.get("method", "REML")
        test = ddd.get("test", "z")
        weights, weighted, tau2, control = None, True, None, {}
    if predictor == "sei":
        X = np.column_stack([X, np.sqrt(vi)])
    if predictor == "vi":
        X = np.column_stack([X, vi])
    if predictor in ("ni", "ninv", "sqrtni", "sqrtninv"):
        if ni is None:
            raise ValueError("No sample size information available to use this predictor.")
        f = {"ni": lambda v: v, "ninv": lambda v: 1 / v, "sqrtni": np.sqrt, "sqrtninv": lambda v: 1 / np.sqrt(v)}[predictor]
        X = np.column_stack([X, f(ni)])
    if np.linalg.matrix_rank(X, tol=1e-7 * np.max(np.abs(X)) if X.size else None) < X.shape[1]:
        raise ValueError("Model matrix no longer of full rank after addition of predictor. Cannot fit model.")
    if model == "rma":
        if isinstance(x, RmaMh):  # R: tau2=ifelse(x$tau2.fix, ...) is logical(0) for rma.mh / rma.peto
            raise ValueError("Argument 'tau2' must be a scalar.")
        fit = _fit(yi, vi, weights=weights, mods=X, intercept=False, method=method, weighted=weighted, test=test,
                   level=level, tau2=tau2, control=control)
        zval = float(fit.zval[p])
        pval = float(fit.pval[p])
        ddf = fit.ddf
    else:
        b, se, t, pv, df = _lm_wls(X, yi, 1 / vi)
        fit = dict(coef=b, se=se, t=t, p=pv, df=df)
        zval, pval, ddf = float(t[p]), float(pv[p]), df
    est = ci_lb = ci_ub = None
    int_col = bool(np.all(np.abs(X[:, 0] - 1) < 1e-08))
    if predictor in ("sei", "vi", "ninv", "sqrtninv") and p == 1 and int_col:
        if model == "lm":
            est = float(fit["coef"][0])
            q = _sp_stats.t.isf(level / 2, df=ddf)
            ci_lb = est - q * float(fit["se"][0])
            ci_ub = est + q * float(fit["se"][0])
        else:
            est = float(fit.beta[0])
            ci_lb = float(fit.ci_lb[0])
            ci_ub = float(fit.ci_ub[0])
    return W4Result("regtest", model=model, predictor=predictor, zval=zval, pval=pval, dfs=ddf, ddf=ddf,
                    method=getattr(fit, "method", None) if model == "rma" else None, digits=digits,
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
        var_S = (v0 - vt - vu) / 18 + v1 / (2 * n * (n - 1)) + v2 / (9 * n * (n - 1) * (n - 2))
        z = S / math.sqrt(var_S)
        pval = 2 * min(_sp_stats.norm.cdf(z), _sp_stats.norm.sf(z))
    return r, pval


def ranktest(x, vi=None, sei=None, digits=None, **ddd):
    """R: ranktest.rma() / ranktest.default() (Begg and Mazumdar)."""
    exact = ddd.get("exact", True)
    if _is_rma(x):
        if x.yi is None or x.vi is None:
            raise ValueError("Information needed to carry out the test is not available in the model object.")
        if vi is not None or sei is not None:
            warnings.warn("Arguments 'vi', 'sei', and 'subset' ignored when 'x' is a model object.")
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
        yi, vi_, _, _ = _na_omit(yi, vi_)
    wi = 1 / vi_
    theta = _wmean(yi, wi)
    vb = 1 / float(np.sum(wi))
    vi_star = vi_ - vb
    with np.errstate(invalid="ignore"):
        yi_star = (yi - theta) / np.sqrt(vi_star)
    tau, pval = _kendall_test(yi_star, vi_, exact=exact)
    if math.isnan(pval):
        tau, pval = _kendall_test(yi_star, vi_, exact=False)
    return W4Result("ranktest", tau=tau, pval=pval, digits=digits)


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
        digits=None, **ddd):
    """R: fsn()."""
    pool = ddd.get("pool", "stouffer")
    if "pool" in ddd:
        pl = [s for s in ("stouffer", "fisher") if s.startswith(str(pool).lower())]
        if len(pl) != 1:
            raise ValueError("'arg' should be one of ‘stouffer’, ‘fisher’")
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
    if is_model:
        _chkclass(x, must="rma", notav=("robust.rma", "rma.glmm", "rma.mv", "rma.ls", "rma.gen", "rma.uni.selmodel"))
        if not x.int_only:
            raise ValueError("Method only applicable to models without moderators.")
        if type is not None and type != "General":
            warnings.warn("Setting type='General' when using fsn() on a model object.")
        type = "General"
        if getattr(x, "weights", None) is not None:
            raise ValueError("Cannot use function on models with custom weights.")
        if vi is not None or sei is not None:
            warnings.warn("Arguments 'vi', 'sei', and 'subset' ignored when 'x' is a model object.")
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
        yi, vi_, _, _ = _na_omit(yi, vi_, suffix=".")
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
        z_avg = abs(float(np.sum(zi)) / math.sqrt(k))
        pval = float(qn.sf(z_avg))
        fsnum = max(0, k * (z_avg / float(qn.isf(alpha))) ** 2 - k)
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
        pval = _binom_test_two(kpos, k, 0.5)
        if pval >= alpha:
            fsnum = 0.0
        else:
            pvalnew = pval
            fsnum = 0.0
            while pvalnew < alpha:
                fsnum += 2
                pvalnew = _binom_test_two(kpos + fsnum / 2, k + fsnum, 0.5)
        fsnum = _rnd_fsn(fsnum)
        target = float("nan")
    if type == "Orwin":
        wi = 1 / vi
        est = _wmean(yi, wi)
        if target is None:
            target = est / 2
        if target == 0:
            fsnum = float("inf")
        else:
            if np.sign(target) != np.sign(est):
                target = -1 * target
            fsnum = max(0, k * (est - target) / target)
        fsnum = _rnd_fsn(fsnum)
    if type == "Rosenberg":
        wi = 1 / vi
        est = _wmean(yi, wi)
        zval = est / math.sqrt(1 / float(np.sum(wi)))
        pval = 2 * float(qn.sf(abs(zval)))
        vt = 1 / float(np.mean(1 / vi))
        fsnum = max(0, ((float(np.sum(wi * yi)) / float(qn.isf(alpha / 2))) ** 2 - float(np.sum(wi))) * vt)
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
            tmp = _fit(yi, vi, method=method, tau2=tau2fix, test=test, weighted=weighted)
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
        else:
            est_fsn, tau2_fsn, pval_fsn = tmp2["est_fsn"], tmp2["tau2_fsn"], tmp2["pval_fsn"]
        if fsnum >= maxint:
            ub_sign = ">"
    return W4Result("fsn", type=type, fsnum=fsnum, est=est, tau2=tau2, meanes=est, pval=pval, alpha=alpha, target=target,
                    method=method if type == "General" else None, est_fsn=est_fsn, tau2_fsn=tau2_fsn, pval_fsn=pval_fsn,
                    ub_sign=ub_sign, digits=digits)


def _fsn_fisher_c(fsnum, pi, alpha):
    """R's .fsn.fisher() with a non-integer fsnum: rep(0.5, fsnum) truncates fsnum to an integer; df uses fsnum."""
    k = len(pi)
    n = int(fsnum)
    X2 = -2 * float(np.sum(np.log(np.concatenate([pi, np.full(n, 0.5)]))))
    return float(_sp_stats.chi2.sf(X2, df=2 * (k + fsnum))) - alpha


# ----------------------------------------------------------------------------------------------------------
# binom.test / prop.test (R's stats)
# ----------------------------------------------------------------------------------------------------------

def _binom_test_two(x, n, p):
    x = float(x)
    n = int(n)
    relErr = 1 + 1e-07
    d = _sp_stats.binom.pmf(x, n, p)
    m = n * p
    if x == m:
        return 1.0
    if x < m:
        i = np.arange(math.ceil(m), n + 1)
        y = int(np.sum(_sp_stats.binom.pmf(i, n, p) <= d * relErr))
        return float(min(1.0, _sp_stats.binom.cdf(x, n, p) + _sp_stats.binom.sf(n - y, n, p)))
    i = np.arange(0, math.floor(m) + 1)
    y = int(np.sum(_sp_stats.binom.pmf(i, n, p) <= d * relErr))
    return float(min(1.0, _sp_stats.binom.cdf(y - 1, n, p) + _sp_stats.binom.sf(x - 1, n, p)))


def _binom_test(x, n, p, alternative):
    if alternative == "less":
        return float(_sp_stats.binom.cdf(x, n, p))
    if alternative == "greater":
        return float(_sp_stats.binom.sf(x - 1, n, p))
    return _binom_test_two(x, n, p)


def _prop_test(x, n, p, alternative, correct):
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
        tes_alternative="greater", progbar=True, tes_alpha=0.10, digits=None, **ddd):
    """R: tes() (Ioannidis and Trikalinos test of excess significance)."""
    def match(v, choices):
        m = [c for c in choices if c == v] or [c for c in choices if c.startswith(v)]
        if len(m) != 1:
            raise ValueError("'arg' should be one of " + ", ".join("‘%s’" % c for c in choices))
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
                   digits=digits, **ddd)
    yi, vi_ = _raw_inputs(x, vi, sei)
    if vi_ is None:
        raise ValueError("Must specify the 'vi' or 'sei' argument.")
    if len(yi) != len(vi_):
        raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")
    if np.ndim(alpha) != 0:
        raise ValueError("Argument 'alpha' must specify a single value.")
    if np.ndim(tes_alpha) != 0:
        raise ValueError("Argument 'tes.alpha' must specify a single value.")
    if alpha <= 0 or alpha >= 1:
        raise ValueError("Value of 'alpha' needs to be > 0 and < 1.")
    if tes_alpha <= 0 or tes_alpha >= 1:
        raise ValueError("Value of 'tes.alpha' needs to be > 0 and < 1.")
    if alternative == "two.sided":
        crit = float(_sp_stats.norm.isf(alpha / 2))
    elif alternative == "greater":
        crit = float(_sp_stats.norm.isf(alpha))
    else:
        crit = float(_sp_stats.norm.ppf(alpha))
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
    has = np.isnan(yi) | np.isnan(vi_) | np.isnan(theta_v)
    if has.any():
        n = int(has.sum())
        yi, vi_, theta_v = yi[~has], vi_[~has], theta_v[~has]
        warnings.warn("%d %s with NAs omitted from the test." % (n, "studies" if n > 1 else "study"))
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
        pw = _tes_pow(theta_v, H0, sei_, crit, alternative)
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
            if d0 >= 0:
                theta_lim = float("nan")
            elif theta_1 >= H0:
                theta_lim = solve(H0, theta_1, "upX")
            else:
                theta_lim = solve(theta_1, H0, "downX")
        if tes_alternative == "less":
            d0 = lim(H0)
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
    return W4Result("tes", k=k, O=O, E=E, OEratio=O / E, test=test, X2=X2, pval=pval, power=pw, sig=sig, theta=theta_out,
                    theta_lim=theta_lim, tes_alternative=tes_alternative, tes_alpha=tes_alpha, digits=digits)


# ----------------------------------------------------------------------------------------------------------
# hc (Henmi and Copas)
# ----------------------------------------------------------------------------------------------------------

def hc(object, digits=None, transf=False, targs=None, control=None, **ddd):
    """R: hc.rma.uni()."""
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
    level = x.level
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
    return W4Result("hc.rma.uni", beta=beta, se=se, ci_lb=ci_lb, ci_ub=ci_ub, beta_rma=beta_rma, se_rma=se_rma,
                    ci_lb_rma=ci_lb_rma, ci_ub_rma=ci_ub_rma, method="DL", method_rma=x.method, tau2=tau2,
                    tau2_rma=float(np.ravel(x.tau2)[0]), digits=digits)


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
        tau2 = max(0.0, (Q - (k - 1)) / (sumwi - float(np.sum(wi ** 2)) / sumwi))
    if method in ("ML", "REML", "EB"):
        tau2 = max(0.01, tau2)
        diff, conv, it = 1.0, 1, 1
        while diff > threshold:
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
            tau2 = max(0.0, tau2)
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


def _het_wald(yi, vi, method, tau2i):
    k = len(yi)
    vari = tau2i + vi
    if method == "ML":
        V = np.diag(2 * vari ** 2)
    else:
        I = _het_info_REML(vari)
        try:
            V = np.linalg.inv(I)
        except np.linalg.LinAlgError:
            return dict(statistic=float("nan"), df=k - 1, pval=float("nan"), se_tau2i=np.full(k, np.nan))
    se_tau2i = np.sqrt(np.diag(V))
    X = np.column_stack([np.ones(k - 1), -np.eye(k - 1)]) if k > 1 else None
    X = np.hstack([np.ones((k - 1, 1)), -np.eye(k - 1)])
    d = X @ tau2i
    Vd = X @ V @ X.T
    try:
        W = np.linalg.inv(Vd)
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
            invI = np.linalg.inv(I)
        except np.linalg.LinAlgError:
            return dict(statistic=float("nan"), df=k - 1, pval=float("nan"))
        x2 = float(Ui @ invI @ Ui)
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


def hettest(x, vi=None, sei=None, method="REML", test="score", boot=True, progbar=True, digits=None, control=None, **ddd):
    """R: hettest() (heteroscedasticity of the random effects; tests: lrt, wald, score, ksn, ksx2, adn, adx2)."""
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
        if vi is not None or sei is not None:
            warnings.warn("Arguments 'vi', 'sei', and 'subset' ignored when 'x' is a model object.")
        if ddd.get("_method_given"):
            warnings.warn("Argument 'method' ignored when 'x' is a model object.")
        yi = np.array(x.yi, dtype=float)
        vi_ = np.array(x.vi, dtype=float)
        if x.method in ("ML", "REML"):
            kw = dict(ddd)
            kw["model"] = x
            return hettest(yi, vi=vi_, method=x.method, test=test, boot=boot, progbar=progbar, digits=digits, control=control, **kw)
        warnings.warn("Model was not fitted with ML or REML estimation, but the test will be based on %s estimation." % method)
        return hettest(yi, vi=vi_, method=method, test=test, boot=boot, progbar=progbar, digits=digits, control=control,
                       **{kk: vv for kk, vv in ddd.items() if kk != "model"})
    yi, vi_ = _raw_inputs(x, vi, sei)
    if vi_ is None:
        raise ValueError("Must specify the 'vi' or 'sei' argument.")
    if len(yi) != len(vi_):
        raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")
    mom = ddd.get("mom", False)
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
    res = W4Result("hettest", statistic=statistic, df=df, pval=pval, method=method, test=tests, boot=bootv, iter=iter_,
                   digits=digits, tau2i=tau2i)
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
    return V / np.outer(d, d)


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
                raise NotImplementedError("vif(reestimate=TRUE) is not ported for rma.mv objects (rma_mv refit adapter).")
        except NotImplementedError:
            raise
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


def vif(x, btt=None, att=None, table=False, reestimate=False, sim=False, progbar=True, seed=None, digits=None, **ddd):
    """R: vif.rma().  The simulation option (``sim``, random permutations of the model matrix) is not ported."""
    if not _is_rma(x):
        raise ValueError("Argument 'x' must be an object of class \"rma\".")
    is_ls = isinstance(x, RmaLs)
    vif_loc = not x.int_only
    vif_scale = bool(is_ls and not getattr(x, "Z_int_only", False))
    if not vif_loc and not vif_scale:
        raise ValueError("VIFs not applicable to intercept-only models.")
    fixed = bool(ddd.get("fixed", False))
    intercept = bool(ddd.get("intercept", False))
    if isinstance(sim, bool):
        sim_n = 1000 if sim else 0
    else:
        sim_n = int(round(sim))
        if sim_n <= 1:
            raise ValueError("Argument 'sim' must be >= 2.")
    if sim_n >= 2:
        raise NotImplementedError("vif(sim=...) is not ported (random permutations; R's sample()).")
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
        return items

    out = {}
    res_loc = None
    if vif_loc:
        names = list(getattr(x, "X_names", None) or getattr(x, "xnames", None) or getattr(x, "beta_names", None) or ["X%d" % (i + 1) for i in range(x.p)])
        items = block(btt, bttmiss, x.p, x.int_incl, names, x.intercept, np.array(x.vb, dtype=float), "beta")
        res_loc = W4Result("vif.rma", vif=items, vifs=np.array([i["vif"] for i in items]),
                           names=[i["coefname"] for i in items] if bttmiss else [i["coefs"] for i in items],
                           bttspec=not bttmiss, digits=digits)
        if table and bttmiss:
            res_loc.table = dict(estimate=np.array(x.beta, dtype=float), se=np.array(x.se, dtype=float))
            res_loc.test = x.test
        res = res_loc
    if vif_scale:
        names = list(getattr(x, "Z_names", None) or ["Z%d" % (i + 1) for i in range(x.q)])
        items = block(att, attmiss, x.q, x.Z_int_incl, names, x.Z_intercept, np.array(x.va, dtype=float), "alpha")
        res_s = W4Result("vif.rma", vif=items, vifs=np.array([i["vif"] for i in items]),
                         names=[i["coefname"] for i in items] if attmiss else [i["coefs"] for i in items],
                         attspec=not attmiss, digits=digits)
        if table and attmiss:
            res_s.table = dict(estimate=np.array(x.alpha, dtype=float), se=np.array(x.se_alpha, dtype=float))
            res_s.test = x.test
        res = W4Result("vif.rma", beta=res_loc, alpha=res_s) if vif_loc else res_s
    return res


def as_data_frame_vif(x):
    """R: as.data.frame.vif.rma(): dict of columns (spec dropped when all specifications are numeric)."""
    if hasattr(x, "alpha") and x.alpha is not None:
        return dict(beta=as_data_frame_vif(x.beta), alpha=as_data_frame_vif(x.alpha))
    tab = dict(spec=[v["spec"] for v in x.vif], coefs=[v["coefs"] for v in x.vif], m=[v["m"] for v in x.vif],
               vif=[v["vif"] for v in x.vif], sif=[v["sif"] for v in x.vif])
    if all(s[:1] in list("123456789") for s in tab["spec"]):
        del tab["spec"]
    tab["rownames"] = None if getattr(x, "bttspec", False) or getattr(x, "attspec", False) else list(x.names)
    return tab
