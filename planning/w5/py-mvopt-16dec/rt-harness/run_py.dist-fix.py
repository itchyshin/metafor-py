"""py-w2-result-types: run every object and case of spec.json with metafor-py and write out-py.json (same structure as out-r.json).
Usage (from the worktree /private/tmp/claude-503/s/432053107523/scratchpad/dw15e/head):  PYTHONPATH=src OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg python3 <this file>
The Python twin of run_r.R: the same spec.json, the same case ids.  Rules: TOLERANCE.md.  SPECFILE / OUTPY may point elsewhere (smoke test)."""
import collections.abc as cabc
import json
import math
import os
import platform
import re
import signal
import sys
import time
import warnings

import numpy as np

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.environ.get("SPECFILE") or os.path.join(HERE, "spec.json")))
OUT = os.environ.get("OUTPY") or os.path.join(HERE, "out-py.json")


class Timeout(Exception):
    pass


def _alarm(sig, frm):
    raise Timeout("timeout")


signal.signal(signal.SIGALRM, _alarm)


# ---------------------------------------------------------------- data (R numeric columns that hold whole numbers without NA are given as int, as a Python user would type them)
def numarr(c):
    a = np.array([np.nan if z is None else float(z) for z in c], dtype=float)
    if len(a) and not np.any(np.isnan(a)) and np.all(a == np.round(a)):
        return a.astype(np.int64)
    return a


def colv(c):
    if len(c) and isinstance(c[0], str):
        return list(c)
    return numarr(c)


DS = {n: {k: colv(v) for k, v in d.items()} for n, d in SPEC["data"].items()}
MATS = {k: np.array(v["m"], dtype=float) for k, v in SPEC["mats"].items()}


# ---------------------------------------------------------------- serialisation (same tree as run_r.R)
def _num(z):
    z = float(z)
    return None if math.isnan(z) else ("Inf" if z > 0 else "-Inf") if math.isinf(z) else z


def _isnum(x):
    return isinstance(x, (bool, np.bool_, int, float, np.integer, np.floating)) and not isinstance(x, str)


def pser(v, depth=0):
    if v is None:
        return {"t": "null"}
    if depth > 6:
        return {"t": "o", "cls": "deep"}
    if _isnum(v):
        return {"t": "n", "v": [_num(v)], "dim": None}
    if isinstance(v, (str, np.str_)):
        return {"t": "s", "v": [str(v)], "dim": None}
    if hasattr(v, "as_list") and callable(v.as_list):
        return pser(list(v.as_list()), depth)
    if hasattr(v, "toarray") and callable(v.toarray) and not isinstance(v, np.ndarray):
        return pser(np.asarray(v.toarray()), depth)
    if hasattr(v, "to_numpy") and hasattr(v, "columns"):
        return {"t": "l", "k": [str(c) for c in v.columns], "e": [pser(v[c].to_numpy(), depth + 1) for c in v.columns]}
    if hasattr(v, "to_numpy") and not isinstance(v, np.ndarray):
        return pser(v.to_numpy(), depth)
    if isinstance(v, np.ndarray):
        if v.ndim == 0:
            return pser(v.item(), depth)
        if v.dtype.kind in "biuf":
            if v.ndim > 2:
                return {"t": "o", "cls": "ndarray%d" % v.ndim}
            return {"t": "n", "v": [_num(z) for z in np.ravel(v, order="F")], "dim": [int(v.shape[0]), int(v.shape[1])] if v.ndim == 2 else None}
        if v.ndim == 2:
            out = pser(list(np.ravel(v, order="F")), depth)
            if out.get("t") in ("n", "s"):
                out["dim"] = [int(v.shape[0]), int(v.shape[1])]
            return out
        return pser(v.tolist(), depth)
    if isinstance(v, (list, tuple)):
        if len(v) == 0:
            return {"t": "n", "v": [], "dim": None}
        if all(_isnum(x) or x is None for x in v) and any(_isnum(x) for x in v):
            return {"t": "n", "v": [None if x is None else _num(x) for x in v], "dim": None}
        if all(isinstance(x, (str, np.str_)) for x in v):
            return {"t": "s", "v": [str(x) for x in v], "dim": None}
        if all(isinstance(x, (str, np.str_)) or _isnum(x) for x in v):
            return {"t": "s", "v": [str(int(x)) if (_isnum(x) and float(x) == int(x)) else str(x) for x in v], "dim": None}
        return {"t": "l", "k": None, "e": [pser(x, depth + 1) for x in v]}
    if isinstance(v, cabc.Mapping) or (hasattr(v, "keys") and hasattr(v, "__getitem__")):
        keys = list(v.keys())
        return {"t": "l", "k": [str(k) for k in keys], "e": [pser(v[k], depth + 1) for k in keys]}
    if callable(v):
        return {"t": "o", "cls": "callable"}
    d = getattr(v, "__dict__", None)
    if isinstance(d, dict) and d:
        keys = [k for k in d if not k.startswith("_")]
        return {"t": "l", "k": keys, "e": [pser(d[k], depth + 1) for k in keys], "from_object": type(v).__name__}
    return {"t": "o", "cls": type(v).__name__}


