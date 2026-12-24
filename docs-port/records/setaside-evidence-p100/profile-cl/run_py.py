"""py-argsweep: port runner.  Reads spec.json (calls) and data.json (data), runs every row with metafor-py, writes out-py.json (same structure as out-r.json).
Usage (from the worktree /Users/z3437171/metafor-work/metafor-py-m2):
    PYTHONPATH=src MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 /Users/z3437171/miniconda3/bin/python3 <this file>
The Python expression of each row is typed in make_spec.py (stand-ins: SPEC.md); this file evaluates it and serialises the result; it computes nothing itself.
ONLY=<regex> limits the rows (smoke runs of the adapter while the spec was written, and repros); SMOKE=1 writes no values (errors only).
Also writes port-state.txt (git status -s and the mtimes of src/metafor/*.py at run time): other agents edit the port while this lane runs."""
import contextlib
import io
import json
import os
import re
import signal
import subprocess
import sys
import time
import warnings

import numpy as np
from scipy.stats import norm as _norm

import metafor as mf
from metafor import r_rng

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, "spec.json")))
ONLY = os.environ.get("ONLY", "")
SMOKE = os.environ.get("SMOKE") == "1"
WT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(mf.__file__))))
FITFN, FITQ, EXCLUDE = set(SPEC["fitfn"]), set(SPEC["fitq"]), set(SPEC["exclude"])


def port_state():
    lines = ["port state at the start of run_py.py, %s" % time.strftime("%Y-%m-%d %H:%M:%S"), "worktree: " + WT, "metafor imported from: " + mf.__file__, ""]
    for cmd in (["git", "rev-parse", "HEAD"], ["git", "status", "-s"]):
        lines.append("$ " + " ".join(cmd))
        lines.append(subprocess.run(cmd, cwd=WT, capture_output=True, text=True).stdout.rstrip())
    lines.append("")
    lines.append("mtimes of src/metafor/*.py (newest first):")
    d = os.path.join(WT, "src", "metafor")
    fs = sorted(((os.path.getmtime(os.path.join(d, f)), f) for f in os.listdir(d) if f.endswith(".py")), reverse=True)
    lines += ["%s  %s" % (time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t)), f) for t, f in fs]
    open(os.path.join(HERE, "port-state.txt" if not (ONLY or SMOKE) else "port-state-only.txt"), "w").write("\n".join(lines) + "\n")


TLIM = 300


class Timeout(Exception):
    pass


def _alarm(sig, frm):
    raise Timeout("timeout (%d s)" % TLIM)




def col(v):
    if len(v) and isinstance(v[0], str):
        return np.array(v, dtype=object)
    return np.array([np.nan if z is None else z for z in v], dtype=float)


def sub(d, idx):
    return {k: v[idx] for k, v in d.items()}


def norm_pdf(x, mean, sd):
    return _norm.pdf(x, mean, sd)


DJ = json.load(open(os.path.join(HERE, "data.json")))
Vber = np.array(DJ["ber"].pop("V"), dtype=float)
DF = {n: {k: col(v) for k, v in d.items()} for n, d in DJ.items()}
ENV = dict(mf=mf, np=np, r_rng=r_rng, DF=DF, Vber=Vber, sub=sub, norm_pdf=norm_pdf)

setup_err = {}


def do_setup():
    # ---- set-up, statement by statement (a statement that stops is recorded; rows that use its object then stop with a NameError)
    for line in SPEC["setup_py"].strip().split("\n"):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    exec(line, ENV)
            except Exception as e:  # noqa: BLE001
                setup_err[line.split("=")[0].strip()] = "%s: %s" % (type(e).__name__, e)



# ---- serialisation: the atomic leaves of a result, by name (dots in names become underscores in compare.py, on both sides)
def isnum(x):
    return isinstance(x, (bool, int, float, np.bool_, np.integer, np.floating))


def isscalar(x):
    return x is None or isnum(x) or isinstance(x, (str, np.str_))


def sv(z):
    z = float(z)
    if np.isnan(z):
        return None
    if np.isinf(z):
        return "Inf" if z > 0 else "-Inf"
    return z


def leaf(x):
    if isinstance(x, (str, np.str_)):
        return {"t": "s", "dim": None, "v": [str(x)]}
    if isnum(x):
        return {"t": "n", "dim": None, "v": [sv(x)]}
    try:
        a = np.asarray(x)
    except Exception:  # noqa: BLE001
        return None
    d = list(a.shape) if a.ndim == 2 else None
    if a.dtype == object and a.size and all(z is None or (isnum(z)) for z in a.ravel()):
        a = np.asarray([np.nan if z is None else float(z) for z in a.ravel()], dtype=float).reshape(a.shape)
    if a.dtype == object or a.dtype.kind in "US":
        return {"t": "s", "dim": d, "v": [None if z is None else str(z) for z in np.ravel(a, order="F")]}
    if a.dtype.kind not in "fiub":
        return None
    return {"t": "n", "dim": d, "v": [sv(z) for z in np.ravel(a.astype(float), order="F")]}


