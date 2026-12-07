# SPDX-License-Identifier: GPL-2.0-or-later
"""A small model.matrix() for the right-hand side of R formulas (what rma.uni needs).

Supported: ``+``, ``-``, ``0``/``1`` (intercept), ``a*b``, ``a:b``, ``a/b`` (nesting, ``a + a:b``), ``a %in% b``, ``(a+b)^2``, ``factor(x)``/``as.factor(x)``, ``I(expr)``,
``poly(x, n[, raw=TRUE])`` (also ``poly(x=a, degree=n, simple=TRUE)`` and several variables, ``poly(a, b, degree=n)``),
``log/log2/log10/exp/sqrt/abs/scale(x)``; character variables become treatment-coded
factors.  Column names follow R's term labels (``a:b``, ``I(a^2)``, ``poly(a, 2)1``, ``poly(a, 1)``, ``poly(a, b, degree = 2)1.1``)."""
import itertools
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
    e = re.sub(r"([+\-*])", r" \1 ", e)          # R writes "a/b" and "a^b" without spaces
    e = e.replace(",", ", ")
    e = re.sub(r"\( ([+\-]) ", r"(\1", e)
    e = re.sub(r"(\d)e ([+\-]) (\d)", r"\1e\2\3", e)
    e = e.replace("=", " = ") if "=" in e else e
    return e


def _colvals(data, name):
    if data is None:
        raise FormulaError("object '%s' not found" % name)
    try:
        return data[name]
    except (KeyError, IndexError, TypeError):
        raise FormulaError("object '%s' not found" % name)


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
    names = set(re.findall(r"(?<![A-Za-z0-9_.])[A-Za-z_.][A-Za-z0-9_.]*", py)) - set(_FUN) - {"pi", "e", "I"}
    env = dict(_FUN)
    env["I"] = lambda v: v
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


_NUM_RE = r"[0-9]+(?:\.[0-9]*)?(?:[eE][+\-]?[0-9]+)?L?"


def _poly_term(inner, data, k):
    """R: poly(x, ..., degree = 1, coefs = NULL, raw = FALSE, simple = FALSE) as a model term.

    'x', 'degree', 'raw' and 'simple' by name; the first unnamed argument is 'x' when 'x' is not named.  A single
    further argument holding one number is the degree (R: poly(x, 2), also poly(x, deg = 2)); further variables
    give R's polym(): the products of the columns of the single polynomials up to total degree 'degree', with
    column names such as "1.0", "0.1", "1.1".  The label is the call as R deparses it, and a term of one column
    carries no suffix (R: "poly(x, 1)", not "poly(x, 1)1")."""
    args = [a for _, a in _split_top(inner, ",")]
    deg, raw, x_expr, dots, shown = 1, False, None, [], []
    unnamed = []
    for a in args:
        nv = re.fullmatch(r"([A-Za-z.][A-Za-z0-9_.]*)=(?!=)(.*)", a.replace(" ", ""))
        name, val = (nv.group(1), nv.group(2)) if nv else (None, a.replace(" ", ""))
        num = re.fullmatch(_NUM_RE, val) is not None
        dval = (val[:-1] if val.endswith("L") else val) if num else _deparse(val)
        shown.append(dval if name is None else "%s = %s" % (name, dval))
        if name == "x":
            x_expr = val
        elif name == "degree":
            deg = val
        elif name in ("raw", "simple"):
            if val not in ("T", "TRUE", "F", "FALSE"):
                raise FormulaError("Unsupported value '%s' for argument '%s' of poly()." % (val, name))
            if name == "raw":
                raw = val in ("T", "TRUE")
        elif name == "coefs":
            if val != "NULL":
                raise FormulaError("Argument 'coefs' of poly() is not supported.")
        elif name is None:
            unnamed.append((val, num))
        else:
            dots.append((val, num))
    if x_expr is None:
        if not unnamed:
            raise FormulaError("argument \"x\" is missing, with no default")
        x_expr = unnamed.pop(0)[0]
    dots = unnamed + dots          # (only their number and kind matter below)
    if len(dots) == 1 and dots[0][1]:
        deg, dots = dots[0][0], []
    if any(num for _, num in dots):
        raise FormulaError("arguments must have the same length")
    try:
        degf = float(str(deg)[:-1] if str(deg).endswith("L") else deg)
    except ValueError:
        raise FormulaError("Unsupported value '%s' for argument 'degree' of poly()." % deg)
    if degf != int(degf) or degf < 1:
        raise FormulaError("'degree' must be at least 1")
    deg = int(degf)
    lab = "poly(%s)" % ", ".join(shown)
    xs = [_eval_expr(e, data, k) for e in [x_expr] + [d[0] for d in dots]]
    if len(xs) == 1:
        P = _poly(xs[0], deg, raw)
        return ("num", P, [lab] if deg == 1 else [lab + str(j + 1) for j in range(deg)])
    # R: polym()
    nd = len(xs)
    polys = [np.column_stack([np.ones(k), _poly(x, deg, raw)]) for x in xs]
    grid = [z[::-1] for z in itertools.product(range(deg + 1), repeat=nd)]   # expand.grid(): first varies fastest
    grid = [z for z in grid if 0 < sum(z) <= deg]
    cols = []
    for z in grid:
        c = np.ones(k)
        for i in range(nd):
            c = c * polys[i][:, z[i]]
        cols.append(c)
    return ("num", np.column_stack(cols), [lab + ".".join(str(v) for v in z) for z in grid])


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
        return _poly_term(m.group(1), data, k)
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


