# SPDX-License-Identifier: GPL-2.0-only
#
# Translation of conv.2x2.r, misc.func.hidden.conv.2x2.r, conv.delta.r, conv.wald.r and conv.fivenum.r
# from the R package 'metafor' (5.3-4, commit 0031b3e).  Original R code Copyright (C) Wolfgang
# Viechtbauer; numDeriv::grad (Richardson) follows the numDeriv package (Paul Gilbert, Ravi Varadhan; GPL-2, "only"),
# so this module carries GPL-2.0-only (the metafor code in it is GPL-2.0-or-later and may be combined into it).
"""Convert reported statistics to effect sizes and sampling variances.

Contains ``conv_2x2``, ``conv_delta``, ``conv_wald`` and ``conv_fivenum``.

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.
"""

import copy
import inspect
import math
import re
import warnings
from ._warn import MetaforWarning

import numpy as np

from ._warn import chkviarg as _chkviarg
from .escalc import Escalc
from .escalc_methods import Table, _infer_kind, _make_escalc, _norm, _public_attrs, _table
from ._rhelp import (NamedVector, NotImplementedInPort, R_NA, RDataFrame, RFactor, as_frame, check_var_names,
                     chkdots, chksubset, col_attrs_of, dnorm, equal_length, expand1, getx, is_na_arr,
                     is_r_na, match_arg, match_arg_replace, maxlength, optim_bfgs_blas, pnorm, qnorm, r_integrate,
                     r_round, replmiss_vec, rseq, yi_attributes, DBL_EPSILON)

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


def _na_input(a):
    """A NaN in the user's inputs is a missing value (R's NA), as everywhere in this package; only a NaN that
    the computations produce counts as R's NaN (which escalc() uses to wipe the yi / vi pair)."""
    if a is None:
        return None
    a = np.asarray(a, dtype=float)
    nan = _nan_not_na(a)
    if np.any(nan):
        a = a.copy()
        a[nan] = R_NA
    return a


def _prep_data(data):
    """R: ``has.data`` and the data-frame coercion.  The result is always a copy: R never changes the caller's data."""
    has_data = data is not None
    if has_data and isinstance(data, Escalc):
        t = _table(data)
        data = RDataFrame({n: c.copy() for n, c in zip(t.names, t.cols)}, None if t.isseq() else t.rn, t.attrs,
                          _public_attrs(t), t.cls)
        data._src = {n: (data[n], k, lv) for n, k, lv in zip(t.names, t.kinds, t.levels)}
    elif has_data:
        data = as_frame(data)
        if data is not None:
            data = data.copy()
    if has_data:
        data.attrs, data.col_attrs = copy.deepcopy((data.attrs, data.col_attrs))
    return has_data, data


def _cbind_col(data, name, vec):
    """R: ``data <- cbind(data, vec)``.  cbind() of an escalc object is again one, but without its 'digits'; other data
    become a plain data frame."""
    data[name] = vec
    if "escalc" in data.cls:
        data.attrs.pop("digits", None)
    else:
        data.attrs = {}
        data.cls = ["data.frame"]


