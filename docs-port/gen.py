#!/usr/bin/env python3
"""Generate the Sphinx + MyST source tree for the metafor-py (metafor for Python) reference site.

Run with the repo venv python (it has Sphinx and MyST):
    PYTHONPATH=src "/Users/z3437171/Dropbox/Github Local/metafor-py/.venv/bin/python" docs-port/gen.py

What it does
  * imports metafor and reads the real exports (__all__);
  * writes docs-port/source/**.md (one reference page per export, index, home, getting started,
    news, limitations) and docs-port/source/conf.py;
  * for every measured claim, copies the SOURCE LINE verbatim out of the lane reports at generation
    time (so the quote cannot drift from the report) and asserts that the key numbers typed below
    occur in those quoted lines.  A function with no record is written as NOT VERIFIED against R.

It never edits docs/, src/, tests/ or any __init__.py, and it bundles no dataset.
"""
from __future__ import annotations

import contextlib
import datetime
import inspect
import io
import re
import shutil
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parent                                   # the Python worktree
sys.path.insert(0, str(WT / "src"))

PLAN = Path("/Users/z3437171/Dropbox/Github Local/metafor-py/planning/overnight")
SRC = HERE / "source"
REF = SRC / "reference"
R_NEWS = Path(os.environ.get("METAFOR_RNEWS", "/private/tmp/claude-503/-Users-z3437171--claude-spares-spare-wRsNKE/890d0f3e-7962-4f8a-92c7-e3a9b7d4511d/scratchpad/pinned/x/metafor-0031b3ea9d76a38fde69961af957a3fe16f40c1a/NEWS.md"))

import numpy as np  # noqa: E402
import metafor as mp  # noqa: E402
sys.path.insert(0, str(HERE))
import status_policy as SP  # noqa: E402
import extra_pages  # noqa: E402

EXPORTS = list(mp.__all__)

# --------------------------------------------------------------------------------------
# Evidence files.  Short label -> (path, label shown on the site)
# --------------------------------------------------------------------------------------
FILES = {
    "MORNING": (PLAN / "MORNING.md", "project notes (overall summary of the recorded R comparison)"),
    "W2": (PLAN / "W2-REPORT.md", "project notes (univariate-model comparison record)"),
    "W3": (PLAN / "W3-REPORT.md", "project notes (plot comparison record)"),
    "W4": (PLAN / "W4-REPORT.md", "project notes (diagnostics comparison record)"),
    "W5": (PLAN / "W5-REPORT.md", "project notes (multivariate-model comparison record)"),
    "W6": (WT / "PROVENANCE-W6-python.md", "project notes (rma.glmm and utilities comparison record)"),
}
_LINES = {k: v[0].read_text(encoding="utf-8").splitlines() for k, v in FILES.items()}


def find_line(fkey: str, marker: str) -> str:
    hits = [ln for ln in _LINES[fkey] if marker in ln]
    if not hits:
        raise SystemExit(f"EVIDENCE MISSING: {fkey} has no line containing {marker!r}")
    return hits[0].strip()


# --------------------------------------------------------------------------------------
# Measured records.  Every typed number must occur in the quoted source lines ("must").
#   rc   = R reference cases (as the report states them)
#   py   = what the report says for Python
#   gap  = unmatched cases with measured gaps (as the report states them)
#   who  = "re-run by the lead" or "lane report only" (the report's own wording: (me) / (lane))
# --------------------------------------------------------------------------------------
REC: dict[str, dict] = {}


def rec(key, label, rc, py, gap, who, ev, must, note=""):
    REC[key] = dict(label=label, rc=rc, py=py, gap=gap, who=who, ev=ev, must=must, note=note)


M_LEAD = "re-run when the comparison was recorded"
LOOSE: set = set()      # export names whose group has counts that are not reconciled (filled from REC_STATUS)
# extra cautions shown on the reference pages of single names (the records disagree or only a worked example checked them)
NAME_CAVEAT = {
    "hatvalues": "For rma.mv the project's records disagree (the multivariate-model record lists rma.mv hatvalues as not done; the diagnostics reports give 689 pass / 3 fail and a later re-run 692 / 0), so a match with R for rma.mv hatvalues is not established.",
    "ranef": "For rma.mv the project's records disagree about whether ranef works (the multivariate-model record lists it as not done, the diagnostics record counts it in its matched group), so a match with R for rma.mv ranef is not established. Only the rma.uni case is covered by the group count above.",
    "fitstats": "logLik and AIC were checked against R in one worked example only (the REML example on the Examples pages), not in the recorded test reports; in that example the printed block (logLik, deviance, AIC, BIC, AICc) was compared with R as printed text and matches; nobs and df_residual were not checked.",
    "logLik": "logLik was checked against R in one worked example only (the REML example on the Examples pages), not in the recorded test reports. It stays NOT VERIFIED here because the test reports do not name it.",
    "AIC": "AIC was checked against R in one worked example only (the REML example on the Examples pages), not in the recorded test reports. It stays NOT VERIFIED here because the test reports do not name it.",
}
M_LANE = "recorded test report only (not re-run)"

rec("escalc", "escalc (about 40 of 90 measures, plus slab, subset, flip, append)",
    "2491", "2254 pass (W1 escalc suite: 2254 / 0 fail)",
    "RTET agrees to 2e-9 on the same arm64 machine only.",
    M_LEAD, [("MORNING", "| escalc (about 40"), ("MORNING", "| W1 escalc | 2254")],
    ["2491", "2254", "2e-9"],
    "The reports list 2491 R cases and 2254 passes and do not itemise the difference.")
rec("escalc_methods", "escalc methods (W1 escalc methods suite)",
    "not stated in the reports read", "240 pass, 0 fail", "none reported",
    M_LEAD, [("MORNING", "| W1 escalc methods")], ["240"],
    "The report does not say which methods the 240 cases cover.")
rec("helpers", "helpers, conv, fmt, transf",
    "1120", "1121 (W1 helpers suite: 1121 / 0 fail)",
    "conv.fivenum needs absent packages, not verified.",
    M_LEAD, [("MORNING", "| helpers, conv, fmt, transf"), ("MORNING", "| W1 helpers")],
    ["1120", "1121", "conv.fivenum"],
    "The group is reported as a whole; the reports do not give a per-function breakdown. "
    "The pass count (1121) is one above the R case count (1120) and the reports do not explain this.")
rec("rtet", "tetrachoric correlation / conv.2x2 (RTET)",
    "not stated in the reports read", "W1 rtet suite: 3 pass, 0 fail",
    "RTET agrees to 2e-9 on the same arm64 machine only. R on arm64 uses fused multiply-adds; the Python and Julia code mirror them and match R on arm64 only.",
    M_LEAD, [("MORNING", "| W1 rtet"), ("MORNING", "The tetrachoric and `conv_2x2`")],
    ["3 / 0", "arm64"])
rec("reshape", "reshape (to.long, to.wide, to.table, rcalc, bldiag)",
    "978", "979 (me)", "none", M_LEAD,
    [("MORNING", "| reshape (to.long"), ("MORNING", "| W1 reshape")], ["978", "979"],
    "The pass count (979) is one above the R case count (978) and the reports do not explain this.")
rec("uni", "rma.uni and rma.ls",
    "409", "401",
    "ls-norm flat likelihood (alpha2 -37.2 vs R -24.2, rel 0.54); measure=GEN (R reads a yi attribute JSON cannot carry); ls link=identity, optbeta, randhet not implemented.",
    M_LEAD, [("W2", "| rma.uni, rma.ls | 409"), ("MORNING", "| rma.uni, rma.ls | 409")],
    ["409", "401", "0.54"])
rec("methods", "result methods (predict, confint, anova, coef, vcov, fitstats, ranef, blup, residuals, weights, influence)",
    "1295", "1293",
    "confint for ls ML/REML: R stops at search window edges or another local optimum (alpha.1 upper 2.3535 vs 2.3114, rel 1.8e-2).",
    M_LEAD, [("W2", "| methods (predict, confint"), ("MORNING", "| methods: predict, confint")],
    ["1295", "1293", "1.8e-2"])
rec("mhpeto", "rma.mh, rma.peto and their methods", "137", "137", "none", M_LEAD,
    [("W2", "| rma.mh, rma.peto and methods"), ("MORNING", "| rma.mh, rma.peto and methods")], ["137"])
rec("print", "print and summary texts", "520", "482",
    "Python 38 not matched (mostly ls and confint ls texts).",
    M_LEAD, [("W2", "| print/summary texts"), ("MORNING", "| print and summary texts")],
    ["520", "482", "38"],
    "Not covered (MORNING.md section 9): print and summary text for rma.mv, matreg, robust, selmodel, trimfill.")

PLOT_NOTE = ("Rendering is a re-draw, not a pixel copy (W3 report): the figure data and shapes were compared as recorded "
             "graphics primitives, not as pixels.")
_W3_RE = ("W3", "Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.")


def plot(key, label, marker, rc, py, gap, must):
    rec(key, label, rc, py, gap, "lane report only (W3 re-ran its own suites; the lead did not)",
        [("W3", marker), _W3_RE], must, PLOT_NOTE)


plot("p_radial", "radial (uni, mh, peto; mods = R error)", "| radial (uni, mh, peto", "9", "9", "none", ["| 9 | 9 |"])
plot("p_labbe", "labbe", "| labbe |", "7", "7", "none", ["| 7 | 7 |"])
plot("p_baujat", "baujat", "| baujat |", "8", "8", "none", ["| 8 | 8 |"])
plot("p_llplot", "llplot (GEN, OR; PETO/RR/RD = R errors)", "| llplot (GEN", "7", "5",
     "llplot.OR: Py 3.3e-10 rel; llplot.OR.scale: Py 1.9e-10. R's BiasedUrn dFNCHypergeo rounding; both implementations agree with 40-digit mpmath to 1e-15.",
     ["| 7 | 5 |", "3.3e-10", "1.9e-10"])
plot("p_qqnorm", "qqnorm (envelope=FALSE)", "| qqnorm (envelope", "8", "8", "envelope=TRUE not implemented (R RNG).", ["| 8 | 8 |"])
plot("p_regplot", "regplot", "| regplot |", "8", "8", "none", ["| 8 | 8 |"])
plot("p_addpoly", "addpoly (default, rma, predict)", "| addpoly (default", "6", "6", "dist/preddist not implemented.", ["| 6 | 6 |"])
plot("p_plotrma", "plot.rma.uni / mh / peto", "| plot.rma.uni/mh/peto", "6", "6", "qqplot panel only in Python.", ["| 6 | 6 |"])
plot("p_infl", "plot.infl.rma.uni", "| plot.infl.rma.uni", "6", "6", "none stated for Python (the Julia label note is Julia-only).", ["| 6 | 6 |"])
plot("p_gosh", "gosh + plot.gosh", "| gosh + plot.gosh", "7", "7",
     "Python refit H2 differs from R for 36 of 511 DL subsets (R uses Q/(k-1)); random subsets, mods pairs layout not implemented. The 7 of 7 count and this recorded difference are not reconciled in the reports.", ["| 7 | 7 |", "36 of 511"])
plot("p_cumul", "cumul data, plot.cumul, forest.cumul", "| cumul data, plot.cumul", "12", "12",
     "none stated (cumul is W4's; W3 wrote private copies).", ["| 12 | 12 |"])
plot("p_profile", "plot.profile", "| plot.profile", "2", "2", "These 2 cases cover the plotting step only. The profile calculation that feeds the plot is counted separately under profile (30 of 30 cases there), and that record lists profile plots as NOT VERIFIED. So the plotting step matched R in 2 of 2 recorded cases, and the plot as a whole is not verified.", ["| 2 | 2 |"])
plot("p_forest", "forest.rma, forest.default", "| forest.rma, forest.default", "35", "34",
     "forest.mods2: R's own fit error (cond ~5e5), Py 1.0e-10 abs; the report says both Python and Julia are closer to the exact value than R, but no exact value or calculation is shown here, so that claim is unchecked on this site. forest.default has no separate comparison on record.", ["| 35 | 34 |", "1.0e-10"])
plot("p_funnel", "funnel.rma / funnel.default", "| funnel.rma/default", "28", "28",
     "funnel.mv only matches with R's sigma2 (0.313243533, not the REML optimum) held fixed; free fit differs 2.5e-8. So 28 of 28 does not mean every option matched R without that setting, and the free-fit difference (2.5e-8) is above 1e-10.", ["| 28 | 28 |", "2.5e-8"])

rec("influence", "influence family (rma.uni, mh, peto, mv): hatvalues, weights, rstandard, rstudent, influence, cooks.distance, dfbetas, leave1out, cumul",
    "446 (group total)", "recorded as 'all' (W4 report). MORNING.md: 'all (689 pass, 3 digits failures in my run)'. W4 re-run: 692 / 0. These pass counts are larger than the 446 R cases and are not reconciled with them; 'all' also sits beside the listed gaps, so read it as 'recorded as matching', not as a verified match.",
    "rma.mv reestimate=TRUE needs rtol 1e-4 (gap 2.7e-5). cumul ci.ub about 1.7e-9 with the badly conditioned year moderator (W4 follow-up, not reproduced since). W4 gaps on W2's oracle: influence ids for a subset fit (got 1,2,3 want 1,3,4) and no print method for leave1out results (that last item is older than the leave1out Example page, which prints the main table with print() and reproduces R's printed text; the group has no recorded tolerance, and the worked example's largest difference, 4.26e-13, is for that one example only).",
    "re-run by the lead and by W4 (the two reports differ slightly: 689 pass / 3 fail vs 692 / 0)",
    [("W4", "| influence family rma.uni"), ("MORNING", "| influence family (rma.uni, mh, peto, mv)")],
    ["446", "689", "2.7e-5"],
    "Python now exposes W4's influence generics at top level (W2-REPORT.md follow-up, 2026-11-27). "
    "The group label includes rma.mv, but the project's records disagree about rma.mv hatvalues and ranef (one report 689 pass / 3 fail, a later re-run 692 / 0), so a match with R for the rma.mv part is not established. "
    "No tolerance is recorded for cumul alone and the group has no cumul-only case count; its earlier ci.ub gap of about 1.7e-9 is above the 1e-10 default.")
rec("bias", "publication-bias and diagnostic tests (trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif)",
    "603 (51 are R errors)", "603", "none for Python.", M_LEAD,
    [("W4", "| trimfill, regtest, ranktest"), ("MORNING", "| bias: trimfill")], ["603"],
    "vif(sim) and vif(reestimate) on rma.mv are listed under NOT VERIFIED in the W4 report.")
rec("robust", "robust (rma.uni and rma.mv, including clubSandwich CR2 + Satterthwaite)",
    "192 (9 R errors)", "191 (lane report). Suite: 385 pass under SciPy 1.18; 341 pass / 44 fail (about 1.4e-10 vs a 1e-10 tolerance) under SciPy 1.16.",
    "M_assmod/CS/vcov=CR3: R errors on rcond 1.25e-16, Python gets 2.9e-16 (rounding tie on a singular matrix).",
    "lane report for the case count; the suite counts were re-run",
    [("W4", "| robust rma.uni + rma.mv"), ("MORNING", "| W4 robust"), ("MORNING", "| robust (incl. clubSandwich")],
    ["192", "191", "385", "341"])
rec("profile", "profile.rma.uni, profile.rma.mv", "30", "30", "mv override rtol 1e-5 (ll gap 1.3e-6).", M_LEAD,
    [("W4", "| profile.rma.uni, profile.rma.mv")], ["30", "1.3e-6"],
    "NOT VERIFIED (W4 report): profile options pred/blup/time and plots.")
rec("selmodel", "selmodel.rma.uni, all 17 BFGS types", "212 (35 R errors)", "208",
    "The 4 R cases not matched use optimisers that are not implemented (Nelder-Mead, nlminb, stepcon; Rsolnp/nloptr). The 4 counts cases, not optimisers.", M_LEAD,
    [("W4", "| selmodel.rma.uni, all 17")], ["212", "208"],
    "NOT VERIFIED (W4 report): confint.rma.uni.selmodel.")
rec("permutest", "permutest.rma.uni (exact, random, permci)", "50", "50", "none recorded for the 50 cases", M_LEAD,
    [("W4", "| permutest.rma.uni (exact")], ["50"],
    "Random numbers: the random version uses the code's own copy of R's generator (set.seed, Mersenne-Twister, sample), so the same seed gives R's permutations; "
    "only if you pass rng= does it use NumPy's generator, and then the draws do not match R's. The report counts the random case among the 50 matched cases.")
rec("permutest_ls", "permutest.rma.ls", "22", "18",
    "LSA6 x4: rma.ls refits fail at different permutations (W2 rma.ls); p-values differ up to 14%.",
    "lane report only", [("W4", "| permutest.rma.ls |")], ["22", "18", "14%"])
rec("profile_ls", "profile.rma.ls", "16", "14",
    "W2 rma.ls optimum worse at extreme alpha (the ll figures -70.2 vs R -22.5 quoted in the report are Julia's); LS_fix, LS_mods.",
    "lane report only", [("W4", "| profile.rma.ls |")], ["16", "14"])
rec("profile_sel", "profile.rma.uni.selmodel", "17", "17", "none", "lane report only",
    [("W4", "| profile.rma.uni.selmodel")], ["17"])
