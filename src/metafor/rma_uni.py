# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of rma.uni() from the R package 'metafor' 5.3-4 (rma.uni.r,
# misc.func.hidden.r, misc.func.hidden.rma.uni.r, misc.func.hidden.rma.ls.r; pinned
# commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer.  This port is
# distributed under the same licence (GPL-2.0-or-later).  See PROVENANCE.md (section
# S2) for what is copied versus adapted.
"""rma_uni(): univariate random/fixed/mixed-effects meta-analysis and meta-regression,
including location-scale models (class RmaLs).  ``rma`` is an alias of ``rma_uni``.

Conventions that differ from R (all documented in PROVENANCE.md):
  * attribute names are the R names with '.' replaced by '_' (``ci.lb`` -> ``ci_lb``);
    ``obj["ci.lb"]`` also works;
  * ``btt`` / ``att`` integers are 1-based, exactly as R stores them (``obj.btt``);
    ``subset`` is a boolean mask or a 0-based integer index array;
  * ``beta`` is a 1-d array, ``vb`` a p x p array;
  * ``level`` is stored as R stores it after ``.level()``: the tail probability (0.05).
"""

import math
import re
import warnings

import numpy as np
from scipy import stats

from ._optim import minimize_newton, numderiv_hessian, uniroot
from .w2_util import r_make_unique, slab_has_na

_EPS = np.finfo(float).eps


class NotImplementedInPort(NotImplementedError):
    """Raised for R functionality outside the S2 pilot slice."""


# ---------------------------------------------------------------------------
# small helpers (R: .tr, .diag, .invcalc, .is.intercept, .chkpd, .level, .set.btt, ...)
# ---------------------------------------------------------------------------

def _tr(A):
    return float(np.trace(A))


def _invcalc(X, W, k):
    """solve(t(X) %*% W %*% X) via the QR decomposition (R: .invcalc)."""
    sWX = np.sqrt(W) @ X
    R = np.linalg.qr(sWX, mode="r")
    if np.any(np.abs(np.diag(R)) < 1e-14 * max(1.0, np.max(np.abs(R)))):
        raise ValueError("singular matrix 'a' in solve")
    Ri = np.linalg.inv(R)
    return Ri @ Ri.T


def _is_intercept(x, eps=1e-08):
    return bool(np.all(np.abs(x - 1) < eps))


def _is_dummy(x, eps=1e-08):
    return bool(np.all((np.abs(x) < eps) | (np.abs(x - 1) < eps)))


def _chkpd(A, tol=_EPS):
    return not np.any(np.linalg.eigvalsh(A) <= tol)


def _level(level):
    if level is None:
        return None
    if np.ndim(level) != 0:
        raise ValueError("Argument 'level' must specify a single value.")
    if level > 100 or level < 0:
        raise ValueError("Argument 'level' must be between 0 and 100.")
    if level == 0:
        return 1.0
    if level >= 1:
        return (100 - level) / 100
    if level > 0.5:
        return 1 - level
    return float(level)


def _expand1(x, k):
    x = np.atleast_1d(np.asarray(x, dtype=float))
    return np.repeat(x, k) if len(x) == 1 else x


def _make_unique(names):
    out, seen = [], {}
    for n in names:
        if n in seen:
            seen[n] += 1
            out.append("%s.%d" % (n, seen[n]))
        else:
            seen[n] = 0
            out.append(n)
    return out


def _set_btt(btt, p, int_incl, xnames, fixed=False):
    """R: .set.btt (1-based indices, as in R)."""
    if btt is None:
        if p > 1:
            return list(range(2, p + 1)) if int_incl else list(range(1, p + 1))
        return [1]
    if isinstance(btt, str):
        if fixed:
            out = [i + 1 for i, n in enumerate(xnames) if btt in n]
        else:
            out = [i + 1 for i, n in enumerate(xnames) if re.search(btt, n)]
        if len(out) == 0:
            raise ValueError("Cannot identify coefficient(s) corresponding to the specified 'btt' string.")
        return out
    # R quirk: a logical 'btt' is rounded to 0/1 and used as numeric positions, not as a mask
    btt = np.atleast_1d(btt)
    if btt.dtype.kind == "b":
        btt = btt.astype(int)
    b = sorted(set(int(round(v)) for v in np.atleast_1d(btt)))
    if any(v < 0 for v in b) and any(v > 0 for v in b):
        raise ValueError("Cannot mix positive and negative 'btt' values.")
    allp = list(range(1, p + 1))
    if any(v < 0 for v in b):
        out = [v for v in allp if -v not in b]
    else:
        out = [v for v in b if 1 <= v <= p]
    if len(out) == 0:
        raise ValueError("Non-existent coefficient(s) specified via 'btt'.")
    return out


def _chol_quad(A, v):
    """t(v) %*% chol2inv(chol(A)) %*% v; NaN if A is not positive definite (R: try-error -> NA)."""
    try:
        L = np.linalg.cholesky(A)
        z = np.linalg.solve(L, v)
        return float(z @ z)
    except np.linalg.LinAlgError:
        return float("nan")
    except ValueError:
        return float("nan")


def _mad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def _lm_coef_na(X, tol=1e-7):
    """Columns that R's lm(y ~ 0 + X) would report as NA (limited pivoting, dqrdc2 rule)."""
    n, p = X.shape
    na = np.zeros(p, dtype=bool)
    basis = []
    for j in range(p):
        v = X[:, j].astype(float).copy()
        n0 = np.linalg.norm(v)
        for _ in range(2):
            for q in basis:
                v = v - q * (q @ v)
        nr = np.linalg.norm(v)
        if n0 == 0 or nr < tol * n0:
            na[j] = True
        else:
            basis.append(v / nr)
    return na


def _rank(A):
    return int(np.linalg.matrix_rank(A))


def _is_nested_int_only(X):
    k = X.shape[0]
    one = np.ones((k, 1))
    rf = max(_rank(X), _rank(one))
    rc = _rank(np.hstack([X, one]))
    return rf == rc


# ---------------------------------------------------------------------------
# formulas (a minimal model.matrix(): numeric and treatment-coded categorical terms)
# ---------------------------------------------------------------------------

def _col(data, name):
    if data is None:
        raise ValueError("Cannot find variable '%s' (no 'data' specified)." % name)
    try:
        v = data[name]
    except (KeyError, IndexError, TypeError):
        raise ValueError("Cannot find variable '%s' in the data." % name)
    return v


def _is_numeric_col(v):
    try:
        np.asarray(v, dtype=float)
        return True
    except (TypeError, ValueError):
        return False


def _model_matrix(rhs, data, k):
    """Return (X, names) for a formula right-hand side such as 'ablat + alloc' or 'ablat*year' (see w2_formula)."""
    from .w2_formula import model_matrix
    return model_matrix(rhs, data, k)


def _to_matrix(m, data, k, what="mods"):
    """Turn a formula string, dict of columns, 2-d array or 1-d vector into (matrix, names, formula)."""
    if m is None:
        return None, None, None
    if isinstance(m, str):
        s = m.strip()
        if s.startswith("~"):
            s = s[1:]
        else:
            raise ValueError("A string passed as '%s' must be a formula such as '~ x1 + x2'." % what)
        X, names = _model_matrix(s, data, k)
        return X, names, m
    if isinstance(m, dict) or hasattr(m, "keys"):
        names = [str(n) for n in m.keys()]
        cols = []
        for n in m.keys():
            c = np.asarray(m[n])
            if c.dtype.kind in "OUS":
                raise ValueError("The model matrix contains character variables.")
            cols.append(c.astype(float))
        return np.column_stack(cols), names, None
    a = np.asarray(m)
    if a.dtype.kind in "OUS":
        raise ValueError("The model matrix contains character variables.")
    a = a.astype(float)
    if a.ndim == 1:
        a = a[:, None]
        return a, [what], None
    names = ["X%d" % (j + 1) for j in range(a.shape[1])]
    return a, names, None


def _getsubset(x, subset):
    if x is None or subset is None:
        return x
    return x[subset]


# ---------------------------------------------------------------------------
# result classes
# ---------------------------------------------------------------------------

