# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of the matreg methods from the R package 'metafor' 5.3-4 (print.matreg.r, methods.matreg.r):
# print.matreg, summary.matreg, print.summary.matreg, confint.matreg, print.confint.matreg, predict.matreg
# (printed through print.list.rma).  Original R code Copyright (C) Wolfgang Viechtbauer.
# Distributed under the same licence (GPL-2.0-or-later).
"""Methods for :class:`Matreg` objects (R: print/summary/confint/predict for class 'matreg').

``format_*`` functions return exactly what R's ``print()`` writes to the console (no colour styling,
``getmfopt(space=TRUE)``, width 80); ``print_*`` write that text.  ``level`` stored in a fit is R's tail
probability (alpha); a user-supplied ``level`` follows R's ``.level()`` (95, 0.95 and 0.05 all mean alpha 0.05).
"""
import math
import sys
import warnings
from ._warn import MetaforWarning

import numpy as np
from ._rhelp import qt_exact as _qt_exact
from scipy import stats

from ._print import _LEGEND, df_lines, fmtp, fmtp1, fmtt, fmtx, fmtx1, get_digits, rformat_num, rnum, symnum, table_text
from .matreg_fit import Matreg
from ._rhelp import make_names
from .uni_methods import ListRma


def _level(level):
    """R: .level() (scalar)."""
    if level is None:
        return None
    if level > 100 or level < 0:
        raise ValueError("Argument 'level' must be between 0 and 100.")
    if level == 0:
        return 1.0
    if level >= 1:
        return (100 - level) / 100
    return 1 - level if level > 0.5 else level


def _need(x, cls, name, arg="x"):
    if not isinstance(x, cls):          # R: .chkclass() names the argument of the method ('object' or 'x')
        raise TypeError("Argument '%s' must be an object of class \"%s\"." % (arg, name))


class SummaryMatreg(Matreg):
    """R: class c('summary.matreg', 'matreg')."""


class _Res(dict):
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError as e:
            raise AttributeError(k) from e


class ConfintMatreg(_Res):
    """R: class 'confint.matreg': tab (k x 3: estimate, ci.lb, ci.ub), rownames, digits."""

    def __str__(self):
        return format_confint_matreg(self)[:-1]


class PredictMatreg(ListRma):
    """R: class c('predict.matreg', 'list.rma'): pred, se, ci_lb, ci_ub, [X, X_colnames], slab, digits, transf, [ddf].

    Elements are read as ``x.ci_lb``, ``x["ci.lb"]`` or ``x["ci_lb"]``; ``x[[0, 2]]`` selects rows."""

    def __setitem__(self, key, value):
        self.__dict__[key] = value

    def __delitem__(self, key):
        del self.__dict__[key if key in self.__dict__ else key.replace(".", "_")]

    def update(self, *args, **kw):
        self.__dict__.update(*args, **kw)

    def copy(self):
        return type(self)(**self.__dict__)

    def __array__(self, dtype=None, copy=None):
        # without this, pandas.DataFrame(x) would silently make a column of the element names
        raise TypeError("Use pandas.DataFrame(metafor.as_data_frame_list_rma(x).to_dict()) to get the table.")

    def __iter__(self):
        return iter(self.keys())

    def get(self, key, default=None):
        return self[key] if key in self else default

    def __len__(self):
        return len(self.__dict__)

    def values(self):
        return [self[k] for k in self.keys()]

    def items(self):
        return [(k, self[k]) for k in self.keys()]

    def format(self, digits=None):
        return format_predict_matreg(self, digits)

    def __str__(self):
        return format_predict_matreg(self)[:-1]

    __repr__ = __str__


# ---------------------------------------------------------------------------- summary / print

def summary_matreg(object, digits=None):
    """R: summary.matreg() -- the fit with the full digits vector stored, classed for print.summary.matreg."""
    _need(object, Matreg, "matreg", "object")
    res = SummaryMatreg(object)
    res["digits"] = get_digits(object.get("digits"), digits)
    return res


