# SPDX-License-Identifier: GPL-2.0-or-later
"""Shared helpers for the oracle tests (oracle JSON made by planning/w2/make-w2-*.R with real R metafor 5.3-4)."""
import json
import os
import warnings

import numpy as np

ORACLE_DIR = os.environ.get("ORACLE_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "oracle_uni"))
SPECIAL = {"Inf": np.inf, "-Inf": -np.inf, "NA": np.nan, "NaN": np.nan}
RTOL, ATOL = 1e-8, 1e-10
PFIELDS = ("pval", "QEp", "QMp", "pval.alpha", "QSp", "Qp", "LRTp", "COp", "MHp", "BDp", "TAp")


def _walk(x):
    if isinstance(x, dict):
        return {k: _walk(v) for k, v in x.items()}
    if isinstance(x, list):
        out = [_walk(v) for v in x]
        # a list whose strings are only NA/Inf markers among numbers is numeric
        if any(isinstance(v, float) or isinstance(v, int) for v in out):
            out = [SPECIAL.get(v, v) if isinstance(v, str) and v in SPECIAL else v for v in out]
        return out
    if isinstance(x, str) and x in SPECIAL:
        return SPECIAL[x]
    return x


def load(name):
    with open(os.path.join(ORACLE_DIR, "oracle-w2-%s.json" % name)) as fh:
        return _walk(json.load(fh))


def column(d, name):
    col = d[name]
    if len(col) and all(isinstance(z, bool) for z in col if z is not None) and any(z is not None for z in col):
        return np.array(col, dtype=bool)
    if len(col) and all(isinstance(z, (int, float)) or z is None for z in col):
        return np.array([np.nan if z is None else z for z in col], dtype=float)
    return [None if (z is None or (isinstance(z, float) and np.isnan(z))) else z for z in col]


def _resolve(v, d):
    if isinstance(v, str) and v.startswith("@"):
        return column(d, v[1:])
    if isinstance(v, dict):
        return {k: _resolve(z, d) for k, z in v.items()}
    return v


def build_args(sp, data):
    """oracle spec -> (data dict, kwargs).  '@col' = data column, '~...' = formula string, NA -> nan."""
    d = {k: list(v) for k, v in data[sp["data"]].items()}
    for z in sp.get("na") or []:
        idx = z["idx"] if isinstance(z["idx"], list) else [z["idx"]]
        for i in idx:
            d[z["col"]][i - 1] = None
    for z in sp.get("set") or []:
        idx = z["idx"] if isinstance(z["idx"], list) else [z["idx"]]
        for i in idx:
            d[z["col"]][i - 1] = z["val"]
    kw = {}
    for k, v in sp["args"].items():
        v = _resolve(v, d)
        if isinstance(v, list) and k not in ("slab",):
            if not v or not isinstance(v[0], str):
                v = np.array([np.nan if z is None else z for z in v], dtype=float) if not all(isinstance(z, bool) for z in v) else np.array(v, dtype=bool)
        elif v is None:
            v = np.nan
        kw[k.replace(".", "_")] = v
    if isinstance(kw.get("subset"), np.ndarray) and kw["subset"].dtype.kind == "f" and d:
        # harness representation: R's numeric subset (1-based, negative = drop) -> logical mask (port takes masks)
        from metafor._rhelp import chksubset
        kw["subset"] = chksubset(kw["subset"], len(next(iter(d.values()))), "subset")
    return {k: column(d, k) for k in d}, kw


def pget(obj, name):
    nm = name.replace(".", "_")
    if hasattr(obj, nm):
        return getattr(obj, nm)
    if isinstance(obj, dict) and (name in obj or nm in obj):
        return obj[name] if name in obj else obj[nm]
    try:
        return obj[name]
    except Exception:  # noqa
        raise AttributeError(name)


# Documented optimizer gaps: case id -> (rtol, atol).  R fits rma.ls with nlminb (PORT), which stops at its own
# convergence tolerance; the port reaches the exact optimum (gtol 1e-13).  Measured gaps are in PROVENANCE-uni-methods.md and related notes.
OPT_GAP = {}


def tol(over, cid, name):
    if cid in OPT_GAP and (cid, name) not in over:
        return OPT_GAP[cid][0], (0.0 if name in PFIELDS else OPT_GAP[cid][1])
    return over.get((cid, name), over.get(("*", name), (RTOL, 0.0 if name in PFIELDS else ATOL)))


def cmp_num(cid, name, got, exp, probs, over=None):
    over = over or {}
    if exp is None:
        return
    try:
        g = np.asarray(got, dtype=float).ravel(order="F")
    except Exception:  # noqa
        probs.append("%s: cannot convert got=%r" % (name, got)); return
    e = np.array([np.nan if z is None else z for z in (exp if isinstance(exp, (list, np.ndarray)) else [exp])], dtype=float)
    if g.shape != e.shape:
        probs.append("%s: shape %s vs %s" % (name, g.shape, e.shape)); return
    if not (np.isnan(g) == np.isnan(e)).all():
        probs.append("%s: NaN pattern %s vs %s" % (name, g[:6], e[:6])); return
    if not (np.isinf(g) == np.isinf(e)).all():
        probs.append("%s: Inf pattern differs" % name); return
    ok = np.isfinite(e)
    if ok.any():
        rt, at = tol(over, cid, name)
        if not np.allclose(g[ok], e[ok], rtol=rt, atol=at):
            rel = np.max(np.abs(g[ok] - e[ok]) / np.maximum(np.abs(e[ok]), 1e-300))
            probs.append("%s: maxrel %.3g got %s want %s" % (name, rel, g[ok][:4], e[ok][:4]))


def cmp_tree(cid, path, exp, got, probs, over=None, skip=()):
    """Compare an oracle tree (output of tojson in make-w2-methods.R) with a port object."""
    if exp is None:
        return
    if isinstance(exp, dict):
        if ".error" in exp:
            probs.append("%s: R returned try-error" % path); return
        if exp.get(".matrix"):
            dim = exp["dim"]
            dat = exp["data"] if isinstance(exp["data"], list) else [exp["data"]]
            e = np.array([np.nan if z is None else z for z in dat], dtype=float).reshape(dim, order="F") \
                if dat and not isinstance(dat[0], str) else None
            if e is None:
                return
            rn, cn = exp.get("rownames"), exp.get("colnames")
            rn = [rn] if isinstance(rn, str) else rn
            cn = [cn] if isinstance(cn, str) else cn
            try:
                if isinstance(got, dict) and got and all(isinstance(v, dict) for v in got.values()):
                    # dict of dicts (columns -> rows), e.g. fit.stats: order by the R dimnames; the column names of
                    # a multi-model fitstats() are deparsed call text in R, so columns are then matched in order
                    cols = cn if all(c in got for c in cn) else list(got.keys())
                    g = np.array([[got[c][r.rstrip(":")] for c in cols] for r in rn], dtype=float)
                elif isinstance(got, dict) and rn and all(r.rstrip(":") in got for r in rn):
                    g = np.array([[got[r.rstrip(":")]] for r in rn], dtype=float)
                else:
                    g = np.asarray(got, dtype=float)
            except Exception:  # noqa
                probs.append("%s: cannot convert to matrix (%s)" % (path, type(got).__name__)); return
            if g.ndim <= 1:
                if g.size != e.size:
                    probs.append("%s: size %s vs %s" % (path, g.size, e.size)); return
                g = g.reshape(e.shape, order="F") if g.ndim == 1 else g
            elif g.shape != e.shape and g.T.shape == e.shape and min(e.shape) == 1:
                g = g.T
            if g.shape != e.shape:
                probs.append("%s: matrix shape %s vs %s" % (path, g.shape, e.shape)); return
            cmp_num(cid, path, g, e.ravel(order="F"), probs, over)
            return
        if ".v" in exp:
            cmp_num(cid, path, got, exp[".v"], probs, over)
            return
        ekeys = [k for k in exp if not k.startswith(".")]
        if ".rownames" in exp and isinstance(got, dict) and got and all(isinstance(v, dict) for v in got.values()) \
                and not all(k in got for k in ekeys):
            # data.frame from fitstats(a, b, ...): R's column names are deparsed call text, so match columns in order
            gcols = list(got.keys())
            if len(gcols) != len(ekeys):
                probs.append("%s: %d columns vs %d" % (path, len(gcols), len(ekeys))); return
            for gk, ek in zip(gcols, ekeys):
                ev = exp[ek]
                gv = [got[gk][r] for r in ("logLik", "deviance", "AIC", "BIC", "AICc")]
                cmp_num(cid, path + "[" + gk + "]", gv, ev, probs, over)
            return
        for k, v in exp.items():
            if k.startswith(".") or k in skip or k in ("digits", "class"):
                continue
            try:
                sub = pget(got, k)
            except AttributeError:
                probs.append("%s.%s: missing in port result" % (path, k)); continue
            cmp_tree(cid, path + "." + k, v, sub, probs, over, skip)
        return
    if isinstance(exp, list):
        if exp and all(isinstance(z, str) for z in exp):
            gg = [str(z) for z in np.atleast_1d(got)] if got is not None else None
            if gg != exp:
                probs.append("%s: strings %r vs %r" % (path, (gg or [])[:4], exp[:4]))
            return
        if exp and all(isinstance(z, bool) for z in exp):
            if [bool(z) for z in np.atleast_1d(got)] != exp:
                probs.append("%s: logical differs" % path)
            return
        cmp_num(cid, path, got, exp, probs, over)
        return
    if isinstance(exp, str):
        gg = [str(z) for z in np.atleast_1d(got)]
        if gg != [exp]:
            probs.append("%s: %r vs %r" % (path, got, exp))
        return
    if isinstance(exp, bool):
        if bool(got) != exp:
            probs.append("%s: %r vs %r" % (path, got, exp))
        return
    cmp_num(cid, path, got, exp, probs, over)
