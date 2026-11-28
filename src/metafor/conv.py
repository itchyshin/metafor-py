# SPDX-License-Identifier: GPL-2.0-or-later
#
# Port of conv.2x2.r, misc.func.hidden.conv.2x2.r, conv.delta.r, conv.wald.r and conv.fivenum.r
# from the R package 'metafor' (5.3-4, commit 0031b3e).  Original R code Copyright (C) Wolfgang
# Viechtbauer; numDeriv::grad (Richardson) follows the numDeriv package (Paul Gilbert, Ravi Varadhan).
# This Python port is distributed under the same licence (GPL-2.0-or-later).
"""conv_2x2, conv_delta, conv_wald and conv_fivenum."""

import inspect
import math
import re
import warnings

import numpy as np

from ._rhelp import (NamedVector, NotImplementedInPort, R_NA, RDataFrame, RFactor, as_frame, check_var_names,
                     chkdots, chksubset, col_attrs_of, dnorm, equal_length, expand1, getx, is_na_arr,
                     is_r_na, match_arg, match_arg_replace, maxlength, optim_bfgs_blas, pnorm, qnorm, r_integrate,
                     r_round, replmiss_vec, rseq, DBL_EPSILON)

_DIGITS_NAMES = ["est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het"]


# ---------------------------------------------------------------------------
# shared helpers
# ---------------------------------------------------------------------------

def _num(a, k=None):
    """float array copy (None stays None)."""
    if a is None:
        return None
    return np.array(np.atleast_1d(np.asarray(a, dtype=float)), copy=True)


def _na_vec(k):
    return np.full(k, R_NA)


def _nan_not_na(a):
    a = np.asarray(a, dtype=float)
    return np.array([bool(v != v and not is_r_na(v)) for v in a.ravel()], dtype=bool).reshape(a.shape)


def _prep_data(data):
    """R: ``has.data`` and the data-frame coercion."""
    has_data = data is not None
    if has_data and not isinstance(data, RDataFrame):
        data = as_frame(data)
    return has_data, data