def format_matreg(x, digits=None, signif_stars=True, signif_legend=None):
    """R: print.matreg()."""
    _need(x, Matreg, "matreg")
    if signif_legend is None:
        signif_legend = signif_stars
    dg = get_digits(x.get("digits"), digits)
    tab = x["tab"]
    beta = np.asarray(tab["beta"], dtype=float)
    if x["test"] == "t":
        df = np.round(np.asarray(tab["df"], dtype=float), 2)
        df[np.isnan(beta)] = np.nan
        names = ["estimate", "se", "tval", "df", "pval", "ci.lb", "ci.ub"]
        cols = [fmtx(beta, dg["est"]), fmtx(tab["se"], dg["se"]), fmtx(tab["tval"], dg["test"]), rformat_num(df),
                fmtp(tab["pval"], dg["pval"]), fmtx(tab["ci.lb"], dg["ci"]), fmtx(tab["ci.ub"], dg["ci"])]
    else:
        names = ["estimate", "se", "zval", "pval", "ci.lb", "ci.ub"]
        cols = [fmtx(beta, dg["est"]), fmtx(tab["se"], dg["se"]), fmtx(tab["zval"], dg["test"]),
                fmtp(tab["pval"], dg["pval"]), fmtx(tab["ci.lb"], dg["ci"]), fmtx(tab["ci.ub"], dg["ci"])]
    if signif_stars:
        names.append("")
        cols.append(symnum(tab["pval"]))
    out = ["\n", table_text(df_lines(list(x["rownames"]), names, cols, gap=2))]
    if signif_legend:
        out.append("\n---\nSignif. codes:  " + _LEGEND + "\n")
    out.append("\n")
    return "".join(out)


def format_summary_matreg(x, digits=None, signif_stars=True, signif_legend=None):
    """R: print.summary.matreg()."""
    _need(x, SummaryMatreg, "summary.matreg")
    dg = get_digits(x.get("digits"), digits)
    out = [format_matreg(Matreg(x), digits=dg, signif_stars=signif_stars, signif_legend=signif_legend)]
    if x["test"] == "t":
        fdf = list(x["Fdf"])
        sigma = math.sqrt(x["sigma2.reml"]) if x["sigma2.reml"] >= 0 else float("nan")     # R: sqrt(<0) is NaN
        out.append("Residual standard error: " + fmtx1(sigma, dg["se"]))
        out.append(" on %s degrees of freedom\n" % rnum(fdf[1]))
        out.append("Multiple R-squared: " + fmtx1(x["R2"], dg["het"]))
        out.append(",  Adjusted R-squared: " + fmtx1(x["R2adj"], dg["het"]) + "\n")
        out.append("F-statistic: " + fmtx1(x["F"]["value"] if isinstance(x["F"], dict) else x["F"], dg["test"]))
        out.append(" on %s and %s DF,  p-value: " % (rnum(fdf[0]), rnum(fdf[1])))
        out.append(fmtp1(x["Fp"], dg["pval"], equal=False, sep=False))
    else:
        out.append("R^2: " + fmtx1(x["R2"], dg["het"]) + ", ")
        out.append(fmtt(x["QM"], "QM", x["QMp"], dg, df=x["QMdf"][0]))
    out.append("\n\n")
    return "".join(out)


def print_matreg(x, digits=None, signif_stars=True, signif_legend=None, file=None):
    if isinstance(x, SummaryMatreg):
        txt = format_summary_matreg(x, digits, signif_stars, signif_legend)
    else:
        txt = format_matreg(x, digits, signif_stars, signif_legend)
    (file or sys.stdout).write(txt)


# ---------------------------------------------------------------------------- confint

def confint_matreg(object, parm=None, level=None, digits=None):
    """R: confint.matreg()."""
    _need(object, Matreg, "matreg", "object")
    if parm is not None:
        warnings.warn("Argument 'parm' (currently) ignored.", MetaforWarning)
    x = object
    if level is None:
        level = x["level"]
    dg = get_digits(x.get("digits"), digits)
    level = _level(level)
    if x["test"] == "t":
        crit = _qt_exact(level / 2, x["df.residual"], lower_tail=False)
    else:
        crit = stats.norm.isf(level / 2)
    beta = np.asarray(x["tab"]["beta"], dtype=float)
    se = np.asarray(x["tab"]["se"], dtype=float)
    tab = np.column_stack([beta, beta - crit * se, beta + crit * se])
    return ConfintMatreg(tab=tab, colnames=["estimate", "ci.lb", "ci.ub"], rownames=list(x["rownames"]), digits=dg)


def format_confint_matreg(x, digits=None):
    """R: print.confint.matreg()."""
    _need(x, ConfintMatreg, "confint.matreg")
    dg = get_digits(x.get("digits"), digits)
    t = np.asarray(x["tab"], dtype=float)
    cols = [fmtx(t[:, 0], dg["est"]), fmtx(t[:, 1], dg["ci"]), fmtx(t[:, 2], dg["ci"])]
    return "\n" + table_text(df_lines(list(x["rownames"]), list(x["colnames"]), cols, gap=1)) + "\n"


def print_confint_matreg(x, digits=None, file=None):
    (file or sys.stdout).write(format_confint_matreg(x, digits))


# ---------------------------------------------------------------------------- predict

def _adist_ins(a, b):
    """R: adist(a, b, costs=c(ins=1, sub=Inf, del=Inf)) -- insertions only: len(b)-len(a) if a is a subsequence of b."""
    it = iter(b)
    return len(b) - len(a) if all(ch in it for ch in a) else math.inf


