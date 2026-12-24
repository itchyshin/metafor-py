# SPDX-License-Identifier: GPL-2.0-or-later
"""Lane py-p100-profile2-20dec: metafor-py's profile() against live R metafor 5.3-4 on the 59 cases of lane
jl-p100-profile2-20dec (SPEC.md beside this file; R oracle oracle-profile2.json made by make-profile2.R here).

Same inputs as R: the data sets of the oracle (written by R with 17 significant digits) are read back and the fits are
made with metafor-py.  Tolerances are those of the Julia lane's comparison, fixed before the run:
  every profile() number: relative 1e-6 plus absolute 1e-8; strings, logicals, lengths, NA positions, printed text,
  error raised and error text (white space normalised) exact.
Graphics (profile_plot cases): R's trace of profile(..., plot = TRUE) (trace-lib.R) against the port's recorded
primitives: the sequence of primitive names equal; every argument R recorded equal (numbers with the tolerance above,
strings exact, an R expression {".expr": text} equal to the port's string, R NULL matched by the port's None or an
absent argument); par("usr") after each plot() with the tolerance above.

MODE=plotprofile (default before the fix): the port's drawing is plot_profile(profile(x, <args>), <plot args>).
MODE=profileplot: the port's drawing is profile(x, <args>, plot=True, <plot args>, draw=False) (after the fix).
Usage: PYTHONPATH=<clone>/src MPLBACKEND=Agg python run-profile2.py [out.json]
"""
import json
import math
import os
import re
import sys
import time
import warnings

import numpy as np

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle-profile2.json")))
MODE = os.environ.get("MODE", "plotprofile")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results-profile2-%s.json" % MODE)
RT, AT = 1e-6, 1e-8


def num(z):
    if z is None or z == "NA":
        return np.nan
    if isinstance(z, str):
        return {"NaN": np.nan, "Inf": np.inf, "-Inf": -np.inf}[z]
    return float(z)


def col(v):
    nn = [z for z in v if z is not None]
    if nn and all(isinstance(z, str) and z not in ("NA", "NaN", "Inf", "-Inf") for z in nn):
        return np.array([None if z is None else z for z in v], dtype=object)
    return np.array([num(z) for z in v], dtype=float)


DATA = {nm: {k: col(v) for k, v in d.items()} for nm, d in O["datasets"].items() if nm != ".VB"}
VB = np.array([[float(z) for z in r] for r in O["datasets"][".VB"]["v"][".mat"]])
MODELS = {m["id"]: m for m in O["models"]}


def cvt(v):
    if isinstance(v, str) and v == ".VB":
        return VB
    if isinstance(v, list) and all(isinstance(z, (int, float)) and not isinstance(z, bool) for z in v):
        return [float(z) for z in v]
    return v


FITS, FITERR = {}, {}


def mkfit(mid):
    if mid in FITS:
        return FITS[mid]
    m = MODELS[mid]
    kw = {k: cvt(v) for k, v in m["args"].items()}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if m["kind"] == "sel":
            r = mf.selmodel(mkfit(m["base"]), **kw)
        elif m["kind"] == "uni":
            d = DATA[m["data"]]
            r = mf.rma_uni(d["yi"], d["vi"], data=d, **kw)
        elif m["kind"] == "mv":
            d = DATA[m["data"]]
            V = kw.pop("V", None)
            r = mf.rma_mv(d["yi"], d["vi"] if V is None else V, data=d, **kw)
        else:
            raise ValueError(m["kind"])
    FITS[mid] = r
    return r


def normws(s):
    return re.sub(r"\s+", " ", str(s)).strip()


# ------------------------------------------------------------------ element lookup (R flattened names)
def coefnames(fit):
    for a in ("xnames", "beta_names"):
        v = getattr(fit, a, None)
        if v is not None:
            return list(v)
    return None


def lookup(res, key, fit):
    """'[[j]]$name$col' / 'name$col' / 'name' in the port's profile result (dict; several components: parts)."""
    m = re.match(r"^\[\[(\d+)\]\]\$(.*)$", key)
    if m:
        res = res["parts"][int(m.group(1)) - 1]
        key = m.group(2)
    if "$" in key:
        nm, cn = key.split("$", 1)
        mat = np.asarray(res[nm], float)
        names = res.get("names") or coefnames(fit)
        return mat[:, names.index(cn)]
    if key not in res:
        raise KeyError(key)
    return res[key]


def flat(v):
    if v is None:
        return []
    if isinstance(v, (str, bool, int, float, np.floating, np.integer, np.bool_)):
        return [v]
    return list(np.asarray(v, dtype=object).ravel())


def isna(x):
    return x is None or (isinstance(x, (float, np.floating)) and math.isnan(x))


