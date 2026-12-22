# SPDX-License-Identifier: GPL-2.0-or-later
"""helpers group: run EVERY case of the R oracle (planning/w1/oracle-helpers.json) through the
Python port: the 58 transf_* functions, conv_2x2, conv_delta, conv_fivenum, conv_wald, fmtp, fmtp2,
fmtt, fmtx, replmiss and dfround.

The oracle stores each case as the deparsed R call.  A small R-expression evaluator (below) turns
that text into calls of the port.  It reproduces R's non-standard evaluation of data-variable
arguments (a bare symbol that is a column of ``data`` is passed as a column *name*; any other bare
symbol is looked up among the case's argument objects, else passed as a string so the port raises the
"Cannot find the object/variable" error).  Expected values are compared at rtol 1e-10 (integers,
strings and NA positions exactly); names, row names, column order, factor levels, dimnames, classes
and attributes are compared as well.  R's NA and NaN are not told apart in outputs.
"""
import json
import math
import platform
import re
import sys
import warnings

import numpy as np
import pytest

from metafor import conv as CV
from metafor import fmt as FM
from metafor import helpers as HP
from metafor import transf as TR
from metafor._rhelp import (NamedVector, R_NA, RDataFrame, RFactor, RMatrix, RStrVec)

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_escalc_helpers", "oracle-helpers.json")
with open(ORACLE) as fh:
    _O = json.load(fh)

__warningregistry__ = {}  # port warnings with stacklevel>1 would otherwise add this key while the runner iterates
RTOL = 1e-10
ATOL = 0.0
# Cases run and reported but not failing the suite (none left: conv.2x2-diag-inconsistent-stats now
# matches R through _rhelp.optim_bfgs_blas).
KNOWN_MISMATCH = {}

_STATS = {"known": [], "warn_expected": 0, "warn_missing": 0, "warn_unexpected": 0, "msg_diff": [], "warn_missing_ids": [],
          "warn_unexpected_ids": []}

# per-case hints for inputs whose R class cannot be read from the JSON (factor / list)
HINT_LIST = {"replmiss-list-x": ["x"], "replmiss-list-xy": ["x"]}
HINT_FACTOR = {"replmiss-factor-x": ["x"], "dfround-factor-col": ["f"]}


# ---------------------------------------------------------------------------
# decoding of the oracle JSON
# ---------------------------------------------------------------------------

def _special(v, sp):
    if sp == "NA":
        return R_NA
    if sp == "NaN":
        return float("nan")
    if sp == "Inf":
        return float("inf")
    if sp == "-Inf":
        return float("-inf")
    return float("nan") if v is None else float(v)


def dec_tagged(t):
    typ = t["type"]
    vals = t["value"]
    sp = t.get("special") or [None] * len(vals)
    if typ in ("double", "integer"):
        arr = np.array([_special(v, s) if (v is None or s) else float(v) for v, s in zip(vals, sp)], dtype=float)
    elif typ == "character":
        arr = np.array([None if v is None else v for v in vals], dtype=object)
    elif typ == "logical":
        arr = np.array([None if v is None else bool(v) for v in vals], dtype=object)
    else:
        raise ValueError("unknown tagged type %s" % typ)
    if t.get("names"):
        if typ in ("double", "integer"):
            return NamedVector(arr, t["names"])
        return NamedVector(arr, t["names"])
    return arr


def dec_vec(lst):
    """plain JSON list -> R-like vector"""
    if len(lst) == 0:
        return np.array([], dtype=float)
    kinds = {type(a).__name__ for a in lst if a is not None}
    if kinds <= {"int", "float"}:
        return np.array([R_NA if a is None else float(a) for a in lst], dtype=float)
    if kinds == {"bool"}:
        if None in lst:
            return np.array(lst, dtype=object)
        return np.array(lst, dtype=bool)
    if kinds == {"str"}:
        return np.array(lst, dtype=object)
    if not kinds:
        return np.array(lst, dtype=object)
    return np.array(lst, dtype=object)


def dec_attr(v):
    if isinstance(v, dict) and "type" in v:
        a = dec_tagged(v)
        if v["type"] == "character" and len(a) == 1 and not v.get("names"):
            return a[0]
        return a
    return v