def _tokenise(rhs):
    """Split a formula right-hand side into operators, parentheses and atoms (a name, number or call such as I(x^2))."""
    toks, i, n = [], 0, len(rhs)
    while i < n:
        if rhs.startswith("%in%", i):
            toks.append("%in%")
            i += 4
        elif rhs[i] in "+-*/:^()":
            toks.append(rhs[i])
            i += 1
        else:
            j = i
            while j < n and (rhs[j].isalnum() or rhs[j] in "_."):
                j += 1
            if j == i:
                raise FormulaError("Unsupported term '%s' in formula." % rhs[i:])
            if j < n and rhs[j] == "(":          # a function call: take the balanced parentheses with it
                depth = 0
                while j < n:
                    depth += (rhs[j] == "(") - (rhs[j] == ")")
                    j += 1
                    if depth == 0:
                        break
                if depth != 0:
                    raise FormulaError("Unbalanced parentheses in formula.")
            toks.append(rhs[i:j])
            i = j
    return toks


def _cross(A, B):
    """Interactions of two term lists (every term of A with every term of B), without duplicates."""
    out = []
    for x in A:
        for y in B:
            t = frozenset(x | y)
            if t not in out:
                out.append(t)
    return out


def _union(*lists):
    out = []
    for L in lists:
        for t in L:
            if t not in out:
                out.append(t)
    return out


def _expand_terms(rhs):
    """-> (has_intercept, [term tuple of atom strings, ...] in R order).

    Handles ``+ - * / : %in% ^`` and parentheses with R's precedence.  As in R's ``terms()``, the atoms of a term
    are written in the order in which the variables first appear in the formula, and the terms are ordered by
    degree (ties in order of appearance)."""
    rhs = rhs.replace(" ", "")
    if rhs.startswith("~"):
        rhs = rhs[1:]
    toks = _tokenise(rhs)
    pos = [0]
    order = []                                   # variables in order of first appearance

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def take():
        t = peek()
        pos[0] += 1
        return t

    def primary():
        t = take()
        if t is None:
            raise FormulaError("Incomplete formula.")
        if t == "(":
            r = sum_()
            if take() != ")":
                raise FormulaError("Unbalanced parentheses in formula.")
            return r
        if t in ("+", "-", "*", "/", ":", "^", ")", "%in%"):
            raise FormulaError("Unsupported term '%s' in formula." % rhs)
        if t in ("0", "1"):
            return [("marker", t)]
        if t not in order:
            order.append(t)
        return [frozenset([t])]

    def power():
        r = primary()
        if peek() == "^":
            take()
            e = take()
            if e is None or not e.isdigit() or int(e) < 1:
                raise FormulaError("Unsupported power in formula.")
            base = r
            for _ in range(int(e) - 1):
                r = _union(r, _cross(r, base))
        return r

    def inop():
        r = power()
        while peek() in ("%in%", ":"):
            take()
            r = _cross(r, power())
        return r

    def cross():
        r = inop()
        while peek() in ("*", "/"):
            op = take()
            B = inop()
            if op == "*":
                r = _union(r, B, _cross(r, B))
            else:                                # a/b = a + (all of a):b
                allA = frozenset().union(*[t for t in r if not isinstance(t, tuple)]) if r else frozenset()
                r = _union(r, _cross([allA], B))
        return r

    def sum_():
        items = []                               # terms, with intercept markers
        sign = "+"
        if peek() in ("+", "-"):
            sign = take()
        while True:
            r = cross()
            for t in r:
                if isinstance(t, tuple):         # intercept marker
                    on = (t[1] == "1") == (sign == "+")
                    items = [x for x in items if not isinstance(x, tuple)] + [("marker", "1" if on else "0")]
                elif sign == "+":
                    if t not in items:
                        items.append(t)
                else:
                    items = [x for x in items if x != t]
            if peek() in ("+", "-"):
                sign = take()
            else:
                return items

    items = sum_()
    if pos[0] != len(toks):
        raise FormulaError("Unsupported term '%s' in formula." % rhs)
    has_int = True
    for t in items:
        if isinstance(t, tuple):
            has_int = t[1] == "1"
    terms = [tuple(sorted(t, key=order.index)) for t in items if not isinstance(t, tuple)]
    terms.sort(key=len)          # stable: main effects, then 2-way, ... in order of appearance
    return has_int, terms


def model_matrix_rhs(rhs, data, k):
    """Design matrix of a right-hand-side formula string evaluated in ``data`` (``k`` rows): returns (X, names).

    Internal helper used by the fitters; R's ``model.matrix()`` of a fitted model is ``metafor.model_matrix``."""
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
                # R's coding rule: a factor gets contrasts when the term with that factor removed (its margin)
                # is in the model (the empty margin is the intercept); otherwise it gets one column per level
                margin = [x for i_, x in enumerate(term) if i_ != j]
                if not margin:
                    contrasts = has_int or not full_first
                    full_first = False
                else:
                    contrasts = any(set(t_) == set(margin) for t_ in terms)
                use = levels[1:] if contrasts else levels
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


# kept under the old name for the modules that import it (rma_uni.py, mf_options.py)
model_matrix = model_matrix_rhs