rec("mv_ll", "rma_mv: likelihood at R's estimates (rtol 1e-8)", "96 (Python)", "96 of 96 (1 override: two-UN-HCS QM 3.7e-7)",
    "two-UN-HCS QM 3.7e-7 (Python, overridden). The 96 of 96 counts this case as a match only through the override: its difference (3.7e-7) is above the stated rtol of 1e-8, so against the stated tolerance it is 95 matching and 1 with a measured gap.", "lane report only",
    [("W5", "| rma_mv, likelihood at R's estimates")], ["96 of 96", "3.7e-7"])
rec("mv_fit", "rma_mv: full fits (struct, test, dfs, R, sparse, cvvc, fixed)", "101 without R error", "99 of 101",
    "R's nlminb stops short: about 1e-6 to 1e-4 relative in p-values and tau2 (163 per-case overrides in tests/port/data/w5_mv_tol_overrides.json). sp-SPGAU: R stops on a flat spot, Python reaches a better optimum, so it does not reproduce R. two-UN-HCS: R's near-singular fit differs from Python's. sp-SPLIN: R's nlminb fails, Python returns a fit.",
    "lane report only",
    [("W5", "| rma_mv, full fits"), ("W5", "- sp-SPGAU"), ("W5", "- two-UN-HCS"), ("W5", "- sp-SPLIN"), ("W5", "- Overrides: Python 163")],
    ["101", "99 of 101", "163"],
    "The report says 99 of 101 matched, but its gap text names three structures that differ (sp-SPGAU, two-UN-HCS, sp-SPLIN) and ucminf among the R-error cases, so the counts are not reconciled. "
    "The 163 override entries are entries in a tolerance file; the report does not say how they relate to the 101 cases. "
    "The reports record that the nlminb (nlminb's own optimiser) library is not ported; the user accepted the documented gaps for now (W5-REPORT.md).")
rec("mv_err", "rma_mv: R errors reproduced as errors", "11 (7 need missing R packages, skipped)", "2 of 4",
    "ucminf (both ports), sp-SPLIN (Python only).", "lane report only",
    [("W5", "| rma_mv, R errors reproduced")], ["2 of 4", "ucminf"])
rec("vcalc", "vcalc (matrix/list rho, nearpd, sparse, rvars, time/grp)", "32", "32 of 32 (1e-10)", "none", "lane report only",
    [("W5", "| vcalc (matrix/list rho")], ["32 of 32"])
rec("matreg", "matreg (n and V branches, cov, means, ztor, nearpd, formula)", "23", "23 of 23 (1e-10)",
    "none; print/summary/confint/predict NOT VERIFIED (not ported).", "lane report only",
    [("W5", "| matreg (n and V branches")], ["23 of 23"])
rec("glmm_fit", "rma_glmm fits", "334 scored (336 listed; 2 of the 336 not run in the W6 provenance table)",
    "136 of the 334 scored cases within 1e-4 (lane). The other 198 are above 1e-4: they are recorded as measured gaps and guarded by a known-gaps file, not as matches.",
    "glmerCtrl maxfun UM.FS pval gap 0.73; CM.EL QE.Wld 0.39, and 1.6e14 on bobyqa and nlm FE; scaleX FALSE CM.AL vb 1.02; IRR hart cor pval relative gap 35 (35 means a 3500% relative difference from R's value); UM.RS se relative gap up to 0.10 (10%). The 336 cases are those listed; 334 were scored. These are Python-only gaps (MORNING.md section 5).",
    "lane report only", [("MORNING", "| rma_glmm fits"), ("W6", "| rma.glmm total"), ("MORNING", "- Python rma_glmm: glmerCtrl"),
                         ("MORNING", "- Python rma_glmm UM.RS")],
    ["336", "136", "198", "0.73", "0.10"])
rec("glmm_meth", "methods of rma_glmm", "677", "677 within 1e-4 (lane)", "none", "lane report only",
    [("W6", "| methods of rma.glmm"), ("MORNING", "| rma_glmm methods")], ["677"])
rec("util_opt", "getmfopt / setmfopt and option effects", "61 (getmfopt / setmfopt); 11 (option effects)",
    "58 of 61 pass, 3 not run; option effects 11 of 11", "none among the cases run", "lane report (W6 provenance); MORNING.md quotes '7 pass, 0 fail (me)' for the utilities suite",
    [("W6", "| getmfopt / setmfopt"), ("W6", "| option effects"), ("MORNING", "| utilities (getmfopt")], ["61", "58", "11"])
rec("emm", "emmprep", "27 listed (the report does not say whether the 8 not implemented are among them, so the total number of cases is not stated)", "27 within 1e-4; 8 not implemented",
    "emmprep joint tests and contrasts not covered (MORNING.md section 9).", "lane report only",
    [("W6", "| emmprep |"), ("MORNING", "| utilities (getmfopt")], ["27", "8 not ported"],
    "The report gives 27 cases within 1e-4 and 8 not implemented; the Julia report counts 257 cases for the whole utilities group, so the two case counts cannot be compared.")
rec("reporter", "reporter (R Markdown text and error messages)", "11 (Rmd text, line by line); 13 (error messages)",
    "11 of 11 and 13 of 13", "reporter to PDF needs pdflatex and is not verified.", "lane report only",
    [("W6", "| reporter Rmd text"), ("W6", "| reporter error messages"), ("MORNING", "| utilities (getmfopt")], ["11", "13", "pdflatex"])

# Verify the typed tokens occur in the quoted source lines (integrity check; failing stops the build).
for _k, _r in REC.items():
    blob = "\n".join(find_line(f, m) for f, m in _r["ev"])
    for tok in _r["must"]:
        if tok not in blob:
            raise SystemExit(f"TOKEN {tok!r} for record {_k!r} is not in its quoted evidence lines")


# --------------------------------------------------------------------------------------
# Structured counts per record: (R cases, passes, tolerance, gaps listed, extra reason the reports disagree).
# Every number must occur in the quoted evidence lines or in the record's own text; the label of EVERY page is derived from these by status_policy.policy().
# --------------------------------------------------------------------------------------
_NAMED_MV = ["sp-SPGAU", "two-UN-HCS", "sp-SPLIN"]
STRUCT: dict[str, dict] = {
    "escalc": dict(cases=2491, passes=2254, tol=None, gaps=True, unrec=lambda c, p: f"{p} passes with 0 failures are recorded against {c} R cases, so {c - p} R cases are not accounted for"),
    "escalc_methods": dict(cases=None, passes=240, tol=None, gaps=False),
    "helpers": dict(cases=1120, passes=1121, tol=None, gaps=True),
    "rtet": dict(cases=None, passes=3, tol=None, gaps=True),
    "reshape": dict(cases=978, passes=979, tol=None, gaps=False),
    "uni": dict(cases=409, passes=401, tol=None, gaps=True),
    "methods": dict(cases=1295, passes=1293, tol=None, gaps=True),
    "mhpeto": dict(cases=137, passes=137, tol=None, gaps=False),
    "print": dict(cases=520, passes=482, tol=None, gaps=True),
    "p_radial": dict(cases=9, passes=9, tol=None, gaps=False),
    "p_labbe": dict(cases=7, passes=7, tol=None, gaps=False),
    "p_baujat": dict(cases=8, passes=8, tol=None, gaps=False),
    "p_llplot": dict(cases=7, passes=5, tol=None, gaps=True),
    "p_qqnorm": dict(cases=8, passes=8, tol=None, gaps=True),
    "p_regplot": dict(cases=8, passes=8, tol=None, gaps=False),
    "p_addpoly": dict(cases=6, passes=6, tol=None, gaps=True),
    "p_plotrma": dict(cases=6, passes=6, tol=None, gaps=True),
    "p_infl": dict(cases=6, passes=6, tol=None, gaps=False),
    "p_gosh": dict(cases=7, passes=7, tol=None, gaps=True, unrec=lambda c, p: f"{p} of {c} cases are recorded as matching, yet the same record lists a difference from R in 36 of 511 DL subsets"),
    "p_cumul": dict(cases=12, passes=12, tol=None, gaps=False),
    "p_profile": dict(cases=2, passes=2, tol=None, gaps=True),
    "p_forest": dict(cases=35, passes=34, tol=None, gaps=True),
    "p_funnel": dict(cases=28, passes=28, tol=None, gaps=True),
    "influence": dict(cases=446, passes=689, tol=None, gaps=True, unrec=lambda c, p: f"the reports give {p} and 692 passes for the same group, against {c} R cases"),
    "bias": dict(cases=603, passes=603, tol=None, gaps=False),
    "robust": dict(cases=192, passes=191, tol="1e-10", gaps=True),
    "profile": dict(cases=30, passes=30, tol=None, gaps=True),
    "selmodel": dict(cases=212, passes=208, tol=None, gaps=True),
    "permutest": dict(cases=50, passes=50, tol=None, gaps=False),
    "permutest_ls": dict(cases=22, passes=18, tol=None, gaps=True),
    "profile_ls": dict(cases=16, passes=14, tol=None, gaps=True),
    "profile_sel": dict(cases=17, passes=17, tol=None, gaps=False),
    "mv_ll": dict(cases=96, passes=96, tol="1e-8", gaps=True),
    "mv_fit": dict(cases=101, passes=99, tol=None, gaps=True,
                   unrec=lambda c, p: f"{c - p} of {c} cases are unmatched, but the gap text names {len(_NAMED_MV)} structures that differ ({', '.join(_NAMED_MV)}) plus ucminf"),
    "mv_err": dict(cases=4, passes=2, tol=None, gaps=True),
    "vcalc": dict(cases=32, passes=32, tol="1e-10", gaps=False),
    "matreg": dict(cases=23, passes=23, tol="1e-10", gaps=True),
    "glmm_fit": dict(cases=334, passes=136, tol="1e-4", gaps=True),
    "glmm_meth": dict(cases=677, passes=677, tol="1e-4", gaps=False),
    "util_opt": dict(cases=61, passes=58, tol=None, gaps=True),
    "emm": dict(cases=None, passes=27, tol="1e-4", gaps=True,
                unrec=lambda c, p: f"{p} cases within 1e-4 and 8 not implemented are recorded, but the total number of cases is not stated"),
    "reporter": dict(cases=24, passes=24, tol=None, gaps=True),
}
REC_STATUS: dict[str, tuple] = {}
for _k, _st in STRUCT.items():
    _blob = "\n".join(find_line(f, m) for f, m in REC[_k]["ev"]) + " " + REC[_k]["py"] + " " + REC[_k]["rc"]
    for _fld in ("cases", "passes"):
        _v = _st[_fld]
        if _v is not None and str(_v) not in _blob and _k not in ("mv_err", "reporter"):
            raise SystemExit(f"STRUCT {_k}.{_fld}={_v} is not in the record's evidence or text")
    if _st["tol"] and _st["tol"] not in _blob:
        raise SystemExit(f"STRUCT {_k}.tol={_st['tol']} is not in the record's evidence or text")
    _u = _st.get("unrec")
    REC_STATUS[_k] = SP.policy(_st["cases"], _st["passes"], _st["tol"], _st["gaps"], _u(_st["cases"], _st["passes"]) if _u else None)
assert set(STRUCT) == set(REC), set(STRUCT) ^ set(REC)


def unreconciled(k: str) -> str:
    """The standard 'counts not reconciled' sentence for record k, or '' when its counts agree."""
    return next((x for x in REC_STATUS[k][1] if x.startswith(SP.NOT_RECONCILED)), "")


def py_display(k: str) -> str:
    """The Python result of record k; a pass count that is not reconciled is never shown as a match count."""
    r = REC[k]
    base = f'{r["py"]} ({r["who"]})'
    return f"Recorded in the report (not a match count): {base}" if unreconciled(k) else base



# Where looser-than-default tolerances were accepted: ONE list, used on the Verification and Limitations pages (replaces any blanket "not loosened" claim).
TOL_FAMILIES = [
    ("selmodel", "1e-7 for beta and tau2, 1e-6 for delta and 1e-5 for Hessian-derived quantities, with 19 per-case overrides", [("W4", "selmodel beta/tau2 1e-7")], ["1e-7", "1e-6", "1e-5", "19"]),
    ("profile for rma.mv", "rtol 1e-5", [("W4", "selmodel beta/tau2 1e-7")], ["profile mv 1e-5"]),
    ("rma_mv full fits", "163 per-case override entries, almost all between 1e-6 and 1e-4 relative", [("W5", "- Overrides: Python 163")], ["163", "1e-6 to 1e-4"]),
    ("rma_mv likelihood (two-UN-HCS QM)", "3.7e-7 against the stated 1e-8", [("W5", "| rma_mv, likelihood at R's estimates")], ["3.7e-7", "1e-8"]),
    ("rma_glmm fits", "1e-4", [("MORNING", "| rma_glmm fits")], ["1e-4"]),
    ("tetrachoric correlation (RTET)", "2e-9, on Apple-silicon Macs only", [("MORNING", "| escalc (about 40"), ("MORNING", "The tetrachoric and `conv_2x2`")], ["2e-9", "arm64"]),
]
for _n, _t, _ev, _must in TOL_FAMILIES:
    _blob = "\n".join(find_line(f, m) for f, m in _ev)
    for _tok in _must:
        if _tok not in _blob:
            raise SystemExit(f"TOL_FAMILIES {_n!r}: token {_tok!r} not in its evidence line")
TOL_TEXT = "; ".join(f"{n}: {t}" for n, t, _e, _m in TOL_FAMILIES)

# --------------------------------------------------------------------------------------
# Sections and R counterparts.  ONE mapping for both sites: shared/pkgdown-0031b3e.json (sections and Rd resolution, from the
# pinned R metafor _pkgdown.yml) and shared/name-map.json (name -> R names, Rd page, section).  Both are built by
# shared/build_shared.py and are byte-identical in the Julia worktree.  This file only chooses which evidence records
# belong to which export (the put() calls below); the section argument of put() is kept as documentation and is NOT used.
# --------------------------------------------------------------------------------------
SHARED = HERE / "shared"
PKG = json.loads((SHARED / "pkgdown-0031b3e.json").read_text(encoding="utf-8"))
NAMEMAP = json.loads((SHARED / "name-map.json").read_text(encoding="utf-8"))["names"]
SECTIONS = [s["title"] for s in PKG["sections"]]
SECTION_DESC = {s["title"]: s["desc"] for s in PKG["sections"]}
FINAL_SECTION = "Python-side types and helpers"
FINAL_DESC = ("Exported names with no R function of the same name: result containers, array and frame helpers, "
              "constants and build helpers of metafor for Python.")
S_ES, S_FIT, S_PLOT, S_PUB, S_INF, S_DIAG, S_PRINT, S_EXT, S_CONV, S_OTH = SECTIONS[1:11]
if sorted(set(EXPORTS)) != sorted(set(NAMEMAP) & set(EXPORTS)) or any(not NAMEMAP[n]["in_py"] for n in EXPORTS):
    raise SystemExit("shared/name-map.json is stale for the Python exports; run shared/build_shared.py")
if (SHARED / "exports-py.txt").read_text().split() != EXPORTS:
    raise SystemExit("shared/exports-py.txt differs from __all__; run shared/build_shared.py")


def section_of(name):
    return NAMEMAP[name]["section"] or FINAL_SECTION


ASSIGN: dict[str, tuple[str, list[str], str | None]] = {}   # name -> (section, record keys, R name override)


def put(section, names, recs=(), rname=None):
    for n in names.split():
        if n in ASSIGN:
            raise SystemExit(f"duplicate assignment {n}")
        ASSIGN[n] = (section_of(n), list(recs), rname)


# Effect sizes, transformations, data prep
put(S_ES, "escalc", ["escalc"], "escalc")
put(S_ES, "summary_escalc aggregate_escalc head_escalc cbind_escalc rbind_escalc getitem_escalc dollar_assign_escalc", ["escalc_methods"])
put(S_ES, "Escalc escalc_info new_escalc copy_escalc register_escalc_methods unregister_escalc_methods default_digits")
put(S_ES, " ".join(n for n in EXPORTS if n.startswith("transf_")), ["helpers"])
put(S_ES, "conv_delta conv_wald", ["helpers"])
put(S_ES, "conv_2x2", ["helpers", "rtet"])
put(S_ES, "conv_fivenum")
put(S_ES, "to_long to_wide to_table rcalc blsplit bldiag", ["reshape"])
put(S_ES, "vcalc", ["vcalc"])
# Model fitting
put(S_FIT, "rma rma_uni", ["uni", "print"])
put(S_FIT, "rma_mh rma_peto", ["mhpeto"])
put(S_FIT, "rma_mv", ["mv_ll", "mv_fit", "mv_err"])
put(S_FIT, "rma_glmm", ["glmm_fit", "glmm_meth"])
put(S_FIT, "matreg", ["matreg"])
put(S_FIT, "RmaUni RmaLs RmaMv RmaMh RmaPeto RmaGlmm ListRma Matreg")
# Plots
put(S_PLOT, "forest", ["p_forest"])
put(S_PLOT, "funnel", ["p_funnel"])
put(S_PLOT, "radial", ["p_radial"])
put(S_PLOT, "labbe", ["p_labbe"])
put(S_PLOT, "baujat", ["p_baujat"])
put(S_PLOT, "llplot", ["p_llplot"])
put(S_PLOT, "qqnorm", ["p_qqnorm"])
put(S_PLOT, "regplot", ["p_regplot"])
put(S_PLOT, "addpoly", ["p_addpoly"])
put(S_PLOT, "gosh plot_gosh", ["p_gosh"])
put(S_PLOT, "plot_rma", ["p_plotrma"])
put(S_PLOT, "plot_infl", ["p_infl"])
put(S_PLOT, "plot_cumul", ["p_cumul"])
put(S_PLOT, "plot_profile", ["p_profile"])
# Publication bias
put(S_PUB, "trimfill regtest ranktest fsn tes", ["bias"])
put(S_PUB, "selmodel", ["selmodel"])
# Inference
put(S_INF, "anova confint predict blup ranef", ["methods"])
put(S_INF, "permutest", ["permutest"])
put(S_INF, "permutest_ls", ["permutest_ls"])
put(S_INF, "robust", ["robust"])
# Diagnostics
put(S_DIAG, "influence hatvalues rstandard rstudent cooks_distance dfbetas leave1out cumul", ["influence"])
put(S_DIAG, "hc hettest vif", ["bias"])
put(S_DIAG, "profile", ["profile"])
put(S_DIAG, "profile_rma_ls", ["profile_ls"])
put(S_DIAG, "profile_selmodel", ["profile_sel"])
# Print
put(S_PRINT, "print_escalc format_escalc", ["escalc_methods"])
# Extractors
put(S_EXT, "coef vcov residuals fitstats weights", ["methods"])
put(S_EXT, "fitted logLik deviance AIC BIC nobs df_residual model_matrix")
# Convenience
put(S_CONV, "fmtp fmtp2 fmtt fmtx replmiss dfround", ["helpers"])
put(S_CONV, "getmfopt setmfopt", ["util_opt"])
put(S_CONV, "emmprep", ["emm"])
put(S_CONV, "reporter", ["reporter"])
put(S_CONV, "reporter_rmd get_digits space_on load_metadat list_metadat EmmGrid")
# Other: Python-only containers and constants
put(S_OTH, "NA IMPLEMENTED AttrArray NamedVector RDataFrame RStrVec RFactor RMatrix RFrame Factor RArray RSparse RList NamedVec")

