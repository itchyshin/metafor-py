# SPDX-License-Identifier: GPL-2.0-or-later
"""reshape group: run EVERY case of the R oracle (planning/w1/oracle-reshape.json) through the
Python port (to_long, to_table, to_wide, rcalc, blsplit, bldiag).

The oracle stores each case as the deparsed R call.  A small R-expression evaluator (below) turns
that text into calls of the port: it reproduces R's non-standard evaluation of the data-variable
arguments (a bare symbol that is a column of ``data`` is passed as a column *name*, any other
expression is evaluated with the data columns in scope and passed as an array), plus the handful
of base-R functions the cases use (c, paste, matrix, order, rbind, ...).  The expected values are
compared at rtol 1e-10 (integers / strings / NA positions exactly); names, row names, column
order, factor levels, dimnames and classes are compared as well.
"""
import json
import math
import re
import warnings

import numpy as np
import pytest

from metafor import reshape as R
from metafor.reshape import Factor, RArray, RFrame, RSparse, _wrap

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_escalc_helpers", "oracle-reshape.json")
with open(ORACLE) as fh:
    _O = json.load(fh)

RTOL = 1e-10
ATOL = 0.0

# Cases whose R result is an artefact of an R quirk that the port does not mirror.  They are run and
# their failure is reported, but they do not fail the suite; each is documented (with the measured
# deviation) in PROVENANCE-reshape.md.
KNOWN_MISMATCH = {}


# ---------------------------------------------------------------------------
# R vector helpers
# ---------------------------------------------------------------------------

class NamedVec(np.ndarray):
    names = None


def _nv(arr, names):
    out = np.asarray(arr).view(NamedVec)
    out.names = list(names)
    return out


def _vec(v):
    """python scalar / list -> R-like 1-D numpy vector"""
    if isinstance(v, np.ndarray):
        return v
    if isinstance(v, (list, tuple)):
        if any(isinstance(z, str) for z in v):
            return np.array([None if z is None else z for z in v], dtype=object)
        if any(z is None for z in v) and all(z is None or isinstance(z, bool) for z in v):
            return np.array(v, dtype=object)
        return np.array([np.nan if z is None else float(z) for z in v], dtype=float)
    if isinstance(v, str):
        return np.array([v], dtype=object)
    if isinstance(v, (bool, np.bool_)):
        return np.array([bool(v)])
    if v is None:
        return np.array([None], dtype=object)
    return np.array([float(v)])


def _is_chr(a):
    return isinstance(a, np.ndarray) and a.dtype.kind == "O" and any(isinstance(z, str) for z in a)


def _is_lgl_na(a):
    return isinstance(a, np.ndarray) and a.dtype.kind == "O" and not _is_chr(a)


def _c(*args, **named):
    parts = []
    names = []
    items = [(None, a) for a in args] + list(named.items())
    for nm, a in items:
        if a is None:
            continue
        if isinstance(a, Factor):
            a = np.array(a.values, dtype=object)
        a = _vec(a)
        parts.append(a)
        names.extend([nm] * len(a))
    if not parts:
        return None
    if any(_is_chr(p) for p in parts):
        vals = []
        for p in parts:
            for z in p:
                vals.append(None if R._isna(z) else (z if isinstance(z, str) else R._as_str(z)))
        out = np.array(vals, dtype=object)
    elif all(_is_lgl_na(p) or p.dtype.kind == "b" for p in parts) and any(_is_lgl_na(p) for p in parts):
        out = np.concatenate([p.astype(object) for p in parts])
    elif all(p.dtype.kind == "b" for p in parts):
        out = np.concatenate(parts)
    elif all(p.dtype.kind in "bi" for p in parts):
        out = np.concatenate([p.astype(np.int64) for p in parts])
    else:
        out = np.concatenate([np.array([np.nan if R._isna(z) else float(z) for z in p], dtype=float) for p in parts])
    if any(n is not None for n in names):
        return _nv(out, [n or "" for n in names])
    return out


def _seq(a, b):
    a, b = int(round(float(np.asarray(a).ravel()[0]))), int(round(float(np.asarray(b).ravel()[0])))
    return np.arange(a, b + 1, dtype=np.int64) if a <= b else np.arange(a, b - 1, -1, dtype=np.int64)


def _isnum(a):
    return isinstance(a, np.ndarray) and a.dtype.kind in "fi"


def _unwrap(x):
    if isinstance(x, RArray):
        return np.asarray(x)
    return x


def _arith(op, a, b):
    attrs = None
    for z in (a, b):
        if isinstance(z, RArray):
            attrs = (z.dimnames, z.cls)
            break
    ua, ub = _unwrap(a), _unwrap(b)
    if isinstance(ua, np.ndarray) and ua.dtype.kind == "O":
        ua = np.array([np.nan if R._isna(z) else z for z in ua], dtype=object) if not _is_chr(ua) else ua
    if op in ("==", "!="):
        if _is_chr(ua) or _is_chr(ub) or (isinstance(ua, np.ndarray) and ua.dtype.kind == "O") or \
                (isinstance(ub, np.ndarray) and ub.dtype.kind == "O"):
            la = list(np.broadcast_to(np.asarray(ua, dtype=object), np.broadcast(ua, ub).shape))
            lb = list(np.broadcast_to(np.asarray(ub, dtype=object), np.broadcast(ua, ub).shape))
            eq = np.array([(x is not None and y is not None and x == y) for x, y in zip(la, lb)], dtype=bool)
            return eq if op == "==" else ~eq
    with np.errstate(all="ignore"):
        if op == "+":
            r = ua + ub
        elif op == "-":
            r = ua - ub
        elif op == "*":
            r = ua * ub
        elif op == "/":
            r = np.true_divide(ua, ub)
        elif op == "^":
            r = np.power(np.asarray(ua, dtype=float), ub)
        elif op == "==":
            r = ua == ub
        elif op == "!=":
            r = ua != ub
        elif op == ">":
            r = ua > ub
        elif op == "<":
            r = ua < ub
        elif op == ">=":
            r = ua >= ub
        elif op == "<=":
            r = ua <= ub
        elif op in ("&", "&&"):
            r = np.logical_and(ua, ub)
        elif op in ("|", "||"):
            r = np.logical_or(ua, ub)
        elif op == "%in%":
            sb = {R._as_str(z) for z in np.atleast_1d(ub)}
            r = np.array([R._as_str(z) in sb for z in np.atleast_1d(ua)], dtype=bool)
        else:
            raise ValueError("operator " + op)
    if attrs is not None and isinstance(r, np.ndarray):
        return _wrap(r, attrs[0], attrs[1])
    return r