def _set_col(fr, name, value):
    """R: ``x[[name]] <- value`` for a data frame (recycling rule and error)."""
    if isinstance(value, (list, np.ndarray)) or isinstance(value, RFactor):
        n = len(value)
    else:
        n = 1
    nr = fr.nrow if fr.ncol else n
    if n > nr or (n < nr and (n == 0 or nr % n != 0)):
        raise ValueError("replacement has %d row%s, data has %d" % (n, "" if n == 1 else "s", nr))
    if n < nr:
        value = np.tile(np.asarray(value), nr // n)
    if name not in fr:
        fr.col_attrs.pop(name, None)
    fr[name] = value


def _assign_mask_null(old, mask, vals):
    """R: ``x[[nm]][mask] <- vals`` when ``x[[nm]]`` may be NULL (``old is None``)."""
    if old is None:
        idx = np.where(mask)[0]
        n = (idx.max() + 1) if len(idx) else 0
        out = np.full(n, R_NA)
        out[idx] = vals
        return out
    out = np.array(old, dtype=float, copy=True)
    out[mask] = vals
    return out


def _yivi_names(x, var_names, mstop=True):
    if var_names is None:
        if "escalc" in x.cls:
            ya = x.attrs.get("yi.names")
            if ya is not None and len(ya):
                yi_name = ya[0]
            else:
                if "yi" not in x.names:
                    raise ValueError("Cannot determine the name of the 'yi' variable.")
                yi_name = "yi"
            va = x.attrs.get("vi.names")
            if va is not None and len(va):
                vi_name = va[0]
            else:
                if "vi" not in x.names:
                    raise ValueError("Cannot determine the name of the 'vi' variable.")
                vi_name = "vi"
        else:
            yi_name, vi_name = "yi", "vi"
    else:
        vn = check_var_names(var_names, 2)
        yi_name, vi_name = vn
    return yi_name, vi_name


def _apply_replace(x, name, new, replace):
    """The ifna / all / complete update of column ``name`` of frame ``x`` (conv.delta / conv.wald)."""
    old = x[name] if name in x else None
    if replace == "ifna":
        res = replmiss_vec(None if old is None else np.asarray(old, dtype=float), new)
        _set_col(x, name, res) if old is None else _inplace(x, name, res)
    elif replace == "all":
        mask = ~np.isnan(new)
        res = _assign_mask_null(old, mask, new[mask])
        _set_col(x, name, res) if old is None else _inplace(x, name, res)
    else:
        _set_col(x, name, np.array(new, dtype=float)) if old is None else _inplace(x, name, np.array(new, float), drop=True)


def _inplace(x, name, value, drop=False):
    """Replace a column keeping (or, for ``x[[nm]] <- value``, dropping) its attributes."""
    if len(value) != x.nrow:
        _set_col(x, name, value)
        return
    if drop:
        x.col_attrs.pop(name, None)
    x[name] = value


def _gen_finalize(x, yi_name, vi_name, measure):
    """The final ``escalc(measure, data=x, yi=x[[yi.name]], vi=x[[vi.name]], var.names=...)`` call."""
    yi = np.array(x[yi_name], dtype=float, copy=True)
    vi = np.array(x[vi_name], dtype=float, copy=True)
    is_inf = np.isinf(yi) | np.isinf(vi)
    if np.any(is_inf):
        warnings.warn("Some 'yi' and/or 'vi' values equal to +-Inf. Recoded to NAs.", stacklevel=3)
        yi[is_inf] = R_NA
        vi[is_inf] = R_NA
    is_nan = _nan_not_na(yi) | _nan_not_na(vi)
    if np.any(is_nan):
        yi[is_nan] = R_NA
        vi[is_nan] = R_NA
    with np.errstate(invalid="ignore"):
        neg = vi < 0
    vi[neg] = R_NA
    x[yi_name] = yi
    x[vi_name] = vi
    ca = x.col_attrs.setdefault(yi_name, {})
    ca["measure"] = measure
    old_attrs = x.attrs
    new = {}
    new["digits"] = NamedVector(np.full(9, 4.0), _DIGITS_NAMES)
    yn = [yi_name] + [v for v in (old_attrs.get("yi.names") or []) if v != yi_name]
    vn = [vi_name] + [v for v in (old_attrs.get("vi.names") or []) if v != vi_name]
    for key in ("sei.names", "zi.names", "pval.names", "ci.lb.names", "ci.ub.names"):
        if old_attrs.get(key) is not None:
            new[key] = old_attrs[key]
    new["yi.names"] = [v for v in yn if v in x.names]
    new["vi.names"] = [v for v in vn if v in x.names]
    x.attrs = new
    x.cls = ["escalc", "data.frame"]
    return x


def _keep_two(x, yi_name, vi_name):
    out = RDataFrame({yi_name: x[yi_name], vi_name: x[vi_name]}, row_names=x.row_names, attrs=x.attrs,
                     col_attrs={k: v for k, v in x.col_attrs.items() if k in (yi_name, vi_name)}, cls=x.cls)
    for key in ("yi.names", "vi.names"):
        if key in out.attrs:
            out.attrs[key] = [v for v in out.attrs[key] if v in out.names]
    return out


def _col_ni(x, name):
    return x.col_attrs.get(name, {}).get("ni") if name in x.col_attrs else None


# ---------------------------------------------------------------------------
# numDeriv::grad (method "Richardson", scalar x)
# ---------------------------------------------------------------------------

def _numderiv_grad(func, x):
    f = func(x)
    if np.size(f) != 1:
        raise ValueError("grad assumes a scalar valued function.")
    d, eps, zero_tol, r, v = 1e-4, 1e-4, math.sqrt(DBL_EPSILON / 7e-7), 4, 2
    a = np.empty(r)
    h = abs(d * x) + eps * (abs(x) < zero_tol)
    for k in range(r):
        a[k] = (float(np.ravel(func(x + h))[0]) - float(np.ravel(func(x - h))[0])) / (2 * h)
        if a[k] != a[k]:
            raise ValueError("function returns NA at %s distance from x." % h)
        h = h / v
    for m in range(1, r):
        a = (a[1:r + 1 - m] * (4.0 ** m) - a[0:r - m]) / (4.0 ** m - 1)
    return float(a[0])


def _pmatch_any(names, table):
    for n in names:
        if n in table:
            return True
        if sum(1 for t in table if t.startswith(n)) == 1:
            return True
    return False


# ---------------------------------------------------------------------------
# conv_delta
# ---------------------------------------------------------------------------

def conv_delta(yi=None, vi=None, ni=None, data=None, include=None, transf=None, var_names=None, append=True,
               replace="ifna", **dots):
    """R: ``conv.delta(yi, vi, ni, data, include, transf, var.names, append, replace, ...)``."""
    if yi is None or vi is None:
        raise ValueError("Must specify the 'yi' and 'vi' arguments.")
    if transf is None:
        raise ValueError("Must specify the 'transf' argument.")
    replace = match_arg_replace(replace)
    has_data, data = _prep_data(data)
    x = data
    yi_name, vi_name = _yivi_names(x if has_data else RDataFrame(), var_names)

    yi_arg, ni_arg = yi, ni
    yi_ = getx("yi", yi, x if has_data else None, checknumeric=True)
    vi_ = getx("vi", vi, x if has_data else None, checknumeric=True)
    ni_ = getx("ni", ni, x if has_data else None, checknumeric=True)
    inc = getx("include", include, x if has_data else None)
    yi_attr_ni = col_attrs_of(yi_arg, x).get("ni") if has_data else None

    if len(yi_) != len(vi_):
        raise ValueError("Length of 'yi' and 'vi' are not the same.")
    if not equal_length(yi_, vi_, ni_):
        raise ValueError("Supplied data vectors are not all of the same length.")
    k = len(yi_)
    yi_, vi_ = _num(yi_), _num(vi_)
    ni_ = _na_vec(k) if ni_ is None else _num(ni_)
    inc = np.ones(k, dtype=bool) if inc is None else inc
    inc = chksubset(inc, k, stoponk0=False)
    yi_[~inc] = R_NA
    vi_[~inc] = R_NA
    ni_[~inc] = R_NA

    try:
        params = list(inspect.signature(transf).parameters.values())[1:]
        transfargs = [p.name for p in params if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)]
    except (TypeError, ValueError):
        transfargs = []
    extra = dict(dots)
    if ni_arg is not None:
        extra = dict([("ni", ni_arg)] + list(dots.items()))
    dotargs = [n for n in extra if n in transfargs]
    dotarglist = {}
    for n in dotargs:
        a = getx(n, extra[n], x if has_data else None, checknumeric=True)
        dotarglist[n] = expand1(np.atleast_1d(a), k)
    if dotarglist and _pmatch_any(dotarglist.keys(), ["func", "method", "side"]):
        raise ValueError("One or more arguments in ... (partially) match an argument from numDeriv::grad().")

    yi_t = _na_vec(k)
    vi_t = _na_vec(k)
    for i in range(k):
        kw = {n: float(v[i]) for n, v in dotarglist.items()}
        xi = float(yi_[i])

        def fun(z, kw=kw):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                with np.errstate(all="ignore"):
                    return transf(z, **kw)

        try:
            tmp = fun(xi)
            ta = np.atleast_1d(np.asarray(tmp, dtype=float))
            yi_t[i] = ta[0]
        except Exception:
            yi_t[i] = R_NA
        try:
            g = _numderiv_grad(fun, xi)
            vi_t[i] = vi_[i] * g ** 2
        except Exception:
            vi_t[i] = R_NA

    if not has_data:
        x = RDataFrame({yi_name: _na_vec(k), vi_name: _na_vec(k)})

    _apply_replace(x, yi_name, yi_t, replace)

    ni2 = replmiss_vec(ni_, yi_attr_ni)
    ni2 = replmiss_vec(ni2, _col_ni(x, yi_name))
    if np.any(~np.isnan(ni2)):
        x.col_attrs.setdefault(yi_name, {})["ni"] = ni2

    _apply_replace(x, vi_name, vi_t, replace)

    x = _gen_finalize(x, yi_name, vi_name, "GEN")
    if not append:
        x = _keep_two(x, yi_name, vi_name)
    return x


