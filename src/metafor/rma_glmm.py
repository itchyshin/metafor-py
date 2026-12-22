# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of rma.glmm() from the R package 'metafor' 5.3-4 (rma.glmm.r; pinned commit 0031b3e).
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.
# See src/metafor/PROVENANCE-S6.md (slice S6, model OR + UM.FS / UM.RS) and PROVENANCE-glmm-utilities.md.
"""rma_glmm(): generalised linear mixed-effects models for two-group (OR, IRR) and one-group (PLO, IRLN) outcomes.

The R code calls lme4::glmer(), glmmTMB::glmmTMB(), glm() and BiasedUrn::dFNCHypergeo(); here these are replaced by
the likelihood engine in ``_glmm.py`` (own implementation of binomial-logit and Poisson-log mixed models with
adaptive Gauss-Hermite quadrature / Laplace) and, for model="CM.EL" with measure="OR", the exact conditional
(non-central hypergeometric) likelihood in ``glmm_cm.py``.

glmer() does not return the maximum of its likelihood: its second optimizer (a simplex search) stops when the
simplex is small, and the covariance matrix is a finite-difference Hessian at that point.  For the models with few
parameters (UM.RS with its random study effects, CM.AL, IRR with CM.EL, PLO, IRLN) ``_glmm_lme4.py`` follows glmer()
step by step.  Where the simplex search takes the same decisions as in R the results agree to 1e-6 or better;
where it does not (the start of the search agrees with R to about 1e-7, not to rounding) single fields differ
by 1e-4 to 1e-2 (largest for the Wald-type test of heterogeneity of UM.RS, a search in k + p + 1 dimensions;
measured gaps: tests/port/data/glmm_known_gaps.json and glmm_unseen_known_gaps.json).  UM.FS with method="ML" (one
fixed effect per study, so the search runs in p + k + 1 dimensions) is fitted the same way.  For package="glmmTMB",
for glmerCtrl settings that choose another second optimizer, and for UM.FS data in which a study has no finite
study effect, the exact maximum is returned.

Implemented: measure OR (UM.FS, UM.RS, CM.AL, CM.EL), IRR (UM.FS, UM.RS, CM.EL; CM.AL switches to CM.EL as in R), PLO and
IRLN; methods FE/EE/CE/ML; ``package`` "lme4" (default) and "glmmTMB" (Laplace, true log-likelihood); ``mods``,
``intercept``, ``btt``, ``test``/``tdist``, ``level``, ``coding``, ``cor``, ``nAGQ``, ``add``/``to``/``drop00``,
``onlyo1``/``addyi``/``addvi``/``vtype``/``i2def``/``skiphet``/``outlist`` and the control list.

The experimental measures RR, PLN (log link) and RD, PR (identity link) are fitted by ``_fit_link`` (package "lme4"
only): R's glm.fit() and the fitting sequence of glmer() for a binomial model with a non-canonical link.

Not implemented (raise NotImplementedInPort with R's message where R itself fails in this setting): the ``family``,
``link``, ``retfit``, ``retdat`` arguments; GLMMadaptive; optimizer 'clogit' / 'clogistic' (R itself
crashes / needs 'Epi'); optimizers and hesspack backed by packages absent from the oracle library; ncpus > 1.
R's ``options(na.action)`` is ``set_na_action()`` (an ``na_action`` argument is disregarded with a warning, as in R); R's subset / slab / mods arguments are given
as arrays (subset: as in R, 1-based study numbers, negative numbers drop studies, or a boolean mask), mods as a formula string, dict or matrix.
"""

import math
import warnings
from ._warn import MetaforWarning
from ._chksum import Rma

import numpy as np
from ._rhelp import qt_exact as _qt_exact
from scipy import stats

from . import _glmm, _glmm_lme4
from ._fma import fma as _fma
from ._warn import warn as _mfwarn
from ._rhelp import chksubset as _chksubset
from .escalc import escalc
from .rma_uni import FitStats, NotImplementedInPort, _is_dummy, _is_intercept, _level, _set_btt, _to_matrix
from .rma_util import r_make_unique

_DIGIT_NAMES = ("est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het")


class RmaGlmm(Rma):
    """Result of rma_glmm() (class c("rma.glmm", "rma")); attribute names follow R ('.' -> '_')."""

    def __getitem__(self, key):
        return getattr(self, key.replace(".", "_"))

    def __repr__(self):
        return "<RmaGlmm measure=%s model=%s method=%s k=%d beta=%s tau2=%.6g>" % (
            self.measure, self.model, self.method, self.k, np.array2string(np.ravel(self.beta), precision=5), self.tau2)


def _getx(v, data, name=None):
    """Column of `data` by name, or the array itself (R: .getx())."""
    if v is None:
        return None
    if isinstance(v, str):
        if data is None or v not in data:
            raise ValueError("Cannot find variable '%s' in the data." % v)
        v = data[v]
    return np.atleast_1d(np.array(v, dtype=float))


def _pmatch(name, choices):
    """R: pmatch(name, choices) for a single name: exact, else unique partial."""
    if name in choices:
        return name
    hits = [c for c in choices if c.startswith(name)] if name else []
    return hits[0] if len(hits) == 1 else None


_CON_NAMES = ["verbose", "package", "optimizer", "optmethod", "parallel", "cl", "ncpus", "scaleX", "evtol",
              "dnchgcalc", "dnchgprec", "hesspack", "tau2tol"]
_OPT_CHOICES = ["optim", "nlminb", "uobyqa", "newuoa", "bobyqa", "nloptr", "nlm", "hjk", "nmk", "mads", "ucminf",
                "lbfgsb3c", "subplex", "BBoptim", "optimParallel", "clogit", "clogistic", "Nelder-Mead", "BFGS", "CG",
                "L-BFGS-B", "SANN", "Brent", "Rcgmin", "Rvmmin"]
_OPTMETH_CHOICES = ["Nelder-Mead", "BFGS", "CG", "L-BFGS-B", "SANN", "Brent"]
_MISSING_PKG = {"hjk": "dfoptim", "nmk": "dfoptim", "mads": "dfoptim", "lbfgsb3c": "lbfgsb3c", "BBoptim": "BB",
                "Rcgmin": "optimx", "Rvmmin": "optimx"}


def _match_arg(arg, choices):
    if isinstance(arg, str):
        if arg in choices:
            return arg
        hits = [c for c in choices if c.startswith(arg)] if arg else []
        if len(hits) == 1:
            return hits[0]
    raise ValueError("'arg' should be one of %s" % ", ".join("“%s”" % c for c in choices))


def _digits_vec(digits):
    res = {n: 4 for n in _DIGIT_NAMES}
    if digits is None:
        return res
    if isinstance(digits, dict):
        for key, val in digits.items():
            hit = [n for n in _DIGIT_NAMES if n.startswith(key)]
            if hit:
                res[hit[0]] = val
    else:
        d = np.atleast_1d(digits)[0]
        for n in _DIGIT_NAMES:
            res[n] = d
    return res


def _r_colmean(v):
    """R's colMeans() of one column: sequential sum in double precision (arm64 R, where long double is double),
    then divided by n.  numpy's mean() sums pairwise and can differ in the last bits."""
    s = 0.0
    for z in np.asarray(v, float).tolist():
        s += z
    return s / len(v)