# ---------------------------------------------------------------------------
# R expression parser
# ---------------------------------------------------------------------------

_TOK = re.compile(r"""\s*(?:
    (?P<num>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?L?)
  | (?P<str>"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')
  | (?P<id>[A-Za-z.][A-Za-z0-9._]*)
  | (?P<op><-|<=|>=|==|!=|&&|\|\||%in%|\[\[|\]\]|[-+*/^<>=!&|~$@:,;(){}\[\]])
)""", re.X)


def _tokenize(src):
    pos, toks = 0, []
    while pos < len(src):
        m = _TOK.match(src, pos)
        if not m:
            if src[pos:].strip() == "":
                break
            raise SyntaxError("cannot tokenize %r at %d" % (src[pos:pos + 20], pos))
        kind = m.lastgroup
        toks.append((kind, m.group(kind), m.start(kind), m.end()))
        pos = m.end()
    return toks


_BINPREC = {"<-": (1, "R"), "=": (1, "R"), "~": (2, "L"), "||": (3, "L"), "|": (3, "L"), "&&": (4, "L"), "&": (4, "L"),
            "==": (6, "L"), "!=": (6, "L"), "<": (6, "L"), ">": (6, "L"), "<=": (6, "L"), ">=": (6, "L"),
            "+": (7, "L"), "-": (7, "L"), "*": (8, "L"), "/": (8, "L"), "%in%": (9, "L"), ":": (10, "L"),
            "^": (12, "R")}


class _Parser:
    def __init__(self, src):
        self.src = src
        self.t = _tokenize(src)
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None, len(self.src), len(self.src))

    def next(self):
        tok = self.peek()
        self.i += 1
        return tok

    def expect(self, v):
        tok = self.next()
        if tok[1] != v:
            raise SyntaxError("expected %r got %r" % (v, tok[1]))

    def parse_program(self):
        stmts = []
        while self.peek()[0] is not None:
            stmts.append(self.expr(0))
            if self.peek()[1] == ";":
                self.next()
        return stmts[0] if len(stmts) == 1 else ("block", stmts)

    def expr(self, minprec, allow_eq=True):
        startpos = self.peek()[2]
        left = self.unary()
        while True:
            kind, v, s, e = self.peek()
            if kind != "op" or v not in _BINPREC:
                break
            if v == "=" and not allow_eq:
                break
            prec, assoc = _BINPREC[v]
            if prec < minprec:
                break
            self.next()
            right = self.expr(prec if assoc == "R" else prec + 1)
            if v == "~":
                left = ("formula", self.src[startpos:self.t[self.i - 1][3]])
            elif v in ("<-", "="):
                left = ("assign", left, right)
            else:
                left = ("binop", v, left, right)
        return left

    def unary(self):
        kind, v, s, e = self.peek()
        if kind == "op" and v in ("-", "+"):
            self.next()
            return ("unop", v, self.expr(11))
        if kind == "op" and v == "!":
            self.next()
            return ("unop", "!", self.expr(5))
        return self.postfix(self.primary())

    def postfix(self, node):
        while True:
            kind, v, s, e = self.peek()
            if kind == "op" and v == "(":
                self.next()
                args = self.args(")")
                node = ("call", node, args)
            elif kind == "op" and v == "[[":
                self.next()
                args = self.args("]]")
                node = ("idx2", node, [a for _, a in args])
            elif kind == "op" and v == "[":
                self.next()
                args = self.args("]", allow_empty=True)
                node = ("idx", node, [a for _, a in args])
            elif kind == "op" and v == "$":
                self.next()
                nk, nv, _, _ = self.next()
                node = ("dollar", node, nv.strip('"'))
            else:
                break
        return node

    def args(self, close, allow_empty=False):
        out = []
        if self.peek()[1] == close and self.peek()[0] == "op":
            self.next()
            return out
        while True:
            kind, v, s, e = self.peek()
            if allow_empty and kind == "op" and v in (",", close):
                out.append((None, ("empty",)))
            else:
                name = None
                if kind in ("id", "str") and self.i + 1 < len(self.t) and self.t[self.i + 1][0] == "op" and \
                        self.t[self.i + 1][1] == "=":
                    name = v.strip('"') if kind == "str" else v
                    self.next()
                    self.next()
                out.append((name, self.expr(2, allow_eq=False)))
            kind, v, s, e = self.peek()
            if kind == "op" and v == ",":
                self.next()
                continue
            if kind == "op" and v == close:
                self.next()
                return out
            raise SyntaxError("expected , or %s got %r" % (close, v))

    def primary(self):
        kind, v, s, e = self.next()
        if kind == "num":
            if v.endswith("L"):
                return ("num", float(v[:-1]), True)
            return ("num", float(v), False)
        if kind == "str":
            return ("str", bytes(v[1:-1], "utf-8").decode("unicode_escape"))
        if kind == "id":
            if v == "function":
                self.expect("(")
                params = []
                while self.peek()[1] != ")":
                    pk, pv, _, _ = self.next()
                    params.append(pv)
                    if self.peek()[1] == ",":
                        self.next()
                self.expect(")")
                body = self.expr(2, allow_eq=False)
                return ("func", params, body)
            return ("id", v)
        if kind == "op" and v == "(":
            node = self.expr(0)
            self.expect(")")
            return node
        if kind == "op" and v == "{":
            stmts = []
            while self.peek()[1] != "}":
                stmts.append(self.expr(0))
                if self.peek()[1] == ";":
                    self.next()
            self.expect("}")
            return ("block", stmts)
        raise SyntaxError("unexpected token %r" % (v,))


