# SPDX-License-Identifier: GPL-2.0-or-later
#
# Likelihood machinery for the port of rma.mv() (metafor 5.3-4, pinned commit 0031b3e).
# Ported from misc.func.hidden.rma.mv.r: .con.vcov.UN, .con.vcov.UN.chol, .con.E and
# .ll.rma.mv (dense matrices only; vccon, optbeta, lambda penalties, the phylogenetic
# structures and UNR are not ported; wave W5 added the SP* spatial structures, GEN/GDIAG,
# the untransformed/Hessian mode of .con.E and the optimiser dispatch).  Original R code
# Copyright (C) Wolfgang Viechtbauer; this port is distributed under the same licence
# (GPL-2.0-or-later).  See PROVENANCE.md (section S3) and PROVENANCE-W5-mv.md.
#
# R minimises -1 times the (restricted) log-likelihood with nlminb() (PORT library, not
# ported) over transformed parameters (log variances, atanh correlations, Cholesky factors
# for struct="UN").  The objective below is the same function of the same parameters; the
# optimiser is different: BFGS with an analytic gradient followed by Newton polishing
# (`_optim.minimize_newton`), run to a gradient of ~1e-12, i.e. to the exact optimum.
"""-2 log-likelihood style objective, analytic gradient and optimiser for rma_mv()."""

import numpy as np

from ._optim import minimize_newton

_EPS = np.finfo(float).eps
_SP = ("SPEXP", "SPGAU", "SPLIN", "SPRAT", "SPSPH")
_STRUCTS = ("CS", "HCS", "UN", "ID", "DIAG", "AR", "HAR", "CAR") + _SP + ("GEN", "GDIAG")


def lower_tri_idx(n):
    """Indices of R's lower.tri() in R's (column-major) order: (2,1),(3,1),...,(n,1),(3,2),..."""
    rows = [i for j in range(n) for i in range(j + 1, n)]
    cols = [j for j in range(n) for i in range(j + 1, n)]
    return np.array(rows, dtype=int), np.array(cols, dtype=int)


def con_vcov_UN(vars_, cors, vccov=False):
    """R: .con.vcov.UN(vars, cors, vccov): S %*% R %*% S, or (vccov=TRUE) the matrix with
    the variances on the diagonal and the covariances off the diagonal."""
    d = len(vars_)
    if vccov:
        G = np.zeros((d, d))
        if d > 1:
            ri, ci = lower_tri_idx(d)
            G[ri, ci] = cors
            G[ci, ri] = cors
        G[np.diag_indices(d)] = vars_
        return G
    R = np.ones((d, d))
    if d > 1:
        ri, ci = lower_tri_idx(d)
        R[ri, ci] = cors
        R[ci, ri] = cors
    S = np.diag(np.sqrt(vars_))
    return S @ R @ S


def con_vcov_UN_chol(vars_, covs):
    """R: .con.vcov.UN.chol(vars, covs): tcrossprod of the lower-triangular Cholesky factor."""
    d = len(vars_)
    L = np.zeros((d, d))
    if d > 1:
        ri, ci = lower_tri_idx(d)
        L[ri, ci] = covs
    L[np.diag_indices(d)] = vars_
    return L @ L.T


def _cov2cor(E):
    s = np.sqrt(np.diag(E))
    return E / np.outer(s, s)