def _r_sd(v):
    """R's sd() = sqrt(var()); var() is cov.c: the mean refined by a second pass, then sum((x - mean)^2) / (n - 1).
    The sum of squares follows the machine code of arm64 R's stats.so (clang with floating-point contraction; read
    with ``otool -tV`` from ``_corcov``, PYFIX20): the first 8 * floor(n / 8) terms go through a vectorised loop that
    squares with a plain multiply and adds the products one by one in order; the remaining n mod 8 terms (all terms
    when n < 8) are accumulated with a fused multiply-add, sum = fma(d, d, sum).  This equals arm64 R bit for bit on
    1,213 test columns; x86-64 R accumulates in 80-bit long double instead and is not matched."""
    vv = np.asarray(v, float).tolist()
    n = len(vv)
    m = _r_colmean(vv)
    if math.isfinite(m):
        s = 0.0
        for z in vv:
            s += z - m
        m += s / n
    ss = 0.0
    nv = (n // 8) * 8
    for z in vv[:nv]:
        d = z - m
        ss += d * d
    for z in vv[nv:]:
        d = z - m
        ss = _fma(d, d, ss)
    return math.sqrt(ss / (n - 1))


def _r_scale(v):
    """R's scale.default() of one column: x - colMeans(x), divided by sqrt(sum(x^2) / max(1, n - 1)) of the centred
    column (sequential sum)."""
    vv = np.asarray(v, float)
    xc = vv - _r_colmean(vv)
    ss = 0.0
    for z in xc.tolist():
        ss += z * z
    return xc / math.sqrt(ss / max(1, len(vv) - 1))


def _chkpd(x, tol):
    ev = np.linalg.eigvalsh((x + x.T) / 2)
    return bool(np.all(ev >= tol))


def _warn(msg):
    warnings.warn(msg, MetaforWarning, stacklevel=3)


def rma_glmm(ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None, t1i=None, t2i=None,
             xi=None, mi=None, ti=None, ni=None, mods=None, measure=None, data=None, slab=None, subset=None,
             add=1 / 2, to="only0", drop00=True, intercept=True, model=None, method="ML", coding=1 / 2, cor=False,
             test="z", level=95, btt=None, nAGQ=7, verbose=False, digits=None, control=None, na_action=None,
             **kwargs):
    """R: rma.glmm().  Returns an :class:`RmaGlmm`.

    ``subset`` follows R: 1-based study numbers (``subset=[1, 2, 3]``), negative numbers drop studies
    (``subset=[-1]``), or a boolean mask of length k."""
    _orig_args = dict(locals())
    # ---- argument checks (order as in R) --------------------------------------------------------------------
    if measure is None:
        raise ValueError("argument is of length zero")  # R: stop("Must specify the 'measure' argument.") is masked by match.call
    if measure not in ("OR", "IRR", "PLO", "IRLN", "PR", "RR", "RD", "PLN"):
        raise ValueError("Unknown 'measure' specified.")
    if method not in ("FE", "EE", "CE", "ML"):
        raise ValueError("Unknown 'method' specified.")
    if coding not in (1 / 2, 1, 0):
        raise ValueError("Unknown 'coding' option specified.")
    if not isinstance(add, (int, float)):
        add = float(np.atleast_1d(add)[0])
    if not isinstance(to, str):
        to = list(to)[0]
    model_given = model is not None
    if model is None:
        model = "UM.FS"
    if model not in ("UM.FS", "UM.RS", "CM.EL", "CM.AL"):
        raise ValueError("Unknown 'model' specified.")
    if model == "CM.AL" and measure == "IRR":
        model = "CM.EL"
    if measure in ("PLO", "PR", "PLN", "IRLN") and model_given:
        _warn("Argument 'model' not relevant for this outcome measure.")
    if measure not in ("OR", "IRR", "PLO", "IRLN"):
        _warn("The use of this 'measure' is experimental - treat results with caution.")
    if model in ("CM.EL", "CM.AL") and measure in ("RR", "RD"):
        raise ValueError("Cannot use this measure with model='CM.EL' or model='CM.AL'.")
    from .rma_util import na_action_arg
    na_action = na_action_arg(na_action)   # R: an na.action argument is disregarded (warning); options("na.action") rules
    if na_action not in ("na.omit", "na.exclude", "na.fail", "na.pass"):
        raise ValueError("Unknown 'na.action' specified under options().")
    control = {} if control is None else dict(control)

    ok_dots = ("vtype", "tdist", "outlist", "onlyo1", "addyi", "addvi", "time", "retdat", "family", "retfit",
               "skiphet", "i2def", "link")
    bad = [k for k in kwargs if k not in ok_dots]
    if bad:
        _warn("Extra argument%s (%s) disregarded." % ("s" if len(bad) > 1 else "", ", ".join("'%s'" % b for b in bad)))
    vtype = kwargs.get("vtype", "LS")
    if kwargs.get("tdist") is False:
        test = "z"
    if kwargs.get("tdist") is True:
        test = "t"
    if test not in ("z", "t"):
        raise ValueError("Unknown option specified for the 'test' argument.")
    onlyo1 = kwargs.get("onlyo1", False)
    addyi = kwargs.get("addyi", True)
    addvi = kwargs.get("addvi", True)
    i2def = kwargs.get("i2def", "1")
    skiphet = bool(kwargs.get("skiphet", False))
    outlist = kwargs.get("outlist")
    digits_v = _digits_vec(digits)
    if kwargs.get("family") is not None or kwargs.get("link") is not None or kwargs.get("retfit") or kwargs.get("retdat"):
        raise NotImplementedInPort("The 'family', 'link', 'retfit' and 'retdat' arguments are not implemented.")

    # ---- extract the data and compute yi/vi --------------------------------------------------------------------
    formula_mods = None
    if measure in ("OR", "RR", "RD"):
        ai, ci = _getx(ai, data), _getx(ci, data)
        bi, di = _getx(bi, data), _getx(di, data)
        n1i, n2i = _getx(n1i, data), _getx(n2i, data)
        if bi is None and n1i is not None and ai is not None:
            bi = n1i - ai
        if di is None and n2i is not None and ci is not None:
            di = n2i - ci
        k_all = len(ai) if ai is not None else (0 if bi is None else len(bi))
        arrs = {"ai": ai, "bi": bi, "ci": ci, "di": di}
    elif measure == "IRR":
        x1i, x2i, t1i, t2i = (_getx(v, data) for v in (x1i, x2i, t1i, t2i))
        k_all = len(x1i) if x1i is not None else 0
        arrs = {"x1i": x1i, "x2i": x2i, "t1i": t1i, "t2i": t2i}
    elif measure in ("PLO", "PR", "PLN"):
        xi, mi, ni = _getx(xi, data), _getx(mi, data), _getx(ni, data)
        if mi is None and ni is not None and xi is not None:
            mi = ni - xi
        k_all = len(xi) if xi is not None else 0
        arrs = {"xi": xi, "mi": mi}
    else:
        xi, ti = _getx(xi, data), _getx(ti, data)
        k_all = len(xi) if xi is not None else 0
        arrs = {"xi": xi, "ti": ti}

    sub_idx = None
    if subset is not None:
        if isinstance(subset, str):
            if data is None or subset not in data:
                raise ValueError("Cannot find variable '%s' in the data." % subset)
            subset = np.asarray(data[subset])
        subset = _chksubset(subset, k_all, "subset", stoponk0=True)
        sub_idx = np.where(subset)[0]
        arrs = {key: (None if v is None else v[sub_idx]) for key, v in arrs.items()}
    dat = escalc(measure, add=add, to=to, drop00=drop00, onlyo1=onlyo1, addyi=addyi, addvi=addvi, vtype=vtype,
                 cutoff=float("nan"), **arrs)
    yi = np.array(dat["yi"], float)
    vi = np.array(dat["vi"], float)
    at = getattr(dat["yi"], "attrs", None) or {}
    ni_ = np.array(at["ni"], float) if "ni" in at else np.full(len(yi), np.nan)
    k = len(yi)
    ids = np.arange(1, k_all + 1)

    # ---- moderators --------------------------------------------------------------------------------------------
    modsM = None
    xnames = None
    if mods is not None:
        modsM, xnames, formula_mods = _to_matrix(mods, data, k_all, "mods")
        if isinstance(mods, str):
            intercept = False  # the formula now controls whether the intercept is included
        if modsM.shape[0] != k_all:
            raise ValueError("Number of rows in the model matrix (%d) does not match the length of the the outcome "
                             "vector (%d)." % (modsM.shape[0], k_all))

    # ---- study labels ------------------------------------------------------------------------------------------
    if slab is None:
        slab_null = True
        slab_v = list(ids)
    else:
        slab_v = list(slab)
        if any(s is None or (isinstance(s, float) and math.isnan(s)) for s in slab_v):
            raise ValueError("NAs in study labels.")
        if len(slab_v) != k_all:
            raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the dataset (%d)."
                             % (len(slab_v), k_all))
        slab_null = False
    if sub_idx is not None:
        if modsM is not None:
            modsM = modsM[sub_idx]
        slab_v = [slab_v[i] for i in sub_idx]
        ids = ids[sub_idx]
    if len(set(map(str, slab_v))) != len(slab_v):
        slab_v = r_make_unique(list(slab_v))

    # ---- drop00 and NAs in the table data (and corresponding mods) ---------------------------------------------
    if measure in ("OR", "RR", "RD"):
        a_, b_, c_, d_ = (arrs[x].copy() for x in ("ai", "bi", "ci", "di"))
        if drop00:
            id00 = ((a_ == 0) & (c_ == 0)) | ((b_ == 0) & (d_ == 0))
            for arr in (a_, b_, c_, d_):
                arr[id00] = np.nan
        tab = np.column_stack([a_, b_, c_, d_])
    elif measure == "IRR":
        x1_, x2_ = arrs["x1i"].copy(), arrs["x2i"].copy()
        if drop00:
            id00 = (x1_ == 0) & (x2_ == 0)
            x1_[id00] = np.nan
            x2_[id00] = np.nan
        tab = np.column_stack([x1_, x2_, arrs["t1i"], arrs["t2i"]])
    elif measure in ("PLO", "PR", "PLN"):
        tab = np.column_stack([arrs["xi"], arrs["mi"]])
    else:
        tab = np.column_stack([arrs["xi"], arrs["ti"]])
    # R: outdat.f (cells after subsetting and drop00, before NA removal) and outdat (after NA removal)
    tab_keys = {"OR": "ai bi ci di", "RR": "ai bi ci di", "RD": "ai bi ci di", "IRR": "x1i x2i t1i t2i",
                "PLO": "xi mi", "PR": "xi mi", "PLN": "xi mi"}.get(measure, "xi ti").split()
    # R: ai <- bi <- ... <- ti <- NA_real_ at the start, so the cells this measure does not use are NA (not NULL)
    outdat_f = {key: np.nan for key in ("ai", "bi", "ci", "di", "x1i", "x2i", "t1i", "t2i", "xi", "mi", "ni", "ti")}
    outdat_f.update({key: tab[:, j].astype(float) for j, key in enumerate(tab_keys)})
    outdat_f["ni"] = ni_.copy()
    k_f = k
    yi_f, vi_f, ni_f = yi.copy(), vi.copy(), ni_.copy()
    mods_f = None if modsM is None else modsM.copy()
    has_na = np.isnan(tab).any(axis=1)
    if modsM is not None:
        has_na |= np.isnan(modsM).any(axis=1)
    not_na = ~has_na
    if has_na.any():
        if na_action in ("na.omit", "na.exclude", "na.pass"):
            tab = tab[not_na]
            modsM = None if modsM is None else modsM[not_na]
            k = len(tab)
            _warn("%d %s with NAs omitted from model fitting." % (has_na.sum(), "studies" if has_na.sum() > 1 else "study"))
        if na_action == "na.fail":
            raise ValueError("Missing values in studies.")
    if k < 1:
        raise ValueError("Processing terminated since k = 0.")
    outdat = {key: (v if np.ndim(v) == 0 else (v[not_na] if has_na.any() and na_action in ("na.omit", "na.exclude", "na.pass") else v))
              for key, v in outdat_f.items() if key != "ni"}

    mods_yi = mods_f
    yivi_na = np.isnan(yi) | np.isnan(vi)
    if mods_yi is not None:
        yivi_na |= np.isnan(mods_yi).any(axis=1)
    not_na_yivi = ~yivi_na
    if yivi_na.any():
        if na_action in ("na.omit", "na.exclude", "na.pass"):
            yi, ni_, vi = yi[not_na_yivi], ni_[not_na_yivi], vi[not_na_yivi]
            mods_yi = None if mods_f is None else mods_f[not_na_yivi]
            _warn("Some yi/vi values are NA.")
        if na_action == "na.fail":
            raise ValueError("Missing yi/vi values.")
    k_yi = len(yi)

    # ---- model matrix ------------------------------------------------------------------------------------------
    if modsM is None and not intercept:
        _warn("Must either include an intercept and/or moderators in the model.\nCoerced an intercept into the model.")
        intercept = True
    if modsM is not None and modsM.shape[1] == 0:
        _warn("Cannot fit model with an empty model matrix. Coerced an intercept into the model.")
        intercept = True

    def _build(m_, n_):
        cols = ([np.ones(n_)] if intercept else []) + ([m_[:, j] for j in range(m_.shape[1])] if m_ is not None else [])
        return np.column_stack(cols)

    names = (["intrcpt"] if intercept else []) + (list(xnames) if modsM is not None else [])
    X, X_f, Xyi = _build(modsM, k), _build(mods_f, k_f), _build(mods_yi, k_yi)
    al = _glmm.alias_columns(X)
    if al.any():
        _warn("Redundant predictors dropped from the model.")
        X, X_f = X[:, ~al], X_f[:, ~al]
        names = [n for n, a in zip(names, al) if not a]
    if k_yi == 0:
        # R: tmp <- lm(yi ~ 0 + X.yi) has no cases when every yi/vi is NA
        raise ValueError("0 (non-NA) cases")
    alyi = _glmm.alias_columns(Xyi)
    if alyi.any():
        Xyi = Xyi[:, ~alyi]
    is_int = np.array([_is_intercept(X[:, j]) for j in range(X.shape[1])])
    if is_int.any():
        int_incl = True
        keep = [j for j in range(X.shape[1]) if not is_int[j]]
        X = np.column_stack([np.ones(k)] + [X[:, j] for j in keep])
        X_f = np.column_stack([np.ones(k_f)] + [X_f[:, j] for j in keep])
        names = ["intrcpt"] + [names[j] for j in keep]
        intercept = True
    else:
        int_incl = False
    is_intyi = np.array([_is_intercept(Xyi[:, j]) for j in range(Xyi.shape[1])])
    if is_intyi.any():
        Xyi = np.column_stack([np.ones(k_yi)] + [Xyi[:, j] for j in range(Xyi.shape[1]) if not is_intyi[j]])
    p = X.shape[1]
    names = r_make_unique(names)
    int_only = p == 1 and _is_intercept(X[:, 0])
    if method in ("FE", "EE", "CE") and p > k:
        raise ValueError("Number of parameters to be estimated is larger than the number of observations.")
    if method not in ("FE", "EE", "CE") and (p + 1) > k:
        raise ValueError("Number of parameters to be estimated is larger than the number of observations.")
    btt_ = _set_btt(btt, p, int_incl, names)
    m = len(btt_)

    # ---- control -----------------------------------------------------------------------------------------------
    con = dict(verbose=False, package="lme4", optimizer="nlminb", optmethod="BFGS", parallel={}, cl=None, ncpus=1,
               scaleX=True, evtol=1e-07, dnchgcalc="dFNCHypergeo", dnchgprec=1e-10, hesspack="numDeriv", tau2tol=1e-04)
    for key, val in control.items():
        hit = _pmatch(key, _CON_NAMES)
        if hit is not None:
            con[hit] = val
    if verbose:
        con["verbose"] = verbose
    optimizer = _match_arg(con["optimizer"], _OPT_CHOICES)
    optmethod = _match_arg(con["optmethod"], _OPTMETH_CHOICES)
    if optimizer in ("Nelder-Mead", "BFGS", "CG", "L-BFGS-B", "SANN", "Brent"):
        optmethod, optimizer = optimizer, "optim"
    package = _match_arg(con["package"], ["lme4", "GLMMadaptive", "glmmTMB"])
    ncpus = con["ncpus"]
    if con["dnchgcalc"] not in ("dnoncenhypergeom", "dFNCHypergeo"):
        raise ValueError("Unknown dnchgcalc method specified.")
    if optimizer in ("clogit", "clogistic") and method == "ML":
        raise ValueError("Cannot use 'clogit' or 'clogistic' with method='ML'.")
    if package == "lme4" and measure in ("OR", "RR", "RD", "IRR") and model == "UM.RS" and method == "ML" and nAGQ > 1:
        _warn("Not possible to fit RE/ME model='UM.RS' with nAGQ > 1 with glmer(). nAGQ automatically set to 1.")
        nAGQ = 1
    if ncpus > 1:
        raise NotImplementedInPort("control$ncpus > 1 (optimParallel) is not implemented.")

    def _sub(name):
        for key, val in control.items():
            if _pmatch(key, [name]) == name:
                return dict(val)
        return {}

    glmCtrl = _sub("glmCtrl")
    glm_kw = dict(epsilon=float(glmCtrl.get("epsilon", 1e-8)), maxit=int(glmCtrl.get("maxit", 25)))
    # glmerControl() settings that change what glmer() returns: the two optimizers and calc.derivs
    glmerCtrl = _sub("glmerCtrl")
    _go = glmerCtrl.get("optimizer", ("bobyqa", "Nelder_Mead"))
    _go = (_go, _go) if isinstance(_go, str) else tuple(_go)
    glmer_kw = dict(optimizer=_go, calc_derivs=glmerCtrl.get("calc.derivs"))
    # the stopping point of lme4's simplex search (the default second-stage optimizer) is reproduced step by step;
    # for any other second-stage optimizer the exact maximum is returned instead
    glmer_steps = (package == "lme4" and len(_go) == 2 and _go[1] == "Nelder_Mead"
                   and _go[0] in ("bobyqa", "Nelder_Mead") and "optCtrl" not in glmerCtrl)
    intCtrl = _sub("intCtrl")
    for nm, default in (("lower", -math.inf), ("upper", math.inf), ("subdivisions", 100),
                        ("rel.tol", np.finfo(float).eps ** 0.25)):
        hit = [key for key in intCtrl if _pmatch(key, [nm]) == nm]
        if hit:
            intCtrl[nm] = intCtrl.pop(hit[0])
        else:
            intCtrl[nm] = default
    hesspack = _match_arg(con["hesspack"], ["numDeriv", "pracma", "calculus"])
    hessianCtrl = _sub("hessianCtrl")
    # CM.EL: R's default Hessian (numDeriv, r = 16) is not copied (glmm_cm.py, owner ruling of 16 Dec 2026); a Hessian the user asks for
    # (any hessianCtrl entry, or hesspack other than numDeriv) is computed as R computes it
    hessian_default = not hessianCtrl and hesspack == "numDeriv"
    if hesspack == "numDeriv":
        hessianCtrl.setdefault("r", 16)
    if hesspack == "pracma":
        hessianCtrl.setdefault("h", np.finfo(float).eps ** 0.25)
    # control sub-lists (or entries of them) that R hands to lme4, glm, integrate, optimizers, etc. but which have no
    # counterpart in the fitting code here: say so instead of dropping them silently
    _cmel_nlminb = measure == "OR" and model == "CM.EL" and optimizer == "nlminb"   # R's nlminb + integrate() path
    _used = {"glmCtrl": ("epsilon", "maxit"),
             "intCtrl": ("lower", "upper", "subdivisions", "rel.tol") if _cmel_nlminb else ("lower", "upper"),
             "hessianCtrl": ("r", "d", "eps", "h"),
             "optCtrl": ("eval.max", "iter.max", "trace", "abs.tol", "rel.tol", "x.tol", "xf.tol", "step.min",
                         "step.max", "sing.tol", "scale.init", "diff.g") if _cmel_nlminb else (),
             "glmerCtrl": ("optimizer", "calc.derivs"), "clogitCtrl": (), "clogisticCtrl": ()}
    for _nm, _ok in _used.items():
        _given = [key_ for key_ in _sub(_nm) if not any(o_.startswith(str(key_)) for o_ in _ok)]
        if _given:
            _mfwarn("Control setting%s %s in '%s' ignored (not used by the fitting code here)." % (
                "s" if len(_given) > 1 else "", ", ".join("'%s'" % g_ for g_ in _given), _nm))

    # ---- required packages ---------------------------------------------------------------------------------------
    if measure in ("OR", "RR", "RD", "IRR"):
        if (model == "UM.FS" and method == "ML") or model == "UM.RS" or (model in ("CM.AL", "CM.EL") and method == "ML"):
            if package == "GLMMadaptive":
                raise NotImplementedInPort("Please install the 'GLMMadaptive' package to fit this model.")
    if measure in ("PLO", "PR", "PLN", "IRLN") and method == "ML" and package == "GLMMadaptive":
        raise NotImplementedInPort("Please install the 'GLMMadaptive' package to fit this model.")
    if measure == "OR" and model == "CM.EL":
        if optimizer in _MISSING_PKG:
            raise NotImplementedInPort("Please install the '%s' package to use this optimizer." % _MISSING_PKG[optimizer])
        if optimizer == "clogistic":
            raise NotImplementedInPort("Please install the 'Epi' package to fit this model.")
        if optimizer == "clogit":
            raise NotImplementedInPort("optimizer='clogit' crashes R 4.6.0 (survival 3.8.6), so it is not implemented.")
        if hesspack == "calculus":
            raise NotImplementedInPort("Please install the 'calculus' package to fit this model.")
    if not _chkpd(X.T @ X, con["evtol"]):
        raise ValueError("Model matrix not of full rank. Cannot fit model.")

    level_ = _level(level)

    # ---- rescale X -----------------------------------------------------------------------------------------------
    X_orig = X.copy()
    is_d = None
    meanX = sdX = None
    scale_on = (not int_only) and int_incl and con["scaleX"]
    if scale_on:
        is_d = np.array([_is_dummy(X[:, j]) for j in range(p)])
        meanX = np.array([_r_colmean(X[:, j]) for j in range(1, p)])     # R: colMeans(), apply(, 2, sd), scale()
        sdX = np.array([_r_sd(X[:, j]) for j in range(1, p)])
        for j in range(p):
            if not is_d[j]:
                X[:, j] = _r_scale(X[:, j])

    # ---- model fitting ---------------------------------------------------------------------------------------------
    ctx = dict(k=k, p=p, X=X, method=method, nAGQ=nAGQ, package=package, skiphet=skiphet, coding=coding, cor=cor,
               tab=tab, con=con, optimizer=optimizer, optmethod=optmethod, intCtrl=intCtrl, hesspack=hesspack,
               hessianCtrl=hessianCtrl, hessian_default=hessian_default, measure=measure, model=model, level=level_, control=control,
               control_ctrl=dict(optCtrl=_sub("optCtrl")), glm_kw=glm_kw,
               glmer_kw=glmer_kw if glmer_steps else None, glmer_opt=glmer_kw)
    if measure in ("RR", "RD", "PR", "PLN"):
        fit = _fit_link(ctx)
    elif measure in ("OR", "IRR") and model in ("UM.FS", "UM.RS"):
        fit = _fit_two_group_um(ctx)
    elif measure in ("PLO", "IRLN"):
        fit = _fit_one_group(ctx)
    else:
        fit = _fit_conditional(ctx)
    beta, vb, tau2, sigma2, rho = fit["beta"], fit["vb"], fit["tau2"], fit["sigma2"], fit["rho"]
    parms, p_eff, k_eff = fit["parms"], fit["p_eff"], fit["k_eff"]
    ll_FE, ll_QE, ll_ML = fit["ll_FE"], fit["ll_QE"], fit.get("ll_ML", fit["ll_FE"])
    QEconv = fit["QEconv"]
    method_out = fit.get("method", method)
    se_tau2 = fit.get("se_tau2", np.nan)
    ci_lb_tau2 = fit.get("ci_lb_tau2", np.nan)
    ci_ub_tau2 = fit.get("ci_ub_tau2", np.nan)
    se_warn = fit.get("se_warn", False)

    # ---- heterogeneity tests -----------------------------------------------------------------------------------
    if k > 1 and QEconv:
        if "QE_Wld" in fit:
            QE_Wld = fit["QE_Wld"]
        else:
            b2, vb2 = fit["b2"], fit["vb2"]
            if len(b2) > 0:
                try:
                    chol = np.linalg.cholesky(vb2)
                    tmp = np.linalg.solve(chol, b2)
                    QE_Wld = float(tmp @ tmp)
                except np.linalg.LinAlgError:
                    _warn("Cannot invert the Hessian for the saturated model.")
                    QE_Wld = np.nan
            else:
                QE_Wld = 0.0
        QE_LRT = -2 * (ll_FE - ll_QE)
        if not np.isnan(QE_Wld) and QE_Wld <= 0:
            QE_Wld = 0.0
        if QE_LRT <= 0:
            QE_LRT = 0.0
        QE_df = k - p
        if QE_df > 0:
            QEp_Wld = float(stats.chi2.sf(QE_Wld, QE_df)) if not np.isnan(QE_Wld) else np.nan
            QEp_LRT = float(stats.chi2.sf(QE_LRT, QE_df))
        else:
            QEp_Wld = QEp_LRT = 1.0
    else:
        QE_Wld = QE_LRT = QEp_Wld = QEp_LRT = np.nan
        QE_df = None

    # ---- I^2 and H^2 -------------------------------------------------------------------------------------------------
    wi = 1 / vi
    W = np.diag(wi)
    stXWX = np.linalg.inv(Xyi.T @ W @ Xyi)
    P = W - W @ Xyi @ stXWX @ Xyi.T @ W
    with np.errstate(all="ignore"):          # R: 0/0 and x/0 give NaN and Inf without a message
        if i2def == "1":
            vt = (k_yi - p) / np.trace(P)
        else:
            vt = 1 / np.mean(wi)
        I2 = 100 * tau2 / (vt + tau2)
        H2 = tau2 / vt + 1

    # ---- Wald test of the moderators --------------------------------------------------------------------------------
    bi_ = np.array(btt_) - 1
    try:
        chol = np.linalg.cholesky(vb[np.ix_(bi_, bi_)])
        tmp = np.linalg.solve(chol, beta[bi_])
        QM = float(tmp @ tmp)
    except np.linalg.LinAlgError:
        _warn("Cannot invert the Hessian for the QM-test.")
        QM = np.nan

    if scale_on:
        mX = np.zeros((p, p))
        mX[0, 0] = 1
        mX[0, 1:] = -1 * np.where(is_d[1:], 0.0, meanX / sdX)
        mX[1:, 1:] = np.diag(np.where(is_d[1:], 1.0, 1 / sdX))
        beta = mX @ beta
        vb = mX @ vb @ mX.T
        X = X_orig

    ddf = k - p if test == "t" else None
    ve = np.diag(vb)
    se = np.where(ve >= 0, np.sqrt(np.where(ve >= 0, ve, 0.0)), np.nan)
    zval = beta / se
    if test == "t":
        QM = QM / m
        QMdf = np.array([m, k - p], dtype=float)
        QMp = float(stats.f.sf(QM, QMdf[0], QMdf[1])) if QMdf[1] > 0 else np.nan
        pval = 2 * stats.t.sf(np.abs(zval), ddf) if ddf > 0 else np.full(p, np.nan)
        crit = _qt_exact(level_ / 2, ddf, lower_tail=False) if ddf > 0 else np.full(p, np.nan)
    else:
        QMdf = np.array([m, np.nan], dtype=float)
        QMp = float(stats.chi2.sf(QM, m))
        pval = 2 * stats.norm.sf(np.abs(zval))
        crit = stats.norm.isf(level_ / 2)
    ci_lb = beta - crit * se
    ci_ub = beta + crit * se

    # ---- fit statistics --------------------------------------------------------------------------------------------
    ll_ML = ll_FE if method in ("FE", "EE", "CE") else ll_ML
    dev_ML = -2 * (ll_ML - ll_QE)
    AIC_ML = -2 * ll_ML + 2 * parms
    BIC_ML = -2 * ll_ML + parms * math.log(k_eff)
    AICc_ML = -2 * ll_ML + 2 * parms * max(k_eff, parms + 2) / (max(k_eff, parms + 2) - parms - 1)
    nan = float("nan")
    fit_stats = FitStats(ML=dict(zip(FitStats.rows, map(float, [ll_ML, dev_ML, AIC_ML, BIC_ML, AICc_ML]))),
                         REML=dict(zip(FitStats.rows, [nan] * 5)))

    out = RmaGlmm()
    out.b = out.beta = beta
    out.se, out.zval, out.pval, out.ci_lb, out.ci_ub, out.vb = se, zval, pval, ci_lb, ci_ub, vb
    out.tau2, out.se_tau2, out.sigma2, out.rho = float(tau2), se_tau2, sigma2, rho
    out.ci_lb_tau2, out.ci_ub_tau2 = ci_lb_tau2, ci_ub_tau2
    out.I2, out.H2, out.vt = float(I2), float(H2), float(vt)
    out.QE_Wld, out.QEp_Wld, out.QE_LRT, out.QEp_LRT, out.QE_df = QE_Wld, QEp_Wld, QE_LRT, QEp_LRT, QE_df
    out.QM, out.QMdf, out.QMp = QM, QMdf, QMp
    out.k, out.k_f, out.k_yi, out.k_eff, out.k_all, out.p, out.p_eff, out.parms = k, k_f, k_yi, k_eff, k_all, p, p_eff, parms
    out.int_only, out.int_incl, out.intercept = bool(int_only), int_incl, intercept
    out.yi, out.vi, out.X, out.yi_f, out.vi_f, out.X_f = yi, vi, X, yi_f, vi_f, X_f
    out.ni, out.ni_f = ni_, ni_f
    out.ids, out.not_na, out.subset, out.not_na_yivi = ids, not_na, subset, not_na_yivi
    out.slab, out.slab_null = slab_v, slab_null
    out.measure, out.method, out.model, out.weighted = measure, method_out, model, True
    out.test, out.btt, out.m = test, btt_, m
    out.dfs = out.ddf = float(ddf) if ddf is not None else np.nan   # R: NA for the z-test
    out.digits, out.level, out.control, out.verbose = digits_v, level_, control, con["verbose"]
    out.add, out.to, out.drop00, out.nAGQ = add, to, drop00, nAGQ
    out.fit_stats = fit_stats
    out.data = data
    out.outdat_f, out.outdat = outdat_f, outdat
    out.se_warn = se_warn
    out.formula_yi, out.formula_mods = None, formula_mods
    out.beta_names = names
    out.ll_FE, out.ll_QE = ll_FE, ll_QE
    out.ll_marginal = fit.get("ll_marginal", ll_ML)
    out.optim = fit.get("optim")
    out.package = package
    out.na_action = na_action
    out._call = _orig_args   # as given by the caller (update() refits with changed arguments)
    return out


