# SPDX-License-Identifier: GPL-2.0-or-later
#
# Methods for objects of class rma.uni, ported from metafor 5.3-4 (pinned commit 0031b3e):
# predict.rma.r, confint.rma.uni.r, anova.rma.r, fitstats.rma.r, logLik.rma.r,
# leave1out.rma.uni.r, blup.rma.uni.r, ranef.rma.uni.r, rstandard.rma.uni.r,
# influence.rma.uni.r (rstudent / cooks.distance / dfbetas), hatvalues.rma.uni.r,
# weights.rma.uni.r, fitted.rma.r, coef.rma.r, vcov.rma.r.  Original R code Copyright (C)
# Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.  See PROVENANCE.md.
"""Methods of RmaUni (also exposed as methods: ``fit.predict(...)``).  na.action is "na.omit"."""

import math
import warnings

import numpy as np
from scipy import stats

from ._optim import uniroot
from . import transf as _T
from ._rhelp import r_round
from .rma_mh_peto import RmaMh, RmaPeto, rma_mh, rma_peto
from .rma_uni import (NotImplementedInPort, RmaLs, RmaUni, _QE_func, _chol_quad, _invcalc, _level, _set_btt, _tr,
                      rma_uni)
from .w2_util import match_arg, p_adjust, r_make_names, r_num_str


class NamedVec(dict):
    """A named numeric vector (R: c(ll=, dev=, ...)); converts to a float array with np.asarray."""

    def __array__(self, dtype=None, copy=None):
        return np.array(list(self.values()), dtype=float if dtype is None else dtype)


class ListRma:
    """Result container (R: 'list.rma' / 'predict.rma' / 'confint.rma' / 'anova.rma').

    Attributes follow R names with '.' -> '_'; ``obj['ci.lb']`` also works; ``to_dict()``."""

    def __init__(self, **kw):
        self.__dict__.update(kw)

    def __getitem__(self, key):
        if key in self.__dict__:
            return self.__dict__[key]
        return self.__dict__[key.replace(".", "_")]

    def __contains__(self, key):
        return key in self.__dict__ or key.replace(".", "_") in self.__dict__

    def keys(self):
        return list(self.__dict__)

    def to_dict(self):
        return dict(self.__dict__)

    def __repr__(self):
        return "<%s %s>" % (type(self).__name__, ", ".join(self.__dict__))

    def format(self, digits=None):
        """Text that R's print() would write for list.rma / predict.rma / confint.rma / anova.rma objects."""
        from . import w2_print
        d = self.__dict__
        if d.get("type") in ("Wald.btt", "Wald.Xb", "Wald.att", "Wald.Za", "LRT"):
            return w2_print.render_anova(self, digits)
        if "parts" in d or "random_cols" in d or "fixed_cols" in d:
            return w2_print.render_confint(self, digits)
        if "slab" in d or ("pred" in d and "vcov" in d):
            return w2_print.render_list(self, digits)
        raise TypeError("No print method for this result.")

    def print(self, digits=None, file=None):
        import sys
        (file or sys.stdout).write(self.format(digits))

    def __str__(self):
        try:
            return self.format()[:-1]
        except (TypeError, KeyError, NotImplementedInPort):
            return repr(self)


def _need_uni(x, notav=("rma.ls",)):
    if not isinstance(x, RmaUni):
        raise TypeError("Argument 'object' must be an object of class \"rma.uni\".")
    if isinstance(x, RmaLs) and "rma.ls" in notav:
        raise ValueError("Method not available for objects of class \"rma.ls\".")


def _psort(a, b):
    a = np.asarray(a, dtype=float).copy()
    b = np.asarray(b, dtype=float).copy()
    flip = a > b
    flip[np.isnan(flip)] = False
    a2, b2 = a.copy(), b.copy()
    a2[flip], b2[flip] = b[flip], a[flip]
    return a2, b2


def _apply_transf(transf, targs, *vals):
    out = []
    for v in vals:
        v = np.asarray(v, dtype=float)
        out.append(np.array([transf(z) if targs is None else transf(z, targs) for z in v]))
    return out


# ---------------------------------------------------------------------------
# confint
# ---------------------------------------------------------------------------

def _confint_uni(x, level=None, fixed=False, random=True, type=None, transf=None, targs=None, control=None, **ddd):
    """R: confint.rma.uni(); types 'qp' (default), 'pl', 'ht', 'wald', 'wald.log', 'wald.sqrt'.
    ('genq' needs CompQuadForm and is not ported.)"""
    _need_uni(x)
    k, p, yi, vi, X = x.k, x.p, x.yi, x.vi, x.X
    lvl = _level(x.level if level is None else level)
    control = dict(control or {})
    if not fixed and not random:
        raise ValueError("At least one of the arguments 'fixed' and 'random' must be TRUE.")
    xlim = ddd.get("xlim")
    if xlim is not None:
        xlim = np.atleast_1d(xlim)
        if len(xlim) == 1:
            xlim = np.array([0, xlim[0]])
        control["tau2.min"], control["tau2.max"] = xlim[0], xlim[1]
    if type is None:
        type = "genq" if x.method in ("GENQ", "GENQM") else "qp"
    else:
        type = type.lower()
        if type not in ("qp", "genq", "pl", "ht", "wald", "wald.log", "wald.sqrt"):
            raise ValueError("Unknown 'type' specified.")
    res = ListRma()
    res_fixed = res_random = None
    ctl = dict(x.control or {})
    if random:
        if k == 1:
            raise ValueError("Stopped because k = 1.")
        if x.method in ("FE", "EE", "CE"):
            raise ValueError("Model does not contain a random-effects component.")
        if x.tau2_fix:
            raise ValueError("Model does not contain an estimated random-effects component.")
        if type == "genq":
            raise NotImplementedInPort("confint(type='genq') needs CompQuadForm::farebrother and is not ported.")
        xc_min = ctl.get("tau2.min", ctl.get("tau2_min"))
        xc_max = ctl.get("tau2.max", ctl.get("tau2_max"))
        if xc_min is not None and xc_min == -np.min(x.vi):
            xc_min = xc_min + 0.0001
        tau2_min = min(0, x.tau2) if xc_min is None else xc_min
        tau2_max = max(100, x.tau2 * 10, tau2_min * 10) if xc_max is None else xc_max
        con = dict(tol=np.finfo(float).eps ** 0.25, maxiter=1000, tau2_min=tau2_min, tau2_max=tau2_max)
        for key, val in control.items():
            kk = key.replace(".", "_")
            cands = [n for n in con if n == kk or n.startswith(kk)]
            if len(cands) >= 1:
                con[cands[0]] = val
        tau2_lb = tau2_ub = np.nan
        ci_null = False
        lb_conv = ub_conv = False
        lb_sign = ub_sign = ""
        Y = yi
        if type == "qp":
            if not x.allvipos:
                raise ValueError("Cannot compute CI for tau^2 when there are non-positive sampling variances in the data.")
            crit_u = stats.chi2.isf(lvl / 2, k - p)
            crit_l = stats.chi2.ppf(lvl / 2, k - p)
            QE_max = _QE_func(con["tau2_max"], Y, vi, X, k, 0)
            QE_min = _QE_func(con["tau2_min"], Y, vi, X, k, 0)
            if QE_min < crit_l:
                tau2_lb = tau2_ub = con["tau2_min"]
                lb_sign = ub_sign = "<"
                lb_conv = ub_conv = True
                if con["tau2_min"] <= 0:
                    ci_null = True
            else:
                if QE_max > crit_l:
                    tau2_ub = con["tau2_max"]
                    ub_sign = ">"
                    ub_conv = True
                else:
                    try:
                        tau2_ub = uniroot(lambda t: _QE_func(t, Y, vi, X, k, crit_l),
                                          interval=(con["tau2_min"], con["tau2_max"]), tol=con["tol"],
                                          maxiter=con["maxiter"])["root"]
                        ub_conv = True
                    except ValueError:
                        pass
            if QE_max > crit_u:
                tau2_lb = tau2_ub = con["tau2_max"]
                lb_sign = ub_sign = ">"
                lb_conv = ub_conv = True
            else:
                if QE_min < crit_u:
                    tau2_lb = con["tau2_min"]
                    lb_conv = True
                    if con["tau2_min"] > 0:
                        lb_sign = "<"
                else:
                    try:
                        tau2_lb = uniroot(lambda t: _QE_func(t, Y, vi, X, k, crit_u),
                                          interval=(con["tau2_min"], con["tau2_max"]), tol=con["tol"],
                                          maxiter=con["maxiter"])["root"]
                        lb_conv = True
                    except ValueError:
                        pass
        if type == "pl":
            if con["tau2_min"] > x.tau2:
                raise ValueError("Lower bound of interval to be searched must be <= actual value of component.")
            if con["tau2_max"] < x.tau2:
                raise ValueError("Upper bound of interval to be searched must be >= actual value of component.")
            objective = stats.chi2.ppf(1 - lvl, 1)

            def prof(val):
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    r = rma_uni(x.yi, x.vi, weights=x.weights, mods=_xdict(x), intercept=False, method=x.method,
                                weighted=x.weighted, test=x.test, level=x.level,
                                control=x.control, tau2=val, skipr2=True)
                return -2 * (logLik(r) - logLik(x)) - objective

            try:
                r0 = prof(con["tau2_min"])
            except Exception:
                r0 = np.nan
            if not np.isnan(r0):
                if r0 < 0:
                    tau2_lb = con["tau2_min"]
                    lb_conv = True
                    if con["tau2_min"] > 0:
                        lb_sign = "<"
                else:
                    try:
                        tau2_lb = uniroot(prof, interval=(con["tau2_min"], x.tau2), tol=con["tol"],
                                          maxiter=con["maxiter"], check_conv=True)["root"]
                        lb_conv = True
                    except Exception:
                        pass
            try:
                r1 = prof(con["tau2_max"])
            except Exception:
                r1 = np.nan
            if not np.isnan(r1):
                if r1 < 0:
                    tau2_ub = con["tau2_max"]
                    ub_conv = True
                    ub_sign = ">"
                else:
                    try:
                        tau2_ub = uniroot(prof, interval=(x.tau2, con["tau2_max"]), tol=con["tol"],
                                          maxiter=con["maxiter"], check_conv=True)["root"]
                        ub_conv = True
                    except Exception:
                        pass
        if type == "ht":
            if not x.int_only:
                raise ValueError("Method only applicable to models without moderators.")
            if x.k <= 2:
                raise ValueError("Method only applicable when k > 2.")
            if x.QE > x.k:
                se_lnH = 1 / 2 * (math.log(x.QE) - math.log(x.k - 1)) / (math.sqrt(2 * x.QE) - math.sqrt(2 * x.k - 3))
            else:
                se_lnH = math.sqrt(1 / (2 * (x.k - 2)) * (1 - 1 / (3 * (x.k - 2) ** 2)))
            crit = stats.norm.isf(lvl / 2)
            lb_conv = ub_conv = True
            H2_lb = math.exp(math.log(x.H2) - crit * 2 * se_lnH)
            H2_ub = math.exp(math.log(x.H2) + crit * 2 * se_lnH)
            I2_lb = (H2_lb - 1) / H2_lb
            I2_ub = (H2_ub - 1) / H2_ub
            tau2_lb = max(0, I2_lb * x.vt / (1 - I2_lb))
            tau2_ub = I2_ub * x.vt / (1 - I2_ub)
        if type in ("wald", "wald.log", "wald.sqrt"):
            crit = stats.norm.isf(lvl / 2)
            lb_conv = ub_conv = True
            if type == "wald":
                tau2_lb = x.tau2 - crit * x.se_tau2
                tau2_ub = x.tau2 + crit * x.se_tau2
                tmin = ctl.get("tau2.min", ctl.get("tau2_min"))
                tau2_lb = max(0 if tmin is None else tmin, tau2_lb)
            if type == "wald.log" and x.tau2 >= 0:
                tau2_lb = math.exp(math.log(x.tau2) - crit * x.se_tau2 / x.tau2)
                tau2_ub = math.exp(math.log(x.tau2) + crit * x.se_tau2 / x.tau2)
                tau2_ub = max(x.tau2, tau2_ub)
            if type == "wald.sqrt" and x.tau2 >= 0:
                tau2_lb = (max(0, math.sqrt(x.tau2) - crit * x.se_tau2 / (2 * math.sqrt(x.tau2)))) ** 2
                tau2_ub = (math.sqrt(x.tau2) + crit * x.se_tau2 / (2 * math.sqrt(x.tau2))) ** 2
        if not lb_conv:
            warnings.warn("Error in iterative search for the lower bound.")
        if not ub_conv:
            warnings.warn("Error in iterative search for the upper bound.")
        I2_lb = 100 * tau2_lb / (x.vt + tau2_lb)
        I2_ub = 100 * tau2_ub / (x.vt + tau2_ub)
        H2_lb = tau2_lb / x.vt + 1
        H2_ub = tau2_ub / x.vt + 1
        tau2v = np.array([x.tau2, tau2_lb, tau2_ub])
        with np.errstate(invalid="ignore"):
            tau = np.sqrt(np.where(tau2v >= 0, tau2v, np.nan))
        res_random = np.vstack([tau2v, tau, [x.I2, I2_lb, I2_ub], [x.H2, H2_lb, H2_ub]])
        res.ci_null, res.lb_sign, res.ub_sign, res.tau2_min = ci_null, lb_sign, ub_sign, con["tau2_min"]
    if fixed:
        if x.test in ("knha", "adhoc", "t"):
            crit = stats.t.isf(lvl / 2, x.ddf)
        else:
            crit = stats.norm.isf(lvl / 2)
        beta = x.beta
        lb = beta - crit * x.se
        ub = beta + crit * x.se
        if callable(transf):
            beta, lb, ub = _apply_transf(transf, targs, beta, lb, ub)
        lb, ub = _psort(lb, ub)
        res_fixed = np.column_stack([beta, lb, ub])
    if fixed:
        res.fixed = res_fixed
        res.fixed_rows = list(x.beta_names)
    if random:
        res.random = res_random
        res.random_rows = ["tau^2", "tau", "I^2(%)", "H^2"]
    res.random_cols = res.fixed_cols = ["estimate", "ci.lb", "ci.ub"]
    res.digits = x.digits
    return res


