# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of formula.rma(), model.matrix.rma(), update.rma() and simulate.rma() from the R package metafor 5.3-4
# (R/formula.rma.r, model.matrix.rma.r, update.rma.r, simulate.rma.r, and the helpers .mvrnorm() / .applyolim()),
# plus the parts of R's stats::update.formula() / terms.formula(simplify = TRUE) and of rnorm() (Mersenne-Twister,
# Inversion) that these need.  Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under
# GPL-2.0-or-later.  R itself is GPL-2 | GPL-3.
"""Model-object utilities for every ``rma`` fit: ``formula_rma``, ``model_matrix_rma``, ``update_rma``,
``simulate_rma``.

Conventions of this version:

* R's ``options(na.action)`` is the keyword ``na_action`` ("na.omit", "na.exclude", "na.pass", "na.fail").
* R keeps the matched call of a fit; the Python fits do not.  ``fit_call(fn, ...)`` fits a model and records the call
  (``_rcall``), which ``update_rma()`` needs.  ``rma_glmm()`` fits carry their own ``_call`` and are used as they are.
* ``update_rma(x, formula_=..., evaluate=False)`` returns an :class:`RmaCall` (function plus named arguments).
* Formulas are strings in R's syntax ("~ x1 + x2", "yi ~ x1").  ``update_formula()`` reproduces
  ``update.formula()`` including the term simplification and R's deparsed text ("~x1 + x2 - 1").
* ``simulate_rma()`` draws standard normal deviates with R's ``rnorm()`` (Mersenne-Twister + Inversion) from the
  R-compatible stream of :mod:`metafor.r_rng`, so ``seed=s`` gives R's values for ``simulate(x, seed = s)``.
"""

import copy
import inspect
import re
import sys
from time import perf_counter

import numpy as np
from scipy.special import ndtri

from . import r_rng
from ._chksum import Rma
from ._rhelp import RDataFrame
from .rma_glmm import RmaGlmm
from .rma_mh_peto import RmaMh, RmaPeto
from .rma_mv import RmaMv
from .rma_uni import RmaLs, RmaUni

_NA_ACTIONS = ("na.omit", "na.exclude", "na.fail", "na.pass")


# ----------------------------------------------------------------------------------------------------------------
# class helpers (R: class(x) and .chkclass())
# ----------------------------------------------------------------------------------------------------------------

def _rclass(x):
    """R's class vector of a fitted model object."""
    from ._selmodel import RmaUniSelmodel
    robust = type(x).__name__.startswith("Robust")
    if isinstance(x, RmaUniSelmodel):
        cls = ["rma.uni.selmodel", "rma.uni", "rma"]
    elif isinstance(x, RmaLs):
        cls = ["rma.ls", "rma.uni", "rma"]
    elif isinstance(x, RmaUni):
        cls = ["rma.uni", "rma"]
    elif isinstance(x, RmaMv):
        cls = ["rma.mv", "rma"]
    elif isinstance(x, RmaPeto):
        cls = ["rma.peto", "rma"]
    elif isinstance(x, RmaMh):
        cls = ["rma.mh", "rma"]
    elif isinstance(x, RmaGlmm):
        cls = ["rma.glmm", "rma"]
    else:
        return []
    if robust:
        cls = ["robust.rma"] + cls
    return cls


def _chkclass(cls, obj, must=None, notav=()):
    if must is not None and must not in cls:
        raise TypeError("Argument '%s' must be an object of class \"%s\"." % (obj, must))
    if any(n in cls for n in notav):
        raise ValueError("Method not available for objects of class \"%s\"." % cls[0])


def _implicit_class(x):
    """R's class(x) (with the implicit classes S3 dispatch uses) of a Python value that is not a fitted model."""
    if x is None:
        return ["NULL"]
    if isinstance(x, (dict, RDataFrame)):
        return list(x.cls) if isinstance(x, RDataFrame) else ["list"]
    a = np.asarray(x) if isinstance(x, (bool, int, float, str, list, tuple, np.ndarray, np.generic)) else None
    if a is None or a.dtype.kind not in "biufUS":
        return ["list"] if isinstance(x, (list, tuple)) else [type(x).__name__]
    mode = {"b": ["logical"], "i": ["integer", "numeric"], "u": ["integer", "numeric"], "f": ["double", "numeric"],
            "U": ["character"], "S": ["character"]}[a.dtype.kind]
    return (["matrix", "array"] if a.ndim == 2 else ["array"] if a.ndim > 2 else []) + mode