_missing = [n for n in EXPORTS if n not in ASSIGN]
_extra = [n for n in ASSIGN if n not in EXPORTS]
if _missing or _extra:
    raise SystemExit(f"assignment mismatch: missing={_missing} extra={_extra}")

# --------------------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------------------
def fence(text: str, lang: str = "text") -> str:
    ticks = "```"
    while ticks in text:
        ticks += "`"
    return f"{ticks}{lang}\n{text.rstrip()}\n{ticks}"


def cell(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


_stems: dict[str, str] = {}
_lower_count: dict[str, int] = {}
for _n in EXPORTS:
    _lower_count[_n.lower()] = _lower_count.get(_n.lower(), 0) + 1
for _n in EXPORTS:
    _stems[_n] = _n if (_lower_count[_n.lower()] == 1 or _n == _n.lower()) else _n + "-class"
if len(set(s.lower() for s in _stems.values())) != len(EXPORTS):
    raise SystemExit("file stem collision on a case-insensitive filesystem")


def signature_block(name: str, obj) -> str:
    if inspect.isclass(obj):
        try:
            sig = str(inspect.signature(obj))
            return f"class {name}{sig}"
        except (TypeError, ValueError):
            bases = ", ".join(b.__name__ for b in obj.__bases__)
            return f"class {name}({bases})"
    if callable(obj):
        try:
            return f"def {name}{inspect.signature(obj)}"
        except (TypeError, ValueError):
            return f"{name}  # callable, no introspectable signature"
    r = repr(obj)
    return f"{name} = {r[:300]}{'...' if len(r) > 300 else ''}  # {type(obj).__name__}"


def own_doc(obj) -> tuple[str, bool]:
    """Return the object's OWN docstring; a builtin base-class docstring (dict, float64, set) does not count."""
    d = getattr(obj, "__doc__", None)
    if inspect.isclass(obj):
        d = obj.__dict__.get("__doc__")
    elif not (inspect.isfunction(obj) or inspect.ismethod(obj) or callable(obj)):
        d = None                                      # constants (NA, IMPLEMENTED): docstring is the type's
    if inspect.isclass(obj) and obj.__module__ == "builtins":
        d = None
    if d is None or not inspect.cleandoc(d).strip():
        return "", False
    return inspect.cleandoc(d), True


def source_module(obj) -> str:
    m = getattr(obj, "__module__", "")
    return m if m else "metafor"


def evidence_block(r: dict) -> str:
    out = []
    for fkey, marker in r["ev"]:
        line = find_line(fkey, marker)
        out.append(f"{FILES[fkey][1]}:\n{line}")
    return fence("\n\n".join(out))


import html as _html


def esc(s) -> str:
    return _html.escape(str(s), quote=True)


def doc_html(doc: str) -> str:
    """Docstring (plain RST-ish text) as paragraphs; ``x``, :role:`x` and `x` become <code>."""
    out = []
    for para in re.split(r"\n\s*\n", inspect.cleandoc(doc)):
        t = esc(" ".join(para.split()))
        t = re.sub(r":[a-z]+:(?:&#x27;|`)?`([^`]+)`", r"<code>\1</code>", t)
        t = re.sub(r"``([^`]+)``", r"<code>\1</code>", t)
        out.append(f"<p>{t}</p>")
    return '<div class="docstring">' + "".join(out) + "</div>"


def raw(h: str) -> str:
    """A raw HTML block for MyST."""
    assert "```" not in h
    return "```{raw} html\n" + h.strip("\n") + "\n```\n"


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower())


STATUS_LABEL = {"none": SP.DISPLAY["nv"]}
TIER: dict[str, dict] = {}      # export name -> dict(head, label, css, text): ONE wording per name, used on the reference page, the index, the Verification page and the Compared with R page
_FINAL: dict = {}
_ENTRY_KEY = {"measured": "measured", "measured with gaps": "gaps", "recorded as matching": "recorded", "not verified": "nv", "not applicable": "na"}


def final_labels() -> dict:
    """The ONE label per evidence group, per export name and per Compared-with-R entry.

    Groups that share an export name are one group; an entry that points at an export name joins that name's group; the label of the whole
    group is the weakest label any member has (status_policy.weakest).  So one function can never carry two labels on different pages.
    Entries that are 'not verified' or 'not applicable' on their own stay as they are and are not merged (the reference page then says so)."""
    if _FINAL:
        return _FINAL
    items = extra_pages.load_comparison(HERE)
    par: dict = {}

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    def union(a, b):
        par[find(a)] = find(b)

    for k in REC:
        par[("k", k)] = ("k", k)
    for i in range(len(items)):
        par[("e", i)] = ("e", i)
    for _n, (_sec, keys, _r) in ASSIGN.items():
        for k in keys[1:]:
            union(("k", keys[0]), ("k", k))
    ekey, etg = {}, {}
    for i, (_f, e) in enumerate(items):
        ekey[i] = _ENTRY_KEY[extra_pages.eff(e)[0]]
        etg[i] = extra_pages.ref_targets(e, EXPORTS, NAMEMAP)
        if ekey[i] in ("nv", "na"):
            continue
        for n in etg[i]:
            if ASSIGN[n][1]:
                union(("e", i), ("k", ASSIGN[n][1][0]))
    base = {("k", k): REC_STATUS[k][0] for k in REC}
    base.update({("e", i): ekey[i] for i in ekey if ekey[i] not in ("nv", "na")})
    members: dict = {}
    for x in base:
        members.setdefault(find(x), []).append(x)
    comp = {r: SP.weakest(base[x] for x in xs) for r, xs in members.items()}
    key_label = {k: comp[find(("k", k))] for k in REC}
    ent_label = {}
    for i, (f, e) in enumerate(items):
        ent_label[(f, e["r_name"])] = ekey[i] if ekey[i] in ("nv", "na") else comp[find(("e", i))]
    why: dict = {}
    for r, xs in members.items():
        for x in xs:
            if x[0] != "k":
                continue
            own = base[x]
            notes = []
            for y in xs:
                if y != x and SP.ORDER[base[y]] < SP.ORDER[own]:
                    if y[0] == "e":
                        notes.append(f"the Compared with R entry for {items[y[1]][1]['r_name'].split(' (')[0]} records \"{SP.DISPLAY[base[y]]}\"")
                    else:
                        notes.append(f"the group \"{REC[y[1]]['label']}\", which shares an exported name with it, records \"{SP.DISPLAY[base[y]]}\"")
            why[x[1]] = notes
    ent_by_name: dict = {}
    for i, (f, e) in enumerate(items):
        for n in etg[i]:
            ent_by_name.setdefault(n, []).append((e["r_name"], ekey[i]))
    _FINAL.update(key=key_label, entry=ent_label, why=why, ent_by_name=ent_by_name)
    return _FINAL


def entry_label_for(fstem: str, e: dict) -> str:
    """Hook for extra_pages: the final label key of a Compared-with-R entry."""
    return final_labels()["entry"][(fstem, e["r_name"])]


extra_pages.ENTRY_LABEL = entry_label_for


def name_label(name: str) -> str:
    keys = ASSIGN[name][1]
    return final_labels()["key"][keys[0]] if keys else "nv"


_BASE_OK = "The function's group has a recorded comparison against R metafor 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found."


def compute_tier(name: str, keys: list) -> dict:
    if not keys:
        return dict(head="NOT VERIFIED against R.", label=SP.DISPLAY["nv"], css="nv", text="", key="nv")
    fl = final_labels()
    lab = name_label(name)
    reasons: list[str] = []
    for k in keys:
        for x in REC_STATUS[k][1]:
            if x not in reasons:
                reasons.append(x)
    reasons += [x for x in fl["why"][keys[0]] if x not in reasons]
    standard = [x for x in reasons if x.startswith(SP.NOT_RECONCILED)]
    other = [x for x in reasons if not x.startswith(SP.NOT_RECONCILED)]
    text = _BASE_OK
    if "glmm_fit" in keys:
        st = STRUCT["glmm_fit"]
        text += (f" Only {st['passes']} of the {st['cases']} scored cases ({100 * st['passes'] / st['cases']:.0f}%) are within {st['tol']} of R; the other "
                 f"{st['cases'] - st['passes']} are recorded gaps, some very large (see the gap line below). Do not read this as a general match with R.")
    if "p_profile" in keys:
        text += " The recorded cases cover the plotting step only; the profile calculation that feeds the plot is NOT VERIFIED, so the plot as a whole is not verified."
    if lab != "measured":
        text += " Why the label is not plain Measured: " + "; ".join(x for x in other) + "." if other else ""
    if standard:
        text += " " + " ".join(standard)
    if any(l == "nv" for _r, l in fl["ent_by_name"].get(name, [])):
        text += " Some related entries on the Compared with R page have no comparison on record."
    if name in NAME_CAVEAT:
        text += " For this name the record has a limit, stated in the caution below."
    return dict(head=SP.DISPLAY[lab] + ".", label=SP.DISPLAY[lab], css=SP.CSS[lab], text=text, key=lab)


NV_SHORT = "not yet compared with R"
NV_GLOSS_TXT = "NOT VERIFIED means this function's output has not yet been compared with R's, so treat its results as unchecked."


def tier_badge(n: str) -> str:
    tr = TIER[n]
    extra = f' <span class="small">({NV_SHORT})</span>' if tr["css"] == "nv" else ""
    return f'<span class="badge {tr["css"]}" title="{esc(NV_SHORT if tr["css"] == "nv" else tr["label"])}">{esc(tr["label"])}</span>{extra}'


def file_tags(r: dict) -> str:
    seen = []
    for fkey, _m in r["ev"]:
        if FILES[fkey][1] not in seen:
            seen.append(FILES[fkey][1])
    return "; ".join(seen)


def ev_dl(r: dict, k: str) -> str:
    gaps = esc(r["gap"]) if r["gap"] else "none recorded in the report"
    s = (f'<dl class="ev">\n<dt>Group</dt><dd>{esc(r["label"])}</dd>\n<dt>R reference cases</dt><dd>{esc(r["rc"])}</dd>\n'
         f'<dt>Matched by metafor for Python</dt><dd>{esc(py_display(k))}</dd>\n'
         f'<dt>Unmatched, measured gap</dt><dd>{gaps}</dd>\n<dt>Source</dt><dd><code>{esc(file_tags(r))}</code></dd>\n</dl>')
    if unreconciled(k):
        s += f'\n<p class="notice"><strong>{esc(unreconciled(k))}</strong></p>'
    if r["note"]:
        s += f'\n<p class="note">{esc(r["note"])}</p>'
    return s


def quoted_lines(r: dict) -> list[str]:
    return [f"{FILES[fkey][1]}: {find_line(fkey, marker)}" for fkey, marker in r["ev"]]


EVB: dict[str, dict] = {}     # name -> evidence record exported for shared/build_cross.py


def evidence_record(name: str, keys: list[str]) -> dict:
    if not keys:
        return dict(status="none", status_label=STATUS_LABEL["none"], group="", group_id="", rcases="", result="", gaps="",
                    who="", source_tag="", lines=[], label_key="nv")
    r = REC[keys[0]]
    lab = TIER[name]["label"]
    return dict(status="measured", status_label=lab, group=r["label"], group_id=keys[0], rcases=r["rc"],
                result=py_display(keys[0]), gaps=r["gap"], who=r["who"], source_tag=file_tags(r), lines=quoted_lines(r), label_key=TIER[name]["key"])


def nv_mentions(name: str) -> str:
    mention = []
    pat = re.compile(r"(?<![\w.])" + re.escape(name) + r"(?![\w])")
    for k, lines in _LINES.items():
        n = sum(1 for ln in lines if pat.search(ln))
        if n:
            mention.append(f"{FILES[k][1]}: {n} line(s)")
    return ("The name appears in " + "; ".join(mention) + ", but no row of those reports compares it with R."
            if mention else "The name does not appear in any of the lane reports.")


# ---- cross-port block (data: shared/cross.json, built by shared/build_cross.py; identical on both sites) -------------
_cj = SHARED / "cross.json"
CROSS = json.loads(_cj.read_text(encoding="utf-8")) if _cj.exists() else None


USE_NOTE = ('<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. '
            'Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>')


def _live_pair(p: dict) -> dict:
    """The Python side of a pair row, refreshed from the current evidence records (shared/cross.json was built before the wording changed)."""
    p = dict(p)
    r = next((x for x in REC.values() if x["label"] == p["py_group"]), None)
    if r is None and p["py_group"].startswith("permutest.rma.uni"):
        r = REC["permutest"]
    if r is not None:
        _k = next(kk for kk, vv in REC.items() if vv is r)
        p["py_group"], p["py_rcases"], p["py_result"] = r["label"], r["rc"], py_display(_k)
        if "rma_glmm fits" in r["label"]:
            p["flag_detail"] = p["flag_detail"].replace("case count: 336 on both.", "case count: Python 334 scored (336 listed), Julia 336 of 339 listed.")
    return p


def flag_text(flag: str, detail: str) -> str:
    """SAME is shown as such only when the two groups are the same set of functions."""
    if flag == "SAME" and "divide the functions into different groups" in detail:
        return "SAME NUMBERS (groups differ)"
    return flag


def cross_block(lang: str, name: str) -> str:
    out = []
    H = "## Compared with Julia\n\n" + raw(USE_NOTE) + "\n"
    if CROSS is None:
        return H + raw('<p class="note">shared/cross.json is not built yet.</p>')
    ent = CROSS["by_name"].get(f"{lang}:{name}")
    if ent is None or not ent["counterparts"]:
        out.append(f"<p>No export of the same R function in {'metafor for Python' if lang == 'jl' else 'metafor for Julia'} at build time.</p>")
        return H + raw("\n".join(out))
    out.append('<table class="ref"><thead><tr><th></th><th>Python (<code>' + esc(", ".join(ent["py_names"])) + "</code>)</th><th>Julia (<code>"
               + esc(", ".join(ent["jl_names"])) + "</code>)</th></tr></thead><tbody>")
    for lab, key in (("Status", "status_label"), ("Group", "group"), ("R reference cases", "rcases"), ("Matched by metafor for Python", "result"),
                     ("Unmatched, measured gap", "gaps")):
        py = "" if ent["py"] is None else (EVB[name][key] if lang == "py" and name in EVB and key in EVB[name] and EVB[name]["status"] != "none" else ent["py"][key])
        jl = "" if ent["jl"] is None else (("Julia site wording: " + ent["jl"][key]) if key == "status_label" else ent["jl"][key])
        out.append(f"<tr><th>{lab}</th><td>{esc(py)}</td><td>{esc(jl)}</td></tr>")
    out.append("</tbody></table>")
    fd = ent["flag_detail"].replace("case count: 336 on both.", "case count: Python 334 scored (336 listed), Julia 336 of 339 listed.") if name == "rma_glmm" else ent["flag_detail"]
    out.append(f'<p class="{"note" if ent["flag"] == "SAME" else "notice"}"><strong>Numbers: {esc(flag_text(ent["flag"], ent["flag_detail"]))}.</strong> {esc(fd)}'
               + ("" if ent["flag"] == "SAME" else " DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong.")
               + "</p>")
    out.append('<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">' + esc("\n\n".join(ent["source"])) + "</pre>")
    return H + raw("\n".join(out))


