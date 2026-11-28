# SPDX-License-Identifier: GPL-2.0-or-later
"""A small model.matrix() for the right-hand side of R formulas (W2 port of what rma.uni needs).

Supported: ``+``, ``-``, ``0``/``1`` (intercept), ``a*b``, ``a:b``, ``factor(x)``/``as.factor(x)``, ``I(expr)``,
``poly(x, n[, raw=TRUE])``, ``log/log2/log10/exp/sqrt/abs/scale(x)``; character variables become treatment-coded
factors.  Column names follow R's term labels (``a:b``, ``I(a^2)``, ``poly(a, 2)1``)."""
import math
import re

import numpy as np

_FUN = {"log": np.log, "log2": np.log2, "log10": np.log10, "log1p": np.log1p, "exp": np.exp, "sqrt": np.sqrt,
        "abs": np.abs, "sin": np.sin, "cos": np.cos, "tan": np.tan}


class FormulaError(ValueError):
    pass


def _split_top(s, seps):
    """Split `s` at top-level (outside parentheses) occurrences of any char in `seps`, keeping the separators."""
    parts, depth, cur, sep = [], 0, "", ""
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if depth == 0 and ch in seps:
            parts.append((sep, cur))
            sep, cur = ch, ""
        else:
            cur += ch
    parts.append((sep, cur))
    return parts


def _deparse(expr):
    e = expr.replace(" ", "")
    e = re.sub(r"([+\-*/])", r" \1 ", e)
    e = e.replace(",", ", ")
    e = re.sub(r"\( ([+\-]) ", r"(\1", e)
    e = re.sub(r"(\d)e ([+\-]) (\d)", r"\1e\2\3", e)
    e = e.replace("=", " = ") if "=" in e else e
    return e


def _colvals(data, name):
    if data is None:
        raise FormulaError("Cannot find variable '%s' (no 'data' specified)." % name)
    try:
        return data[name]
    except (KeyError, IndexError, TypeError):
        raise FormulaError("Cannot find variable '%s' in the data." % name)


def _is_char(v):
    arr = np.atleast_1d(np.asarray(v, dtype=object))
    return any(isinstance(z, str) for z in arr) or hasattr(v, "levels")


def _numeric(v, k, label):
    arr = np.atleast_1d(np.asarray(v, dtype=object))
    arr = np.array([np.nan if z is None else z for z in arr], dtype=float)
    if len(arr) != k:
        raise FormulaError("Variable '%s' has the wrong length." % label)
    return arr


