"""Recorder for the Rd-example translations (Python side).

rec(key, obj) stores the numeric components that the R run recorded under `key` (a line tag such as "L13" in
_r_outputs/<topic>.tsv), pulled from the native object by R name ('.' -> '_' for attributes).  Only components that
R recorded are stored, so no dataset rows can leak.  data(name) loads a metadat CSV export from $METADAT_CSV_DIR."""
import contextlib
import inspect
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RD = os.path.dirname(HERE)
R_OUT = os.environ.get("RD_R_OUTPUTS", os.path.join(RD, "_r_outputs"))
PY_OUT = os.path.join(RD, "_out", "py")
_state = {}


def data(name):
    from metafor import load_metadat
    d = os.environ.get("METADAT_CSV_DIR")
    if not d:
        raise RuntimeError("Set METADAT_CSV_DIR to a folder of metadat CSV exports (write.csv(metadat::dat.x, ..., row.names=FALSE)).")
    if not str(name).startswith("dat."):  # an R 'datasets' table (e.g. mtcars) exported as <name>.csv in the same folder
        import csv
        with open(os.path.join(d, name + ".csv"), newline="") as fh:
            rows = list(csv.reader(fh))
        return {c: np.array([np.nan if r[j] == "NA" else float(r[j]) for r in rows[1:]]) for j, c in enumerate(rows[0])}
    return load_metadat(name, dir=d)


def _topic():
    for fr in inspect.stack()[1:]:
        f = fr.frame.f_globals.get("__file__")
        if f and os.path.dirname(os.path.abspath(f)) == RD:
            return os.path.splitext(os.path.basename(f))[0]
    raise RuntimeError("rec() must be called from a script in examples/rd/")


def _spec(topic):
    if topic not in _state:
        spec = {}
        p = os.path.join(R_OUT, topic + ".tsv")
        if os.path.exists(p):
            for ln in open(p):
                parts = ln.rstrip("\n").split("\t")
                if len(parts) >= 3 and parts[1] not in ("ERROR",) and parts[2] != "SKIPPED_RAW":
                    spec.setdefault(parts[0], []).append(parts[1])
        os.makedirs(PY_OUT, exist_ok=True)
        _state[topic] = (spec, open(os.path.join(PY_OUT, topic + ".tsv"), "w"))
    return _state[topic]


def _get(obj, comp):
    if comp == "value":
        return obj
    alt = comp.replace(".", "_")
    if isinstance(obj, dict):
        for c in (comp, alt):
            if c in obj:
                return obj[c]
        raise KeyError(comp)
    for c in (alt, comp):
        try:
            return getattr(obj, c)
        except Exception:
            pass
    return obj[comp]


def _num(v):
    if hasattr(v, "to_numpy") and not isinstance(v, np.ndarray):
        try:
            v = v.to_numpy()
        except Exception:
            pass
    if isinstance(v, dict):
        parts = [_num(x)[1] for x in v.values()]
        return (sum(len(p) for p in parts),), np.concatenate(parts) if parts else np.array([])
    for a in ("values", "x", "data"):
        if not isinstance(v, (np.ndarray, list, tuple, float, int, bool, np.number)) and hasattr(v, a) \
                and not callable(getattr(v, a)):
            v = getattr(v, a)
            break
    a = np.asarray(v, dtype=object)
    f = np.array([np.nan if (x is None or (isinstance(x, float) and np.isnan(x))) else float(x)
                  for x in a.ravel(order="F")], dtype=float) if a.ndim else np.array([np.nan if a.item() is None else float(a.item())])
    return a.shape, f


def _fmt(x):
    return "NA" if np.isnan(x) else repr(float(x))


def rec(key, obj=None, **comps):
    """Record the R components of `key` from `obj` (or from keyword overrides, R names with '.' -> '_')."""
    spec, fh = _spec(_topic())
    keys = [k for k in spec if k == key or k.startswith(key + "$")]
    if not keys:
        fh.write("%s\tNOKEY\t\t\n" % key); fh.flush(); return
    for k in keys:
        base = obj
        if k != key:
            try:
                base = _get(obj, k[len(key) + 1:])
            except Exception as e:
                for c in spec[k]:
                    fh.write("%s\t%s\tMISSING\t%s\n" % (k, c, type(e).__name__))
                continue
        for c in spec[k]:
            try:
                v = comps[c.replace(".", "_")] if (k == key and c.replace(".", "_") in comps) else _get(base, c)
                shp, f = _num(v)
                fh.write("%s\t%s\t%s\t%s\n" % (k, c, "x".join(map(str, shp)) or "1", " ".join(map(_fmt, f))))
            except Exception as e:
                fh.write("%s\t%s\tMISSING\t%s: %s\n" % (k, c, type(e).__name__, str(e)[:80].replace("\t", " ").replace("\n", " ")))
    fh.flush()


@contextlib.contextmanager
def step(key):
    """Run a block; if it raises, record 'key ERROR <message>' and continue (marks a port failure)."""
    try:
        yield
    except Exception as e:
        spec, fh = _spec(_topic())
        fh.write("%s\tERROR\t\t%s: %s\n" % (key, type(e).__name__, str(e)[:200].replace("\t", " ").replace("\n", " ")))
        fh.flush()
