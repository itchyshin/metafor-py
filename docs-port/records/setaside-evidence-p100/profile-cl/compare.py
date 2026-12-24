"""py-argsweep-r2 (copy of the r1 file with the two changes of TOLERANCE.md "Changes from r1", marked r2: H2, H3): compare out-r.json (R metafor 5.3.4) with out-py.json (metafor-py) row by row; out-r-jitter.json for the R-noise test.
Writes compare-details.json and prints the counts.  Rules: TOLERANCE.md (fixed before any run).
Outcome of a row (exactly one):
  matches              both run and every compared item agrees at the row's kind (A, B, or S for print rows)
  differs              both run and an item disagrees; or only R stops; or an object of the set-up could not be built by the port
  rejected by the port R runs, the port stops
  R also stops         both stop (kind T; whether the two messages are equal after whitespace normalisation is recorded, not required)
  not run              no language-neutral value for the argument (typed in the spec)
OUTPY / OUTDETAIL select another port output / details file (not used for the first compare)."""
import collections
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(HERE, "spec.json")))
TOL = {k: (v["rtol"], v["atol"]) for k, v in SPEC["tolerance"].items()}
ROWS = collections.OrderedDict((r["id"], r) for r in SPEC["rows"])
RJ_ = json.load(open(os.path.join(HERE, "out-r.json")))
PJ_ = json.load(open(os.environ.get("OUTPY", os.path.join(HERE, "out-py.json"))))
R = {r["id"]: r for r in RJ_["results"]}
RJ = {r["id"]: r for r in json.load(open(os.path.join(HERE, "out-r-jitter.json")))["results"]}
P = {r["id"]: r for r in PJ_["results"]}
RUN = [i for i, r in ROWS.items() if not r["notrun"]]
assert set(R) == set(P) == set(RJ) == set(RUN), (len(R), len(P), len(RJ), len(RUN))
PY_SETUP_ERR = PJ_["meta"].get("setup_errors") or {}
R_SETUP_ERR = RJ_["meta"].get("setup_errors") or {}