def cross_table_html() -> str:
    out = []
    H = "## Compared with Julia\n\n" + raw(USE_NOTE) + "\n"
    if CROSS is None:
        return H + raw('<p class="note">shared/cross.json is not built yet.</p>')
    pairs = [_live_pair(p) for p in CROSS["pairs"]]
    nd, ns, nc = (sum(1 for p in pairs if p["flag"] == f) for f in ("DIFFER", "SAME", "NOT COMPARABLE"))
    nsd = sum(1 for p in pairs if flag_text(p["flag"], p["flag_detail"]) != p["flag"])
    out.append("<p>One row per pair of evidence groups that describe the same R function(s) in metafor for Python and metafor for Julia. Both are compared with the same "
               "R metafor 5.3-4 (pinned commit 0031b3e). \"DIFFER\" is shown wherever the two reports give different numbers (for example because the two sites count test cases in different groups); nothing is "
               f"averaged or smoothed. The same table is on the Julia site. Pairs: {len(pairs)}; DIFFER: {nd}; SAME: {ns} ({nsd} of these have groups that cover different sets of functions, so only the numbers are the same); "
               f"NOT COMPARABLE: {nc} (no number can be compared, which is not the same as differing). Where the Python counts do not agree with the R case count ({'; '.join(REC[k]['label'] for k in REC if unreconciled(k))}), the reports do not reconcile them ({SP.NOT_RECONCILED}), so a difference against Julia for those groups is not explained either. The section is for readers who also use the Julia package; if you only use Python you can skip it.</p>")
    out.append('<table class="ref"><thead><tr><th>Python group</th><th>Julia group</th><th>R cases (Py / Jl)</th><th>Matched (Py / Jl)</th><th>Numbers</th></tr></thead><tbody>')
    for p in pairs:
        out.append(f'<tr><td>{esc(p["py_group"])}<br><span class="small">{esc(p["names"])}</span></td><td>{esc(p["jl_group"])}</td>'
                   f'<td>{esc(p["py_rcases"])}<br>{esc(p["jl_rcases"])}</td><td>{esc(p["py_result"])}<br>{esc(p["jl_result"])}</td>'
                   f'<td><strong>{esc(flag_text(p["flag"], p["flag_detail"]))}</strong><br><span class="small">{esc(p["flag_detail"])}</span></td></tr>')
    out.append("</tbody></table>")
    return H + raw("\n".join(out))


# --------------------------------------------------------------------------------------
# Page writers
# --------------------------------------------------------------------------------------
STATUS = {}          # name -> "measured" | "nv"
PAGES = []


_KEEP = re.compile(r"(<pre\b.*?</pre>|<code>.*?</code>|`[^`\n]*`)", re.S)
_DEPORT = [
    (r"tests/port/data/[\w.]+", "the tests data folder"),
    (r"\bnot ported\b", "not implemented"), (r"\bNot ported\b", "Not implemented"),
    (r"\bported\b", "implemented"), (r"\bPorted\b", "Implemented"),
    (r"\bthe other port\b", "the other implementation"),
    (r"\b(both|two) ports\b", r"\1 implementations"),
    (r"\bJulia port\b", "metafor for Julia"), (r"\bPython port\b", "metafor for Python"),
    (r"\b(?:the|this) port's\b", "metafor for Python's"), (r"\b(?:the|this) port\b", "metafor for Python"),
    (r"\bthe ports\b", "the two implementations"), (r"\bports'", "implementations'"), (r"\bports\b", "implementations"),
    (r"\bPort changelog\b", "Changelog"), (r"\bport\b", "implementation"),
    (r"(?<![\w`>-])metafor\b", "<code>metafor</code>"),
]


_FENCE = re.compile(r"(```\{raw\} html\n.*?\n```(?=\n|$)|```+[\w-]*\n.*?\n```+)", re.S)


def _deport_prose(t: str) -> str:
    parts = _KEEP.split(t)
    for i in range(0, len(parts), 2):
        for pat, rep_ in _DEPORT:
            parts[i] = re.sub(pat, rep_, parts[i])
    return "".join(parts)


def deport(text: str) -> str:
    """Safety net: user-facing prose never says 'port'. Code, preformatted blocks and verbatim quotes are left alone."""
    parts = _FENCE.split(text)
    for i in range(len(parts)):
        if i % 2 == 0:
            parts[i] = _deport_prose(parts[i])
        elif parts[i].startswith("```{raw} html"):
            head, body = parts[i].split("\n", 1)
            parts[i] = head + "\n" + _deport_prose(body)
    return "".join(parts)



# --------------------------------------------------------------------------------------
# plainify: user-facing text never carries internal work-stream jargon (suite labels W1..W6, internal file names,
# "lane report", "the lead", planning/ paths).  Applied to every written page; numbers and labels are untouched.
# --------------------------------------------------------------------------------------
_SUITE = {"1": "effect-size", "2": "univariate-model", "3": "plot", "4": "diagnostics", "5": "multivariate-model",
          "6": "rma.glmm and utilities"}
_NOTES = {"2": "univariate-model", "3": "plot", "4": "diagnostics", "5": "multivariate-model", "6": "rma.glmm and utilities"}
_PLAIN = [
    (r"planning/overnight/MORNING\.md", "the project notes (overall summary)"),
    (r"planning/overnight/W([2-5])-REPORT\.md", lambda m: f"the project notes ({_NOTES[m.group(1)]} comparison record)"),
    (r"PROVENANCE-W6-python\.md( \(Python worktree root\))?", "the project notes (rma.glmm and utilities comparison record)"),
    (r"W2-REPORT\.md to W5-REPORT\.md", "the project notes"),
    (r"W([2-5])-REPORT\.md", lambda m: f"the project notes ({_NOTES[m.group(1)]} comparison record)"),
    (r"MORNING\.md sections? [\d, and]+(, item \d)?", lambda m: "the project notes (overall summary)" + (m.group(1) or "")),
    (r"MORNING\.md", "the project notes (overall summary)"),
    (r"PROVENANCE-\*\.md files|PROVENANCE-W\*\.md( files)?|PROVENANCE files|<code>PROVENANCE-\*\.md</code> files", "per-file provenance notes"),
    (r"PROVENANCE-\w+(-\w+)?\.md", "the project notes"),
    (r"planning/m2/api-contract\.csv", "the API contract list"),
    (r"<code>the API contract list</code>", "the API contract list"),
    (r"the W2 to W5 lane reports|the lane reports W2 to W5|lane reports W2 to W5", "the project notes"),
    (r"Overnight lanes W1 to W6 added", "Overnight development added"),
    (r"\b(?:W1 to W6|W2 to W6|W2 to W5)\b", "the recorded"),
    (r"\(W([1-6]) provenance\)", "(recorded comparison)"),
    (r"(?:planning/)?\bw[1-6]/[\w-]+-COVERAGE\.md", "the coverage record"),
    (r"\s*\(reported as (?:'|&#x27;)\(re-run\)(?:'|&#x27;)\)", ""),
    (r"MORNING sections? \d+(?:, \d+)*(?: and \d+)?(?:, item \d)?(?: row (?:'|&#x27;)[^'&]*(?:'|&#x27;))?", "the project notes"),
    (r"\bMORNING\b", "the project notes"),
    (r"\blead(?:'|&#x27;)s (own |aggregate )?", lambda m: (m.group(1) or "")),
    (r"\bthe W([1-6]) provenance table", lambda m: f"the {_SUITE[m.group(1)]} comparison record"),
    (r"W([1-6])Influence", "influence"),
    (r"(?:ALIGNMENT|BUILD)-REPORT\.md", "the project notes"),
    (r"\bNOT PORTED\b", "NOT IMPLEMENTED"), (r"\bPORTED\b", "IMPLEMENTED"),
    (r"\bnot ported\b", "not implemented"), (r"\bported\b", "implemented"), (r"\bports\b", "implementations"),
    (r"\bport\b", "implementation"),
    (r"re-run by the lead and by W([1-6])", lambda m: f"re-run when the comparison was recorded and by the {_SUITE[m.group(1)]} suite"),
    (r"re-run by the lead \(reported as '\(me\)'\)", "re-run when the comparison was recorded"),
    (r"[Rr]e-run by the lead", lambda m: m.group(0).replace("by the lead", "when the comparison was recorded")),
    (r"\"Re-run by the lead\" means the lead ran the suite in that session; \"lane report\" means",
     '"Re-run" means the suite was run again in that session; "recorded test report" means'),
    (r"the lead ran the suite in that session", "the suite was run again in that session"),
    (r"the lead did not re-run it", "it was not re-run"),
    (r"the lead could not itemise", "it could not be itemised"),
    (r"the lead replaced", "the conversions were replaced"),
    (r"Tolerances were not loosened by the lead", "Tolerances were not loosened"),
    (r"\bthe lead\b", "the project team"), (r"\bThe lead\b", "The project team"),
    (r"lane reports", "recorded test reports"), (r"lane report", "recorded test report"),
    (r"Per-lane overrides", "Per-suite overrides"), (r"\blane overrides\b", "suite overrides"), (r"\bthe lane's own\b", "the suite's own"),
    (r"\(lane\)", "(suite's own report)"), (r"\blanes?\b", "suite"), (r"\bLanes?\b", "Suite"),
    (r"development streams?", "development work"),
    (r"\(me\)", "(re-run)"), (r"\bin my run\b", "in the re-run"), (r"\bme\b(?=\))", "re-run"),
    (r"\bW([1-6])'s\b", lambda m: f"the {_SUITE[m.group(1)]} suite's"),
    (r"\bW([1-6]) report\b", lambda m: f"{_SUITE[m.group(1)]} record"),
    (r"\bW1 (?=escalc|helpers|rtet|reshape)", ""),
    (r"\bW([1-6])\b", lambda m: f"the {_SUITE[m.group(1)]} suite"),
    (r"\bw([1-6])_", lambda m: m.group(0)),
    (r"\boracle\b", "reference"),
]


_SENT_START = re.compile(r"(?:^|\n\s*|[.!?:]\s+|<(?:p|li|td|dd|th|strong|em)(?:\s[^>]*)?>\s*|(?:^|\n)\s*(?:[*#-]+\s+))$")


def _cap_first(rep_text: str) -> str:
    for i, ch in enumerate(rep_text):
        if ch.isalpha():
            return rep_text[:i] + ch.upper() + rep_text[i + 1:]
        if ch in "<`(":
            return rep_text
    return rep_text


def _sub_keep_sentences(pat, rep_, text):
    """re.sub whose replacement is capitalised when the match opens a sentence."""
    def f(m):
        r = rep_(m) if callable(rep_) else m.expand(rep_)
        before = m.string[max(0, m.start() - 40):m.start()]
        if r and r[0].islower() and _SENT_START.search(before):
            r = _cap_first(r)
        return r
    return re.sub(pat, f, text)


def plainify(text: str) -> str:
    for pat, rep_ in _PLAIN:
        text = _sub_keep_sentences(pat, rep_, text)
    # remove artefacts the substitutions can leave behind
    text = re.sub(r"\b([Tt]he) the\b", r"\1", text)
    text = re.sub(r"\b((?:[Tt]he project notes)(?: \([^()]*\))?)(?:,? and |,? |;\s*)\1", r"\1", text)
    return text


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(plainify(deport(text)), encoding="utf-8")


def kind_of(obj) -> str:
    if inspect.isclass(obj):
        return "Type"
    return "Function" if callable(obj) else "Constant"


_EXD = "../examples/"
FN_INTRO = {
    "rma_uni": (
        '<div class="note"><p><strong>In plain words.</strong> <code>rma_uni</code> fits a random-effects (or fixed-effect) meta-analysis, or a meta-regression when you give it moderators. '
        "You give it effect sizes (<code>yi</code>) and their sampling variances (<code>vi</code>); it returns the pooled effect, its confidence interval and the between-study variance tau^2. "
        "Arguments have the same names as in R, with dots changed to underscores (R's <code>var.names</code> is <code>var_names</code> here). "
        f'Worked examples: <a href="{_EXD}rma-reml-confint-predict-bcg.html">random-effects model</a> and <a href="{_EXD}rma-moderators-bcg.html">meta-regression</a>.</p>'
        "<p>The arguments most people use:</p><table class=\"ref\"><thead><tr><th>Argument</th><th>What it is</th></tr></thead><tbody>"
        "<tr><td><code>yi</code></td><td>the effect size of each study</td></tr>"
        "<tr><td><code>vi</code></td><td>the sampling variance of each effect size (or give <code>sei</code>, the standard errors)</td></tr>"
        "<tr><td><code>method</code></td><td>how the between-study variance is estimated (default <code>\"REML\"</code>)</td></tr>"
        "<tr><td><code>mods</code></td><td>moderator columns, for a meta-regression</td></tr>"
        "<tr><td><code>data</code></td><td>a table holding the columns above, if you pass names</td></tr>"
        "<tr><td><code>test</code></td><td><code>\"z\"</code> (default) or <code>\"t\"</code> for the tests and intervals of the coefficients</td></tr>"
        "</tbody></table><p>The remaining arguments are advanced options; see the R help.</p></div>"),
    "rma": (
        '<div class="note"><p><strong>In plain words.</strong> <code>rma</code> is the same function as <code>rma_uni</code>: it fits a random-effects (or fixed-effect) meta-analysis '
        "or a meta-regression from effect sizes (<code>yi</code>) and sampling variances (<code>vi</code>). See <a href=\"rma_uni.html\">rma_uni</a>.</p></div>"),
    "escalc": (
        '<div class="note"><p><strong>In plain words.</strong> <code>escalc</code> turns the numbers a study reports (for example 2-by-2 counts, or means, SDs and sample sizes) into an effect size '
        "<code>yi</code> and its sampling variance <code>vi</code>, which is what model-fitting functions such as <code>rma_uni</code> need. <code>measure</code> chooses the effect size "
        '(for example <code>"RR"</code> = log risk ratio, <code>"OR"</code> = log odds ratio, <code>"SMD"</code> = standardized mean difference). '
        f'Worked examples: <a href="{_EXD}escalc-rr-bcg.html">log risk ratios</a> and <a href="{_EXD}escalc-smd-normand.html">standardized mean differences</a>.</p></div>'),
    "forest": (
        '<div class="note"><p><strong>In plain words.</strong> <code>forest</code> draws a forest plot: one row per study with its confidence interval, and the pooled result at the bottom. '
        "Call <code>metafor.forest(fit)</code> with a fitted model. It returns a Python object that holds the plot data; with matplotlib available you can save the figure with "
        "<code>result.fig.savefig(\"forest.png\")</code>.</p></div>"),
    "predict": (
        '<div class="note"><p><strong>In plain words.</strong> <code>predict</code> gives the model\'s estimate and confidence interval, for the pooled effect or for new moderator values. '
        "For a random-effects model it also gives a prediction interval: the range where the true effect of a new study is expected to fall. "
        f'Worked example: <a href="{_EXD}rma-reml-confint-predict-bcg.html">random-effects model</a>.</p></div>'),
    "confint": (
        '<div class="note"><p><strong>In plain words.</strong> <code>confint</code> works on a fitted model. For the usual random-effects model it gives confidence intervals for the '
        "between-study variance tau^2 and for tau, I^2 and H^2. "
        f'Worked example: <a href="{_EXD}rma-reml-confint-predict-bcg.html">random-effects model</a>.</p></div>'),
    "leave1out": (
        '<div class="note"><p><strong>In plain words.</strong> <code>leave1out</code> refits the model leaving out one study at a time, to show whether any single study drives the result. '
        f'Worked example: <a href="{_EXD}leave1out-bcg.html">leave-one-out analysis</a>.</p></div>'),
}


def ref_page(name: str):
    obj = getattr(mp, name)
    section, keys, _ = ASSIGN[name]
    nm = NAMEMAP[name]
    doc, has_doc = own_doc(obj)
    status = "measured" if keys else "none"
    STATUS[name] = "measured" if keys else "nv"
    if keys and any(unreconciled(k) for k in keys):
        LOOSE.add(name)
    TIER[name] = compute_tier(name, keys)
    EVB[name] = evidence_record(name, keys)
    lines = [raw(f'<p class="crumb"><a href="index.html">Reference</a> / {kind_of(obj)}</p>'), f"# `{name}`\n"]
    if name in FN_INTRO:
        lines.append(raw(FN_INTRO[name]))
    lines += ["## Signature\n", fence(signature_block(name, obj), "text"), "", "## Documentation\n"]
    if has_doc:
        lines += [raw(doc_html(doc)), ""]
    else:
        lines += [raw('<p class="note">This name has no docstring of its own in metafor for Python at build time.</p>')]
    lines.append("## R metafor\n")
    h = []
    if nm["r_names"]:
        rn = nm["r_names"]
        shown = ", ".join(f"<code>{esc(x)}</code>" for x in rn[:12]) + (f" and {len(rn) - 12} more" if len(rn) > 12 else "")
        h.append(f"<p>R name(s): {shown}.</p>")
        h.append(f'<p>Reference topic: <code>{esc(nm["rd"])}</code> (R docs, external, not link-checked: '
                 f'<a href="https://wviechtb.github.io/metafor/reference/{esc(nm["rd"])}.html">wviechtb.github.io/metafor</a>). '
                 "R metafor documentation text is not reproduced on this preview.</p>")
        h.append(f'<p>pkgdown section: <a href="index.html#{slug(section)}">{esc(section)}</a> (R metafor <code>_pkgdown.yml</code>, '
                 "pinned commit 0031b3e; the same assignment is used on the Julia site).</p>")
        h.append("<p>R metafor is by Wolfgang Viechtbauer, GPL (>= 2). metafor for Python is translated from it and may differ in defaults and "
                 "options; see Limitations.</p>")
    elif nm["r_class"]:
        h.append(f'<p>Python type for the R class <code>{esc(nm["r_class"])}</code>. There is no R function of this name. It is a data container (a table, vector or fitted-model result) that functions take or return; the full list is under <a href="index.html#data-types">Data types</a>.</p>')
    else:
        h.append("<p>No R function of this name. This is a Python-side name (container type, constant or helper).</p>")
    lines.append(raw("\n".join(h)))
    lines.append("## Measured against R\n")
    if keys:
        tr = TIER[name]
        parts = [f'<div class="{"status-ok" if tr["css"] == "ok" else "notice"}"><p><strong>{esc(tr["head"])}</strong> {esc(tr["text"])}</p></div>']
        for k in keys:
            parts.append(ev_dl(REC[k], k))
        parts.append(f'<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. '
                     f'See <a href="../verification.html#{esc(keys[0])}">this group on the Verification page</a>.</p>')
        lines.append(raw("\n".join(parts)))
    else:
        lines.append(raw('<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> ' + NV_GLOSS_TXT + ' No R comparison is on record for this name in '
                         "the project's recorded comparison reports. It does not mean the function is wrong.</p>"
                         f"<p>{esc(nv_mentions(name))}</p></div>"))
    if name in NAME_CAVEAT:
        lines.append(raw(f'<div class="notice"><p><strong>Caution.</strong> {esc(NAME_CAVEAT[name])}</p></div>'))
    lines.append(cross_block("py", name))
    write(REF / f"{_stems[name]}.md", "\n".join(lines))