class Term:
    """One '~ inner | outer' term (R: the G or the H part)."""

    def __init__(self, struct, Z1, Z2, levels_r, values, v_arg, r_arg, cholesky, Dmat=None):
        if struct not in _STRUCTS:
            raise NotImplementedError("struct='%s' is not ported (supported: %s)." % (struct, ", ".join(_STRUCTS)))
        self.struct = struct
        self.Z1 = Z1
        self.Z2 = Z2
        self.levels_r = np.asarray(levels_r, dtype=bool)
        self.values = values
        self.Dmat = Dmat
        self.v_arg = np.asarray(v_arg, dtype=float)
        self.r_arg = np.asarray(r_arg, dtype=float)
        self.cholesky = bool(cholesky)
        self.nv = len(self.v_arg)
        self.nr = len(self.r_arg)
        self.ZZ2 = Z2 @ Z2.T

    def E(self, vpar, rpar, vctransf=True, vccov=False, cholesky=None):
        """R: .con.E(..., nearpd=FALSE).  Returns (v, r, E).  ``vctransf=False`` is the
        'Hessian' mode (parameters on the natural scale, clipped); ``vccov=True`` additionally
        means that for UN/GEN the r values are covariances."""
        st = self.struct
        chol = self.cholesky if cholesky is None else bool(cholesky)
        v_arg, r_arg = self.v_arg, self.r_arg
        v = np.array(vpar, dtype=float)
        r = np.array(rpar, dtype=float)
        sp = st in _SP
        if not chol:
            with np.errstate(over="ignore"):
                if vctransf:
                    v = np.where(np.isnan(v_arg), np.exp(v), v_arg)
                    if st == "CAR":
                        r = np.where(np.isnan(r_arg), 1.0 / (1.0 + np.exp(-r)), r_arg)
                    elif sp:
                        r = np.where(np.isnan(r_arg), np.exp(r), r_arg)
                    else:
                        r = np.where(np.isnan(r_arg), np.tanh(r), r_arg)
                else:
                    v = np.where(np.isnan(v_arg), v, v_arg)
                    r = np.where(np.isnan(r_arg), r, r_arg)
                    v[v < 0] = 0.0
                    if st == "CAR":
                        r[r < 0] = 0.0
                        r[r > 1] = 1.0
                    if sp:
                        r[r < 0] = 0.0
                    if st != "CAR" and not sp and not vccov:
                        r[r < -1] = -1.0
                        r[r > 1] = 1.0
            v = np.where(v <= _EPS * 10, 0.0, v)
        n = self.Z1.shape[1]
        if st == "CS":
            E = np.full((n, n), r[0] * v[0])
            E[np.diag_indices(n)] = v[0]
        elif st == "HCS":
            C = np.full((n, n), r[0])
            C[np.diag_indices(n)] = 1.0
            S = np.diag(np.sqrt(v))
            E = S @ C @ S
            E[np.diag_indices(n)] = v
        elif st in ("UN", "GEN"):
            if chol:
                E = con_vcov_UN_chol(v, r)
                v = np.diag(E).copy()
                r = _cov2cor(E)[lower_tri_idx(n)] if n > 1 else r
                v[~np.isnan(v_arg)] = v_arg[~np.isnan(v_arg)]
                if n > 1:
                    r[~np.isnan(r_arg)] = r_arg[~np.isnan(r_arg)]
            E = con_vcov_UN(v, r, vccov)
        elif st == "GDIAG":
            E = np.diag(v)
        elif st in ("ID", "DIAG"):
            E = np.diag(v) if st == "DIAG" else np.diag(np.full(n, v[0]))
        elif st in ("AR", "HAR", "CAR"):
            if n > 1:
                if st == "CAR":
                    C = r[0] ** np.abs(np.subtract.outer(self.values, self.values))
                else:
                    C = r[0] ** np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
            else:
                C = np.eye(1)
            vv = v if st == "HAR" else np.full(n, v[0])
            S = np.diag(np.sqrt(vv))
            E = S @ C @ S
            E[np.diag_indices(n)] = vv
        elif sp:
            D = self.Dmat
            with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
                if st == "SPEXP":
                    Rm = np.exp(-D / r[0])
                elif st == "SPGAU":
                    Rm = np.exp(-D ** 2 / r[0] ** 2)
                elif st == "SPLIN":
                    Rm = (1 - D / r[0]) * (D < r[0])
                elif st == "SPRAT":
                    Rm = 1 - (D / r[0]) ** 2 / (1 + (D / r[0]) ** 2)
                else:  # SPSPH
                    Rm = (1 - 1.5 * D / r[0] + 0.5 * (D / r[0]) ** 3) * (D < r[0])
                E = v[0] * Rm * self.ZZ2
        if np.any(self.levels_r) and st not in _SP and st not in ("GEN", "GDIAG"):
            E[self.levels_r, :] = 0.0
            E[:, self.levels_r] = 0.0
        return v, r, E

    def M_part(self, E):
        return (self.Z1 @ E @ self.Z1.T) * self.ZZ2



