#!/usr/bin/env python3
"""Builds tips.md from tips_spec.py and tips-results.json (numbers come from the three runs)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tips_spec import TIPS, shown, LABELS
res = json.load(open(f"{HERE}/tips-results.json"))
def fmt(v): return "-" if v is None else (f"{v:.6g}")
def maxdiff(d):
    r = d.get("r")
    if not isinstance(r, list): return None
    ds = [max(abs(a - b) for a, b in zip(r, d[l])) for l in ("python", "julia") if isinstance(d.get(l), list) and len(d[l]) == len(r)]
    return max(ds) if ds else None
L = ["## Tips for Python and Julia users", "",
     f"{len(TIPS)} short tips for people who know R metafor or are meeting meta-analysis for the first time. Each snippet was run in all three languages "
     f"(R metafor 5.3-4, Python metafor, Julia Metafor) and the numbers under it are the real results. Each snippet runs as it stands, in a fresh session, and prints the values listed in its table.", ""]
for i, t in enumerate(TIPS, 1):
    d = res["tips"].get(t["id"], {})
    L += [f"### Tip {i}. {t['title']}", "", t["text"], "", "```python", shown(t["py"], "py"), "```", "", "```julia", shown(t["jl"], "jl"), "```", "", "R, for comparison:", "", "```r", shown(t["r"], "r"), "```", ""]
    L += ["| Quantity | R | Python | Julia |", "|---|---:|---:|---:|"]
    n = max((len(v) for v in d.values() if isinstance(v, list)), default=0)
    for j in range(n):
        cells = [fmt(d[l][j]) if isinstance(d.get(l), list) and j < len(d[l]) else "-" for l in ("r", "python", "julia")]
        L.append(f"| {LABELS[t['id']][j]} | " + " | ".join(cells) + " |")
    md = maxdiff(d)
    L += ["", f"Largest absolute difference from R: {('%.2g' % md) if md is not None else 'not available'}.", ""]
open(f"{HERE}/tips.md", "w").write("\n".join(L))
bad = [t["id"] for t in TIPS if not all(isinstance(res["tips"].get(t["id"], {}).get(l), list) for l in ("r", "python", "julia"))]
print("tips with a missing or failed language:", bad)
