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


def _deparse_simple(expr):
    e = expr.replace(" ", "")
    e = re.sub(r"([+\-*])", r" \1 ", e)          # R writes "a/b" and "a^b" without spaces
    e = e.replace(",", ", ")
    e = re.sub(r"\( ([+\-]) ", r"(\1", e)
    e = re.sub(r"(\d)e ([+\-]) (\d)", r"\1e\2\3", e)
    e = e.replace("=", " = ") if "=" in e else e
    return e


def _deparse(expr):
    """The expression as R's deparse() writes it (the term label)."""
    try:
        return _dep(_parse_expr(expr))
    except FormulaError:
        return _deparse_simple(expr)


def _colvals(data, name):
    if data is None:
        raise FormulaError("object '%s' not found" % name)
    try:
        v = data[name]
    except (KeyError, IndexError, TypeError):
        raise FormulaError("object '%s' not found" % name)
    dtype = getattr(v, "dtype", None)
    if hasattr(dtype, "na_value") and getattr(dtype, "categories", None) is None and hasattr(v, "isna"):
        # a pandas nullable column ("Float64", "Int64", "boolean", "string"): its missing values (pd.NA) as NaN / None
        miss = np.asarray(v.isna(), dtype=bool)
        kind = getattr(dtype, "kind", "O")
        if kind in "iuf":
            return v.to_numpy(dtype=float, na_value=np.nan) if miss.any() else v.to_numpy(dtype=float if kind == "f" else np.int64)
        if kind == "b" and not miss.any():
            return v.to_numpy(dtype=bool)
        return np.array([None if m else z for z, m in zip(v.tolist(), miss)], dtype=object)
    return v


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
    """Evaluate a numeric R expression (inside poly(), scale() ...) over the data columns: a float vector of length k."""
    v = _ev(_parse_expr(expr), data, k)
    try:
        return np.broadcast_to(_as_num(v), (k,)).copy()
    except ValueError:
        raise FormulaError("variable lengths differ (found for '%s')" % expr)


def _poly(x, degree, raw=False):
    if raw:
        return np.column_stack([x ** j for j in range(1, degree + 1)])
    ok = ~np.isnan(x)
    if not ok.all():
        raise FormulaError("missing values are not allowed in 'poly'")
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


class _OrderedLevels(list):
    """The levels of an ordered factor."""
    ordered = True


def categorical_column(v):
    """A pandas categorical (Series or Categorical) as R holds a factor: (values, levels), both character strings
    (None = NA); the levels of an ordered one are marked as such."""
    levels = [_level_label(c) for c in v.dtype.categories]
    values = np.array([None if c < 0 else levels[c] for c in getattr(v, "cat", v).codes], dtype=object)
    return values, _OrderedLevels(levels) if v.dtype.ordered else levels


def factor_info(data, name, v=None):
    """-> (levels, ordered) of the factor column ``name`` of ``data``; (None, False) when it is not a factor.

    Covers the port's Factor / RFactor, pandas categoricals and the factor columns of an escalc object."""
    if v is None:
        v = data[name]
    if hasattr(v, "levels"):
        return list(v.levels), bool(getattr(v, "ordered", False))
    dtype = getattr(v, "dtype", None)
    cats = getattr(dtype, "categories", None)
    if cats is not None:
        return list(cats), bool(dtype.ordered)
    lv = dict(getattr(data, "_factor_levels", None) or {}).get(name)
    meta = getattr(data, "_meta", None)
    if meta is not None:
        lv = dict(zip(meta.names, meta.levels)).get(name)
    # levels left over from before the column was replaced do not count
    if lv is not None and all(z in lv for z in v if isinstance(z, str)):
        return lv, bool(getattr(lv, "ordered", False))
    return None, False


def keep_factor(data, name, values):
    """``values`` (rows taken from the column ``name`` of ``data``), as a Factor when that column is one."""
    levels, ordered = factor_info(data, name)
    if levels is None:
        return values
    from .reshape import Factor
    values = [None if isinstance(v, (float, np.floating)) and v != v else v for v in values]   # missing rows are NA
    return Factor(values, levels, ordered)


def _factor_levels(v, known=None):
    if hasattr(v, "as_list"):                    # RFactor
        v_ = v.as_list()
    else:
        v_ = v
    arr = list(np.atleast_1d(np.asarray(v_, dtype=object)))
    miss = np.array([(z is None) or (isinstance(z, float) and math.isnan(z)) for z in arr])
    if known is not None:
        levels = list(known)
    else:
        vals = [z for z, m in zip(arr, miss) if not m]
        if vals and all(isinstance(z, str) for z in vals):
            from .reshape import _ckey                     # R sorts character levels by locale collation, not code point
            levels = sorted(set(vals), key=_ckey)
        else:
            try:
                levels = sorted(set(vals))
            except TypeError:
                levels = sorted(set(vals), key=str)
    return arr, miss, levels


def _is_logical(v):
    vals = [z for z in np.atleast_1d(np.asarray(v, dtype=object)) if not (z is None or type(z).__name__ == "NAType" or (isinstance(z, float) and math.isnan(z)))]
    return bool(vals) and all(isinstance(z, (bool, np.bool_)) for z in vals)


def _level_label(v):
    if isinstance(v, (bool, np.bool_)):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (float, np.floating)) and float(v).is_integer():
        return str(int(v))
    return str(v)


# ---------------------------------------------------------------------------------------------------------------
# R expressions inside a formula term (I(...), log(...), factor(x, levels = ...), ...)
#
# Values are held as R holds them: numeric and logical vectors as float arrays with NaN for NA, character
# vectors as object arrays with None for NA.  Comparisons and logical operators carry NA as in R, so a row
# with a missing value stays missing and is dropped by the fitter, as R drops it.

class _RV:
    """An R vector: kind 'num', 'lgl', 'chr' or 'null'."""
    __slots__ = ("kind", "a", "isint")

    def __init__(self, kind, a, isint=False):
        self.kind, self.a, self.isint = kind, a, isint


_TOK_RE = re.compile(r"""\s*(?:
  (?P<num>(?:0[xX][0-9a-fA-F]+|(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+\-]?[0-9]+)?)L?)
 |(?P<str>"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')
 |(?P<name>[A-Za-z._][A-Za-z0-9._]*)
 |(?P<op>%[^%\s]*%|&&|\|\||==|!=|<=|>=|\*\*|[-+*/^<>!&|:(),=])
)""", re.X)
_CMP = ("==", "!=", "<", ">", "<=", ">=")
_CONST = {"TRUE": ("lgl", 1.0), "T": ("lgl", 1.0), "FALSE": ("lgl", 0.0), "F": ("lgl", 0.0), "NA": ("lgl", np.nan),
          "NA_real_": ("num", np.nan), "NA_integer_": ("num", np.nan), "NaN": ("num", np.nan), "Inf": ("num", np.inf),
          "pi": ("num", math.pi)}


