# Helpers that turn the three results files of a page into markdown tables.
import re
import numpy as np
from compare import compare

TOL = 1e-6

def g6(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "NA"
    if x == 0:
        return "0"
    return f"{x:.6g}"

def cell(arr, i):
    if arr is None:
        return "missing"
    return g6(float(arr[i]))

def table(page, items, title_col="Quantity"):
    """items: list of (label, key, index). Returns a markdown table with R, Python, Julia and the largest absolute difference."""
    rows = {r["key"]: r for r in compare(page)}
    lines = [f"| {title_col} | R | Python | Julia | Largest difference | Check |",
             "|---|---|---|---|---|---|"]
    nflag = 0
    for label, key, i in items:
        label = friendly(label)
        r = rows[key]
        d = []
        for l in ("py", "jl"):
            if r[l] is None:
                d.append(float("inf"))
            else:
                a, b = r["r"][i], r[l][i]
                d.append(0.0 if (np.isnan(a) and np.isnan(b)) else (float("inf") if np.isnan(a) != np.isnan(b) else abs(a - b)))
        dm = max(d)
        flag = dm > TOL
        nflag += flag
        lines.append(f"| {label} | {cell(r['r'], i)} | {cell(r['py'], i)} | {cell(r['jl'], i)} | {dm:.1e} | {f'differs by {dm:.1e} (see Compared with R)' if flag else 'ok'} |")
    return "\n".join(lines), nflag

def summary_all(page):
    """Largest absolute difference over every number stored for the page, and the keys that exceed 1e-6."""
    rows = compare(page)
    worst, bad, n = 0.0, [], 0
    for r in rows:
        n += r["r"].size
        for l, v in r["diff"].items():
            if v is None or v > TOL:
                bad.append((r["key"], l, v))
            if v is not None and np.isfinite(v) and v > worst:   # the overall largest includes flagged values
                worst = v
    return worst, bad, n

def code(path, lang):
    """Code tab: the clean display snippet (page.display-x.ext) that sits beside the plumbing script."""
    import os
    stem, ext = os.path.splitext(path)
    page, _, tag = stem.rpartition("-")          # p1-bcg-metaregression-r.R -> page, tag r
    disp = f"{page}.display-{tag}{ext}"
    return f"```{lang}\n{open(disp).read().rstrip()}\n```"

def friendly(label):
    """Plain row labels: spell out the short keys."""
    label = re.sub(r"\bSE\b", "standard error", label)
    label = re.sub(r"\bQE\b", "Q", label)
    return label

def load_r(page):
    """R results as nested dicts in which every number is a list, so [0] always works."""
    import json
    def w(x):
        if isinstance(x, dict):
            return {k: w(v) for k, v in x.items()}
        if isinstance(x, list):
            return [np.nan if v is None else v for v in x]
        if x is None:
            return [np.nan]
        return [x]
    return w(json.load(open(f"results-{page}-r.json")))