# ---------------------------------------------------------------------------
# conv_wald
# ---------------------------------------------------------------------------

def _level_to_alpha(level):
    level = np.asarray(level, dtype=float)
    with np.errstate(invalid="ignore"):
        return np.where(level == 0, 1.0, np.where(level >= 1, (100 - level) / 100,
                                                  np.where(level > 0.5, 1 - level, level)))


def conv_wald(out=None, ci_lb=None, ci_ub=None, zval=None, pval=None, n=None, data=None, include=None,
              level=95, transf=False, check=True, var_names=None, append=True, replace="ifna", **ddd):
    """R: ``conv.wald(out, ci.lb, ci.ub, zval, pval, n, data, include, level, transf, check, ...)``."""
    if out is None and ci_lb is None and ci_ub is None and zval is None and pval is None:
        raise ValueError("Must specify at least some of these arguments: 'out', 'ci.lb', 'ci.ub', 'zval', 'pval'.")
    replace = match_arg_replace(replace)
    chkdots(list(ddd.keys()), ["cifac"])
    cifac = ddd.get("cifac", 0.1)
    has_data, data = _prep_data(data)
    x = data
    yi_name, vi_name = _yivi_names(x if has_data else RDataFrame(), var_names)
    d = x if has_data else None
    out_ = getx("out", out, d, checknumeric=True)
    lb = getx("ci.lb", ci_lb, d, checknumeric=True)
    ub = getx("ci.ub", ci_ub, d, checknumeric=True)
    zv = getx("zval", zval, d, checknumeric=True)
    pv = getx("pval", pval, d, checknumeric=True)
    nn = getx("n", n, d, checknumeric=True)
    lev = getx("level", level, d, checknumeric=True, default=95)
    inc = getx("include", include, d)
    if not equal_length(out_, lb, ub, zv, pv, nn):
        raise ValueError("Supplied data vectors are not all of the same length.")
    k = maxlength(out_, lb, ub, zv, pv, nn)
    out_, lb, ub, zv, pv, nn = [_na_vec(k) if a is None else _num(a) for a in (out_, lb, ub, zv, pv, nn)]
    inc = np.ones(k, dtype=bool) if inc is None else inc
    inc = chksubset(inc, k, stoponk0=False)
    for a in (out_, lb, ub, zv, pv, nn):
        a[~inc] = R_NA
    with np.errstate(invalid="ignore"):
        if np.any(pv[~np.isnan(pv)] < 0) or np.any(pv[~np.isnan(pv)] > 1):
            raise ValueError("One or more p-values are < 0 or > 1.")
    lev = expand1(np.atleast_1d(np.asarray(lev, dtype=float)), k)
    if len(lev) != k:
        raise ValueError("Length of the 'level' argument (%d) does not correspond to the size of the dataset (%d)."
                         % (len(lev), k))
    if np.any(lev > 100) or np.any(lev < 0):
        raise ValueError("Argument 'level' must be between 0 and 100.")
    alpha = _level_to_alpha(lev)
    crit = -qnorm(alpha / 2)

    if callable(transf):
        def sap(a):
            res = []
            for v in a:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    res.append(float(np.ravel(np.asarray(transf(float(v)), dtype=float))[0]))
            return np.array(res)
        out_, lb, ub = sap(out_), sap(lb), sap(ub)

    if not has_data:
        x = RDataFrame({yi_name: _na_vec(k), vi_name: _na_vec(k)})

    _apply_replace(x, yi_name, out_, replace)

    ni_old = _col_ni(x, yi_name)
    if ni_old is not None:
        x.col_attrs[yi_name]["ni"] = replmiss_vec(np.asarray(ni_old, dtype=float), nn)
    elif np.any(~np.isnan(nn)):
        x.col_attrs.setdefault(yi_name, {})["ni"] = nn

    with np.errstate(all="ignore"):
        vi = np.where(np.isnan(lb), ((ub - out_) / crit) ** 2, ((ub - lb) / (2 * crit)) ** 2)

    if check:
        yv = np.asarray(x[yi_name], dtype=float)
        with np.errstate(all="ignore"):
            diffs = np.abs((ub + lb) / 2 - yv) / (ub - lb)
            large = diffs > cifac
        if vi_name in x:
            large = large & np.isnan(np.asarray(x[vi_name], dtype=float))
        large = large & ~np.isnan(diffs)
        if np.any(large):
            idx = [int(i) + 1 for i in np.where(large)[0]]
            txt = (", ".join(str(i) for i in idx[:5]) + ", ...") if len(idx) > 5 else ", ".join(str(i) for i in idx)
            warnings.warn("The observed outcome does not appear to be halfway between '(ci.lb, ci.ub)' in row(s): "
                          + txt, stacklevel=2)

    with np.errstate(all="ignore"):
        zv = replmiss_vec(zv, -qnorm(pv / 2))
        vi = replmiss_vec(vi, (np.asarray(x[yi_name], dtype=float) / zv) ** 2)

    _apply_replace(x, vi_name, vi, replace)

    measure = x.col_attrs.get(yi_name, {}).get("measure")
    if measure is None:
        measure = "GEN"
    x = _gen_finalize(x, yi_name, vi_name, measure)
    if not append:
        x = _keep_two(x, yi_name, vi_name)
    return x


