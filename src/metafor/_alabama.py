# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of constrOptim.nl() (with its inequality-only helper adpbar()) and of auglag() (with its
# inequality-only helper auglag2()) from the R package alabama, version 2025.1.0, by Ravi Varadhan.  alabama is
# licensed "GPL (>= 2)".  The inner optimiser calls are R's optim(method = "BFGS" or "Nelder-Mead") as translated in
# _selmodel.py; the numerical gradient and Jacobian are those of numDeriv::grad / numDeriv::jacobian with
# method = "simple" (forward difference, eps = 1e-4).
"""R: alabama::constrOptim.nl() and alabama::auglag() for the case selmodel(type="stepcon") needs, a nonlinear
inequality constraint ``hin(par) >= 0`` and no equality constraint.

Not translated: equality constraints (``heq``), the inner method "nlminb" of auglag(), the optim methods other than
BFGS and Nelder-Mead, and the trace output (``control.outer$trace`` is accepted and ignored).
"""

import math

import numpy as np

_EPS = np.finfo(float).eps


class AlabamaNotImplemented(NotImplementedError):
    pass


def _grad_simple(func, x, eps=1e-4):
    """numDeriv::grad(func, x, method = "simple")."""
    x = np.asarray(x, float)
    f = func(x)
    df = np.empty(len(x))
    for i in range(len(x)):
        dx = x.copy()
        dx[i] = dx[i] + eps
        df[i] = (func(dx) - f) / eps
    return df


def _jacobian_simple(func, x, eps=1e-4):
    """numDeriv::jacobian(func, x, method = "simple"): rows = outputs of func."""
    x = np.asarray(x, float)
    f = np.atleast_1d(np.asarray(func(x), float))
    df = np.empty((len(f), len(x)))
    for i in range(len(x)):
        dx = x.copy()
        dx[i] = dx[i] + eps
        df[:, i] = (np.atleast_1d(np.asarray(func(dx), float)) - f) / eps
    return df


_OUTER_DEFAULT_CONSTR = dict(mu0=0.01, sig0=10.0, eps=1e-07, itmax=50, method="BFGS", trace=True, NMinit=False)
_OUTER_DEFAULT_AUGLAG = dict(lam0=10.0, sig0=100.0, eps=1e-07, itmax=50, method="BFGS", trace=True, NMinit=False,
                             ilack_max=6, i_scale=1.0, e_scale=1.0, kkt2_check=True)
_OPTIM_DEFAULT = dict(trace=0, fnscale=1.0, parscale=1.0, ndeps=0.001, maxit=100, abstol=-math.inf,
                      reltol=math.sqrt(_EPS), alpha=1.0, beta=0.5, gamma=2.0, REPORT=10, type=1, lmm=5, factr=1e7,
                      pgtol=0.0, tmax=10, temp=10)


def _merge(default, new, what):
    out = dict(default)
    for k, v in (new or {}).items():
        kk = str(k).replace(".", "_")
        if kk not in default and what == "outer":
            continue
        out[kk] = v
    return out


def _optim(method, fn, gr, par, ctrl):
    """optim(par, fn, gr, method, control) for the translated methods; counts as optim returns them."""
    from ._selmodel import NotImplementedInPort, _sel_optim_bfgs, _sel_optim_nm
    unknown = [k for k in ("fnscale", "parscale") if (ctrl.get(k) not in (1, 1.0, None))]
    unknown += [k for k in ("type", "lmm", "factr", "pgtol", "temp", "tmax") if k in ctrl and ctrl[k] != _OPTIM_DEFAULT[k]]
    if unknown:
        raise NotImplementedInPort("optim control argument(s) not implemented: " + ", ".join(sorted(unknown)))
    if method == "BFGS":
        r = _sel_optim_bfgs(fn, par, maxit=int(ctrl["maxit"]), reltol=float(ctrl["reltol"]), abstol=float(ctrl["abstol"]),
                            ndeps=float(ctrl["ndeps"]), gr=gr)
    elif method == "Nelder-Mead":
        r = _sel_optim_nm(fn, par, maxit=int(ctrl["maxit"]), reltol=float(ctrl["reltol"]), abstol=float(ctrl["abstol"]),
                          alpha=float(ctrl["alpha"]), beta=float(ctrl["beta"]), gamma=float(ctrl["gamma"]))
    else:
        raise NotImplementedInPort("Only optim(method='BFGS' or 'Nelder-Mead') is available as the inner method.")
    return r


