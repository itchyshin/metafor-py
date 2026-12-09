# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of metafor 5.3-4 (pinned commit 0031b3e) R/mfopt.r (getmfopt, setmfopt) plus the digits override of
# .get.digits() in misc.func.hidden.r.  Original R code Copyright (C) Wolfgang Viechtbauer; GPL-2.0-or-later.
"""Package options, digits handling, emmeans bridge and report generation.

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.

R keeps package options in ``options(metafor = list(...))``; here they live in one module-level state. The state is
None (the initial state), a dict, or any other object (which makes :func:`setmfopt` fail with an "out of bounds"
error, as in R). A named numeric vector of digits is a dict; an unnamed vector a list or tuple; an R ``list()``
is an ``RList``.
"""

import math
from ._warn import MetaforWarning
import numbers
import re
import shutil

import numpy as np
from ._rhelp import qt_exact as _qt_exact
from ._rhelp import quantile7 as _q7
from .formula_utils import keep_factor as _keep_factor
from scipy import stats

# R sets these four options when the package is attached (.onAttach), so getmfopt() of a fresh session returns them
_STATE = {"value": {"check": True, "silent": False, "space": True, "theme": "default"}}

_THEMES = ("default", "light", "dark", "auto", "custom", "default2", "light2", "dark2", "auto2", "custom2")
_DIGIT_NAMES = ("est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het")
_MISSING = object()


class RSubscriptError(IndexError):
    """R: 'subscript out of bounds'."""


def _reset(value=None):
    """Set the raw option state (test helper; R: options(metafor = value))."""
    _STATE["value"] = value


def getmfopt(x=_MISSING, default=None):
    """Get one package option, or all of them.

    R: ``getmfopt()``.

    Parameters
    ----------
    x : str, optional
        Name of an option (e.g. ``"digits"`` or ``"space"``). If omitted, all options are returned.
    default : optional
        Value returned if the option is not set.

    Returns
    -------
    object
        The value of the chosen option, or the dict with all options (in a fresh session: ``check`` True,
        ``silent`` False, ``space`` True, ``theme`` "default", as R sets them when the package is attached), or
        ``default`` when the option is not set.

    See Also
    --------
    setmfopt, get_digits, space_on

    Examples
    --------
    >>> import metafor as mf
    >>> mf.getmfopt("no_such_option", default="unset")
    'unset'
    >>> mf.setmfopt(digits={"est": 2})
    >>> mf.getmfopt("digits")
    {'est': 2}
    >>> mf.setmfopt(digits=None)    # restore: remove the option again
    >>> mf.getmfopt("digits") is None
    True
    """
    opt = _STATE["value"]
    if x is not _MISSING:
        if opt is None:
            opt = None
        elif isinstance(opt, dict):
            opt = opt.get(str(x))
        else:
            raise RSubscriptError("subscript out of bounds")
    return default if opt is None else opt


def _is_numeric_vector(v):
    if isinstance(v, bool) or isinstance(v, str):
        return False
    if isinstance(v, numbers.Real):
        return True
    if isinstance(v, dict):
        return all(_is_numeric_vector(e) and not isinstance(e, (list, tuple, dict)) for e in v.values())
    if isinstance(v, (list, tuple)):
        return all(isinstance(e, numbers.Real) and not isinstance(e, bool) for e in v)
    try:
        import numpy as np
        a = np.asarray(v)
        return a.dtype.kind in "iuf"
    except Exception:  # pragma: no cover
        return False


def _is_na(v):
    """NA of the logical type (the package's NA is a NaN with a payload; a bare NaN counts too)."""
    return isinstance(v, (float, np.floating)) and bool(np.isnan(v))


def _all_na(v):
    """True for NA, or a vector of NAs only: in R these are logical, not numeric."""
    e = list(v.values()) if isinstance(v, dict) else list(np.ravel(np.asarray(v, dtype=object)))
    return len(e) > 0 and all(_is_na(z) for z in e)


def _is_r_list(v):
    """metafor.RList stands for an R list(), which is neither a logical nor a numeric vector."""
    return type(v).__name__ == "RList"


def _is_logical_vector(v):
    """R is.logical(): a bool, the logical NA, or a vector (list, tuple, array) of those."""
    if isinstance(v, (list, tuple)) and len(v) == 0:
        return False    # R: list() is not logical
    if isinstance(v, (list, tuple, np.ndarray)):
        return all(isinstance(e, (bool, np.bool_)) or _is_na(e) for e in np.ravel(np.asarray(v, dtype=object)))
    return isinstance(v, (bool, np.bool_)) or _is_na(v)


def _is_character_vector(v):
    """R is.character(): a string or a vector (list, tuple, array) of strings."""
    if isinstance(v, (list, tuple, np.ndarray)):
        return all(isinstance(e, str) for e in np.ravel(np.asarray(v, dtype=object)))
    return isinstance(v, str)


def setmfopt(*unnamed, **newopts):
    """Set one or more package options.

    Options are global for the session. R: ``setmfopt()``.

    Parameters
    ----------
    *unnamed
        Ignored (as in R).
    **newopts
        Option names and the values to set. A value of None removes the option. Supported options:

        ``space`` : bool
            Whether an empty line is added before and after printed output (default True).
        ``digits`` : dict or array_like of numbers
            How many digits to show for various parts of the output, e.g.
            ``{"est": 2, "se": 3, "test": 2, "pval": 3, "ci": 2, "var": 3, "sevar": 3, "fit": 3, "het": 3}``.
            See :func:`get_digits`.
        ``style`` : dict or bool
            Styles for parts of the output on a terminal that supports ANSI colors; False switches styling off.
        ``theme`` : str
            Theme for plots: ``"default"``, ``"light"``, ``"dark"``, ``"auto"``, ``"custom"`` or the variants with
            a trailing 2 (e.g. ``"dark2"``). With ``"custom"``, set the colors via ``fg`` and ``bg``.
        ``fg``, ``bg`` : str
            Foreground and background color for ``theme="custom"``.

    Raises
    ------
    ValueError
        If a value has the wrong type (for example ``space`` that is not a bool).

    Notes
    -----
    Options changed with this function stay in effect for the session, so restore them (set to None) when you
    only want a temporary change.

    See Also
    --------
    getmfopt, get_digits, space_on

    Examples
    --------
    >>> import metafor as mf
    >>> mf.setmfopt(space=False)
    >>> mf.getmfopt("space")
    False
    >>> mf.setmfopt(space=True)     # restore the default
    >>> mf.getmfopt("space")
    True
    >>> mf.setmfopt(theme="dark")
    >>> mf.getmfopt("theme")
    'dark'
    >>> mf.setmfopt(theme=None)     # restore: remove the option
    >>> mf.getmfopt("theme") is None
    True
    """
    # .get.mstyle() reads getmfopt("style") first: fails for a non-list option state
    if _STATE["value"] is not None and not isinstance(_STATE["value"], dict):
        raise RSubscriptError("subscript out of bounds")
    if _STATE["value"] is None:
        _STATE["value"] = {"space": True}
    mfopts = dict(_STATE["value"])
    for opt, val in newopts.items():
        if opt == "space" and val is not None and (_is_r_list(val) or not _is_logical_vector(val)):
            raise ValueError("'space' must be a logical.")
        if opt == "digits" and val is not None and (_is_r_list(val) or not _is_numeric_vector(val) or _all_na(val)):
            raise ValueError("'digits' must be a numeric vector.")
        if opt == "style" and val is not None and not (_is_logical_vector(val) or isinstance(val, (list, dict, tuple))):
            raise ValueError("'style' must be a list.")
        if opt == "theme" and val is not None:
            if isinstance(val, (list, tuple)) and len(val) != 1:
                raise ValueError("'length = %d' in coercion to 'logical(1)'" % len(val))
            v = val[0] if isinstance(val, (list, tuple)) else val
            if not (isinstance(v, str) and v in _THEMES):
                raise ValueError("'theme' must be either 'default(2)', 'light(2)', 'dark(2)', 'auto(2)', or "
                                 "'custom(2)'.")
        if opt in ("fg", "bg") and val is not None and not _is_character_vector(val):
            raise ValueError("'%s' must be a character string." % opt)
        if val is None:
            mfopts.pop(opt, None)
        else:
            mfopts[opt] = val
    _STATE["value"] = mfopts