def dec_frame(d, factors=()):
    cols = {}
    colattrs = {}
    for k, v in d["columns"].items():
        if isinstance(v, dict) and "type" in v:
            arr = dec_tagged(v)
            if v.get("attributes"):
                colattrs[k] = {a: _attr_val(b) for a, b in v["attributes"].items()}
        else:
            arr = dec_vec(v if isinstance(v, list) else [v])
        if k in factors:
            arr = RFactor(list(arr))
        cols[k] = arr
    attrs = {}
    for k, v in (d.get("attributes") or {}).items():
        if k == "digits":
            attrs[k] = dec_tagged(v)
        else:
            attrs[k] = list(v["value"])
    cls = d["class"] if isinstance(d["class"], list) else [d["class"]]
    return RDataFrame(cols, attrs=attrs, col_attrs=colattrs, cls=cls)


def _attr_val(v):
    if isinstance(v, dict) and "type" in v:
        a = dec_tagged(v)
        if v["type"] == "character" and len(a) == 1:
            return a[0]
        return a
    return v


def dec_value(v, case_id="", key="", str_as_array=False):
    if v is None:
        return None
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        return np.array([v], dtype=object) if str_as_array else v
    if isinstance(v, list):
        if key in HINT_LIST.get(case_id, ()):
            return [R_NA if a is None else a for a in v]
        a = dec_vec(v)
        if key in HINT_FACTOR.get(case_id, ()):
            return RFactor(list(a))
        return a
    if isinstance(v, dict):
        if "__matrix" in v:
            vals = dec_tagged(v["data"]) if isinstance(v["data"], dict) else dec_vec(v["data"])
            nr, nc = v["dim"]
            m = np.asarray(vals).reshape((nr, nc), order="F")
            dn = v.get("dimnames")
            return RMatrix(m, None if not dn else dn[0], None if not dn else dn[1])
        if "__data.frame" in v:
            return dec_frame(v, factors=HINT_FACTOR.get(case_id, ()))
        if "type" in v and "value" in v:
            return dec_tagged(v)
        return {k: dec_value(x, case_id, "") for k, x in v.items()}
    raise ValueError(v)


# ---------------------------------------------------------------------------
# R expression evaluator (the subset used by the oracle calls)
# ---------------------------------------------------------------------------

class _Stop(Exception):
    pass


def _stop(msg):
    raise _Stop(msg)


def _split_top(s):
    out, depth, cur, q = [], 0, "", None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in "\"'":
            q = ch
            cur += ch
            continue
        if ch in "([":
            depth += 1
        if ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def _r_function(expr):
    m = re.match(r"^function\((.*?)\)\s*(.*)$", expr, re.S)
    params, body = m.group(1), m.group(2).strip()
    body = body.replace("^", "**")
    mi = re.match(r"^if \((.*)\) (.*) else (.*)$", body, re.S)
    if mi:
        body = "((%s) if (%s) else (%s))" % (mi.group(2), mi.group(1), mi.group(3))
    body = body.replace("stop(", "_stop(")
    ns = {"_stop": _stop}
    exec("def _f(%s):\n    return %s" % (params, body), ns)
    return ns["_f"]


class Ctx:
    def __init__(self, env, data_cols, fn):
        self.env = env
        self.data_cols = data_cols
        self.is_conv = fn.startswith("conv")