def _nospace(s):
    """`s` without blanks, except those inside quotes."""
    out, q = [], None
    for ch in s:
        if q:
            out.append(ch)
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
            out.append(ch)
        elif not ch.isspace():
            out.append(ch)
    return "".join(out)


def _parse_expr(text):
    """Parse an R expression into a small tree, with R's operator precedence."""
    toks, i = [], 0
    text = text.strip()
    while i < len(text):
        m = _TOK_RE.match(text, i)
        if not m or m.end() == i:
            raise FormulaError("Cannot parse '%s' in formula." % text)
        tok = m.group(m.lastgroup)
        toks.append((m.lastgroup, "^" if tok == "**" else tok))      # R's parser reads ** as ^
        i = m.end()
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else (None, None)

    def take():
        t = peek()
        pos[0] += 1
        return t

    def isop(*ops):
        t = peek()
        return t[0] == "op" and t[1] in ops

    def binary(sub, ops, special=False):
        def level():
            r = sub()
            while (peek()[0] == "op" and peek()[1].startswith("%")) if special else isop(*ops):
                op = take()[1]
                r = ("bin", op, r, sub())
            return r
        return level

    def primary():
        kind, v = take()
        if kind == "num":
            return ("num", v)
        if kind == "str":
            body = re.sub(r"\\(.)", r"\1", v[1:-1])
            return ("str", body)
        if kind == "name":
            node = ("name", v)
        elif kind == "op" and v == "(":
            node = ("paren", expr())
            if take() != ("op", ")"):
                raise FormulaError("Unbalanced parentheses in '%s'." % text)
        else:
            raise FormulaError("Cannot parse '%s' in formula." % text)
        while isop("("):
            if node[0] != "name":
                raise FormulaError("Cannot parse '%s' in formula." % text)
            take()
            args = []
            while not isop(")"):
                nm = None
                if peek()[0] == "name" and pos[0] + 1 < len(toks) and toks[pos[0] + 1] == ("op", "="):
                    nm = take()[1]
                    take()
                args.append((nm, expr()))
                if isop(","):
                    take()
                elif not isop(")"):
                    raise FormulaError("Cannot parse '%s' in formula." % text)
            take()
            node = ("call", node[1], args)
        return node

    def power():
        r = primary()
        if isop("^"):
            take()
            r = ("bin", "^", r, unary())
        return r

    def unary():
        if isop("-", "+"):
            return ("un", take()[1], unary())
        if isop("!"):
            take()
            return ("un", "!", not_())
        return power()

    range_ = binary(unary, (":",))
    special = binary(range_, (), special=True)
    prod = binary(special, ("*", "/"))
    sum_ = binary(prod, ("+", "-"))

    def cmp_():
        r = sum_()
        if isop(*_CMP):
            op = take()[1]
            r = ("bin", op, r, sum_())
        return r

    def not_():
        if isop("!"):
            take()
            return ("un", "!", not_())
        return cmp_()

    and_ = binary(not_, ("&", "&&"))
    expr = binary(and_, ("|", "||"))
    node = expr()
    if pos[0] != len(toks):
        raise FormulaError("Cannot parse '%s' in formula." % text)
    return node


def _r_num(v):
    """A double as R's as.character() and deparse() write it (15 significant digits)."""
    v = float(v)
    if v != v:
        return "NaN"
    if math.isinf(v):
        return "Inf" if v > 0 else "-Inf"
    if v == 0:
        return "0"
    ref = float("%.14e" % v)
    for nsig in range(1, 16):
        s = "%.*e" % (nsig - 1, v)
        if float(s) == ref:
            break
    mant, ex = s.split("e")
    ex = int(ex)
    sci = "%se%s%02d" % (mant, "-" if ex < 0 else "+", abs(ex))
    fixed = "%.*f" % (max(0, nsig - 1 - ex), ref)
    return fixed if len(fixed) <= len(sci) else sci


def _num_token(v):
    isint = v.endswith("L")
    if isint:
        v = v[:-1]
    return (float(int(v, 16)) if v[:2].lower() == "0x" else float(v)), isint


def _dep(n):
    """R's deparse() of a parsed expression."""
    t = n[0]
    if t == "num":
        return _r_num(_num_token(n[1])[0])
    if t == "str":
        return '"%s"' % n[1].replace("\\", "\\\\").replace('"', '\\"')
    if t == "name":
        return n[1]
    if t == "paren":
        return "(%s)" % _dep(n[1])
    if t == "un":
        return n[1] + _dep(n[2])
    if t == "bin":
        tight = n[1] in ("/", "^", ":", "%%", "%/%")
        return ("%s%s%s" if tight else "%s %s %s") % (_dep(n[2]), n[1], _dep(n[3]))
    return "%s(%s)" % (n[1], ", ".join(_dep(a) if nm is None else "%s = %s" % (nm, _dep(a)) for nm, a in n[2]))


def _isna(z):
    return z is None or (isinstance(z, (float, np.floating)) and z != z) or type(z).__name__ in ("NAType", "NaTType")


def _rv_col(data, name, k):
    """A data column as an R vector."""
    v = _colvals(data, name)
    known, _ = factor_info(data, name, v)
    if known is not None:                         # a factor: its labels
        if getattr(getattr(v, "dtype", None), "categories", None) is not None:
            vals = categorical_column(v)[0]
        else:
            vals = v.as_list() if hasattr(v, "as_list") else getattr(v, "values", v)
        arr = np.array([None if _isna(z) else str(z) for z in vals], dtype=object)
    else:
        raw = np.atleast_1d(np.asarray(v, dtype=object))
        vals = [z for z in raw if not _isna(z)]
        if any(isinstance(z, str) for z in vals):
            arr = np.array([None if _isna(z) else (z if isinstance(z, str) else _chr1(z)) for z in raw], dtype=object)
        else:
            arr = None
    if arr is not None:
        if len(arr) != k:
            raise FormulaError("Variable '%s' has the wrong length." % name)
        return _RV("chr", arr)
    logical = bool(vals) and all(isinstance(z, (bool, np.bool_)) for z in vals)
    isint = bool(vals) and not logical and all(isinstance(z, (int, np.integer)) for z in vals)
    try:
        num = np.array([np.nan if _isna(z) else z for z in raw], dtype=float)
    except (TypeError, ValueError):
        raise FormulaError("Variable '%s' cannot be used in a formula expression." % name)
    if len(num) != k:
        raise FormulaError("Variable '%s' has the wrong length." % name)
    return _RV("lgl" if logical else "num", num, isint)


def _chr1(z, isint=False):
    if isinstance(z, (bool, np.bool_)):
        return "TRUE" if z else "FALSE"
    if isinstance(z, (int, np.integer)) or (isint and float(z).is_integer()):
        return str(int(z))
    return _r_num(z)


def _as_num(v):
    if v.kind in ("num", "lgl"):
        return v.a
    raise FormulaError("non-numeric argument to mathematical function or binary operator")