# ----------------------------------------------------------------------------------------------------------------
# digits (R: .get.digits(digits, xdigits, dmiss))
# ----------------------------------------------------------------------------------------------------------------

def _pmatch(names, target):
    """R pmatch(names, target) for a few names: exact match first, then unique partial match; None otherwise."""
    out = []
    used = set()
    for n in names:
        if n == "":
            out.append(None)
            continue
        hit = [t for t in target if t == n and t not in used]
        if not hit:
            cand = [t for t in target if t.startswith(n) and t not in used]
            hit = cand if len(cand) == 1 else []
        if hit:
            used.add(hit[0])
            out.append(hit[0])
        else:
            out.append(None)
    return out


def _apply_digits(res, d, expand1=False):
    if expand1 and isinstance(d, dict) and len(d) == 1:
        d = list(d.values())     # R: a length-one digits option is one number for all parts, whatever its name
    if isinstance(d, dict):
        for key, tgt in zip(list(d), _pmatch(list(d), _DIGIT_NAMES)):
            if tgt is not None:
                res[tgt] = d[key]
    else:
        vals = list(d) if isinstance(d, (list, tuple)) else [d]
        if len(vals) == 1:
            for n in _DIGIT_NAMES:
                res[n] = vals[0]


def get_digits(xdigits=None, digits=None):
    """Resolve the number of digits to use for each part of the output.

    Starts from 4 digits everywhere, then applies the digits stored in a fitted object (``xdigits``), then the
    ``digits`` package option (see :func:`setmfopt`), and finally an explicit ``digits`` argument, so later
    sources override earlier ones. R: the internal ``.get.digits()``.

    Parameters
    ----------
    xdigits : int, dict or array_like, optional
        Digits stored in a model object.
    digits : int, dict or array_like, optional
        Digits given explicitly, e.g. in a function call. A single number applies to all parts of the output;
        a dict can name the parts.

    Returns
    -------
    dict
        Number of digits for ``est``, ``se``, ``test``, ``pval``, ``ci``, ``var``, ``sevar``, ``fit`` and ``het``.
        The value for ``pval`` is at least 2.

    See Also
    --------
    setmfopt, getmfopt

    Examples
    --------
    >>> import metafor as mf
    >>> mf.get_digits()["est"]
    4
    >>> d = mf.get_digits(digits=2)
    >>> d["est"], d["pval"]
    (2, 2)
    >>> mf.get_digits(digits={"est": 3})["se"]
    4
    """
    res = {n: 4 for n in _DIGIT_NAMES}
    if xdigits is not None:
        _apply_digits(res, xdigits)
    o = getmfopt("digits") if isinstance(_STATE["value"], dict) else None
    if o is not None:
        _apply_digits(res, o, expand1=True)
    if digits is not None:
        _apply_digits(res, digits)
    if res["pval"] <= 1:
        res["pval"] = 2
    return res


def space_on():
    """Whether printed output is padded with empty lines.

    True unless the package option ``space`` has been set to False with :func:`setmfopt`. R: the internal
    ``.space()``.

    Returns
    -------
    bool

    See Also
    --------
    setmfopt, getmfopt

    Examples
    --------
    >>> import metafor as mf
    >>> mf.space_on()
    True
    >>> mf.setmfopt(space=False)
    >>> mf.space_on()
    False
    >>> mf.setmfopt(space=True)     # restore the default
    >>> mf.space_on()
    True
    """
    v = getmfopt("space", default=True) if isinstance(_STATE["value"], (dict, type(None))) else True
    return v is True


# ----------------------------------------------------------------------------------------------------------------
# emmprep (R: emmprep.r; the grid is a quick-and-dirty reference grid, emmeans::qdrg())
# ----------------------------------------------------------------------------------------------------------------

_LOG_MEASURES = ("RR", "OR", "MPORM", "PETO", "MPRR", "MPOR", "MPORC", "MPPETO", "IRR", "ROM", "D2OR", "D2ORL",
                 "D2ORN", "VR", "CVR", "PLN", "IRLN", "MNLN", "SDLN", "CVLN", "ROMC", "VRC", "CVRC", "REH", "HR")


