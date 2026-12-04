# Compare the three results files of one page; used by build_pages.py.
import json, sys
import numpy as np

def flat(d, pre=""):
    out = {}
    for k, v in d.items():
        key = f"{pre}{k}"
        if isinstance(v, dict):
            out.update(flat(v, key + "."))
        elif isinstance(v, list) or v is None or isinstance(v, (int, float)):
            vv = [v] if not isinstance(v, list) else v
            out[key] = np.array([np.nan if x is None else x for x in vv], float)
    return out

def load(page):
    return {l: flat(json.load(open(f"results-{page}-{l}.json"))) for l in ("r", "py", "jl")}

def compare(page, tol=1e-6):
    R = load(page)
    rows = []
    for key, a in R["r"].items():
        row = dict(key=key, r=a)
        dmax = {}
        for l in ("py", "jl"):
            b = R[l].get(key)
            if b is None or b.shape != a.shape:
                row[l] = None; dmax[l] = None; continue
            row[l] = b
            if np.any(np.isnan(a) != np.isnan(b)):
                dmax[l] = float("inf")
            else:
                ok = ~np.isnan(a)
                dmax[l] = float(np.max(np.abs(a - b)[ok])) if ok.any() else 0.0
        row["diff"] = dmax
        row["flag"] = any(v is None or v > tol for v in dmax.values())
        rows.append(row)
    return rows

if __name__ == "__main__":
    for r in compare(sys.argv[1]):
        print(r["key"], r["diff"], "FLAG" if r["flag"] else "")