class FitStats(dict):
    """fit.stats: {'ML': {...}, 'REML': {...}} with rows ll, dev, AIC, BIC, AICc."""
    rows = ("ll", "dev", "AIC", "BIC", "AICc")

    def loc(self, row, col):
        return self[col][row]


class SummaryRma:
    """R: class 'summary.rma' -- the fitted model plus a print method that shows the fit statistics."""

    def __init__(self, obj, digits=None):
        self.__dict__["_obj"] = obj
        self.__dict__["_digits"] = digits

    def __getattr__(self, name):
        return getattr(self.__dict__["_obj"], name)

    def __getitem__(self, key):
        return self._obj[key]

    def format(self, digits=None, showfit=True, signif_stars=True, signif_legend=None, num=False):
        d = self._digits if digits is None else digits
        return self._obj.format(digits=d, showfit=showfit, signif_stars=signif_stars, signif_legend=signif_legend,
                                num=num)

    def print(self, **kw):
        import sys
        sys.stdout.write(self.format(**{k: v for k, v in kw.items() if k != "file"}))

    def __str__(self):
        return self.format()[:-1]

    __repr__ = __str__


class RmaUni:
    """Fitted model of class c("rma.uni", "rma"); attribute names follow R ('.' -> '_')."""

    def __getitem__(self, key):
        return getattr(self, key.replace(".", "_"))

    def __contains__(self, key):
        return hasattr(self, key.replace(".", "_"))

    def _repr_short(self):
        return "<%s method=%s k=%d p=%d tau2=%s beta=%s>" % (
            type(self).__name__, self.method, self.k, self.p, np.array2string(np.atleast_1d(self.tau2)[:3], precision=4),
            np.array2string(self.beta, precision=4))

    def __str__(self):
        """R: print.rma.uni() output, character for character (see _print.py)."""
        return self.format()[:-1]

    def __repr__(self):
        return str(self)

    def format(self, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False):
        """Text that R's print() would write (ends with a blank line)."""
        from .w2_print import render_rma
        return render_rma(self, digits=digits, showfit=showfit, signif_stars=signif_stars,
                          signif_legend=signif_legend, num=num)

    def print(self, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False, file=None):
        import sys
        (file or sys.stdout).write(self.format(digits, showfit, signif_stars, signif_legend, num))

    def summary(self, digits=None):
        """R: summary.rma(); the returned object prints with the fit-statistics block."""
        return SummaryRma(self, digits)

    # ---- methods bound lazily to uni_methods (avoids a circular import) ----
    def _m(name):  # noqa: N805
        def method(self, *a, **k):
            from . import uni_methods
            return getattr(uni_methods, name)(self, *a, **k)
        method.__name__ = name
        return method

    predict = _m("predict")
    confint = _m("confint")
    anova = _m("anova")
    fitstats = _m("fitstats")
    logLik = _m("logLik")
    AIC = _m("AIC")
    BIC = _m("BIC")
    deviance = _m("deviance")
    leave1out = _m("leave1out")
    blup = _m("blup")
    ranef = _m("ranef")
    rstandard = _m("rstandard")
    rstudent = _m("rstudent")
    hatvalues = _m("hatvalues")
    cooks_distance = _m("cooks_distance")
    influence = _m("influence")
    dfbetas = _m("dfbetas")
    weights_ = _m("weights")
    coef = _m("coef")
    vcov = _m("vcov")
    fitted = _m("fitted")
    del _m


class RmaLs(RmaUni):
    """Location-scale model: class c("rma.ls", "rma.uni", "rma")."""


# ---------------------------------------------------------------------------
# location-scale likelihood (R: .ll.rma.ls, link="log" or "identity", optbeta=FALSE)
# ---------------------------------------------------------------------------

def _ls_tau2(alpha, Z, link):
    return np.exp(Z @ alpha) if link == "log" else Z @ alpha


def _ll_ls(par, yi, vi, X, Z, reml, REMLf, link, tau2_min=0.0, tau2_max=np.inf):
    """-1 * (restricted) log-likelihood, beta profiled out (R: .ll.rma.ls)."""
    k, p = X.shape
    tau2 = _ls_tau2(par, Z, link)
    if np.any(np.isnan(tau2)) or np.any(tau2 < tau2_min) or np.any(tau2 > tau2_max) or np.any(tau2 < 0):
        return np.inf
    wi = 1 / (vi + tau2)
    W = np.diag(wi)
    try:
        stXWX = _invcalc(X, W, k)
    except (ValueError, np.linalg.LinAlgError):
        return np.inf
    beta = stXWX @ (X.T @ W) @ yi
    RSS = float(np.sum(wi * (yi - X @ beta) ** 2))
    if not reml:
        ll = -0.5 * k * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi + tau2)) - 0.5 * RSS
    else:
        ll = (-0.5 * (k - p) * math.log(2 * math.pi)
              + (0.5 * np.linalg.slogdet(X.T @ X)[1] if REMLf else 0.0)
              - 0.5 * np.sum(np.log(vi + tau2)) - 0.5 * np.linalg.slogdet(X.T @ W @ X)[1] - 0.5 * RSS)
    return -ll


def _ll_ls_grad(par, yi, vi, X, Z, reml, link):
    """Analytic gradient of _ll_ls (used only to converge tightly; not in R)."""
    k, p = X.shape
    tau2 = _ls_tau2(par, Z, link)
    wi = 1 / (vi + tau2)
    W = np.diag(wi)
    stXWX = _invcalc(X, W, k)
    beta = stXWX @ (X.T @ W) @ yi
    r = yi - X @ beta
    if reml:
        P = W - W @ X @ stXWX @ X.T @ W
        dll = -0.5 * (np.diag(P) - (wi * r) ** 2)
    else:
        dll = -0.5 * (wi - (wi * r) ** 2)
    dtau = tau2 if link == "log" else np.ones(k)
    return -(Z.T @ (dll * dtau))


# ---------------------------------------------------------------------------
# rma_uni
# ---------------------------------------------------------------------------

_METHODS = ("FE", "EE", "CE", "HS", "HSk", "HE", "CO", "VC", "DL", "DLIT", "GENQ", "GENQM", "SJ", "SJIT", "PM", "MP",
            "PMM", "ML", "REML", "EB")
_FE = ("FE", "EE", "CE")


def _pmatch_control(control, defaults):
    """R: pmatch(names(control), names(con)) -- exact match first, then unique partial match."""
    out = dict(defaults)
    extra = {}
    for key, val in (control or {}).items():
        if key in out:
            out[key] = val
            continue
        cands = [n for n in defaults if n.startswith(key)]
        if len(cands) == 1:
            out[cands[0]] = val
        else:
            extra[key] = val
    return out, extra


def _extract_yi(yi, vi, sei, data, measure, esc_args, add, to, drop00, esc_extra=None):
    """Return (yi, vi, measure, formula_string_or_None, mods_from_formula)."""
    formula_yi = None
    if yi is None:
        if measure == "GEN" or not esc_args:
            raise ValueError("Must specify the 'yi' argument (or the data needed to compute it via 'measure').")
        from .escalc import escalc
        d = escalc(measure, data=data, add=add, to=to, drop00=drop00, **esc_args, **(esc_extra or {}))
        return d.yi, d.vi, measure, None
    if isinstance(yi, str) and "~" in yi:
        formula_yi = yi
        lhs, rhs = [s.strip() for s in yi.split("~", 1)]
        yv = np.asarray(_col(data, lhs), dtype=float)
        return yv, vi, measure, formula_yi
    if isinstance(yi, str):
        yi = _col(data, yi)
    if hasattr(yi, "yi") and hasattr(yi, "vi"):  # Escalc object
        if measure == "GEN" and getattr(yi, "measure", None):
            measure = yi.measure
        return np.asarray(yi.yi, dtype=float), np.asarray(yi.vi, dtype=float), measure, None
    yv = np.asarray(yi)
    if yv.dtype.kind not in "fiub":
        raise ValueError("The object/variable specified for the 'yi' argument is not numeric.")
    yv = yv.astype(float)
    if yv.ndim == 2:
        if yv.shape[0] == 1 or yv.shape[1] == 1:
            yv = yv.ravel()
        else:
            raise ValueError("The object/variable specified for the 'yi' argument is a matrix with multiple rows/columns.")
    if yv.ndim > 2:
        raise ValueError("The object/variable specified for the 'yi' argument is an array.")
    return yv, vi, measure, None


