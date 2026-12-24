# SPDX-License-Identifier: GPL-2.0-only
#
# Translation of solnp() and its helpers (.subnp, .solnpctrl, .checkpars, .checkfun, .checkineq, .checkeq,
# .safefunx, .vnorm) from the R package Rsolnp, version 2.0.1, by Alexios Galanos and Stefan Theussl, based on the
# SOLNP Matlab code by Yinyu Ye (Stanford University).  Rsolnp is licensed under GPL-2 (its DESCRIPTION says
# "GPL-2", without "or later"), so this one module carries GPL-2.0-only.  See NOTICE and
# src/metafor/PROVENANCE.md, section "Rsolnp".
"""R: Rsolnp::solnp() -- the SQP / augmented-Lagrangian method of Ye (1987) as used by selmodel(type="stepcon").

The R code is translated line by line (1-based R indices become 0-based here), including R's reuse of ``ob`` in the
first gradient loop of ``.subnp`` (PYFIX18).  Linear algebra uses numpy: ``chol``/``solve`` as R (LAPACK),
``qr.solve`` as a least-squares solve with R's rank check (tolerance 1e-7), so results can differ from R in the last
bits; on the problems checked they agree to about 1e-8 or better in the parameters (see
tests/port/test_pyfix17_stepcon.py and test_pyfix18.py).  R's own solnp results change with the BLAS R is linked to
(vecLib or the reference BLAS) wherever the objective is flat; see COMPATIBILITY.md.

Since 19 December 2026 the linear algebra of ``.subnp`` is done in R's own arithmetic where the package's R-order switch is on
(``_mv_optim._R_LINALG``: macOS arm64 with Accelerate by default, ``METAFOR_MV_RLINALG=0`` opts out) and inside
``rma_uni._r_linalg_scope()``: ``%*%`` left to right through the BLAS R loads, ``chol()`` and ``solve()`` as reference LAPACK does them
(with ``solve()``'s reciprocal-condition check), ``qr.solve()`` through LINPACK ``dqrdc2`` / ``dqrcf``, ``.vnorm`` with R's ``sum()`` and
``^``.  There the iterates are R's (vecLib) bit for bit on the cases traced (tests/port/test_solnp_r_order.py); everywhere else the numpy
arithmetic described above runs unchanged.
"""

import math
import warnings
from ._warn import MetaforWarning

import numpy as np

_EPS = 2.220446049250313e-16
_XMAX = 1.7976931348623157e308


class _SolveError(Exception):
    pass


def _vnorm(x):
    x = np.ravel(np.asarray(x, float))
    return math.sqrt(float(np.sum(x * x)))


def _qr_solve(A, b):
    """R: qr.solve(A, b) (least squares; error "singular matrix 'a' in solve" when rank < ncol)."""
    A = np.atleast_2d(np.asarray(A, float))
    b = np.asarray(b, float).reshape(A.shape[0], -1)
    if not np.all(np.isfinite(A)) or not np.all(np.isfinite(b)):
        raise _SolveError("NA/NaN/Inf in foreign function call")
    if A.shape[1] > A.shape[0]:
        raise _SolveError("singular matrix 'a' in solve")
    q, r = np.linalg.qr(A, mode="reduced")
    cn = np.sqrt(np.sum(A * A, axis=0))
    # LINPACK dqrdc2 (tol = 1e-7): a column whose norm after removing the earlier columns is below 1e-7 times
    # its original norm is deficient, and qr.solve() then stops
    if np.any(np.abs(np.diag(r)) < 1e-7 * np.where(cn > 0, cn, 1.0)) or np.any(cn == 0):
        raise _SolveError("singular matrix 'a' in solve")
    x, *_ = np.linalg.lstsq(A, b, rcond=None)
    return x


# ---------------------------------------------------------------------------------------------------------------
# R's own arithmetic for the linear algebra of .subnp (19 December 2026): used where the package's R-order switch is on
# (_mv_optim._R_LINALG: macOS arm64 with Accelerate by default) and inside rma_uni._r_linalg_scope(); the numpy
# arithmetic above and below is unchanged everywhere else.
# ---------------------------------------------------------------------------------------------------------------

def _r_order():
    from . import _mv_optim as _mvo
    from .rma_uni import _R_ORDER
    return bool(_R_ORDER[0] or _mvo._R_LINALG)