def eval_expr(s, ctx):
    s = s.strip()
    if re.match(r'^"(.*)"$', s, re.S):
        return s[1:-1]
    if re.match(r"^-?[0-9.]+(e[-+]?[0-9]+)?L$", s):
        return int(s[:-1])
    if re.match(r"^-?([0-9]+\.?[0-9]*|\.[0-9]+)(e[-+]?[0-9]+)?$", s):
        return float(s)
    if s == "TRUE":
        return True
    if s == "FALSE":
        return False
    if s == "NULL":
        return None
    if s == "NA":
        return R_NA
    if s == "Inf":
        return float("inf")
    if s.startswith("function("):
        return _r_function(s)
    m = re.match(r"^c\((.*)\)$", s, re.S)
    if m:
        items = _split_top(m.group(1))
        names, vals = [], []
        for it in items:
            mm = re.match(r"^([A-Za-z_.][\w.]*)\s*=\s*(.*)$", it, re.S)
            if mm:
                names.append(mm.group(1))
                vals.append(eval_expr(mm.group(2), ctx))
            else:
                names.append(None)
                vals.append(eval_expr(it, ctx))
        arr = dec_vec([None if (isinstance(v, float) and v != v and v is R_NA) else v for v in vals]) \
            if not any(isinstance(v, float) and v != v for v in vals) else None
        if arr is None:
            arr = np.array([float(v) for v in vals], dtype=float)
        if any(n is not None for n in names):
            return NamedVector(arr, [n or "" for n in names])
        return arr
    m = re.match(r"^([A-Za-z_.][\w.]*)\$([A-Za-z_.][\w.]*)$", s)
    if m:
        d = ctx.env[m.group(1)]
        return d[m.group(2)]
    if re.match(r"^[A-Za-z_.][\w.]*$", s):
        if s.startswith("transf."):
            return getattr(TR, s.replace(".", "_"))
        if s in ctx.data_cols:
            return s
        if s == "sp" and "sep" in ctx.env and "sp" not in ctx.env:  # the oracle names the grid value 'sep' in args
            return ctx.env["sep"]
        if s in ctx.env:
            v = ctx.env[s]
            if isinstance(v, str) and ctx.is_conv:
                return np.array([v], dtype=object)
            return v
        if s == "exp":
            return np.exp
        if s == "log":
            return np.log
        return s
    # general arithmetic on environment objects
    ns = dict(ctx.env)
    ns.update({k: v for k, v in ctx.env.items()})
    expr = s.replace("^", "**")
    return eval(expr, {}, {k: (np.asarray(v, dtype=float) if isinstance(v, np.ndarray) else v)
                                            for k, v in ns.items()})


HINT_ROWNAMES = {"dfround-rownames"}  # the oracle drops row names from its input encoding; take them from the output
HINT_ESCALC_YI = {"conv.delta-escalc-input": "yi", "conv.delta-escalc-input-var.names": "yi",
                  "conv.delta-escalc-renamed-names-attr": "lor", "conv.delta-escalc-no-names-attr": "yi"}


def _apply_input_hints(cid, case, env):
    if cid in HINT_ROWNAMES:
        env["x"].row_names = list(case["out"]["row.names"])
    if cid in HINT_ESCALC_YI:
        # the oracle serialises the escalc data frame without the column attributes of yi; they are
        # measure = "OR" and ni = ai + bi + ci + di (as produced by escalc(measure = "OR", ...))
        d = env["dat"]
        ni = np.asarray(d["ai"], dtype=float) + d["bi"] + d["ci"] + d["di"]
        d.col_attrs[HINT_ESCALC_YI[cid]] = {"measure": "OR", "ni": ni}


def _dispatch(fn):
    name = fn.replace(".", "_")
    for mod in (TR, CV, FM, HP):
        if hasattr(mod, name):
            return getattr(mod, name)
    raise AttributeError(name)


def run_case(case):
    cid = case["id"]
    fn = case["fn"]
    args = case["args"] if isinstance(case["args"], dict) else {}
    is_conv = fn.startswith("conv")
    env = {k: dec_value(v, cid, k, str_as_array=is_conv) for k, v in args.items()}
    if fn in ("fmtp", "fmtp2", "fmtt", "fmtx", "dfround"):
        env = {k: dec_value(v, cid, k) for k, v in args.items()}
    m = re.match(r"^([\w.]+)\((.*)\)$", case["call"], re.S)
    argtxt = _split_top(m.group(2))
    # data columns
    data_cols = set()
    for a in argtxt:
        mm = re.match(r"^data\s*=\s*([\w.]+)$", a)
        if mm and mm.group(1) in env and isinstance(env[mm.group(1)], (RDataFrame, dict, RMatrix)):
            dv = env[mm.group(1)]
            data_cols = set(dv.names if isinstance(dv, RDataFrame) else
                            (dv.colnames or []) if isinstance(dv, RMatrix) else dv.keys())
    _apply_input_hints(cid, case, env)
    ctx = Ctx(env, data_cols, fn)
    pos, kw = [], {}
    for a in argtxt:
        mm = re.match(r"^([A-Za-z_.][\w.]*)\s*=(?!=)\s*(.*)$", a, re.S)
        if mm:
            val = eval_expr(mm.group(2), ctx)
            if fn == "conv.fivenum" and mm.group(1) == "dist" and mm.group(2).strip().startswith('"'):
                val = np.array([val], dtype=object)  # a literal string is a value, never a column name
            kw[mm.group(1).replace(".", "_")] = val
        else:
            pos.append(eval_expr(a, ctx))
    f = _dispatch(fn)
    got = err = None
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        try:
            with np.errstate(all="ignore"):
                got = f(*pos, **kw)
        except Exception as e:  # noqa: BLE001
            err = e
    return got, err, [str(w.message) for w in wl]


