# SPDX-License-Identifier: GPL-2.0-or-later
"""Helpers for the rma.glmm tests: decoder of the R oracle JSON, translation of oracle fit_args into rma_glmm() calls, and
field comparison.  Oracle: planning/w6/oracle-w6-glmm.json, made by make-w6-glmm.R with real R 4.6.0 / metafor 5.3.4."""
import json
import math
import re
import warnings

import numpy as np

ORACLE_DIR = __file__.rsplit("/", 1)[0] + "/oracle_glmm_util"   # utilities oracle and its data sets (CSV)


# ----------------------------------------------------------------------------------------------------------------
# decoding of the serialised R values
# ----------------------------------------------------------------------------------------------------------------

def dec(o):
    """Decode one serialised R value into numpy / python."""
    if o is None:
        return None
    t = o.get("type")
    if t == "NULL":
        return None
    if t in ("double", "integer", "logical", "character"):
        v = o["value"]
        if t == "character":
            a = np.array(["NA" if x is None else x for x in v], dtype=object)
        elif t == "logical":
            a = np.array([np.nan if x is None else x for x in v], dtype=object if any(x is None for x in v) else bool)
        else:
            a = np.array([np.nan if x is None else x for x in v], dtype=float)
        if "dim" in o:
            a = a.reshape(o["dim"], order="F")
        return a
    if t == "list":
        return [dec(e) for e in o.get("elements", [])]
    if t == "data.frame":
        return {k: dec(v) for k, v in o["columns"].items()}
    if t == "language":
        return o["value"]
    return o


def load_oracle(name="oracle-w6-glmm.json"):
    """Oracle JSON shipped in tests/port/data (plain or gzip, e.g. oracle-w6-glmm.json.gz, a gzip copy of the file
    made by make-w6-glmm.R).  Names not shipped there (the utilities oracle of test_mf_options) fall back to ORACLE_DIR."""
    import gzip
    import os
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    if os.path.exists(os.path.join(here, name)):
        with open(os.path.join(here, name)) as fh:
            return json.load(fh)
    if os.path.exists(os.path.join(here, name + ".gz")):
        with gzip.open(os.path.join(here, name + ".gz"), "rt") as fh:
            return json.load(fh)
    with open("%s/%s" % (ORACLE_DIR, name)) as fh:
        return json.load(fh)


def to_data(df):
    out = {}
    for k, v in df.items():
        if all((x is None or isinstance(x, (int, float))) and not isinstance(x, bool) for x in v):
            out[k] = np.array([np.nan if x is None else x for x in v], dtype=float)
        else:
            out[k] = np.array(v, dtype=object)
    return out


# ----------------------------------------------------------------------------------------------------------------
# a tiny evaluator for the deparsed R expressions used in the oracle (subset, slab, mods)
# ----------------------------------------------------------------------------------------------------------------

def _r_paste(*a):
    return [" ".join(str(x) if not (isinstance(x, float) and x == int(x)) else str(int(x)) for x in row)
            for row in zip(*a)]


def eval_expr(expr, data, k):
    """subset / slab / mods expressions: 'year > 1950', 'alloc != "random"', 'paste(author, year)', 'author[1:3]',
    'c(NA, author[-1])', 'cbind(ablat, year, ablat^2)', 'cbind(alloc)'."""
    e = expr.strip()
    if e.startswith("~"):
        return e                                   # a formula: handled by rma_glmm itself
    m = re.fullmatch(r"cbind\((.*)\)", e)
    if m:
        parts = [s.strip() for s in _split_commas(m.group(1))]
        cols = {}
        for j, s in enumerate(parts):
            nm = s if re.fullmatch(r"[A-Za-z_]\w*", s) else "V%d" % (j + 1)
            cols[nm] = _eval_vec(s, data)
        return cols
    return _eval_vec(e, data)


