# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of rma.mh() and rma.peto() from the R package 'metafor' 5.3-4 (rma.mh.r,
# rma.peto.r; pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer;
# distributed here under GPL-2.0-or-later.  See PROVENANCE.md (section S2).
"""rma_mh() (Mantel-Haenszel; OR, RR, RD, IRR, IRD) and rma_peto() (Peto's one-step method).

faithful line-by-line translation of rma.mh.r / rma.peto.r (slab, subset, drop00, add/to pairs, k.pos, IRR/IRD).
"""

import math
import sys
import warnings
from ._print import set_digits as _set_digits
from ._chksum import Rma
from ._warn import MetaforWarning

import numpy as np
from scipy import stats

from .escalc import escalc, NA as _R_NA
from ._rhelp import getx as _getx, chksubset as _chksubset, RFactor
from .rma_uni import FitStats, NotImplementedInPort, _level
from .rma_util import r_make_unique, slab_has_na, slab_as_list, na_action_arg


class _MhPeto(Rma):
    """What the rma.mh and rma.peto results share."""
    _chk = ("yi", "vi")

    def __getitem__(self, key):
        return getattr(self, key.replace(".", "_"))

    def __repr__(self):
        return "<%s measure=%s k=%d beta=%.6g>" % (type(self).__name__, self.measure, self.k, float(self.beta[0]))

    def format(self, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False):
        """Text that R's print() would write (print.rma.mh / print.rma.peto)."""
        from .print_rma import render_rma
        return render_rma(self, digits=digits, showfit=showfit)

    def __str__(self):
        return self.format()[:-1]

    def print(self, digits=None, showfit=False, file=None, **kw):
        import sys
        (file or sys.stdout).write(self.format(digits, showfit))

    def summary(self, digits=None):
        """R: summary.rma(); the returned object prints with the fit-statistics block."""
        from .rma_uni import SummaryRma
        return SummaryRma(self, digits)


class RmaMh(_MhPeto):
    """Result of rma_mh() (class c("rma.mh", "rma")); attribute names follow R ('.' -> '_')."""


class RmaPeto(_MhPeto):
    """Result of rma_peto() (class c("rma.peto", "rma"))."""


# R's rma.peto does not inherit from rma.mh, so RmaMh is not in RmaPeto's base classes.  The package's own
# isinstance(x, RmaMh) tests mean "either of the two", which this registration keeps.
RmaMh.register(RmaPeto)


_NA = float("nan")


def _rsum(x):
    """R: sum() (sequential accumulation, as R's C loop on arm64 where long double == double); numpy's pairwise
    summation differs in the last bit, which matters for exact ties such as beta.exp == 1 in rma.mh()."""
    x = np.asarray(x, dtype=float).ravel()
    return np.cumsum(x)[-1] if x.size else np.float64(0.0)


def _rmax0(v):
    """R: max(0, v), which is NaN when v is NaN (Python's max() would return 0)."""
    return np.nan if np.isnan(v) else max(0.0, float(v))


def _rsum_na(x):
    x = np.asarray(x, dtype=float)
    return _rsum(x[~np.isnan(x)])


def _fit_stats(yi, vi, QE_or_RSS, guard=True):
    k_yi = len(yi)
    wi = 1 / vi
    with np.errstate(all="ignore"):
        if k_yi >= 1 or not guard:
            ll_ML = -0.5 * k_yi * math.log(2 * math.pi) - 0.5 * np.sum(np.log(vi)) - 0.5 * QE_or_RSS
            ll_REML = (-0.5 * (k_yi - 1) * math.log(2 * math.pi) + 0.5 * np.log(k_yi) - 0.5 * np.sum(np.log(vi))
                       - 0.5 * np.log(np.sum(wi)) - 0.5 * QE_or_RSS)
            dev_ML = -2 * ll_ML if np.any(vi <= 0) else -2 * (ll_ML - _rsum(-(0.918938533204672741780329736406 + np.log(np.sqrt(vi)))))
            AIC_ML = -2 * ll_ML + 2
            BIC_ML = -2 * ll_ML + np.log(k_yi)
            AICc_ML = -2 * ll_ML + 2 * max(k_yi, 3) / (max(k_yi, 3) - 2)
            dev_REML = -2 * (ll_REML - 0)
            AIC_REML = -2 * ll_REML + 2
            BIC_REML = -2 * ll_REML + np.log(k_yi - 1)
            AICc_REML = -2 * ll_REML + 2 * max(k_yi - 1, 3) / (max(k_yi - 1, 3) - 2)
            vals = ([ll_ML, dev_ML, AIC_ML, BIC_ML, AICc_ML], [ll_REML, dev_REML, AIC_REML, BIC_REML, AICc_REML])
        else:
            vals = ([np.nan] * 5, [np.nan] * 5)
    return FitStats(ML=dict(zip(FitStats.rows, map(float, vals[0]))), REML=dict(zip(FitStats.rows, map(float, vals[1]))))