def no_method(generic, x):
    """R's error of a generic that has no method for class(x) (UseMethod)."""
    cls = _implicit_class(x)
    txt = cls[0] if len(cls) == 1 else "c(%s)" % ", ".join("'%s'" % c for c in cls)
    raise TypeError("no applicable method for '%s' applied to an object of class \"%s\"" % (generic, txt))


def _is_atomic(x):
    return _implicit_class(x)[-1] in ("logical", "numeric", "character")


def _na_default(na_action):
    """``na_action`` of the call, else R's ``getOption("na.action")`` at the time of the call (set_na_action())."""
    from .rma_util import get_na_action
    return get_na_action() if na_action is None else na_action


def _chk_na(na_action):
    if na_action not in _NA_ACTIONS:
        raise ValueError("Unknown 'na.action' specified under options().")


# ----------------------------------------------------------------------------------------------------------------
# formula.rma
# ----------------------------------------------------------------------------------------------------------------

def formula_rma(x, type="mods", **ddd):
    """R: formula(x, type = c("mods", "yi", "scale")).  Returns the formula as R deparses it, or None (R: NULL)."""
    cls = _rclass(x)
    _chkclass(cls, "x", must="rma")
    types = ("mods", "yi", "scale")
    m = [t for t in types if t.startswith(type)] if isinstance(type, str) and type else []
    if len(m) != 1:
        raise ValueError("'arg' should be one of “mods”, “yi”, “scale”")
    type = m[0]
    if type == "scale" and "rma.ls" not in cls:
        raise ValueError("Can only use type='scale' for location-scale models.")
    f = getattr(x, {"mods": "formula_mods", "yi": "formula_yi", "scale": "formula_scale"}[type], None)
    return deparse_formula(f) if isinstance(f, str) else f       # R returns a formula, which has no spacing of its own: the text is R's deparse


# ----------------------------------------------------------------------------------------------------------------
# model.matrix.rma
# ----------------------------------------------------------------------------------------------------------------

def _colnames(x, scale=False):
    if scale:
        return getattr(x, "Z_names", None) or getattr(x, "alpha_names", None)
    for a in ("X_names", "xnames", "beta_names"):
        v = getattr(x, a, None)
        if v is not None:
            return list(v)
    return None


def _asdf(M, names):
    M = np.asarray(M, dtype=float)
    if M.ndim == 1:
        M = M[:, None]
    if names is None or len(names) != M.shape[1]:
        names = ["V%d" % (j + 1) for j in range(M.shape[1])]   # R: as.data.frame() of a matrix without colnames
    return RDataFrame({n: M[:, j].copy() for j, n in enumerate(names)})


def model_matrix_rma(x, asdf=False, na_action=None, **ddd):
    """R: model.matrix(x, asdf = FALSE).

    Returns the model matrix (2-d array; a :class:`RDataFrame` when ``asdf=True``); for location-scale models a dict
    ``{"location": ..., "scale": ...}``.  ``na_action`` plays the role of R's ``options(na.action)`` (by default the
    value of ``get_na_action()`` when this is called, as R reads the option at that time):
    "na.omit" gives ``X``, "na.exclude"/"na.pass" give ``X.f`` (rows with missing values kept).

    R quirk kept: with "na.fail" and no missing values R never assigns its result variable and fails with
    "object 'out' not found" (unless a global variable ``out`` happens to exist)."""
    cls = _rclass(x)
    _chkclass(cls, "object", must="rma")
    na_action = _na_default(na_action)
    _chk_na(na_action)
    not_na = np.asarray(getattr(x, "not_na", np.ones(0, bool)), dtype=bool)
    if na_action == "na.fail":
        if np.any(~not_na):
            raise ValueError("Missing values in results.")
        raise NameError("object 'out' not found")
    out = x.X if na_action == "na.omit" else x.X_f
    out = np.asarray(out, dtype=float)
    if asdf:   # R: X of rma.mh / rma.peto fits has no column names (the data frame column is then V1)
        out = _asdf(out, None if ("rma.mh" in cls or "rma.peto" in cls) else _colnames(x))
    if "rma.ls" in cls:
        if na_action == "na.omit":
            Z = x.Z
        else:
            from .uni_methods import _Z_f
            Z = _Z_f(x)
        Z = np.asarray(Z, dtype=float)
        if asdf:
            Z = _asdf(Z, _colnames(x, scale=True))
        out = {"location": out, "scale": Z}
    return out


