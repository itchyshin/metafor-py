# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of the model="CM.EL" + measure="OR" branch of rma.glmm() (metafor 5.3-4, pinned commit 0031b3e;
# rma.glmm.r lines 1618-2262 and misc.func.hidden.rma.glmm.r: .dnoncenhypergeom, .dnchgi, .dnchg).
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.  See PROVENANCE-glmm-utilities.md.
"""Conditional model with exact likelihood (non-central hypergeometric) for odds ratios.

R maximises sum_i log P(a_i | n1i, n2i, m1i, OR_i = exp(x_i' beta + u_i)) with a general-purpose optimizer
(nlminb by default), integrating u_i ~ N(0, tau^2) with integrate() for the random-effects model, and takes the
Hessian from numDeriv.  Here the same likelihood is evaluated exactly:

* the probability mass function is computed in log space over its whole support (BiasedUrn's dFNCHypergeo
  truncates the tails at relative precision 1e-10, so the two agree to about that precision);
* FE / saturated models: Newton iterations with the exact gradient X'(a - E) and the exact Hessian X'diag(Var)X
  (exponential-family structure), instead of R's optimizer and numerical Hessian;
* ML: the integral over u_i is evaluated once-per-fit on a fixed fine composite Gauss-Legendre grid of
  log-odds-ratio values (the log-pmf on the grid does not depend on the parameters), and the Hessian of the
  (beta, log tau^2) objective is taken as R takes it: numDeriv::hessian (Richardson, R's method.args = hessianCtrl) or
  pracma::hessian (h = hessianCtrl$h) by hesspack, through _numderiv.hessian_by_pack, EXCEPT that R's DEFAULT Hessian (no
  hessianCtrl, no hesspack: r = 16) is not copied: it is taken with r = 4 and, on the nlminb path, with the integral to 1e-10
  (R: 1.2e-4).  R's default Hessian of this likelihood is noise limited and its own other settings contradict it (owner
  ruling of 16 December 2026).  A Hessian the user asks for is computed as R computes it.

Optimizer-dependent quantities (beta, tau^2, log-likelihoods): the 13 optimizers of R agree with each other only
to about 1e-5 in the oracle.  With optimizer="nlminb" (R's default) the ML model is fitted as R fits it (PYFIX19):
the translation of nlminb() in _nlminb.py on R's objective, whose integral is computed by QUADPACK as integrate()
does (``_RObjective``), with R's convergence error; the FE model goes through nlminb() the same way when optCtrl is
given.  Otherwise (other optimizers; FE with default settings) the exact maximum is returned.
"""

import math
import warnings
from ._warn import MetaforWarning

import numpy as np
from scipy import integrate, optimize, stats
from scipy.special import gammaln, logsumexp

from . import _numderiv
from .rma_uni import NotImplementedInPort

_POW = 12
# accurate Hessian of the CM.EL ML objective (owner ruling of 16 December 2026), used when the user gave no hessianCtrl and no
# hesspack: integral tolerance, subdivisions, and the number of Richardson iterations (R's default there is 16)
_HESS_RELTOL = 1e-10
_HESS_SUBDIV = 500
_R_HESS = 4
_LO, _HI = math.log(10.0 ** -_POW), math.log(10.0 ** _POW)


def _lchoose(n, k):
    return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)