def _psort(lb, ub):
    lb, ub = lb.copy(), ub.copy()
    flip = ~np.isnan(lb) & ~np.isnan(ub) & (lb > ub)
    lb[flip], ub[flip] = ub[flip].copy(), lb[flip].copy()
    return lb, ub


def predict_matreg(object, newmods=None, intercept=None, addx=False, level=None, adjust=False, digits=None,
                   transf=None, targs=None, vcov=False, names=None, colnames=None, rownames=None, na_action="na.omit"):
    """R: predict.matreg().

    ``newmods`` is a scalar or 1-D sequence (R: a vector; element names via ``names``) or a 2-D array
    (R: a matrix; dimnames via ``colnames`` / ``rownames``).  ``na_action`` plays R's ``getOption('na.action')``.
    Returns a :class:`PredictMatreg`, or ``{'pred': PredictMatreg, 'vcov': ndarray, 'vcov_names': [...]}`` when
    ``vcov=True`` and no ``transf`` is given."""
    _need(object, Matreg, "matreg", "object")
    if na_action not in ("na.omit", "na.exclude", "na.fail", "na.pass"):
        raise ValueError("Unknown 'na.action' specified under options().")
    x = object
    if newmods is None:
        raise ValueError("Argument 'newmods' must be specified.")
    int_spec = intercept is not None
    if not int_spec:
        intercept = x["intercept"]
    if level is None:
        level = x["level"]
    dg = get_digits(x.get("digits"), digits)
    level = _level(level)
    if not isinstance(adjust, (bool, np.bool_)):
        raise ValueError("Argument 'adjust' must be a logical.")
    rnames = None
    p = len(x["rownames"])
    if names is None and colnames is None:   # names carried by a pandas Series / DataFrame or an RArray
        from .uni_methods import _str_names
        if hasattr(newmods, "columns") and hasattr(newmods, "to_numpy"):
            colnames = _str_names(newmods.columns)
        elif hasattr(newmods, "index") and hasattr(newmods, "to_numpy"):
            names = _str_names(newmods.index)
        elif getattr(newmods, "dimnames", None) is not None:
            dn = newmods.dimnames
            if np.ndim(newmods) == 1:
                names = _str_names(dn[0])
            elif len(dn) >= 2:
                colnames = _str_names(dn[1])
    arr = np.asarray(newmods)
    if arr.ndim > 2:
        raise ValueError("Argument 'newmods' should be a vector or matrix.")
    is_vec = arr.ndim < 2
    if arr.dtype.kind not in "biuf":
        raise ValueError("Argument 'newmods' should only contain numeric variables.")
    arr = arr.astype(float)
    ncol = 1 if is_vec else arr.shape[1]
    singlemod = ncol == 1 and ((not x["intercept"] and p == 1) or (x["intercept"] and p == 2))
    xcn = None
    if singlemod:
        X_new = arr.reshape(-1, 1)
        k_new = X_new.shape[0]
        rnames = names if is_vec else rownames
    else:
        if is_vec or arr.shape[0] == 1:
            k_new = 1
            X_new = arr.reshape(1, -1)
            xcn = names if is_vec else colnames
            if not is_vec:
                rnames = rownames
        else:
            k_new = arr.shape[0]
            X_new = arr
            xcn = colnames
            rnames = rownames
        if xcn is not None and all(c != "" for c in xcn):
            mod = list(x["rownames"])
            if x["intercept"]:
                mod = mod[1:]
            pos = []
            for cn in xcn:
                d = [_adist_ins(cn, m) for m in mod]
                if all(math.isinf(v) for v in d):
                    raise ValueError("Could not find variable '%s' in the model." % cn)
                hits = [i for i, v in enumerate(d) if v == min(d)]
                if len(hits) > 1:
                    raise ValueError("Could not match up variable '%s' uniquely to a variable in the model." % cn)
                pos.append(hits[0])
            if len(set(pos)) != len(pos):
                seen, dups = set(), []
                for cn, q in zip(xcn, pos):
                    if q in seen and cn not in dups:
                        dups.append(cn)
                    seen.add(q)
                raise ValueError("Found multiple matches for the same variable name (%s)." % ", ".join(dups))
            if len(pos) != len(mod):
                no_match = [m for i, m in enumerate(mod) if i not in pos]
                if len(no_match) > 3:
                    raise ValueError("Argument 'newmods' does not specify values for these variables: %s, ..." % ", ".join(no_match[:3]))
                if len(no_match) > 1:
                    raise ValueError("Argument 'newmods' does not specify values for these variables: %s" % ", ".join(no_match))
                raise ValueError("Argument 'newmods' does not specify values for this variable: %s" % no_match[0])
            X_new = X_new[:, np.argsort(pos, kind="stable")]
    if not singlemod and X_new.shape[1] == p:
        if int_spec:
            warnings.warn("Arguments 'intercept' ignored when 'newmods' includes 'p' columns.", MetaforWarning)
    elif x["intercept"]:
        X_new = np.column_stack([np.full(X_new.shape[0], 1.0 if intercept else 0.0), X_new])
    if X_new.shape[1] != p:
        raise ValueError("Dimensions of 'newmods' (%d) do not the match dimensions of the model (%d)." % (X_new.shape[1], p))
    b0 = np.asarray(x["tab"]["beta"], dtype=float)
    vb0 = np.asarray(x["vb"], dtype=float)
    pred = np.full(k_new, np.nan)
    vpred = np.full(k_new, np.nan)
    for i in range(k_new):
        xi = X_new[i, :]
        z = xi == 0
        beta = b0.copy()
        beta[z] = 0.0
        pred[i] = xi @ beta
        vb = vb0.copy()
        vb[z, :] = 0.0
        vb[:, z] = 0.0
        vpred[i] = xi @ vb @ xi
    tail = level / (2 * k_new if adjust else 2)
    crit = _qt_exact(tail, x["df.residual"], lower_tail=False) if x["test"] == "t" else stats.norm.isf(tail)
    vpred[vpred < 0] = np.nan
    se = np.sqrt(vpred)
    ci_lb = pred - crit * se
    ci_ub = pred + crit * se
    if vcov:
        M = X_new @ vb0 @ X_new.T
        vcovpred = (M + M.T) / 2
        np.fill_diagonal(vcovpred, se ** 2)
    do_transf = callable(transf)
    if do_transf:
        f = (lambda v: transf(v)) if targs is None else (lambda v: transf(v, targs))
        pred = np.array([f(v) for v in pred], dtype=float)
        se = np.full(k_new, np.nan)
        ci_lb = np.array([f(v) for v in ci_lb], dtype=float)
        ci_ub = np.array([f(v) for v in ci_ub], dtype=float)
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    slab = [str(i + 1) for i in range(k_new)] if rnames is None else [str(s) for s in rnames]
    vnames = list(slab)
    if k_new == 1 and rnames is None:
        slab = [""]
    not_na = ~np.isnan(pred) if na_action == "na.omit" else np.ones(k_new, dtype=bool)
    # R: na.fail checks any(!x$not.na); matreg objects have no 'not.na', so it never fails.
    out = PredictMatreg(pred=pred[not_na], se=se[not_na], ci_lb=ci_lb[not_na], ci_ub=ci_ub[not_na])
    if addx:
        out["X"] = X_new[not_na, :].reshape(-1, p)
        out["X_colnames"] = list(x["rownames"])
    out["slab"] = [s for s, keep in zip(slab, not_na) if keep]
    out["digits"] = dg
    out["transf"] = do_transf
    if x["test"] != "z":
        out["ddf"] = x["df.residual"]
    if vcov and not do_transf:
        keep = np.flatnonzero(not_na)
        return _Res(pred=out, vcov=vcovpred[np.ix_(keep, keep)], vcov_names=[vnames[i] for i in keep])
    return out


