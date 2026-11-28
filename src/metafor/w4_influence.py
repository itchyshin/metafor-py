# SPDX-License-Identifier: GPL-2.0-or-later
#
# W4 group "influence": leave-one-out, cumulative, residual and influence diagnostics, ported from
# metafor 5.3-4 (pinned commit 0031b3e): leave1out.rma.uni.r, leave1out.rma.mh.r, leave1out.rma.peto.r,
# cumul.rma.uni.r, cumul.rma.mh.r, cumul.rma.peto.r, hatvalues.rma.uni.r, hatvalues.rma.mv.r,
# weights.rma.uni.r, rstandard.rma.uni.r, rstandard.rma.mh.r, rstandard.rma.peto.r, rstandard.rma.mv.r,
# rstudent.rma.uni.r, rstudent.rma.mh.r, rstudent.rma.peto.r, rstudent.rma.mv.r, influence.rma.uni.r,
# cooks.distance.rma.uni.r, cooks.distance.rma.mv.r, dfbetas.rma.uni.r, dfbetas.rma.mv.r and the
# hidden helpers .rstudent.rma.mv, .cooks.distance.rma.mv, .dfbetas.rma.mv (misc.func.hidden.rma.mv.r).
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.
"""W4 influence diagnostics.

R's ``options(na.action=...)`` is the keyword ``na_action`` ("na.omit" (default), "na.exclude",
"na.pass", "na.fail"; "omit" etc. also accepted).  ``transf`` is a Python callable (``np.exp``).
For rma.mh / rma.peto the fitted object must carry the table data: fit with :func:`rma_mh_w4` /
:func:`rma_peto_w4` (they call the pilot ``rma_mh`` / ``rma_peto`` and attach R's ``outdat.f``)."""

import math
import warnings

import numpy as np
from scipy import stats

from .rma_uni import RmaLs, RmaUni, _invcalc, _set_btt, rma_uni
from .rma_mh_peto import RmaMh, RmaPeto, rma_mh, rma_peto
from .rma_mv import RmaMv, rma_mv
from .uni_methods import ListRma

_EPS = np.finfo(float).eps


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------

def _na(na_action):
    a = "na.omit" if na_action is None else str(na_action)
    if not a.startswith("na."):
        a = "na." + a
    if a not in ("na.omit", "na.exclude", "na.fail", "na.pass"):
        raise ValueError("Unknown 'na.action' specified under options().")
    return a


def _digits(x, digits):
    """R: .get.digits() without the .digits / mfopt overrides."""
    if digits is None:
        d = getattr(x, "digits", None)
        if d is None:
            return [4] * 9
        return list(np.broadcast_to(np.asarray(d), (9,))) if np.ndim(d) == 0 else list(d)
    return [digits] * 9 if np.ndim(digits) == 0 else list(digits)


def _psort(lb, ub):
    lb, ub = np.array(lb, dtype=float), np.array(ub, dtype=float)
    sw = lb > ub
    lb[sw], ub[sw] = ub[sw], lb[sw].copy()
    return lb, ub


def _chol2inv(A):
    L = np.linalg.cholesky(A)
    Li = np.linalg.inv(L)
    return Li.T @ Li


def _chkpd(A, tol=None):
    ev = np.linalg.eigvalsh((A + A.T) / 2)
    return bool(np.all(ev >= (_EPS if tol is None else tol)))


def _r_order(v, decreasing=False):
    """R: base::order(v, decreasing=, na.last=NA) (stable; NAs removed)."""
    v = list(v)
    def isna(z):
        return z is None or (isinstance(z, float) and math.isnan(z))
    idx = [i for i in range(len(v)) if not isna(v[i])]
    return np.array(sorted(idx, key=lambda i: v[i], reverse=decreasing), dtype=int)


def _unique(v):
    seen, out = set(), []
    for z in v:
        if z not in seen:
            seen.add(z)
            out.append(z)
    return out


def _apply_transf(transf, targs, *vals):
    out = []
    for v in vals:
        if targs is None:
            out.append(np.array([transf(z) for z in v], dtype=float))
        else:
            out.append(np.array([transf(z, targs) for z in v], dtype=float))
    return out


def _subset_vec(v, subset):
    """R: .getsubset() for a variable of length k.all."""
    if subset is None:
        return np.asarray(v)
    return np.asarray(v)[np.asarray(subset)]


def _expandna(out, not_na, keys):
    for kk in keys:
        full = np.full(len(not_na), np.nan)
        full[not_na] = out[kk]
        out[kk] = full
    return out