class _Tables:
    """Per-study support and log-weights of the non-central hypergeometric distribution."""

    def __init__(self, a, b, c, d):
        a, b, c, d = (np.asarray(v, float) for v in (a, b, c, d))
        n1, n2, m1 = a + b, c + d, a + c
        self.k = len(a)
        self.a = a
        lo = np.maximum(0, m1 - n2)
        hi = np.minimum(n1, m1)
        self.lo, self.hi = lo, hi
        S = int((hi - lo).max()) + 1
        xs = lo[:, None] + np.arange(S)[None, :]
        valid = xs <= hi[:, None]
        xs = np.where(valid, xs, 0.0)
        lw = _lchoose(n1[:, None], xs) + _lchoose(n2[:, None], m1[:, None] - xs)
        self.lw = np.where(valid, lw, -np.inf)
        self.xs = xs
        self.valid = valid
        self.lwa = _lchoose(n1, a) + _lchoose(n2, m1 - a)  # log weight at the observed a_i

    def lpmf(self, mu):
        """log P(a_i | OR_i = exp(mu_i)); mu clamped as in .dnchgi.  mu: (k,) or (k, G)."""
        mu = np.clip(mu, _LO, _HI)
        if mu.ndim == 1:
            L = self.lw + self.xs * mu[:, None]
            return self.lwa + self.a * mu - logsumexp(L, axis=1)
        out = np.empty_like(mu)
        for i in range(self.k):
            L = self.lw[i][None, :] + self.xs[i][None, :] * mu[i][:, None]
            out[i] = self.lwa[i] + self.a[i] * mu[i] - logsumexp(L, axis=1)
        return out

    def mean_var(self, mu):
        mu = np.clip(mu, _LO, _HI)
        L = self.lw + self.xs * mu[:, None]
        lz = logsumexp(L, axis=1)
        pr = np.exp(L - lz[:, None])
        e = (pr * self.xs).sum(axis=1)
        v = (pr * self.xs ** 2).sum(axis=1) - e ** 2
        clamped = (mu <= _LO + 1e-9) | (mu >= _HI - 1e-9)
        return e, np.where(clamped, 0.0, np.maximum(v, 0.0))


# ----------------------------------------------------------------------------------------------------------------
# fixed-effects (FE) type fits: Newton on the exact log-likelihood
# ----------------------------------------------------------------------------------------------------------------

def _fe_newton(T, X, b0, maxit=200, tol=1e-12):
    b = np.asarray(b0, float).copy()
    ll = T.lpmf(X @ b).sum()
    for _ in range(maxit):
        mu = X @ b
        e, v = T.mean_var(mu)
        g = X.T @ (T.a - e)
        H = X.T @ (v[:, None] * X)
        try:
            step = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(H, g, rcond=None)[0]
        t = 1.0
        for _ in range(60):
            new = T.lpmf(X @ (b + t * step)).sum()
            if np.isfinite(new) and new >= ll - 1e-14:
                break
            t /= 2
        b = b + t * step
        done = abs(new - ll) < tol * (1 + abs(ll)) and np.max(np.abs(t * step)) < 1e-9
        ll = new
        if done:
            break
    mu = X @ b
    e, v = T.mean_var(mu)
    return b, float(T.lpmf(mu).sum()), X.T @ (v[:, None] * X)


# ----------------------------------------------------------------------------------------------------------------
# random-effects integral on a fixed grid of log odds ratios
# ----------------------------------------------------------------------------------------------------------------

class _Grid:
    def __init__(self, T, intCtrl):
        lo_b, hi_b = intCtrl.get("lower", -math.inf), intCtrl.get("upper", math.inf)
        self.lo = max(lo_b, _LO)
        self.hi = min(hi_b, _HI)
        self.finite_lo, self.finite_hi = (lo_b > -math.inf), (hi_b < math.inf)
        gl_x, gl_w = np.polynomial.legendre.leggauss(8)
        edges = [self.lo]
        # fine panels in [-12, 12], coarse elsewhere
        a, b = max(self.lo, -12.0), min(self.hi, 12.0)
        if self.lo < a:
            edges += list(np.arange(self.lo, a, 0.5)[1:]) + [a]
        edges += list(np.arange(a, b, 0.02)[1:]) + [b]
        if b < self.hi:
            edges += list(np.arange(b, self.hi, 0.5)[1:]) + [self.hi]
        edges = np.unique(np.array(edges))
        lo_e, hi_e = edges[:-1], edges[1:]
        mid, half = (lo_e + hi_e) / 2, (hi_e - lo_e) / 2
        self.x = (mid[:, None] + half[:, None] * gl_x[None, :]).ravel()
        self.w = (half[:, None] * gl_w[None, :]).ravel()
        self.lpm = T.lpmf(np.tile(self.x, (T.k, 1)))              # k x J, independent of the parameters
        self.lp_lo = T.lpmf(np.full(T.k, self.lo))
        self.lp_hi = T.lpmf(np.full(T.k, self.hi))
        self.lw = np.log(self.w)

    def lli(self, mu, tau2):
        """log of the integral of pmf_i(x) N(x; mu_i, tau2) over (lower, upper); mu: (k,)."""
        if tau2 < 1e-6:
            return self.lpm_at(mu)
        sd = math.sqrt(tau2)
        z = (self.x[None, :] - mu[:, None]) / sd
        lg = -0.5 * z ** 2 - 0.5 * math.log(2 * math.pi) - math.log(sd)
        main = logsumexp(self.lpm + lg + self.lw[None, :], axis=1)
        out = main
        if not self.finite_lo:
            out = np.logaddexp(out, self.lp_lo + stats.norm.logcdf((self.lo - mu) / sd))
        if not self.finite_hi:
            out = np.logaddexp(out, self.lp_hi + stats.norm.logsf((self.hi - mu) / sd))
        return out

    def lpm_at(self, mu):
        raise NotImplementedError