def _bfgs_capped(fun, jac, x0, maxstep=1.0, gtol=1e-9, maxiter=1000):
    """BFGS with a cap on the step length (a crude trust region, in the spirit of nlminb's PORT trust region).
    Port of Metafor.jl's _bfgs_tr; used for the spatial structures, where the likelihood can have several modes and
    the step-capped path ends where R's nlminb ends."""
    x = np.asarray(x0, dtype=float).copy()
    n = len(x)
    fx = fun(x)
    gx = np.asarray(jac(x), dtype=float)
    B = np.eye(n)
    for _ in range(maxiter):
        if np.max(np.abs(gx)) < gtol:
            break
        d = -B @ gx
        if d @ gx >= 0:
            B = np.eye(n)
            d = -gx
        nd = np.linalg.norm(d)
        if nd > maxstep:
            d = d * (maxstep / nd)
        t, ok = 1.0, False
        while t > 1e-20:
            xn = x + t * d
            fn = fun(xn)
            if np.isfinite(fn) and fn <= fx + 1e-4 * t * (gx @ d):
                ok = True
                break
            t /= 2
        if not ok:
            break
        gn = np.asarray(jac(xn), dtype=float)
        sv, yv = xn - x, gn - gx
        sy = sv @ yv
        if sy > 1e-14:
            r = 1.0 / sy
            I = np.eye(n)
            B = (I - r * np.outer(sv, yv)) @ B @ (I - r * np.outer(yv, sv)) + r * np.outer(sv, sv)
        x, fx, gx = xn, fn, gn
    return x

