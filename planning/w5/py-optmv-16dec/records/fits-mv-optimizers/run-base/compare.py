"""Compare out-r.json (real R metafor 5.3.4) with out-py.json (metafor-py), case by case.  Writes compare-details.json, prints a summary.
Tolerances (fixed in spec.json BEFORE the run, never changed per case):
  kind A: |py - R| <= 1e-12 + 1e-10*|R|          (closed form or iteration replicated step by step)
  kind B: |py - R| <= 1e-8  + 1e-6*|R|           (optimiser / root-finding results)
Positions of NA and the sign of Inf must agree exactly; strings, counts and names exact; matrices: both dims must agree when both sides are 2-D
with more than one row and column.  Errors: both sides must stop and the text must agree after whitespace normalisation.
Warnings are recorded, not counted."""
import json, os, re, collections, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, "spec.json")))
TOL = {k: (v["rtol"], v["atol"]) for k, v in SPEC["tolerance"].items()}
CASE = {c["id"]: c for c in SPEC["cases"]}
R = {r["id"]: r for r in json.load(open(os.path.join(HERE, "out-r.json")))["results"]}
if os.path.exists(os.path.join(HERE, "out-r-club.json")):
    R.update({r["id"]: r for r in json.load(open(os.path.join(HERE, "out-r-club.json")))["results"]})
P = {r["id"]: r for r in json.load(open(os.environ.get("OUTPY", os.path.join(HERE, "out-py.json"))))["results"]}
P = {k: v for k, v in P.items() if k in CASE}; R = {k: v for k, v in R.items() if k in CASE}
assert set(R) == set(P) == set(CASE), (len(R), len(P), len(CASE))
def norm(s): return re.sub(r"\s+", " ", (s or "")).strip()
def num(v):
    if v is None: return np.nan
    if isinstance(v, str): return {"Inf": np.inf, "-Inf": -np.inf, "NaN": np.nan}[v]
    return float(v)

class Acc:
    def __init__(s): s.fail = []; s.maxabs = 0.0; s.maxrel = 0.0; s.n = 0; s.extra = []