class _CouldNotIntegrate(RuntimeError):
    """R: integrate() stops on a non-finite integrand value ("non-finite function value"), and .dnchg() re-raises it as
    "Could not integrate over density of non-central hypergeometric distribution in study i."."""


class _RObjective:
    """R's .dnchg() as nlminb() sees it (optimizer="nlminb", the default).  For the random-effects model the integral
    of pmf_i(exp(x)) * dnorm(x, mu_i, tau) over (lower, upper) is computed per study by integrate(), i.e. QUADPACK
    dqagi (infinite range) or dqags, with abs.tol = rel.tol = intCtrl$rel.tol, subdivisions = intCtrl$subdivisions and
    stop.on.error = FALSE.  scipy.integrate.quad calls the same QUADPACK routines (dqagie / dqagse), so the value
    carries R's quadrature error instead of being the exact integral; the optimum, the nlminb path and the
    numerical Hessian then follow R much more closely than with the exact integral (PYFIX19).  The pmf is exact
    (log space); R's BiasedUrn density agrees with it to about 1e-10.  pmf values are cached per study and node
    (the nodes of dqagi do not depend on mu or tau)."""

    def __init__(self, T, X, p, intCtrl):
        self.T, self.X, self.p = T, X, p
        self.lo = float(intCtrl.get("lower", -math.inf))
        self.hi = float(intCtrl.get("upper", math.inf))
        self.sub = int(intCtrl.get("subdivisions", 100))
        self.rt = float(intCtrl.get("rel.tol", np.finfo(float).eps ** 0.25))
        self.cache = [dict() for _ in range(T.k)]
        self.c2pi = math.sqrt(2 * math.pi)

    def pmf(self, i, x):
        c = self.cache[i]
        v = c.get(x)
        if v is None:
            T = self.T
            xx = min(max(x, _LO), _HI)
            ok = T.valid[i]
            v = math.exp(float(T.lwa[i] + T.a[i] * xx - logsumexp(T.lw[i][ok] + T.xs[i][ok] * xx)))
            c[x] = v
        return v

    def __call__(self, par):
        par = np.asarray(par, float)
        p = self.p
        mu = self.X @ par[:p]
        sd = math.sqrt(math.exp(par[p]))
        tot = 0.0
        for i in range(self.T.k):
            m = float(mu[i])

            def g(x, i=i, m=m):
                z = (x - m) / sd
                v = self.pmf(i, x) * (math.exp(-0.5 * z * z) / (sd * self.c2pi))
                if not math.isfinite(v):
                    raise _CouldNotIntegrate("Could not integrate over density of non-central hypergeometric "
                                             "distribution in study %d." % (i + 1))
                return v
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                val = integrate.quad(g, self.lo, self.hi, epsabs=self.rt, epsrel=self.rt, limit=self.sub)[0]
            tot += math.log(val) if val > 0 else -math.inf
        return -tot


