"""E2b wiring of 19 December 2026: new set-aside entries under the EXISTING rule R1 (R unstable), each with a guard that is recomputed from evidence files on disk.
Shared by gen.py (reads setaside_add_e2b_19dec.json and refuses an entry whose guard fails) and check_e2b.py (pins the bytes of every file, recomputes every note, runs the negative controls).
No rule is extended and no tolerance is touched.

1. plot_selmodel, group prd_plot_selmodel_fresh: sel/negexp/wald, sel/negexp/boot-seed, sel/negexp1/wald, sel/negexp1/boot-seed (R1 for the selmodel Hessian, owner ruling of 16 December 2026), and the two
   cases sel/negexp/wald-scale and sel/negexp1/wald-scale (same rule; live R of 19 December 2026: negexp-scale-R1.tsv, negexp-scale-package.tsv, negexp-scale-stored.json).  The record classed the two scale cases as R
   noise by its own one-run rule while they were the only failing cases of the group; with six failing cases that group-level rule no longer applies, so they are set aside here on 20 seeds.
   Evidence (records/setaside-evidence-19dec/negexp/): negexp-R1.tsv (live R 5.3-4, seeds 0 to 20, run 17 December 2026), negexp-package.tsv (this package at commit c3c1d959: variant "lane" = the
   15-digit inputs of the comparison, variant "r17" = the 17-digit data that live R holds), negexp-stored-and-old-noise.json (the stored R result of the comparison), and the scripts that made them.
2. profile, group profmat_profile: psel/bcg-logistic/tau2=1 (the case is already set aside under R1 for profile_selmodel; the same failing case is counted for profile as well).
   Evidence (records/setaside-evidence-19dec/profile-r1/): profile-R1.tsv (live R 5.3-4, seeds 0 to 20, run 12 and 13 December 2026, and the stored R result), profile-package.tsv (this package at
   commit c3c1d959), data.json, and the scripts that made them.
The package values were computed at commit c3c1d959; check_e2b.py requires src and tests to be unchanged since."""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE / "records" / "setaside-evidence-19dec"
PORT_COMMIT = "c3c1d959"
ATOL, RTOL = 1e-8, 1e-6      # kind B of both comparisons (their TOLERANCE.md); unchanged

# ---------------------------------------------------------------------------------------------- negexp (plot_selmodel)
NX_NAME, NX_GROUP = "plot_selmodel", "prd_plot_selmodel_fresh"
NX_FILES = ("negexp/negexp-R1.tsv", "negexp/negexp-package.tsv", "negexp/negexp-stored-and-old-noise.json")
NX_CASES = {"sel/negexp/wald": "ys.ub", "sel/negexp/boot-seed": "ys.lb", "sel/negexp1/wald": "ys.ub", "sel/negexp1/boot-seed": "ys.lb"}
# ---------------------------------------------------------------------------------------------- negexp, scale = TRUE (plot_selmodel)
SC_FILES = ("negexp/negexp-scale-R1.tsv", "negexp/negexp-scale-package.tsv", "negexp/negexp-scale-stored.json")
SC_CASES = ("sel/negexp/wald-scale", "sel/negexp1/wald-scale")
SC_KEYS = ("ys", "ys.lb", "ys.ub")
# ---------------------------------------------------------------------------------------------- profile
PR_NAME, PR_GROUP, PR_CASE = "profile", "profmat_profile", "psel/bcg-logistic/tau2=1"
PR_FILES = ("profile-r1/profile-R1.tsv", "profile-r1/profile-package.tsv")
PR_KEYS = ("ll", "beta", "ci.lb", "ci.ub")
EXPECT = {NX_NAME: {NX_GROUP: sorted(list(NX_CASES) + list(SC_CASES))}, PR_NAME: {PR_GROUP: [PR_CASE]}}


def missing_files():
    return [f for f in NX_FILES + SC_FILES + PR_FILES if not (EV / f).is_file()]