# ----------------------------------------------------------------------------------------------------------------
# update.formula (R: stats:::update.formula -> C_updateform, then formula(terms.formula(tmp, simplify = TRUE)))
# ----------------------------------------------------------------------------------------------------------------

_TOKEN = re.compile(r"\s*(?:(?P<num>\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+)|(?P<name>[A-Za-z.][A-Za-z0-9._]*|`[^`]*`)"
                    r"|(?P<op>%[^%]*%|==|!=|<=|>=|&&|\|\||[-+*/^:~(),=<>!&|\[\]$@]))")


def _tokens(s):
    out, pos, s = [], 0, s.strip()
    while pos < len(s):
        m = _TOKEN.match(s, pos)
        if not m or m.end() == pos:
            raise ValueError("Cannot parse formula %r." % s)
        kind = m.lastgroup
        out.append((kind, m.group(kind)))
        pos = m.end()
    return out


def _deparse_tokens(toks):
    """R's deparse() spacing for an expression: spaces around binary + - * = and comparison operators and after
    commas; none around / ^ : and none after unary minus."""
    out = []
    prev = None
    for kind, t in toks:
        unary = t in "+-" and kind == "op" and (prev is None or (prev[0] == "op" and prev[1] not in (")", "]")))
        if kind == "op" and t in ("+", "-", "*", "=", "==", "!=", "<", ">", "<=", ">=", "&", "&&", "|", "||", "~") \
                and not unary:
            out.append(" %s " % t)
        elif kind == "op" and t.startswith("%"):
            out.append(" %s " % t)
        elif kind == "op" and t == ",":
            out.append(", ")
        else:
            out.append(t)
        prev = (kind, t)
    return "".join(out).strip()


def _split_tilde(s):
    toks = _tokens(s)
    depth = 0
    for i, (k, t) in enumerate(toks):
        if t in ("(", "["):
            depth += 1
        elif t in (")", "]"):
            depth -= 1
        elif t == "~" and depth == 0:
            return (toks[:i] or None), toks[i + 1:]
    raise ValueError("A formula must contain '~'.")


def _subst_dot(toks, repl, paren=True):
    """C_updateform: '.' in the new formula -> the old side (the old right-hand side in parentheses)."""
    out = []
    for k, t in toks:
        if k == "name" and t == ".":
            out += ([("op", "(")] + list(repl) + [("op", ")")]) if paren else list(repl)
        else:
            out.append((k, t))
    return out