# ---------------------------------------------------------------------------
# conv_2x2
# ---------------------------------------------------------------------------

def _rec2x2diag(sens, spec, ppv, ni, round_=True):
    with np.errstate(all="ignore"):
        den = sens * (1 - ppv) + ppv * (1 - spec)
        ai = ni * sens * ppv * (1 - spec) / den
        bi = ni * sens * (1 - ppv) * (1 - spec) / den
        ci = ni * (1 - sens) * ppv * (1 - spec) / den
        di = ni * sens * spec * (1 - ppv) / den
    out = np.array([ai, bi, ci, di], dtype=float)
    if round_:
        out = r_round(out, 0)
    return out


def _funconv2x2diag(par, obs, ni):
    if par[0] * (1 - par[2]) + par[2] * (1 - par[1]) <= DBL_EPSILON:
        return 10.0
    rec = _rec2x2diag(par[0], par[1], par[2], ni, round_=False)
    with np.errstate(all="ignore"):
        ni_rec = float(np.sum(rec))
        sens_rec = rec[0] / (rec[0] + rec[2])
        spec_rec = rec[3] / (rec[1] + rec[3])
        ppv_rec = rec[0] / (rec[0] + rec[1])
        npv_rec = rec[3] / (rec[2] + rec[3])
        return float((obs[0] - sens_rec) ** 2 + (obs[1] - spec_rec) ** 2 + (obs[2] - ppv_rec) ** 2 +
                     (obs[3] - npv_rec) ** 2 + (ni - ni_rec) ** 2)


def _largestremaindermethod(x, n):
    x = np.asarray(x, dtype=float)
    xfloor = np.floor(x)
    remainder = n - np.sum(xfloor)
    x_int = xfloor.copy()
    if remainder == remainder and remainder > 0:
        frac = x - xfloor
        idx = np.argsort(-frac, kind="stable")
        r = int(remainder)
        if r > len(idx):
            raise ValueError("NAs are not allowed in subscripted assignments")
        x_int[idx[:r]] += 1
    return x_int