def _xdict(x):
    return {"c%d" % j: x.X[:, j] for j in range(x.p)}


# ---------------------------------------------------------------------------
# leave-one-out, BLUPs, residuals, influence
# ---------------------------------------------------------------------------

def _refit(x, mask, **kw):
    return rma_uni(x.yi, x.vi, weights=x.weights, mods=_xdict(x), intercept=False, method=x.method,
                   weighted=x.weighted, test=x.test, level=x.level,
                   tau2=x.tau2 if x.tau2_fix else None, control=x.control, subset=mask, skipr2=True, **kw)


def _lis(x):
    tau2f = np.broadcast_to(np.asarray(x.tau2_f, dtype=float), (x.k_f,))
    return np.where(np.isinf(tau2f), 1.0, tau2f / (tau2f + x.vi_f))


def _blup_common(x, kind, level=None, transf=None, targs=None):
    _need_uni(x, notav=())
    lvl = _level(x.level if level is None else level)
    crit = stats.t.isf(lvl / 2, x.ddf) if x.test in ("knha", "adhoc", "t") else stats.norm.isf(lvl / 2)
    if x.weights is not None or not x.weighted:
        raise ValueError("Extraction of random effects not available for models with non-standard weights.")
    pred = np.full(x.k_f, np.nan)
    vpred = np.full(x.k_f, np.nan)
    li = _lis(x)
    for i in np.where(x.not_na)[0]:
        Xi = x.X_f[i]
        xb = float(Xi @ x.beta)
        xvx = float(Xi @ x.vb @ Xi)
        if kind == "blup":
            pred[i] = li[i] * x.yi_f[i] + (1 - li[i]) * xb
            vpred[i] = li[i] * x.vi_f[i] if li[i] == 1 else li[i] * x.vi_f[i] + (1 - li[i]) ** 2 * xvx
        else:
            if x.method in ("FE", "EE", "CE"):
                pred[i], vpred[i] = 0.0, 0.0
            else:
                pred[i] = li[i] * (x.yi_f[i] - xb)
                vpred[i] = li[i] * x.vi_f[i] + li[i] ** 2 * xvx
    se = np.sqrt(vpred)
    pi_lb, pi_ub = pred - crit * se, pred + crit * se
    if callable(transf):
        pred, pi_lb, pi_ub = _apply_transf(transf, targs, pred, pi_lb, pi_ub)
        se = np.full(x.k_f, np.nan)
    pi_lb, pi_ub = _psort(pi_lb, pi_ub)
    nn = x.not_na
    return ListRma(pred=pred[nn], se=se[nn], pi_lb=pi_lb[nn], pi_ub=pi_ub[nn], slab=np.asarray(x.slab)[nn],
                   transf=callable(transf))


def blup(x, level=None, transf=None, targs=None):
    """R: blup.rma.uni()."""
    return _blup_common(x, "blup", level, transf, targs)


def ranef(x, level=None, transf=None, targs=None):
    """R: ranef.rma.uni()."""
    return _blup_common(x, "ranef", level, transf, targs)


def hatvalues(x, type="diagonal"):
    """R: hatvalues.rma.uni()."""
    _need_uni(x, notav=())
    if x.weighted:
        if x.weights is None:
            W = np.diag(1 / (x.vi + x.tau2))
            H = x.X @ _invcalc(x.X, W, x.k) @ x.X.T @ W
        else:
            A = np.diag(x.weights)
            H = x.X @ _invcalc(x.X, A, x.k) @ x.X.T @ A
    else:
        H = x.X @ (_invcalc(x.X, np.eye(x.k), x.k) @ x.X.T)
    if type == "diagonal":
        hii = np.diag(H).copy()
        hii[hii > 1 - 10 * np.finfo(float).eps] = 1.0
        return hii
    return H


def rstandard(x, type="marginal"):
    """R: rstandard.rma.uni(); returns dict-like with resid, se, z, slab."""
    _need_uni(x, notav=())
    if type not in ("marginal", "conditional"):
        raise ValueError("'arg' should be one of 'marginal', 'conditional'")
    if type == "conditional" and (x.weights is not None or not x.weighted):
        raise ValueError("Extraction of conditional residuals not available for models with non-standard weights.")
    H = hatvalues(x, type="matrix")
    ImH = np.eye(x.k) - H
    if type == "marginal":
        ei = x.yi - x.X @ x.beta
        ei = np.where(np.abs(ei) < 100 * np.finfo(float).eps, 0.0, ei)
        ve = ImH @ x.M @ ImH.T
        sei = np.sqrt(np.diag(ve))
    else:
        li = x.tau2 / (x.tau2 + x.vi)
        pred = li * x.yi + (1 - li) * (x.X @ x.beta)
        ei = x.yi - pred
        sei = np.sqrt(x.vi ** 2 * 1 / (x.vi + x.tau2) * (1 - np.diag(H)))
    return ListRma(resid=ei, se=sei, z=ei / sei, slab=np.asarray(x.slab)[x.not_na])




# ---------------------------------------------------------------------------
# class helpers (dispatch on rma.uni / rma.ls / rma.mh / rma.peto)
# ---------------------------------------------------------------------------

def _kind(x):
    if isinstance(x, RmaPeto):
        return "peto"
    if isinstance(x, RmaMh):
        return "mh"
    if isinstance(x, RmaLs):
        return "ls"
    if isinstance(x, RmaUni):
        return "uni"
    raise TypeError("Argument 'object' must be an object of class \"rma\".")


def _is_rma(x):
    return isinstance(x, (RmaUni, RmaMh))


def _chk_rma(x, notav=()):
    if not _is_rma(x):
        raise TypeError("Argument 'object' must be an object of class \"rma\".")
    k = _kind(x)
    if k in notav:
        raise ValueError("Method not available for objects of class \"rma.%s\"." % k)


def _is_rma_any(x):
    """rma.uni/rma.mh/rma.peto/rma.ls plus rma.mv (R: class "rma" is shared by all of them)."""
    from .rma_mv import RmaMv
    return _is_rma(x) or isinstance(x, RmaMv)


def _chk_rma_any(x):
    """R: .chkclass(class(object), must = "rma"), as used by the generic rma methods (fit statistics, fitted,
    nobs, df.residual), which are also valid for rma.mv objects."""
    if not _is_rma_any(x):
        raise TypeError("Argument 'object' must be an object of class \"rma\".")


def _fe(x):
    return x.method in ("FE", "EE", "CE")


def _t_test(x):
    return x.test in ("knha", "adhoc", "t")


def _slab(x):
    return np.array([str(z) for z in np.asarray(x.slab).ravel()], dtype=object)


_INT_FUNS = tuple(getattr(_T, n) for n in (
    "transf_exp_int", "transf_ilogit_int", "transf_iprobit_int", "transf_ztor_int", "transf_iarcsin_int",
    "transf_iahw_int", "transf_iabt_int", "transf_dtocles_int", "transf_exp_mode", "transf_ilogit_mode",
    "transf_iprobit_mode", "transf_ztor_mode", "transf_iarcsin_mode", "transf_iahw_mode", "transf_iabt_mode")
    if hasattr(_T, n))


def _default_targs(x, transf, targs):
    """R: targs <- list(tau2=x$tau2) for the *.int / *.mode transformation functions (rma.uni, scalar tau2)."""
    if targs is None and callable(transf) and any(transf is f for f in _INT_FUNS) and np.size(x.tau2) >= 1:
        return {"tau2": x.tau2}
    return targs


def _vec2(a):
    return np.atleast_1d(np.asarray(a, dtype=float))