def _as_lgl(v):
    if v.kind == "lgl":
        return v.a
    if v.kind == "num":
        return np.where(np.isnan(v.a), np.nan, (v.a != 0).astype(float))
    raise FormulaError("operations are possible only for numeric, logical or complex types")


def _as_chr(v):
    if v.kind == "chr":
        return v.a
    if v.kind == "lgl":
        return np.array([None if z != z else ("TRUE" if z else "FALSE") for z in v.a], dtype=object)
    return np.array([None if z != z else _chr1(z, v.isint) for z in v.a], dtype=object)


def _scalar_flag(v, what):
    a = _as_lgl(v)
    if len(a) != 1 or a[0] != a[0]:
        raise FormulaError("Argument '%s' must be TRUE or FALSE." % what)
    return bool(a[0])


def _nan_warn(out, *ins):
    """R's warning for NaN made from non-NaN input."""
    made = np.isnan(out)
    for x in ins:
        made = made & ~np.isnan(x)
    if np.any(made):
        from ._warn import warn
        warn("NaNs produced")
    return out


def _math1(f, warns=False):
    def g(args, named):
        if len(args) != 1 or named:
            raise FormulaError("Unsupported arguments in a function call in the formula.")
        x = _as_num(args[0])
        with np.errstate(all="ignore"):
            out = f(x)
        return _RV("num", _nan_warn(out, x) if warns else out)
    return g


def _log(args, named):
    if len(args) + len(named) > 2 or set(named) - {"base"} or not args:
        raise FormulaError("Unsupported arguments of log() in the formula.")
    x = _as_num(args[0])
    base = named.get("base", args[1] if len(args) > 1 else None)
    with np.errstate(all="ignore"):
        if base is None:
            out = np.log(x)
        else:                                  # R (arithmetic.c, logbase): log10() and log2() for these two bases
            bs = _as_num(base)
            out = np.log10(x) if np.all(bs == 10) else (np.log2(x) if np.all(bs == 2) else np.log(x) / np.log(bs))
    return _RV("num", _nan_warn(out, x))


def _round(args, named):
    if len(args) + len(named) > 2 or set(named) - {"digits"} or not args:
        raise FormulaError("Unsupported arguments of round() in the formula.")
    d = named.get("digits", args[1] if len(args) > 1 else None)
    d = 0 if d is None else int(_as_num(d)[0])
    return _RV("num", np.round(_as_num(args[0]), d))


def _narm(named, fname):
    if set(named) - {"na.rm"}:
        raise FormulaError("Unsupported arguments of %s() in the formula." % fname)
    return _scalar_flag(named["na.rm"], "na.rm") if "na.rm" in named else False


def _summary(fname, f):
    def g(args, named):
        narm = _narm(named, fname)
        if not args:
            raise FormulaError("Unsupported arguments of %s() in the formula." % fname)
        x = np.concatenate([np.atleast_1d(_as_num(a)) for a in args])
        if narm:
            x = x[~np.isnan(x)]
        with np.errstate(all="ignore"):
            return _RV("num", np.atleast_1d(np.asarray(f(x), dtype=float)))
    return g


def _anyall(fname):
    def g(args, named):
        narm = _narm(named, fname)
        x = np.concatenate([np.atleast_1d(_as_lgl(a)) for a in args]) if args else np.zeros(0)
        na = np.isnan(x)
        if fname == "any":
            out = 1.0 if np.any(x[~na] == 1) else (np.nan if (na.any() and not narm) else 0.0)
        else:
            out = 0.0 if np.any(x[~na] == 0) else (np.nan if (na.any() and not narm) else 1.0)
        return _RV("lgl", np.array([out]))
    return g


def _pm(fname, f, fna):
    def g(args, named):
        narm = _narm(named, fname)
        if not args:
            raise FormulaError("no arguments")
        out = _as_num(args[0])
        for a in args[1:]:
            out = (fna if narm else f)(out, _as_num(a))
        return _RV("num", np.asarray(out, dtype=float))
    return g


def _kind_max(vals):
    for kd in ("chr", "num", "lgl"):
        if any(v.kind == kd for v in vals):
            return kd
    return "lgl"


def _coerce(v, kind):
    return _as_chr(v) if kind == "chr" else (_as_lgl(v) if kind == "lgl" and v.kind == "lgl" else _as_num(v))


def _c(args, named):
    vals = [v for v in list(args) + list(named.values()) if v.kind != "null"]
    if not vals:
        return _RV("null", np.zeros(0))
    kind = _kind_max(vals)
    parts = [np.atleast_1d(_coerce(v, kind)) for v in vals]
    if kind == "chr":
        return _RV("chr", np.array([z for p in parts for z in p], dtype=object))
    return _RV(kind, np.concatenate(parts), all(v.isint for v in vals))


def _ifelse(args, named):
    a = dict(zip(("test", "yes", "no"), args))
    a.update(named)
    if set(a) != {"test", "yes", "no"}:
        raise FormulaError("ifelse() needs the arguments 'test', 'yes' and 'no'.")
    test = _as_lgl(a["test"])
    n = len(test)
    use = [a["test"] if a["test"].kind == "lgl" else _RV("lgl", test)]
    if np.any(test == 1):
        use.append(a["yes"])
    if np.any(test == 0):
        use.append(a["no"])
    kind = _kind_max(use)

    def rep(v):
        x = np.atleast_1d(_coerce(v, kind))
        if len(x) == 0:
            raise FormulaError("replacement has length zero")
        return np.resize(x, n)
    if kind == "chr":
        out = np.array([None] * n, dtype=object)
    else:
        out = np.full(n, np.nan)
    for flag, key in ((1, "yes"), (0, "no")):
        sel = test == flag
        if sel.any():
            out[sel] = rep(a[key])[sel]
    return _RV(kind, out)


def _match_in(x, table):
    if table.kind == "null":
        return _RV("lgl", np.zeros(len(x.a)))
    if x.kind == "chr" or table.kind == "chr":
        tab = set(_as_chr(table))
        return _RV("lgl", np.array([1.0 if z in tab else 0.0 for z in _as_chr(x)]))
    tab = table.a
    tabset = set(tab[~np.isnan(tab)])
    hasna = bool(np.isnan(tab).any())
    return _RV("lgl", np.array([1.0 if ((z != z and hasna) or z in tabset) else 0.0 for z in x.a]))


def _nchar(args, named):
    if len(args) != 1 or named:
        raise FormulaError("Unsupported arguments of nchar() in the formula.")
    if args[0].kind == "lgl":
        return _RV("num", np.array([2.0 if z != z else float(len("TRUE" if z else "FALSE")) for z in args[0].a]))
    return _RV("num", np.array([np.nan if z is None else float(len(z)) for z in _as_chr(args[0])]))


