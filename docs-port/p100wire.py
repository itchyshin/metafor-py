"""Set-aside entries of 20 December 2026 (lanes P2 and P3 of PLAN-PARITY-100), each with a guard that is recomputed from evidence files on disk.  No rule is extended and no tolerance is touched.

P2, CM.EL (rule R2 as read by the owner):
  pcT: g_cmel/{summary, vcov, predict/plain, predict/transf, predict/level90}; ruling of 16 December 2026.  Guard, at every element that fails: the package value matches R under a non-default Hessian setting
       (r = 4, r = 8, pracma, calculus) within the comparison's own tolerance, R's default does not, and R's default lies outside the range of the four non-default values.
  BCG: the eight cases of rma_glmm; ruling Q5 of 19 December 2026.  Guard, at every element that fails: the package matches BOTH R's pracma and R's calculus Hessian (within the comparison's tolerance; 2e-6
       relative for the fixed-effects case), and QE.Wld matches the independent exact value (cmel/exact_qewld.py).
P3, rule R1 (R unstable): robust(clubSandwich = TRUE) on the Hackshaw design clusters (two cases, new) and the four rma.ls optimiser cases (already set aside; figures measured again, superseding entries).
  Guard: seed 0 reproduces the stored R value, 20 seeds without an error, and at every element that fails R is NA in some seed or moves by at least the gap.

Run `python p100wire.py` to write setaside_cmel_p100.json, setaside_add_p100_r1.json and setaside_supersede_p100_r1.json from the evidence files; `python p100wire.py --check` recomputes them,
compares with the files on disk and runs the negative controls."""
import copy
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE / "records" / "setaside-evidence-p100"
SOURCE = "4465222c"
ATOL, RTOL = 1e-8, 1e-6                 # kind B of the pc and fits comparisons (their TOLERANCE.md); unchanged
NONDEFAULT = ("r4", "r8", "pracma", "calculus")
ST = {"default": "R default", "r4": "r = 4", "r8": "r = 8", "pracma": "pracma", "calculus": "calculus"}

PCT = {"summary": ("pc_summary_fresh", ["g_cmel/summary"]), "vcov": ("pc_vcov_fresh", ["g_cmel/vcov"]),
       "predict": ("pc_predict_fresh", ["g_cmel/predict/plain", "g_cmel/predict/transf", "g_cmel/predict/level90"])}
BCG_FITS = {"fits_glmm": ["glmm/OR/CM.EL/ML", "glmm/OR/CM.EL/FE", "glmm/OR/CM.EL/control", "glmm/OR/CM.EL/drop00", "glmm/OR/CM.EL/level90"], "fits_glmm_print": ["glmmprint/CM.EL-nomod"]}
BCG_MH = {"glmm_methods_print": ["g-bcg-CMEL-ML|print", "g-bcg-CMEL-ML|summary"]}
CR2 = ["club/uni/hack-design/CR2", "club/uni/hack-design/adjust-FALSE"]
OPT = ["ls/bcg/optimizer=optim", "ls/bcg/optimizer=Nelder-Mead", "ls/bcg/optimizer=BFGS", "ls/bcg/optimizer=uobyqa"]