def _two(v, d0, name, fn):
    v = list(np.atleast_1d(np.asarray(v, dtype=object))) if not isinstance(v, (list, tuple)) else list(v)
    if len(v) == 1:
        v = [v[0], d0]
    if len(v) != 2:
        raise ValueError("Argument '%s' should specify one or two values (see 'help(%s)')." % (name, fn))
    return v


from ._rhelp import check_flag, IF_FLAG, IF_OR_K  # noqa: E402


def _args(add, to, drop00, fn):
    add = _two(add, 0, "add", fn)
    to = _two(to, "none", "to", fn)
    if drop00 is None:      # R: NULL has length 0
        raise ValueError("Argument 'drop00' should specify one or two values (see 'help(%s)')." % fn)
    drop00 = _two(drop00, False, "drop00", fn)
    for t in to:
        if t not in ("all", "only0", "if0all", "none"):
            raise ValueError("Unknown 'to' argument specified.")
    return [float(a) for a in add], to, drop00


def _drop00_flags(drop00):
    """R: escalc() takes drop00[1] only as a logical; it is called after ``verbose`` was read."""
    if not isinstance(drop00[0], (bool, np.bool_)):
        raise ValueError("Unknown 'drop00' argument specified.")
    return [bool(d) for d in drop00]


def _labels(slab, k, subset, ids_k):
    """slab handling shared by rma.mh and rma.peto: returns (slab list, slab_null)."""
    if slab is None:
        return None, True
    if slab_has_na(slab):
        raise ValueError("NAs in study labels.")
    if len(np.atleast_1d(slab)) != k:
        raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the dataset (%d)."
                         % (len(np.atleast_1d(slab)), k))
    return slab_as_list(slab), False


def _add_to(cols, to2, add2, test_cols=None):
    """add/to procedure of the second elements of 'add'/'to' (cols = list of count arrays; test_cols = those checked for 0)."""
    cols = [c.copy() for c in cols]
    chk = cols if test_cols is None else [cols[i] for i in test_cols]
    if to2 == "all":
        cols = [c + add2 for c in cols]
    elif to2 == "only0":
        with np.errstate(invalid="ignore"):
            id0 = np.zeros(len(cols[0]), dtype=bool)
            for c in chk:
                id0 |= (c == 0)
        for c in cols:
            c[id0] = c[id0] + add2
    elif to2 == "if0all":
        with np.errstate(invalid="ignore"):
            id0 = np.zeros(len(cols[0]), dtype=bool)
            for c in chk:
                id0 |= (c == 0)
        if id0.any():
            cols = [c + add2 for c in cols]
    return cols


def _vm(verbose, msg):
    """R: if (verbose) message(msg) -- to stderr."""
    if verbose:
        sys.stderr.write(msg + "\n")


