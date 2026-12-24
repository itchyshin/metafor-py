"""Run every case of spec.json with metafor-py and write out-py.json (same structure as out-r.json).
Usage (from the worktree):  PYTHONPATH=src MPLBACKEND=Agg python3 <this file>"""
import json, os, sys, time, warnings
import numpy as np
import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(os.path.join(HERE, "spec.json")))
inp = json.load(open(os.path.join(HERE, "inputs.json")))
INF = {"Inf": np.inf, "-Inf": -np.inf, "NaN": np.nan}


class DM(np.ndarray):
    """matrix with R dimnames (the port reads .dimnames)"""
    def __new__(cls, a, dimnames=None):
        o = np.asarray(a, dtype=float).view(cls); o.dimnames = dimnames; return o
    def __array_finalize__(self, o): self.dimnames = getattr(o, "dimnames", None)


def isnum1(z): return z is None or (isinstance(z, (int, float)) and not isinstance(z, bool)) or (isinstance(z, str) and z in INF)
def tonum(z): return np.nan if z is None else (INF[z] if isinstance(z, str) else float(z))
def asvec(v):
    if not v: return np.array([], dtype=float)
    if all(isinstance(z, bool) for z in v): return np.array(v, dtype=bool)
    if all(isnum1(z) for z in v): return np.array([tonum(z) for z in v], dtype=float)
    return np.array([None if z is None else str(z) for z in v], dtype=object)
def asmat(m):
    nm = m.get("names")
    return DM(np.array([[tonum(z) for z in r] for r in m["matrix"]]), (nm, nm) if nm else None)
def frame(name):
    return {k: asvec(v) for k, v in inp["data"][name].items()}


def dec(v, dat, steps):
    if isinstance(v, dict):
        if "col" in v: return dat[v["col"]]
        if "mat" in v: return asmat(inp["mats"][v["mat"]])
        if "sym" in v: return v["sym"]
        if "vec" in v: return asvec(v["vec"])
        if "fml" in v: return v["fml"]
        if "ref" in v: return steps[v["ref"]]
        if "list" in v: return [dec(z, dat, steps) for z in v["list"]]
        if "nlist" in v: return {k: dec(z, dat, steps) for k, z in v["nlist"].items()}
        if "flist" in v: return list(v["flist"])
        if "nul" in v: return None
        if "int" in v: return [int(z) for z in v["int"]]
        raise ValueError("bad arg encoding")
    if isinstance(v, str) and v in INF: return INF[v]
    return v


FN = {"rma": "rma", "rma.mv": "rma_mv", "rma.ls": "rma_ls", "rma.glmm": "rma_glmm", "rma.mh": "rma_mh", "rma.peto": "rma_peto"}
def getfn(name):
    return getattr(mf, FN.get(name, name.replace(".", "_")))


def ser1(x):
    import pandas as pd
    if x is None: return {"t": "null"}
    if type(x).__name__ in ("ListRma", "RList") and hasattr(x, "to_dict"): x = x.to_dict()
    if isinstance(x, (list, tuple)) and len(x) and all(isinstance(z, str) for z in x): x = np.asarray(x, dtype=object)
    if isinstance(x, np.ndarray) and x.dtype == object and x.size and all(z is None or isinstance(z, (int, float, np.integer, np.floating)) and not isinstance(z, bool) for z in x.ravel()):
        x = np.asarray([np.nan if z is None else z for z in x.ravel()], dtype=float).reshape(x.shape)
    if isinstance(x, dict) and ".rownames" in x and len(x) == 2 and isinstance(x.get("1"), list) and all(isinstance(z, str) for z in x["1"]):
        # REPAIR (r13, REPAIRS.md): the port's one-column data frame of strings (anova(X=)$hyp; jsonlite-style column "1" with ".rownames") is R's character
        # data frame: encode it as the string matrix R's side is encoded as (n x 1, column name "").
        return {"t": "s", "v": list(x["1"]), "dim": [len(x["1"]), 1], "names": [""]}
    if isinstance(x, dict):
        vals = list(x.values())
        if vals and all(np.ndim(z) <= 1 and not isinstance(z, (str, dict)) for z in vals) and len({np.size(z) for z in vals}) == 1 and all(
                np.asarray(z).dtype.kind in "biuf" for z in vals):
            cols = [np.atleast_1d(np.asarray(z, dtype=float)) for z in vals]
            n = len(cols[0]); a = np.concatenate(cols)
            return {"t": "n", "dim": [n, len(cols)] if n > 1 else None, "names": [str(k) for k in x.keys()],
                    "v": [None if np.isnan(z) else ("Inf" if z > 0 else "-Inf") if np.isinf(z) else float(z) for z in a]}
        return {"t": "list", "items": [ser1(z) for z in vals], "names": [str(k) for k in x.keys()]}
    if isinstance(x, (list, tuple)) and len(x) and all(isinstance(z, (np.ndarray, list, tuple)) or hasattr(z, "to_numpy") for z in x) and not all(np.ndim(z) == 0 for z in x):
        return {"t": "list", "items": [ser1(z) for z in x]}
    if hasattr(x, "to_numpy") and not isinstance(x, np.ndarray): x = x.to_numpy()
    if isinstance(x, (list, tuple)): x = np.asarray(x)
    if isinstance(x, (bool, np.bool_, int, float, np.integer, np.floating, str, np.str_)): x = np.asarray([x])
    if isinstance(x, np.ndarray):
        d = list(x.shape) if x.ndim == 2 else None
        if x.dtype == object or x.dtype.kind in "US":
            return {"t": "s", "v": [None if z is None else str(z) for z in np.ravel(x, order="F")], "dim": d}
        a = np.ravel(np.asarray(x, dtype=float), order="F")
        return {"t": "n", "dim": d, "v": [None if np.isnan(z) else ("Inf" if z > 0 else "-Inf") if np.isinf(z) else float(z) for z in a]}
    return {"t": "other", "cls": type(x).__name__}