# ----------------------------------------------------------------------------------------------------------------
# helpers shared by the fits
# ----------------------------------------------------------------------------------------------------------------

def _qe_wald(glm_qe, skip):
    """b2.QE and vb2.QE of a saturated glm: coefficients after the first `skip` (aliased ones already removed)."""
    kept_coef = glm_qe["coef"][~np.isnan(glm_qe["coef"])]
    kk = glm_qe["kept"]
    return kept_coef[skip:], glm_qe["vcov"][np.ix_(kk, kk)][skip:, skip:]


def _outer(cl, base_fn, zl_fn, s, par0, lower, nagq, nu0, eps=1e-6):
    """Maximise the (profile) marginal log likelihood over par; nuisance shifts nu_i (pattern s) are
    profiled out per cluster.  Gradient by central differences at fixed nu (envelope theorem)."""
    cache = {"nu": nu0}

    def ll_vec(par, nu):
        base = base_fn(par)
        if nu is not None:
            base = base + nu[:, None] * np.asarray(s, float)[None, :]
        return _glmm.cluster_loglik(cl, base, zl_fn(par), nagq)

    def prof(par):
        if s is None:
            return None, ll_vec(par, None)
        base = base_fn(par)
        nu, ll = _glmm.profile_nuisance(cl, base, s, zl_fn(par), nagq, cache["nu"])
        cache["nu"] = nu
        return nu, ll

    def fun(par):
        nu, ll = prof(par)
        val = -ll.sum()
        g = np.zeros(len(par))
        for i in range(len(par)):
            hi, lo = par.copy(), par.copy()
            hi[i] += eps
            lo[i] -= eps
            if lower[i] is not None and lo[i] < lower[i]:
                lo[i] = par[i]
                g[i] = -(ll_vec(hi, nu).sum() - ll_vec(lo, nu).sum()) / eps
            else:
                g[i] = -(ll_vec(hi, nu).sum() - ll_vec(lo, nu).sum()) / (2 * eps)
        return val, g

    lo_b = [-np.inf if v is None else v for v in lower]
    r = _glmm.maximise(fun, np.asarray(par0, float), lo_b, [np.inf] * len(par0))
    par = r.x
    for _ in range(3):
        r2 = _glmm.maximise(fun, par, lo_b, [np.inf] * len(par0))
        if r2.fun < r.fun - 1e-13:
            r, par = r2, r2.x
        else:
            break
    nu, ll = prof(par)
    return par, nu, ll, r