def items_of(x):
    """(name, value) pairs of a container, or None when x is not one"""
    if isinstance(x, (str, np.str_, np.ndarray)) or isnum(x) or x is None:
        return None
    if hasattr(x, "keys") and hasattr(x, "__getitem__"):
        try:
            return [(str(k), x[k]) for k in x.keys()]
        except Exception:  # noqa: BLE001
            pass
    if isinstance(x, (list, tuple)):
        if all(isscalar(z) for z in x):
            return None
        return [(str(i + 1), z) for i, z in enumerate(x)]
    if hasattr(x, "__dict__") and not callable(x):
        return [(k, v) for k, v in vars(x).items() if not k.startswith("_")]
    return None


def flat(x, path, out, depth):
    if x is None or callable(x):
        return
    it = items_of(x)
    if it is not None:
        if it and all(isnum(v) for _, v in it) and depth > 0:        # a named numeric vector
            out["$".join(path)] = leaf([v for _, v in it])
            return
        if depth >= 4:
            return
        for k, v in it:
            flat(v, path + [k], out, depth + 1)
        return
    l = leaf(x)
    if l is not None:
        out["$".join(path)] = l


def ser(x, fn):
    out = {}
    it = items_of(x)
    if it is None:
        flat(x, ["value"], out, 0)
        return out
    fq = {z.replace(".", "_") for z in FITQ}
    ex = {z.replace(".", "_") for z in EXCLUDE}
    for k, v in it:
        kk = k.replace(".", "_")
        if (kk in fq) if fn in FITFN else (kk not in ex):
            flat(v, [k], out, 1)
    return out


NA = None
try:
    from metafor.plot_trace import NA  # noqa: F811
except Exception:  # noqa: BLE001
    pass


def enc(v):
    """a returned plot value in the oracle schema of trace-lib.R (numbers, "NA", "Inf", strings; matrices column-major)"""
    if v is None:
        return None
    if NA is not None and v is NA:
        return "NA"
    if isinstance(v, (str, np.str_)):
        return str(v)
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, float, np.integer, np.floating)):
        z = float(v)
        return "NA" if np.isnan(z) else ("Inf" if z > 0 else "-Inf") if np.isinf(z) else z
    if isinstance(v, np.ndarray):
        v = v.ravel(order="F").tolist()
    if isinstance(v, (list, tuple)):
        return [enc(z) for z in v]
    if hasattr(v, "keys"):
        return {str(k): enc(v[k]) for k in v.keys()}
    return "<unsupported:%s>" % type(v).__name__


def pack(res):
    tr = res["trace"]
    ret = {str(k): enc(v) for k, v in res.items() if k not in ("trace", "fig", "ax", "usr")}
    return {"trace": tr.to_json(), "usr": enc(res.get("usr")), "ret": ret}


def run_row(rw):
    if rw["py_pre"]:
        exec(rw["py_pre"], ENV)
    v = eval(rw["py"], ENV)
    if rw["mode"] == "plot":
        return pack(v)
    if rw["mode"] == "print":
        return {"text": str(v)}
    return {"q": ser(v, rw["fn"])}


def main():
    signal.signal(signal.SIGALRM, _alarm)
    do_setup()
    port_state()
    t0 = time.time()
    out = []
    for rw in SPEC["rows"]:
        if rw["notrun"]:
            continue
        if ONLY and not re.search(ONLY, rw["id"]):
            continue
        t1 = time.time()
        with warnings.catch_warnings(record=True) as wl:
            warnings.simplefilter("always")
            signal.alarm(TLIM)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    r = run_row(rw)
            except BaseException as e:  # noqa: BLE001
                if isinstance(e, KeyboardInterrupt):
                    raise
                r = {"error": e.args[0] if e.args and isinstance(e.args[0], str) else str(e), "error_type": type(e).__name__}
            finally:
                signal.alarm(0)
        try:
            import matplotlib.pyplot as plt
            plt.close("all")
        except Exception:  # noqa: BLE001
            pass
        if SMOKE:
            r = {k: v for k, v in r.items() if k in ("error", "error_type")}
        r["id"] = rw["id"]
        r["warnings"] = sorted({str(w.message) for w in wl})
        r["seconds"] = round(time.time() - t1, 2)
        print("%s %.1fs %s" % (rw["id"], r["seconds"], r.get("error_type", "")), file=sys.stderr, flush=True)
        out.append(r)
    meta = {"python": sys.version.split()[0], "numpy": np.__version__, "metafor_file": mf.__file__, "date": time.strftime("%Y-%m-%d %H:%M:%S"), "setup_errors": setup_err,
            "seconds": time.time() - t0}
    json.dump({"meta": meta, "results": out}, open(os.path.join(HERE, "out-py-smoke.json" if SMOKE else "out-py-only.json" if ONLY else "out-py.json"), "w"))
    print(len(out), "rows;", sum("error" in r for r in out), "port errors;", len(setup_err), "set-up errors; %.0f s" % (time.time() - t0))


if __name__ == "__main__":      # the port's parallel= paths start worker processes that import this file: nothing may run at import
    main()