def rma_uni(yi=None, vi=None, sei=None, weights=None, mods=None, scale=None, measure="GEN", data=None,
            slab=None, subset=None, add=0.5, to="only0", drop00=False, intercept=True, method="REML",
            weighted=True, test="z", level=95, btt=None, att=None, tau2=None, verbose=False,
            digits=None, control=None, **ddd):
    """R: rma() / rma.uni().  See the module docstring for conventions.

    Extra keyword arguments (R's ``...``): knha, dfs, i2def, r2def, skipr2, outlist, link,
    optbeta, alpha, beta, randhet, skiphes, vtype, plus the escalc data arguments
    (ai, bi, ci, di, n1i, n2i, x1i, ... ) used when ``yi`` is not given.
    """
    esc_names = ("ai", "bi", "ci", "di", "n1i", "n2i", "x1i", "x2i", "t1i", "t2i", "m1i", "m2i", "sd1i", "sd2i",
                 "xi", "mi", "ri", "ti", "fi", "pi", "sdi", "r2i", "mini", "maxi", "ni")
    esc_args = {k_: ddd.pop(k_) for k_ in list(ddd) if k_ in esc_names}
    allowed = {"vtype", "knha", "onlyo1", "addyi", "addvi", "correct", "cutoff", "i2def", "r2def", "skipr2", "abbrev",
               "dfs", "time", "outlist", "link", "optbeta", "alpha", "beta", "skiphes", "retopt", "randhet", "omega2",
               "pleasedonotreportI2thankyouverymuch"}
    bad = [k_ for k_ in ddd if k_ not in allowed]
    if bad:
        warnings.warn("Extra argument%s (%s) disregarded." % ("s" if len(bad) > 1 else "", ", ".join(bad)))

    from .escalc import _R_MEASURES as _MEASURES
    if measure not in _MEASURES:
        raise ValueError("Unknown 'measure' specified.")
    if not np.isscalar(add) and add is not None and len(np.atleast_1d(add)) > 1:
        add = np.atleast_1d(add)[0]
    if not isinstance(to, str) and len(to) > 1:
        to = to[0]
    methods = [method] if isinstance(method, str) else list(method)
    if methods[0] not in _METHODS:
        raise ValueError("Unknown 'method' specified.")
    if tau2 is not None and np.ndim(tau2) != 0 and len(np.atleast_1d(tau2)) != 1:
        raise ValueError("Argument 'tau2' must be a scalar.")
    if tau2 is not None and np.isnan(tau2):
        tau2 = None
    control = {} if control is None else control

    # test / knha
    if ddd.get("knha") is False:
        test = "z"
    if ddd.get("knha") is True:
        test = "knha"
    test = test.lower()
    if test not in ("z", "t", "knha", "hksj", "adhoc"):
        raise ValueError("Unknown option specified for the 'test' argument.")
    if test == "hksj":
        test = "knha"

    model = "rma.uni" if scale is None else "rma.ls"
    i2def = ddd.get("i2def", "1")
    r2def = ddd.get("r2def", "1")
    link = ddd.get("link", "log")
    if link not in ("log", "identity"):
        raise ValueError("'arg' should be one of 'log', 'identity'")
    if ddd.get("optbeta") or ddd.get("randhet"):
        if model == "rma.ls":
            raise NotImplementedInPort("optbeta/randhet for location-scale models are not ported (S2 pilot).")
        warnings.warn("Argument 'optbeta' only relevant for location-scale models and hence ignored.")
    if model == "rma.ls" and (link == "identity"):
        raise NotImplementedInPort("link='identity' for location-scale models is not ported (S2 pilot).")
    if model == "rma.uni" and att is not None:
        warnings.warn("Argument 'att' only relevant for location-scale models and hence ignored.")

    # ---- extract yi / vi ----
    esc_extra = {k_: ddd[k_] for k_ in ("vtype", "onlyo1", "addyi", "addvi", "correct", "cutoff") if k_ in ddd}
    yi, vi_e, measure, formula_yi = _extract_yi(yi, vi, sei, data, measure, esc_args, add, to, drop00, esc_extra)
    if vi is None:
        vi = vi_e
    k = len(yi)
    k_all = k
    mods_from_yi = None
    if formula_yi is not None:
        mods = "~" + formula_yi.split("~", 1)[1]
        intercept = False
    if isinstance(vi, str):
        vi = _col(data, vi)
    if isinstance(sei, str):
        sei = _col(data, sei)
    if vi is None:
        if sei is None:
            raise ValueError("Must specify the 'vi' or 'sei' argument.")
        vi = np.asarray(sei, dtype=float) ** 2
    vi = np.atleast_1d(np.asarray(vi, dtype=float))
    if vi.ndim == 2:
        if vi.shape[0] == 1 or vi.shape[1] == 1:
            vi = vi.ravel()
        elif vi.shape[0] == vi.shape[1] and np.allclose(vi, vi.T):
            if np.any(vi[~np.eye(vi.shape[0], dtype=bool)] != 0):
                warnings.warn("Using only the diagonal elements from the 'vi' argument as the sampling variances.")
            vi = np.diag(vi)
        else:
            raise ValueError("The object/variable specified for the 'vi' argument is a matrix with multiple rows/columns.")
    vi0 = bool(len(vi) == 1 and vi[0] == 0) or bool(len(vi) == k and np.all(vi[~np.isnan(vi)] == 0))
    vi = _expand1(vi, k)
    if len(vi) != k:
        raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")

    # ---- weights ----
    if isinstance(weights, str):
        weights = _col(data, weights)
    if weights is not None:
        weights = _expand1(weights, k)
        if len(weights) != k:
            raise ValueError("Length of 'yi' and 'weights' are not the same.")
        if np.any(weights < 0):
            raise ValueError("Negative weights are not allowed.")
        if np.any(np.isinf(weights)):
            raise ValueError("Infinite weights are not allowed.")

    # ---- mods / scale ----
    formula_mods = None
    modsM, xnames, fm = _to_matrix(mods, data, k, "mods")
    if fm is not None:
        formula_mods = fm
        intercept = False
        if modsM.shape[1] == 1 and xnames == ["intrcpt"]:
            pass
    if modsM is not None and modsM.shape[0] != k:
        raise ValueError("Number of rows in the model matrix (%d) does not match the length of the outcome vector (%d)." % (modsM.shape[0], k))
    Zm = None
    znames = None
    formula_scale = None
    if model == "rma.ls":
        Zm, znames, fs = _to_matrix(scale, data, k, "scale")
        formula_scale = fs
        if fs is not None:
            znames = ["intrcpt" if n == "intrcpt" else n for n in znames]
        if Zm.shape[0] != k:
            raise ValueError("Number of rows in the model matrix specified via the 'scale' argument (%d) does not match the length of the outcome vector (%d)." % (Zm.shape[0], k))

    # ---- subset (0-based mask/indices) ----
    ids = np.arange(1, k + 1)
    if slab is not None:
        if isinstance(slab, str):
            slab = _col(data, slab)
        if slab_has_na(slab):
            raise ValueError("NAs in study labels.")
        slab = np.asarray(slab)
        if len(slab) != k:
            raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the dataset (%d)." % (len(slab), k))
        slab_null = False
    else:
        slab = ids.copy()
        slab_null = True
    if subset is not None:
        subset = np.asarray(subset)
        yi = yi[subset]
        vi = vi[subset]
        weights = _getsubset(weights, subset)
        modsM = _getsubset(modsM, subset)
        Zm = _getsubset(Zm, subset)
        slab = slab[subset]
        ids = ids[subset]
    k = len(yi)
    if len(set(slab.tolist())) != len(slab):
        slab = np.array(r_make_unique([str(s) for s in slab]))

    # ---- NAs ----
    yi_f, vi_f, weights_f, mods_f, Z_f = yi, vi, weights, modsM, Zm
    k_f = k
    has_na = np.isnan(yi) | np.isnan(vi)
    if modsM is not None:
        has_na |= np.isnan(modsM).any(axis=1)
    if Zm is not None:
        has_na |= np.isnan(Zm).any(axis=1)
    if weights is not None:
        has_na |= np.isnan(weights)
    not_na = ~has_na
    if has_na.any():
        yi, vi = yi[not_na], vi[not_na]
        weights = None if weights is None else weights[not_na]
        modsM = None if modsM is None else modsM[not_na]
        Zm = None if Zm is None else Zm[not_na]
        k = len(yi)
        warnings.warn("%d %s with NAs omitted from model fitting." % (has_na.sum(), "studies" if has_na.sum() > 1 else "study"))
    if k < 1:
        raise ValueError("Processing terminated since k = 0.")

    # ---- non-positive sampling variances ----
    if np.any(vi <= 0):
        allvipos = False
        if not vi0:
            warnings.warn("There are outcomes with non-positive sampling variances.")
        if np.any(vi < 0):
            vi = np.where(vi < 0, 0.0, vi)
            warnings.warn("Negative sampling variances constrained to 0.")
    else:
        allvipos = True

    if k == 1 and test != "z":
        warnings.warn('Setting argument test="z" since k=1.')
        test = "z"

    if modsM is None and not intercept:
        warnings.warn("Must either include an intercept and/or moderators in the model.\nCoerced an intercept into the model.")
        intercept = True
    if modsM is not None and modsM.shape[1] == 0:
        warnings.warn("Cannot fit model with an empty model matrix. Coerced an intercept into the model.")
        intercept = True

    if intercept:
        X = np.column_stack([np.ones(k)] + ([modsM] if modsM is not None else []))
        X_f = np.column_stack([np.ones(k_f)] + ([mods_f] if mods_f is not None else []))
        xn = ["intrcpt"] + (xnames if modsM is not None else [])
    else:
        X, X_f, xn = modsM, mods_f, list(xnames)

    coef_na = _lm_coef_na(X)
    if coef_na.any():
        warnings.warn("Redundant predictors dropped from the model.")
        X, X_f = X[:, ~coef_na], X_f[:, ~coef_na]
        xn = [n for n, c in zip(xn, coef_na) if not c]

    is_int = np.array([_is_intercept(X[:, j]) for j in range(X.shape[1])])
    if is_int.any():
        int_incl = True
        keep = np.where(~is_int)[0]
        X = np.column_stack([np.ones(k), X[:, keep]])
        X_f = np.column_stack([np.ones(k_f), X_f[:, keep]])
        xn = ["intrcpt"] + [xn[j] for j in keep]
        intercept = True
    else:
        int_incl = False
    p = X.shape[1]
    xn = _make_unique(xn)
    int_only = bool(p == 1 and _is_intercept(X[:, 0]))

    if not (int_only and k == 1):
        if methods[0] in _FE:
            if p > k:
                raise ValueError("Number of parameters to be estimated is larger than the number of observations.")
        else:
            if tau2 is not None:
                if p > k:
                    raise ValueError("Number of parameters to be estimated is larger than the number of observations.")
            elif (p + 1) > k:
                raise ValueError("Number of parameters to be estimated is larger than the number of observations.")

    btt_ = _set_btt(btt, p, int_incl, xn)
    m = len(btt_)

    # ---- control ----
    con_def = dict(verbose=False, evtol=1e-07, REMLf=True)
    if model == "rma.uni":
        con_def.update(tau2_init=None, tau2_min=0.0, tau2_max=100.0, threshold=1e-5, tol=_EPS ** 0.25,
                       ll0check=True, maxiter=100, stepadj=1)
        con_def["tau2_max"] = max(con_def["tau2_max"], 10 * _mad(yi) ** 2)
    else:
        con_def.update(beta_init=None, tau2_min=0.0, tau2_max=np.inf, alpha_init=None, alpha_min=-np.inf,
                       alpha_max=np.inf, scaleZ=True, hes_beta_fix=False, hes_alpha_fix=False, hesspack="numDeriv",
                       optimizer="nlminb", optmethod="BFGS", mfmaxit=10 ** 5, htransf=False)
    ctl_in = {str(k_).replace(".", "_"): v_ for k_, v_ in control.items()}
    con, _ = _pmatch_control(ctl_in, con_def)
    if verbose:
        con["verbose"] = verbose
    if model == "rma.uni":
        if con["tau2_min"] < 0 and con["tau2_min"] < -np.min(vi):
            con["tau2_min"] = -np.min(vi)
            warnings.warn("Value of 'tau2.min' constrained to -min(vi) = %.4f." % (-np.min(vi)))
    else:
        if "tau2_min" in ctl_in and con["tau2_min"] < 0:
            con["tau2_min"] = 0.0
        if "optimizer" in ctl_in and con["optimizer"] not in ("nlminb",):
            warnings.warn("Optimizer '%s' not available in the port; BFGS+Newton is used instead." % con["optimizer"])

    if not _chkpd(X.T @ X, tol=con["evtol"]):
        raise ValueError("Model matrix not of full rank. Cannot fit model.")
    vimaxmin = np.max(vi) / np.min(vi) if np.min(vi) != 0 else np.inf
    if np.isfinite(vimaxmin) and vimaxmin >= 1 / con["evtol"]:
        warnings.warn("Ratio of largest to smallest sampling variance extremely large. May not be able to obtain stable results.")

    se_tau2 = I2 = H2 = QE = QEp = np.nan
    s2w = 1.0
    level = _level(level)
    ymci = yi - yi.mean()
    Ymc = ymci

    # =====================================================================
    # heterogeneity estimation for the standard normal-normal model
    # =====================================================================
    tau2_fix = False
    tau2_arg = np.nan
    ls = None
    if model == "rma.uni":
        if tau2 is not None and methods[0] not in _FE:
            tau2_fix = True
            tau2_arg = float(tau2)
            if math.isinf(tau2_arg):
                raise NotImplementedInPort("tau2 = Inf is not ported (S2 pilot).")
        if k == 1:  # R: method <- "k1" (all estimators skipped), tau2 <- 0 unless fixed
            tau2_v = tau2_arg if tau2_fix else 0.0
            tau2_v = max(con["tau2_min"], float(tau2_v))
            se_tau2 = np.nan
            methods = [methods[0]]
        else:
            tau2_est, se_tau2, method_used = _estimate_tau2(
                methods, yi, vi, X, k, p, con, tau2_fix, tau2_arg, allvipos, weights, ymci, Ymc)
            tau2_v = tau2_est
            methods = [method_used]
    else:
        if methods[0] not in ("ML", "REML"):
            raise ValueError("Location-scale models can only be fitted with ML or REML estimation.")
        if tau2 is not None:
            warnings.warn("Argument 'tau2' ignored for location-scale models.")
        ls = _fit_ls(yi, vi, X, Zm, znames, methods[0] == "REML", con, link, test, level, att, ddd)
        tau2_v = ls["tau2"]
    meth = methods[0]
    if meth in _FE:
        tau2_v = 0.0

    # =====================================================================
    # model fitting, tests, confidence intervals
    # =====================================================================
    wi = 1 / (vi + tau2_v)
    W = np.diag(wi * np.ones(k))
    M = np.diag((vi + tau2_v) * np.ones(k))
    Y = yi
    RSS_knha = None
    if weighted:
        if weights is None or test in ("knha", "adhoc"):
            if np.any(np.isinf(wi)):
                raise ValueError("Division by zero when computing the inverse variance weights.")
            stXWX = _invcalc(X, W, k)
            beta = stXWX @ (X.T @ W) @ Y
            vb = stXWX
            RSS_f = float(np.sum(wi * (yi - X @ beta) ** 2))
            RSS_knha = RSS_f
        if weights is not None:
            A = np.diag(weights)
            stXAX = _invcalc(X, A, k)
            beta = stXAX @ (X.T @ A) @ Y
            vb = stXAX @ X.T @ A @ M @ A @ X @ stXAX
            RSS_f = float(np.sum(wi * (yi - X @ beta) ** 2))
        if test in ("knha", "adhoc"):
            s2w = 0.0 if RSS_knha <= _EPS else RSS_knha / (k - p)
    else:
        stXX = _invcalc(X, np.eye(k), k)
        beta = stXX @ (X.T @ Y)
        vb = (stXX @ X.T) @ M @ X @ stXX
        RSS_f = float(np.sum(wi * (yi - X @ beta) ** 2))
        if test in ("knha", "adhoc"):
            if np.any(np.isinf(wi)):
                raise ValueError("Division by zero when computing the inverse variance weights.")
            stXWX = _invcalc(X, W, k)
            beta_knha = stXWX @ (X.T @ W) @ Y
            RSS_knha = float(np.sum(wi * (yi - X @ beta_knha) ** 2))
            s2w = 0.0 if RSS_knha <= _EPS else RSS_knha / (k - p)
    if test == "adhoc" and s2w < 1:
        s2w = 1.0
    vb = s2w * vb

    if test in ("knha", "adhoc", "t"):
        ddf = ddd["dfs"] if ddd.get("dfs") is not None else k - p
    else:
        ddf = np.nan
    bsel = [b - 1 for b in btt_]
    QM = _chol_quad(vb[np.ix_(bsel, bsel)], beta[bsel])
    se = np.sqrt(np.diag(vb))
    zval = beta / se
    if test in ("knha", "adhoc", "t"):
        QM = QM / m
        QMdf = (m, ddf)
        QMp = stats.f.sf(QM, QMdf[0], QMdf[1]) if QMdf[1] > 0 else np.nan
        pval = 2 * stats.t.sf(np.abs(zval), ddf) if ddf > 0 else np.full(p, np.nan)
        crit = stats.t.isf(level / 2, ddf) if ddf > 0 else np.nan
    else:
        QMdf = (m, ddf)
        QMp = stats.chi2.sf(QM, QMdf[0])
        pval = 2 * stats.norm.sf(np.abs(zval))
        crit = stats.norm.isf(level / 2)
    ci_lb = beta - crit * se
    ci_ub = beta + crit * se

    # ---- heterogeneity test ----
    if allvipos:
        if k > p:
            wiF = 1 / vi
            WFE = np.diag(wiF)
            stXWX = _invcalc(X, WFE, k)
            P = WFE - WFE @ X @ stXWX @ X.T @ WFE
            QE = max(0.0, float(Ymc @ P @ Ymc))
            QEp = stats.chi2.sf(QE, k - p)
            if i2def == "1":
                vt = (k - p) / _tr(P)
            elif i2def == "2":
                vt = 1 / np.mean(wiF)
            else:
                raise ValueError("object 'vt' not found")  # R quirk: vt is only defined for i2def 1 and 2
            if meth in _FE:
                I2 = max(0.0, 100 * (QE - (k - p)) / QE) if QE > 0 else np.nan
                H2 = QE / (k - p)
            else:
                I2 = 100 * tau2_v / (vt + tau2_v)
                H2 = tau2_v / vt + 1
        else:
            QE, QEp, I2, H2, vt = 0.0, 1.0, 0.0, 1.0, 0.0
    else:
        if not vi0:
            warnings.warn("Cannot compute %s-test, I^2, or H^2 when there are non-positive sampling variances in the data."
                          % ("Q" if int_only else "QE"))
        vt = np.nan

    # ---- fit statistics ----
    q_est = 0 if model == "rma.uni" else int(ls["free"].sum())
    parms = p + ((0 if (meth in _FE or tau2_fix) else 1) if model == "rma.uni" else q_est)
    ll_ML = -0.5 * k * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi + tau2_v)) - 0.5 * RSS_f
    ll_REML = (-0.5 * (k - p) * math.log(2 * math.pi)
               + (0.5 * np.linalg.slogdet(X.T @ X)[1] if con["REMLf"] else 0.0)
               - 0.5 * np.sum(np.log(vi + tau2_v)) - 0.5 * np.linalg.slogdet(X.T @ W @ X)[1] - 0.5 * RSS_f)
    if k > p:
        if allvipos:
            dev_ML = -2 * (ll_ML - np.sum(-0.5 * np.log(2 * math.pi * vi)))
        else:
            dev_ML = -2 * ll_ML
    else:
        dev_ML = 0.0
    AIC_ML = -2 * ll_ML + 2 * parms
    BIC_ML = -2 * ll_ML + parms * math.log(k)
    AICc_ML = -2 * ll_ML + 2 * parms * max(k, parms + 2) / (max(k, parms + 2) - parms - 1)
    dev_REML = -2 * (ll_REML - 0)
    AIC_REML = -2 * ll_REML + 2 * parms
    with np.errstate(divide="ignore"):
        BIC_REML = -2 * ll_REML + parms * np.log(k - p)
    AICc_REML = -2 * ll_REML + 2 * parms * max(k - p, parms + 2) / (max(k - p, parms + 2) - parms - 1)
    rows = FitStats.rows
    fit_stats = FitStats(
        ML=dict(zip(rows, [float(ll_ML), float(dev_ML), float(AIC_ML), float(BIC_ML), float(AICc_ML)])),
        REML=dict(zip(rows, [float(ll_REML), float(dev_REML), float(AIC_REML), float(BIC_REML), float(AICc_REML)])))

    # ---- pseudo R^2 ----
    R2 = None
    if model == "rma.uni" and not int_only and _is_nested_int_only(X) and not ddd.get("skipr2"):
        R2 = _pseudo_r2(meth, r2def, yi, vi, X, beta, tau2_v, weights, weighted, test, con, wi, k, ll_ML, ll_REML,
                        dev_ML, dev_REML, methods)
    if ddd.get("pleasedonotreportI2thankyouverymuch"):
        I2 = H2 = np.nan

    res = (RmaLs if model == "rma.ls" else RmaUni)()
    res.b = res.beta = beta
    res.se, res.zval, res.pval, res.ci_lb, res.ci_ub, res.vb = se, zval, pval, ci_lb, ci_ub, vb
    res.tau2, res.se_tau2, res.tau2_fix, res.tau2_f = tau2_v, se_tau2, tau2_fix, tau2_v
    res.I2, res.H2, res.R2, res.vt = I2, H2, R2, vt
    res.QE, res.QEp, res.QM, res.QMdf, res.QMp = QE, QEp, QM, QMdf, QMp
    res.k, res.k_f, res.k_eff, res.k_all, res.p, res.p_eff, res.parms = k, k_f, k, k_all, p, p, parms
    res.int_only, res.int_incl, res.intercept, res.allvipos, res.coef_na = int_only, int_incl, intercept, allvipos, coef_na
    res.yi, res.vi, res.X, res.weights, res.yi_f, res.vi_f, res.X_f, res.weights_f = yi, vi, X, weights, yi_f, vi_f, X_f, weights_f
    res.M = M
    res.ni = res.ni_f = None
    res.ids, res.not_na, res.subset, res.slab, res.slab_null = ids, not_na, subset, slab, slab_null
    res.measure, res.method, res.model, res.weighted = measure, meth, model, weighted
    res.test, res.dfs, res.ddf, res.s2w, res.btt, res.m = test, ddf, ddf, s2w, btt_, m
    res.digits, res.level, res.control, res.verbose = digits, level, control, bool(con["verbose"])
    res.add, res.to, res.drop00 = add, to, drop00
    res.fit_stats = fit_stats
    res.formula_yi, res.formula_mods = formula_yi, formula_mods
    res.X_names = xn
    res.beta_names = xn
    res.con = con
    res.i2def = i2def
    res.r2def = r2def
    if model == "rma.ls":
        res.alpha = ls["alpha"]
        res.va = ls["va"]
        res.se_alpha = ls["se_alpha"]
        res.zval_alpha = ls["zval_alpha"]
        res.pval_alpha = ls["pval_alpha"]
        res.ci_lb_alpha = ls["ci_lb_alpha"]
        res.ci_ub_alpha = ls["ci_ub_alpha"]
        res.alpha_fix = ~ls["free"]
        res.q = res.alphas = ls["q"]
        res.link = link
        res.Z, res.Z_f = ls["Z"], Z_f
        tf = np.full(k_f, np.nan)
        tf[not_na] = tau2_v
        res.tau2_f = tf
        res.att = ls["att"]
        res.m_alpha = ls["m_alpha"]
        res.ddf_alpha = ls["ddf_alpha"]
        res.QS, res.QSdf, res.QSp = ls["QS"], ls["QSdf"], ls["QSp"]
        res.formula_scale = formula_scale
        res.Z_int_incl, res.Z_intercept, res.Z_int_only = ls["Z_int_incl"], ls["Z_int_incl"], ls["Z_int_only"]
        res.Z_names = ls["znames"]
        res.alpha_names = ls["znames"]
        res.H = ls["H"]
        res.randhet = False
        res.optbeta = False
    return res