def _optinfo(r, par):
    return dict(par=par, nit=r.nit, success=r.success, message=str(r.message))


def _cellsat_shift(cl, nagq, pkg):
    """lme4 quirk (verified against R): logLik() of a glmer fit with nAGQ > 1 omits the saturated-cell constant."""
    if pkg == "glmmTMB" or nagq <= 1:
        return 0.0
    return _glmm.cell_saturated_ll(cl)


# ----------------------------------------------------------------------------------------------------------------
# two-group unconditional models (OR / IRR; UM.FS, UM.RS)
# ----------------------------------------------------------------------------------------------------------------

def _fit_two_group_um(c):
    k, p, X, method, nAGQ, tab, measure = c["k"], c["p"], c["X"], c["method"], c["nAGQ"], c["tab"], c["measure"]
    pkg, coding, cor, model = c["package"], c["coding"], c["cor"], c["model"]
    if pkg == "glmmTMB":
        nAGQ = 1
    if measure == "OR":
        ai, bi, ci, di = tab.T
        xc = np.column_stack([ai, ci])
        nc = np.column_stack([ai + bi, ci + di])
        offc, fam = None, "binomial"
    else:
        x1, x2, t1, t2 = tab.T
        xc = np.column_stack([x1, x2])
        nc = None
        offc, fam = np.log(np.column_stack([t1, t2])), "poisson"
    cl = _glmm.Clusters(xc, nc, offc, fam)
    x_flat = xc.reshape(-1)
    n_flat = None if nc is None else nc.reshape(-1)
    off_flat = None if offc is None else offc.reshape(-1)
    group1 = np.tile([1.0, 0.0], k)
    grp = {0.5: np.tile([0.5, -0.5], k), 1: group1, 0: np.tile([0.0, 1.0], k)}[coding]
    Zg = np.array([grp[0], grp[1]])
    Xfit = np.repeat(X, 2, axis=0) * group1[:, None]
    const = np.ones((2 * k, 1))
    study_d = np.kron(np.eye(k), np.ones((2, 1)))
    study_g1 = study_d * group1[:, None]

    def glm(D):
        return _glmm.glm_fit(D, x_flat, n_flat, fam, off_flat, **c["glm_kw"])

    ll_QE = np.nan
    QEconv = False
    b2 = vb2 = None
    res = {}
    if model == "UM.FS":
        D_fe = np.hstack([Xfit, study_d]) if k > 1 else np.hstack([Xfit, const])
        fe = glm(D_fe)
        ll_FE = fe["ll"]
        if not c["skiphet"]:
            if k > 1:
                qe = glm(np.hstack([Xfit, study_d, study_g1]))
                b2, vb2 = _qe_wald(qe, k + p)
            else:
                qe = fe
                b2, vb2 = np.zeros(0), np.zeros((0, 0))
            ll_QE = qe["ll"]
            QEconv = True
        if method in ("FE", "EE", "CE"):
            beta, vb = fe["coef"][:p].copy(), fe["vcov"][:p, :p]
            tau2, sigma2, rho = 0.0, np.nan, np.nan
            parms, p_eff, k_eff = p + k, p + k, 2 * k
            ll_ML = ll_FE
        else:
            if pkg == "lme4" and _cl_constant(cl):
                _cannot("ML")          # glmer() stops: "Response is constant"
            # glmer()'s own sequence of steps (the simplex search runs in p + k + 1 dimensions); the exact maximum
            # for package="glmmTMB" and other second-stage optimizers
            f = _fit_um_fs(cl, X, Zg, fe["coef"], k, p, nAGQ, c["glmer_kw"] if pkg != "glmmTMB" else None,
                           np.hstack([Xfit, study_d]) if k > 1 else np.hstack([Xfit, const]))
            beta, vb, tau2 = f["beta"], f["vb"], f["tau2"]
            sigma2, rho = np.nan, np.nan
            parms, p_eff, k_eff = p + k + 1, p + k, 2 * k
            if pkg == "glmmTMB":
                ll_ML = f["ll_marginal"]
            elif QEconv:
                ll_ML = ll_QE - 0.5 * f["dev_cond"]
            else:
                ll_ML = f["ll_marginal"] - (_glmm.cell_saturated_ll(cl) if nAGQ > 1 else 0.0)
            res["ll_marginal"] = f["ll_marginal"]
            res["optim"] = f["optim"]
    else:
        nagq_fe = nAGQ
        gk = c["glmer_kw"]
        if pkg == "lme4" and _cl_constant(cl):
            _cannot("FE")              # glmer() stops: "Response is constant"
        fe = _fit_um_rs_fe(cl, X, Xfit, const, k, p, nagq_fe, fam, glm, gk)
        ll_FE = fe["ll"]
        sh = _cellsat_shift(cl, nagq_fe, pkg)
        if not c["skiphet"]:
            if k > 1:
                qe = _fit_um_rs_sat(cl, Xfit, const, study_g1, k, p, nagq_fe, fe, glm, gk)
                if qe is None:
                    _warn("Cannot fit saturated model (set 'verbose=TRUE' to obtain further details).")
                else:
                    ll_QE = qe["ll"]
                    b2, vb2 = qe["b2"], qe["vb2"]
                    QEconv = True
            else:
                ll_QE = ll_FE
                b2, vb2 = np.zeros(0), np.zeros((0, 0))
                QEconv = True
        if sh:
            res["ll_marginal"] = ll_FE
            ll_FE = ll_FE - sh
            if QEconv:
                ll_QE = ll_QE - sh
        if method in ("FE", "EE", "CE"):
            _vcov_msg(fe)                             # R calls vcov(res.FE) here, after the saturated fit
            beta, vb = fe["beta"], fe["vb"]
            tau2, sigma2, rho = 0.0, fe["sigma2"], np.nan
            parms, p_eff, k_eff = p + 2, p + 1, 2 * k
            ll_ML = ll_FE
        else:
            f = _fit_um_rs_ml(cl, Xfit, const, Zg, fe, k, p, cor, gk)
            beta, vb = f["beta"], f["vb"]
            tau2, sigma2, rho = f["tau2"], f["sigma2"], f["rho"]
            parms, p_eff, k_eff = p + 3, p + 1, 2 * k
            ll_ML = f["ll"]
            res["optim"] = f["optim"]
    out = dict(beta=beta, vb=vb, tau2=tau2, sigma2=sigma2, rho=rho, parms=parms, p_eff=p_eff, k_eff=k_eff,
               ll_FE=ll_FE, ll_QE=ll_QE, ll_ML=ll_ML, QEconv=QEconv)
    if QEconv:
        out["b2"], out["vb2"] = b2, vb2
    out.update(res)
    return out