def _recycle_sub(a, b):
    """R: a - b, recycling the shorter vector to the length of the longer one (R warns when the lengths are not
    multiples of each other); a zero-length operand gives a zero-length result."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if len(a) == 0 or len(b) == 0:
        return np.zeros(0)
    n = max(len(a), len(b))
    if n % len(a) or n % len(b):
        warnings.warn("longer object length is not a multiple of shorter object length", MetaforWarning)
    return a[np.arange(n) % len(a)] - b[np.arange(n) % len(b)]


def _tables(ai, bi, ci, di, n1i, n2i, data, slab, subset, measure, add, to, drop00, extra_esc, fn, verbose=False,
            na_action="na.omit"):
    ai, bi, ci, di, n1i, n2i = (_getx(nm, v, data, checknumeric=True) for nm, v in
                                (("ai", ai), ("bi", bi), ("ci", ci), ("di", di), ("n1i", n1i), ("n2i", n2i)))
    slab = _getx("slab", slab, data) if isinstance(slab, str) else slab
    if isinstance(subset, str):
        subset = _getx("subset", subset, data)
    if bi is None and n1i is not None and ai is not None:
        bi = _recycle_sub(n1i, ai)
    if di is None and n2i is not None and ci is not None:
        di = _recycle_sub(n2i, ci)
    if any(v is None or len(v) == 0 for v in (ai, bi, ci, di)):
        raise ValueError("Must specify arguments ai, bi, ci, di (or ai, ci, n1i, n2i)%s." % (" for this measure" if fn == "rma.mh" else ""))
    if len({len(ai), len(bi), len(ci), len(di)}) > 1:
        # R recycles in the arithmetic (with a warning when the lengths are not multiples) and then escalc() stops
        raise ValueError("Supplied data vectors are not all of the same length.")
    ni = ai + bi + ci + di
    k = len(ai)
    k_all = k
    ids = np.arange(1, k + 1)
    _vm(verbose, "Generating/extracting the study labels ...")
    slab, slab_null = _labels(slab, k, subset, ids)
    if slab is None:
        slab = list(ids)    # R: slab <- ids (integers)
    subset_m = None
    if subset is not None:
        _vm(verbose, "Subsetting ...")
        subset_m = _chksubset(subset, k, "subset", stoponk0=True)
        ai, bi, ci, di, ni, ids = (v[subset_m] for v in (ai, bi, ci, di, ni, ids))
        slab = [s for s, m in zip(slab, subset_m) if m]
        k = len(ai)
    slab = r_make_unique(slab) if len(set(slab)) < len(slab) else slab
    dat = escalc(measure, ai=ai, bi=bi, ci=ci, di=di, add=add[0], to=to[0], drop00=drop00[0], cutoff=_NA, **extra_esc)
    yi, vi = np.array(dat.yi, dtype=float), np.array(dat.vi, dtype=float)
    if drop00[1]:
        with np.errstate(invalid="ignore"):
            id00 = ((ai == 0) & (ci == 0)) | ((bi == 0) & (di == 0))
        ai, bi, ci, di = ai.copy(), bi.copy(), ci.copy(), di.copy()
        for v in (ai, bi, ci, di):
            v[id00] = np.nan
    outdat_f = dict(ai=ai.copy(), bi=bi.copy(), ci=ci.copy(), di=di.copy())
    yi_f, vi_f, ni_f = yi.copy(), vi.copy(), ni.copy()
    k_f = k
    has_na = np.isnan(ai) | np.isnan(bi) | np.isnan(ci) | np.isnan(di)
    not_na = ~has_na
    if has_na.any():
        _vm(verbose, "Handling NAs in the table data ...")
        if na_action == "na.fail":
            raise ValueError("Missing values in tables.")
        ai, bi, ci, di = ai[not_na], bi[not_na], ci[not_na], di[not_na]
        k = len(ai)
        warnings.warn("%d %s with NAs omitted from model fitting." % (has_na.sum(), "studies" if has_na.sum() > 1 else "study"), MetaforWarning)
    if k < 1:
        raise ValueError("Processing terminated since k = 0.")
    yivi_na = np.isnan(yi) | np.isnan(vi)
    not_na_yivi = ~yivi_na
    if yivi_na.any():
        _vm(verbose, "Handling NAs in yi/vi ...")
        if na_action == "na.fail":
            raise ValueError("Missing yi/vi values.")
        yi, vi, ni = yi[not_na_yivi], vi[not_na_yivi], ni[not_na_yivi]
        warnings.warn("Some yi/vi values are NA.", MetaforWarning)
    k_yi = len(yi)
    ai, bi, ci, di = _add_to([ai, bi, ci, di], to[1], add[1])
    outdat = dict(ai=ai, bi=bi, ci=ci, di=di)
    return dict(outdat=outdat, outdat_f=outdat_f, ai=ai, bi=bi, ci=ci, di=di, yi=yi, vi=vi, yi_f=yi_f, vi_f=vi_f, ni=ni, ni_f=ni_f, k=k, k_f=k_f,
                k_yi=k_yi, k_all=k_all, ids=ids, not_na=not_na, not_na_yivi=not_na_yivi, slab=slab,
                slab_null=slab_null, subset=subset_m)


def _rates(x1i, x2i, t1i, t2i, data, slab, subset, measure, add, to, drop00, extra_esc, verbose=False,
           na_action="na.omit"):
    x1i, x2i, t1i, t2i = (_getx(nm, v, data, checknumeric=True) for nm, v in
                          (("x1i", x1i), ("x2i", x2i), ("t1i", t1i), ("t2i", t2i)))
    slab = _getx("slab", slab, data) if isinstance(slab, str) else slab
    if isinstance(subset, str):
        subset = _getx("subset", subset, data)
    if any(v is None or len(v) == 0 for v in (x1i, x2i, t1i, t2i)):
        raise ValueError("Must specify arguments x1i, x2i, t1i, t2i for this measure.")
    if len({len(x1i), len(x2i), len(t1i), len(t2i)}) > 1:
        raise ValueError("Supplied data vectors are not all of the same length.")
    ni = t1i + t2i
    k = len(x1i)
    k_all = k
    ids = np.arange(1, k + 1)
    _vm(verbose, "Generating/extracting the study labels ...")
    slab, slab_null = _labels(slab, k, subset, ids)
    if slab is None:
        slab = list(ids)    # R: slab <- ids (integers)
    subset_m = None
    if subset is not None:
        _vm(verbose, "Subsetting ...")
        subset_m = _chksubset(subset, k, "subset", stoponk0=True)
        x1i, x2i, t1i, t2i, ni, ids = (v[subset_m] for v in (x1i, x2i, t1i, t2i, ni, ids))
        slab = [s for s, m in zip(slab, subset_m) if m]
        k = len(x1i)
    slab = r_make_unique(slab) if len(set(slab)) < len(slab) else slab
    # A missing value of the data is R's NA here: escalc() reads numpy.nan as R's NaN, which would blank vi as
    # well, while R keeps the vi of IRR (1/x1i + 1/x2i) when only a person-time is missing.
    dat = escalc(measure, **{nm: np.where(np.isnan(v), _R_NA, v) for nm, v in
                             (("x1i", x1i), ("x2i", x2i), ("t1i", t1i), ("t2i", t2i))},
                 add=add[0], to=to[0], drop00=drop00[0], cutoff=_NA, **extra_esc)
    yi, vi = np.array(dat.yi, dtype=float), np.array(dat.vi, dtype=float)
    if drop00[1]:
        with np.errstate(invalid="ignore"):
            id00 = (x1i == 0) & (x2i == 0)
        x1i, x2i = x1i.copy(), x2i.copy()
        x1i[id00] = np.nan
        x2i[id00] = np.nan
    outdat_f = dict(x1i=x1i.copy(), x2i=x2i.copy(), t1i=t1i.copy(), t2i=t2i.copy())
    yi_f, vi_f, ni_f = yi.copy(), vi.copy(), ni.copy()
    k_f = k
    has_na = np.isnan(x1i) | np.isnan(x2i) | np.isnan(t1i) | np.isnan(t2i)
    not_na = ~has_na
    if has_na.any():
        _vm(verbose, "Handling NAs in the table data ...")
        if na_action == "na.fail":
            raise ValueError("Missing values in tables.")
        x1i, x2i, t1i, t2i = x1i[not_na], x2i[not_na], t1i[not_na], t2i[not_na]
        k = len(x1i)
        warnings.warn("%d %s with NAs omitted from model fitting." % (has_na.sum(), "studies" if has_na.sum() > 1 else "study"), MetaforWarning)
    if k < 1:
        raise ValueError("Processing terminated since k = 0.")
    yivi_na = np.isnan(yi) | np.isnan(vi)
    not_na_yivi = ~yivi_na
    if yivi_na.any():
        _vm(verbose, "Handling NAs in yi/vi ...")
        if na_action == "na.fail":
            raise ValueError("Missing yi/vi values.")
        yi, vi, ni = yi[not_na_yivi], vi[not_na_yivi], ni[not_na_yivi]
        warnings.warn("Some yi/vi values are NA.", MetaforWarning)
    k_yi = len(yi)
    x1i, x2i = _add_to([x1i, x2i], to[1], add[1])
    outdat = dict(x1i=x1i, x2i=x2i, t1i=t1i, t2i=t2i)
    return dict(outdat=outdat, outdat_f=outdat_f, x1i=x1i, x2i=x2i, t1i=t1i, t2i=t2i, yi=yi, vi=vi, yi_f=yi_f, vi_f=vi_f, ni=ni, ni_f=ni_f, k=k,
                k_f=k_f, k_yi=k_yi, k_all=k_all, ids=ids, not_na=not_na, not_na_yivi=not_na_yivi, slab=slab,
                slab_null=slab_null, subset=subset_m)


def _finish(res, beta, se, level, QE, QEp, I2, H2, yi, vi, k_yi, fit_stats, tab, measure):
    with np.errstate(all="ignore"):
        crit = stats.norm.isf(level / 2)
        zval = float(np.float64(beta) / np.float64(se))   # R: 0/0 is NaN (a fit of studies without events), not an error
        res.pval = 2 * stats.norm.sf(abs(zval))
        res.ci_lb, res.ci_ub = beta - crit * se, beta + crit * se
    res.beta = res.b = np.array([beta], dtype=float)
    res.beta_names = ["intrcpt"]
    res.se, res.zval = se, zval
    res.vb = np.array([[se ** 2]])
    res.tau2 = res.tau2_f = 0.0
    res.I2, res.H2, res.QE, res.QEp = I2, H2, QE, QEp
    res.k, res.k_f, res.k_yi, res.k_eff, res.k_all = tab["k"], tab["k_f"], k_yi, tab["k"], tab["k_all"]
    res.p = res.p_eff = res.parms = 1
    res.int_only = res.intercept = True
    res.coef_na = np.array([False])
    res.yi, res.vi, res.yi_f, res.vi_f = yi, vi, tab["yi_f"], tab["vi_f"]
    res.X_f = np.ones((tab["k_f"], 1))
    res.ni, res.ni_f = tab["ni"], tab["ni_f"]
    res.ids, res.not_na, res.not_na_yivi = tab["ids"], tab["not_na"], tab["not_na_yivi"]
    res.subset, res.slab, res.slab_null = tab["subset"], tab["slab"], tab["slab_null"]
    res.measure, res.method, res.weighted, res.test = measure, "FE", True, "z"
    res.ddf = res.dfs = np.nan
    res.btt, res.m, res.level = [1], 1, level
    res.fit_stats = fit_stats
    res.outdat, res.outdat_f = tab["outdat"], tab["outdat_f"]
    res.formula_yi = res.formula_mods = None  # R: always NULL for rma.mh / rma.peto
    res.X = np.ones((tab["k"], 1))
    res.X_names = ["intrcpt"]
    res.digits = None
    res.int_incl = True
    return res


def _het(yi, vi, beta, k_yi):
    wi = 1 / vi
    with np.errstate(all="ignore"):
        if k_yi > 1:
            QE = _rmax0(_rsum(wi * (yi - beta) ** 2))
            QEp = stats.chi2.sf(QE, k_yi - 1)
            I2 = _rmax0(100 * (QE - (k_yi - 1)) / np.float64(QE))   # np.float64: QE = 0 gives -Inf (R: pmax(0, -Inf) = 0), not ZeroDivisionError
            H2 = QE / (k_yi - 1)
        else:
            QE, QEp, I2, H2 = 0.0, 1.0, 0.0, 1.0
    return QE, QEp, I2, H2


def rma_mh(ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None, t1i=None, t2i=None,
           measure="OR", data=None, slab=None, subset=None, add=0.5, to="only0", drop00=True, correct=True,
           level=95, verbose=False, digits=None, na_action=None, **ddd):
    """R: rma.mh() (OR, RR, RD, IRR, IRD).

    ``subset`` follows R: 1-based study numbers (``subset=[1, 2, 3]``), negative numbers drop studies
    (``subset=[-1]``), or a boolean mask of length k.

    ``options(na.action)`` is :func:`set_na_action` ("na.omit", "na.exclude", "na.pass": studies with
    missing values are left out of the fit; "na.fail": they are an error); as in R, an ``na_action`` argument is
    disregarded with a warning.  residuals(), rstandard(), leave1out(), cumul() and the other
    diagnostics read the option again at the time of their own call, as in R."""
    if measure not in ("OR", "RR", "RD", "IRR", "IRD"):
        raise ValueError("Mantel-Haenszel method can only be used with measures OR, RR, RD, IRR, and IRD.")
    add, to, drop00 = _args(add, to, drop00, "rma.mh")
    na_action = na_action_arg(na_action)   # R: an na.action argument is disregarded (warning); options("na.action") rules
    if na_action not in ("na.omit", "na.exclude", "na.fail", "na.pass"):
        raise ValueError("Unknown 'na.action' specified under options().")
    unused = [k_ for k_ in ddd if k_ not in ("outlist", "onlyo1", "addyi", "addvi", "time")]
    if unused:
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(unused) > 1 else " ", ", ".join("'%s'" % u for u in unused)), MetaforWarning)
    extra = {k_: ddd[k_] for k_ in ("onlyo1", "addyi", "addvi") if k_ in ddd}
    check_flag(verbose, *IF_FLAG, **IF_OR_K)      # R: if (verbose > 2) / if (verbose)
    if verbose:
        sys.stdout.write("\n")
    _vm(verbose, "Extracting the data and computing yi/vi values ...")
    drop00 = _drop00_flags(drop00)
    nan = _NA
    CO = COp = MH = MHp = BD = BDp = TA = TAp = nan
    k_pos = None
    if measure in ("OR", "RR", "RD"):
        tab = _tables(ai, bi, ci, di, n1i, n2i, data, slab, subset, measure, add, to, drop00, extra, "rma.mh", verbose, na_action)
    else:
        tab = _rates(x1i, x2i, t1i, t2i, data, slab, subset, measure, add, to, drop00, extra, verbose, na_action)
    yi, vi, k_yi = tab["yi"], tab["vi"], tab["k_yi"]
    level = _level(level)
    crit = stats.norm.isf(level / 2)
    _vm(verbose, "Model fitting ...")
    with np.errstate(all="ignore"):
        if measure in ("OR", "RR", "RD"):
            ai, bi, ci, di = tab["ai"], tab["bi"], tab["ci"], tab["di"]
            n1i, n2i = ai + bi, ci + di
            Ni = ai + bi + ci + di
        if measure == "OR":
            Pi = ai / Ni + di / Ni
            Qi = bi / Ni + ci / Ni
            Ri = (ai / Ni) * di
            Si = (bi / Ni) * ci
            R, S = _rsum(Ri), _rsum(Si)
            if R == 0 or S == 0:
                beta_exp = beta = se = nan
            else:
                beta_exp = R / S
                beta = float(np.log(beta_exp))
                se = float(np.sqrt(1 / 2 * (_rsum(Pi * Ri) / R ** 2 + _rsum(Pi * Si + Qi * Ri) / (R * S) + _rsum(Qi * Si) / S ** 2)))
            xt, yt = ai + ci, bi + di
            if _rsum(xt) == 0 or _rsum(yt) == 0:
                CO = COp = MH = MHp = nan
            else:
                corr = 0.5 if correct else 0
                CO = (abs(_rsum(ai - (n1i / Ni) * xt)) - corr) ** 2 / _rsum((n1i / Ni) * (n2i / Ni) * (xt * (yt / Ni)))
                COp = stats.chi2.sf(CO, 1)
                MH = (abs(_rsum(ai - (n1i / Ni) * xt)) - corr) ** 2 / _rsum((n1i / Ni) * (n2i / Ni) * (xt * (yt / (Ni - 1))))
                MHp = stats.chi2.sf(MH, 1)
            if math.isnan(beta):
                BD = TA = BDp = TAp = nan
                k_pos = 0
            else:
                if beta_exp == 1:
                    N11 = (n1i / Ni) * xt
                else:
                    A = beta_exp * (n1i + xt) + (n2i - xt)
                    B = np.sqrt(A ** 2 - 4 * n1i * xt * beta_exp * (beta_exp - 1))
                    N11 = (A - B) / (2 * (beta_exp - 1))
                pos = (N11 > 0) & (xt > 0) & (yt > 0)
                k_pos = int(pos.sum())
                N11 = N11[pos]
                N12 = n1i[pos] - N11
                N21 = xt[pos] - N11
                N22 = N11 - n1i[pos] - xt[pos] + Ni[pos]
                BD = _rmax0(_rsum((ai[pos] - N11) ** 2 / (1 / N11 + 1 / N12 + 1 / N21 + 1 / N22) ** (-1)))
                TA = _rmax0(BD - _rsum(ai[pos] - N11) ** 2 / _rsum((1 / N11 + 1 / N12 + 1 / N21 + 1 / N22) ** (-1)))
                if k_pos > 1:
                    BDp = stats.chi2.sf(BD, k_pos - 1)
                    TAp = stats.chi2.sf(TA, k_pos - 1)
        elif measure == "RR":
            R = _rsum(ai * (n2i / Ni))
            S = _rsum(ci * (n1i / Ni))
            if _rsum(ai) == 0 or _rsum(ci) == 0:
                beta = se = nan
            else:
                beta = float(np.log(R / S))
                se = float(np.sqrt(_rsum(((n1i / Ni) * (n2i / Ni) * (ai + ci) - (ai / Ni) * ci)) / (R * S)))
        elif measure == "RD":
            beta = _rsum(ai * (n2i / Ni) - ci * (n1i / Ni)) / _rsum(n1i * (n2i / Ni))
            se = np.sqrt((beta * _rsum(ci * (n1i / Ni) ** 2 - ai * (n2i / Ni) ** 2 + (n1i / Ni) * (n2i / Ni) * (n2i - n1i) / 2)
                          + _rsum(ai * (n2i - ci) / Ni + ci * (n1i - ai) / Ni) / 2) / _rsum(n1i * (n2i / Ni)) ** 2)
            beta, se = float(beta), float(se)
        else:
            x1i, x2i, t1i, t2i = tab["x1i"], tab["x2i"], tab["t1i"], tab["t2i"]
            Ti = t1i + t2i
            if measure == "IRR":
                R = _rsum(x1i * (t2i / Ti))
                S = _rsum(x2i * (t1i / Ti))
                if _rsum(x1i) == 0 or _rsum(x2i) == 0:
                    beta = se = nan
                else:
                    beta = float(np.log(R / S))
                    se = float(np.sqrt(_rsum((t1i / Ti) * (t2i / Ti) * (x1i + x2i)) / (R * S)))
                xt = x1i + x2i
                if _rsum(xt) == 0:
                    MH = MHp = nan
                else:
                    MH = (abs(_rsum(x1i - xt * (t1i / Ti))) - (0.5 if correct else 0)) ** 2 / _rsum(xt * (t1i / Ti) * (t2i / Ti))
                    MHp = stats.chi2.sf(MH, 1)
            else:
                beta = float(_rsum((x1i * t2i - x2i * t1i) / Ti) / _rsum((t1i / Ti) * t2i))
                se = float(np.sqrt(_rsum(((t1i / Ti) * t2i) ** 2 * (x1i / t1i ** 2 + x2i / t2i ** 2))) / _rsum((t1i / Ti) * t2i))
    _vm(verbose, "Heterogeneity testing ...")
    QE, QEp, I2, H2 = _het(yi, vi, beta, k_yi)
    _vm(verbose, "Computing fit statistics and log-likelihood ...")
    fstats = _fit_stats(yi, vi, QE)
    _vm(verbose, "Preparing the output ...")
    res = RmaMh()
    _finish(res, beta, se, level, QE, QEp, I2, H2, yi, vi, k_yi, fstats, tab, measure)
    res.CO, res.COp, res.MH, res.MHp, res.BD, res.BDp, res.TA, res.TAp = CO, COp, MH, MHp, BD, BDp, TA, TAp
    res.k_pos = k_pos
    # R: rma.mh() lists all eight cell types in outdat, NA for the ones this measure does not use (rma.peto() does not)
    res.outdat = {nm: res.outdat.get(nm, np.nan) for nm in ("ai", "bi", "ci", "di", "x1i", "x2i", "t1i", "t2i")}
    res.add, res.to, res.drop00, res.correct = add, to, drop00, correct
    res.na_action = na_action
    res.digits = _set_digits(digits)   # R: .set.digits(): the full named vector, kept with the fit
    res.data = data
    if verbose:
        sys.stdout.write("\n")
    return res


def rma_peto(ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, data=None, slab=None, subset=None, add=0.5,
             to="only0", drop00=True, level=95, verbose=False, digits=None, na_action=None, **ddd):
    """R: rma.peto().

    ``subset`` follows R: 1-based study numbers (``subset=[1, 2, 3]``), negative numbers drop studies
    (``subset=[-1]``), or a boolean mask of length k.

    ``options(na.action)`` is :func:`set_na_action`, as in :func:`rma_mh` (an ``na_action`` argument is disregarded with a
    warning, as in R); the value in force is kept and is the
    default ``na_action`` of the diagnostics."""
    add, to, drop00 = _args(add, to, drop00, "rma.peto")
    na_action = na_action_arg(na_action)   # R: an na.action argument is disregarded (warning); options("na.action") rules
    if na_action not in ("na.omit", "na.exclude", "na.fail", "na.pass"):
        raise ValueError("Unknown 'na.action' specified under options().")
    unused = [k_ for k_ in ddd if k_ not in ("outlist", "time")]
    if unused:
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(unused) > 1 else " ", ", ".join("'%s'" % u for u in unused)), MetaforWarning)
    check_flag(verbose, *IF_FLAG, **IF_OR_K)      # R: if (verbose > 2) / if (verbose)
    if verbose:
        sys.stdout.write("\n")
    _vm(verbose, "Extracting the data and computing yi/vi values ...")
    drop00 = _drop00_flags(drop00)
    tab = _tables(ai, bi, ci, di, n1i, n2i, data, slab, subset, "PETO", add, to, drop00, {}, "rma.peto", verbose, na_action)
    ai, bi, ci, di, yi, vi, k_yi = tab["ai"], tab["bi"], tab["ci"], tab["di"], tab["yi"], tab["vi"], tab["k_yi"]
    n1i, n2i = ai + bi, ci + di
    Ni = ai + bi + ci + di
    level = _level(level)
    _vm(verbose, "Model fitting ...")
    with np.errstate(all="ignore"):
        xt, yt = ai + ci, bi + di
        Ei = xt * n1i / Ni
        Vi = xt * yt * (n1i / Ni) * (n2i / Ni) / (Ni - 1)
        sumVi = _rsum(Vi)
        if sumVi == 0:
            raise ValueError("One of the two outcomes never occurred in any of the tables. Peto's method cannot be used.")
        beta = float(_rsum(ai - Ei) / sumVi)
        se = float(np.sqrt(1 / sumVi))
        k_pos = int(_rsum(Vi > 0))
        Vi = np.where(Vi == 0, np.nan, Vi)
        _vm(verbose, "Heterogeneity testing ...")
        QE = _rmax0(_rsum_na((ai - Ei) ** 2 / Vi) - _rsum(ai - Ei) ** 2 / _rsum_na(Vi))
        if k_pos > 1:
            QEp = stats.chi2.sf(QE, k_yi - 1)
            I2 = _rmax0(100 * (QE - (k_yi - 1)) / np.float64(QE))   # np.float64: QE = 0 gives -Inf (R: pmax(0, -Inf) = 0), not ZeroDivisionError
            H2 = QE / (k_yi - 1)
        else:
            QEp, I2, H2 = 1.0, 0.0, 1.0
        _vm(verbose, "Computing fit statistics and log-likelihood ...")
        wi = 1 / vi
        RSS = _rsum(wi * (yi - beta) ** 2)
    fstats = _fit_stats(yi, vi, RSS, guard=False)
    _vm(verbose, "Preparing the output ...")
    res = RmaPeto()
    _finish(res, beta, se, level, QE, QEp, I2, H2, yi, vi, k_yi, fstats, tab, "PETO")
    res.k_pos = k_pos
    res.add, res.to, res.drop00 = add, to, drop00
    res.na_action = na_action
    res.digits = _set_digits(digits)   # R: .set.digits(): the full named vector, kept with the fit
    res.data = data
    if verbose:
        sys.stdout.write("\n")
    return res