class _TermParser:
    """Recursive-descent parser of a formula right-hand side into R's term structure (TermCode in R's model.c):
    terms are sets of variables, '+' appends, '-' deletes, ':' / '%in%' take pairwise unions, '*' is a + b + a:b,
    '/' is a + (all of a):b, '^n' is n-fold '*'.  Intercept terms 0 / 1 / -1 set the intercept flag."""

    def __init__(self, toks, variables):
        self.toks, self.i, self.vars = toks, 0, variables
        self.intercept = True

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else (None, None)

    def take(self):
        t = self.toks[self.i]
        self.i += 1
        return t

    def parse(self):
        terms = self.sum_()
        if self.i != len(self.toks):
            raise ValueError("Cannot parse formula.")
        return terms

    @staticmethod
    def _add(a, b):
        out = list(a)
        for t in b:
            if t not in out:
                out.append(t)
        return out

    def sum_(self):
        terms = []
        sign = "+"
        if self.peek()[1] in ("+", "-"):
            sign = self.take()[1]
        while True:
            inter = self._intercept_term()
            if inter is not None:
                self.intercept = (inter == 1) if sign == "+" else (inter == 0)
            else:
                t = self.prod_()
                terms = self._add(terms, t) if sign == "+" else [u for u in terms if u not in t]
            if self.peek()[1] in ("+", "-"):
                sign = self.take()[1]
            else:
                return terms

    def _intercept_term(self):
        k, t = self.peek()
        if k == "num" and t in ("0", "1"):
            nxt = self.toks[self.i + 1][1] if self.i + 1 < len(self.toks) else None
            if nxt in (None, "+", "-", ")"):
                self.take()
                return int(t)
        return None

    def prod_(self):
        left = self.inter_()
        while self.peek()[1] in ("*", "/"):
            op = self.take()[1]
            right = self.inter_()
            if op == "*":
                left = self._add(self._add(left, right), self._cross(left, right))
            else:
                allv = [frozenset().union(*left)] if left else []
                left = self._add(left, self._cross(allv, right))
        return left

    def _cross(self, a, b):
        out = []
        for s in a:
            for t in b:
                u = s | t
                if u not in out:
                    out.append(u)
        return out

    def inter_(self):
        left = self.power_()
        while self.peek()[1] == ":" or (self.peek()[1] == "%in%"):
            self.take()
            left = self._cross(left, self.power_())
        return left

    def power_(self):
        base = self.primary_()
        if self.peek()[1] == "^":
            self.take()
            k, n = self.take()
            if k != "num":
                raise ValueError("Invalid power in formula.")
            out = base
            for _ in range(int(float(n)) - 1):
                out = self._add(self._add(out, base), self._cross(out, base))
            return out
        return base

    def primary_(self):
        k, t = self.peek()
        if t == "(":
            self.take()
            save = self.intercept
            terms = self.sum_()
            inner_int = self.intercept
            self.intercept = save if inner_int else False
            if self.take()[1] != ")":
                raise ValueError("Unbalanced parentheses in formula.")
            return terms
        if k in ("name", "num"):
            start = self.i
            self.take()
            if self.peek()[1] in ("(", "["):                       # a call such as I(x^2) or poly(x, 2)
                close = {"(": ")", "[": "]"}[self.peek()[1]]
                depth = 0
                while True:
                    _, u = self.take()
                    if u in ("(", "["):
                        depth += 1
                    elif u in (")", "]"):
                        depth -= 1
                        if depth == 0 and u == close:
                            break
            label = _deparse_tokens(self.toks[start:self.i])
            if label not in self.vars:
                self.vars.append(label)
            return [frozenset([label])]
        raise ValueError("Invalid formula term %r." % (t,))


def _terms(rhs_toks, variables):
    p = _TermParser(rhs_toks, variables)
    terms = p.parse()
    terms = sorted(terms, key=len)                 # R: terms ordered by degree (keep.order = FALSE), stable
    return terms, p.intercept


def update_formula(old, new):
    """R: update.formula(old, new) -> the simplified formula as R deparses it (e.g. "~x1 + x2 - 1")."""
    old_lhs, old_rhs = _split_tilde(old)
    new_lhs, new_rhs = _split_tilde(new)
    rhs = _subst_dot(new_rhs, old_rhs)
    if new_lhs is None:
        lhs = old_lhs
    else:
        lhs = _subst_dot(new_lhs, old_lhs, paren=False) if old_lhs is not None else new_lhs
    variables = []
    lhs_txt = None
    if lhs is not None:
        lhs_txt = _deparse_tokens(lhs)
        variables.append(lhs_txt)
    terms, intercept = _terms(rhs, variables)
    order = {v: i for i, v in enumerate(variables)}
    labels = [":".join(sorted(t, key=order.get)) for t in terms]
    rhs_txt = " + ".join(labels) if labels else "1"
    if not intercept:
        rhs_txt += " - 1"
    return ("%s ~ %s" % (lhs_txt, rhs_txt)) if lhs_txt is not None else "~" + rhs_txt


def deparse_formula(f):
    """R's deparse() of a formula given as text (spacing only, no simplification): "~ x1*g" -> "~x1 * g"."""
    lhs, rhs = _split_tilde(f)
    return ("%s ~ %s" % (_deparse_tokens(lhs), _deparse_tokens(rhs))) if lhs else "~" + _deparse_tokens(rhs)


def _is_formula(v):
    return isinstance(v, str) and "~" in v