def _fit_um_fs(cl, X, Zg, coef_fe, k, p, nagq, gk=None, D=None):
    """glmer(~ 0 + X.fit + study + (0 + group | study), nAGQ = nAGQ); by glmer()'s own sequence of steps when gk
    is given, otherwise (or when that breaks down) the exact maximum with the study intercepts profiled out."""
    # a study without events (or, for proportions, without non-events) in both groups has no finite study effect;
    # glmer() fits the model all the same, and so does the translation where it runs lme4's own arithmetic (same
    # steps, same data).  Elsewhere glmer()'s result for such a study is not reproduced (whether its covariance
    # matrix comes from the Hessian or from RX is decided by rounding), and the maximum of the likelihood is
    # returned, with the covariance matrix of the parameters that have a finite estimate.
    no_mle = bool(np.any(cl.x.sum(axis=1) == 0) or (cl.fam != "poisson" and np.any((cl.n - cl.x).sum(axis=1) == 0)))
    no_mle = no_mle and gk is not None and not _on_exact_path(cl, D, lambda th: Zg[:, None] * th[0], [1.0], nagq)
    if no_mle:
        warnings.warn("A study has no finite study effect (no events, or no non-events, in both groups); the maximum "
                      "of the likelihood is returned, which can differ from R's glmer() result in the third to "
                      "fifth digit.", MetaforWarning, stacklevel=2)
    if gk is not None and not no_mle:
        try:
            f = _glmer_try(cl, D, lambda th: Zg[:, None] * th[0], [1.0], [0.0], nagq=nagq, **gk)
        except _GlmerStop:
            _cannot("ML")
        if f is not None:
            _vcov_msg(f)
            return dict(beta=f["beta"][:p].copy(), vb=f["vcov"][:p, :p], tau2=float(f["theta"][0] ** 2),
                        dev_cond=f["dev_cond"], ll_marginal=f["ll"], optim=_glmer_info(f))
    nu0 = np.nan_to_num(coef_fe[p:p + k]) if len(coef_fe) >= p + k else np.zeros(k)
    base_fn = lambda par: np.column_stack([X @ par[:p], np.zeros(k)])
    zl_fn = lambda par: Zg[:, None] * par[p]
    par0 = np.concatenate([np.nan_to_num(coef_fe[:p]), [0.5]])
    par, nu, ll, r = _outer(cl, base_fn, zl_fn, [1, 1], par0, [None] * p + [0.0], nagq, nu0)
    beta, theta = par[:p], par[p]
    eta0 = base_fn(par) + nu[:, None]
    ZL = zl_fn(par)
    u = _glmm.conditional_modes(cl, eta0, ZL)
    eta = eta0 + cl.off + u @ ZL.T
    dev_cond = _glmm._deviance(cl.x.reshape(-1), cl.n.reshape(-1), eta.reshape(-1), cl.fam)
    flat = cl.x.sum(axis=1) == 0                     # no events, or only events, in both groups: no finite shift
    if cl.fam != "poisson":
        flat = flat | ((cl.n - cl.x).sum(axis=1) == 0)
    V = _glmm.observed_vcov(cl, base_fn, zl_fn, par, nu, [1, 1], nagq, flat=flat)
    return dict(beta=beta, vb=V[:p, :p], tau2=float(theta ** 2), dev_cond=dev_cond, ll_marginal=float(ll.sum()),
                optim=_optinfo(r, par))