def _as_numeric(args, named):
    if len(args) != 1 or named:
        raise FormulaError("Unsupported arguments in a function call in the formula.")
    v = args[0]
    if v.kind != "chr":
        return _RV("num", v.a.astype(float))
    out, bad = np.full(len(v.a), np.nan), False
    for i, z in enumerate(v.a):
        if z is not None:
            try:
                out[i] = float(z)
            except ValueError:
                bad = True
    if bad:
        from ._warn import warn
        warn("NAs introduced by coercion")
    return _RV("num", out)


def _one(args, named):
    if len(args) != 1 or named:
        raise FormulaError("Unsupported arguments in a function call in the formula.")
    return args[0]


def _seqsum(x):
    """Sum in R's order (left to right)."""
    s = 0.0
    for z in x:
        s += float(z)
    return s


def _rmean(x):
    """R: mean() of a double vector (a sum, then one correction pass)."""
    n = len(x)
    if n == 0:
        return np.nan
    s = _seqsum(x) / n
    if math.isfinite(s):
        s += _seqsum(x - s) / n
    return s


def _rvar(x):
    n = len(x)
    if n < 2:
        return np.nan
    return _seqsum((x - _rmean(x)) ** 2) / (n - 1)


_RFUN = {
    "log": _log, "log2": _math1(np.log2, True), "log10": _math1(np.log10, True), "log1p": _math1(np.log1p, True),
    "exp": _math1(np.exp), "expm1": _math1(np.expm1), "sqrt": _math1(np.sqrt, True), "abs": _math1(np.abs),
    "sin": _math1(np.sin, True), "cos": _math1(np.cos, True), "tan": _math1(np.tan, True),
    "tanh": _math1(lambda x: np.array([math.tanh(z) for z in np.ravel(x)], dtype=float).reshape(np.shape(x))),   # libm, as R
    "floor": _math1(np.floor), "ceiling": _math1(np.ceil), "trunc": _math1(np.trunc), "sign": _math1(np.sign),
    "round": _round, "c": _c, "ifelse": _ifelse,
    "is.na": lambda a, n: _RV("lgl", np.array([1.0 if z is None else 0.0 for z in _one(a, n).a]) if _one(a, n).kind == "chr"
                              else np.isnan(_one(a, n).a).astype(float)),
    "xor": lambda a, n: _logic("xor", *a) if len(a) == 2 and not n else _one([], 1),
    "isTRUE": lambda a, n: _RV("lgl", np.array([1.0 if (_one(a, n).kind == "lgl" and len(a[0].a) == 1 and a[0].a[0] == 1) else 0.0])),
    "isFALSE": lambda a, n: _RV("lgl", np.array([1.0 if (_one(a, n).kind == "lgl" and len(a[0].a) == 1 and a[0].a[0] == 0) else 0.0])),
    "any": _anyall("any"), "all": _anyall("all"),
    "mean": _summary("mean", _rmean), "sum": _summary("sum", _seqsum),
    "min": _summary("min", lambda x: np.min(x) if len(x) else np.inf),
    "max": _summary("max", lambda x: np.max(x) if len(x) else -np.inf),
    "sd": _summary("sd", lambda x: math.sqrt(_rvar(x))), "var": _summary("var", _rvar),
    "median": _summary("median", lambda x: np.median(x) if len(x) else np.nan),
    "pmin": _pm("pmin", np.minimum, np.fmin), "pmax": _pm("pmax", np.maximum, np.fmax),
    "as.numeric": _as_numeric, "as.double": _as_numeric,
    "as.integer": lambda a, n: _RV("num", np.trunc(_as_numeric(a, n).a), True),
    "as.logical": lambda a, n: _RV("lgl", _as_lgl(_one(a, n))),
    "as.character": lambda a, n: _RV("chr", _as_chr(_one(a, n))),
    "nchar": _nchar, "I": _one, "offset": _one,
}


def _logic(op, x, y):
    a, b = _as_lgl(x), _as_lgl(y)
    na = np.isnan(a) | np.isnan(b)
    if op == "&":
        return _RV("lgl", np.where((a == 0) | (b == 0), 0.0, np.where(na, np.nan, 1.0)))
    if op == "|":
        return _RV("lgl", np.where((a == 1) | (b == 1), 1.0, np.where(na, np.nan, 0.0)))
    return _RV("lgl", np.where(na, np.nan, (a != b).astype(float)))


def _ev(n, data, k):
    """Evaluate a parsed R expression over the data columns."""
    t = n[0]
    if t == "num":
        v, isint = _num_token(n[1])
        return _RV("num", np.array([v]), isint)
    if t == "str":
        return _RV("chr", np.array([n[1]], dtype=object))
    if t == "paren":
        return _ev(n[1], data, k)
    if t == "name":
        try:
            return _rv_col(data, n[1], k)
        except FormulaError:
            if n[1] in _CONST:
                kind, v = _CONST[n[1]]
                return _RV(kind, np.array([v]))
            if n[1] == "NULL":
                return _RV("null", np.zeros(0))
            if n[1] == "NA_character_":
                return _RV("chr", np.array([None], dtype=object))
            raise
    try:
        with np.errstate(all="ignore"):
            if t == "un":
                x = _ev(n[2], data, k)
                if n[1] == "!":
                    return _RV("lgl", 1.0 - _as_lgl(x))
                return _RV("num", -_as_num(x) if n[1] == "-" else +_as_num(x), x.isint)
            if t == "bin":
                op = n[1]
                x, y = _ev(n[2], data, k), _ev(n[3], data, k)
                if op == "%in%":
                    return _match_in(x, y)
                if op in ("&&", "||"):
                    if len(x.a) != 1 or len(y.a) != 1:
                        raise FormulaError("'length = %d' in coercion to 'logical(1)'" % max(len(x.a), len(y.a)))
                    return _logic(op[0], x, y)
                if op in ("&", "|"):
                    return _logic(op, x, y)
                if op in _CMP:
                    if x.kind == "chr" or y.kind == "chr":
                        a, b = _as_chr(x), _as_chr(y)
                        if op not in ("==", "!="):
                            from .reshape import _ckey
                        else:
                            _ckey = lambda z: z   # noqa: E731
                        f = {"==": lambda p, q: p == q, "!=": lambda p, q: p != q, "<": lambda p, q: p < q,
                             ">": lambda p, q: p > q, "<=": lambda p, q: p <= q, ">=": lambda p, q: p >= q}[op]
                        a, b = np.broadcast_arrays(a, b)
                        return _RV("lgl", np.array([np.nan if (p is None or q is None) else float(f(_ckey(p), _ckey(q)))
                                                    for p, q in zip(a, b)]))
                    a, b = _as_num(x), _as_num(y)
                    f = {"==": np.equal, "!=": np.not_equal, "<": np.less, ">": np.greater, "<=": np.less_equal,
                         ">=": np.greater_equal}[op]
                    return _RV("lgl", np.where(np.isnan(a) | np.isnan(b), np.nan, f(a, b).astype(float)))
                a, b = _as_num(x), _as_num(y)
                if op == ":":
                    if len(a) != 1 or len(b) != 1 or a[0] != a[0] or b[0] != b[0]:
                        raise FormulaError("Unsupported use of ':' inside a formula expression.")
                    step = 1.0 if b[0] >= a[0] else -1.0
                    return _RV("num", a[0] + step * np.arange(int(math.floor(abs(b[0] - a[0]) + 1e-10)) + 1), True)
                f = {"+": np.add, "-": np.subtract, "*": np.multiply, "/": np.divide, "^": np.power,
                     "%%": np.mod, "%/%": np.floor_divide}.get(op)
                if f is None:
                    raise FormulaError("Operator '%s' is not supported in formulas." % op)
                return _RV("num", np.asarray(f(a, b), dtype=float))
            # a function call
            if n[1] == "offset":
                _check_offset(_dep(n), data, k)
            f = _RFUN.get(n[1])
            if f is None:
                raise FormulaError("Function '%s()' is not supported in formulas." % n[1])
            args = [_ev(a, data, k) for nm, a in n[2] if nm is None]
            named = {nm: _ev(a, data, k) for nm, a in n[2] if nm is not None}
            return f(args, named)
    except FormulaError:
        raise
    except Exception as e:  # noqa
        raise FormulaError("Cannot evaluate '%s': %s" % (_dep(n), e))