def _quiet(fun, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fun(*a, **kw)


def _is_uni(x):
    return isinstance(x, RmaUni) and not isinstance(x, (RmaMh, RmaMv))


# ---------------------------------------------------------------------------
# rma.mh / rma.peto: attach the table data R keeps in the object (outdat.f)
# ---------------------------------------------------------------------------

def _attach_outdat(fit, ai, bi, ci, di, n1i, n2i, data, subset, drop00, measure):
    def g(v):
        if isinstance(v, str):
            v = data[v]
        return None if v is None else np.asarray(v, dtype=float)
    ai, bi, ci, di, n1i, n2i = (g(v) for v in (ai, bi, ci, di, n1i, n2i))
    if bi is None and n1i is not None:
        bi = n1i - ai
    if di is None and n2i is not None:
        di = n2i - ci
    if subset is not None:
        ai, bi, ci, di = (v[np.asarray(subset)] for v in (ai, bi, ci, di))
    d2 = list(drop00) if isinstance(drop00, (list, tuple)) else [drop00, False]
    ai, bi, ci, di = ai.copy(), bi.copy(), ci.copy(), di.copy()
    if d2[1]:
        id00 = ((ai == 0) & (ci == 0)) | ((bi == 0) & (di == 0))
        for v in (ai, bi, ci, di):
            v[id00] = np.nan
    fit.outdat_f = dict(ai=ai, bi=bi, ci=ci, di=di)
    nn = fit.not_na
    out = {kk: vv[nn].copy() for kk, vv in fit.outdat_f.items()}
    # R: x$outdat holds the cells after the to[2]/add[2] adjustment
    add2, to2 = fit.add[1], fit.to[1]
    a, b, c, d = out["ai"], out["bi"], out["ci"], out["di"]
    if to2 == "all":
        a, b, c, d = a + add2, b + add2, c + add2, d + add2
    elif to2 == "only0":
        id0 = (a == 0) | (b == 0) | (c == 0) | (d == 0)
        a, b, c, d = a + add2 * id0, b + add2 * id0, c + add2 * id0, d + add2 * id0
    elif to2 == "if0all":
        if np.any((a == 0) | (b == 0) | (c == 0) | (d == 0)):
            a, b, c, d = a + add2, b + add2, c + add2, d + add2
    fit.outdat = dict(ai=a, bi=b, ci=c, di=d)
    fit.int_only = True
    if not hasattr(fit, "slab"):
        fit.slab = np.array([str(i) for i in fit.ids])
    fit.k_all = len(np.asarray(fit.not_na)) if subset is None else fit.k_all
    fit.subset_w4 = subset
    fit.measure_w4 = measure
    return fit


def rma_mh_w4(ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, measure="OR", data=None, subset=None,
              add=0.5, to="only0", drop00=True, correct=True, level=95, **kw):
    """Pilot rma_mh() plus R's outdat.f / outdat (needed by leave1out / cumul / rstudent)."""
    fit = rma_mh(ai=ai, bi=bi, ci=ci, di=di, n1i=n1i, n2i=n2i, measure=measure, data=data, subset=subset, add=add,
                 to=to, drop00=drop00, correct=correct, level=level, **kw)
    fit.level_arg = level
    return _attach_outdat(fit, ai, bi, ci, di, n1i, n2i, data, subset, fit.drop00, measure)


def rma_peto_w4(ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, data=None, subset=None, add=0.5,
                to="only0", drop00=True, level=95, **kw):
    """Pilot rma_peto() plus R's outdat.f / outdat."""
    fit = rma_peto(ai=ai, bi=bi, ci=ci, di=di, n1i=n1i, n2i=n2i, data=data, subset=subset, add=add, to=to,
                   drop00=drop00, level=level, **kw)
    fit.level_arg = level
    return _attach_outdat(fit, ai, bi, ci, di, n1i, n2i, data, subset, fit.drop00, "PETO")


def _mh_refit(x, cells, keep, na="na.omit"):
    """Refit an rma.mh / rma.peto model on cells[keep] (R: subset=keep; subsetting comes first in R).
    Under na.fail R's refit stops on NA tables or NA yi/vi, so the refit counts as failed."""
    a = {kk: np.asarray(v)[keep] for kk, v in cells.items()}
    r = _mh_refit0(x, a)
    if na == "na.fail" and (r.k != r.k_f or r.k_yi != r.k_f):
        raise ValueError("Missing values in tables or yi/vi.")
    return r


def _mh_refit0(x, a):
    if isinstance(x, RmaPeto):
        return _quiet(rma_peto, ai=a["ai"], bi=a["bi"], ci=a["ci"], di=a["di"], add=x.add, to=x.to, drop00=x.drop00,
                      level=x.level_arg)
    return _quiet(rma_mh, ai=a["ai"], bi=a["bi"], ci=a["ci"], di=a["di"], measure=x.measure, add=x.add, to=x.to,
                  drop00=x.drop00, correct=x.correct, level=x.level_arg)


def _need_outdat(x):
    if not hasattr(x, "outdat_f"):
        raise ValueError("Information needed to carry out a leave-one-out analysis is not available in the model "
                         "object (fit with rma_mh_w4() / rma_peto_w4()).")


# ---------------------------------------------------------------------------
# leave1out
# ---------------------------------------------------------------------------

def _cluster_arg(x, cluster):
    misscluster = cluster is None
    if misscluster:
        cl = np.arange(1, x.k_all + 1)
    else:
        cl = np.asarray(cluster)
    if len(cl) != x.k_all:
        raise ValueError("Length of the variable specified via 'cluster' (%d) does not match the length of the data (%d)."
                         % (len(cl), x.k_all))
    sub = getattr(x, "subset_w4", None) if isinstance(x, (RmaMh, RmaPeto)) else getattr(x, "subset", None)
    cl_f = _subset_vec(cl, sub)
    cl_nn = cl_f[np.asarray(x.not_na)]
    return misscluster, cl_f, cl_nn


def leave1out(x, cluster=None, digits=None, transf=None, targs=None, na_action="na.omit"):
    """R: leave1out.rma.uni / leave1out.rma.mh / leave1out.rma.peto."""
    na = _na(na_action)
    mhp = isinstance(x, (RmaMh, RmaPeto))
    if not mhp and not _is_uni(x):
        raise ValueError("leave1out() is ported for rma.uni, rma.mh and rma.peto objects.")
    if not mhp and isinstance(x, RmaLs):
        raise ValueError("Method not available for objects of class \"rma.ls\".")
    if not x.int_only:
        raise ValueError("Method only applicable to models without moderators.")
    if x.k == 1:
        raise ValueError("Stopped because k = 1.")
    if mhp:
        _need_outdat(x)
    dig = _digits(x, digits)
    misscluster, cl_f, cl = _cluster_arg(x, cluster)
    ids = _unique(list(cl))
    n = len(ids)
    if not misscluster:
        ids = sorted(ids)
    keys = ["beta", "se", "zval", "pval", "ci_lb", "ci_ub", "QE", "QEp", "tau2", "I2", "H2"]
    cols = {c: np.full(n, np.nan) for c in keys}
    for i in range(n):
        keep = np.array([z != ids[i] for z in cl])
        try:
            if mhp:
                r = _mh_refit(x, x.outdat, keep, na)
            else:
                r = _quiet(rma_uni, x.yi, x.vi, weights=x.weights, intercept=True, method=x.method,
                           weighted=x.weighted, test=x.test, level=x.level, tau2=x.tau2 if x.tau2_fix else None,
                           control=x.control, subset=keep, skipr2=True)
        except Exception:
            continue
        cols["beta"][i], cols["se"][i] = float(np.ravel(r.beta)[0]), float(np.ravel(r.se)[0])
        cols["zval"][i], cols["pval"][i] = float(np.ravel(r.zval)[0]), float(np.ravel(r.pval)[0])
        cols["ci_lb"][i], cols["ci_ub"][i] = float(np.ravel(r.ci_lb)[0]), float(np.ravel(r.ci_ub)[0])
        cols["QE"][i], cols["QEp"][i] = r.QE, r.QEp
        if not mhp:
            cols["tau2"][i] = float(np.ravel(r.tau2)[0])
        cols["I2"][i], cols["H2"][i] = r.I2, r.H2
    beta, se, lb, ub = cols["beta"], cols["se"], cols["ci_lb"], cols["ci_ub"]
    tflag = False
    if mhp and transf is True and x.measure in ("OR", "RR", "IRR", "PETO"):
        transf = np.exp
    if callable(transf):
        beta, lb, ub = _apply_transf(transf, targs, beta, lb, ub)
        se = np.full(n, np.nan)
        tflag = True
    elif transf is True:
        tflag = True
    lb, ub = _psort(lb, ub)
    out = dict(estimate=beta, se=se, zval=cols["zval"], pval=cols["pval"], ci_lb=lb, ci_ub=ub, Q=cols["QE"],
               Qp=cols["QEp"])
    if not mhp:
        out["tau2"] = cols["tau2"]
    out["I2"], out["H2"] = cols["I2"], cols["H2"]
    slab = np.asarray(x.slab).astype(str)
    if na == "na.omit":
        out["slab"] = np.array(["-" + s for s in slab[np.asarray(x.not_na)]]) if misscluster else \
            np.array(["-%s" % s for s in ids])
    elif na in ("na.exclude", "na.pass"):
        if misscluster:
            out = _expandna(out, np.asarray(x.not_na), [kk for kk in out])
            out["slab"] = np.array(["-" + s for s in slab])
        else:
            out["slab"] = np.array(["-%s" % s for s in ids])
    # na.fail: R sets no slab and does not expand (quirk reproduced)
    if not mhp and x.test in ("knha", "adhoc", "t"):
        out = {("tval" if kk == "zval" else kk): v for kk, v in out.items()}
    if not mhp and x.method in ("FE", "EE", "CE"):
        out.pop("tau2")
    out["digits"] = dig
    out["transf"] = tflag
    return ListRma(**out)


# ---------------------------------------------------------------------------
# cumul
# ---------------------------------------------------------------------------

def cumul(x, order=None, digits=None, transf=None, targs=None, collapse=False, decreasing=False, na_action="na.omit"):
    """R: cumul.rma.uni / cumul.rma.mh / cumul.rma.peto.  ``order`` is a vector of length k.all."""
    na = _na(na_action)
    mhp = isinstance(x, (RmaMh, RmaPeto))
    if not mhp and not _is_uni(x):
        raise ValueError("cumul() is ported for rma.uni, rma.mh and rma.peto objects.")
    not_na_f = np.asarray(x.not_na)
    if na == "na.fail" and not not_na_f.all():
        raise ValueError("Missing values in data.")
    if not mhp and not x.int_only:
        raise ValueError("Method only applicable to models without moderators.")
    if mhp:
        _need_outdat(x)
    dig = _digits(x, digits)
    if order is None:
        orvar = np.arange(1, x.k_all + 1)
        collapse = False
    else:
        orvar = np.asarray(order)
        if len(orvar) != x.k_all:
            raise ValueError("Length of the 'order' argument (%d) does not correspond to the size of the original dataset (%d)."
                             % (len(orvar), x.k_all))
    sub = getattr(x, "subset_w4", None) if mhp else getattr(x, "subset", None)
    orvar = _subset_vec(orvar, sub)
    o = _r_order(orvar, decreasing)
    not_na = not_na_f[o]
    slab = np.asarray(x.slab).astype(str)[o]
    ids = np.asarray(x.ids)[o]
    orvar = orvar[o]
    if mhp:
        cells = {kk: np.asarray(v)[o] for kk, v in x.outdat_f.items()}
    else:
        yi, vi = np.asarray(x.yi_f)[o], np.asarray(x.vi_f)[o]
        wts = None if x.weights_f is None else np.asarray(x.weights_f)[o]
    uorvar = _unique(list(orvar)) if collapse else list(orvar)
    ko = len(uorvar)
    keys = ["k", "beta", "se", "zval", "pval", "ci_lb", "ci_ub", "QE", "QEp", "tau2", "I2", "H2"]
    cols = {c: np.full(ko, np.nan) for c in keys}
    show = np.ones(ko, dtype=bool)
    orl = list(orvar)
    for i in range(ko):
        if collapse:
            here = np.array([z == uorvar[i] for z in orl])
            if not not_na[here].any():
                if na == "na.omit":
                    show[i] = False
                continue
            incl = np.array([z in uorvar[:i + 1] for z in orl])
        else:
            if not not_na[i]:
                if na == "na.omit":
                    show[i] = False
                continue
            incl = np.arange(len(orl)) <= i
        try:
            if mhp:
                r = _mh_refit(x, cells, incl, na)
            else:
                r = _quiet(rma_uni, yi, vi, weights=wts, intercept=True, method=x.method, weighted=x.weighted,
                           test=x.test, level=x.level, tau2=x.tau2 if x.tau2_fix else None, control=x.control,
                           subset=incl)
        except Exception:
            continue
        cols["k"][i] = r.k
        cols["beta"][i], cols["se"][i] = float(np.ravel(r.beta)[0]), float(np.ravel(r.se)[0])
        cols["zval"][i], cols["pval"][i] = float(np.ravel(r.zval)[0]), float(np.ravel(r.pval)[0])
        cols["ci_lb"][i], cols["ci_ub"][i] = float(np.ravel(r.ci_lb)[0]), float(np.ravel(r.ci_ub)[0])
        cols["QE"][i], cols["QEp"][i] = r.QE, r.QEp
        if not mhp:
            cols["tau2"][i] = float(np.ravel(r.tau2)[0])
        cols["I2"][i], cols["H2"][i] = r.I2, r.H2
    beta, se, lb, ub = cols["beta"], cols["se"], cols["ci_lb"], cols["ci_ub"]
    tflag = False
    if mhp and transf is True and x.measure in ("OR", "RR", "IRR", "PETO"):
        transf = np.exp
    if callable(transf):
        beta, lb, ub = _apply_transf(transf, targs, beta, lb, ub)
        se = np.full(ko, np.nan)
        tflag = True
    elif transf is True:
        tflag = True
    lb, ub = _psort(lb, ub)
    s = show
    out = dict(k=cols["k"][s], estimate=beta[s], se=se[s], zval=cols["zval"][s], pval=cols["pval"][s], ci_lb=lb[s],
               ci_ub=ub[s], Q=cols["QE"][s], Qp=cols["QEp"][s])
    if not mhp:
        out["tau2"] = cols["tau2"][s]
    out["I2"], out["H2"] = cols["I2"][s], cols["H2"][s]
    if collapse:
        out["slab"] = np.array(uorvar, dtype=object)[s]
        out["slab_null"] = False
    else:
        out["slab"] = slab[s]
        out["ids"] = ids[s]
        out["slab_null"] = getattr(x, "slab_null", True)
    out["order"] = np.array(uorvar, dtype=object)[s]
    if not mhp and x.test in ("knha", "adhoc", "t"):
        out = {("tval" if kk == "zval" else kk): v for kk, v in out.items()}
    if not mhp and x.method in ("FE", "EE", "CE"):
        out.pop("tau2")
    out["digits"] = dig
    out["transf"] = tflag
    out["level"] = x.level
    out["test"] = x.test
    if not tflag:
        out["measure"] = x.measure
    return ListRma(**out)


# ---------------------------------------------------------------------------
# rma.uni: hatvalues, weights, rstandard, influence (+ rstudent / cooks.distance / dfbetas)
# ---------------------------------------------------------------------------

def _hat_uni(x):
    if x.weighted:
        if x.weights is None:
            W = np.diag(1 / (x.vi + x.tau2))
            H = x.X @ _invcalc(x.X, W, x.k) @ x.X.T @ W
        else:
            A = np.diag(x.weights)
            H = x.X @ _invcalc(x.X, A, x.k) @ x.X.T @ A
    else:
        H = x.X @ (_invcalc(x.X, np.eye(x.k), x.k) @ x.X.T)
    return H


def _hat_mv(x):
    if x.W is None:
        W = _chol2inv(x.M)
        st = _chol2inv(x.X.T @ W @ x.X)
        return x.X @ st @ x.X.T @ W
    A = x.W
    st = _chol2inv(x.X.T @ A @ x.X)
    return x.X @ st @ x.X.T @ A


def _pad_vec(v, not_na, na, msg="Missing values in results."):
    full = np.full(len(not_na), np.nan)
    full[not_na] = v
    if na == "na.fail" and not not_na.all():
        raise ValueError(msg)
    return full[not_na] if na == "na.omit" else full


def _pad_mat(M, not_na, na):
    n = len(not_na)
    full = np.full((n, n), np.nan)
    full[np.ix_(not_na, not_na)] = M
    if na == "na.fail" and not not_na.all():
        raise ValueError("Missing values in results.")
    return full[np.ix_(not_na, not_na)] if na == "na.omit" else full


def hatvalues(x, type="diagonal", na_action="na.omit"):
    """R: hatvalues.rma.uni / hatvalues.rma.mv."""
    na = _na(na_action)
    if type not in ("diagonal", "matrix"):
        raise ValueError("'arg' should be one of 'diagonal', 'matrix'")
    H = _hat_mv(x) if isinstance(x, RmaMv) else _hat_uni(x)
    nn = np.asarray(x.not_na)
    if type == "diagonal":
        hii = np.full(len(nn), np.nan)
        hii[nn] = np.diag(H)
        hii[hii > 1 - 10 * _EPS] = 1.0
        if na == "na.fail" and not nn.all():
            raise ValueError("Missing values in results.")
        return hii[nn] if na == "na.omit" else hii
    return _pad_mat(H, nn, na)


def weights(x, type="diagonal", na_action="na.omit"):
    """R: weights.rma.uni (diagonal / matrix)."""
    na = _na(na_action)
    if type not in ("diagonal", "matrix"):
        raise ValueError("'arg' should be one of 'diagonal', 'matrix'")
    if x.weighted:
        W = np.diag(1 / (x.vi + x.tau2)) if x.weights is None else np.diag(x.weights)
    else:
        W = np.diag(np.full(x.k, 1 / x.k))
    nn = np.asarray(x.not_na)
    if type == "diagonal":
        wi = np.diag(W)
        return _pad_vec(wi / wi.sum() * 100, nn, na, "Missing values in weights.")
    return _pad_mat(W, nn, na)


def _out3(resid, se, z, x, na, mask_name="not_na"):
    nn = np.asarray(getattr(x, mask_name))
    slab = np.asarray(x.slab).astype(str)
    if na == "na.fail" and not nn.all():
        raise ValueError("Missing values in results.")
    if na == "na.omit":
        return dict(resid=resid[nn], se=se[nn], z=z[nn], slab=slab[nn])
    return dict(resid=resid, se=se, z=z, slab=slab)


def rstandard(x, type="marginal", cluster=None, digits=None, na_action="na.omit"):
    """R: rstandard.rma.uni / .rma.mh / .rma.peto / .rma.mv (cluster: rma.mv only)."""
    na = _na(na_action)
    dig = _digits(x, digits)
    if isinstance(x, RmaMv):
        return _rstandard_mv(x, cluster, na, dig)
    if isinstance(x, (RmaMh, RmaPeto)):
        resid = np.asarray(x.yi_f) - float(np.ravel(x.beta)[0])
        resid = np.where(np.abs(resid) < 100 * _EPS, 0.0, resid)
        seresid = np.sqrt(np.asarray(x.vi_f))
        out = _out3(resid, seresid, resid / seresid, x, na, "not_na_yivi")
        out["digits"] = dig
        return ListRma(**out)
    if type not in ("marginal", "conditional"):
        raise ValueError("'arg' should be one of 'marginal', 'conditional'")
    if type == "conditional" and (x.weights is not None or not x.weighted):
        raise ValueError("Extraction of conditional residuals not available for models with non-standard weights.")
    H = _hat_uni(x)
    ImH = np.eye(x.k) - H
    if type == "marginal":
        ei = x.yi - x.X @ x.beta
        ei = np.where(np.abs(ei) < 100 * _EPS, 0.0, ei)
        sei = np.sqrt(np.diag(ImH @ x.M @ ImH.T))
    else:
        li = x.tau2 / (x.tau2 + x.vi)
        pred = np.array([li[i] * x.yi[i] + (1 - li[i]) * float(x.X[i] @ x.beta) for i in range(x.k)])
        ei = x.yi - pred
        sei = np.sqrt(x.vi ** 2 * 1 / (x.vi + x.tau2) * (1 - np.diag(H)))
    nn = np.asarray(x.not_na)
    full = [np.full(x.k_f, np.nan) for _ in range(3)]
    full[0][nn], full[1][nn], full[2][nn] = ei, sei, ei / sei
    out = _out3(full[0], full[1], full[2], x, na)
    out["digits"] = dig
    return ListRma(**out)


def influence(x, btt=None, digits=None, measure="all", na_action="na.omit"):
    """R: influence.rma.uni (returns ListRma with inf, dfbs, ids, not_na, is_infl, tau2, QE, k, p, m, digits)."""
    na = _na(na_action)
    if not _is_uni(x) or isinstance(x, RmaLs):
        raise ValueError("influence() is ported for rma.uni objects.")
    if x.k == 1:
        raise ValueError("Stopped because k = 1.")
    k, p = x.k, x.p
    bt = [b - 1 for b in _set_btt(btt, p, False, x.X_names)]
    m = len(bt)
    dig = _digits(x, digits)
    nan = lambda: np.full(k, np.nan)  # noqa: E731
    tau2_del, delpred, vdelpred, s2w_del, QE_del, dffits, cook_d, cov_r = (nan() for _ in range(8))
    dfbs = np.full((k, p), np.nan)
    beta = np.ravel(x.beta)
    pred_full = x.X @ beta
    svb = _chol2inv(x.vb[np.ix_(bt, bt)])
    H = A = stXAX = stXX = None
    if x.weighted:
        if x.weights is not None:
            A = np.diag(x.weights)
            stXAX = _invcalc(x.X, A, k)
            H = x.X @ stXAX @ x.X.T @ A
    else:
        stXX = _invcalc(x.X, np.eye(k), k)
        H = x.X @ stXX @ x.X.T
    hat = np.diag(_hat_uni(x)).copy()
    hat[hat > 1 - 10 * _EPS] = 1.0
    for i in range(k):
        keep = np.arange(k) != i
        try:
            res = _quiet(rma_uni, x.yi, x.vi, weights=x.weights, mods=x.X, intercept=False, method=x.method,
                         weighted=x.weighted, test=x.test, level=x.level, tau2=x.tau2 if x.tau2_fix else None,
                         control=x.control, subset=keep, skipr2=True)
        except Exception:
            continue
        if np.any(res.coef_na):
            continue
        rb = np.ravel(res.beta)
        tau2_del[i] = float(np.ravel(res.tau2)[0])
        QE_del[i] = res.QE
        Xi = x.X[i]
        delpred[i] = Xi @ rb
        vdelpred[i] = Xi @ res.vb @ Xi
        s2w_del[i] = res.s2w
        if x.weighted and x.weights is None:
            dffits[i] = (pred_full[i] - delpred[i]) / math.sqrt(res.s2w * hat[i] * (tau2_del[i] + x.vi[i]))
        else:
            d = np.diag(H @ np.diag(tau2_del[i] + x.vi) @ H.T)
            dffits[i] = (pred_full[i] - delpred[i]) / np.sqrt(res.s2w * d)[i]
        if x.weighted:
            if x.weights is None:
                vb_del = _invcalc(x.X, np.diag(1 / (x.vi + tau2_del[i])), k)
            else:
                vb_del = (stXAX @ x.X.T) @ A @ np.diag(x.vi + tau2_del[i]) @ A @ x.X @ stXAX
        else:
            vb_del = (stXX @ x.X.T) @ np.diag(x.vi + tau2_del[i]) @ x.X @ stXX
        dfbs[i] = (beta - rb) / np.sqrt(res.s2w * np.diag(vb_del))
        dfb = (beta - rb)[bt]
        cook_d[i] = float(dfb @ svb @ dfb)
        cov_r[i] = np.linalg.det(res.vb[np.ix_(bt, bt)]) / np.linalg.det(x.vb[np.ix_(bt, bt)])
    resid = x.yi - delpred
    resid = np.where(np.abs(resid) < 100 * _EPS, 0.0, resid)
    seresid = np.sqrt(x.vi * s2w_del + vdelpred + tau2_del * s2w_del)
    stresid = resid / seresid
    wi = np.diag(np.diag(1 / (x.vi + x.tau2)) if (x.weighted and x.weights is None) else
                 (np.diag(x.weights) if x.weighted else np.diag(np.full(k, 1 / k))))
    weight = wi / wi.sum() * 100
    nn = np.asarray(x.not_na)
    kf = x.k_f
    names = ["rstudent", "dffits", "cook_d", "cov_r", "tau2_del", "QE_del", "hat", "weight"]
    vals = [stresid, dffits, cook_d, cov_r, tau2_del, QE_del, hat, weight]
    inf = {}
    for nm, v in zip(names, vals):
        f = np.full(kf, np.nan)
        f[nn] = v
        inf[nm] = f
    dfbs_f = np.full((kf, p), np.nan)
    dfbs_f[nn] = dfbs
    with np.errstate(invalid="ignore"):
        is_infl = ((np.abs(inf["dffits"]) > 3 * math.sqrt(p / (k - p))) | (stats.chi2.cdf(inf["cook_d"], m) > 0.50)
                   | (inf["hat"] > 3 * p / k) | np.any(np.abs(dfbs_f) > 1, axis=1))
    # R: NA | TRUE is TRUE, NA | FALSE is NA; here NaN comparisons are False, so rebuild R's NA pattern
    anyna = np.isnan(np.column_stack([inf["dffits"], inf["cook_d"], inf["hat"], dfbs_f])).any(axis=1)
    is_infl_r = np.where(is_infl, 1.0, np.where(anyna, np.nan, 0.0))
    star = np.where(is_infl_r == 1.0, "*", "")
    slab = np.asarray(x.slab).astype(str)
    if na == "na.fail" and not nn.all():
        raise ValueError("Missing values in results.")
    sel = nn if na == "na.omit" else np.ones(kf, dtype=bool)
    infd = {nm: inf[nm][sel] for nm in names}
    infd.update(inf=star[sel], slab=slab[sel], digits=dig)
    dfbsd = {n: dfbs_f[sel, j] for j, n in enumerate(x.X_names)}
    dfbsd.update(slab=slab[sel], digits=dig)
    out = ListRma(inf=ListRma(**infd), dfbs=ListRma(**dfbsd), ids=np.asarray(x.ids)[sel], not_na=nn[sel],
                  is_infl=is_infl_r[sel], tau2=x.tau2, QE=x.QE, k=k, p=p, m=m, digits=dig)
    if measure == "cooks.distance":
        return out.inf.cook_d
    if measure == "dfbetas":
        return out.dfbs
    if measure == "rstudent":
        if na == "na.omit":
            rf, sf, zf = resid, seresid, stresid
        else:
            rf, sf, zf = (np.full(kf, np.nan) for _ in range(3))
            rf[nn], sf[nn], zf[nn] = resid, seresid, stresid
        return ListRma(resid=rf, se=sf, z=zf, slab=out.inf.slab, digits=dig)
    return out


def _rstudent_mh(x, na, dig):
    _need_outdat(x)
    kf = x.k_f
    delpred, vdelpred = np.full(kf, np.nan), np.full(kf, np.nan)
    nn = np.asarray(x.not_na)
    for i in range(kf):
        if not nn[i]:
            continue
        try:
            r = _mh_refit(x, x.outdat_f, np.arange(kf) != i, na)
        except Exception:
            continue
        delpred[i] = float(np.ravel(r.beta)[0])
        vdelpred[i] = float(np.ravel(r.vb)[0])
    resid = np.asarray(x.yi_f) - delpred
    resid = np.where(np.abs(resid) < 100 * _EPS, 0.0, resid)
    seresid = np.sqrt(np.asarray(x.vi_f) + vdelpred)
    out = _out3(resid, seresid, resid / seresid, x, na, "not_na_yivi")
    out["digits"] = dig
    return ListRma(**out)


def rstudent(x, cluster=None, reestimate=True, digits=None, na_action="na.omit"):
    """R: rstudent.rma.uni / .rma.mh / .rma.peto / .rma.mv (cluster, reestimate: rma.mv only)."""
    na = _na(na_action)
    dig = _digits(x, digits)
    if isinstance(x, RmaMv):
        return _rstudent_mv(x, cluster, reestimate, na, dig)
    if isinstance(x, (RmaMh, RmaPeto)):
        return _rstudent_mh(x, na, dig)
    return influence(x, digits=digits, measure="rstudent", na_action=na)


def cooks_distance(x, cluster=None, reestimate=True, btt=None, na_action="na.omit"):
    """R: cooks.distance.rma.uni / cooks.distance.rma.mv."""
    if isinstance(x, RmaMv):
        return _cooks_mv(x, cluster, reestimate, btt, _na(na_action))
    return influence(x, btt=btt, measure="cooks.distance", na_action=na_action)


def dfbetas(x, cluster=None, reestimate=True, na_action="na.omit"):
    """R: dfbetas.rma.uni / dfbetas.rma.mv (dict column name -> values)."""
    if isinstance(x, RmaMv):
        return _dfbetas_mv(x, cluster, reestimate, _na(na_action))
    return influence(x, measure="dfbetas", na_action=na_action)


# ---------------------------------------------------------------------------
# rma.mv
# ---------------------------------------------------------------------------

def _mv_data(x):
    """Columns of the fitted data aligned with x.yi (R: obj$mf.r after subsetting and NA removal)."""
    d = x.data
    if d is None:
        return None
    sel = np.asarray(x.ids)
    nn = np.asarray(x.not_na)
    out = {}
    for kk in d.keys():
        v = np.asarray(d[kk])
        if v.ndim == 1 and len(v) >= len(sel) and len(v) == x.k_all:
            out[kk] = v[sel][nn]
    return out


def _vc_or_nan(fix, val):
    if fix is None:
        return None
    val = np.atleast_1d(np.asarray(val, dtype=float))
    fix = np.atleast_1d(np.asarray(fix, dtype=bool))
    return np.where(fix, np.broadcast_to(val, fix.shape), np.nan)


def _mv_fit(x, keep, sigma2, tau2, rho, control):
    data = _mv_data(x)
    kk = np.asarray(keep)
    dsub = None if data is None else {c: v[kk] for c, v in data.items()}
    W = None if x.W is None else x.W[np.ix_(kk, kk)]
    return _quiet(rma_mv, x.yi[kk], x.V[np.ix_(kk, kk)], W=W, mods=x.X[kk], intercept=False, random=x.random,
                  struct=x.struct, data=dsub, method=x.method, test=x.test, dfs=x.dfs, level=x.level,
                  sigma2=sigma2 if x.withS else None, tau2=tau2 if x.withG else None,
                  rho=rho if x.withG else None, control=control)


def _mv_delfit(x, incl, reestimate):
    """The first refit of .rstudent/.cooks.distance/.dfbetas.rma.mv (cluster removed)."""
    keep = ~incl
    if reestimate:
        con = dict(x.control or {})
        if x.withS:
            con["sigma2.init"] = np.atleast_1d(x.sigma2)
        if x.withG:
            con["tau2.init"] = np.atleast_1d(x.tau2)
            con["rho.init"] = np.atleast_1d(x.rho)
        vf = x.vc_fix
        return _mv_fit(x, keep, _vc_or_nan(vf["sigma2"], x.sigma2), _vc_or_nan(vf["tau2"], x.tau2),
                       _vc_or_nan(vf["rho"], x.rho), con)
    return _mv_fit(x, keep, x.sigma2, x.tau2, x.rho, x.control)


def _mv_cluster(x, cluster):
    misscluster, cl_f, cl = _cluster_arg(x, cluster)
    ids = _unique(list(cl))
    return misscluster, cl_f, cl, ids


def _rstandard_mv(x, cluster, na, dig):
    misscluster, cl_f, cl, ids = _mv_cluster(x, cluster)
    H = _hat_mv(x)
    ImH = np.eye(x.k) - H
    ei = x.yi - x.X @ np.ravel(x.beta)
    ei = np.where(np.abs(ei) < 100 * _EPS, 0.0, ei)
    ve = ImH @ x.M @ ImH.T
    sei = np.sqrt(np.diag(ve))
    if not misscluster:
        n = len(ids)
        X2, kid = np.full(n, np.nan), np.zeros(n, dtype=int)
        for i in range(n):
            incl = np.array([z == ids[i] for z in cl])
            kid[i] = incl.sum()
            vei = ve[np.ix_(incl, incl)]
            if not _chkpd(vei.T @ vei):
                continue
            try:
                sve = _chol2inv(vei)
            except np.linalg.LinAlgError:
                continue
            X2[i] = float(ei[incl] @ sve @ ei[incl])
    return _mv_finish(x, ei, sei, misscluster, cl_f, cl, ids, X2 if not misscluster else None,
                      kid if not misscluster else None, na, dig)


def _mv_finish(x, ei, sei, misscluster, cl_f, cl, ids, X2, kid, na, dig):
    nn = np.asarray(x.not_na)
    full = [np.full(x.k_f, np.nan) for _ in range(3)]
    full[0][nn], full[1][nn] = ei, sei
    full[2] = full[0] / full[1]
    slab = np.asarray(x.slab).astype(str)
    if na == "na.fail" and not nn.all():
        raise ValueError("Missing values in results.")
    sel = nn if na == "na.omit" else np.ones(x.k_f, dtype=bool)
    out = dict(resid=full[0][sel], se=full[1][sel], z=full[2][sel])
    if not misscluster:
        out["cluster"] = cl_f[sel]
    out["slab"] = slab[sel]
    out["digits"] = dig
    if misscluster:
        return ListRma(**out)
    if na == "na.omit":
        o = _r_order(ids)
        cl2 = dict(X2=X2[o], k=kid[o], slab=np.array(ids, dtype=object)[o], digits=dig)
    else:
        ids_f = _unique(list(cl_f))
        X2f = np.full(len(ids_f), np.nan)
        for j, idv in enumerate(ids):
            X2f[ids_f.index(idv)] = X2[j]
        kf = np.array([int(np.sum((cl_f == idv) & nn)) for idv in ids_f])
        o = _r_order(ids_f)
        cl2 = dict(X2=X2f[o], k=kf[o], slab=np.array(ids_f, dtype=object)[o], digits=dig)
    return ListRma(obs=ListRma(**out), cluster=ListRma(**cl2))


def _rstudent_mv(x, cluster, reestimate, na, dig):
    misscluster, cl_f, cl, ids = _mv_cluster(x, cluster)
    n = len(ids)
    delresid, sedelresid = np.full(x.k, np.nan), np.full(x.k, np.nan)
    X2, kid = np.full(n, np.nan), np.full(n, np.nan)
    for i in range(n):
        incl = np.array([z == ids[i] for z in cl])
        try:
            res = _mv_delfit(x, incl, reestimate)
        except Exception:
            continue
        if np.any(res.coef_na):
            continue
        kid[i] = incl.sum()
        tmp = _mv_fit(x, np.ones(x.k, dtype=bool), res.sigma2, res.tau2, res.rho, x.control)
        Xi = x.X[incl]
        rb = np.ravel(res.beta)
        dr = x.yi[incl] - Xi @ rb
        Mi = tmp.M[np.ix_(incl, incl)] + Xi @ res.vb @ Xi.T
        delresid[incl] = dr
        sedelresid[incl] = np.sqrt(np.diag(Mi))
        try:
            sve = _chol2inv(Mi)
        except np.linalg.LinAlgError:
            continue
        X2[i] = float(dr @ sve @ dr)
    delresid = np.where(np.abs(delresid) < 100 * _EPS, 0.0, delresid)
    return _mv_finish(x, delresid, sedelresid, misscluster, cl_f, cl, ids, X2, kid, na, dig)


def _mv_named_out(x, vals, misscluster, cl_f, ids, na):
    """Shared na.action handling of cooks.distance.rma.mv / dfbetas.rma.mv (vals: n x q)."""
    nn = np.asarray(x.not_na)
    slab = np.asarray(x.slab).astype(str)
    if na == "na.fail" and not nn.all():
        raise ValueError("Missing values in results.")
    if na == "na.omit":
        if misscluster:
            return vals, slab[nn]
        o = _r_order(ids)
        return vals[o], np.array(ids, dtype=object)[o]
    ids_f = _unique(list(cl_f))
    full = np.full((len(ids_f), vals.shape[1]), np.nan)
    for j, idv in enumerate(ids):
        full[ids_f.index(idv)] = vals[j]
    if misscluster:
        return full, slab
    o = _r_order(ids_f)
    return full[o], np.array(ids_f, dtype=object)[o]


def _cooks_mv(x, cluster, reestimate, btt, na):
    misscluster, cl_f, cl, ids = _mv_cluster(x, cluster)
    bt = [b - 1 for b in _set_btt(btt, x.p, False, x.xnames)]
    svb = _chol2inv(x.vb[np.ix_(bt, bt)])
    beta = np.ravel(x.beta)
    vals = np.full((len(ids), 1), np.nan)
    for i in range(len(ids)):
        incl = np.array([z == ids[i] for z in cl])
        try:
            res = _mv_delfit(x, incl, reestimate)
        except Exception:
            continue
        if np.any(res.coef_na):
            continue
        dfb = beta[bt] - np.ravel(res.beta)[bt]
        vals[i, 0] = float(dfb @ svb @ dfb)
    v, names = _mv_named_out(x, vals, misscluster, cl_f, ids, na)
    return ListRma(values=v[:, 0], names=names)


def _dfbetas_mv(x, cluster, reestimate, na):
    misscluster, cl_f, cl, ids = _mv_cluster(x, cluster)
    beta = np.ravel(x.beta)
    vals = np.full((len(ids), x.p), np.nan)
    for i in range(len(ids)):
        incl = np.array([z == ids[i] for z in cl])
        try:
            res = _mv_delfit(x, incl, reestimate)
        except Exception:
            continue
        if np.any(res.coef_na):
            continue
        tmp = _mv_fit(x, np.ones(x.k, dtype=bool), res.sigma2, res.tau2, res.rho, x.control)
        vals[i] = (beta - np.ravel(res.beta)) / np.sqrt(np.diag(tmp.vb))
    v, names = _mv_named_out(x, vals, misscluster, cl_f, ids, na)
    out = {n: v[:, j] for j, n in enumerate(x.xnames)}
    out["rownames"] = names
    return ListRma(**out)