def conv_2x2(ori=None, ri=None, x2i=None, ni=None, n1i=None, n2i=None, sens=None, spec=None, ppv=None, npv=None,
             correct=True, drop01=True, data=None, include=None, var_names=("ai", "bi", "ci", "di"), append=True,
             replace="ifna", **ddd):
    """R: ``conv.2x2(...)``; ``method`` ("simple", "optim", "search") comes through ``...``."""
    replace = match_arg_replace(replace)
    chkdots(list(ddd.keys()), ["method"])
    method = "optim" if ddd.get("method") is None else match_arg(ddd["method"], ["simple", "optim", "search"])
    has_data, data = _prep_data(data)
    var_names = check_var_names(var_names, 4)
    d = data if has_data else None
    g = lambda nm, v: getx(nm, v, d, checknumeric=True)
    ori, ri, x2i, sens, spec, ppv, npv, ni, n1i, n2i = [g(nm, v) for nm, v in (
        ("ori", ori), ("ri", ri), ("x2i", x2i), ("sens", sens), ("spec", spec), ("ppv", ppv), ("npv", npv),
        ("ni", ni), ("n1i", n1i), ("n2i", n2i))]
    corr = getx("correct", correct, d, default=True)
    inc = getx("include", include, d)
    arrs = [ori, ri, x2i, sens, spec, ppv, npv, ni, n1i, n2i]
    if not equal_length(*arrs):
        raise ValueError("Supplied data vectors are not all of the same length.")
    k = maxlength(*arrs)
    ori, ri, x2i, sens, spec, ppv, npv, ni, n1i, n2i = [_na_vec(k) if a is None else _num(a) for a in arrs]
    corr = expand1(np.atleast_1d(corr), k)
    if len(corr) != k:
        raise ValueError("Length of the 'correct' argument (%d) does not match the length of the data (%d)."
                         % (len(corr), k))
    corr = np.array([True if (v is None or (isinstance(v, float) and v != v)) else bool(v) for v in corr])
    inc = np.ones(k, dtype=bool) if inc is None else inc
    inc = chksubset(inc, k, stoponk0=False)
    for a in (ori, ri, x2i, sens, spec, ppv, npv, ni, n1i, n2i):
        a[~inc] = R_NA
    ni, n1i, n2i = r_round(ni, 0), r_round(n1i, 0), r_round(n2i, 0)
    ni, n1i, n2i = [np.atleast_1d(a) for a in (ni, n1i, n2i)]

    def _any(m):
        m = np.asarray(m)
        return bool(np.any(m[~np.isnan(m.astype(float))])) if m.size else False

    with np.errstate(invalid="ignore"):
        if np.any(np.concatenate([ni < 0, n1i < 0, n2i < 0])):
            raise ValueError("One or more sample sizes or marginal counts are negative.")
        if np.any(np.concatenate([n1i > ni, n2i > ni])):
            raise ValueError("One or more marginal counts are larger than the sample sizes.")
        if np.any(np.abs(ri) > 1):
            raise ValueError("One or more phi coefficients are > 1 or < -1.")
        if np.any((sens < 0) | (sens > 1)):
            raise ValueError("One or more sensitivity values are < 0 or > 1.")
        if np.any((spec < 0) | (spec > 1)):
            raise ValueError("One or more specificity values are < 0 or > 1.")
        if np.any((ppv < 0) | (ppv > 1)):
            raise ValueError("One or more positive predictive values are < 0 or > 1.")
        if np.any((npv < 0) | (npv > 1)):
            raise ValueError("One or more negative predictive values are < 0 or > 1.")

    with np.errstate(all="ignore"):
        p1i = n1i / ni
        p2i = n2i / ni
    p11i = _na_vec(k)
    ai, bi, ci, di = _na_vec(k), _na_vec(k), _na_vec(k), _na_vec(k)

    def isna(v):
        return v != v

    for i in range(k):
        if isna(ni[i]):
            continue
        nn = int(not isna(sens[i])) + int(not isna(spec[i])) + int(not isna(ppv[i])) + int(not isna(npv[i]))
        if nn >= 3:
            if drop01 and any((not isna(v)) and (v == 0 or v == 1) for v in (sens[i], spec[i], ppv[i], npv[i])):
                continue
            with np.errstate(all="ignore"):
                if isna(sens[i]):
                    sens[i] = (1 - spec[i]) * ppv[i] * npv[i] / ((1 - spec[i]) * ppv[i] * npv[i] + spec[i] * (1 - ppv[i]) * (1 - npv[i]))
                if isna(spec[i]):
                    spec[i] = (1 - sens[i]) * ppv[i] * npv[i] / ((1 - sens[i]) * ppv[i] * npv[i] + sens[i] * (1 - ppv[i]) * (1 - npv[i]))
                if isna(ppv[i]):
                    ppv[i] = sens[i] * spec[i] * (1 - npv[i]) / (sens[i] * spec[i] * (1 - npv[i]) + (1 - sens[i]) * (1 - spec[i]) * npv[i])
                if isna(npv[i]):
                    npv[i] = sens[i] * spec[i] * (1 - ppv[i]) / (sens[i] * spec[i] * (1 - ppv[i]) + (1 - sens[i]) * (1 - spec[i]) * ppv[i])
                chk = sens[i] * (1 - ppv[i]) + ppv[i] * (1 - spec[i])
            if (not isna(chk)) and chk == 0:
                continue
            obs = np.array([sens[i], spec[i], ppv[i], npv[i]])
            if method == "simple":
                tmp = _rec2x2diag(sens[i], spec[i], ppv[i], ni[i], round_=False)
            elif method == "optim":
                try:
                    par = optim_bfgs_blas(lambda p: _funconv2x2diag(p, obs, ni[i]), [sens[i], spec[i], ppv[i]])
                    tmp = _rec2x2diag(par[0], par[1], par[2], ni[i], round_=False)
                except Exception:
                    tmp = np.full(4, np.nan)
            else:
                s_int = rseq(max(0.0, sens[i] - 0.005), min(1.0, sens[i] + 0.005), 21)
                p_int = rseq(max(0.0, spec[i] - 0.005), min(1.0, spec[i] + 0.005), 21)
                v_int = rseq(max(0.0, ppv[i] - 0.005), min(1.0, ppv[i] + 0.005), 21)
                loss = np.full((21, 21, 21), np.nan)
                for i1 in range(21):
                    for i2 in range(21):
                        for i3 in range(21):
                            loss[i1, i2, i3] = _funconv2x2diag([s_int[i1], p_int[i2], v_int[i3]], obs, ni[i])
                flat = loss.ravel(order="F")
                with np.errstate(invalid="ignore"):
                    hit = int(np.where(flat == np.nanmin(flat))[0][0])
                i1, i2, i3 = np.unravel_index(hit, (21, 21, 21), order="F")
                tmp = _rec2x2diag(s_int[i1], p_int[i2], v_int[i3], ni[i], round_=False)
            tmp = _largestremaindermethod(tmp, ni[i])
            ai[i], bi[i], ci[i], di[i] = tmp[0], tmp[1], tmp[2], tmp[3]
        else:
            if isna(n1i[i]) or isna(n2i[i]):
                continue
            if not isna(ori[i]):
                if ori[i] == 1:
                    p11i[i] = n1i[i] * n2i[i] / ni[i] ** 2
                else:
                    p1_, p2_ = p1i[i], 1 - p1i[i]
                    p_1, p_2 = p2i[i], 1 - p2i[i]
                    xx = ori[i] * (p1_ + p_1) + p2_ - p_1
                    yy = math.sqrt(xx ** 2 - 4 * p1_ * p_1 * ori[i] * (ori[i] - 1)) if xx ** 2 - 4 * p1_ * p_1 * ori[i] * (ori[i] - 1) >= 0 else float("nan")
                    p11i[i] = (xx - yy) / (2 * (ori[i] - 1))
            if isna(ri[i]) and not isna(x2i[i]):
                sg = float(np.sign(x2i[i]))
                if corr[i]:
                    ri[i] = sg * (math.sqrt(abs(x2i[i]) / ni[i]) + ni[i] / (2 * math.sqrt(n1i[i] * (ni[i] - n1i[i]) * n2i[i] * (ni[i] - n2i[i]))))
                else:
                    ri[i] = sg * math.sqrt(abs(x2i[i]) / ni[i])
            if isna(p11i[i]) and not isna(ri[i]):
                p11i[i] = p1i[i] * p2i[i] + ri[i] * math.sqrt(p1i[i] * (1 - p1i[i]) * p2i[i] * (1 - p2i[i]))
            ai[i] = r_round(ni[i] * p11i[i], 0)
            bi[i] = n1i[i] - ai[i]
            ci[i] = n2i[i] - ai[i]
            di[i] = ni[i] - ai[i] - bi[i] - ci[i]

    with np.errstate(invalid="ignore"):
        hasneg = (ai < 0) | (bi < 0) | (ci < 0) | (di < 0)
    hasneg = hasneg & ~np.isnan(ai + bi + ci + di) if False else hasneg
    if np.any(hasneg):
        w = np.where(hasneg)[0] + 1
        warnings.warn("There are negative cell frequencies in table%s%s." % (
            "s " if len(w) > 1 else " ", ",".join(str(int(v)) for v in w)), stacklevel=2)
        for a in (ai, bi, ci, di):
            a[hasneg] = R_NA

    if has_data and append:
        data = data.copy()
        for nm, vec in zip(var_names, (ai, bi, ci, di)):
            if nm in data.names:
                old = np.asarray(data[nm], dtype=float)
                if replace == "ifna":
                    data[nm] = replmiss_vec(old, vec)
                elif replace == "all":
                    m = ~np.isnan(vec)
                    new = np.array(old, copy=True)
                    new[m] = vec[m]
                    data[nm] = new
                else:
                    val = vec[~np.isnan(vec)] if nm == var_names[2] else vec  # R quirk for the 'ci' column
                    _set_col(data, nm, val)
                    data.col_attrs.pop(nm, None)
            else:
                data[nm] = vec
                data.attrs = {}
                data.cls = ["data.frame"]
        return data
    return RDataFrame({nm: vec for nm, vec in zip(var_names, (ai, bi, ci, di))})