def _new_matrix(new, p, int_incl, X_names, what, intercept, int_spec, special_int_only=False, nr_for_special=None,
                 other_given=False, only_if_names=None):
    """Shared handling of 'newmods' (what='newmods') or 'newscale' (what='newscale').

    Returns (k_new, X_new, rnames) following the R code in predict.rma / predict.rma.ls."""
    nm = new
    if isinstance(nm, dict):
        names = list(X_names[1:] if int_incl else X_names)
        miss = [n for n in names if n not in nm]
        if miss:
            raise ValueError("Argument '%s' does not specify values for these variables: %s" % (what, ", ".join(miss)))
        nm = np.column_stack([np.asarray(nm[n], dtype=float) for n in names])
    if isinstance(nm, (list, tuple)):
        nm = np.asarray(nm)
    nm = np.asarray(nm)
    if nm.dtype.kind in "OUS":
        raise ValueError("Argument '%s' should only contain numeric variables." % what)
    nm = nm.astype(float)
    if nm.ndim > 2:
        raise ValueError("Argument '%s' should be a vector or matrix." % what)
    ncol_ = 1 if nm.ndim < 2 else nm.shape[1]
    singlemod = (ncol_ == 1) and ((not int_incl and p == 1) or (int_incl and p == 2))
    rnames = None
    if singlemod:
        k_new = nm.size
        X_new = nm.reshape(-1, 1)
    else:
        if nm.ndim < 2 or nm.shape[0] == 1:
            k_new = 1
            X_new = nm.reshape(1, -1)
        else:
            k_new = nm.shape[0]
            X_new = nm
    return k_new, X_new, singlemod


def _add_intercept(X_new, singlemod, p, int_incl, intercept, int_spec, what, extra_cond=True):
    if not singlemod and X_new.shape[1] == p:
        if int_spec:
            warnings.warn("Arguments 'intercept' ignored when '%s' includes 'p' columns." % what)
    else:
        if int_incl and extra_cond:
            X_new = np.column_stack([np.ones(X_new.shape[0]) if intercept else np.zeros(X_new.shape[0]), X_new])
    return X_new


def _ci_crit(lvl, adjust, k_new, ddf, t_dist):
    div = 2 * k_new if adjust else 2
    if t_dist:
        ddf = np.atleast_1d(np.asarray(ddf, dtype=float))
        return np.array([stats.t.isf(lvl / div, d) if d > 0 else np.nan for d in ddf])
    return stats.norm.isf(lvl / div)


def _apply_tf(transf, targs, vals):
    if targs is None:
        return [np.array([transf(z) for z in np.atleast_1d(v)], dtype=float) for v in vals]
    return [np.array([transf(z, targs) for z in np.atleast_1d(v)], dtype=float) for v in vals]


def _check_adjust_logical(adjust):
    if not isinstance(adjust, (bool, np.bool_)):
        raise ValueError("Argument 'adjust' must be a logical.")


def _parse_predtype(ddd):
    import re
    ok = {"pi_type", "predtype", "newvi", "verbose"}
    bad = [k for k in ddd if k not in ok]
    if bad:
        warnings.warn("Extra argument(s) (%s) disregarded." % ", ".join(bad))
    pi_type = "default" if ddd.get("pi_type") is None else str(ddd["pi_type"]).lower()
    predtype = pi_type if ddd.get("predtype") is None else str(ddd["predtype"]).lower()
    spec_pi_ddf = None
    if any(c.startswith(predtype) for c in ("default", "simple", "riley")) or re.match(r"^t[0-9]*$", predtype):
        if re.match(r"^t[0-9]+$", predtype):
            spec_pi_ddf = float(predtype[1:])
            predtype = "tdf"
    else:
        raise ValueError("Unknown option specified for the 'predtype' argument.")
    # predtype after R's startsWith(): "def" etc. are not used further; normalise the prefixes
    for full in ("default", "simple", "riley"):
        if full.startswith(predtype) and predtype != "tdf" and predtype != "t":
            predtype = full
            break
    return predtype, spec_pi_ddf


def _sym(A):
    return (A + A.T) / 2


# ---------------------------------------------------------------------------
# predict
# ---------------------------------------------------------------------------

def predict(x, newmods=None, intercept=None, tau2_levels=None, gamma2_levels=None, hetvar=None, prob=None,
            addx=False, level=None, adjust=False, digits=None, transf=None, targs=None, vcov=False, newscale=None,
            addz=False, **ddd):
    """R: predict.rma() (rma.uni, rma.mh, rma.peto) and predict.rma.ls() (rma.ls)."""
    _chk_rma(x)
    kind = _kind(x)
    if kind == "ls":
        return _predict_ls(x, newmods, intercept, addx, newscale, addz, prob, level, adjust, digits, transf, targs,
                           vcov, ddd)
    if newscale is not None or addz:
        raise TypeError("predict() got an unexpected keyword argument 'newscale'/'addz' (only for rma.ls).")
    int_spec = intercept is not None
    if intercept is None:
        intercept = x.intercept
    if hetvar is not None and not np.issubdtype(np.asarray(hetvar).dtype, np.number):
        raise ValueError("Argument 'hetvar' must be a numeric vector.")
    lvl = _level(x.level if level is None else level)
    _check_adjust_logical(adjust)
    transf = _default_targs_for(x, transf, targs)[0]
    targs = _default_targs_for(x, transf, targs)[1]
    predtype, spec_pi_ddf = _parse_predtype(ddd)
    if x.int_only and newmods is not None:
        raise ValueError("Cannot specify new moderator values for models without moderators.")
    rnames = None
    if newmods is None:
        if x.int_only:
            k_new, X_new = 1, np.ones((1, 1))
        else:
            k_new, X_new = x.k_f, x.X_f
    else:
        k_new, X_new, singlemod = _new_matrix(newmods, x.p, x.int_incl, x.X_names, "newmods", intercept, int_spec)
        X_new = _add_intercept(X_new, singlemod, x.p, x.int_incl, intercept, int_spec, "newmods")
        if X_new.shape[1] != x.p:
            raise ValueError("Dimensions of 'newmods' (%d) do not the match dimensions of the model (%d)." % (X_new.shape[1], x.p))
    ddf_ = np.atleast_1d(np.asarray(x.ddf, dtype=float))
    if len(ddf_) == 1:
        ddf = np.repeat(ddf_, k_new)
    else:
        ddf = np.array([np.min(ddf_[X_new[j] != 0]) for j in range(k_new)])
    ddf = np.where(np.isnan(ddf), x.k - x.p, ddf)
    pred = X_new @ x.beta
    vpred = np.einsum("ij,jk,ik->i", X_new, x.vb, X_new)
    t_dist = _t_test(x)
    crit = _ci_crit(lvl, adjust, k_new, ddf, t_dist)
    pi_dist = "t" if t_dist else "norm"
    vpred = np.where(vpred < 0, np.nan, vpred)
    se = np.sqrt(vpred)
    ci_lb = pred - crit * se
    ci_ub = pred + crit * se
    vcovpred = _sym(X_new @ x.vb @ X_new.T) if vcov else None
    vpred_pi = vpred
    if predtype == "simple":
        crit = stats.norm.isf(lvl / (2 * k_new if adjust else 2))
        vpred_pi = 0.0   # R: vpred <- 0 (a scalar, so pi.se has length 1 unless newvi is a vector)
        pi_dist = "norm"
    pi_ddf = ddf
    if predtype in ("riley", "t", "tdf"):
        if predtype == "riley":
            pi_ddf = ddf - x.parms + x.p
        if predtype == "t":
            pi_ddf = ddf
        if predtype == "tdf":
            pi_ddf = np.repeat(spec_pi_ddf, k_new)
        pi_ddf = np.where(pi_ddf < 1, 1, pi_ddf)
        crit = _ci_crit(lvl, adjust, k_new, pi_ddf, True)
        pi_dist = "t"
    newvi = ddd.get("newvi")
    if newvi is None:
        newvi = 0.0
    else:
        newvi = np.atleast_1d(np.asarray(newvi, dtype=float))
        if len(newvi) == 1:
            newvi = np.repeat(newvi, k_new)
        if len(newvi) != k_new:
            raise ValueError("Length of the 'newvi' argument (%d) does not match the number of predicted values (%d)." % (len(newvi), k_new))
    tau2 = x.tau2
    if hetvar is None:
        pi_se = np.atleast_1d(np.sqrt(vpred_pi + tau2 + newvi))
    else:
        hv = np.atleast_1d(np.asarray(hetvar, dtype=float))
        if len(hv) == 1:
            hv = np.repeat(hv, k_new)
        if len(hv) != k_new:
            raise ValueError("Length of the 'hetvar' argument (%d) does not match the number of predicted values (%d)." % (len(hv), k_new))
        pi_se = np.atleast_1d(np.sqrt(vpred_pi + hv + newvi))
    pi_lb = pred - crit * pi_se
    pi_ub = pred + crit * pi_se
    probval = None
    if prob is not None:
        if adjust:
            raise ValueError("Cannot use 'prob' argument when adjust=TRUE.")
        probval = _prob_val(prob, pred, pi_se, pi_dist, pi_ddf)
        if probval is None:
            prob = None
    do_transf = callable(transf)
    if do_transf:
        pred, ci_lb, ci_ub, pi_lb, pi_ub = _apply_tf(transf, targs, [pred, ci_lb, ci_ub, pi_lb, pi_ub])
        se = np.full(k_new, np.nan)
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    pi_lb, pi_ub = _psort(pi_lb, pi_ub)
    if newmods is None and not x.int_only:
        slab = _slab(x)
    else:
        slab = np.arange(1, k_new + 1)
    if k_new == 1 and rnames is None:
        slab = np.array([""], dtype=object)
    if newmods is None and not x.int_only:
        not_na = np.asarray(x.not_na, dtype=bool)
    else:
        not_na = ~np.isnan(pred)
    out = ListRma(pred=pred[not_na], se=se[not_na], ci_lb=ci_lb[not_na], ci_ub=ci_ub[not_na],
                  pi_lb=pi_lb[not_na], pi_ub=pi_ub[not_na], cr_lb=pi_lb[not_na], cr_ub=pi_ub[not_na])
    if prob is not None:
        out.prob = probval[not_na]
    if addx:
        out.X = X_new[not_na].reshape(-1, x.p)
        out.X_names = list(x.X_names)
    out.slab = slab[not_na]
    out.digits = x.digits
    out.method = x.method
    out.transf = do_transf
    out.pred_type = "location"
    if x.test != "z":
        out.ddf = ddf
    out.pi_dist = pi_dist
    if pi_dist == "t":
        out.pi_ddf = pi_ddf
    out.pi_se = pi_se
    if _fe(x) or (do_transf and any(transf is f for f in _INT_FUNS)):
        for nme in ("cr_lb", "cr_ub", "pi_lb", "pi_ub"):
            delattr(out, nme)
    if vcov and not do_transf:
        vc = vcovpred[np.ix_(not_na, not_na)]
        return ListRma(pred=out, vcov=_with_dimnames(vc, out.slab))
    return out


def _default_targs_for(x, transf, targs):
    transf = transf if callable(transf) else None
    return transf, _default_targs(x, transf, targs)