class EmmGrid:
    """Reference grid for estimated marginal means, as returned by :func:`emmprep`.

    It holds the model coefficients, their variance-covariance matrix, the degrees of freedom, the residual
    standard deviation ``sigma``, the link transformation, the model formula and the data. The method
    :meth:`emmeans` computes estimated marginal means: equal weights over the levels of the other factors and
    covariates at their means. The types "link" and "response" (for log and logit transformations) are
    available. Pairwise contrasts, joint tests, regridding, trend estimation and bias adjustment are not.

    Attributes
    ----------
    bhat : dict
        Coefficient estimates by name.
    V : numpy.ndarray
        Variance-covariance matrix of the coefficients.
    df : float
        Degrees of freedom (``inf`` if the model used z-tests).
    sigma : float
        Residual standard deviation (square root of tau^2).
    tran : str or None
        Link transformation ("log", "logit", "probit", "sqrt") or None.
    formula : str
        Right-hand-side model formula.
    data : dict
        Data used for the reference grid.
    names : list of str
        Coefficient names.

    See Also
    --------
    emmprep
    """

    class_name = "emmGrid"

    def __init__(self, bhat, V, df, sigma, tran, formula, data, names):
        self.bhat, self.V, self.df, self.sigma, self.tran = bhat, V, df, sigma, tran
        self.formula, self.data, self.names = formula, data, names

    @property
    def dfargs(self):
        return self.df

    def emmeans(self, spec="1", type="link", level=0.95):
        """Estimated marginal means from the reference grid.

        Parameters
        ----------
        spec : str, default "1"
            The factor(s) or covariate(s) to compute means for, e.g. ``"alloc"``; ``"1"`` gives the overall mean.
        type : {"link", "response"}, default "link"
            "link" gives results on the model scale; "response" back-transforms them (for log or logit).
        level : float, default 0.95
            Confidence level.

        Returns
        -------
        dict
            Column name to values: the grouping variable(s), ``emmean`` (or ``response``), ``SE``, ``df`` and the
            confidence limits (``lower.CL``/``upper.CL``, or ``asymp.LCL``/``asymp.UCL`` for z-tests).
        """
        import itertools
        from scipy import stats
        from .formula_utils import model_matrix
        from .reshape import Factor
        data = self.data
        rhs = self.formula
        vars_ = []
        for tok in re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", rhs.replace("~", " ")):
            if tok in data and tok not in vars_:
                vars_.append(tok)
        fac = [v for v in vars_ if hasattr(data[v], "levels") or np.asarray(data[v]).dtype.kind in "OUS"]
        num = [v for v in vars_ if v not in fac]
        levels = {}
        for v in fac:
            present = set(np.asarray(data[v], dtype=object).tolist())
            levels[v] = ([z for z in data[v].levels if z in present] if hasattr(data[v], "levels")
                         else sorted(present))
        combos = list(itertools.product(*[levels[v] for v in fac])) if fac else [()]
        k = len(combos)
        grid = {v: np.array([c[i] for c in combos], dtype=object) for i, v in enumerate(fac)}
        means = {v: float(np.nanmean(np.asarray(data[v], dtype=float))) for v in num}
        for v in num:
            grid[v] = np.full(k, means[v])
        for v in fac:
            if hasattr(data[v], "levels"):
                grid[v] = Factor(grid[v], data[v].levels, data[v].ordered)
        X, nm = model_matrix(rhs.replace("~", "").strip() if False else rhs, grid, k)
        spec_vars = [t for t in re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", spec)] if spec.strip() not in ("1", "") else []
        sfac = [v for v in spec_vars if v in fac]
        snum = [v for v in spec_vars if v in num]
        keys = [tuple(c[fac.index(v)] for v in sfac) for c in combos]
        order = sorted(set(keys), key=lambda t: tuple(levels[v].index(z) for v, z in zip(sfac, t)))
        rows, cols = [], {v: [] for v in spec_vars}
        L = []
        for key in order:
            idx = [i for i, kk in enumerate(keys) if kk == key]
            L.append(X[idx].mean(axis=0))
            for v, z in zip(sfac, key):
                cols[v].append(z)
            for v in snum:
                cols[v].append(means[v])
        L = np.array(L)
        b = np.array([self.bhat[n] for n in self.names])
        est = L @ b
        se = np.sqrt(np.einsum("ij,jk,ik->i", L, self.V, L))
        dfv = self.df
        crit = stats.norm.isf((1 - level) / 2) if not np.isfinite(dfv) else _qt_exact((1 - level) / 2, dfv, lower_tail=False)
        lo, hi = est - crit * se, est + crit * se
        label = "emmean"
        if type == "response" and self.tran in ("log", "logit"):
            label = "response"
            if self.tran == "log":
                e = np.exp(est)
                se, lo, hi, est = e * se, np.exp(lo), np.exp(hi), e
            else:
                f = lambda z: 1 / (1 + np.exp(-z))  # noqa: E731
                e = f(est)
                se, lo, hi, est = e * (1 - e) * se, f(lo), f(hi), e
        out = dict(cols)
        if not spec_vars:
            out["1"] = ["overall"] * len(est)
        out[label] = est
        out["SE"] = se
        out["df"] = np.full(len(est), dfv if np.isfinite(dfv) else np.nan)
        lo_n, hi_n = ("asymp.LCL", "asymp.UCL") if not np.isfinite(dfv) else ("lower.CL", "upper.CL")
        out[lo_n], out[hi_n] = lo, hi
        return out


def _deparse_formula(f):
    s = str(f).strip().lstrip("~").strip()
    s = re.sub(r"\s*([+*:\-])\s*", r" \1 ", s)
    return "~" + s


def emmprep(x, verbose=False, file=None, **ddd):
    """Prepare a fitted model for use with estimated marginal means.

    Builds a reference grid (R: ``emmprep()``, a wrapper around ``emmeans::qdrg()``) from the coefficients,
    variance-covariance matrix, degrees of freedom, residual standard deviation, link transformation, formula
    and data of a fitted model. Compute the marginal means from the result with its :meth:`EmmGrid.emmeans`
    method.

    Parameters
    ----------
    x : RmaUni, RmaMv or RmaGlmm
        A fitted model. Models whose predictors were dropped for rank deficiency cannot be used, and the model
        must have been fitted with a formula for ``mods`` (or have no moderators).
    verbose : bool, default False
        Whether to print the extracted formula, degrees of freedom, tau^2 and transformation.
    file : file-like, optional
        Where the ``verbose`` output is written. Defaults to standard output.
    **ddd
        Overrides passed to the grid: ``data`` (a dict or data frame with the variables of the model; by default the
        data used in the fit), ``df`` (degrees of freedom), ``sigma`` (residual standard deviation) and ``tran``
        (transformation name).

    Returns
    -------
    EmmGrid
        The reference grid.

    Raises
    ------
    TypeError
        If ``x`` is not a fitted model object.
    ValueError
        If redundant predictors were dropped, or no formula or data are available.

    Notes
    -----
    The degrees of freedom are taken from the model when it was fitted with ``test`` "t", "knha" or "adhoc";
    otherwise they are infinite. The transformation is set to "log" for log-scale effect size measures (e.g.
    "OR", "RR", "ROM"), "logit" for "PLO", "probit" for "PRZ" and "sqrt" for "IRS".

    See Also
    --------
    EmmGrid, predict

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28, 0.10]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04, 0.05]
    >>> dat = {"yi": yi, "vi": vi, "alloc": ["a", "a", "b", "b", "c", "c", "a", "b"]}
    >>> res = mf.rma(yi, vi, mods="~ alloc", data=dat)
    >>> grid = mf.emmprep(res)
    >>> em = grid.emmeans("alloc")
    >>> em["alloc"]
    ['a', 'b', 'c']
    >>> np.round(em["emmean"], 3)
    array([0.269, 0.046, 0.206])
    """
    import sys
    from .rma_uni import RmaUni
    from .rma_glmm import RmaGlmm
    from .rma_mv import RmaMv
    from .uni_methods import _is_rma  # noqa: F401
    if not isinstance(x, (RmaUni, RmaGlmm, RmaMv)) and not hasattr(x, "beta_names"):
        raise TypeError("Argument 'x' must be an object of class \"rma\".")
    is_ls_mv = isinstance(x, RmaMv) or type(x).__name__ == "RmaLs" or getattr(x, "model", None) == "rma.ls"
    out = file or sys.stdout
    cna = getattr(x, "coef_na", None)
    if cna is not None and np.any(cna):
        raise ValueError("Cannot use function when some redundant predictors were dropped from the model.")
    formula = getattr(x, "formula_mods", None)
    if formula is None and x.int_only:
        formula = "~1"
    if formula is None:
        raise ValueError("Cannot use function when model was fitted without a formula specification.")
    formula = _deparse_formula(formula) if formula != "~1" else "~1"
    sp = "\n" if space_on() else ""
    if verbose:
        out.write(sp)
        out.write("Extracted formula:  ~ %s \n" % formula.lstrip("~").strip() if formula != "~1" else "Extracted formula:  ~ 1 \n")
    bnames = getattr(x, "beta_names", None)
    if bnames is None:
        bnames = getattr(x, "xnames", None)
    names = [n.replace("intrcpt", "(Intercept)") for n in bnames]
    b = np.asarray(x.beta, float).ravel()
    bhat = dict(zip(names, b))
    V = np.asarray(x.vb, float)
    dat = ddd.pop("data", None)
    if dat is None:
        dat = getattr(x, "data", None)
        if dat is None:
            raise ValueError("Cannot use function when the model object does not contain the original data.")
        orig = dat
        sub = getattr(x, "subset", None)
        if sub is not None:
            sub = np.asarray(sub)
            dat = {k: np.asarray(v)[sub] for k, v in dat.items()}
        nn = getattr(x, "not_na", None)
        if nn is not None:
            nn = np.asarray(nn, bool)
            dat = {k: np.asarray(v)[nn] for k, v in dat.items()}
        dat = {k: _keep_factor(orig, k, np.asarray(v)) for k, v in dat.items()}
    else:
        dat = {k: _keep_factor(dat, k, np.asarray(dat[k])) for k in dat.keys()}
    df = ddd.pop("df", None)
    if df is None:
        ddf = np.atleast_1d(np.asarray(x.ddf, float))
        df = np.inf if np.isnan(ddf[0]) else float(np.min(ddf))
    if verbose and np.isfinite(df):
        out.write("Degrees of freedom: %s \n" % repr(round(df, 2)).rstrip("0").rstrip(".") if False else
                  "Degrees of freedom: %s \n" % ("%g" % round(df, 2)))
    sigma = ddd.pop("sigma", None)
    if sigma is None:
        # R: sqrt(x$tau2), except NA for rma.ls and rma.mv fits
        sigma = math.sqrt(float(np.atleast_1d(x.tau2)[0])) if hasattr(x, "tau2") and not is_ls_mv else float("nan")
    if verbose and not math.isnan(sigma) and x.method not in ("FE", "EE", "CE"):
        out.write("Value of tau^2:     %s \n" % ("%g" % round(sigma ** 2, 4)))
    if math.isnan(sigma):
        sigma = 0.0
    tran = ddd.pop("tran", None)
    if tran is None:
        if x.measure in _LOG_MEASURES:
            tran = "log"
        elif x.measure == "PLO":
            tran = "logit"
        elif x.measure == "PRZ":
            tran = "probit"
        elif x.measure == "IRS":
            tran = "sqrt"
        if verbose and tran is not None:
            out.write("Transformation:     %s\n" % tran)
    elif verbose:
        out.write("Transformation:     %s \n" % tran)
    if verbose:
        out.write(sp)
    return EmmGrid(bhat, V, df, sigma, tran, formula, dat, names)


# ----------------------------------------------------------------------------------------------------------------
# reporter (R: reporter.rma.uni.r).  Implemented: the argument checks and their messages, the file names, and the
# generated R Markdown text (header, setup chunk, methods, results, notes, references, footnote), line for line; the
# copy of references.bib and apa.csl from an R installation of metafor; the progress messages of verbose=TRUE; and,
# only when asked for with render=True, the rendering to html/pdf/word and the open= step, both done by R itself
# (Rscript with rmarkdown and metafor must be installed).  The saved model object (.rdata) and the two plot chunks need
# R, so with render=True the model is refitted in R from the same yi, vi, slab, measure, method, test and level.
# NOT translated: rendering without R (the report chunks are R code).
# ----------------------------------------------------------------------------------------------------------------

_REP_TAU2 = {"FE": "", "HS": "Hunter-Schmidt", "HSk": "k-corrected Hunter-Schmidt", "HE": "Hedges'",
             "DL": "DerSimonian-Laird", "GENQ": "generalized Q-statistic",
             "GENQM": "(median-unbiased) generalized Q-statistic", "SJ": "Sidik-Jonkman",
             "ML": "maximum-likelihood", "REML": "restricted maximum-likelihood", "EB": "empirical Bayes",
             "PM": "Paule-Mandel", "PMM": "(median-unbiased) Paule-Mandel"}
_REP_REF = {("HS", "RE"): "[@hunter1990; @viechtbauer2005]", ("HS", "ME"): "[@hunter1990; @viechtbauer2015]",
            ("HSk", "RE"): "[@brannick2019; @hunter1990; @viechtbauer2005]",
            ("HSk", "ME"): "[@brannick2019; @hunter1990; @viechtbauer2015]",
            ("HE", "RE"): "[@hedges1985]", ("HE", "ME"): "[@hedges1992]",
            ("DL", "RE"): "[@dersimonian1986]", ("DL", "ME"): "[@raudenbush2009]",
            ("GENQ", "RE"): "[@dersimonian2007]", ("GENQ", "ME"): "[@jackson2014]",
            ("ML", "RE"): "[@hardy1996]", ("ML", "ME"): "[@raudenbush2009]",
            ("REML", "RE"): "[@viechtbauer2005]", ("REML", "ME"): "[@raudenbush2009]",
            ("EB", "RE"): "[@morris1983]", ("EB", "ME"): "[@berkey1995]",
            ("PM", "RE"): "[@paule1982]", ("PM", "ME"): "[@viechtbauer2015]"}
_REP_FIXED = {"FE": "fixed-effects", "EE": "equal-effects", "CE": "common-effects"}


_REP_MEASURE = {
   "RR": "log risk ratio", "OR": "log odds ratio", "PETO": "log odds ratio", "RD": "risk difference",
   "AS": "arcsine transformed risk difference", "PHI": "phi coefficient",
   "ZPHI": "Fisher r-to-z transformed phi coefficient", "YUQ": "Yule's q", "YUY": "Yule's y",
   "RTET": "correlation coefficient", "ZTET": "Fisher r-to-z transformed correlation coefficient",
   "PBIT": "standardized mean difference", "OR2D": "standardized mean difference",
   "OR2DN": "standardized mean difference", "OR2DL": "standardized mean difference", "MPRD": "risk difference",
   "MPRR": "log risk ratio", "MPOR": "log odds ratio", "MPORC": "log odds ratio", "MPPETO": "log odds ratio",
   "MPORM": "log odds ratio", "IRR": "log incidence rate ratio", "IRD": "incidence rate difference",
   "IRSD": "square root transformed incidence rate difference", "MD": "mean difference",
   "POMPMD": "pomp mean difference", "SMD": "standardized mean difference",
   "SMDH": "standardized mean difference", "SMD1": "standardized mean difference",
   "SMD1H": "standardized mean difference", "ROM": "response ratio", "VR": "log variability ratio",
   "CVR": "log coefficient of variation ratio", "RPB": "point-biserial correlation coefficient",
   "ZPB": "Fisher r-to-z transformed point-biserial correlation coefficient", "RBIS": "correlation coefficient",
   "ZBIS": "Fisher r-to-z transformed correlation coefficient", "D2OR": "log odds ratio",
   "D2ORN": "log odds ratio", "D2ORL": "log odds ratio", "COR": "correlation coefficient",
   "UCOR": "correlation coefficient", "ZCOR": "Fisher r-to-z transformed correlation coefficient",
   "PCOR": "partial correlation coefficient",
   "ZPCOR": "Fisher r-to-z transformed partial correlation coefficient",
   "SPCOR": "semi-partial correlation coefficient",
   "ZSPCOR": "Fisher r-to-z transformed semi-partial correlation coefficient",
   "R2": "coefficient of determination", "ZR2": "z transformed coefficient of determination",
   "R2F": "coefficient of determination", "ZR2F": "z transformed coefficient of determination",
   "PR": "proportion", "PLN": "log proportion", "PLO": "log odds", "PRZ": "probit transformed proportion",
   "PAS": "arcsine transformed proportion", "PFT": "double arcsine transformed proportion",
   "IR": "incidence rate", "IRLN": "log incidence rate", "IRS": "square root transformed incidence rate",
   "IRFT": "Freeman-Tukey transformed incidence rate", "MN": "mean", "POMPMN": "pomp mean",
   "SMN": "standardized mean", "MNLN": "log mean", "SDLN": "log standard deviation",
   "CVLN": "log coefficient of variation", "MC": "mean change", "POMPMC": "pomp mean change",
   "SMCC": "standardized mean change", "SMCR": "standardized mean change", "SMCRH": "standardized mean change",
   "SMCRP": "standardized mean change", "SMCRPH": "standardized mean change",
   "CLESCN": "common language effect size", "AUCCN": "area under the curve", "ROMC": "response ratio",
   "VRC": "log variability ratio", "CVRC": "log coefficient of variation ratio", "ARAW": "cronbach's alpha",
   "AHW": "transformed cronbach's alpha", "ABT": "transformed cronbach's alpha",
   "REH": "log relative excess heterozygosity", "CLES": "common language effect size",
   "CLESN": "common language effect size", "AUC": "area under the curve", "AUCN": "area under the curve",
   "HR": "log hazard ratio", "HD": "hazard difference", "GEN": "outcome"}


def _rmd_measure(measure):
    """The measure name used in the report text: R's tolower(.setlab(measure, gentype=1)) followed by the sub() calls
    of reporter.rma.uni (tabulated here for every measure that rma.uni accepts)."""
    return _REP_MEASURE.get(measure, "outcome")


def _g(v):
    """R paste0 of a double (15 significant digits)."""
    return "%.15g" % v


def _rround(v):
    """R round() to an integer (half to even)."""
    return str(int(np.round(v)))


def _iqr7(v):
    """R IQR(x, na.rm=TRUE): type-7 quantiles."""
    q1, q3 = _q7(v, [0.25, 0.75], na_rm=True)
    return q3 - q1


def _rmd_check(x, dir, filename, forest, funnel, format):
    """The argument checks of reporter.rma.uni, in R's order, with R's messages."""
    import os
    from .rma_uni import RmaUni
    if not isinstance(x, RmaUni):
        raise TypeError("no applicable method for 'reporter' applied to an object of class \"%s\"" % type(x).__name__)
    if type(x).__name__ in ("RmaLs", "RmaGen", "RmaSelmodel", "RobustRma"):
        raise ValueError("Method not available for objects of class \"%s\"." % {
            "RmaLs": "rma.ls", "RmaGen": "rma.gen", "RmaSelmodel": "rma.uni.selmodel", "RobustRma": "robust.rma"}[type(x).__name__])
    if x.test not in ("z", "knha"):
        raise ValueError("Cannot only use reporter function when test='z' or test='knha'.")
    if not x.weighted:
        raise ValueError("Cannot use reporter function when 'weighted=FALSE'.")
    if getattr(x, "weights", None) is not None:
        raise ValueError("Cannot use reporter function for models with custom weights.")
    if not x.int_only:
        raise ValueError("Cannot currently use reporter function for models with moderators. This will be implemented eventually.")
    if x.k == 1:
        raise ValueError("Cannot use reporter function when k = 1.")
    fm = [f for f in ("html_document", "pdf_document", "word_document") if f.startswith(format)] if isinstance(format, str) else []
    if len(fm) != 1:
        raise ValueError("'arg' should be one of “html_document”, “pdf_document”, “word_document”")
    if dir is not None:
        if not isinstance(dir, str):
            raise ValueError("Argument 'dir' must be a character string.")
        if not os.path.exists(dir):
            raise ValueError("Specified directory does not exist.")
    if filename is not None and not isinstance(filename, str):
        raise ValueError("Argument 'filename' must be a character string.")
    for nm, v in (("forest", forest), ("funnel", funnel)):
        if v is not None and not isinstance(v, (bool, str)):
            raise ValueError("Argument '%s' must be a character string." % nm)
    return fm[0]


def reporter_rmd(x, dir_="<DIR>", filename="rep", format="html_document", digits=None, forest=None, funnel=None,
                 footnotes=False, object_name=None, call="", r_version="4.6.0", metafor_version="5.3.4"):
    """Build the R Markdown text of an analysis report, without writing any file.

    This is the text that :func:`reporter` writes to its ``.rmd`` file: a header, a setup chunk, methods and results
    sections, notes and references. Only the lines are returned, nothing is rendered or saved.

    Parameters
    ----------
    x : RmaUni
        A fitted intercept-only model from :func:`rma_uni` (weighted, ``test`` "z" or "knha").
    dir_ : str, default "<DIR>"
        Directory name written into the document. A directory that is given must exist, as in R.
    filename : str, default "rep"
        File name (without extension) written into the document.
    format : str, default "html_document"
        Output format: "html_document", "pdf_document" or "word_document" (may be abbreviated).
    digits : int, optional
        Digits for the reported numbers. If None, the value stored in ``x`` is used.
    forest, funnel : bool or str, optional
        False leaves out the forest or funnel plot chunk; a string adds those arguments to the plot call.
    footnotes : bool, default False
        Whether to add explanatory footnotes.
    object_name : str, optional
        Name of the model object as shown in the code of the report. If None, the unnamed form is used.
    call : str, default ""
        The model call as text, shown in the report.
    r_version, metafor_version : str
        Version strings written into the report.

    Returns
    -------
    list of str
        The lines of the R Markdown document.

    Raises
    ------
    ValueError
        For the model types and settings that :func:`reporter` refuses (moderators, custom weights, one study, ...).

    See Also
    --------
    reporter

    Examples
    --------
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    >>> res = mf.rma(yi, vi)
    >>> lines = mf.reporter_rmd(res)
    >>> lines[:3]
    ['---', 'output:', '  html_document:']
    >>> isinstance(lines, list) and len(lines) > 20
    True
    """
    from . import uni_methods as U
    from . import bias_tests as B
    from ._print import fmtx1
    # R: refuses before writing text; match.arg() expands an abbreviation.  A directory that was given must exist
    # ("Specified directory does not exist."); the default "<DIR>" is a placeholder and is not checked.
    format = _rmd_check(x, None if dir_ == "<DIR>" else dir_, filename, forest, funnel, format)
    dg = get_digits(getattr(x, "digits", None), digits)
    plot_forest = forest is not False
    args_forest = (", " + forest) if isinstance(forest, str) else ""
    plot_funnel = funnel is not False
    args_funnel = (", " + funnel) if isinstance(funnel, str) else ""
    num_forest, num_funnel = (1, 2) if plot_forest else (None, 1)
    measure = _rmd_measure(x.measure)
    model = x.method if x.method in _REP_FIXED else "RE"
    model_name = {**_REP_FIXED, "RE": "random-effects"}[model]
    # R looks the estimator name up by method; the methods "MP", "CO", "VC" (and "EE", "CE") are not in R's table and
    # come out as "NA" in the text.  R then picks the reference with is.element(), which does know "MP", "CO", "VC".
    tau2_method = _REP_TAU2.get(x.method, "NA")
    meth = {"MP": "PM", "CO": "HE", "VC": "HE"}.get(x.method, x.method)
    tau2_ref = _REP_REF.get((meth, model))
    if x.method in ("GENQM", "PMM"):
        tau2_ref = "[@viechtbauer2021]"
    if x.method == "SJ":
        tau2_ref = "[@sidik2005]"
    if tau2_ref is None and model == "RE":
        # R never assigns tau2.ref for "DLIT" and "SJIT" and stops when it builds the methods text
        raise NameError("object 'tau2.ref' not found")
    qtest_ref = "[@cochran1954]"
    level = _g(100 * (1 - x.level))
    crit = float(stats.norm.isf(x.level / (2 * x.k)))
    infres = U.influence(x)

    def fpval(p, pd=None):
        pd = dg["pval"] if pd is None else pd
        thr = 10.0 ** (-pd)
        return "$p " + (("< " + fmtx1(thr, pd)) if p < thr else ("= " + fmtx1(p, pd))) + "$"

    header = "---\noutput:\n"
    if format == "html_document":
        header += "  html_document:\n    toc: true\n    toc_float:\n      collapsed: false\n"
    if format == "pdf_document":
        header += "  pdf_document:\n    toc: true\n"
    if format == "word_document":
        header += "  word_document\n"
    header += "title: Analysis Report\ntoc-title: Table of Contents\n"
    header += "author: Generated with the reporter() Function of the metafor Package\n"
    header += "bibliography: references.bib\ncsl: apa.csl\ndate: \"`r format(Sys.time(), '%d %B, %Y')`\"\n---\n"
    rsetup = "```{r, setup, include=FALSE}\nlibrary(metafor)\nload('%s/%s.rdata')\n```" % (dir_, filename)

    m = "\n## Methods\n\n"
    if x.measure != "GEN":
        m += "The analysis was carried out using the %s as the outcome measure. " % measure
    m += "A%s%s model was fitted to the data. " % ("n " if model_name == "equal-effects" else " ", model_name)
    if model == "RE":
        m += "The amount of heterogeneity (i.e., $\\tau^2$), was estimated using the %s estimator %s. " % (tau2_method, tau2_ref)
    if model in _REP_FIXED:
        m += "The $Q$-test for heterogeneity %s and the $I^2$ statistic [@higgins2002] are reported. " % qtest_ref
    if model == "RE":
        m += "In addition to the estimate of $\\tau^2$, the $Q$-test for heterogeneity %s and the $I^2$ statistic [@higgins2002] are reported. " % qtest_ref
        m += "In case any amount of heterogeneity is detected (i.e., $\\hat{\\tau}^2 > 0$, regardless of the results of the $Q$-test), a prediction interval for the true outcomes is also provided [@riley2011]. "
    if x.test == "knha":
        m += "Tests and confidence intervals were computed using the Knapp and Hartung method [@knapp2003]. "
    m += "Studentized residuals and Cook's distances are used to examine whether studies may be outliers and/or influential in the context of the model [@viechtbauer2010b]. "
    m += ("Studies with a studentized residual larger than the $100 \\times (1 - %s/(2 \\times k))$th percentile of a standard "
          "normal distribution are considered potential outliers (i.e., using a Bonferroni correction with two-sided "
          "$\\alpha = %s$ for $k$ studies included in the meta-analysis). " % (_g(x.level), _g(x.level)))
    m += "Studies with a Cook's distance larger than the median plus six times the interquartile range of the Cook's distances are considered to be influential."
    m += "[^cook] " if footnotes else " "
    m += "The rank correlation test [@begg1994] and the regression test [@sterne2005], using the standard error of the observed outcomes as predictor, are used to check for funnel plot asymmetry. "
    m += "The analysis was carried out using R (version %s) [@rcore2020] and the **metafor** package (version %s) [@viechtbauer2010a]. " % (r_version, metafor_version)

    yi = np.asarray(x.yi, float)
    beta = float(np.ravel(x.beta)[0])
    fe = model in _REP_FIXED
    r = "\n## Results\n\n"
    r += "A total of $k=%d$ studies were included in the analysis. " % x.k
    r += "The observed %ss ranged from $%s$ to $%s$, " % (measure, fmtx1(float(yi.min()), dg["est"]), fmtx1(float(yi.max()), dg["est"]))
    pos = float(np.mean(yi > 0))
    r += "with the majority of estimates being %s (%s%%). " % (
        "positive" if pos > 0.5 else "negative", _rround(100 * pos) if pos > 0.5 else _rround(100 * float(np.mean(yi < 0))))
    r += "The estimated average %s based on the %s model was %s%s$ " % (
        measure, model_name, "$\\hat{\\theta} = " if fe else "$\\hat{\\mu} = ", fmtx1(beta, dg["est"]))
    r += "(%s%% CI: $%s$ to $%s$). " % (level, fmtx1(float(np.ravel(x.ci_lb)[0]), dg["ci"]), fmtx1(float(np.ravel(x.ci_ub)[0]), dg["ci"]))
    pval = float(np.ravel(x.pval)[0])
    r += "Therefore, the average outcome %s significantly from zero ($%s = %s$, %s). " % (
        "did not differ" if pval > 0.05 else "differed", "z" if x.test == "z" else "t(%d)" % (x.k - 1),
        fmtx1(float(np.ravel(x.zval)[0]), dg["test"]), fpval(pval))
    if plot_forest:
        r += "A forest plot showing the observed outcomes and the estimate based on the %s model is shown in Figure %d.\n\n" % (model_name, num_forest)
        if format == "pdf_document":
            r += "```{r, forestplot, echo=FALSE, fig.align=\"center\", fig.cap=\"Forest plot showing the observed outcomes and the estimate of the %s model\"" % model_name
        if format == "html_document":
            r += "```{r, forestplot, echo=FALSE, fig.align=\"center\", fig.cap=\"Figure %d: Forest plot showing the observed outcomes and the estimate of the %s model\"" % (num_forest, model_name)
        if format == "word_document":
            r += "```{r, forestplot, echo=FALSE, fig.cap=\"Figure %d: Forest plot showing the observed outcomes and the estimate of the %s model\"" % (num_forest, model_name)
        r += ", dev.args=list(pointsize=9)}\npar(family=\"mono\")\npar(mar=c(5,4,1,2))\ntmp <- metafor::forest(x, addpred=TRUE, header=TRUE" + args_forest + ")\n```"
    r += "\n\n"
    QEp = float(x.QEp)
    if QEp > 0.10:
        r += "According to the $Q$-test, there was no significant amount of heterogeneity in the true outcomes "
    if 0.05 < QEp <= 0.10:
        r += "The $Q$-test for heterogeneity was not significant, but some heterogeneity may still be present in the true outcomes "
    if QEp <= 0.05:
        r += "According to the $Q$-test, the true outcomes appear to be heterogeneous "
    r += "($Q(%d) = %s$, %s" % (x.k - 1, fmtx1(float(x.QE), dg["test"]), fpval(QEp))
    tau2 = float(np.ravel(x.tau2)[0])
    if model == "RE":
        r += ", $\\hat{\\tau}^2 = %s$" % fmtx1(tau2, dg["var"])
    r += ", $I^2 = %s$%%). " % fmtx1(float(x.I2), dg["het"])
    if model == "RE" and tau2 > 0:
        pr = U.predict(x)
        pl, pu = float(np.ravel(pr.pi_lb)[0]), float(np.ravel(pr.pi_ub)[0])
        r += "A %s%% prediction interval for the true outcomes is given by $%s$ to $%s$. " % (level, fmtx1(pl, dg["ci"]), fmtx1(pu, dg["ci"]))
        if beta > 0 and pl < 0:
            r += "Hence, although the average outcome is estimated to be positive, in some studies the true outcome may in fact be negative."
        if beta < 0 and pu > 0:
            r += "Hence, although the average outcome is estimated to be negative, in some studies the true outcome may in fact be positive."
        if (beta > 0 and pl > 0) or (beta < 0 and pu < 0):
            r += "Hence, even though there may be some heterogeneity, the true outcomes of the studies are generally in the same direction as the estimated average outcome."
    r += "\n\n"
    slabs = [str(s) for s in np.asarray(x.slab).ravel()]
    large = np.asarray(U.weights(x, na_action="na.omit"), float) / 100 >= 3 / x.k
    if large.any():
        nm = [s for s, b in zip(slabs, large) if b]
        n = len(nm)
        if n == 1:
            r += "One study (%s) had a relatively large weight " % nm[0]
        if n == 2:
            r += "Two studies (%s) had relatively large weights " % "; ".join(nm)
        if n >= 3:
            r += "Several studies (%s) had relatively large weights " % "; ".join(nm)
        r += "compared to the rest of the studies (i.e., $\\mbox{weight} \\ge 3/k$, so a weight at least 3 times as large as having equal weights across studies). "
    inf = infres.inf if hasattr(infres, "inf") else infres
    zi = np.asarray(_inf_col(inf, "rstudent"), float)
    isl = [str(s) for s in np.asarray(_inf_col(inf, "slab")).ravel()] if _inf_has(inf, "slab") else slabs
    abszi = np.abs(zi)
    r += "An examination of the studentized residuals revealed that "
    big = (abszi >= crit) & ~np.isnan(abszi)
    nb = int(big.sum())
    sl = [s for s, b in zip(isl, big) if b]
    if np.all(abszi[~np.isnan(abszi)] < crit):
        r += "none of the studies had a value larger than $\\pm %s$ and hence there was no indication of outliers " % fmtx1(crit, dg["test"])
    if nb == 1:
        r += "one study (%s) had a value larger than $\\pm %s$ and may be a potential outlier " % (sl[0], fmtx1(crit, dg["test"]))
    if nb == 2:
        r += "two studies (%s) had values larger than $\\pm %s$ and may be potential outliers " % ("; ".join(sl), fmtx1(crit, dg["test"]))
    if nb >= 3:
        r += "several studies (%s) had values larger than $\\pm %s$ and may be potential outliers " % ("; ".join(sl), fmtx1(crit, dg["test"]))
    r += "in the context of this model. "
    cd = np.asarray(_inf_col(inf, "cook_d"), float)
    is_infl = cd > np.nanmedian(cd) + 6 * _iqr7(cd)
    is_infl = is_infl & ~np.isnan(cd)
    ni = int(is_infl.sum())
    sl = [s for s, b in zip(isl, is_infl & ~np.isnan(abszi)) if b]
    r += "According to the Cook's distances, "
    if not is_infl.any():
        r += "none of the studies "
    if ni == 1:
        r += "one study (%s) " % sl[0]
    if ni == 2:
        r += "two studies (%s) " % "; ".join(sl)
    if ni >= 3:
        r += "several studies (%s) " % "; ".join(sl)
    r += "could be considered to be overly influential."
    r += "\n\n"
    import warnings as _w
    with _w.catch_warnings():
        _w.simplefilter("ignore")
        rkp = float(B.ranktest(x).pval)
    rgp = float(B.regtest(x).pval)
    if plot_funnel:
        r += "A funnel plot of the estimates is shown in Figure %d. " % num_funnel
    if rkp > 0.05 and rgp > 0.05:
        r += "Neither the rank correlation nor the regression test indicated any funnel plot asymmetry "
        r += "(%s and %s, respectively). " % (fpval(rkp), fpval(rgp))
    if rkp <= 0.05 and rgp <= 0.05:
        r += "Both the rank correlation and the regression test indicated potential funnel plot asymmetry "
        r += "(%s and %s, respectively). " % (fpval(rkp), fpval(rgp))
    if rkp > 0.05 and rgp <= 0.05:
        r += "The regression test indicated funnel plot asymmetry (%s) but not the rank correlation test (%s). " % (fpval(rgp), fpval(rkp))
    if rkp <= 0.05 and rgp > 0.05:
        r += "The rank correlation test indicated funnel plot asymmetry ($%s) but not the regression test (%s). " % (fpval(rkp), fpval(rgp))
    if plot_funnel:
        if format == "pdf_document":
            r += "\n\n```{r, funnelplot, echo=FALSE, fig.align=\"center\", fig.cap=\"Funnel plot\", dev.args=list(pointsize=9)}\npar(mar=c(5,4,2,2))\nmetafor::funnel(x" + args_funnel + ")\n```"
        if format == "html_document":
            r += "\n\n```{r, funnelplot, echo=FALSE, fig.align=\"center\", fig.cap=\"Figure %d: Funnel plot\", dev.args=list(pointsize=9)}\npar(mar=c(5,4,2,2))\nmetafor::funnel(x" % num_funnel + args_funnel + ")\n```"
        if format == "word_document":
            r += "\n\n```{r, funnelplot, echo=FALSE, fig.cap=\"Figure %d: Funnel plot\", dev.args=list(pointsize=9)}\npar(mar=c(5,4,2,2))\nmetafor::funnel(x" % num_funnel + args_funnel + ")\n```"

    n = "\n## Notes\n\n"
    n += "This analysis report was dynamically generated %s with the `reporter()` function of the **metafor** package. " % (
        ("for model object '`%s`'" % object_name) if object_name else "")
    n += "The model call that was used to fit the model was '`%s`'. " % call
    n += "This report provides an illustration of how the results of the model can be reported, but is not a substitute for a careful examination of the results."
    refs = "\n## References\n"
    parts = [header, rsetup, m, r, n, refs]
    if footnotes:
        parts.append("[^cook]: This is a somewhat arbitrary rule, but tends to detect 'spikes' in a plot of the Cook's distances fairly accurately. A better rule may be implemented in the future.")
    # writeLines() ends each element with a newline
    return "".join(p + "\n" for p in parts).split("\n")[:-1]


def _inf_has(inf, name):
    return (name in inf) if isinstance(inf, dict) else hasattr(inf, name)


def _inf_col(inf, name):
    return inf[name] if isinstance(inf, dict) else getattr(inf, name)


def reporter(x, dir=None, filename=None, format="html_document", open=False, digits=None, forest=None, funnel=None,
             footnotes=False, verbose=False, object_name=None, call=None, render=False):
    """Write an R Markdown analysis report for a fitted model.

    The report describes the fitted model, the distribution of the estimates, the pooled estimate, heterogeneity
    tests and statistics, outlier and influence checks, and tests for funnel plot asymmetry, with a forest plot and
    a funnel plot by default. R: ``reporter()``.

    By default this function writes the ``.rmd`` file and returns its path. If R is installed (``Rscript`` on the
    path), ``references.bib`` and ``apa.csl`` are copied from R's metafor installation into the directory, as R does.
    The report loads the saved model and draws the plots with R code, so rendering needs R. With ``render=True`` the
    model is refitted in R from the same data (a warning is given if the refit does not reproduce the estimates), saved as
    ``.rdata``, and ``rmarkdown::render()`` turns the file into html, pdf or docx. The text of the report is always the
    text built here. The saved model is not the Python object and the figures are drawn by R.

    Parameters
    ----------
    x : RmaUni
        A fitted intercept-only model from :func:`rma_uni`, weighted, with ``test`` "z" or "knha" and no custom
        weights.
    dir : str, optional
        Directory for the report; it must exist. If None, the system temporary directory is used.
    filename : str, optional
        File name without extension. If None, "report_" followed by ``object_name`` is used.
    format : str, default "html_document"
        "html_document", "pdf_document" or "word_document" (may be abbreviated).
    open : bool, default False
        Open the rendered report with the system viewer. Needs ``render=True``; otherwise a warning is given.
    digits : int, optional
        Digits for the reported numbers. If None, the value stored in ``x`` is used.
    forest, funnel : bool or str, optional
        False leaves out the plot chunk; a string adds those arguments to the plot call.
    footnotes : bool, default False
        Whether to add explanatory footnotes.
    verbose : bool, default False
        Write the progress messages of R's reporter() to standard error.
    object_name : str, optional
        Name of the model object used in the report and in the default file name.
    call : str, optional
        The model call as text, shown in the report.
    render : bool, default False
        Save the model and render the report with R (needs Rscript with the rmarkdown and metafor packages, plus
        pandoc; pdf also needs LaTeX).

    Returns
    -------
    str
        Path of the ``.rmd`` file, or of the rendered file if ``render=True``.

    Raises
    ------
    ValueError
        If the model has moderators, custom weights, a single study, ``test`` other than "z" or "knha", or if
        ``dir`` does not exist.
    TypeError
        If ``x`` is not an :func:`rma_uni` fit.

    Notes
    -----
    The report is built from fixed text blocks. It illustrates how to report results and does not replace a
    careful look at them. Use :func:`reporter_rmd` to get the text without writing a file.

    See Also
    --------
    reporter_rmd

    Examples
    --------
    The call below would write ``report_res.rmd`` into the directory given by ``dir``, so only the argument
    checks (which stop before anything is written) are run here:

    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28, 0.10]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04, 0.05]
    >>> dat = {"yi": yi, "vi": vi, "g": ["a", "a", "b", "b", "c", "c", "a", "b"]}
    >>> res_mod = mf.rma(yi, vi, mods="~ g", data=dat)
    >>> try:
    ...     mf.reporter(res_mod)
    ... except ValueError as err:
    ...     print(str(err)[:46])
    Cannot currently use reporter function for mod
    """
    import os
    import tempfile
    import warnings
    from .rma_glmm import RmaGlmm
    if isinstance(x, RmaGlmm):
        raise TypeError("no applicable method for 'reporter' applied to an object of class \"c('rma.glmm', 'rma')\"")
    fmt = _rmd_check(x, dir, filename, forest, funnel, format)
    import sys as _sys

    def _msg(text):
        if verbose:
            _sys.stderr.write(text + "\n")

    if render and fmt == "pdf_document" and shutil.which("pdflatex") is None:
        warnings.warn("Cannot detect pdflatex executable. Rendering the pdf is likely to fail.", MetaforWarning, stacklevel=2)
    if dir is None:
        dir = os.path.realpath(tempfile.gettempdir())
    _msg("\nDirectory for generating the report is: %s\n" % dir)
    _msg("Copying references.bib and apa.csl to report directory ...")
    support = _reporter_support_files()
    if support is None:
        if render:
            raise RuntimeError("Could not find 'references.bib' and 'apa.csl' (they ship with R's metafor package); "
                               "install R with metafor, or put the two files into the report directory.")
    else:
        for src in support:
            shutil.copyfile(src, os.path.join(dir, os.path.basename(src)))
    has_name = object_name is not None and "rma(" not in object_name and "rma.uni(" not in object_name
    if not has_name:
        object_name = "res"
    stem = ("report_" + object_name) if filename is None else filename
    if call is None:
        call = str(getattr(x, "call", "") or "")
    lines = reporter_rmd(x, dir_=dir, filename=stem, format=fmt, digits=digits, forest=forest, funnel=funnel,
                         footnotes=footnotes, object_name=object_name if has_name else None, call=call)
    path = os.path.join(dir, stem + ".rmd")
    if render:
        _msg("Saving model object to %s.rdata ..." % stem)
        _reporter_save_model(x, os.path.join(dir, stem + ".rdata"), call)
    _msg("Creating %s.rmd file ..." % stem)
    import builtins
    with builtins.open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    if not render:
        if open:
            warnings.warn("open=True has no effect when render=False (there is no rendered report to open).",
                          MetaforWarning, stacklevel=2)
        return path
    _msg("Rendering %s.rmd file ..." % stem)
    out = _reporter_render(path, fmt, verbose)
    _msg("Generated %s ..." % out)
    tex = os.path.join(dir, stem + ".tex")
    if os.path.exists(tex):
        os.remove(tex)
    if open:
        _msg("Opening report ...\n")
        _reporter_open(out)
    return out


def _rscript():
    import shutil
    return shutil.which("Rscript")


def _run_rscript(code, args=()):
    import subprocess
    r = subprocess.run([_rscript(), "--vanilla", "-e", code, *args], capture_output=True, text=True)
    return r


def _reporter_support_files():
    """The paths of references.bib and apa.csl in an installed R metafor, or None (R copies them with
    system.file("reporter", ..., package="metafor"); this package does not ship them)."""
    import os
    if _rscript() is None:
        return None
    r = _run_rscript('cat(system.file("reporter", "references.bib", package="metafor"), '
                     'system.file("reporter", "apa.csl", package="metafor"), sep="\\n")')
    if r.returncode != 0:
        return None
    files = r.stdout.strip().splitlines()
    if len(files) != 2 or not all(f and os.path.exists(f) for f in files):
        return None
    return files


def _reporter_save_model(x, rdata, call):
    """Refit the model in R from the same data and save it as the .rdata file that the report loads.  The text of the
    report always comes from this package; R is used only for the saved object (needed by the forest and funnel
    chunks).  A warning is given if R's refit does not reproduce the estimates."""
    import warnings
    if _rscript() is None:
        raise RuntimeError("render=True needs R (Rscript) with the 'rmarkdown' and 'metafor' packages installed.")

    def vec(v):
        return "c(" + ",".join("NA" if (isinstance(t, float) and np.isnan(t)) else repr(float(t)) for t in v) + ")"

    def chr_(v):
        return "c(" + ",".join('"%s"' % str(t).replace("\\", "\\\\").replace('"', '\\"') for t in v) + ")"

    fix = bool(getattr(x, "tau2_fix", False))
    code = ["suppressMessages(library(metafor))",
            "x <- rma(yi=%s, vi=%s, slab=%s, measure=\"%s\", method=\"%s\", test=\"%s\", level=%s%s)" % (
                vec(np.asarray(x.yi, float)), vec(np.asarray(x.vi, float)), chr_(np.asarray(x.slab).ravel()),
                x.measure, x.method, x.test, _g(100 * (1 - x.level)), (", tau2=" + repr(float(x.tau2))) if fix else ""),
            "cat('CHECK', format(c(x$beta), digits=17), format(x$tau2, digits=17), '\\n')",
            "save(x, file=\"%s\")" % rdata.replace("\\", "/")]
    r = _run_rscript("\n".join(code))
    if r.returncode != 0:
        raise RuntimeError("Could not save model object to report directory: " + r.stderr.strip().splitlines()[-1])
    chk = [ln for ln in r.stdout.splitlines() if ln.startswith("CHECK")]
    if chk:
        b, t = [float(v) for v in chk[0].split()[1:3]]
        if abs(b - float(np.ravel(x.beta)[0])) > 1e-6 or abs(t - float(np.ravel(x.tau2)[0])) > 1e-6:
            warnings.warn("The model refitted in R (used for the figures) differs from the Python fit: "
                          "beta %.8g against %.8g, tau2 %.8g against %.8g." % (
                              b, float(np.ravel(x.beta)[0]), t, float(np.ravel(x.tau2)[0])), MetaforWarning, stacklevel=3)


def _reporter_render(path, fmt, verbose):
    """rmarkdown::render() in R; returns the path of the rendered file."""
    r = _run_rscript('f <- rmarkdown::render(commandArgs(TRUE)[1], output_format=commandArgs(TRUE)[2], quiet=TRUE); '
                     'cat("RENDERED", normalizePath(f), sep="\\t")', [path, fmt])
    if r.returncode != 0:
        raise RuntimeError("Rendering the report failed:\n" + r.stderr.strip()[-2000:])
    out = [ln for ln in r.stdout.splitlines() if ln.startswith("RENDERED")]
    if not out:
        raise RuntimeError("Rendering the report failed: no output file was reported.")
    return out[-1].split("\t", 1)[1]


def _reporter_open(path):
    import os
    import subprocess
    import sys
    if os.name == "nt":
        os.startfile(path)  # type: ignore[attr-defined]
    else:
        subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", path], check=False)