def _check_offset(token, data, k):
    """R's model.frame() evaluates ``offset(object)``: one argument, found, of the length of the data (NAs stay)."""
    node = _parse_expr(token)
    args = node[2]
    if not args:
        raise FormulaError('argument "object" is missing, with no default')
    if len(args) > 1:
        raise FormulaError("unused argument (%s)" % ", ".join(_dep(a) if nm is None else "%s = %s" % (nm, _dep(a))
                                                              for nm, a in args[1:]))
    v = _ev(args[0][1], data, k)
    if len(v.a) != k:
        raise FormulaError("variable lengths differ (found for '%s')" % _dep(node))


def _rv_term(v, k, label):
    """An evaluated expression as a model term: a numeric column, or a factor for logical and character results."""
    if len(v.a) != k:
        raise FormulaError("variable lengths differ (found for '%s')" % label)
    if v.kind == "num":
        return ("num", v.a[:, None], [label])
    if v.kind == "lgl":
        miss = np.isnan(v.a)
        arr = [None if m else bool(z) for z, m in zip(v.a, miss)]
        return ("fac", arr, miss, [False, True], label, False)
    if v.kind == "chr":
        arr, miss, levels = _factor_levels(v.a)
        return ("fac", arr, miss, levels, label, False)
    raise FormulaError("invalid type (NULL) for variable '%s'" % label)


_FACTOR_ARGS = ("x", "levels", "labels", "exclude", "ordered")


def _factor_call(node, data, k):
    """R: factor(x, levels, labels = levels, exclude = NA, ordered = is.ordered(x)), as.factor(x), ordered(x, ...)."""
    fname, label = node[1], _dep(node)
    a, free = {}, list(_FACTOR_ARGS)
    for nm, arg in node[2]:
        if nm is not None:
            hit = [z for z in _FACTOR_ARGS if z == nm] or [z for z in _FACTOR_ARGS if z.startswith(nm)]
            if len(hit) != 1 or hit[0] in a:
                raise FormulaError("Argument '%s' of %s() is not supported in formulas." % (nm, fname))
            a[hit[0]] = arg
            free.remove(hit[0])
    for nm, arg in node[2]:
        if nm is None:
            if not free:
                raise FormulaError("Too many arguments in '%s'." % label)
            a[free.pop(0)] = arg
    if "x" not in a or (fname == "as.factor" and len(a) > 1):
        raise FormulaError("Unsupported arguments in '%s'." % label)
    xnode = a["x"]
    known, x_ordered = (None, False)
    if xnode[0] == "name":
        known, x_ordered = factor_info(data, xnode[1], _colvals(data, xnode[1]))
    x = _ev(xnode, data, k)
    xc = _as_chr(x)
    if len(xc) != k:
        raise FormulaError("variable lengths differ (found for '%s')" % label)
    hasna = any(z is None for z in xc)
    if "levels" in a:
        lv = _ev(a["levels"], data, k)
        levels = [] if lv.kind == "null" else list(_as_chr(lv))
        if len(set(levels)) != len(levels):
            raise FormulaError("factor level is duplicated in '%s'" % label)
    else:
        if known is not None:
            present = set(z for z in xc if z is not None)
            levels = [str(z) for z in known if (fname == "as.factor" or str(z) in present)]
        elif x.kind == "chr":
            from .reshape import _ckey
            levels = sorted(set(z for z in xc if z is not None), key=_ckey)
        else:
            vals = np.unique(x.a[~np.isnan(x.a)])
            levels = list(_as_chr(_RV(x.kind, vals, x.isint)))
        if hasna and fname != "as.factor":
            levels.append(None)
    excl = [None]
    if "exclude" in a:
        ex = _ev(a["exclude"], data, k)
        excl = [] if ex.kind == "null" else list(_as_chr(ex))
    levels = [z for z in levels if z not in excl]
    code = {z: i for i, z in enumerate(levels)}
    f = [code.get(z, -1) for z in xc]
    labels = ["NA" if z is None else z for z in levels]
    if "labels" in a:
        lb = _ev(a["labels"], data, k)
        lb = [] if lb.kind == "null" else ["NA" if z is None else z for z in _as_chr(lb)]
        if len(lb) == len(levels):
            labels = lb
        elif len(lb) == 1:
            labels = ["%s%d" % (lb[0], i + 1) for i in range(len(levels))]
        else:
            raise FormulaError("invalid 'labels'; length %d should be 1 or %d" % (len(lb), len(levels)))
    ordered = x_ordered or fname == "ordered"
    if "ordered" in a:
        ordered = _scalar_flag(_ev(a["ordered"], data, k), "ordered")
    ulab = list(dict.fromkeys(labels))                      # R merges levels that share a label
    miss = np.array([c < 0 for c in f])
    arr = [None if c < 0 else labels[c] for c in f]
    return ("fac", arr, miss, ulab, label, ordered)


_CUT_ARGS = ("x", "breaks", "labels", "include.lowest", "right", "dig.lab", "ordered_result")


def _formatc_g(v, dig):
    """R's formatC(v, digits = dig, width = 1): C's %.{dig}g, with Inf and -Inf written as R does."""
    if v != v:
        return "NaN"
    if math.isinf(v):
        return "Inf" if v > 0 else "-Inf"
    return "%.*g" % (dig, v + 0.0)