def nx_load(ev=None):
    """(R {case: {seed: [50 values or nan]}}, number of ERROR rows, port {variant: {case: [50]}}, stored {case: [50]})"""
    d = Path(ev) if ev else EV
    R, err = {}, 0
    with (d / NX_FILES[0]).open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["key"] == "ERROR":
                err += 1
                continue
            R.setdefault(r["case"], {}).setdefault(int(r["seed"]), []).append(math.nan if r["value"] == "NA" else float(r["value"]))
    P = {"lane": {}, "r17": {}}
    with (d / NX_FILES[1]).open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["variant"] in P:
                P[r["variant"]].setdefault(r["case"], []).append(float(r["value"]))
    st = json.loads((d / NX_FILES[2]).read_text(encoding="utf-8"))["stored_lane_oracle"]
    S = {c: [math.nan if v is None else float(v) for v in st[c][k]] for c, k in NX_CASES.items()}
    return R, err, P, S


def pr_load(ev=None):
    """(R {seed: {(key, i): value or nan}} with seed 'stored' for the stored R result, port {(key, i): value})"""
    d = Path(ev) if ev else EV
    R = {}
    with (d / PR_FILES[0]).open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            s = r["seed"] if r["seed"] == "stored" else int(r["seed"])
            R.setdefault(s, {})[(r["key"], int(r["i"]))] = math.nan if r["value"] == "NA" else float(r["value"])
    P = {}
    with (d / PR_FILES[1]).open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if not r["key"].startswith("#"):
                P[(r["key"], int(r["i"]))] = float(r["value"])
    return R, P


def _figs(stored, port, seed0, runs, els):
    """Figures of rule R1 for one case: stored / port / seed0 are {element: value}, runs a list of 20 such dicts."""
    gap = {e: abs(port[e] - stored[e]) for e in els}
    bad = [e for e in els if not gap[e] <= ATOL + RTOL * abs(stored[e])]
    rat = []
    for e in bad:
        vals = [r[e] for r in runs]
        nas = sum(math.isnan(v) for v in vals)
        mv = max([abs(v - stored[e]) for v in vals if not math.isnan(v)] or [0.0])
        rat.append((mv / gap[e], nas, mv, gap[e], e))
    t = min(rat, key=lambda x: x[0]) if rat else None
    return dict(n=len(els), nbad=len(bad), bad=bad, maxgap=max(gap[e] for e in bad) if bad else 0.0, ok=all(x[0] >= 1 or x[1] > 0 for x in rat), nna=sum(x[1] > 0 for x in rat),
                ratio=t[0] if t else None, tgap=t[3] if t else None, tmove=t[2] if t else None, telem=t[4] if t else None,
                seed0=max(abs(seed0[e] - stored[e]) / abs(stored[e]) if stored[e] else abs(seed0[e]) for e in els), nruns=len(runs))


def nx_figures(case, ev=None):
    R, err, P, S = ev or nx_load()
    n = len(S[case])
    lens = all(len(R[case][s]) == n for s in R[case]) and len(P["lane"][case]) == n
    as_d = lambda v: dict(enumerate(v))
    f = _figs(as_d(S[case]), as_d(P["lane"][case]), as_d(R[case][0]), [as_d(R[case][s]) for s in range(1, 21)], list(range(n)))
    r17 = P["r17"].get(case) or []
    return dict(f, err=err, lens=lens, nseeds=len(R[case]), r17bad=sum(1 for a, b in zip(r17, S[case]) if not abs(a - b) <= ATOL + RTOL * abs(b)) if len(r17) == n else None)


def nx_guard(case, ev=None):
    """R1: 20 valid seeds (1 to 20, no ERROR row, 50 values each), seed 0 reproduces the stored value, the case fails (at least one element), and at every failing element R is NA in some seed or moves by at least the gap."""
    try:
        f = nx_figures(case, ev)
    except (KeyError, ValueError, ZeroDivisionError, IndexError):
        return False
    return bool(case in NX_CASES and f["err"] == 0 and f["nseeds"] == 21 and f["lens"] and f["n"] == 50 and f["seed0"] <= 1e-13 and f["nbad"] > 0 and f["ok"] and f["r17bad"] is not None)