# ---------------------------------------------------------------- arguments
OBJ, OBJERR, OBJWARN, OBJSECS = {}, {}, {}, {}


def resolve(v):
    if isinstance(v, dict) and len(v) >= 1:
        k = next(iter(v)); x = v[k]
        if k == "col":
            return x
        if k == "dcol":
            return DS[x[0]][x[1]]
        if k == "sym":
            nm = SPEC["mats"][x]["names"]          # repair 1: run_r.R gives these names to R's matrix
            if nm is None:
                return MATS[x]
            import pandas as pd
            return pd.DataFrame(MATS[x], index=nm, columns=nm)
        if k == "fml":
            return x
        if k == "fmls":
            return x[0] if len(x) == 1 else list(x)
        if k == "vec":
            return numarr(x)
        if k == "svec":
            return list(x)
        if k == "mat":
            return np.array(x, dtype=float)
        if k == "obj":
            return OBJ[x]
        if k == "fun":
            return eval(x["py"], {"np": np, "mf": mf})
    return v


def pyname(k):
    return k.replace(".", "_")


DATA_CTOR = {"rma.uni": "rma_uni", "rma.mh": "rma_mh", "rma.peto": "rma_peto", "rma.glmm": "rma_glmm", "rma.mv": "rma_mv", "escalc": "escalc", "matreg": "matreg", "fsn": "fsn"}


def build(o):
    a = dict(o["args"]); dobj = a.pop("data_obj", None)
    kw = {pyname(k): resolve(v) for k, v in a.items()}
    if o["ctor"] in DATA_CTOR:
        if o.get("data"):
            kw["data"] = DS[o["data"]]
        if dobj is not None:
            kw["data"] = OBJ[dobj["obj"]]
        return getattr(mf, DATA_CTOR[o["ctor"]])(**kw)
    if o["ctor"] == "deltamethod" and not o.get("on"):
        return mf.deltamethod(**kw)
    if o["on"] not in OBJ:
        raise RuntimeError("base object '%s' failed: %s" % (o["on"], OBJERR.get(o["on"], {}).get("msg")))
    base = OBJ[o["on"]]
    if o["ctor"] == "update":
        return mf.update(base, **kw)
    fn = o["ctor"]
    if isinstance(base, mf.Matreg) and fn in ("predict", "confint"):       # the exported matreg twins of the R generics
        return getattr(mf, fn + "_matreg")(base, **kw)
    return getattr(mf, pyname(fn))(base, **kw)