# ---------------------------------------------------------------------------
# comparison
# ---------------------------------------------------------------------------

def _isna(v):
    return v is None or (isinstance(v, (float, np.floating)) and v != v)


def exp_vals(t):
    """expected tagged vector -> python list (None for NA)"""
    typ = t["type"]
    vals = t["value"]
    sp = t.get("special") or [None] * len(vals)
    out = []
    for v, s in zip(vals, sp):
        if s in ("NA", "NaN"):
            out.append(None)
        elif s == "Inf":
            out.append(float("inf"))
        elif s == "-Inf":
            out.append(float("-inf"))
        elif v is None:
            out.append(None)
        else:
            out.append(v)
    return out


def _got_list(g):
    if isinstance(g, NamedVector):
        return list(g.values)
    if isinstance(g, RStrVec):
        return list(g.values)
    if isinstance(g, (np.ndarray, list, tuple)):
        return list(np.atleast_1d(g)) if isinstance(g, np.ndarray) else list(g)
    if isinstance(g, RFactor):
        return g.as_list()
    return [g]


def _got_names(g):
    if isinstance(g, (NamedVector, RStrVec)):
        return g.names
    return None


def cmp_vec(e, g, path, errs, typ=None):
    ev = exp_vals(e)
    gv = _got_list(g)
    typ = e["type"]
    if len(ev) != len(gv):
        errs.append("%s: length %d vs %d" % (path, len(ev), len(gv)))
        return
    for i, (a, b) in enumerate(zip(ev, gv)):
        if _isna(a) or _isna(b):
            if not (_isna(a) and _isna(b)):
                errs.append("%s[%d]: %r vs %r" % (path, i, a, b))
            continue
        if typ in ("double", "integer"):
            if isinstance(b, str):
                errs.append("%s[%d]: %r vs %r" % (path, i, a, b))
                continue
            if math.isinf(a) or math.isinf(float(b)):
                if a != float(b):
                    errs.append("%s[%d]: %r vs %r" % (path, i, a, b))
            elif not abs(a - float(b)) <= ATOL + RTOL * abs(a):
                errs.append("%s[%d]: %r vs %r (rel %.2e)" % (path, i, a, b, abs(a - float(b)) / max(abs(a), 1e-300)))
        elif typ == "logical":
            if bool(a) != bool(b):
                errs.append("%s[%d]: %r vs %r" % (path, i, a, b))
        else:
            if str(a) != str(b):
                errs.append("%s[%d]: %r vs %r" % (path, i, a, b))
    en = e.get("names")
    gn = _got_names(g)
    if (en or None) != (gn or None):
        errs.append("%s: names %r vs %r" % (path, en, gn))


def cmp_column(e, g, path, errs, ca=None):
    if isinstance(g, RFactor) or (e.get("class") == "factor"):
        if not isinstance(g, RFactor):
            errs.append("%s: expected factor" % path)
            return
        if g.as_list() != [None if v is None else v for v in e["value"]]:
            errs.append("%s: factor values %r vs %r" % (path, e["value"], g.as_list()))
        lv = e["attributes"]["levels"]["value"]
        if list(g.levels) != lv:
            errs.append("%s: levels %r vs %r" % (path, lv, g.levels))
        return
    cmp_vec(e, g, path, errs)
    ea = {k: v for k, v in (e.get("attributes") or {}).items()}
    ga = dict(ca or {})
    if set(ea) != set(ga):
        errs.append("%s: column attributes %s vs %s" % (path, sorted(ea), sorted(ga)))
    for k in set(ea) & set(ga):
        cmp_vec(ea[k], ga[k] if not isinstance(ga[k], str) else [ga[k]], "%s@%s" % (path, k), errs)