def nx_note(case, ev=None):
    f = nx_figures(case, ev)
    q = "ci = \"wald\", n = 50" if case.endswith("wald") else "ci = TRUE, n = 50, reps = 200, seed = 20261205"
    t = case.split("/")[1]
    return (f"Measured at commit {PORT_COMMIT} of this package (17 December 2026): the {NX_CASES[case]} column of the band of plot_selmodel(<{t} fit of dat.hackshaw1998>, {q}) differs from R at {f['nbad']} of {f['n']} elements "
            f"(largest absolute gap {f['maxgap']:.3g}; kind B, 1e-8 + 1e-6 relative). Live R 5.3-4 with a random relative change of 1e-12 of every non-integer input (yi, vi), seeds 1 to 20 (seed 0 reproduces the stored R value "
            + ("exactly" if f["seed0"] == 0 else f"to {f['seed0']:.1g} relative") + f"): R moves by at least the gap at all {f['nbad']} failing elements (smallest move/gap {f['ratio']:.4f}; at the tightest element {f['telem'] + 1} the gap is {f['tgap']:.4g} and R's largest move is {f['tmove']:.4g}); "
            + ("R is never NA at those elements." if f["nna"] == 0 else "R is also NA at an element in some seeds.")
            + f" This holds on the inputs of this comparison, which carry 15 digits; with the 17-digit data that live R holds, this package differs from R's stored value at {f['r17bad']} of {f['n']} elements.")


def nx_evidence(case):
    return (f"e2b:negexp:{case}; live R 5.3-4, 20 seeds plus the stored seed 0, run 17 December 2026 (records/setaside-evidence-19dec/negexp/negexp-R1.tsv, from negexp_R1.R) against this package at commit {PORT_COMMIT} "
            "(negexp-package.tsv, from negexp_package.py, the 15-digit inputs of the comparison); guard: seed 0 reproduces the stored value, 20 seeds without an error, and at every failing element R is NA in a seed or moves by at least the gap")


def sc_load(ev=None):
    """(R {case: {seed: {(key, i): value or nan}}}, number of ERROR rows, port {variant: {case: {(key, i): value}}}, stored {case: {(key, i): value}})"""
    d = Path(ev) if ev else EV
    R, err = {}, 0
    with (d / SC_FILES[0]).open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["key"] == "ERROR":
                err += 1
                continue
            R.setdefault(r["case"], {}).setdefault(int(r["seed"]), {})[(r["key"], int(r["i"]))] = math.nan if r["value"] in ("NA", "NaN") else float(r["value"])
    P = {"lane": {}, "r17": {}}
    with (d / SC_FILES[1]).open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["variant"] in P:
                P[r["variant"]].setdefault(r["case"], {})[(r["key"], int(r["i"]))] = float(r["value"])
    st = json.loads((d / SC_FILES[2]).read_text(encoding="utf-8"))["stored"]
    S = {c: {(k, i + 1): (math.nan if v is None else float(v)) for k in SC_KEYS for i, v in enumerate(st[c][k])} for c in SC_CASES}
    return R, err, P, S


def sc_figures(case, ev=None):
    R, err, P, S = ev or sc_load()
    els = sorted(S[case])
    f = _figs(S[case], P["lane"][case], R[case][0], [R[case][s] for s in range(1, 21)], els)
    r17 = P["r17"].get(case) or {}
    return dict(f, err=err, nseeds=len(R[case]), full=all(set(R[case][s]) == set(els) for s in R[case]) and set(P["lane"][case]) == set(els),
                r17bad=sum(1 for e in els if not abs(r17[e] - S[case][e]) <= ATOL + RTOL * abs(S[case][e])) if set(r17) == set(els) else None)


def sc_guard(case, ev=None):
    """R1: seeds 0 to 20 without an ERROR row, each with the 150 values, seed 0 reproduces the stored value, the case fails, and at every failing element R is NA in some seed or moves by at least the gap."""
    try:
        f = sc_figures(case, ev)
    except (KeyError, ValueError, ZeroDivisionError, IndexError):
        return False
    return bool(case in SC_CASES and f["err"] == 0 and f["nseeds"] == 21 and f["full"] and f["n"] == 150 and f["seed0"] <= 1e-13 and f["nbad"] > 0 and f["ok"] and f["r17bad"] is not None)