def format_predict_matreg(x, digits=None):
    """R: print.list.rma() for a 'predict.matreg' object."""
    _need(x, PredictMatreg, "list.rma")
    dg = get_digits(x.get("digits"), digits)
    names = ["pred", "se", "ci.lb", "ci.ub"]
    cols = [np.asarray(x[k], dtype=float) for k in ("pred", "se", "ci_lb", "ci_ub")]
    n_before_slab = 4
    if "X" in x:
        Xm = np.asarray(x["X"], dtype=float)
        names += make_names([("X." if Xm.shape[1] > 1 else "") + c for c in x["X_colnames"]])
        cols += [Xm[:, j] for j in range(Xm.shape[1])]
        n_before_slab = 5
    if len(x["slab"]) == 0:
        raise ValueError("All values are NA.")
    transf_true = 1 if x.get("transf", False) else 0
    if transf_true:
        del names[1], cols[1]
    nfmt = n_before_slab - transf_true      # R: seq_len(min.pos - 1) with min.pos = slab.pos - transf.true
    key = {"pred": "est", "se": "se", "ci.lb": "ci", "ci.ub": "ci"}
    strs = []
    for j, (nm, v) in enumerate(zip(names, cols)):
        strs.append(fmtx(v, dg[key.get(nm, "est")]) if j < nfmt else rformat_num(v))
    return "\n" + table_text(df_lines(list(x["slab"]), names, strs, gap=1)) + "\n"


def print_predict_matreg(x, digits=None, file=None):
    (file or sys.stdout).write(format_predict_matreg(x, digits))