rma = rma_uni


# ---------------------------------------------------------------------------
# tau^2 estimators (R: the `while (!conv && !tau2.inf)` block of rma.uni)
# ---------------------------------------------------------------------------

def _QE_func(tau2val, Y, vi, X, k, objective):
    """R: .QE.func."""
    if np.any(tau2val + vi < 0):
        raise ValueError("Some marginal variances are negative.")
    W = np.diag(1 / (vi + tau2val))
    stXWX = _invcalc(X, W, k)
    P = W - W @ X @ stXWX @ X.T @ W
    return float(Y @ P @ Y) - objective


def _estimate_tau2(methods, yi, vi, X, k, p, con, tau2_fix, tau2_arg, allvipos, weights, ymci, Ymc):
    methods = list(methods)
    se_tau2 = np.nan
    tau2 = None
    conv = False
    while not conv:
        if len(methods) == 0:
            raise ValueError("Unknown 'method' specified.")
        m0 = methods[0]
        conv = True
        change = con["threshold"] + 1
        it = 0
        PV = trPV = trP = P = None
        wi = None
        tau2_0 = None
        if m0 in ("HS", "HSk"):
            if not allvipos:
                raise ValueError("%s estimator cannot be used when there are non-positive sampling variances in the data." % m0)
            wi = 1 / vi
            W = np.diag(wi)
            stXWX = _invcalc(X, W, k)
            P = W - W @ X @ stXWX @ X.T @ W
            RSS = float(Ymc @ P @ Ymc)
            if m0 == "HS":
                tau2 = tau2_arg if tau2_fix else (RSS - k) / np.sum(wi)
            else:
                tau2 = tau2_arg if tau2_fix else (k / (k - p) * RSS - k) / np.sum(wi)
        if m0 in ("HE", "CO", "VC", "ML", "REML", "EB"):
            stXX = _invcalc(X, np.eye(k), k)
            P = np.eye(k) - X @ (stXX @ X.T)
            RSS = float(Ymc @ P @ Ymc)
            V = np.diag(vi)
            PV = P @ V
            trPV = _tr(PV)
            tau2 = tau2_arg if tau2_fix else (RSS - trPV) / (k - p)
        if m0 == "DL":
            if not allvipos:
                raise ValueError("DL estimator cannot be used when there are non-positive sampling variances in the data.")
            wi = 1 / vi
            W = np.diag(wi)
            stXWX = _invcalc(X, W, k)
            P = W - W @ X @ stXWX @ X.T @ W
            RSS = float(Ymc @ P @ Ymc)
            trP = _tr(P)
            tau2 = tau2_arg if tau2_fix else (RSS - (k - p)) / trP
        if m0 == "DLIT":
            tau2 = 0.0 if con["tau2_init"] is None else con["tau2_init"]
            while change > con["threshold"]:
                it += 1
                old2 = tau2
                wi = 1 / (vi + tau2)
                if np.any(tau2 + vi < 0):
                    raise ValueError("Some marginal variances are negative.")
                if np.any(np.isinf(wi)):
                    raise ValueError("Division by zero when computing the inverse variance weights.")
                W = np.diag(wi)
                stXWX = _invcalc(X, W, k)
                P = W - W @ X @ stXWX @ X.T @ W
                V = np.diag(vi)
                trP = _tr(P)
                trPV = _tr(P @ V)
                RSS = float(Ymc @ P @ Ymc)
                tau2 = tau2_arg if tau2_fix else (RSS - trPV) / trP
                if tau2 < con["tau2_min"]:
                    tau2 = con["tau2_min"]
                change = abs(old2 - tau2)
                if it > con["maxiter"]:
                    conv = False
                    break
            if not conv:
                if len(methods) == 1:
                    raise ValueError("Iterative DL estimator did not converge.")
        if m0 == "GENQ":
            if weights is None:
                raise ValueError("Must specify the 'weights' argument when method='GENQ'.")
            A = np.diag(weights)
            stXAX = _invcalc(X, A, k)
            P = A - A @ X @ stXAX @ X.T @ A
            V = np.diag(vi)
            PV = P @ V
            trP = _tr(P)
            trPV = _tr(PV)
            RSS = float(Ymc @ P @ Ymc)
            tau2 = tau2_arg if tau2_fix else (RSS - trPV) / trP
        if m0 == "GENQM":
            raise NotImplementedInPort("method='GENQM' needs CompQuadForm::farebrother and is not ported.")
        if m0 == "SJ":
            tau2_0 = con["tau2_init"] if con["tau2_init"] is not None else float(np.var(ymci, ddof=1) * (k - 1) / k)
            wi = 1 / (vi + tau2_0)
            W = np.diag(wi)
            stXWX = _invcalc(X, W, k)
            P = W - W @ X @ stXWX @ X.T @ W
            RSS = float(Ymc @ P @ Ymc)
            V = np.diag(vi)
            PV = P @ V
            tau2 = tau2_arg if tau2_fix else tau2_0 * RSS / (k - p)
        if m0 == "SJIT":
            tau2 = con["tau2_init"] if con["tau2_init"] is not None else float(np.var(ymci, ddof=1) * (k - 1) / k)
            tau2_0 = tau2
            while change > con["threshold"]:
                it += 1
                old2 = tau2
                wi = 1 / (vi + tau2)
                W = np.diag(wi)
                stXWX = _invcalc(X, W, k)
                P = W - W @ X @ stXWX @ X.T @ W
                RSS = float(Ymc @ P @ Ymc)
                V = np.diag(vi)
                PV = P @ V
                tau2 = tau2_arg if tau2_fix else tau2 * RSS / (k - p)
                change = abs(old2 - tau2)
                if it > con["maxiter"]:
                    conv = False
                    break
            if not conv:
                if len(methods) == 1:
                    raise ValueError("Iterative SJ estimator did not converge.")
        if m0 in ("PM", "MP", "PMM"):
            if not allvipos:
                raise ValueError("%s estimator cannot be used when there are non-positive sampling variances in the data." % m0)
            target = stats.chi2.ppf(0.5, k - p) if m0 == "PMM" else k - p
            if not tau2_fix:
                if _QE_func(con["tau2_min"], Ymc, vi, X, k, 0) < target:
                    tau2 = con["tau2_min"]
                else:
                    if _QE_func(con["tau2_max"], Ymc, vi, X, k, 0) > target:
                        conv = False
                        if len(methods) == 1:
                            raise ValueError("Value of 'tau2.max' too low. Try increasing 'tau2.max' or switch to another 'method'.")
                    else:
                        try:
                            tau2 = uniroot(lambda t: _QE_func(t, Ymc, vi, X, k, target),
                                           interval=(con["tau2_min"], con["tau2_max"]), tol=con["tol"],
                                           maxiter=con["maxiter"])["root"]
                        except ValueError:
                            conv = False
                            if len(methods) == 1:
                                raise ValueError("Error in iterative search for tau^2 using uniroot().")
            else:
                tau2 = tau2_arg
        if m0 in ("ML", "REML", "EB"):
            if con["tau2_init"] is None:
                tau2 = max(0.0, tau2, con["tau2_min"])
            else:
                tau2 = con["tau2_init"]
            while change > con["threshold"]:
                it += 1
                old2 = tau2
                wi = 1 / (vi + tau2)
                if np.any(tau2 + vi < 0):
                    raise ValueError("Some marginal variances are negative.")
                if np.any(np.isinf(wi)):
                    raise ValueError("Division by zero when computing the inverse variance weights.")
                W = np.diag(wi)
                stXWX = _invcalc(X, W, k)
                P = W - W @ X @ stXWX @ X.T @ W
                if m0 == "ML":
                    PP = P @ P
                    adj = (float(Ymc @ PP @ Ymc) - np.sum(wi)) / np.sum(wi ** 2)
                if m0 == "REML":
                    PP = P @ P
                    adj = (float(Ymc @ PP @ Ymc) - _tr(P)) / _tr(PP)
                if m0 == "EB":
                    adj = (float(Ymc @ P @ Ymc) * k / (k - p) - k) / np.sum(wi)
                adj = adj * con["stepadj"]
                if np.isnan(adj):
                    adj = 0.0
                while tau2 + adj < con["tau2_min"]:
                    adj = adj / 2
                tau2 = tau2_arg if tau2_fix else tau2 + adj
                change = abs(old2 - tau2)
                if it > con["maxiter"]:
                    conv = False
                    break
            if not conv:
                if len(methods) == 1:
                    raise ValueError("Fisher scoring algorithm did not converge. See 'help(rma)' for possible remedies.")
            if conv and m0 in ("ML", "REML") and con["ll0check"] and allvipos and not tau2_fix:
                wi0 = 1 / vi
                W0 = np.diag(wi0)
                stXWX0 = _invcalc(X, W0, k)
                b0 = stXWX0 @ (X.T @ W0) @ Ymc
                RSS0 = float(np.sum(wi0 * (ymci - X @ b0) ** 2))
                if m0 == "ML":
                    ll0 = -0.5 * k * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi)) - 0.5 * RSS0
                else:
                    ll0 = (-0.5 * (k - p) * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi))
                           - 0.5 * np.linalg.slogdet(X.T @ W0 @ X)[1] - 0.5 * RSS0)
                wi1 = 1 / (vi + tau2)
                if np.any(tau2 + vi < 0):
                    raise ValueError("Some marginal variances are negative.")
                if np.any(np.isinf(wi1)):
                    raise ValueError("Division by zero when computing the inverse variance weights.")
                W1 = np.diag(wi1)
                stXWX1 = _invcalc(X, W1, k)
                b1 = stXWX1 @ (X.T @ W1) @ Ymc
                RSS1 = float(np.sum(wi1 * (ymci - X @ b1) ** 2))
                if m0 == "ML":
                    ll1 = -0.5 * k * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi + tau2)) - 0.5 * RSS1
                else:
                    ll1 = (-0.5 * (k - p) * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi + tau2))
                           - 0.5 * np.linalg.slogdet(X.T @ W1 @ X)[1] - 0.5 * RSS1)
                if ll0 - ll1 > con["tol"] and tau2 > con["threshold"]:
                    warnings.warn("Fisher scoring algorithm may have gotten stuck at a local maximum.\n"
                                  "Setting tau^2 = 0. Check the profile likelihood plot with profile().")
                    tau2 = 0.0
            if conv:
                wi = 1 / (vi + tau2)
                if np.any(tau2 + vi < 0):
                    raise ValueError("Some marginal variances are negative.")
                if np.any(np.isinf(wi)):
                    raise ValueError("Division by zero when computing the inverse variance weights.")
                W = np.diag(wi)
                stXWX = _invcalc(X, W, k)
                P = W - W @ X @ stXWX @ X.T @ W
        if conv:
            tau2 = max(con["tau2_min"], float(tau2) if tau2 is not None else con["tau2_min"])
            if not np.isnan(tau2) and np.any(tau2 + vi < 0):
                raise ValueError("Some marginal variances are negative.")
            t2 = max(tau2, 0)
            if m0 == "HS":
                se_tau2 = math.sqrt(1 / np.sum(wi) ** 2 * (2 * (k - p) + 4 * t2 * _tr(P) + 2 * t2 ** 2 * np.sum(P * P)))
            if m0 == "HSk":
                se_tau2 = k / (k - p) * math.sqrt(1 / np.sum(wi) ** 2 * (2 * (k - p) + 4 * t2 * _tr(P) + 2 * t2 ** 2 * np.sum(P * P)))
            if m0 in ("HE", "CO", "VC"):
                se_tau2 = math.sqrt(1 / (k - p) ** 2 * (2 * np.sum(PV * PV.T) + 4 * t2 * trPV + 2 * t2 ** 2 * (k - p)))
            if m0 == "DL":
                se_tau2 = math.sqrt(1 / trP ** 2 * (2 * (k - p) + 4 * t2 * trP + 2 * t2 ** 2 * np.sum(P * P)))
            if m0 in ("GENQ", "GENQM"):
                se_tau2 = math.sqrt(1 / trP ** 2 * (2 * np.sum(PV * PV.T) + 4 * t2 * np.sum(PV * P) + 2 * t2 ** 2 * np.sum(P * P)))
            if m0 == "SJ":
                se_tau2 = math.sqrt(tau2_0 ** 2 / (k - p) ** 2 * (2 * np.sum(PV * PV.T) + 4 * t2 * np.sum(PV * P) + 2 * t2 ** 2 * np.sum(P * P)))
            if m0 == "ML":
                se_tau2 = math.sqrt(2 / np.sum(wi ** 2))
            if m0 == "REML":
                se_tau2 = math.sqrt(2 / np.sum(P * P))
            if m0 in ("EB", "PM", "MP", "PMM", "DLIT", "SJIT"):
                wi = 1 / (vi + tau2)
                se_tau2 = math.sqrt(2 * k ** 2 / (k - p) / np.sum(wi) ** 2)
            return tau2, se_tau2, m0
        else:
            methods = methods[1:]
    return tau2, se_tau2, methods[0]