# ----------------------------------------------------------------------------------------------------------------
# update.rma
# ----------------------------------------------------------------------------------------------------------------

class RmaCall:
    """An unevaluated call (R: the value of update(..., evaluate = FALSE)): ``fn`` with named ``args``."""

    def __init__(self, fn, args, symbols=None):
        self.fn, self.args = fn, dict(args)
        self.symbols = dict(symbols or {})            # argument name -> symbol the caller used (R: data = dat)

    @property
    def name(self):
        return getattr(self.fn, "__name__", str(self.fn))

    def __call__(self):
        matched = _call_order(self.fn, _match_formals(self.fn, (), self.args))
        return _fit_with_metadata(RmaCall(self.fn, matched, self.symbols), matched)

    def __getitem__(self, key):
        return self.args[key]

    def __repr__(self):
        """The call as R prints it: ``rma(yi = yi, vi = vi, mods = ~x1, data = dat, method = "DL")``.  A string argument
        of a data-variable formal (yi, vi, slab, ...) is a column name, which R writes as a symbol; other strings are
        R strings, a formula text is deparsed as a formula."""
        def show(k, v):
            sym = self.symbols.get(k)
            return "%s = %s" % (k, sym if sym is not None and self.args.get(k) is v else _rdeparse_arg(k, v))
        return "%s(%s)" % (_R_CALL_NAMES.get(self.name, self.name), ", ".join(show(k, v) for k, v in self.args.items()))

    def short(self):
        """The call on one line for running text (reporter()): as ``repr()``, but an argument that R's deparse rules do
        not cover (an array, a list of numbers, a data object without a caller's name, a function) is written as the
        name of the argument, ``rma(yi = yi, vi = vi)``, not as its full contents."""
        def show(k, v):
            sym = self.symbols.get(k)
            return "%s = %s" % (k, sym if sym is not None and self.args.get(k) is v else _rdeparse_arg(k, v, short=True))
        return "%s(%s)" % (_R_CALL_NAMES.get(self.name, self.name), ", ".join(show(k, v) for k, v in self.args.items()))


_R_CALL_NAMES = {"rma_uni": "rma", "rma_mv": "rma.mv", "rma_glmm": "rma.glmm", "rma_mh": "rma.mh", "rma_peto": "rma.peto",
                 "selmodel": "selmodel.rma.uni"}
# formal arguments whose value R takes from the data (a symbol in the call)
_R_VARIABLE_ARGS = frozenset(("yi", "vi", "sei", "weights", "ai", "bi", "ci", "di", "n1i", "n2i", "x1i", "x2i", "t1i", "t2i",
                              "m1i", "m2i", "sd1i", "sd2i", "xi", "mi", "ri", "ti", "fi", "pi", "sdi", "r2i", "mini", "maxi",
                              "ni", "slab", "subset", "V", "W"))


def _rdeparse_arg(k, v, short=False):
    """R's deparse() of one argument value of a stored call (strings, numbers, logicals, NULL, lists); anything else keeps repr(),
    or with ``short`` is written as the name ``k``."""
    if v is None:
        return "NULL"
    if isinstance(v, (bool, np.bool_)):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        z = float(v)
        return "NA" if z != z else ("Inf" if z == float("inf") else "-Inf") if z in (float("inf"), float("-inf")) else "%.15g" % z
    if isinstance(v, str):
        if _is_formula(v):
            return deparse_formula(v)
        if k in _R_VARIABLE_ARGS:
            return v
        return '"%s"' % v.replace("\\", "\\\\").replace('"', '\\"')
    if isinstance(v, dict):
        return "list(%s)" % ", ".join("%s = %s" % (a, _rdeparse_arg(a, b, short)) for a, b in v.items())
    return str(k) if short else repr(v)