def _counts(r):
    c = r["counts"]
    return (c[0] or 0), (c[1] or 0)


def constroptim_nl(par, fn, hin, hin_jac=None, control_outer=None, control_optim=None):
    """R: alabama::constrOptim.nl(par, fn, hin = hin, control.outer, control.optim) with no heq: adpbar().
    Returns dict(par, value, counts, convergence, message, outer_iterations, barrier_value)."""
    outer = _merge(_OUTER_DEFAULT_CONSTR, control_outer, "outer")
    optc = _merge(_OPTIM_DEFAULT, control_optim, "optim")
    gr = lambda p: _grad_simple(fn, p)
    if hin_jac is None:
        hin_jac = lambda p: _jacobian_simple(hin, p)
    mu = float(outer["mu0"])
    eps = float(outer["eps"])
    itmax = int(outer["itmax"])
    method = outer["method"]
    NMinit = bool(outer["NMinit"])
    if optc.get("fnscale") is not None and optc["fnscale"] < 0:
        mu = -mu
    theta = np.asarray(par, float).copy()

    def R(th, th_old):
        gi = np.atleast_1d(np.asarray(hin(th), float))
        if np.any(gi < 0):
            return math.nan
        gi_old = np.atleast_1d(np.asarray(hin(th_old), float))
        with np.errstate(divide="ignore", invalid="ignore"):
            bar = float(np.sum(gi_old * np.log(gi) - hin_jac(th_old) @ th))
        if not math.isfinite(bar):
            bar = -math.inf
        return fn(th) - mu * bar

    def dR(th, th_old):
        gi = np.atleast_1d(np.asarray(hin(th), float))
        gi_old = np.atleast_1d(np.asarray(hin(th_old), float))
        hi = hin_jac(th_old)
        # R: colSums(hi * gi.old / gi - hi): gi.old / gi is recycled down the columns (one value per constraint)
        with np.errstate(divide="ignore", invalid="ignore"):
            dbar = np.sum(hi * gi_old[:, None] / gi[:, None] - hi, axis=0)
        return gr(th) - mu * dbar

    if np.any(np.atleast_1d(hin(theta)) <= 0):
        raise ValueError("initial value not feasible")
    obj = fn(theta)
    r = R(theta, theta)
    feval = geval = 0
    h0 = np.atleast_1d(np.asarray(hin(theta), float))
    mu = mu * float(np.min(h0))
    if abs(mu) < 1e-10:
        mu = 1e-04 * float(np.sign(mu))
    a = None
    obj_old = obj
    i = 0
    for i in range(1, itmax + 1):
        obj_old = obj
        r_old = r
        theta_old = theta.copy()
        fun = lambda th, to=theta_old: R(th, to)
        grad = lambda th, to=theta_old: dR(th, to)
        if NMinit and i == 1:
            a = _optim("Nelder-Mead", fun, grad, theta_old, optc)
        else:
            a = _optim(method, fun, grad, theta_old, optc)
        r = a["value"]
        if math.isfinite(r) and math.isfinite(r_old) and abs(r - r_old) < eps:
            break
        theta = np.asarray(a["par"], float)
        h0 = np.atleast_1d(np.asarray(hin(theta), float))
        f1, g1 = _counts(a)
        feval += f1
        if (not NMinit) or i > 1:
            geval += g1
        obj = fn(theta)
        if obj * np.sign(mu) > obj_old * np.sign(mu):
            break
    a = dict(a)
    a["message"] = None
    if i == itmax:
        a["convergence"] = 7
        a["message"] = "Barrier algorithm ran out of iterations and did not converge"
    if mu > 0 and obj > obj_old:
        a["convergence"] = 11
        a["message"] = "Objective function increased at outer iteration %d" % i
    if mu < 0 and obj < obj_old:
        a["convergence"] = 11
        a["message"] = "Objective function decreased at outer iteration %d" % i
    a["outer_iterations"] = i
    a["barrier_value"] = a["value"]
    a["value"] = fn(np.asarray(a["par"], float))
    a["barrier_value"] = a["barrier_value"] - a["value"]
    a["counts"] = (feval, geval)
    return a


