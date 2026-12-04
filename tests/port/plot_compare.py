# SPDX-License-Identifier: GPL-2.0-or-later
"""Comparison of a port trace with an R oracle trace (planning/w3/TRACE-SPEC.md rule), shared by the plots tests."""
import json
import math
import os
import tempfile

import sys

import numpy as np

try:   # the package __init__ is edited by other groups while this runs; fall back to importing submodules directly
    import metafor  # noqa: F401
except ImportError as _e:
    import types
    _pk = types.ModuleType("metafor")
    _pk.__path__ = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "metafor")]
    sys.modules["metafor"] = _pk
    print("NOTE: metafor/__init__ not importable (%s); importing submodules directly" % _e)

from metafor.plot_trace import NA, encode  # noqa: E402

OUT = os.path.join(os.environ.get("METAFOR_TEST_OUT") or tempfile.gettempdir(), "w3-out")   # traces written by the tests
KEYS = ("x", "y", "x0", "y0", "x1", "y1", "xleft", "ybottom", "xright", "ytop", "a", "b", "h", "v", "at", "side",
        "mat", "xlim", "ylim", "usr", "col", "border", "bg", "lty", "pch", "lwd", "adj", "pos", "font")
LABKEYS = ("labels", "text", "legend")
RTOL_DEFAULT = 1e-10
ATOL = 1e-12          # only for reference values that are exactly or numerically zero


def _tok_ref(v):
    if v is None:
        return ("NULL",)
    if isinstance(v, bool):
        return ("n", float(v))
    if isinstance(v, (int, float)):
        return ("n", float(v))
    if isinstance(v, str):
        if v in ("NA", "NaN"):
            return ("NA",)
        if v == "Inf":
            return ("n", math.inf)
        if v == "-Inf":
            return ("n", -math.inf)
        return ("s", v)
    raise TypeError(type(v))


def _tok_port(v):
    if v is None:
        return ("NULL",)
    if v is NA:
        return ("NA",)
    if isinstance(v, (bool, np.bool_)):
        return ("n", float(v))
    if isinstance(v, (int, float, np.integer, np.floating)):
        v = float(v)
        return ("NA",) if math.isnan(v) else ("n", v)
    if isinstance(v, str):
        return ("NA",) if v in ("NA", "NaN") else ("s", v)
    raise TypeError(type(v))


def toks_ref(v):
    if isinstance(v, list):
        out = []
        for x in v:
            out.extend(toks_ref(x))
        return out
    return [_tok_ref(v)]


def toks_port(v):
    if isinstance(v, np.ndarray):
        v = v.ravel(order="F").tolist() if v.ndim > 1 else v.tolist()
    if isinstance(v, (list, tuple)):
        out = []
        for x in v:
            out.extend(toks_port(x))
        return out
    return [_tok_port(v)]


class Gap:
    def __init__(self):
        self.max = 0.0
        self.n = 0


def cmp_vals(ref, port, rtol, gap, what, errs, atol=ATOL):
    """Compare token lists; appends messages to errs.  ``atol`` is the absolute part of the tolerance (default
    ATOL; a case whose reference values are themselves less accurate passes its own)."""
    a, b = toks_ref(ref), toks_port(port)
    if len(a) != len(b):
        errs.append("%s: length %d (R) vs %d (port)" % (what, len(a), len(b)))
        return
    bad = 0
    for i, (r, p) in enumerate(zip(a, b)):
        if r[0] != p[0]:
            bad += 1
            if bad <= 2:
                errs.append("%s[%d]: R %s vs port %s" % (what, i, r, p))
            continue
        if r[0] == "s":
            if r[1] != p[1]:
                bad += 1
                if bad <= 2:
                    errs.append("%s[%d]: R %r vs port %r" % (what, i, r[1], p[1]))
        elif r[0] == "n":
            x, y = p[1], r[1]
            if math.isinf(x) or math.isinf(y):
                if x != y:
                    bad += 1
                    errs.append("%s[%d]: R %s vs port %s" % (what, i, y, x))
                continue
            d = abs(x - y)
            g = d / abs(y) if abs(y) > 1e-8 else d
            gap.max = max(gap.max, g)
            gap.n += 1
            if d > atol + rtol * abs(y):
                bad += 1
                if bad <= 2:
                    errs.append("%s[%d]: R %.15g vs port %.15g (gap %.3g)" % (what, i, y, x, g))


def compare_trace(ref_trace, port_trace, rtol, errs, gap, skipped, check_ret=False, atol=ATOL):
    rfn = [t["fn"] for t in ref_trace]
    pfn = [t["fn"] for t in port_trace]
    if rfn != pfn:
        errs.append("fn sequence differs: R %s vs port %s" % (rfn, pfn))
        return
    for i, (rt, pt) in enumerate(zip(ref_trace, port_trace)):
        where = "%d:%s" % (i, rt["fn"])
        for k in KEYS:
            if k in rt["args"]:
                if k not in pt["args"]:
                    errs.append("%s: missing key %s" % (where, k))
                    continue
                cmp_vals(rt["args"][k], pt["args"][k], rtol, gap, where + "." + k, errs, atol)
        for k in LABKEYS:
            if k in rt["args"]:
                rv = rt["args"][k]
                if isinstance(rv, str) and rv.startswith("expression("):
                    pv = pt["args"].get(k)
                    if pv != rv:
                        skipped.append(where + "." + k)
                    continue
                if k not in pt["args"]:
                    errs.append("%s: missing key %s" % (where, k))
                    continue
                cmp_vals(rv, pt["args"][k], rtol, gap, where + "." + k, errs)
        if check_ret and isinstance(rt.get("ret"), dict):     # hist()/density()/qqnorm() results of the call
            for k, rv in rt["ret"].items():
                if rv is None:
                    continue
                pv = (pt.get("ret") or {}).get(k)
                if pv is None:
                    errs.append("%s: missing ret.%s" % (where, k))
                    continue
                cmp_vals(rv, pv, rtol, gap, where + ".ret." + k, errs)
        if "usr" in rt:
            if "usr" not in pt:
                errs.append("%s: missing usr" % where)
            else:
                cmp_vals(rt["usr"], pt["usr"], rtol, gap, where + ".usr", errs)


def compare_ret(ref_ret, port_res, rtol, errs, gap, atol=ATOL):
    if isinstance(ref_ret, dict):
        for k, v in ref_ret.items():
            if k not in port_res:
                errs.append("ret: missing field %s" % k)
                continue
            cmp_vals(v, port_res[k], rtol, gap, "ret." + k, errs, atol)
    elif ref_ret is not None:
        cmp_vals(ref_ret, port_res["lls"], rtol, gap, "ret", errs)


def dump(lang, case, res):
    os.makedirs(OUT, exist_ok=True)
    rec = {"trace": res["trace"].to_json(), "usr": encode(res.get("usr")),
           "ret": {k: encode(v) for k, v in res.items() if k not in ("trace", "fig", "ax", "usr")}}
    with open(os.path.join(OUT, "%s-%s.json" % (lang, case)), "w") as fh:
        json.dump(rec, fh)