def parse_r(src):
    return _Parser(src).parse_program()


# ---------------------------------------------------------------------------
# evaluator
# ---------------------------------------------------------------------------

class Closure:
    def __init__(self, params, body, env, ev):
        self.params, self.body, self.env, self.ev = params, body, env, ev

    def __call__(self, *args, **kw):
        local = dict(zip(self.params, args))
        for k, v in kw.items():
            local[k] = v
        env = dict(self.env)
        env.update(local)
        return self.ev.eval(self.body, env)


class _Cleanup(list):
    pass


def _as_index(idx, n):
    """R vector index -> list of 0-based positions or None (NA) positions."""
    a = np.atleast_1d(np.asarray(idx))
    if a.dtype.kind == "b":
        if len(a) < n:
            a = np.concatenate([a, np.zeros(n - len(a), bool)])
        return [i for i in range(n) if a[i]]
    vals = [None if R._isna(z) else float(z) for z in a]
    vals = [v for v in vals if v != 0] if all(v is not None for v in vals) else vals
    if any(v is not None and v < 0 for v in vals):
        ex = {int(-v) - 1 for v in vals}
        return [i for i in range(n) if i not in ex]
    return [None if v is None else int(v) - 1 for v in vals]


def _vget(x, idx):
    if isinstance(x, Factor):
        pos = _as_index(idx, len(x))
        return Factor.take(x, [p for p in pos])
    arr = np.asarray(x)
    pos = _as_index(idx, len(arr))
    if any(p is None or p >= len(arr) for p in pos):
        out = []
        for p in pos:
            out.append(None if (p is None or p >= len(arr)) else arr[p])
        return _c(*[_vec(z) for z in out]) if arr.dtype.kind != "O" else np.array(out, dtype=object)
    return arr[pos]


def _vset(x, idx, val):
    arr = np.asarray(x)
    n = len(arr)
    pos = _as_index(idx, n)
    val = _vec(val) if not isinstance(val, Factor) else np.array(val.values, dtype=object)
    mx = max([p for p in pos if p is not None], default=-1)
    if arr.dtype.kind == "O" or _is_chr(val):
        new = np.array(arr, dtype=object)
        if mx >= n:
            new = np.concatenate([new, np.array([None] * (mx + 1 - n), dtype=object)])
        for j, p in enumerate(pos):
            z = val[j % len(val)]
            new[p] = None if R._isna(z) else (z if isinstance(z, str) else R._as_str(z))
        return new
    new = np.array(arr, dtype=float)
    if mx >= n:
        new = np.concatenate([new, np.full(mx + 1 - n, np.nan)])
    for j, p in enumerate(pos):
        z = val[j % len(val)]
        new[p] = np.nan if R._isna(z) else float(z)
    return new


def _rframe_rows(df, rows):
    pos = _as_index(rows, df.nrow)
    return df.take(pos)