def _prob_val(prob, pred, pi_se, pi_dist, pi_ddf):
    import re
    lower = "<" in prob
    txt = re.sub(r"[<=>]", "", prob)
    try:
        val = float(eval(txt, {"__builtins__": {}}, {}))
    except Exception:  # noqa
        return None
    if pi_dist == "norm":
        z = (val - pred) / pi_se
        return stats.norm.cdf(z) if lower else stats.norm.sf(z)
    z = (val - pred) / pi_se
    return stats.t.cdf(z, pi_ddf) if lower else stats.t.sf(z, pi_ddf)


def _class_vec(x):
    return ["rma.ls", "rma.uni", "rma"] if _kind(x) == "ls" else ["rma.uni", "rma"]


class _Dimnamed(np.ndarray):
    """ndarray carrying R-style row/column names (the slab) for print.vcovmat."""
    names = None


def _with_dimnames(m, names):
    v = np.asarray(m, dtype=float).view(_Dimnamed)
    v.names = [str(z) for z in np.atleast_1d(names)]
    return v


def _predict_ls(x, newmods, intercept, addx, newscale, addz, prob, level, adjust, digits, transf, targs, vcov, ddd):
    int_spec = intercept is not None
    lvl = _level(x.level if level is None else level)
    _check_adjust_logical(adjust)
    transf = transf if callable(transf) else None
    ok = {"pi_type", "predtype", "newvi"}
    ddd2 = dict(ddd)
    predtype, spec_pi_ddf = _parse_predtype(ddd2)
    if newmods is not None and x.int_only and not (x.int_only and np.ndim(newmods) == 0 and float(newmods) == 1):
        if not (np.size(newmods) == 1 and float(np.ravel(newmods)[0]) == 1 and np.ndim(newmods) == 0):
            raise ValueError("Cannot specify new moderator values for models without moderators.")
    if newscale is not None and x.Z_int_only and not (np.size(newscale) == 1 and float(np.ravel(newscale)[0]) == 1):
        raise ValueError("Cannot specify new scale values for models without scale variables.")
    rnames = None
    X_new = Z_new = None
    k_new = None
    if newmods is not None:
        k_new, X_new, singlemod = _new_matrix(newmods, x.p, x.int_incl, x.X_names, "newmods", None, int_spec)
        icpt = x.intercept if intercept is None else intercept
        if not singlemod and X_new.shape[1] == x.p:
            if int_spec:
                warnings.warn("Arguments 'intercept' ignored when 'newmods' includes 'p' columns.")
        else:
            if x.int_incl and not (x.int_only and X_new.shape[1] == 1 and X_new.shape[0] == 1 and X_new[0, 0] == 1):
                X_new = np.column_stack([np.ones(X_new.shape[0]) if icpt else np.zeros(X_new.shape[0]), X_new])
        if X_new.shape[1] != x.p:
            raise ValueError("Dimensions of 'newmods' (%d) do not match the dimensions of the model (%d)." % (X_new.shape[1], x.p))
    Z_k_new = None
    if newscale is not None:
        Z_k_new, Z_new, singlescale = _new_matrix(newscale, x.q, x.Z_int_incl, x.Z_names, "newscale", None, int_spec)
        icpt_z = x.Z_intercept if intercept is None else intercept
        if not singlescale and Z_new.shape[1] == x.q:
            if int_spec:
                warnings.warn("Arguments 'intercept' ignored when 'newscale' includes 'q' columns.")
        else:
            if x.Z_int_incl and not (x.Z_int_only and Z_new.shape[1] == 1 and Z_new.shape[0] == 1 and Z_new[0, 0] == 1):
                if newmods is None:
                    Z_new = np.column_stack([np.ones(Z_new.shape[0]) if icpt_z else np.zeros(Z_new.shape[0]), Z_new])
                else:
                    Z_new = np.column_stack([np.ones(Z_new.shape[0]), Z_new])
        if Z_new.shape[1] != x.q:
            raise ValueError("Dimensions of 'newscale' (%d) do not match the dimensions of the scale model (%d)." % (Z_new.shape[1], x.q))
    pred_mui = True
    tau2_f = None
    if newmods is None:
        if newscale is None:
            k_new, X_new, Z_new = x.k_f, x.X_f, x.Z_f
            tau2_f = np.asarray(x.tau2_f, dtype=float)
        else:
            k_new = Z_k_new
            addx = False
            pred_mui = False
    else:
        if newscale is None:
            Z_new = np.full((k_new, x.q), np.nan)
            tau2_f = np.full(k_new, np.nan)
            addz = False
        else:
            tau2_f = Z_new @ x.alpha
            if x.link == "log":
                tau2_f = np.exp(tau2_f)
            else:
                if np.any(tau2_f < 0):
                    warnings.warn("Negative predicted 'tau2' values constrained to 0.")
                    tau2_f = np.where(tau2_f < 0, 0.0, tau2_f)
            if k_new == 1 and Z_k_new > 1:
                X_new = np.repeat(X_new[:1], Z_k_new, axis=0)
                k_new = Z_k_new
            if len(tau2_f) == 1 and k_new > 1:
                Z_new = np.repeat(Z_new[:1], k_new, axis=0)
                tau2_f = np.repeat(tau2_f, k_new)
            if len(tau2_f) != k_new:
                raise ValueError("Dimensions of 'newmods' (%d) do not match the dimensions of 'newscale' (%d)." % (k_new, len(tau2_f)))
    t_dist = _t_test(x)
    pred = np.full(k_new, np.nan)
    vpred = np.full(k_new, np.nan)
    if pred_mui:
        ddf = x.k - x.p if np.isnan(x.ddf) else x.ddf
        pred = X_new @ x.beta
        vpred = np.einsum("ij,jk,ik->i", X_new, x.vb, X_new)
        crit = _scalar_crit(lvl, adjust, k_new, ddf, t_dist)
        pi_dist = "t" if t_dist else "norm"
    else:
        ddf = x.k - x.q if np.isnan(x.ddf_alpha) else x.ddf_alpha
        pred = Z_new @ x.alpha
        vpred = np.einsum("ij,jk,ik->i", Z_new, x.va, Z_new)
        crit = _scalar_crit(lvl, adjust, k_new, ddf, t_dist)
        pi_dist = None
    vpred = np.where(vpred < 0, np.nan, vpred)
    se = np.sqrt(vpred)
    ci_lb = pred - crit * se
    ci_ub = pred + crit * se
    probval = None
    pi_se = pi_ddf = None
    if pred_mui:
        vcovpred = _sym(X_new @ x.vb @ X_new.T) if vcov else None
        vpred_pi = vpred
        if predtype == "simple":
            crit = stats.norm.isf(lvl / (2 * k_new if adjust else 2))
            vpred_pi = 0.0
            pi_dist = "norm"
        pi_ddf = ddf
        if predtype in ("riley", "t", "tdf"):
            if predtype == "riley":
                pi_ddf = x.k - x.p - x.q
            if predtype == "t":
                pi_ddf = x.k - x.p
            if predtype == "tdf":
                pi_ddf = np.repeat(spec_pi_ddf, k_new)
            pi_ddf = np.maximum(np.atleast_1d(np.asarray(pi_ddf, dtype=float)), 1)
            crit = stats.t.isf(lvl / (2 * k_new if adjust else 2), pi_ddf)
            pi_dist = "t"
        newvi = ddd2.get("newvi")
        if newvi is None:
            newvi = 0.0
        else:
            newvi = np.atleast_1d(np.asarray(newvi, dtype=float))
            if len(newvi) == 1:
                newvi = np.repeat(newvi, k_new)
            if len(newvi) != k_new:
                raise ValueError("Length of the 'newvi' argument (%d) does not match the number of predicted values (%d)." % (len(newvi), k_new))
        pi_se = np.atleast_1d(np.sqrt(vpred_pi + tau2_f + newvi))
        pi_lb = pred - crit * pi_se
        pi_ub = pred + crit * pi_se
        if prob is not None:
            if adjust:
                raise ValueError("Cannot use 'prob' argument when adjust=TRUE.")
            probval = _prob_val(prob, pred, pi_se, pi_dist, pi_ddf)
            if probval is None:
                prob = None
    else:
        vcovpred = _sym(Z_new @ x.va @ Z_new.T) if vcov else None
        pi_lb = np.full(k_new, np.nan)
        pi_ub = np.full(k_new, np.nan)
        pi_lb = pi_lb[:1] if False else pi_lb
        prob = None
    do_transf = callable(transf)
    if do_transf:
        pred, ci_lb, ci_ub, pi_lb, pi_ub = _apply_tf(transf, targs, [pred, ci_lb, ci_ub, pi_lb, pi_ub])
        se = np.full(k_new, np.nan)
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    pi_lb, pi_ub = _psort(pi_lb, pi_ub)
    if not pred_mui and x.link == "identity" and not do_transf:
        if np.any(pred < 0):
            warnings.warn("Negative predicted 'tau2' values constrained to 0.")
        pred = np.where(pred < 0, 0.0, pred)
        ci_lb = np.where(ci_lb < 0, 0.0, ci_lb)
        ci_ub = np.where(ci_ub < 0, 0.0, ci_ub)
    if pred_mui:
        slab = _slab(x) if newmods is None else np.arange(1, k_new + 1)
    else:
        slab = _slab(x) if newscale is None else np.arange(1, k_new + 1)
    if k_new == 1 and rnames is None:
        slab = np.array([""], dtype=object)
    if pred_mui:
        not_na = np.asarray(x.not_na, dtype=bool) if newmods is None else ~np.isnan(pred)
    else:
        not_na = np.asarray(x.not_na, dtype=bool) if newscale is None else ~np.isnan(pred)
    out = ListRma(pred=pred[not_na], se=se[not_na], ci_lb=ci_lb[not_na], ci_ub=ci_ub[not_na],
                  pi_lb=pi_lb[not_na], pi_ub=pi_ub[not_na], cr_lb=pi_lb[not_na], cr_ub=pi_ub[not_na])
    if prob is not None:
        out.prob = probval[not_na]
    if addx:
        out.X = X_new[not_na].reshape(-1, x.p)
        out.X_names = list(x.X_names)
    if addz:
        out.Z = Z_new[not_na].reshape(-1, x.q)
        out.Z_names = list(x.Z_names)
    out.slab = slab[not_na]
    if _fe(x) or not pred_mui:
        for nme in ("cr_lb", "cr_ub", "pi_lb", "pi_ub"):
            delattr(out, nme)
    out.digits = x.digits
    out.method = x.method
    out.transf = do_transf
    out.pred_type = "location" if pred_mui else "scale"
    if x.test != "z":
        out.ddf = ddf
    if pred_mui:
        out.pi_dist = pi_dist
        if pi_dist == "t":
            out.pi_ddf = pi_ddf
        out.pi_se = pi_se
    if vcov and not do_transf:
        return ListRma(pred=out, vcov=_with_dimnames(vcovpred[np.ix_(not_na, not_na)], out.slab))
    return out


def _scalar_crit(lvl, adjust, k_new, ddf, t_dist):
    div = 2 * k_new if adjust else 2
    if t_dist:
        return stats.t.isf(lvl / div, ddf) if ddf > 0 else np.nan
    return stats.norm.isf(lvl / div)


# ---------------------------------------------------------------------------
# confint (dispatch; rma.uni code is _confint_uni above)
# ---------------------------------------------------------------------------