def cmp_elem(key, rv, got, issues, st):
    t, want = rv["t"], rv["v"]
    g = flat(got)
    if len(g) != len(want):
        issues.append("%s: length %d vs R %d" % (key, len(g), len(want)))
        return
    for i, (w, x) in enumerate(zip(want, g)):
        if w is None:
            st["n"] += 1
            if isna(x):
                st["ok"] += 1
            else:
                issues.append("%s[%d]: got %r, R NA" % (key, i, x))
            continue
        if t == "num":
            st["n"] += 1
            if isinstance(w, str):
                ok = isna(x) if w in ("NA", "NaN") else (x == (math.inf if w == "Inf" else -math.inf))
            elif isna(x) or isinstance(x, str):
                ok = False
            else:
                d = abs(float(x) - float(w))
                ok = d <= AT + RT * abs(w)
                if ok and abs(w) >= 1e-3:
                    st["maxrel"] = max(st["maxrel"], d / abs(w))
            if ok:
                st["ok"] += 1
            else:
                issues.append("%s[%d]: got %r, R %r" % (key, i, x, w))
        elif t == "lgl":
            st["n_txt"] += 1
            if isinstance(x, (bool, np.bool_)) and bool(x) == w:
                st["ok_txt"] += 1
            else:
                issues.append("%s[%d]: got %r, R %r" % (key, i, x, w))
        else:
            st["n_txt"] += 1
            if x is not None and str(x) == str(w):
                st["ok_txt"] += 1
            else:
                issues.append("%s[%d]: got %r, R %r" % (key, i, x, w))


# ------------------------------------------------------------------ trace comparison
def tval(v):
    """port trace value -> python scalars / lists"""
    if isinstance(v, np.ndarray):
        return v.tolist()
    return v


def cmp_tval(path, rv, pv, issues, ts):
    if isinstance(rv, dict) and ".expr" in rv:
        ts["expr"] += 1
        if not (isinstance(pv, str) and pv == rv[".expr"]):
            issues.append("%s: R expression %r vs port %r" % (path, rv[".expr"], pv))
        return
    rl = rv if isinstance(rv, list) else [rv]
    pl = tval(pv)
    pl = pl if isinstance(pl, list) else [pl]
    if len(rl) != len(pl):
        issues.append("%s: length R %d vs port %d" % (path, len(rl), len(pl)))
        return
    for i, (a, b) in enumerate(zip(rl, pl)):
        if isinstance(a, str):
            ts["str"] += 1
            if not (isinstance(b, str) and b == a):
                issues.append("%s[%d]: R %r vs port %r" % (path, i, a, b))
        elif isinstance(a, bool):
            ts["str"] += 1
            if bool(b) != a:
                issues.append("%s[%d]: R %r vs port %r" % (path, i, a, b))
        else:
            ts["num"] += 1
            if a is None:
                if not isna(b):
                    issues.append("%s[%d]: R NA vs port %r" % (path, i, b))
                continue
            if isna(b) or isinstance(b, str):
                issues.append("%s[%d]: R %r vs port %r" % (path, i, a, b))
                continue
            d = abs(float(b) - float(a))
            if d > AT + RT * abs(a):
                issues.append("%s[%d]: R %r vs port %r (rel %.3g)" % (path, i, a, b, d / abs(a) if a else d))
            elif abs(a) >= 1e-3:
                ts["maxrel"] = max(ts["maxrel"], d / abs(a))


def cmp_trace(rtr, ptr, issues, ts):
    rfn = [t["fn"] for t in rtr]
    pfn = [t["fn"] for t in ptr]
    if rfn != pfn:
        issues.append("primitive sequence: R %s vs port %s" % (rfn, pfn))
        return
    for i, (x, y) in enumerate(zip(rtr, ptr)):
        pa = y.get("args") or {}
        for k, rv in (x.get("args") or {}).items():
            pv = pa.get(k, None)
            if rv is None:
                if pv is not None:
                    issues.append("trace[%d] %s/%s: R NULL vs port %r" % (i, x["fn"], k, pv))
                continue
            if k not in pa:
                issues.append("trace[%d] %s/%s: in R, absent in the port" % (i, x["fn"], k))
                continue
            cmp_tval("trace[%d] %s/%s" % (i, x["fn"], k), rv, pv, issues, ts)
        for k in pa:
            if k not in (x.get("args") or {}):
                issues.append("trace[%d] %s/%s: in the port, not in R" % (i, x["fn"], k))
        if x.get("usr") is not None:
            if y.get("usr") is None:
                issues.append("trace[%d] usr missing in the port" % i)
            else:
                cmp_tval("trace[%d] usr" % i, x["usr"], y["usr"], issues, ts)


# ------------------------------------------------------------------ run
PLOTARGS = ("xlab", "ylab", "main", "cline", "refline", "pch")