def norm(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def num(v):
    if v is None or v == "NA" or v == "NaN":
        return math.nan
    if v == "Inf":
        return math.inf
    if v == "-Inf":
        return -math.inf
    return float(v)


# ------------------------------------------------------------------ val rows: leaves by name
def nn(k):
    return k.replace(".", "_")


def cmp_leaf(name, r, p, rt, at, fails):
    rv, pv = r["v"], p["v"]
    if not isinstance(rv, list):
        rv = [rv]
    if not isinstance(pv, list):
        pv = [pv]
    if r["t"] != p["t"]:
        if r["t"] == "n" and all(z is None for z in rv) and len(rv) == len(pv):       # an all-NA R vector has no type to compare
            return 0.0
        fails.append("%s: type R %s vs Python %s" % (name, r["t"], p["t"]))
        return 0.0
    if len(rv) != len(pv):
        fails.append("%s: length R %d vs Python %d" % (name, len(rv), len(pv)))
        return 0.0
    bad = 0
    gap = 0.0
    for i, (x, y) in enumerate(zip(rv, pv)):
        if r["t"] == "s":
            if (x or "").rstrip() != (y or "").rstrip() or (x is None) != (y is None):
                bad += 1
                if bad <= 2:
                    fails.append("%s[%d]: R %r vs Python %r" % (name, i, x, y))
            continue
        xv, yv = num(x), num(y)
        if math.isnan(xv) or math.isnan(yv):
            if math.isnan(xv) != math.isnan(yv):
                bad += 1
                if bad <= 2:
                    fails.append("%s[%d]: R %r vs Python %r" % (name, i, x, y))
            continue
        if math.isinf(xv) or math.isinf(yv):
            if xv != yv:
                bad += 1
                if bad <= 2:
                    fails.append("%s[%d]: R %r vs Python %r" % (name, i, x, y))
            continue
        d = abs(yv - xv)
        if d > at + rt * abs(xv):
            bad += 1
            gap = max(gap, d)
            if bad <= 2:
                fails.append("%s[%d]: R %r vs Python %r (abs %.3g, rel %.3g)" % (name, i, xv, yv, d, d / abs(xv) if xv else math.inf))
    if bad > 2:
        fails.append("%s: %d elements differ in total" % (name, bad))
    return gap


def cmp_val(rq, pq, kind):
    rt, at = TOL[kind]
    fails = []
    pm = {nn(k): v for k, v in pq.items()}
    gap = 0.0
    n = 0
    ex = {nn(z) for z in SPEC["exclude"]}
    frames = collections.OrderedDict()                                                 # r2 (H2): parent path -> the R leaves below it, in R's order
    for k, r in rq.items():
        if "$" in k:
            frames.setdefault(nn(k).rsplit("$", 1)[0], []).append(r)
    done = set()
    for k, r in rq.items():
        rv = r["v"] if isinstance(r["v"], list) else [r["v"]]
        if len(rv) == 0:
            continue
        if any(z in ex for z in nn(k).split("$")):                                     # r2 (H3): the excluded element names apply at every level
            continue
        n += 1
        p = pm.get(nn(k))
        if p is None:
            if r["t"] == "n" and all(z is None for z in rv):                           # an all-NA R element matches an absent port element
                continue
            par = nn(k).rsplit("$", 1)[0] if "$" in k else None
            if par is not None and par in pm:                                          # r2 (H2): an R data frame / named list of vectors against one port array: column-major
                if par in done:
                    continue
                done.add(par)
                leaves = frames[par]
                if len({x["t"] for x in leaves}) == 1:
                    cat = dict(t=leaves[0]["t"], v=[z for x in leaves for z in (x["v"] if isinstance(x["v"], list) else [x["v"]])])
                    gap = max(gap, cmp_leaf(par, cat, pm[par], rt, at, fails))
                    continue
            fails.append("%s: in R, absent in the port" % nn(k))
            continue
        gap = max(gap, cmp_leaf(nn(k), r, p, rt, at, fails))
    return fails, gap, n


def leafgap(rq, oq):
    """largest absolute gap over the numeric leaves two val results share"""
    om = {nn(k): v for k, v in oq.items()}
    g = 0.0
    for k, r in rq.items():
        o = om.get(nn(k))
        if o is None or r["t"] != "n" or o["t"] != "n":
            continue
        rv = r["v"] if isinstance(r["v"], list) else [r["v"]]
        ov = o["v"] if isinstance(o["v"], list) else [o["v"]]
        if len(rv) != len(ov):
            continue
        for x, y in zip(rv, ov):
            xv, yv = num(x), num(y)
            if math.isfinite(xv) and math.isfinite(yv):
                g = max(g, abs(xv - yv))
    return g


# ------------------------------------------------------------------ plot rows: the trace comparison of py-w2-plot-data-legacy-r2 (copied; its pairs / density special cases removed)
def tok(v):
    if v is None:
        return ("NULL",)
    if isinstance(v, bool):
        return ("n", float(v))
    if isinstance(v, (int, float)):
        v = float(v)
        return ("NA",) if math.isnan(v) else ("n", v)
    if isinstance(v, str):
        if v in ("NA", "NaN"):
            return ("NA",)
        if v == "Inf":
            return ("n", math.inf)
        if v == "-Inf":
            return ("n", -math.inf)
        return ("s", v.rstrip())
    raise TypeError(type(v))


def toks(v):
    if isinstance(v, dict):
        v = list(v.values())
    if isinstance(v, list):
        out = []
        for x in v:
            out.extend(toks(x))
        return out
    return [tok(v)]


def is_expr(v):
    if isinstance(v, str):
        return v.startswith("expression(") or v == "<function>"
    if isinstance(v, list):
        return any(is_expr(z) for z in v)
    if isinstance(v, dict):
        return any(is_expr(z) for z in v.values())
    return False


def pget(d, k):
    if not isinstance(d, dict):
        return None, False
    for kk in (k, k.replace(".", "_"), k.replace("_", ".")):
        if kk in d:
            return d[kk], True
    return None, False


class Acc:
    def __init__(s, kind):
        s.rt, s.at = TOL[kind]
        s.fail = []; s.gap = 0.0; s.n = 0


def cmpv(a, path, r, p):
    name = "/".join(str(z) for z in path)
    if is_expr(r):
        return
    if isinstance(r, dict) and isinstance(p, dict):
        for k, rv in r.items():
            if rv is None:
                continue
            pv, found = pget(p, k)
            if not found or pv is None:
                if isinstance(rv, list) and len(rv) == 0:
                    continue
                a.fail.append("%s/%s: in R, absent in the port" % (name, k))
                continue
            cmpv(a, path + [k], rv, pv)
        return
    try:
        rt, pt = toks(r), toks(p)
    except TypeError as e:
        a.fail.append("%s: value of a type that cannot be compared (%s)" % (name, e))
        return
    if isinstance(r, list) and len(r) == 0 and (p is None or (isinstance(p, (list, dict)) and len(p) == 0)):
        return
    if len(rt) != len(pt):
        a.fail.append("%s: length R %d vs Python %d" % (name, len(rt), len(pt)))
        return
    bad = 0
    for i, (x, y) in enumerate(zip(rt, pt)):
        a.n += 1
        if x[0] != y[0]:
            bad += 1
            if bad <= 2:
                a.fail.append("%s[%d]: R %r vs Python %r" % (name, i, x[-1] if len(x) > 1 else x[0], y[-1] if len(y) > 1 else y[0]))
            continue
        if x[0] == "s":
            if x[1] != y[1]:
                bad += 1
                if bad <= 2:
                    a.fail.append("%s[%d]: R %r vs Python %r" % (name, i, x[1], y[1]))
        elif x[0] == "n":
            xv, yv = x[1], y[1]
            if math.isinf(xv) or math.isinf(yv):
                if xv != yv:
                    bad += 1
                    if bad <= 2:
                        a.fail.append("%s[%d]: R %r vs Python %r" % (name, i, xv, yv))
                continue
            d = abs(yv - xv)
            if d > a.at + a.rt * abs(xv):
                bad += 1
                a.gap = max(a.gap, d)
                if bad <= 2:
                    a.fail.append("%s[%d]: R %r vs Python %r (abs %.3g, rel %.3g)" % (name, i, xv, yv, d, d / abs(xv) if xv else math.inf))
    if bad > 2:
        a.fail.append("%s: %d elements differ in total" % (name, bad))


def cmp_plot(a, r, p):
    rt, pt = r.get("trace"), p.get("trace")
    if rt is not None:
        if pt is None:
            a.fail.append("trace: R has one, the port none")
        else:
            rfn, pfn = [t["fn"] for t in rt], [t["fn"] for t in pt]
            if rfn != pfn:
                j = next((i for i, (x, y) in enumerate(zip(rfn, pfn)) if x != y), min(len(rfn), len(pfn)))
                a.fail.append("primitive sequence differs (R %d calls, Python %d); first difference at call %d: R %s vs Python %s" % (len(rfn), len(pfn), j, rfn[j:j + 4], pfn[j:j + 4]))
            else:
                for i, (x, y) in enumerate(zip(rt, pt)):
                    w = ["trace", i, x["fn"]]
                    for k, rv in (x.get("args") or {}).items():
                        if rv is None or is_expr(rv):
                            continue
                        pv, found = pget(y.get("args") or {}, k)
                        if not found or pv is None:
                            if isinstance(rv, list) and len(rv) == 0:
                                continue
                            a.fail.append("%s/%s: argument in R, absent in the port" % ("/".join(map(str, w)), k))
                            continue
                        cmpv(a, w + ["args", k], rv, pv)
                    if x.get("usr") is not None:
                        if y.get("usr") is None:
                            a.fail.append("%s: usr missing in the port" % "/".join(map(str, w)))
                        else:
                            cmpv(a, w + ["usr"], x["usr"], y["usr"])
                    if isinstance(x.get("ret"), dict):
                        for k, rv in x["ret"].items():
                            if rv is None:
                                continue
                            pv, found = pget(y.get("ret") or {}, k)
                            if not found or pv is None:
                                a.fail.append("%s/ret/%s: in R, absent in the port" % ("/".join(map(str, w)), k))
                                continue
                            cmpv(a, w + ["ret", k], rv, pv)
    if r.get("usr") is not None:
        if p.get("usr") is None:
            a.fail.append("final usr missing in the port")
        else:
            cmpv(a, ["usr"], r["usr"], p["usr"])
    if isinstance(r.get("ret"), dict):
        cmpv(a, ["ret"], r["ret"], p.get("ret") if isinstance(p.get("ret"), dict) else {})


def plotgap(r, o):
    """largest absolute gap over the numeric tokens of two parallel plot results (same primitive sequence, same lengths)"""
    g = 0.0
    try:
        rt, ot = r.get("trace") or [], o.get("trace") or []
        if [t["fn"] for t in rt] != [t["fn"] for t in ot]:
            return 0.0
        pairs = [(x.get("args"), y.get("args")) for x, y in zip(rt, ot)] + [(r.get("usr"), o.get("usr")), (r.get("ret"), o.get("ret"))]
        for x, y in pairs:
            if x is None or y is None:
                continue
            if isinstance(x, dict) and isinstance(y, dict):
                sub = [(v, pget(y, k)[0]) for k, v in x.items()]
            else:
                sub = [(x, y)]
            for u, v in sub:
                if u is None or v is None or is_expr(u):
                    continue
                try:
                    tu, tv = toks(u), toks(v)
                except TypeError:
                    continue
                if len(tu) != len(tv):
                    continue
                for s, t in zip(tu, tv):
                    if s[0] == "n" and t[0] == "n" and math.isfinite(s[1]) and math.isfinite(t[1]):
                        g = max(g, abs(s[1] - t[1]))
    except Exception:  # noqa: BLE001
        return 0.0
    return g


def lines_of(s):
    ls = [l.rstrip() for l in (s or "").split("\n")]
    while ls and not ls[-1]:
        ls.pop()
    return ls


def body(x):
    return {k: v for k, v in x.items() if k in ("q", "text", "trace", "usr", "ret", "error")}


def key_of(msg):
    return re.sub(r"\[\d+\]$", "", msg.split(":")[0])


rows = []
for rid in RUN:
    c = ROWS[rid]
    r, p, rj = R[rid], P[rid], RJ[rid]
    kind = c["kind"]
    rec = dict(id=rid, fn=c["fn"], arg=c["arg"], base=c["base"], kind=kind, mode=c["mode"], baseline=c["baseline"], r_call=c["r"], py_call=c["py"],
               r_error=r.get("error") is not None, py_error=p.get("error") is not None, r_warnings=r.get("warnings"), py_warnings=p.get("warnings"))
    fails, gap, cause = [], 0.0, None
    re_, pe = r.get("error"), p.get("error")
    if re_ is not None and pe is not None:
        outcome = "R also stops"
        rec.update(r_msg=re_, py_msg=pe, py_error_type=p.get("error_type"), text_equal=norm(re_) == norm(pe))
    elif re_ is not None:
        outcome = "differs"; cause = "only R stops"; fails.append("R stopped, the port did not. R: %s" % re_)
        rec.update(r_msg=re_)
    elif pe is not None:
        rec.update(py_msg=pe, py_error_type=p.get("error_type"))
        m = re.match(r"name '(\w+)' is not defined", pe) if p.get("error_type") == "NameError" else None
        if m and m.group(1) in PY_SETUP_ERR:
            outcome = "differs"; cause = "port could not build the set-up object %s (%s)" % (m.group(1), PY_SETUP_ERR[m.group(1)])
            fails.append(cause)
        else:
            outcome = "rejected by the port"
            cause = "argument not in the port's signature" if (p.get("error_type") == "TypeError" and "unexpected keyword" in pe) else "port stops (%s)" % p.get("error_type")
            fails.append("%s: %s" % (p.get("error_type"), pe))
    else:
        if c["mode"] == "print":
            rl, pl = lines_of(r["text"]), lines_of(p["text"])
            if rl != pl:
                nd = sum(1 for x, y in zip(rl, pl) if x != y) + abs(len(rl) - len(pl))
                first = next(((i, x, y) for i, (x, y) in enumerate(zip(rl, pl)) if x != y), (min(len(rl), len(pl)), "<end>", "<end>"))
                fails.append("text: %d of %d lines differ (R %d lines, Python %d); first at line %d: R %r | Python %r" % (nd, max(len(rl), len(pl)), len(rl), len(pl), first[0] + 1, first[1], first[2]))
            rec["nitems"] = max(len(rl), len(pl))
        elif c["mode"] == "plot":
            a = Acc(kind)
            try:
                cmp_plot(a, r, p)
            except Exception as e:  # noqa: BLE001
                a.fail.append("comparison crashed: %r" % e)
            fails, gap = a.fail, a.gap
            rec["nitems"] = a.n
            rec["gap_rjitter"] = plotgap(r, rj) if rj.get("error") is None else None
            rec["gap_port_all"] = plotgap(r, p)
        else:
            fails, gap, n = cmp_val(r["q"], p["q"], kind)
            rec["nitems"] = n
            rec["gap_rjitter"] = leafgap(r["q"], rj["q"]) if rj.get("q") is not None else None
            rec["gap_port_all"] = leafgap(r["q"], p["q"])
        outcome = "differs" if fails else "matches"
        if fails:
            cause = "text" if c["mode"] == "print" else "values or structure"
            if gap > 0 and rec.get("gap_rjitter") is not None:
                rec["auto_noise"] = bool(rec["gap_rjitter"] >= rec["gap_port_all"] > 0)
    rec.update(outcome=outcome, cause=cause, nfails=len(fails), fails=fails[:10], fail_keys=sorted({key_of(f) for f in fails}), maxgap_fail=gap)
    rows.append(rec)

# relation to the default call of the same base: does R's result change with the argument, and is a difference already there at the defaults
byid = {x["id"]: x for x in rows}
for x in rows:
    if x["baseline"]:
        continue
    bid = "%s/%s/(defaults)" % (x["fn"], x["base"])
    b = byid[bid]
    rb, rr = R[bid], R[x["id"]]
    x["baseline_outcome"] = b["outcome"]
    x["r_effect"] = None if (x["mode"] == "print" or rr.get("error") is not None or rb.get("error") is not None) else body(rr) != body(rb)
    if x["outcome"] == "differs" and b["outcome"] == "differs":
        x["as_baseline"] = set(x["fail_keys"]) <= set(b["fail_keys"])
    elif x["outcome"] == "rejected by the port" and b["outcome"] == "rejected by the port":
        x["as_baseline"] = norm(x.get("py_msg")) == norm(b.get("py_msg"))
    else:
        x["as_baseline"] = False
for x in rows:
    for k, v in list(x.items()):
        if isinstance(v, float) and not math.isfinite(v):
            x[k] = None
json.dump(rows, open(os.environ.get("OUTDETAIL", os.path.join(HERE, "compare-details.json")), "w"), indent=1)
arg = [x for x in rows if not x["baseline"]]
print("argument rows run:", len(arg), dict(collections.Counter(x["outcome"] for x in arg)), "| not run:", sum(1 for r in SPEC["rows"] if r["notrun"]))
print("default-call rows:", len(rows) - len(arg), dict(collections.Counter(x["outcome"] for x in rows if x["baseline"])))
by = collections.OrderedDict()
for x in arg:
    by.setdefault(x["fn"], collections.Counter())[x["outcome"]] += 1
for g, b in by.items():
    print("%-28s %s" % (g, dict(b)))