class _GlmerStop(Exception):
    """glmer() stopped with an error (a try-error in rma.glmm(), which then says 'Cannot fit ... model')."""


def _response_constant(x, n=None):
    """lme4's check.response.not.const (default "stop"): fewer than two distinct values of the response, which is
    the proportion of each cell (0 for a cell without observations, as binomial()$initialize sets it) or the count."""
    x = np.asarray(x, float)
    if n is None:
        y = x
    else:
        n = np.asarray(n, float)
        y = np.where(n > 0, x / np.where(n > 0, n, 1.0), 0.0)
    return len(np.unique(y)) < 2


def _cl_constant(cl):
    return _response_constant(cl.x, None if cl.fam == "poisson" else cl.n)


def _on_exact_path(cl, Xfull, zl_fn, theta0, nagq):
    """True when _glmm_lme4.glmer() runs lme4's own arithmetic for this model (its own condition, repeated here)."""
    L = _glmm_lme4
    return bool(L._EXACT and nagq >= 1 and np.asarray(Xfull).shape[1] < 32
                and L._re_structure(zl_fn, len(theta0), cl.x.shape[1]) is not None)


def _glmer_try(*args, **kwargs):
    """glmer() by lme4's own sequence of steps.

    Raises _GlmerStop where lme4 stops: a constant response (on every platform), and, on the path that runs lme4's
    own arithmetic, a failure of pwrssUpdate or of the simplex set-up.  On the other path such a failure need not
    be lme4's, so None is returned (with a warning) and the caller returns the exact maximum instead; the same when
    the result is not finite."""
    if _cl_constant(args[0]):
        raise _GlmerStop("Response is constant")
    f = None
    try:
        f = _glmm_lme4.glmer(*args, **kwargs)
    except (FloatingPointError, ValueError) as err:
        if _on_exact_path(args[0], args[1], args[2], args[3], kwargs.get("nagq", 1)):
            raise _GlmerStop(str(err))
    except np.linalg.LinAlgError:
        pass
    if f is not None and not (np.all(np.isfinite(f["par"])) and np.isfinite(f["fval"])
                              and np.all(np.isfinite(f["vcov"]))):
        f = None
    if f is None:
        warnings.warn("The fitting sequence of glmer() broke down numerically for this model; the maximum of the "
                      "likelihood is returned instead, which can differ from R's result in the third to fifth digit.",
                      MetaforWarning, stacklevel=2)
    else:
        for w in f.get("warnings", ()):               # lme4's checkConv() messages, given when the fit is made
            _warn(w)
    return f


def _vcov_msg(f):
    """The message of lme4's vcov() (fall back to RX); R gives it where rma.glmm() calls vcov() on the fit."""
    if f is not None and f.get("vcov_warning"):
        _warn(f["vcov_warning"])


def _glmer_info(f):
    return dict(par=f["par"], nit=f["feval"], success=f["status"] == "xcvg", message=f["status"])


def _rs_start(Xfit, const, glm):
    g = glm(np.hstack([Xfit, const]))
    co = np.nan_to_num(g["coef"])
    return co[:-1], float(co[-1])


def _fit_um_rs_fe(cl, X, Xfit, const, k, p, nagq, fam, glm, gk=None):
    """glmer(~ 0 + X.fit + const + (1 | study)): random study intercept; X.fit includes the group-1 dummy."""
    Zi = np.array([[1.0], [1.0]])
    beta0, b0 = _rs_start(Xfit, const, glm)
    f = None
    if gk is not None:
        try:
            f = _glmer_try(cl, np.hstack([Xfit, const]), lambda th: Zi * th[0], [1.0], [0.0], nagq=nagq,
                           beta0=np.concatenate([beta0 if len(beta0) == p else np.zeros(p), [b0]]), **gk)
        except _GlmerStop:
            _cannot("FE")
    if f is not None:
        return dict(beta=f["beta"][:p].copy(), vb=f["vcov"][:p, :p], sigma2=float(f["theta"][0] ** 2), b0=f["beta"][p],
                    theta=float(f["theta"][0]), ll=f["ll"], par=np.concatenate([f["beta"], f["theta"]]),
                    optim=_glmer_info(f), vcov_warning=f.get("vcov_warning"))
    base_fn = lambda par: np.column_stack([X @ par[:p] + par[p], np.full(k, par[p])])
    zl_fn = lambda par: Zi * par[p + 1]
    par0 = np.concatenate([beta0 if len(beta0) == p else np.zeros(p), [b0, 1.0]])
    par, _, ll, r = _outer(cl, base_fn, zl_fn, None, par0, [None] * (p + 1) + [0.0], nagq, None)
    V = _glmm.observed_vcov(cl, base_fn, zl_fn, par, None, None, nagq)
    return dict(beta=par[:p], vb=V[:p, :p], sigma2=float(par[p + 1] ** 2), b0=par[p], theta=par[p + 1],
                ll=float(ll.sum()), par=par, optim=_optinfo(r, par))


def _fit_um_rs_sat(cl, Xfit, const, study_g1, k, p, nagq, fe, glm, gk=None):
    """Saturated model of UM.RS: glmer(~ 0 + X.QE + (1 | study)), X.QE = [X.fit, const, study:group1] minus
    aliased columns.  The group-1 cell of each study carries a free shift delta_i (profiled out)."""
    Zi = np.array([[1.0], [1.0]])
    XQE = np.hstack([Xfit, const, study_g1])
    g = glm(XQE)                      # only used for the aliasing pattern (as in R)
    kept = g["kept"]
    XQEk = XQE[:, kept]
    f = None
    if gk is not None:
        try:
            f = _glmer_try(cl, XQEk, lambda th: Zi * th[0], [1.0], [0.0], nagq=nagq, start=[fe["theta"]], **gk)
        except _GlmerStop:
            return None                # R: "Cannot fit saturated model"; QE.Wld and QE.LRT are then missing
    if f is not None:
        _vcov_msg(f)
        return dict(ll=f["ll"], b2=f["beta"][p + 1:].copy(), vb2=f["vcov"][p + 1:, p + 1:], coef=f["beta"], par=f["par"])
    a, c = cl.x[:, 0], cl.x[:, 1]
    if cl.fam == "poisson":
        d0 = np.log(a + .5) - np.log(c + .5) - (cl.off[:, 0] - cl.off[:, 1])
    else:
        n1, n2 = cl.n[:, 0], cl.n[:, 1]
        d0 = np.log((a + .5) / (n1 - a + .5)) - np.log((c + .5) / (n2 - c + .5))
    base_fn = lambda par: np.column_stack([np.full(k, par[0]), np.full(k, par[0])])
    zl_fn = lambda par: Zi * par[1]
    par0 = np.array([fe["b0"], fe["theta"]])
    par, nu, ll, r = _outer(cl, base_fn, zl_fn, [1, 0], par0, [None, 0.0], nagq, d0)
    Vf = _glmm.observed_vcov(cl, base_fn, zl_fn, par, nu, [1, 0], nagq)
    idx = np.concatenate([[0], 2 + np.arange(k)])
    Vphi = Vf[np.ix_(idx, idx)]
    A = np.zeros((2 * k, 1 + k))
    A[:, 0] = 1.0
    A[0::2, 1:] = np.eye(k)
    T = np.linalg.pinv(XQEk) @ A
    coef = T @ np.concatenate([[par[0]], nu])
    V = T @ Vphi @ T.T
    b2, vb2 = coef[p + 1:], V[p + 1:, p + 1:]
    return dict(ll=float(ll.sum()), b2=b2, vb2=vb2, coef=coef, par=par)