class MVLik:
    """-1 * (restricted) log-likelihood of an rma.mv model as a function of the packed
    transformed parameter vector ``par`` = [sigma2 | tau2 | rho | gamma2 | phi] (only the
    components that are in the model)."""

    def __init__(self, Y, V, X, D_S, sigma2_arg, G, H, reml, REMLf=True):
        self.Y = Y
        self.V = V
        self.X = X
        self.k, self.p = X.shape
        self.D_S = D_S or []
        self.sigma2_arg = np.asarray(sigma2_arg, dtype=float) if D_S else np.zeros(0)
        self.G = G
        self.H = H
        self.reml = reml
        self.REMLf = REMLf
        self.ns = len(self.D_S)
        self.layout = []
        pos = 0
        self.s_sl = slice(pos, pos + self.ns)
        pos += self.ns
        self.g_v_sl = self.g_r_sl = self.h_v_sl = self.h_r_sl = None
        if G is not None:
            self.g_v_sl = slice(pos, pos + G.nv)
            pos += G.nv
            self.g_r_sl = slice(pos, pos + G.nr)
            pos += G.nr
        if H is not None:
            self.h_v_sl = slice(pos, pos + H.nv)
            pos += H.nv
            self.h_r_sl = slice(pos, pos + H.nr)
            pos += H.nr
        self.npar = pos
        self.free = self._free_mask()

    # ------------------------------------------------------------------
    def _free_mask(self):
        m = np.zeros(self.npar, dtype=bool)
        m[self.s_sl] = np.isnan(self.sigma2_arg)
        for T, vs, rs in ((self.G, self.g_v_sl, self.g_r_sl), (self.H, self.h_v_sl, self.h_r_sl)):
            if T is None:
                continue
            if T.cholesky:
                anynan = bool(np.any(np.isnan(T.v_arg)) or np.any(np.isnan(T.r_arg)))
                m[vs] = anynan
                m[rs] = anynan
            else:
                m[vs] = np.isnan(T.v_arg)
                m[rs] = np.isnan(T.r_arg)
        return m

    def _sigma2(self, par, vctransf=True):
        v = par[self.s_sl]
        if vctransf:
            with np.errstate(over="ignore"):
                s = np.where(np.isnan(self.sigma2_arg), np.exp(v), self.sigma2_arg)
        else:
            s = np.where(np.isnan(self.sigma2_arg), v, self.sigma2_arg)
            s = np.where(s < 0, 0.0, s)
        return np.where(s <= _EPS * 10, 0.0, s)

    def build(self, par, vctransf=True, vccov=False, chol=(None, None)):
        """Return (M, parts) with parts holding sigma2, tau2, rho, G, gamma2, phi, H."""
        M = self.V.copy()
        parts = {}
        if self.ns:
            s = self._sigma2(par, vctransf)
            parts["sigma2"] = s
            for j in range(self.ns):
                M = M + s[j] * self.D_S[j]
        for name, T, vs, rs, (nv, nr, nE), ch in (("G", self.G, self.g_v_sl, self.g_r_sl, ("tau2", "rho", "G"), chol[0]),
                                                   ("H", self.H, self.h_v_sl, self.h_r_sl, ("gamma2", "phi", "H"), chol[1])):
            if T is None:
                continue
            v, r, E = T.E(par[vs], par[rs], vctransf=vctransf, vccov=vccov, cholesky=ch)
            parts[nv], parts[nr], parts[nE] = v, r, E
            M = M + T.M_part(E)
        return M, parts

    # ------------------------------------------------------------------
    def _solve(self, M):
        if not np.all(np.isfinite(M)):
            return None
        try:
            L = np.linalg.cholesky(M)
        except np.linalg.LinAlgError:
            return None
        Li = np.linalg.inv(L)
        W = Li.T @ Li
        W = (W + W.T) / 2
        logdetM = 2.0 * np.sum(np.log(np.diag(L)))
        return W, logdetM

    def fit(self, par, A=None, dofit=True):
        """R: .ll.rma.mv(dofit=TRUE).  Returns dict(beta, vb, M, llvals, parts)."""
        M, parts = self.build(par)
        sol = self._solve(M)
        if sol is None:
            raise ValueError("Final variance-covariance matrix is not positive definite.")
        W, logdetM = sol
        X, Y, k, p = self.X, self.Y, self.k, self.p
        XWX = X.T @ W @ X
        stXWX = np.linalg.inv(XWX)
        stXWX = (stXWX + stXWX.T) / 2
        if A is None:
            beta = stXWX @ (X.T @ W @ Y)
            vb = stXWX
        else:
            stXAX = np.linalg.inv(X.T @ A @ X)
            stXAX = (stXAX + stXAX.T) / 2
            beta = stXAX @ (X.T @ A @ Y)
            vb = stXAX @ X.T @ A @ M @ A @ X @ stXAX
        r = Y - X @ beta
        RSS = float(r @ W @ r)
        ll_ml = -0.5 * k * np.log(2 * np.pi) - 0.5 * logdetM - 0.5 * RSS
        ld_xwx = np.linalg.slogdet(XWX)[1]
        ld_xx = np.linalg.slogdet(X.T @ X)[1]
        ll_reml = (-0.5 * (k - p) * np.log(2 * np.pi) + (0.5 * ld_xx if self.REMLf else 0.0)
                   - 0.5 * logdetM - 0.5 * ld_xwx - 0.5 * RSS)
        return dict(beta=beta, vb=vb, M=M, llvals=(ll_ml, ll_reml), parts=parts)

    def negll(self, par, vctransf=True, vccov=False, chol=(None, None)):
        """R: .ll.rma.mv(dofit=FALSE) (returns -1 * llval; Inf if M is not positive definite)."""
        M, _ = self.build(par, vctransf, vccov, chol)
        sol = self._solve(M)
        if sol is None:
            return np.inf
        W, logdetM = sol
        X, Y, k, p = self.X, self.Y, self.k, self.p
        XWX = X.T @ W @ X
        try:
            Lx = np.linalg.cholesky(XWX)
        except np.linalg.LinAlgError:
            return np.inf
        beta = np.linalg.solve(XWX, X.T @ W @ Y)
        r = Y - X @ beta
        RSS = float(r @ W @ r)
        if self.reml:
            ld_xwx = 2.0 * np.sum(np.log(np.diag(Lx)))
            ll = (-0.5 * (k - p) * np.log(2 * np.pi) + (0.5 * np.linalg.slogdet(X.T @ X)[1] if self.REMLf else 0.0)
                  - 0.5 * logdetM - 0.5 * ld_xwx - 0.5 * RSS)
        else:
            ll = -0.5 * k * np.log(2 * np.pi) - 0.5 * logdetM - 0.5 * RSS
        return -float(ll)

    # ------------------------------------------------------------------
    def _dE(self, T, vs, rs, par, which):
        """d vec(E) / d par[idx] by a 4-point central difference (E is a small matrix)."""
        out = []
        sl = vs if which == "v" else rs
        idx = range(sl.start, sl.stop)
        for i in idx:
            h = 1e-3 * max(1.0, abs(par[i]))
            E_ = []
            for c in (2.0, 1.0, -1.0, -2.0):
                pp = par.copy()
                pp[i] += c * h
                E_.append(T.E(pp[vs], pp[rs])[2])
            out.append((-E_[0] + 8 * E_[1] - 8 * E_[2] + E_[3]) / (12 * h))
        return out

    def grad(self, par):
        """Analytic gradient of negll (REML or ML) w.r.t. the packed parameter vector."""
        M, parts = self.build(par)
        sol = self._solve(M)
        g = np.zeros(self.npar)
        if sol is None:
            return g
        W, _ = sol
        X, Y = self.X, self.Y
        XWX = X.T @ W @ X
        vb = np.linalg.inv(XWX)
        beta = vb @ (X.T @ W @ Y)
        u = W @ (Y - X @ beta)
        if self.reml:
            WX = W @ X
            P = W - WX @ vb @ WX.T
        else:
            P = W

        def dll(dM):
            return -0.5 * float(np.sum(P * dM)) + 0.5 * float(u @ dM @ u)

        if self.ns:
            s = parts["sigma2"]
            for j in range(self.ns):
                if np.isnan(self.sigma2_arg[j]) and s[j] > 0:
                    g[self.s_sl.start + j] = -dll(s[j] * self.D_S[j])
        for T, vs, rs in ((self.G, self.g_v_sl, self.g_r_sl), (self.H, self.h_v_sl, self.h_r_sl)):
            if T is None:
                continue
            for which, sl in (("v", vs), ("r", rs)):
                if not np.any(self.free[sl]):
                    continue
                dEs = self._dE(T, vs, rs, par, which)
                for off, dE in enumerate(dEs):
                    i = sl.start + off
                    if self.free[i]:
                        g[i] = -dll(T.M_part(dE))
        return g

    # ------------------------------------------------------------------
    def optimise(self, par0, optimizer="nlminb", optmethod="BFGS", optcontrol=None, extra_starts=None, plateau_pos=None):
        """Minimise negll over the free parameters.  Returns (par, info).

        ``optimizer`` follows R's control$optimizer.  Only the default ('nlminb', here the
        exact BFGS+Newton engine) reaches the optimum to ~1e-12; the others are the
        same-family scipy routines (see PROVENANCE-W5-mv.md for the per-optimizer status)."""
        par0 = np.asarray(par0, dtype=float).copy()
        fr = np.where(self.free)[0]
        if len(fr) == 0:
            return par0, dict(converged=True, gnorm=0.0, nfree=0, optimizer=optimizer, engine="none")

        def embed(x):
            pp = par0.copy()
            pp[fr] = x
            return pp

        def fun(x):
            v = self.negll(embed(x))
            return v if np.isfinite(v) else 1e300

        def jac(x):
            return self.grad(embed(x))[fr]

        if not np.isfinite(self.negll(par0)):
            raise ValueError("Initial variance-covariance matrix is not positive definite.")
        x0 = par0[fr]
        engine = "BFGS+Newton (exact)"
        if optimizer in ("Nelder-Mead", "BFGS", "CG", "L-BFGS-B"):
            optmethod, optimizer = optimizer, "optim"
        if optimizer == "nlminb":
            if plateau_pos is not None:   # spatial structure: follow the step-capped path first
                x0_ = _bfgs_capped(fun, jac, x0)
                x, f = minimize_newton(fun, x0_, jac)
            else:
                x, f = minimize_newton(fun, x0, jac)
            if extra_starts and plateau_pos is not None:
                # Restart only when the first fit sits on the flat plateau (the objective is unchanged when the range is shrunk
                # towards 0).  A fit that is already a genuine local optimum is kept, because R stops at such optima too
                # (sp-SPGAU, where a higher mode exists but R's nlminb does not reach it).
                pp_ = embed(x)
                pp_[plateau_pos] = pp_[plateau_pos] - 5.0
                f_flat = self.negll(pp_)
                if not (np.isfinite(f_flat) and abs(f_flat - f) < 1e-7 * max(1.0, abs(f))):
                    extra_starts = None
            if extra_starts:
                # multi-start (port addition, not in R): the SP* likelihood can have a boundary plateau
                # (range -> 0) next to the interior optimum; take the best of several starts
                for xs in extra_starts:
                    try:
                        x_, f_ = minimize_newton(fun, np.asarray(xs, dtype=float)[fr] if len(xs) == len(par0) else np.asarray(xs, dtype=float), jac)
                    except Exception:
                        continue
                    if f_ < f - 1e-12:
                        x, f = x_, f_
            gn = float(np.max(np.abs(jac(x))))
            if gn >= 1e-6:
                # non-smooth likelihood (e.g. SPLIN/SPSPH at a kink): finish with a simplex search
                x2, ok2 = _simplex(fun, x)
                if fun(x2) < fun(x):
                    x = x2
                    engine = "BFGS+Newton, then Nelder-Mead (non-smooth likelihood)"
                gn = float(np.max(np.abs(jac(x))))
            return embed(x), dict(converged=gn < 1e-6, gnorm=gn,
                                  nfree=len(fr), optimizer="nlminb", engine=engine)
        from scipy import optimize
        if optimizer == "optim":
            if optmethod == "Nelder-Mead":
                x, ok = _simplex(fun, x0)
                engine = "scipy Nelder-Mead"
            else:
                opts = {"BFGS": dict(gtol=1e-9, maxiter=10000), "CG": dict(gtol=1e-9, maxiter=10000),
                        "L-BFGS-B": dict(ftol=1e-15, gtol=1e-10, maxiter=10000, maxfun=100000)}.get(optmethod)
                if opts is None:
                    raise NotImplementedError("optmethod='%s' is not ported." % optmethod)
                res = optimize.minimize(fun, x0, jac=jac, method=optmethod, options=opts)
                x, ok = res.x, bool(res.success) or float(np.max(np.abs(jac(res.x)))) < 1e-5
                engine = "scipy %s (analytic gradient)" % optmethod
        elif optimizer == "nlm":
            res = optimize.minimize(fun, x0, jac=jac, method="BFGS", options=dict(gtol=1e-9, maxiter=10000))
            x, ok = res.x, bool(res.success) or float(np.max(np.abs(jac(res.x)))) < 1e-5
            engine = "scipy BFGS (stand-in for nlm)"
        elif optimizer in ("uobyqa", "newuoa", "bobyqa", "nloptr"):
            try:
                res = optimize.minimize(fun, x0, method="COBYQA", options=dict(final_tr_radius=1e-10, maxiter=100000))
                engine = "scipy COBYQA (stand-in for %s)" % optimizer
            except Exception:  # pragma: no cover - scipy without COBYQA
                res = optimize.minimize(fun, x0, method="Powell", options=dict(xtol=1e-10, ftol=1e-14, maxiter=100000))
                engine = "scipy Powell (stand-in for %s)" % optimizer
            x, ok = res.x, bool(res.success)
        elif optimizer == "subplex":
            x, ok = _simplex(fun, x0)
            engine = "scipy Nelder-Mead (stand-in for subplex)"
        else:
            raise NotImplementedError("optimizer='%s' is not ported." % optimizer)
        gn = float(np.max(np.abs(jac(x))))
        if not ok:
            raise ValueError("Optimizer (%s) did not achieve convergence." % optimizer)
        return embed(x), dict(converged=True, gnorm=gn, nfree=len(fr), optimizer=optimizer, engine=engine)


def _simplex(fun, x0):
    """Nelder-Mead to a tight tolerance (restarted once)."""
    from scipy import optimize

    x = np.asarray(x0, dtype=float)
    ok = False
    for _ in range(3):
        res = optimize.minimize(fun, x, method="Nelder-Mead",
                                options=dict(xatol=1e-10, fatol=1e-13, maxiter=40000, maxfev=40000, adaptive=True))
        x, ok = res.x, bool(res.success)
    return x, ok