class Evaluator:
    def __init__(self, base_env):
        self.base = base_env
        self.cleanups = _Cleanup()

    # -- evaluation ---------------------------------------------------------
    def eval(self, node, env):
        t = node[0]
        if t == "num":
            return np.array([node[1]]) if not node[2] else np.array([int(node[1])], dtype=np.int64)
        if t == "str":
            return np.array([node[1]], dtype=object)
        if t == "id":
            n = node[1]
            if n in env:
                return env[n]
            if n == "TRUE":
                return np.array([True])
            if n == "FALSE":
                return np.array([False])
            if n == "NULL":
                return None
            if n == "NA":
                return np.array([None], dtype=object)
            if n == "Inf":
                return np.array([np.inf])
            if n in self.base:
                return self.base[n]
            raise NameError("object '%s' not found" % n)
        if t == "empty":
            return "EMPTY"
        if t == "formula":
            return node[1]
        if t == "block":
            res = None
            for s in node[1]:
                res = self.eval(s, env)
            return res
        if t == "func":
            return Closure(node[1], node[2], env, self)
        if t == "unop":
            v = self.eval(node[2], env)
            if node[1] == "-":
                return _arith("-", np.array([0.0]) if not isinstance(v, np.ndarray) or v.dtype.kind != "i" else np.array([0]), v)
            if node[1] == "!":
                return ~np.asarray(v, dtype=bool)
            return v
        if t == "binop":
            op = node[1]
            if op == ":":
                return _seq(self.eval(node[2], env), self.eval(node[3], env))
            return _arith(op, self.eval(node[2], env), self.eval(node[3], env))
        if t == "dollar":
            obj = self.eval(node[1], env)
            return self.dollar(obj, node[2])
        if t == "idx":
            obj = self.eval(node[1], env)
            args = [self.eval(a, env) for a in node[2]]
            return self.index(obj, args)
        if t == "idx2":
            obj = self.eval(node[1], env)
            args = [self.eval(a, env) for a in node[2]]
            i = int(round(float(np.asarray(args[0]).ravel()[0]))) - 1
            return obj[i] if isinstance(obj, list) else list(obj.values())[i]
        if t == "assign":
            val = self.eval(node[2], env)
            self.assign(node[1], val, env)
            return val
        if t == "call":
            return self.call(node, env)
        raise ValueError("cannot evaluate %r" % (t,))

    def dollar(self, obj, name):
        if isinstance(obj, RFrame):
            return obj[name] if name in obj else None
        if isinstance(obj, dict):
            return obj.get(name)
        raise TypeError("$ on %r" % type(obj))

    def index(self, obj, args):
        if isinstance(obj, RFrame):
            rows = args[0] if args else "EMPTY"
            cols = args[1] if len(args) > 1 else "EMPTY"
            out = obj
            if not (isinstance(rows, str) and rows == "EMPTY"):
                out = _rframe_rows(out, rows)
            if not (isinstance(cols, str) and cols == "EMPTY"):
                pos = _as_index(cols, obj.ncol)
                if len(args) > 1:
                    if len(pos) == 1:
                        return out.get_col(pos[0])
                    out = out.select(pos)
                else:
                    out = out.select(pos)
            return out
        if isinstance(obj, np.ndarray) and obj.ndim == 2:
            dn = getattr(obj, "dimnames", None)
            a = np.asarray(obj)
            rows = args[0] if not (isinstance(args[0], str) and args[0] == "EMPTY") else None
            cols = args[1] if len(args) > 1 and not (isinstance(args[1], str) and args[1] == "EMPTY") else None
            ri = list(range(a.shape[0])) if rows is None else _as_index(rows, a.shape[0])
            ci = list(range(a.shape[1])) if cols is None else _as_index(cols, a.shape[1])
            sub = a[np.ix_(ri, ci)]
            if len(ri) == 1 or len(ci) == 1:
                return sub.ravel()
            ndn = None
            if dn is not None:
                ndn = [None if dn[0] is None else [dn[0][i] for i in ri], None if dn[1] is None else [dn[1][i] for i in ci]]
            return _wrap(sub, ndn, getattr(obj, "cls", None))
        if isinstance(obj, (list, dict)):
            raise TypeError("single-bracket list index not supported")
        return _vget(obj, args[0])

    def assign(self, target, val, env):
        t = target[0]
        if t == "id":
            env[target[1]] = val
            return
        if t == "dollar":
            obj = self.eval(target[1], env)
            if isinstance(obj, RFrame):
                v = val
                n = len(v)
                if n != obj.nrow:
                    raise ValueError("replacement has %d rows, data has %d" % (n, obj.nrow))
                new = obj.copy()
                new.set_col(target[2], v)
            else:
                new = dict(obj)
                new[target[2]] = val
            self.assign(target[1], new, env)
            return
        if t == "idx":
            obj = self.eval(target[1], env)
            args = [self.eval(a, env) for a in target[2]]
            if isinstance(obj, np.ndarray) and obj.ndim == 2:
                a = np.array(obj, dtype=float)
                ri = _as_index(args[0], a.shape[0])
                ci = _as_index(args[1], a.shape[1])
                a[np.ix_(ri, ci)] = float(np.asarray(val).ravel()[0])
                new = _wrap(a, getattr(obj, "dimnames", None), getattr(obj, "cls", None))
            else:
                new = _vset(obj, args[0], val)
            self.assign(target[1], new, env)
            return
        raise ValueError("cannot assign to %r" % (t,))

    # -- calls --------------------------------------------------------------
    def call(self, node, env):
        fnode, argnodes = node[1], node[2]
        fname = fnode[1] if fnode[0] == "id" else None
        if fname in _TARGETS:
            return self.call_target(fname, argnodes, env)
        if fname == "withr_na":
            na = self.eval(argnodes[0][1], env)
            old = R.OPTIONS["na.action"]
            R.OPTIONS["na.action"] = na[0]
            try:
                return self.eval(argnodes[1][1], env)
            finally:
                R.OPTIONS["na.action"] = old
        if fname == "on.exit":
            self.cleanups.append(argnodes[0][1])
            return None
        if fname == "options":
            old = {}
            for nm, a in argnodes:
                v = self.eval(a, env)
                if nm is None and isinstance(v, dict):
                    R.OPTIONS.update({k: z for k, z in v.items() if z is not None})
                    continue
                old[nm] = R.OPTIONS.get(nm)
                R.OPTIONS[nm] = v[0] if isinstance(v, np.ndarray) else v
            return old
        f = self.eval(fnode, env)
        pos, kw = [], {}
        for nm, a in argnodes:
            v = self.eval(a, env)
            if nm is None:
                pos.append(v)
            else:
                kw[nm] = v
        if isinstance(f, dict):  # result of options() (restore)
            for k, v in f.items():
                R.OPTIONS[k] = v
            return None
        return f(*pos, **kw)

    def run_cleanups(self, env):
        while self.cleanups:
            n = self.cleanups.pop()
            self.eval(n, env)

    # -- target functions -----------------------------------------------------
    def call_target(self, fname, argnodes, env):
        pos_nodes = [a for nm, a in argnodes if nm is None]
        named = [(nm, a) for nm, a in argnodes if nm is not None]
        kwargs = {}
        positional = []
        spec = _TARGETS[fname]
        if spec.get("varargs"):
            positional = [("pos", a) for a in pos_nodes]
        else:
            pos_names = list(spec["positional"])
            if len(pos_nodes) > len(pos_names):
                raise TypeError("too many positional arguments")
            named = list(zip(pos_names, pos_nodes)) + named
        # evaluate data first
        data_val = None
        for nm, a in named:
            if nm == spec.get("data_arg", "data"):
                data_val = self.eval(a, env)
        scope = dict(env)
        colnames = []
        if isinstance(data_val, RFrame):
            for n, c in zip(data_val.names, data_val._cols):
                scope.setdefault(n, c) if False else scope.__setitem__(n, c)
            colnames = data_val.names
        elif isinstance(data_val, dict):
            for n, c in data_val.items():
                scope[n] = R._as_col(c) if not isinstance(c, (RFrame,)) else c
            colnames = list(data_val)
        elif isinstance(data_val, np.ndarray) and data_val.ndim == 2:
            cn = R._colnames_of(data_val) or []
            for j, n in enumerate(cn):
                scope[n] = np.asarray(data_val)[:, j]
            colnames = list(cn)
        pyname = spec.get("rename", {})
        for nm, a in named:
            key = pyname.get(nm, nm.replace(".", "_") if nm not in spec.get("keep_dots", ()) else nm)
            if nm in spec.get("nse", ()):
                if a[0] == "id" and a[1] in colnames:
                    kwargs[key] = a[1]
                else:
                    try:
                        kwargs[key] = self.eval(a, scope)
                    except NameError:
                        kwargs[key] = np.array([np.nan])  # R evaluates lazily; error comes from elsewhere
            elif nm == "order" and fname == "bldiag":
                kwargs["order"] = self.eval(a, env)
                kwargs["order_called"] = bool(a[0] == "call" and a[1] == ("id", "order"))
            else:
                v = self.eval(a, env)
                kwargs[key] = _scalarize(nm, v, spec)
        if "measure" in kwargs and kwargs["measure"] is not None:
            pass
        pos_vals = [self.eval(a, env) for _, a in positional]
        fn = spec["fn"]
        if spec.get("varargs"):
            return fn(*pos_vals, **kwargs)
        return fn(**kwargs)