def _eval_expr(expr, data, k):
    """Evaluate an arithmetic R expression (inside I(), poly(), log() ...) over the data columns."""
    py = expr.replace("^", "**")
    names = set(re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", py)) - set(_FUN) - {"pi", "e"}
    env = dict(_FUN)
    env["pi"] = math.pi
    for n in names:
        try:
            env[n] = _numeric(_colvals(data, n), k, n)
        except FormulaError:
            if re.fullmatch(r"[A-Za-z_.][A-Za-z0-9_.]*", n):
                raise
    try:
        with np.errstate(all="ignore"):
            out = eval(py, {"__builtins__": {}}, env)  # noqa: S307 (arithmetic on data columns only)
    except Exception as e:  # noqa
        raise FormulaError("Cannot evaluate '%s': %s" % (expr, e))
    return np.broadcast_to(np.asarray(out, dtype=float), (k,)).copy()


def _poly(x, degree, raw=False):
    if raw:
        return np.column_stack([x ** j for j in range(1, degree + 1)])
    ok = ~np.isnan(x)
    xc = x[ok] - np.mean(x[ok])
    if degree >= len(np.unique(xc)):
        raise FormulaError("'degree' must be less than number of unique points")
    V = np.column_stack([xc ** j for j in range(degree + 1)])
    Q = []
    for j in range(degree + 1):
        v = V[:, j].copy()
        for _ in range(2):
            for q in Q:
                v = v - q * (q @ v)
        Q.append(v / np.linalg.norm(v))
    out = np.full((len(x), degree), np.nan)
    out[ok, :] = np.column_stack(Q[1:])
    return out


def _factor_levels(v):
    arr = list(np.atleast_1d(np.asarray(v, dtype=object)))
    miss = np.array([(z is None) or (isinstance(z, float) and math.isnan(z)) for z in arr])
    if hasattr(v, "levels"):
        levels = list(v.levels)
    else:
        vals = [z for z, m in zip(arr, miss) if not m]
        try:
            levels = sorted(set(vals))
        except TypeError:
            levels = sorted(set(vals), key=str)
    return arr, miss, levels


def _atom(token, data, k):
    """-> ('num', matrix (k x m), [names]) or ('fac', arr, miss, levels, label)."""
    t = token.strip()
    m = re.fullmatch(r"(factor|as\.factor)\((.*)\)", t)
    if m:
        v = _colvals(data, m.group(2).strip())
        arr, miss, levels = _factor_levels(v)
        return ("fac", arr, miss, levels, "factor(%s)" % m.group(2).strip())
    m = re.fullmatch(r"poly\((.*)\)", t)
    if m:
        args = [a.strip() for a in m.group(1).split(",")]
        raw = any(re.fullmatch(r"raw\s*=\s*T(RUE)?", a) for a in args)
        args = [a for a in args if not a.startswith("raw")]
        deg = int(args[1]) if len(args) > 1 else 1
        x = _eval_expr(args[0], data, k)
        P = _poly(x, deg, raw)
        lab = "poly(%s, %d%s)" % (args[0], deg, ", raw = TRUE" if raw else "")
        return ("num", P, [lab + str(j + 1) for j in range(deg)])
    m = re.fullmatch(r"I\((.*)\)", t)
    if m:
        return ("num", _eval_expr(m.group(1), data, k)[:, None], ["I(%s)" % _deparse(m.group(1))])
    m = re.fullmatch(r"(%s)\((.*)\)" % "|".join(_FUN) + "|scale\\((.*)\\)", t)
    if re.fullmatch(r"(%s)\(.*\)" % "|".join(_FUN), t):
        return ("num", _eval_expr(t, data, k)[:, None], [_deparse(t)])
    m = re.fullmatch(r"scale\((.*)\)", t)
    if m:
        x = _eval_expr(m.group(1), data, k)
        return ("num", ((x - np.nanmean(x)) / np.nanstd(x, ddof=1))[:, None], ["scale(%s)" % m.group(1)])
    if not re.fullmatch(r"[A-Za-z_.][A-Za-z0-9_.]*", t):
        raise FormulaError("Unsupported term '%s' in formula." % t)
    v = _colvals(data, t)
    if _is_char(v):
        arr, miss, levels = _factor_levels(v)
        return ("fac", arr, miss, levels, t)
    return ("num", _numeric(v, k, t)[:, None], [t])


def _expand_terms(rhs):
    """-> (has_intercept, [term tuple of atom strings, ...] in R order)."""
    rhs = rhs.replace(" ", "")
    if rhs.startswith("~"):
        rhs = rhs[1:]
    has_int = True
    terms = []          # list of tuples of atom strings
    removed = []

    def add(t):
        if t not in terms:
            terms.append(t)

    for sign, part in _split_top(rhs, "+-"):
        if part == "":
            continue
        if part in ("0", "1"):
            has_int = (part == "1") if sign != "-" else (part == "0")
            if sign == "-" and part == "1":
                has_int = False
            continue
        facs = [f for _, f in _split_top(part, "*")]
        # a*b*c -> all non-empty subsets, in R order
        atoms_per_factor = []
        for f in facs:
            atoms_per_factor.append(tuple(a for _, a in _split_top(f, ":")))
        sets = []
        n = len(atoms_per_factor)
        for mask in range(1, 2 ** n):
            sel = [atoms_per_factor[i] for i in range(n) if mask >> i & 1]
            sets.append(tuple(a for grp in sel for a in grp))
        sets.sort(key=lambda s_: (len(s_), 0))
        for st in sets:
            if sign == "-":
                removed.append(st)
            else:
                add(st)
    terms = [t for t in terms if t not in removed]
    terms.sort(key=len)          # stable: main effects, then 2-way, ... in order of appearance
    return has_int, terms


def model_matrix(rhs, data, k):
    """Return (X, names)."""
    try:
        has_int, terms = _expand_terms(rhs)
    except FormulaError:
        raise
    cols, names = [], []
    if has_int:
        cols.append(np.ones(k))
        names.append("intrcpt")
    full_first = not has_int
    for term in terms:
        atoms = [_atom(a, data, k) for a in term]
        pieces = []          # each: (matrix, names) for one atom
        for j, a in enumerate(atoms):
            if a[0] == "num":
                pieces.append((a[1], a[2]))
            else:
                _, arr, miss, levels, lab = a
                use = levels if (full_first and len(term) == 1) else levels[1:]
                if len(term) == 1:
                    full_first = False
                mat = np.column_stack([np.where(miss, np.nan, np.array([1.0 if (not mm and z == lv) else 0.0
                                                                         for z, mm in zip(arr, miss)]))
                                       for lv in use]) if use else np.zeros((k, 0))
                pieces.append((mat, ["%s%s" % (lab, lv) for lv in use]))
        M, nm = pieces[0]
        for P, pn in pieces[1:]:
            newM = [M[:, i] * P[:, j] for j in range(P.shape[1]) for i in range(M.shape[1])]
            newN = ["%s:%s" % (nm[i], pn[j]) for j in range(P.shape[1]) for i in range(M.shape[1])]
            M = np.column_stack(newM) if newM else np.zeros((k, 0))
            nm = newN
        for j in range(M.shape[1]):
            cols.append(M[:, j])
            names.append(nm[j])
    if not cols:
        raise FormulaError("Empty model matrix.")
    return np.column_stack(cols), names