def sc_note(case, ev=None):
    f = sc_figures(case, ev)
    t = case.split("/")[1]
    cols = sorted({e[0] for e in f["bad"]})
    return (f"Measured at commit {PORT_COMMIT} of this package (19 December 2026): the band of plot_selmodel(<{t} fit of dat.hackshaw1998>, ci = \"wald\", scale = TRUE, n = 50) differs from R at {f['nbad']} of the {f['n']} values of ys, ys.lb and ys.ub "
            f"(all in {', '.join(cols)}; largest absolute gap {f['maxgap']:.3g}; kind B, 1e-8 + 1e-6 relative). Live R 5.3-4 with a random relative change of 1e-12 of every non-integer input (yi, vi), seeds 1 to 20, run 19 December 2026 (seed 0 reproduces the stored R value "
            + ("exactly" if f["seed0"] == 0 else f"to {f['seed0']:.1g} relative") + f"): R moves by at least the gap at all {f['nbad']} failing elements (smallest move/gap {f['ratio']:.4f}; at the tightest element {f['telem'][0]}[{f['telem'][1]}] the gap is {f['tgap']:.4g} and R's largest move is {f['tmove']:.4g}); "
            + ("R is never NA at those elements." if f["nna"] == 0 else "R is also NA at an element in some seeds.")
            + f" This holds on the inputs of this comparison, which carry 15 digits; with the 17-digit data that live R holds, this package differs from R's stored value at {f['r17bad']} of {f['n']} values. "
            "The record of the comparison still carries, for this case, the R-noise sentence of an earlier run (one R run, another failing element); the figures here are the ones measured now.")


def sc_evidence(case):
    return (f"e2b:negexp-scale:{case}; live R 5.3-4, 20 seeds plus seed 0, run 19 December 2026 (records/setaside-evidence-19dec/negexp/negexp-scale-R1.tsv, from negexp_scale_R1.R) against this package at commit {PORT_COMMIT} "
            "(negexp-scale-package.tsv, from negexp_scale_package.py, the 15-digit inputs of the comparison); guard: seed 0 reproduces the stored value, 20 seeds without an error, and at every failing element R is NA in a seed or moves by at least the gap")


def pr_figures(ev=None):
    R, P = ev or pr_load()
    els = sorted(R["stored"])
    f = _figs(R["stored"], P, R[0], [R[s] for s in range(1, 21)], els)
    return dict(f, nseeds=sum(1 for s in R if s != "stored"), full=all(set(R[s]) == set(els) for s in R) and set(P) == set(els), keys=sorted({e[0] for e in els}))


def pr_guard(ev=None):
    """R1: seeds 0 to 20 each with every element, seed 0 reproduces the stored value, the case fails (at least one element), and at every failing element R is NA in some seed or moves by at least the gap."""
    try:
        f = pr_figures(ev)
    except (KeyError, ValueError, ZeroDivisionError, IndexError):
        return False
    return bool(f["nseeds"] == 21 and f["full"] and f["keys"] == sorted(PR_KEYS) and f["n"] == 24 and f["seed0"] <= 1e-13 and f["nbad"] > 0 and f["ok"])


def pr_note(ev=None):
    f = pr_figures(ev)
    el = lambda e: f"{e[0]}[{e[1]}]"
    return (f"Measured at commit {PORT_COMMIT} of this package (19 December 2026; the same values as in the comparison of 17 December 2026): the profile of tau^2 of the logistic selection model of the BCG data "
            f"(profile(sel, tau2 = 1, steps = 6)) differs from R at {f['nbad']} of the {f['n']} values of ll, beta, ci.lb and ci.ub ({', '.join(el(e) for e in f['bad'])}; largest absolute gap {f['maxgap']:.3g}; kind B, 1e-8 + 1e-6 relative). "
            "Live R 5.3-4 with a random relative change of 1e-12 of every non-integer input, seeds 1 to 20 (seed 0 reproduces the stored R value "
            + ("exactly" if f["seed0"] == 0 else f"to {f['seed0']:.1g} relative") + f"): R moves by at least the gap at all {f['nbad']} failing elements (smallest move/gap {f['ratio']:.3f}; at the tightest element {el(f['telem'])} the gap is {f['tgap']:.4g} "
            f"and R's largest move is {f['tmove']:.4g}); " + ("R is never NA at those elements." if f["nna"] == 0 else "R is also NA at an element in some seeds.")
            + " The same case is set aside under R1 on the page of profile_selmodel.")