def cmp_frame(e, g, path, errs):
    if not isinstance(g, RDataFrame):
        errs.append("%s: not a data frame: %r" % (path, type(g).__name__))
        return
    if e["names"] != g.names:
        errs.append("%s: names %r vs %r" % (path, e["names"], g.names))
        return
    if e["nrow"] != g.nrow:
        errs.append("%s: nrow %d vs %d" % (path, e["nrow"], g.nrow))
    rn = e["row.names"]
    grn = g.rownames()
    if e.get("row.names.automatic") and g.row_names is not None and grn != rn:
        errs.append("%s: row names %r vs %r" % (path, rn, grn))
    if (not e.get("row.names.automatic")) and e["nrow"] > 0 and grn != rn:
        errs.append("%s: row names %r vs %r" % (path, rn, grn))
    ecls = e["class"] if isinstance(e["class"], list) else [e["class"]]
    if ecls != g.cls:
        errs.append("%s: class %r vs %r" % (path, ecls, g.cls))
    for k, col in e["columns"].items():
        cmp_column(col, g[k], "%s$%s" % (path, k), errs, ca=g.col_attrs.get(k))
    ea = e.get("attributes") or {}
    ga = g.attrs
    if set(ea) != set(ga):
        errs.append("%s: frame attributes %s vs %s" % (path, sorted(ea), sorted(ga)))
    for k in set(ea) & set(ga):
        if k == "digits":
            cmp_vec(ea[k], ga[k], "%s@digits" % path, errs)
        else:
            if list(ea[k]["value"]) != list(ga[k]):
                errs.append("%s@%s: %r vs %r" % (path, k, ea[k]["value"], ga[k]))


def compare(e, g, cid):
    errs = []
    typ = e.get("type")
    if typ == "NULL":
        if g is not None:
            errs.append("expected NULL, got %r" % (g,))
    elif typ == "language":
        if str(g) != e["value"]:
            errs.append("call: %r vs %r" % (e["value"], str(g)))
    elif typ == "data.frame":
        cmp_frame(e, g, "out", errs)
    elif typ == "list":
        if e.get("class") == "noquote" or not e.get("elements"):
            if len(_got_list(g)) != 0:
                errs.append("expected empty")
        else:
            gl = list(g)
            if len(gl) != len(e["elements"]):
                errs.append("list length")
            for i, (ee, gg) in enumerate(zip(e["elements"], gl)):
                if ee["type"] == "character":
                    if str(gg) != ee["value"][0]:
                        errs.append("list[%d]: %r vs %r" % (i, ee["value"], gg))
                else:
                    v = ee["value"][0]
                    if _isna(gg) or isinstance(gg, str) or abs(float(gg) - v) > RTOL * abs(v):
                        errs.append("list[%d]: %r vs %r" % (i, ee["value"], gg))
    elif "dim" in e:
        flat = e["value"] if not isinstance(e["value"], dict) else None
        if isinstance(g, RStrVec):
            if tuple(g.dim) != tuple(e["dim"]):
                errs.append("dim %r vs %r" % (e["dim"], g.dim))
            if list(g.values) != list(e["value"]):
                errs.append("matrix values %r vs %r" % (e["value"], g.values))
            edn = e.get("dimnames") or [None, None]
            gdn = g.dimnames or [None, None]
            if [(x or None) for x in edn] != [(x or None) for x in gdn]:
                errs.append("dimnames %r vs %r" % (edn, gdn))
            cls = e["class"] if isinstance(e["class"], list) else [e["class"]]
            if ("noquote" in cls) != g.noquote:
                errs.append("noquote flag")
        else:
            if isinstance(g, RMatrix):
                gv = g.values
                gdn = [g.rownames, g.colnames]
            else:
                gv = np.asarray(g)
                gdn = [None, None]
            if tuple(gv.shape) != tuple(e["dim"]):
                errs.append("dim %r vs %r" % (e["dim"], gv.shape))
            else:
                cmp_vec(e, list(gv.ravel(order="F")), "out", errs)
            if [(x or None) for x in (e.get("dimnames") or [None, None])] != [(x or None) for x in gdn]:
                errs.append("dimnames differ")
    elif typ in ("double", "integer", "character", "logical"):
        cls = e.get("class")
        if cls == "factor":
            cmp_column(e, g, "out", errs)
        elif cls == "noquote" and len(e["value"]) == 0:
            if len(_got_list(g)) != 0:
                errs.append("expected empty")
        else:
            cmp_vec(e, g, "out", errs)
            if cls in ("noquote", "character") and typ == "character":
                if isinstance(g, RStrVec):
                    if (cls == "noquote") != g.noquote:
                        errs.append("noquote flag %r vs class %r" % (g.noquote, cls))
                elif cls == "noquote":
                    errs.append("expected an RStrVec")
    else:
        errs.append("unhandled expected type %r" % typ)
    if errs:
        raise AssertionError("; ".join(errs[:6]) + (" ... (%d more)" % (len(errs) - 6) if len(errs) > 6 else ""))


