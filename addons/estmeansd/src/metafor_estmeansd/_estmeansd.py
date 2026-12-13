# SPDX-License-Identifier: GPL-3.0-or-later
#
# Translation of qe.mean.sd(), qe.fit(), set.qe.fit.control(), get.mean.sd(), bc.mean.sd(), mln.mean.sd(),
# get.scenario(), check_errors(), find.lambda(), get.location.scale.shape(), round_lambda(), smooth.bc.transform(),
# inv.smooth.bc.transform() and sign_pow() from the R package estmeansd, version 1.0.1, by Sean McGrath and
# co-authors.  estmeansd is licensed under GPL (>= 3), so this module carries GPL-3.0-or-later.  It is shipped as the
# separate optional add-on metafor-estmeansd, not inside the metafor package (which is GPL-2.0-only).  See NOTICE.
"""estmeansd (R package) estimators used by conv_fivenum(method = "qe", "bc", "mln").

* ``qe_mean_sd``: quantile estimation (McGrath et al., 2020): fits normal, log-normal, gamma, Weibull and beta
  distributions to the summary values by least squares on the quantiles (optim L-BFGS-B, translated in
  :mod:`metafor._lbfgsb`) and takes the mean and SD of the best fit.  Deterministic.
* ``bc_mean_sd``: Box-Cox method (McGrath et al., 2020).  Monte Carlo: draws ``n + 1000`` normal values with R's
  ``rnorm`` (Mersenne-Twister, Inversion; :mod:`metafor.r_rng`), so the result depends on the RNG state, as in R.
* ``mln_mean_sd``: method for unknown non-normal distributions (Cai et al., 2021).  Monte Carlo with 10000 draws.

R's ``optimize`` (Brent), ``optim`` Nelder-Mead and ``nlminb`` are the translations already in this package.
R's ``qgamma`` is the translation in :mod:`metafor._nmath_gamma` (bit for bit with R 4.6.0 on arm64 macOS; until
13 Dec 2026 scipy's ``gammaincinv`` stood in, which differs in the last digits and moved the gamma fit by up to
4e-4).  The qe fits call optim L-BFGS-B with the BLAS given by ``LBFGSB_BLAS``: R's dot products in lbfgsb.c go
through whatever BLAS R is linked to, and the path of the fit depends on their last bit.  The default is Apple's
vecLib where it can be called (macOS), as in the R these results are compared with, else the reference BLAS;
set ``LBFGSB_BLAS = "reference"`` to follow an R that uses its own libRblas.
Known stand-ins (see COMPATIBILITY.md): R's ``qbeta`` is replaced by scipy's ``betaincinv`` (about 1e-15
relative), R's ``qbeta`` accuracy warnings (which make estmeansd drop the beta fit) are not reproduced, and
``nlminb(lower = 0.001)`` for the Weibull start value uses the unbounded nlminb translation (the bounded DRMNFB is
not translated).
"""

import math
import warnings

import numpy as np

from metafor import r_rng
from metafor._fma import fma as _fma
from metafor._lbfgsb import optim_lbfgsb, veclib_available
from metafor._metablue import luo_mean, wan_std
from metafor._nmath_gamma import qgamma as _r_qgamma
from metafor._rhelp import brent_fmin
from metafor._rtet_pnorm import pnorm as _pnorm1
from metafor._rtet_pnorm import qnorm as _qnorm1

DBL_MAX = 1.7976931348623157e308
DBL_EPSILON = 2.220446049250313e-16
_M_LN_SQRT_2PI = 0.918938533204672741780329736406
_BIG = 134217728.0

LBFGSB_BLAS = "veclib" if veclib_available() else "reference"   # see the module docstring


class EstmeansdError(Exception):
    """An error raised by the translated estmeansd code (R: stop(...)); conv_fivenum turns it into NA."""


# -- R arithmetic helpers ----------------------------------------------------------------------------------