_SCALAR_ARGS = {"measure", "to", "add", "drop00", "vlong", "rtoz", "sparse", "nfun", "upper", "simplify", "sort",
                "noid", "minlen", "study", "grp", "ref", "addid", "addcomp", "adddesign", "fun"}


def _scalarize(name, v, spec):
    if name in _SCALAR_ARGS and isinstance(v, np.ndarray) and v.size == 1:
        z = v.reshape(-1)[0]
        if isinstance(z, (np.bool_, bool)):
            return bool(z)
        if v.dtype.kind in "fi":
            return float(z)
        return z
    if name == "append" and isinstance(v, np.ndarray) and v.dtype.kind == "b" and v.size == 1:
        return bool(v[0])
    if name == "args":
        if isinstance(v, NamedVec):
            return {n: np.array([x]) for n, x in zip(v.names, np.asarray(v))}
        return v
    if name in ("rows", "cols") and isinstance(v, np.ndarray):
        return list(v)
    if name == "var.names" and isinstance(v, np.ndarray) and v.dtype.kind == "O":
        return [str(z) for z in v]
    if isinstance(v, np.ndarray) and not isinstance(v, RArray) and name in ("vnames",):
        return list(v)
    if name == "grpvars" and isinstance(v, np.ndarray) and v.size == 1:
        z = v.reshape(-1)[0]
        return bool(z) if isinstance(z, (bool, np.bool_)) else (float(z) if v.dtype.kind in "fi" else z)
    return v


# ---------------------------------------------------------------------------
# base-R builtins used by the oracle calls
# ---------------------------------------------------------------------------

def _paste(*args, sep=" ", **kw):
    sep = sep if isinstance(sep, str) else sep[0]
    vs = [_chars(a) for a in args]
    n = max(len(v) for v in vs) if vs else 0
    return np.array([sep.join("NA" if v[i % len(v)] is None else v[i % len(v)] for v in vs) for i in range(n)], dtype=object)


def _chars(a):
    if isinstance(a, Factor):
        return list(a.values)
    return [None if R._isna(z) else (z if isinstance(z, str) else R._as_str(z)) for z in np.atleast_1d(a)]


def _matrix(data=None, nrow=None, ncol=None, byrow=None, **kw):
    d = np.atleast_1d(_vec(data) if not isinstance(data, np.ndarray) else data)
    nr = int(float(np.asarray(nrow).ravel()[0])) if nrow is not None else None
    nc = int(float(np.asarray(ncol).ravel()[0])) if ncol is not None else None
    if nr is None and nc is None:
        nr, nc = len(d), 1
    elif nr is None:
        nr = int(math.ceil(len(d) / nc))
    elif nc is None:
        nc = int(math.ceil(len(d) / nr))
    if d.dtype.kind == "b":
        d = d.astype(float) if False else d
    if len(d) == 0:
        return np.full((nr, nc), np.nan) if d.dtype.kind != "b" else np.zeros((nr, nc), dtype=bool)
    flat = np.resize(d, nr * nc)
    return flat.reshape((nr, nc), order="F")


def _order(x):
    vals = list(np.atleast_1d(x))
    return R._r_order(vals) + 1


def _rep(x, times=None, each=None, **kw):
    v = _vec(x)
    if each is not None:
        v = np.repeat(v, int(float(np.asarray(each).ravel()[0])))
    if times is not None:
        t = int(float(np.asarray(times).ravel()[0]))
        v = np.tile(v, t)
    return v


def _factor(x, levels=None, **kw):
    vals = list(x.values) if isinstance(x, Factor) else [None if R._isna(z) else z for z in np.atleast_1d(x)]
    return Factor(vals, levels=None if levels is None else list(np.atleast_1d(levels)))


def _unique(x):
    a = np.atleast_1d(x)
    seen, out = set(), []
    for z in a:
        k = None if R._isna(z) else (z if isinstance(z, str) else float(z))
        if k in seen:
            continue
        seen.add(k)
        out.append(z)
    return np.array(out, dtype=a.dtype)