def _cut_call(node, data, k):
    """R: cut(x, breaks, labels = NULL, include.lowest = FALSE, right = TRUE, dig.lab = 3, ordered_result = FALSE).

    The level names follow R's cut.default: the breaks written by formatC() with ``dig.lab`` significant digits (more
    digits until they differ, up to 12), as ``(a,b]`` or ``[a,b)``, the first or last one closed when include.lowest."""
    label = _dep(node)
    a, free = {}, list(_CUT_ARGS)
    for nm, arg in node[2]:
        if nm is not None:
            hit = [z for z in _CUT_ARGS if z == nm] or [z for z in _CUT_ARGS if z.startswith(nm)]
            if len(hit) != 1 or hit[0] in a:
                raise FormulaError("Argument '%s' of cut() is not supported in formulas." % nm)
            a[hit[0]] = arg
            free.remove(hit[0])
    for nm, arg in node[2]:
        if nm is None:
            if not free:
                raise FormulaError("Too many arguments in '%s'." % label)
            a[free.pop(0)] = arg
    if "x" not in a:
        raise FormulaError('argument "x" is missing, with no default')
    if "breaks" not in a:
        raise FormulaError('argument "breaks" is missing, with no default')
    x = _ev(a["x"], data, k)
    if x.kind != "num":
        raise FormulaError("'x' must be numeric")
    xv = np.asarray(x.a, dtype=float)
    if len(xv) != k:
        raise FormulaError("variable lengths differ (found for '%s')" % label)
    br = _ev(a["breaks"], data, k)
    if br.kind != "num":
        raise FormulaError("Unsupported breaks in '%s'." % label)
    bv = np.asarray(br.a, dtype=float)
    right = _scalar_flag(_ev(a["right"], data, k), "right") if "right" in a else True
    lowest = _scalar_flag(_ev(a["include.lowest"], data, k), "include.lowest") if "include.lowest" in a else False
    dl = _ev(a["dig.lab"], data, k) if "dig.lab" in a else None
    dig = 3 if dl is None else int(dl.a[0])
    ordered = _scalar_flag(_ev(a["ordered_result"], data, k), "ordered_result") if "ordered_result" in a else False
    if len(bv) == 1:                                        # a number of intervals: equal-width breaks over the range
        if bv[0] != bv[0] or bv[0] < 2:
            raise FormulaError("invalid number of intervals")
        nb = int(bv[0] + 1)
        ok = xv[~np.isnan(xv)]
        if not len(ok):
            raise FormulaError("Unsupported breaks in '%s'." % label)
        lo, hi = float(ok.min()), float(ok.max())
        dx = hi - lo
        if dx == 0:
            dx = abs(lo) if lo != 0 else 1.0
            lo2, hi2 = lo - dx / 1000, hi + dx / 1000
            by = (hi2 - lo2) / (nb - 1)
            bv = np.array([lo2] + [lo2 + i * by for i in range(1, nb - 1)] + [hi2])
        else:
            by = (hi - lo) / (nb - 1)
            bv = np.array([lo] + [lo + i * by for i in range(1, nb - 1)] + [hi])
            bv[0], bv[-1] = lo - dx / 1000, hi + dx / 1000
    else:
        bv = np.sort(bv[~np.isnan(bv)])                     # R's sort.int() drops the NAs
        nb = len(bv)
    if len(set(bv.tolist())) != len(bv):
        raise FormulaError("'breaks' are not unique")
    codes = np.full(k, -1)
    for i, v in enumerate(xv):
        if v != v or nb < 2:
            continue
        for j in range(nb - 1):
            l, h = bv[j], bv[j + 1]
            if (l < v <= h) if right else (l <= v < h):
                codes[i] = j
                break
        else:
            if lowest and ((right and v == bv[0]) or (not right and v == bv[-1])):
                codes[i] = 0 if right else nb - 2
    miss = codes < 0
    lab = _ev(a["labels"], data, k) if "labels" in a else _RV("null", np.zeros(0))
    if lab.kind == "lgl" and len(lab.a) == 1 and lab.a[0] == 0:       # labels = FALSE: the integer codes
        return _rv_term(_RV("num", np.where(miss, np.nan, codes + 1.0), True), k, label)
    if lab.kind == "null":
        ch = None
        for d in range(dig, max(12, dig) + 1):
            ch = [_formatc_g(float(v), d) for v in bv]
            wid = max([len(c) for c, v in zip(ch, bv) if math.isinf(v)] or [0])      # formatC() pads Inf and -Inf alike
            ch = [c.rjust(wid) if math.isinf(v) else c for c, v in zip(ch, bv)]
            if all(ch[i] != ch[i + 1] for i in range(nb - 1)):
                break
        else:
            raise FormulaError("Unsupported breaks in '%s': R's labels need more than 12 significant digits." % label)
        names = [("(%s,%s]" if right else "[%s,%s)") % (ch[i], ch[i + 1]) for i in range(nb - 1)]
        if lowest and nb > 1:
            if right:
                names[0] = "[" + names[0][1:]
            else:
                names[-1] = names[-1][:-1] + "]"
    else:
        names = ["NA" if z is None else z for z in _as_chr(lab)]
        if len(names) != nb - 1:
            raise FormulaError("number of intervals and length of 'labels' differ")
    ulab = list(dict.fromkeys(names))                       # R merges levels that share a label
    arr = [None if c < 0 else names[c] for c in codes]
    return ("fac", arr, miss, ulab, label, ordered)