def _finish(x, src=None):
    """A result of R's class ``c("escalc", "data.frame")`` as an ``Escalc`` object, so that its methods (summary(),
    rows, rbind(), print()) apply; a plain data frame is returned as it is.  ``src`` has the type and the factor levels
    of the columns taken over unchanged from an escalc object."""
    if "escalc" not in x.cls:
        return x
    kinds, cols, levels, cattrs = [], [], [], []
    for n in x.names:
        v, lv = x[n], None
        if src is not None and n in src and src[n][0] is v:
            _, kind, lv = src[n]
        elif isinstance(v, RFactor):
            v, kind, lv = v.as_list(), "factor", list(v.levels)
        else:
            kind = _infer_kind(v)
        kinds.append(kind)
        cols.append(_norm(v, kind))
        levels.append(lv)
        a = dict(x.col_attrs.get(n) or {})
        if isinstance(a.get("measure"), str):
            a["measure"] = [a["measure"]]
        cattrs.append(a or None)
    rn = x.rownames()
    return _make_escalc(Table(x.names, cols, kinds, cattrs, levels, rn, all(re.fullmatch(r"[0-9]+", r) for r in rn),
                              x.row_names is None, x.attrs, x.cls))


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
    """R: ``x[[nm]][mask] <- vals`` when ``x[[nm]]`` may be NULL (``old is None``).

    On a NULL column a logical index of length k gives a vector of length k (NA where the mask is FALSE); with no
    TRUE in the mask R's result stays NULL, so None is returned and the column is not created."""
    if old is None:
        if not np.any(mask):
            return None
        out = np.full(len(mask), R_NA)
        out[mask] = vals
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
    if old is not None and np.asarray(old).dtype.kind == "f":
        old = _na_input(old)     # a NaN already in the data is a missing value (R: NA)
    if replace == "ifna":
        res = replmiss_vec(None if old is None else np.asarray(old, dtype=float), new)
        _set_col(x, name, res) if old is None else _inplace(x, name, res)
    elif replace == "all":
        mask = ~np.isnan(new)
        res = _assign_mask_null(old, mask, new[mask])
        if res is not None:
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
    # R: a target column that replace="all" never created is NULL, and escalc() stops on it
    for nm, arg, lab in ((yi_name, "yi", "yi.name"), (vi_name, "vi", "vi.name")):
        if nm not in x:
            raise ValueError("The object/variable ('x[[%s]]') specified for the '%s' argument is NULL." % (lab, arg))
    yi = np.array(x[yi_name], dtype=float, copy=True)
    vi = np.array(x[vi_name], dtype=float, copy=True)
    is_inf = np.isinf(yi) | np.isinf(vi)
    if np.any(is_inf):
        warnings.warn("Some 'yi' and/or 'vi' values equal to +-Inf. Recoded to NAs.", MetaforWarning, stacklevel=3)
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
    # R's arithmetic is silent on Inf - Inf (an infinite x, so x - h with h = Inf, or a transform that is infinite at
    # a step point) and on 0 / 0: no numpy warning anywhere here (R's own warnings come from conv_delta, not this)
    with np.errstate(all="ignore"):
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
    """Transform estimates and their sampling variances with the delta method.

    Transforms effect size estimates ``yi`` and their sampling variances
    ``vi`` through a function ``transf`` using the delta method (R:
    ``conv.delta()``). The transformed estimate is ``f(yi)`` and the
    transformed sampling variance is ``vi * f'(yi)**2``, where ``f'`` is the
    derivative of ``f`` evaluated at ``yi``. The derivative is computed
    numerically (Richardson extrapolation, as in R's ``numDeriv::grad``).

    This is useful in data preparation when one type of effect size has to
    be converted to another, for example when some studies report a
    standardized mean difference and others a correlation.

    Parameters
    ----------
    yi : array_like or str
        Effect size estimates. A string is taken as a column name in ``data``.
    vi : array_like or str
        Corresponding sampling variances (or a column name in ``data``).
    ni : array_like or str, optional
        Total sample sizes of the studies. They play no role in the
        calculations, but are stored with the estimates and can be used by
        other functions (for example to put sample sizes on the y-axis of a
        funnel plot). If ``ni`` is also an argument of ``transf``, it is passed
        on to ``transf`` as well.
    data : data frame, dict or None, optional
        Data containing the variables named in the other arguments.
    include : array_like or str, optional
        Logical or 1-based numeric vector selecting the studies for which the
        transformation is carried out. Other studies get missing values.
    transf : callable
        Function used for the transformation. Its first argument must be the
        effect size estimates. Additional arguments are given via ``**dots``.
        Their names must not clash with the argument names of
        ``numDeriv::grad()`` (``func``, ``method``, ``side``).
    var_names : sequence of str, optional
        Two names for the transformed estimates and their sampling variances.
        If ``data`` is an ``escalc`` object, the names are taken from it;
        otherwise the defaults are ``"yi"`` and ``"vi"``.
    append : bool, default True
        If True and ``data`` is given, return ``data`` together with the new
        values. If False, return only the two new variables.
    replace : {"ifna", "all", "complete"} or bool, default "ifna"
        How existing values in ``var_names`` are handled (only relevant when
        ``data`` is given and the variables already exist). ``"ifna"`` (or
        False) replaces only missing values. ``"all"`` (or True) replaces all
        values for which a transformed value can be computed, but never
        overwrites a non-missing value with a missing one. ``"complete"``
        replaces everything, including with missing values.
    **dots
        Further arguments for ``transf`` (for example ``n1i`` and ``n2i`` for
        ``transf_dtorpb``). Each may be a scalar, a vector or a column name
        in ``data``.

    Returns
    -------
    data frame
        If ``data`` is None or ``append=False``: an escalc-type data frame
        with two variables (``var_names[0]``, ``var_names[1]``) holding the
        transformed estimates and sampling variances. Otherwise ``data``
        with these variables added or filled in, following ``replace``.

    Notes
    -----
    The delta method gives approximately the same results as the analytic
    formulas used by ``escalc`` (for instance, logit-transforming raw
    proportions reproduces the ``"PLO"`` measure).

    See Also
    --------
    escalc : Compute effect sizes and sampling variances.
    conv_wald : Back-calculate sampling variances from CIs and tests.
    conv_2x2 : Reconstruct 2x2 table cell frequencies.
    conv_fivenum : Estimate means and SDs from five-number summaries.

    References
    ----------
    van der Vaart, A. W. (1998). *Asymptotic statistics*. Cambridge
    University Press.

    Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor
    package. *Journal of Statistical Software*, 36(3), 1-48.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> dat = mf.escalc(measure="PR", xi=[5, 12], ni=[40, 80])
    >>> out = mf.conv_delta(dat["yi"], dat["vi"], transf=mf.transf_logit)
    >>> np.round(out["yi"], 4).tolist()
    [-1.9459, -1.7346]
    >>> np.round(out["vi"], 4).tolist()
    [0.2286, 0.098]

    Using ``data`` with new variable names; the original columns are kept:

    >>> out = mf.conv_delta("yi", "vi", data=dat, transf=mf.transf_logit,
    ...                     var_names=("yi_t", "vi_t"))
    >>> list(out.to_dict())
    ['yi', 'vi', 'yi_t', 'vi_t']
    >>> np.round(out["yi_t"], 4).tolist()
    [-1.9459, -1.7346]
    """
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
    yi_attr_ni = (col_attrs_of(yi_arg, x) if isinstance(yi_arg, str) else yi_attributes(yi_arg)).get("ni")

    if len(yi_) != len(vi_):
        raise ValueError("Length of 'yi' and 'vi' are not the same.")
    if not equal_length(yi_, vi_, ni_):
        raise ValueError("Supplied data vectors are not all of the same length.")
    _chkviarg(vi)    # R: .chkviarg(mf$vi) (only a column name can be checked)
    k = len(yi_)
    yi_, vi_ = _na_input(_num(yi_)), _na_input(_num(vi_))
    ni_ = _na_vec(k) if ni_ is None else _na_input(_num(ni_))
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
        # numpy floats, so a transform written with Python operators follows R's arithmetic (1/0 is Inf, not an error)
        kw = {n: np.float64(v[i]) for n, v in dotarglist.items()}
        xi = np.float64(yi_[i])
        if xi != xi:     # a missing yi stays missing (R: transf(NA) is NA); a transf may return a plain NaN for it
            continue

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
            vi_t[i] = R_NA if vi_[i] != vi_[i] else vi_[i] * g ** 2
        except Exception:
            vi_t[i] = R_NA

    if not has_data:
        x = RDataFrame({yi_name: _na_vec(k), vi_name: _na_vec(k)})

    _apply_replace(x, yi_name, yi_t, replace)

    ni2 = replmiss_vec(ni_, yi_attr_ni)
    ni2 = replmiss_vec(ni2, _col_ni(x, yi_name))
    if np.any(~np.isnan(ni2)):
        if yi_name not in x:     # R: attr(x[[yi.name]], "ni") <- ni on a NULL column
            raise ValueError("attempt to set an attribute on NULL")
        x.col_attrs.setdefault(yi_name, {})["ni"] = ni2

    _apply_replace(x, vi_name, vi_t, replace)

    src = getattr(x, "_src", None)
    x = _gen_finalize(x, yi_name, vi_name, "GEN")
    if not append:
        x = _keep_two(x, yi_name, vi_name)
    return _finish(x, src)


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
    """Convert Wald-type confidence intervals and tests to sampling variances.

    Back-calculates sampling variances from reported confidence interval
    (CI) bounds, test statistics or p-values, assuming they come from Wald-type
    CIs and tests (R: ``conv.wald()``). Reported estimates (``out``) can be
    substituted for missing effect size estimates, optionally after a
    transformation such as ``numpy.log``.

    With bounds from a Wald-type CI ``y_i +/- z_crit * sqrt(v_i)`` (on the
    transformed scale, if ``transf`` is given), the sampling variance is
    ``v_i = ((ci_ub - ci_lb) / (2 * z_crit))**2``. If ``ci_lb`` is missing,
    ``v_i = ((ci_ub - yi) / z_crit)**2`` is used, which is often more accurate
    for rounded, log-transformed bounds. With a test statistic
    ``zval = y_i / sqrt(v_i)`` (or a two-sided p-value, converted to
    ``zval = qnorm(1 - pval / 2)``), ``v_i = (y_i / zval)**2``. If both CI
    bounds and a test statistic (or p-value) are available, the CI is used.

    Parameters
    ----------
    out : array_like or str, optional
        Reported effect size estimates (or a column name in ``data``).
    ci_lb : array_like or str, optional
        Lower bounds of the corresponding Wald-type CIs.
    ci_ub : array_like or str, optional
        Upper bounds of the corresponding Wald-type CIs.
    zval : array_like or str, optional
        Wald-type test statistics.
    pval : array_like or str, optional
        Two-sided p-values of the Wald-type tests.
    n : array_like or str, optional
        Total sample sizes of the studies. They play no role in the
        calculations, but are stored with the estimates and can be used by
        other functions (for example in funnel plots).
    data : data frame, dict or None, optional
        Data containing the variables named in the other arguments.
    include : array_like or str, optional
        Logical or 1-based numeric vector selecting the studies for which the
        conversion is carried out.
    level : float or array_like, default 95
        Confidence level(s) of the CIs. A vector allows different levels for
        different studies.
    transf : callable or False, default False
        Optional function (for example ``numpy.log``) applied to ``out``,
        ``ci_lb`` and ``ci_ub`` before the calculations. False means no
        transformation.
    check : bool, default True
        If True, warn when the estimate is not (approximately) halfway
        between the CI bounds on the transformed scale, which may signal a
        non-Wald CI or heavy rounding.
    var_names : sequence of str, optional
        Two names for the estimates and their sampling variances. If ``data``
        is an ``escalc`` object, the names are taken from it; otherwise the
        defaults are ``"yi"`` and ``"vi"``.
    append : bool, default True
        If True and ``data`` is given, return ``data`` together with the new
        values; if False, return only the two new variables.
    replace : {"ifna", "all", "complete"} or bool, default "ifna"
        How existing values in ``var_names`` are handled (only relevant when
        ``data`` is given and the variables already exist). ``"ifna"`` (or
        False) fills only missing values. ``"all"`` (or True) replaces all
        values for which a new value can be computed, but never overwrites a
        non-missing value with a missing one. ``"complete"`` replaces
        everything, including with missing values.
    **ddd
        Only ``cifac`` is recognized (default 0.1): the largest allowed
        distance of the estimate from the CI midpoint, as a fraction of the CI
        width, before ``check`` warns.

    Returns
    -------
    data frame
        If ``data`` is None or ``append=False``: an escalc-type data frame
        with the (transformed) estimates and the back-calculated sampling
        variances (``var_names``). Otherwise ``data`` with these variables
        added or filled in, following ``replace``.

    Notes
    -----
    Apart from the optional ``check``, nothing can tell whether the
    back-calculation is appropriate. It is valid only for Wald-type CIs and
    tests; for anything else the results are not meaningful. A p-value given
    as a threshold (``p < 0.01``) is conservative if entered as 0.01.

    See Also
    --------
    escalc : Compute effect sizes and sampling variances.
    conv_delta : Transform estimates and variances with the delta method.

    References
    ----------
    Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor
    package. *Journal of Statistical Software*, 36(3), 1-48.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> nan = np.nan
    >>> dat = {"oddsratio": [nan, 0.64, nan], "lower": [nan, 0.33, nan],
    ...        "upper": [nan, 1.22, nan]}
    >>> dat = mf.escalc(measure="OR", ai=[23, nan, 4], n1i=[194, 183, 46],
    ...                 ci=[38, nan, 7], n2i=[201, 188, 44], data=dat)
    >>> out = mf.conv_wald(out="oddsratio", ci_lb="lower", ci_ub="upper",
    ...                    data=dat, transf=np.log)
    >>> np.round(out["yi"], 4).tolist()
    [-0.55, -0.4463, -0.6864]
    >>> np.round(out["vi"], 4).tolist()
    [0.0818, 0.1113, 0.4437]

    From an estimate and a two-sided p-value only:

    >>> out = mf.conv_wald(out=[0.64], pval=[0.17], transf=np.log)
    >>> round(float(out["vi"][0]), 4)
    0.1058
    """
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
    out_, lb, ub, zv, pv, nn = [_na_vec(k) if a is None else _na_input(_num(a)) for a in (out_, lb, ub, zv, pv, nn)]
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
                    with np.errstate(all="ignore"):   # R: 1/0 is Inf, log(0) is -Inf (numpy float semantics)
                        res.append(float(np.ravel(np.asarray(transf(np.float64(v)), dtype=float))[0]))
                if res[-1] != res[-1] and v == v:     # R's sapply(x, transf) passes on e.g. log()'s warning
                    warnings.warn("NaNs produced", MetaforWarning, stacklevel=3)
            return np.array(res)
        out_, lb, ub = sap(out_), sap(lb), sap(ub)

    if not has_data:
        x = RDataFrame({yi_name: _na_vec(k), vi_name: _na_vec(k)})

    _apply_replace(x, yi_name, out_, replace)

    ni_old = _col_ni(x, yi_name)
    if ni_old is not None:
        x.col_attrs[yi_name]["ni"] = replmiss_vec(np.asarray(ni_old, dtype=float), nn)
    elif np.any(~np.isnan(nn)):
        if yi_name not in x:     # R: attr(x[[yi.name]], "ni") <- n on a NULL column
            raise ValueError("attempt to set an attribute on NULL")
        x.col_attrs.setdefault(yi_name, {})["ni"] = nn

    with np.errstate(all="ignore"):
        vi = np.where(np.isnan(lb), ((ub - out_) / crit) ** 2, ((ub - lb) / (2 * crit)) ** 2)

    # R: x[[yi.name]] is NULL when replace="all" created no column; NULL arithmetic gives numeric(0), which neither
    # warns below nor fills any vi, the same as an all-missing column
    yv = np.asarray(x[yi_name], dtype=float) if yi_name in x else _na_vec(k)

    if check:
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
                          + txt, MetaforWarning, stacklevel=2)

    with np.errstate(all="ignore"):
        zv = replmiss_vec(zv, -qnorm(pv / 2))
        vi = replmiss_vec(vi, (yv / zv) ** 2)

    _apply_replace(x, vi_name, vi, replace)

    measure = x.col_attrs.get(yi_name, {}).get("measure")
    if measure is None:
        measure = "GEN"
    src = getattr(x, "_src", None)
    x = _gen_finalize(x, yi_name, vi_name, measure)
    if not append:
        x = _keep_two(x, yi_name, vi_name)
    return _finish(x, src)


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
    """Reconstruct cell frequencies of 2x2 tables from summary statistics.

    Reconstructs the cell counts ``ai``, ``bi``, ``ci``, ``di`` of 2x2 tables
    from other statistics (R: ``conv.2x2()``). The table layout is::

                       variable 2, outcome +   variable 2, outcome -   total
        variable 1, +          ai                      bi               n1i
        variable 1, -          ci                      di
        total                  n2i                                      ni

    Note that ``n2i`` here is the total number with the outcome of interest
    on variable 2 (``ai + ci``). This differs from ``escalc``, where ``n2i``
    is the size of the second group.

    The table can be reconstructed from the total sample size ``ni``, both
    marginal counts ``n1i`` and ``n2i``, and one of: the odds ratio
    (``ori``; Bonett, 2007), the phi coefficient (``ri``) or a (signed)
    chi-square statistic (``x2i``). For diagnostic studies, ``ni`` plus
    (at least three of) sensitivity, specificity, positive and negative
    predictive value are enough; the counts are then found by optimization
    so that the reconstructed measures match the reported ones as closely as
    possible.

    Parameters
    ----------
    ori : array_like or str, optional
        Odds ratios of the tables.
    ri : array_like or str, optional
        Phi coefficients of the tables.
    x2i : array_like or str, optional
        Chi-square statistics of Pearson's test of independence. The sign
        gives the sign of the phi coefficient, which the statistic itself
        does not carry. If only a p-value is known, convert it first with
        a chi-square quantile function (1 df).
    ni : array_like or str, optional
        Total sample sizes.
    n1i : array_like or str, optional
        Marginal counts with the outcome of interest on the first variable.
    n2i : array_like or str, optional
        Marginal counts with the outcome of interest on the second variable.
    sens : array_like or str, optional
        Sensitivities (``ai / (ai + ci)``).
    spec : array_like or str, optional
        Specificities (``di / (bi + di)``).
    ppv : array_like or str, optional
        Positive predictive values (``ai / (ai + bi)``).
    npv : array_like or str, optional
        Negative predictive values (``di / (ci + di)``).
    correct : bool or array_like, default True
        Whether the chi-square statistics were computed with Yates's
        continuity correction. May be a vector.
    drop01 : bool, default True
        If True, studies where ``sens``, ``spec``, ``ppv`` or ``npv`` equals 0
        or 1 are dropped (their cell frequencies are set to missing), because
        reconstruction often fails then.
    data : data frame, dict or None, optional
        Data containing the variables named in the other arguments.
    include : array_like or str, optional
        Logical or 1-based numeric vector selecting the studies for which
        the cell frequencies are reconstructed.
    var_names : sequence of str, default ("ai", "bi", "ci", "di")
        Four names for the reconstructed cell frequencies.
    append : bool, default True
        If True and ``data`` is given, return ``data`` together with the
        reconstructed values; if False, return only the four new variables.
    replace : {"ifna", "all", "complete"} or bool, default "ifna"
        How existing values in ``var_names`` are handled (only relevant when
        ``data`` is given and the variables already exist). ``"ifna"`` (or
        False) fills only missing values. ``"all"`` (or True) replaces all
        values for which a reconstruction is possible, but never overwrites a
        non-missing value with a missing one. ``"complete"`` replaces
        everything, including with missing values.
    **ddd
        Only ``method`` is recognized, for the diagnostic case: ``"optim"``
        (default), ``"simple"`` or ``"search"``.

    Returns
    -------
    data frame
        If ``data`` is None or ``append=False``: a data frame with the four
        reconstructed cell frequencies (``var_names``). Otherwise ``data``
        with these variables added or filled in, following ``replace``.

    Notes
    -----
    The calculations are exact only for unrounded inputs. Rounded odds
    ratios, phi coefficients and chi-square statistics can therefore give
    slightly different counts than the true ones. If a marginal count is a
    guess that is incompatible with the statistic, one or more counts come
    out negative; a warning is issued and the cells of that study are set to
    missing. Treat reconstructed tables with care.

    See Also
    --------
    escalc : Compute effect sizes from 2x2 table data.
    conv_delta : Transform estimates and variances with the delta method.

    References
    ----------
    Bonett, D. G. (2007). Transforming odds ratios into correlations for
    meta-analytic research. *American Psychologist*, 62(3), 254-255.

    Di Pietrantonj, C. (2006). Four-fold table cell frequencies imputation
    in meta analysis. *Statistics in Medicine*, 25(13), 2299-2322.

    Veroniki, A. A., Pavlides, M., Patsopoulos, N. A., & Salanti, G. (2013).
    Reconstructing 2 x 2 contingency tables from odds ratios using the Di
    Pietrantonj method. *Research Synthesis Methods*, 4(1), 78-94.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> out = mf.conv_2x2(ori=[2.5, 3.0], ni=[100, 200], n1i=[40, 80],
    ...                   n2i=[30, 50])
    >>> {k: np.round(v, 1).tolist() for k, v in out.to_dict().items()}
    {'ai': [17.0, 30.0], 'bi': [23.0, 50.0], 'ci': [13.0, 20.0], 'di': [47.0, 100.0]}

    From a phi coefficient:

    >>> out = mf.conv_2x2(ri=[0.3], ni=[100], n1i=[40], n2i=[30])
    >>> [round(float(out[k][0])) for k in ("ai", "bi", "ci", "di")]
    [19, 21, 11, 49]

    A diagnostic study (counts are found by optimization):

    >>> out = mf.conv_2x2(sens=[0.8], spec=[0.9], ppv=[0.85], npv=[0.86],
    ...                   ni=[200])
    >>> [round(float(out[k][0])) for k in ("ai", "bi", "ci", "di")]
    [67, 12, 17, 104]
    """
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
            "s " if len(w) > 1 else " ", ",".join(str(int(v)) for v in w)), MetaforWarning, stacklevel=2)
        for a in (ai, bi, ci, di):
            a[hasneg] = R_NA

    if has_data and append:
        src = getattr(data, "_src", None)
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
                _cbind_col(data, nm, vec)
        return _finish(data, src)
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


