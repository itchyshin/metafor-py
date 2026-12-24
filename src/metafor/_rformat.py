# SPDX-License-Identifier: GPL-2.0-or-later
"""R console layout for this version's generic containers (R: print.default, print.factor, print.data.frame,
printMatrix / printArray, print of a list).  Used by ``RFrame.format``, ``RArray.format``, ``RList.format``,
``RFactor.format`` and ``NamedVec.format``; each returns the lines that ``capture.output(print(x))`` gives in R
(width 80, default digits 7).  Scientific notation and multi-byte display widths are not handled."""

import math

import numpy as np

from ._print import df_lines, rformat_num

_WIDTH = 80


def _is_na(v):
    return v is None or (isinstance(v, (float, np.floating)) and math.isnan(v))


def _r_is_na(v):
    """True for R's NA_real_ (a NaN whose low word is 1954), False for any other NaN."""
    return (int(np.array([v], dtype=np.float64).view(np.uint64)[0]) & 0xFFFFFFFF) == 1954


def _kind(vals):
    """R type of a sequence of Python / numpy scalars: logical, integer, numeric or character."""
    vals = [v for v in vals if not _is_na(v)]
    if all(isinstance(v, (bool, np.bool_)) for v in vals):
        return "logical"
    if all(isinstance(v, (int, np.integer)) and not isinstance(v, (bool, np.bool_)) for v in vals):
        return "integer"
    if all(isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_)) for v in vals):
        return "numeric"
    return "character"


def atomic_strings(vals, quote=True):
    """Formatted cells of an atomic vector and whether R right-justifies them."""
    vals = list(vals)
    kind = _kind(vals)
    if kind == "logical":
        return ["NA" if _is_na(v) else ("TRUE" if v else "FALSE") for v in vals], True
    if kind == "integer":
        return ["NA" if _is_na(v) else str(int(v)) for v in vals], True
    if kind == "numeric":
        # R prints NA (NaN with payload 1954, or None here) as "NA" and any other NaN as "NaN"
        cells = rformat_num([np.nan if _is_na(v) else v for v in vals])
        return [("NA" if v is None or _r_is_na(v) else "NaN") if _is_na(v) else c for v, c in zip(vals, cells)], True
    na = "NA" if quote else "<NA>"
    return [na if _is_na(v) else ('"%s"' % v if quote else str(v)) for v in vals], False