# ---------------------------------------------------------------------------
# pseudo R^2
# ---------------------------------------------------------------------------

def _wls_adj_r2(y, X, w):
    """summary(lm(y ~ X, weights=w))$adj.r.squared where X already holds an intercept column."""
    n = len(y)
    sw = np.sqrt(w)
    beta, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    rss = float(np.sum(w * (y - X @ beta) ** 2))
    ybar = float(np.sum(w * y) / np.sum(w))
    tss = float(np.sum(w * (y - ybar) ** 2))
    rank = _rank(X)
    r2 = 1 - rss / tss
    return 1 - (1 - r2) * (n - 1) / (n - rank)


def _pseudo_r2(meth, r2def, yi, vi, X, beta, tau2, weights, weighted, test, con, wi, k, ll_ML, ll_REML, dev_ML,
               dev_REML, methods):
    if meth in _FE:
        if np.var(yi, ddof=1) == 0:
            return 0.0
        if weighted:
            w = wi if weights is None else weights
            return max(0.0, 100 * _wls_adj_r2(yi, X, w))
        return max(0.0, 100 * _wls_adj_r2(yi, X, np.ones(k)))
    if r2def in ("1", "1v", "3", "3v", "5", "6", "7", "8"):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                res0 = rma_uni(yi, vi, weights=weights, method=methods, weighted=weighted, test=test,
                               control=con, skipr2=True)
        except Exception:
            return np.nan
        tau2_RE = res0.tau2
        if tau2_RE == 0 and r2def in ("1", "3"):
            R2 = 0.0
        else:
            ll0 = res0.fit_stats["REML" if res0.method == "REML" else "ML"]["ll"]
            if res0.method == "ML":
                ll0 = res0.fit_stats["ML"]["ll"]
            ll1 = ll_ML if meth == "ML" else ll_REML
            lls = ((dev_ML if meth == "ML" else dev_REML) + 2 * ll1) / 2
            vx = np.var(X @ beta, ddof=1)
            if r2def == "1":
                R2 = (tau2_RE - tau2) / tau2_RE
            elif r2def == "1v":
                R2 = (tau2_RE - tau2) / (tau2_RE + 1 / np.mean(1 / vi))
            elif r2def == "3":
                R2 = vx / tau2_RE
            elif r2def == "3v":
                R2 = vx / (tau2_RE + 1 / np.mean(1 / vi))
            elif r2def == "5":
                R2 = 1 - ll1 / ll0
            elif r2def == "6":
                R2 = 1 - (math.exp(ll0) / math.exp(ll1)) ** (2 / k)
            elif r2def == "7":
                R2 = (1 - (math.exp(ll0) / math.exp(ll1)) ** (2 / k)) / (1 - math.exp(ll0) ** (2 / k))
            else:
                R2 = (ll1 - ll0) / (lls - ll0)
        return max(0.0, 100 * R2)
    fit = X @ beta
    vx = np.var(fit, ddof=1)
    if r2def == "2":
        R2 = vx / (vx + tau2)
    elif r2def == "2v":
        R2 = vx / (vx + tau2 + 1 / np.mean(1 / vi))
    elif r2def == "4":
        R2 = np.corrcoef(yi, fit)[0, 1] ** 2
    elif r2def == "4w":
        w = 1 / (vi + tau2) if weights is None else weights
        w = w / w.sum()
        my, mf = np.sum(w * yi), np.sum(w * fit)
        cov = np.sum(w * (yi - my) * (fit - mf))
        R2 = cov ** 2 / (np.sum(w * (yi - my) ** 2) * np.sum(w * (fit - mf) ** 2))
    else:
        raise ValueError("Unknown 'r2def'.")
    return max(0.0, 100 * R2)