def pr_evidence():
    return (f"e2b:profile:{PR_CASE}; live R 5.3-4, 20 seeds plus seed 0, run 12 and 13 December 2026 (records/setaside-evidence-19dec/profile-r1/profile-R1.tsv, collected by profile_collect.py) against this package at commit {PORT_COMMIT} "
            "(profile-package.tsv, from profile_package.py); guard: seed 0 reproduces the stored value, 20 seeds each with every value, and at every failing element R is NA in a seed or moves by at least the gap")


def entry(case):
    if case == PR_CASE:
        return dict(case=case, rule="R1", evidence=pr_evidence(), note=pr_note())
    if case in SC_CASES:
        return dict(case=case, rule="R1", evidence=sc_evidence(case), note=sc_note(case))
    return dict(case=case, rule="R1", evidence=nx_evidence(case), note=nx_note(case))


def entry_problems(item):
    if not isinstance(item, dict) or set(item) != {"case", "rule", "evidence", "note"}:
        return ["keys are not case, rule, evidence, note"]
    if item["case"] not in NX_CASES and item["case"] != PR_CASE and item["case"] not in SC_CASES:
        return [f"no guard for case {item['case']!r}"]
    if missing_files():
        return [f"evidence files missing: {missing_files()}"]
    ps = []
    if item["rule"] != "R1":
        ps.append("rule is not R1")
    try:
        if not (pr_guard() if item["case"] == PR_CASE else sc_guard(item["case"]) if item["case"] in SC_CASES else nx_guard(item["case"])):
            ps.append("guard does not hold on the evidence files")
        want = entry(item["case"])
        if item["evidence"] != want["evidence"]:
            ps.append("evidence text differs from the template")
        if item["note"] != want["note"]:
            ps.append("note differs from the template of the evidence files")
    except (KeyError, ValueError, ZeroDivisionError, IndexError, TypeError):
        ps.append("evidence files do not hold the rows the guard needs")
    return ps


# ---------------------------------------------------------------------------------------------- superseded figures (selmodel confint, upper bound of delta.1)
# Three entries of setaside_wire.json (14 December 2026) give "gap 0.0557, R moves 0.0557; thin margin" for the upper bound of delta.1 of confint(selmodel(<ML fit of dat.bcg>, type = "beta")).
# That gap was measured on an earlier source.  In the records read now the gap is 8.6e-05.  The entries are superseded (same case, same rule R1) by a note recomputed from the record read now
# (R and package value of the failing element) and from the 20 live-R seeds of 17 December 2026 on file (records/setaside-evidence-17dec/selmodel-confint/e2-selconfint-R1.tsv, element random[3]).
SUP = {("confint", "fits_sel_m_confint", "selconfint/bcg-delta1"): ("record-e2-fits.json", "random[2]"),
       ("confint", "profmat_confint", "csel/bcg-beta/all"): ("record-e2-pf.json", "@c:random[1][2]"),
       ("confint_selmodel", "profmat_confint_selmodel", "csel/bcg-beta/all"): ("record-e2-pf.json", "@c:random[1][2]")}
SUP_R1 = HERE / "records" / "setaside-evidence-17dec" / "selmodel-confint" / "e2-selconfint-R1.tsv"
SUP_OLD = "smallest move/gap 1.00 (tightest element: gap 0.0557, R moves 0.0557); thin margin."


def sup_figures(key, rec_dir=None, r1=None):
    """R and package value of the single failing element of the case in the record read now, and R's 20 seeds for that element."""
    import re
    rec, el = SUP[key]
    d = json.loads(((Path(rec_dir) if rec_dir else HERE / "records" / "fresh") / rec).read_text(encoding="utf-8"))
    f = [x for x in d["failures"] if x["id"] == key[2]]
    if len(f) != 1 or len(f[0]["reason"]) != 1:
        raise ValueError("the case does not fail at exactly one element in the record")
    m = re.fullmatch(re.escape(el) + r": R (\S+) vs Python (\S+) \(abs .*\)", f[0]["reason"][0])
    if not m:
        raise ValueError("the failing element is not the upper bound of delta.1")
    rv, pv = float(m.group(1)), float(m.group(2))
    seeds = {}
    with (Path(r1) if r1 else SUP_R1).open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["element"] == "random[3]":
                seeds[int(r["seed"])] = math.nan if r["value"] == "NA" else float(r["value"])
    vals = [seeds[s] for s in range(1, 21)]
    ok = [v for v in vals if not math.isnan(v)]
    return dict(R=rv, P=pv, gap=abs(rv - pv), seed0=seeds[0], nna=len(vals) - len(ok), move=max(abs(v - rv) for v in ok), lo=min(ok), hi=max(ok))