def _r_sqrt(v):
    """R: sqrt(v) of one number: NaN with the warning "NaNs produced" for a negative number, Inf for Inf."""
    v = np.float64(v)
    if v < 0:
        warnings.warn("NaNs produced", MetaforWarning, stacklevel=3)
        return np.float64("nan")
    return np.sqrt(v)


def conv_fivenum(min=None, q1=None, median=None, q3=None, max=None, n=None, data=None, include=None,
                 method="default", dist="norm", transf=True, test=True, var_names=("mean", "sd"), append=True,
                 replace="ifna", **ddd):
    """Estimate means and SDs from five-number summary values.

    Estimates means and standard deviations (SDs) from the minimum, lower
    quartile, median, upper quartile and maximum of a sample, together with
    the sample size (R: ``conv.fivenum()``). This is useful when studies
    report such summaries instead of means and SDs. Only a subset of the
    values need be available for a study.

    With ``method="default"`` (the same as ``"luo/wan/shi"``), three cases
    are distinguished:

    * min, median, max: mean from Luo et al. (2016), eq. 7; SD from Wan et
      al. (2014), eq. 9.
    * q1, median, q3: mean from Luo et al. (2016), eq. 11; SD from Wan et
      al. (2014), eq. 16.
    * all five values: mean from Luo et al. (2016), eq. 15; SD from Shi et
      al. (2020a), eq. 10.

    The median is not needed for the SD, so an SD can be estimated even if the
    median is missing. The sample size must be at least 5; other studies
    are skipped. The function checks that ``min <= q1 <= median <= q3 <= max``
    and raises an error otherwise.

    Parameters
    ----------
    min : array_like or str, optional
        Minimum values (or a column name in ``data``).
    q1 : array_like or str, optional
        Lower (first) quartiles.
    median : array_like or str, optional
        Medians.
    q3 : array_like or str, optional
        Upper (third) quartiles.
    max : array_like or str, optional
        Maximum values.
    n : array_like or str, optional
        Sample sizes.
    data : data frame, dict or None, optional
        Data containing the variables named in the other arguments.
    include : array_like or str, optional
        Logical or 1-based numeric vector selecting the studies for which
        means and SDs are estimated.
    method : str, default "default"
        ``"default"`` (same as ``"luo/wan/shi"``), ``"hozo2005"``,
        ``"wan2014"``, ``"bland2015"``, ``"luo2016"``, ``"shi2020"``,
        ``"walter2007"``, or one of the methods of the R packages estmeansd
        and metaBLUE, translated here: ``"qe"`` (quantile estimation),
        ``"bc"`` (Box-Cox), ``"mln"`` (unknown non-normal distribution) and
        ``"blue"`` (best linear unbiased estimators). ``"bc"`` and ``"mln"``
        are Monte Carlo methods that use R's random number generator (set
        ``seed`` for reproducible results; with the same seed they give R's
        values). For ``"qe"``, ``"bc"`` and ``"mln"`` the skewness test is not
        applied (except for ``"qe"`` with negative values), and a study for
        which the method fails gets NA.
    dist : {"norm", "lnorm"} or array_like, default "norm"
        Assumed distribution of the data: normal or log-normal. A vector
        allows different distributions for different studies. Only used
        with ``method="default"``.
    transf : bool, default True
        If True and ``dist="lnorm"``, back-transform the estimated mean and
        SD of the log-transformed data to the raw scale with the
        bias-corrected method of Shi et al. (2020b).
    test : bool, default True
        If True, exclude studies for which the test for skewness
        (Shi et al., 2023) is significant. Set False to include all studies;
        accuracy will tend to be poorer for apparently skewed data.
    var_names : sequence of str, default ("mean", "sd")
        Names for the estimated means and SDs.
    append : bool, default True
        If True and ``data`` is given, return ``data`` together with the
        estimates; if False, return only the two new variables.
    replace : {"ifna", "all", "complete"} or bool, default "ifna"
        How existing values in ``var_names`` are handled (only relevant when
        ``data`` is given and the variables already exist). ``"ifna"`` (or
        False) fills only missing values. ``"all"`` (or True) replaces all
        values for which an estimate can be computed, but never overwrites a
        non-missing value with a missing one. ``"complete"`` replaces
        everything, including with missing values.
    **ddd
        Only ``verbose`` and ``seed`` are accepted (they matter only for the
        R-package-based methods).

    Returns
    -------
    data frame
        If ``data`` is None or ``append=False``: a data frame with the
        estimated means and SDs (``var_names``). Otherwise ``data`` with
        these variables added or filled in, following ``replace``. When
        missing values are filled in, the column carries an ``"est"``
        attribute flagging the estimated values, and the means column also
        carries the skewness test results (``"tval"``, ``"crit"``, ``"sig"``)
        and the assumed distribution (``"dist"``).

    Notes
    -----
    The estimates are approximately unbiased under the distributional
    assumptions, but more variable than directly reported means and SDs
    (especially in the min/median/max case). Sampling variances computed as
    if they were reported values therefore tend to be too small, so effect
    sizes based on estimated means and SDs deserve a sensitivity analysis
    (McGrath et al., 2023). Research on these methods is active, so
    ``"default"`` may change; set ``method="luo/wan/shi"`` explicitly for
    reproducibility.

    See Also
    --------
    escalc : Compute effect sizes from means and SDs.
    conv_delta : Transform estimates and variances with the delta method.

    References
    ----------
    Luo, D., Wan, X., Liu, J., & Tong, T. (2016). Optimally estimating the
    sample mean from the sample size, median, mid-range, and/or mid-quartile
    range. *Statistical Methods in Medical Research*, 27(6), 1785-1805.

    Wan, X., Wang, W., Liu, J., & Tong, T. (2014). Estimating the sample
    mean and standard deviation from the sample size, median, range and/or
    interquartile range. *BMC Medical Research Methodology*, 14, 135.

    Shi, J., Luo, D., Weng, H., et al. (2020a). Optimally estimating the
    sample standard deviation from the five-number summary. *Research
    Synthesis Methods*, 11(5), 641-654.

    Shi, J., Tong, T., Wang, Y., & Genton, M. G. (2020b). Estimating the mean
    and variance from the five-number summary of a log-normal distribution.
    *Statistics and Its Interface*, 13(4), 519-531.

    Shi, J., Luo, D., Wan, X., et al. (2023). Detecting the skewness of data
    from the five-number summary and its application in meta-analysis.
    *Statistical Methods in Medical Research*, 32(7), 1338-1360.

    McGrath, S., Katzenschlager, S., Zimmer, A. J., Seitel, A., Steele, R.,
    & Benedetti, A. (2023). Standard error estimation in meta-analysis of
    studies reporting medians. *Statistical Methods in Medical Research*,
    32(2), 373-388.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> nan = np.nan
    >>> out = mf.conv_fivenum(min=[2.0, 1.0], q1=[4.0, nan],
    ...                       median=[6.0, 5.0], q3=[8.0, nan],
    ...                       max=[10.0, 9.5], n=[40, 50])
    >>> np.round(out["mean"], 3).tolist()
    [6.0, 5.044]
    >>> np.round(out["sd"], 3).tolist()
    [2.331, 1.895]

    Skewed summaries are skipped unless ``test=False``:

    >>> out = mf.conv_fivenum(min=[2.0], median=[6.0], max=[15.0], n=[40])
    >>> bool(np.isnan(out["mean"][0]))
    True
    >>> out = mf.conv_fivenum(min=[2.0], median=[6.0], max=[15.0], n=[40],
    ...                       test=False)
    >>> bool(np.isnan(out["mean"][0]))
    False
    """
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
                          MetaforWarning, stacklevel=2)
    test = testarg
    if method[0] in ("qe", "bc", "mln"):
        if method[0] != method[1]:
            raise ValueError("Must use the same 'method' for estimating means and SDs.")
        test = False
    if method[0] == "blue":
        if method[0] != method[1]:
            raise ValueError("Must use the same 'method' for estimating means and SDs.")
    pkg = method[0] if method[0] in ("qe", "bc", "mln", "blue") else None
    if ddd.get("seed") is not None:
        from . import r_rng as _r_rng
        _r_rng.set_seed(ddd["seed"])
    verbose = bool(ddd.get("verbose", False))

    means, sds = _na_vec(k), _na_vec(k)
    tval, crit = _na_vec(k), _na_vec(k)
    sig = [None] * k
    dists = ["norm"] * k

    def qn(p):
        return float(qnorm(p))

    r_next = False
    for i in range(k):
        # R quirk, reproduced: for method "qe", R sets test <- TRUE for a row with negative values and resets it to
        # FALSE only at the END of a row ([a] in conv.fivenum.r).  A row that is skipped by the skewness test
        # (`next`) never reaches the reset, so test stays TRUE for the following rows until one of them completes.
        if pkg == "qe" and not r_next:
            test = False
        r_next = False
        mn, a1, md, a3, mx, ns = min_[i], q1_[i], med_[i], q3_[i], max_[i], n_[i]
        if pkg in ("bc", "mln") and any((v == v and v <= 0) for v in (mn, a1, md, a3, mx)):
            raise ValueError("Cannot use method with non-positive values (found in row %d)." % (i + 1))
        if pkg == "qe" and any((v == v and v < 0) for v in (mn, a1, md, a3, mx)) and testarg:
            test = True
        test_i = test
        if _is_unsorted_narm([mn, a1, md, a3, mx]):
            raise ValueError("Found 'min <= q1 <= median <= q3 <= max' not true in row %d." % (i + 1))
        if dist_[i] == "lnorm":
            vals = [mn, a1, md, a3, mx]
            if any((v == v and v <= 0) for v in vals):
                raise ValueError("Cannot assume a log-normal distribution with non-positive values (found in row %d)." % (i + 1))
            with np.errstate(all="ignore"):
                # numpy doubles, so that 0/0 below is NaN as in R (a Python float would stop with ZeroDivisionError)
                mn, a1, md, a3, mx = [np.float64(math.log(v)) if v == v else v for v in vals]
            min_[i], q1_[i], med_[i], q3_[i], max_[i] = mn, a1, md, a3, mx
            dists[i] = "lnorm"
        with np.errstate(all="ignore"):
            if case1[i]:
                tval[i] = abs((mn + mx - 2 * md) / (mx - mn))
                crit[i] = 1 / math.log(ns + 9) + 2.5 / (ns + 1) if ns == ns else np.nan
                sig[i] = bool(tval[i] >= crit[i]) if (tval[i] == tval[i] and crit[i] == crit[i]) else False
                if test_i and sig[i]:
                    r_next = True     # R: next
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
                if pkg is not None:
                    means[i], sds[i], dists[i] = _fivenum_pkg(pkg, "S1", mn, math.nan, md, math.nan, mx, ns, verbose)
                    continue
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
                        r_next = True     # R: next
                        continue
                    sds[i] = (mx - mn) / f
                if dist_[i] == "lnorm" and transf:
                    s41 = ((mx - mn) / xi) ** 4 / (1 + 2.23 / math.log(ns) ** 2)
                    phi1 = 1 + 0.565 * sds[i] ** 2 / ns + 0.37 * s41 / ns
                    btmean = np.exp(means[i] + sds[i] ** 2 / 2) * (1 / phi1)
                    phi11 = 1 + 2.26 * sds[i] ** 2 / ns + 5.92 * s41 / ns
                    phi12 = 1 + 2.26 * sds[i] ** 2 / ns + 1.48 * s41 / ns
                    btsd = _r_sqrt(np.exp(2 * means[i] + 2 * sds[i] ** 2) * (1 / phi11) - np.exp(2 * means[i] + sds[i] ** 2) * (1 / phi12))
                    means[i], sds[i] = btmean, btsd
            if case2[i]:
                tval[i] = abs((a1 + a3 - 2 * md) / (a3 - a1))
                crit[i] = 2.65 / math.sqrt(ns) - 6 / ns ** 2 if ns == ns else np.nan
                sig[i] = bool(tval[i] >= crit[i]) if (tval[i] == tval[i] and crit[i] == crit[i]) else False
                if test_i and sig[i]:
                    r_next = True     # R: next
                    continue
                if method[0] in ("luo/wan/shi", "luo2016"):
                    w = 0.7 + 0.39 / ns
                    means[i] = w * (a1 + a3) / 2 + (1 - w) * md
                if method[0] == "wan2014":
                    means[i] = (a1 + md + a3) / 3
                if pkg is not None:
                    means[i], sds[i], dists[i] = _fivenum_pkg(pkg, "S2", math.nan, a1, md, a3, math.nan, ns, verbose)
                    continue
                eta = 2 * qn((0.75 * ns - 0.125) / (ns + 0.25))
                if method[1] in ("luo/wan/shi", "wan2014"):
                    z2 = 1 if dist_[i] == "norm" else 1 + 1.58 / ns
                    sds[i] = (a3 - a1) / eta * (1 / math.sqrt(z2))
                if dist_[i] == "lnorm" and transf:
                    s42 = ((a3 - a1) / eta) ** 4 / (1 + 19.2 / ns ** 1.2)
                    phi2 = 1 + 0.57 * sds[i] ** 2 / ns + 0.75 * s42 / ns
                    btmean = np.exp(means[i] + sds[i] ** 2 / 2) * (1 / phi2)
                    phi21 = 1 + 2.28 * sds[i] ** 2 / ns + 12 * s42 / ns
                    phi22 = 1 + 2.28 * sds[i] ** 2 / ns + 3 * s42 / ns
                    btsd = _r_sqrt(np.exp(2 * means[i] + 2 * sds[i] ** 2) * (1 / phi21) - np.exp(2 * means[i] + sds[i] ** 2) * (1 / phi22))
                    means[i], sds[i] = btmean, btsd
            if case3[i]:
                tval[i] = max_r(2.65 * math.log(0.6 * ns) / math.sqrt(ns) * abs((mn + mx - 2 * md) / (mx - mn)),
                               abs((a1 + a3 - 2 * md) / (a3 - a1)))
                crit[i] = 3 / math.sqrt(ns) - 40 / ns ** 3 if ns == ns else np.nan
                sig[i] = bool(tval[i] >= crit[i]) if (tval[i] == tval[i] and crit[i] == crit[i]) else False
                if test_i and sig[i]:
                    r_next = True     # R: next
                    continue
                if method[0] in ("luo/wan/shi", "luo2016"):
                    w1 = 2.2 / (2.2 + ns ** 0.75)
                    w2 = 0.7 - 0.72 / ns ** 0.55
                    means[i] = w1 * (mn + mx) / 2 + w2 * (a1 + a3) / 2 + (1 - w1 - w2) * md
                if method[0] in ("wan2014", "bland2015"):
                    means[i] = (mn + 2 * a1 + 2 * md + 2 * a3 + mx) / 8
                if pkg is not None:
                    means[i], sds[i], dists[i] = _fivenum_pkg(pkg, "S3", mn, a1, md, a3, mx, ns, verbose)
                    continue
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
                    btmean = np.exp(means[i] + sds[i] ** 2 / 2) * (1 / phi3)
                    phi31 = 1 + 1.62 * sds[i] ** 2 / ns + 5.04 * s43 / ns
                    phi32 = 1 + 1.62 * sds[i] ** 2 / ns + 1.26 * s43 / ns
                    btsd = _r_sqrt(np.exp(2 * means[i] + 2 * sds[i] ** 2) * (1 / phi31) - np.exp(2 * means[i] + sds[i] ** 2) * (1 / phi32))
                    means[i], sds[i] = btmean, btsd

    if has_data and append:
        src = getattr(data, "_src", None)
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
                _cbind_col(data, nm, vec)
    else:
        src = None
        data = RDataFrame({var_names[0]: means, var_names[1]: sds})

    ca = data.col_attrs.setdefault(var_names[0], {})
    ca["tval"] = tval
    ca["crit"] = crit
    ca["sig"] = sig
    ca["dist"] = [d.replace("log-normal", "lnorm") if d is not None else None for d in dists]
    return _finish(data, src)


