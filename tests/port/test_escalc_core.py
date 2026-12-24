# SPDX-License-Identifier: GPL-2.0-or-later
"""Run EVERY escalc() case of the escalc oracle (real R metafor 5.3-4 output) against metafor.escalc.

Scope: the oracle cases whose R call text starts with ``escalc(`` (2253 of 2491 cases, 612 of them expected
R errors).  The methods ``[``, ``$<-``, cbind, rbind, summary, aggregate and print are owned by another agent.

The R call text is parsed with a small R-expression evaluator (below) and turned into a Python call
``escalc(**kwargs)``: the arguments are evaluated in an environment made of the case's ``args`` (data frame
columns shadow plain objects, as with R's non-standard evaluation), so ``subset = year > 1950`` etc. work.
"""
import json
import math
import re
import warnings

import numpy as np
import pytest

import importlib
_esc = importlib.import_module("metafor.escalc")
from metafor.escalc import NA as RNA, Escalc, escalc

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_escalc_helpers", "oracle-escalc.json")
with open(ORACLE) as fh:
    _ALL = json.load(fh)["cases"]
CASES = [c for c in _ALL if c["call"].startswith("escalc(")]

RTOL, ATOL = 1e-10, 1e-12
# Explicit, documented exceptions (see PROVENANCE-escalc.md); keyed by (case id, what) -> rtol
RTOL_OVERRIDE = {}


# ---------------------------------------------------------------------------
# a tiny R-expression evaluator (only what the oracle calls use)
# ---------------------------------------------------------------------------

class NA_t:
    def __repr__(self):
        return "NA"


NA = NA_t()
_TOK = re.compile(r"""\s*(?:(?P<num>\d+\.?\d*(?:[eE][+-]?\d+)?L?|\.\d+(?:[eE][+-]?\d+)?)|(?P<str>"(?:[^"\\]|\\.)*")|(?P<id>[A-Za-z.][\w.]*)|(?P<op>%in%|==|!=|<=|>=|&&|\|\||[-+*/^<>&|!~$=,()\[\]:]))""")


def _tokens(s):
    pos, out = 0, []
    while pos < len(s):
        if not s[pos:].strip():
            break
        m = _TOK.match(s, pos)
        if not m:
            raise ValueError("cannot tokenize %r at %d" % (s, pos))
        pos = m.end()
        for kind in ("num", "str", "id", "op"):
            if m.group(kind) is not None:
                out.append((kind, m.group(kind)))
                break
    return out


class Parser:
    PREC = {"||": 1, "|": 1, "&&": 2, "&": 2, "==": 4, "!=": 4, "<": 4, ">": 4, "<=": 4, ">=": 4, "%in%": 5,
            ":": 6, "+": 7, "-": 7, "*": 8, "/": 8, "^": 10, "~": 0}

    def __init__(self, s):
        self.t = _tokens(s)
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def next(self):
        tok = self.peek()
        self.i += 1
        return tok

    def expect(self, v):
        k, x = self.next()
        assert x == v, (x, v)

    def parse(self, minp=0):
        lhs = self.unary()
        while True:
            k, x = self.peek()
            if k == "op" and x in self.PREC and self.PREC[x] > minp:
                self.next()
                p = self.PREC[x]
                rhs = self.parse(p - 1 if x == "^" else p)
                lhs = ("bin", x, lhs, rhs)
            else:
                return lhs

    def unary(self):
        k, x = self.peek()
        if k == "op" and x in ("-", "+", "!"):
            self.next()
            return ("un", x, self.parse(8 if x != "!" else 3))
        return self.postfix(self.atom())

    def atom(self):
        k, x = self.next()
        if k == "num":
            return ("num", float(x.rstrip("L")))
        if k == "str":
            return ("str", json.loads(x))
        if k == "id":
            return ("id", x)
        if x == "(":
            e = self.parse()
            self.expect(")")
            return e
        raise ValueError("unexpected %r" % (x,))

    def args(self, close):
        out = []
        while True:
            k, x = self.peek()
            if x == close:
                self.next()
                return out
            if x == ",":
                self.next()
                continue
            if k == "id" and self.t[self.i + 1] == ("op", "="):
                name = x
                self.i += 2
                out.append((name, self.parse()))
            else:
                out.append((None, self.parse()))

    def postfix(self, e):
        while True:
            k, x = self.peek()
            if x == "(" and k == "op":
                self.next()
                e = ("call", e, self.args(")"))
            elif x == "[" and k == "op":
                self.next()
                e = ("idx", e, self.args("]"))
            elif x == "$" and k == "op":
                self.next()
                e = ("dollar", e, self.next()[1])
            else:
                return e