def vector_lines(cells, right=True):
    """R print of an unnamed vector: '[i]' index labels, common cell width, as many cells per line as fit."""
    n = len(cells)
    w = max(len(c) for c in cells)
    lw = len("[%d]" % n)
    per = max(1, (_WIDTH - lw) // (w + 1))
    out = []
    for i in range(0, n, per):
        cs = cells[i:i + per]
        out.append(("[%d]" % (i + 1)).rjust(lw) + "".join(" " + (c.rjust(w) if right else c.ljust(w)) for c in cs))
    return out


def named_lines(names, cells, right=True):
    """R print of a named vector: names over values, common width, a space after every cell, wrapped at width."""
    w = max(len(s) for s in list(names) + list(cells))
    per = max(1, _WIDTH // (w + 1))
    out = []
    for i in range(0, len(cells), per):
        out.append("".join(n.rjust(w) + " " for n in names[i:i + per]))
        out.append("".join((c.rjust(w) if right else c.ljust(w)) + " " for c in cells[i:i + per]))
    return out


def factor_lines(values, levels):
    """R print.factor (unordered): the values unquoted with <NA>, then the 'Levels:' line."""
    if len(values) == 0:
        out = ["factor()"]
    else:
        out = vector_lines(["<NA>" if v is None else str(v) for v in values], right=False)
    return out + [_levels_line([str(l) for l in levels])]


def _levels_line(lev, width=_WIDTH):
    """The 'Levels:' line of R's print.factor(): all levels if they fit, else the first ones, '...' and the last."""
    n = len(lev)
    room = width - (len("Levels: ") + 3 + 1 + 3)
    lenl = np.cumsum([len(l) + 1 for l in lev]) if n else []
    if n <= 1 or lenl[-1] <= room:
        maxl = n
    else:
        maxl = max(1, int(np.argmax(np.asarray(lenl) > room)))     # which.max(lenl > width) - 1, 1-based
    if n > maxl:
        shown = lev[:max(1, maxl - 1)] + ["..."] + (lev[-1:] if maxl > 1 else [])
        return "%d Levels: %s" % (n, " ".join(shown))
    return "Levels: " + " ".join(lev)


def matrix_lines(m, rownames=None, colnames=None):
    """R printMatrix of a 2-d matrix: each column formatted on its own, row names left-justified; a character
    (quoted) column and its header are left-justified, as R's print(quote = TRUE)."""
    m = np.asarray(m)
    nr, nc = m.shape
    rn = list(rownames) if rownames is not None else ["[%d,]" % (i + 1) for i in range(nr)]
    cn = list(colnames) if colnames is not None else ["[,%d]" % (j + 1) for j in range(nc)]
    fmt = [atomic_strings(list(m[:, j].tolist())) for j in range(nc)]
    return df_lines(rn, cn, [c for c, _ in fmt], gap=1, left_cols=[j for j, (_, right) in enumerate(fmt) if not right])


def array_lines(a, dimnames=None):
    """R print of a matrix or array; arrays print one ', , k' slice per combination of the trailing dimensions."""
    a = np.asarray(a)
    dn = list(dimnames) if dimnames is not None else [None] * a.ndim
    if a.ndim == 1:
        cells, right = atomic_strings(a.tolist())
        return named_lines(dn[0], cells, right) if dn[0] is not None else vector_lines(cells, right)
    if a.ndim == 2:
        return matrix_lines(a, dn[0], dn[1])
    out = []
    for idx in np.ndindex(*a.shape[2:][::-1]):
        idx = idx[::-1]  # column-major: the third dimension varies fastest
        labs = [str(i + 1) if dn[2 + d] is None else str(dn[2 + d][i]) for d, i in enumerate(idx)]
        out += [", , " + ", ".join(labs), ""]
        out += matrix_lines(a[(slice(None), slice(None)) + idx], dn[0], dn[1])
        out += [""]
    return out


def frame_lines(names, cols, row_names):
    """R print.data.frame: every column formatted, then printed right-justified without quotes."""
    if not cols:
        return ["data frame with 0 columns and %d rows" % len(row_names)]
    if len(row_names) == 0:
        return vector_lines(list(names), right=False) + ["<0 rows> (or 0-length row.names)"]
    strs = []
    for c in cols:
        if hasattr(c, "levels"):  # Factor (reshape) or RFactor (_rhelp)
            vals = c.as_list() if hasattr(c, "as_list") else list(c.values)
            strs.append(["<NA>" if v is None else str(v) for v in vals])
        elif np.asarray(c).dtype.kind == "f":
            from .tr_print_permutest_gosh_profile_selmodel import format_real
            strs.append([s.strip() for s in format_real(np.asarray(c), nan_text="NA")])
        else:
            strs.append(atomic_strings(np.asarray(c).tolist(), quote=False)[0])
    return df_lines(list(row_names), list(names), strs, gap=1)


def obj_lines(v, prefix=""):
    """Lines of print(v) for an element of a list (atomic vector, factor, frame, array or nested list)."""
    if hasattr(v, "format") and callable(v.format) and not isinstance(v, str):
        return (v.format(prefix) if type(v).__name__ == "RList" else v.format()).split("\n")
    if v is None:
        return ["NULL"]
    vals = list(np.ravel(v).tolist()) if isinstance(v, np.ndarray) else (list(v) if isinstance(v, (list, tuple))
                                                                         else [v])
    if not vals:
        if isinstance(v, (list, tuple)):
            return ["NULL"]
        kind = np.asarray(v).dtype.kind if isinstance(v, np.ndarray) else "f"
        return [{"U": "character(0)", "S": "character(0)", "O": "character(0)", "b": "logical(0)",
                 "i": "integer(0)", "u": "integer(0)"}.get(kind, "numeric(0)")]
    cells, right = atomic_strings(vals)
    return vector_lines(cells, right)


def list_lines(values, names, prefix=""):
    """R print of a (possibly nested) list: '$name' or '[[i]]' tags, a blank line after every element."""
    if not values:
        return ["list()"]
    out = []
    for i, v in enumerate(values):
        tag = prefix + ("$%s" % names[i] if names is not None and names[i] not in (None, "") else "[[%d]]" % (i + 1))
        out.append(tag)
        out += obj_lines(v, tag)
        out.append("")
    return out