def _ml_objective(grid, T, X, p):
    def f(par):
        mu = X @ par[:p]
        tau2 = math.exp(par[p])
        if tau2 < 1e-6:
            return -float(T.lpmf(mu).sum())
        return -float(grid.lli(mu, tau2).sum())
    return f


# ----------------------------------------------------------------------------------------------------------------
# main entry
# ----------------------------------------------------------------------------------------------------------------

def _warn(msg):
    warnings.warn(msg, MetaforWarning, stacklevel=3)


def fit_cm_el(c, base):
    """c: context of rma_glmm(); base: result of the CM.AL fits (glm FE / saturated / glmer ML, used for starts)."""
    k, p, X, method, tab = c["k"], c["p"], c["X"], c["method"], c["tab"]
    con, intCtrl, hessianCtrl, hesspack = c["con"], c["intCtrl"], c["hessianCtrl"], c["hesspack"]
    optimizer, optmethod = c["optimizer"], c["optmethod"]
    if optimizer == "optim" and optmethod == "Brent":
        raise ValueError("Cannot fit FE model (set 'verbose=TRUE' to obtain further details).")
    a, b, cc, d = tab.T
    T = _Tables(a, b, cc, d)
    fe0 = np.nan_to_num(base["fe"]["coef"][:p])
    if optimizer == "nlminb" and c.get("control_ctrl", {}).get("optCtrl"):
        # R: nlminb(c(coef(res.FE)[1:p], 0), .dnchg, random=FALSE) (the last element is not used), then R's
        # convergence check; the estimate is nlminb's stopping point, the Hessian the exact one at that point.
        # Only when optCtrl limits nlminb (iter.max, eval.max, rel.tol, ...): with R's default settings the FE optimum
        # is reached in a few steps, and whether nlminb then reports relative (4) or false (8) convergence is decided
        # by the last bits of a flat objective (R's BiasedUrn density vs the exact one here; seen on dat.li2007),
        # so the exact Newton maximum is kept there (PYFIX19).
        from ._optim import nlminb as _nlminb
        ffe = lambda par: -float(T.lpmf(X @ np.asarray(par, float)[:p]).sum())   # noqa: E731
        rfe = _nlminb(np.concatenate([fe0, [0.0]]), ffe, control=c.get("control_ctrl", {}).get("optCtrl") or None,
                      check=False)
        if rfe["convergence"] != 0:
            raise ValueError("Cannot fit FE model. Optimizer (nlminb) did not achieve convergence "
                             "(convergence = %d)." % rfe["convergence"])
        b_FE = np.asarray(rfe["par"], float)[:p].copy()
        ll_FE = -float(rfe["objective"])
        e_, v_ = T.mean_var(X @ b_FE)
        H_FE = X.T @ (v_[:, None] * X)
    else:
        b_FE, ll_FE, H_FE = _fe_newton(T, X, fe0)
    out = dict(ll_FE=ll_FE, QEconv=base["QEconv"], ll_QE=base["ll_QE"])

    # ---- saturated model --------------------------------------------------------------------------------------
    QE_Wld = np.nan
    if base["QEconv"] and k > 1:
        XQE = base["XQE"][:, ~np.isnan(base["qe"]["coef"])]
        bq0 = np.nan_to_num(base["qe"]["coef"][~np.isnan(base["qe"]["coef"])])
        try:
            b_QE, ll_QE, H_QE = _fe_newton(T, XQE, bq0)
            out["ll_QE"] = ll_QE
            is0 = (H_QE == 0).sum(axis=0) == H_QE.shape[0]
            b2 = b_QE[~is0]
            Hh = H_QE[np.ix_(~is0, ~is0)]
            b2 = b2[p:]
            hA, hB = Hh[:p, :p], Hh[:p, p:]
            hC, hD = Hh[p:, :p], Hh[p:, p:]
            try:
                L = np.linalg.cholesky(hA)
                Ivb2 = hD - hC @ np.linalg.solve(hA, hB)
                QE_Wld = float(b2 @ Ivb2 @ b2)
            except np.linalg.LinAlgError:
                _warn("Cannot invert the Hessian for the saturated model.")
        except Exception:
            _warn("Cannot fit saturated model (set 'verbose=TRUE' to obtain further details).")
            out["QEconv"], out["ll_QE"] = False, np.nan
    if out["QEconv"] and k > 1:
        out["QE_Wld"] = QE_Wld
    elif out["QEconv"]:
        out["b2"], out["vb2"] = np.zeros(0), np.zeros((0, 0))

    def _chol_inv(H, what):
        try:
            np.linalg.cholesky(H)
            return np.linalg.inv(H)
        except np.linalg.LinAlgError:
            _warn("Choleski factorization of Hessian failed. Trying inversion via QR decomposition.")
            try:
                return np.linalg.inv(H)
            except np.linalg.LinAlgError:
                if not np.any(H):
                    # A table where every study is determined by its margins (b = c = 0 in all studies) has no
                    # information: the likelihood is flat and the estimate runs off to infinity.  R's result there is
                    # only where nlminb happened to stop (ai = c(5,6,7,8), di = ai, FE: beta 25.74, se 117972.2, no
                    # warning), with noise in the Hessian that qr.solve() inverts; this port stops elsewhere (beta
                    # 27.74) with an exactly flat Hessian, so it returns NA standard errors with the warnings above.
                    # Not reproducible, left as it is (COMPATIBILITY.md).
                    return np.full(np.shape(H), np.nan)
                raise ValueError("Cannot invert the Hessian for the %s model." % what)

    method_eff = method
    if method == "ML":
        from .rma_glmm import _warn as _w  # noqa: F401
        par0 = np.concatenate([np.nan_to_num(base["beta"]), [math.log(base["tau2"] + 0.01)]])
        if optimizer == "nlminb":
            # R's default: nlminb() (PORT DRMNF, translated bit for bit in _nlminb.py) on R's objective with
            # integrate() (QUADPACK); R's convergence check and message
            from ._optim import nlminb as _nlminb
            f = _RObjective(T, X, p, intCtrl)
            f_hess = _RObjective(T, X, p, dict(intCtrl, **{"rel.tol": _HESS_RELTOL,
                                                           "subdivisions": max(int(intCtrl.get("subdivisions", 100)), _HESS_SUBDIV)}))
            try:
                rn = _nlminb(par0, f, control=c.get("control_ctrl", {}).get("optCtrl") or None, check=False)
            except _CouldNotIntegrate:
                # R: the try() around nlminb() returns a try-error
                raise ValueError("Cannot fit ML model (set 'verbose=TRUE' to obtain further details).") from None
            if rn["convergence"] != 0:
                raise ValueError("Cannot fit ML model. Optimizer (nlminb) did not achieve convergence "
                                 "(convergence = %d)." % rn["convergence"])
            par = np.asarray(rn["par"], float)
            ll_ML = -float(rn["objective"])
            r = optimize.OptimizeResult(x=par, fun=rn["objective"], nit=rn.get("iterations"), success=True,
                                        message=str(rn.get("message")))
        else:
            # the fixed grid (exact integral) is built only here: in the nlminb branch it is unused, and building it
            # (pmf on ~9,600 nodes per study) left glibc malloc page-faulting on every later small allocation,
            # making CM.EL ML 10-50x slower on Linux (PYFIX19-VERIFY 6; PYFIX20)
            grid = _Grid(T, intCtrl)
            grid.lpm_at = lambda mu: T.lpmf(mu)
            f = _ml_objective(grid, T, X, p)
            r = optimize.minimize(f, par0, method="BFGS", options=dict(gtol=1e-9, maxiter=2000))
            par = r.x
            for _ in range(3):
                r2 = optimize.minimize(f, par, method="BFGS", options=dict(gtol=1e-10, maxiter=2000))
                if r2.fun < r.fun - 1e-14:
                    r, par = r2, r2.x
                else:
                    break
            ll_ML = -float(r.fun)
        tau2 = math.exp(par[p])
        tau2eff0 = tau2 < con["tau2tol"]
        if tau2eff0:
            method_eff = "T0"
        if tau2eff0:
            h_ML = None
        else:
            # R: numDeriv::hessian(.dnchg, x=res.ML$par, method.args=hessianCtrl, ...) (r = 16 unless given) or
            # pracma::hessian(.dnchg, x0=res.ML$par, h=hessianCtrl$h, ...), by con$hesspack.  The DEFAULT Hessian is NOT copied
            # (owner ruling of 16 December 2026, planning/w5/cmel-sheet-16dec/SHEET.md, option B): at r = 16 the Hessian of this
            # likelihood is noise limited (dat.bcg: QE.Wld 268.45 against 163.09 from R's own r = 4 to 12, pracma, calculus and
            # the exact form; se off by up to 5.7 % on small data sets).  When the user gave no hessianCtrl and no hesspack, the
            # Hessian is taken at the same point from an accurate objective (QUADPACK to 1e-10 instead of R's integrate()
            # default 1.2e-4) with r = 4, which matches R's own non-default settings to about 1e-7.  A Hessian the user asks
            # for is computed as R computes it (R's objective, R's recipe).
            if c.get("hessian_default", False):
                h_ML = _numderiv.hessian_by_pack(f_hess if optimizer == "nlminb" else f, par, hesspack, dict(hessianCtrl, r=_R_HESS),
                                                 r=_R_HESS)
            else:
                h_ML = _numderiv.hessian_by_pack(f, par, hesspack, hessianCtrl, r=16)
        out["ll_ML"] = ll_ML
        out["optim"] = dict(par=par, nit=r.nit, success=r.success, message=str(r.message))

    if method_eff in ("FE", "EE", "CE", "T0"):
        hh = H_FE
        vb = _chol_inv(hh, "ML" if method_eff == "T0" else method_eff)
        out.update(beta=b_FE.copy(), vb=vb, tau2=0.0, sigma2=np.nan, rho=np.nan, parms=p, p_eff=p, k_eff=k)
    if method_eff == "ML":
        vbf = _chol_inv(h_ML, "ML")
        vb = vbf[:p, :p]
        if np.any(np.diag(vb) <= 0):
            raise ValueError("Cannot compute var-cov matrix of the fixed effects.")
        out.update(beta=par[:p].copy(), vb=vb, tau2=tau2, sigma2=np.nan, rho=np.nan, parms=p + 1, p_eff=p, k_eff=k)
        if vbf[p, p] >= 0:
            crit = stats.norm.isf(c["level"] / 2)
            out["se_tau2"] = math.sqrt(vbf[p, p]) * tau2
            out["ci_lb_tau2"] = math.exp(par[p] - crit * math.sqrt(vbf[p, p]))
            out["ci_ub_tau2"] = math.exp(par[p] + crit * math.sqrt(vbf[p, p]))
    if method_eff in ("ML", "T0"):
        out["se_warn"] = _se_check(a, b, cc, d, X, out["vb"], p)
    if method_eff == "T0":
        out.update(tau2=tau2, parms=p + 1, se_tau2=0.0, method="ML")
    out["method"] = "ML" if method_eff in ("ML", "T0") else method
    return out


def _se_check(a, b, cc, d, X, vb, p):
    """R: compare det(vcov) of a Peto-type rma.uni meta-regression with det(vb) (warnings only)."""
    try:
        from .escalc import escalc
        from .rma_uni import rma_uni
        dat = escalc("PETO", ai=a, bi=b, ci=cc, di=d, add=0)
        tmp = rma_uni(np.array(dat["yi"]), np.array(dat["vi"]), mods=X, intercept=False)
        gvar1 = np.linalg.det(np.asarray(tmp.vb))
        gvar2 = np.linalg.det(vb)
        ratio = (gvar1 / gvar2) ** (1 / (2 * p))
        if not np.isnan(ratio) and ratio >= 100:
            _warn("Standard errors of fixed effects appear to be unusually small. Treat results with caution.")
            return True
        if not np.isnan(ratio) and ratio <= 1 / 100:
            _warn("Standard errors of fixed effects appear to be unusually large. Treat results with caution.")
            return True
    except Exception:
        pass
    return False