def getq(obj, nm):
    if "#" in nm:
        a, k = nm.split("#"); return np.atleast_1d(np.asarray(getq(obj, a), dtype=float)).ravel()[int(k) - 1]
    if nm == "$": return obj
    if nm == "$print":
        tn = type(obj).__name__
        if "ermutest" in tn or hasattr(mf, "render_" + tn.lower()):
            for fnm in ("render_permutest",):
                if "ermutest" in tn: return getattr(mf, fnm)(obj)
        return str(obj)
    if nm == "$summary": return str(obj.summary()) if hasattr(obj, "summary") and callable(obj.summary) else str(obj)
    if nm.startswith("fs:"):
        _, a, b = nm.split(":"); return obj.fit_stats[a][b]
    if nm.startswith("len:"): return np.size(getq(obj, nm[4:]))
    if nm.startswith("dim:"): return np.shape(getq(obj, nm[4:]))
    if ":" in nm:
        f, k = nm.split(":"); obj = getfn(f)(obj); nm = k
    if isinstance(obj, dict) and nm in obj: return obj[nm]
    for a in (nm, nm.replace(".", "_")):
        if hasattr(obj, a):
            v = getattr(obj, a)
            if callable(v): raise AttributeError(nm + " is a method")
            return v
    if hasattr(obj, "to_dict"):
        dd = obj.to_dict()
        if nm in dd: return dd[nm]
    raise AttributeError("no member " + nm)


results = []
t0 = time.time()
for cs in spec["cases"]:
    dat = frame(cs["data"]) if cs.get("data") else None
    steps, err, wl = [], None, []
    with warnings.catch_warnings(record=True) as wrec:
        warnings.simplefilter("always")
        try:
            for st in cs["steps"]:
                if st.get("seed") is not None:
                    from metafor import r_rng; r_rng.set_seed(st["seed"])
                pos = [dec(z, dat, steps) for z in st.get("pos", [])]
                args = {k.replace(".", "_"): dec(z, dat, steps) for k, z in st.get("args", {}).items()}
                if st.get("usedata"): args["data"] = dat
                steps.append(getfn(st["fn"])(*pos, **args))
        except Exception as e:
            err = str(e)
    wl = [str(w.message) for w in wrec]
    out = {"id": cs["id"], "error": err, "warnings": wl}
    if err is None:
        obj = steps[-1]; q = {}
        for nm in cs["get"]:
            try: q[nm] = ser1(getq(obj, nm))
            except Exception as e: q[nm] = {"t": "err", "msg": str(e)}
        out["q"] = q
    results.append(out)
print("Python: %d cases in %.1f s" % (len(results), time.time() - t0))
import scipy
meta = {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__, "metafor_py": getattr(mf, "__version__", "?")}
json.dump({"meta": meta, "results": results}, open(os.path.join(HERE, "out-py.json"), "w"))