def _col(v):
    return np.asarray(v, float).reshape(-1, 1)


def _rmm(*ms):
    """R: m1 %*% m2 %*% ... left to right (1-d arrays are column vectors)."""
    from . import _mvlinalg as _ml
    out = np.asarray(ms[0], float)
    if out.ndim == 1:
        out = out.reshape(-1, 1)
    for m in ms[1:]:
        m = np.asarray(m, float)
        out = _ml.mm(out, m.reshape(-1, 1) if m.ndim == 1 else m)
    return out


def _rt(a):
    """R: t(a) (a 1-d array is a column vector, its transpose a 1 x n matrix)."""
    a = np.asarray(a, float)
    return np.ascontiguousarray(a.reshape(1, -1) if a.ndim == 1 else a.T)


def _rvnorm(x):
    """Rsolnp .vnorm: sum((x)^2)^(1/2) with R's sum() and R's ^ (libm pow)."""
    s = 0.0
    for v in np.ravel(np.asarray(x, float)).tolist():
        s += v * v
    return math.pow(s, 0.5)


def _r_chol(M):
    """R: chol(M) (upper factor, reference LAPACK DPOTRF)."""
    from . import _mvlinalg as _ml
    try:
        return _ml.chol(M)
    except _ml.RLinAlgError:
        raise np.linalg.LinAlgError


def _r_solve(A, B=None):
    """R: solve(A) / solve(A, B) (DGESV; error when exactly singular or when the reciprocal condition number is below
    .Machine$double.eps, as La_solve checks)."""
    from . import _mvlinalg as _ml
    from scipy.linalg import lapack, lu_factor
    A = np.asarray(A, float)
    if not np.all(np.isfinite(A)):
        raise np.linalg.LinAlgError
    try:
        out = _ml.solve(A, np.eye(A.shape[0]) if B is None else _col(B))
    except _ml.RLinAlgError:
        raise np.linalg.LinAlgError
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        lu, _ = lu_factor(A)
    rc = lapack.dgecon(lu, np.linalg.norm(A, 1), norm="1")[0]
    if rc < _EPS:
        raise np.linalg.LinAlgError
    return out


def _r_qr_solve(A, b):
    """R: qr.solve(A, b): qr() = LINPACK dqrdc2 (tol 1e-7), rank check, qr.coef() = dqrcf."""
    from . import _rlinalg as _rl
    from . import _mvlinalg as _ml
    A = np.atleast_2d(np.asarray(A, float))
    b = np.asarray(b, float).reshape(A.shape[0], -1)
    if not np.all(np.isfinite(A)) or not np.all(np.isfinite(b)):
        raise _SolveError("NA/NaN/Inf in foreign function call")
    n, pc = A.shape
    if pc > n:
        raise _SolveError("singular matrix 'a' in solve")
    with _rl.r_alloc_alignment(_ml._lib is not None):
        qr = _rl._ralloc(A)
        qraux, jpvt, rank = _rl.dqrdc2(qr, 1e-7)
        if rank != min(n, pc):
            raise _SolveError("singular matrix 'a' in solve")
        try:
            coef = _rl.dqrcf(qr, qraux, rank, _rl._ralloc(b))
        except ValueError:
            raise _SolveError("exact singularity in 'qr.coef'")
    res = np.zeros((pc, b.shape[1]))
    res[jpvt[:rank], :] = coef
    return res


def solnp_ctrl(control):
    ctl = dict(rho=1.0, outer_iter=400, inner_iter=800, delta=1e-07, tol=1e-08, trace=1)
    if control:
        low = {str(k).lower(): v for k, v in dict(control).items()}
        for key, nm in (("rho", "rho"), ("outer.iter", "outer_iter"), ("inner.iter", "inner_iter"),
                        ("delta", "delta"), ("tol", "tol"), ("trace", "trace")):
            if key in low:
                ctl[nm] = float(low[key])
    return ctl