def ref_index():
    nfun = sum(1 for n in EXPORTS if callable(getattr(mp, n)) and not inspect.isclass(getattr(mp, n)))
    ntype = sum(1 for n in EXPORTS if inspect.isclass(getattr(mp, n)))
    nconst = len(EXPORTS) - nfun - ntype
    allsec = [(s, SECTION_DESC[s]) for s in SECTIONS] + [(FINAL_SECTION, FINAL_DESC)]
    isty = lambda n: inspect.isclass(getattr(mp, n))   # noqa: E731
    out = ["# Reference\n"]
    start = ("<div class=\"note\"><p><strong>Start here.</strong> The six names most people need first:</p><ul>"
             '<li><a href="escalc.html"><code>escalc</code></a>: turn reported numbers into effect sizes and variances.</li>'
             '<li><a href="rma_uni.html"><code>rma_uni</code></a>: fit the meta-analysis model.</li>'
             '<li><a href="predict.html"><code>predict</code></a>: estimates and prediction intervals from a fitted model.</li>'
             '<li><a href="confint.html"><code>confint</code></a>: confidence intervals for tau^2 and the heterogeneity measures.</li>'
             '<li><a href="forest.html"><code>forest</code></a>: draw a forest plot.</li>'
             '<li><a href="leave1out.html"><code>leave1out</code></a>: check whether one study drives the result.</li></ul>'
             f"<p class=\"small\">Badge colours below: green = {esc(SP.DISPLAY['measured'])} (tolerance, case counts and no gaps recorded), amber = {esc(SP.DISPLAY['gaps'])} or {esc(SP.DISPLAY['recorded'])} (the badge wording says which; one rule gives it on every page), red = {esc(NV_GLOSS_TXT)}</p></div>")
    h = [USE_NOTE, start, f"<p>{len(EXPORTS)} exported names of metafor for Python ({nfun} functions, {nconst} constants, {ntype} types), grouped in the {len(SECTIONS)} sections of R "
         "metafor's <code>_pkgdown.yml</code> plus the section <em>Python-side types and helpers</em> (names that have no R "
         "counterpart) and a last section, <em>Data types</em> (containers). Each name is listed once, in the section of its main R topic. "
         "</p>",
         f'<p class="note">Section mapping source: {esc(PKG["source"])}; <code>_pkgdown.yml</code> sha256 <code>{esc(PKG["yml_sha256"][:12])}</code>, '
         "topics resolved to Rd files through the <code>\\alias{}</code> entries of the pinned <code>man/*.Rd</code>. The same mapping file is "
         "used by the Julia site. Not independently checked against GitHub (no network use); see ALIGNMENT-REPORT.md in the repository.</p>"]
    h.append('<ul class="toc-list">' + "\n".join(
        f'<li><a href="#{slug(t)}">{esc(t)}</a> ({sum(1 for n in EXPORTS if section_of(n) == t and not isty(n))})</li>' for t, _ in allsec)
        + '<li><a href="#data-types">Data types</a> (' + str(ntype) + ')</li></ul>')
    out.append(raw("\n".join(h)))
    for t, desc in allsec:
        names = [n for n in EXPORTS if section_of(n) == t and not isty(n)]
        out.append(f"## {t}\n")
        if not names:
            out.append(raw(f'<p>{esc(desc)}</p><p class="note">No exported Python name falls in this section.</p>'))
            continue
        rows = [f"<p>{esc(desc)}</p>", '<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>']
        for n in names:
            nm = NAMEMAP[n]
            rn = nm["r_names"]
            rtxt = ((", ".join(rn[:3]) + (", ..." if len(rn) > 3 else "")) if rn else ("class " + nm["r_class"] if nm["r_class"] else "none"))
            tag = ' <span class="tag">type</span>' if inspect.isclass(getattr(mp, n)) else ""
            rows.append(f'<tr><td><a href="{_stems[n]}.html"><code>{esc(n)}</code></a>{tag}</td><td>{esc(rtxt)}</td>'
                        f'<td>{tier_badge(n)}</td></tr>')
        rows.append("</tbody></table>")
        out.append(raw("\n".join(rows)))
    out.append("## Data types\n")
    rows = ["<p>These are the containers that functions above take or return (for example the table that <code>escalc</code> returns, or a fitted model). "
            "You rarely create them by hand; each page says what the type holds.</p>",
            '<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>']
    for n in EXPORTS:
        if isty(n):
            nm = NAMEMAP[n]
            rtxt = "class " + nm["r_class"] if nm["r_class"] else "none"
            rows.append(f'<tr><td><a href="{_stems[n]}.html"><code>{esc(n)}</code></a> <span class="tag">type</span></td><td>{esc(rtxt)}</td>'
                        f'<td>{tier_badge(n)}</td></tr>')
    rows.append("</tbody></table>")
    out.append(raw("\n".join(rows)))
    out.append("```{toctree}\n:hidden:\n:maxdepth: 1\n")
    out += [_stems[n] for n in EXPORTS]
    out.append("```\n")
    write(REF / "index.md", "\n".join(out))


def env_stamp() -> dict:
    sh = lambda *a: subprocess.run(a, cwd=WT, capture_output=True, text=True).stdout.strip()   # noqa: E731
    try:
        import scipy
        sv = scipy.__version__
    except Exception:
        sv = "n/a"
    import importlib.util
    return dict(py=sys.version.split()[0], exe=sys.executable, np=np.__version__, sp=sv, commit=sh("git", "rev-parse", "--short", "HEAD"),
                dirty="uncommitted changes present" if sh("git", "status", "--porcelain") else "clean",
                mpl=importlib.util.find_spec("matplotlib") is not None, date=datetime.date.today().isoformat())


SNIPPETS = [
    ("Load the module", "The Python package is imported as metafor (import metafor); the Julia package is loaded with using Metafor. "
     "numpy is the standard Python array library; the examples below use it to type small tables of numbers.",
     "import numpy as np\nimport metafor as mp"),
    ("Effect sizes with escalc", "Six invented two-by-two tables, typed here for the example (not a published dataset). The same numbers are used on the Julia site. "
     "ai and bi are the numbers of events and non-events in the first (for example treated) group; ci and di are the same for the second (for example control) group. "
     "measure=\"RR\" asks for the log risk ratio, returned as yi (the effect size of each study) together with vi (its sampling variance, the uncertainty of that one study).",
     "ai = np.array([6, 18, 3, 14, 25, 9], float);  bi = np.array([94, 102, 87, 96, 175, 86], float)\n"
     "ci = np.array([14, 15, 12, 10, 18, 20], float);  di = np.array([86, 105, 78, 100, 182, 75], float)\n"
     "dat = mp.escalc(measure=\"RR\", ai=ai, bi=bi, ci=ci, di=di)\nprint(dat)"),
    ("Random-effects model", "rma_uni with the REML estimator. REML (restricted maximum likelihood) is the default way of estimating tau^2, the between-study variance. "
     "The printed text follows R's layout.",
     "fit = mp.rma_uni(dat[\"yi\"], dat[\"vi\"], method=\"REML\")\nprint(fit)"),
    ("Confidence intervals and predictions", "confint gives 95% confidence intervals for tau^2, tau, I^2 and H^2. predict gives the pooled effect with a confidence interval (ci) "
     "and a prediction interval (pi); transf=np.exp converts the log risk ratio back to a risk ratio.",
     "print(mp.confint(fit))\nprint(mp.predict(fit, transf=np.exp))"),
    ("A meta-regression", "One invented moderator (a study-level variable that might explain differences between studies), passed as a one-column matrix.",
     "x = np.array([10.0, 20, 30, 40, 50, 60])\nfm = mp.rma_uni(dat[\"yi\"], dat[\"vi\"], mods=x.reshape(-1, 1))\nprint(fm)"),
    ("Publication-bias and sensitivity helpers", "regtest is an Egger-type regression test for funnel-plot asymmetry, a possible sign of publication bias. "
     "It returns an object indexed by R's element names; here we print two of its entries.",
     "rt = mp.regtest(fit)\nprint({\"zval\": rt[\"zval\"], \"pval\": rt[\"pval\"]})"),
    ("A forest plot layout", "A forest plot shows one row per study (its estimate with a confidence interval) and the pooled result at the bottom. "
     "With draw=False, forest() returns the plot data (the layout) without drawing, so no plotting backend is needed; leave draw=False out to draw the figure (this needs matplotlib).",
     "layout = mp.forest(fit, draw=False)\nprint(type(layout).__name__)"),
]

# "Reading this" lines: written from the printed output above. Each (text, [strings that must occur in that block's output]).
READING = {
    "Effect sizes with escalc": (
        "Each row is one study. A negative yi means fewer events in the first group than in the second; study 1 has 6 of 100 against 14 of 100, so its log risk ratio is negative (-0.8473). "
        "Studies 2, 4 and 5 are positive (0.1823, 0.3365 and 0.3285).",
        ["-0.8473", "0.1823", "0.3365", "0.3285"]),
    "Random-effects model": (
        "The pooled (average) effect is -0.26 on the log risk ratio scale, 95% confidence interval -0.81 to 0.28, p = 0.34. The interval includes 0, so these invented data "
        "show no clear overall effect. tau^2 (0.30) is the between-study variance: how much the true effects differ from study to study. "
        "I^2 = 66.85% means an estimated two thirds of the total variability is due to between-study heterogeneity rather than sampling error; H^2 = 3.02 says the total variability is about three times "
        "what sampling alone would give. Q tests whether the studies differ more than chance would allow: Q(df = 5) = 14.35, p = 0.0135, so they do. "
        "(df = degrees of freedom.)",
        ["-0.2635", "-0.8087", "0.2818", "0.3436", "0.2996", "66.85%", "3.02", "14.3521", "0.0135"]),
    "Confidence intervals and predictions": (
        "The interval for tau^2 runs from 0.0191 to 3.0619: with only six studies the between-study variance is estimated very imprecisely. "
        "predict returns the pooled risk ratio 0.77 (95% CI 0.45 to 1.33). The prediction interval 0.23 to 2.56 is where the true effect of a new study is expected to fall; "
        "it is much wider than the confidence interval because it also includes the differences between studies.",
        ["0.0191", "3.0619", "0.7684", "0.4454", "1.3255", "0.2307", "2.5596"]),
    "A meta-regression": (
        "QM tests whether the moderator explains any of the differences between studies: QM(df = 1) = 0.0851, p = 0.77, so the test finds no clear evidence that X1 is related to the effect. With only six studies this test has little power, so that is not proof of no effect. "
        "R^2 (the share of heterogeneity the moderator accounts for) is printed as 0.00% because the residual tau^2 after adding X1 (0.4276) is larger than the total tau^2 without it (0.2996): "
        "the estimate would be negative, and it is set to 0. \"Coefficient 2\" is the slope of X1; coefficient 1 is the intercept, "
        "the predicted effect when X1 = 0. QE tests whether variation is left over after the moderator is included: QE(df = 4) = 14.28, p = 0.0065, so some is.",
        ["0.0851", "0.7705", "0.00%", "14.2784", "0.0065", "0.4276", "0.2996@Random-effects model"]),
    "Publication-bias and sensitivity helpers": (
        "Funnel-plot asymmetry (small studies with weak results missing) can be a sign of publication bias. A small p-value suggests asymmetry; here p = 0.0087, so these invented data "
        "look asymmetric. A test like this can only point to a possible problem; it cannot prove bias, and with six studies it has little power.",
        ["0.00865"]),
    "A forest plot layout": (
        "PlotData is the object that holds the layout (positions, labels, intervals) a plot would be drawn from. Nothing was drawn here.",
        ["PlotData"]),
}


def run_snippets() -> list[tuple]:
    ns: dict = {}
    res = []
    outs: dict = {}                                              # title -> printed output, so a reading can quote an earlier block ("number@Title")
    for title, text, code in SNIPPETS:
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(code, "<snippet>", "exec"), ns)       # noqa: S102  (our own typed code)
            out = buf.getvalue().rstrip() or "(no output)"
        except Exception as e:                                   # a failing snippet is a build failure
            raise SystemExit(f"Getting started snippet {title!r} failed: {type(e).__name__}: {e}")
        reading = READING.get(title)
        if reading:                                              # every number quoted in a reading must be in the printed output
            for needle in reading[1]:
                num, _, src = needle.partition("@")
                where = outs[src] if src else out
                assert num in where, f"reading for {title!r} quotes {num!r}, not found in the output of {src or title!r}"
        outs[title] = out
        res.append((title, text, code, out))
    return res


def getting_started(env) -> str:
    out = ["# Getting started\n",
           raw('<div class="status-ok"><p><strong>Early local preview.</strong> metafor for Python has not been published: it is <strong>not</strong> on PyPI, so '
               "<code>pip install metafor-py</code> will not find it (the Julia package is not published either). You run it from a copy of the project folder (the repository). Clone or copy the project folder you were given. Its recorded Git address is <code>github.com/itchyshin/metafor-py</code>, but it has not been announced as public, so ask the project owner for access if that address does not open for you.</p></div>"
               "<h2>Try it in four steps</h2>"
               "<ol>"
               "<li>Get that project folder (<code>git clone</code> of the address above if you have access, or the copy you were given) and open a terminal in it. It is the folder that contains <code>src/</code> and <code>pyproject.toml</code>.</li>"
               "<li>Use Python 3.10 or newer with <code>numpy</code> and <code>scipy</code> available (the two packages the project declares as dependencies).</li>"
               "<li>Copy the code blocks below, in order, into one file called <code>try_metafor.py</code>.</li>"
               "<li>Run it with <code>PYTHONPATH=src python try_metafor.py</code>. <code>PYTHONPATH=src</code> tells Python where to find the package, because it is not installed. "
               "On Windows PowerShell use <code>$env:PYTHONPATH = \"src\"; python try_metafor.py</code>.</li>"
               "</ol>"
               "<p class=\"small\">The repository README also describes an editable install from a local checkout (<code>python -m pip install -e .</code>); this site was built with "
               "<code>PYTHONPATH=src</code> and was not tested with an install.</p>"),
           raw("<p>Every block below was run by the generator when this page was built "
               f"({esc(env['date'])}, Python {esc(env['py'])}, NumPy {esc(env['np'])}, SciPy {esc(env['sp'])}, package commit "
               f"<code>{esc(env['commit'])}</code>, {esc(env['dirty'])}" + (": the working copy had edits not yet saved to the project history, so the commit alone may not reproduce this output" if env["dirty"] != "clean" else "") + "). The numbers are invented, only to show the syntax, and the output is the real output of that run. "
               'It was not compared with R here; the R comparisons are on the <a href="verification.html">Verification</a> page. '
               "Under each output, a <strong>Reading this</strong> line says in plain words what the printed numbers mean.</p>")]
    for title, text, code, output in run_snippets():
        out.append(f"## {title}\n")
        out.append(raw(f'<p>{esc(text)}</p><pre class="code">{esc(code)}</pre><p class="small">Output:</p><pre class="out">{esc(output)}</pre>'
                       + (f'<p class="note"><strong>Reading this.</strong> {esc(READING[title][0])}</p>' if title in READING else "")))
    return "\n".join(out)


GLMM_LISTED = 336            # rma.glmm fit cases listed (334 scored); occurs in the record's own text
ROBUST_N, ROBUST_PASS_OLD = 385, 341   # robust suite size and passes under SciPy 1.16 (record 'robust')
assert str(GLMM_LISTED) in REC['glmm_fit']['rc'] and str(ROBUST_N) in REC['robust']['py'] and str(ROBUST_PASS_OLD) in REC['robust']['py']