# Formal arguments of the R model-fitting functions, in R's order (without '...').  The order decides which
# problem R reports when several names of a call are ambiguous, and the order of the arguments in the stored call.
_R_FORMALS = {
    "rma_uni": ("yi", "vi", "sei", "weights", "ai", "bi", "ci", "di", "n1i", "n2i", "x1i", "x2i", "t1i", "t2i", "m1i",
                "m2i", "sd1i", "sd2i", "xi", "mi", "ri", "ti", "fi", "pi", "sdi", "r2i", "mini", "maxi", "ni", "mods",
                "scale", "measure", "data", "slab", "subset", "add", "to", "drop00", "intercept", "method",
                "weighted", "test", "level", "btt", "att", "tau2", "verbose", "digits", "control"),
    "rma_mh": ("ai", "bi", "ci", "di", "n1i", "n2i", "x1i", "x2i", "t1i", "t2i", "measure", "data", "slab", "subset",
               "add", "to", "drop00", "correct", "level", "verbose", "digits"),
    "rma_peto": ("ai", "bi", "ci", "di", "n1i", "n2i", "data", "slab", "subset", "add", "to", "drop00", "level",
                 "verbose", "digits"),
    "rma_glmm": ("ai", "bi", "ci", "di", "n1i", "n2i", "x1i", "x2i", "t1i", "t2i", "xi", "mi", "ti", "ni", "mods",
                 "measure", "data", "slab", "subset", "add", "to", "drop00", "intercept", "model", "method", "coding",
                 "cor", "test", "level", "btt", "nAGQ", "verbose", "digits", "control"),
    "rma_mv": ("yi", "V", "W", "mods", "data", "slab", "subset", "random", "struct", "intercept", "method", "test",
               "dfs", "level", "btt", "R", "Rscale", "sigma2", "tau2", "rho", "gamma2", "phi", "cvvc", "sparse",
               "verbose", "digits", "control"),
}


def _match_formals(fn, args, kwargs):
    """R's matching of argument names for the model-fitting functions: a name that is not the exact name of a
    formal argument is matched to the one formal argument that starts with it (``ad=0.5`` is ``add=0.5``,
    ``meth="DL"`` is ``method="DL"``).  As in R, only formal arguments that were not given by their exact name are
    candidates, and a name that fits none is left alone (it is then handled like any other extra argument).

    The two errors are R's, found in R's order: R goes through the formal arguments that have no exact match and,
    for each, through the names of the call.  A name that was already taken by an earlier formal argument gives
    "argument 3 matches multiple formal arguments" (the number counts all arguments of the call); a second name
    for the same formal argument gives 'formal argument "level" matched by multiple actual arguments'.
    Returns the keyword arguments under their full names."""
    formals = _R_FORMALS.get(getattr(fn, "__name__", None))
    if formals is None or all(not isinstance(k, str) for k in kwargs):
        return kwargs
    if all(k in formals or not any(f.startswith(k) for f in formals) for k in kwargs):
        return kwargs
    names = list(kwargs)
    full = {}                                                     # supplied name -> formal argument it stands for
    for f in formals:
        if f in kwargs:
            continue
        taken = False
        for pos, k in enumerate(names):
            if k in formals or not k or not f.startswith(k):
                continue
            if k in full:
                raise TypeError("argument %d matches multiple formal arguments" % (len(args) + pos + 1))
            if taken:
                raise TypeError("formal argument \"%s\" matched by multiple actual arguments" % f)
            full[k] = f
            taken = True
    return {full.get(k, k): v for k, v in kwargs.items()}


def _call_order(fn, named):
    """The arguments in the order of R's match.call(): formal arguments in R's order, then the other ones."""
    formals = _R_FORMALS.get(getattr(fn, "__name__", None))
    if formals is None:
        return dict(named)
    out = {f: named[f] for f in formals if f in named}
    out.update((k, v) for k, v in named.items() if k not in out)
    return out


def _data_symbol(obj, default="data"):
    """The name the caller gave to the data object (R keeps ``data = dat`` in the stored call, not the data itself);
    the first variable of the calling frames outside the package that holds this very object, else ``default``."""
    f = sys._getframe(1)
    while f is not None:
        if not f.f_globals.get("__name__", "").startswith("metafor"):
            for scope in (f.f_locals, f.f_globals):
                for k, v in scope.items():
                    if v is obj and not k.startswith("_"):
                        return k
        f = f.f_back
    return default


def _symbols_for(args):
    d = args.get("data")
    out = {} if d is None or isinstance(d, str) else {"data": _data_symbol(d)}
    if isinstance(args.get("x"), Rma):                            # selmodel(x = res, ...): the fit is a symbol in R's call
        out["x"] = _data_symbol(args["x"], "x")
    return out