def solnp(pars, fun, eqfun=None, eqB=None, ineqfun=None, ineqLB=None, ineqUB=None, LB=None, UB=None, control=None):
    """R: Rsolnp::solnp(pars, fun, eqfun, eqB, ineqfun, ineqLB, ineqUB, LB, UB, control).

    Returns dict(pars, convergence, values, lagrange, hessian, ineqx0, nfuneval, outer_iter)."""
    pars = np.asarray(pars, float).copy()
    _vnorm = _rvnorm if _r_order() else globals()["_vnorm"]
    st = dict(nfn=0, errors=0)
    np_ = len(pars)
    ind = [0] * 11            # R's ind[1..11] -> ind[0..10]
    ind[0] = np_
    # .checkpars
    if LB is not None:
        LB = np.asarray(LB, float)
        if len(LB) != np_:
            raise ValueError("\nsolnp-->error: LB length not equal to parameter length\n")
        if UB is None:
            UB = np.full(len(LB), _XMAX / 2)
    if UB is not None:
        UB = np.asarray(UB, float)
        if len(UB) != np_:
            raise ValueError("\nsolnp-->error: UB length not equal to parameter length\n")
        if LB is None:
            LB = np.full(len(UB), -_XMAX / 2)
    if UB is not None and np.any(LB > UB):
        raise ValueError("\nsolnp-->error: UB must be greater than LB\n")
    if LB is not None or UB is not None:
        ind[9] = 1

    def safefunx(x):
        v = float(np.ravel(fun(np.array(x, float)))[0])
        if not math.isfinite(v):
            rv = "NaN" if v != v else ("Inf" if v > 0 else "-Inf")
            warnings.warn("\nsolnp-->warning: %s detected in function call...check your function\n" % rv, MetaforWarning)
            v = 1e24
        return v

    funv = float(np.ravel(fun(pars.copy()))[0])        # .checkfun
    st["nfn"] += 1

    if ineqfun is not None:
        ineqv = np.atleast_1d(np.asarray(ineqfun(pars.copy()), float))
        if ineqLB is None:
            raise ValueError("\nsolnp-->error: inequality function given without lower bounds\n")
        if ineqUB is None:
            raise ValueError("\nsolnp-->error: inequality function given without upper bounds\n")
        ineqLB = np.atleast_1d(np.asarray(ineqLB, float))
        ineqUB = np.atleast_1d(np.asarray(ineqUB, float))
        if len(ineqLB) != len(ineqv) or len(ineqUB) != len(ineqv):
            raise ValueError("\nsolnp-->error: inequality function returns vector of different length to\n\t\t\t\t\t\t\tinequality lower bounds\n")
        if np.any(ineqLB > ineqUB):
            raise ValueError("\nsolnp-->error: ineqUB must be greater than ineqLB\n")
        ind[3] = 1
        nineq = len(ineqLB)
        ind[4] = nineq
        lbx = np.where(np.isfinite(ineqLB), ineqLB, -1e10)
        ubx = np.where(np.isfinite(ineqUB), ineqUB, 1e10)
        ineqx0 = (lbx + ubx) / 2

        def ineqf(x):
            return np.atleast_1d(np.asarray(ineqfun(np.array(x, float)), float))
    else:
        ineqv = np.zeros(0)
        nineq = 0
        ineqx0 = np.zeros(0)
        ineqLB = ineqUB = None

        def ineqf(x):
            return np.zeros(0)

    if eqfun is not None:
        eqB = np.atleast_1d(np.asarray(eqB, float))
        eqv = np.atleast_1d(np.asarray(eqfun(pars.copy()), float)) - eqB
        if len(eqv) != len(eqB):
            raise ValueError("\nsolnp-->error: equality function returns vector of different length\n\t\t\t\t\t\tto equality value\n")
        ind[6] = 1
        neq = len(eqB)
        ind[7] = neq

        def eqf(x):
            return np.atleast_1d(np.asarray(eqfun(np.array(x, float)), float)) - eqB
    else:
        eqv = np.zeros(0)
        neq = 0

        def eqf(x):
            return np.zeros(0)

    if ind[9] or ind[3]:
        ind[10] = 1
    rows = []
    if ineqLB is not None:
        rows.append(np.column_stack([ineqLB, ineqUB]))
    if LB is not None:
        rows.append(np.column_stack([LB, UB]))
    pb = np.vstack(rows) if rows else np.zeros((0, 2))
    ctl = solnp_ctrl(control)
    rho, maxit, minit, delta, tol = ctl["rho"], ctl["outer_iter"], ctl["inner_iter"], ctl["delta"], ctl["tol"]
    tc = nineq + neq
    j = funv
    jh = [funv]
    tt = np.zeros(3)
    if tc > 0:
        lam = np.zeros(tc)
        constraint = np.r_[eqv, ineqv]
        if ind[3]:
            cineq = constraint[neq:tc]
            testmin = np.minimum(cineq - ineqLB, ineqUB - cineq)
            if np.all(testmin > 0):
                ineqx0 = cineq.copy()
            constraint[neq:tc] = cineq - ineqx0
        tt[1] = _vnorm(constraint)
        if max(tt[1] - 10 * tol, nineq) <= 0:
            rho = 0.0
    else:
        lam = np.zeros(0)
    p = np.r_[ineqx0, pars]
    hessv = np.eye(np_ + nineq)
    mu = float(np_)
    it = 0
    ob = np.r_[funv, eqv, ineqv]
    while it < maxit:
        it += 1
        sub_ctrl = (rho, minit, delta, tol)
        if ind[6]:
            vscale = np.r_[ob[0], np.ones(neq) * np.max(np.abs(ob[1:neq + 1]))]
        else:
            vscale = np.array([1.0])
        if not ind[10]:
            vscale = np.r_[vscale, p]
        else:
            vscale = np.r_[vscale, np.ones(len(p))]
        vscale = np.minimum(np.maximum(np.abs(vscale), tol), 1 / tol)
        res = _subnp(p, lam, ob, hessv, mu, vscale, sub_ctrl, ind, pb, safefunx, eqf, ineqf, st)
        if st["errors"] == 1:
            maxit = it
        p, lam, hessv, mu = res["p"], res["y"], res["hessv"], res["lambda"]
        temp = p[nineq:nineq + np_]
        funv = safefunx(temp)
        st["nfn"] += 1
        eqv = eqf(temp)
        ineqv = ineqf(temp)
        ob = np.r_[funv, eqv, ineqv]
        tt[0] = (j - ob[0]) / max(abs(ob[0]), 1)
        j = ob[0]
        if tc > 0:
            constraint = ob[1:tc + 1].copy()
            if ind[3]:
                cin = constraint[neq:tc]
                tempv = np.r_[cin - pb[:nineq, 0], pb[:nineq, 1] - cin]
                if np.min(tempv) > 0:
                    p[:nineq] = cin
                constraint[neq:tc] = cin - p[:nineq]
            tt[2] = _vnorm(constraint)
            if tt[2] < 10 * tol:
                rho = 0.0
                mu = min(mu, tol)
            if tt[2] < 5 * tt[1]:
                rho = rho / 5
            if tt[2] > 10 * tt[1]:
                rho = 5 * max(rho, math.sqrt(tol))
            if max(tol + tt[0], tt[1] - tt[2]) <= 0:
                lam = 0.0
                hessv = np.diag(np.diag(hessv))
            tt[1] = tt[2]
        if _vnorm([tt[0], tt[1]]) <= tol:
            maxit = it
        jh.append(j)
    if ind[3]:
        ineqx0 = p[:nineq]
    p = p[nineq:nineq + np_]
    if st["errors"] == 1:
        convergence = 2
    elif _vnorm([tt[0], tt[1]]) <= tol:
        convergence = 0
    else:
        convergence = 1
    return dict(pars=np.array(p, float), convergence=convergence, values=np.array(jh, float), lagrange=lam,
                hessian=hessv, ineqx0=ineqx0, nfuneval=st["nfn"], outer_iter=it, vscale=vscale)