def confint(x, level=None, fixed=False, random=True, type=None, transf=None, targs=None, control=None, alpha=None,
            parm=None, digits=None, verbose=False, **ddd):
    """R: confint.rma.uni(), confint.rma.ls(), confint.rma.mh(), confint.rma.peto()."""
    _chk_rma(x)
    kind = _kind(x)
    if digits is not None:
        res = confint(x, level=level, fixed=fixed, random=random, type=type, transf=transf, targs=targs,
                      control=control, alpha=alpha, parm=parm, digits=None, verbose=verbose, **ddd)
        newd = _digits_of(x, digits)
        for r in (getattr(res, "parts", None) or [res]):
            r.digits = newd
        return res
    if kind in ("mh", "peto"):
        return _confint_mh(x, level, transf, targs, parm)
    if kind == "ls":
        from .w2_confint_ls import confint_ls
        return confint_ls(x, level=level, fixed=fixed, alpha=alpha, transf=transf, targs=targs, control=control,
                          verbose=verbose, **ddd)
    if parm is not None:
        warnings.warn("Argument 'parm' (currently) ignored.")
    if alpha is not None:
        raise TypeError("confint() got an unexpected keyword argument 'alpha'.")
    transf = transf if callable(transf) else None
    targs = _default_targs(x, transf, targs)
    if type is not None and str(type).lower() == "genq" and x.method not in ("GENQ", "GENQM"):
        raise ValueError('Model must be fitted with method="GENQ" or method="GENQM" to use this method.')
    return _confint_uni(x, level=level, fixed=fixed, random=random, type=type, transf=transf, targs=targs,
                        control=control, **ddd)


def _confint_mh(x, level, transf, targs, parm):
    if parm is not None:
        warnings.warn("Argument 'parm' (currently) ignored.")
    lvl = _level(x.level if level is None else level)
    crit = stats.norm.isf(lvl / 2)
    beta = x.beta
    ci_lb = beta - crit * x.se
    ci_ub = beta + crit * x.se
    if transf is True and (x.measure in ("OR", "RR", "IRR") or _kind(x) == "peto"):
        transf = np.exp
    if callable(transf):
        beta, ci_lb, ci_ub = _apply_tf(transf, targs, [beta, ci_lb, ci_ub])
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    res = ListRma(fixed=np.column_stack([beta, ci_lb, ci_ub]), fixed_rows=[""],
                  fixed_cols=["estimate", "ci.lb", "ci.ub"], digits=x.digits)
    return res


# ---------------------------------------------------------------------------
# fit statistics: logLik, deviance, AIC, BIC, fitstats
# ---------------------------------------------------------------------------

def _use_reml(x, REML):
    if REML is None or _is_rma_any(REML):
        return x.method == "REML"
    return bool(REML)


def logLik(x, REML=None):
    _chk_rma_any(x)
    return x.fit_stats["REML" if _use_reml(x, REML) else "ML"]["ll"]


def deviance(x, REML=None):
    _chk_rma_any(x)
    return x.fit_stats["REML" if _use_reml(x, REML) else "ML"]["dev"]


def _chk_same_data(objs):
    ref = np.asarray(objs[0].yi, dtype=float)
    for o in objs[1:]:
        a = np.asarray(o.yi, dtype=float)
        if a.shape != ref.shape or not np.array_equal(a, ref):
            warnings.warn("Models not all fitted to the same data.")
            return


def _ic(x, others, correct, k, label, names):
    _chk_rma_any(x)
    row = "AICc" if correct else "AIC"
    col = "REML" if x.method == "REML" else "ML"
    if not others:
        return x.fit_stats[col][row]
    objs = (x,) + tuple(others)
    vals = [o.fit_stats[col][row] for o in objs]
    dfs = [o.parms for o in objs]
    _chk_same_data(objs)
    rn = names if names is not None else ["obj%d" % (i + 1) for i in range(len(objs))]
    return {"df": np.array(dfs, dtype=float), "AICc" if correct else "AIC": np.array(vals, dtype=float),
            ".rownames": rn}


def AIC(x, *others, k=2, correct=False, names=None):
    """R: AIC.rma(); with several models returns data.frame-like dict(df, AIC)."""
    return _ic(x, others, correct, k, "AIC", names)


def BIC(x, *others, names=None):
    _chk_rma_any(x)
    col = "REML" if x.method == "REML" else "ML"
    if not others:
        return x.fit_stats[col]["BIC"]
    objs = (x,) + tuple(others)
    vals = [o.fit_stats[col]["BIC"] for o in objs]
    dfs = [o.parms for o in objs]
    _chk_same_data(objs)
    rn = names if names is not None else ["obj%d" % (i + 1) for i in range(len(objs))]
    return {"df": np.array(dfs, dtype=float), "BIC": np.array(vals, dtype=float), ".rownames": rn}


_FS_ROWS = ("ll", "dev", "AIC", "BIC", "AICc")
_FS_NAMES = ("logLik", "deviance", "AIC", "BIC", "AICc")


def fitstats(x, *others, REML=None, names=None):
    """R: fitstats.rma(): a (5 x n) matrix with rows logLik, deviance, AIC, BIC, AICc; returned as
    {column name: {row name: value}} (columns are 'ML'/'REML' for one model)."""
    _chk_rma_any(x)
    if REML is None:
        REML = x.method == "REML"
    col = "REML" if REML else "ML"
    objs = (x,) + tuple(others)
    if not others:
        names = [col]
    else:
        if names is None:
            names = ["obj%d" % (i + 1) for i in range(len(objs))]
        _chk_same_data(objs)
    return {n: NamedVec((r2, o.fit_stats[col][r1]) for r1, r2 in zip(_FS_ROWS, _FS_NAMES)) for n, o in zip(names, objs)}


# ---------------------------------------------------------------------------
# anova
# ---------------------------------------------------------------------------

def _hyp_strings(M, rnames, rhs, dg_est):
    m = M.shape[0]
    hyp = []
    for j in range(m):
        Mj = np.array([float(r_round(v, dg_est)) for v in M[j]])
        sel = Mj != 0
        h = " + ".join("%s*%s" % (r_num_str(v), n) for v, n, s in zip(Mj, rnames, sel) if s)
        h = h.replace("1*", "")
        h = h.replace("+ -", "- ")
        hyp.append(h)
    if np.array_equal(rhs, np.zeros(m)):
        hyp = [h + " = 0" for h in hyp]
    elif len(set(rhs.tolist())) == 1:
        hyp = [h + " = " + r_num_str(r_round(rhs[0], dg_est)) for h in hyp]
    else:
        hyp = [h + " = " + ("%.*f" % (int(dg_est), r)) for h, r in zip(hyp, rhs)]
    return hyp


def _hyp_frame(hyp):
    # R: data.frame with one column named "" and row names "1:", "2:", ...; jsonlite names the column "1"
    return {"1": list(hyp), ".rownames": ["%d:" % (i + 1) for i in range(len(hyp))]}


def _get_dg(x, digits):
    from ._print import get_digits
    return get_digits(getattr(x, "digits", None), digits)


def _as_rows(M, name):
    M = np.asarray(M)
    if M.dtype.kind in "OUS":
        raise ValueError("Argument '%s' must be a numeric vector/matrix." % name)
    M = M.astype(float)
    return M.reshape(1, -1) if M.ndim <= 1 else M


def anova(x, object2=None, btt=None, X=None, att=None, Z=None, rhs=None, adjust=None, digits=None, refit=False,
          **ddd):
    """R: anova.rma() for rma.uni and rma.ls: Wald tests (btt, att, X, Z) and full-versus-reduced comparisons."""
    _chk_rma(x)
    kind = _kind(x)
    if kind in ("mh", "peto"):
        raise ValueError("Method not applicable to objects of class \"rma.%s\"." % kind)
    ok = {"test", "L", "verbose", "fixed", "df", "abbrev"}
    bad = [k for k in ddd if k not in ok]
    if bad:
        warnings.warn("Extra argument(s) (%s) disregarded." % ", ".join(bad))
    dg = _get_dg(x, digits)
    if ddd.get("L") is not None:
        X = ddd["L"]
    fixed = ddd.get("fixed") is True
    if att is not None and kind != "ls":
        raise ValueError("Can only specify 'att' for location-scale models.")
    if Z is not None and kind != "ls":
        raise ValueError("Can only specify 'Z' for location-scale models.")
    if adjust is not None:
        if isinstance(adjust, (bool, np.bool_)):
            adjust = "bonferroni" if adjust else "none"
        try:
            adjust = match_arg(adjust, ("holm", "hochberg", "hommel", "bonferroni", "BH", "BY", "fdr", "none"))
        except ValueError:
            raise ValueError("Unknown 'adjust' method specified (see 'help(p.adjust)' for options).")
    if object2 is None:
        if X is None and Z is None:
            if kind == "ls" and att is not None:
                return _anova_att(x, btt, att, rhs, adjust, dg, fixed, digits)
            return _anova_btt(x, btt, rhs, adjust, dg, fixed, digits)
        if kind == "ls" and Z is not None:
            if X is not None:
                raise ValueError("Can only specify either 'X' or 'Z', but not both.")
            return _anova_lincomb(x, Z, rhs, adjust, dg, ddd, scale=True)
        return _anova_lincomb(x, X, rhs, adjust, dg, ddd, scale=False)
    return _anova_models(x, object2, ddd, refit, dg)


def _expand_rhs(rhs, m, what):
    if rhs is None:
        return np.zeros(m)
    r = np.atleast_1d(np.asarray(rhs, dtype=float))
    if len(r) == 1:
        r = np.repeat(r, m)
    if len(r) != m:
        raise ValueError("Length of 'rhs' (%d) does not match the number of %s (%d)." % (len(r), what, m))
    return r


def _anova_btt(x, btt, rhs, adjust, dg, fixed, digits):
    if btt is None:
        btt_ = x.btt
    else:
        if isinstance(btt, (list, tuple)) and len(btt) > 0 and isinstance(btt[0], str) or \
                (isinstance(btt, (list, tuple)) and len(btt) > 0 and isinstance(btt[0], (list, tuple, np.ndarray))):
            if rhs is not None:
                raise ValueError("Cannot use 'rhs' argument when specifying a list for 'btt'.")
            items = list(btt)
            sav = [anova(x, btt=b, digits=digits, fixed=fixed) for b in items]
            if adjust is not None:
                pv = p_adjust([s.QMp for s in sav], adjust)
                for s, pj in zip(sav, pv):
                    s.QMp = pj
            return ListRma(**{_format_btt_key(b): s for b, s in zip(items, sav)})
        btt_ = _set_btt(btt, x.p, x.int_incl, x.X_names, fixed=fixed)
    m = len(btt_)
    rhs_ = _expand_rhs(rhs, m, "coefficients tested")
    beta = x.beta.copy()
    idx = [b - 1 for b in btt_]
    beta[idx] = beta[idx] - rhs_
    QM = _chol_quad(x.vb[np.ix_(idx, idx)], beta[idx])
    if _t_test(x):
        QM = QM / m
        QMdf = (m, x.QMdf[1])
        QMp = stats.f.sf(QM, QMdf[0], QMdf[1])
    else:
        QMdf = (m, np.nan)
        QMp = stats.chi2.sf(QM, QMdf[0])
    if adjust is not None:
        QMp = float(p_adjust([QMp], adjust)[0])
    return ListRma(QM=QM, QMdf=QMdf, QMp=QMp, btt=btt_, k=x.k, p=x.p, m=m, test=x.test, digits=x.digits if digits is None else digits,
                   type="Wald.btt", class_=_class_vec(x))