def _match(x, table):
    tb = [R._as_str(z) for z in np.atleast_1d(table)]
    out = []
    for z in np.atleast_1d(x):
        s = R._as_str(z)
        out.append(tb.index(s) + 1 if s in tb else np.nan)
    out = np.array(out, dtype=float)
    return out.astype(np.int64) if not np.isnan(out).any() else out


def _list(*args, **kw):
    if kw and not args:
        return dict(kw)
    if kw:
        raise ValueError("mixed list not supported")
    return list(args)


def _data_frame(*args, **kw):
    names = list(kw.keys())
    cols = [R._as_col(v) for v in kw.values()]
    return RFrame(names, cols)


def _rbind(*dfs):
    base = dfs[0]
    cols = []
    for j in range(base.ncol):
        parts = [d.get_col(j) for d in dfs]
        cols.append(R._concat_cols(parts))
    rn = [str(i + 1) for i in range(sum(d.nrow for d in dfs))]
    return RFrame(base.names, cols, rn)


def _as_matrix(x):
    if isinstance(x, RSparse):
        return x.toarray()
    if isinstance(x, RFrame):
        cols = [np.asarray(c, dtype=float) for c in x._cols]
        return _wrap(np.column_stack(cols), [None, x.names], None)
    return x


def _as_data_frame(x):
    if isinstance(x, np.ndarray) and x.ndim == 2:
        return RFrame(["V%d" % (j + 1) for j in range(x.shape[1])], [np.asarray(x)[:, j] for j in range(x.shape[1])])
    return x


def _as_list(x):
    if isinstance(x, RFrame):
        return {n: c for n, c in zip(x.names, x._cols)}
    return x


def _structure(x, dimnames=None, **kw):
    if dimnames is not None:
        dn = [None if d is None else list(d) for d in dimnames]
        return _wrap(np.asarray(x), dn, getattr(x, "cls", None))
    return x


def _lapply(x, f):
    items = list(x.values()) if isinstance(x, dict) else list(x) if isinstance(x, (list, tuple)) else \
        [np.array([z]) for z in np.atleast_1d(x)]
    return [f(i) for i in items]


def _det(x):
    return np.array([np.linalg.det(np.asarray(x, dtype=float))])


def _dim(x):
    return np.array(np.asarray(x).shape, dtype=np.int64)


def _solve(x, **kw):
    a = np.asarray(x, dtype=float)
    dn = getattr(x, "dimnames", None)
    inv = np.linalg.inv(a)
    return _wrap(inv, None if dn is None else [dn[1], dn[0]], None)


def _cov2cor(x):
    a = np.asarray(x, dtype=float)
    d = 1 / np.sqrt(np.diag(a))
    r = a * d[:, None] * d[None, :]
    np.fill_diagonal(r, 1.0)
    return _wrap(r, getattr(x, "dimnames", None), None)


def _sum(x, **kw):
    a = np.asarray(x, dtype=float)
    if kw.get("na.rm") is not None and bool(np.asarray(kw["na.rm"]).ravel()[0]):
        return np.array([np.nansum(a)])
    return np.array([a.sum()])


def _max(x, **kw):
    return np.array([np.max(np.asarray(x, dtype=float))])


_BUILTINS = {
    "c": _c, "paste": _paste, "paste0": lambda *a, **k: _paste(*a, sep="", **{x: y for x, y in k.items() if x != "sep"}),
    "letters": np.array(list("abcdefghijklmnopqrstuvwxyz"), dtype=object), "rev": lambda x: np.asarray(x)[::-1],
    "order": _order, "matrix": _matrix, "structure": _structure, "lapply": _lapply, "list": _list, "rep": _rep,
    "factor": _factor, "match": _match, "unique": _unique, "as.list": _as_list, "as.data.frame": _as_data_frame,
    "as.matrix": _as_matrix, "data.frame": _data_frame, "rbind": _rbind, "numeric": lambda n: np.zeros(int(float(np.asarray(n).ravel()[0]))),
    "sum": _sum, "max": _max, "det": _det, "dim": _dim, "solve": _solve, "cov2cor": _cov2cor,
}


def _rname(x):
    return x


_TARGETS = {
    "to.long": dict(fn=R.to_long, positional=["measure"], nse=("ai", "bi", "ci", "di", "n1i", "n2i", "x1i", "x2i", "t1i", "t2i",
                                                               "m1i", "m2i", "sd1i", "sd2i", "xi", "mi", "ri", "ti", "sdi",
                                                               "ni", "slab", "subset")),
    "to.table": dict(fn=R.to_table, positional=["measure"], nse=("ai", "bi", "ci", "di", "n1i", "n2i", "x1i", "x2i", "t1i",
                                                                 "t2i", "m1i", "m2i", "sd1i", "sd2i", "xi", "mi", "ri", "ti",
                                                                 "sdi", "ni", "slab", "subset")),
    "to.wide": dict(fn=R.to_wide, positional=["data"]),
    "rcalc": dict(fn=R.rcalc, positional=["x"], nse=("ni",)),
    "blsplit": dict(fn=R.blsplit, positional=["x"]),
    "bldiag": dict(fn=R.bldiag, positional=[], varargs=True),
}


# ---------------------------------------------------------------------------
# oracle argument decoding
# ---------------------------------------------------------------------------

def _decode_vec(v):
    if isinstance(v, list):
        if any(isinstance(z, str) for z in v):
            return np.array(v, dtype=object)
        if v and all(isinstance(z, bool) for z in v):
            return np.array(v)
        return np.array([np.nan if z is None else float(z) for z in v], dtype=float)
    if isinstance(v, str):
        return np.array([v], dtype=object)
    if isinstance(v, bool):
        return np.array([v])
    if v is None:
        return np.array([None], dtype=object)
    return np.array([float(v)])