t_start = time.time()
for o in SPEC["objs"]:
    t0 = time.time()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            signal.alarm(600)
            OBJ[o["id"]] = build(o)
        except BaseException as e:                                  # noqa: BLE001
            if isinstance(e, KeyboardInterrupt):
                raise
            OBJERR[o["id"]] = dict(msg="TIMEOUT" if isinstance(e, Timeout) else str(e), exc=type(e).__name__, mro=[c.__name__ for c in type(e).__mro__],
                                   is_ConfintMvError=isinstance(e, mf.ConfintMvError), is_SelmodelCIError=isinstance(e, mf.SelmodelCIError))
        finally:
            signal.alarm(0)
    OBJWARN[o["id"]] = [dict(msg=str(z.message), category=z.category.__name__, is_metafor=issubclass(z.category, mf.MetaforWarning)) for z in w]
    OBJSECS[o["id"]] = time.time() - t0
print("objects", len(SPEC["objs"]), "errors", len(OBJERR), "%.0f s" % (time.time() - t_start), flush=True)

# ---------------------------------------------------------------- cases
# py-w2-result-types-r5 repair: lines for the three classes the package added to stand for R's "rma", "predict.rma" and "cumul.rma" (spec.json unchanged)
CLASSMAP = dict(SPEC["classmap"], Rma="rma", PredictRma="predict.rma", CumulRma="cumul.rma")


def chain(x):
    out = []
    for c in type(x).__mro__:
        if c.__module__ == "builtins" or c.__name__.startswith("_"):
            continue
        out.append(CLASSMAP.get(c.__name__, "py:" + c.__name__))
    return out


def expose(x, el):
    """(found, value, via_call) for the R element name `el` (TOLERANCE.md, case type el)."""
    if isinstance(x, mf.EmmGrid):
        if not hasattr(x, el):
            return False, None, False
        return True, getattr(x, el), False
    if el.startswith("attr:"):
        a = getattr(x, "attrs", None)
        k = el[5:]
        return (True, a[k], False) if isinstance(a, dict) and k in a else (False, None, False)
    if el.startswith("yi@"):
        ca = getattr(x, "col_attrs", None); k = el[3:]
        d = ca.get(getattr(x, "yi_name", "yi"), {}) if isinstance(ca, dict) else {}
        return (True, d[k], False) if k in d else (False, None, False)
    key = pyname(el)
    if isinstance(x, mf.Escalc):
        return (True, x[el], False) if el in list(x.keys()) else (False, None, False)
    if isinstance(x, cabc.Mapping) or (hasattr(x, "keys") and hasattr(x, "__getitem__")):
        keys = list(x.keys())
        if el in keys:
            return True, x[el], False
        if key in keys:
            return True, x[key], False
    if hasattr(x, key):
        v = getattr(x, key)
        if callable(v):
            return True, v(), True
        return True, v, False
    return False, None, False


def rtext(v):
    if v is None:
        return "NULL"
    if isinstance(v, (bool, np.bool_)):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (str, np.str_)):
        return re.sub(r"\s", "", str(v))
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        return "NA" if math.isnan(v) else str(int(v)) if float(v) == int(v) else repr(float(v))
    if isinstance(v, (dict, mf.Escalc)):
        return "<data>"
    if isinstance(v, np.ndarray) and v.ndim == 2:
        return "<matrix>"
    if isinstance(v, (list, tuple, np.ndarray)):
        parts = [rtext(z) for z in (v.tolist() if isinstance(v, np.ndarray) else v)]
        return parts[0] if len(parts) == 1 else "c(" + ",".join(parts) + ")"
    if callable(v):
        return "<function>"
    return "<%s>" % type(v).__name__


def calltext(x):
    c = x if isinstance(x, mf.RmaCall) else mf.update(x, evaluate=False)
    if not isinstance(c, mf.RmaCall):
        raise TypeError("update(evaluate=False) gave %s, not RmaCall" % type(c).__name__)
    return "%s(%s)" % (c.name.replace("_", "."), ",".join("%s=%s" % (k, rtext(v)) for k, v in c.args.items()))