# (title, what this means for you, details, source)
LIMITS = [
    ("rma.ls (location-scale models)",
     "A location-scale model lets the heterogeneity itself depend on a moderator. For these models metafor for Python uses a different search routine from R's, so results can differ noticeably "
     "(in one test a scale parameter came out as -37.2 where R gave -24.2). Check rma.ls results against R before relying on them. The other gaps recorded for this group are measure=GEN input and some options that are not implemented.",
     "metafor for Python and metafor for Julia use BFGS plus Newton where R uses nlminb (nlminb's own optimiser). ls-norm: alpha2 -37.2 vs R -24.2 (rel 0.54); confint for ls ML/REML upper bound 2.3535 vs 2.3114 (rel 1.8e-2); link=identity, optbeta, randhet, alpha.min/alpha.max and optimizer choices not implemented; confint type=GENQ needs CompQuadForm farebrother (not implemented). permutest.rma.ls p-values differ up to 14%. The user decided to keep these gaps (W2-REPORT.md).",
     "W2-REPORT.md; MORNING.md section 4"),
    ("rma_mv (multilevel models)",
     "rma_mv fits models with several effect sizes per study or other nested structure. Its results agree with R only to a relative difference of about 1e-6 to 1e-4 (roughly 4 to 6 significant digits), because R's own optimiser stops early, and some model structures (listed in the details) give different answers from R. "
     "Printing a summary of an rma_mv fit is not available yet. Whether hatvalues and ranef work for rma_mv is unclear: two of the project's reports disagree.",
     "R's nlminb (not implemented) stops short; full fits agree with R only to a relative difference of about 1e-6 to 1e-4 where it does. Cases that differ: sp-SPGAU, two-UN-HCS, sp-SPLIN, ucminf. Not done: print and summary text for rma.mv, vccon, optbeta, UNR, PHY*, dist=gcd, real sparse algebra, predict for GEN/GDIAG. The multivariate-model record lists hatvalues/ranef for rma.mv as not done, while the diagnostics record lists rma.mv hatvalues in its matched influence group (reports of 689 pass / 3 fail and 692 / 0, both larger than the 446 R cases recorded for that group); the records are not reconciled, so a match with R for rma.mv hatvalues and ranef is not established.",
     "W5-REPORT.md; MORNING.md section 4"),
    ("selmodel (selection models)",
     "Selection models can be fitted, but three of R's optimisers (Nelder-Mead, nlminb and stepcon) are not implemented, and confidence intervals for these models have not yet been compared with R.",
     "Not implemented: Nelder-Mead, nlminb and stepcon (Rsolnp/nloptr) optimizers. confint.rma.uni.selmodel NOT VERIFIED.",
     "W4-REPORT.md"),
    ("rma_glmm (binomial and Poisson models)",
     f"rma_glmm results match R to within {STRUCT['glmm_fit']['tol']} in only {STRUCT['glmm_fit']['passes']} of the {STRUCT['glmm_fit']['cases']} scored test cases ({GLMM_LISTED - STRUCT['glmm_fit']['cases']} further listed cases were not run). In the other {STRUCT['glmm_fit']['cases'] - STRUCT['glmm_fit']['passes']} the difference is larger, and in some it is very large (for example 1.6e14 for some fixed-effect estimates with the bobyqa and nlm optimisers, and a relative p-value gap of 35, meaning 3500%). Use rma_glmm with caution and compare the result with R.",
     f"{STRUCT['glmm_fit']['cases'] - STRUCT['glmm_fit']['passes']} of the {STRUCT['glmm_fit']['cases']} scored rma.glmm fit cases ({GLMM_LISTED} listed, {GLMM_LISTED - STRUCT['glmm_fit']['cases']} not run) are above the {STRUCT['glmm_fit']['tol']} tolerance and are recorded as measured gaps; {STRUCT['glmm_fit']['passes']} are within it. Examples of recorded gaps (not a ranking; the largest are 1.6e14 on bobyqa and nlm FE and a relative p-value gap of 35, meaning a 3500% relative difference from R's value): glmerCtrl maxfun UM.FS pval gap 0.73; CM.EL QE.Wld 0.39; scaleX FALSE CM.AL vb 1.02; UM.RS se relative gap up to 0.10 (10%). Of the {GLMM_LISTED} listed cases, {STRUCT['glmm_fit']['cases']} were scored.",
     "MORNING.md sections 4 and 5; PROVENANCE-W6-python.md"),
    ("matreg (regression from a correlation matrix)",
     "You can fit a matreg model, but printing it, summarising it, and getting confidence intervals or predictions for it are not implemented yet, so those parts have not been compared with R.",
     "print, summary, confint and predict are not implemented (NOT VERIFIED).",
     "W5-REPORT.md"),
    ("Plots",
     "The recorded tests compared plot data and shapes with R's, not images; plots are re-drawn, not pixel copies of R's, and this site has not viewed or compared any figure. The recorded notes say radial (Galbraith) plots lack axis labels and forest-plot labels can overlap. Several plot types, listed in the details, are not available yet.",
     "Figures are re-draws, not pixel copies. Python: radial lacks x-axis, z label and arc tick labels; forest axis ticks cramped and a weight label can overlap a CI line; plot.infl panels lack titles. Not implemented or not covered: qqnorm envelope=TRUE and gosh random subsets (R RNG), funnel of trimfill/selmodel/rma.ls objects, forest of rma.mv/ls/glmm/selmodel, preddist, plot.permutest, plot.vif, plot.rma.mv/glmm, profile computation, forest(order=vector).",
     "W3-REPORT.md"),
    ("Diagnostics",
     "The functions listed in the details have not been compared with R, so treat their results as unchecked. The text that diagnostic functions print has not been compared either.",
     "NOT VERIFIED: vif(sim) and vif(reestimate) on rma.mv; print methods for all diagnostic functions; weights.rma.mv; rma.ls and rma.mh IRR/IRD in influence; rma.mv with W/R/sparse/second inner|outer term in influence; profile options pred/blup/time and plots; print.robust.rma; stepcon and Nelder-Mead/nlminb selmodel optimisers.",
     "W4-REPORT.md"),
    ("Print and summary text",
     f"For most models the printed summary text matches R's ({STRUCT['print']['passes']} of {STRUCT['print']['cases']} recorded cases). The {STRUCT['print']['cases'] - STRUCT['print']['passes']} that do not are mostly location-scale (rma.ls) text. The printed text for rma.mv, matreg, robust, selmodel and trimfill has not been compared with R.",
     f"Not covered: print and summary text for rma.mv, matreg, robust, selmodel and trimfill. {STRUCT['print']['passes']} of {STRUCT['print']['cases']} recorded print/summary cases match; the {STRUCT['print']['cases'] - STRUCT['print']['passes']} unmatched are mostly rma.ls text.",
     "MORNING.md section 9"),
    ("Utilities",
     "Turning a report into a PDF needs pdflatex and was not verified. Some emmprep options (joint tests and contrasts) are not covered or not implemented, and conv.fivenum could not be checked here because it needs packages that were not installed.",
     "reporter to PDF needs pdflatex (not verified); emmprep joint tests and contrasts not covered and 8 emmprep cases not implemented; conv.fivenum needs packages absent here (not verified).",
     "MORNING.md section 9; PROVENANCE-W6-python.md"),
    ("Platform dependence",
     f"R rounds slightly differently on Apple-silicon Macs. Tetrachoric correlations match R to 2e-9 on such a Mac; the reports do not say how closely they match on other computers, so do not assume 2e-9 there. With SciPy 1.16, {ROBUST_N - ROBUST_PASS_OLD} tests of the robust-variance code differ from R by about 1.4e-10 (a tiny rounding difference with no practical effect); with SciPy 1.18 all {ROBUST_N} pass.",
     f"R on arm64 uses fused multiply-adds; the tetrachoric and conv_2x2 code mirror them and match R on arm64 only (RTET to 2e-9). Under SciPy 1.16 the W4 robust suite shows {ROBUST_N - ROBUST_PASS_OLD} rounding failures near 1.4e-10 against a 1e-10 tolerance; SciPy 1.18 passes {ROBUST_N} of {ROBUST_N}.",
     "MORNING.md sections 6 and 9"),
    ("NumPy 2.5",
     "An incompatibility with NumPy 2.5.5 was found and fixed, and the tests were run again cleanly. This site was built with NumPy " + np.__version__ + ".",
     "MORNING.md section 6 reports metafor for Python incompatible with NumPy 2.5.5 (one-element array to scalar conversion). The W4 report records that those conversions were replaced in uni_methods.py and w5_matreg.py and that the re-run was clean. This site was built with NumPy " + np.__version__ + ".",
     "MORNING.md section 6; W4-REPORT.md"),
    ("Tolerances",
     "A tolerance is how close two numbers must be to count as a match. Where a tolerance is recorded, the default is a relative difference of 1e-10 (about ten significant digits). Several families used looser tolerances, named in the details, because R itself is less precise there. For many groups the reports record no tolerance at all (the status then reads 'Recorded as matching R (details below)'), so do not assume 1e-10 for them.",
     f"Default relative tolerance, where one is recorded, is 1e-10. Looser tolerances, as the records give them: {TOL_TEXT}. They are listed in the per-file provenance notes and in the tests data folder.",
     "MORNING.md section 3; PROVENANCE-W*.md"),
    ("Datasets",
     "The classic example datasets (from the R package metadat) are not included, because their licences are unclear. You can load them yourself from a folder you provide; the examples show how.",
     "No dataset is bundled. metadat declares only GPL (>= 2) for the package and no data page states a licence for the underlying data; all 39 datasets are marked unresolved. The loader reads a folder you provide.",
     "MORNING.md section 8"),
    ("Not yet decided",
     "These are open questions for the developers, such as which of two versions of the influence diagnostics becomes the standard and whether to implement R's nlminb optimiser. They do not affect the basic examples.",
     "Which influence implementation is the default (W2's or W4's); the `.default` methods, the `rma` and `rma_uni` alias, base-R links and the dependency policy; whether to implement nlminb; GENQM (farebrother).",
     "MORNING.md section 8"),
    ("Release checklist",
     "The project notes (dated 2026-11-27) describe an internal release checklist of 89 checks and list none as signed off, so this is not a release. The repository also holds a separate, shorter checklist file (GATES.md) whose listed gates are ticked; this site has not reconciled the two lists. Nothing on this site is a checklist pass.",
     "0 of 89 gates are marked met; about 80 gate scripts are unwritten. Nothing on this site is a gate pass.",
     "MORNING.md section 1"),
]


def contract_missing() -> list[str]:
    """R functions of the API contract whose Python name is not exported (same rule as the Julia builder)."""
    import csv
    rows = list(csv.DictReader(open(PLAN.parent / "m2" / "api-contract.csv", encoding="utf-8")))
    exported = set(EXPORTS)
    miss = set()
    for r in rows:
        if r["kind"] != "function":
            continue
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)", r["python"])
        if m and m.group(1) not in exported:
            miss.add(r["r_name"])
    return sorted(miss)


_CORPUS: list = []


def assert_typed(label: str, text: str) -> None:
    """Every typed figure (sizes like 1e-10, decimals, integers of two or more digits) in site prose must occur in a record, a report, a comparison entry or a computed table."""
    if not _CORPUS:
        import glob
        c = "\n".join("\n".join(v) for v in _LINES.values())
        for f in glob.glob(str(WT / "PROVENANCE-*.md")):
            c += Path(f).read_text(encoding="utf-8")
        c += json.dumps(REC) + json.dumps({k: {a: b for a, b in v.items() if a != "unrec"} for k, v in STRUCT.items()}) + TOL_TEXT
        for f in glob.glob(str(HERE / "comparison" / "*.json")):
            c += Path(f).read_text(encoding="utf-8")
        c += (HERE / "base-functions.json").read_text(encoding="utf-8")
        _CORPUS.append(c)
    tok = re.compile(r"\b\d+(?:\.\d+)?(?:e[-+]?\d+)\b|\b\d+\.\d+\b|\b\d{2,}\b")
    miss = [t for t in tok.findall(re.sub(r"<[^>]+>", " ", text)) if t not in _CORPUS[0] and t not in ("2026", "2025", "2027", "187")]
    if miss:
        raise SystemExit(f"typed figures in {label} are in no record or report: {miss}")


def limitations() -> str:
    miss = contract_missing()
    for _t, _i, _d, _s in LIMITS:
        assert_typed(f"Limitations / {_t}", _i + " " + _d)
    out = ["# Limitations and documented gaps\n",
           raw("<p>This page lists what metafor for Python does not do yet, or does differently from R, and what that means for you. "
               "<strong>NOT VERIFIED</strong> means we have not yet compared that function's output with R's, so treat its results as unchecked; it does not mean the function is wrong.</p>"
               "<p>Everything here comes from the project's own recorded comparison reports. A gap listed here is a measured or stated fact in those reports, "
               "not a new finding of this site. Each entry has a plain-language lead and a collapsible <em>Details and source</em> section with the exact figures and the source. "
               "This list is not exhaustive: anything not listed is not thereby verified.</p>")]
    for title, impact, detail, src in LIMITS:
        out.append(f"## {title}\n")
        out.append(raw(f'<p><strong>What this means for you.</strong> {esc(impact)}</p>'
                       f'<details><summary>Details and source</summary><ul><li>{esc(detail)}</li><li>Source: <code>{esc(src)}</code></li></ul></details>'))
    out.append("## R functions with no exported Python name\n")
    out.append(raw("<p><strong>What this means for you.</strong> If an R function you use is in this list, you cannot call it from metafor for Python under its R name; "
                   "it may exist under a different name or not at all (this list shows exported names only).</p>"
                   "<details><summary>Details and source</summary><p>From the API contract (the project's list of R functions and their Python names), "
                   f"these R functions have no matching exported name in metafor at build time ({len(miss)} of the contract's function rows).</p><p>"
                   + ", ".join(f"<code>{esc(x)}</code>" for x in miss) + "</p></details>"))
    return "\n".join(out)


def news(env) -> str:
    entries = [
        ("2026-11-27", f"The package now exports {len(EXPORTS)} public names, and every one of them resolves (MORNING.md section 2)."),
        ("2026-11-27", "The influence diagnostics (`leave1out`, `hatvalues`, `weights`, `rstandard`, `rstudent`, `influence`, `cooks_distance`, `dfbetas`) now use the newer, better-tested implementation (W2-REPORT.md follow-up). `weights` for rma.mh and rma.peto still uses the older version."),
        ("2026-11-27", "One-element array to scalar conversions replaced in `uni_methods.py` and `w5_matreg.py` for NumPy 2.5.5 (W4-REPORT.md, NumPy 2.5.5 re-run)."),
        ("2026-11-26 to 27", "Initial translation of the main functions of metafor: effect sizes and transforms, reshape, rma.uni/ls/mh/peto and methods, plots, diagnostics, bias, robust, profile, selmodel, permutest, rma.mv, vcalc, matreg, rma.glmm, utilities and a dataset loader, written overnight 2026-11-26 to 27 (MORNING.md section 1). No release yet."),
        ("unreleased", "Version 0.1.0 in `pyproject.toml`; no package has been published."),
    ]
    out = ["# News\n", "## Changelog\n",
           "Dated from the lane reports and MORNING.md. Nothing has been committed or released. This is not a release log and no commit "
           "history is claimed here.\n"]
    out += [f"* **{d}**: {t}" for d, t in entries]
    out.append("")
    out.append("## R metafor NEWS\n")
    out.append("The NEWS.md of the R package (5.3-4, pinned commit 0031b3e) is copied unchanged on [its own page](news/r-news.md). "
               "It is GPL (>= 2) text by Wolfgang Viechtbauer and describes R, not metafor for Python.\n")
    out.append("```{toctree}\n:hidden:\n\nnews/r-news\n```\n")
    return "\n".join(out)


def news_r() -> str:
    text = R_NEWS.read_text(encoding="utf-8")
    # NEWS.md is shown as preformatted text: a MyST render would reinterpret its markup and warn under -W.
    return ("# R metafor NEWS\n\n"
            + raw('<p class="crumb"><a href="../news.html">News</a></p><p class="note">Copied from metafor 5.3-4 (commit 0031b3e), Copyright (C) '
                  "Wolfgang Viechtbauer, GPL (>= 2). Unmodified; shown as preformatted text (the Julia site shows the same file converted to HTML). "
                  "This describes the R package, not metafor for Python.</p>")
            + "\n" + fence(text) + "\n")


def home(env) -> str:
    nm = sum(1 for n in EXPORTS if STATUS[n] == "measured")
    nv = len(EXPORTS) - nm
    nfun = sum(1 for n in EXPORTS if callable(getattr(mp, n)) and not inspect.isclass(getattr(mp, n)))
    ntype = sum(1 for n in EXPORTS if inspect.isclass(getattr(mp, n)))
    nconst = len(EXPORTS) - nfun - ntype
    ndoc = sum(1 for n in EXPORTS if own_doc(getattr(mp, n))[1])
    body = f"""<p class="lead">A native Python translation of Wolfgang Viechtbauer's R package <strong>metafor</strong> (version 5.3-4), checked against real R output wherever a comparison exists.</p>
<div class="status-nv"><p><strong>Early local preview.</strong> Nothing here has been published: you cannot install it from PyPI (<code>pip install</code> from the internet will not find it); to try it, clone the repository and run Python with <code>PYTHONPATH=src</code> (steps on <a href="getting-started.html">Getting started</a>). If you only use R, the original metafor remains the one to cite. Python: <code>import metafor</code>. Julia: <code>using Metafor</code>. Numbers on this site come from the project's recorded test reports; each page says who ran what.</p></div>
<div class="note"><p><strong>What NOT VERIFIED means.</strong> The label NOT VERIFIED against R means we have not yet compared that function's output with R's, so treat its results as unchecked. It does not mean the function is wrong.</p></div>
<div class="cards">
<a class="card" href="getting-started.html"><strong>Getting started</strong><span>Real calls, run when this site was built.</span></a>
<a class="card" href="examples/index.html"><strong>Examples</strong><span>{len(EX_ORDER)} worked examples with R, Python and Julia output.</span></a>
<a class="card" href="reference/index.html"><strong>Reference</strong><span>{len(EXPORTS)} exported names, in {len(SECTIONS)} sections of R's help index plus two Python-only sections.</span></a>
<a class="card" href="verification.html"><strong>Verification</strong><span>R cases, matches and measured gaps per function group.</span></a>
<a class="card" href="limitations.html"><strong>Limitations</strong><span>What does not work yet, and what that means for you.</span></a>
<a class="card" href="plots.html"><strong>Plots</strong><span>Per-function plot status.</span></a>
<a class="card" href="news.html"><strong>News</strong><span>Changelog and R's NEWS.</span></a>
</div>"""
    body2 = f"""<ul>
<li>{len(EXPORTS)} exported names: {nfun} functions, {nconst} constants and {ntype} types (classes); {ndoc} have a docstring (built-in help text) of their own, {len(EXPORTS) - ndoc} do not.</li>
<li>Against R: {nm} of the {len(EXPORTS)} names have a recorded comparison with R (a group result: the comparison covers a whole group of related functions, not each function on its own), and {nv} are <strong>NOT VERIFIED against R</strong> (not yet compared with R).</li>
<li>No dataset is bundled. Only <a href="getting-started.html">Getting started</a> uses numbers typed on the page. The Examples pages show recorded outputs; to regenerate them you need R with the metadat package installed.</li>
</ul>"""
    body3 = """<p>metafor for Python is licensed under <strong>GPL-2.0-or-later</strong>. The R package metafor is by <strong>Wolfgang Viechtbauer</strong>, Copyright (C) Wolfgang Viechtbauer, also GPL (>= 2); metafor for Python is translated from it, follows its structure closely, and was modified (translated to Python) in 2026. The per-file provenance notes are in the repository. Please cite the original: Viechtbauer, W. (2010), Conducting meta-analyses in R with the metafor package, Journal of Statistical Software, 36(3), 1-48.</p>"""
    return ("# metafor-py: metafor for Python\n\n" + raw(body) + "\n## What is in this build\n\n" + raw(body2)
            + "\n## Licence and credit\n\n" + raw(body3) + "\n"
            + "```{toctree}\n:hidden:\n:maxdepth: 1\n\ngetting-started\nexamples/index\nreference/index\nverification\nplots\nlimitations\nnews\n```\n")


