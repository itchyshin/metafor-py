"""E2 (17 Dec 2026): Python side of the argsweep row gosh.rma/g6/cl.  gosh(model, cl=<ThreadPoolExecutor(2)>) (cl takes the place of R's cluster object) on the same three models as gosh_cl_r.R,
compared with R's gosh_cl_r.json at relative 1e-10 plus absolute 1e-12 (kind A of the argsweep comparison; the tolerance is not changed), and with the serial gosh() of the package.
Writes gosh_cl_result.json (per model and per column: maximum gap, verdict; negative controls: a column perturbed by 1e-8 relative, and one subset row dropped, are rejected).
Usage: PYTHONPATH=<repo>/src python gosh_cl_py.py (from this folder)."""
import json, os, sys, hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
RTOL, ATOL = 1e-10, 1e-12
R = json.load(open(os.path.join(HERE, "gosh_cl_r.json")))
d = json.load(open(os.path.join(HERE, "data.json")))["bcg"]
d6 = {k: d[k][:6] for k in ("yi", "vi", "ablat", "slab")}
fits = {"m1_DL": lambda: mf.rma(yi=d6["yi"], vi=d6["vi"], data=d6, method="DL"),
        "m2_DL_mods": lambda: mf.rma(yi=d6["yi"], vi=d6["vi"], mods="~ ablat", data=d6, method="DL"),
        "m3_FE": lambda: mf.rma(yi=d6["yi"], vi=d6["vi"], data=d6, method="FE")}


def num(x):
    return np.array([np.nan if v is None else v for v in x], dtype=float)


def compare(ra, pa):
    """largest violation ratio |py-R| / (ATOL + RTOL |R|) over the values; NaN positions must agree"""
    ra, pa = np.asarray(ra, float), np.asarray(pa, float)
    if ra.shape != pa.shape or not np.array_equal(np.isnan(ra), np.isnan(pa)):
        return float("inf")
    m = ~np.isnan(ra)
    return float(np.max(np.abs(pa[m] - ra[m]) / (ATOL + RTOL * np.abs(ra[m])))) if m.any() else 0.0


def check(model, res, incl):
    r = R["out"][model]
    cols = r["cols"]
    rc = r["res"]                       # jsonlite: data frame -> list of row objects
    rows = []
    for c in cols:
        rv = [row[c] for row in rc]
        pv = res[c] if c in res else None
        rows.append((c, compare([np.nan if v is None else v for v in rv], np.asarray(pv, float))))
    ri = np.array(r["incl"], dtype=float)
    rows.append(("incl", compare(ri, np.asarray(incl, float))))
    return rows


out = {"python": sys.version.split()[0], "numpy": np.__version__, "metafor_port": getattr(mf, "__version__", None), "tolerance": f"|py - R| <= {ATOL} + {RTOL} |R|", "models": {}, "controls": {}}
ok = True
for nm, mk in fits.items():
    fit = mk()
    with ThreadPoolExecutor(max_workers=2) as ex:
        g = mf.gosh(fit, cl=ex, progbar=False)
    g0 = mf.gosh(fit, progbar=False)
    res = g.res if hasattr(g, "res") else g["res"]
    res0 = g0.res if hasattr(g0, "res") else g0["res"]
    incl, incl0 = np.asarray(g.incl), np.asarray(g0.incl)
    rows = check(nm, {c: np.asarray(res[c], float) for c in R["out"][nm]["cols"]}, incl)
    serial_same = all(np.array_equal(np.asarray(res[c], float), np.asarray(res0[c], float), equal_nan=True) for c in R["out"][nm]["cols"]) and np.array_equal(incl, incl0)
    worst = max(r[1] for r in rows)
    out["models"][nm] = {"subsets": int(incl.shape[0]), "columns": {c: v for c, v in rows}, "worst_ratio_to_allowance": worst, "agrees_1e-10": bool(worst <= 1.0), "cl_equals_serial_python": bool(serial_same), "R_snow_equals_R_serial": bool(R["out"][nm]["serial_equal"])}
    ok &= worst <= 1.0 and serial_same and bool(R["out"][nm]["serial_equal"])
    if nm == "m1_DL":
        # negative controls (must be rejected): one column moved by 1e-8 relative; the subset matrix with its first row dropped; a model other than R's
        pert = {c: np.asarray(res[c], float).copy() for c in R["out"][nm]["cols"]}
        pert["tau2"] = pert["tau2"] * (1 + 1e-8)
        r1 = max(v for _, v in check(nm, pert, incl))
        r2 = max(v for _, v in check(nm, {c: np.asarray(res[c], float)[1:] for c in R["out"][nm]["cols"]}, incl[1:]))
        other = fits["m3_FE"]()
        with ThreadPoolExecutor(max_workers=2) as ex:
            go = mf.gosh(other, cl=ex, progbar=False)
        r3 = max(v for _, v in check(nm, {c: np.asarray((go.res if hasattr(go, "res") else go["res"])[c], float) for c in R["out"][nm]["cols"]}, np.asarray(go.incl)))
        out["controls"] = {"tau2_moved_by_1e-8_rejected": bool(r1 > 1.0), "first_subset_dropped_rejected": bool(r2 > 1.0), "other_model_rejected": bool(r3 > 1.0)}
out["row_outcome"] = "PASS" if ok and all(out["controls"].values()) else "FAIL"
json.dump(out, open(os.path.join(HERE, "gosh_cl_result.json"), "w"), indent=1)
print(out["row_outcome"], {k: (v["subsets"], v["worst_ratio_to_allowance"]) for k, v in out["models"].items()}, out["controls"])