def part(f):
    try:
        return pser(f())
    except Exception as e:                                          # noqa: BLE001
        return {"t": "err", "msg": "%s: %s" % (type(e).__name__, e)}


results = []
for cs in SPEC["cases"]:
    res = dict(id=cs["id"], fn=cs["fn"], kind=cs["kind"], group=cs["group"], type=cs["type"])
    if cs["type"] == "impl":
        res["q"] = {"t": "n", "v": [1.0 if cs["measure"] in mf.IMPLEMENTED else 0.0]}; results.append(res); continue
    if cs["type"] == "implset":
        res["q"] = {"t": "s", "v": sorted(mf.IMPLEMENTED)}; results.append(res); continue
    oid = cs["obj"]
    res["warnings"] = OBJWARN.get(oid, [])
    if oid in OBJERR:
        res["error"] = OBJERR[oid]["msg"]; res["exc"] = OBJERR[oid]; results.append(res); continue
    x = OBJ[oid]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            signal.alarm(600)
            t = cs["type"]
            if t == "class":
                res["q"] = {"t": "s", "v": chain(x)}; res["pytype"] = type(x).__name__
            elif t == "el":
                found, v, via = expose(x, cs["el"])
                res["found"] = found; res["via_call"] = via
                if found:
                    res["q"] = pser(v); res["pytype"] = type(v).__name__
                    # py-mvopt-16dec harness copy: R's rma.mv `dist` slot is an R list with one character scalar per
                    # random-effects term (list("euclidean", "euclidean")); a Python list is the port's R list, so a list of
                    # strings in this slot is written as a list of scalars, not as one character vector (a type-mapping
                    # repair of the serializer; the comparison itself is unchanged and still exact)
                    if cs["el"] == "dist" and isinstance(v, list) and v and all(isinstance(z, str) for z in v):
                        res["q"] = {"t": "l", "k": None, "e": [pser(z) for z in v]}
            elif t == "access":
                first = cs["first"]
                n = len(np.atleast_1d(getattr(x, pyname(first)))) if hasattr(x, pyname(first)) else 1
                idx = [0, n - 1] if n > 1 else [0]

                def sub():
                    s = x[idx]
                    if s is None:
                        return None
                    keys = list(s.keys())
                    upto = keys[:keys.index("slab") + 1] if "slab" in keys else keys
                    return {k: s[k] for k in upto}
                res["q"] = {"t": "l", "k": ["$", "[[", "["], "e": [part(lambda: getattr(x, pyname(first))), part(lambda: x[cs["dotted"]]), part(sub)]}
            elif t == "call":
                res["q"] = {"t": "s", "v": [calltext(x)]}
            elif t == "stop":
                res["no_stop"] = True; res["pytype"] = type(x).__name__
            elif t == "warn":
                res["q"] = {"t": "s", "v": [z["msg"] for z in OBJWARN.get(oid, [])]}
            else:
                raise RuntimeError("unknown case type")
        except BaseException as e:                                  # noqa: BLE001
            if isinstance(e, KeyboardInterrupt):
                raise
            res["case_error"] = "%s: %s" % (type(e).__name__, "TIMEOUT" if isinstance(e, Timeout) else e)
        finally:
            signal.alarm(0)
    results.append(res)
meta = dict(python=platform.python_version(), numpy=np.__version__, date=time.strftime("%Y-%m-%d %H:%M:%S"), started=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t_start)),
            obj_errors=OBJERR, obj_warnings=OBJWARN, obj_secs=OBJSECS, metafor_file=mf.__file__)
json.dump(dict(meta=meta, results=results), open(OUT, "w"))
print("cases", len(results), "object errors", len(OBJERR), "case errors", sum("case_error" in r for r in results), "%.0f s" % (time.time() - t_start))