def _split_commas(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(":
            depth += 1
        if ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def _eval_vec(e, data):
    m = re.fullmatch(r"paste\((\w+), (\w+)\)", e)
    if m:
        return _r_paste(list(data[m.group(1)]), list(data[m.group(2)]))
    m = re.fullmatch(r"(\w+)\[1:(\d+)\]", e)
    if m:
        return list(data[m.group(1)])[: int(m.group(2))]
    m = re.fullmatch(r"c\(NA, (\w+)\[-1\]\)", e)
    if m:
        return [None] + list(data[m.group(1)])[1:]
    ns = {k: v for k, v in data.items()}
    ns["np"] = np
    py = e.replace("^", "**")
    return eval(py, {"__builtins__": {}}, ns)  # noqa: S307 (the expressions come from the oracle file)


# ----------------------------------------------------------------------------------------------------------------
# oracle fit_args -> keyword arguments of rma_glmm
# ----------------------------------------------------------------------------------------------------------------

_PLAIN_BASE = set()


def _unq(s):
    return s.strip('"')


def _r_value(expr, ns):
    """Evaluate one deparsed R argument (the oracle 'call' strings) with the data columns in `ns`."""
    e = expr.strip()
    e = re.sub(r"\bTRUE\b", "True", e)
    e = re.sub(r"\bFALSE\b", "False", e)
    e = re.sub(r"\bNULL\b", "None", e)
    e = re.sub(r"\bNA\b", "np.nan", e)
    e = e.replace("^", "**")
    e = re.sub(r"\bc\(", "_c(", e)
    e = re.sub(r"\blist\(", "_c(", e)
    return eval(e, {"__builtins__": {}}, ns)  # noqa: S307 (expressions come from the oracle file)


def _c(*a, **k):
    if k:
        return dict(k)
    if len(a) == 1:
        return a[0]
    return list(a)


def call_kwargs(call, data_cache):
    """Keyword arguments of `rma.glmm(<args>)` given as an oracle call string."""
    inner = call[call.index("(") + 1: call.rindex(")")]
    parts = [p.strip() for p in _split_commas(inner)]
    raw = {}
    for p in parts:
        m = re.match(r"^([A-Za-z_.][\w.]*)\s*=\s*(.*)$", p, re.S)
        raw[m.group(1)] = m.group(2)
    data = data_cache[raw["data"]] if "data" in raw else {}
    ns = dict(data)
    ns.update(np=np, _c=_c)
    kw = {}
    for k, v in raw.items():
        if k == "data":
            kw["data"] = data
        elif k in ("measure", "model", "method", "test", "package"):
            kw[k] = _r_value(v, ns)
        else:
            kw[k] = _r_value(v, ns)
    return kw


def build_kwargs(case, meta, data_cache):
    if case.get("fit_args") is None and "dataset" in case and case.get("call", "").startswith("rma.glmm(") \
            and case["id"] not in _PLAIN_BASE:
        try:
            return call_kwargs(case["call"], data_cache)
        except Exception:
            pass
    ds = case["dataset"]
    base = meta["base"][ds]
    data = data_cache[_unq(base["data"])]
    kw = {}
    for key, val in base.items():
        if key == "data":
            kw["data"] = data
        elif key == "measure":
            kw["measure"] = _unq(val)
        else:
            kw[key] = val
    k = len(next(iter(data.values())))
    fa = dict(case.get("fit_args") or {})
    for key, v in fa.items():
        if key == "measure":
            if v is None:
                kw.pop("measure", None)
            else:
                kw["measure"] = v
        elif key in ("mods", "slab", "subset") and isinstance(v, dict) and "__deparse" in v:
            r = eval_expr(v["__deparse"], data, k)
            if key == "subset":
                r = np.asarray(r, dtype=bool)
            kw[key] = r
        elif key == "subset":
            kw["subset"] = np.atleast_1d(np.array(v, dtype=int))   # R's 1-based numbers, as rma_glmm() takes them
        elif key == "control":
            kw["control"] = {} if isinstance(v, list) and not v else v
        elif key == "digits" and isinstance(v, dict):
            kw["digits"] = {n: x for n, x in zip(v["names"], v["value"])}
        elif key in ("tdist", "onlyo1", "addyi", "addvi", "vtype", "i2def", "skiphet", "outlist", "foo", "tau2"):
            kw[key] = v
        elif key == "to" and isinstance(v, list):
            kw["to"] = v
        elif key == "add" and isinstance(v, list):
            kw["add"] = v
        else:
            kw[key] = v
    cid = case["id"]
    for tag, na in (("options-na.pass", "na.pass"), ("options-na.fail", "na.fail"),
                    ("options-na.exclude", "na.exclude"), ("options-na.bogus", "na.bogus")):
        if tag in cid:
            kw["na_action"] = na
    if cid == "OR-ai-n1i-n2i-ci.UM.FS":
        kw.pop("bi", None)
        kw.pop("di", None)
    return kw


# ----------------------------------------------------------------------------------------------------------------
# comparison
# ----------------------------------------------------------------------------------------------------------------

def rel_gap(got, want, atol=1e-12):
    got = np.asarray(got, dtype=float)
    want = np.asarray(want, dtype=float)
    if got.shape != want.shape:
        if got.size == want.size:
            got = got.reshape(want.shape)
        else:
            return math.inf
    nan_g, nan_w = np.isnan(got), np.isnan(want)
    if (nan_g != nan_w).any():
        return math.inf
    m = ~nan_w
    if not m.any():
        return 0.0
    g, w = got[m], want[m]
    return float(np.max(np.abs(g - w) / np.maximum(np.abs(w), atol)))


# fields of an rma.glmm fit compared with the oracle: (R name, attribute of RmaGlmm, kind)
FIT_FIELDS = [
    ("beta", "beta", "num"), ("se", "se", "num"), ("zval", "zval", "num"), ("pval", "pval", "num"),
    ("ci.lb", "ci_lb", "num"), ("ci.ub", "ci_ub", "num"), ("vb", "vb", "num"), ("tau2", "tau2", "num"),
    ("se.tau2", "se_tau2", "num"), ("sigma2", "sigma2", "num"), ("rho", "rho", "num"),
    ("ci.lb.tau2", "ci_lb_tau2", "num"), ("ci.ub.tau2", "ci_ub_tau2", "num"),
    ("I2", "I2", "num"), ("H2", "H2", "num"), ("vt", "vt", "num"),
    ("QE.Wld", "QE_Wld", "num"), ("QEp.Wld", "QEp_Wld", "num"), ("QE.LRT", "QE_LRT", "num"),
    ("QEp.LRT", "QEp_LRT", "num"), ("QE.df", "QE_df", "num"), ("QM", "QM", "num"), ("QMdf", "QMdf", "num"),
    ("QMp", "QMp", "num"),
    ("k", "k", "exact"), ("k.f", "k_f", "exact"), ("k.yi", "k_yi", "exact"), ("k.eff", "k_eff", "exact"),
    ("k.all", "k_all", "exact"), ("p", "p", "exact"), ("p.eff", "p_eff", "exact"), ("parms", "parms", "exact"),
    ("int.only", "int_only", "exact"), ("int.incl", "int_incl", "exact"), ("intercept", "intercept", "exact"),
    ("yi", "yi", "data"), ("vi", "vi", "data"), ("X", "X", "data"), ("yi.f", "yi_f", "data"), ("vi.f", "vi_f", "data"),
    ("X.f", "X_f", "data"), ("ni", "ni", "data"), ("ni.f", "ni_f", "data"), ("ids", "ids", "exact"),
    ("not.na", "not_na", "exact"), ("not.na.yivi", "not_na_yivi", "exact"),
    ("measure", "measure", "exact"), ("method", "method", "exact"), ("model", "model", "exact"),
    ("weighted", "weighted", "exact"), ("test", "test", "exact"), ("dfs", "dfs", "num"), ("ddf", "ddf", "num"),
    ("btt", "btt", "exact"), ("m", "m", "exact"), ("level", "level", "num"), ("add", "add", "num"),
    ("to", "to", "exact"), ("drop00", "drop00", "exact"), ("se.warn", "se_warn", "exact"),
]
FS_ROWS = ["ll", "dev", "AIC", "BIC", "AICc"]
# Absolute floors of the relative gap (|got - want| / max(|want|, floor)).  Variance components that R reports on the
# boundary (7e-10, 1e-8 ...) cannot be compared on the relative scale; I2 is in percent.
FIELD_ATOL = {"tau2": 1e-6, "sigma2": 1e-6, "se.tau2": 1e-6, "ci.lb.tau2": 1e-6, "ci.ub.tau2": 1e-6, "I2": 1e-3,
              "vt": 1e-12}


def compare_fit(out, case):
    """Compare an RmaGlmm with the oracle fields.  Returns {R field name: gap}; gap is a relative gap for numeric
    fields (inf = shape/NA mismatch), 0.0 / 1.0 for exact fields (1.0 = mismatch)."""
    f = case["out"]["fields"]
    gaps = {}
    for rname, attr, kind in FIT_FIELDS:
        if rname not in f:
            continue
        want = dec(f[rname])
        try:
            got = getattr(out, attr)
        except AttributeError:
            gaps[rname] = math.inf
            continue
        if kind == "exact":
            gw = np.atleast_1d(want).ravel()
            gg = np.atleast_1d(np.asarray(got if got is not None else [np.nan])).ravel()
            if len(gw) != len(gg):
                gaps[rname] = 1.0
                continue
            try:
                same = all((str(a) == str(b)) or (_isnum(a) and _isnum(b) and float(a) == float(b)) or
                           (_isnum(a) and _isnum(b) and math.isnan(float(a)) and math.isnan(float(b)))
                           for a, b in zip(gg, gw))
            except Exception:
                same = False
            gaps[rname] = 0.0 if same else 1.0
        else:
            w = np.atleast_1d(np.asarray(want, dtype=float)) if want is not None else np.array([np.nan])
            g = np.atleast_1d(np.array([np.nan if v is None else v for v in np.ravel(got)], dtype=float)) \
                if got is not None else np.array([np.nan])
            if kind == "data":
                gaps[rname] = rel_gap(g.ravel(), w.ravel(), 1e-300)
            else:
                gaps[rname] = rel_gap(g, w, FIELD_ATOL.get(rname, 1e-12))
    fs = dec(f["fit.stats"])
    if fs is not None:
        ml = np.asarray(fs["ML"], dtype=float)
        gaps["fit.stats.ML"] = rel_gap(np.array([out.fit_stats["ML"][r] for r in FS_ROWS]), ml)
    nm = f["beta"].get("dimnames")
    if nm and nm[0]:
        gaps["beta.names"] = 0.0 if list(nm[0]) == list(out.beta_names) else 1.0
    return gaps


def _isnum(v):
    return isinstance(v, (int, float, np.integer, np.floating, bool, np.bool_)) and not isinstance(v, str)