def _format_btt_key(b):
    from ._print import format_btt
    if isinstance(b, str):
        return b
    return format_btt(list(np.atleast_1d(b)))


def _anova_att(x, btt, att, rhs, adjust, dg, fixed, digits):
    if btt is not None:
        raise ValueError("Can only specify either 'btt' or 'att', but not both.")
    if isinstance(att, (list, tuple)) and len(att) > 0 and (isinstance(att[0], str) or isinstance(att[0], (list, tuple, np.ndarray))):
        if rhs is not None:
            raise ValueError("Cannot use 'rhs' argument when specifying a list for 'att'.")
        items = list(att)
        sav = [anova(x, att=a, digits=digits, fixed=fixed) for a in items]
        if adjust is not None:
            pv = p_adjust([s.QSp for s in sav], adjust)
            for s, pj in zip(sav, pv):
                s.QSp = pj
        return ListRma(**{_format_btt_key(b): s for b, s in zip(items, sav)})
    att_ = _set_btt(att, x.q, x.Z_int_incl, x.Z_names, fixed=fixed)
    m = len(att_)
    rhs_ = _expand_rhs(rhs, m, "coefficients tested")
    alpha = x.alpha.copy()
    idx = [a - 1 for a in att_]
    alpha[idx] = alpha[idx] - rhs_
    QS = _chol_quad(x.va[np.ix_(idx, idx)], alpha[idx])
    if _t_test(x):
        QS = QS / m
        QSdf = (m, x.QSdf[1])
        QSp = stats.f.sf(QS, QSdf[0], QSdf[1])
    else:
        QSdf = (m, np.nan)
        QSp = stats.chi2.sf(QS, QSdf[0])
    if adjust is not None:
        QSp = float(p_adjust([QSp], adjust)[0])
    return ListRma(QS=QS, QSdf=QSdf, QSp=QSp, att=att_, k=x.k, q=x.q, m=m, test=x.test,
                   digits=x.digits if digits is None else digits, type="Wald.att")


def _anova_lincomb(x, M, rhs, adjust, dg, ddd, scale):
    if scale:
        npar, names, int_incl, label = x.q, x.alpha_names, x.Z_int_incl, "Z"
        coefv, vc, ddf0 = x.alpha, x.va, x.ddf_alpha
        what = "scale coefficients"
    else:
        npar, names, int_incl, label = x.p, x.beta_names, x.int_incl, "X"
        coefv, vc, ddf0 = x.beta, x.vb, x.ddf
        what = "location" if _kind(x) == "ls" else "model"
        what += " coefficients"
    M = _as_rows(M, label)
    if int_incl and M.shape[1] == npar - 1:
        M = np.column_stack([np.ones(M.shape[0]), M])
    if M.shape[1] != npar:
        raise ValueError("Length or number of columns of '%s' (%d) does not match the number of %s (%d)."
                         % (label, M.shape[1], what, npar))
    m = M.shape[0]
    rhs_ = _expand_rhs(rhs, m, "linear combinations")
    ddf_a = np.atleast_1d(np.asarray(ddf0, dtype=float))
    t_test = _t_test(x)
    if t_test:
        if len(ddf_a) == 1:
            ddf = np.repeat(ddf_a, m)
        else:
            ddf = np.array([np.min(ddf_a[M[j] != 0]) for j in range(m)])
    else:
        ddf = np.full(m, np.nan)
    Mb = M @ coefv - rhs_
    vMb = M @ vc @ M.T
    se = np.sqrt(np.diag(vMb))
    with np.errstate(all="ignore"):
        zval = Mb / se
    if t_test:
        if scale:
            pval = 2 * stats.t.sf(np.abs(zval), ddf_a[0]) if ddf_a[0] > 0 else np.full(m, np.nan)
        else:
            pval = np.array([2 * stats.t.sf(abs(zval[j]), ddf[j]) if ddf[j] > 0 else np.nan for j in range(m)])
    else:
        pval = 2 * stats.norm.sf(np.abs(zval))
    QM = QMp = np.nan
    QMdf = np.nan
    QMdf_ok = False
    if np.linalg.matrix_rank(M) == m:
        QM = _chol_quad(vMb, Mb)
        if t_test:
            QM = QM / m
            if scale:
                QMdf = (m, x.QSdf[1])
                QMp = stats.f.sf(QM, QMdf[0], QMdf[1]) if QMdf[1] > 0 else np.nan
            else:
                QMdf = (m, np.min(ddf))
                QMp = stats.f.sf(QM, QMdf[0], QMdf[1]) if QMdf[1] > 0 else np.nan
        else:
            QMdf = (m, np.nan)
            QMp = stats.chi2.sf(QM, QMdf[0])
        QMdf_ok = True
    elif scale:
        # R quirk: QSdf is only defined inside the full-rank branch, so the list() below fails
        raise ValueError("object 'QSdf' not found")
    hyp = _hyp_strings(M, names, rhs_, dg["est"])
    if ddd.get("abbrev") is True:
        hyp = [h.replace("factor(", "").replace(")", "") for h in hyp]
    if adjust is not None:
        pval = p_adjust(pval, adjust)
    hypf = _hyp_frame(hyp)
    digits_ = x.digits
    if scale:
        return ListRma(QS=QM, QSdf=QMdf, QSp=QMp, hyp=hypf, Za=Mb, se=se, zval=zval, pval=pval, k=x.k, q=x.q, m=m,
                       test=x.test, ddf=x.ddf_alpha, digits=digits_, type="Wald.Za")
    return ListRma(QM=QM, QMdf=QMdf, QMp=QMp, hyp=hypf, Xb=Mb.reshape(-1, 1), se=se, zval=zval, pval=pval, k=x.k,
                   p=x.p, m=m, test=x.test, ddf=ddf, digits=digits_, type="Wald.Xb")


def _same_arr(a, b):
    a = np.asarray(a)
    b = np.asarray(b)
    return a.shape == b.shape and np.array_equal(a, b)


def _lm_sigma2(mod):
    w = (1 / mod.vi if mod.weights is None else np.asarray(mod.weights, dtype=float)) if mod.weighted else np.ones(mod.k)
    sw = np.sqrt(w)
    Xd = np.column_stack([np.ones(mod.k), mod.X])
    b, *_ = np.linalg.lstsq(Xd * sw[:, None], mod.yi * sw, rcond=None)
    rss = np.sum(w * (mod.yi - Xd @ b) ** 2)
    return rss / (mod.k - np.linalg.matrix_rank(Xd * sw[:, None]))


def _is_nested(Xf, Xr):
    """R: .is.nested(): every column of the reduced X lies in the column space of the full X."""
    try:
        return np.linalg.matrix_rank(np.column_stack([Xf, Xr])) == np.linalg.matrix_rank(Xf)
    except Exception:  # noqa
        return True


def _anova_models(x, object2, ddd, refit, dg):
    if not _is_rma(object2):
        raise TypeError("Argument 'object2' must be an object of class \"rma\".")
    if isinstance(object2, RmaMh):
        raise ValueError("Function not applicable to objects of class \"rma.mh\" or \"rma.peto\".")
    if type(x) is not type(object2):
        raise ValueError("Class of 'object' must be the same as class of 'object2'.")
    test = "LRT" if ddd.get("test") is None else match_arg(ddd["test"], ("LRT", "Wald"))
    df = ddd.get("df")
    model_f, model_r = x, object2
    parms_f, parms_r = model_f.parms, model_r.parms
    if df is None and parms_f == parms_r:
        raise ValueError("Models have the same number of parameters.")
    if df is None and parms_f < parms_r:
        model_f, model_r = object2, x
        parms_f, parms_r = model_f.parms, model_r.parms
    if not (_same_arr(model_f.yi, model_r.yi) and _same_arr(model_f.vi, model_r.vi)):
        raise ValueError("The observed outcomes and/or sampling variances are not equal in the full and reduced model.")
    if test == "Wald" and model_f.method != model_r.method:
        raise ValueError("Full and reduced model must use the same 'method' for the model fitting.")
    FE = ("FE", "EE", "CE")
    if model_f.method in FE and model_r.method not in FE:
        raise ValueError("Full model uses a fixed- and reduced model uses a random/mixed-effects model.")
    if (model_f.method == "ML" and model_r.method == "REML") or (model_r.method == "ML" and model_f.method == "REML"):
        raise ValueError("Mismatch between the use of %s and %s estimation in the full versus reduced model."
                         % (model_f.method, model_r.method))
    if test == "LRT" and (model_f.method not in FE + ("ML", "REML") or model_r.method not in FE + ("ML", "REML")):
        warnings.warn("LRTs should be based on ML/REML estimation.")
    same_X = _same_arr(model_f.X, model_r.X)
    if test == "LRT" and model_f.method == "REML" and not same_X:
        if refit:
            if isinstance(model_f, RmaLs):
                raise NotImplementedInPort("anova(refit=TRUE) for location-scale models is not ported.")

            def _re(mod):
                return rma_uni(mod.yi, mod.vi, weights=mod.weights, mods=_xdict(mod), intercept=False, method="ML",
                               weighted=mod.weighted, test=mod.test, level=mod.level,
                               tau2=mod.tau2 if mod.tau2_fix else None, control=mod.control, skipr2=True)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                model_f, model_r = _re(model_f), _re(model_r)
            parms_f, parms_r = model_f.parms, model_r.parms
        else:
            warnings.warn("REML comparisons not meaningful for models with different fixed effects\n"
                          "(use 'refit=TRUE' to refit both models based on ML estimation).")
    if test == "LRT" and not _same_arr(model_f.X, model_r.X) and not _is_nested(model_f.X, model_r.X):
        warnings.warn("The models being compared appear not to be nested.")
    plain = not isinstance(x, RmaLs)
    if plain:
        if model_f.method in FE:
            s2f, s2r = _lm_sigma2(model_f), _lm_sigma2(model_r)
            R2 = 100 * max(0.0, (s2r - s2f) / s2r)
        elif model_r.tau2 == 0:
            R2 = 0.0
        else:
            R2 = 100 * max(0.0, (model_r.tau2 - model_f.tau2) / model_r.tau2)
        tau2_f, tau2_r = model_f.tau2, model_r.tau2
    else:
        R2 = np.nan
        tau2_f = tau2_r = np.nan
    if test == "LRT":
        if df is None:
            parms_diff = parms_f - parms_r
        else:
            parms_f = parms_f + df
            parms_diff = df
        col = "REML" if model_f.method == "REML" else "ML"
        LRT = model_r.fit_stats[col]["dev"] - model_f.fit_stats[col]["dev"]
        LRT = max(LRT, 0.0)
        pval = stats.chi2.sf(LRT, parms_diff)
        names = ("ll", "dev", "AIC", "BIC", "AICc")
        return ListRma(fit_stats_f=NamedVec((n, model_f.fit_stats[col][n]) for n in names),
                       fit_stats_r=NamedVec((n, model_r.fit_stats[col][n]) for n in names), parms_f=parms_f,
                       parms_r=parms_r, LRT=LRT, pval=pval, QE_f=model_f.QE, QE_r=model_r.QE, tau2_f=tau2_f,
                       tau2_r=tau2_r, R2=R2, method=model_f.method, class_f=_class_vec(model_f), digits=x.digits,
                       type="LRT")
    btt_names = [n for n in model_f.X_names if n not in model_r.X_names]
    if not btt_names:
        raise ValueError("Full and reduced models appear to contain the same moderators.")
    if [n for n in model_r.X_names if n not in model_f.X_names]:
        raise ValueError("There are coefficients in the reduced model that are not in the full model.")
    return anova(model_f, btt=[model_f.X_names.index(n) + 1 for n in btt_names])


