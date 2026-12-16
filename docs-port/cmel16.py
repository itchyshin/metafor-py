"""CM.EL set-asides under rule R2, owner ruling of 16 December 2026 (planning/w5/cmel-sheet-16dec/SHEET.md, option B; ruling: "R2 covers a default numerical setting of R whose value
R's own alternative settings contradict").  Shared by the builder (make_setaside_cmel.py), gen.py (which reads setaside_cmel_16dec.json) and check.py (which recomputes every figure).

Evidence (records/setaside-evidence-16dec/cmel/): cmel-r2-evidence-R.tsv (live R 4.6.0, metafor 5.3-4: the default numerical Hessian and four non-default settings) and
cmel-r2-evidence-port.tsv (the package at git commit d4133665, default call).  Guard of an entry: for the quantity the case is made of,
  (1) the port value matches R's value under at least one non-default setting within the lane's kind B tolerance |py - R| <= 1e-8 + 1e-6 |R| (the tolerance of the record is not changed), and
  (2) R's DEFAULT value does not match the port value at that tolerance and lies outside the range spanned by R's four non-default values, widened by that tolerance (R's default is the outlier)."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIR = HERE / "records" / "setaside-evidence-16dec" / "cmel"
NONDEFAULT = ("r4", "r8", "pracma", "calculus")
SETTING_TEXT = {"default": "R default (numDeriv, r = 16)", "r4": "hessianCtrl r = 4", "r8": "hessianCtrl r = 8", "pracma": 'hesspack = "pracma"', "calculus": 'hesspack = "calculus"'}
RTOL, ATOL = 1e-6, 1e-8          # kind B of the comparison (TOLERANCE.md of the lane)
TAG = "cmel16"


def load():
    v = {}
    for fn in ("cmel-r2-evidence-R.tsv", "cmel-r2-evidence-port.tsv"):
        with (DIR / fn).open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                v[(r["data"], r["method"], r["setting"], r["quantity"])] = (float("nan") if r["value"] == "NA" else float(r["value"]))
    return v


def close(a, b):
    return abs(a - b) <= ATOL + RTOL * abs(b)


def figures(data, method, q, v=None):
    v = v or load()
    port = v[(data, method, "port", q)]
    nd = {s: v[(data, method, s, q)] for s in NONDEFAULT}
    dflt = v[(data, method, "default", q)]
    lo, hi = min(nd.values()), max(nd.values())
    slack = ATOL + RTOL * max(abs(lo), abs(hi))
    matches = [s for s in NONDEFAULT if close(port, nd[s])]
    outlier = (not close(port, dflt)) and (dflt < lo - slack or dflt > hi + slack)
    return dict(port=port, nd=nd, dflt=dflt, matches=matches, outlier=outlier, ok=bool(matches) and outlier)


def fmt(x):
    return f"{x:.7g}"


def evidence_text(data, method, qs):
    return (f"{TAG}:{data}:{method}:{','.join(qs)}; live R 5.3-4 fits of the same data (records/setaside-evidence-16dec/cmel/cmel-r2-evidence-R.tsv) and the package at commit d4133665 "
            "(cmel-r2-evidence-port.tsv), model CM.EL, OR; guard: for each quantity the package value matches R's value under a non-default setting within the record's kind B tolerance "
            "(1e-8 + 1e-6 relative), R's default value does not and lies outside the range of R's four non-default values")


def note_text(data, method, qs, case_extra=""):
    parts = []
    for q in qs:
        f = figures(data, method, q)
        lo, hi = min(f["nd"].values()), max(f["nd"].values())
        parts.append(f"{q}: R default {fmt(f['dflt'])}, R non-default settings {fmt(lo)} to {fmt(hi)}, this package {fmt(f['port'])} (matches {', '.join(SETTING_TEXT[s] for s in f['matches'])})")
    return ("R's default numerical Hessian for the CM.EL model (numDeriv, r = 16) is noise limited on this likelihood, and R's own other settings (hessianCtrl r = 4 and r = 8, hesspack = \"pracma\", "
            "hesspack = \"calculus\") contradict it; the unmatched values of this case are all values of that Hessian. " + "; ".join(parts) + ". "
            "R2 (R fault, not copied) as read by the owner ruling of 16 December 2026: the rule covers a default numerical setting of R whose value R's own alternative settings contradict. "
            "This package takes an accurate Hessian for CM.EL (r = 4, the integral taken to 1e-10) instead of copying R's default; a Hessian asked for through hessianCtrl or hesspack is computed as R computes it. "
            "The record read here is the rerun of 15 December 2026 (commit d85341f4), whose gaps show this package's value from its earlier copy of R's default recipe; the comparison was run again at commit d4133665 (comparison folders py-cmel-16dec/<key>) and every case has the same outcome, the unmatched values now lying within R's own noise instead of on a copy of it." + case_extra)