def _fit_um_rs_ml(cl, Xfit, const, Zg, fe, k, p, cor, gk=None):
    """glmer(~ 0 + X.fit + const + (group || study)) [cor=False] or (group | study) [cor=True]; Laplace."""
    Zm = np.column_stack([np.ones(2), Zg])
    if gk is not None:
        if cor:
            zl = lambda th: Zm @ np.array([[th[0], 0.0], [th[1], th[2]]])
            th0, low = [1.0, 0.0, 1.0], [0.0, None, 0.0]
        else:
            zl = lambda th: Zm * np.array([th[0], th[1]])[None, :]
            th0, low = [1.0, 1.0], [0.0, 0.0]
        try:
            f = _glmer_try(cl, np.hstack([Xfit, const]), zl, th0, low, nagq=1, beta0=fe["par"][:p + 1], **gk)
        except _GlmerStop:
            _cannot("ML")
    if gk is not None and f is not None:
        _vcov_msg(f)
        th = f["theta"]
        if cor:
            Lm = np.array([[th[0], 0.0], [th[1], th[2]]])
            Sm = Lm @ Lm.T
            sigma2, tau2 = Sm[0, 0], Sm[1, 1]
            rho = Sm[0, 1] / math.sqrt(tau2 * sigma2)
        else:
            sigma2, tau2, rho = th[0] ** 2, th[1] ** 2, np.nan
        return dict(beta=f["beta"][:p].copy(), vb=f["vcov"][:p, :p], tau2=float(tau2), sigma2=float(sigma2), rho=rho,
                    ll=f["ll"], optim=_glmer_info(f))
    base_fn = lambda par: (Xfit @ par[:p] + par[p]).reshape(k, 2)
    if cor:
        def zl_fn(par):
            L = np.array([[par[p + 1], 0.0], [par[p + 2], par[p + 3]]])
            return Zm @ L
        par0 = np.concatenate([fe["par"][:p + 1], [fe["theta"], 0.0, 0.5]])
        lower = [None] * (p + 1) + [0.0, None, 0.0]
    else:
        def zl_fn(par):
            return Zm * np.array([par[p + 1], par[p + 2]])[None, :]
        par0 = np.concatenate([fe["par"][:p + 1], [fe["theta"], 0.5]])
        lower = [None] * (p + 1) + [0.0, 0.0]
    par, _, ll, r = _outer(cl, base_fn, zl_fn, None, par0, lower, 1, None)
    V = _glmm.observed_vcov(cl, base_fn, zl_fn, par, None, None, 1)
    if cor:
        L = np.array([[par[p + 1], 0.0], [par[p + 2], par[p + 3]]])
        S = L @ L.T
        sigma2, tau2 = S[0, 0], S[1, 1]
        rho = S[0, 1] / math.sqrt(tau2 * sigma2)
    else:
        sigma2, tau2, rho = par[p + 1] ** 2, par[p + 2] ** 2, np.nan
    return dict(beta=par[:p], vb=V[:p, :p], tau2=float(tau2), sigma2=float(sigma2), rho=rho, ll=float(ll.sum()),
                optim=_optinfo(r, par))


# ----------------------------------------------------------------------------------------------------------------
# measures RR, PLN (log link) and RD, PR (identity link): binomial models with a non-canonical link
# ----------------------------------------------------------------------------------------------------------------
# Translated from the Julia port (src/port/rma_glmm.jl, src/port/glmm_lme4.jl: the _l4_um_* / _l4_cond_ml calls) and
# checked against rma.glmm.r: the same sequence of glm() and glmer() calls as for measure "OR" / "PLO", with
# family = binomial(link = "log") or binomial(link = "identity").

_LINK = {"RR": "log", "PLN": "log", "RD": "identity", "PR": "identity"}


def _cannot(what):
    raise ValueError("Cannot fit %s model (set 'verbose=TRUE' to obtain further details)." % what)


def _fit_link(c):
    k, p, X, method, nAGQ, tab, measure = c["k"], c["p"], c["X"], c["method"], c["nAGQ"], c["tab"], c["measure"]
    pkg, coding, cor, model = c["package"], c["coding"], c["cor"], c["model"]
    link = _LINK[measure]
    if pkg != "lme4":
        raise NotImplementedInPort("rma_glmm(measure='%s') with control package='%s': only package='lme4' is "
                                   "implemented for the log / identity link measures." % (measure, pkg))
    go = c["glmer_opt"]
    for o_ in go["optimizer"]:
        if o_ not in ("bobyqa", "Nelder_Mead"):
            raise NotImplementedInPort("glmerCtrl optimizer '%s' (available: \"bobyqa\", \"Nelder_Mead\")" % o_)
    fe_method = method in ("FE", "EE", "CE")

    def glmfit(D, x, n, warn=True):
        """glm(); None stands for R's try-error."""
        try:
            r = _glmm.glm_fit_link(D, x, n, link, None, **c["glm_kw"])
        except (ArithmeticError, np.linalg.LinAlgError):
            return None
        if warn:
            for w in r["warnings"]:
                _warn(w)
        return r

    def l4try(x, n, D, Z, lamfn, theta0, lower, grp, nagq, start=None):
        """glmer(); its warnings are passed on; None stands for R's try-error."""
        if _response_constant(x, n):
            return None                # lme4: "Response is constant"
        try:
            r = _glmm_lme4.glmer_link(link, x, n, D, Z, lamfn, theta0, lower, grp, None, nagq=nagq, start=start,
                                      calc_derivs=go["calc_derivs"], optimizer=go["optimizer"])
        except (ArithmeticError, np.linalg.LinAlgError, ValueError):
            return None
        for w in r["warnings"]:
            _warn(w)
        return r

    def lam_scalar(q):
        eye = np.eye(q)
        return lambda th: th[0] * eye

    ll_QE = np.nan
    QEconv = False
    b2, vb2 = np.zeros(0), np.zeros((0, 0))
    sigma2 = rho = np.nan
    res = {}

    if measure in ("RR", "RD"):
        # ---- unconditional models: two cells per study
        ai, bi, ci, di = tab.T
        x_flat = np.column_stack([ai, ci]).reshape(-1)
        n_flat = np.column_stack([ai + bi, ci + di]).reshape(-1)
        group1 = np.tile([1.0, 0.0], k)
        Zg = {0.5: np.array([0.5, -0.5]), 1: np.array([1.0, 0.0]), 0: np.array([0.0, 1.0])}[coding]
        Xfit = np.repeat(X, 2, axis=0) * group1[:, None]
        const = np.ones((2 * k, 1))
        study_d = np.kron(np.eye(k), np.ones((2, 1)))
        study_g1 = study_d * group1[:, None]
        grp2 = np.repeat(np.arange(k), 2)
        k_eff = 2 * k
        if model == "UM.FS":
            D_fe = np.hstack([Xfit, study_d]) if k > 1 else np.hstack([Xfit, const])
            fe = glmfit(D_fe, x_flat, n_flat)
            if fe is None:
                _cannot("FE")
            ll_FE = fe["ll"]
            if not c["skiphet"]:
                qe = glmfit(np.hstack([Xfit, study_d, study_g1]), x_flat, n_flat) if k > 1 else fe
                if qe is None:
                    _warn("Cannot fit saturated model (set 'verbose=TRUE' to obtain further details).")
                else:
                    QEconv, ll_QE = True, qe["ll"]
                    if k > 1:
                        b2, vb2 = _qe_wald(qe, k + p)
            if fe_method:
                beta, vb = fe["coef"][:p].copy(), fe["vcov"][:p, :p]
                tau2, parms, p_eff = 0.0, p + k, p + k
                ll_ML = ll_FE
            else:
                # glmer(dat.grp ~ 0 + X.fit + study + (0 + group | study), nAGQ = nAGQ)
                f = l4try(x_flat, n_flat, np.hstack([Xfit, study_d]), study_d * np.tile(Zg, k)[:, None],
                          lam_scalar(k), [1.0], [0.0], grp2, nAGQ)
                if f is None:
                    _cannot("ML")
                beta, vb, tau2 = f["beta"][:p].copy(), f["vcov"][:p, :p], float(f["theta"][0] ** 2)
                parms, p_eff = p + k + 1, p + k
                # R: ll.ML <- ll.QE - 1/2 * deviance(res.ML), or logLik(res.ML) when the saturated model failed
                ll_ML = f["ll"] if not QEconv else ll_QE - 0.5 * f["dev_cond"]
                res["ll_marginal"] = f["ll"]
        else:
            # ---- UM.RS as R fits it: three glmer() calls
            # glmer(dat.grp ~ 0 + X.fit + const + (1 | study), nAGQ = nAGQ)
            fe = l4try(x_flat, n_flat, np.hstack([Xfit, const]), study_d, lam_scalar(k), [1.0], [0.0], grp2,
                       nAGQ) if k > 1 else None
            if fe is None:
                _cannot("FE")
            ll_FE = fe["ll"]
            if not c["skiphet"]:
                XQE = np.hstack([Xfit, const, study_g1])
                gq = glmfit(XQE, x_flat, n_flat, warn=False)     # aliasing pattern only: try(glm(...), silent=TRUE)
                if gq is None:
                    # R: X.QE[, !is.na(coef(res.QE))] with res.QE a try-error stops with this message (R 4.6.0)
                    raise ValueError("$ operator is invalid for atomic vectors")
                # glmer(dat.grp ~ 0 + X.QE + (1 | study), start = theta of the fixed-effects fit)
                qe = l4try(x_flat, n_flat, XQE[:, gq["kept"]], study_d, lam_scalar(k), [1.0], [0.0], grp2, nAGQ,
                           start=[float(fe["theta"][0])])
                if qe is None:
                    _warn("Cannot fit saturated model (set 'verbose=TRUE' to obtain further details).")
                else:
                    QEconv, ll_QE = True, qe["ll"]
                    b2, vb2 = qe["beta"][p + 1:].copy(), qe["vcov"][p + 1:, p + 1:]
            if fe_method:
                beta, vb = fe["beta"][:p].copy(), fe["vcov"][:p, :p]
                tau2, sigma2 = 0.0, float(fe["theta"][0] ** 2)
                parms, p_eff = p + 2, p + 1
                ll_ML = ll_FE
            else:
                # glmer(dat.grp ~ 0 + X.fit + const + (group || study))  or  (group | study) when cor = TRUE; Laplace
                if cor:
                    Z = np.zeros((2 * k, 2 * k))
                    for i in range(k):
                        for j in range(2):
                            Z[2 * i + j, 2 * i] = 1.0
                            Z[2 * i + j, 2 * i + 1] = Zg[j]

                    def lam(th):
                        L = np.zeros((2 * k, 2 * k))
                        for i in range(k):
                            L[2 * i, 2 * i], L[2 * i + 1, 2 * i], L[2 * i + 1, 2 * i + 1] = th[0], th[1], th[2]
                        return L
                    f = l4try(x_flat, n_flat, np.hstack([Xfit, const]), Z, lam, [1.0, 0.0, 1.0],
                              [0.0, -np.inf, 0.0], grp2, 1)
                else:
                    Z = np.hstack([study_d, study_d * np.tile(Zg, k)[:, None]])
                    lam = lambda th: np.diag(np.concatenate([np.full(k, th[0]), np.full(k, th[1])]))
                    f = l4try(x_flat, n_flat, np.hstack([Xfit, const]), Z, lam, [1.0, 1.0], [0.0, 0.0], grp2, 1)
                if f is None:
                    _cannot("ML")
                th = f["theta"]
                if cor:
                    sigma2, tau2 = float(th[0] ** 2), float(th[1] ** 2 + th[2] ** 2)
                    with np.errstate(all="ignore"):
                        rho = float(th[0] * th[1] / np.sqrt(tau2 * sigma2))
                else:
                    sigma2, tau2 = float(th[0] ** 2), float(th[1] ** 2)
                beta, vb = f["beta"][:p].copy(), f["vcov"][:p, :p]
                parms, p_eff = p + 3, p + 1
                ll_ML = f["ll"]
    else:
        # ---- one-group outcomes (PR, PLN): one cell per study
        xi, mi = tab.T
        ni = xi + mi
        k_eff = k
        fe = glmfit(X, xi, ni)
        if fe is None:
            _cannot("FE")
        ll_FE = fe["ll"]
        if not c["skiphet"]:
            qe = glmfit(np.hstack([X, np.eye(k)]), xi, ni, warn=False) if k > 1 else fe   # suppressWarnings(glm())
            if qe is None:
                _warn("Cannot fit saturated model (set 'verbose=TRUE' to obtain further details).")
            else:
                QEconv, ll_QE = True, qe["ll"]
                if k > 1:
                    b2, vb2 = _qe_wald(qe, p)
        if fe_method:
            beta, vb = fe["coef"][:p].copy(), fe["vcov"][:p, :p]
            tau2, parms, p_eff = 0.0, p, p
            ll_ML = ll_FE
        else:
            # glmer(dat.grp ~ 0 + X.fit + (1 | study), nAGQ = nAGQ)
            f = l4try(xi, ni, X, np.eye(k), lam_scalar(k), [1.0], [0.0], np.arange(k), nAGQ)
            if f is None:
                _cannot("ML")
            beta, vb, tau2 = f["beta"].copy(), f["vcov"], float(f["theta"][0] ** 2)
            parms, p_eff = p + 1, p
            ll_ML = ll_QE - 0.5 * f["dev_cond"]           # R: NA when the saturated model could not be fitted
            res["ll_marginal"] = f["ll"]
    out = dict(beta=beta, vb=vb, tau2=tau2, sigma2=sigma2, rho=rho, parms=parms, p_eff=p_eff, k_eff=k_eff,
               ll_FE=ll_FE, ll_QE=ll_QE, ll_ML=ll_ML, QEconv=QEconv)
    if QEconv:
        out["b2"], out["vb2"] = b2, vb2
    out.update(res)
    return out