def auglag(par, fn, hin, hin_jac=None, control_outer=None, control_optim=None):
    """R: alabama::auglag(par, fn, hin = hin, control.outer, control.optim) with no heq: auglag2().
    Returns dict(par, value, counts, convergence, message, outer_iterations, lambda_, sigma, ineq)."""
    outer = _merge(_OUTER_DEFAULT_AUGLAG, control_outer, "outer")
    optc = _merge(_OPTIM_DEFAULT, control_optim, "optim")
    if outer["method"] == "nlminb":
        raise AlabamaNotImplemented("auglag(control.outer = list(method = 'nlminb')) is not translated.")
    i_scale = float(outer["i_scale"])
    gr = lambda p: _grad_simple(fn, p)
    hin_s = lambda p: np.atleast_1d(np.asarray(hin(p), float)) / i_scale
    if hin_jac is None:
        hin_jac_s = lambda p: _jacobian_simple(hin_s, p)
    else:
        hin_jac_s = lambda p: hin_jac(p) / i_scale
    sig = float(outer["sig0"])
    lam0 = float(outer["lam0"])
    eps = float(outer["eps"])
    itmax = int(outer["itmax"])
    ilack_max = int(outer["ilack_max"])
    method = outer["method"]
    NMinit = bool(outer["NMinit"])
    pfact = -1.0 if (optc.get("fnscale") is not None and optc["fnscale"] < 0) else 1.0
    par = np.asarray(par, float).copy()
    state = {"lam": None, "sig": None}

    def _d0(p):
        h0 = hin_s(p)
        d0 = h0.copy()
        inactive = h0 > state["lam"][:len(h0)] / state["sig"]
        d0[inactive] = state["lam"][inactive] / state["sig"]
        return h0, d0

    def fun(p):
        _, d0 = _d0(p)
        lam = state["lam"]
        return fn(p) - pfact * np.sum(lam * d0) + pfact * state["sig"] / 2 * np.sum(d0 * d0)

    def gradient(p):
        h0 = hin_s(p)
        lam = state["lam"]
        d0 = h0.copy()
        active = h0 <= lam[:len(h0)] / state["sig"]
        ij = hin_jac_s(p)[active, :]
        return gr(p) - pfact * np.sum(lam[active][:, None] * ij, axis=0) + pfact * state["sig"] * (ij.T @ d0[active])

    h0 = hin_s(par)
    state["lam"] = np.full(len(h0), lam0)
    state["sig"] = sig
    h0, d0 = _d0(par)
    dmax = float(np.max(np.abs(d0)))
    obj = fn(par)
    r = obj
    feval = geval = 0
    ilack = 0
    Kprev = dmax
    with np.errstate(divide="ignore"):
        sig0 = sig / Kprev if Kprev != 0 else math.inf
    if math.isinf(sig0):
        sig0 = 1.0
    sig = sig0
    state["sig"] = sig
    K = math.inf
    a = None
    i = 0
    for i in range(1, itmax + 1):
        par_old = par.copy()
        r_old = r
        if NMinit and i == 1:
            a = _optim("Nelder-Mead", fun, None, par, optc)
        else:
            if sig > 1e5:
                optc = dict(optc, reltol=1e-10)
            a = _optim(method, fun, gradient, par, optc)
            r = a["value"]
            f1, g1 = _counts(a)
            feval += f1
            geval += g1
        par = np.asarray(a["par"], float)
        h0, d0 = _d0(par)
        K = float(np.max(np.abs(d0)))
        if K <= Kprev / 4:
            state["lam"] = state["lam"] - d0 * sig
            Kprev = K
        else:
            sig = 10 * sig
            state["sig"] = sig
        obj = fn(par)
        pconv = float(np.max(np.abs(par - par_old)))
        ilack = ilack + 1 if pconv < eps else 0
        if (math.isfinite(r) and math.isfinite(r_old) and abs(r - r_old) < eps and K < eps) or ilack >= ilack_max:
            break
    a = dict(a)
    a["message"] = None
    if i == itmax:
        a["convergence"] = 7
        a["message"] = "ALABaMA ran out of iterations and did not converge"
    elif K > eps:
        a["convergence"] = 9
        a["message"] = "Convergence due to lack of progress in parameter updates"
    a["outer_iterations"] = i
    a["lambda_"] = state["lam"]
    a["sigma"] = sig
    a["value"] = fn(np.asarray(a["par"], float))
    a["ineq"] = hin_s(np.asarray(a["par"], float)) * i_scale
    a["counts"] = (feval, geval)
    return a