def _fivenum_pkg(pkg, scen, mn, a1, md, a3, mx, ns, verbose):
    """conv.fivenum's calls of estmeansd::{qe,bc,mln}.mean.sd and metaBLUE::BLUE_s for one study.

    Returns (mean, sd, dist).  As in R, an error in the estmeansd functions gives NA (and dist NA for "qe");
    warnings and messages are suppressed unless verbose."""
    if pkg == "blue":
        from ._metablue import blue_s
        X = {"S1": [mn, md, mx], "S2": [a1, md, a3], "S3": [mn, a1, md, a3, mx]}[scen]
        mu, sg = blue_s(X, ns, scen)
        return mu, sg, "norm"
    try:
        import metafor_estmeansd as _em
    except ImportError as e:  # the add-on is optional: it is GPL-3.0-or-later, this package GPL-2.0-only
        import os
        _loc = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                            "addons", "estmeansd")
        if not os.path.isdir(_loc):
            _loc = "./addons/estmeansd"
        raise ImportError(
            'conv_fivenum(method="%s") needs the optional add-on metafor-estmeansd (a translation of the R package '
            'estmeansd, GPL-3.0-or-later), which is not installed. Install it with: pip install "%s" '
            "(the folder addons/estmeansd of the metafor-py checkout)." % (pkg, _loc)) from e
    fun = {"qe": _em.qe_mean_sd, "bc": _em.bc_mean_sd, "mln": _em.mln_mean_sd}[pkg]
    try:
        with warnings.catch_warnings():
            if not verbose:
                warnings.simplefilter("ignore")
            res = fun(mn, a1, md, a3, mx, ns)
    except Exception as e:  # R: try(...) -> NA
        if verbose:
            warnings.warn("Error in estmeansd::%s.mean.sd(): %s" % (pkg, e), MetaforWarning, stacklevel=3)
        return np.nan, np.nan, (None if pkg == "qe" else "norm")
    return res["est_mean"], res["est_sd"], (res["selected_dist"] if pkg == "qe" else "norm")


def max_r(a, b):
    """R ``max(a, b)``: NA/NaN if either is."""
    if a != a or b != b:
        return np.nan
    return a if a > b else b