def parse_expr(s):
    p = Parser(s)
    e = p.parse()
    assert p.i == len(p.t), (s, p.t[p.i:])
    return e


def split_args(inner):
    out, d, cur, q = [], 0, "", None
    for ch in inner:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in "\"'":
            q = ch
            cur += ch
            continue
        if ch in "([{":
            d += 1
        if ch in ")]}":
            d -= 1
        if ch == "," and d == 0:
            out.append(cur.strip())
            cur = ""
            continue
        cur += ch
    out.append(cur.strip())
    return out


# R vectors are python lists (NA = None); `Named` carries names (c(est = 1, var = 2), list(...))
class Named(dict):
    pass


def _isna(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


def _as_list(x):
    if isinstance(x, list):
        return x
    return [x]


def _bin(op, a, b):
    a, b = _as_list(a), _as_list(b)
    n = max(len(a), len(b))
    a = (a * n)[:n] if len(a) < n else a
    b = (b * n)[:n] if len(b) < n else b
    out = []
    for x, y in zip(a, b):
        if op in ("&", "|"):
            if op == "&":
                out.append(False if (x is False or y is False) else (None if (x is None or y is None) else True))
            else:
                out.append(True if (x is True or y is True) else (None if (x is None or y is None) else False))
            continue
        if _isna(x) or _isna(y):
            out.append(None)
            continue
        f = {"==": lambda: x == y, "!=": lambda: x != y, "<": lambda: x < y, ">": lambda: x > y, "<=": lambda: x <= y,
             ">=": lambda: x >= y, "+": lambda: x + y, "-": lambda: x - y, "*": lambda: x * y, "/": lambda: x / y,
             "^": lambda: x ** y}[op]
        out.append(f())
    return out


def _ev(e, env):
    t = e[0]
    if t == "num":
        return [e[1]]
    if t == "str":
        return [e[1]]
    if t == "id":
        n = e[1]
        if n == "TRUE":
            return [True]
        if n == "FALSE":
            return [False]
        if n in ("NA", "NA_real_", "NA_character_"):
            return [None]
        if n == "NULL":
            return None
        if n == "NaN":
            return [float("nan")]
        if n == "Inf":
            return [float("inf")]
        if n in env:
            return env[n]
        raise KeyError(n)
    if t == "un":
        v = _ev(e[2], env)
        if e[1] == "-":
            return [None if _isna(x) else -x for x in v]
        if e[1] == "!":
            return [None if x is None else (not x) for x in v]
        return v
    if t == "bin":
        op = e[1]
        if op == ":":
            a, b = _ev(e[2], env)[0], _ev(e[3], env)[0]
            return [float(i) for i in range(int(a), int(b) + 1)]
        if op == "%in%":
            a, b = _ev(e[2], env), _ev(e[3], env)
            return [x in b for x in a]
        if op == "~":
            return Named(formula=True)
        return _bin(op, _ev(e[2], env), _ev(e[3], env))
    if t == "idx":
        x = _ev(e[1], env)
        i = _ev(e[2][0][1], env)
        if len(i) == 1 and not isinstance(i[0], bool) and i[0] < 0:
            drop = int(-i[0]) - 1
            return x[:drop] + x[drop + 1:]
        raise NotImplementedError("idx")
    if t == "dollar":
        return _ev(e[1], env)[e[2]]
    if t == "call":
        f = e[1][1]
        a = [(n, _ev(v, env)) for n, v in e[2]]
        pos = [v for n, v in a if n is None]
        kw = {n: v for n, v in a if n is not None}
        if f == "c":
            if any(n for n, _ in a):
                return Named((n, v[0]) for n, v in a)
            out = []
            for v in pos:
                out.extend(v)
            return out
        if f == "list":
            return Named((n, v[0] if len(v) == 1 else v) for n, v in a)
        if f == "paste":
            sep = kw.get("sep", [" "])[0]
            n = max(len(v) for v in pos)
            return [sep.join(_fmt(v[i % len(v)]) for v in pos) for i in range(n)]
        if f == "rep":
            x = pos[0]
            n = int(kw["length.out"][0])
            return [x[i % len(x)] for i in range(n)]
        if f == "ifelse":
            c, y, n_ = pos
            return [None if x is None else (y[i % len(y)] if x else n_[i % len(n_)]) for i, x in enumerate(c)]
        if f == "factor":
            return pos[0]
        if f == "data.frame":
            return {n: v for n, v in a}
        raise NotImplementedError(f)
    raise NotImplementedError(t)


def _fmt(x):
    if isinstance(x, float) and x == int(x):
        return str(int(x))
    return str(x)


# ---------------------------------------------------------------------------
# converting oracle JSON values to the objects passed to escalc()
# ---------------------------------------------------------------------------

def _to_rvec(v):
    """JSON array -> python list with None for NA (numbers as float)."""
    if not isinstance(v, list):
        v = [v]
    return [float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else x for x in v]


def _is_numeric_list(v):
    return all(x is None or (isinstance(x, (int, float)) and not isinstance(x, bool)) for x in v)


def _pyval(v):
    """list -> what escalc() receives: float ndarray (NA=nan) for numbers, bool array / list for logicals,
    object array for strings."""
    if isinstance(v, (Named, dict)):
        return v
    if not isinstance(v, list):
        return v
    if len(v) and all(isinstance(x, bool) for x in v):
        return np.array(v, dtype=bool)
    if len(v) and all(isinstance(x, bool) or x is None for x in v) and any(x is not None for x in v):
        return list(v)
    if _is_numeric_list(v):
        return np.array([RNA if x is None else x for x in v], dtype=float)
    return np.array(v, dtype=object)


class DF:
    """A minimal duck-typed data frame (what pandas offers: .columns, __getitem__, .index)."""

    def __init__(self, cols, index=None):
        self.cols = cols
        self.columns = list(cols)
        n = len(next(iter(cols.values()))) if cols else 0
        self.index = index if index is not None else [str(i + 1) for i in range(n)]

    def __getitem__(self, k):
        return self.cols[k]

    def __len__(self):
        return len(self.index)


_BCG_NAMES = ["tpos", "tneg", "cpos", "cneg"]


def _frame(v, id_, name):
    if isinstance(v, list):  # a matrix (list of rows); column names are lost in the oracle JSON
        assert name == "mat" and id_ == "E-data-as-matrix"
        rows = np.array(v, dtype=float)
        return {n: rows[:, j] for j, n in enumerate(_BCG_NAMES)}
    cols = {}
    for k, vals in v.items():
        vals = _to_rvec(vals)
        cols[k] = _pyval(vals)
    return cols


def build_env(case):
    args = case["args"]
    env, dfs = {}, {}
    for k, v in args.items():
        if k in case["args_data_frames"] or k in case["args_matrices"]:
            dfs[k] = _frame(v, case["id"], k)
        elif isinstance(v, str) and v.startswith("function"):
            continue
        else:
            env[k] = _to_rvec(v)
    return env, dfs


# globals referenced by oracle calls but not stored in the oracle `args`
def _global_frames():
    byid = {c["id"]: c for c in _ALL}
    g = {}
    a = byid["A-RR"]["args"]
    g["bin"] = {k: _pyval(_to_rvec(a[k])) for k in ("ai", "bi", "ci", "di")}
    eb = byid["G-sub-rows-1:3"]["args"]["eb"]
    g["dat.bcg"] = {k: _pyval(_to_rvec(eb[k])) for k in eb if k not in ("yi", "vi")}
    return g


GLOBAL_FRAMES = _global_frames()

# explicit constructions for objects the oracle JSON cannot carry (attributes / row names / factor class)
_ROWNAMES = {"b4": ["r%d" % i for i in range(1, 14)]}


def make_data(name, cols, case):
    if name in _ROWNAMES and case["id"].startswith("E-data"):
        return DF(cols, _ROWNAMES[name])
    return cols


_SPECIAL_YI_SLAB = {"F-GEN-slab-from-yi-attribute": ["s1", "s2", "s3"], "F-GEN-slab-attr-wrong-length": ["s1", "s2"]}


class TaggedArray(np.ndarray):
    """ndarray with R-style attributes (e.g. slab on yi)."""


def _with_attrs(arr, **attrs):
    t = np.asarray(arr, dtype=float).view(TaggedArray)
    t.attrs = attrs
    return t


def call_from_case(case):
    """Return (kwargs for escalc, expected-warnings)."""
    text = case["call"]
    inner = text[len("escalc("):-1]
    env, dfs = build_env(case)
    env = {k: v for k, v in env.items()}
    parts = split_args(inner)
    parsed = []
    for p in parts:
        m = re.match(r"^([A-Za-z_.][\w.]*) = (.*)$", p, re.S)
        parsed.append((m.group(1), m.group(2)) if m else (None, p))
    kw = {}
    # data first: its columns shadow env
    data_name, data_obj, data_cols = None, None, {}
    for n, v in parsed:
        if n == "data":
            if re.match(r"^[A-Za-z_.][\w.]*$", v):
                data_name = v
                src = dfs.get(v) or GLOBAL_FRAMES.get(v)
                if src is None and isinstance(case["args"].get(v), dict):  # a plain R list used as data
                    src = _frame(case["args"][v], case["id"], v)
                data_cols = src
                data_obj = make_data(v, src, case)
            else:
                e = parse_expr(v)
                assert e[0] == "call" and e[1][1] == "data.frame"
                cols = {nn: _pyval(_ev(vv, {})) for nn, vv in e[2]}
                data_cols = cols
                data_obj = cols
    scope = dict(env)
    for k, v in (data_cols or {}).items():
        scope[k] = list(v) if not isinstance(v, list) else v
        scope[k] = [None if _isna(x) else x for x in (v.tolist() if hasattr(v, "tolist") else v)]
    for n, v in parsed:
        if n == "data":
            kw["data"] = data_obj
            continue
        if n in ("formula", "weights"):
            kw[n] = object()
            continue
        if n is None:
            kw["measure"] = None
            continue
        pname = n.replace(".", "_")
        if re.match(r"^[A-Za-z_.][\w.]*$", v) and v in scope and v not in ("TRUE", "FALSE"):
            val = scope[v]
        else:
            val = _ev(parse_expr(v), scope)
        if isinstance(val, list):
            val = _pyval(val)
        if n == "measure":
            val = val if isinstance(val, str) else (val[0] if len(val) == 1 else val)
        elif n in ("to", "vtype", "var.names", "slab", "include", "subset", "flip") and isinstance(val, np.ndarray) \
                and n in ("to", "vtype", "var.names"):
            val = val.tolist() if val.dtype == object else val
            if len(val) == 1 and n in ("to",):
                val = val[0]
        elif n == "vtype" and isinstance(val, list):
            pass
        if isinstance(val, np.ndarray) and val.shape == (1,) and n in ("add", "correct", "drop00", "addyi", "addvi", "onlyo1",
                                                                   "append", "replace", "add.measure", "digits",
                                                                   "cutoff", "measure", "vtype", "to"):
            val = val[0]
            if isinstance(val, (np.floating, np.integer)) and n in ("add", "digits", "cutoff"):
                val = float(val) if n != "digits" else (int(val) if float(val) == int(val) else float(val))
        if n in ("correct", "drop00", "addyi", "addvi", "onlyo1", "append", "replace", "add.measure") and isinstance(val, (np.bool_, bool)):
            val = bool(val)
        if n in ("var.names",):
            val = [str(x) for x in (val if isinstance(val, (list, np.ndarray)) else [val])]
        if n == "digits" and isinstance(val, Named):
            val = dict(val)
        kw[pname] = val
    if case["id"] == "F-GEN-Inf-yi":  # the oracle JSON turns Inf and NaN into null; restore them
        kw["yi"] = np.array([np.inf, 0.2, 0.3, np.nan])
        kw["vi"] = np.array([0.1, 0.2, np.inf, 0.4])
    if case["id"] in _SPECIAL_YI_SLAB:
        kw["yi"] = _with_attrs(kw["yi"], slab=_SPECIAL_YI_SLAB[case["id"]])
    return kw


# ---------------------------------------------------------------------------
# comparing results with the oracle
# ---------------------------------------------------------------------------

def _num(x):
    return np.array([np.nan if v is None else v for v in x], dtype=float)


def _cmp_values(got, exp, what, rtol=RTOL):
    got = list(got.tolist() if hasattr(got, "tolist") else got)
    assert len(got) == len(exp), "%s: length %d vs %d" % (what, len(got), len(exp))
    if all(e is None or (isinstance(e, (int, float)) and not isinstance(e, bool)) for e in exp):
        g = np.array([np.nan if (x is None or (isinstance(x, str) and x == "")) and False else
                      (np.nan if x is None else x) for x in got], dtype=float)
        e = _num(exp)
        assert (np.isnan(g) == np.isnan(e)).all(), "%s: NA positions differ: %s vs %s" % (what, g, e)
        ok = ~np.isnan(e)
        np.testing.assert_allclose(g[ok], e[ok], rtol=rtol, atol=ATOL, err_msg=what)
    else:
        gs = [None if x is None else (x if isinstance(x, (bool, np.bool_)) else str(x)) for x in got]
        es = [None if x is None else x for x in exp]
        gs = [bool(x) if isinstance(x, np.bool_) else x for x in gs]
        assert gs == es, "%s: %s vs %s" % (what, gs, es)


def _unwrap(v):
    if isinstance(v, list) and len(v) == 1:
        return v[0]
    return v


def _cmp_attr(got_attr, exp_attr, what):
    if isinstance(exp_attr, dict):
        assert set(got_attr) == set(exp_attr), "%s: keys %s vs %s" % (what, sorted(got_attr), sorted(exp_attr))
        for k in exp_attr:
            assert float(got_attr[k]) == float(_unwrap(exp_attr[k])), "%s[%s]: %s vs %s" % (what, k, got_attr[k], exp_attr[k])
    else:
        _cmp_values(list(got_attr) if not isinstance(got_attr, str) else [got_attr], list(exp_attr) if isinstance(exp_attr, list) else [exp_attr], what)


def check_full(res, out, cid):
    assert isinstance(res, Escalc)
    assert out["class"] == ["escalc", "data.frame"]
    assert list(res.columns) == out["names"], "names %s vs %s" % (res.columns, out["names"])
    assert len(res) == out["nrow"]
    assert [str(r) for r in res.row_names] == out["row_names"], "row names"
    for col in out["columns"]:
        name = col["name"]
        _cmp_values(res[name], col["values"], "%s: column %s" % (cid, name), RTOL_OVERRIDE.get((cid, name), RTOL))
        got_at = res.col_attrs.get(name) or {}
        exp_at = col["attrs"] or {}
        assert set(got_at) == set(exp_at), "%s: column %s attr names %s vs %s" % (cid, name, sorted(got_at), sorted(exp_at))
        for k, ev in exp_at.items():
            _cmp_attr(got_at[k], ev, "%s: attr %s of %s" % (cid, k, name))
    exp_attrs = out["attrs"] or {}
    got_attrs = res.attrs
    assert set(got_attrs) == set(exp_attrs), "object attrs %s vs %s" % (sorted(got_attrs), sorted(exp_attrs))
    for k, ev in exp_attrs.items():
        _cmp_attr(got_attrs[k], ev, "attr " + k)


def check_compact(res, out):
    for name, got in (("yi", res.yi), ("vi", res.vi)):
        _cmp_values(got, out[name], name)
    exp_ni = out.get("ni")
    if exp_ni is not None:
        _cmp_values(res.ni, exp_ni, "ni")
    assert res.measure == out["measure"]


def check_rows(res, out, cid):
    """`out` serialised as row records (values only; attributes were not recorded)."""
    names = list(out[0].keys()) if out else []
    assert list(res.columns) == names, "names %s vs %s" % (res.columns, names)
    assert len(res) == len(out)
    for n in names:
        _cmp_values(res[n], [r[n] for r in out], "%s: column %s" % (cid, n))


def _warn_record(w):
    return [str(x.message) for x in w]


def run_case(case):
    kw = call_from_case(case)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        if "error" in case:
            with pytest.raises(ValueError) as ei:
                escalc(**kw)
            exp = case["error"].replace("  via", "\n  via")
            got = str(ei.value)
            assert got == case["error"] or got == exp or got.replace("\n", " ") == case["error"].replace("\n", " ") \
                or " ".join(got.split()) == " ".join(case["error"].split()), "message: %r vs %r" % (got, case["error"])
            return w
        res = escalc(**kw)
    out = case["out"]
    if isinstance(out, list):
        check_rows(res, out, case["id"])
    elif out.get("kind") == "data.frame":
        check_full(res, out, case["id"])
    elif out.get("kind") == "print":
        # the oracle was captured with options(width = 200); format() is print.escalc once the package
        # has registered the escalc methods (metafor/__init__.py)
        txt = res.format(None, width=200).split("\n")
        exp = list(out["lines"])
        while exp and exp[-1] == "":
            exp.pop()
        while txt and txt[-1] == "":
            txt.pop()
        assert txt == exp, "print output differs"
    else:
        check_compact(res, out)
    return w


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_escalc_oracle(case):
    run_case(case)


def test_warning_coverage():
    """Record (not require) whether the port emits the R warnings; text match is not required, only that the
    port warns about the same conditions.  The list of R warnings the port does not emit is printed."""
    missing, total = [], 0
    for c in CASES:
        exp = c.get("warnings") or []
        if not exp or "error" in c:
            continue
        kw = call_from_case(c)
        _esc._YICHECKS.clear()  # R's once-per-session size warning cache: start each case afresh
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            try:
                escalc(**kw)
            except ValueError:
                pass
        got = " || ".join(_warn_record(w))
        for e in exp:
            total += 1
            if e[:25] not in got:
                missing.append((c["id"], e))
    print("R warnings (case x message) %d; not emitted by the port: %d" % (total, len(missing)))
    for m in missing[:60]:
        print("  ", m)