# ---------------------------------------------------------------------------
# location-scale models (R: block "parameter estimation for location-scale models")
# ---------------------------------------------------------------------------

def _fit_ls(yi, vi, X, Z, znames, reml, con, link, test, level, att, ddd):
    k, p = X.shape
    alpha_in = ddd.get("alpha")
    Zorig = Z
    coef_na_Z = _lm_coef_na(Z)
    znames = list(znames)
    if coef_na_Z.any():
        warnings.warn("Redundant predictors dropped from the scale model.")
        Z = Z[:, ~coef_na_Z]
        znames = [n for n, c in zip(znames, coef_na_Z) if not c]
    is_int = np.array([_is_intercept(Z[:, j]) for j in range(Z.shape[1])])
    if is_int.any():
        Z_int_incl = True
        keep = np.where(~is_int)[0]
        Z = np.column_stack([np.ones(k), Z[:, keep]])
        znames = ["intrcpt"] + [znames[j] for j in keep]
    else:
        Z_int_incl = False
    q = Z.shape[1]
    znames = _make_unique(znames)
    if not _chkpd(Z.T @ Z, tol=con["evtol"]):
        raise ValueError("Model matrix for scale part of the model not of full rank. Cannot fit model.")
    Z_int_only = bool(q == 1 and _is_intercept(Z[:, 0]))

    # R: checks on the 'alpha' argument (NA = estimate, number = fixed)
    if alpha_in is None or np.all(np.isnan(np.atleast_1d(np.asarray(alpha_in, dtype=float)))):
        alpha_arg = np.full(q, np.nan)
    else:
        alpha_arg = np.atleast_1d(np.asarray(alpha_in, dtype=float))
        if np.any(np.isinf(alpha_arg)):
            raise ValueError("Infinite values in 'alpha' argument not allowed.")
        if len(alpha_arg) == 1:
            alpha_arg = np.repeat(alpha_arg, q)
        if len(alpha_arg) != q:
            raise ValueError("Length of the 'alpha' argument (%d) does not match the actual number of parameters (%d)." % (len(alpha_arg), q))
    free = np.isnan(alpha_arg)

    mZ = None
    Zsave = Z
    if (not Z_int_only) and Z_int_incl and con["scaleZ"] and free[0] and np.all(np.isinf(np.atleast_1d(con["alpha_min"]))) \
            and np.all(np.isinf(np.atleast_1d(con["alpha_max"]))):
        meanZ = Z[:, 1:].mean(axis=0)
        sdZ = Z[:, 1:].std(axis=0, ddof=1)
        is_d = np.array([_is_dummy(Z[:, j]) for j in range(q)])
        mZ = np.zeros((q, q))
        mZ[0, 0] = 1
        mZ[0, 1:] = -1 * np.where(is_d[1:], 0.0, meanZ / sdZ)
        for j in range(1, q):
            mZ[j, j] = 1.0 if is_d[j] else 1 / sdZ[j - 1]
        Zs = Z.copy()
        for j in range(1, q):
            if not is_d[j]:
                Zs[:, j] = (Z[:, j] - meanZ[j - 1]) / sdZ[j - 1]
        Z = Zs
        if not free.all():
            alpha_arg = np.diag(np.linalg.inv(mZ)) * alpha_arg

    # starting values
    if con["alpha_init"] is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = rma_uni(yi, vi, mods=_cols_dict(X), intercept=False, method="HE", skipr2=True)
            from .uni_methods import rstandard
            tmp = rstandard(fit)
            resid, sei = tmp["resid"], tmp["se"]
            fit0 = rma_uni(np.log(resid ** 2), 4 / resid ** 2 * sei ** 2, mods=_cols_dict(Z), intercept=False, method="FE")
        alpha_init = fit0.beta.copy()
    else:
        alpha_init = np.asarray(con["alpha_init"], dtype=float)
        if mZ is not None:
            alpha_init = np.linalg.solve(mZ, alpha_init)
    if len(alpha_init) != q:
        raise ValueError("Length of the 'alpha.init' argument (%d) does not match the actual number of parameters (%d)." % (len(alpha_init), q))
    if np.any(np.isnan(alpha_init)):
        raise ValueError("No missing values allowed in 'alpha.init'.")

    def _full(a):
        v = alpha_arg.copy()
        v[free] = a
        return v

    def fun(a):
        return _ll_ls(_full(a), yi, vi, X, Z, reml, con["REMLf"], link, con["tau2_min"], con["tau2_max"])

    def jac(a):
        return _ll_ls_grad(_full(a), yi, vi, X, Z, reml, link)[free]

    if free.any():
        a_free, _ = minimize_newton(fun, alpha_init[free], jac)
    else:
        a_free = np.array([])
    alpha_s = _full(a_free)

    # Hessian (numDeriv, r = 8) in the (possibly rescaled) alpha parametrisation
    H = None
    r_ = 8
    hc = con.get("hessianCtrl") or {}
    r_ = hc.get("r", 8) if isinstance(hc, dict) else 8
    if not ddd.get("skiphes") and free.any():
        H = numderiv_hessian(fun, a_free, r=r_)
    vcovmat = np.full((q, q), np.nan)
    if H is not None:
        try:
            L = np.linalg.cholesky(H)
            Li = np.linalg.inv(L)
            iH = Li.T @ Li
            if np.any(np.isnan(iH)) or np.any(np.isinf(iH)):
                raise np.linalg.LinAlgError
            vcovmat[np.ix_(free, free)] = iH
        except np.linalg.LinAlgError:
            warnings.warn("Error when trying to invert the Hessian.")
    va = vcovmat
    alpha = alpha_s
    if mZ is not None:
        alpha = mZ @ alpha_s
        va = mZ @ va @ mZ.T
        Z = Zsave
    va[~free, :] = np.nan
    va[:, ~free] = np.nan
    att_ = _set_btt(att, q, Z_int_incl, znames)
    m_alpha = len(att_)
    asel = [a_ - 1 for a_ in att_]
    if test in ("knha", "adhoc", "t"):
        ddf_alpha = k - q
    else:
        ddf_alpha = np.nan
    QS = _chol_quad(va[np.ix_(asel, asel)], alpha[asel])
    se_alpha = np.sqrt(np.diag(va))
    zval_alpha = alpha / se_alpha
    if test in ("knha", "adhoc", "t"):
        QS = QS / m_alpha
        QSdf = (m_alpha, ddf_alpha)
        QSp = stats.f.sf(QS, QSdf[0], QSdf[1]) if QSdf[1] > 0 else np.nan
        pval_alpha = 2 * stats.t.sf(np.abs(zval_alpha), ddf_alpha) if ddf_alpha > 0 else np.full(q, np.nan)
        crit_alpha = stats.t.isf(level / 2, ddf_alpha) if ddf_alpha > 0 else np.nan
    else:
        QSdf = (m_alpha, ddf_alpha)
        QSp = stats.chi2.sf(QS, QSdf[0])
        pval_alpha = 2 * stats.norm.sf(np.abs(zval_alpha))
        crit_alpha = stats.norm.isf(level / 2)
    tau2 = _ls_tau2(alpha, Z, link)
    return dict(alpha=alpha, va=va, se_alpha=se_alpha, zval_alpha=zval_alpha, pval_alpha=pval_alpha,
                ci_lb_alpha=alpha - crit_alpha * se_alpha, ci_ub_alpha=alpha + crit_alpha * se_alpha,
                q=q, free=free, att=att_, m_alpha=m_alpha, ddf_alpha=ddf_alpha, QS=QS, QSdf=QSdf, QSp=QSp,
                Z=Z, Z_int_incl=Z_int_incl, Z_int_only=Z_int_only, znames=znames, H=H, tau2=tau2)


def _cols_dict(M):
    return {"c%d" % j: M[:, j] for j in range(M.shape[1])}