def verification() -> str:
    nm = sum(1 for n in EXPORTS if STATUS[n] == "measured")
    nv = len(EXPORTS) - nm
    members: dict[str, list[str]] = {}
    for n in EXPORTS:
        for k in ASSIGN[n][1]:
            members.setdefault(k, []).append(n)
    out = ["# Verification against R\n"]
    n_unrec = sum(1 for k in REC if unreconciled(k))
    labcount = {x: sum(1 for k in REC if final_labels()["key"][k] == x) for x in ("measured", "gaps", "recorded")}
    h = ["<p>Ground truth is real R metafor 5.3-4 (pinned commit 0031b3e). Each row below is copied from the project's overall summary notes "
         "(dated 2026-11-27) or from one of its recorded test reports; the repository holds them. "
         "\"Re-run\" means the suite was run again in that session; \"recorded test report only\" means the report is the only source and the project team did not run it again. "
         "Nothing was re-measured by the site generator. Each row's source lines are quoted verbatim on the reference pages of its functions.</p>",
         "<p><strong>Tolerances.</strong> Where the reports record a tolerance, the default is a relative difference of 1e-10 (about ten significant digits). Several families used looser tolerances, "
         f"and the records give them as: {esc(TOL_TEXT)}. For many groups the reports record no tolerance at all, so do not assume 1e-10 for them; the Status column says so.</p>",
         "<p><strong>Status column.</strong> One rule gives the status on every page of this site (this table, the reference pages, Compared with R): "
         f"<strong>{esc(SP.DISPLAY['measured'])}</strong> only when the record has a tolerance, a number of R cases, a pass count that does not exceed it, and no listed gaps; "
         f"<strong>{esc(SP.DISPLAY['gaps'])}</strong> when the counts agree but gaps are listed; <strong>{esc(SP.DISPLAY['recorded'])}</strong> when a tolerance or a usable case count is missing or the counts disagree; "
         f"<strong>{esc(SP.DISPLAY['nv'])}</strong> when there is no record. Groups that share an exported name, or that a Compared with R entry joins to them, carry the weakest status of the members. "
         f"In this table {labcount['measured']} group(s) {'is' if labcount['measured'] == 1 else 'are'} {esc(SP.DISPLAY['measured'])}, {labcount['gaps']} {'is' if labcount['gaps'] == 1 else 'are'} {esc(SP.DISPLAY['gaps'])} and {labcount['recorded']} {'is' if labcount['recorded'] == 1 else 'are'} recorded as matching with details to read; "
         f"{n_unrec} group(s) have counts that do not agree, marked <strong>{esc(SP.NOT_RECONCILED)}</strong>: their pass counts are shown as recorded, never as a match count.</p>",
         "<p><strong>How to read the table.</strong> A <em>case</em> is one model or calculation run in both R and Python with the same data. A case is recorded as matching when the report says every number agreed with R. "
         "The <em>gap</em> column says what differed and by how much; "
         "for example 2e-9 is 0.000000002. Terms: tau2 is the between-study variance; QM is the test statistic for the moderators. "
         "Where R's own optimiser stops early, a larger tolerance was accepted for those cases and recorded as an override. "
         "Plot results come from the plot test report and were not re-run by this site.</p>",
         "<p><strong>Terms used below.</strong> <em>rtol</em> is a relative tolerance (how large a relative difference still counts as a match). An <em>override</em> is a larger tolerance accepted for one named case. "
         "<em>nlminb</em>, <em>BFGS</em> and <em>ucminf</em> are optimisers (routines that search for the best-fitting parameter values); R's default one, nlminb, is not implemented in Python, so a different optimiser is used. "
         "<em>arm64 fused multiply-add</em> is a CPU instruction on Apple-silicon Macs that rounds a multiplication and an addition together, which changes the last digits. "
         "<em>mpmath</em> is a Python library that computes with 40 or more digits, used as a precise check.</p>",
         f"<p>Of the {len(EXPORTS)} exported names, <strong>{nm}</strong> have a recorded comparison with R (a group result), "
         f"and <strong>{nv}</strong> are <strong>NOT VERIFIED against R</strong>. NOT VERIFIED means not yet compared with R: it does not mean wrong, it means there is no evidence either way yet. "
         "Check the list at the bottom of this page before relying on those names.</p>",
         '<table class="ref"><thead><tr><th>Group</th><th>Status</th><th>R cases</th><th>Python result</th><th>Unmatched, measured gap</th><th>Source</th></tr></thead><tbody>']
    for k, r in REC.items():
        names = members.get(k, [])
        fn_only = [n for n in names if not inspect.isclass(getattr(mp, n))]
        names = fn_only or names
        shown = ", ".join(names[:8]) + (", ..." if len(names) > 8 else "")
        fk = final_labels()["key"][k]
        why = "; ".join(x for x in REC_STATUS[k][1] if not x.startswith(SP.NOT_RECONCILED))
        wd = final_labels()["why"][k]
        stat = f'<span class="badge {SP.CSS[fk]}">{esc(SP.DISPLAY[fk])}</span>' + (f'<br><span class="small">{esc(why)}' + (("; also " + "; ".join(wd)) if wd else "") + "</span>" if fk != "measured" else "")
        h.append(f'<tr id="{esc(k)}" data-label="{fk}"><td><strong>{esc(r["label"])}</strong><br><span class="small">{esc(shown)}</span></td><td>{stat}</td><td>{esc(r["rc"])}</td>'
                 f'<td>{esc(py_display(k))}' + (f'<br><strong>{esc(unreconciled(k))}</strong>' if unreconciled(k) else '') + f'</td><td>{esc(r["gap"]) if r["gap"] else "none recorded"}</td><td><code>{esc(file_tags(r))}</code></td></tr>')
    h.append("</tbody></table>")
    out.append(raw("\n".join(h)))
    out.append(cross_table_html())
    nvn = [n for n in EXPORTS if STATUS[n] != "measured" and not inspect.isclass(getattr(mp, n))]
    out.append("## Exported names with no R comparison on record\n")
    out.append(raw('<p>These functions are <strong>NOT VERIFIED against R</strong> (not yet compared with R in the recorded test reports). Data types (containers) are listed on the Reference page under Data types.</p>'
                   '<p class="note"><strong>logLik and AIC.</strong> They are listed here because the recorded test reports do not name them. They were compared with R in one worked example only, the REML example on the Examples pages (differences of 2.8e-14 for logLik and 4.3e-14 for AIC); the printed block of that example (deviance, BIC and AICc as well) was compared as printed text and matches R; nobs and df_residual were not checked. The reports do not say whether they are inside the result-methods count (1293 of 1295), so that count is not evidence for them.</p>'
                   '<ul class="cols">'
                   + "".join(f'<li><a href="reference/{_stems[n]}.html"><code>{esc(n)}</code></a></li>' for n in nvn) + "</ul>"))
    return "\n".join(out)


PLOT_NAMES = ["forest", "funnel", "radial", "labbe", "baujat", "llplot", "qqnorm", "regplot", "addpoly", "plot_rma", "plot_infl",
              "plot_gosh", "plot_cumul", "plot_profile"]
SMOKE = ("forest", "funnel", "radial", "baujat", "qqnorm", "plot_rma")


def smoke(fn: str, fit) -> str:
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            v = getattr(mp, fn)(fit, draw=False)
        return f"Called with one rma_uni fit and draw=False: returned <code>{esc(type(v).__name__)}</code>."
    except Exception as e:
        first = str(e).splitlines()[0] if str(e) else ""
        if type(e).__name__ == "NotImplementedInPort":
            return f"Called with one rma_uni fit and draw=False: this option is not implemented in Python. Message: {esc(first)}"
        note = (" The default call asks for the simulated envelope, which is not implemented; the recorded comparison used envelope=FALSE." if "envelope" in first else " (needs other arguments or input not built here)")
        return f"Called with one rma_uni fit and draw=False: error, <code>{esc(type(e).__name__ + ': ' + first)}</code>.{note}"


def plots(env) -> str:
    fit = mp.rma_uni(np.array([-0.5, -0.9, -1.2, -0.3, -0.7, -0.4]), np.array([0.05, 0.08, 0.1, 0.06, 0.04, 0.07]), method="REML")
    out = ["# Plot pages: current status\n"]
    h = ["<p>Two separate questions apply to every plot function. (1) Does the recorded graphics-call trace match R's? The plot test report records this, but the Compared with R page records no tolerance for the plot groups, so do not assume 1e-10; "
         "the measured gaps for plot groups are listed on the Verification page. These are matches of recorded trace data, not of figures. (2) Does the function draw a figure here? That depends on the renderer. "
         f"matplotlib is <strong>{'available' if env['mpl'] else 'not available'}</strong> to the interpreter that built this page "
         f"(Python {esc(env['py'])}), so the smoke calls below used <code>draw=False</code>, which returns the plot "
         "data without drawing. <code>draw=True</code> was not called by this build. W3 states that rendering is a re-draw and not a pixel copy of R. "
         "No figure was viewed or compared by this site build.</p>",
         "<p>Renderer notes from the reports, quoted as reported: W3-REPORT.md lists for the Python renderer: radial lacks the x-axis, the z label and "
         "arc tick labels; forest axis ticks are cramped and a weight label can overlap a CI line; plot.infl panels lack titles. "
         "This page makes no claim about the Python renderer beyond that list.</p>",
         '<table class="ref"><thead><tr><th>Function</th><th>R counterpart</th><th>Trace comparison with R (plot test report)</th><th>Smoke call in this build</th></tr></thead><tbody>']
    for n in PLOT_NAMES:
        keys = ASSIGN[n][1]
        if keys:
            r = REC[keys[0]]
            res = f'<a href="verification.html#{esc(keys[0])}">{esc(r["py"])}</a> (R cases: {esc(r["rc"])})'
        else:
            res = "NOT VERIFIED against R"
        sm = smoke(n, fit) if n in SMOKE else "Not called here (needs inputs this page does not build)."
        h.append(f'<tr><td><a href="reference/{_stems[n]}.html"><code>{esc(n)}</code></a></td><td>{esc(", ".join(NAMEMAP[n]["r_names"]))}</td><td>{res}</td><td>{sm}</td></tr>')
    h.append("</tbody></table>")
    h.append("<p>Not covered (from W3-REPORT.md): qqnorm envelope=TRUE and gosh random subsets (R RNG); funnel of trimfill, selmodel and rma.ls objects; "
             "forest of rma.mv, ls, glmm and selmodel objects; preddist; forest showweights=\"rowsum\"; plot.permutest, plot.vif, plot.rma.mv and plot.rma.glmm; "
             "the profile computation that feeds plot.profile; forest(order=vector).</p>")
    out.append(raw("\n".join(h)))
    return "\n".join(out)


# --------------------------------------------------------------------------------------
# Worked examples (spec: docs-port/examples/*.json; numbers come from the spec, nothing is recomputed here)
# --------------------------------------------------------------------------------------
EX_DIR = HERE / "examples"
EX_ORDER = ["escalc-rr-bcg", "rma-reml-confint-predict-bcg", "rma-moderators-bcg", "escalc-smd-normand", "leave1out-bcg",
            "regtest-ranktest-bcg"]
def num(x) -> str:
    if isinstance(x, list):
        return "[" + ", ".join("NA" if v is None else f"{v:.15g}" for v in x) + "]"
    return f"{x:.15g}" if isinstance(x, (int, float)) else ("NA" if x is None else esc(x))


def sci(x) -> str:
    return f"{x:.2e}" if isinstance(x, (int, float)) else ("none (NA)" if x is None else esc(x))


def _numeric(v) -> bool:
    return isinstance(v, (int, float)) or (isinstance(v, list) and bool(v) and all(isinstance(x, (int, float)) for x in v))


def _all_na(v) -> bool:
    return v is None or (isinstance(v, list) and all(x is None for x in v))


_SCI = re.compile(r"\d+(?:\.\d+)?e-\d+")


def _vec(x):
    return x if isinstance(x, list) else [x]


def _sig2(x: float) -> str:
    return re.sub(r"e-0*(\d+)", r"e-\1", f"{x:.1e}")


def example_numbers_from_table(d) -> set:
    """Every difference that can be recomputed from the example's own comparison table, rounded to 2 significant digits."""
    out = set()
    for c in d["comparison"]:
        for k, v in c.items():
            if isinstance(v, (int, float)) and ("diff" in k) and v > 0:
                out.add(_sig2(v))
        cols = {k: _vec(c[k]) for k in ("r", "python", "julia", "r_5_0_1_live") if k in c and isinstance(c[k], (int, float, list)) and _numeric(c[k])}
        names = list(cols)
        for i_ in range(len(names)):
            for j_ in range(i_ + 1, len(names)):
                a_, b_ = cols[names[i_]], cols[names[j_]]
                if len(a_) == len(b_):
                    m_ = max((abs(x - y) for x, y in zip(a_, b_) if x is not None and y is not None), default=0)
                    if m_ > 0:
                        out.add(_sig2(m_))
    return out


def check_example_numbers(d) -> list:
    """Typed difference sizes in the notes must be recomputable from the table or be settings that appear in the shown code."""
    ok = example_numbers_from_table(d) | set(_SCI.findall(d["r_code"] + d["python_code"] + d["julia_code"]))
    return [t for t in _SCI.findall(d["notes"]) if _sig2(float(t)) not in ok and t not in ok]


EXAMPLES = {i: json.loads((EX_DIR / f"{i}.json").read_text(encoding="utf-8")) for i in EX_ORDER}
for _i, _d in EXAMPLES.items():
    assert _d["id"] == _i
    assert isinstance(_d["status"], str) and _d["status"], (_i, _d["status"])
    for _c in _d["comparison"]:
        assert _c.get("r_provenance"), f"{_i}: row {_c['quantity']} has no r_provenance"
    assert _d.get("r_live") and "r_live_version" in _d, f"{_i}: spec lacks r_live / r_live_version (which R version was run live)"
    assert (_d["r_live_version"] is None) or _d["r_live_version"] in _d["r_live"], f"{_i}: r_live does not name the live R version"
    _left = check_example_numbers(_d)
    if _left:
        raise SystemExit(f"{_i}: sizes typed in the notes that the table does not show: {_left}")
    if _d["status"] == "measured":
        for _c in _d["comparison"]:
            assert (_numeric(_c["r"]) and _numeric(_c["python"]) and isinstance(_c["abs_diff_python"], (int, float))) or \
                (_all_na(_c["r"]) and _all_na(_c["python"])), f"{_i}: row {_c['quantity']} claims a match without numbers"


def example_policy(d) -> tuple:
    """(status, reasons) from the spec's own rows; the same function drives the badge on the page and on the index."""
    comp = d["comparison"]
    reasons = []
    n_round = sum(1 for c in comp if "printed text" in str(c["r_provenance"]) or "rounded" in str(c["r_provenance"]))
    n_other = sum(1 for c in comp if not str(c["r_provenance"]).startswith("5.3-4"))
    n_na = sum(1 for c in comp if _all_na(c["r"]) and _all_na(c["python"]))
    if n_round:
        reasons.append(f"{n_round} of the {len(comp)} rows compare with R's printed, rounded text, so agreement there is shown only to R's rounding")
    if n_other:
        reasons.append(f"{n_other} of the {len(comp)} rows have R values that are not 5.3-4 reference output")
    if n_na:
        reasons.append(f"{n_na} of the {len(comp)} rows are NA in R, Python and Julia, so no number was compared there")
    if d["not_verified"]:
        reasons.append(f"the page lists {len(d['not_verified'])} item(s) under NOT VERIFIED (end of the page)")
    return ("partly measured" if reasons else "measured"), reasons


EX_POLICY = {i: example_policy(d) for i, d in EXAMPLES.items()}
for _i, (_st, _rs) in EX_POLICY.items():
    if EXAMPLES[_i]["status"] != _st:
        raise SystemExit(f"{_i}: spec status {EXAMPLES[_i]['status']!r} differs from the status the rows give ({_st!r}: {_rs})")