def _level_call(node, data, k):
    """R: droplevels(f, exclude) and relevel(f, ref) of a factor (a column of the data, or a factor-valued call such as
    relevel(droplevels(g), "a")); anything else stops, as in R.  Both generics pass any further arguments on unused."""
    fname, label = node[1], _dep(node)
    pos = [arg for nm, arg in node[2] if nm is None]
    named = {nm: arg for nm, arg in node[2] if nm is not None}
    second = "exclude" if fname == "droplevels" else "ref"
    if "x" in named:
        pos = [named["x"]] + pos
    if second in named:
        arg2 = named[second]
    else:
        arg2 = pos[1] if len(pos) > 1 else None
    if not pos:
        raise FormulaError('argument "x" is missing, with no default')
    x = pos[0]
    known, ordered, inner = (None, False, None)
    if x[0] == "name":
        known, ordered = factor_info(data, x[1], _colvals(data, x[1]))
    elif x[0] == "call" and x[1] in ("factor", "as.factor", "ordered", "cut", "relevel", "droplevels"):
        inner = _atom(_dep(x), data, k)
    if known is None and inner is None:
        if fname == "relevel":
            raise FormulaError("'relevel' only for (unordered) factors")
        cls = "character"
        if x[0] == "name":
            v = _colvals(data, x[1])
            if not _is_char(v):
                a = np.asarray(v)
                cls = ("logical" if _is_logical(v) else "c('integer', 'numeric')" if a.dtype.kind in "iu"
                       else "c('double', 'numeric')")
        raise FormulaError("no applicable method for 'droplevels' applied to an object of class \"%s\"" % cls)
    if inner is not None:
        _, arr, miss, levels, _lab, ordered = inner
        levels = list(levels)
    else:
        arr, miss, levels = _factor_levels(_colvals(data, x[1]), known)
    if fname == "droplevels":
        if arg2 is not None:                  # R: factor(x, exclude = exclude) drops those levels, their rows become NA
            ex = _ev(arg2, data, k)
            exc = list(_as_chr(ex)) if ex.kind != "null" else []
            exs = set(z for z in exc if z is not None)
            was_na = np.asarray(miss, dtype=bool)
            miss = np.array([bool(nm_) or str(z) in exs for z, nm_ in zip(arr, was_na)], dtype=bool)
            levels = [lv for lv in levels if str(lv) not in exs]
            if was_na.any() and None not in exc:   # R: an exclude without NA keeps NA as a level of its own (named "NA")
                arr = ["NA" if nm_ else z for z, nm_ in zip(arr, was_na)]
                miss = np.array([(not nm_) and mm for mm, nm_ in zip(miss, was_na)], dtype=bool)
                levels = levels + ["NA"]
        levels = [lv for lv in levels if any(not mm and z == lv for z, mm in zip(arr, miss))]
        return ("fac", arr, miss, levels, label, ordered)
    if ordered:
        raise FormulaError("'relevel' only for unordered factors")
    if arg2 is None:
        raise FormulaError('argument "ref" is missing, with no default')
    ref = _ev(arg2, data, k)
    if len(ref.a) != 1:
        raise FormulaError("'ref' must be of length one")
    if ref.kind == "chr":
        names = [str(lv) for lv in levels]
        if ref.a[0] is None or ref.a[0] not in names:
            raise FormulaError("'ref' must be an existing level")
        i = names.index(ref.a[0])
    elif ref.kind in ("num", "lgl"):
        r = float(ref.a[0])
        if r != r:
            raise FormulaError("'ref' must be an existing level")
        if r < 1 or r > len(levels):
            raise FormulaError("ref = %d must be in 1L:%d" % (int(r), len(levels)))
        i = int(r) - 1                        # R indexes with the truncated value
    else:
        raise FormulaError("'ref' must be an existing level")
    return ("fac", arr, miss, [levels[i]] + levels[:i] + levels[i + 1:], label, False)


def _atom(token, data, k):
    """-> ('num', matrix (k x m), [names]) or ('fac', arr, miss, levels, label, ordered)."""
    t = token.strip()
    if re.fullmatch(r"[A-Za-z_.][A-Za-z0-9_.]*", t):
        v = _colvals(data, t)
        known, ordered = factor_info(data, t, v)
        logical = known is None and _is_logical(v)
        if known is not None or logical or _is_char(v):
            arr, miss, levels = _factor_levels(v, [False, True] if logical else known)
            return ("fac", arr, miss, levels, t, ordered)
        return ("num", _numeric(v, k, t)[:, None], [t])
    node = _parse_expr(t)
    if node[0] != "call":
        raise FormulaError("Unsupported term '%s' in formula." % t)
    fname, args = node[1], node[2]
    if fname in ("factor", "as.factor", "ordered"):
        if fname != "ordered" and len(args) == 1 and args[0][0] is None and args[0][1][0] == "name":
            name = args[0][1][1]
            v = _colvals(data, name)
            known, ordered = factor_info(data, name, v)
            arr, miss, levels = _factor_levels(v, known)
            if known is not None and fname == "factor":      # R: factor(<factor>) drops the unused levels
                levels = [lv for lv in levels if any(not mm and z == lv for z, mm in zip(arr, miss))]
            return ("fac", arr, miss, levels, _dep(node), ordered)
        return _factor_call(node, data, k)
    if fname == "cut":
        return _cut_call(node, data, k)
    if fname in ("droplevels", "relevel"):
        return _level_call(node, data, k)
    if fname == "poly":
        return _poly_term(t[5:-1], data, k)
    if fname == "scale":
        if len(args) != 1 or args[0][0] is not None:
            raise FormulaError("Unsupported arguments in '%s'." % _dep(node))
        x = _eval_expr(_dep(args[0][1]), data, k)
        ok = ~np.isnan(x)                                   # R: scale() centres, then divides by sqrt(sum(x^2)/(n-1))
        xc = x - (_seqsum(x[ok]) / ok.sum() if ok.any() else np.nan)
        with np.errstate(all="ignore"):
            sc = math.sqrt(_seqsum(xc[ok] ** 2) / max(1, int(ok.sum()) - 1))
            return ("num", (xc / sc)[:, None], [_dep(node)])
    if fname == "I":
        if len(args) != 1 or args[0][0] is not None:
            raise FormulaError("Unsupported arguments in '%s'." % _dep(node))
        return _rv_term(_ev(args[0][1], data, k), k, _dep(node))
    if fname not in _RFUN:
        raise FormulaError("Unsupported term '%s' in formula: the function '%s()' is not supported." % (_dep(node), fname))
    return _rv_term(_ev(node, data, k), k, _dep(node))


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
                if rhs[i] in "<>=!&|":
                    raise FormulaError("A comparison or logical operator outside I() is not supported in formulas "
                                       "(found in '%s'): put the expression inside I()." % rhs)
                raise FormulaError("Unsupported term '%s' in formula." % rhs[i:])
            if j < n and rhs[j] == "(":          # a function call: take the balanced parentheses with it
                depth, q = 0, None
                while j < n:
                    if q:
                        q = None if rhs[j] == q else q
                    elif rhs[j] in "\"'":
                        q = rhs[j]
                    else:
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


def _power_of(tok):
    """The power of ``x^tok`` as R's terms() reads it: a numeric constant, truncated to an integer, that must be at
    least 2 (and below 2^31); anything else (``1``, ``0``, ``1.5``, a name, ``(2)``, ``-1``, TRUE, NA) -> None."""
    if tok is None:
        return None
    m = _TOK_RE.fullmatch(tok)
    if not m or m.lastgroup != "num":
        return None
    s = m.group("num")
    s = s[:-1] if s.endswith("L") else s
    try:
        v = float(int(s, 16)) if s[:2] in ("0x", "0X") else float(s)
    except ValueError:
        return None
    if not (2.0 <= v < 2147483648.0):
        return None
    return int(v)