def _rpow(x, y):
    """R: x ^ y (R_pow)."""
    if x == 1.0 or y == 0.0:
        return 1.0
    if x == 0.0:
        if y > 0.0:
            return 0.0
        elif y < 0.0:
            return math.inf
        return y
    if math.isfinite(x) and math.isfinite(y):
        if y == 2.0:
            return x * x
        try:
            return math.pow(x, y)
        except ValueError:
            return math.nan
        except OverflowError:
            return math.inf
    if math.isnan(x) or math.isnan(y):
        return x + y
    if not math.isfinite(x):
        if x > 0:
            return 0.0 if y < 0.0 else math.inf
        if math.isfinite(y) and y == math.floor(y):
            if y < 0.0:
                return 0.0
            return x if (y % 2.0) else -x
    if not math.isfinite(y):
        if x >= 0:
            if y > 0:
                return math.inf if x >= 1 else 0.0
            return 0.0 if x >= 1 else math.inf
    return math.nan


def _sign(a):
    return math.copysign(1.0, a) if a != 0 else (0.0 if a == a else math.nan)


def _sign_pow(a, b):
    return _sign(a) * _rpow(abs(a), b)


def _rlog(x):
    if x != x:
        return x
    if x < 0:
        return math.nan
    if x == 0:
        return -math.inf
    if math.isinf(x):
        return x
    return math.log(x)


def _rsqrt(x):
    if x != x or x < 0:
        return math.nan
    return math.sqrt(x)


def _rexp(x):
    try:
        return math.exp(x)
    except OverflowError:
        return math.inf


def _rmean(x):
    """R: mean(x) for a double vector (sum, divide, one correction pass; long double = double on arm64)."""
    n = len(x)
    s = 0.0
    for v in x:
        s += v
    s /= n
    if math.isfinite(s):
        t = 0.0
        for v in x:
            t += v - s
        s += t / n
    return s