GPL_NOTICE = ('<p class="note">metafor for Python is translated from R metafor by <strong>Wolfgang Viechtbauer</strong> (metafor 5.3-4, '
              "Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-or-later</strong>. R's results above are the "
              "ground truth; no dataset is bundled and no dataset rows are shown, only results.</p>")


def example_badge(status: str) -> str:
    if status == "measured":
        return '<span class="badge ok">measured</span>'
    return '<span class="badge partial">partly measured</span>'


# Plain-language "Reading this" lines.  Each is (text, [strings that must occur in the Python output of the spec]).
EX_READ = {
    "escalc-rr-bcg": (
        "yi is the log risk ratio of each trial and vi its sampling variance (the uncertainty of that one trial). A negative yi means fewer tuberculosis cases among the vaccinated than among the controls. "
        "11 of the 13 trials are negative; trial 7 has the most negative value (-1.6209), and only trials 8 (0.0120) and 12 (0.4459) are positive. "
        "\"@N@ compared quantities\" means @N@ numbers were checked against R; the largest absolute difference is about @MX@ (far below anything that could change a conclusion). The differences are computed from full-precision values, so they cannot be reproduced from the 15 digits printed in the table.",
        ["-1.6209", "0.0120", "0.4459"]),
    "rma-reml-confint-predict-bcg": (
        "Studies differ far more than chance alone would explain: I^2 = 92.22% means an estimated 92% of the total variability is due to between-study heterogeneity rather than sampling error, "
        "and Q (which tests whether the studies share one true effect) is 152.2330 on 12 degrees of freedom, p < .0001. tau^2 = 0.3132 is the between-study variance on the log risk ratio scale. "
        "The pooled effect is -0.7145 (95% CI -1.0669 to -0.3622, p < .0001), a clear benefit of vaccination on average. "
        "confint adds a 95% confidence interval for each heterogeneity measure (for tau^2: 0.1197 to 1.1115). "
        "predict(res, transf=exp) converts to a risk ratio: pred = 0.4894, about 51% fewer cases on average, with 95% confidence interval (ci) 0.3441 to 0.6962. "
        "The prediction interval (pi), the range where a new trial's true effect is expected to fall, is 0.1546 to 1.5490; it includes 1, and its upper limit 1.5490 means up to about 55% higher risk, so in a new setting the true effect could range from strongly protective to clearly harmful. The average (0.4894) hides a wide range of true effects, as the high I^2 above already shows. "
        "The fit control settings (threshold, maxiter) set how strictly the fitting routine must converge and how many steps it may take; they are used here so the languages can be compared closely, and the defaults are usually fine.",
        ["92.22%", "152.2330", "0.3132", "-0.7145", "-1.0669", "-0.3622", "0.1197", "1.1115", "0.4894", "0.3441", "0.6962", "0.1546", "1.5490"]),
    "rma-moderators-bcg": (
        "The formula <code>~ ablat + year</code> means the effect size depends on absolute latitude (ablat) and publication year. QM tests whether the moderators together explain anything: QM(df = 2) = 12.2043, p = 0.0022, so yes. "
        "Individually, latitude is clearly related to the vaccine effect (coefficient -0.0280 per degree, p = 0.0062); year is not (p = 0.8966). "
        "QE tests whether differences between trials remain after the moderators are included: QE(df = 10) = 28.3251, p = 0.0016, so some remain, although R^2 = 64.63% of the heterogeneity is accounted for. "
        "The intercept (-3.5455) is the predicted effect at latitude 0 and year 0, which has no real meaning here; ignore it. "
        "<code>btt=2</code> in anova means test only the second coefficient (latitude): QM(df = 1) = 7.4915, p = 0.0062. "
        "<code>newmods</code> lists values in the formula's order, so latitude 30 and year 1950 give a predicted log risk ratio of -0.6661 (95% CI -1.2634 to -0.0688), about 49% fewer cases. "
        "On the comparison table: R printed some of its numbers only to 4 decimals (2 for I2, H2, R2), so those rows can differ from the exact value by R's rounding alone; this explains why the largest difference here is larger than in the other examples.",
        ["12.2043", "0.0022", "-0.0280", "0.0062", "0.8966", "28.3251", "0.0016", "64.63%", "-3.5455", "7.4915", "-0.6661", "-1.2634", "-0.0688"]),
    "escalc-smd-normand": (
        "yi is the standardized mean difference of each study (measure SMD gives Hedges' g, a bias-corrected version) and vi its sampling variance (the uncertainty of that one study). "
        "In the second table sei = standard error, zi = z statistic, and ci.lb and ci.ub are the lower and upper 95% confidence limits. "
        "Here yi is the effect size (SMD); this page does not say which direction is better. Studies 3 and 4 have very large negative values (-2.3176 and -1.8880, p < .0001); studies 1, 2, 5 and 8 are about -0.35 to -0.42 (studies 1 and 8 are individually significant); studies 6, 7 and 9 are positive (0.1721, 0.2721, 0.2896). The pooled estimate hides a lot of variation: tau^2 = 0.7908, I^2 = 95.49%, "
        "and Q = 123.7293 on 8 degrees of freedom (p < .0001) says the studies differ far more than chance alone would. The pooled estimate is -0.5371 (95% CI -1.1421 to 0.0679, p = 0.0818), "
        "which is not significant at the 0.05 level. The 95% prediction interval, where a new study's true effect is expected to fall, is -2.3821 to 1.3079.",
        ["-2.3176", "-1.8880", "0.7908", "95.49%", "123.7293", "-0.5371", "-1.1421", "0.0679", "0.0818", "-2.3821", "1.3079"]),
    "leave1out-bcg": (
        "Each row refits the model without one trial: row -8 means trial 8 is left out. The pooled log risk ratio stays between -0.6284 and -0.7948, a range of about 0.17, which is roughly one standard error (about 0.18); every refit still has a confidence interval entirely below 0. So dropping any one trial does not reverse the conclusion that vaccination is protective on average, although it does move the estimate a little. "
        "Without trial 8, I2 falls only from 92.22% to 87.03% and Q remains highly significant, so the trials still differ a great deal. In the second table the estimates are back-transformed to risk ratios (for example 0.4931 when trial 1 is left out, about 51% fewer cases); "
        "no standard-error column is shown there, because the standard error is not meaningful after exp(). "
        "In the third table, <code>cluster=alloc</code> drops all trials with one allocation method at a time; alloc records how trials assigned people to vaccine or control (alternate, random, systematic). "
        "Leaving out the random-allocation trials moves the estimate most (to -0.4813, p = 0.0266), so the result is more sensitive to groups of trials than to any single one.",
        ["-0.6284", "-0.7948", "87.0314", "0.4931", "-0.4813", "0.0266"]),
    "regtest-ranktest-bcg": (
        "If small studies with weak results are missing from the literature (publication bias), the funnel plot looks lopsided. These two tests check for that; a small p-value (below .05) suggests asymmetry. "
        "Neither test is significant here: p = 0.4218 for the regression test and p = 0.9524 for the rank test, so these tests give no evidence of funnel asymmetry. "
        "With only 13 trials these tests have little power, so a non-significant result does not rule asymmetry out. (The regression test is also shown with an ordinary linear model, model = lm, p = 0.1887.)",
        ["0.4217844888553176", "0.9523619079608663", "0.18870699508197886"]),
}


def prov_text(p) -> str:
    """Display text of a row's r_provenance (plain words for the page)."""
    return str(p).replace("oracle", "reference output")


def r_ref_heading(comp) -> str:
    ok = all(str(c["r_provenance"]).startswith("5.3-4") for c in comp)
    return "R metafor 5.3-4 reference output" if ok else "R reference values (source of each row in the provenance column)"


def example_page(i: str) -> str:
    d = EXAMPLES[i]
    comp = d["comparison"]
    extra = [k for k in comp[0] if k not in ("quantity", "r", "python", "julia", "abs_diff_python", "abs_diff_julia", "r_provenance")]
    head = ["Quantity", "R", "Python", "abs diff (Python vs R)", "Julia", "abs diff (Julia vs R)", "R provenance"] + extra
    rows = []
    for c in comp:
        na = _all_na(c["r"]) and _all_na(c["python"])
        cells = [f"<code>{esc(c['quantity'])}</code>" + (" <em>(NA in R, Python and Julia; no numeric comparison)</em>" if na else ""),
                 num(c["r"]), num(c["python"]), sci(c["abs_diff_python"]), num(c.get("julia")),
                 sci(c.get("abs_diff_julia")), esc(prov_text(c["r_provenance"]))]
        for k in extra:
            v = c.get(k)
            cells.append(sci(v) if k.startswith(("rel_", "max_rel")) else (num(v) if isinstance(v, (int, float)) else esc(v if v is not None else "")))
        rows.append("<tr>" + "".join(f"<td>{x}</td>" for x in cells) + "</tr>")
    mx = max(c["abs_diff_python"] for c in comp if isinstance(c["abs_diff_python"], (int, float)))
    nv = d["not_verified"]
    n_na = sum(1 for c in comp if _all_na(c["r"]) and _all_na(c["python"]))
    cmp_txt = (f"{len(comp)} compared quantities" if not n_na else
               f"{len(comp)} rows, {len(comp) - n_na} numeric comparisons ({n_na} row{'s' if n_na > 1 else ''} NA in R, Python and Julia, so no number was compared)")
    nv_html = ('<ul>' + "".join(f"<li>{esc(x)}</li>" for x in nv) + "</ul>") if nv else "<p>None recorded in the spec.</p>"
    _rt = [c["quantity"] for c in comp if "printed text" in str(c.get("r_provenance", ""))]
    rnd = (f" The rows compared with R's printed, rounded text ({', '.join(q.split(' (')[0] for q in _rt)}) agree only to that rounding; the other rows are full precision." if _rt and mx > 1e-6 else "")
    st_, why_ = EX_POLICY[i]
    why_html = ("" if not why_ else '<div class="notice"><p><strong>Why partly measured.</strong></p><ul>' + "".join(f"<li>{esc(x)}.</li>" for x in why_) + "</ul></div>")
    live_html = ('<p class="note"><strong>R versions.</strong> This page names R metafor 5.3-4 as the reference. ' + esc(d["r_live"]) + " "
                 "This status applies to this worked example only; it is not the status of the function's whole group on the Verification page.</p>")
    top = (f'<p class="crumb"><a href="index.html">Examples</a></p>\n<p>{example_badge(st_)} '
           f'<span class="small">{cmp_txt}; largest absolute difference, Python vs R: {mx:.2e}.{rnd}</span></p>\n{why_html}\n{live_html}\n'
           f'<p>{esc(d["intro"])}</p>\n<p><strong>R function call:</strong> <code>{esc(d["r_functions"])}</code></p>\n'
           f'<h2>Data access</h2>\n<p>{esc(d["data_access"])}</p>')
    sec = lambda h, t, c="code": f'<h2>{h}</h2>\n<pre class="{c}">{esc(t)}</pre>'   # noqa: E731
    if i in EX_READ:
        for needle in EX_READ[i][1]:
            assert needle in d["python_output"], f"{i}: reading quotes {needle!r}, not in the Python output"
    reading = (f'<h2>Reading this</h2>\n<p>{EX_READ[i][0].replace("@N@", str(len(comp))).replace("@MX@", f"{mx:.2e}")}</p>' if i in EX_READ else "")
    r_note = ('<p class="small">The R output above was produced by an older R metafor (5.0-1) and is shown for display only; the numbers compared with Python come from the 5.3-4 reference file '
              "(see Source below).</p>") if "5.0-1" in str(d.get("r_output_label", "")) else ""
    terms = ('<p class="small"><strong>NOT VERIFIED</strong> (the list near the end of this page) means we could not compare that item with R\'s answer, so treat it as unchecked, not as wrong.</p>')
    body = "\n".join([top, sec("R code", d["r_code"]), sec("Python code", d["python_code"]),
                       sec("Output: R" + (f" ({esc(d['r_output_label'])})" if d.get("r_output_label") else ""), d["r_output"], "out") + r_note,
                       sec("Output: Python", d["python_output"], "out") + reading,
                       sec("Output: Julia", d["julia_output"], "out"),
                       f"<h2>{esc(r_ref_heading(comp))}</h2>\n<p>The provenance column says where each R value comes from. "
                       "Differences are absolute, computed as |value - R|.</p>\n"
                       '<table class="ref"><thead><tr>' + "".join(f"<th>{esc(h)}</th>" for h in head) + "</tr></thead><tbody>\n"
                       + "\n".join(rows) + "\n</tbody></table>",
                       f'<h2>Source</h2>\n<p>{esc(d["r_source"])}</p>',
                       f'<h2 id="not-verified">NOT VERIFIED</h2>\n{terms}{nv_html}',
                       f'<h2>Notes</h2>\n<p>{esc(d["notes"])}</p>',
                       f'<h2>Licence and credit</h2>\n{GPL_NOTICE}'])
    return f"# {d['title']}\n\n" + raw(body) + "\n"


def examples_index() -> str:
    items = []
    for i in EX_ORDER:
        d = EXAMPLES[i]
        st_, why_ = EX_POLICY[i]
        items.append(f'<tr><td><a href="{i}.html">{esc(d["title"])}</a></td><td><code>{esc(d["r_functions"].split(";")[0][:70])}</code></td>'
                     f'<td>{example_badge(st_)}</td><td class="small">{esc("; ".join(why_)) if why_ else "no reason recorded"}</td></tr>')
    n_live = sum(1 for d in EXAMPLES.values() if d["r_live_version"])
    body = ("<p>Each example shows the R code, the Python code and the real output of each, with a table of the compared numbers and their "
            "absolute differences from R. Each table lists where each R number came from (its provenance, for example a saved reference file). We do not ship the datasets: the code loads them from your own R installation, "
            "and only results are shown. Each page has a <strong>Reading this</strong> section that says in plain words what the numbers mean.</p>"
            "<p><strong>New to metafor?</strong> Start with the random-effects (REML) example, then the meta-regression.</p>"
            "<p><strong>measured</strong> = every row compares with 5.3-4 reference output at full precision, no row is NA, and the page lists nothing under NOT VERIFIED. <strong>partly measured</strong> = the compared numbers agree to the sizes shown, but at least one of those conditions fails; the Reasons column and the top of each page say exactly which (for example R values only at R's printed rounding, a row with no number, or items listed as NOT VERIFIED). "
            "<strong>NOT VERIFIED</strong> means we could not compare that item with R's answer, so treat it as unchecked, not as wrong. "
            f"<strong>R versions.</strong> All {len(EXAMPLES)} pages name R metafor 5.3-4 as the reference, but the R code was run live (only in R metafor 5.0-1) on {n_live} of them and not run at all on the other {len(EXAMPLES) - n_live}; the compared R numbers are stored 5.3-4 reference output. Each page says which.</p>"
            '<table class="ref"><thead><tr><th>Example</th><th>R call</th><th>Status</th><th>Reasons</th></tr></thead><tbody>\n' + "\n".join(items) + "</tbody></table>"
            + GPL_NOTICE)
    return ("# Examples\n\n" + raw(body) + "\n```{toctree}\n:hidden:\n:maxdepth: 1\n\n" + "\n".join(EX_ORDER) + "\n```\n")



CONF = '''# Generated by docs-port/gen.py. Do not edit.
from pathlib import Path
project = "metafor-py"
extensions = ["myst_parser"]
source_suffix = {".md": "markdown"}
master_doc = "index"
exclude_patterns = ["_build"]
html_theme = "pkgport"
html_theme_path = [str(Path(__file__).resolve().parent.parent / "_theme")]
html_static_path = [str(Path(__file__).resolve().parent.parent / "assets")]
html_css_files = ["site.css", "extra.css"]
html_context = {"build_date": "@DATE@"}
html_show_copyright = False
html_show_sphinx = False
html_copy_source = False
html_show_sourcelink = False
html_use_index = False
html_domain_indices = False
html_title = "metafor-py"
myst_heading_anchors = 0
suppress_warnings = []
nitpicky = False
'''


def main():
    if SRC.exists():
        shutil.rmtree(SRC)
    SRC.mkdir(parents=True)
    env = env_stamp()
    for n in EXPORTS:
        ref_page(n)
    ref_index()
    write(SRC / "index.md", home(env))
    write(SRC / "getting-started.md", getting_started(env))
    write(SRC / "verification.md", verification())
    write(SRC / "plots.md", plots(env))
    write(SRC / "limitations.md", limitations())
    write(SRC / "examples" / "index.md", examples_index())
    for _i in EX_ORDER:
        write(SRC / "examples" / f"{_i}.md", example_page(_i))
    import extra_pages  # base-functions and compared-with-r pages (docs-port/extra_pages.py)
    extra_pages.build(write, SRC, HERE, EXPORTS, _stems, NAMEMAP, PKG)
    write(SRC / "news.md", news(env))
    write(SRC / "news" / "r-news.md", news_r())
    write(SRC / "conf.py", CONF.replace("@DATE@", env["date"]))
    (HERE / "_build").mkdir(exist_ok=True)
    (HERE / "_build" / "evidence-by-name.json").write_text(json.dumps(EVB, indent=1), encoding="utf-8")
    nm = sum(1 for n in EXPORTS if STATUS[n] == "measured")
    print(f"exports={len(EXPORTS)} measured={nm} not_verified={len(EXPORTS) - nm} records={len(REC)}")


if __name__ == "__main__":
    main()
