"""E2 wiring of 17 December 2026 (planning/w5/py-e2-16dec): new set-aside entries under the EXISTING rules R2 (R fault, not copied) and R1 (R unstable), each with a guard that is recomputed
from evidence files on disk.  Shared by gen.py (which reads setaside_add_e2_17dec.json and refuses an entry whose guard does not hold) and check.py (which pins the bytes of every file, recomputes
every note, and runs the negative controls).  Owner rulings (user, 16 and 17 December 2026, all yes): R2 for emmprep of an rma.mh and an rma.peto fit and for reporter() of a model with equal yi
(case rep/edge/const-yi/file); the two update() CM.EL cases under the CM.EL reading of R2 of 16 December 2026 (with new evidence rows); selmodel confint (R1, evidence on file).

Evidence (records/setaside-evidence-17dec/): e2-r2-live-R.tsv and e2-r2-port.tsv (emm, reporter), e2-update-cmel-R.tsv and e2-update-cmel-port.tsv (update, CM.EL), the selmodel confint files.
An entry is a dict with exactly the keys case, rule, evidence, note; evidence starts with "e2:<kind>:" and the note must equal the template of this module.  No tolerance of a record is touched."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE / "records" / "setaside-evidence-17dec"
TAG = "e2"
FILES = {"emm_reporter": ("r2-emm-reporter/e2-r2-live-R.tsv", "r2-emm-reporter/e2-r2-port.tsv"),
         "update_cmel": ("update-cmel/e2-update-cmel-R.tsv", "update-cmel/e2-update-cmel-port.tsv"),
         "selconf": ("selmodel-confint/e2-selconfint-R1.tsv", "selmodel-confint/e2-selconfint-port.tsv", "selmodel-confint/e2-selconfint-aw-rows.json", "selmodel-confint/e2-selconfint-pf-rows.json")}
NONDEFAULT = ("r4", "r8", "pracma", "calculus")
SETTING_TEXT = {"default": "R default (numDeriv, r = 16)", "r4": "hessianCtrl r = 4", "r8": "hessianCtrl r = 8", "pracma": 'hesspack = "pracma"', "calculus": 'hesspack = "calculus"'}
RTOL, ATOL = 1e-6, 1e-8      # kind B of the update comparison (its TOLERANCE.md); the tolerance of the record is not changed
R2_TEXT = ("R2 (R fault, not copied) as read by the owner rulings of 12, 16 and 17 December 2026: R itself misbehaves here, shown with R's own output from live R 5.3-4 (rows listed above), "
           "and this package keeps the working behaviour instead of copying R's.")


def _tsv_kv(path, key):
    with Path(path).open(encoding="utf-8") as fh:
        return {tuple(r[k] for k in key[:-1]): r[key[-1]] for r in csv.DictReader(fh, delimiter="\t")}


def _kv_case(kind):
    """{(case, item): value} of the live R rows and of the package rows of an emm/reporter evidence pair."""
    r, p = (EV / f for f in FILES[kind])
    return _tsv_kv(r, ("case", "item", "value")), _tsv_kv(p, ("case", "item", "value"))


def missing_files():
    return [f for fs in FILES.values() for f in fs if not (EV / f).is_file()]


def _sel_load():
    """(R rows {element: {seed: value-or-None}}, port {element: value}, aw rows by id, pf rows by id) of the selmodel confint evidence"""
    import json
    rR, rP, rA, rF = (EV / f for f in FILES["selconf"])
    R = {}
    with rR.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            R.setdefault(row["element"], {})[int(row["seed"])] = None if row["value"] == "NA" else float(row["value"])
    with rP.open(encoding="utf-8") as fh:
        P = {row["element"]: float(row["value"]) for row in csv.DictReader(fh, delimiter="\t")}
    A = {x["id"]: x for x in json.loads(rA.read_text(encoding="utf-8"))}
    F = {x["id"]: x for x in json.loads(rF.read_text(encoding="utf-8"))}
    return R, P, A, F


def close(a, b, rtol=1e-10, atol=1e-12):
    return abs(a - b) <= atol + rtol * abs(b)


def fmt(x):
    return f"{x:.7g}"


# ---------------------------------------------------------------- emm: emmprep() of rma.mh / rma.peto
def emm_guard(case, R=None, P=None):
    R, P = (R, P) if R is not None else _kv_case("emm_reporter")
    k = lambda tab, item: tab.get((case, item))
    try:
        coef_r, coef_p = float(k(R, "coef(fit)")), float(k(P, "coef(fit)"))
        bhat_p = float(k(P, "emmprep(fit)@bhat"))
    except (TypeError, ValueError):
        return False
    return (k(R, "emmprep(fit)@bhat") == "NA" and k(R, "dim of emmprep(fit)@V") == "0 0" and k(P, "dim of emmprep(fit)@V") == "1 1"
            and close(coef_p, coef_r) and bhat_p == coef_p and k(R, "length of emmprep(fit)@bhat") == "1" and k(P, "length of emmprep(fit)@bhat") == "1")


def emm_note(case, R=None, P=None):
    R, P = (R, P) if R is not None else _kv_case("emm_reporter")
    cls = R[(case, "class of the fit")]
    return (f"Live R 5.3-4 (run of 17 December 2026): emmprep() of this {cls} fit gives an emmGrid with no estimate. Its bhat has length {R[(case, 'length of emmprep(fit)@bhat')]} and is NA, and its covariance "
            f"matrix V has dimension {R[(case, 'dim of emmprep(fit)@V')].replace(' ', ' x ')}, although coef(fit) is {fmt(float(R[(case, 'coef(fit)')]))}. This package returns the estimate: bhat {fmt(float(P[(case, 'emmprep(fit)@bhat')]))} "
            f"(equal to its coef(fit) {fmt(float(P[(case, 'coef(fit)')]))}, which agrees with R's coef(fit)) with a {P[(case, 'dim of emmprep(fit)@V')].replace(' ', ' x ')} covariance matrix. " + R2_TEXT)


# ---------------------------------------------------------------- reporter(): rma() fit with equal yi
def rep_guard(case, R=None, P=None):
    R, P = (R, P) if R is not None else _kv_case("emm_reporter")
    k = lambda tab, item: tab.get((case, item))
    return (k(R, "reporter() result") == "error" and k(R, "reporter() error message") == "missing value where TRUE/FALSE needed"
            and (k(R, "reporter() error call") or "").startswith("if (") and k(P, "reporter() result") == "no error" and k(R, "QE") == "0" and k(R, "tau2") == "0")


def rep_note(case, R=None, P=None):
    R, P = (R, P) if R is not None else _kv_case("emm_reporter")
    return (f"Live R 5.3-4 (run of 17 December 2026): reporter() of an rma() fit whose yi are all equal (QE {R[(case, 'QE')]}, tau2 {R[(case, 'tau2')]}) stops with the error '{R[(case, 'reporter() error message')]}' "
            f"in the statement `{R[(case, 'reporter() error call')]}`: its test of funnel-plot asymmetry returns NA and R then asks `if (NA)`. This package writes the report. " + R2_TEXT)


# ---------------------------------------------------------------- update(): CM.EL (the CM.EL reading of R2, owner ruling of 16 December 2026)
def cmel_load():
    r, p = (EV / f for f in FILES["update_cmel"])
    v = {}
    for fn in (r, p):
        with fn.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                v[(row["data"], row["method"], row["setting"], row["quantity"])] = float("nan") if row["value"] == "NA" else float(row["value"])
    return v


def cmel_figures(data, method, q, v):
    port = v[(data, method, "port", q)]
    nd = {s: v[(data, method, s, q)] for s in NONDEFAULT}
    dflt = v[(data, method, "default", q)]
    lo, hi = min(nd.values()), max(nd.values())
    slack = ATOL + RTOL * max(abs(lo), abs(hi))
    matches = [s for s in NONDEFAULT if close(port, nd[s], RTOL, ATOL)]
    outlier = (not close(port, dflt, RTOL, ATOL)) and (dflt < lo - slack or dflt > hi + slack)
    return dict(port=port, nd=nd, dflt=dflt, matches=matches, outlier=outlier, ok=bool(matches) and outlier)


def cmel_print_figures(data, method, q, v, digits=4):
    """the printed (rounded) value of q: the print of update(fit) writes tau^2 (SE = ..) to four digits"""
    r = lambda x: round(x, digits)
    port = r(v[(data, method, "port", q)])
    nd = {s: r(v[(data, method, s, q)]) for s in NONDEFAULT}
    dflt = r(v[(data, method, "default", q)])
    lo, hi = min(nd.values()), max(nd.values())
    matches = [s for s in NONDEFAULT if nd[s] == port]
    outlier = dflt != port and (dflt < lo or dflt > hi)
    return dict(port=port, nd=nd, dflt=dflt, matches=matches, outlier=outlier, ok=bool(matches) and outlier)


CMEL_CASES = {"glmm/gFS/model_CMEL/q": ("usD", "ML", ("se", "zval", "pval", "ci.lb", "ci.ub"), "q"), "glmm/gFS/model_CMEL/print": ("usD", "ML", ("se.tau2",), "print")}
CMEL_TAIL = (" R2 (R fault, not copied) as read by the owner ruling of 16 December 2026 for the CM.EL model (rule R2 covers a default numerical setting of R whose value R's own alternative settings contradict), "
             "applied on 17 December 2026 to the update() cases, with evidence rows of live R 5.3-4 for the data set of these cases (records/setaside-evidence-17dec/update-cmel/): this package takes an accurate Hessian "
             "for CM.EL (r = 4, the integral taken to 1e-10) instead of copying R's default; a Hessian asked for through hessianCtrl or hesspack is computed as R computes it.")


def cmel_guard(case, v=None):
    v = v or cmel_load()
    data, method, qs, typ = CMEL_CASES[case]
    f = cmel_print_figures if typ == "print" else cmel_figures
    return all(f(data, method, q, v)["ok"] for q in qs)


def cmel_note(case, v=None):
    v = v or cmel_load()
    data, method, qs, typ = CMEL_CASES[case]
    parts = []
    for q in qs:
        if typ == "print":
            f = cmel_print_figures(data, method, q, v)
            lo, hi = min(f["nd"].values()), max(f["nd"].values())
            parts.append(f"printed standard error of the heterogeneity variance ({q}, four digits): R default {f['dflt']:.4f}, R non-default settings {lo:.4f} to {hi:.4f}, this package {f['port']:.4f} (the same print as {', '.join(SETTING_TEXT[s] for s in f['matches'])})")
        else:
            f = cmel_figures(data, method, q, v)
            lo, hi = min(f["nd"].values()), max(f["nd"].values())
            parts.append(f"{q}: R default {fmt(f['dflt'])}, R non-default settings {fmt(lo)} to {fmt(hi)}, this package {fmt(f['port'])} (matches {', '.join(SETTING_TEXT[s] for s in f['matches'])})")
    return ("R's default numerical Hessian for the CM.EL model (numDeriv, r = 16) is noise limited on this likelihood, and R's own other settings (hessianCtrl r = 4 and r = 8, hesspack = \"pracma\", "
            "hesspack = \"calculus\") contradict it; the unmatched values of this case are all values of that Hessian. " + "; ".join(parts) + "." + CMEL_TAIL)


# ---------------------------------------------------------------- selmodel confint, upper bound of delta.1 (R1 on the argument-sweep rows, R3 on the printed row)
SEL_EL = "random[3]"
SEL_AW = tuple(f"confint.rma.uni.selmodel/sel/{a}" for a in ("parm", "fixed", "transf", "targs", "verbose", "control", "..."))
SEL_PRINT = "csel/bcg-beta/all/print"


def sel_figures(ev=None):
    R, P, A, F = ev or _sel_load()
    v = R[SEL_EL]
    v0 = v[0]
    seeds = [v[s] for s in range(1, 21)]
    ok = [x for x in seeds if x is not None]
    port = P[SEL_EL]
    return dict(v0=v0, na=sum(x is None for x in seeds), n=len(seeds), lo=min(ok), hi=max(ok), move=max(abs(x - v0) for x in ok), gap=abs(port - v0), port=port,
                print_hits=sum(1 for x in ok if round(x, 4) == round(port, 4)), print_r0=round(v0, 4), print_port=round(port, 4))


def sel_guard(case, ev=None):
    """R1 for the argument-sweep rows of confint.rma.uni.selmodel; R3 for the printed row.  Everything is recomputed from the evidence rows."""
    ev = ev or _sel_load()
    R, P, A, F = ev
    f = sel_figures(ev)
    errs = [x for x in R if x == "ERROR"]
    base = (not errs and f["n"] == 20 and all(len(R[e]) == 21 for e in R) and abs(f["v0"] - 3.76946757330024) <= 1e-13 and f["gap"] > 0 and (f["na"] >= 1 or f["move"] >= f["gap"])
            and abs(P["random[1]"] - R["random[1]"][0]) <= 1e-9 and abs(P["random[2]"] - R["random[2]"][0]) <= 1e-9)
    if case == SEL_PRINT:
        x = F.get("csel/bcg-beta/all"), F.get(SEL_PRINT)
        return bool(base and x[0] and x[1] and "3.76946757330024" in x[0]["fails"][0] and f["print_r0"] != f["print_port"] and f["print_hits"] >= 1
                    and f"R 'delta.1   1.4925 0.6114 {f['print_r0']:.4f}' | Python 'delta.1   1.4925 0.6114 {f['print_port']:.4f}'" in x[1]["fails"][0])
    row = A.get(case)
    return bool(base and row and row["outcome"] == "differs" and row["nfails"] == 1 and row["fail_keys"] == ["random"] and len(row["fails"]) == 1
                and row["fails"][0].startswith("random[2]: R 3.76946757330024 vs Python 3.769381526583444 "))


def sel_note(case, ev=None):
    ev = ev or _sel_load()
    f = sel_figures(ev)
    head = (f"Live R 5.3-4 (run of 17 December 2026): the call of this row, selmodel(<ML fit of dat.bcg>, type = \"beta\") and confint(delta = 1), gives the upper bound of delta.1 {f['v0']:.7g} in seed 0 "
            f"(R's stored value). With a random relative change of 1e-12 of every non-integer input (yi, vi), seeds 1 to 20, R's own upper bound is NA in {f['na']} of the {f['n']} seeds and otherwise lies between "
            f"{f['lo']:.7g} and {f['hi']:.7g}, moving by up to {f['move']:.3g} from the stored value. This package gives {f['port']:.7g}, a gap of {f['gap']:.3g}; R's own move is {f['move'] / f['gap']:.0f} times that gap. ")
    if case == SEL_PRINT:
        return (head + f"The printed upper bound is {f['print_port']:.4f} here and {f['print_r0']:.4f} in R's stored text; R itself prints {f['print_port']:.4f} for {f['print_hits']} of the {f['n'] - f['na']} seeds in which it is not NA, "
                "so the difference is the last printed digit of a number that R does not hold to that digit (R3: a printed digit flip whose number is shown to be R noise; the number is the case csel/bcg-beta/all of the same group, set aside under R1).")
    return head + "R1 (R unstable): R's own result turns NA or moves by at least the gap under a change of 1e-12 of its inputs, as the evidence rows show."


# ---------------------------------------------------------------- entries
KINDS = {"emm": (emm_guard, emm_note), "rep": (rep_guard, rep_note), "cmel": (cmel_guard, cmel_note), "sel": (sel_guard, sel_note)}
SEL_CASES = tuple(SEL_AW) + (SEL_PRINT,)


def kind_of(case):
    return "emm" if case.startswith("emm/slots/") else "rep" if case.startswith("rep/edge/") else "cmel" if case in CMEL_CASES else "sel" if case in SEL_CASES else None


def rule_of(case):
    return "R3" if case == SEL_PRINT else "R1" if kind_of(case) == "sel" else "R2"


def evidence_text(case):
    k = kind_of(case)
    if k == "cmel":
        return (f"{TAG}:cmel:{case}; live R 5.3-4 fits of the data set of the case, run 17 December 2026 (records/setaside-evidence-17dec/update-cmel/e2-update-cmel-R.tsv), and this package at the build "
                "(e2-update-cmel-port.tsv); guard: for each quantity the package value matches R's value under a non-default setting within the record's kind B tolerance (1e-8 + 1e-6 relative; for the printed "
                "standard error: the same four-digit print), R's default value does not and lies outside the range of R's four non-default values")
    if k == "sel":
        return (f"{TAG}:sel:{case}; live R 5.3-4, 20 seeds plus the stored seed 0, run 17 December 2026 (records/setaside-evidence-17dec/selmodel-confint/e2-selconfint-R1.tsv, from e2_selconfint_R1.R) against this package at the build "
                "(e2-selconfint-port.tsv, e2-selconfint-aw-rows.json and e2-selconfint-pf-rows.json: the failing rows of the lane runs); guard: seed 0 reproduces R's stored value, R is NA in at least one seed or moves by at least the gap, "
                "and the row fails at this element only" + ("; R prints this package's text in at least one seed" if case == SEL_PRINT else ""))
    return (f"{TAG}:{k}:{case}; live R 5.3-4, run 17 December 2026 (records/setaside-evidence-17dec/r2-emm-reporter/e2-r2-live-R.tsv) and this package (e2-r2-port.tsv); guard: R's rows show the fault "
            "(emmprep: bhat NA with a 0 x 0 covariance matrix while coef(fit) exists; reporter: an error from an `if (NA)` test) and this package's rows show the working behaviour")


def entry(case):
    return dict(case=case, rule=rule_of(case), evidence=evidence_text(case), note=KINDS[kind_of(case)][1](case))


def entry_problems(item, name=None):
    """[] when the entry holds: exact keys, rule R2, evidence text and note equal to the templates, guard true on the evidence files; else the reasons (never an exception for a missing file)."""
    ps = []
    if set(item) != {"case", "rule", "evidence", "note"}:
        return ["keys are not case, rule, evidence, note"]
    k = kind_of(item["case"])
    if k is None:
        return [f"no guard for case {item['case']!r}"]
    if missing_files():
        return [f"evidence files missing: {missing_files()}"]
    if item["rule"] != rule_of(item["case"]):
        ps.append(f"rule is not {rule_of(item['case'])}")
    try:
        if not KINDS[k][0](item["case"]):
            ps.append("guard does not hold on the evidence files")
        if item["evidence"] != evidence_text(item["case"]):
            ps.append("evidence text differs from the template")
        if item["note"] != KINDS[k][1](item["case"]):
            ps.append("note differs from the template of the evidence files")
    except (KeyError, ValueError):
        ps.append("evidence files do not hold the rows the guard needs")
    return ps