def _dn(d):
    if not d:
        return None
    return [None if (z is None or z == {}) else list(z) if isinstance(z, list) else [z] for z in d]


def _decode_matrix(o):
    dim = o["dim"]
    vals = o["values"]
    arr = np.array([np.nan if z is None else float(z) for z in vals], dtype=float).reshape(dim, order="F")
    cls = tuple(o["class"]) if "vcovmat" in o.get("class", []) else None
    return _wrap(arr, _dn(o.get("dimnames")), cls)


def decode(o):
    if isinstance(o, dict):
        t = o.get("_type")
        if t == "data.frame":
            names = o["names"]
            cols = []
            for n in names:
                c = o["columns"][n]
                if isinstance(c, dict) and c.get("_type") == "factor":
                    cols.append(Factor(c["values"], levels=c["levels"]))
                else:
                    cols.append(R._as_col(_decode_vec(c)))
            return RFrame(names, cols)
        if t == "matrix":
            return _decode_matrix(o)
        if t == "Matrix":
            d = _decode_matrix(o["dense"])
            return RSparse(np.asarray(d), d.dimnames, o["class"])
        return {k: decode(v) for k, v in o.items()}
    if isinstance(o, list) and o and all(isinstance(z, (dict,)) for z in o):
        return [decode(z) for z in o]
    return _decode_vec(o)


# ---------------------------------------------------------------------------
# comparison
# ---------------------------------------------------------------------------

def _expvals(o):
    vals = o["values"]
    special = o.get("special")
    out = []
    for i, v in enumerate(vals):
        if v is None:
            s = special[i] if special else None
            if s in ("NaN",):
                out.append(np.nan)
            elif s == "Inf":
                out.append(np.inf)
            elif s == "-Inf":
                out.append(-np.inf)
            else:
                out.append(np.nan)
        else:
            out.append(v)
    return out


def _typeof(a):
    a = np.asarray(a)
    if a.dtype.kind == "b":
        return "logical"
    if a.dtype.kind in "iu":
        return "integer"
    if a.dtype.kind == "f":
        return "double"
    if a.dtype.kind == "O":
        return "character" if any(isinstance(z, str) for z in a) else "logical"
    return "character"


def _cmp_vector(exp, got, where):
    t = exp.get("typeof")
    vals = exp["values"]
    if isinstance(got, Factor):
        raise AssertionError("%s: got a factor, expected vector" % where)
    g = np.atleast_1d(np.asarray(got))
    gt = _typeof(g)
    if t == "character":
        assert gt in ("character", "logical"), "%s: typeof %s vs %s" % (where, t, gt)
        gl = [None if R._isna(z) else z for z in g]
        assert gl == list(vals), "%s: values %s vs %s" % (where, gl[:6], vals[:6])
        return
    if t == "logical":
        assert gt in ("logical", "double"), "%s: typeof %s vs %s" % (where, t, gt)
        gl = [None if R._isna(z) else float(z) for z in g]
        el = [None if z is None else float(z) for z in vals]
        assert gl == el, "%s: logical values differ" % where
        return
    # numeric
    assert gt in ("double", "integer") or (gt == "logical" and all(R._isna(z) for z in g)), \
        "%s: typeof %s vs %s" % (where, t, gt)
    ev = np.array(_expvals(exp), dtype=float)
    gv = np.array([np.nan if R._isna(z) else float(z) for z in g], dtype=float)
    assert gv.shape == ev.shape, "%s: length %s vs %s" % (where, gv.shape, ev.shape)
    assert (np.isnan(gv) == np.isnan(ev)).all(), "%s: NA positions differ: %s vs %s" % (where, gv, ev)
    ok = ~np.isnan(ev)
    fin = ok & np.isfinite(ev)
    assert ((gv[ok & ~np.isfinite(ev)]) == ev[ok & ~np.isfinite(ev)]).all(), "%s: Inf mismatch" % where
    np.testing.assert_allclose(gv[fin], ev[fin], rtol=RTOL, atol=ATOL, err_msg=where)
    if t == "integer" and gt == "double":
        assert (gv[fin] == np.round(gv[fin])).all(), "%s: expected integer values" % where
    if t == "double" and gt == "integer":
        pass


def _cmp_array(exp, got, where):
    dim = exp["dim"]
    g = np.asarray(got)
    assert list(g.shape) == list(dim), "%s: dim %s vs %s" % (where, g.shape, dim)
    expdn = exp.get("dimnames")
    gdn = getattr(got, "dimnames", None)
    if expdn:
        assert gdn is not None, "%s: expected dimnames %s" % (where, expdn)
        for a, b in zip(expdn, gdn):
            assert (a if a is None else list(a)) == b, "%s: dimnames %s vs %s" % (where, expdn, gdn)
    else:
        assert gdn is None or all(d is None for d in gdn), "%s: unexpected dimnames %s" % (where, gdn)
    cls = getattr(got, "cls", None)
    gcls = list(cls) if cls else (["matrix", "array"] if len(dim) == 2 else ["array"])
    assert list(exp["class"]) == gcls, "%s: class %s vs %s" % (where, exp["class"], gcls)
    t = exp["typeof"]
    if g.size:
        assert _typeof(g) in ({"double": ("double", "integer"), "logical": ("logical",), "integer": ("integer", "double")}[t]), \
            "%s: typeof %s vs %s" % (where, t, _typeof(g))
    ev = np.array(_expvals(exp), dtype=float)
    gv = np.array([np.nan if R._isna(z) else float(z) for z in g.ravel(order="F")], dtype=float)
    assert gv.shape == ev.shape, "%s: size" % where
    assert (np.isnan(gv) == np.isnan(ev)).all(), "%s: NA positions differ" % where
    ok = ~np.isnan(ev)
    inf = ok & ~np.isfinite(ev)
    assert (gv[inf] == ev[inf]).all(), "%s: Inf mismatch" % where
    fin = ok & np.isfinite(ev)
    np.testing.assert_allclose(gv[fin], ev[fin], rtol=RTOL, atol=ATOL, err_msg=where)


