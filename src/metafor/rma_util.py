# SPDX-License-Identifier: GPL-2.0-or-later
# Small shared helpers for the rma.uni, rma.mh and rma.peto translations (R metafor 5.3-4, misc.func.hidden.r: .make.unique, slab handling).
"""Helpers shared by rma_mh/rma_peto/rma_uni."""
import warnings
from ._warn import MetaforWarning

import numpy as np

# R: options(na.action = ...).  The fitting functions read it, as R does; an na.action argument is not an argument of
# rma.uni, rma.mh, rma.peto, rma.mv or rma.glmm in R and is disregarded with a warning (see na_action_arg).
_NA_ACTION = {"value": "na.omit"}


def get_na_action():
    """R: getOption("na.action")."""
    return _NA_ACTION["value"]


def set_na_action(value="na.omit"):
    """R: options(na.action = value); returns the previous value (the new one is not checked: R checks it when a model is
    fitted, with "Unknown 'na.action' specified under options().")."""
    old = _NA_ACTION["value"]
    _NA_ACTION["value"] = value
    return old


def na_action_arg(na_action):
    """The na.action in force for a fit: R's rma.uni, rma.mh, rma.peto, rma.mv and rma.glmm disregard an ``na.action``
    argument (it falls into '...', with the warning below) and use options("na.action")."""
    if na_action is not None:
        warnings.warn("Extra argument ('na.action') disregarded.", MetaforWarning)
    return get_na_action()



def r_make_unique(x):
    """R: ``.make.unique()``: every member of a duplicated group is numbered a.1, a.2, ... (not just repeats)."""
    if x is None:
        return None
    x = [("NA" if (v is None or (isinstance(v, float) and v != v)) else
          str(int(v)) if (isinstance(v, float) and v.is_integer() and abs(v) < 1e5) else str(v)) for v in x]
    out = list(x)
    seen = []
    for v in x:
        if v in seen:
            continue
        seen.append(v)
    for u in seen:
        idx = [i for i, v in enumerate(x) if v == u]
        if len(idx) == 1:
            continue
        for j, i in enumerate(idx):
            out[i] = "%s.%d" % (u, j + 1)
    return out


def slab_has_na(slab):
    for v in np.atleast_1d(np.asarray(slab, dtype=object)):
        if v is None or (isinstance(v, (float, np.floating)) and v != v):
            return True
    return False


def slab_as_list(slab):
    """as.character() for a slab vector; floats that are whole numbers print without '.0' (R prints 1, not 1.0)."""
    out = []
    for v in (slab.as_list() if hasattr(slab, "as_list") else np.atleast_1d(np.asarray(slab, dtype=object))):
        if isinstance(v, (float, np.floating)):
            out.append(str(int(v)) if float(v).is_integer() else repr(float(v)))
        else:
            out.append(str(v))
    return out


def match_arg(arg, choices):
    """R: match.arg(arg, choices) (exact match, else unique partial match)."""
    if isinstance(arg, (list, tuple)) and len(arg) > 0:
        arg = arg[0]
    if isinstance(arg, str):
        if arg in choices:
            return arg
        hits = [c for c in choices if c.startswith(arg)] if arg != "" else []
        if len(hits) == 1:
            return hits[0]
    raise ValueError("'arg' should be one of %s" % ", ".join("“%s”" % c for c in choices))


P_ADJUST_METHODS = ("holm", "hochberg", "hommel", "bonferroni", "BH", "BY", "fdr", "none")


def p_adjust(p, method="holm"):
    """R: p.adjust(p, method) (stats package); NAs are left in place and n is the number of non-NA values."""
    method = match_arg(method, P_ADJUST_METHODS)
    p = np.asarray(p, dtype=float)
    if method == "fdr":
        method = "BH"
    nm = np.isnan(p)
    p0 = p.copy()
    p1 = p[~nm]
    lp = len(p1)
    n = lp
    if n <= 1:
        return p0
    if n == 2 and method == "hommel":
        method = "hochberg"
    if lp == 0:
        return p0
    if method == "bonferroni":
        res = np.minimum(1, n * p1)
    elif method == "holm":
        i = np.arange(1, lp + 1)
        o = np.argsort(p1, kind="stable")
        ro = np.argsort(o, kind="stable")
        res = np.minimum(1, np.maximum.accumulate((n - i + 1) * p1[o]))[ro]
    elif method == "hommel":
        i = np.arange(1, lp + 1)
        o = np.argsort(p1, kind="stable")
        p_s = p1[o]
        ro = np.argsort(o, kind="stable")
        q = np.repeat(np.min(n * p_s / i), lp)
        pa = q.copy()
        for m in range(n - 1, 1, -1):
            i1 = np.arange(1, n - m + 2) - 1
            i2 = np.arange(n - m + 2, n + 1) - 1
            q1 = np.min(m * p_s[i2] / np.arange(2, m + 1))
            q[i1] = np.minimum(m * p_s[i1], q1)
            q[i2] = q[n - m]
            pa = np.maximum(pa, q)
        res = np.maximum(pa, p_s)[ro]
    elif method == "hochberg":
        i = np.arange(lp, 0, -1)
        o = np.argsort(-p1, kind="stable")
        ro = np.argsort(o, kind="stable")
        res = np.minimum(1, np.minimum.accumulate((n - i + 1) * p1[o]))[ro]
    elif method == "BH":
        i = np.arange(lp, 0, -1)
        o = np.argsort(-p1, kind="stable")
        ro = np.argsort(o, kind="stable")
        res = np.minimum(1, np.minimum.accumulate(n / i * p1[o]))[ro]
    elif method == "BY":
        i = np.arange(lp, 0, -1)
        o = np.argsort(-p1, kind="stable")
        ro = np.argsort(o, kind="stable")
        q = np.sum(1 / np.arange(1, n + 1))
        res = np.minimum(1, np.minimum.accumulate(q * n / i * p1[o]))[ro]
    else:  # none
        res = p1
    p0[~nm] = res
    return p0


def r_num_str(v):
    """R's as.character() of a double: 15 significant digits, whole numbers without decimals."""
    v = float(v)
    if v != v:
        return "NA"
    if v == int(v) and abs(v) < 1e15:
        return str(int(v))
    return "%.15g" % v


def r_make_names(names, unique=True):
    """R: make.names(names, unique=TRUE) (as used by data.frame(check.names=TRUE))."""
    import re
    out = []
    for n in names:
        n = str(n)
        n = re.sub(r"[^A-Za-z0-9._]", ".", n)
        if n == "" or not re.match(r"^([A-Za-z]|\.(?![0-9]))", n) and n != ".":
            n = "X" + n
        if n in ("if", "else", "repeat", "while", "function", "for", "next", "break", "TRUE", "FALSE", "NULL", "Inf",
                 "NaN", "NA", "in"):
            n = n + "."
        out.append(n)
    if unique:
        seen = {}
        res = []
        used = set(out)
        for n in out:
            if n in seen:
                seen[n] += 1
                cand = "%s.%d" % (n, seen[n])
                while cand in used:
                    seen[n] += 1
                    cand = "%s.%d" % (n, seen[n])
                used.add(cand)
                res.append(cand)
            else:
                seen[n] = 0
                res.append(n)
        out = res
    return out