def _rsd(x):
    """R: sd(x) (cov.c: two-pass mean, then sum of squared deviations / (n - 1))."""
    n = len(x)
    if n < 2:
        return math.nan
    s = 0.0
    for v in x:
        s += v
    tmp = s / n
    if math.isfinite(tmp):
        s = 0.0
        for v in x:
            s += v - tmp
        tmp = tmp + s / n
    xm = tmp
    s = 0.0
    # arm64 R's stats.so (PYFIX20): the first 8 * floor(n / 8) terms are squared with a plain multiply and added in
    # order (vectorised loop); only the remaining n mod 8 terms use a fused multiply-add (see rma_glmm._r_sd)
    nv = (n // 8) * 8
    for v in x[:nv]:
        d = v - xm
        s += d * d
    for v in x[nv:]:
        d = v - xm
        s = _fma(d, d, s)
    return math.sqrt(s / (n - 1))


def _norm_rand():
    u = r_rng.unif_rand()
    u = int(_BIG * u) + r_rng.unif_rand()
    return _qnorm1(u / _BIG)


def _rnorm(n, mu, sigma):
    """R: rnorm(n, mu, sigma) with scalar mu and sigma (Inversion on the Mersenne-Twister stream)."""
    n = int(n)
    if math.isnan(mu) or not math.isfinite(sigma) or sigma < 0.0:
        return [math.nan] * n
    if sigma == 0.0 or not math.isfinite(mu):
        return [mu] * n
    return [_fma(sigma, _norm_rand(), mu) for _ in range(n)]


def _pnorm(x, mu, sigma, lower=True, log_p=False):
    if math.isnan(x) or math.isnan(mu) or math.isnan(sigma):
        return math.nan
    if sigma < 0:
        return math.nan
    z = (x - mu) / sigma
    if not math.isfinite(z):
        if math.isnan(z):
            return math.nan
    p = _pnorm1(z) if lower else _pnorm1(-z)
    if log_p:
        return _rlog(p)
    return p


def _dnorm_log(x, mu, sigma):
    if math.isnan(x) or math.isnan(mu) or math.isnan(sigma):
        return math.nan
    if sigma < 0:
        return math.nan
    if sigma == 0:
        return math.inf if x == mu else -math.inf
    z = (x - mu) / sigma
    if not math.isfinite(z) and mu == x:
        return math.nan
    if not math.isfinite(z):
        return -math.inf
    return -(_fma(0.5 * z, z, _M_LN_SQRT_2PI) + _rlog(sigma))


def _optimize_min(f, lower, upper, tol=DBL_EPSILON ** 0.25):
    """R: optimize(f, c(lower, upper), tol)$minimum (non-finite values -> DBL_MAX, as R's fcn1)."""

    def g(x):
        v = float(f(x))
        if not math.isfinite(v):
            return DBL_MAX
        return v

    return brent_fmin(g, lower, upper, tol)


def _optimize_max(f, lower, upper, tol):
    def g(x):
        v = -float(f(x))
        if not math.isfinite(v):
            return DBL_MAX
        return v

    return brent_fmin(g, lower, upper, tol)


# -- estmeansd helpers -------------------------------------------------------------------------------------

def _is_na(v):
    return v is None or (isinstance(v, float) and math.isnan(v))


def get_scenario(mn, q1, md, q3, mx):
    if not any(_is_na(v) for v in (mn, q1, md, q3, mx)):
        return "S3"
    if not any(_is_na(v) for v in (q1, md, q3)):
        return "S2"
    if not any(_is_na(v) for v in (mn, md, mx)):
        return "S1"
    raise EstmeansdError("Summary measures not in appropriate form. See documentation for\n       appropriate forms.")


def _quants(mn, q1, md, q3, mx, scenario):
    if scenario == "S1":
        return [mn, md, mx]
    if scenario == "S2":
        return [q1, md, q3]
    return [mn, q1, md, q3, mx]


def check_errors(mn, q1, md, q3, mx, n, scenario):
    if n is None or (isinstance(n, float) and math.isnan(n)) or n < 3 or n > 1e6:
        raise EstmeansdError("Value of n must be between 3 and 1,000,000")
    q = _quants(mn, q1, md, q3, mx, scenario)
    if any(q[i] > q[i + 1] for i in range(len(q) - 1)):
        raise EstmeansdError("The quantiles are not in increasing order.")
    if len(set(q)) < len(q):
        warnings.warn("Some of the quantiles are equal to each other. This can result in unexpected behaviour of "
                      "the method.", stacklevel=3)


def round_lambda(lam, min_lambda=0.0):
    if abs(lam) < 1e-08:
        return 0.0
    return max(min_lambda, lam)


def smooth_bc_transform(vals, lam):
    if abs(lam) < 1e-08:
        return [_rlog(v) for v in vals]
    return [(_sign_pow(v, lam) - 1) / lam for v in vals]


def inv_smooth_bc_transform(vals, lam):
    if abs(lam) < 1e-08:
        return [_rexp(v) for v in vals]
    return [_sign_pow(v * lam + 1, 1 / lam) for v in vals]


def _dv(a, b):
    """IEEE division as in R (x/0 = +-Inf, 0/0 = NaN)."""
    with np.errstate(all="ignore"):
        return float(np.float64(a) / np.float64(b))


def find_lambda(mn, q1, md, q3, mx, n, quants, scenario):
    L = _rlog
    if scenario == "S1":
        rd = (_dv(L(mx) - L(md), L(md) - L(mn)) - 1) ** 2
    elif scenario == "S2":
        rd = (_dv(L(q3) - L(md), L(md) - L(q1)) - 1) ** 2
    else:
        rd = (_dv(L(q3) - L(md), L(md) - L(q1)) - 1) ** 2 + (_dv(L(mx) - L(md), L(md) - L(mn)) - 1) ** 2
    if rd != rd:
        raise EstmeansdError("missing value where TRUE/FALSE needed")   # R: if (abs(NaN) < 1e-08)
    if abs(rd) < 1e-08:
        return 0.0

    def err(lam):
        t = smooth_bc_transform(quants, lam)
        if scenario in ("S1", "S2"):
            return (_dv(t[2] - t[1], t[1] - t[0]) - 1) ** 2
        return (_dv(t[3] - t[2], t[2] - t[1]) - 1) ** 2 + (_dv(t[4] - t[2], t[2] - t[0]) - 1) ** 2

    return _optimize_min(err, -2.0, 3.0)


def get_location_scale_shape(mn, q1, md, q3, mx, n, scenario):
    quants = _quants(mn, q1, md, q3, mx, scenario)
    lam = round_lambda(find_lambda(mn, q1, md, q3, mx, n, quants, scenario))
    t = smooth_bc_transform(quants, lam)
    return luo_mean(t, n, scenario), wan_std(t, n, scenario), float(lam)


# -- bc.mean.sd ---------------------------------------------------------------------------------------------

def bc_mean_sd(mn=math.nan, q1=math.nan, md=math.nan, q3=math.nan, mx=math.nan, n=math.nan):
    """R: estmeansd::bc.mean.sd(...) with preserve.tail = FALSE, avoid.mc = FALSE (as conv.fivenum calls it).

    Returns dict(est_mean, est_sd, location, scale, shape)."""
    scenario = get_scenario(mn, q1, md, q3, mx)
    check_errors(mn, q1, md, q3, mx, n, scenario)
    location, scale, shape = get_location_scale_shape(mn, q1, md, q3, mx, n, scenario)
    rv = _rnorm(n + 1000, location, scale)
    if shape >= 1e-08:
        lo, hi = -1 / shape, 2 * location + 1 / shape
        rv = [v for v in rv if v >= lo and v <= hi]
    elif shape <= -1e-08:
        lo, hi = -1 / shape, 2 * location + 1 / shape
        rv = [v for v in rv if v <= lo and v >= hi]
    bc = inv_smooth_bc_transform(rv, shape)
    return dict(est_mean=_rmean(bc) if bc else math.nan, est_sd=_rsd(bc), location=location, scale=scale,
                shape=shape)


# -- mln.mean.sd --------------------------------------------------------------------------------------------

def _boxcox(lam, x):
    if lam == 0:
        return _rlog(x)
    return (_rpow(x, lam) - 1) / lam


def _rlog_safe(x):
    return _rlog(x) if x == x else x


def _mln_logL(vals, mu, sigma, n, h, j, k, scenario):
    dn = sum(_dnorm_log(v, mu, sigma) for v in vals)
    P = lambda v: _pnorm(v, mu, sigma)  # noqa: E731
    if scenario == "S1":
        a, m, b = vals
        return dn + (j - 2) * _rlog_safe(P(m) - P(a)) + (n - j - 1) * _rlog_safe(P(b) - P(m))
    if scenario == "S2":
        a, m, b = vals
        return (dn + (h - 1) * _pnorm(a, mu, sigma, log_p=True) + (j - h - 1) * _rlog_safe(P(m) - P(a))
                + (k - j - 1) * _rlog_safe(P(b) - P(m)) + (n - k) * _pnorm(b, mu, sigma, lower=False, log_p=True))
    a, b, m, c, d = vals
    return (dn + (h - 2) * _rlog_safe(P(b) - P(a)) + (j - h - 1) * _rlog_safe(P(m) - P(b))
            + (k - j - 1) * _rlog_safe(P(c) - P(m)) + (n - k - 1) * _rlog_safe(P(d) - P(c)))


def _nan_mul(a, b):
    # R: 0 * -Inf = NaN, as in IEEE (Python float does the same)
    return a * b


def mln_mean_sd(mn=math.nan, q1=math.nan, md=math.nan, q3=math.nan, mx=math.nan, n=math.nan):
    """R: estmeansd::mln.mean.sd(...).  Returns dict(est_mean, est_sd, location, scale, shape)."""
    from metafor._selmodel import _sel_optim_nm

    scenario = get_scenario(mn, q1, md, q3, mx)
    check_errors(mn, q1, md, q3, mx, n, scenario)
    h = math.floor(0.25 * n + 1)
    j = math.floor(0.5 * n + 1)
    k = math.floor(0.75 * n + 1)
    quants0 = _quants(mn, q1, md, q3, mx, scenario)

    def logL_lambda(lam):
        vals = [_boxcox(lam, v) for v in quants0]
        mu = luo_mean(vals, n, scenario)
        sigma = wan_std(vals, n, scenario)
        with np.errstate(all="ignore"):
            return _mln_logL(vals, mu, sigma, n, h, j, k, scenario)

    lam_hat = round_lambda(_optimize_max(logL_lambda, 0.0, 10.0, 0.001))
    vals = [_boxcox(lam_hat, v) for v in quants0]
    mean_lw = luo_mean(vals, n, scenario)
    sd_lw = wan_std(vals, n, scenario)

    def negll(theta):
        with np.errstate(all="ignore"):
            return -_mln_logL(vals, float(theta[0]), float(theta[1]), n, h, j, k, scenario)

    try:
        est = _sel_optim_nm(negll, [mean_lw, sd_lw])
    except RuntimeError as e:
        raise EstmeansdError(str(e))
    mu_l, sigma_l = float(est["par"][0]), float(est["par"][1])
    data = _rnorm(10000, mu_l, sigma_l)
    if lam_hat != 0:
        lo, hi = -1 / lam_hat, 2 * mu_l + 1 / lam_hat
        data = [v for v in data if v > lo and v < hi]
    if lam_hat == 0:
        rvs = [_rexp(v) for v in data]
    else:
        rvs = [_rpow(lam_hat * v + 1, 1 / lam_hat) for v in data]
    return dict(est_mean=_rmean(rvs) if rvs else math.nan, est_sd=_rsd(rvs), location=mu_l, scale=sigma_l,
                shape=lam_hat)


# -- qe.mean.sd ---------------------------------------------------------------------------------------------

def _qnorm(p, mu, sigma):
    return _fma(sigma, _qnorm1(p), mu)


def _qlnorm(p, ml, sl):
    return _rexp(_qnorm(p, ml, sl))


def _qgamma(p, shape, rate):
    """R: qgamma(p, shape, rate), which calls C qgamma(p, shape, scale = 1/rate)."""
    return _r_qgamma(p, shape, _dv(1.0, rate))


def _qweibull(p, shape, scale):
    if not (shape > 0 and scale > 0):
        return math.nan
    return scale * _rpow(-math.log1p(-p), 1.0 / shape)


def _qbeta(p, a, b):
    from scipy.special import betaincinv
    if not (a >= 0 and b >= 0):
        return math.nan
    return float(betaincinv(a, b, p))


def _pmatch(con, name):
    """R's partial matching of con$name (exact match first, then a unique prefix match)."""
    if name in con:
        return con[name]
    hits = [k for k in con if k.startswith(name)]
    return con[hits[0]] if len(hits) == 1 else None


def _rgamma(x):
    """R's gammafn() value; returns (value, warned) where warned flags R's range/NaN warnings."""
    if x != x:
        return x, False
    if x == 0 or (x < 0 and x == math.floor(x)):
        return math.nan, True
    if x > 171.61447887182298:
        return math.inf, True
    try:
        return math.gamma(x), False
    except (OverflowError, ValueError):
        return math.nan, True


def set_qe_fit_control(quants, n, scenario, two_sample_default=False):
    from metafor._nlminb import nlminb as _nlminb

    con = {}
    if scenario in ("S1", "S2"):
        con["norm.mu.bounds"] = [quants[0], quants[2]]
        med = quants[1]
        if min(quants) > 0:
            con["lnorm.mu.start"] = math.log(med)
            con["lnorm.mu.bounds"] = [math.log(quants[0]), math.log(quants[2])]
    if scenario == "S3":
        con["norm.mu.bounds"] = [quants[1], quants[3]]
        med = quants[2]
        if min(quants) > 0:
            con["lnorm.mu.start"] = math.log(med)
            con["lnorm.mu.bounds"] = [math.log(quants[1]), math.log(quants[3])]
    con["norm.sigma.bounds"] = [0.001, 50.0]
    con["lnorm.sigma.bounds"] = [0.001, 10.0]
    if two_sample_default:
        raise NotImplementedError("two.sample.default = TRUE is not used by conv.fivenum")
    mh = luo_mean(quants, n, scenario)
    sh = wan_std(quants, n, scenario)
    D = _dv
    con["norm.mu.start"] = mh
    con["norm.sigma.start"] = sh
    cv2 = D(sh, mh) ** 2
    con["lnorm.mu.start"] = _rlog(D(mh, math.sqrt(1 + cv2)))
    con["lnorm.sigma.start"] = _rsqrt(_rlog(1 + cv2))
    con["gamma.shape.start"] = D(mh ** 2, sh ** 2)
    con["gamma.rate.start"] = D(mh, sh ** 2)
    con["beta.shape1.start"] = mh * (D(mh * (1 - mh), sh ** 2) - 1)
    con["beta.shape2.start"] = D(con["beta.shape1.start"] * (1 - mh), mh)
    start_val = _rpow(D(mh, sh), 1.086)

    warned = [False]

    def obj(kv):
        kk = float(kv[0])
        t1, w1 = _rgamma((kk + 2) / kk)
        t2, w2 = _rgamma((kk + 1) / kk)
        if w1 or w2:
            warned[0] = True
        with np.errstate(all="ignore"):
            t3 = math.sqrt((t1 / (t2 ** 2)) - 1) if (t1 / (t2 ** 2)) - 1 >= 0 else math.nan
            return ((sh / mh) - t3) ** 2

    wstart = math.nan
    if start_val == start_val and math.isfinite(start_val):
        try:
            with warnings.catch_warnings(record=True) as wl:
                warnings.simplefilter("always")
                res = _nlminb(np.array([start_val]), obj)
            if not (wl or warned[0]) and float(res["par"][0]) >= 0.001:
                wstart = float(res["par"][0])
        except Exception:
            wstart = math.nan
    con["weibull.shape.start"] = wstart if wstart == wstart else start_val
    g, _ = _rgamma(D(con["weibull.shape.start"] + 1, con["weibull.shape.start"]))
    con["weibull.scale.start"] = D(mh, g)
    con["gamma.shape.bounds"] = [0.001, 100.0]
    con["gamma.rate.bounds"] = [0.001, 100.0]
    con["weibull.shape.bounds"] = [0.001, 100.0]
    con["weibull.scale.bounds"] = [0.001, 100.0]
    con["beta.shape1.bounds"] = [1e-3, 40.0]
    con["beta.shape2.bounds"] = [1e-3, 40.0]
    return con


def _bounds(con, a, b):
    lo, up = [], []
    for nm in (a, b):
        v = _pmatch(con, nm + ".bound")
        if v is not None:
            lo.append(v[0])
            up.append(v[1])
    if len(lo) == 1:  # R: optim() recycles lower/upper with rep_len()
        lo, up = lo * 2, up * 2
    return lo, up


def qe_fit(mn=math.nan, q1=math.nan, md=math.nan, q3=math.nan, mx=math.nan, n=math.nan):
    scenario = get_scenario(mn, q1, md, q3, mx)
    check_errors(mn, q1, md, q3, mx, n, scenario)
    if scenario == "S1":
        probs = [1 / n, 0.5, 1 - 1 / n]
    elif scenario == "S2":
        probs = [0.25, 0.5, 0.75]
    else:
        probs = [1 / n, 0.25, 0.5, 0.75, 1 - 1 / n]
    quants = _quants(mn, q1, md, q3, mx, scenario)
    if all(q == 0 for q in quants):  # R: if (min(quants == 0)) -- only when all are 0
        quants = [1e-2 if q == 0 else q for q in quants]
    con = set_qe_fit_control(quants, n, scenario)

    def S(qf):
        def f(theta):
            th1, th2 = float(theta[0]), float(theta[1])
            s = 0.0
            with np.errstate(all="ignore"):
                for p, q in zip(probs, quants):
                    d = qf(p, th1, th2) - q
                    s += d * d
            return s
        return f

    def fit(qf, a, b, sa, sb, catch_warning=False):
        lo, up = _bounds(con, a, b)
        par = [_pmatch(con, sa), _pmatch(con, sb)]
        par = [v for v in par if v is not None]
        try:
            if len(par) != 2:
                raise ValueError("bad start")
            if not lo or not up:
                raise ValueError("bad bounds")
            res = optim_lbfgsb(S(qf), np.array(par, dtype=float), lower=np.array(lo, dtype=float),
                               upper=np.array(up, dtype=float), blas=LBFGSB_BLAS)
            return [float(v) for v in res["par"]], float(res["value"])
        except Exception:
            return None, math.nan

    fits = {}
    fits["normal"] = fit(_qnorm, "norm.mu", "norm.sigma", "norm.mu.start", "norm.sigma.start")
    if min(quants) < 0:
        for nm in ("log-normal", "gamma", "weibull", "beta"):
            fits[nm] = (None, math.nan)
    else:
        fits["log-normal"] = fit(_qlnorm, "lnorm.mu", "lnorm.sigma", "lnorm.mu.start", "lnorm.sigma.start")
        fits["gamma"] = fit(_qgamma, "gamma.shape", "gamma.rate", "gamma.shape.start", "gamma.rate.start")
        fits["weibull"] = fit(_qweibull, "weibull.shape", "weibull.scale", "weibull.shape.start",
                              "weibull.scale.start")
        fits["beta"] = fit(_qbeta, "beta.shape1", "beta.shape2", "beta.shape1.start", "beta.shape2.start")
    return fits, scenario


def get_mean_sd(par, family):
    if family == "normal":
        return par[0], par[1]
    if family == "log-normal":
        return (_rexp(par[0] + par[1] ** 2 / 2),
                math.sqrt((_rexp(par[1] ** 2) - 1) * _rexp(2 * par[0] + par[1] ** 2)))
    if family == "gamma":
        return par[0] / par[1], math.sqrt(par[0] / (par[1] ** 2))
    if family == "weibull":
        g1, _ = _rgamma(1 + 1 / par[0])
        g2, _ = _rgamma(1 + 2 / par[0])
        return par[1] * g1, math.sqrt(par[1] ** 2 * (g2 - g1 ** 2))
    a, b = par
    return a / (a + b), math.sqrt(a * b / ((a + b) ** 2 * (a + b + 1)))


def qe_mean_sd(mn=math.nan, q1=math.nan, md=math.nan, q3=math.nan, mx=math.nan, n=math.nan):
    """R: estmeansd::qe.mean.sd(...).  Returns dict(est_mean, est_sd, selected_dist, values)."""
    fits, scenario = qe_fit(mn, q1, md, q3, mx, n)
    order = ["normal", "log-normal", "gamma", "weibull", "beta"]
    values = {nm: fits[nm][1] for nm in order}
    best, bv = None, math.inf
    for nm in order:  # R: names(which.min(values)) -- first minimum, NA skipped
        v = values[nm]
        if v == v and (best is None or v < bv):
            best, bv = nm, v
    if best is None:
        raise EstmeansdError("argument is of length zero")
    m, s = get_mean_sd(fits[best][0], best)
    return dict(est_mean=m, est_sd=s, selected_dist=best, values=values, scenario=scenario)