def fit_call(fn, *args, **kwargs):
    """Fit ``fn(*args, **kwargs)`` and record the matched call on the result (R keeps ``res$call``).  Argument names
    of the model-fitting functions may be abbreviated as in R (see :func:`_match_formals`)."""
    kwargs = _match_formals(fn, args, kwargs)
    try:
        bound = inspect.signature(fn).bind(*args, **kwargs)
        named = {}
        for k, v in bound.arguments.items():
            if inspect.signature(fn).parameters[k].kind == inspect.Parameter.VAR_KEYWORD:
                named.update(v)
            else:
                named[k] = v
    except (TypeError, ValueError):
        if args:
            raise
        named = dict(kwargs)
    return _fit_with_metadata(RmaCall(fn, _call_order(fn, named), _symbols_for(named)), named)


def _fit_with_metadata(call, arguments):
    start = perf_counter()
    fn = call.fn
    res = fn(**arguments)
    elapsed = perf_counter() - start
    # Save the importable fitter for a package wrapper, even when fit_call() wraps it again.
    # Compare identity so a third-party decorator using functools.wraps keeps its own callable.
    if getattr(fn, "_metafor_call_wrapper", None) is fn:
        call = RmaCall(fn.__wrapped__, call.args, call.symbols)
    try:
        res._rcall = call
        res.time = elapsed
    except AttributeError:
        pass
    return res


def _getcall(x):
    c = getattr(x, "_rcall", None)
    if c is not None:
        return RmaCall(c.fn, c.args, c.symbols)
    if isinstance(x, RmaGlmm) and getattr(x, "_call", None) is not None:
        from .rma_glmm import rma_glmm
        args = dict(x._call)
        args.update(args.pop("kwargs", None) or {})
        return RmaCall(rma_glmm, args)
    return None


def update_rma(x, formula_=None, evaluate=True, **extras):
    """R: update(object, formula., ..., evaluate = TRUE).

    ``formula_`` updates the 'yi' formula (if the model was fitted with one) or the 'mods' formula of rma.uni /
    rma.mv / rma.ls fits (and 'mods' of rma.glmm fits); for rma.mh / rma.peto it is ignored, as in R.  Further
    keyword arguments replace or add arguments of the call.  The object must have been fitted via
    :func:`fit_call` (or be an rma.glmm fit)."""
    cls = _rclass(x)
    _chkclass(cls, "object", must="rma", notav=("robust.rma",))
    call = _getcall(x)
    if call is None and getattr(x, "_refit_call", None) is not None:      # trimfill() results
        c = x._refit_call
        call = RmaCall(c.fn, copy.deepcopy(c.args), c.symbols)
    if call is None:
        raise ValueError("Need an object with call component.")
    call.args = _call_order(call.fn, call.args)                   # R: the stored call is in match.call() order
    if formula_ is not None:
        if "rma.uni" in cls or "rma.mv" in cls:
            yi = call.args.get("yi")
            if _is_formula(yi):
                call.args["yi"] = update_formula(yi, formula_)
            else:
                mods = call.args.get("mods")
                if mods is None:
                    call.args["mods"] = update_formula("~1", formula_)
                elif not _is_formula(mods):
                    raise ValueError("The 'mods' argument in 'object' must be a formula for updating to work.")
                else:
                    call.args["mods"] = update_formula(mods, formula_)
        if "rma.glmm" in cls:
            mods = call.args.get("mods")
            if not _is_formula(mods):
                raise ValueError("'old' must be a formula")      # R: update.formula(NULL, ...) via formula(NULL)
            call.args["mods"] = update_formula(mods, formula_)
    for k, v in extras.items():                                   # existing arguments replaced, new ones appended
        call.args[k] = v
        call.symbols.pop(k, None)
    if "data" in extras:
        call.symbols.update(_symbols_for({"data": extras["data"]}))
    if evaluate:
        # R evaluates the new call, so its names are matched like those of any call: update(res, lev=90) sets
        # 'level' unless the stored call has 'level' already (then 'lev' is an extra argument)
        return call()
    return call