def _norm(m):
    return " ".join(str(m).split())


# Strict xfail on x86-64 Linux: for xi = 0 the mode is 0 and optimize() returns rounding noise, which the oracle stores from R on arm64
# macOS (1.11e-15 for tau2 = 0.01, 1.11e-16 for 0.05).  R 4.6.1 on x86-64 Linux (Totoro, 21 Dec 2026) returns 1.5543122344752192e-15 and
# 2.2204460492503131e-16, the port 9.43689570931383e-16 and 5.551115123125783e-17 there; the comparison is relative, so it fails.
_LINUX_X86_64 = sys.platform.startswith("linux") and platform.machine() == "x86_64"
_ZTOR_MODE_NOISE = pytest.mark.xfail(_LINUX_X86_64, strict=True, reason=(
    "the value compared is the rounding noise optimize() returns for a mode at 0, recorded from R on arm64 macOS; R on x86-64 Linux "
    "returns other noise (1.55e-15 and 2.2e-16) and so does the port"))
_LINUX_OFF = {"transf.ztor.mode.tau2-0.01": _ZTOR_MODE_NOISE, "transf.ztor.mode.tau2-0.05": _ZTOR_MODE_NOISE}


@pytest.mark.parametrize("case", [pytest.param(c, id=c["id"], marks=[_LINUX_OFF[c["id"]]] if c["id"] in _LINUX_OFF else [])
                                  for c in _O["cases"]])
def test_helpers_case(case):
    got, err, wl = run_case(case)
    if "warnings" in case:
        _STATS["warn_expected"] += 1
        if not wl:
            _STATS["warn_missing"] += 1
            _STATS["warn_missing_ids"].append(case["id"])
    elif wl and "error" not in case:
        _STATS["warn_unexpected"] += 1
        _STATS["warn_unexpected_ids"].append(case["id"])
    if "error" in case:
        assert err is not None, "expected an error: %s; got %r" % (case["error"], got)
        if _norm(case["error"]) != _norm(err):
            _STATS["msg_diff"].append(case["id"])
            raise AssertionError("error message differs: R %r vs port %r" % (case["error"], str(err)))
        return
    assert err is None, "unexpected error %s: %s" % (type(err).__name__, err)
    try:
        compare(case["out"], got, case["id"])
    except AssertionError:
        if case["id"] in KNOWN_MISMATCH:
            _STATS["known"].append(case["id"])
            return
        raise


def test_zz_summary():
    print("\nwarnings: R warned in %d cases, port silent in %d %s; port warned where R did not in %d %s"
          % (_STATS["warn_expected"], _STATS["warn_missing"], _STATS["warn_missing_ids"],
             _STATS["warn_unexpected"], _STATS["warn_unexpected_ids"]))
    print("error-message differences: %s; known mismatches: %s" % (_STATS["msg_diff"], _STATS["known"]))