def compare(exp, got, where="out"):
    if exp is None or exp == {}:
        assert got is None, "%s: expected NULL, got %r" % (where, type(got))
        return
    t = exp["_type"]
    if t == "data.frame":
        assert isinstance(got, RFrame), "%s: expected data frame, got %s" % (where, type(got))
        assert got.names == list(exp["names"]), "%s: names %s vs %s" % (where, got.names, exp["names"])
        assert got.row_names == list(exp["row.names"]), "%s: row names" % where
        assert got.nrow == exp["nrow"], "%s: nrow" % where
        for j, (n, ec) in enumerate(zip(exp["names"], exp["columns"])):
            gc = got.get_col(j)
            w = "%s$%s" % (where, n)
            if ec["_type"] == "factor":
                assert isinstance(gc, Factor), "%s: expected factor, got %s" % (w, type(gc))
                assert gc.levels == list(ec["levels"]), "%s: levels %s vs %s" % (w, gc.levels, ec["levels"])
                assert list(gc.values) == list(ec["values"]), "%s: values %s vs %s" % (w, list(gc.values)[:8], ec["values"][:8])
                assert list(gc.codes + 1) == [(-1 + 1) if c is None else c for c in ec["codes"]] or \
                    list(gc.codes + 1) == [0 if c is None else c for c in ec["codes"]], "%s: codes" % w
            else:
                _cmp_vector(ec, gc, w)
        return
    if t == "array":
        assert isinstance(got, np.ndarray), "%s: expected array, got %s" % (where, type(got))
        _cmp_array(exp, got, where)
        return
    if t == "Matrix":
        assert isinstance(got, RSparse), "%s: expected sparse, got %s" % (where, type(got))
        assert exp["class"] == got.cls, "%s: class %s vs %s" % (where, exp["class"], got.cls)
        _cmp_array(exp["dense"], got.toarray(), where)
        return
    if t == "list":
        names = exp.get("names")
        if isinstance(got, R.RList):
            assert list(got.names or []) == list(names or []), "%s: names %s vs %s" % (where, got.names, names)
            gitems = list(got)
        elif isinstance(got, dict):
            assert names is not None, "%s: expected unnamed list, got dict" % where
            assert list(got.keys()) == list(names), "%s: names %s vs %s" % (where, list(got.keys()), names)
            gitems = list(got.values())
        else:
            assert isinstance(got, (list, tuple)), "%s: expected list, got %s" % (where, type(got))
            assert not names, "%s: expected names %s" % (where, names)
            gitems = list(got)
        assert len(gitems) == exp["n"], "%s: list length" % where
        for i, (e, g) in enumerate(zip(exp["items"], gitems)):
            compare(e, g, "%s[[%d]]" % (where, i + 1))
        return
    if t == "vector":
        _cmp_vector(exp, got if isinstance(got, np.ndarray) else np.atleast_1d(np.asarray(got)), where)
        return
    raise AssertionError("unknown oracle type %s" % t)


# ---------------------------------------------------------------------------
# run one case
# ---------------------------------------------------------------------------

_STATS = {"warn_expected": 0, "warn_missing": 0, "warn_unexpected": 0, "known": []}


def run_case(case):
    env = {k: decode(v) for k, v in case["args"].items()} if isinstance(case["args"], dict) else {}
    ev = Evaluator(_BUILTINS)
    ast = parse_r(case["call"])
    saved = dict(R.OPTIONS)
    try:
        with warnings.catch_warnings(record=True) as wl:
            warnings.simplefilter("always")
            try:
                with np.errstate(all="ignore"):
                    got = ev.eval(ast, env)
                err = None
            except Exception as e:  # noqa: BLE001
                got, err = None, e
            finally:
                ev.run_cleanups(env)
    finally:
        R.OPTIONS.clear()
        R.OPTIONS.update(saved)
    return got, err, [str(w.message) for w in wl]


def _norm(m):
    return " ".join(str(m).split())


@pytest.mark.parametrize("case", _O["cases"], ids=[c["id"] for c in _O["cases"]])
def test_reshape_case(case):
    try:
        got, err, wl = run_case(case)
        if "warnings" in case:
            _STATS["warn_expected"] += 1
            if not wl:
                _STATS["warn_missing"] += 1
        elif wl and "error" not in case:
            _STATS["warn_unexpected"] += 1
        if "error" in case:
            assert err is not None, "expected an error: %s; got %r" % (case["error"], got)
            if _norm(case["error"]) != _norm(err):
                raise AssertionError("error message differs: R %r vs port %r" % (case["error"], str(err)))
            return
        assert err is None, "unexpected error %s: %s" % (type(err).__name__, err)
        compare(case["out"], got, case["id"])
    except AssertionError:
        if case["id"] in KNOWN_MISMATCH:
            _STATS["known"].append(case["id"])
            return
        raise


def test_zz_summary():
    print("\nwarnings: R warned in %d cases, port silent in %d; port warned where R did not in %d; known mismatches: %s"
          % (_STATS["warn_expected"], _STATS["warn_missing"], _STATS["warn_unexpected"], _STATS["known"]))