def _expand_terms(rhs, offsets=None, variables=None):
    """-> (has_intercept, [term tuple of atom strings, ...] in R order).

    Handles ``+ - * / : %in% ^`` and parentheses with R's precedence.  As in R's ``terms()``, the atoms of a term
    are written in the order in which the variables first appear in the formula, and the terms are ordered by
    degree (ties in order of appearance).

    As in R, a term with an ``offset(...)`` variable in it is dropped from the terms (it is no model-matrix column);
    the offset atoms met are appended to the list ``offsets`` when one is given.  Every variable of the formula, also
    one in a deleted or multiplied-away term, is appended to the list ``variables``: R's model.frame() evaluates them all."""
    rhs = _nospace(rhs)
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
        if t.startswith("offset(") and offsets is not None and t not in offsets:
            offsets.append(t)
        return [frozenset([t])]

    def split(r):
        """-> (terms, intercept markers).  As in R, a constant 0 or 1 has no terms: it only sets the intercept."""
        return [t for t in r if not isinstance(t, tuple)], [t for t in r if isinstance(t, tuple)]

    def power():
        r = primary()
        if peek() == "^":
            take()
            e = take()
            n = _power_of(e)
            if n is None:
                raise FormulaError("invalid power in formula")
            base, marks = split(r)
            r = base
            for _ in range(n - 1):               # R: every term of the base with every term so far, in that order
                nxt = _cross(base, r)
                if nxt == r:                     # a fixed point: more powers add nothing
                    break
                r = nxt
            return r + marks
        return r

    def signed(f, plain):
        """The right-hand operand of a binary operator.  R reads a leading unary + or - there too: the sign binds
        looser than ``:`` and ``%in%``, tighter than ``*`` and ``/``.  A unary + changes nothing; a unary - has no
        terms (it deletes from nothing) and only flips the intercept marker of what it holds (x*-1 drops the
        intercept)."""
        if peek() not in ("+", "-"):
            return plain()
        nneg = 0
        while peek() in ("+", "-"):
            if take() == "-":
                nneg += 1
        r = f()
        if not nneg:
            return r
        flip = nneg % 2 == 1                     # every minus deletes the terms; only the intercept flips with parity
        return [("marker", ("0" if t[1] == "1" else "1") if flip else t[1]) for t in r if isinstance(t, tuple)]

    def inop():
        r = power()
        while peek() in ("%in%", ":"):
            op = take()
            A, ma = split(r)
            B, mb = split(signed(inop, power))
            if not A:                            # R: no terms on the left, no terms
                terms = []
            elif B:
                terms = _cross(A, B)
            else:                                # nothing on the right: ':' has none, '%in%' keeps the left
                terms = [] if op == ":" else A
            r = terms + ma + mb
        return r

    def cross():
        r = inop()
        while peek() in ("*", "/"):
            op = take()
            A, ma = split(r)
            B, mb = split(signed(inop, inop))
            if not A:
                terms = []
            elif op == "*":
                terms = _union(A, B, _cross(A, B))
            else:                                # a/b = a + (all of a):b
                terms = _union(A, _cross([frozenset().union(*A)], B))
            r = terms + ma + mb
        return r

    def sum_():
        items = []                               # terms, with intercept markers
        bin_ = "+"
        while True:
            nneg = 0                             # unary signs: any minus deletes the term from nothing (--x has no terms)
            while peek() in ("+", "-"):
                if take() == "-":
                    nneg += 1
            neg = nneg > 0
            r = cross()
            flip = (bin_ == "-") != (nneg % 2 == 1)      # only the intercept marker flips with the parity
            for t in r:
                if isinstance(t, tuple):         # intercept marker
                    on = (t[1] == "1") != flip
                    items = [x for x in items if not isinstance(x, tuple)] + [("marker", "1" if on else "0")]
                elif neg:
                    pass
                elif bin_ == "+":
                    if t not in items:
                        items.append(t)
                else:
                    items = [x for x in items if x != t]
            if peek() in ("+", "-"):
                bin_ = take()
            else:
                return items

    items = sum_()
    if pos[0] != len(toks):
        raise FormulaError("Unsupported term '%s' in formula." % rhs)
    if variables is not None:
        variables.extend(order)
    has_int = True
    for t in items:
        if isinstance(t, tuple):
            has_int = t[1] == "1"
    terms = [tuple(sorted(t, key=order.index)) for t in items if not isinstance(t, tuple)
             and not any(a.startswith("offset(") for a in t)]
    terms.sort(key=len)          # stable: main effects, then 2-way, ... in order of appearance
    return has_int, terms


def model_matrix_rhs(rhs, data, k):
    """Design matrix of a right-hand-side formula string evaluated in ``data`` (``k`` rows): returns (X, names).

    Internal helper used by the fitters; R's ``model.matrix()`` of a fitted model is ``metafor.model_matrix``."""
    offs, allvars = [], []
    has_int, terms = _expand_terms(rhs, offs, allvars)
    kept = set(a for t_ in terms for a in t_)
    # R's model.frame() evaluates every variable, kept in a term or not.  Measured against R 5.3-4: not when the model
    # has no terms but an intercept (-tanh(1), -relevel(g, ref = 0), 1*relevel(g, ref = 0) all give the intercept-only fit)
    every = bool(terms) or not has_int
    for v in allvars:
        if v in offs:                            # an offset is evaluated, then left out of X
            _check_offset(v, data, k)
        elif every and v not in kept and not re.fullmatch(_NUM_RE, v):
            _atom(v, data, k)
    cols, names = [], []
    if has_int:
        cols.append(np.ones(k))
        names.append("intrcpt")
    all_atoms = [[_atom(a, data, k) for a in term] for term in terms]
    forced = None            # R: with no intercept, the first factor (2+ levels) of the first term that has one is coded by dummies
    if not has_int:
        forced = next(((ti, j) for ti, at in enumerate(all_atoms) for j, a in enumerate(at)
                       if a[0] == "fac" and len(a[3]) > 1), None)
    for ti, term in enumerate(terms):
        atoms = all_atoms[ti]
        pieces = []          # each: (matrix, names) for one atom
        for j, a in enumerate(atoms):
            if a[0] == "num":
                pieces.append((a[1], a[2]))
            else:
                _, arr, miss, levels, lab, ordered = a
                # R's coding rule: a factor gets contrasts when the term with that factor removed (its margin)
                # is in the model (the empty margin is the intercept); otherwise it gets one column per level
                margin = [x for i_, x in enumerate(term) if i_ != j]
                # R's TermCode(): contrasts if the margin is empty or contained in a preceding term
                contrasts = (not margin) or any(set(margin) <= set(t_) for t_ in terms[:ti])
                if forced == (ti, j):
                    contrasts = False
                if len(levels) < 2:   # R: model.matrix() stops, with or without contrasts
                    raise FormulaError("contrasts can be applied only to factors with 2 or more levels")
                use = levels[1:] if contrasts else levels
                mat = np.column_stack([np.where(miss, np.nan, np.array([1.0 if (not mm and z == lv) else 0.0
                                                                         for z, mm in zip(arr, miss)]))
                                       for lv in use]) if use else np.zeros((k, 0))
                suffix = [_level_label(lv) for lv in use]
                if ordered and contrasts and use:   # R: contr.poly() for an ordered factor
                    P = _poly(np.arange(1.0, len(levels) + 1), len(levels) - 1)
                    pos = [next((i for i, lv in enumerate(levels) if not mm and z == lv), 0)
                           for z, mm in zip(arr, miss)]
                    mat = np.where(miss[:, None], np.nan, P[pos])
                    suffix = [".L", ".Q", ".C"][:len(use)] + ["^%d" % j for j in range(4, len(levels))]
                pieces.append((mat, ["%s%s" % (lab, s) for s in suffix]))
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