# ---------------------------------------------------------------------------
# simple extractors: coef, vcov, fitted, residuals, weights, df.residual, nobs
# ---------------------------------------------------------------------------

def _nn(x):
    return np.asarray(x.not_na, dtype=bool)


def coef(x, type=None, **ddd):
    """R: coef.rma(): named vector of the model coefficients (ls: list(beta, alpha))."""
    _chk_rma(x)
    cb = NamedVec(zip(x.beta_names, np.asarray(x.beta, dtype=float).ravel()))
    if type == "beta":
        return cb
    if isinstance(x, RmaLs):
        ca = NamedVec(zip(x.alpha_names, np.asarray(x.alpha, dtype=float).ravel()))
        if type == "alpha":
            return ca
        return {"beta": cb, "alpha": ca}
    return cb


def vcov(x, type="fixed", **ddd):
    """R: vcov.rma()."""
    _chk_rma(x)
    type = match_arg(type, ("fixed", "beta", "alpha", "delta", "obs", "marginal", "fitted", "resid"))
    if type == "fixed":
        if isinstance(x, RmaLs):
            return ListRma(beta=x.vb, alpha=x.va)
        return x.vb
    if type == "beta":
        return x.vb
    if type == "alpha":
        if not isinstance(x, RmaLs):
            raise ValueError("Can only extract var-cov matrix of alpha coefficients for location-scale models.")
        return x.va
    if type == "delta":
        raise ValueError("Can only extract var-cov matrix of delta coefficients for selection models.")
    if type in ("obs", "marginal"):
        if not isinstance(x, RmaUni):
            raise ValueError("Extraction of marginal var-cov matrix not available for objects of this class.")
        return np.asarray(x.M, dtype=float)
    if type == "fitted":
        out = x.X_f @ x.vb @ x.X_f.T
        nn = _nn(x)
        return out[np.ix_(nn, nn)]
    # resid
    H = hatvalues(x, type="matrix")
    ImH = np.eye(x.k) - H
    return ImH @ np.asarray(x.M, dtype=float) @ ImH.T


def fitted(x, **ddd):
    """R: fitted.rma() (rma.ls: dict(location, scale))."""
    _chk_rma_any(x)
    out = (x.X_f @ x.beta)[_nn(x)]
    if isinstance(x, RmaLs):
        return {"location": out, "scale": (x.Z_f @ x.alpha)[_nn(x)]}
    return out


def df_residual(x, **ddd):
    _chk_rma_any(x)
    return x.k_eff - x.p_eff


def nobs(x, all=False, **ddd):
    _chk_rma_any(x)
    if all:
        sub = getattr(x, "subset", None)
        if sub is not None:
            sub = np.asarray(sub)
            # R stores a logical mask (sum = number kept); the port may hold a 0-based index array (count = length)
            sub = int(np.sum(sub)) if sub.dtype == bool else int(sub.size)
        return NamedVec([("studies", x.k), ("data", x.k_all), ("subset", 0 if sub is None else sub),
                         ("not.na", int(np.sum(x.not_na))), ("effective", x.k_eff),
                         ("df.residual", x.k_eff - x.p_eff)])
    return x.k


def _clean0(v):
    v = np.array(v, dtype=float)
    v[np.abs(v) < 100 * np.finfo(float).eps] = 0.0
    return v


def residuals(x, type="response", **ddd):
    """R: residuals.rma()."""
    _chk_rma(x)
    type = match_arg(type, ("response", "rstandard", "rstudent", "pearson", "cholesky"))
    mhp = isinstance(x, RmaMh)
    if mhp and type == "pearson":
        type = "rstandard"
    nn = _nn(x)
    if type == "rstandard":
        return np.asarray(rstandard(x).z, dtype=float)
    if type == "rstudent":
        return np.asarray(rstudent(x).z, dtype=float)
    if type == "response":
        out = _clean0(x.yi_f - x.X_f @ x.beta)
    elif type == "pearson":
        out = _clean0(x.yi_f - x.X_f @ x.beta)
        se = np.full(x.k_f, np.nan)
        se[nn] = np.sqrt(np.diag(np.asarray(x.M, dtype=float)))
        out = out / se
    else:
        if mhp:
            raise ValueError("Extraction of Cholesky residuals not available for objects of class \"rma.mh\", "
                             "\"rma.peto\", or \"rma.glmm\".")
        e = _clean0(x.yi - x.X @ x.beta)
        try:
            L = np.linalg.cholesky(np.linalg.inv(np.asarray(x.M, dtype=float))).T
        except np.linalg.LinAlgError:
            raise ValueError("Could not take Cholesky decomposition of the marginal var-cov matrix.")
        out = np.full(x.k_f, np.nan)
        out[nn] = L @ e
    return out[nn]


def _wi_mhpeto(x):
    od = x.outdat
    if isinstance(x, RmaPeto):
        n1i, n2i = od["ai"] + od["bi"], od["ci"] + od["di"]
        Ni = od["ai"] + od["bi"] + od["ci"] + od["di"]
        xt, yt = od["ai"] + od["ci"], od["bi"] + od["di"]
        return xt * yt * (n1i / Ni) * (n2i / Ni) / (Ni - 1)
    if x.measure in ("RR", "OR", "RD"):
        Ni = od["ai"] + od["bi"] + od["ci"] + od["di"]
        if x.measure == "OR":
            return (od["bi"] / Ni) * od["ci"]
        if x.measure == "RR":
            return (od["ci"] / Ni) * (od["ai"] + od["bi"])
        return ((od["ai"] + od["bi"]) / Ni) * (od["ci"] + od["di"])
    Ti = od["t1i"] + od["t2i"]
    if x.measure == "IRR":
        return (od["x2i"] / Ti) * od["t1i"]
    return (od["t1i"] / Ti) * od["t2i"]


def weights(x, type="diagonal", **ddd):
    """R: weights.rma.uni() / weights.rma.mh() / weights.rma.peto()."""
    _chk_rma(x)
    type = match_arg(type, ("diagonal", "matrix"))
    if isinstance(x, RmaMh):
        wi = np.asarray(_wi_mhpeto(x), dtype=float)
        W = np.diag(wi)
    else:
        if x.weighted:
            wi = np.asarray(1 / (x.vi + x.tau2) if x.weights is None else x.weights, dtype=float)
            wi = np.broadcast_to(wi, (x.k,)).copy()
        else:
            wi = np.full(x.k, 1.0 / x.k)
        W = np.diag(wi)
    if type == "diagonal":
        return wi / np.sum(wi) * 100
    return W


# ---------------------------------------------------------------------------
# rstandard / rstudent / influence family (uni, ls where R allows it, mh, peto)
# ---------------------------------------------------------------------------

def _digits_of(x, digits):
    from ._print import get_digits
    return get_digits(getattr(x, "digits", None), digits)


def _rstandard_uni(x, type, digits):
    if type not in ("marginal", "conditional"):
        raise ValueError("'arg' should be one of \"marginal\", \"conditional\"")
    if type == "conditional" and (x.weights is not None or not x.weighted):
        raise ValueError("Extraction of conditional residuals not available for models with non-standard weights.")
    H = hatvalues(x, type="matrix")
    ImH = np.eye(x.k) - H
    if type == "marginal":
        ei = _clean0(x.yi - x.X @ x.beta)
        ve = ImH @ np.asarray(x.M, dtype=float) @ ImH.T
        sei = np.sqrt(np.diag(ve))
    else:
        tau2 = np.broadcast_to(np.asarray(x.tau2, dtype=float), (x.k,))
        li = tau2 / (tau2 + x.vi)
        pred = li * x.yi + (1 - li) * (x.X @ x.beta)
        ei = x.yi - pred
        sei = np.sqrt(x.vi ** 2 * 1 / (x.vi + tau2) * (1 - np.diag(H)))
    return ListRma(resid=ei, se=sei, z=ei / sei, slab=_slab(x)[_nn(x)], digits=_digits_of(x, digits))


def _rstandard_mh(x, digits):
    resid = _clean0(x.yi_f - x.beta[0])
    se = np.sqrt(x.vi_f)
    z = resid / se
    ok = np.asarray(x.not_na_yivi, dtype=bool)
    ok = ok if len(ok) == len(resid) else np.ones(len(resid), dtype=bool)
    return ListRma(resid=resid[ok], se=se[ok], z=z[ok], slab=_slab(x)[ok], digits=_digits_of(x, digits))


def rstandard(x, type="marginal", digits=None, **ddd):
    """R: rstandard.rma.uni(), rstandard.rma.mh(), rstandard.rma.peto()."""
    _chk_rma(x)
    if isinstance(x, RmaMh):
        return _rstandard_mh(x, digits)
    return _rstandard_uni(x, type, digits)


def _mh_loo(x, outdat, mask, extra=None):
    """Refit an rma.mh / rma.peto object to the rows of `outdat` selected by `mask`."""
    kw = dict(add=x.add, to=x.to, drop00=x.drop00, level=x.level, subset=mask)
    if isinstance(x, RmaPeto):
        kw["ai"], kw["bi"], kw["ci"], kw["di"] = (outdat[n] for n in ("ai", "bi", "ci", "di"))
        return rma_peto(**kw)
    kw.update(measure=x.measure, correct=x.correct)
    if x.measure in ("RR", "OR", "RD"):
        kw["ai"], kw["bi"], kw["ci"], kw["di"] = (outdat[n] for n in ("ai", "bi", "ci", "di"))
    else:
        kw["x1i"], kw["x2i"], kw["t1i"], kw["t2i"] = (outdat[n] for n in ("x1i", "x2i", "t1i", "t2i"))
    return rma_mh(**kw)