def cmp(a, name, r, p, kind):
    rt, at = TOL.get(kind, (0, 0))
    t = r.get("t")
    if t == "null":
        if p.get("t") not in ("null", "err"): a.extra.append(name + ": absent in R, present in Python")
        return
    if p.get("t") == "err": a.fail.append("%s: Python cannot supply it (%s)" % (name, p.get("msg"))); return
    if p.get("t") == "null": a.fail.append("%s: present in R, null in Python" % name); return
    if t == "err": a.fail.append("%s: R harness error %s" % (name, r.get("msg"))); return
    if t == "other" or p.get("t") == "other": a.fail.append("%s: unsupported type R %s / Py %s" % (name, r.get("cls"), p.get("cls"))); return
    if t == "list":
        if p.get("t") != "list": a.fail.append("%s: R list, Python %s" % (name, p.get("t"))); return
        if len(r["items"]) != len(p["items"]): a.fail.append("%s: list length R %d vs Python %d" % (name, len(r["items"]), len(p["items"]))); return
        if r.get("names") and p.get("names") and list(r["names"]) != list(p["names"]): a.fail.append("%s: names R %s vs Python %s" % (name, r["names"][:6], p["names"][:6]))
        for i, (x, y) in enumerate(zip(r["items"], p["items"])): cmp(a, "%s[%d]" % (name, i), x, y, kind)
        return
    if t != p.get("t"):
        # a string vector against numbers etc.
        a.fail.append("%s: type R %s vs Python %s" % (name, t, p.get("t"))); return
    rv, pv = r["v"], p["v"]
    if len(rv) != len(pv): a.fail.append("%s: length R %d vs Python %d" % (name, len(rv), len(pv))); return
    rd, pd = r.get("dim"), p.get("dim")
    if rd and pd and min(rd) > 1 and min(pd) > 1 and list(rd) != list(pd): a.fail.append("%s: dim R %s vs Python %s" % (name, rd, pd)); return
    if r.get("names") and p.get("names") and rd and pd and min(rd) > 1 and list(r["names"]) != list(p["names"]): a.fail.append("%s: column names R %s vs Python %s" % (name, r["names"], p["names"]))
    if t == "s" and kind == "S":
        # printed text: every line equal after stripping trailing blanks
        rl = [l.rstrip() for l in (rv[0] or "").split("\n")]; pl = [l.rstrip() for l in (pv[0] or "").split("\n")]
        while rl and not rl[-1]: rl.pop()
        while pl and not pl[-1]: pl.pop()
        a.n += max(len(rl), len(pl))
        if rl != pl:
            nd = sum(1 for x, y in zip(rl, pl) if x != y) + abs(len(rl) - len(pl))
            first = next(((i, x, y) for i, (x, y) in enumerate(zip(rl, pl)) if x != y), (min(len(rl), len(pl)), "<end>", "<end>"))
            a.fail.append("%s: %d of %d lines differ (R %d lines, Python %d); first at line %d: R %r | Python %r" % (name, nd, max(len(rl), len(pl)), len(rl), len(pl), first[0] + 1, first[1], first[2]))
        return
    if t == "s":
        for i, (x, y) in enumerate(zip(rv, pv)):
            a.n += 1
            if x != y: a.fail.append("%s[%d]: R %r vs Python %r" % (name, i, x, y))
        return
    bad = 0
    for i, (x, y) in enumerate(zip(rv, pv)):
        xv, yv = num(x), num(y); a.n += 1
        xn, yn = np.isnan(xv), np.isnan(yv)
        if xn or yn:
            if xn != yn and bad < 3: a.fail.append("%s[%d]: R %r vs Python %r" % (name, i, x, y)); bad += 1
            continue
        if np.isinf(xv) or np.isinf(yv):
            if xv != yv and bad < 3: a.fail.append("%s[%d]: R %r vs Python %r" % (name, i, x, y)); bad += 1
            continue
        d = abs(yv - xv); rel = d / abs(xv) if xv != 0 else (0.0 if d == 0 else np.inf)
        if d > at + rt * abs(xv):
            if bad < 3: a.fail.append("%s[%d]: R %r vs Python %r (abs %.3g, rel %.3g)" % (name, i, xv, yv, d, rel))
            bad += 1
        else:
            a.maxabs = max(a.maxabs, d); a.maxrel = max(a.maxrel, rel if d > at else 0.0)
    if bad > 3: a.fail.append("%s: %d elements outside tolerance in total" % (name, bad))

rows = []
for cid, c in CASE.items():
    r, p = R[cid], P[cid]
    a = Acc(); kind = c["kind"]
    re_, pe = r.get("error"), p.get("error")
    rec = dict(id=cid, group=c["group"], kind=kind, r_error=re_ is not None, py_error=pe is not None, r_warned=bool(r.get("warnings")), py_warned=bool(p.get("warnings")))
    if re_ is not None or pe is not None:
        if re_ is None: a.fail.append("Python stopped, R did not: %s" % pe)
        elif pe is None: a.fail.append("R stopped, Python did not. R: %s" % re_)
        elif norm(re_) != norm(pe): a.fail.append("error text differs. R: %s | Python: %s" % (re_, pe))
        rec.update(r_msg=re_, py_msg=pe)
    else:
        for nm in c["get"]: cmp(a, nm, r["q"][nm], p["q"][nm], kind)
    rec.update(outcome="FAIL" if a.fail else "PASS", fails=a.fail[:8], extra=a.extra, maxabs=a.maxabs, maxrel=a.maxrel, nvals=a.n)
    rows.append(rec)
json.dump(rows, open(os.environ.get("OUTDETAIL", os.path.join(HERE, "compare-details.json")), "w"), indent=1)
by = collections.OrderedDict()
for x in rows:
    b = by.setdefault(x["group"], collections.Counter()); b["n"] += 1; b[x["outcome"]] += 1; b["rerr"] += x["r_error"]
for g, b in by.items(): print(g, dict(b))
print("total", len(rows), "pass", sum(x["outcome"] == "PASS" for x in rows), "fail", sum(x["outcome"] == "FAIL" for x in rows))