# ---------------------------------------------------------------------------
# conv_fivenum
# ---------------------------------------------------------------------------

_M1 = ["default", "luo/wan/shi", "qe", "bc", "mln", "blue", "hozo2005", "wan2014", "bland2015", "luo2016", "walter2007"]
_M2 = ["default", "luo/wan/shi", "qe", "bc", "mln", "blue", "hozo2005", "wan2014", "bland2015", "shi2020", "walter2007"]


def _match_method(m, options):
    for o in options:
        if re.match("^" + m, o):
            return o
    return None


def _is_unsorted_narm(vals):
    v = [a for a in vals if a == a]
    return any(v[i] > v[i + 1] for i in range(len(v) - 1))


def conv_fivenum(min=None, q1=None, median=None, q3=None, max=None, n=None, data=None, include=None,
                 method="default", dist="norm", transf=True, test=True, var_names=("mean", "sd"), append=True,
                 replace="ifna", **ddd):
    """R: ``conv.fivenum(...)``.  Methods "qe", "bc", "mln" and "blue" need R packages and raise
    ``NotImplementedInPort``."""
    if min is None and q1 is None and median is None and q3 is None and max is None:
        raise ValueError("Must specify at least some of these arguments: 'min', 'q1', 'median', 'q3', 'max'.")
    replace = match_arg_replace(replace)
    chkdots(list(ddd.keys()), ["verbose", "seed"])
    testarg = test
    has_data, data = _prep_data(data)
    var_names = check_var_names(var_names, 2)
    d = data if has_data else None
    min_ = getx("min", min, d, checknumeric=True)
    q1_ = getx("q1", q1, d, checknumeric=True)
    med_ = getx("median", median, d, checknumeric=True)
    q3_ = getx("q3", q3, d, checknumeric=True)
    max_ = getx("max", max, d, checknumeric=True)
    n_ = getx("n", n, d, checknumeric=True)
    inc = getx("include", include, d)
    if isinstance(dist, str) and not (has_data and dist in data):
        dist_ = np.array([dist], dtype=object)
    else:
        dist_ = getx("dist", dist, d, default="norm")
    if isinstance(dist_, RFactor):
        dist_ = np.array(dist_.as_list(), dtype=object)
    dist_ = np.atleast_1d(np.asarray(dist_, dtype=object))
    if not equal_length(min_, q1_, med_, q3_, max_, n_):
        raise ValueError("Supplied data vectors are not all of the same length.")
    k = maxlength(min_, q1_, med_, q3_, max_, n_)
    min_, q1_, med_, q3_, max_, n_ = [_na_vec(k) if a is None else _num(a) for a in
                                      (min_, q1_, med_, q3_, max_, n_)]
    dist_ = expand1(dist_, k)
    if len(dist_) != k:
        raise ValueError("Length of the 'dist' argument (%d) does not match the length of the data (%d)." % (len(dist_), k))
    dl = []
    for v in dist_:
        s = None if v is None else str(v)
        hit = [c for c in ("norm", "lnorm") if s is not None and c.startswith(s)] if s is not None else []
        if s in ("norm", "lnorm"):
            hit = [s]
        dl.append(hit[0] if len(hit) == 1 else None)
    if any(v is None for v in dl):
        raise ValueError("Unknown 'dist' value specified (should either be 'norm' or 'lnorm').")
    dist_ = np.array(dl, dtype=object)

    inc = np.ones(k, dtype=bool) if inc is None else inc
    inc = chksubset(inc, k, stoponk0=False)
    with np.errstate(invalid="ignore"):
        inc[np.where(n_ < 5)[0]] = False
    for a in (min_, q1_, med_, q3_, max_, n_):
        a[~inc] = R_NA

    na = np.isnan
    case1 = ~na(min_) & na(q1_) & na(q3_) & ~na(max_)
    case2 = na(min_) & ~na(q1_) & ~na(q3_) & na(max_)
    case3 = ~na(min_) & ~na(q1_) & ~na(q3_) & ~na(max_)

    if isinstance(method, (list, tuple, np.ndarray)):
        method = [str(m).lower() for m in method]
    else:
        method = [str(method).lower()]
    if len(method) == 1:
        method = method * 2
    method = list(method[:2]) if len(method) >= 2 else method
    m1 = _match_method(method[0], _M1)
    if m1 is None:
        raise ValueError("Unknown 'method' specified.")
    m2 = _match_method(method[1], _M2)
    if m2 is None:
        raise ValueError("Unknown 'method' specified.")
    method = [m1, m2]
    if method[0] == "default":
        method[0] = "luo/wan/shi"
    if method[1] == "default":
        method[1] = "luo/wan/shi"
    if any(v == "lnorm" for v in dist_):
        if not (method[0] == "luo/wan/shi" and method[1] == "luo/wan/shi"):
            method = ["luo/wan/shi", "luo/wan/shi"]
            warnings.warn("Switching to method='luo/wan/shi' (since dist='lnorm' for one or more studies).",
                          stacklevel=2)
    if method[0] in ("qe", "bc", "mln"):
        if method[0] != method[1]:
            raise ValueError("Must use the same 'method' for estimating means and SDs.")
        raise NotImplementedInPort("conv.fivenum(method='%s') needs the R package 'estmeansd' (not ported)." % method[0])
    if method[0] == "blue":
        if method[0] != method[1]:
            raise ValueError("Must use the same 'method' for estimating means and SDs.")
        raise NotImplementedInPort("conv.fivenum(method='blue') needs the R package 'metaBLUE' (not ported).")
    if method[1] in ("qe", "bc", "mln", "blue"):
        raise ValueError("Must use the same 'method' for estimating means and SDs.")

    means, sds = _na_vec(k), _na_vec(k)
    tval, crit = _na_vec(k), _na_vec(k)
    sig = [None] * k
    dists = ["norm"] * k

    def qn(p):
        return float(qnorm(p))

    for i in range(k):
        mn, a1, md, a3, mx, ns = min_[i], q1_[i], med_[i], q3_[i], max_[i], n_[i]
        if _is_unsorted_narm([mn, a1, md, a3, mx]):
            raise ValueError("Found 'min <= q1 <= median <= q3 <= max' not true in row %d." % (i + 1))
        if dist_[i] == "lnorm":
            vals = [mn, a1, md, a3, mx]
            if any((v == v and v <= 0) for v in vals):
                raise ValueError("Cannot assume a log-normal distribution with non-positive values (found in row %d)." % (i + 1))
            with np.errstate(all="ignore"):
                mn, a1, md, a3, mx = [math.log(v) if v == v else v for v in vals]
            min_[i], q1_[i], med_[i], q3_[i], max_[i] = mn, a1, md, a3, mx
            dists[i] = "lnorm"
        with np.errstate(all="ignore"):
            if case1[i]:
                tval[i] = abs((mn + mx - 2 * md) / (mx - mn))
                crit[i] = 1 / math.log(ns + 9) + 2.5 / (ns + 1) if ns == ns else np.nan
                sig[i] = bool(tval[i] >= crit[i]) if (tval[i] == tval[i] and crit[i] == crit[i]) else False
                if test and sig[i]:
                    continue
                if method[0] in ("luo/wan/shi", "luo2016"):
                    w = 4 / (4 + ns ** 0.75)
                    means[i] = w * (mn + mx) / 2 + (1 - w) * md
                if method[0] == "hozo2005":
                    if ns != ns:
                        means[i] = np.nan
                    elif ns <= 25:
                        means[i] = (mn + 2 * md + mx) / 4
                    else:
                        means[i] = md
                if method[0] == "wan2014":
                    means[i] = (mn + 2 * md + mx) / 4
                if method[0] == "walter2007":
                    means[i] = md
                xi = 2 * qn((ns - 0.375) / (ns + 0.25))
                if method[1] in ("luo/wan/shi", "wan2014"):
                    z1 = 1 if dist_[i] == "norm" else 1.01 + 0.25 / math.log(ns) ** 2
                    sds[i] = (mx - mn) / xi * (1 / math.sqrt(z1))
                if method[1] == "hozo2005":
                    if ns != ns:
                        sds[i] = np.nan
                    elif ns <= 15:
                        sds[i] = 1 / math.sqrt(12) * math.sqrt((mn - 2 * md + mx) ** 2 / 4 + (mx - mn) ** 2)
                    elif ns <= 70:
                        sds[i] = (mx - mn) / 4
                    else:
                        sds[i] = (mx - mn) / 6
                if method[1] == "walter2007":
                    def intfun(z, nn=ns):
                        al = float(pnorm(z))
                        return 1 - (1 - al) ** nn - al ** nn
                    try:
                        f = r_integrate(intfun, -math.inf, math.inf)
                    except Exception:
                        continue
                    sds[i] = (mx - mn) / f
                if dist_[i] == "lnorm" and transf:
                    s41 = ((mx - mn) / xi) ** 4 / (1 + 2.23 / math.log(ns) ** 2)
                    phi1 = 1 + 0.565 * sds[i] ** 2 / ns + 0.37 * s41 / ns
                    btmean = math.exp(means[i] + sds[i] ** 2 / 2) * (1 / phi1)
                    phi11 = 1 + 2.26 * sds[i] ** 2 / ns + 5.92 * s41 / ns
                    phi12 = 1 + 2.26 * sds[i] ** 2 / ns + 1.48 * s41 / ns
                    btsd = math.sqrt(math.exp(2 * means[i] + 2 * sds[i] ** 2) * (1 / phi11) - math.exp(2 * means[i] + sds[i] ** 2) * (1 / phi12))
                    means[i], sds[i] = btmean, btsd
            if case2[i]:
                tval[i] = abs((a1 + a3 - 2 * md) / (a3 - a1))
                crit[i] = 2.65 / math.sqrt(ns) - 6 / ns ** 2 if ns == ns else np.nan
                sig[i] = bool(tval[i] >= crit[i]) if (tval[i] == tval[i] and crit[i] == crit[i]) else False
                if test and sig[i]:
                    continue
                if method[0] in ("luo/wan/shi", "luo2016"):
                    w = 0.7 + 0.39 / ns
                    means[i] = w * (a1 + a3) / 2 + (1 - w) * md
                if method[0] == "wan2014":
                    means[i] = (a1 + md + a3) / 3
                eta = 2 * qn((0.75 * ns - 0.125) / (ns + 0.25))
                if method[1] in ("luo/wan/shi", "wan2014"):
                    z2 = 1 if dist_[i] == "norm" else 1 + 1.58 / ns
                    sds[i] = (a3 - a1) / eta * (1 / math.sqrt(z2))
                if dist_[i] == "lnorm" and transf:
                    s42 = ((a3 - a1) / eta) ** 4 / (1 + 19.2 / ns ** 1.2)
                    phi2 = 1 + 0.57 * sds[i] ** 2 / ns + 0.75 * s42 / ns
                    btmean = math.exp(means[i] + sds[i] ** 2 / 2) * (1 / phi2)
                    phi21 = 1 + 2.28 * sds[i] ** 2 / ns + 12 * s42 / ns
                    phi22 = 1 + 2.28 * sds[i] ** 2 / ns + 3 * s42 / ns
                    btsd = math.sqrt(math.exp(2 * means[i] + 2 * sds[i] ** 2) * (1 / phi21) - math.exp(2 * means[i] + sds[i] ** 2) * (1 / phi22))
                    means[i], sds[i] = btmean, btsd
            if case3[i]:
                tval[i] = max_r(2.65 * math.log(0.6 * ns) / math.sqrt(ns) * abs((mn + mx - 2 * md) / (mx - mn)),
                               abs((a1 + a3 - 2 * md) / (a3 - a1)))
                crit[i] = 3 / math.sqrt(ns) - 40 / ns ** 3 if ns == ns else np.nan
                sig[i] = bool(tval[i] >= crit[i]) if (tval[i] == tval[i] and crit[i] == crit[i]) else False
                if test and sig[i]:
                    continue
                if method[0] in ("luo/wan/shi", "luo2016"):
                    w1 = 2.2 / (2.2 + ns ** 0.75)
                    w2 = 0.7 - 0.72 / ns ** 0.55
                    means[i] = w1 * (mn + mx) / 2 + w2 * (a1 + a3) / 2 + (1 - w1 - w2) * md
                if method[0] in ("wan2014", "bland2015"):
                    means[i] = (mn + 2 * a1 + 2 * md + 2 * a3 + mx) / 8
                if method[1] in ("luo/wan/shi", "shi2020", "wan2014"):
                    xi = 2 * qn((ns - 0.375) / (ns + 0.25))
                    eta = 2 * qn((0.75 * ns - 0.125) / (ns + 0.25))
                if method[1] in ("luo/wan/shi", "shi2020"):
                    weight = 1 / (1 + 0.07 * ns ** 0.6)
                    z3 = 1 if dist_[i] == "norm" else 1 + 0.28 / math.log(ns) ** 2
                    sds[i] = (weight * (mx - mn) / xi + (1 - weight) * (a3 - a1) / eta) * (1 / math.sqrt(z3))
                if method[1] == "wan2014":
                    sds[i] = 1 / 2 * ((mx - mn) / xi + (a3 - a1) / eta)
                if method[1] == "bland2015":
                    sds[i] = math.sqrt((mn ** 2 + 2 * a1 ** 2 + 2 * md ** 2 + 2 * a3 ** 2 + mx ** 2) / 16 +
                                       (mn * a1 + a1 * md + md * a3 + a3 * mx) / 8 -
                                       (mn + 2 * a1 + 2 * md + 2 * a3 + mx) ** 2 / 64)
                if dist_[i] == "lnorm" and transf:
                    s43 = (weight * (mx - mn) / xi + (1 - weight) * (a3 - a1) / eta) ** 4 / (1 + 3.93 / ns)
                    phi3 = 1 + 0.405 * sds[i] ** 2 / ns + 0.315 * s43 / ns
                    btmean = math.exp(means[i] + sds[i] ** 2 / 2) * (1 / phi3)
                    phi31 = 1 + 1.62 * sds[i] ** 2 / ns + 5.04 * s43 / ns
                    phi32 = 1 + 1.62 * sds[i] ** 2 / ns + 1.26 * s43 / ns
                    btsd = math.sqrt(math.exp(2 * means[i] + 2 * sds[i] ** 2) * (1 / phi31) - math.exp(2 * means[i] + sds[i] ** 2) * (1 / phi32))
                    means[i], sds[i] = btmean, btsd

    if has_data and append:
        data = data.copy()
        for nm, vec in zip(var_names, (means, sds)):
            if nm in data.names:
                old = np.asarray(data[nm], dtype=float)
                ca = data.col_attrs.setdefault(nm, {})
                if replace == "ifna":
                    ca["est"] = np.isnan(old) & ~np.isnan(vec)
                    data[nm] = replmiss_vec(old, vec)
                elif replace == "all":
                    ca["est"] = ~np.isnan(vec)
                    new = np.array(old, copy=True)
                    m = ~np.isnan(vec)
                    new[m] = vec[m]
                    data[nm] = new
                else:
                    data.col_attrs.pop(nm, None)
                    data[nm] = vec
            else:
                data[nm] = vec
                data.attrs = {}
                data.cls = ["data.frame"]
    else:
        data = RDataFrame({var_names[0]: means, var_names[1]: sds})

    ca = data.col_attrs.setdefault(var_names[0], {})
    ca["tval"] = tval
    ca["crit"] = crit
    ca["sig"] = sig
    ca["dist"] = [d.replace("log-normal", "lnorm") if d is not None else None for d in dists]
    return data


def max_r(a, b):
    """R ``max(a, b)``: NA/NaN if either is."""
    if a != a or b != b:
        return np.nan
    return a if a > b else b