def sup_guard(key, **kw):
    try:
        f = sup_figures(key, **kw)
    except (OSError, KeyError, ValueError, IndexError, TypeError):
        return False
    return bool(f["seed0"] == f["R"] and f["gap"] > ATOL + RTOL * abs(f["R"]) and (f["move"] >= f["gap"] or f["nna"] > 0))


def sup_note(key, **kw):
    f = sup_figures(key, **kw)
    return (f"Figures of the comparison of 17 December 2026 (they replace the figures of the earlier note on file, whose gap was measured on an earlier source of this package and is no longer the gap): "
            f"the case fails at one element, the upper bound of delta.1: R {f['R']:.7g}, this package {f['P']:.7g}, a gap of {f['gap']:.2g}. "
            f"Live R 5.3-4 with a random relative change of 1e-12 of every non-integer input, seeds 1 to 20 (run of 17 December 2026; seed 0 reproduces the stored R value): R's own upper bound is NA in {f['nna']} of the 20 seeds "
            f"and otherwise lies between {f['lo']:.7g} and {f['hi']:.7g}, moving by up to {f['move']:.3g} from the stored value, {f['move'] / f['gap']:.0f} times the gap.")


def sup_evidence(key):
    return ("file records/setaside-evidence-17dec/selmodel-confint/e2-selconfint-R1.tsv in the repository's documentation folder (live R 5.3-4, 20 seeds plus seed 0, run 17 December 2026; the same R call, "
            f"confint of the beta selection model of dat.bcg) and the record {SUP[key][0]} of the comparison (R and package value of the failing element)")


def sup_entry(key):
    return dict(case=key[2], rule="R1", evidence=sup_evidence(key), note=sup_note(key))


def sup_problems(key, item):
    if key not in SUP:
        return ["not one of the three superseded entries"]
    if not isinstance(item, dict) or set(item) != {"case", "rule", "evidence", "note"} or item["case"] != key[2] or item["rule"] != "R1":
        return ["keys, case or rule differ"]
    try:
        if not sup_guard(key):
            return ["guard does not hold (single failing element, seed 0 equal to the stored value, R NA or moving by at least the gap)"]
        w = sup_entry(key)
    except (OSError, KeyError, ValueError, IndexError, TypeError):
        return ["the record or the evidence file does not hold the rows the guard needs"]
    return [x for x, bad in (("evidence text differs from the template", item["evidence"] != w["evidence"]), ("note differs from the template", item["note"] != w["note"])) if bad]


def build_sup():
    out = {}
    for (n, k, c) in SUP:
        out.setdefault(n, {"cases": {}})["cases"].setdefault(k, []).append(sup_entry((n, k, c)))
    return out


def build():
    return {NX_NAME: {"cases": {NX_GROUP: [entry(c) for c in list(NX_CASES) + list(SC_CASES)]}}, PR_NAME: {"cases": {PR_GROUP: [entry(PR_CASE)]}}}


if __name__ == "__main__":      # writes setaside_add_e2b_19dec.json from the evidence files (run once; the file is then pinned)
    for c in list(NX_CASES):
        print(c, nx_guard(c), {k: v for k, v in nx_figures(c).items() if k != "bad"})
    print(PR_CASE, pr_guard(), pr_figures())
    for c in SC_CASES:
        print(c, sc_guard(c), {k: v for k, v in sc_figures(c).items() if k != "bad"})
    (HERE / "setaside_add_e2b_19dec.json").write_text(json.dumps(build(), indent=1) + "\n", encoding="utf-8")
    for k in SUP:
        print(k, sup_guard(k), sup_figures(k))
    (HERE / "setaside_supersede_e2b_19dec.json").write_text(json.dumps(build_sup(), indent=1) + "\n", encoding="utf-8")
