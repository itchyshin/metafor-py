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
import warnings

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


# ---- printed text of emmeans objects (R: print.summary_emm, str.emmGrid) --------------------------------------------

def _r_fmt_real(xs, digits=7, nsmall=0, sci=True):
    """R's ``format()`` of a numeric vector: one common number of decimals, ``digits`` significant digits at most."""
    xs = [float(z) for z in np.atleast_1d(np.asarray(xs, dtype=float))]
    fin = [z for z in xs if np.isfinite(z)]
    if not fin:
        return ["NA" if np.isnan(z) else ("Inf" if z > 0 else "-Inf") for z in xs]
    mxsl, rgt, mxsig, kmax = 1, 0, 1, 0
    for z in fin:
        if z == 0:
            sig, kp = 1, 0
        else:
            mant, e = ("%.*e" % (max(digits, 1) - 1, abs(z))).split("e")
            kp = int(e)
            sig = len(mant.replace(".", "").rstrip("0")) or 1
        mxsl = max(mxsl, (1 if z < 0 else 0) + (kp + 1 if kp >= 0 else 1))      # R: the sign counts per element
        rgt = max(rgt, max(0, sig - kp - 1))
        mxsig = max(mxsig, sig)
        kmax = max(kmax, abs(kp))
    neg = 1 if any(z < 0 for z in fin) else 0
    rgt = max(rgt, nsmall)
    wf = mxsl + (rgt + 1 if rgt > 0 else 0)
    we = neg + (mxsig + 1 if mxsig > 1 else mxsig) + (5 if kmax >= 100 else 4)
    out = []
    for z in xs:
        if np.isnan(z):
            out.append("NA")
        elif np.isinf(z):
            out.append("Inf" if z > 0 else "-Inf")
        elif wf <= we or not sci:
            out.append("%.*f" % (rgt, z))
        else:
            m, e = ("%.*e" % (mxsig - 1, z)).split("e")
            out.append("%se%s%02d" % (m, e[0], abs(int(e))) if kmax < 100 else "%se%s%03d" % (m, e[0], abs(int(e))))
    return out


def _r_zapsmall(x, digits=7):
    x = np.asarray(x, dtype=float)
    ok = ~np.isnan(x)
    if not ok.any():
        return x
    mx = np.max(np.abs(x[ok]))
    if not mx > 0:
        return x
    # R >= 4.4: round(x, digits - log10(mx)); round() takes floor(digits + 0.5) of a non-integer digits
    d = max(0, int(np.floor(digits - np.log10(mx) + 0.5))) if np.isfinite(mx) else 0
    return np.round(x, d)


def _r_signif(x, d):
    x = np.asarray(x, dtype=float)
    out = x.copy()
    for i, z in enumerate(x):
        if np.isfinite(z) and z != 0:
            out[i] = float("%.*e" % (d - 1, z))
    return out


def _opt_dig(x):
    x = np.asarray(x, dtype=float)
    if np.any(np.isnan(x)):
        return 3
    with np.errstate(all="ignore"):
        z = np.array([x.min(), x.max()]) / np.max(np.abs(x))
        dz = _r_zapsmall(np.array([z[1] - z[0], z[0], z[1]]), 8)[0]
        zz = np.round(1.51 - np.log10(dz)) if dz > 0 else np.inf
    if not np.isfinite(zz):
        zz = 3
    return int(max(zz, 3))


def _r_label(z):
    return z if isinstance(z, str) else "%.15g" % z


def _r_aschar(z):
    """R's as.character() of a number (15 significant digits, fixed or scientific whichever is shorter)."""
    return z if isinstance(z, str) else _r_fmt_real([float(z) + 0.0], 15)[0]