def jload(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def num(v):
    if v is None:
        return math.nan
    if isinstance(v, str):
        return float(v.replace("Inf", "inf").replace("NaN", "nan"))
    return float(v)


def rows(p):
    d = jload(p)["results"]
    return {r["id"]: r for r in d} if isinstance(d, list) else d


def close(port, r, rtol=RTOL, atol=ATOL):
    if math.isnan(port) or math.isnan(r):
        return math.isnan(port) and math.isnan(r)
    return port == r or abs(port - r) <= atol + rtol * abs(r)


def lines(x):
    s = x if isinstance(x, list) else x.split("\n")
    s = [l.rstrip() for l in "\n".join(s).strip("\n").split("\n")]
    return s


def case_values(rec):
    """{(quantity, index): value} and {text quantity: lines} of one case in the pc / fits / mh layouts"""
    if "lines" in rec:
        return {}, {"print": lines(rec["lines"])}
    vals, txt = {}, {}
    for k, q in rec["q"].items():
        if q.get("t") == "null":
            continue
        if k in ("txt", "$print"):
            txt[k] = lines(q["v"][0])
        else:
            for i, v in enumerate(q.get("v", [])):
                vals[(k, i)] = v if q["t"] == "s" else num(v)
    return vals, txt


def differs(stored, port, rtol=RTOL, atol=ATOL):
    """failing numeric elements [(key, stored, port)] and failing text lines [(quantity, line number)]"""
    sv, st = case_values(stored)
    pv, pt = case_values(port)
    bad = []
    for k, v in sv.items():
        w = pv.get(k)
        if isinstance(v, str):
            if w != v:
                bad.append((k, v, w))
        elif w is None or not close(w, v, rtol, atol):
            bad.append((k, v, w))
    badl = []
    for k, a in st.items():
        b = pt.get(k)
        if b is None or len(a) != len(b):
            badl.append((k, -1))
        else:
            badl += [(k, i) for i in range(len(a)) if a[i] != b[i]]
    return bad, badl


def el(k):
    return f"{k[0]}[{k[1] + 1}]"


# ------------------------------------------------------------------------------------------------------------ CM.EL, pcT (ruling of 16 December 2026)
def pct_load():
    d = EV / "cmel"
    R = {s: rows(d / "pcT" / s / "out-r.json") for s in ("default",) + NONDEFAULT}
    return R, rows(d / "port-pcT.json")


def pct_figures(case, ev=None):
    R, P = ev or pct_load()
    bad, badl = differs(R["default"][case], P[case])
    # the pc comparison's rule, unchanged: a names quantity (.names, .rownames, .colnames) is compared only where the package result carries it
    bad = [b for b in bad if not (b[2] is None and b[0][0].endswith((".names", ".rownames", ".colnames")))]
    nd = {s: case_values(R[s][case]) for s in NONDEFAULT}
    pv, pt = case_values(P[case])
    els, lns, ok = [], [], True
    for k, dflt, port in bad:
        v = {s: nd[s][0].get(k) for s in NONDEFAULT}
        if isinstance(dflt, str) or port is None or any(x is None for x in v.values()):
            ok = False
            els.append((k, dflt, port, v, []))
            continue
        lo, hi = min(v.values()), max(v.values())
        slack = ATOL + RTOL * max(abs(lo), abs(hi))
        m = [s for s in NONDEFAULT if close(port, v[s])]
        ok = ok and bool(m) and (dflt < lo - slack or dflt > hi + slack)
        els.append((k, dflt, port, v, m))
    for k, i in badl:
        if i < 0:
            ok = False
            continue
        v = {s: nd[s][1][k][i] if len(nd[s][1][k]) == len(pt[k]) else None for s in NONDEFAULT}
        dflt = case_values(R["default"][case])[1][k][i]
        m = [s for s in NONDEFAULT if v[s] == pt[k][i]]
        ok = ok and bool(m) and dflt not in v.values()
        lns.append((i, dflt, pt[k][i], m))
    return dict(els=els, lns=lns, ok=ok and bool(els or lns))


R2_PCT = (" R2 (R fault, not copied) as read by the owner ruling of 16 December 2026 for the CM.EL model: R's default numerical Hessian (numDeriv, r = 16) is noise limited on this likelihood and R's own other settings "
          "(hessianCtrl r = 4 and r = 8, hesspack = \"pracma\" and \"calculus\") contradict it; this package takes an accurate Hessian and does not copy R's default.")


def fmt(x):
    return f"{x:.8g}"


def pct_note(case, ev=None):
    f = pct_figures(case, ev)
    parts = [f"{el(k)}: R default {fmt(d)}, this package {fmt(p)}, R's other settings {fmt(min(v.values()))} to {fmt(max(v.values()))} (matches {', '.join(ST[s] for s in m)})" for k, d, p, v, m in f["els"]]
    parts += [f"printed line {i + 1}: R default '{d.strip()}', this package '{p.strip()}' (the same line as R with {', '.join(ST[s] for s in m)})" for i, d, p, m in f["lns"]]
    return (f"Data pcT, OR, CM.EL, ML, at source commit {SOURCE}: {len(f['els'])} values and {len(f['lns'])} printed lines differ from R's default. " + "; ".join(parts) + "." + R2_PCT)


def pct_entry(case, ev=None):
    return dict(case=case, rule="R2", note=pct_note(case, ev),
                evidence=f"p100:cmel-pcT:{case}; live R 5.3-4 run by the comparison's own runner under the default and four non-default Hessian settings (records/setaside-evidence-p100/cmel/pcT/, made by make_pcT_R.py) "
                         f"and the package values at commit {SOURCE} (port-pcT.json)")


# ------------------------------------------------------------------------------------------------------------ CM.EL, BCG (ruling Q5 of 19 December 2026)
def bcg_load():
    d = EV / "cmel"
    R = {}
    for s in ("default",) + NONDEFAULT:
        R[s] = {**rows(d / "bcg-fits" / s / "out-r.json"), **rows(d / "bcg-mh" / s / "out-r.json")}
    exact = dict(l.split("\t") for l in (d / "exact-qewld.tsv").read_text().split("\n")[1:] if l)
    return R, rows(d / "port-bcg.json"), float(exact["bcg"])


WLD = re.compile(r"(Wld\(df = 12\) = )([0-9.]+)")


def bcg_figures(case, ev=None):
    R, P, exact = ev or bcg_load()
    rtol = 2e-6 if case.endswith("/FE") else RTOL
    bad, badl = differs(R["default"][case], P[case])
    nd = {s: case_values(R[s][case]) for s in NONDEFAULT}
    pv, pt = case_values(P[case])
    els, lns, ok = [], [], True
    for k, dflt, port in bad:
        v = {s: nd[s][0].get(k) for s in NONDEFAULT}
        if isinstance(dflt, str) or port is None or any(x is None for x in v.values()):
            ok = False
        elif k[0] == "QE.Wld":
            ok = ok and close(port, exact)
        else:
            ok = ok and close(port, v["pracma"], rtol) and close(port, v["calculus"], rtol)
        els.append((k, dflt, port, v))
    for k, i in badl:
        if i < 0:
            ok = False
            continue
        dflt, port = case_values(R["default"][case])[1][k][i], pt[k][i]
        want = lambda s: WLD.sub(lambda m: m.group(1) + f"{exact:.4f}", nd[s][1][k][i])
        ok = ok and want("pracma") == port and want("calculus") == port
        lns.append((i, dflt, port))
    return dict(els=els, lns=lns, ok=ok and bool(els or lns), exact=exact)


def bcg_note(case, ev=None):
    f = bcg_figures(case, ev)
    parts = []
    for k, d, p, v in f["els"]:
        if k[0] == "QE.Wld":
            parts.append(f"QE.Wld: R default {fmt(d)}, this package {fmt(p)}, exact value {fmt(f['exact'])} (R pracma {fmt(v['pracma'])}, calculus {fmt(v['calculus'])})")
        else:
            parts.append(f"{el(k)}: R default {fmt(d)}, this package {fmt(p)}, R pracma {fmt(v['pracma'])}, R calculus {fmt(v['calculus'])}")
    parts += [f"printed line {i + 1}: R default '{d.strip()}', this package '{p.strip()}'" for i, d, p in f["lns"]]
    return (f"BCG data, OR, CM.EL, at source commit {SOURCE}: {len(f['els'])} values and {len(f['lns'])} printed lines differ from R's default. " + "; ".join(parts) + ". "
            "R2 (R fault, not copied) under the owner ruling of 19 December 2026 (Q5): the package is accepted where it matches R's pracma and calculus Hessian settings (2e-6 relative for the fixed-effects fit) "
            f"and, for QE.Wld, the exact value {f['exact']:.4f}, which was computed independently of R and of this package; R's default is stable and wrong.")


def bcg_entry(case, ev=None):
    return dict(case=case, rule="R2", note=bcg_note(case, ev),
                evidence=f"p100:cmel-bcg:{case}; live R 5.3-4 run by the comparison's own runner under the default and four non-default Hessian settings (records/setaside-evidence-p100/cmel/bcg-fits/ and bcg-mh/, "
                         f"made by make_bcg_R.py), the exact QE.Wld (exact_qewld.py) and the package values at commit {SOURCE} (port-bcg.json)")


# ------------------------------------------------------------------------------------------------------------ R1 (P3)
def r1_load(which):
    d = EV / "r1"
    return jload(d / which / "runs.json")["runs"], rows(d / f"port-{which}.json"), rows(d / f"stored-{which}.json"), jload(d / "tolerances.json")


def r1_figures(which, case, ev=None):
    runs, P, S, T = ev or r1_load(which)
    atol, rtol = T[case]["atol"], T[case]["rtol"]
    if set(runs) != {str(s) for s in range(21)}:
        return dict(n=0, ok=False)
    bad, badl = differs(S[case], P[case], rtol, atol)
    errs = sum(1 for s in runs if runs[s][case]["error"] is not None)
    vals = {s: case_values(runs[s][case])[0] for s in runs}
    sv = case_values(S[case])[0]
    seed0 = all(vals["0"].get(k) == v or (not isinstance(v, str) and close(vals["0"].get(k, math.nan), v, 1e-13, 0)) for k, v in sv.items())
    rat, ok, nna = [], True, 0
    for k, stored, port in bad:
        if isinstance(stored, str) or port is None:
            ok = False
            continue
        v = [vals[str(s)][k] for s in range(1, 21)]
        na = sum(math.isnan(x) for x in v)
        gap = abs(port - stored)
        move = max([abs(x - stored) for x in v if not math.isnan(x)] or [0.0])
        nna += na > 0
        ok = ok and (move >= gap or na > 0)
        rat.append((move / gap, gap, move, k))
    t = min(rat) if rat else None
    return dict(n=len(bad), ok=bool(ok and bad and not badl and seed0 and errs == 0 and len(runs) == 21), seed0=seed0, nna=nna, t=t, maxgap=max((x[1] for x in rat), default=0.0),
                lines=len(badl), atol=atol, rtol=rtol)


def r1_note(which, case, ev=None):
    f = r1_figures(which, case, ev)
    ratio, gap, move, k = f["t"]
    return (f"Measured at source commit {SOURCE}: {f['n']} values differ from R (largest absolute gap {f['maxgap']:.3g}; tolerance {f['atol']:.0e} + {f['rtol']:.0e} relative, unchanged). "
            f"Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces the stored R value), R's own value moves by at least the gap at every failing element: "
            f"smallest move/gap {ratio:.2f} (tightest element {el(k)}: gap {gap:.3g}, R moves {move:.3g}). " + ("R is never NA at a failing element." if not f["nna"] else "R is NA at an element in some seeds."))


def r1_entry(which, case, ev=None):
    return dict(case=case, rule="R1", note=r1_note(which, case, ev),
                evidence=f"p100:r1:{case}; live R 5.3-4, 20 seeds plus seed 0, run 20 December 2026 (records/setaside-evidence-p100/r1/{which}/runs.json, made by r1_jitter.py) and the package values at commit {SOURCE} (port-{which}.json)")


# ------------------------------------------------------------------------------------------------------------
def build():
    cmel, add, sup, refused = {}, {}, {}, []
    for name, (group, cases) in PCT.items():
        for c in cases:
            f = pct_figures(c)
            (cmel.setdefault(name, {"cases": {}})["cases"].setdefault(group, []).append(pct_entry(c)) if f["ok"] else refused.append((name, group, c)))
    for groups in (BCG_FITS, BCG_MH):
        for group, cases in groups.items():
            for c in cases:
                f = bcg_figures(c)
                (cmel.setdefault("rma_glmm", {"cases": {}})["cases"].setdefault(group, []).append(bcg_entry(c)) if f["ok"] else refused.append(("rma_glmm", group, c)))
    for c in CR2:
        (add.setdefault("robust", {"cases": {}})["cases"].setdefault("fits_club", []).append(r1_entry("cr2", c)) if r1_figures("cr2", c)["ok"] else refused.append(("robust", "fits_club", c)))
    for c in OPT:
        f = r1_figures("optim", c)
        for name in ("rma", "rma_uni"):
            (sup.setdefault(name, {"cases": {}})["cases"].setdefault("fits_ls", []).append(r1_entry("optim", c)) if f["ok"] else refused.append((name, "fits_ls", c)))
    return cmel, add, sup, refused


FILES = ("setaside_cmel_p100.json", "setaside_add_p100_r1.json", "setaside_supersede_p100_r1.json")


def controls():
    """each changes one thing in the evidence held in memory; the guard must then refuse"""
    out = []
    R, P = pct_load()
    case = "g_cmel/summary"
    k = pct_figures(case)["els"][0][0]
    P2 = copy.deepcopy(P)
    P2[case]["q"][k[0]]["v"][k[1]] = R["default"][case]["q"][k[0]]["v"][k[1]] * (1 + 1e-3)
    out.append(("pcT: package value away from every R setting", not pct_figures(case, (R, P2))["ok"]))
    R2 = copy.deepcopy(R)
    R2["r4"][case]["q"][k[0]]["v"][k[1]] = R["default"][case]["q"][k[0]]["v"][k[1]]
    out.append(("pcT: R default not an outlier", not pct_figures(case, (R2, P))["ok"]))
    R, P, exact = bcg_load()
    case = "glmm/OR/CM.EL/ML"
    out.append(("bcg: exact QE.Wld moved", not bcg_figures(case, (R, P, exact * (1 + 1e-5)))["ok"]))
    R2 = copy.deepcopy(R)
    k = next(e[0] for e in bcg_figures(case)["els"] if e[0][0] != "QE.Wld")
    R2["calculus"][case]["q"][k[0]]["v"][k[1]] *= 1 + 1e-3
    out.append(("bcg: calculus Hessian disagrees", not bcg_figures(case, (R2, P, exact))["ok"]))
    runs, P, S, T = r1_load("cr2")
    case = CR2[0]
    still = {s: {case: copy.deepcopy(runs["0"][case])} for s in runs}
    out.append(("r1: R does not move", not r1_figures("cr2", case, (still, P, S, T))["ok"]))
    out.append(("r1: one seed missing", not r1_figures("cr2", case, ({s: v for s, v in runs.items() if s != "20"}, P, S, T))["ok"]))
    return out


if __name__ == "__main__":
    cmel, add, sup, refused = build()
    if "--check" in sys.argv:
        same = [jload(HERE / f) == d for f, d in zip(FILES, (cmel, add, sup))]
        c = controls()
        print("files equal to the evidence:", all(same), "| controls refused as expected:", sum(x for _, x in c), "of", len(c), [n for n, x in c if not x])
        sys.exit(0 if all(same) and all(x for _, x in c) else 1)
    for f, d in zip(FILES, (cmel, add, sup)):
        (HERE / f).write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
        print(f, {n: {k: [x["case"] for x in v] for k, v in w["cases"].items()} for n, w in d.items()})
    print("REFUSED:", refused)