def _rstudent_mh(x, digits):
    delpred = np.full(x.k_f, np.nan)
    vdelpred = np.full(x.k_f, np.nan)
    nn = _nn(x)
    for i in range(x.k_f):
        if not nn[i]:
            continue
        mask = np.ones(x.k_f, dtype=bool)
        mask[i] = False
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                res = _mh_loo(x, x.outdat_f, mask)
        except Exception:  # noqa
            continue
        delpred[i] = res.beta[0]
        vdelpred[i] = res.vb[0, 0]
    resid = _clean0(x.yi_f - delpred)
    with np.errstate(all="ignore"):
        se = np.sqrt(x.vi_f + vdelpred)
        z = resid / se
    ok = np.asarray(x.not_na_yivi, dtype=bool)
    ok = ok if len(ok) == len(resid) else np.ones(len(resid), dtype=bool)
    return ListRma(resid=resid[ok], se=se[ok], z=z[ok], slab=_slab(x)[ok], digits=_digits_of(x, digits))


def _bool_any_na(M):
    """apply(abs(M) > 1, 1, any) with R's NA logic: True if any TRUE, else NA (here False) if any NA."""
    with np.errstate(invalid="ignore"):
        return np.any(np.abs(M) > 1, axis=1)


def influence(x, digits=None, progbar=False, **ddd):
    """R: influence.rma.uni()."""
    if not isinstance(x, RmaUni) or isinstance(x, RmaLs):
        raise ValueError("Method not available for objects of this class.")
    if x.k == 1:
        raise ValueError("Stopped because k = 1.")
    bad = [k_ for k_ in ddd if k_ not in ("btt", "measure", "time", "code1", "code2")]
    if bad:
        warnings.warn("Extra argument(s) disregarded.")
    k, p = x.k, x.p
    btt = _set_btt(ddd.get("btt"), p, False, x.X_names)
    m = len(btt)
    measure = ddd.get("measure", "all")
    dg = _digits_of(x, digits)
    tau2_del = np.full(k, np.nan)
    delpred = np.full(k, np.nan)
    vdelpred = np.full(k, np.nan)
    s2w_del = np.full(k, np.nan)
    QE_del = np.full(k, np.nan)
    dffits = np.full(k, np.nan)
    dfbs = np.full((k, p), np.nan)
    cook_d = np.full(k, np.nan)
    cov_r = np.full(k, np.nan)
    pred_full = x.X @ x.beta
    ib = np.array(btt) - 1
    svb = np.linalg.inv(np.linalg.cholesky(x.vb[np.ix_(ib, ib)]).T) if False else np.linalg.inv(x.vb[np.ix_(ib, ib)])
    H = A = stXAX = stXX = None
    if x.weighted:
        if x.weights is not None:
            A = np.diag(np.asarray(x.weights, dtype=float))
            stXAX = _invcalc(x.X, A, k)
            H = x.X @ stXAX @ x.X.T @ A
    else:
        stXX = _invcalc(x.X, np.eye(k), k)
        H = x.X @ stXX @ x.X.T
    hat = hatvalues(x)
    wt = weights(x)
    for i in range(k):
        mask = np.ones(k, dtype=bool)
        mask[i] = False
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                res = _refit(x, mask)
        except Exception:  # noqa
            continue
        if np.any(res.coef_na):
            continue
        tau2_del[i] = res.tau2
        QE_del[i] = res.QE
        Xi = x.X[i:i + 1, :]
        delpred[i] = (Xi @ res.beta).item()
        vdelpred[i] = (Xi @ res.vb @ Xi.T).item()
        s2w_del[i] = res.s2w
        vv = tau2_del[i] + x.vi
        if x.weighted:
            if x.weights is None:
                dffits[i] = (pred_full[i] - delpred[i]) / np.sqrt(res.s2w * hat[i] * (tau2_del[i] + x.vi[i]))
            else:
                dffits[i] = (pred_full[i] - delpred[i]) / np.sqrt(res.s2w * np.diag(H @ np.diag(vv) @ H.T))[i]
        else:
            dffits[i] = (pred_full[i] - delpred[i]) / np.sqrt(res.s2w * np.diag(H @ np.diag(vv) @ H.T))[i]
        if x.weighted:
            if x.weights is None:
                vb_del = _invcalc(x.X, np.diag(1 / (x.vi + tau2_del[i])), k)
            else:
                vb_del = stXAX @ x.X.T @ A @ np.diag(x.vi + tau2_del[i]) @ A @ x.X @ stXAX
        else:
            vb_del = stXX @ x.X.T @ np.diag(x.vi + tau2_del[i]) @ x.X @ stXX
        dfb = x.beta - res.beta
        dfbs[i, :] = dfb / np.sqrt(res.s2w * np.diag(vb_del))
        dfb = x.beta[ib] - res.beta[ib]
        cook_d[i] = float(dfb @ svb @ dfb)
        cov_r[i] = np.linalg.det(res.vb[np.ix_(ib, ib)]) / np.linalg.det(x.vb[np.ix_(ib, ib)])
    resid = _clean0(x.yi - delpred)
    with np.errstate(all="ignore"):
        seresid = np.sqrt(x.vi * s2w_del + vdelpred + tau2_del * s2w_del)
        stresid = resid / seresid
        is_infl = (np.abs(dffits) > 3 * np.sqrt(p / (k - p))) | (stats.chi2.cdf(cook_d, m) > 0.5) | \
                  (hat > 3 * p / k) | _bool_any_na(dfbs)
    names = r_make_names(x.beta_names)
    inf = ListRma(rstudent=stresid, dffits=dffits, cook_d=cook_d, cov_r=cov_r, tau2_del=tau2_del, QE_del=QE_del,
                  hat=hat, weight=wt, inf=np.where(is_infl, "*", ""), slab=_slab(x)[_nn(x)], digits=dg)
    dfb_l = ListRma(**{n.replace(".", "_"): dfbs[:, j] for j, n in enumerate(names)}, slab=_slab(x)[_nn(x)], digits=dg)
    dfb_l.__dict__["_colnames"] = names
    out = ListRma(inf=inf, dfbs=dfb_l, ids=np.asarray(x.ids)[_nn(x)], not_na=np.asarray(x.not_na)[_nn(x)],
                  is_infl=is_infl, tau2=x.tau2, QE=x.QE, k=k, p=p, m=m, digits=dg, type="infl.rma.uni")
    if measure == "cooks.distance":
        return NamedVec(zip(inf.slab, cook_d))
    if measure == "dfbetas":
        return dfb_l
    if measure == "rstudent":
        return ListRma(resid=resid, se=seresid, z=stresid, slab=inf.slab, digits=dg)
    return out


def rstudent(x, digits=None, progbar=False, **ddd):
    """R: rstudent.rma.uni(), rstudent.rma.mh(), rstudent.rma.peto()."""
    _chk_rma(x)
    if isinstance(x, RmaMh):
        return _rstudent_mh(x, digits)
    return influence(x, digits=digits, progbar=progbar, measure="rstudent", **ddd)


def cooks_distance(x, progbar=False, **ddd):
    return influence(x, progbar=progbar, measure="cooks.distance", **ddd)


def dfbetas(x, progbar=False, **ddd):
    return influence(x, progbar=progbar, measure="dfbetas", **ddd)


# ---------------------------------------------------------------------------
# leave1out
# ---------------------------------------------------------------------------

def leave1out(x, cluster=None, digits=None, transf=None, targs=None, progbar=False, **ddd):
    """R: leave1out.rma.uni(), leave1out.rma.mh(), leave1out.rma.peto()."""
    _chk_rma(x, notav=("ls",))
    kind = _kind(x)
    if not x.int_only if kind == "uni" else False:
        raise ValueError("Method only applicable to models without moderators.")
    if x.k == 1:
        raise ValueError("Stopped because k = 1.")
    dg = _digits_of(x, digits)
    if kind == "uni":
        transf_in = False if transf is None else transf
        targs = _default_targs(x, transf if callable(transf) else None, targs)
    else:
        transf_in = False if transf is None else transf
    nn = _nn(x)
    misscluster = cluster is None
    if misscluster:
        cl = np.asarray(x.ids)[nn]
    else:
        cl = np.asarray(cluster)
        if len(cl) != x.k_all:
            raise ValueError("Length of the variable specified via 'cluster' (%d) does not match the length of the "
                             "data (%d)." % (len(cl), x.k_all))
        sub = getattr(x, "subset", None)
        if sub is not None:
            sub = np.asarray(sub)
            cl = cl[sub] if sub.dtype == bool else cl[sub]
        if np.any(pd_isna(cl)):
            raise ValueError("No missing values allowed in 'cluster' variable.")
        cl = cl[nn]
    ids = list(dict.fromkeys(cl.tolist()))
    if not misscluster:
        ids = sorted(ids)
    n = len(ids)
    nm = ("beta", "se", "zval", "pval", "ci_lb", "ci_ub", "QE", "QEp", "tau2", "I2", "H2")
    v = {a: np.full(n, np.nan) for a in nm}
    for i in range(n):
        mask = np.asarray([c != ids[i] for c in cl.tolist()], dtype=bool)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                if kind == "uni":
                    res = rma_uni(x.yi, x.vi, weights=x.weights, intercept=True, method=x.method, weighted=x.weighted,
                                  test=x.test, level=x.level, tau2=x.tau2 if x.tau2_fix else None, control=x.control,
                                  subset=mask, skipr2=True)
                else:
                    res = _mh_loo(x, x.outdat, mask)
        except Exception:  # noqa
            continue
        v["beta"][i] = np.atleast_1d(res.beta)[0]
        for a in ("se", "zval", "pval", "ci_lb", "ci_ub", "QE", "QEp", "I2", "H2"):
            v[a][i] = np.atleast_1d(getattr(res, a))[0]
        if kind == "uni":
            v["tau2"][i] = np.atleast_1d(res.tau2)[0]
    beta, se, ci_lb, ci_ub = v["beta"], v["se"], v["ci_lb"], v["ci_ub"]
    if kind != "uni" and transf_in is True and (kind == "peto" or x.measure in ("OR", "RR", "IRR")):
        transf_in = np.exp
    if callable(transf_in):
        beta, ci_lb, ci_ub = _apply_transf(transf_in, targs, beta, ci_lb, ci_ub)
        se = np.full(n, np.nan)
        transf_out = True
    else:
        transf_out = transf_in
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    out = {"estimate": beta, "se": se, "zval": v["zval"], "pval": v["pval"], "ci_lb": ci_lb, "ci_ub": ci_ub,
           "Q": v["QE"], "Qp": v["QEp"]}
    if kind == "uni":
        out["tau2"] = v["tau2"]
    out["I2"], out["H2"] = v["I2"], v["H2"]
    if misscluster:
        out["slab"] = np.array(["-" + s for s in _slab(x)[nn]], dtype=object)
    else:
        out["slab"] = np.array(["-" + str(s) for s in ids], dtype=object)
    if kind == "uni" and _t_test(x):
        out = {("tval" if key == "zval" else key): val for key, val in out.items()}
    if kind == "uni" and _fe(x):
        out.pop("tau2")
    out["digits"] = dg
    out["transf"] = transf_out if isinstance(transf_out, str) else (bool(transf_out) if not callable(transf_out) else True)
    return ListRma(**out)


def pd_isna(a):
    out = []
    for z in np.asarray(a, dtype=object).ravel():
        out.append(z is None or (isinstance(z, float) and z != z))
    return np.array(out)