def run_case(c):
    fit = mkfit(c["fit"])
    args = dict(c["args"])
    pargs = c.get("pargs") or {}
    if isinstance(pargs, list):
        pargs = {}
    for k in ("xlim",):
        if k in args:
            args[k] = [float(z) for z in args[k]]
    if c["fn"] == "print":
        of = c["of"]
        a = {k: v for k, v in of["args"].items()}
        p = mf.profile(fit, **a)
        return {"lines": mf.render_profile(p), "res": p}
    if c["fn"] == "profile":
        return {"res": mf.profile(fit, **args)}
    # profile_plot
    if MODE == "profileplot":
        res = mf.profile(fit, **args, **pargs, draw=False)
        return {"res": res, "trace": res["plot"]["trace"].to_json()}
    a2 = {k: v for k, v in args.items() if k != "plot"}
    a2["plot"] = False
    res = mf.profile(fit, **a2)
    pd = mf.plot_profile(res, draw=False, **pargs)
    return {"res": res, "trace": pd["trace"].to_json()}


results, fam = {}, {}
Q = {"num": [0, 0], "txt": [0, 0], "trace": [0, 0], "err": [0, 0], "errtext": [0, 0], "print": [0, 0]}
maxrel = 0.0
t0 = time.time()
for c in O["cases"]:
    issues, err, out = [], None, None
    st = {"n": 0, "ok": 0, "n_txt": 0, "ok_txt": 0, "maxrel": 0.0}
    ts = {"num": 0, "str": 0, "expr": 0, "maxrel": 0.0}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out = run_case(c)
    except Exception as e:     # noqa: BLE001
        err = "%s: %s" % (type(e).__name__, e)
        emsg = str(e)
    if "error" in c:
        Q["err"][0] += 1
        Q["errtext"][0] += 1
        if err is None:
            issues.append("R error %r but the port returned a result" % normws(c["error"]))
        else:
            Q["err"][1] += 1
            if normws(emsg) == normws(c["error"]):
                Q["errtext"][1] += 1
            else:
                issues.append("error text: R %r | port %r" % (normws(c["error"]), normws(emsg)))
    elif err is not None:
        issues.append("port error: " + err)
    elif "lines" in c:
        Q["print"][0] += 1
        want = [l.rstrip() for l in c["lines"]]
        got = [l.rstrip() for l in str(out["lines"]).split("\n")]
        while want and not want[-1]:
            want.pop()
        while got and not got[-1]:
            got.pop()
        if got == want:
            Q["print"][1] += 1
        else:
            j = next((i for i in range(max(len(got), len(want))) if i >= len(got) or i >= len(want) or got[i] != want[i]))
            issues.append("printed text differs at line %d: port %r | R %r" % (j + 1, got[j] if j < len(got) else None,
                                                                             want[j] if j < len(want) else None))
    else:
        if "trace" in c:
            Q["trace"][0] += 1
            n0 = len(issues)
            cmp_trace(c["trace"], out["trace"], issues, ts)
            if len(issues) == n0:
                Q["trace"][1] += 1
            maxrel = max(maxrel, ts["maxrel"])
        res = out["res"]
        for key, rv in c["out"].items():
            if not rv["v"]:
                continue
            try:
                got = lookup(res, key, FITS[c["fit"]])
            except Exception as e:      # noqa: BLE001
                issues.append("%s: absent in the port result (%s)" % (key, e))
                continue
            cmp_elem(key, rv, got, issues, st)
        Q["num"][0] += st["n"]; Q["num"][1] += st["ok"]
        Q["txt"][0] += st["n_txt"]; Q["txt"][1] += st["ok_txt"]
        maxrel = max(maxrel, st["maxrel"])
    f = fam.setdefault(c["group"], [0, 0, 0])
    f[0] += 1
    f[1 if not issues else 2] += 1
    results[c["id"]] = {"group": c["group"], "pass": not issues, "issues": issues[:8], "r_error": c.get("error"),
                        "port_error": err, "trace_stats": ts if "trace" in c else None}

json.dump({"mode": MODE, "tolerance": {"rel": RT, "abs": AT}, "families": fam, "quantities": Q, "max_rel_gap_of_matching": maxrel,
           "cases": results}, open(OUT, "w"), indent=1)
print("mode", MODE, "seconds %.0f" % (time.time() - t0))
for k, v in sorted(fam.items()):
    print("%-18s cases %d pass %d fail %d" % (k, *v))
print("total", sum(v[0] for v in fam.values()), "pass", sum(v[1] for v in fam.values()))
print("quantities (compared, ok):", json.dumps(Q), "max rel gap among matching %.3g" % maxrel)
for k, r in results.items():
    if not r["pass"]:
        print("FAIL", k, "::", r["issues"][:3])