class EmmTable(dict):
    """Result of an emmeans, pairs, contrast, test or joint_tests call: a dict of columns (as before) that prints as
    R prints the summary (table, then the footnotes in :attr:`mesg`)."""

    def __init__(self, data=(), est_name=None, mesg=(), factor_cols=(), by=()):
        super().__init__(data)
        self.by = list(by)
        self.nan_cells = set()
        self.by_levels = {}
        self.est_name = est_name
        self.mesg = list(mesg)
        self.factor_cols = set(factor_cols)

    def __str__(self):
        return _emm_print(self)

    __repr__ = __str__

    def joint_tests(self, by=None):
        """Joint tests of the model terms for the means in this table (R: ``emmeans::joint_tests(emmeans(grid, spec), by = )``)."""
        src = getattr(self, "_jt_src", None)
        if src is None:
            raise AttributeError("joint_tests is only available for a table made by an emmeans() call")
        parent, vars_, L = src
        import copy
        prg = parent._refgrid()
        n = len(L)
        idx, stride = {}, 1
        for v in vars_:
            sz = len(prg["levels"][v])
            idx[v] = (np.arange(n) // stride) % sz
            stride *= sz
        px = copy.copy(parent)
        px._rg = {"levels": {v: list(prg["levels"][v]) for v in vars_} if vars_ else {"1": [1]}, "idx": idx,
                  "linfct": np.asarray(L), "n": n, "vars": list(vars_),
                  "kind": {v: prg["kind"].get(v, "factor") for v in vars_}}
        try:
            return EmmGrid.joint_tests(px, by)
        except _SingularJoint:
            raise ValueError("numbers of columns of arguments do not match") from None


def _emm_print(t):
    cols = list(t)
    num, text = {}, {}
    for c in cols:
        v = np.atleast_1d(np.asarray(t[c]))
        if v.dtype.kind in "fiu" and c not in t.factor_cols:
            num[c] = v.astype(float)
        else:
            text[c] = [_r_label(z.item() if hasattr(z, "item") else z) for z in v.tolist()]
    just = {c: "R" if c in num else "L" for c in cols}
    num0 = {c: num[c].copy() for c in num}
    for c in num:
        num[c] = _r_zapsmall(num[c])
    if "df" in num:
        num["df"] = np.round(num["df"], 2)
    cell = dict(text)
    for nm in ("t.ratio", "z.ratio", "F.ratio", "T.square"):
        if nm in num:
            cell[nm] = _r_fmt_real(np.round(num.pop(nm), 3), 7, nsmall=3, sci=False)
            cell[nm] = ["NaN" if (nm, i) in t.nan_cells else z for i, z in enumerate(cell[nm])]
    if "p.value" in num:
        p = num.pop("p.value")
        f = _r_fmt_real(np.round(p, 4), 7, nsmall=4, sci=False)
        cell["p.value"] = ["NA" if np.isnan(a) else ("<0.0001" if a < 1e-4 else b) for a, b in zip(p, f)]
    est_n = t.est_name
    digits = 7
    if est_n in num:
        est = num[est_n]
        if "SE" in num:
            num["SE"] = _r_signif(num["SE"], 3)
            se = num["SE"]
            digits = max(_opt_dig(np.array([e - 2 * s, e, e + 2 * s])) for e, s in zip(est, se))
        else:
            lw = [c for c in num if c.startswith("lower.")]
            up = [c for c in num if c.startswith("upper.")]
            if lw and up:
                digits = max(_opt_dig(np.array([a, b, c_])) for a, b, c_ in zip(num[lw[0]], est, num[up[0]]))
        if np.any(np.isnan(est)):
            f = _r_fmt_real(est, digits)
            cell[est_n] = ["nonEst" if np.isnan(a) else b for a, b in zip(est, f)]
            del num[est_n]
    for c in num:
        cell[c] = _r_fmt_real(num[c], digits)
    nrow = len(next(iter(cell.values()))) if cell else 0
    width = {c: max([len(c)] + [len(z) for z in cell[c]]) for c in cols}
    heads = {c: (c.ljust(width[c]) if just[c] == "L" else c.rjust(width[c])) for c in cols}
    body = {c: [z.ljust(width[c]) if just[c] == "L" else z.rjust(width[c]) for z in cell[c]] for c in cols}
    by = [c for c in t.by if c in cols]
    show = [c for c in cols if c not in by]

    def block(rows, cs):
        out, i = [], 0
        while i < len(cs):
            j, tot = i, 0
            while j < len(cs) and (j == i or tot + width[cs[j]] + 1 <= 80):
                tot += width[cs[j]] + 1
                j += 1
            blk = cs[i:j]
            out.append("".join(" " + heads[c] for c in blk))
            for r in rows:
                out.append("".join(" " + body[c][r] for c in blk))
            i = j
        return out

    lines = []
    if not by:
        lines.extend(block(range(nrow), cols))
    else:
        keys = []
        for c in by:
            if c in num0:
                keys.append(list(num0[c]))
            else:
                seen = {z: i for i, z in enumerate(t.by_levels[c])} if c in t.by_levels else {}
                keys.append([seen.setdefault(z, len(seen)) for z in text[c]])
        ordr = sorted(range(nrow), key=lambda r: tuple(k[r] for k in reversed(keys)))
        def byval(c, r):
            if c in num0:
                return cell[c][r].strip().rjust(max(len(z.strip()) for z in cell[c]))
            return cell[c][r]
        lab = {r: ", ".join("%s = %s" % (c, byval(c, r)) for c in by) for r in ordr}
        done = []
        for r in ordr:
            if lab[r] not in done:
                done.append(lab[r])
        for lb in done:
            rows = [r for r in ordr if lab[r] == lb]
            lines.append(lb + ":")
            lines.extend(block(rows, show))
            lines.append("")
        lines.pop()
    lines.append("")
    for m in dict.fromkeys(t.mesg):
        lines.extend((m + " ").split("\n"))
    return "\n".join(lines)


def _adj_pmatch(adjust, table):
    """R's pmatch(): an exact match, else a unique partial match, else None."""
    if adjust in table:
        return adjust
    hit = [z for z in table if z.startswith(adjust)]
    return hit[0] if len(hit) == 1 and adjust != "" else None


_P_ADJ = ("holm", "hochberg", "hommel", "bonferroni", "BH", "BY", "fdr", "none")


def _emm_adjust(adjust):
    """The p value adjustment as emmeans resolves it (lower case, partial matching), or R's error."""
    a = str(adjust).lower()
    if a in ("bh", "by"):
        a = a.upper()
    k = _adj_pmatch(a, ("sidak", "tukey", "scheffe", "dunnettx", "mvt") + _P_ADJ)
    if k is None:
        raise ValueError("Adjust method '%s' is not recognized or not valid" % a)
    return k


def _emm_type(type):
    """R's .validate.type(): partial matching, the first type (link) when nothing matches; -> "link" or "response"."""
    k = _adj_pmatch(str(type), ("link", "lp", "linear", "response", "mu", "unlink")) if type is not None else None
    return "response" if k in ("response", "mu", "unlink") else "link"


def _padj_msg(adjust, fam, n, rank):
    """The 'P value adjustment' footnote of emmeans:::.adj.p.value (None when R prints none)."""
    if n == 1 and adjust != "scheffe":
        adjust = "none"
    chk = {"none": 1, "tukey": 2, "scheffe": 3}.get(adjust, 99)
    ragged = adjust in ("mvt",) or adjust in _P_ADJ and adjust != "none"
    fs = (1 + np.sqrt(1 + 8 * n)) / 2 if ragged else fam
    if not (chk > 1 and not (fs < 3 and chk < 10)):
        return None
    if adjust == "tukey":
        xtra = "for comparing a family of %s estimates" % ("%.15g" % fs)
    elif adjust == "scheffe":
        xtra = "with rank %d" % rank
    else:
        xtra = "for %d tests" % n
    return "P value adjustment: %s method %s" % (adjust, xtra)


def _ci_adjust(adjust):
    """The adjustment that .adj.critval uses for the confidence limits (no match -> bonferroni)."""
    k = _adj_pmatch(str(adjust).lower(), ("sidak", "tukey", "scheffe", "dunnettx", "mvt", "bonferroni", "none"))
    return "bonferroni" if k is None else k


def _ci_msg(adjust, fam, n, rank):
    adjust = _ci_adjust(adjust)
    if n == 1 and adjust != "scheffe":
        adjust = "none"
    chk = {"none": 1, "tukey": 2, "scheffe": 3}.get(adjust, 99)
    if not (chk > 1 and not (fam < 3 and chk < 10)):
        return None
    if adjust == "tukey":
        xtra = "for comparing a family of %d estimates" % fam
    elif adjust == "scheffe":
        xtra = "with rank %d" % rank
    else:
        xtra = "for %d estimates" % n
    return "Conf-level adjustment: %s method %s" % (adjust, xtra)


def _joint_mesg(notes):
    m = []
    if any(z in (" d", " d e") for z in notes):
        m.append("d: df1 reduced due to linear dependence")
    if any(z in ("   e", " d e") for z in notes):
        m.append("e: df1 reduced due to non-estimability")
    return m


_EMMC = ("consec", "del.eff", "dunnett", "eff", "helmert", "identity", "mean_chg", "nrmlz", "opoly", "pairwise", "poly",
         "revpairwise", "trt.vs.ctrl", "trt.vs.ctrl1", "trt.vs.ctrlk", "tukey", "wtcon")



class _NewLevels(ValueError):
    pass


_SPEC = object()      # default of the by argument of pairs() and contrast(): the by variables of the spec


class EmmGrid:
    """Reference grid for estimated marginal means, as returned by :func:`emmprep`.

    It holds the model coefficients, their variance-covariance matrix, the degrees of freedom, the residual
    standard deviation ``sigma``, the link transformation, the model formula and the data. The reference grid
    itself (all combinations of the factor levels, covariates at their means or at the values in ``at``) is
    available as :attr:`levels` and :attr:`linfct`. The method :meth:`emmeans` computes estimated marginal means
    (by default with equal weights over the levels of the other factors, see ``weights``); :meth:`pairs`, :meth:`contrast`, :meth:`test`,
    :meth:`joint_tests` and :meth:`regrid` work on them as in the emmeans package, also within by variables
    (a ``|`` in the specification). Bias adjustment and trend estimation are not available.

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
    levels : dict
        The levels (factors) or values (covariates) of each variable of the reference grid.
    linfct : numpy.ndarray
        The linear functions (model matrix rows) of the reference grid, first variable varying fastest.

    See Also
    --------
    emmprep
    """

    class_name = "emmGrid"

    def __init__(self, bhat, V, df, sigma, tran, formula, data, names, at=None, cov_reduce=None):
        self.bhat, self.V, self.df, self.sigma, self.tran = bhat, V, df, sigma, tran
        self.formula, self.data, self.names = formula, data, names
        self._at = dict(at) if at else {}
        self._cov_reduce = cov_reduce
        self._rg = None

    @property
    def dfargs(self):
        return self.df

    # ---- the reference grid (R: emmeans::qdrg() / ref_grid) -----------------------------------------------------
    def _refgrid(self):
        if self._rg is not None:
            return self._rg
        from .reshape import Factor
        from .formula_utils import model_matrix
        data, rhs = self.data, self.formula
        names = []
        for tok in re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", rhs.replace("~", " ")):
            if tok in data and tok not in names:
                names.append(tok)
        levels, kind, full = {}, {}, {}
        for v in names:
            col = data[v]
            wrapped = re.search(r"(?:factor|as\.factor|ordered)\(\s*%s\s*\)" % re.escape(v), rhs) is not None
            isfac = wrapped or hasattr(col, "levels") or np.asarray(col).dtype.kind in "OUS"
            if isfac:
                if hasattr(col, "levels"):
                    present = set(np.asarray(col.values if hasattr(col, "values") else col, dtype=object).tolist())
                    lv = [z for z in col.levels if z in present]
                    full[v] = (list(col.levels), bool(getattr(col, "ordered", False)))
                elif wrapped and np.asarray(col).dtype.kind in "iuf":
                    arr = np.asarray(col, dtype=float if np.asarray(col).dtype.kind == "f" else None)
                    lv = np.unique(arr[~np.isnan(arr)] if arr.dtype.kind == "f" else arr).tolist()
                else:
                    from .reshape import _ckey
                    lv = sorted(set(np.asarray(col, dtype=object).tolist()), key=_ckey)
                    full[v] = (list(lv), False)        # coding order = the model's (R's locale order)
                if v in self._at:
                    lv = list(np.atleast_1d(self._at[v]).tolist())
                    if v in full:
                        new = [z for z in lv if z not in full[v][0]]
                        if new:
                            raise _NewLevels("factor %s has new levels %s" % (v, ", ".join(_r_label(z) for z in new)))
                kind[v] = "wrapped" if (wrapped and v not in full) else "factor"
            else:
                if v in self._at:
                    lv = [float(z) for z in np.atleast_1d(self._at[v])]
                else:
                    x = np.asarray(col, dtype=float)
                    x = x[~np.isnan(x)]
                    red = np.mean if self._cov_reduce is None else self._cov_reduce
                    lv = [float(z) for z in np.atleast_1d(red(x))]
                kind[v] = "num"
            levels[v] = lv
        sizes = [len(levels[v]) for v in names]
        n = int(np.prod(sizes)) if sizes else 1
        idx, stride = {}, 1
        for v, s in zip(names, sizes):
            idx[v] = (np.arange(n) // stride) % s
            stride *= s
        frame = {}
        for v in names:
            vals = [levels[v][j] for j in idx[v]]
            if kind[v] == "factor":
                frame[v] = Factor(np.array(vals, dtype=object), full[v][0], full[v][1])
            else:
                frame[v] = np.array(vals)
        X, _ = model_matrix(rhs, frame, n)
        lev = dict(levels) if names else {"1": [1]}
        self._rg = {"levels": lev, "idx": idx, "linfct": np.asarray(X, dtype=float), "n": n, "vars": names, "kind": kind}
        return self._rg

    @property
    def levels(self):
        return self._refgrid()["levels"]

    @property
    def linfct(self):
        return self._refgrid()["linfct"]

    # ---- printed text ----------------------------------------------------------------------------------------------
    def _link_name(self):
        return self.tran

    def _con_link_name(self):
        """Link name of a contrast of the means (the logit becomes the log odds ratio)."""
        return {"logit": "log odds ratio"}.get(self.tran, self.tran)

    def __str__(self):
        """R's ``show()`` of a reference grid: the variables with their levels and the transformation."""
        def showlevs(x):
            x = list(x)
            if len(x) > 9:
                return ", ".join([_r_label(z) for z in x[:9]] + ["..."] + [_r_label(x[-1])])
            if x and all(isinstance(z, (int, float, np.integer, np.floating)) for z in x):
                lab = _r_fmt_real(x, 5)
                lab = [z.rjust(max(len(q) for q in lab)) for z in lab]
            else:
                lab = [_r_label(z) for z in x]
            return ", ".join(lab)
        rg = self._refgrid()
        out = ["'emmGrid' object with variables:"]
        for v in rg["levels"]:
            out.append("    %s = %s" % (v, showlevs(rg["levels"][v])))
        if self.tran is not None:
            out.append("Transformation: \u201c%s\u201d " % self._link_name())
        return "\n".join(out)

    __repr__ = __str__

    def summary(self, level=0.95):
        """Predictions at every row of the reference grid (R: ``summary(grid)``, which is also what ``print(grid)`` shows)."""
        rg = self._refgrid()
        L = rg["linfct"]
        est = L @ self._bvec()
        se = np.sqrt(np.einsum("ij,jk,ik->i", L, self.V, L))
        out = {}
        for v in rg["vars"]:
            out[v] = [rg["levels"][v][j] for j in rg["idx"][v]]
        if not rg["vars"]:
            out["1"] = [1.0]
        out["prediction"] = est
        out["SE"] = se
        out["df"] = np.full(len(est), self.df)
        mesg = ["Results are given on the %s (not the response) scale." % self._link_name()] if self.tran else []
        return EmmTable(out, "prediction", mesg, self._fcols(rg["vars"]))

    def _avgd(self, vars_):
        return [v for v, lv in self._refgrid()["levels"].items() if len(lv) > 1 and v not in vars_ and v != "1"]

    def _avgd_mesg(self, vars_):
        a = self._avgd(vars_)
        return ["Results are averaged over the levels of: %s" % ", ".join(a)] if a else []

    def _fcols(self, vars_):
        kind = self._refgrid()["kind"]
        return [v for v in vars_ if kind.get(v) == "factor"]

    # ---- marginal means ------------------------------------------------------------------------------------------
    def _spec(self, spec, by=None, add=True):
        """-> (all variables in grid order, by variables) of an emmeans spec; ``by`` adds to a ``|`` of the spec."""
        rg = self._refgrid()
        s = "1" if spec is None else str(spec).strip().lstrip("~").strip()
        fby = []
        if "|" in s:
            s, bs = s.split("|", 1)
            fby = re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", bs)
        pri = [] if s.strip() in ("1", "") else re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", s)
        extra = [by] if isinstance(by, str) else list(by or [])
        vars_ = list(dict.fromkeys(pri + fby))
        by_ = list(dict.fromkeys([v for v in fby if v not in pri] + extra)) if add else None
        for v in vars_ + (by_ or []):
            if v not in rg["levels"]:
                raise ValueError("No variable named %s in the reference grid" % v)
        if add:
            vars_ = list(dict.fromkeys(vars_ + by_))
        return vars_, by_ if add else fby

    def _wgt(self):
        """R: the column ``.wgt.`` of the grid, the number of rows of the data with the factor levels of each grid row."""
        rg = self._refgrid()
        if "wgt" not in rg:
            w = np.ones(rg["n"])
            facs = [v for v in rg["vars"] if rg["kind"][v] != "num"]
            if facs:
                cols = [self.data[v] for v in facs]
                rows = list(zip(*[np.asarray(c.values if hasattr(c, "levels") else c, dtype=object).tolist() for c in cols]))
                w = np.array([float(rows.count(tuple(rg["levels"][v][rg["idx"][v][i]] for v in facs)))
                              for i in range(rg["n"])])
            rg["wgt"] = w
        return rg["wgt"]

    def _avg_weights(self, vars_, weights):
        """The weight of every grid row in the marginal means over ``vars_`` (R: the ``weights`` argument of emmeans());
        None for equal weights."""
        rg = self._refgrid()
        avgd = EmmGrid._avgd(self, vars_)
        if weights is None or not avgd:       # R looks at 'weights' only when there is something to average over
            return None
        idx = [rg["idx"][v] for v in avgd]    # the combinations of the averaged variables, first one varying fastest
        dims = [len(rg["levels"][v]) for v in avgd]
        cell = np.ravel_multi_index(idx, dims, order="F")
        if isinstance(weights, str):
            opts = ["equal", "proportional", "outer", "cells", "flat"]
            hit = [o for o in opts + ["show.levels", "invalid"] if o.startswith(weights)] if weights else []
            if len(hit) != 1 or hit[0] == "invalid":
                raise ValueError("Invalid 'weights' option: '%s'" % weights)
            if hit[0] == "show.levels":
                raise NotImplementedError("weights='show.levels' is only for emmeans(), which lists the averaged levels.")
            if hit[0] == "equal":
                return None
            wgt = self._wgt()
            if hit[0] in ("cells", "flat"):   # R: these two use the column as it is
                return wgt if hit[0] == "cells" else (wgt > 0).astype(float)
            if np.all(wgt == 0):
                wgt = wgt + 1
            w = np.bincount(cell, wgt, int(np.prod(dims)))
            if hit[0] == "outer":
                tab, N = w.reshape(dims, order="F"), w.sum()
                w = np.array(N)
                for d in range(len(dims)):
                    w = np.multiply.outer(w, tab.sum(axis=tuple(j for j in range(len(dims)) if j != d)) / N)
                w = w.ravel(order="F")
        else:
            w = np.atleast_1d(np.asarray(weights, dtype=float))
            if w.ndim == 2:                   # a matrix: one row for each marginal mean, used in turn (see _emm())
                return w
            if w.ndim > 2 or w.shape[-1] != int(np.prod(dims)):
                raise ValueError("Nonconforming number of weights -- need %d" % int(np.prod(dims)))
        if w.sum() <= 1e-08:                  # R: the sum becomes NA
            w = np.full(len(w), np.nan)
        return w[cell]

    def _emm(self, spec, by=None, weights=None):
        """-> (variable names, [level tuple per row], L matrix, by variables) for the marginal means over ``spec``."""
        import itertools
        rg = self._refgrid()
        vars_, by_ = self._spec(spec, by)
        w = self._avg_weights(vars_, weights)
        order = None
        if w is not None and w.ndim == 2:     # the averaged combination of every grid row, first variable fastest
            avgd = EmmGrid._avgd(self, vars_)
            order = np.ravel_multi_index([rg["idx"][v] for v in avgd], [len(rg["levels"][v]) for v in avgd], order="F")
        sizes = [len(rg["levels"][v]) for v in vars_]
        keys, L = [], []
        for combo in itertools.product(*[range(z) for z in reversed(sizes)]):
            combo = combo[::-1]
            m = np.ones(rg["n"], dtype=bool)
            for v, j in zip(vars_, combo):
                m &= rg["idx"][v] == j
            if w is None:
                L.append(rg["linfct"][m].mean(axis=0))
            elif order is not None:          # R: sweep(linfct, 1, weights[i, ] / sum(weights[i, ]), "*")
                rows = np.flatnonzero(m)
                X = rg["linfct"][rows[np.argsort(order[rows], kind="stable")]]
                wi = w[len(L) % len(w)]
                n = len(rows)
                if len(wi) > n:
                    warnings.warn("STATS is longer than the extent of 'dim(x)[MARGIN]'", MetaforWarning)
                elif n % len(wi):
                    warnings.warn("STATS does not recycle exactly across MARGIN", MetaforWarning)
                with np.errstate(divide="ignore", invalid="ignore"):
                    # R fills the whole (rows x coefficients) array with the recycled weights, column after column
                    W = np.resize(wi / wi.sum(), X.size).reshape(X.shape, order="F")
                    L.append((W * X).sum(axis=0))
            else:
                wm = w[m]
                with np.errstate(divide="ignore", invalid="ignore"):   # a mean over empty cells only is NaN, as in R
                    L.append((wm[:, None] * rg["linfct"][m]).sum(axis=0) / wm.sum())
            keys.append(tuple(rg["levels"][v][j] for v, j in zip(vars_, combo)))
        return vars_, keys, np.array(L), by_

    @staticmethod
    def _groups(vars_, by_, keys):
        """Row indices of each by group (in order of first appearance); one group when there are no by variables."""
        bi = [vars_.index(v) for v in by_]
        order = {}
        for r, k in enumerate(keys):
            order.setdefault(tuple(k[i] for i in bi), []).append(r)
        return list(order.values())

    def _crit(self, level):
        from scipy import stats
        if not np.isfinite(self.df):
            return stats.norm.isf((1 - level) / 2)
        return _qt_exact((1 - level) / 2, self.df, lower_tail=False)

    def _bvec(self):
        return np.array([self.bhat[n] for n in self.names])

    def _link(self):
        if self.tran == "log":
            return np.exp, np.exp
        if self.tran == "logit":
            f = lambda z: 1 / (1 + np.exp(-z))  # noqa: E731
            return f, lambda z: f(z) * (1 - f(z))
        if self.tran == "probit":
            from scipy import stats
            return stats.norm.cdf, stats.norm.pdf
        if self.tran == "sqrt":
            return (lambda z: np.maximum(z, 0) ** 2), (lambda z: 2 * np.maximum(z, 0))
        return None

    def emmeans(self, spec="1", type="link", level=0.95, by=None, at=None, weights=None):
        """Estimated marginal means from the reference grid.

        Parameters
        ----------
        spec : str, default "1"
            The factor(s) or covariate(s) to compute means for, e.g. ``"alloc"`` or ``"~ g * h"`` (the first variable
            varies fastest); ``"1"`` gives the overall mean.
        type : {"link", "response"}, default "link"
            "link" gives results on the model scale; "response" back-transforms them (for log or logit).
        level : float, default 0.95
            Confidence level.
        by : str or list of str, optional
            By variables (added to those after a ``|`` in ``spec``): the table is printed in one block per by group.
        at : optional
            Accepted and ignored, as in R: ``emmeans()`` of an existing reference grid does not use ``at`` (set it in
            ``emmprep(..., at = )`` instead).
        weights : {"equal", "proportional", "outer", "cells", "flat", "show.levels"} or array_like, optional
            Weights for averaging over the other variables of the grid, as in R: equal weights (the default); weights
            proportional to the frequencies of the averaged factor combinations in the data, or to the products of
            their one-way frequencies ("outer"); the frequencies of the cells themselves; equal weights for the cells
            that are not empty ("flat"); or one number per combination (first variable varying fastest), or a matrix
            of such numbers with one row for each marginal mean (a matrix of another width is recycled with a
            warning, as R's sweep() does). "show.levels" returns the averaged factor combinations instead.

        Returns
        -------
        dict
            Column name to values: the grouping variable(s), ``emmean`` (or ``response``), ``SE``, ``df`` and the
            confidence limits (``lower.CL``/``upper.CL``, or ``asymp.LCL``/``asymp.UCL`` for z-tests).
        """
        if isinstance(weights, str) and weights and "show.levels".startswith(weights):
            rg = self._refgrid()
            avgd = EmmGrid._avgd(self, self._spec(spec, by)[0])
            if avgd:                          # R: prints a line and returns expand.grid() of the averaged levels
                import itertools
                print("emmeans are obtained by averaging over these factor combinations")
                combos = [c[::-1] for c in itertools.product(*[rg["levels"][v] for v in reversed(avgd)])]
                return {v: [c[i] for c in combos] for i, v in enumerate(avgd)}
        vars_, keys, L, by_ = self._emm(spec, by, weights)
        type = _emm_type(type)
        b = self._bvec()
        est = L @ b
        se = np.sqrt(np.einsum("ij,jk,ik->i", L, self.V, L))
        dfv = self.df
        crit = self._crit(level)
        lo, hi = est - crit * se, est + crit * se
        label = "emmean"
        lk = self._link()
        if type == "response" and lk is not None:
            label = "response"
            f, d = lk
            se, lo, hi, est = d(est) * se, f(lo), f(hi), f(est)
        out = {v: [k[i] for k in keys] for i, v in enumerate(vars_)}
        if not vars_:
            out["1"] = ["overall"] * len(est)
        out[label] = est
        out["SE"] = se
        out["df"] = np.full(len(est), dfv)
        lo_n, hi_n = ("asymp.LCL", "asymp.UCL") if not np.isfinite(dfv) else ("lower.CL", "upper.CL")
        out[lo_n], out[hi_n] = lo, hi
        inv = label == "response"
        mesg = self._avgd_mesg(vars_)
        if lk is not None and not inv:
            mesg.append("Results are given on the %s (not the response) scale." % self._link_name())
        mesg.append("Confidence level used: %s" % ("%.15g" % level))
        if inv:
            mesg.append("Intervals are back-transformed from the %s scale" % self._link_name())
        tab = EmmTable(out, label, mesg, self._fcols(vars_), by_)
        tab._jt_src = (self, list(vars_), L)
        return tab

    def _pvalue(self, stat):
        from scipy import stats
        stat = np.abs(np.asarray(stat, dtype=float))
        if np.isfinite(self.df):
            return 2 * stats.t.sf(stat, self.df)
        return 2 * stats.norm.sf(stat)

    def test(self, spec="1", null=0, joint=False, pairs=False, by=None, adjust=None, type="link",
             weights=None):
        """Tests of the marginal means against ``null`` (R: ``test(emmeans(grid, spec), null, adjust, type)``).

        ``null`` is on the model (link) scale; with ``type="response"`` the means are back-transformed (the column
        ``null`` then shows the back-transformed value) and the tests are still done on the model scale. ``adjust``
        is the p value adjustment within each by group (default "none"; "tukey" becomes "sidak", as in R).
        With ``joint=True`` one joint F (or chi-square) test that all the means are equal to ``null`` (0), or, with
        ``pairs=True``, that all pairwise differences are 0 (R: ``test(pairs(emm), joint = TRUE)``).
        ``weights`` as in :meth:`emmeans`.
        """
        vars_, keys, L, by_ = self._emm(spec, by, weights)
        if joint:
            return self._joint_by(vars_, keys, L, by_, pairs)
        type = _emm_type(type)
        adjust = "none" if adjust is None else _emm_adjust(adjust)
        if adjust == "mvt":
            raise NotImplementedError("p value adjustment 'mvt' is not implemented (R's values are random).")
        if adjust == "tukey":                  # R: "tukey" is only appropriate for one set of pairwise comparisons
            adjust = "sidak"
        b = self._bvec()
        est = L @ b
        se = np.sqrt(np.einsum("ij,jk,ik->i", L, self.V, L))
        with np.errstate(all="ignore"):
            stat = (est - null) / se
        p = np.empty(len(est))
        fam = rank = 1
        for g in self._groups(vars_, by_, keys):
            rank = int(np.linalg.matrix_rank(L[g]))
            fam = len(g)
            p[g] = _padjust(self._pvalue(stat[g]), adjust, stat[g], self.df, fam, rank)
        label, nullv = "emmean", float(null)
        lk = self._link()
        if type == "response" and lk is not None:
            f, d = lk
            label = "response"
            se, est = d(est) * se, f(est)
            nullv = float(f(np.float64(null)))
        out = {v: [k[i] for k in keys] for i, v in enumerate(vars_)}
        if not vars_:
            out["1"] = ["overall"] * len(est)
        out[label] = est
        out["SE"] = se
        out["df"] = np.full(len(est), self.df)
        if nullv != 0:
            out["null"] = np.full(len(est), nullv)
        out["z.ratio" if not np.isfinite(self.df) else "t.ratio"] = stat
        out["p.value"] = p
        mesg = self._avgd_mesg(vars_)
        if self.tran is not None and label == "emmean":
            mesg.append("Results are given on the %s (not the response) scale." % self._link_name())
        m = _padj_msg(adjust, fam, fam, rank)
        if m:
            mesg.append(m)
        if label == "response":
            mesg.append("Tests are performed on the %s scale" % self._link_name())
        return EmmTable(out, label, mesg, self._fcols(vars_), by_)

    def _joint_by(self, vars_, keys, L, by_, pairs):
        """Joint test(s) that all means (or all pairwise differences) are 0, one row per by group."""
        if not by_:
            return self._joint(_emm_pairwise(len(keys))[0] @ L if pairs else L)
        rows = []
        for g in self._groups(vars_, by_, keys):
            Lg = L[g]
            if pairs:
                Lg = _emm_pairwise(len(g))[0] @ Lg
            rows.append((g[0], self._joint_core(Lg)))
        bi = [vars_.index(v) for v in by_]
        out = {v: [keys[r][vars_.index(v)] for r, _ in rows] for v in by_}
        out["df1"] = [float(c[0]) for _, c in rows]
        out["df2"] = [c[1] for _, c in rows]
        out["F.ratio"] = [round(c[2], 3) for _, c in rows]
        if not np.isfinite(self.df) and any(c[0] > 0 for _, c in rows):     # R: no Chisq when every test has df1 = 0
            out["Chisq"] = [round(c[2] * c[0], 3) for _, c in rows]
        out["p.value"] = [c[3] for _, c in rows]
        notes = [c[4] for _, c in rows]
        if any(z != "" for z in notes):
            out["note"] = notes
        return EmmTable(out, "F.ratio", _joint_mesg(notes))

    def regrid(self, spec="1", by=None, weights=None):
        """Marginal means back-transformed to the response scale, as a new grid (R: ``regrid(emmeans(grid, spec))``).

        The result is a grid on the response scale (no transformation left) whose cells are the marginal means of
        ``spec`` (by variables included). It prints, and works as a dict, like ``summary()`` of it in R (``emmean``,
        ``SE``, ``df``, limits est +- crit * SE), and it supports :meth:`pairs`, :meth:`contrast`, :meth:`test`,
        :meth:`emmeans` and :meth:`regrid` as any grid does; their default ``spec`` is the spec of the regrid. ``weights`` as in :meth:`emmeans`."""
        return _RegridGrid(self, spec, by, weights)

    # ---- contrasts -----------------------------------------------------------------------------------------------
    def _ci_crit(self, adjust, n, rank, level):
        """Critical value of the confidence limits of ``n`` contrasts (emmeans: the 'conf-level adjustment')."""
        from scipy import stats
        df = self.df
        alpha = 1 - level
        adjust = _ci_adjust(adjust)
        if n == 1 and adjust != "scheffe":
            adjust = "none"
        if adjust == "bonferroni":
            alpha = alpha / n
        elif adjust == "sidak":
            alpha = 1 - (1 - alpha) ** (1.0 / n)
        elif adjust == "tukey":
            return stats.studentized_range.ppf(level, (1 + np.sqrt(1 + 8 * n)) / 2, df) / np.sqrt(2)
        elif adjust == "scheffe":
            q = stats.chi2.ppf(level, rank) / rank if not np.isfinite(df) else stats.f.ppf(level, rank, df)
            return float(np.sqrt(rank * q))
        elif adjust != "none":
            raise NotImplementedError("Confidence limits with adjust = '%s' are not implemented." % adjust)
        return self._crit(1 - alpha)

    def _contrast(self, vars_, keys, L, by_, make, adjust, type="link", level=0.95, infer=(False, True)):
        """Contrasts within each by group. ``make(labels)`` -> dict(C, names, rnames, adj, pairwise) for one group."""
        type = _emm_type(type)
        b = self._bvec()
        pri = [v for v in vars_ if v not in by_]
        pi = [vars_.index(v) for v in pri]
        groups = self._groups(vars_, by_, keys)

        def labels(g):
            if not vars_:                       # spec "1": the single mean is labelled "overall"
                return ["overall"] * len(g)
            return [_emm_label(tuple(keys[r][i] for i in pi), pri) for r in g]

        def make_g(g):
            # R: with by variables and no other variable the labels are empty, so every method is "eff" with no
            # contrasts; a method with no contrasts (one level) gives the single row "(nothing)"
            return make(labels(g)) if (pri or not by_) else dict(C=np.zeros((0, 1)), names=["(nothing)"], rnames=["(nothing)"],
                                                    adj="none", pairwise=True)
        spec0 = make_g(groups[0])
        every_nothing = spec0["C"].shape[0] == 0
        if adjust is None:
            adjust = spec0["adj"]
        if every_nothing:                       # R sets adjust = "none" whatever was asked
            adjust = "none"
        adjust_raw = adjust
        if infer[1] or adjust not in ("none",):
            try:
                adjust = _emm_adjust(adjust)
            except ValueError:
                if infer[1]:
                    raise
        pairwise = spec0["pairwise"]
        if adjust == "tukey" and not pairwise:       # R: "tukey" is only appropriate for one set of pairwise comparisons
            adjust = "sidak"
        if adjust == "mvt" and infer[1]:
            raise NotImplementedError("p value adjustment 'mvt' is not implemented (R's values are random).")
        ci_adj = _ci_adjust(adjust_raw)
        if ci_adj == "tukey" and not pairwise:
            ci_adj = "sidak"
        if ci_adj == "mvt" and infer[0]:
            raise NotImplementedError("Confidence limits with adjust = 'mvt' are not implemented.")
        cols = {k_: [] for k_ in ("names", "est", "se", "stat", "p", "lo", "hi", "byv", "ratio")}
        nothing = False
        last = None
        for g in groups:
            sp = make_g(g)
            if sp["C"].shape[0] == 0:
                nothing = True
                for k_ in ("est", "se", "stat", "p", "lo", "hi"):
                    cols[k_].append(np.array([np.nan]))
                cols["names"].append(["(nothing)"])
                cols["ratio"].append(["(nothing)"])
                cols["byv"].append(g[:1])
                continue
            C = sp["C"]
            L2 = C @ L[g]
            est = L2 @ b
            se = np.sqrt(np.einsum("ij,jk,ik->i", L2, self.V, L2))
            n = len(est)
            fin = np.all(np.isfinite(L2), axis=1)
            rank = int(np.linalg.matrix_rank(L2[fin])) if fin.any() else 0
            with np.errstate(all="ignore"):
                stat = est / se
            cols["est"].append(est)
            cols["se"].append(se)
            cols["stat"].append(stat)
            cols["names"].append(sp["names"])
            cols["ratio"].append(sp.get("rnames") or sp["names"])
            cols["byv"].append(g[:1] * n)
            cols["p"].append(_padjust(self._pvalue(stat), adjust, stat, self.df, n, rank) if infer[1] else np.full(n, np.nan))
            if infer[0]:
                crit = self._ci_crit(ci_adj, n, rank, level)
                cols["lo"].append(est - crit * se)
                cols["hi"].append(est + crit * se)
            last = (len(g), n, rank)
        k, n, rank = last if last else (1, 1, 1)
        est = np.concatenate(cols["est"])
        se = np.concatenate(cols["se"])
        stat = np.concatenate(cols["stat"])
        N = len(est)
        C0 = spec0["C"]
        with np.errstate(all="ignore"):
            true_con = bool(np.all(np.abs(C0.sum(axis=1) / (1e-6 + np.max(np.abs(C0), axis=1))) < 1e-6))
        keep = self.tran in ("log", "logit") and true_con and not nothing
        resp = type == "response" and keep
        mesg = self._avgd_mesg(vars_)
        if self.tran is not None and not keep:
            mesg.append("Note: contrasts are still on the %s scale. Consider using\n      regrid() if you want contrasts "
                        "of back-transformed estimates." % self._link_name())
        elif keep and not resp:
            mesg.append("Results are given on the %s (not the response) scale." % self._con_link_name())
        names = [z for zz in cols["ratio" if resp else "names"] for z in zz]
        out = {"contrast": [z.replace(" - ", " / ") for z in names] if (resp and not nothing) else names}
        zdf = nothing or not np.isfinite(self.df) or bool(np.all(np.isnan(est)))          # all df NA (no contrasts): R labels z.ratio / asymp
        zname = "z.ratio" if zdf else "t.ratio"
        lo_n, hi_n = ("asymp.LCL", "asymp.UCL") if zdf else ("lower.CL", "upper.CL")
        if infer[0]:
            mesg.append("Confidence level used: %s" % ("%.15g" % level))
            if not nothing:
                m = _ci_msg(ci_adj, k, n, rank)
                if m:
                    mesg.append(m)
            if resp:
                mesg.append("Intervals are back-transformed from the %s scale" % self._con_link_name())
        if infer[1] and not nothing:
            m = _padj_msg(adjust, k, n, rank)
            if m:
                mesg.append(m)
            if resp:
                mesg.append("Tests are performed on the %s scale" % self._con_link_name())
        dfv = np.full(N, np.nan) if nothing else np.where(np.isnan(est), np.nan, self.df)
        lo = np.concatenate(cols["lo"]) if infer[0] and cols["lo"] else np.full(N, np.nan)
        hi = np.concatenate(cols["hi"]) if infer[0] and cols["hi"] else np.full(N, np.nan)
        if resp:
            est_n = "ratio" if self.tran == "log" else "odds.ratio"
            out[est_n] = np.exp(est)
            out["SE"] = np.exp(est) * se
            out["df"] = dfv
            if infer[0]:
                out[lo_n], out[hi_n] = np.exp(lo), np.exp(hi)
            out["null"] = np.ones(N)
        else:
            est_n = "estimate"
            out["estimate"] = est
            out["SE"] = se
            out["df"] = dfv
            if infer[0]:
                out[lo_n], out[hi_n] = lo, hi
        if infer[1]:
            out[zname] = stat
            out["p.value"] = np.concatenate(cols["p"])
        bcols, by_levels = {}, {}
        kind = self._refgrid()["kind"]
        for v in by_:
            j = vars_.index(v)
            bcols[v] = [keys[r][j] for rr in cols["byv"] for r in rr]
            if resp and kind.get(v) == "num":
                # back-transformed contrasts: R's by column is then a factor made with as.character(), levels sorted
                lab = {z: _r_aschar(z) for z in bcols[v]}
                bcols[v] = [lab[z] for z in bcols[v]]
                by_levels[v] = [lab[z] for z in sorted(lab)]
        out = {"contrast": out.pop("contrast"), **bcols, **out}
        t = EmmTable(out, est_n, mesg, self._fcols(by_) + list(by_levels), by_)
        t.by_levels = by_levels
        if infer[1]:                        # 0/0 is NaN in R (printed NaN), an inestimable contrast NA
            t.nan_cells = {(zname, i) for i in range(N)
                           if np.isnan(stat[i]) and np.isfinite(est[i]) and np.isfinite(se[i])}
        return t

    def _by_arg(self, vars_, fby, by):
        if by is _SPEC:
            return list(fby)
        by_ = [] if by is None else ([by] if isinstance(by, str) else list(by))
        if any(v not in vars_ for v in by_):
            raise ValueError("'by' variables are not all in the grid")
        return by_

    def pairs(self, spec="1", adjust="tukey", reverse=False, type="link", level=0.95, infer=(False, True), by=_SPEC,
              weights=None):
        """Pairwise differences of the marginal means (R: ``pairs(emmeans(grid, spec))``).

        ``reverse=True`` gives "b - a", "c - a", "c - b", ... ``infer=(True, True)`` adds confidence limits
        (``level``); ``infer=(True, False)`` gives only the limits (R: ``confint()``). With one mean only, R gives
        a single "(nothing)" row (estimate NA, printed as nonEst). ``by`` (R: ``pairs(..., by = )``) compares within
        the groups of the by variables; the default is the ``|`` part of ``spec`` and ``None`` removes it.
        ``weights`` as in :meth:`emmeans`."""
        vars_, fby = self._spec(spec, None, add=False)
        vars_, keys, L, _ = self._emm(spec, weights=weights)
        by_ = self._by_arg(vars_, fby, by)

        def make(labs):
            k = len(labs)
            if reverse:
                idx = [(j, i) for j in range(1, k) for i in range(j)]
                C = np.zeros((len(idx), k))
                for r, (i, j) in enumerate(idx):
                    C[r, i], C[r, j] = 1.0, -1.0
            else:
                C, idx = _emm_pairwise(k)
            return dict(C=C, names=["%s - %s" % (labs[i], labs[j]) for i, j in idx],
                        rnames=["%s / %s" % (labs[i], labs[j]) for i, j in idx], adj=adjust, pairwise=True)
        return self._contrast(vars_, keys, L, by_, make, adjust, type, level, infer)

    def contrast(self, spec="1", method="pairwise", adjust=None, type="link", level=0.95, infer=(False, True),
                 by=_SPEC, weights=None):
        """Contrasts of the marginal means (R: ``contrast(emmeans(grid, spec), method)``).

        ``method`` is one of "pairwise", "revpairwise", "tukey", "eff", "del.eff", "consec", "mean_chg", "helmert",
        "identity", "trt.vs.ctrl", "trt.vs.ctrl1", "trt.vs.ctrlk", "dunnett", "poly", or a dict that maps contrast
        names to coefficient vectors. The default ``adjust`` is that of the method ("tukey", "fdr", "dunnettx", "none";
        "none" for a dict). The methods "consec" and "mean_chg" default to "mvt", which is not implemented (random
        in R): give ``adjust``. ``by`` as in :meth:`pairs`, ``weights`` as in :meth:`emmeans`."""
        vars_, fby = self._spec(spec, None, add=False)
        vars_, keys, L, _ = self._emm(spec, weights=weights)
        by_ = self._by_arg(vars_, fby, by)
        if isinstance(method, str) and method in ("pairwise", "revpairwise", "tukey"):
            return self.pairs(spec, adjust="tukey" if adjust is None else adjust, reverse=method == "revpairwise",
                              type=type, level=level, infer=infer, by=by, weights=weights)
        if isinstance(method, str) and method not in _EMMC:
            raise ValueError("Contrast function '%s.emmc' not found" % method)
        if not isinstance(method, dict) and method not in _EMMC_DONE:
            raise NotImplementedError("Contrast method '%s' is not implemented." % (method,))

        def make(labs):
            k = len(labs)
            if isinstance(method, dict):
                C = np.array([np.asarray(v, dtype=float) for v in method.values()])
                if C.shape[1] != k:
                    raise ValueError("Nonconforming number of contrast coefficients")
                return dict(C=C, names=[str(z) for z in method], adj="none", pairwise=False)
            return _emmc(method, labs)
        return self._contrast(vars_, keys, L, by_, make, adjust, type, level, infer)

    # ---- joint tests ---------------------------------------------------------------------------------------------
    def _joint_core(self, LL, soft=False):
        """-> (df1, df2, F, p, note, basis) of the joint test that all rows of ``LL`` are 0 (emmeans:::test.emmGrid).

        ``soft``: with a finite df a singular covariance gives NA for df2, F and p (R's confounded row) instead of an error."""
        from scipy import stats
        LL = np.asarray(LL, dtype=float)
        LL = LL[~np.all(LL == 0, axis=1)]
        LL = np.where(np.abs(LL) < 1e-7, 0.0, LL)
        if LL.shape[0] == 0:
            return 0, np.nan, np.nan, np.nan, " d e", np.zeros((0, LL.shape[1]))
        _, s, Vt = np.linalg.svd(LL, full_matrices=False)
        r = int(np.sum(s > 1e-7 * s[0])) if s[0] > 0 else 0
        if r == 0:
            return 0, np.nan, np.nan, np.nan, " d e", np.zeros((0, LL.shape[1]))
        Q = Vt[:r]
        z = Q @ self._bvec()
        zcov = Q @ self.V @ Q.T
        ev = np.linalg.eigvalsh((zcov + zcov.T) / 2)
        if ev[0] <= 1e-12 * abs(ev[-1]):       # R: solve.default(zcov, z): "system is exactly singular"
            if soft and np.isfinite(self.df):
                return r, np.nan, np.nan, np.nan, ("" if r == LL.shape[0] else " d"), Q
            raise _SingularJoint("Lapack routine dgesv: system is exactly singular")
        F = float(z @ np.linalg.solve(zcov, z) / r)
        df2 = self.df
        p = float(stats.chi2.sf(F * r, r)) if not np.isfinite(df2) else float(stats.f.sf(F, r, df2))
        return r, df2, F, p, ("" if r == LL.shape[0] else " d"), Q

    def _joint(self, LL):
        r, df2, F, p, note, _ = self._joint_core(LL)
        out = {"df1": [float(r)], "df2": [df2], "F.ratio": [round(F, 3)]}
        if not np.isfinite(df2) and r > 0:
            out["Chisq"] = [round(F * r, 3)]
        out["p.value"] = [p]
        if note != "":
            out["note"] = [note]
        return EmmTable(out, "F.ratio", _joint_mesg(out.get("note", [])))

    def joint_tests(self, by=None):
        """Joint F (or chi-square) tests of the model terms (R: ``emmeans::joint_tests(grid, by = )``).

        With ``by`` (a variable name or list) the tests are done within each level of the by variables and printed
        in one block per group."""
        import itertools
        rg = self._refgrid()
        by_ = [by] if isinstance(by, str) else list(by or [])
        for v in by_:
            if v not in rg["levels"]:
                raise ValueError("No variable named %s in the reference grid" % v)
        facs = [v for v in rg["levels"] if v != "1" and v not in by_]
        if not facs:
            raise ValueError("There are no factors to test")
        from .formula_utils import _expand_terms
        _, terms = _expand_terms(getattr(self, "_jt_formula", self.formula))
        tsets = [set(v for a in t for v in re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", a) if v in rg["levels"]) - set(by_)
                 for t in terms]
        if by_:
            combos = list(itertools.product(*[range(len(rg["levels"][v])) for v in reversed(by_)]))
            allrows = []
            for combo in combos:
                combo = combo[::-1]
                sel = np.ones(rg["n"], dtype=bool)
                for v, j in zip(by_, combo):
                    sel &= rg["idx"][v] == j
                allrows.append((combo, self._joint_tests_slice(rg, facs, tsets, sel)[0]))
            return self._joint_tests_by(rg, by_, allrows)
        rows, bases = self._joint_tests_slice(rg, facs, tsets, np.ones(rg["n"], dtype=bool))
        if not rows:
            raise ValueError("numbers of columns of arguments do not match")
        out = {"model term": [r[0] for r in rows], "df1": [float(r[1]) for r in rows], "df2": [r[2] for r in rows],
               "F.ratio": [round(r[3], 3) for r in rows]}
        if all(not np.isfinite(r[2]) for r in rows):
            out["Chisq"] = [round(r[3], 3) * r[1] for r in rows]
        out["p.value"] = [r[4] for r in rows]
        if any(r[5] != "" for r in rows):
            out["note"] = [r[5] for r in rows]
        return EmmTable(out, "F.ratio", _joint_mesg(out.get("note", [])))


    def _joint_tests_slice(self, rg, facs, tsets, sel):
        import itertools
        rows, bases = [], []
        for size in range(1, len(facs) + 1):
            for these in itertools.combinations(facs, size):
                if not any(set(these) <= ts for ts in tsets):
                    continue
                sizes = [len(rg["levels"][v]) for v in these]
                L = []
                for combo in itertools.product(*[range(z) for z in reversed(sizes)]):
                    combo = combo[::-1]
                    m = sel.copy()
                    for v, j in zip(these, combo):
                        m &= rg["idx"][v] == j
                    L.append(rg["linfct"][m].mean(axis=0))
                L = np.array(L)
                C = np.ones((1, 1))
                for v in these:                     # first variable varies fastest: kron(last, ..., first)
                    k = len(rg["levels"][v])
                    D = np.array([[(-1.0 if j == i else (1.0 if j == i + 1 else 0.0)) for j in range(k)]
                                  for i in range(k - 1)]).reshape(k - 1, k)
                    C = np.kron(D, C)
                r, df2, F, p, note, Q = self._joint_core(C @ L)
                if r > 0:
                    rows.append((":".join(these), r, df2, F, p, note))
                    bases.append(Q)
        if not rows:
            return rows, bases
        # the confounded part: R compares the consecutive contrasts of the whole grid with the terms tested
        Lg = rg["linfct"][sel]
        ref = self._joint_core(np.diff(Lg, axis=0), soft=True) if Lg.shape[0] > 1 else (0,)
        tst = self._joint_core(np.vstack(bases), soft=True)
        if ref[0] - tst[0] > 0:
            d1 = ref[0] - tst[0]
            if np.isnan(ref[2]) or np.isnan(tst[2]):     # R: the failed solve gives NA (finite df only)
                rows.append(("(confounded)", d1, np.nan, np.nan, np.nan, ""))
                return rows, bases
            Fc = (ref[0] * round(ref[2], 3) - tst[0] * round(tst[2], 3)) / d1
            from scipy import stats
            pc = float(stats.chi2.sf(Fc * d1, d1)) if not np.isfinite(self.df) else float(stats.f.sf(Fc, d1, self.df))
            rows.append(("(confounded)", d1, self.df, Fc, pc, ""))
        return rows, bases

    def _joint_tests_by(self, rg, by_, allrows):
        rows, byv = [], {v: [] for v in by_}
        for combo, rr in allrows:
            if not rr:
                raise ValueError("numbers of columns of arguments do not match")
            for r in rr:
                rows.append(r)
                for v, j in zip(by_, combo):
                    byv[v].append(rg["levels"][v][j])
        out = {"model term": [r[0] for r in rows]}
        out.update(byv)                                  # R: the by columns come right after "model term"
        out.update({"df1": [float(r[1]) for r in rows], "df2": [r[2] for r in rows],
                    "F.ratio": [round(r[3], 3) for r in rows]})
        if all(not np.isfinite(r[2]) for r in rows):
            out["Chisq"] = [round(r[3], 3) * r[1] for r in rows]
        out["p.value"] = [r[4] for r in rows]
        if any(r[5] != "" for r in rows):
            out["note"] = [r[5] for r in rows]
        return EmmTable(out, "F.ratio", _joint_mesg(out.get("note", [])), self._fcols(by_), by_)

    def emtrends(self, spec="1", var=None):
        """Not available for reference grids (R: emtrends() stops for an emmGrid object)."""
        raise TypeError("Can't handle an object of class “emmGrid” \n Use help(\"models\", package = "
                        "\"emmeans\") for information on supported models.")


class _SingularJoint(ValueError):
    pass


class _RegridGrid(EmmGrid, EmmTable):
    """Result of :meth:`EmmGrid.regrid`: a reference grid whose cells are the (response scale) marginal means of
    the spec, with their delta-method covariance. As a dict it is the summary table R prints for it."""

    def __init__(self, parent, spec, by, weights=None):
        vars_, keys, L, by_ = parent._emm(spec, by, weights)
        est = L @ parent._bvec()
        V = L @ parent.V @ L.T
        lk = parent._link()
        if lk is not None:
            f, d = lk
            D = d(est)
            est, V = f(est), V * np.outer(D, D)
        n = len(est)
        names = ["cell%d" % i for i in range(n)]
        prg = parent._refgrid()
        sizes = [len(prg["levels"][v]) for v in vars_]
        idx, stride = {}, 1
        for v, sz in zip(vars_, sizes):
            idx[v] = (np.arange(n) // stride) % sz
            stride *= sz
        EmmGrid.__init__(self, dict(zip(names, est)), V, parent.df, parent.sigma, None, "~ 1", {}, names)
        self._prior_avgd = list(dict.fromkeys(parent._avgd(vars_)))
        self._jt_formula = getattr(parent, "_jt_formula", parent.formula)   # the model terms joint_tests() works through
        self._rg = {"levels": {v: list(prg["levels"][v]) for v in vars_} if vars_ else {"1": [1]}, "idx": idx,
                    "linfct": np.eye(n), "n": n, "vars": list(vars_),
                    "kind": {v: prg["kind"].get(v, "factor") for v in vars_},
                    "wgt": np.array([parent._wgt()[np.all([prg["idx"][v] == idx[v][i] for v in vars_], axis=0)].sum()
                                     if vars_ else parent._wgt().sum() for i in range(n)])}
        pri = [v for v in vars_ if v not in by_]
        self._own_spec = (" + ".join(pri) if pri else "1") + (" | " + " + ".join(by_) if by_ else "")
        tab = self.emmeans(self._own_spec)
        EmmTable.__init__(self, tab, tab.est_name, tab.mesg, tab.factor_cols, tab.by)

    def _avgd(self, vars_):
        own = [v for v, lv in self._refgrid()["levels"].items() if len(lv) > 1 and v not in vars_ and v != "1"]
        return list(dict.fromkeys(self._prior_avgd + own))

    def _s(self, spec):
        return self._own_spec if spec is None else spec

    def summary(self, level=0.95):
        """The table of the cells (R: ``summary(grid)``), with confidence limits at ``level``."""
        return self.emmeans(self._own_spec, level=level)

    def emmeans(self, spec=None, type="link", level=0.95, by=None, at=None, weights=None):
        return EmmGrid.emmeans(self, self._s(spec), type, level, by, at, weights)

    def test(self, spec=None, *args, **kw):
        return EmmGrid.test(self, self._s(spec), *args, **kw)

    def pairs(self, spec=None, *args, **kw):
        return EmmGrid.pairs(self, self._s(spec), *args, **kw)

    def contrast(self, spec=None, *args, **kw):
        return EmmGrid.contrast(self, self._s(spec), *args, **kw)

    def regrid(self, spec=None, by=None, weights=None):
        return _RegridGrid(self, self._s(spec), by, weights)

    def joint_tests(self, by=None):
        try:
            return EmmGrid.joint_tests(self, by)
        except _SingularJoint:      # R: the failed solve leaves nothing to rbind
            raise ValueError("numbers of columns of arguments do not match") from None

    def __str__(self):
        return EmmTable.__str__(self)

    __repr__ = __str__


def _collate_key(s):
    """Sort key close to R's locale collation: punctuation, then digits, then letters (case ignored at the first
    level, lower case before upper case on ties)."""
    prim = tuple((2, c.lower()) if c.isalpha() else (1, c) if c.isdigit() else (0, c) for c in str(s))
    return prim, tuple(c.isupper() for c in str(s))


def _emm_label(key, vars_=()):
    """Row label of a marginal mean: the levels, with the variable name in front of a numeric level (as emmeans)."""
    from .formula_utils import _level_label
    def one(z):
        return _r_aschar(z) if isinstance(z, (float, np.floating)) else _level_label(z)
    lab = " ".join(z if isinstance(z, str) else (v + one(z)) for z, v in zip(key, list(vars_) + [""] * len(key)))
    return "(%s)" % lab if re.search(r"[-/+]", lab) else lab


def _emm_pairwise(k):
    idx = [(i, j) for i in range(k - 1) for j in range(i + 1, k)]
    C = np.zeros((len(idx), k))
    for r, (i, j) in enumerate(idx):
        C[r, i], C[r, j] = 1.0, -1.0
    return C, idx


_EMMC_DONE = ("consec", "del.eff", "dunnett", "eff", "helmert", "identity", "mean_chg", "poly", "trt.vs.ctrl",
              "trt.vs.ctrl1", "trt.vs.ctrlk")


def _emmc(method, labs):
    """Coefficient matrix, names and default adjustment of the emmeans contrast function ``method`` for ``labs``."""
    k = len(labs)
    eye = np.eye(k)
    if k == 1 and method == "helmert":
        raise ValueError("not enough degrees of freedom to define contrasts")
    if k == 1 and method == "poly":
        raise ValueError("'degree' must be at least 1")
    if method == "eff":
        return dict(C=eye - 1.0 / k, names=["%s effect" % z for z in labs], adj="fdr", pairwise=False)
    if method == "del.eff":
        C = (eye - 1.0 / k) / (1 - 1.0 / k) if k > 1 else np.full((1, 1), np.nan)      # 0 / 0
        return dict(C=C, names=["%s effect" % z for z in labs], adj="fdr", pairwise=False)
    if method in ("trt.vs.ctrl", "trt.vs.ctrl1", "dunnett", "trt.vs.ctrlk"):
        ref = k - 1 if method == "trt.vs.ctrlk" else 0
        idx = [i for i in range(k) if i != ref]
        C = np.array([eye[i] - eye[ref] for i in idx]).reshape(len(idx), k)
        return dict(C=C, names=["%s - %s" % (labs[i], labs[ref]) for i in idx], adj="dunnettx", pairwise=False)
    if method == "consec":
        C = np.array([eye[i + 1] - eye[i] for i in range(k - 1)]).reshape(k - 1, k)
        return dict(C=C, names=["%s - %s" % (labs[i + 1], labs[i]) for i in range(k - 1)], adj="mvt", pairwise=False)
    if method == "mean_chg":
        C = np.array([np.repeat([-1.0 / i, 1.0 / (k - i)], [i, k - i]) for i in range(1, k)]).reshape(k - 1, k)
        return dict(C=C, names=["%s|%s" % (labs[i - 1], labs[i]) for i in range(1, k)], adj="mvt", pairwise=False)
    if method == "helmert":
        C = np.zeros((k - 1, k))
        for j in range(1, k):
            C[j - 1, :j] = -1.0
            C[j - 1, j] = j
        return dict(C=C, names=["%s vs earlier" % labs[j] for j in range(1, k)], adj="none", pairwise=False)
    if method == "identity":
        return dict(C=eye, names=list(labs), adj="none", pairwise=False)
    if method == "poly":
        C = _emm_poly(k)
        names = ["linear", "quadratic", "cubic", "quartic"] + ["degree %d" % d for d in range(5, 21)]
        return dict(C=C, names=names[:C.shape[0]], adj="none", pairwise=False)
    raise NotImplementedError("Contrast method '%s' is not implemented." % (method,))


def _emm_poly(k):
    """Rows: the polynomial contrasts of emmeans::poly.emmc for ``k`` equally spaced levels."""
    deg = min(6, k - 1)
    x = np.arange(1.0, k + 1)
    Z = np.column_stack([(x - x.mean()) ** j for j in range(deg + 1)])
    Q, R = np.linalg.qr(Z)
    cols = []
    for j in range(1, deg + 1):
        c = Q[:, j] * np.sign(R[j, j])
        c = c / np.linalg.norm(c)
        cols.append(c)
    M = []
    for con in cols:
        pos = con > 0.01
        con = con / con[pos].min()
        z = np.max(np.abs(con - np.round(con)))
        while z > 0.05:
            con = con / z
            z = np.max(np.abs(con - np.round(con)))
        M.append(np.round(con))
    return np.array(M)


def _padjust(p, method, stat, df, n, rank=None):
    """The p value adjustments of emmeans' summary() that the port knows."""
    from scipy import stats
    p = np.asarray(p, dtype=float)
    a = np.abs(np.asarray(stat, dtype=float))
    if method == "none":
        return p
    if method == "bonferroni":
        return np.minimum(1.0, p * n)
    if method == "scheffe":
        r = n if rank is None else rank
        F = a ** 2 / r
        return stats.chi2.sf(F * r, r) if not np.isfinite(df) else stats.f.sf(F, r, df)
    if method == "sidak":
        return 1 - (1 - p) ** n
    if method == "holm":
        o = np.argsort(p, kind="stable")
        adj = np.maximum.accumulate((n - np.arange(n)) * p[o])
        out = np.empty(n)
        out[o] = np.minimum(1.0, adj)
        return out
    if method == "hochberg":
        o = np.argsort(-p, kind="stable")
        adj = np.minimum.accumulate((np.arange(n) + 1) * p[o])
        out = np.empty(n)
        out[o] = np.minimum(1.0, adj)
        return out
    if method == "BY":
        q = np.sum(1.0 / np.arange(1, n + 1))
        o = np.argsort(-p, kind="stable")
        adj = np.minimum.accumulate(q * n / (n - np.arange(n)) * p[o])
        out = np.empty(n)
        out[o] = np.minimum(1.0, adj)
        return out
    if method == "hommel":
        if n <= 1:
            return p
        o = np.argsort(p, kind="stable")
        ps = p[o]
        i = np.arange(1, n + 1)
        q = np.full(n, np.min(n * ps / i))
        pa = q.copy()
        for m in range(n - 1, 1, -1):
            i1 = np.arange(0, n - m + 1)
            i2 = np.arange(n - m + 1, n)
            q1 = np.min(m * ps[i2] / np.arange(2, m + 1))
            q[i1] = np.minimum(m * ps[i1], q1)
            q[i2] = q[n - m]
            pa = np.maximum(pa, q)
        res = np.maximum(pa, ps)
        out = np.empty(n)
        out[o] = res
        return out
    if method in ("fdr", "BH"):
        o = np.argsort(-p, kind="stable")
        adj = np.minimum.accumulate((n / (n - np.arange(n))) * p[o])
        out = np.empty(n)
        out[o] = np.minimum(1.0, adj)
        return out
    if method in ("tukey", "dunnettx"):
        sr = stats.studentized_range
        if method == "tukey":
            nm = (1 + np.sqrt(1 + 8 * n)) / 2
            return sr.sf(a * np.sqrt(2), nm, df)
        if n == 1:
            return p
        nm = (1 + np.sqrt(1 + 8 * n)) / 2
        twt = (n - 1) / n
        tuk = sr.cdf(a * np.sqrt(2), nm, df)
        sid = (stats.chi2.cdf(a ** 2, 1) if not np.isfinite(df) else stats.f.cdf(a ** 2, 1, df)) ** n
        return 1 - (twt * tuk + (1 - twt) * sid)
    raise NotImplementedError("p value adjustment '%s' is not implemented." % method)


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
        data used in the fit), ``df`` (degrees of freedom), ``sigma`` (residual standard deviation), ``tran``
        (transformation name), ``at`` (a dict that gives the levels or values of variables of the grid) and
        ``cov_reduce`` (a function that reduces a covariate to the value or values of the grid; default mean).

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
    at = ddd.pop("at", None)
    cov_reduce = ddd.pop("cov_reduce", ddd.pop("cov.reduce", None))
    grid = EmmGrid(bhat, V, df, sigma, tran, formula, dat, names, at=at, cov_reduce=cov_reduce)
    try:
        grid._refgrid()                      # R's qdrg() builds the grid at once: new levels in at= stop here
    except _NewLevels:
        raise
    except Exception:
        grid._rg = None
    return grid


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
    if type(x).__name__ in ("RmaLs", "RmaGen", "RmaSelmodel", "RobustRmaUni"):
        raise ValueError("Method not available for objects of class \"%s\"." % {
            "RmaLs": "rma.ls", "RmaGen": "rma.gen", "RmaSelmodel": "rma.uni.selmodel",
            "RobustRmaUni": "robust.rma"}[type(x).__name__])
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
        Write the progress messages of R's reporter() to standard error (also the line about saving the model object,
        which is written to a file only with ``render=True``).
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
        call = getattr(x, "call", None)
        # the call goes into a sentence of the report: arrays are written by name, not with all their values
        call = call.short() if hasattr(call, "short") else str(call or "")
    lines = reporter_rmd(x, dir_=dir, filename=stem, format=fmt, digits=digits, forest=forest, funnel=funnel,
                         footnotes=footnotes, object_name=object_name if has_name else None, call=call)
    path = os.path.join(dir, stem + ".rmd")
    _msg("Saving model object to %s.rdata ..." % stem)      # R's message; the .rdata file itself is written only with render=True (it needs R)
    if render:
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
    slab = "" if getattr(x, "slab_null", False) else "slab=%s, " % chr_(np.asarray(x.slab).ravel())     # no slab= in R keeps slab.null (forest labels "Study 1", ...)
    code = ["suppressMessages(library(metafor))",
            "x <- rma(yi=%s, vi=%s, %smeasure=\"%s\", method=\"%s\", test=\"%s\", level=%s%s)" % (
                vec(np.asarray(x.yi, float)), vec(np.asarray(x.vi, float)), slab,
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