def _subnp(pars, yy, ob, hessv, lam, vscale, ctrl, ind, pb, safefunx, eqf, ineqf, st):
    rho, maxit, delta, tol = ctrl
    maxit = int(maxit)
    ro = _r_order()   # R's own arithmetic for the linear algebra (see _rmm, _r_chol, _r_solve, _r_qr_solve)
    _vnorm = _rvnorm if ro else globals()["_vnorm"]
    neq, nineq, np_ = ind[7], ind[4], ind[0]
    ch = 1
    alp = [0.0, 0.0, 0.0]
    nc = neq + nineq
    npic = np_ + nineq
    p0 = np.array(pars, float).copy()
    pb = np.array(pb, float).copy()
    sob = [0.0, 0.0, 0.0]
    sc = [0.0, 0.0]
    yy = np.atleast_1d(np.asarray(yy, float)).copy()
    ob = np.asarray(ob, float) / vscale[:nc + 1]
    vsp = vscale[neq + 1:nc + np_ + 1]          # R: vscale[(neq+2):(nc+np+1)]
    vsx = vscale[nc + 1:nc + np_ + 1]           # R: vscale[(nc+2):(nc+np+1)]
    p0 = p0 / vsp
    mm = None
    if ind[10]:
        mm = nineq if not ind[9] else npic
        vv = vscale[neq + 1:neq + mm + 1]
        pb = pb / np.column_stack([vv, vv])
    if nc > 0:
        yy = vscale[1:nc + 1] * yy / vscale[0]
    hessv = hessv * np.outer(vsp, vsp) / vscale[0]
    j = ob[0]
    if ind[3]:
        if not ind[6]:
            a = np.hstack([-np.eye(nineq), np.zeros((nineq, np_))])
        else:
            a = np.vstack([np.hstack([np.zeros((neq, nineq)), np.zeros((neq, np_))]),
                           np.hstack([-np.eye(nineq), np.zeros((nineq, np_))])])
    if ind[6] and not ind[3]:
        a = np.zeros((neq, np_))
    if not ind[6] and not ind[3]:
        a = np.zeros((1, np_))
    g = np.zeros(npic)
    p = p0[:npic].copy()
    b = None

    def evalob(x):
        tmpv = x[nineq:npic] * vsx
        funv = safefunx(tmpv)
        eqv = eqf(tmpv)
        ineqv = ineqf(tmpv)
        st["nfn"] += 1
        return np.r_[funv, eqv, ineqv] / vscale[:nc + 1]

    def fail(pp, y):
        pp = pp * vsp
        if nc > 0:
            y = 0.0
        h = vscale[0] * hessv / np.outer(vsp, vsp)
        st["errors"] = 1
        return dict(p=pp, y=y, hessv=h, lambda_=lam)

    if nc > 0:
        constraint = ob[1:nc + 1].copy()
        for i in range(np_):
            p0[nineq + i] = p0[nineq + i] + delta
            # R assigns this evaluation to `ob` itself, so after the loop `ob` holds the LAST perturbed
            # evaluation; when ch stays -1 below (constraints already met), R does not re-evaluate and the inner
            # loop starts from that perturbed `ob` (j = its objective).  Kept as R does it.
            ob = evalob(p0)
            g[nineq + i] = (ob[0] - j) / delta
            a[:, nineq + i] = (ob[1:nc + 1] - constraint) / delta
            p0[nineq + i] = p0[nineq + i] - delta
        if ind[3]:
            constraint[neq:neq + nineq] = constraint[neq:neq + nineq] - p0[:nineq]
        b = (_rmm(a, p0)[:, 0] if ro else a @ p0) - constraint
        ch = -1
        alp[0] = tol - float(np.max(np.abs(constraint)))
        if alp[0] <= 0:
            ch = 1
            if not ind[10]:
                if ro:
                    p0 = p0 - _rmm(_rt(a), _r_solve(_rmm(a, _rt(a)), constraint))[:, 0]
                else:
                    p0 = p0 - a.T @ np.linalg.solve(a @ a.T, constraint)
                alp[0] = 1
        if alp[0] <= 0:
            p0 = np.r_[p0, 1.0]
            a = np.hstack([a, -constraint.reshape(-1, 1)])
            cx = np.r_[np.zeros(npic), 1.0]
            dx = np.ones(npic + 1)
            go = 1.0
            minit = 0
            while go >= tol:
                minit += 1
                gap = np.column_stack([p0[:mm] - pb[:, 0], pb[:, 1] - p0[:mm]])
                gap = np.sort(gap, axis=1)
                dx[:mm] = gap[:, 0]
                dx[npic] = p0[npic]
                if not ind[9]:
                    dx[mm:npic] = max(np.max(dx[:mm]), 100.0)
                try:
                    if ro:
                        y = _r_qr_solve(_rt(_rmm(a, np.diag(dx))), dx * cx).ravel()
                    else:
                        y = _qr_solve((a * dx[None, :]).T, dx * cx).ravel()
                except _SolveError:
                    r = fail(p0[:npic], 0.0)
                    r["lambda"] = r.pop("lambda_")
                    return r
                v = dx * (dx * (cx - (_rmm(_rt(a), y)[:, 0] if ro else a.T @ y)))
                if v[npic] > 0:
                    z = p0[npic] / v[npic]
                    for i in range(mm):
                        if v[i] < 0:
                            z = min(z, -(pb[i, 1] - p0[i]) / v[i])
                        elif v[i] > 0:
                            z = min(z, (p0[i] - pb[i, 0]) / v[i])
                    if z >= p0[npic] / v[npic]:
                        p0 = p0 - z * v
                    else:
                        p0 = p0 - 0.9 * z * v
                    go = p0[npic]
                    if minit >= 10:
                        go = 0.0
                else:
                    go = 0.0
                    minit = 10
            a = a[:, :npic].copy()
            b = _rmm(a, p0[:npic])[:, 0] if ro else a @ p0[:npic]
    p = p0[:npic].copy()
    y = 0.0
    if ch > 0:
        ob = evalob(p)
    j = ob[0]
    ob = ob.copy()
    if ind[3]:
        ob[neq + 1:nc + 1] = ob[neq + 1:nc + 1] - p[:nineq]
    if nc > 0:
        if ro:
            ob[1:nc + 1] = ob[1:nc + 1] - _rmm(a, p)[:, 0] + b
            vn = _vnorm(ob[1:nc + 1])
            j = ob[0] - float(_rmm(_rt(yy), ob[1:nc + 1])[0, 0]) + rho * (vn * vn)
        else:
            ob[1:nc + 1] = ob[1:nc + 1] - a @ p + b
            j = ob[0] - float(yy @ ob[1:nc + 1]) + rho * _vnorm(ob[1:nc + 1]) ** 2

    def aug(obv, x):
        obv = obv.copy()
        if ind[3]:
            obv[neq + 1:nc + 1] = obv[neq + 1:nc + 1] - x[:nineq]
        if nc > 0 and ro:
            obv[1:nc + 1] = obv[1:nc + 1] - _rmm(a, x)[:, 0] + b
            vn = _vnorm(obv[1:nc + 1])
            return obv, obv[0] - float(_rmm(_rt(yy), obv[1:nc + 1])[0, 0]) + rho * (vn * vn)
        if nc > 0:
            obv[1:nc + 1] = obv[1:nc + 1] - a @ x + b
            return obv, obv[0] - float(yy @ obv[1:nc + 1]) + rho * _vnorm(obv[1:nc + 1]) ** 2
        return obv, obv[0]

    minit = 0
    yg = None
    sx = None
    reduce = 0.0
    while minit < maxit:
        minit += 1
        if ch > 0:
            for i in range(np_):
                p[nineq + i] = p[nineq + i] + delta
                obm = evalob(p)
                _, obm_v = aug(obm, p)
                g[nineq + i] = (obm_v - j) / delta
                p[nineq + i] = p[nineq + i] - delta
            if ind[3]:
                g[:nineq] = 0.0
        if minit > 1:
            yg = g - yg
            sx = p - sx
            if ro:
                sc[0] = float(_rmm(_rt(sx), hessv, sx)[0, 0])
                sc[1] = float(_rmm(_rt(sx), yg)[0, 0])
            else:
                sc[0] = float(sx @ hessv @ sx)
                sc[1] = float(sx @ yg)
            if sc[0] * sc[1] > 0:
                sx = _rmm(hessv, sx)[:, 0] if ro else hessv @ sx
                hessv = hessv - np.outer(sx, sx) / sc[0] + np.outer(yg, yg) / sc[1]
        dx = 0.01 * np.ones(npic)
        if ind[10]:
            gap = np.column_stack([p[:mm] - pb[:, 0], pb[:, 1] - p[:mm]])
            gap = np.sort(gap, axis=1)
            gap = gap[:, 0] + math.sqrt(_EPS) * np.ones(mm)
            dx[:mm] = 1.0 / gap
            if not ind[9]:
                dx[mm:npic] = min(np.min(dx[:mm]), 0.01)
        go = -1.0
        lam = lam / 10
        while go <= 0:
            try:
                M = hessv + lam * np.diag(dx * dx)
                if not np.all(np.isfinite(M)):
                    raise np.linalg.LinAlgError
                cz = _r_chol(M) if ro else np.linalg.cholesky(M).T          # R: chol() returns the upper factor
            except np.linalg.LinAlgError:
                r = fail(p, y)
                r["lambda"] = r.pop("lambda_")
                return r
            try:
                cz = _r_solve(cz) if ro else np.linalg.solve(cz, np.eye(npic))
            except np.linalg.LinAlgError:
                r = fail(p, y)
                r["lambda"] = r.pop("lambda_")
                return r
            ygz = _rmm(_rt(cz), g)[:, 0] if ro else cz.T @ g
            if nc == 0:
                u = -(_rmm(cz, ygz)[:, 0]) if ro else -cz @ ygz
            else:
                try:
                    if ro:
                        y = _r_qr_solve(_rmm(_rt(cz), _rt(a)), ygz).ravel()
                    else:
                        y = _qr_solve(cz.T @ a.T, ygz).ravel()
                except _SolveError:
                    r = fail(p, y)
                    r["lambda"] = r.pop("lambda_")
                    return r
                if ro:
                    u = -(_rmm(cz, ygz - _rmm(_rmm(_rt(cz), _rt(a)), y)[:, 0])[:, 0])
                else:
                    u = -cz @ (ygz - (cz.T @ a.T) @ y)
            p0 = u[:npic] + p
            if not ind[10]:
                go = 1.0
            else:
                go = float(np.min(np.r_[p0[:mm] - pb[:, 0], pb[:, 1] - p0[:mm]]))
                lam = 3 * lam
        alp[0] = 0.0
        ob1 = ob.copy()
        ob2 = ob1.copy()
        sob[0] = j
        sob[1] = j
        ptt = np.column_stack([p, p, p0])
        alp[2] = 1.0
        ob3 = evalob(ptt[:, 2])
        ob3, sob[2] = aug(ob3, ptt[:, 2])
        go = 1.0
        while go > tol:
            alp[1] = (alp[0] + alp[2]) / 2
            ptt[:, 1] = (1 - alp[1]) * p + alp[1] * p0
            ob2 = evalob(ptt[:, 1])
            ob2, sob[1] = aug(ob2, ptt[:, 1])
            obm = max(sob)
            if obm < j:
                obn = min(sob)
                go = tol * (obm - obn) / (j - obm)
            condif1 = sob[1] >= sob[0]
            condif2 = sob[0] <= sob[2] and sob[1] < sob[0]
            condif3 = sob[1] < sob[0] and sob[0] > sob[2]
            if condif1:
                sob[2] = sob[1]
                ob3 = ob2
                alp[2] = alp[1]
                ptt[:, 2] = ptt[:, 1]
            if condif2:
                sob[2] = sob[1]
                ob3 = ob2
                alp[2] = alp[1]
                ptt[:, 2] = ptt[:, 1]
            if condif3:
                sob[0] = sob[1]
                ob1 = ob2
                alp[0] = alp[1]
                ptt[:, 0] = ptt[:, 1]
            if go >= tol:
                go = alp[2] - alp[0]
        sx = p.copy()
        yg = g.copy()
        ch = 1
        obn = min(sob)
        if j <= obn:
            maxit = minit
        reduce = (j - obn) / (1 + abs(j))
        if reduce < tol:
            maxit = minit
        condif1 = sob[0] < sob[1]
        condif2 = sob[2] < sob[1] and sob[0] >= sob[1]
        condif3 = sob[0] >= sob[1] and sob[2] >= sob[1]
        if condif1:
            j = sob[0]
            p = ptt[:, 0].copy()
            ob = ob1
        if condif2:
            j = sob[2]
            p = ptt[:, 2].copy()
            ob = ob3
        if condif3:
            j = sob[1]
            p = ptt[:, 1].copy()
            ob = ob2
    p = p * vsp
    if nc > 0:
        y = vscale[0] * np.atleast_1d(y) / vscale[1:nc + 1]
    hessv = vscale[0] * hessv / np.outer(vsp, vsp)
    return dict(p=p, y=y, hessv=hessv, **{"lambda": lam})