# ----------------------------------------------------------------------------------------------------------------
# one-cell-per-study models: CM.AL (OR), CM.EL (IRR; also the CM.AL start of CM.EL + OR), PLO, IRLN
# ----------------------------------------------------------------------------------------------------------------

def _one_cell_data(c):
    measure, tab = c["measure"], c["tab"]
    if measure == "OR":
        ai, bi, ci, di = tab.T
        return ai, ai + ci, np.log((ai + bi) / (ci + di)), "binomial"
    if measure == "IRR":
        x1, x2, t1, t2 = tab.T
        return x1, x1 + x2, np.log(t1 / t2), "binomial"
    if measure == "PLO":
        xi, mi = tab.T
        return xi, xi + mi, None, "binomial"
    xi, ti = tab.T
    return xi, None, np.log(ti), "poisson"


def _fit_one_cell(c):
    k, p, X, method, nAGQ = c["k"], c["p"], c["X"], c["method"], c["nAGQ"]
    pkg = c["package"]
    if pkg == "glmmTMB":
        nAGQ = 1
    x, n, off, fam = _one_cell_data(c)
    cl = _glmm.Clusters(x[:, None], None if n is None else n[:, None], None if off is None else off[:, None], fam)
    try:
        fe = _glmm.glm_fit(X, x, n, fam, off, **c["glm_kw"])
    except (_glmm.GlmError, np.linalg.LinAlgError):
        _cannot("FE")                  # glm() stops, e.g. "no observations informative at iteration 1"
    ll_FE = fe["ll"]
    ll_QE = np.nan
    QEconv = False
    b2 = vb2 = None
    XQE = None
    qe = None
    if not c["skiphet"]:
        if k > 1:
            XQE = np.hstack([X, np.eye(k)])
            with warnings.catch_warnings():
                if c["measure"] in ("PLO", "IRLN"):   # R: suppressWarnings(glm()) for these measures
                    warnings.simplefilter("ignore", MetaforWarning)
                qe = _glmm.glm_fit(XQE, x, n, fam, off, **c["glm_kw"])
            b2, vb2 = _qe_wald(qe, p)
        else:
            qe = fe
            b2, vb2 = np.zeros(0), np.zeros((0, 0))
        ll_QE = qe["ll"]
        QEconv = True
    out = dict(ll_FE=ll_FE, ll_QE=ll_QE, QEconv=QEconv, fe=fe, qe=qe, XQE=XQE, cl=cl, fam=fam, x=x, n=n, off=off)
    if QEconv:
        out["b2"], out["vb2"] = b2, vb2
    if method in ("FE", "EE", "CE"):
        out.update(beta=fe["coef"][:p].copy(), vb=fe["vcov"][:p, :p], tau2=0.0, sigma2=np.nan, rho=np.nan,
                   parms=p, p_eff=p, k_eff=k)
        return out
    f = None
    if pkg == "lme4" and _cl_constant(cl):
        _cannot("ML")                  # glmer() stops: "Response is constant"
    if c["glmer_kw"] is not None and pkg == "lme4":
        try:
            f = _glmer_try(cl, X, lambda th: np.array([[th[0]]]), [1.0], [0.0], nagq=nAGQ, beta0=fe["coef"][:p],
                           **c["glmer_kw"])
        except _GlmerStop:
            _cannot("ML")
    if f is not None:
        _vcov_msg(f)
        if QEconv:
            ll_ML = ll_QE - 0.5 * f["dev_cond"]
        else:
            ll_ML = f["ll"] - (_glmm.cell_saturated_ll(cl) if nAGQ > 1 else 0.0)
        out.update(beta=f["beta"].copy(), vb=f["vcov"], tau2=float(f["theta"][0] ** 2), sigma2=np.nan, rho=np.nan,
                   parms=p + 1, p_eff=p, k_eff=k, ll_ML=ll_ML, ll_marginal=f["ll"], optim=_glmer_info(f),
                   par=np.concatenate([f["beta"], f["theta"]]))
        return out
    base_fn = lambda par: (X @ par[:p])[:, None]
    zl_fn = lambda par: np.array([[par[p]]])
    par0 = np.concatenate([np.nan_to_num(fe["coef"][:p]), [0.5]])
    par, _, ll, r = _outer(cl, base_fn, zl_fn, None, par0, [None] * p + [0.0], nAGQ, None)
    V = _glmm.observed_vcov(cl, base_fn, zl_fn, par, None, None, nAGQ)
    eta0 = base_fn(par)
    ZL = zl_fn(par)
    u = _glmm.conditional_modes(cl, eta0, ZL)
    eta = eta0 + cl.off + u @ ZL.T
    dev_cond = _glmm._deviance(cl.x.reshape(-1), cl.n.reshape(-1), eta.reshape(-1), fam)
    if pkg == "glmmTMB":
        ll_ML = float(ll.sum())
    elif QEconv:
        ll_ML = ll_QE - 0.5 * dev_cond
    else:
        ll_ML = float(ll.sum()) - (_glmm.cell_saturated_ll(cl) if nAGQ > 1 else 0.0)
    out.update(beta=par[:p], vb=V[:p, :p], tau2=float(par[p] ** 2), sigma2=np.nan, rho=np.nan, parms=p + 1, p_eff=p,
               k_eff=k, ll_ML=ll_ML, ll_marginal=float(ll.sum()), optim=_optinfo(r, par), par=par)
    return out


_DROP = ("fe", "qe", "XQE", "cl", "fam", "x", "n", "off")


def _fit_one_group(c):
    out = _fit_one_cell(c)
    return {key: v for key, v in out.items() if key not in _DROP}


def _fit_conditional(c):
    if c["measure"] == "OR" and c["model"] == "CM.EL":
        # the approximate-likelihood fit only supplies start values here; its exact maximum is used for them
        c = dict(c, glmer_kw=None)
    out = _fit_one_cell(c)
    if c["measure"] == "OR" and c["model"] == "CM.EL":
        from . import glmm_cm
        return glmm_cm.fit_cm_el(c, out)
    return {key: v for key, v in out.items() if key not in _DROP}