# ----------------------------------------------------------------------------------------------------------------
# simulate.rma
# ----------------------------------------------------------------------------------------------------------------

_BIG = 134217728.0


def rnorm(n):
    """R: rnorm(n) with normal.kind = "Inversion" on the Mersenne-Twister stream of :mod:`metafor.r_rng`."""
    out = np.empty(int(n))
    for i in range(int(n)):
        u = r_rng.unif_rand()
        u = int(_BIG * u) + r_rng.unif_rand()
        out[i] = ndtri(u / _BIG)
    return out


def _mvrnorm(n, mu, Sigma):
    """R: metafor:::.mvrnorm()."""
    p = Sigma.shape[0]
    evals, evec = np.linalg.eigh(Sigma)
    evals, evec = evals[::-1], evec[:, ::-1]                       # R: eigen() orders the values decreasingly
    Z = rnorm(p * n).reshape(n, p)                                 # matrix(rnorm(p*n), nrow = n, byrow = TRUE)
    Y = Z @ (evec @ (evec.T * np.sqrt(np.maximum(evals, 0))[:, None])).T
    return Y + mu[None, :]


def _applyolim(x, olim):
    x = x.copy()
    x[x < olim[0]] = olim[0]
    x[x > olim[1]] = olim[1]
    return x


def _r_round(v):
    return float(np.round(v))                                       # IEC 60559 (half to even), as R's round()


def simulate_rma(x, nsim=1, seed=None, olim=None, na_action=None, **ddd):
    """R: simulate(object, nsim = 1, seed = NULL, olim, ...) for rma.uni / rma.ls / rma.mv fits.

    Returns an :class:`RDataFrame` with columns ``sim_1``, ... and row names from the study labels; the attribute
    ``attrs["seed"]`` holds ``seed`` (or, without a seed, the generator state used).  ``withvb=True`` (via ``...``)
    adds the uncertainty in the fixed effects.  With ``seed`` the generator state is restored afterwards, as in R."""
    cls = _rclass(x)
    _chkclass(cls, "object", must="rma", notav=("rma.gen", "rma.glmm", "rma.mh", "rma.peto", "rma.uni.selmodel"))
    if getattr(x, "X", None) is None:
        raise ValueError("Information needed to simulate values is not available in the model object.")
    na_action = _na_default(na_action)
    _chk_na(na_action)
    if r_rng._S.mt is None:                                       # R: runif(1) if .Random.seed does not exist yet
        r_rng.runif(1)
    if seed is None:
        rngstate = {"mt": list(r_rng._S.mt), "mti": r_rng._S.mti}
        saved = None
    else:
        saved = (list(r_rng._S.mt), r_rng._S.mti)
        r_rng.set_seed(seed)
        rngstate = seed
    try:
        nsim = _r_round(nsim)
        if nsim <= 0:
            raise ValueError("Argument 'nsim' must be >= 1.")
        nsim = int(nsim)
        X = np.asarray(x.X, dtype=float)
        pred = X @ np.ravel(np.asarray(x.beta, dtype=float))
        if ddd.get("withvb") is True:
            V = X @ np.asarray(x.vb, dtype=float) @ X.T
            vcovpred = (V + V.T) / 2
        else:
            vcovpred = np.zeros((X.shape[0], X.shape[0]))
        val = _mvrnorm(nsim, pred, vcovpred + np.asarray(x.M, dtype=float)).T
        if olim is not None:
            olim = np.atleast_1d(np.asarray(olim, dtype=float))
            if len(olim) != 2:
                raise ValueError("Argument 'olim' must be of length 2.")
            val = _applyolim(val, np.sort(olim))
    finally:
        if saved is not None:
            r_rng._S.mt, r_rng._S.mti = saved
    not_na = np.asarray(x.not_na, dtype=bool)
    res = np.full((int(x.k_f), nsim), np.nan)
    res[not_na, :] = val
    rows = [str(s) for s in np.asarray(x.slab).tolist()]
    if na_action == "na.omit":
        res = res[not_na, :]
        rows = [r for r, ok in zip(rows, not_na) if ok]
    cols = {"sim_%d" % (j + 1): res[:, j].copy() for j in range(nsim)}
    return RDataFrame(cols, row_names=rows, attrs={"seed": rngstate})
