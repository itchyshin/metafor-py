#!/usr/bin/env python3
"""Generate the Sphinx + MyST source tree for the metafor-py (metafor for Python) reference site.

Run with the repo venv python (it has Sphinx and MyST):
    PYTHONPATH=src python docs-port/gen.py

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

import collections
import contextlib
import datetime
import hashlib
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

PLAN = Path(os.environ.get("METAFOR_PLAN_DIR", "~/Dropbox/Github Local/metafor-py/planning/overnight")).expanduser()
SRC = HERE / "source"
REF = SRC / "reference"

import numpy as np  # noqa: E402
import metafor as mp  # noqa: E402
sys.path.insert(0, str(HERE))
import status_policy as SP  # noqa: E402
import extra_pages  # noqa: E402
import guide_pages  # noqa: E402  (analysis examples; the home page counts its pages)
import rdsrc  # noqa: E402  (R's own help files: Usage, Arguments, Value and Author are built from them)
import example_fixes  # noqa: E402  (corrections to the example code as shown, so that it runs when copied)
import seealso_phrases  # noqa: E402  (what each See Also link is for, in this site's own words)
import own_examples  # noqa: E402  (a short example of its own for functions that the help page's example never calls)
import plots_pages  # noqa: E402  (plot gallery; the home page counts its pages)
import single_port_text as SPT  # noqa: E402  (Python-site text where the shared text is written for R, Python and Julia)
import fresh_records as FR  # noqa: E402  (the fresh comparisons with R 5.3-4 of 3 December 2026: counts read from docs-port/records/fresh)

# Cross-site links: one settings file (content-shared/_tools/site-links.json), read through links.py. A local build links the
# local sites (127.0.0.1); a build on GitHub Actions, or with METAFOR_LINKS_MODE=public, links the public addresses.
# METAFOR_PUBLISH=1 is the switch for the build that is published: the links to the Julia site (and the Julia site's links back) use the public addresses.
os.environ.setdefault("METAFOR_LINKS_MODE", "public" if (os.environ.get("GITHUB_ACTIONS") or os.environ.get("CI") or os.environ.get("METAFOR_PUBLISH")) else "local")
sys.path.insert(0, str(guide_pages.CONTENT_SRC / "_tools"))
import links  # noqa: E402
LINKS_SETTINGS = links.settings()
JULIA_SITE = links.base(LINKS_SETTINGS, "julia")
R_REF_PAGE = LINKS_SETTINGS["r"]["reference_page"]                 # Wolfgang Viechtbauer's function pages: {rd}
METAFOR_PROJECT = LINKS_SETTINGS["r"]["metafor_project"]
R_NEWS_URL = "https://wviechtb.github.io/metafor/news/index.html"      # R metafor's own news page (replaces the copy of its NEWS.md)
R_REF_INDEX = R_REF_PAGE.split("/reference/")[0] + "/reference/index.html"   # his reference index
guide_pages.JULIA_SITE = JULIA_SITE

if not rdsrc.available():
    raise SystemExit(f"pinned R help files not found at {rdsrc.MAN} (set METAFOR_RD_MAN)")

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
    "W6": (WT / "PROVENANCE-glmm-utilities.md", "project notes (rma.glmm and utilities comparison record)"),
    "PYV17": (PLAN / "PYFIX17-VERIFY.md", "project notes (second-person check of conv_fivenum and selmodel stepcon, round 17)"),
    "PYV18": (PLAN / "PYFIX18-VERIFY.md", "project notes (second-person check of conv_fivenum and selmodel stepcon, round 18)"),
    "TR": (HERE / "records" / "tr-tests.md", "test record of the newly translated groups (R-oracle tests run for this site build)"),
    "FRESH": (FR.QUOTE_FILE, FR.SOURCE_LABEL),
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
    "hatvalues": "For rma.mv, the 3 December comparison builds the model with the variance components held at R's estimates, so it checks the hat matrix itself but not the estimation of those components. "
                 "The 27 November records disagreed about rma.mv hatvalues; they no longer stand behind this name.",
    "ranef": "For an rma_mv fit, ranef hands the fit to ranef_mv, so the rma_mv cases of the comparisons are counted for ranef_mv (see that page); "
             "there the returned tables read as R's data frames do (column names pi.lb and pi.ub in printed text, as before, and since 16 December 2026 also in the data-frame view, to_dict()), while keys() keeps the underscore spelling. "
             "The same underscore spelling is still the only one for the tables of ranef on an rma_uni fit, which were not changed.",
    "ranef_mv": "ranef(fit) on an rma_mv fit calls this function, so the rma_mv cases of ranef in the methods, fits, resid-influence and WP5 comparisons are counted here. "
                "R returns a list of data frames; here each table is a list-type result object. Its printed text already used R's column names (intrcpt, se, pi.lb, pi.ub) before 16 December 2026; the only change since then is that to_dict() (the data-frame view) uses them too (it had spelled pi_lb and pi_ub). "
                "The two cases of the fits comparison that failed on that spelling (mvranef/kon, mvranef/berkey) now match R (largest difference 7.2e-16); that rerun is the one of 16 December 2026 at git commit 6c4b8e49, "
                "run on miniconda Python 3.13.2 (NumPy 2.3.3, SciPy 1.16.2, Accelerate, macOS arm64), while this site and its checks were built on Python " + sys.version.split()[0] + " (NumPy " + np.__version__ + "). "
                "keys() keeps the spelling with underscores (pi_lb, pi_ub), as every list-type result of the package does; fr.pi_lb and fr['pi.lb'] both work. "
                "The label rests on both readings: the fits comparison reads the data-frame view (to_dict, R's names), and the resid-influence comparison reads keys() with R's names mapped to underscores "
                "(its 41 ranef_mv cases pass on that spelling; renaming keys() made 20 of them fail, because that comparison maps R's names to underscores). "
                "No value differs. The spelling of keys() is a remaining difference from R's names(): dots written as underscores is the package's documented convention for function and argument names (COMPATIBILITY.md), "
                "but COMPATIBILITY.md does not list it for the members of result objects, so it is a known small gap, not a documented difference.",
    **{n: extra_pages.FIT_STORY for n in ("fitstats", "logLik", "deviance", "AIC", "BIC", "df_residual", "fitted")},
    "nobs": extra_pages.FIT_STORY + extra_pages.NOBS_EXTRA,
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
    "conv.fivenum: the record says it needed packages that were absent then and was not verified. Since then its methods qe, bc, mln and blue were translated and compared with fresh R runs by a second person (blue, bc, mln to about 5e-15, qe to about 1e-10; see the conv_fivenum page).",
    M_LEAD, [("MORNING", "| helpers, conv, fmt, transf"), ("MORNING", "| W1 helpers")],
    ["1120", "1121", "conv.fivenum"],
    "The group is reported as a whole; the reports do not give a per-function breakdown. "
    "The pass count (1121) is one above the R case count (1120) and the reports do not explain this.")
rec("conv_fivenum", "conv.fivenum (methods blue, bc, mln and qe)",
    "192 calls for blue, bc and mln (fresh R 5.3-4 runs, 5 seeds); 8 tables and 200 random inputs for qe",
    "192 of 192 calls equal R: worst relative gap 3.4e-15 (blue), 4.5e-15 (bc), 4.1e-15 (mln); qe: R's distribution chosen in 200 of 200 random inputs, mean and SD within 7.8e-11 (normal, log-normal, Weibull) and within 1.0e-5 (gamma)",
    "qe with the gamma distribution differs from R by up to 1.0e-5 (an earlier sweep of 300 inputs saw up to 1.7e-4) because SciPy stands in for R's qgamma. The methods qe, bc and mln need the optional add-on metafor-estmeansd, which carries its own licence (GPL-3.0-or-later); the main package is GPL-2.0-only.",
    "re-run by a second person (not the author)",
    [("PYV17", "| 1a | conv_fivenum blue / bc / mln"), ("PYV18", "| 3 | conv_fivenum qe carry-over")],
    ["192", "3.4e-15", "4.5e-15", "4.1e-15", "7.8e-11", "200/200", "1.0e-5"],
    "The check was made after the translation by someone other than its author; the saved test file of the Python package also compares these calls with stored R output.")
rec("rtet", "tetrachoric correlation / conv.2x2 (RTET)",
    "not stated in the reports read", "W1 rtet suite: 3 pass, 0 fail",
    "RTET agrees to 2e-9 on the same arm64 machine only. R on arm64 uses fused multiply-adds; the Python code mirrors them and matches R on arm64 only.",
    M_LEAD, [("MORNING", "| W1 rtet"), ("MORNING", "The tetrachoric and `conv_2x2`")],
    ["3 / 0", "arm64"])
rec("reshape", "reshape (to.long, to.wide, to.table, rcalc, bldiag)",
    "978", "979 (me)", "none", M_LEAD,
    [("MORNING", "| reshape (to.long"), ("MORNING", "| W1 reshape")], ["978", "979"],
    "The pass count (979) is one above the R case count (978) and the reports do not explain this.")
rec("uni", "rma.uni and rma.ls",
    "409", "401",
    "ls-norm flat likelihood (alpha2 -37.2 vs R -24.2, rel 0.54); measure=GEN (R reads a yi attribute JSON cannot carry); ls link=identity, optbeta and randhet were not implemented when this was recorded; they are available now and equal R on 28 fresh cases (second check, 1 December).",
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
_PLOT_RE = ("W3", "Data and shapes agree with R. Rendering is a re-draw, not a pixel copy.")


def plot(key, label, marker, rc, py, gap, must):
    rec(key, label, rc, py, gap, "lane report only (W3 re-ran its own suites; the lead did not)",
        [("W3", marker), _PLOT_RE], must, PLOT_NOTE)


plot("p_radial", "radial (uni, mh, peto; mods = R error)", "| radial (uni, mh, peto", "9", "9", "none", ["| 9 | 9 |"])
plot("p_labbe", "labbe", "| labbe |", "7", "7", "none", ["| 7 | 7 |"])
plot("p_baujat", "baujat", "| baujat |", "8", "8", "none", ["| 8 | 8 |"])
plot("p_llplot", "llplot (GEN, OR; PETO/RR/RD = R errors)", "| llplot (GEN", "7", "5",
     "llplot.OR: Py 3.3e-10 rel; llplot.OR.scale: Py 1.9e-10. R's BiasedUrn dFNCHypergeo rounding; both implementations agree with 40-digit mpmath to 1e-15.",
     ["| 7 | 5 |", "3.3e-10", "1.9e-10"])
plot("p_qqnorm", "qqnorm (envelope=FALSE)", "| qqnorm (envelope", "8", "8", "envelope=TRUE was not implemented when this was recorded; it is now (7 fresh R cases, envelope with a new seed equal to R to 6e-14).", ["| 8 | 8 |"])
plot("p_regplot", "regplot", "| regplot |", "8", "8", "none", ["| 8 | 8 |"])
plot("p_addpoly", "addpoly (default, rma, predict)", "| addpoly (default", "6", "6", "dist/preddist were not implemented when this was recorded; they are now, and were checked on fresh R cases.", ["| 6 | 6 |"])
plot("p_plotrma", "plot.rma.uni / mh / peto", "| plot.rma.uni/mh/peto", "6", "6", "qqplot panel only in Python.", ["| 6 | 6 |"])
plot("p_infl", "plot.infl.rma.uni", "| plot.infl.rma.uni", "6", "6", "none stated for Python.", ["| 6 | 6 |"])
plot("p_gosh", "gosh + plot.gosh", "| gosh + plot.gosh", "7", "7",
     "Python refit H2 differs from R for 36 of 511 DL subsets (R uses Q/(k-1)); random subsets and the mods pairs layout were not implemented when this was recorded; random subsets are now identical to R's (second check, 1 December). The 7 of 7 count and this recorded difference are not reconciled in the reports.", ["| 7 | 7 |", "36 of 511"])
plot("p_cumul", "cumul data, plot.cumul, forest.cumul", "| cumul data, plot.cumul", "12", "12",
     "none stated (cumul is W4's; W3 wrote private copies).", ["| 12 | 12 |"])
plot("p_profile", "plot.profile", "| plot.profile", "2", "2", "These 2 cases cover the plotting step only. The profile calculation that feeds the plot is counted separately under profile (30 of 30 cases there), and that record lists profile plots as NOT VERIFIED. So the plotting step matched R in 2 of 2 recorded cases, and the plot as a whole is not verified.", ["| 2 | 2 |"])
plot("p_forest", "forest.rma, forest.default", "| forest.rma, forest.default", "35", "34",
     "forest.mods2: R's own fit error (cond ~5e5), Py 1.0e-10 abs; the report says Python is closer to the exact value than R, but no exact value or calculation is shown here, so that claim is unchecked on this site. forest.default has no separate comparison on record.", ["| 35 | 34 |", "1.0e-10"])
plot("p_funnel", "funnel.rma / funnel.default", "| funnel.rma/default", "28", "28",
     "funnel.mv only matches with R's sigma2 (0.313243533, not the REML optimum) held fixed; free fit differs 2.5e-8. So 28 of 28 does not mean every option matched R without that setting, and the free-fit difference (2.5e-8) is above 1e-10.", ["| 28 | 28 |", "2.5e-8"])

rec("influence", "influence family (rma.uni, mh, peto, mv): hatvalues, weights, rstandard, rstudent, influence, cooks.distance, dfbetas, leave1out, cumul",
    "446 (group total)", "recorded as 'all' (W4 report). MORNING.md: 'all (689 pass, 3 digits failures in my run)'. W4 re-run: 692 / 0. These pass counts are larger than the 446 R cases and are not reconciled with them; 'all' also sits beside the listed gaps, so read it as a reported result, not as a verified match.",
    "rma.mv reestimate=TRUE needs rtol 1e-4 (gap 2.7e-5). cumul ci.ub about 1.7e-9 with the badly conditioned year moderator (W4 follow-up, not reproduced since). W4 gaps on W2's oracle: influence ids for a subset fit (got 1,2,3 want 1,3,4) and no print method for leave1out results (that last item is older than the leave1out Example page, which prints the main table with print() and reproduces R's printed text; the group has no recorded tolerance, and the worked example's largest difference, 4.26e-13, is for that one example only).",
    "re-run by the lead and by W4 (the two reports differ slightly: 689 pass / 3 fail vs 692 / 0)",
    [("W4", "| influence family rma.uni"), ("MORNING", "| influence family (rma.uni, mh, peto, mv)")],
    ["446", "689", "2.7e-5"],
    "Python now exposes the diagnostics suite's influence generics at top level (the project notes (univariate-model comparison record) follow-up, 2026-11-27). "
    "The group label includes rma.mv, but the project's records disagree about rma.mv hatvalues and ranef (the multivariate-model record lists them as not done; the diagnostics group line names rma.uni only, and its suite totals, 689 pass / 3 fail and later 692 / 0, are not broken down by model), so a match with R for the rma.mv part is not established. "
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
    [("W4", "| profile.rma.uni, profile.rma.mv"), ("W4", "selmodel beta/tau2 1e-7")], ["30", "1.3e-6", "profile mv 1e-5"],
    "NOT VERIFIED (W4 report): profile options pred/blup/time and plots.")
rec("selmodel", "selmodel.rma.uni, all 17 BFGS types", "212 (35 R errors)", "208",
    "212 R cases minus 208 matched leaves 4 cases. The report's \"4 not implemented\" counts these 4 R cases, not optimisers: they used optimisers that were not implemented in Python when this was recorded (Nelder-Mead, nlminb and stepcon, which need the R packages Rsolnp or nloptr). Nelder-Mead, nlminb and stepcon have been added since (stepcon is a translation of Rsolnp; two second-person checks compared it with fresh R runs, see the Limitations page).", M_LEAD,
    [("W4", "| selmodel.rma.uni, all 17"), ("W4", "selmodel beta/tau2 1e-7")], ["212", "208", "1e-7"],
    "NOT VERIFIED (W4 report): confint.rma.uni.selmodel.")
rec("permutest", "permutest.rma.uni (exact, random, permci)", "50", "50", "none recorded for the 50 cases", M_LEAD,
    [("W4", "| permutest.rma.uni (exact")], ["50"],
    "Random numbers: the random version uses the code's own copy of R's generator (set.seed, Mersenne-Twister, sample), so the same seed gives R's permutations; "
    "only if you pass rng= does it use NumPy's generator, and then the draws do not match R's. The report counts the random case among the 50 matched cases.")
rec("permutest_ls", "permutest.rma.ls", "22", "18",
    "LSA6 x4: rma.ls refits fail at different permutations (W2 rma.ls); p-values differ up to 14%.",
    "lane report only", [("W4", "| permutest.rma.ls |")], ["22", "18", "14%"])
rec("profile_ls", "profile.rma.ls", "16", "14",
    "W2 rma.ls optimum worse at extreme alpha; LS_fix, LS_mods.",
    "lane report only", [("W4", "| profile.rma.ls |")], ["16", "14"])
rec("profile_sel", "profile.rma.uni.selmodel", "17", "17", "none", "lane report only",
    [("W4", "| profile.rma.uni.selmodel")], ["17"])
rec("mv_ll", "rma_mv: likelihood at R's estimates (rtol 1e-8)", "96 (Python)", "96 of 96 (1 override: two-UN-HCS QM 3.7e-7)",
    "two-UN-HCS QM 3.7e-7 (Python, overridden). The 96 of 96 counts this case as a match only through the override: its difference (3.7e-7) is above the stated rtol of 1e-8, so against the stated tolerance it is 95 matching and 1 with a measured gap.", "lane report only",
    [("W5", "| rma_mv, likelihood at R's estimates")], ["96 of 96", "3.7e-7"])
rec("mv_fit", "rma_mv: full fits (struct, test, dfs, R, sparse, cvvc, fixed)", "101 without R error", "99 of 101",
    "R's nlminb stops short: about 1e-6 to 1e-4 relative in p-values and tau2 (163 per-case overrides in tests/port/data/rma_mv_tol_overrides.json). sp-SPGAU: R stops on a flat spot, Python reaches a better optimum, so it does not reproduce R. two-UN-HCS: R's near-singular fit differs from Python's. sp-SPLIN: R's nlminb fails, Python returns a fit.",
    "lane report only",
    [("W5", "| rma_mv, full fits"), ("W5", "- sp-SPGAU"), ("W5", "- two-UN-HCS"), ("W5", "- sp-SPLIN"), ("W5", "- Overrides: Python 163")],
    ["101", "99 of 101", "163"],
    "The report says 99 of 101 matched, but its gap text names three structures that differ (sp-SPGAU, two-UN-HCS, sp-SPLIN) and ucminf among the R-error cases, so the counts are not reconciled. "
    "The 163 override entries are entries in a tolerance file; the report does not say how they relate to the 101 cases. "
    "The reports record that R's nlminb routine (compiled Fortran code in R) is not reproduced exactly: optimizer='nlminb', the default, is accepted, but its steps are not a copy of R's; the user accepted the documented gaps for now (the project notes (multivariate-model comparison record)).")
rec("mv_err", "rma_mv: R errors reproduced as errors", "11 (7 need missing R packages, skipped)", "2 of 4",
    "ucminf (both ports), sp-SPLIN (Python only).", "lane report only",
    [("W5", "| rma_mv, R errors reproduced")], ["2 of 4", "ucminf"])
rec("vcalc", "vcalc (matrix/list rho, nearpd, sparse, rvars, time/grp)", "32", "32 of 32 (1e-10)", "none", "lane report only",
    [("W5", "| vcalc (matrix/list rho")], ["32 of 32"])
rec("matreg", "matreg (n and V branches, cov, means, ztor, nearpd, formula)", "23", "23 of 23 (1e-10)",
    "none; print/summary/confint/predict were NOT VERIFIED (not ported) when this was recorded; all four are ported now and count as Done in the 1 December ledger.", "lane report only",
    [("W5", "| matreg (n and V branches")], ["23 of 23"])
rec("glmm_fit", "rma_glmm fits", "334 scored (336 listed; 2 of the 336 not run in the W6 provenance table)",
    "136 of the 334 scored cases within 1e-4 (lane). The other 198 are above 1e-4: they are recorded as measured gaps and guarded by a known-gaps file, not as matches.",
    "glmerCtrl maxfun UM.FS pval gap 0.73; CM.EL QE.Wld 0.39, and 1.6e14 on bobyqa and nlm FE; scaleX FALSE CM.AL vb 1.02; IRR hart cor pval relative gap 35 (35 means a 3500% relative difference from R's value); UM.RS se relative gap up to 0.10 (10%). The 336 cases are those listed; 334 were scored. These are Python-only gaps (MORNING.md section 5).",
    "lane report only", [("MORNING", "| rma_glmm fits"), ("W6", "| rma.glmm total"), ("MORNING", "- Python rma_glmm: glmerCtrl"),
                         ("MORNING", "- Python rma_glmm UM.RS")],
    ["336", "136", "198", "0.73", "0.10"],
    "This record is older than the latest engine changes and was not re-counted. A newer check by a second person on 2 December (fresh R runs, 278 of the 336 cases are fits): 178 within 1e-4 of R and 105 within 1e-6, and R's errors reproduced in 52 of 53 cases. "
    "Maximum-likelihood CM.EL estimates are about 1e-10 from R, but R's own standard errors and Wald-type tests for CM.EL come from a numerical Hessian (numDeriv) whose default step is too small for coefficients near zero, "
    "so R's default values are not exact there (verified independently on 4 December: for the BCG data R prints a Wald-type heterogeneity statistic of 268.45, which changes with the order of the studies, from 177.6 to 275.0; the exact value is 163.0895, "
    "which Python returns and which R gives with hessianCtrl=list(r=4), 163.0902, or r=2, 163.0895). On near-zero heterogeneity whether a fit succeeds or stops with R's error differs by platform.")
rec("glmm_meth", "methods of rma_glmm", "677", "677 within 1e-4 (lane)", "none", "lane report only",
    [("W6", "| methods of rma.glmm"), ("MORNING", "| rma_glmm methods")], ["677"])
rec("util_opt", "getmfopt / setmfopt and option effects", "61 (getmfopt / setmfopt); 11 (option effects)",
    "58 of 61 pass, 3 not run; option effects 11 of 11", "none among the cases run", "lane report (W6 provenance); MORNING.md quotes '7 pass, 0 fail (me)' for the utilities suite",
    [("W6", "| getmfopt / setmfopt"), ("W6", "| option effects"), ("MORNING", "| utilities (getmfopt")], ["61", "58", "11"])
rec("emm", "emmprep", "27 listed (the report does not say whether the 8 not implemented are among them, so the total number of cases is not stated)", "27 within 1e-4; 8 not implemented",
    "emmprep joint tests and contrasts not covered (MORNING.md section 9). In the 1 December ledger emmprep is Done (own EmmGrid class; only emmeans() on the grid was checked).", "lane report only",
    [("W6", "| emmprep |"), ("MORNING", "| utilities (getmfopt")], ["27", "8 not ported"],
    "The report gives 27 cases within 1e-4 and 8 not implemented.")
rec("reporter", "reporter (R Markdown text and error messages)", "11 (Rmd text, line by line); 13 (error messages)",
    "11 of 11 and 13 of 13", "reporter to PDF needs pdflatex and is not verified.", "lane report only",
    [("W6", "| reporter Rmd text"), ("W6", "| reporter error messages"), ("MORNING", "| utilities (getmfopt")], ["11", "13", "pdflatex"])

# --------------------------------------------------------------------------------------
# Fresh comparisons of 3 December 2026 (docs-port/fresh_records.py, records in docs-port/records/fresh).  For the names a fresh group covers, the fresh group
# replaces the 27 November group; the old records stay on disk (MORNING.md and the lane reports) and stay in this file as RETIRED, which no name points at.
# Old groups that no fresh group replaces keep their record (listed below RETIRE).  Re-run after a lane re-runs: python docs-port/tools/integrate_fresh.py
# Where a name sits in several groups, the weakest label wins (final_labels), as before.  Nothing here decides a label: STRUCT below does.
# --------------------------------------------------------------------------------------
RETIRE = ["escalc", "escalc_methods", "helpers", "conv_fivenum", "rtet", "reshape", "methods", "mhpeto", "print", "influence", "bias", "robust",
          "profile", "profile_ls", "profile_sel", "vcalc", "matreg", "glmm_meth",
          # Phase 2 (plots and fits records, 3 and 4 December 2026): each group below is replaced, name for name, by fresh groups (fresh_records._PLOT_SPEC and _FIT_SPEC)
          "p_forest", "p_funnel", "p_radial", "p_labbe", "p_baujat", "p_qqnorm", "p_regplot", "p_plotrma", "p_infl", "p_cumul",
          "uni", "selmodel", "permutest", "permutest_ls", "mv_ll", "mv_fit", "mv_err", "glmm_fit",
          # 11 December 2026: retired at the request of the user (the options lane record-w2-options-emm-reporter replaces it; getmfopt and setmfopt now come from that fresh record)
          "util_opt"]
# Old groups that stay (no fresh record covers them): p_llplot, p_addpoly, p_gosh, p_profile, emm, reporter.
# 17 December 2026 (E2; user rulings of 16 and 17 December 2026, all yes): four more lane-report groups are retired, because fresh groups cover every name they stood behind:
# p_addpoly and p_gosh (the plot-data comparison covers addpoly, plot_gosh and gosh), emm and reporter (the options, emm and reporter comparison covers emmprep and reporter).  The file names the groups with
# the fresh groups that replace them; check.py pins it, recomputes that every name behind a retired group keeps a fresh group, and runs negative controls.  Old records stay on disk.
E2_RETIRE_FILE = HERE / "e2_retire_17dec.json"
E2_RETIRE: dict = {}
E2_RETIRE_BAD = ""       # why the file could not be read (check.py reports it as a claim problem; the groups are then not retired)
if E2_RETIRE_FILE.exists():
    try:
        _e2r = json.loads(E2_RETIRE_FILE.read_text(encoding="utf-8"))
        if not (isinstance(_e2r, dict) and isinstance(_e2r.get("groups"), dict) and all(isinstance(_k, str) and isinstance(_v, dict) for _k, _v in _e2r["groups"].items())):
            raise ValueError("expected an object with a 'groups' object of objects")
        E2_RETIRE = _e2r["groups"]
        RETIRE = RETIRE + [k for k in E2_RETIRE if k in REC and k not in RETIRE]
    except (OSError, ValueError) as _ex:
        E2_RETIRE_BAD = f"{type(_ex).__name__}: {_ex}"
# 19 December 2026 (E2b; owner ruling of 18 December 2026, yes): two more lane-report groups are retired, p_profile and p_llplot, because the fresh groups profmat_plot_profile (260 cases) and plotdat_llplot (53 cases)
# cover plot_profile and llplot.  Same form as e2_retire_17dec.json (which stays unedited and pinned); check_e2b.py pins the file, recomputes that each name keeps a fresh group, and runs negative controls.
E2B_RETIRE_FILE = HERE / "e2b_retire_19dec.json"
E2B_RETIRE: dict = {}
E2B_RETIRE_BAD = ""
if E2B_RETIRE_FILE.exists():
    try:
        _e2br = json.loads(E2B_RETIRE_FILE.read_text(encoding="utf-8"))
        if not (isinstance(_e2br, dict) and isinstance(_e2br.get("groups"), dict) and all(isinstance(_k, str) and isinstance(_v, dict) for _k, _v in _e2br["groups"].items())):
            raise ValueError("expected an object with a 'groups' object of objects")
        E2B_RETIRE = _e2br["groups"]
        RETIRE = RETIRE + [k for k in E2B_RETIRE if k in REC and k not in RETIRE]
    except (OSError, ValueError) as _ex:
        E2B_RETIRE_BAD = f"{type(_ex).__name__}: {_ex}"
RETIRED: dict[str, dict] = {k: REC.pop(k) for k in RETIRE}


def _keep(*ks):
    """the groups typed in a put() line that are not retired by e2_retire_17dec.json or e2b_retire_19dec.json"""
    return [k for k in ks if k not in E2_RETIRE and k not in E2B_RETIRE]


FRESH = FR.build()
FR.check_quote_file(FRESH)
_IPRINT = [k for k, v in FR.ITEM_PARENT.items() if v == "infl_bias_print"]     # the per-function groups of the printed influence and bias results
for _k, _r in FRESH.items():
    rec(_k, _r["label"], _r["rc"], _r["py"], _r["gap"], _r["who"], [("FRESH", f"| {_k} |")], [str(_r["cases"]), str(_r["passes"])],
        (_r["note"] + (" " if _r["note"] else "") + (f"Tolerance not recorded for this group: {_r['tol_issue']}." if _r.get("tol_issue") else "")))

# Newly translated groups: one record per group module whose R-oracle test was run for this build (docs-port/records/tr-tests.md).
# A group whose test ran with no failure is labelled "Checked against R (translation test, N of M)" (status_policy "tr"); a group with a
# failure, or whose test did not run, stays NOT VERIFIED and the reference page cites the test as text.
TR_ROW = re.compile(r"^\| (tr_\w+) \| (\S+) \| (\d+) tests \| (\d+) passed \| (\d+) failed \| (\d+) skipped \| (.*) \|$")
TR_GROUPS: dict[str, dict] = {}
for _ln in _LINES["TR"]:
    _m = TR_ROW.match(_ln.strip())
    if not _m:
        continue
    _mod, _tf, _a, _p, _f, _s, _ns = _m.groups()
    _a, _p, _f, _s = int(_a), int(_p), int(_f), int(_s)
    _key = _mod
    TR_GROUPS[_key] = dict(cases=_a, passes=_p, fail=_f, skip=_s, names=[x.strip() for x in _ns.split(",")])
TR_NOT_RUN = [ln.split("|")[1].strip() for ln in _LINES["TR"] if re.match(r"^\| tr_\w+ \| \S+ \| not run \|", ln.strip())]
TR_OK = {k for k, g in TR_GROUPS.items() if g["fail"] == 0 and g["passes"] > 0}     # groups whose translation test passed

# Verify the typed tokens occur in the quoted source lines (integrity check; failing stops the build).
for _k, _r in list(REC.items()) + list(RETIRED.items()):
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
    "conv_fivenum": dict(cases=192, passes=192, tol=None, gaps=False),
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
    "profile": dict(cases=30, passes=30, tol=None, gaps=True, tol_part="rtol 1e-5 for the rma.mv cases only"),
    "selmodel": dict(cases=212, passes=208, tol="1e-7", gaps=True),
    "permutest": dict(cases=50, passes=50, tol=None, gaps=False),
    "permutest_ls": dict(cases=22, passes=18, tol=None, gaps=True),
    "profile_ls": dict(cases=16, passes=14, tol=None, gaps=True),
    "profile_sel": dict(cases=17, passes=17, tol=None, gaps=False),
    "mv_ll": dict(cases=96, passes=96, tol="1e-8", gaps=True),
    "mv_fit": dict(cases=101, passes=99, tol=None, gaps=True, tol_part="163 per-case override entries, almost all between 1e-6 and 1e-4 relative, but no single tolerance for the group",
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
for _k in RETIRE:
    STRUCT.pop(_k)
for _k, _r in FRESH.items():
    # a record whose counts do not add up goes to policy() as "counts not reconciled"; one whose tolerance is not in the record has no tolerance: neither can read Measured
    STRUCT[_k] = dict(cases=_r["cases"], passes=_r["passes"], tol=_r["tol"], gaps=_r["gaps"], set_aside=len(_r.get("set_aside") or []))
    if _r.get("count_issues"):
        STRUCT[_k]["unrec"] = (lambda c, p, _i="; ".join(_r["count_issues"]): _i)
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
    REC_STATUS[_k] = SP.policy(_st["cases"], _st["passes"], _st["tol"], _st["gaps"], _u(_st["cases"], _st["passes"]) if _u else None, _st.get("tol_part"), _st.get("set_aside", 0))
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
# Each family names the Verification row(s) it belongs to; that row shows the same wording in its Tolerance line (check.py compares them).
TOL_FAMILIES = []     # the four families of the 27 November records (selmodel, rma_mv fits, rma_mv likelihood, rma_glmm fits) belonged to groups that the Phase 2 fits record replaces;
#                       the fresh groups carry one tolerance per kind of quantity, written before the run (FRESH_TOL_TEXT below), with no per-case override.
for _n, _t, _ev, _must, _keys in TOL_FAMILIES:
    _blob = "\n".join(find_line(f, m) for f, m in _ev)
    for _tok in _must:
        if _tok not in _blob:
            raise SystemExit(f"TOL_FAMILIES {_n!r}: token {_tok!r} not in its evidence line")
    assert all(k in REC for k in _keys), _keys
TOL_TEXT = "; ".join(f"{n}: {t}" for n, t, _e, _m, _k in TOL_FAMILIES)
TOL_SENT = f"Looser tolerances, as the records give them: {TOL_TEXT}. " if TOL_TEXT else ""
# RTET's 2e-9 is how closely it agreed with R, not a tolerance the record sets; it is said once, in these words, wherever tolerances are listed.
RTET_NOTE = ("In the 27 November record the tetrachoric correlation (RTET) agreed with R to 2e-9 on Apple-silicon Macs only (an agreement, not a tolerance). "
             f"The 3 December comparison, on the same kind of Mac, used a tolerance of {FR.TOL_ESCALC} and found RTET equal to R except in the four zero-cell cases listed in the escalc group; "
             "neither record says how closely RTET matches on other computers.")
# The tolerances of the 3 December comparison: one per kind of quantity, written before the run and never changed for a single case (every number comes from fresh_records)
FRESH_TOL_TEXT = (f"3 December comparison, one tolerance per kind of quantity: {FR.TOL_ESCALC} for most groups; {FR.TOL_MH} for rma_mh, rma_peto and the methods of rma_uni and rma_ls; "
                  f"{FR.TOL_MV} for rma_mv; {FR.TOL_GLMM} for rma_glmm; {FR.TOL_RP} for robust, profile, confint and matreg; printed text is compared exactly. "
                  "The plots and fits records of 3 and 4 December use relative 1e-10 with absolute 1e-12 for the plot calls and for closed-form fits and their methods (kind A), "
                  "and relative 1e-6 with absolute 1e-8 for optimiser, root-finding and permutation results (kind B: rma_mv, rma_glmm, rma_ls, selmodel, permutest and clubSandwich on rma_mv); "
                  "printed text is compared line by line; none has a per-case override")


# The linear-algebra library behind the reference values and behind the package (14 December 2026, owner's ruling: R with Apple's vecLib stays the ground truth, and the site says so).
# Facts checked on 14 December 2026: R 4.6.0 and 4.5 on this Mac have libRblas -> libRblas.vecLib.dylib (re-exports Accelerate) and their own libRlapack.  The documentation environment
# (the repo .venv: Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1) lists /System/Library/Frameworks/Accelerate.framework in otool -L for NumPy and for SciPy's _fblas and _flapack, and
# numpy.show_config() names accelerate for BLAS and LAPACK.  The comparison RECORDS do not show that this holds for the runs that made them: most records state Python 3.13.2, NumPy 2.3.3
# (and SciPy 1.16.2 where named) run in the metafor-py-m2 worktree, a few state Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1 (the repo .venv); the counts are computed by py_env_counts(); no record names the BLAS of the Python side
# (several set OPENBLAS_NUM_THREADS=1, which proves nothing about the library that was loaded).  Four GLMM records (record-glmm-links-py-fresh.json, its -r2, record-r12-gl.json and
# record-r14-gl.json) name R's BLAS as libBLAS.dylib; the other records do not name it.  So: only the documentation environment was checked for Accelerate; nothing is claimed for the comparison runs.
def py_env_counts() -> dict:
    """How many of the comparison records state which Python stack (read from the record files, not typed)."""
    n = {"records": 0, "py313": 0, "scipy313": 0, "py314": 0, "none": 0}
    for f in sorted(FR.DIR.glob("record-*.json")):
        t = f.read_text(encoding="utf-8")
        a = bool(re.search(r"python 3\.13\.2", t, re.I) and re.search(r"numpy 2\.3\.3", t, re.I))
        b = bool(re.search(r"3\.14\.8", t) and re.search(r"numpy 2\.5\.5", t, re.I))
        assert not (a and b), f"{f.name}: states both Python stacks"
        n["records"] += 1
        n["py313"] += a
        n["scipy313"] += bool(a and re.search(r"scipy 1\.16\.2", t, re.I))
        n["py314"] += b
        n["none"] += not (a or b)
        n["r7"] = n.get("r7", 0) + f.name.startswith("record-r7-")
    return n


_PYENV = py_env_counts()
BLAS_NOTE = ("Reference values and the linear-algebra library (BLAS). The R reference values were computed with R 4.6.0 (24 April 2026) on macOS arm64; the clubSandwich group of the robust comparison used R 4.5.2 "
             "with clubSandwich 0.6.1. On that machine R's BLAS is Apple's vecLib (R's libRblas is linked to its vecLib build), and its LAPACK is the reference LAPACK that R bundles. Most comparison records do not name "
             "the BLAS; the five GLMM link records that do (four, and the rerun of 15 December 2026) give R's as libBLAS.dylib (vecLib). The Python package uses NumPy and SciPy. "
             f"Of the {_PYENV['records']} comparison records, {_PYENV['py313']} state Python 3.13.2 and NumPy 2.3.3 ({_PYENV['scipy313']} also give SciPy 1.16.2), in a separate development worktree or, for the reruns of 13 and 15 December 2026, on an export of a commit; "
             f"{_PYENV['py314']} state the Python 3.14.8 / NumPy 2.5.5 / SciPy 1.18.1 stack; {_PYENV['none']} state no Python or NumPy version. "
             f"Before 15 December 2026 none of them named the BLAS of the Python side; the {_PYENV['r7']} records of the post-fix rerun of 15 December 2026 (commit d85341f4, macOS arm64) state their run stack, and in each run NumPy and SciPy used Apple's Accelerate for BLAS and LAPACK. NumPy's macOS arm64 builds may use "
             "Apple's Accelerate or OpenBLAS. The environment that was checked is the documentation environment (Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1): its NumPy and SciPy link to Apple's Accelerate framework "
             "for BLAS and LAPACK, which is not R's build or call path. For the earlier comparison runs the BLAS was not recorded, and none of the Python-against-R comparisons on this site was repeated with another BLAS, "
             "so the effect of the library on these comparisons has not been measured. (The three-way comparison page of this site reports a different measurement: R compared with itself on a different BLAS, for rma.mv fits.) "
             "Last-bit differences in matrix products and solves are possible. That is a possible cause, not a confirmed cause of any single gap on this site. "
             "R with vecLib is the ground truth throughout: the Python values are not adjusted to follow a different BLAS.")


def tol_show(k: str) -> str:
    """The tolerance line of record k on the Verification page: the family wording if the record belongs to one, else the record's own."""
    fam = [t for _n, t, _e, _m, keys in TOL_FAMILIES if k in keys]
    if fam:
        return "; ".join(fam)
    st = STRUCT[k]
    return st["tol"] or st.get("tol_part") or "none recorded"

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
# A name missing from the shared map is placed in its own group with a warning; the build never stops for it.
UNPLACED_SECTION = "Not placed in a section yet"
UNPLACED_DESC = "Exported names that the shared name map does not list yet, so their R counterpart and section are not known."
UNMAPPED = [n for n in EXPORTS if n not in NAMEMAP]
if UNMAPPED:
    print(f"WARNING: {len(UNMAPPED)} exported name(s) not in shared/name-map.json, placed under '{UNPLACED_SECTION}': {', '.join(UNMAPPED)}", file=sys.stderr)
for _n in UNMAPPED:
    NAMEMAP[_n] = {"r_names": [], "primary_r": None, "rd": None, "section": UNPLACED_SECTION, "r_class": None, "in_py": True, "in_jl": False}
if any(not NAMEMAP[n]["in_py"] for n in EXPORTS) or (SHARED / "exports-py.txt").read_text().split() != EXPORTS:
    print("WARNING: shared/name-map.json or shared/exports-py.txt is stale for the Python exports; run shared/build_shared.py", file=sys.stderr)


def section_of(name):
    return NAMEMAP[name]["section"] or FINAL_SECTION


ASSIGN: dict[str, tuple[str, list[str], str | None]] = {}   # name -> (section, record keys, R name override)


def put(section, names, recs=(), rname=None):
    """recs: the groups typed here.  The per-function groups of a name (fresh_records.item_keys_of: its own cases of the method, influence, bias, print and
    na.action comparisons, each case counted for the function its R call ends in) are appended for every name, so they are not typed in the lines below."""
    for n in names.split():
        if n in ASSIGN:
            raise SystemExit(f"duplicate assignment {n}")
        ks = list(recs) + FR.item_keys_of(n)
        if FR.item_keys_of(n):
            # the first group of a name is the one the evidence file quotes; for a name with per-function groups, put a group that has an unmatched case or a listed
            # gap first, so that the quoted group is one that explains the label (the order changes no label: a name carries the weakest label of all its groups)
            ks.sort(key=lambda k: 0 if (k not in FRESH or FRESH[k]["gaps"]) else 1)
        ASSIGN[n] = (section_of(n), ks, rname)


# Effect sizes, transformations, data prep
put(S_ES, "escalc", ["escalc"], "escalc")
put(S_ES, "summary_escalc aggregate_escalc head_escalc cbind_escalc rbind_escalc getitem_escalc dollar_assign_escalc", ["escalc_methods"])
put(S_ES, "Escalc escalc_info new_escalc copy_escalc register_escalc_methods unregister_escalc_methods default_digits")
put(S_ES, " ".join(n for n in EXPORTS if n.startswith("transf_")), ["helpers_transf"])
put(S_ES, "conv_delta", ["conv_delta"])
put(S_ES, "conv_wald", ["conv_wald"])
put(S_ES, "conv_2x2", ["conv_2x2"])
put(S_ES, "conv_fivenum", ["conv_fivenum"])
put(S_ES, "to_long", ["reshape_long"])
put(S_ES, "to_wide", ["reshape_wide"])
put(S_ES, "to_table", ["reshape_table"])
put(S_ES, "rcalc", ["rcalc"])
put(S_ES, "blsplit bldiag", ["reshape_blocks", "reshape_blocks_rp"])
put(S_ES, "vcalc", ["vcalc"])
# Model fitting
put(S_FIT, "rma rma_uni", ["fits_uni", "fits_uni_print", "fits_ls", "fits_ls_print", "methods_print"])     # + meth_fit
put(S_FIT, "rma_mh rma_peto", ["mhpeto"])
put(S_FIT, "rma_mv", ["fits_mv", "fits_mv_print", "mv_methods_print"])                               # + meth_mv_fit
put(S_FIT, "rma_glmm", ["fits_glmm", "fits_glmm_print", "glmm_methods_print"])                       # + meth_glmm_fit
put(S_FIT, "matreg", ["matreg"])
put(S_FIT, "RmaUni RmaLs RmaMv RmaMh RmaPeto RmaGlmm ListRma Matreg")
# Plots
put(S_PLOT, "forest", ["plots_forest"])                 # + plots_na_forest
put(S_PLOT, "funnel", ["plots_funnel"])
put(S_PLOT, "radial", ["plots_radial"])
put(S_PLOT, "labbe", ["plots_labbe"])
put(S_PLOT, "baujat", ["plots_baujat"])
put(S_PLOT, "llplot", _keep("p_llplot"))
put(S_PLOT, "qqnorm", ["plots_qqnorm"])
put(S_PLOT, "regplot", ["plots_regplot"])
put(S_PLOT, "addpoly", _keep("p_addpoly"))
put(S_PLOT, "gosh plot_gosh", _keep("p_gosh"))
put(S_PLOT, "plot_rma", ["plots_plotrma"])
put(S_PLOT, "plot_infl", ["plots_infl"])
put(S_PLOT, "plot_cumul", ["plots_cumul"])             # its na.action cases are forest(cumul(fit)) calls: counted for forest
put(S_PLOT, "plot_profile", _keep("p_profile"))
# Publication bias
put(S_PUB, "trimfill ranktest fsn tes")                # bias_<fn>, iprint_<fn>
put(S_PUB, "regtest")                                  # bias_regtest, iprint_regtest, fits_uni_m_regtest
put(S_PUB, "selmodel", ["fits_selmodel", "fits_sel_print"])      # no case of the selmodel methods group ends in selmodel()
# Inference
put(S_INF, "anova predict")                            # meth_<fn>, fits_uni_m_<fn>, fits_ls_m_<fn>, fits_sel_m_<fn>
put(S_INF, "blup")
put(S_INF, "ranef")
put(S_INF, "confint", ["confint_varcomp"])
put(S_INF, "permutest", ["fits_permutest"])
put(S_INF, "permutest_ls", ["fits_permutest_ls"])      # owner decision 8 (14 December 2026): the permutest record is split by R model class
put(S_INF, "robust", ["robust", "fits_club"])
# Diagnostics
put(S_DIAG, "influence dfbetas leave1out cumul")      # infl_<fn>, iprint_<fn>
put(S_DIAG, "rstandard")
put(S_DIAG, "rstudent")
put(S_DIAG, "hatvalues")
put(S_DIAG, "cooks_distance")
put(S_DIAG, "hc hettest vif")
put(S_DIAG, "profile", ["profile"])                    # + fits_uni_m_profile
put(S_DIAG, "profile_rma_ls", ["profile_ls"])          # + fits_ls_m_profile
put(S_DIAG, "profile_selmodel", ["profile_sel"])       # + fits_sel_m_profile
# Print
put(S_PRINT, "print_escalc format_escalc", ["escalc_methods"])
# Extractors
put(S_EXT, "coef fitstats weights")                    # weights: also infl_weights
put(S_EXT, "vcov residuals")
put(S_EXT, "fitted logLik deviance AIC BIC nobs")      # meth_<fn>, fits_uni_m_<fn>
put(S_EXT, "df_residual model_matrix")                 # meth_df_residual, meth_model_matrix
# Convenience
put(S_CONV, "fmtp fmtp2 fmtt fmtx", ["helpers_fmt"])
put(S_CONV, "replmiss dfround", ["helpers_utils"])
put(S_CONV, "vec2mat", ["reshape_blocks_rp"])
put(S_CONV, "getmfopt setmfopt")
put(S_CONV, "emmprep", _keep("emm"))
put(S_CONV, "reporter", _keep("reporter"))
put(S_CONV, "reporter_rmd get_digits space_on load_metadat list_metadat EmmGrid")
# Other: Python-only containers and constants
put(S_OTH, "NA IMPLEMENTED AttrArray NamedVector RDataFrame RStrVec RFactor RMatrix RFrame Factor RArray RSparse RList NamedVec")

# Translated groups added on 2026-11-28 (tr_* modules): no recorded comparison with R yet, so NOT VERIFIED; the section comes from the name map
put(S_OTH, "contrmat pairmat cmicalc deltamethod DeltaMethod coef_deltamethod vcov_deltamethod render_deltamethod print_deltamethod")
put(S_OTH, "se se_default se_rma formula_rma model_matrix_rma update_rma simulate_rma update_formula deparse_formula fit_call")
put(S_OTH, "RmaCall rnorm subset_list_rma set_list_rma head_list_rma tail_list_rma as_data_frame_list_rma as_matrix_list_rma as_vcovmat vcov_mat")
put(S_OTH, "subset_vcovmat format_vcovmat as_data_frame_anova as_data_frame_list_anova format_list_anova print_list_anova as_data_frame_confint as_data_frame_list_confint as_data_frame_vif as_data_frame")
put(S_OTH, "as_matrix summary_matreg format_matreg format_summary_matreg print_matreg confint_matreg format_confint_matreg print_confint_matreg predict_matreg format_predict_matreg")
put(S_OTH, "print_predict_matreg SummaryMatreg ConfintMatreg PredictMatreg render_rma_mv render_summary_rma_mv abbreviate confint_rma_mv ConfintMvError ranef_mv")
put(S_OTH, "weights_mv residuals_mv anova_mv cooks_distance_mv dfbetas_mv render_fsn render_regtest render_ranktest render_tes render_hc")
put(S_OTH, "render_hettest render_vif render_infl render_bias_result render_permutest render_gosh render_profile render_selmodel format_real confint_selmodel")
put(S_OTH, "plot_selmodel SelmodelCIError plot_permutest plot_vif points_regplot plot_rma_mv plot_rma_glmm qqnorm_rma_mv qqnorm_rma_glmm")

# Names not assigned above (newly exported): their own section from the map, and the record of their group's R-oracle test if one was run.
_TR_OF = {n: k for k, v in TR_GROUPS.items() for n in v["names"]}
_late = [n for n in EXPORTS if n not in ASSIGN]
if _late:
    print(f"WARNING: {len(_late)} exported name(s) had no hand assignment; placed by the name map ({sum(1 for n in _late if n in _TR_OF)} with an R-oracle test record)", file=sys.stderr)
for _n in _late:
    put(None, _n, [])
_missing = [n for n in EXPORTS if n not in ASSIGN]
_extra = [n for n in ASSIGN if n not in EXPORTS]
if _missing or _extra:
    raise SystemExit(f"assignment mismatch: missing={_missing} extra={_extra}")
# the names of every fresh group, as fresh_records.NAMES lists them, must be the names assigned to it here (transf_* are filled in by prefix)
for _k in FRESH:
    _want = set(FR.NAMES.get(_k, [n for n in EXPORTS if n.startswith("transf_")] if _k == "helpers_transf" else []))
    _have = {n for n, (_s, ks, _r) in ASSIGN.items() if _k in ks}
    if _want != _have:
        raise SystemExit(f"fresh group {_k}: names assigned {sorted(_have)} differ from fresh_records.NAMES {sorted(_want)}")
for _k in [k for k in RETIRE if k not in FRESH]:
    _still = [n for n, (_s, ks, _r) in ASSIGN.items() if _k in ks]
    if _still:
        raise SystemExit(f"retired group {_k} is still assigned to {_still}")
# Verification rows follow the order of the reference sections: the groups of the first name assigned to them come first
_order: list[str] = []
for _n, (_s, _ks, _r) in ASSIGN.items():
    for _k in _ks:
        if _k not in _order:
            _order.append(_k)
_order += [k for k in REC if k not in _order]
_reordered = {k: REC[k] for k in _order}
REC.clear()
REC.update(_reordered)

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


SOURCE_REPO = "https://github.com/itchyshin/metafor-py"
SOURCE_REF = "main"          # the one place to change the branch or tag the source links point at


def _defining(obj):
    """The function that really defines ``obj``: a closure made by a wrapping decorator (its code is named after the
    wrapper, not after the export, as in _record_call and _guard) is followed through ``__wrapped__`` to the function
    it wraps; a function written under its own name (a dispatcher such as profile) is kept."""
    while (inspect.isfunction(obj) and getattr(obj, "__wrapped__", None) is not None
           and obj.__code__.co_name != obj.__name__):
        obj = obj.__wrapped__
    return obj


def _constant_lines(name: str, obj):
    """File and line range of the top-level assignment that defines an exported constant (NA, IMPLEMENTED): the module
    under src/metafor whose attribute of that name is the exported object itself."""
    import ast
    import importlib
    for f in sorted((WT / "src" / "metafor").glob("*.py")):
        text = f.read_text(encoding="utf-8")
        if not re.search(rf"^{re.escape(name)}\s*=", text, re.M):
            continue
        mod = "metafor" if f.stem == "__init__" else f"metafor.{f.stem}"
        if getattr(importlib.import_module(mod), name, None) is not obj:
            continue
        for node in ast.parse(text).body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
                return f.resolve(), node.lineno, node.end_lineno
    return None


def source_link(obj, name: str | None = None) -> str:
    """A link to the file and line range of a function or class on GitHub, or "" when it is not defined under src/metafor.
    Functions are located through their own code object (inspect.getsourcelines would follow __wrapped__ but keep the
    wrapper's file, which gives line numbers of one file applied to another)."""
    obj = _defining(obj)
    try:
        if name is not None and not callable(obj) and _constant_lines(name, obj):
            f, start, end = _constant_lines(name, obj)
            lines = [""] * (end - start + 1)
        elif inspect.isfunction(obj):
            f = Path(obj.__code__.co_filename).resolve()
            start = obj.__code__.co_firstlineno
            src = f.read_text(encoding="utf-8").splitlines(keepends=True)
            lines = inspect.getblock(src[start - 1:])
        else:
            f = Path(inspect.getsourcefile(obj) or "").resolve()
            lines, start = inspect.getsourcelines(obj)
        rel = f.relative_to((WT / "src" / "metafor").resolve())
    except (TypeError, OSError, ValueError):
        return ""
    n_file = len(f.read_text(encoding="utf-8").splitlines())
    if start + len(lines) - 1 > n_file:            # the code object does not belong to the file on disk (generated)
        return ""
    url = f"{SOURCE_REPO}/blob/{SOURCE_REF}/src/metafor/{rel.as_posix()}#L{start}-L{start + len(lines) - 1}"
    if os.environ.get("METAFOR_PUBLISH"):   # the published site: the public repository does not hold these files, so the location is plain text, not a link
        return f'<p class="src-link">Defined in <code>{esc(rel.name)}</code>, lines {start} to {start + len(lines) - 1}.</p>'
    return f'<p class="src-link"><a href="{url}">Source on GitHub</a></p>'


SIG_WIDTH = 79


def wrap_sig(s: str, width: int = SIG_WIDTH, indent: str = "    ") -> str:
    """Wrap one call or signature line the way a Python formatter would: when it is longer than ``width``, the
    arguments go on the following lines with a hanging indent, broken only after the commas that separate arguments
    (commas inside brackets or quotes are kept), and the closing parenthesis (with any trailing comment) on its own
    line. Joining the lines back (no space after "(" or before ")", one space after each comma) gives the input."""
    if len(s) <= width or "(" not in s:
        return s
    i = s.index("(")
    depth, quote, parts, cur, end = 0, None, [], "", None
    for k in range(i, len(s)):
        c = s[k]
        if quote:
            cur += c
            if c == quote and s[k - 1] != "\\":
                quote = None
            continue
        if c in "\"'":
            quote = c
        elif c in "([{":
            depth += 1
            if depth == 1:
                continue
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                end = k
                break
        elif c == "," and depth == 1:
            parts.append(cur.strip())
            cur = ""
            continue
        cur += c
    if end is None:
        return s
    if cur.strip():
        parts.append(cur.strip())
    if not parts:
        return s
    lines, line = [], indent
    for j, a in enumerate(parts):
        piece = a + ("," if j < len(parts) - 1 else "")
        if line.strip() and len(line) + len(piece) > width:
            lines.append(line.rstrip())
            line = indent
        line += piece + " "
    lines.append(line.rstrip())
    return s[:i + 1] + "\n" + "\n".join(lines) + "\n" + s[end:]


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


# internal class names that docstrings use for what a reader sees as a plain result (neither is exported)
_INTERNAL_TYPES = [(re.compile(r"\b([Aa]) W\d+Result object\b"), r"\1 result object"), (re.compile(r"\b([Aa]) W\d+Result\b"), r"\1 result object"),
                   (re.compile(r"\bW\d+Result\b"), "result object"),
                   (re.compile(r"\b([Aa]) PlotData object \(a dictionary whose"), r"\1 dictionary (whose"),
                   (re.compile(r"\b([Aa]) PlotData object\b"), r"\1 dictionary of plot data"), (re.compile(r"\b([Aa]) PlotData\b"), r"\1 dictionary of plot data"),
                   (re.compile(r"\bPlotData\b"), "dictionary of plot data")]


def public_text(t: str) -> str:
    """Reader text without internal type names or internal helper names (a method dispatched by a generic is named by its R method)."""
    for pat, rep_ in _INTERNAL_TYPES:
        t = pat.sub(rep_, t)
    for fn, (rn, gen_) in _HIDDEN_IMPL.items():
        t = re.sub(r"(?<![\w.])" + re.escape(fn) + r"\(\)", rn, t)
        t = re.sub(r"(?<![\w.])" + re.escape(fn) + r"\(", gen_ + "(", t)
        t = re.sub(r"(?<![\w.])" + re.escape(fn) + r"(?![\w(])", rn, t)
    return t


def doc_html(doc: str) -> str:
    """Docstring as written (numpydoc headings, parameter lists and doctests keep their line breaks)."""
    return '<pre class="docstring">' + esc(public_text(inspect.cleandoc(doc))) + "</pre>"


def raw(h: str) -> str:
    """A raw HTML block for MyST."""
    assert "```" not in h
    return "```{raw} html\n" + h.strip("\n") + "\n```\n"


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower())


STATUS_LABEL = {"none": SP.DISPLAY["nv"]}
TIER: dict[str, dict] = {}      # export name -> dict(head, label, css, text): ONE wording per name, used on the reference page, the index, the Verification page and the Compared with R page
_FINAL: dict = {}
_ENTRY_KEY = {"measured": "measured", "matches": "matches", "partly": "partly", "not verified": "nv", "not applicable": "na"}


# An old Compared-with-R entry records the 27 November suites.  When every exported name it covers has only fresh (3 December) groups, the entry no longer takes part in
# the weakest-member rule: the fresh group replaces the old record for those names, and the entry shows the label of its names.  False restores the old behaviour.
SUPERSEDE_ENTRIES = True
# Names held at their group label by the owner's ruling of 14 December 2026 (anova was released the same day: "Yes, release anova"): they never read "Measured, K cases set aside", their set-aside entries in setaside_wire.json stay on file
# unedited, and their own Compared with R entries keep their label.  The reason is printed on the page of each name (HELD_REASON).
HELD_NAMES = frozenset()      # 16 December 2026: the hold on hettest is released by the owner's ruling of 16 December 2026 (its two cases are set aside under R1 on a 20-seed run of that day, setaside_add_l1_16dec.json); was frozenset({"hettest"})
HELD_REASON = {
    "hettest": ("Two cases of hettest are entered for setting aside in the owner's list, but while this hold stands neither is counted as set aside. The first, uk2_REML/hettest/boot=False, returns a missing value where R returns a number. An earlier record attributed this to a residual-degrees-of-freedom rule applied too widely; that cause was wrong. "
                "The cause is last-bit differences from R's LAPACK and BLAS arithmetic: at k = 2 with REML the information matrix is near-singular, whether R's solve() stops depends on an rcond at the 2.2e-16 edge (R itself gives NA in 12 of 20 jittered seeds), "
                "and rma's tau2 differs from R's in the last bits (0.017050000000000003 against 0.01705000000000001). The other, uk2_REML/hettest/boot=False,test=wald, is recorded as R returning a missing value where the package returns a number. "
                "Until the first is resolved, neither case is counted as set aside. render_hettest, which has the same two cases in printed form, also reads Partly matches R. Both cases stay on file."),
}

# Names whose label is decided by their OWN groups alone (owner's ruling of 14 December 2026: "a name whose own record groups all read Measured must read Measured even when it
# shares a generic umbrella name with a Partly group").  final_labels() merges every group that shares an exported name, and a name then takes the weakest label of the merge.
# The three names below each share one group (and so the merge) with the generic names `se` and `as_data_frame`, whose OTHER groups hold recorded gaps; their own groups
# matched in every case.  The list is explicit on purpose: a name enters it only by a typed line and a reason here, and the build stops if one of its own groups is not Measured.
# cooks_distance_mv is NOT in the list: it shares the group ri_cooks_distance_fresh with cooks_distance, whose group infl_cooks_distance holds the failing rma_mv leave-one-out
# cases of cooks.distance.rma.mv, the very R function that cooks_distance_mv stands for, so it keeps the merged label (Partly matches R).
# 17 December 2026 (E2): the three names below were listed here while their merged groups held recorded gaps (se.rma standard errors, the as_data_frame family).  After the rerun of 17 December every case of
# those merged groups matched, so the merge reads Measured by itself and a listing has no effect; check.py asks for the removal.  The entries are kept as comments, with their reasons:
#   "se_default": its groups share the group wp5_se_default with se
#   "as_data_frame_list_anova", "as_data_frame_vif": their groups sit in the as_data_frame family
# The rule itself (a name whose own groups all matched reads Measured although a merged group is weaker) stays in the code, with an empty list.
OWN_GROUP_NAMES: dict = {}


# The R function each OWN_GROUP_NAMES name stands for.  A failing case of this very function in any group merged with the name would be a case of the name's own, and the build stops.
OWN_R_FUNCTION = {"se_default": "se.default", "as_data_frame_list_anova": "as.data.frame.list.anova.rma", "as_data_frame_vif": "as.data.frame.vif.rma"}
_REC_JSON: dict = {}


def _record_json(fid: str) -> dict:
    if fid not in _REC_JSON:
        _REC_JSON[fid] = json.loads((FR.DIR / FR._F[fid]).read_text(encoding="utf-8"))
    return _REC_JSON[fid]


def merged_failing_cases(name: str) -> dict:
    """What the groups merged with a name of OWN_GROUP_NAMES contain, read from the record files: {"groups": [keys], "fails": {(record id, case id): R function},
    "own": (passed, cases) of the name's own R function in those records}.  The build stops when a failing id of a merged group is not listed with its R function in its record,
    when a failing case is a call to the name's own R function, or when the name's own function has a case that did not pass."""
    own_fn = OWN_R_FUNCTION[name]
    groups = sorted(set(ASSIGN[name][1]) | {g for k in ASSIGN[name][1] for g in final_labels()["comp_groups"][k]})
    fails: dict = {}
    fids = set()
    for k in groups:
        fr = FRESH.get(k) or {}
        fid, ids = fr.get("file_id"), fr.get("failed_ids")
        if fid is None or ids is None:
            raise SystemExit(f"OWN_GROUP_NAMES: {name}: the failing cases of the merged group {k} are not listed in its record, so their functions cannot be shown")
        fids.add(fid)
        fn_of = {}
        for f in _record_json(fid)["failures"]:
            if fn_of.setdefault(f["id"], f.get("fn")) != f.get("fn"):
                raise SystemExit(f"OWN_GROUP_NAMES: {name}: case id {f['id']!r} is listed with two functions in the record of {fid}")
        for i in ids:
            if not fn_of.get(i):
                raise SystemExit(f"OWN_GROUP_NAMES: {name}: failing case {i!r} of the merged group {k} has no R function in its record")
            if fn_of[i] == own_fn:
                raise SystemExit(f"OWN_GROUP_NAMES: {name}: failing case {i!r} of the merged group {k} is a call to {own_fn}, the name's own R function; remove it from the list")
            fails[(fid, i)] = fn_of[i]
    p = c = 0
    for fid in sorted(fids):
        bf = _record_json(fid).get("by_function", {}).get(own_fn)
        if bf:
            if bf["failed"] or bf["passed"] + bf.get("skipped", 0) != bf["cases"] or bf.get("skipped", 0):
                raise SystemExit(f"OWN_GROUP_NAMES: {name}: {own_fn} has {bf['failed']} failed and {bf.get('skipped', 0)} skipped of {bf['cases']} cases in the record of {fid}")
            p, c = p + bf["passed"], c + bf["cases"]
    if not c:
        raise SystemExit(f"OWN_GROUP_NAMES: {name}: no record of the merged groups lists cases of {own_fn}")
    return {"groups": groups, "fails": fails, "own": (p, c)}


def own_group_label(name: str) -> str:
    """The label of a name of OWN_GROUP_NAMES: the weakest label of its own groups and of its own Compared with R entries that are not superseded and not 'not verified' /
    'not applicable' (the entries that join the merge in final_labels()).  Groups that only share an exported name with it do not count."""
    labs = [REC_STATUS[k][0] for k in ASSIGN[name][1]]
    labs += [l for _r, l in final_labels()["ent_own_by_name"].get(name, []) if l not in ("nv", "na")]
    lab = SP.weakest(labs)
    if lab != "measured":
        raise SystemExit(f"OWN_GROUP_NAMES: {name} is listed as Measured from its own groups, but its own groups and entries give {lab!r}; remove it from the list")
    merged_failing_cases(name)
    return lab


def own_group_note_text(name: str) -> str:
    """The sentence block printed on the page of a name of OWN_GROUP_NAMES: why it reads Measured although a group that shares an exported name with it does not."""
    ks = ASSIGN[name][1]
    own = "; ".join(f'the group "{REC[k]["label"]}" ({STRUCT[k]["passes"]} of {STRUCT[k]["cases"]} cases matched)' for k in ks)
    other = []
    for x in final_labels()["why"].get(ks[0], []):
        m = re.search(r'the group "([^"]+)"', x)
        other.append(f'"{m.group(1)}"' if m else x)
    mg = merged_failing_cases(name)
    own_fn = OWN_R_FUNCTION[name]
    by_fn: dict = {}
    for fn in mg["fails"].values():
        by_fn[fn] = by_fn.get(fn, 0) + 1
    fn_list = "; ".join(f"{fn} ({n} case{'' if n == 1 else 's'})" for fn, n in sorted(by_fn.items(), key=lambda t: (-t[1], t[0])))
    return (f"Every case of the groups assigned to this name matched: {own}, and so did this function's own cases inside the merged groups ({own_fn}: {mg['own'][0]} of {mg['own'][1]} cases); "
            f"every failing case in the merged groups is a call to another function: {fn_list}. "
            f"When groups are merged through a shared exported name, a name normally takes the weakest label of the merge, and here the merge holds {len(other)} group(s) that read "
            f"{SP.DISPLAY['partly']}: " + "; ".join(other) + ". "
            "Those gaps are recorded for the other functions' cases, not for this name's own cases, so by the owner's per-name ruling of 14 December 2026 this name is labelled from its own groups alone. "
            "The merged groups keep their own labels (see the Verification page) and nothing in them is edited or hidden.")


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
    sup: dict = {}
    for i, (_f, e) in enumerate(items):
        ekey[i] = _ENTRY_KEY[extra_pages.eff(e)[0]]
        etg[i] = extra_pages.ref_targets(e, EXPORTS, NAMEMAP)
        sup[i] = bool(SUPERSEDE_ENTRIES and ekey[i] not in ("nv", "na") and etg[i]
                      and all(ASSIGN[n][1] and all(k in FRESH for k in ASSIGN[n][1]) for n in etg[i]))
        if ekey[i] in ("nv", "na") or sup[i]:
            continue
        for n in etg[i]:
            if ASSIGN[n][1]:
                union(("e", i), ("k", ASSIGN[n][1][0]))
    base = {("k", k): REC_STATUS[k][0] for k in REC}
    base.update({("e", i): ekey[i] for i in ekey if ekey[i] not in ("nv", "na") and not sup[i]})
    members: dict = {}
    for x in base:
        members.setdefault(find(x), []).append(x)
    comp = {r: SP.weakest(base[x] for x in xs) for r, xs in members.items()}
    key_label = {k: comp[find(("k", k))] for k in REC}
    # the set-aside noise cases (group key, case id) of every group in the same component: a name whose component reads Measured shows them as "Measured, K cases set aside"
    sa_comp: dict = {}
    for r, xs in members.items():
        sa_comp[r] = [(x[1], i) for x in xs if x[0] == "k" for i in (FRESH.get(x[1], {}).get("set_aside") or [])]
    key_setaside = {k: sa_comp[find(("k", k))] for k in REC}
    comp_groups = {k: sorted(x[1] for x in members[find(("k", k))] if x[0] == "k") for k in REC}      # the groups merged with group k (same component)
    ent_label, ent_nv = {}, {}
    for i, (f, e) in enumerate(items):
        # an entry that covers several exported names carries the weakest of them: a covered name with no record (NOT VERIFIED) makes the entry NOT VERIFIED
        ent_nv[(f, e["r_name"])] = [n for n in etg[i] if not ASSIGN[n][1]]
        own = (ekey[i] if ekey[i] in ("nv", "na") else
               SP.weakest(key_label[ASSIGN[n][1][0]] for n in etg[i]) if sup[i] else comp[find(("e", i))])
        ent_label[(f, e["r_name"])] = SP.weakest([own, "nv"]) if (ent_nv[(f, e["r_name"])] and own != "na") else own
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
    ent_by_name, ent_own_by_name = {}, {}
    for i, (f, e) in enumerate(items):
        for n in etg[i]:
            ent_by_name.setdefault(n, []).append((e["r_name"], ekey[i]))
            if not sup[i] or n in HELD_NAMES:      # an entry that is superseded for the name's own label (it does not join the name's group) never decides that label
                ent_own_by_name.setdefault(n, []).append((e["r_name"], ekey[i]))
    _FINAL.update(key=key_label, set_aside=key_setaside, comp_groups=comp_groups, entry=ent_label, why=why, ent_by_name=ent_by_name, ent_own_by_name=ent_own_by_name, ent_nv=ent_nv,
                  superseded={(f, e["r_name"]): sup[i] for i, (f, e) in enumerate(items)})
    return _FINAL


def entry_label_for(fstem: str, e: dict) -> str:
    """Hook for extra_pages: the final label key of a Compared-with-R entry.  A superseded entry takes the label of the names it covers: when every one of them reads
    "Measured, K cases set aside" (name_label 'mk') or Measured (an OWN_GROUP_NAMES name), the entry reads Measured too (entry_show then prints the set-aside label), so entry and reference page never differ."""
    lab = final_labels()["entry"][(fstem, e["r_name"])]
    if lab not in ("measured", "nv", "na") and final_labels()["superseded"][(fstem, e["r_name"])]:
        tg = extra_pages.ref_targets(e, EXPORTS, NAMEMAP)
        if tg and all(name_label(n) in ("mk", "measured") for n in tg):
            return "measured"
    return lab


extra_pages.ENTRY_LABEL = entry_label_for
extra_pages.ENTRY_SUPERSEDED = lambda fstem, e: final_labels()["superseded"][(fstem, e["r_name"])]
extra_pages.ENTRY_NV = lambda fstem, e: final_labels()["ent_nv"][(fstem, e["r_name"])]
extra_pages.NAME_LABEL = lambda n: name_label(n)
extra_pages.NAME_DISPLAY = lambda n: name_display(n)
extra_pages.R_PAGE_FOR = lambda r: ((links_data()["by_r_name"].get(r) or {}).get("r") or {}).get("reference") or ""
extra_pages.R_EXPORTS = lambda r: r_exports_for(r)       # defined with the help-page data below; called only after import


def name_set_aside(name: str) -> list:
    """[(group key, case id)] of the unmatched cases set aside as R numerical noise for a name whose label is Measured (empty for every other name)."""
    keys = ASSIGN[name][1]
    if not keys:
        return []
    if name in WIRED_NAMES and final_labels()["key"][keys[0]] != "measured":
        return name_noise_set_aside(name)
    if final_labels()["key"][keys[0]] != "measured":
        return []
    return list(final_labels()["set_aside"][keys[0]])


# ---- Measured with R-noise cases set aside, by name (rule of 12 December 2026: "count R-noise names") --------------------------------------------------------
# A name listed in noise_wire.json reads "Measured, K cases set aside" when EVERY failing case of EVERY group that covers it is a case that the jitter-test evidence table of the
# name shows to be R noise (a random relative 1e-12 on every non-integer input of the R call, 20 seeds, live R 5.3-4; R's own value moves by at least the gap to this package).
# The decision is made for the name alone: the groups themselves keep their own label (Partly matches R), and no other name that shares a group with it changes.
NOISE_WIRE = json.loads((HERE / "noise_wire.json").read_text(encoding="utf-8"))
NOISE_WIRE_NAMES = frozenset(NOISE_WIRE)


def _noise_rows(name: str) -> dict:
    """{group key: {case id}} of the cases that the evidence table of the name shows to be R noise (verdict NOISE, and R's movement at least the gap where both are numbers)."""
    rows = [ln.split("\t") for ln in (HERE / NOISE_WIRE[name]["evidence_file"]).read_text(encoding="utf-8").splitlines() if ln.strip()]
    out: dict = {}
    for r in rows[1:]:
        if not r[-1].upper().startswith("NOISE"):
            continue
        try:
            if float(r[4]) < float(r[3]):
                continue
        except ValueError:
            pass
        out.setdefault(r[0].split(" (")[0].strip(), set()).add(r[2 if rows[0][0] == "record_group" else 1])
    return out


def name_noise_set_aside(name: str) -> list:
    """[(group key, case id)] of the failing cases set aside for a name of noise_wire.json or setaside_wire.json, or [] when any failing case of any covering group is not set aside
    (or any covering group is weaker than Measured for another reason).  The cases and their rules: name_set_aside_detail()."""
    return [(k, i) for k, i, _r, _e, _n in name_set_aside_detail(name)]


# ---- Measured with cases set aside under the owner's four rules of 12 December 2026 (planning/w5/EVENING-DAY5.md; DECISIONS-OPEN-13dec.md rows 1-4) ----------------
# setaside_wire.json: {name: {"cases": {group key: [{"case": id, "rule": "R1".."R4", "evidence": text, "note": text}]}}}.  Each entry counts like a noise_wire.json case: a name
# reads "Measured, K cases set aside" only when EVERY failing case of EVERY group that covers it is set aside under some rule (noise wire, a rule below, or the record's own
# R-noise set-aside), the group's failing ids are KNOWN (the record lists them all; never assumed), its tolerance is recorded and its counts agree.  The records are not
# edited and the groups keep their own label; each set-aside case is listed on the name's page with its rule in plain words, its evidence and its note.
SETASIDE_RULES = {
    "R1": ("R unstable", "R's own result turns NA, jumps to another optimum, or moves by at least the gap when every non-integer input of the R call is moved by a random "
                         "relative 1e-12 (seeds 1 to 20; seed 0 reproduces the stored R value), including at a parameter boundary, with R's values per seed as evidence"),
    "R2": ("R fault, not copied", "R itself errors or misbehaves here (shown with R's own error or output and why it is a fault of R), and this package keeps working behaviour "
                                  "instead of copying the fault"),
    "R3": ("printed digit flip", "a printed case that differs from R only in last-digit flips, where every number behind the flipped text in the same case matches R within "
                                 "the record's tolerance or is shown to be R noise; R's text and this package's text are shown side by side with the numbers"),
    "R4": ("glmm optimiser end point", "an rma_glmm case where this package's fit lies inside the spread of R's own lme4 end points across R's own optimiser settings "
                                       "(at least: default, bobyqa with a tight rhoend, Nelder_Mead tight, nloptwrap), and R's spread exceeds the gap"),
}
# METAFOR_SETASIDE_WIRE names another file of the same form (tests only: the wiring can be tried without editing the shared file)
JSON_BAD: list = []      # merge c (16 December 2026): pinned overlay or evidence files that are not valid JSON; check.py reports each as a claim problem (no traceback); the file then counts as empty


def _jload(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        JSON_BAD.append(path.name)
        return {}


SETASIDE_WIRE = json.loads(Path(os.environ.get("METAFOR_SETASIDE_WIRE") or (HERE / "setaside_wire.json")).read_text(encoding="utf-8"))
for _n, _w in SETASIDE_WIRE.items():
    if _n not in ASSIGN or not isinstance(_w, dict) or set(_w) != {"cases"} or not isinstance(_w["cases"], dict) or not _w["cases"]:
        raise SystemExit(f"setaside_wire.json: {_n!r} is not an exported name with a non-empty 'cases' map")
    for _k, _items in _w["cases"].items():
        if _k not in ASSIGN[_n][1]:
            raise SystemExit(f"setaside_wire.json: {_n}: {_k!r} is not a group that covers this name ({ASSIGN[_n][1]})")
        _seen = set()
        for _it in _items:
            if (not isinstance(_it, dict) or set(_it) != {"case", "rule", "evidence", "note"} or _it["rule"] not in SETASIDE_RULES
                    or not all(isinstance(_it[f], str) and _it[f].strip() for f in ("case", "evidence", "note")) or _it["case"] in _seen):
                raise SystemExit(f"setaside_wire.json: {_n}/{_k}: each case needs a unique 'case', a 'rule' among {sorted(SETASIDE_RULES)}, and non-empty 'evidence' and 'note': {_it!r}")
            _seen.add(_it["case"])
# setaside_supersede_36fd8e7f.json (same form as setaside_wire.json): a later entry for a case that setaside_wire.json already holds.  setaside_wire.json is NOT edited; the page
# prints the later entry's evidence and note instead of the earlier one's (same name, group, case and rule; the case still counts once).  check.py recomputes every figure of a
# later note from the evidence file that the entry names.  Used for anova, whose earlier notes carry figures measured on an earlier source (rerun at commit 36fd8e7f, 14 December 2026).
SETASIDE_SUPERSEDE_FILE = HERE / "setaside_supersede_36fd8e7f.json"
SETASIDE_SUPERSEDED: dict = {}      # (name, group, case) -> the earlier entry, kept for check.py
if SETASIDE_SUPERSEDE_FILE.exists():
    for _n, _w in json.loads(SETASIDE_SUPERSEDE_FILE.read_text(encoding="utf-8")).items():
        for _k, _items in _w["cases"].items():
            _old = {_it["case"]: _i for _i, _it in enumerate((((SETASIDE_WIRE.get(_n) or {}).get("cases") or {}).get(_k)) or [])}
            for _it in _items:
                if (set(_it) != {"case", "rule", "evidence", "note"} or _it["case"] not in _old or _it["rule"] != SETASIDE_WIRE[_n]["cases"][_k][_old[_it["case"]]]["rule"]
                        or not all(isinstance(_it[f], str) and _it[f].strip() for f in ("case", "evidence", "note")) or (_n, _k, _it["case"]) in SETASIDE_SUPERSEDED):
                    raise SystemExit(f"{SETASIDE_SUPERSEDE_FILE.name}: {_n}/{_k}: an entry must replace an existing setaside_wire.json entry of the same case and rule, once: {_it!r}")
                SETASIDE_SUPERSEDED[(_n, _k, _it["case"])] = SETASIDE_WIRE[_n]["cases"][_k][_old[_it["case"]]]
                SETASIDE_WIRE[_n]["cases"][_k][_old[_it["case"]]] = _it
# setaside_retired_d85341f4.json (docs-wire-py-15dec): entries of setaside_wire.json whose case MATCHES R in the record read now (the post-fix rerun of 15 December 2026 on commit
# d85341f4).  A case that matches is no longer a failing case, so there is nothing to set aside: the entry is dropped from the name-level wiring and the page no longer lists it.
# setaside_wire.json is NOT edited (check.py pins its SHA-256); the retired entries stay on file there.  The build stops unless each retired entry names an existing entry of the same
# case and rule, the group's failing case ids are known and do not hold the case, and the record's own flip list (rerun_15dec_flips) shows the case changed to matched in that rerun.
_RETIRE_FILES = ((HERE / "setaside_retired_d85341f4.json", "rerun_15dec_flips"), (HERE / "setaside_retired_r21_16dec.json", "rerun_16dec_flips"), (HERE / "setaside_retired_merge_c_16dec.json", "rerun_16dec_flips"), (HERE / "setaside_retired_e2_17dec.json", "rerun_17dec_flips"), (HERE / "setaside_retired_p100_20dec.json", "rerun_20dec_flips"))     # p100 (20 December 2026): ls/bcg/optimizer=uobyqa of rma and rma_uni matches R after the UOBYQA translation (py-p100-uobyqa-20dec); the retired entry names record-p100-fits.json     # E2, 17 December 2026: the third file retires the entries whose case now matches after the rma.ls repair (rmals S1/S2)     # 16 December 2026 (py-r21-16dec): the second file retires the four REML_mods entries whose case now matches
# merge c (16 December 2026): the resid-influence record of 15 December (record-r7-ri.json) is superseded by record-r7c-ri.json, which keeps its rerun_15dec_flips; a retired entry that names the superseded record is read against the successor
_RETIRE_REC_ALIAS = {"record-r7-ri.json": "record-r7c-ri.json"}
for _k9, _o9 in FR._F9_PREV.items():     # 17 December 2026 (E2): a retired entry names the record of its day; the record read now is the e2 record of the same comparison
    for _o in {_o9, *(f"record-{_t}-{_k9}.json" for _t in ("r7", "r7b", "r7c", "r7d", "r8", "r14"))}:
        _RETIRE_REC_ALIAS[_o] = FR._F[_k9]
for _k10, _o10 in getattr(FR, "_F10_PREV", {}).items():     # 20 December 2026 (p100): the record read now is the p100 record of the same comparison; the retired entry's flip list is read from the record it names
    _RETIRE_REC_ALIAS[_o10] = FR._F[_k10]
    for _o, _n2 in list(_RETIRE_REC_ALIAS.items()):
        if _n2 == _o10:
            _RETIRE_REC_ALIAS[_o] = FR._F[_k10]
SETASIDE_RETIRED: dict = {}         # (name, group, case) -> the entry on file in setaside_wire.json, kept for check.py
for SETASIDE_RETIRE_FILE, _FLIPKEY in _RETIRE_FILES:
    if SETASIDE_RETIRE_FILE.exists():
        for _n, _w in _jload(SETASIDE_RETIRE_FILE).items():
            for _k, _items in _w["cases"].items():
                for _it in _items:
                    _on = [x for x in (((SETASIDE_WIRE.get(_n) or {}).get("cases") or {}).get(_k) or []) if x["case"] == _it.get("case")]
                    _fr = FRESH.get(_k) or {}
                    _fi = _fr.get("failed_ids")
                    _fid = _fr.get("file_id")
                    _flips = (json.loads((FR.DIR / FR._F[_fid]).read_text(encoding="utf-8")).get(_FLIPKEY) or {}) if _fid in FR._F else {}
                    if (set(_it) != {"case", "rule", "record", "note"} or len(_on) != 1 or _on[0]["rule"] != _it["rule"] or (_n, _k, _it["case"]) in SETASIDE_RETIRED
                            or ((_n, _k, _it["case"]) in SETASIDE_SUPERSEDED and SETASIDE_RETIRE_FILE.name != "setaside_retired_e2_17dec.json") or _fi is None or STRUCT[_k]["cases"] is None or STRUCT[_k]["passes"] is None
                            or len(_fi) != STRUCT[_k]["cases"] - STRUCT[_k]["passes"] or _it["case"] in _fi or (_it["record"] != FR._F.get(_fid) and _RETIRE_REC_ALIAS.get(_it["record"]) != FR._F.get(_fid))
                            or _it["case"] not in (_flips.get("to_matched") or []) or not (isinstance(_it["note"], str) and _it["note"].strip())):
                        raise SystemExit(f"{SETASIDE_RETIRE_FILE.name}: {_n}/{_k}: a retired entry must name one existing setaside_wire.json entry (same case and rule), the record read now, "
                                         f"and a case that is not failing there and changed to matched in its 15 December rerun: {_it!r}")
                    SETASIDE_RETIRED[(_n, _k, _it["case"])] = _on[0]
        for (_n, _k, _c) in SETASIDE_RETIRED:
            if _n in SETASIDE_WIRE and _k in SETASIDE_WIRE[_n]["cases"]:     # 16 December 2026: the loop runs once per retired file, over all entries so far
                SETASIDE_WIRE[_n]["cases"][_k] = [x for x in SETASIDE_WIRE[_n]["cases"][_k] if x["case"] != _c]
        for _n in list(SETASIDE_WIRE):
            SETASIDE_WIRE[_n]["cases"] = {k: v for k, v in SETASIDE_WIRE[_n]["cases"].items() if v}
            if not SETASIDE_WIRE[_n]["cases"]:
                del SETASIDE_WIRE[_n]
# setaside_add_vif_16dec.json (docs-wire-py-16dec): NEW entries (name vif) of the form of setaside_wire.json, from the 20-seed R jitter run of 16 December 2026; setaside_wire.json is NOT edited.
# Each entry must name a name and a group that exist, a case that setaside_wire.json does not already hold, rule R1, and the evidence file; check.py recomputes every note from the TSV.
SETASIDE_ADD_FILE = HERE / "setaside_add_vif_16dec.json"
SETASIDE_ADDED: dict = {}           # (name, group, case) -> entry, kept for check.py
if SETASIDE_ADD_FILE.exists():
    for _n, _w in _jload(SETASIDE_ADD_FILE).items():
        if _n not in ASSIGN or set(_w) != {"cases"} or _n in SETASIDE_WIRE:
            raise SystemExit(f"{SETASIDE_ADD_FILE.name}: {_n!r} must be an exported name with no entries on file in setaside_wire.json")
        for _k, _items in _w["cases"].items():
            if _k not in ASSIGN[_n][1]:
                raise SystemExit(f"{SETASIDE_ADD_FILE.name}: {_n}: {_k!r} is not a group that covers this name")
            for _it in _items:
                if (set(_it) != {"case", "rule", "evidence", "note"} or _it["rule"] != "R1" or not all(isinstance(_it[f], str) and _it[f].strip() for f in ("case", "evidence", "note"))
                        or (_n, _k, _it["case"]) in SETASIDE_ADDED):
                    raise SystemExit(f"{SETASIDE_ADD_FILE.name}: {_n}/{_k}: an added entry needs a unique case, rule R1, evidence and note: {_it!r}")
                SETASIDE_ADDED[(_n, _k, _it["case"])] = _it
        SETASIDE_WIRE[_n] = {"cases": {_k: list(_v) for _k, _v in _w["cases"].items()}}
# setaside_cmel_16dec.json (py-cmel-16dec, 16 December 2026): entries of rule R2 for the CM.EL cases whose R value comes from R's DEFAULT numerical Hessian (numDeriv, r = 16), the outlier among R's own
# settings.  Owner ruling of 16 December 2026 (option B of planning/w5/cmel-sheet-16dec/SHEET.md): R2 is read to cover a default numerical setting whose value R's own alternative settings contradict.
# Same form as setaside_wire.json (rule R2 only); merged into SETASIDE_WIRE after the retire layer.  setaside_wire.json is NOT edited.  The build stops unless each entry's evidence and note are the
# texts that cmel16.py makes from the evidence TSVs and the guard holds for every quantity of the case (the package matches a non-default R setting within the record's kind B tolerance; R's default
# is outside the range of the non-default values and does not match).  check.py recomputes every figure independently.
SETASIDE_CMEL_FILE = HERE / "setaside_cmel_16dec.json"
SETASIDE_CMEL: dict = {}            # (name, group, case) -> entry
CMEL_MISSING: list = []            # evidence files the CM.EL entries rest on that are not on file: check.py reports them as a claim problem (no traceback); the entries are then not loaded
if SETASIDE_CMEL_FILE.exists():
    import cmel16 as _cm
    CMEL_MISSING = [_f for _f in ("cmel-r2-evidence-R.tsv", "cmel-r2-evidence-port.tsv") if not (_cm.DIR / _f).is_file()]
if SETASIDE_CMEL_FILE.exists() and not CMEL_MISSING:
    import re as _re_cm
    for _n, _w in _jload(SETASIDE_CMEL_FILE).items():
        if _n not in ASSIGN or set(_w) != {"cases"} or not _w["cases"]:
            raise SystemExit(f"{SETASIDE_CMEL_FILE.name}: {_n!r} is not an exported name with a non-empty 'cases' map")
        for _k, _items in _w["cases"].items():
            if _k not in ASSIGN[_n][1]:
                raise SystemExit(f"{SETASIDE_CMEL_FILE.name}: {_n}: {_k!r} is not a group that covers this name")
            for _it in _items:
                _m = _re_cm.match(r"cmel16:([^:]+):([^:]+):([^;]+);", _it.get("evidence", ""))
                _qs = _m.group(3).split(",") if _m else []
                if (set(_it) != {"case", "rule", "evidence", "note"} or _it["rule"] != "R2" or not _m or _it["evidence"] != _cm.evidence_text(_m.group(1), _m.group(2), _qs)
                        or _it["note"] != _cm.note_text(_m.group(1), _m.group(2), _qs) or not all(_cm.figures(_m.group(1), _m.group(2), q)["ok"] for q in _qs)
                        or any(x["case"] == _it["case"] for x in ((SETASIDE_WIRE.get(_n) or {}).get("cases") or {}).get(_k, []))):
                    raise SystemExit(f"{SETASIDE_CMEL_FILE.name}: {_n}/{_k}: entry does not hold (rule R2, texts of cmel16.py, guard, no duplicate of an entry on file): {_it.get('case')!r}")
                SETASIDE_WIRE.setdefault(_n, {"cases": {}})["cases"].setdefault(_k, []).append(_it)
                SETASIDE_CMEL[(_n, _k, _it["case"])] = _it
# setaside_add_l1_16dec.json (py-l1-16dec): NEW entries under R1, R2 and R3 from the evidence of 16 December 2026 (20 seeds of live R 5.3-4 for the R1 and R3 cases, live R for the R2 case).
# Same form as setaside_wire.json.  A name may already hold entries in setaside_wire.json (forest, confint_selmodel, render_regtest): the new entries are added next to them, and a case that
# is already on file is refused.  Neither setaside_wire.json nor the vif file is edited.  check.py recomputes every note from the evidence file and pins both files by SHA-256.
SETASIDE_ADD_L1_FILE = HERE / "setaside_add_l1_16dec.json"
SETASIDE_ADDED_L1: dict = {}        # (name, group, case) -> entry, kept for check.py
SETASIDE_SUPERSEDED_L1: dict = {}   # (name, group, case) -> the earlier entry of setaside_wire.json that an entry of this file replaces (same case and rule), kept for check.py
# l1_withdrawn_merge_c_16dec.json (merge c, 16 December 2026): entries of the L1 overlay that are NOT wired in this build because the case no longer fails at the merged package.  The L1 entries of
# dfbetas (R3, the printed sign of zero) were measured at cb36cd69; with the scoped R-order arithmetic of d6415bd8 in the package the three cases print R's text (evidence file
# records/setaside-evidence-16dec/merge-c/remeasure-merged-16dec.tsv).  The overlay file itself is not edited; check.py pins both files and recomputes the withdrawal.
L1_WITHDRAWN_FILE = HERE / "l1_withdrawn_merge_c_16dec.json"
L1_WITHDRAWN: dict = _jload(L1_WITHDRAWN_FILE) if L1_WITHDRAWN_FILE.exists() else {}      # name -> {group: [case, ...]}
if SETASIDE_ADD_L1_FILE.exists():
    for _n, _w in _jload(SETASIDE_ADD_L1_FILE).items():
        if _n in L1_WITHDRAWN:      # withdrawn after the re-measurement at the merged package: every entry of the name must be listed, none is wired
            if {_k: sorted(x["case"] for x in _v) for _k, _v in _w["cases"].items()} != {_k: sorted(_v) for _k, _v in L1_WITHDRAWN[_n].items()}:
                raise SystemExit(f"{L1_WITHDRAWN_FILE.name}: {_n}: the withdrawn cases are not exactly the cases of the overlay entry")
            continue
        if _n not in ASSIGN or set(_w) != {"cases"}:
            raise SystemExit(f"{SETASIDE_ADD_L1_FILE.name}: {_n!r} must be an exported name")
        for _k, _items in _w["cases"].items():
            if _k not in ASSIGN[_n][1]:
                raise SystemExit(f"{SETASIDE_ADD_L1_FILE.name}: {_n}: {_k!r} is not a group that covers this name")
            _on = {x["case"]: x for x in ((SETASIDE_WIRE.get(_n) or {}).get("cases") or {}).get(_k, [])}
            for _it in _items:
                if (set(_it) != {"case", "rule", "evidence", "note"} or _it["rule"] not in ("R1", "R2", "R3") or not all(isinstance(_it[f], str) and _it[f].strip() for f in ("case", "evidence", "note"))
                        or (_n, _k, _it["case"]) in SETASIDE_ADDED_L1 or (_it["case"] in _on and _on[_it["case"]]["rule"] != _it["rule"])):
                    raise SystemExit(f"{SETASIDE_ADD_L1_FILE.name}: {_n}/{_k}: an added entry needs a unique case, rule R1, R2 or R3 (the same rule as the entry on file, if the case is on file), evidence and note: {_it!r}")
                SETASIDE_ADDED_L1[(_n, _k, _it["case"])] = _it
                if _it["case"] in _on:      # a later entry for a case that setaside_wire.json already holds (same rule): the page prints the later one, the case still counts once
                    SETASIDE_SUPERSEDED_L1[(_n, _k, _it["case"])] = _on[_it["case"]]
        _cur = SETASIDE_WIRE.setdefault(_n, {"cases": {}})
        for _k, _v in _w["cases"].items():
            _old = [x for x in _cur["cases"].get(_k, []) if (_n, _k, x["case"]) not in SETASIDE_SUPERSEDED_L1]
            _cur["cases"][_k] = _old + list(_v)
# setaside_add_f16_17dec.json (py-merge-d-16dec, 17 December 2026): one NEW entry under the existing rule R1, for forest (case f.mods2 of the group plots_forest), from the 20-seed run of live R 5.3-4 of 17 December 2026
# against the merged package.  Same form as setaside_wire.json; the name already holds entries there (plotdat_forest, R4), the new entry is added next to them, and a case already on file is refused.  Neither
# setaside_wire.json nor any earlier overlay is edited.  check.py recomputes the note from the evidence TSV and pins both files by SHA-256.
SETASIDE_ADD_F16_FILE = HERE / "setaside_add_f16_17dec.json"
SETASIDE_ADDED_F16: dict = {}       # (name, group, case) -> entry, kept for check.py
if SETASIDE_ADD_F16_FILE.exists():
    for _n, _w in _jload(SETASIDE_ADD_F16_FILE).items():
        if _n not in ASSIGN or set(_w) != {"cases"}:
            raise SystemExit(f"{SETASIDE_ADD_F16_FILE.name}: {_n!r} must be an exported name")
        _cur = SETASIDE_WIRE.setdefault(_n, {"cases": {}})
        for _k, _items in _w["cases"].items():
            if _k not in ASSIGN[_n][1]:
                raise SystemExit(f"{SETASIDE_ADD_F16_FILE.name}: {_n}: {_k!r} is not a group that covers this name")
            _on = {x["case"] for x in _cur["cases"].get(_k, [])}
            for _it in _items:
                if (set(_it) != {"case", "rule", "evidence", "note"} or _it["rule"] != "R1" or not all(isinstance(_it[f], str) and _it[f].strip() for f in ("case", "evidence", "note"))
                        or (_n, _k, _it["case"]) in SETASIDE_ADDED_F16 or _it["case"] in _on):
                    raise SystemExit(f"{SETASIDE_ADD_F16_FILE.name}: {_n}/{_k}: an added entry needs a unique case that is not on file, rule R1, evidence and note: {_it!r}")
                SETASIDE_ADDED_F16[(_n, _k, _it["case"])] = _it
            _cur["cases"][_k] = list(_cur["cases"].get(_k, [])) + list(_items)
# setaside_add_e2_17dec.json (E2, 17 December 2026): NEW entries under the existing rule R2 (owner rulings of 16 and 17 December 2026): emmprep of an rma.mh / rma.peto fit and reporter() of a model with equal yi
# (R's own faults, shown with rows of live R 5.3-4), and the two update() CM.EL cases (the CM.EL reading of R2, new evidence rows).  Same form as setaside_wire.json.  Each entry must equal the entry that
# e2wire.py builds from the evidence files (guard and note templates); an entry for a case already on file, or one whose guard fails, is refused.  Neither setaside_wire.json nor an earlier overlay is edited.
SETASIDE_ADD_E2_FILE = HERE / "setaside_add_e2_17dec.json"
SETASIDE_ADDED_E2: dict = {}        # (name, group, case) -> entry, kept for check.py
E2_MISSING: list = []               # evidence files the entries rest on that are not on file: check.py reports them (no traceback); the entries are then not loaded
if SETASIDE_ADD_E2_FILE.exists():
    import e2wire as _e2
    E2_MISSING = _e2.missing_files()
    if not E2_MISSING:
        for _n, _w in _jload(SETASIDE_ADD_E2_FILE).items():
            if _n not in ASSIGN or set(_w) != {"cases"}:
                raise SystemExit(f"{SETASIDE_ADD_E2_FILE.name}: {_n!r} must be an exported name")
            _cur = SETASIDE_WIRE.setdefault(_n, {"cases": {}})
            for _k, _items in _w["cases"].items():
                if _k not in ASSIGN[_n][1]:
                    raise SystemExit(f"{SETASIDE_ADD_E2_FILE.name}: {_n}: {_k!r} is not a group that covers this name")
                _on = {x["case"] for x in _cur["cases"].get(_k, [])}
                for _it in _items:
                    _pr = _e2.entry_problems(_it)
                    if _pr or (_n, _k, _it["case"]) in SETASIDE_ADDED_E2 or _it["case"] in _on:
                        raise SystemExit(f"{SETASIDE_ADD_E2_FILE.name}: {_n}/{_k}: entry does not hold (rule R2, templates of e2wire.py, guard, no duplicate of an entry on file): {_it.get('case')!r} {_pr}")
                    SETASIDE_ADDED_E2[(_n, _k, _it["case"])] = _it
                _cur["cases"][_k] = list(_cur["cases"].get(_k, [])) + list(_items)
# setaside_add_e2b_19dec.json (E2b, 19 December 2026): NEW entries under the existing rule R1 (R unstable): the four negexp cases of plot_selmodel (20 seeds of live R of 17 December 2026) and the case
# psel/bcg-logistic/tau2=1 for the name profile (already set aside for profile_selmodel; 20 seeds of live R of 12 and 13 December 2026).  Each entry must equal the entry that e2bwire.py builds from the
# evidence files; a case already on file, or a failing guard, is refused.  No earlier wiring file is edited.
SETASIDE_ADD_E2B_FILE = HERE / "setaside_add_e2b_19dec.json"
SETASIDE_ADDED_E2B: dict = {}
E2B_MISSING: list = []
if SETASIDE_ADD_E2B_FILE.exists():
    import e2bwire as _e2b
    E2B_MISSING = _e2b.missing_files()
    if not E2B_MISSING:
        for _n, _w in _jload(SETASIDE_ADD_E2B_FILE).items():
            if _n not in ASSIGN or not isinstance(_w, dict) or set(_w) != {"cases"}:
                raise SystemExit(f"{SETASIDE_ADD_E2B_FILE.name}: {_n!r} must be an exported name")
            _cur = SETASIDE_WIRE.setdefault(_n, {"cases": {}})
            for _k, _items in _w["cases"].items():
                if _k not in ASSIGN[_n][1]:
                    raise SystemExit(f"{SETASIDE_ADD_E2B_FILE.name}: {_n}: {_k!r} is not a group that covers this name")
                _on = {x["case"] for x in _cur["cases"].get(_k, [])}
                for _it in _items:
                    _pr = _e2b.entry_problems(_it)
                    if _pr or (_n, _k, _it["case"]) in SETASIDE_ADDED_E2B or _it["case"] in _on:
                        raise SystemExit(f"{SETASIDE_ADD_E2B_FILE.name}: {_n}/{_k}: entry does not hold (rule R1, templates of e2bwire.py, guard, no duplicate): {_it.get('case')!r} {_pr}")
                    SETASIDE_ADDED_E2B[(_n, _k, _it["case"])] = _it
                _cur["cases"][_k] = list(_cur["cases"].get(_k, [])) + list(_items)
# setaside_supersede_e2b_19dec.json (E2b, 19 December 2026): three entries of setaside_wire.json for the upper bound of delta.1 of the selmodel confint cases print a gap (0.0557) that was measured on an
# earlier source; in the records read now the gap is 8.6e-05.  The later entry (same name, group, case and rule R1) is printed instead; e2bwire.py recomputes its note from the record read now and from the
# live-R seeds on file, and refuses an entry that differs.  setaside_wire.json is not edited.
SETASIDE_SUPERSEDE_E2B_FILE = HERE / "setaside_supersede_e2b_19dec.json"
SETASIDE_SUPERSEDED_E2B: dict = {}      # (name, group, case) -> the earlier entry, kept for check_e2b.py
if SETASIDE_SUPERSEDE_E2B_FILE.exists() and SETASIDE_ADD_E2B_FILE.exists():
    for _n, _w in _jload(SETASIDE_SUPERSEDE_E2B_FILE).items():
        for _k, _items in (_w.get("cases") or {}).items() if isinstance(_w, dict) else ():
            _cur_l = (((SETASIDE_WIRE.get(_n) or {}).get("cases") or {}).get(_k)) or []
            _old = {_it["case"]: _i for _i, _it in enumerate(_cur_l)}
            for _it in _items:
                _key = (_n, _k, _it.get("case") if isinstance(_it, dict) else None)
                _pr = _e2b.sup_problems(_key, _it)
                if _pr or _key[2] not in _old or _cur_l[_old[_key[2]]]["rule"] != "R1" or _e2b.SUP_OLD not in _cur_l[_old[_key[2]]]["note"] or _key in SETASIDE_SUPERSEDED_E2B:
                    raise SystemExit(f"{SETASIDE_SUPERSEDE_E2B_FILE.name}: {_n}/{_k}: an entry must replace, once, the entry on file of the same case and rule that carries the old figures, and equal the note of e2bwire.py: {_key[2]!r} {_pr}")
                SETASIDE_SUPERSEDED_E2B[_key] = _cur_l[_old[_key[2]]]
                _cur_l[_old[_key[2]]] = _it
# p100 (py-merge-p100-20dec, 20 December 2026): the wiring files of lanes P2 and P3 of PLAN-PARITY-100, read through p100int.py, which recomputes every entry from the evidence files with p100wire.py:
#   setaside_cmel_p100.json (NEW R2 entries: CM.EL pcT under the ruling of 16 December 2026, the eight BCG cases of rma_glmm under ruling Q5 of 19 December 2026),
#   setaside_add_p100_r1.json (NEW R1 entries: robust, the two CR2 cases), setaside_supersede_p100_r1.json (later R1 entries for three rma.ls optimiser cases already on file, figures measured again),
# An entry that differs from the one p100wire.py builds, whose guard fails, that duplicates a case on file (added) or does not replace exactly one entry on file (superseded) stops the build.
# The R1 entry ls/bcg/optimizer=uobyqa of rma and rma_uni is retired above (setaside_retired_p100_20dec.json): the case matches R in the fits rerun at the merge head.
# When an evidence file or a wiring file is missing nothing of p100 is wired (check_p100.py reports it).  No earlier wiring file is edited.
import p100int as _p100
P100_MISSING = _p100.missing_files() + [f.name for f in (_p100.CMEL_FILE, _p100.ADD_FILE, _p100.SUP_FILE) if not f.exists()]
SETASIDE_ADDED_P100: dict = {}          # (name, group, case) -> entry (cmel and add files)
SETASIDE_SUPERSEDED_P100: dict = {}     # (name, group, case) -> the earlier entry it replaces
if not P100_MISSING:
    for _pf, _probs in ((_p100.CMEL_FILE, _p100.cmel_problems), (_p100.ADD_FILE, lambda n, k, it: _p100.r1_problems("cr2", n, k, it))):
        for _n, _w in _jload(_pf).items():
            if _n not in ASSIGN or not isinstance(_w, dict) or set(_w) != {"cases"}:
                raise SystemExit(f"{_pf.name}: {_n!r} must be an exported name")
            _cur = SETASIDE_WIRE.setdefault(_n, {"cases": {}})
            for _k, _items in _w["cases"].items():
                if _k not in ASSIGN[_n][1]:
                    raise SystemExit(f"{_pf.name}: {_n}: {_k!r} is not a group that covers this name")
                _on = {x["case"] for x in _cur["cases"].get(_k, [])}
                for _it in _items:
                    _pr = _probs(_n, _k, _it)
                    if _pr or (_n, _k, _it["case"]) in SETASIDE_ADDED_P100 or _it["case"] in _on:
                        raise SystemExit(f"{_pf.name}: {_n}/{_k}: entry does not hold (entry of p100wire.py, guard, no duplicate of an entry on file): {_it.get('case')!r} {_pr}")
                    SETASIDE_ADDED_P100[(_n, _k, _it["case"])] = _it
                _cur["cases"][_k] = list(_cur["cases"].get(_k, [])) + list(_items)
    for _pf in (_p100.SUP_FILE,):
        for _n, _w in _jload(_pf).items():
            for _k, _items in (_w.get("cases") or {}).items() if isinstance(_w, dict) else ():
                _cur_l = (((SETASIDE_WIRE.get(_n) or {}).get("cases") or {}).get(_k)) or []
                for _it in _items:
                    _key = (_n, _k, _it.get("case") if isinstance(_it, dict) else None)
                    _idx = [i for i, x in enumerate(_cur_l) if x["case"] == _key[2]]
                    _pr = _p100.r1_problems("optim", _n, _k, _it)
                    if _pr or len(_idx) != 1 or _cur_l[_idx[0]]["rule"] != "R1" or _key in SETASIDE_SUPERSEDED_P100 or _key in SETASIDE_ADDED_P100:
                        raise SystemExit(f"{_pf.name}: {_n}/{_k}: an entry must name, once, one R1 entry on file of the same case and pass the guard of p100int.py: {_key[2]!r} {_pr}")
                    SETASIDE_SUPERSEDED_P100[_key] = _cur_l[_idx[0]]
                    _cur_l[_idx[0]] = _it
    for _n in list(SETASIDE_WIRE):
        SETASIDE_WIRE[_n]["cases"] = {k: v for k, v in SETASIDE_WIRE[_n]["cases"].items() if v}
        if not SETASIDE_WIRE[_n]["cases"]:
            del SETASIDE_WIRE[_n]
# setaside_retired_overlay_e2_17dec.json (E2, 17 December 2026): entries of the OVERLAY files (vif, L1) whose case now matches R in the rerun of 17 December 2026 (the printed differences that closed with the R-order default).
# Same form and the same conditions as the retired entries of setaside_wire.json above, read after every overlay was loaded: the entry must be on file now, once, with the same rule; the case must not fail in the record read
# now and must be in that record's rerun_17dec_flips.to_matched.  The overlay files stay unedited and pinned; the entry is dropped from the wiring and from the dictionaries of the overlay entries.
E2_RETIRE_OVERLAY_FILE = HERE / "setaside_retired_overlay_e2_17dec.json"
SETASIDE_RETIRED_E2: dict = {}      # (name, group, case) -> the entry on file, kept for check.py
if E2_RETIRE_OVERLAY_FILE.exists():
    for _n, _w in _jload(E2_RETIRE_OVERLAY_FILE).items():
        for _k, _items in _w["cases"].items():
            for _it in _items:
                _on = [x for x in (((SETASIDE_WIRE.get(_n) or {}).get("cases") or {}).get(_k) or []) if x["case"] == _it.get("case")]
                _fr = FRESH.get(_k) or {}
                _fi = _fr.get("failed_ids")
                _fid = _fr.get("file_id")
                _flips = (json.loads((FR.DIR / FR._F[_fid]).read_text(encoding="utf-8")).get("rerun_17dec_flips") or {}) if _fid in FR._F else {}
                if (set(_it) != {"case", "rule", "record", "note"} or len(_on) != 1 or _on[0]["rule"] != _it["rule"] or (_n, _k, _it["case"]) in SETASIDE_RETIRED_E2 or (_n, _k, _it["case"]) in SETASIDE_RETIRED
                        or _fi is None or STRUCT[_k]["cases"] is None or STRUCT[_k]["passes"] is None or len(_fi) != STRUCT[_k]["cases"] - STRUCT[_k]["passes"] or _it["case"] in _fi or (_it["record"] != FR._F.get(_fid) and _RETIRE_REC_ALIAS.get(_it["record"]) != FR._F.get(_fid))
                        or _it["case"] not in (_flips.get("to_matched") or []) or not (isinstance(_it["note"], str) and _it["note"].strip())):
                    raise SystemExit(f"{E2_RETIRE_OVERLAY_FILE.name}: {_n}/{_k}: a retired entry must name one entry on file now (same case and rule), the record read now, and a case that is not failing there "
                                     f"and changed to matched in the rerun of 17 December: {_it!r}")
                SETASIDE_RETIRED_E2[(_n, _k, _it["case"])] = _on[0]
    for (_n, _k, _c) in SETASIDE_RETIRED_E2:
        SETASIDE_WIRE[_n]["cases"][_k] = [x for x in SETASIDE_WIRE[_n]["cases"][_k] if x["case"] != _c]
        for _d in (SETASIDE_ADDED, SETASIDE_ADDED_L1, SETASIDE_ADDED_F16, SETASIDE_ADDED_E2, SETASIDE_SUPERSEDED_L1):
            _d.pop((_n, _k, _c), None)
    for _n in list(SETASIDE_WIRE):
        SETASIDE_WIRE[_n]["cases"] = {k: v for k, v in SETASIDE_WIRE[_n]["cases"].items() if v}
        if not SETASIDE_WIRE[_n]["cases"]:
            del SETASIDE_WIRE[_n]
# py-na-20dec (20 December 2026): one case set aside as an intended difference from R (naintended.py, guard recomputed; owner ruling of 20 December 2026).  Not one of rules R1-R4.
import naintended as _nai
INTENDED_NAMES: frozenset = frozenset()
if _nai.FILE.exists():
    _probs = _nai.problems()
    if _probs or _nai.NAME in SETASIDE_WIRE or _nai.GROUP not in ASSIGN[_nai.NAME][1]:
        raise SystemExit(f"{_nai.FILE.name}: entry does not hold: {_probs or 'NA is already wired'}")
    SETASIDE_WIRE.update(json.loads(_nai.FILE.read_text(encoding="utf-8")))
    INTENDED_NAMES = frozenset({_nai.NAME})
    # the record classes the case "port bug" (its classifier rule of the p100 merge, written before the ruling); the pages print the ruled reading of this one sentence, the record is not edited
    if REC[_nai.GROUP]["gap"].count(_nai.OLD_CLASS) != 1:
        raise SystemExit(f"naintended: the gap text of {_nai.GROUP} does not hold {_nai.OLD_CLASS!r} once: {REC[_nai.GROUP]['gap']!r}")
    REC[_nai.GROUP]["gap"] = REC[_nai.GROUP]["gap"].replace(_nai.OLD_CLASS, _nai.NEW_CLASS)
# every name whose label may come from name-level wiring (noise_wire.json or setaside_wire.json)
WIRED_NAMES = NOISE_WIRE_NAMES | frozenset(SETASIDE_WIRE)
# added to the label key of "Measured, K cases set aside" only while a set-aside rule of 12 December 2026 is in use (empty otherwise, so the text is unchanged)
_MK_RULES_EXTRA = (" or, for an individual exported name (never for a group), under one of the owner's set-aside rules of 12 December 2026 (R unstable; R fault, not copied; printed digit flip; "
                   "glmm optimiser end point)") if SETASIDE_WIRE else ""
# the source of a set-aside case, in plain words, in the order the page lists them
_SA_SOURCE = {"noise": "R noise (jitter test)", "record": "R numerical noise (the record's own rule)", **{r: v[0] for r, v in SETASIDE_RULES.items()}, _nai.RULE: _nai.LABEL}
if SETASIDE_WIRE:
    # the rule printed on every page that explains the labels (Verification, Compared with R) names the name-level set-aside rules as soon as one is in use
    SP.RULE = SP.RULE + (" For a single exported name (never for a group), the owner's set-aside rules of 12 December 2026 also let a failing case be set aside, each case listed on the "
                         "name's page with its rule, its evidence and a note; for that name these rules replace the exclusions above: "
                         + "; ".join(f"{v[0]}: {v[1]}" for v in SETASIDE_RULES.values()) + ". The name then reads Measured, K cases set aside only when every failing case of "
                         "every group that covers it is set aside under one of these rules or as R noise, the failing case ids are known, the tolerance is recorded and the counts agree.")

if SETASIDE_CMEL:
    # owner ruling of 16 December 2026 (CM.EL, option B): the reading of rule R2 that the entries of setaside_cmel_16dec.json rest on
    SP.RULE = SP.RULE + (" Owner ruling of 16 December 2026: rule R2 (R fault, not copied) is read to cover a default numerical setting of R whose value R's own alternative settings contradict; it is used for the "
                         "CM.EL model of rma.glmm, whose default numerical Hessian (numDeriv, r = 16) is noise limited, and for no other case. The package then takes an accurate Hessian for CM.EL, and the "
                         "entry holds only if the package matches a non-default setting of R within the record's tolerance while R's default does not.")

if INTENDED_NAMES:
    SP.RULE = SP.RULE + _nai.RULE_SENTENCE

# the rule printed on every page that explains the labels also names the per-name exception of 14 December 2026
SP.RULE = SP.RULE + (f" For {len(OWN_GROUP_NAMES)} individual exported names ({', '.join(OWN_GROUP_NAMES)}) the label is decided by the name's own groups alone: "
                     "their own groups all matched, although a group that shares an exported name with them does not; each of their pages says so.")


def group_failed_ids(k: str):
    """The ids of ALL unmatched cases of group k, or None when the record does not list every one of them (never assumed).  A record's own R-noise set-aside list counts,
    since the record gives it only when every unmatched case is in it."""
    st, fr = STRUCT[k], FRESH.get(k) or {}
    if not fr or st["cases"] is None or st["passes"] is None:
        return None
    ids = fr.get("failed_ids")
    if ids is None:
        ids = fr.get("set_aside") or None
    if ids is None or len(ids) != st["cases"] - st["passes"] or len(set(ids)) != len(ids):
        return None
    return list(ids)


def name_set_aside_detail(name: str) -> list:
    """[(group key, case id, source, evidence, note)] of the failing cases set aside for a name of noise_wire.json or setaside_wire.json (source: "noise", "record" or R1..R4),
    or [] when any failing case of any covering group is not set aside, its failing ids are not known, or a covering group is weaker than Measured for another reason."""
    if name not in WIRED_NAMES or not ASSIGN[name][1] or name in HELD_NAMES:
        return []
    noise = _noise_rows(name) if name in NOISE_WIRE else {}
    wire = {k: {it["case"]: it for it in items} for k, items in (SETASIDE_WIRE.get(name) or {}).get("cases", {}).items()}
    out = []
    for k in ASSIGN[name][1]:
        st, fr = STRUCT[k], FRESH.get(k) or {}
        if st["cases"] is None or st["passes"] is None or st.get("unrec") or fr.get("count_issues"):
            return []
        unmatched = st["cases"] - st["passes"]
        if unmatched == 0:
            if REC_STATUS[k][0] not in ("measured", "mk"):
                return []
            continue
        fid_ = group_failed_ids(k)
        if fid_ is None or unmatched < 0 or not st["tol"] or fr.get("tol_issue"):
            return []
        rec_sa = set(fr.get("set_aside") or [])
        for i in fid_:
            if i in rec_sa:
                out.append((k, i, "record", "", ""))
            elif i in noise.get(k, set()):
                out.append((k, i, "noise", NOISE_WIRE[name]["evidence"], ""))
            elif i in wire.get(k, {}):
                out.append((k, i, wire[k][i]["rule"], wire[k][i]["evidence"], wire[k][i]["note"]))
            else:
                return []
    if any(SP.ORDER[l] < SP.ORDER["measured"] and l not in ("nv", "na") for _r, l in final_labels()["ent_own_by_name"].get(name, [])):
        return []
    return out


def _noise_only(name: str) -> bool:
    """True when every set-aside case of a wired name is a noise_wire.json case (the page then keeps the R-noise sentence of 12 December 2026 unchanged)."""
    return all(s == "noise" for _k, _i, s, _e, _n in name_set_aside_detail(name))


def noise_wire_sentence(name: str, k: int) -> str:
    """The one sentence shown for every wired name (page note and status text): the R-noise sentence when every case is a jitter-test noise case, else one count per rule."""
    if _noise_only(name):
        return (f"Measured; {k} failing case{'' if k == 1 else 's'} set aside as R noise (jitter test, evidence {NOISE_WIRE[name]['evidence']}; "
                "a random relative 1e-12 on every non-integer input of the R call, 20 seeds, live R 5.3-4; R's own value moves by at least the gap to this package in each case).")
    cnt = collections.Counter(s for _k, _i, s, _e, _n in name_set_aside_detail(name))
    if set(cnt) == {_nai.RULE}:
        return (f"Measured; {k} case{'' if k == 1 else 's'} set aside as an intended difference from R (owner ruling of 20 December 2026); "
                "each case is listed on this page with what R prints, what this package prints and why.")
    parts = [f"{cnt[s]} as {_SA_SOURCE[s]}" for s in _SA_SOURCE if cnt[s]]
    return (f"Measured; {k} failing case{'' if k == 1 else 's'} set aside under the owner's set-aside rules of 12 December 2026 ("
            + ", ".join(parts) + "); each case is listed on this page with its rule in plain words, its evidence and a note.")


def setaside_cases_html(name: str) -> str:
    """The visible list of the set-aside cases of a wired name: one item per case, naming its rule in plain words, with its evidence and note."""
    items = []
    for g, i, s, ev, nt in name_set_aside_detail(name):
        if s == "noise":
            why, ev = "R's own value moves by at least the gap under the jitter test (a random relative 1e-12 on every non-integer input of the R call, 20 seeds, live R 5.3-4)", ev
        elif s == "record":
            why, ev = "the record itself classes the case as R numerical noise by its pre-fixed R-against-R check (one input moved by 1e-12)", "the record of the group"
        elif s == _nai.RULE:
            why = _nai.WHY
        else:
            why = SETASIDE_RULES[s][1]
        items.append(f'<li class="setaside-case" data-rule="{esc(s)}" data-case="{esc(i)}"><code>{esc(i)}</code> (group "{esc(REC[g]["label"])}"): '
                     f'<strong>{esc(_SA_SOURCE[s])}</strong>{"" if s in ("noise", "record", _nai.RULE) else " (rule " + esc(s) + " of 12 December 2026)"}: {esc(why)}. '
                     f'Evidence: {esc(ev.replace("planning/w5/", ""))}.' + (f' Note: {esc(nt)}' if nt else "") + '</li>')      # E2: a path of the evidence text is shown without its folder prefix (the published site names no local folder)
    return '<ul class="setaside-cases">' + "".join(items) + "</ul>"


def norc_name(name: str) -> bool:
    """A name with NO R function or R behaviour to compare: an empty R-name list in the shared name map, no evidence group, no translation-test group, and no Compared with R
    entry that is itself on record (an entry that is NOT VERIFIED or not applicable does not count).  A name that any record covers keeps the label of that record."""
    return (not NAMEMAP[name]["r_names"] and not ASSIGN[name][1] and name not in _TR_OF
            and all(l in ("nv", "na") for _r, l in final_labels()["ent_by_name"].get(name, [])))


# One line for each name that has no R counterpart: what kind of name it is (typed here; which names get the label is decided by norc_name(), never by this table).
NORC_KIND = {
    "NA": "a constant: the missing-value marker of the Python package (R has NA as a language value, not a metafor object)",
    "IMPLEMENTED": "a constant: the set of R function names that the package implements",
    "Escalc": "a type: the container that escalc() returns (R returns a data frame with attributes)",
    "AttrArray": "a type: a numpy array that carries R-style vector attributes",
    "new_escalc": "a Python-only helper: builds an Escalc container directly",
    "copy_escalc": "a Python-only helper: copies an Escalc container",
    "escalc_info": "a Python-only helper: summarises an Escalc container",
    "register_escalc_methods": "a Python-only helper: attaches the escalc methods to the Escalc type",
    "unregister_escalc_methods": "a Python-only helper: undoes register_escalc_methods",
    "NamedVector": "a type: an R-style vector with a names attribute",
    "RDataFrame": "a type: a small R-style data-frame container",
    "RStrVec": "a type: an R-style character vector or matrix",
    "RFactor": "a type: a minimal R-style factor",
    "RMatrix": "a type: a matrix with R-style dimnames",
    "RFrame": "a type: a minimal R-style data frame",
    "Factor": "a type: an R-style factor",
    "RArray": "a type: an array with R-style dimnames and class",
    "RSparse": "a type: a sparse matrix with R-style dimnames and class name",
    "RList": "a type: an R-style list with names",
    "RmaLs": "a type: the result class of a location-scale model (R has the class rma.ls, not a function)",
    "RmaUni": "a type: the result class of rma_uni (R has the class rma.uni, not a function)",
    "RmaMv": "a type: the result class of rma_mv (R has the class rma.mv, not a function)",
    "RmaGlmm": "a type: the result class of rma_glmm (R has the class rma.glmm, not a function)",
    "RmaMh": "a type: the result class of rma_mh (R has the class rma.mh, not a function)",
    "RmaPeto": "a type: the result class of rma_peto (R has the class rma.peto, not a function)",
    "ListRma": "a type: the result container of the list-like results (R: list.rma, predict.rma, confint.rma, anova.rma)",
    "NamedVec": "a type: a named numeric vector",
    "Matreg": "a type: the result of matreg() (R has a class, not a function)",
    "EmmGrid": "a type: the reference grid that emmprep() returns",
    "MetaforWarning": "a type: the category of every warning the package gives",
}


def name_label(name: str) -> str:
    keys = ASSIGN[name][1]
    if keys:
        lab = own_group_label(name) if name in OWN_GROUP_NAMES else final_labels()["key"][keys[0]]
        return "mk" if (lab == "measured" or (lab == "partly" and name in WIRED_NAMES)) and name_set_aside(name) else lab
    if _TR_OF.get(name) in TR_OK:
        return "tr"
    return "norc" if norc_name(name) else "nv"


def name_display(name: str) -> str:
    """The shown label of an exported name (the same text on every page)."""
    lab = name_label(name)
    if lab == "tr":
        g = TR_GROUPS[_TR_OF[name]]
        return SP.tr_label(g["passes"], g["cases"])
    if lab == "mk":
        return SP.mk_label(len(name_set_aside(name)))
    return SP.DISPLAY[lab]


_BASE_OK = "The function's group has a recorded comparison against R metafor 5.3-4, run on stored test cases; the counts and the gap line below say how many matched and what was found."


def compute_tier(name: str, keys: list) -> dict:
    if not keys and name_label(name) == "tr":
        d = name_display(name)
        return dict(head=d + ".", label=d, css=SP.CSS["tr"], text="", key="tr")
    if not keys and name_label(name) == "norc":
        d = SP.DISPLAY["norc"]
        return dict(head=d + ".", label=d, css=SP.CSS["norc"], text=NORC_KIND[name][0].upper() + NORC_KIND[name][1:] + ".", key="norc")
    if not keys:
        return dict(head="NOT VERIFIED against R.", label=SP.DISPLAY["nv"], css="nv", text="", key="nv")
    fl = final_labels()
    lab = name_label(name)
    reasons: list[str] = []
    for k in keys:
        own = [x for x in REC_STATUS[k][1] if not x.startswith(SP.NOT_RECONCILED)]
        reasons += [x for x in REC_STATUS[k][1] if x.startswith(SP.NOT_RECONCILED) and x not in reasons]
        if own and len(keys) > 1:      # one clause per group, so a reason is never repeated without saying which group it is for
            reasons.append(f'for the group "{REC[k]["label"]}", ' + (", ".join(own[:-1]) + " and " + own[-1] if len(own) > 1 else own[0]))
        else:
            reasons += [x for x in own if x not in reasons]
    # groups of this same name are already listed above; only groups or entries reached through another name are added
    _mine = {REC[k]["label"] for k in keys}
    reasons += [x for x in fl["why"][keys[0]] if x not in reasons and not any(f'the group "{lb}"' in x for lb in _mine)]
    standard = [x for x in reasons if x.startswith(SP.NOT_RECONCILED)]
    other = [x for x in reasons if not x.startswith(SP.NOT_RECONCILED)]
    text = _BASE_OK
    if "fits_glmm" in keys:
        st = STRUCT["fits_glmm"]
        text += (f" Only {st['passes']} of the {st['cases']} scored cases ({100 * st['passes'] / st['cases']:.0f}%) are within {st['tol']} of R; the other "
                 f"{st['cases'] - st['passes']} are recorded gaps, some very large (see the gap line below). Do not read this as a general match with R.")
    if "p_profile" in keys:
        text += " The recorded cases cover the plotting step only; the profile calculation that feeds the plot is NOT VERIFIED, so the plot as a whole is not verified."
    if "plots_qqnorm" in keys and FR.envelope_note():
        text += " " + FR.envelope_note()        # read from the plots record, so it follows a re-run
    if lab == "mk" and name in WIRED_NAMES and fl["key"][keys[0]] != "measured":
        _sa = name_set_aside(name)
        text += f" {noise_wire_sentence(name, len(_sa))} Every other recorded case of every group of this name matched, and no other unmatched case is recorded for it."
    elif lab == "mk":
        _sa = name_set_aside(name)
        text += (f" {len(_sa)} unmatched case{'' if len(_sa) == 1 else 's'} {'is' if len(_sa) == 1 else 'are'} set aside as R numerical noise (the record's own R-against-R check, with one input moved by 1e-12, moves R by more than the tolerance); "
                 "every other recorded case matched and no other unmatched case is recorded for any group of this name.")
    if lab not in ("measured", "mk"):
        text += " Why the label is not Measured: " + "; ".join(x for x in other) + "." if other else ""
    if standard:
        text += " " + " ".join(standard)
    if any(l == "nv" for _r, l in fl["ent_by_name"].get(name, [])):
        text += " Some related entries on the Compared with R page have no comparison on record."
    if name in NAME_CAVEAT:
        text += " For this name the record has a limit, stated in the caution below."
    disp = name_display(name)
    return dict(head=disp + ".", label=disp, css=SP.CSS[lab], text=text, key=lab)


NV_SHORT = "not yet compared with R"


def tr_note(name: str) -> str:
    g = TR_GROUPS[_TR_OF[name]]
    res = f"{g['passes']} passed" + (f", {g['fail']} failed" if g["fail"] else "") + (f", {g['skip']} skipped" if g["skip"] else "")
    if _TR_OF[name] in TR_OK:
        return (f"This name's group ({len(g['names'])} exported names) passed a translation test: {g['cases']} tests, each comparing the Python result with a stored "
                f"R metafor 5.3-4 output file on simulated data; {res}. The tests were run once for this documentation build (the test record gives the command); "
                "the site generator itself runs no test. One test can compare many values, so these are test counts, not R case counts. "
                "None of the project's recorded comparison reports covers this name, so there is no R case count or recorded tolerance, and the label is weaker than Partly matches R.")
    return (f" Its group was also run in a translation test ({g['cases']} tests, each against a stored R metafor 5.3-4 output file on simulated data; "
            f"in the run for this documentation build {res}). Because at least one test failed, the label stays NOT VERIFIED; the test is reported here as text only.")
# names checked only in one worked example and/or the R 5.3-4 cross-check (first run against 5.0-1, re-run against 5.3-4 with identical results) (see extra_pages.FIT_STORY); these do not lift NOT VERIFIED
FIT_CHECKED = {**{n: "Checked in one worked example and in an R 5.3-4 cross-check" for n in ("logLik", "AIC", "deviance", "BIC")},
               **{n: "Checked in an R 5.3-4 cross-check only" for n in ("nobs", "df_residual")}}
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
            if mention else "The name does not appear in any of the recorded test reports against R metafor 5.3-4 (a worked example or cross-check noted on this page is separate from those reports).")


# ---- cross-port block (data: shared/cross.json, built by shared/build_cross.py; identical on both sites) -------------
_cj = SHARED / "cross.json"
CROSS = json.loads(_cj.read_text(encoding="utf-8")) if _cj.exists() else None


USE_NOTE = ('<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. '
            'Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>')


_LEAD_COUNT = re.compile(r"^[\W_]*(\d[\d,]*)")     # the same reading of a count as shared/build_cross.py (a count that STARTS the string)
CROSS_JL_DATE = "6 December 2026"                  # shared/cross.json (the Julia figures in it) was written on this date


def _lead_count(s: str):
    m = _LEAD_COUNT.match(s or "")
    return int(m.group(1).replace(",", "")) if m else None


def _recount(p: dict, py_key: str) -> tuple[str, str]:
    """flag and note of a pair row, recomputed from the Python figures shown in the row (the live record) and the Julia figures stored in shared/cross.json.
    Same rule as shared/build_cross.py compare(); without this the note kept the Python counts of the older evidence file the cross file was built from."""
    d = p["flag_detail"]
    if not d.startswith("R oracle case count") or "without itemising" in d:
        return p["flag"], d          # status differences and other forms are not count comparisons; left as recorded
    ent = CROSS["by_name"].get("py:" + p["names"].split(",")[0].strip()) if CROSS else None
    jl_gid = ent["jl"].get("group_id") if ent and ent.get("jl") else None
    different_groups = (py_key != jl_gid) if jl_gid else ("divide the functions into different groups" in d)
    parts, flag = [], "SAME"
    for lab, pv, jv in (("R oracle case count", p["py_rcases"], p["jl_rcases"]), ("matched count", p["py_result"], p["jl_result"])):
        a, b = _lead_count(pv), _lead_count(jv)
        if a is None or b is None:
            parts.append(f"{lab}: not comparable by number (Python {a}, Julia {b}); read both texts.")
            if flag == "SAME":
                flag = "NOT COMPARABLE"
        elif a != b:
            parts.append(f"{lab} DIFFERS: Python {a}, Julia {b}.")
            flag = "DIFFER"
        else:
            parts.append(f"{lab}: {a} on both.")
    if flag != "DIFFER" and different_groups:
        parts.append("The two ports' reports divide the functions into different groups, so the group figures cover different sets of functions.")
    return flag, " ".join(parts)


def _live_pair(p: dict) -> dict:
    """The Python side of a pair row, refreshed from the current evidence records (shared/cross.json was built before the wording changed)."""
    p = dict(p)
    r = next((x for x in REC.values() if x["label"] == p["py_group"]), None)
    _old_permutest = r is None and p["py_group"].startswith("permutest.rma.uni") and "permutest" in RETIRED
    if r is None and p["py_group"].startswith("permutest.rma.uni") and "permutest" in REC:
        r = REC["permutest"]
    if r is not None:
        _k = next(kk for kk, vv in REC.items() if vv is r)
        p["py_group"], p["py_rcases"], p["py_result"] = r["label"], r["rc"], py_display(_k)
        p["flag"], p["flag_detail"] = _recount(p, _k)      # the counts in the note come from the same live record as the cells
    if p["flag"] == "DIFFER" and _type_pair(p["names"]):
        p["flag"] = TYPE_FLAG       # a type-versus-function pairing artefact, not a numeric difference
    if r is not None:
        if "rma_glmm fits" in r["label"]:
            p["flag_detail"] = p["flag_detail"].replace("case count: 336 on both.", "case count: Python 334 scored (336 listed), Julia 336 of 339 listed.")
    if r is None and (_old_permutest or any(x["label"] == p["py_group"] for x in RETIRED.values())):
        # shared/cross.json was built from the 27 November Python record; the Python site now stands on the 3 December comparison for these names
        p["flag_detail"] = p["flag_detail"] + " " + FRESH_PAIR_NOTE
    _jn = jl_count_note(p["jl_result"], p["jl_rcases"], p.get("jl_gaps", ""))
    if _jn:
        p["flag_detail"] = p["flag_detail"] + " " + _jn
    return p


FRESH_PAIR_NOTE = ("The Python figures in this row are those of the 27 November record. For these functions the Verification page now gives the comparison of 3 December 2026 "
                   "(counts and wording there); this row has not been recomputed against it.")
_JL_PARTS = re.compile(r"(\d+) match, (\d+) unmatched, (\d+) R errors")
_JL_LISTED = re.compile(r"(\d+) of (\d+)")


def jl_count_note(result: str, rcases: str, gaps: str) -> str:
    """Arithmetic on the Julia record's own numbers, said where the numbers do not add up or a count could be misread (nothing is changed)."""
    notes = []
    m, l = _JL_PARTS.search(result or ""), _JL_LISTED.search(rcases or "")
    if m and l:
        a, b, c = (int(x) for x in m.groups())
        listed, of = int(l.group(1)), int(l.group(2))
        if a + b + c != listed:
            notes.append(f"In the Julia record, {a} + {b} + {c} = {a + b + c}, which is {listed - (a + b + c)} fewer than the {listed} cases listed ({listed} of {of}); "
                         f"the record does not say what the remaining {listed - (a + b + c)} cases are, or what the {of - listed} cases between {listed} and {of} are.")
    if re.search(r"\b4 not (?:ported|implemented)\b", (gaps or "") + " " + (result or "")):
        notes.append("Here \"4 not implemented\" counts R cases (212 R cases minus 208 matched), not optimisers; three optimisers are named (all three, Nelder-Mead, nlminb and stepcon, have been added since).")
    return " ".join(notes)


def flag_text(flag: str, detail: str) -> str:
    """SAME is shown as such only when the two groups are the same set of functions."""
    if flag == "SAME" and "divide the functions into different groups" in detail:
        return "SAME NUMBERS (groups differ)"
    return flag


def jl_fix(t: str) -> str:
    """Grammar of one Julia-record phrase (shown on this site only; no number changes)."""
    return (t or "").replace("it could not be itemised the Julia suite, which prints aggregate failures", "the Julia suite could not be itemised, because it prints only aggregate failures")


TYPE_FLAG = "TYPE VS FUNCTIONS"
TYPE_PAIR_NOTE = ("This row pairs a Python data type (a result container, which has no comparison of its own) with a Julia function group, "
                  "so it differs in what is compared, not in any number; the Python function that returns this type has its own row.")


def _type_pair(py_names) -> bool:
    ns = [n.strip() for n in (py_names if isinstance(py_names, list) else str(py_names).split(","))]
    return bool(ns) and all(hasattr(mp, n) and inspect.isclass(getattr(mp, n)) for n in ns)


_LEAD_INT = re.compile(r"^\s*(\d+)\b")


def jl_rule_label(jl: dict) -> tuple[str, str]:
    """This site's rule (status_policy.policy) applied to the numbers of the Julia record, so both columns use one vocabulary.
    The Julia record gives no tolerance this site can read, so the best possible result is 'Matches R, tolerance not recorded'."""
    lab = (jl.get("status_label") or "").lower()
    if jl.get("status") != "measured" or "not verified" in lab:
        return "nv", "the Julia record has no comparison with R for this name"
    mc, mp_ = _LEAD_INT.match(jl.get("rcases") or ""), _LEAD_INT.match(jl.get("result") or "")
    gaps = (jl.get("gaps") or "").strip().lower() not in ("", "none", "none recorded", "none.")
    fails = re.search(r"\b[1-9]\d* fail", jl.get("result") or "")
    key, why = SP.policy(int(mc.group(1)) if mc else None, int(mp_.group(1)) if mp_ else None, None, gaps or bool(fails))
    if "not itemised" in lab or "not reconciled" in lab or "itself not verified" in lab:
        key = SP.weakest([key, "partly"])
    return key, "; ".join(why)


def cross_inner(lang: str, name: str) -> str:
    """The Compared-with-Julia block as HTML."""
    out = []
    H = USE_NOTE + "\n"
    if CROSS is None:
        return H + '<p class="note">shared/cross.json is not built yet.</p>'
    ent = CROSS["by_name"].get(f"{lang}:{name}")
    if ent is None or not ent["counterparts"]:
        out.append(f"<p>No export of the same R function in {'metafor for Python' if lang == 'jl' else 'metafor for Julia'} at build time.</p>")
        return H + "\n".join(out)
    out.append('<table class="ref"><thead><tr><th></th><th>Python (<code>' + esc(", ".join(ent["py_names"])) + "</code>)</th><th>Julia (<code>"
               + esc(", ".join(ent["jl_names"])) + "</code>)</th></tr></thead><tbody>")
    for lab, key in (("Status", "status_label"), ("Group", "group"), ("R reference cases", "rcases"), ("Matched (as recorded)", "result"),
                     ("Unmatched, measured gap", "gaps")):
        if key == "status_label":
            # both columns in this site's vocabulary: the Python label is this page's label; the Julia label is the same rule applied to the Julia record
            py = f'<span class="badge {TIER[name]["css"]}">{esc(TIER[name]["label"])}</span>' if lang == "py" else ""
            if ent["jl"] is None:
                jl = ""
            else:
                jk, jwhy = jl_rule_label(ent["jl"])
                jl = (f'<span class="badge {SP.CSS[jk]}">{esc(SP.DISPLAY[jk])}</span><br><span class="small">This site\'s rule applied to the Julia record'
                      + (f" ({esc(jwhy)})" if jwhy else "") + ".</span>")
            out.append(f'<tr class="status-row"><th>{lab}</th><td data-py-label="{esc(TIER[name]["label"])}">{py}</td><td>{jl}</td></tr>')
            continue
        py = "" if ent["py"] is None else (EVB[name][key] if lang == "py" and name in EVB and key in EVB[name] else ent["py"][key])
        jl = "" if ent["jl"] is None else jl_fix(ent["jl"][key])
        out.append(f"<tr><th>{lab}</th><td>{esc(py)}</td><td>{esc(jl)}</td></tr>")
    out.append("</tbody></table>")
    fd = ent["flag_detail"].replace("case count: 336 on both.", "case count: Python 334 scored (336 listed), Julia 336 of 339 listed.") if name == "rma_glmm" else ent["flag_detail"]
    if ent["jl"] is not None:
        _jn = jl_count_note(ent["jl"].get("result", ""), ent["jl"].get("rcases", ""), ent["jl"].get("gaps", ""))
        fd = (fd + " " + _jn) if _jn else fd
    _tp = ent["flag"] == "DIFFER" and _type_pair(ent.get("py_names", []))
    out.append(f'<p class="{"note" if ent["flag"] == "SAME" else "notice"}"><strong>Numbers: {esc(TYPE_FLAG if _tp else flag_text(ent["flag"], ent["flag_detail"]))}.</strong> {esc(fd)}'
               + ("" if _tp else {"SAME": "", "NOT COMPARABLE": " NOT COMPARABLE means no number can be compared between the two records, which is not the same as differing."}.get(ent["flag"],
                  " DIFFER means the two reports give different numbers for this group; this can come from the two sites counting test cases differently, and does not by itself mean either is wrong."))
               + (" " + TYPE_PAIR_NOTE if _tp else "")
               + "</p>")
    out.append('<p>R-comparison source (the same lines are shown on both sites):</p><pre class="out">' + esc("\n\n".join(ent["source"])) + "</pre>")
    return H + "\n".join(out)


def cross_block(lang: str, name: str) -> str:
    return "## Compared with Julia\n\n" + raw(cross_inner(lang, name))


def cross_table_html() -> str:
    out = []
    H = "## Compared with Julia\n\n" + raw(USE_NOTE) + "\n"
    if CROSS is None:
        return H + raw('<p class="note">shared/cross.json is not built yet.</p>')
    pairs = [_live_pair(p) for p in CROSS["pairs"]]
    nd, ns, nc, ntp = (sum(1 for p in pairs if p["flag"] == f) for f in ("DIFFER", "SAME", "NOT COMPARABLE", TYPE_FLAG))
    nsd = sum(1 for p in pairs if flag_text(p["flag"], p["flag_detail"]) != p["flag"])
    out.append("<p>One row per pair of evidence groups that describe the same R function(s) in metafor for Python and metafor for Julia. Both are compared with the same "
               "R metafor 5.3-4 (pinned commit 0031b3e). \"DIFFER\" is shown wherever the two reports give different numbers (for example because the two sites count test cases in different groups); nothing is "
               f"averaged or smoothed. In the comparison of 3 and 4 December 2026 each package was run against its own newly written set of R calls. The two sets were written separately and have no case in common, so the case counts differ in almost every row; such a row shows two separate results against R, not a difference between the two packages. The same table is on the Julia site. Pairs: {len(pairs)}; DIFFER: {nd}; SAME: {ns} ({nsd} of these have groups that cover different sets of functions, so only the numbers are the same); "
               f"NOT COMPARABLE: {nc} (no number can be compared, which is not the same as differing). {TYPE_FLAG}: {ntp} (each pairs a Python data type, a result container with no comparison of its own, with a Julia function group; they differ in what is compared, not in any number, so they are not counted as DIFFER, and the Python functions that return those types have their own rows). Where the Python counts do not agree with the R case count ({'; '.join(REC[k]['label'] for k in REC if unreconciled(k))}), the reports do not reconcile them ({SP.NOT_RECONCILED}), so a difference against Julia for those groups is not explained either. The Python figures, including the Python counts quoted in the Numbers column, are read from the current Python records each time this site is built. The Julia figures (counts and wording) are those of the shared comparison file written on {CROSS_JL_DATE}; the Julia site has re-run some of its groups since, so a Julia figure in this table can be older than the one on the Julia site's own pages, and the Numbers column is computed from these dated figures. The section is for readers who also use the Julia package; if you only use Python you can skip it.</p>")
    out.append(f'<div class="table-scroll"><table class="ref prose-table xtab"><thead><tr><th>Python group</th><th>Julia group</th><th>R cases (Py / Jl)<br><span class="small">Julia as of {CROSS_JL_DATE}</span></th><th>Matched (Py / Jl)<br><span class="small">Julia as of {CROSS_JL_DATE}</span></th><th>Numbers</th></tr></thead><tbody>')
    for p in pairs:
        out.append(f'<tr><td>{esc(p["py_group"])}<br><span class="small">{esc(p["names"])}</span></td><td>{esc(p["jl_group"])}</td>'
                   f'<td>{esc(p["py_rcases"])}<br>{esc(p["jl_rcases"])}</td><td>{esc(p["py_result"])}<br>{esc(jl_fix(p["jl_result"]))}</td>'
                   f'<td><strong>{esc(flag_text(p["flag"], p["flag_detail"]))}</strong><br><span class="small">{esc(p["flag_detail"])}'
                   + (f" {esc(TYPE_PAIR_NOTE)}" if p["flag"] == TYPE_FLAG else "") + '</span></td></tr>')
    out.append("</tbody></table></div>")
    return H + raw("\n".join(out))


# --------------------------------------------------------------------------------------
# Page writers
# --------------------------------------------------------------------------------------
STATUS = {}          # name -> "measured" | "nv"
PAGES = []


_KEEP = re.compile(r"(<svg\b.*?</svg>|<pre\b.*?</pre>|<code>.*?</code>|`[^`\n]*`|<[A-Za-z][^<>]*>)", re.S)     # tags (and their attributes) are never prose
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
    (r"(?<![\w`>./=-])metafor\b(?!-project|\.org|/)", "<code>metafor</code>"),   # never inside an address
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
    (r"PROVENANCE-glmm-utilities\.md( \(Python worktree root\))?", "the project notes (rma.glmm and utilities comparison record)"),
    (r"W2-REPORT\.md to W5-REPORT\.md", "the project notes"),
    (r"W([2-5])-REPORT\.md", lambda m: f"the project notes ({_NOTES[m.group(1)]} comparison record)"),
    (r"MORNING\.md sections? [\d, and]+(, item \d)?", lambda m: "the project notes (overall summary)" + (m.group(1) or "")),
    (r"MORNING\.md", "the project notes (overall summary)"),
    (r"PROVENANCE-\*\.md files|PROVENANCE-W\*\.md( files)?|PROVENANCE files|<code>PROVENANCE-\*\.md</code> files", "per-file provenance notes"),
    (r"PROVENANCE-[\w-]+\.md", "the project notes"),
    (r"\s*\(copied from planning/w5/[\w./-]+\)", ""),     # 16 December 2026 (py-l1-16dec): the evidence text of 37 entries of setaside_wire.json names the lane folder the file was copied from; shown on a page once labbe reads Measured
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
# internal report identifiers, and words that mean nothing to a reader of the site (review of 2 December: ledger, second person, project team)
_PLAIN_WORDS = [
    (r'<p class="note-on-r"><strong>Note on R:</strong> (?:PY|JL)GAP\d+-[\w-]+[^<]*</p>', ""),
    (r" \((\d+ cases), PYFIX\d+-VERIFY and PYFIX\d+-VERIFY\)", r" (\1)"),
    (r" \(PYFIX\d+-VERIFY, PYFIX\d+-VERIFY\)(?=:)", ""),
    (r"\(PYFIX\d+-VERIFY, PYFIX\d+-VERIFY, ", "("),
    (r"\(PYFIX\d+-VERIFY; ", "("),
    (r"\(PYFIX\d+, PYFIX\d+; second-person checks PYFIX\d+-VERIFY and PYFIX\d+-VERIFY: ", "(checked by an independent reviewer: "),
    (r"\(second-person check, JLFIX\d+-VERIFY\)", "(independent check)"),
    (r"; POSSIBLE-R-ISSUES\.md\)", ")"),
    (r"the two ledgers \(`LEDGER-python\.csv` and `LEDGER-julia\.csv`, recounted on", "the two status records (recounted on"),
    (r"\ba second person(?:'|&#x27;)s\b", "an independent reviewer's"), (r"\bA second person(?:'|&#x27;)s\b", "An independent reviewer's"),
    (r"\ba second person\b", "an independent reviewer"), (r"\bA second person\b", "An independent reviewer"),
    (r"\bthe second person\b", "the independent reviewer"),
    (r"\bSecond-person check", "Independent check"), (r"\bsecond-person check", "independent check"),
    (r"\bsecond person\b", "independent reviewer"),
    (r"\bledgers\b", "status records"), (r"\bledger\b", "status record"),
    (r"\bthe project team\b", "the authors"), (r"\bThe project team\b", "The authors"),
]
_PLAIN = _PLAIN + _PLAIN_WORDS


def plain_words(text: str) -> str:
    """Only the word rules above (for text kept raw, such as the box of links to R's pages, where the other rules must not touch an address)."""
    for pat, rep_ in _PLAIN_WORDS:
        text = _sub_keep_sentences(pat, rep_, text)
    return text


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


_NOPORT = [
    (r"\bearlier port versions\b", "earlier versions"),
    (r"\b[Tt]he port's\b", "this version's"), (r"\b[Tt]he port\b", "this version"),
    (r"(?<![\w-])port(?= (?:uses|needs|has|does)\b)", "this version"),
    (r"(?m)(#.*?)\b(?:port|Port)(?: bug)?:", r"\1Python:"),
    (r"\b([Aa]n? |own )?port of\b", lambda m: (m.group(1) or "") + "translation of"),
    (r"\bports\b", "translations"), (r"(?<![\w/.-])port(?![\w/.-])", "version"),
]


def _noport(text: str) -> str:
    """Last pass over a whole page, code included: the lower-case word 'port' never ships (the PORT optimizer name is upper case and stays)."""
    for pat, rep in _NOPORT:
        text = re.sub(pat, rep, text)
    return text


_KEEPRAW: dict[str, str] = {}


def keep_raw(text: str) -> str:
    """Protect text from every wording filter of write() (links into the other site and to R carry the other version's names)."""
    k = f"@@KEEP{len(_KEEPRAW)}@@"
    _KEEPRAW[k] = text
    return k


def _unkeep(t: str) -> str:
    return re.sub(r"@@KEEP\d+@@", lambda m: _KEEPRAW[m.group(0)], t)


_LOCAL_COMMIT = re.compile(r"(?<![\w-])(?:local )?(?:git )?commit (?!0031b3e)(?=[0-9a-f]{0,7}\d)([0-9a-f]{7,8})\b")      # E2b (19 December 2026): "local git commit <sha>", "git commit <sha>" and "commit <sha>" all read "local commit <sha>" (before, "local git commit" became "local git local commit")
_BARE_SHA = re.compile(r"\b(at|of|and|or|in) (?!0031b3e)(?=[0-9a-f]{0,7}\d)(?=[0-9a-f]{0,7}[a-f])([0-9a-f]{8})\b")
# E2b: names of local refs and of the lane folders named after them never reach a page; the folder of the E2 rerun is shown under a neutral name, as the CM.EL one is (the folders and the records keep their names)
_REF_NAMES = (("py-cmel-16dec", "cm-el-rerun-16dec"), ("py-e2-16dec", "e2-rerun-17dec"))


def local_commits(text: str) -> str:
    """16 December 2026: the source code is not published, so no commit named on a page is a public one; each reads as a local commit (0031b3e is the pinned commit of R metafor itself, which is public)."""
    # 16 December 2026: the folder of the CM.EL rerun has the name of a local branch; pages show a neutral folder name instead (the folder and the records keep their names)
    text = _LOCAL_COMMIT.sub(lambda m: f"local commit {m.group(1)}", text)
    _marked = set(re.findall(r"local commit ([0-9a-f]{8})\b", text))
    text = _BARE_SHA.sub(lambda m: f"{m.group(1)} local commit {m.group(2)}" if m.group(2) in _marked else m.group(0), text)      # a commit named again without the word ("at a6cc7b2d") is marked too
    for _a, _b in _REF_NAMES:
        text = text.replace(_a, _b)
    return text.replace("rstandard, rstudent, cooks_distance and influence", "rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas)")      # merge c: dfbetas and the other functions built on influence use the scoped R-order arithmetic too


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(local_commits(_unkeep(_noport(_unverb(jl_fix(plainify(deport(public_text(text)))))))), encoding="utf-8")      # jl_fix: one grammar fix in Julia-record text shown here; _unverb: R help text and code back verbatim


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


# --------------------------------------------------------------------------------------
# R help pages (docs-port/rd/*.json: a translation of every R metafor 5.3-4 help page).  Each exported function is mapped to the
# help topic that documents it; its reference page shows that topic in R's section order, followed by our status block.
# Text from the help pages is wrapped by verb() so the site's own wording filters (deport, plainify) never touch it.
# --------------------------------------------------------------------------------------
# whether this build of the package ships dataset files (another work stream may be adding them): every page says what is true at build time
_DATA_DIR = Path(mp.__file__).resolve().parent / "data"
N_DATA_FILES = sum(1 for f in _DATA_DIR.glob("*") if f.is_file()) if _DATA_DIR.is_dir() else 0
DATA_LINE = ("No dataset is bundled." if not N_DATA_FILES else
             "This build of the package contains dataset files (metafor/data, from the metadat package); their licence status is described under Limitations.")
RD_DIR = HERE / "rd"
RD: dict[str, dict] = {}
for _f in sorted(RD_DIR.glob("*.json")):
    _d = json.loads(_f.read_text(encoding="utf-8"))
    RD[_d["topic"]] = _d
EXR = WT / "examples" / "rd"                      # translated example scripts (<topic>.py) and R's example code (_r_outputs/src/<topic>.R)
# R's Author section is R's own text (from the Rd file); who made the Python version is said in the Python box
PY_CREDIT = "metafor for Python is by Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer."

_VERB: dict[str, str] = {}


def verb(text: str) -> str:
    """Protect text (R help text, example code) from the site's wording filters; write() puts it back unchanged."""
    k = f"@@VERB{len(_VERB)}@@"
    _VERB[k] = public_text(text)
    return k


def _unverb(t: str) -> str:
    return re.sub(r"@@VERB\d+@@", lambda m: _VERB[m.group(0)], t)


_NATIVE_OF: dict[str, list[str]] = {}            # export name -> topics whose native function list names it
_RNAME_OF: dict[str, list[str]] = {}             # export name -> R names given for it on those topics
for _t, _d in RD.items():
    for _fn in _d["native"]["functions"]:
        _nn = (_fn.get("native_name") or "").strip()
        if _nn in EXPORTS:
            _NATIVE_OF.setdefault(_nn, []).append(_t)
            for _r in re.split(r"\s*(?:/|,)\s*", _fn.get("r_name") or ""):
                _r = _r.split(" (")[0].strip()
                if _r.startswith(".") and _RNAME_OF.get(_nn):
                    _r = _RNAME_OF[_nn][-1].split(".")[0] + _r     # 'leave1out.rma.uni / .rma.mh' -> leave1out.rma.mh
                if re.fullmatch(r"[\w.$<\[\-]+", _r) and _r not in _RNAME_OF.setdefault(_nn, []):
                    _RNAME_OF[_nn].append(_r)
# where a function has several help topics, the main one (R's own page for the method, or the generic)
TOPIC_PREF = {"cooks_distance": "influence.rma.uni", "dfbetas": "influence.rma.uni", "hatvalues": "influence.rma.uni", "render_hc": "print.hc.rma.uni",
              "as_data_frame": "methods.anova.rma"}
# methods with no native entry on any help page: the page of their R method or generic (R names as given by the function's own docstring)
TOPIC_MANUAL = {
    "residuals_mv": ("residuals.rma", ["residuals.rma"]), "cooks_distance_mv": ("influence.rma.mv", ["cooks.distance.rma.mv"]),
    "dfbetas_mv": ("influence.rma.mv", ["dfbetas.rma.mv"]), "render_deltamethod": ("print.deltamethod", ["print.deltamethod"]),
    "format_confint_matreg": ("methods.matreg", ["print.confint.matreg"]), "format_predict_matreg": ("predict.matreg", ["predict.matreg"]),
    "print_predict_matreg": ("predict.matreg", ["predict.matreg"]), "render_selmodel": ("print.rma", ["print.rma.uni"]),
    "as_vcovmat": ("vcov.rma", ["vcov.rma"]), "vcov_mat": ("vcov.rma", ["vcov.rma"]), "reporter_rmd": ("reporter", ["reporter.rma.uni"]),
}


def _topic_of(n: str):
    obj = getattr(mp, n)
    if inspect.isclass(obj) or not callable(obj):
        return None
    c = _NATIVE_OF.get(n, [])
    if c:
        if TOPIC_PREF.get(n) in c:
            return TOPIC_PREF[n]
        if NAMEMAP[n]["rd"] in c:
            return NAMEMAP[n]["rd"]
        return c[0]
    if n in TOPIC_MANUAL:
        return TOPIC_MANUAL[n][0]
    return NAMEMAP[n]["rd"] if NAMEMAP[n]["rd"] in RD else None


TOPIC: dict[str, str | None] = {n: _topic_of(n) for n in EXPORTS}
for _n, (_t, _rs) in TOPIC_MANUAL.items():
    assert _t in RD, _t
    _RNAME_OF.setdefault(_n, list(_rs))
TOPIC_NAMES: dict[str, list[str]] = {t: [n for n in EXPORTS if TOPIC[n] == t] for t in RD}


def r_names(n: str) -> list[str]:
    """R names of an export: the shared name map, else the R names its help topic gives for it."""
    return list(NAMEMAP[n]["r_names"]) or list(_RNAME_OF.get(n, []))


def r_exports_for(rname: str) -> list[str]:
    """Exports that a help page names as the native version of this R function (not a generic that merely covers it)."""
    return [n for n in EXPORTS if rname in _RNAME_OF.get(n, []) and n not in ("forest", "addpoly")]


def topic_href(t: str, where: str = "ref") -> str:
    """Link to a help-topic page from a reference page ("ref") or from another topic page ("topic")."""
    return ("topics/" if where == "ref" else "") + t + ".html"


def fn_href(n: str, where: str = "ref") -> str:
    return ("" if where == "ref" else "../") + _stems[n] + ".html"


_URL = re.compile(r"https?://[^\s<>\"]+[^\s<>\".,;:)]")


def rd_inline(t) -> str:
    h = esc("" if t is None else t)
    h = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", h)
    h = _URL.sub(lambda m: f'<a href="{m.group(0)}">{m.group(0)}</a>', h)
    return h.replace("\n", "<br>\n")


def rd_par(t) -> str:
    return "".join(f"<p>{rd_inline(p)}</p>" for p in re.split(r"\n\s*\n", str(t)) if p.strip())


# ---- R's sections carry R's text; what the translation says about the Python version goes to the "Notes for Python users" box
# A sentence (or a clause, or a parenthesis) that speaks about the Python version rather than translating R's text.
PY_ADD = re.compile(r"\bin Python\b|\bPython (?:has|evaluates|is|accepts|does|package|version|funnel|counterpart)\b|\bthe Python\b|"
                    r"\bnot available(?: in Python| here| through \w+ in Python)? yet\b|\bnot available in Python\b|\bhas no effect yet\b|"
                    r"\bno equivalent in Python\b|\bnot reproduced exactly\b|\bis not on PyPI\b|\bdoes not draw a legend yet\b|\bnot (?:styled|recorded or printed) yet\b|"
                    r"\bdo not (?:apply|read) (?:the theme|them) yet\b|"
                    # what the translation says about R's behaviour or the Python implementation (it is not R's own text)
                    r"\bR-compatible\b|\bseed handling\b|\bR's uniroot\b|a translation of R's|\bpass (?:rng|`rng`)\b|\bthis version\b|\bR passes\b|"
                    r"\bThe R (?:function|print method)\b|\bR (?:stores|offers|can create)\b|\bthere is no \w+ function\b|\brender_\w+ returns\b|"
                    r"\bshared with \w+_default\b|\badd '\.\[plot\]'", re.I)
_SENT = re.compile(r"(?<=[.!?])(?<!e\.g\.)(?<!i\.e\.)(?<!etc\.)(?<!vs\.)\s+(?=[A-Z(`\"'$]|render_)")
_IN_R = re.compile(r"^(\s*)In R,?\s+")


def _split_sentence(s: str) -> tuple[str, bool]:
    """(what stays in R's section, whether something was moved) for one sentence.  A sentence that opens "In R, ..." is R's own
    statement, which the translation only prefixed to contrast it with Python; it stays, without the prefix."""
    m = _IN_R.match(s)
    if m:
        s = s[m.end():]
        s = s[:1].upper() + s[1:]
    if not PY_ADD.search(s):
        return s, False
    parens = [m for m in re.finditer(r"\s*\(((?:[^()]|\([^()]*\))*)\)", s) if PY_ADD.search(m.group(1))]
    if parens and not PY_ADD.search(re.sub(r"\s*\(((?:[^()]|\([^()]*\))*)\)", "", s)):
        r = s
        for m in reversed(parens):
            r = r[:m.start()] + r[m.end():]
        r = r.strip()
        return ("" if re.fullmatch(r"[\s.]*", r) else r), True
    parts = re.split(r";\s+|,\s+(?=which\b|but\b)", s)
    keep = [p for p in parts if not PY_ADD.search(p)]
    if keep and len(keep) < len(parts) and not PY_ADD.search(parts[0]):
        r = "; ".join(keep).rstrip(" .;,") + "."
        return r, True
    return "", True


def split_py(text) -> tuple[str, list[str]]:
    """R's text of a translated paragraph (or paragraphs) and the sentences about the Python version taken out of it."""
    text = "" if text is None else str(text)
    if "```" in text:
        return text, []
    pars, moved, changed = [], [], False
    for p in re.split(r"(\n\s*\n)", text):
        if not p.strip():
            pars.append(p)
            continue
        out = []
        for s in _SENT.split(p):
            r, m = _split_sentence(s)
            if m:
                moved.append(s.strip())
            if r:
                out.append(r)
            changed = changed or r != s
        pars.append(" ".join(out))
    return ("".join(pars).strip("\n") if (moved or changed) else text), moved


def _items_split(items) -> tuple[list, list[str]]:
    """split_py over a section's items (paragraph strings and sub-headed blocks)."""
    if isinstance(items, str):
        r, m = split_py(items)
        return [r], m
    out, moved = [], []
    for x in items or []:
        if isinstance(x, str):
            r, m = split_py(x)
            moved += m
            if r.strip():
                out.append(r)
        else:
            ps = []
            for p in x.get("paragraphs") or []:
                r, m = split_py(p)
                moved += m
                if r.strip():
                    ps.append(r)
            out.append({**x, "paragraphs": ps})
    return out, moved


def py_moved(t: str) -> list[tuple[str, list[str]]]:
    """For each of R's sections of a topic, the sentences about the Python version that the box shows instead."""
    d = RD[t]
    out = []
    for k in d["rd_sections"]:
        if k == "description":
            m = split_py(d["description"])[1]
        elif k == "details":
            m = _items_split(d["details"])[1]
        elif k == "note":
            m = _items_split(d["note"])[1]
        elif k.startswith("section:"):
            m = _items_split(d["sections"][k.split(":", 1)[1]])[1]
        else:
            continue
        if m:
            out.append((rdsrc.section_title(k), m))
    return out


def _lexer_ok(code: str, lang: str) -> str:
    from pygments.lexers import get_lexer_by_name
    from pygments.token import Error
    return lang if not any(tok is Error for tok, _v in get_lexer_by_name(lang).get_tokens(code)) else "text"


def code_block(code: str, lang: str) -> str:
    """A highlighted, verbatim code block (MyST code-block with class rd-verbatim)."""
    lang = _lexer_ok(code, lang)
    body = code.rstrip("\n")
    ticks = "```"
    while ticks in body:
        ticks += "`"
    return f"{ticks}{{code-block}} {lang}\n:class: rd-verbatim\n\n{verb(body)}\n{ticks}\n"


def r_example_code(t: str) -> str | None:
    f = EXR / "_r_outputs" / "src" / f"{t}.R"
    if not f.exists():
        return None
    txt = f.read_text(encoding="utf-8")
    i = txt.find("### ** Examples")
    return (txt[i + len("### ** Examples"):] if i >= 0 else txt).strip("\n") + "\n"


def py_example_code(t: str) -> str | None:
    f = EXR / f"{t}.py"
    return f.read_text(encoding="utf-8") if f.exists() else None


_NOT_ARG_WORDS = {"via", "ddd", "self", "res", "or", "the", "other", "keyword", "arguments", "and", "in", "only", "native", "file", "rec", "trace_", "obj"}


def _arg_tokens(native: str) -> list[str]:
    return re.findall(r"[A-Za-z_]\w*", native or "")


def _sig_params(obj) -> list | None:
    try:
        return list(inspect.signature(obj).parameters.values())
    except (TypeError, ValueError):
        return None


def _param_native(p) -> str:
    return ("*" if p.kind is p.VAR_POSITIONAL else "**" if p.kind is p.VAR_KEYWORD else "") + p.name


def _param_default(p) -> str:
    """The default of a live parameter as the page shows it: "required", "None", "REML" (strings quoted), or n/a."""
    if p is None or p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
        return "n/a"
    if p.default is inspect.Parameter.empty:
        return "required"
    v = p.default
    if type(v) is object or (repr(v).startswith("<") and " at 0x" in repr(v)):
        return "unset"                                   # a sentinel: like an R argument left missing
    if isinstance(v, str):
        return json.dumps(v)
    if callable(v) and not isinstance(v, type):
        return getattr(v, "__name__", repr(v))
    return repr(v)


# Generic functions that dispatch on x: the help topic of each method and the live function that implements it.  The
# arguments of every method appear on the generic's function page (they are passed through its *args / **kw).
DISPATCH = {
    "forest": [("forest.rma", "metafor.forest_plot", "forest_rma", "x is a fitted model"),
               ("forest.cumul.rma", "metafor.forest_plot", "forest_cumul", "x is the result of cumul()"),
               ("forest.default", "metafor.forest_plot", "forest_default", "x holds the estimates")],
    "funnel": [("funnel", "metafor.funnel_plot", "funnel_rma", "x is a fitted model"),
               ("funnel", "metafor.funnel_plot", "funnel_default", "x holds the estimates")],
    "addpoly": [("addpoly.rma", "metafor.addpoly_plot", "addpoly_rma", "x is a fitted model"),
                ("addpoly.predict.rma", "metafor.addpoly_plot", "addpoly_predict_rma", "x is the result of predict()"),
                ("addpoly.default", "metafor.addpoly_plot", "addpoly_default", "x holds the estimates")],
    "confint": [("confint.rma", "metafor", "confint_rma_mv", "x is an rma_mv fit"),
                ("confint.rma", "metafor", "confint_selmodel", "x is a selection model")],
    "profile": [("profile.rma", "metafor.profile_likelihood", "profile", "x is an rma_uni or rma_mv fit"),
                ("profile.rma", "metafor", "profile_selmodel", "x is a selection model"),
                ("profile.rma", "metafor", "profile_rma_ls", "x is a location-scale model")],
    "plot": [("plot.rma", "metafor", "plot_rma", "x is an rma_uni, rma_mh or rma_peto fit"),
             ("plot.rma", "metafor", "plot_rma_mv", "x is an rma_mv fit"),
             ("plot.rma", "metafor", "plot_rma_glmm", "x is an rma_glmm fit"),
             ("plot.infl.rma.uni", "metafor", "plot_infl", "x is the result of influence()"),
             ("plot.cumul.rma", "metafor", "plot_cumul", "x is the result of cumul()"),
             ("plot.gosh.rma", "metafor", "plot_gosh", "x is the result of gosh()"),
             ("plot.permutest.rma.uni", "metafor", "plot_permutest", "x is the result of permutest()"),
             ("plot.vif.rma", "metafor", "plot_vif", "x is the result of vif()"),
             ("plot.rma.uni.selmodel", "metafor", "plot_selmodel", "x is a selection model")],
}
# the R method each dispatched implementation stands for (the label used for it in Usage, Arguments and reader text)
R_METHOD = {"forest_rma": "forest.rma", "forest_cumul": "forest.cumul.rma", "forest_default": "forest.default",
            "funnel_rma": "funnel.rma", "funnel_default": "funnel.default",
            "confint_rma_mv": "confint.rma.mv", "confint_selmodel": "confint.rma.uni.selmodel",
            "addpoly_rma": "addpoly.rma", "addpoly_predict_rma": "addpoly.predict.rma", "addpoly_default": "addpoly.default"}
# implementations that are not exported: reader text names them by their R method, and code calls the generic
_HIDDEN_IMPL = {fn: (R_METHOD.get(fn, fn), g) for g, ents in DISPATCH.items() for _mt, _m, fn, _w in ents if fn not in EXPORTS}
assert all(fn in R_METHOD for fn in _HIDDEN_IMPL), "every non-exported implementation needs its R method name in R_METHOD"


def _impl(mod: str, fn: str):
    import importlib
    return getattr(importlib.import_module(mod), fn)


def _dispatch(name: str) -> list[tuple]:
    out = []
    for mt, mod, fn, when in DISPATCH.get(name, []):
        if mt not in RD:
            raise SystemExit(f"DISPATCH {name}: no help topic {mt}")
        out.append((mt, _impl(mod, fn), fn, when))
    return out


def _params_of(fns) -> list:
    """Parameters of one or more live functions, first occurrence of each name kept, in signature order."""
    seen, out = set(), []
    for f in fns:
        for p in (_sig_params(f) or []):
            if p.name not in seen:
                seen.add(p.name)
                out.append(p)
    return out


_VIA_DOTS = re.compile(r"passed through `?\.\.\.`?|accepted through `?\.\.\.`?|R passes (?:it|them) through|read from `?\.\.\.`?|reads? from its `?\.\.\.`?"
                       r"|\(via `?\.\.\.`?\)|hidden R argument|R accepts [^.]* through|in R (?:it is )?passed through", re.I)
# the many ways the translation marked an argument as Python's own; the table states it once, in one wording
_LABEL_PHRASES = re.compile(
    r"^\s*(?:(?:Python[- ]only(?: explicit)?(?: arguments?)?|Python[- ]specific|Native[- ]only arguments?|Native arguments?(?: of [\w.]+)?(?: \([^)]*\))?|Only in Python|"
    r"Python and Julia only|Arguments? not in (?:R|the R usage of this help page)|Explicit (?:Python )?argument(?: of [\w.]+)?(?: \([^)]*\))?|Given through \*\*ddd|"
    r"Passed (?:as (?:a )?keywords?|through \*\*\w+)(?:; [^.]*)?|Not a documented R argument|Python-only arguments? of [\w.()]+)\s*[:.,;]?\s*)+", re.I)


def _clean(t: str) -> str:
    t = (t or "").strip()
    t = re.sub(r"^\s*(?:Python:\s*)+", "", t)
    t = _LABEL_PHRASES.sub("", t).strip()
    t = re.sub(r"\s*(?:Passed through \*\*\w+\.)\s*$", "", t)
    if not t or re.match(r"[A-Za-z]\w*[._(]", t):
        return t                                     # starts with a name (forest.default, rma_uni(...)): its case is kept
    return t[:1].upper() + t[1:]


def _jidx(t: str):
    """The translated argument rows of a topic: by R argument name (only names that R's \\arguments lists), and the rest."""
    rd = set(rdsrc.arg_names(t))
    by_r, extras = {}, []
    for a in RD[t]["arguments"]:
        rn = re.sub(r"\([^)]*\)", " ", a.get("r_name") or "")
        names = [x.split(":")[-1].strip() for x in re.split(r"\s*[,/]\s*", rn) if x.strip()]
        hit = [x for x in names if x in rd]
        for x in hit:
            by_r.setdefault(x, a)
        if not hit:
            extras.append(a)
    return by_r, extras


def _desc_html(a: dict, with_note: bool = True) -> str:
    desc = rd_inline(a.get("description") or "")
    note = _clean(a.get("note") or "") if with_note else ""
    if note:
        desc += '<br><span class="small">Python: ' + rd_inline(note) + "</span>"
    return desc


def _avail_lead(a: dict) -> str:
    avail = (a.get("availability") or "available").strip()
    if avail == "available":
        return ""
    txt = " ".join([a.get("description") or "", a.get("note") or ""]).lower()
    return "" if txt.lstrip().startswith("not available") else f"<strong>{esc(avail[0].upper() + avail[1:])}.</strong> "


def _row(native: str, rname: str, default: str, body: str, toks) -> str:
    return (f'<tr data-args="{esc(" ".join(toks))}" data-r="{esc(rname)}"><td>{native}</td>'
            f'<td>{("<code>" + esc(rname) + "</code>") if rname else "<em>not in R</em>"}</td><td><code>{esc(default)}</code></td><td>{body}</td></tr>')


PY_ONLY = "<strong>Python only.</strong> "
# help topics of the model-fitting functions: they disregard the na_action keyword with a warning and read the module option instead
FITTER_TOPICS = {"rma.uni", "rma.mh", "rma.peto", "rma.mv", "rma.glmm"}
# what the common Python-only parameters do, for functions whose help-page translation does not describe them
COMMON_PY_ARGS = {
    "na_action": ('What to do with studies that have missing values. "na.omit" leaves them out of the fit; "na.exclude" also leaves them out of the fit '
                  'but keeps a row for them, filled with missing values, in results that have one row per study; "na.pass" passes them on; '
                  '"na.fail" stops with an error. Where the default is None, the setting that the model was fitted with is used. '
                  "R has no such argument: it reads the setting from its na.action option."),
    # the model-fitting functions keep the keyword in their signature but do not act on it (checked by running them, 4 December)
    "na_action@fitter": ("Not a working argument: a value given here is disregarded with the warning \"Extra argument ('na.action') disregarded.\", "
                         "as in R, where na.action given to a model-fitting function falls into ... and is disregarded. "
                         "How studies with missing values are handled is a module option, the counterpart of R's options(na.action = ...): "
                         "set it before fitting with metafor.set_na_action(\"na.omit\"), \"na.exclude\", \"na.pass\" or \"na.fail\" "
                         "(the default is \"na.omit\") and read it with metafor.get_na_action(). "
                         "The value in force at fit time is stored on the fit as na_action and is the default of the methods that take an na_action keyword."),
    "draw": "Whether to draw the figure with matplotlib; with False only the plot data are returned.",
    "ax": "A matplotlib Axes to draw into; if None, a new figure is used.",
    "file": "A file-like object to write the output to (default: standard output).",
    "trace": "An existing drawing record to add to.",
    "rng": "A numpy random Generator or an integer seed for the random draws.",
}
VIA_DOTS = "<strong>In R passed through <code>...</code>.</strong> "


def _pdefault_cell(pname: str, methods) -> tuple[str, str] | None:
    """For a topic shared by several methods: (Default cell, lead) when the methods differ in this parameter, else None."""
    if not methods or len(methods) < 2:
        return None
    have = [(lab, q) for lab, f in methods for q in (_sig_params(f) or []) if q.name == pname]
    if not have:
        return None
    if len(have) == len(methods) and len({_param_default(q) for _l, q in have}) == 1:
        return None
    cell = "; ".join(f"{lab}: {_param_default(q)}" for lab, q in have)
    lead = "" if len(have) == len(methods) else "<strong>Only for " + " and ".join(f"<code>{esc(lab)}</code>" for lab, _q in have) + ".</strong> "
    return cell, lead


def _siblings(t: str, owner: str | None) -> list[str]:
    """The other exported functions that a help page documents."""
    return [n for n in dict.fromkeys(TOPIC_NAMES.get(t, []) + sorted({n for n, ts in _NATIVE_OF.items() if t in ts and TOPIC[n] != t}))
            if n != owner and callable(getattr(mp, n)) and not inspect.isclass(getattr(mp, n))]


def _accepted_by(t: str, owner: str | None, cands: list[str], hint: str = "") -> str:
    """For an R argument that the page's function does not take: the other Python functions of the help page that do
    (only those the translation names for it, when it names any)."""
    if owner is None:
        return ""
    hits = []
    sib = _siblings(t, owner)
    named = [n for n in sib if re.search(r"(?<![\w.])" + re.escape(n) + r"(?!\w)", hint)]
    for n in (named or sib):
        q = next((q for q in (_sig_params(getattr(mp, n)) or []) if q.name in cands and q.kind not in (q.VAR_POSITIONAL, q.VAR_KEYWORD)), None)
        if q is not None:
            hits.append(f'<a href="{fn_href(n)}"><code>{esc(n)}</code></a> (<code>{esc(q.name)}</code>, default <code>{esc(_param_default(q))}</code>)')
    return ('<br><span class="small">Python: taken by ' + ", ".join(hits) + ", which this help page also documents.</span>") if hits else ""


def _table(t: str, params: list, owner: str | None, methods=None, dots_note: str = "") -> tuple[str, int]:
    """One row per argument of R's \\arguments (the Rd file's list, in its order), the live default joined by name; then each
    parameter of the live signature that R does not list, marked once.  methods: [(R method, function)] when one help page
    covers several methods (their defaults are given per method).  Returns (html, number of rows)."""
    by_r, extras = _jidx(t)
    pmap = {p.name: p for p in params if p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)}
    var = [p for p in params if p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD)]
    used, rows = set(), []
    hidden = [a for a in extras if not any(x in pmap for x in _arg_tokens(a.get("native_name")))]
    for rn in rdsrc.arg_names(t):
        a = by_r.get(rn, {})
        if rn == "...":
            body = _avail_lead(a) + verb(_desc_html(a) if a else "Other arguments.")
            hid = [x for x in hidden if (x.get("native_name") or "").strip() and not (x.get("native_name") or "").startswith("**")]
            if hid and var:
                body += ('<br><span class="small">Python: also accepted here: '
                         + "; ".join(f"<code>{esc(x['native_name'])}</code> ({verb(rd_inline(_clean(x.get('description') or '')))})" for x in hid) + "</span>")
            body += dots_note
            if var:
                used |= {p.name for p in var}
                rows.append(_row(", ".join(f"<code>{esc(_param_native(p))}</code>" for p in var), "...", "n/a", body, [p.name for p in var]))
            else:
                na = owner is None or (a.get("availability") or "available").strip() != "available"
                rows.append(_row("<em>not available</em>" if na else f"<em>not an argument of {esc(owner)}</em>", "...", "n/a", body, []))
            continue
        cands = [x for x in _arg_tokens(a.get("native_name")) if x not in _NOT_ARG_WORDS] + [rn.replace(".", "_"), rn]
        p = next((pmap[c] for c in cands if c in pmap and c not in used), None)
        body = _avail_lead(a) + verb(_desc_html(a) if a else rd_inline("(No translated description.)"))
        if p is not None:
            used.add(p.name)
            md = _pdefault_cell(p.name, methods)
            rows.append(_row(f"<code>{esc(p.name)}</code>", rn, md[0] if md else _param_default(p), (md[1] if md else "") + body, [p.name]))
        else:
            na = (a.get("availability") or "available").strip() != "available" or owner is None
            rows.append(_row("<em>not available</em>" if na else f"<em>not an argument of {esc(owner)}</em>", rn, "n/a",
                             body + ("" if na else _accepted_by(t, owner, cands, " ".join([a.get("native_name") or "", a.get("description") or "", a.get("note") or ""]))), []))
    for p in params:
        if p.name in used:
            continue
        a = next((x for x in extras if p.name in _arg_tokens(x.get("native_name"))), None)
        if p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
            body = PY_ONLY + (f"Collects further {'positional' if p.kind is p.VAR_POSITIONAL else 'keyword'} arguments.")
            hid = [x for x in hidden if (x.get("native_name") or "").strip() and not (x.get("native_name") or "").startswith("**")]
            if hid:
                body += " Accepted here: " + "; ".join(f"<code>{esc(x['native_name'])}</code> ({verb(rd_inline(_clean(x.get('description') or '')))})" for x in hid) + "."
            rows.append(_row(f"<code>{esc(_param_native(p))}</code>", "", "n/a", body + dots_note, [p.name]))
            continue
        txt = " ".join([(a or {}).get("note") or "", (a or {}).get("description") or "", (a or {}).get("r_name") or ""])
        if a is not None and _VIA_DOTS.search(txt):
            rn = re.sub(r"\([^)]*\)", "", a.get("r_name") or "").strip() or p.name.replace("_", ".")
            lead, rname = VIA_DOTS.replace(".</strong>", f" (as <code>{esc(rn)}</code>).</strong>"), "..."
        else:
            lead, rname = PY_ONLY, ""
        md = _pdefault_cell(p.name, methods)
        if p.name == "na_action" and t in FITTER_TOPICS:
            d = verb(rd_inline(COMMON_PY_ARGS["na_action@fitter"]))
        else:
            d = verb(rd_inline(_clean((a or {}).get("description") or "") or COMMON_PY_ARGS.get(p.name, "")) +
                     ((' <span class="small">' + rd_inline(_clean(a.get("note") or "")) + "</span>") if a and _clean(a.get("note") or "") else ""))
        rows.append(_row(f"<code>{esc(p.name)}</code>", rname, md[0] if md else _param_default(p), lead + (md[1] if md else "") + _avail_lead(a or {}) + d, [p.name]))
    if owner is not None and not methods:
        # parameters that only other functions of this help page take (cooks_distance's cluster on influence's page)
        rargs = set(rdsrc.arg_names(t)) | {x.replace(".", "_") for x in rdsrc.arg_names(t)}
        seen = {p.name for p in params}
        for n in _siblings(t, owner):
            for q in (_sig_params(getattr(mp, n)) or []):
                if q.name in seen or q.name in rargs or q.kind in (q.VAR_POSITIONAL, q.VAR_KEYWORD) or q.name in ("na_action", "file"):
                    continue
                seen.add(q.name)
                a = next((x for x in extras if q.name in _arg_tokens(x.get("native_name"))), None)
                d = verb(rd_inline(_clean((a or {}).get("description") or "") or COMMON_PY_ARGS.get(q.name, "")))
                rows.append(_row(f"<code>{esc(q.name)}</code><br><em>not an argument of {esc(owner)}</em>", "", "n/a",
                                 PY_ONLY + d + _accepted_by(t, owner, [q.name]), []))
    if not rows:
        return '<p class="note">No arguments.</p>', 0
    return ('<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table>"), len(rows)


def _topic_fns(t: str) -> list:
    """The live functions a help topic documents (its main exports first)."""
    out = []
    for n in TOPIC_NAMES.get(t, []) + sorted({n for n, ts in _NATIVE_OF.items() if t in ts and TOPIC[n] != t}):
        o = getattr(mp, n)
        if callable(o) and not inspect.isclass(o):
            out.append(o)
    for n, ents in DISPATCH.items():
        for mt, mod, fn, _w in ents:
            if mt == t:
                out.append(_impl(mod, fn))
    return out


def _same_topic_methods(t: str, name: str):
    """[(R method, function)] of a generic whose methods share its own help page (funnel: funnel.rma and funnel.default)."""
    return [(R_METHOD.get(fn, fn), f) for mt, f, fn, _w in _dispatch(name) if mt == t]


def args_table(t: str | None, name: str | None) -> str:
    """The Arguments section: R's arguments (the Rd file's list) joined with the live signature of the function (a generic
    whose methods share its help page: the methods' parameters too, with their defaults per method)."""
    if t is None:
        params = _sig_params(getattr(mp, name)) or []
        rows = [_row(f"<code>{esc(_param_native(p))}</code>", "", _param_default(p),
                     PY_ONLY + ("Collects further keyword arguments." if p.kind is p.VAR_KEYWORD else
                                "Collects further positional arguments." if p.kind is p.VAR_POSITIONAL else "There is no R help page for this name."),
                     [p.name]) for p in params]
        if not rows:
            return '<p class="note">No arguments.</p>'
        return ('<table class="ref args"><thead><tr><th>Argument</th><th>R name</th><th>Default</th><th>Description</th></tr></thead><tbody>'
                + "".join(rows) + "</tbody></table>")
    if name is None:
        h, _ = _table(t, _params_of(_topic_fns(t)), None)
        return h
    obj = getattr(mp, name)
    same = _same_topic_methods(t, name)
    others = [mt for mt, _f, _fn, _w in _dispatch(name) if mt != t]
    note = ('<br><span class="small">Python: the arguments of the methods (' + ", ".join(f"<code>{esc(m)}</code>" for m in dict.fromkeys(others))
            + ") are listed in the Notes for Python users box.</span>") if others else ""
    h, _ = _table(t, _params_of([obj] + [f for _l, f in same]), name, same if len(same) > 1 else None, note)
    return h


def method_tables(t: str, name: str) -> str:
    """For a generic whose methods have help pages of their own (forest: forest.rma, forest.cumul.rma, forest.default): each
    method's call and arguments, for the Python box (R's own page for the generic lists only x and ...)."""
    groups: dict[str, list] = {}
    for mt, f, fn, when in _dispatch(name):
        if mt != t:
            groups.setdefault(mt, []).append((f, fn, when))
    h = []
    same = [(f, fn, w) for mt, f, fn, w in _dispatch(name) if mt == t]
    if len(same) > 1:                  # methods that share the generic's own help page (funnel.rma and funnel.default): one table each
        for f, fn, when in same:
            sub, _ = _table(t, _params_of([f]), name)
            h.append(f'<details class="py-method"><summary><h4 class="py-notes-h rd-method">Arguments of <code>{esc(R_METHOD.get(fn, fn))}</code> '
                     f"(used when {esc(when)}; passed through <code>{esc(name)}</code>)</h4></summary>"
                     f'<pre class="py-sig">{esc(live_call(name, f))}</pre>' + sub + "</details>")
    for mt, impls in groups.items():
        when = "; ".join(w for _f, _fn, w in impls)
        sub, _ = _table(mt, _params_of([f for f, _fn, _w in impls]), name)
        calls = "\n".join(live_call(name, f) for f, _fn, _w in impls)
        h.append(f'<details class="py-method"><summary><h4 class="py-notes-h rd-method">Arguments of <a href="{topic_href(mt)}"><code>{esc(mt)}</code></a> '
                 f"(used when {esc(when)}; passed through <code>{esc(name)}</code>)</h4></summary>"
                 f'<pre class="py-sig">{esc(calls)}</pre>' + sub + "</details>")
    return "".join(h)


def see_also_html(t: str, where: str = "ref", items=None) -> str:
    """The links of R's See Also section, each with a short clause saying what the linked function is for
    (docs-port/seealso_phrases.py; the clauses are this site's own words)."""
    out = []
    for s_ in (RD[t]["see_also"] if items is None else items):
        s_ = s_.strip()
        what = seealso_phrases.PHRASE.get(s_)
        s_ = _HIDDEN_IMPL[s_][0] if s_ in _HIDDEN_IMPL else s_          # an internal method is named by its R method
        what = what or seealso_phrases.PHRASE.get(s_)
        if s_ in EXPORTS:
            link = f'<a href="{fn_href(s_, where)}"><code>{esc(s_)}</code></a>'
        elif s_ in RD:
            link = f'<a href="{topic_href(s_, where)}"><code>{esc(s_)}</code></a>'
        else:
            link = f"<code>{esc(s_)}</code>"
        out.append(f"<li>{link}" + (f": {esc(what)}" if what else "") + "</li>")
    return '<ul class="see-also">' + "".join(out) + "</ul>" if out else '<p class="note">None listed.</p>'


def _items_html(items) -> str:
    h = []
    for x in items:
        if isinstance(x, str):
            h.append(rd_par(x))
        else:
            tag = "h4" if (x.get("level") or 2) >= 3 else "h3"
            h.append(f'<{tag} class="rd-sub">{rd_inline(x.get("heading") or "")}</{tag}>' + "".join(rd_par(p) for p in x.get("paragraphs") or []))
    return "".join(h)


def _value_html(v: dict) -> str:
    h = rd_par(v.get("summary") or "")
    if v.get("fields"):
        h += ('<table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody>'
              + "".join(f'<tr><td><code>{esc(fl.get("native_name") or "")}</code></td><td><code>{esc(fl.get("r_name") or "")}</code></td>'
                        f'<td>{rd_inline(fl.get("description") or "")}</td></tr>' for fl in v["fields"]) + "</tbody></table>")
    return h


def _vkey(s: str) -> str:
    return re.sub(r"\s+", "", s or "")


def _word_ratio(a: str, b: str) -> float:
    """How much of two texts is the same words in the same order (0 to 1), ignoring case and punctuation."""
    import difflib
    wa, wb = re.sub(r"[^a-z0-9]+", " ", a.lower()).split(), re.sub(r"[^a-z0-9]+", " ", b.lower()).split()
    return difflib.SequenceMatcher(None, wa, wb).ratio() if wa and wb else 0.0


def value_rows(t: str):
    """R's \\value items (from the Rd file, in its order), each joined with the translated field of the same R name;
    returns (parts, unmatched json fields).  parts: ("text", R's paragraph) or ("item", R name, native name, html)."""
    fields = list((RD[t].get("value") or {}).get("fields") or [])
    used, parts = set(), []
    for p in rdsrc.value_parts(t):
        if p[0] == "text":
            parts.append(p)
            continue
        _k, rname, rdesc = p
        j = next((i for i, f in enumerate(fields) if i not in used and _vkey(f.get("r_name")) == _vkey(rname)), None)
        f = fields[j] if j is not None else {}
        if j is not None:
            used.add(j)
        nat = (f.get("native_name") or "").strip()
        if not nat or re.fullmatch(r"_+", nat):
            nat = "..." if rname == "..." else rname.replace(".", "_")
        trans = (f.get("description") or "").strip()
        r_txt, moved = split_py(trans)
        if trans and _word_ratio(trans, rdesc) < 0.5:            # the translation says more than R does: R's words stay, the rest is marked
            r_txt, moved = "", [trans]
        body = rd_inline(r_txt if r_txt.strip() else rdesc)
        if moved:
            body += '<br><span class="small">Python: ' + rd_inline(" ".join(moved)) + "</span>"
        parts.append(("item", rname, nat, body))
    return parts, [f for i, f in enumerate(fields) if i not in used]


def rd_value_html(t: str) -> str:
    """R's Value section: R's own paragraphs and items in the Rd file's order (item descriptions translated)."""
    h, rows = [], []

    def flush():
        if rows:
            h.append('<table class="ref"><thead><tr><th>Field</th><th>R name</th><th>Description</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")
            rows.clear()
    for p in value_rows(t)[0]:
        if p[0] == "text":
            flush()
            h.append(f"<p>{rd_inline(p[1])}</p>")
        else:
            rows.append(f'<tr><td><code>{esc(p[2])}</code></td><td><code>{esc(p[1])}</code></td><td>{p[3]}</td></tr>')
    flush()
    return "".join(h)


# ---- the translated examples as a reader sees them -----------------------------------------------------------------------
NOT_RUN_OPEN = "# ---- not run by default (as in R): R wraps this part in \\dontrun{} ----"
NOT_RUN_CLOSE = "# ---- end of the part not run by default ----"
_HARNESS = re.compile(r"^\s*(?:import os, sys|sys\.path\.insert\(.*_harness.*\)|from rdrec import .*)\s*$")
_TEST_NOTE = re.compile(r"dontrun|matplotlib is not installed|example server|_harness|rec\(|\(R recorded no numbers|R recorded no numbers|vifrec|rdrec|\bW\d\b", re.I)


def _comment_fix(ln: str) -> str:
    """Comments of the translation speak of metafor for Python, never of internal modules or work streams."""
    ln = re.sub(r"\s*\(w\d_\w+\.py\)", "", ln)
    ln = re.sub(r"the W\d pair \([^)]*\)", "another implementation", ln)
    ln = re.sub(r"\b(?:metafor\.)?w\d_\w+\.(\w+)", r"\1", ln)
    ln = re.sub(r"draw=False: the server python has no matplotlib, so metafor for Python's trace is built but not rendered|draw=False: the server python has no matplotlib, so the port's trace is built but not rendered",
                "draw=False: only the plot data and the recorded drawing steps are returned; the figures on the plots pages are drawn with matplotlib", ln)
    ln = re.sub(r"\bthe port's\b", "metafor for Python's", ln)
    ln = re.sub(r"\b(?:in )?the port\b", lambda m: ("in " if m.group(0).startswith("in ") else "") + "metafor for Python", ln)
    ln = re.sub(r"\(the W\d version\)\s*", "", ln)
    return ln


def _first_arg(args: str) -> str:
    """The first argument of a call's argument text (split at the first comma that is not inside brackets or a string)."""
    depth, q, k = 0, None, 0
    while k < len(args):
        c = args[k]
        if q:
            if c == "\\":
                k += 1
            elif c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            return args[:k]
        k += 1
    return args


def _strip_rec(src: str) -> str:
    """rec("L12", expr) -> print(expr); rec("DONE", None) is dropped.  Only the recorded object is printed: further
    arguments of rec() (rec("L19", res, estimate=res.beta)) belong to the test run, and the key may be a variable."""
    out, i = [], 0
    for m in re.finditer(r"(?m)(^[ \t]*|(?<=; )|(?<=: ))rec\(\s*(\"[^\"]*\"|'[^']*'|[A-Za-z_]\w*)\s*,\s*", src):
        if m.start() < i:
            continue
        j, depth = m.end(), 1
        while j < len(src) and depth:
            c = src[j]
            if c in "([{":
                depth += 1
            elif c in ")]}":
                depth -= 1
            elif c in "\"'":
                q = c
                j += 1
                while j < len(src) and src[j] != q:
                    j += 2 if src[j] == "\\" else 1
            j += 1
        expr = _first_arg(src[m.end():j - 1]).strip().rstrip(",")
        out.append(src[i:m.start()])
        if expr != "None":
            out.append(m.group(1) + "print(" + expr + ")")
        else:
            k = src.find("\n", j)
            j = len(src) if k < 0 else k + 1
            out.append("")
        i = j
    out.append(src[i:])
    return "".join(out)


READABLE_PRINTS = True       # tools/readable_prints.py switches this off to see the code before the print() calls are rewritten


def reader_example(t: str) -> str | None:
    r = _reader_example(t)
    return None if r is None else _noport(r)


def _reader_example(t: str) -> str | None:
    """The translated example script as shown: without the lines that record results for the test run, with every \\dontrun
    block of R's example translated in place (marked as not run by default), and with metafor's own data loader."""
    py = py_example_code(t)
    if py is None:
        return None
    lines = py.splitlines()
    k = 0
    while k < len(lines) and (lines[k].startswith("#") or not lines[k].strip()):
        k += 1                                   # the translator's header comments (test-run notes) are left out
    lines = lines[k:]
    blocks = (RD[t]["examples"].get("dontrun") or [])
    ins: dict[int, list[str]] = {}
    pos = 0
    for b in blocks:
        code = [NOT_RUN_OPEN] + b["python"].splitlines() + [NOT_RUN_CLOSE]
        if b["where"] == "end":
            ins.setdefault(len(lines), []).extend(code)
            continue
        idx = next((i for i in range(pos, len(lines)) if lines[i].strip() == b["line"].strip()), None)
        if idx is None:
            raise SystemExit(f"examples of {t}: the anchor line {b['line']!r} of a \\dontrun block is not in examples/rd/{t}.py")
        at = idx + 1 if b["where"] == "after" else idx
        ins.setdefault(at, []).extend(code)
        pos = idx + 1
    out, base = [], None
    for i, ln in enumerate(lines + [""]):
        if i in ins:
            out.extend(ins[i])
        if i == len(lines):
            break
        if _HARNESS.match(ln):
            continue
        if ln.lstrip().startswith("#") and _TEST_NOTE.search(ln):
            continue
        ln = re.sub(r"^(\s*with step\(.*?\):)\s*#.*$", r"\1", ln)           # a test-step line with a comment opens a block too
        ln = re.sub(r"^(\s*)with step\([^)]*\):\s+(?=\S)", r"\1", ln)
        if "#" in ln and not ln.lstrip().startswith("#") and _TEST_NOTE.search(ln.split("#", 1)[1]):
            ln = ln.split("#", 1)[0].rstrip()
        if ln.lstrip().startswith("#"):
            ln = _comment_fix(ln)
        m = re.match(r"^(\s*)with step\(.*\):\s*$", ln)
        if m:
            base = len(m.group(1))
            continue
        if base is not None:
            ind = len(ln) - len(ln.lstrip())
            if ln.strip() and ind <= base:
                base = None
            elif ln.strip():
                ln = ln[4:] if ln.startswith(" " * (base + 4)) else ln
        out.append(ln)
    src = "\n".join(out)
    src = _strip_rec(src)
    # an internal module imported under an alias: call the exported function instead
    for m in list(re.finditer(r"(?m)^[ \t]*from metafor import (\w+) as (\w+)[ \t]*\n", src)):
        if m.group(1) not in EXPORTS:
            src = src.replace(m.group(0), "")
            src = re.sub(r"(?<![\w.])" + re.escape(m.group(2)) + r"\.(\w+)\(", lambda k: (k.group(1) + "(") if k.group(1) in EXPORTS else k.group(0), src)
    # the bundled data sets are read with load_dataset() (load_metadat() reads a reader's own CSV export and needs a folder)
    src = re.sub(r"\b(?:data|load_metadat)\((\"dat\.[\w.]+\")\)", r"load_dataset(\1)", src)
    src = re.sub(r",\s*draw=False(?=\s*[,)])", "", src)
    src = re.sub(r"(?m)^(\s*)# port(?: bug)?:", r"\1# Python:", src)
    for gname, ents in DISPATCH.items():
        for _mt, _mod, fn, _w in ents:
            if fn not in EXPORTS and fn != gname:
                src = re.sub(r"(?<![\w.])(?:metafor\.)?(?:w\d_\w+\.)?" + fn + r"\(", gname + "(", src)
    def _imp(m):
        names = [x.strip().split(" as ")[0] for x in m.group(1).split("#")[0].split(",") if x.strip()]
        keep = [x for x in names if x in EXPORTS]
        gone = [x for x in names if x not in EXPORTS and not any(x == fn for ents in DISPATCH.values() for _a, _b, fn, _c in ents)]
        if gone:
            return m.group(0)
        return ("from metafor import " + ", ".join(keep)) if keep else ""
    src = re.sub(r"(?m)^from metafor\.\w+ import ([^\n]+)$", _imp, src)     # an internal module: import the exported names from metafor
    src = example_fixes.patch(t, src)                    # corrections so that the code runs as shown (docs-port/example_fixes.py)
    if READABLE_PRINTS:
        src = example_fixes.readable_prints(t, src)      # print(x) of an object that shows no values: shown through its accessor
    if not re.search(r"(?m)^from metafor import \*", src):
        have = set()
        for m in re.finditer(r"(?m)^from metafor import ([^\n#]+)", src):
            have |= {x.strip().split(" as ")[-1] for x in m.group(1).strip("() ").split(",") if x.strip()}
        defined = set(re.findall(r"(?m)^\s*(?:def\s+(\w+)|(\w+)\s*=)", src) and [a or b for a, b in re.findall(r"(?m)^\s*(?:def\s+(\w+)|(\w+)\s*=)", src)])
        code_only = "\n".join(ln.split("#", 1)[0] for ln in src.splitlines())
        need = [n for n in EXPORTS if n not in have and n not in defined
                and (re.search(r"(?<![\w.])" + re.escape(n) + r"\(", code_only)
                     # a transformation passed as a value (transf=transf_ilogit)
                     or (n.startswith("transf_") and re.search(r"(?<![\w.\"'])" + re.escape(n) + r"(?![\w(])", code_only)))]
        if need:
            m0 = re.search(r"(?m)^from metafor import ([^\n#()]+)$", src)
            if m0:
                src = src[:m0.end(1)] + ", " + ", ".join(need) + src[m0.end(1):]
            else:
                src = "from metafor import " + ", ".join(need) + "\n" + src
    if "np." in src and not re.search(r"(?m)^import numpy as np", src):
        src = "import numpy as np\n" + src
    src = re.sub(r"\n{3,}", "\n\n", src).strip("\n") + "\n"
    return src


_R_CALL = re.compile(r"(?<![\w.$])([A-Za-z][\w.]*)\s*\(")


def missing_calls(t: str, shown: str) -> list[str]:
    """R functions of the package that R's example calls but the shown Python code never calls (under any of its names)."""
    rc = r_example_code(t) or ""
    rc = "\n".join(re.sub(r"^##D ?", "", ln) for ln in rc.splitlines() if not ln.startswith("## "))
    rc = re.sub(r"(?m)#.*$", "", rc)
    miss = []
    for f in dict.fromkeys(_R_CALL.findall(rc)):
        if f in ("c", "list", "function", "library", "data.frame", "round", "print", "set.seed", "par", "legend", "abline", "text", "lines",
                 "points", "seq", "rep", "exp", "log", "sqrt", "factor", "cbind", "rbind", "matrix", "sapply", "lapply", "head", "tail",
                 "rownames", "colnames", "names", "subset", "with", "structure", "invisible", "options", "require", "paste", "paste0",
                 "is.element", "as.numeric", "as.data.frame", "nrow", "ncol", "length", "mean", "sum", "rev", "order", "sort", "unique",
                 "plot", "summary", "coef", "vcov", "predict", "confint", "anova", "fitted", "residuals", "weights", "logLik", "AIC", "BIC",
                 "deviance", "nobs", "update", "profile", "model.matrix", "formula", "qqnorm", "influence", "hatvalues", "cooks.distance",
                 "dfbetas", "rstandard", "rstudent", "ranef", "simulate", "dev.off", "png", "pdf", "layout", "title", "axis", "mtext", "box",
                 "polygon", "segments", "arrows", "rect", "image", "contour", "hist", "density", "pnorm", "qnorm", "dnorm", "pt", "qt",
                 "plogis", "qlogis", "pcauchy", "tanh", "atanh", "abs", "max", "min", "range", "diag", "solve", "t", "crossprod", "sqrt",
                 "is.na", "ifelse", "which", "match", "table", "split", "merge", "reshape", "aggregate", "do.call", "Reduce", "Map",
                 "sprintf", "format", "formatC", "cat", "message", "warning", "stop", "tryCatch", "try", "system.time", "Sys.time",
                 "replicate", "sample", "rnorm", "runif", "rbinom", "rpois", "rchisq", "cor", "var", "sd", "quantile", "median",
                 "outer", "apply", "tapply", "mapply", "vapply", "unlist", "setNames", "within", "transform", "droplevels", "relevel",
                 "levels", "nlevels", "as.factor", "as.character", "as.integer", "as.vector", "as.matrix", "array", "dim", "is.null",
                 "identical", "all.equal", "all", "any", "exists", "get", "assign", "eval", "parse", "quote", "bquote", "substitute",
                 "expression", "plotmath", "grep", "grepl", "sub", "gsub", "regmatches", "nchar", "substr", "strsplit", "toupper", "tolower",
                 "trimws", "Recall", "environment", "new.env", "local", "on.exit", "Sys.setenv", "file.path", "file.exists", "readRDS",
                 "saveRDS", "read.csv", "write.csv", "dput", "dget", "str", "class", "inherits", "methods", "getS3method", "lm", "glm",
                 "nls", "optim", "optimize", "uniroot", "integrate", "nlminb", "rgb", "col2rgb", "adjustcolor", "palette", "colors",
                 "rainbow", "heat.colors", "gray", "grey", "hcl", "dev.new", "Wald_test_cwb", "constrain_zero", "emmeans", "xtable",
                 "metafor.news", "seq_along", "seq_len", "numeric", "character", "logical", "integer", "vector", "mapply", "cumsum",
                 "prod", "choose", "factorial", "gamma", "beta", "lgamma", "lbeta", "trigamma", "digamma", "floor", "ceiling", "trunc",
                 "signif", "nlevels", "suppressWarnings", "suppressMessages", "rowSums", "colSums", "rowMeans", "colMeans", "sweep",
                 "scale", "na.omit", "complete.cases", "duplicated", "tabulate", "cut", "findInterval", "jitter", "pretty", "barplot",
                 "boxplot", "pairs", "matplot", "curve", "persp", "stripchart", "dotchart", "pie", "mosaicplot", "sunflowerplot",
                 "coplot", "interaction.plot", "plot.new", "plot.window", "locator", "identify", "grid", "legend", "emmprep"):
            if f not in ("plot", "summary", "coef", "vcov", "predict", "confint", "anova", "fitted", "residuals", "weights", "profile",
                         "influence", "hatvalues", "cooks.distance", "dfbetas", "rstandard", "rstudent", "ranef", "qqnorm", "update",
                         "model.matrix", "formula", "logLik", "AIC", "BIC", "deviance", "nobs", "emmprep"):
                continue
        base = f.replace(".", "_")
        cands = set(r_exports_for(f)) | {base} | {n for n in EXPORTS if f in r_names(n)} | {n for n in EXPORTS if n.startswith(base + "_")}
        cands = {c for c in cands if c in EXPORTS}
        if not cands:
            continue
        if not any(re.search(r"(?<![\w])" + re.escape(c) + r"(?!\w)", shown) for c in cands):
            if f in ("print",):
                continue
            miss.append(f)
    return miss


def own_example(name: str) -> str | None:
    """A short example that calls this function itself (docs-port/own_examples.py), for function pages whose help-page
    example never calls it, or whose help page has no example."""
    code = own_examples.OWN.get(name)
    return None if code is None else code.strip("\n") + "\n"


REF_OUT = HERE / "outputs" / "ref"


REF_CODES: dict[str, str] = {}     # hash -> example code shown on a reference page; main() writes them to _build/ref-example-codes.json for tools/run_ref_outputs.py
REF_OUT_STATS = {"labelled": 0, "plain": 0, "folded": 0}
REF_FOLD_AT = 60                   # an output of more lines than this is shown folded (it was cut at 60 lines before)


def _ref_segments(key: str, txt: str):
    """The stored output split by the statement that printed it (outputs/ref/<hash>.json, written by tools/run_ref_outputs.py from
    a real run, statement by statement).  Used only when the pieces put together are exactly the stored output; otherwise None."""
    f = REF_OUT / (key + ".json")
    if not f.exists():
        return None
    segs = [(g["src"], g["out"]) for g in json.loads(f.read_text(encoding="utf-8"))["segments"] if g["out"]]
    if "".join(o for _s, o in segs).rstrip() != txt:
        return None
    return segs


def _call_label(src: str) -> str:
    lines = src.strip("\n").splitlines()
    return "\n".join(lines) if len(lines) <= 4 else "\n".join(lines[:3] + ["..."])


def ref_output(code: str) -> list[str]:
    """What the example prints in this port (outputs/ref/<hash>.txt, written by running the code on the bundled data): all of it,
    each printed result under the call that printed it, folded when it is long."""
    key = hashlib.md5(code.rstrip("\n").encode()).hexdigest()[:12]
    REF_CODES[key] = code.rstrip("\n")
    f = REF_OUT / (key + ".txt")
    if not f.exists():
        return []
    txt = f.read_text().rstrip()
    if not txt:
        return []
    n = len(txt.splitlines())
    segs = _ref_segments(key, txt)
    if "```" in txt or (segs and any("```" in s_ for s_, _o in segs)):
        segs = None
        body = None
    elif segs:
        body = "".join(f'<p class="small ex-call">Printed by <code class="ex-call-src">{verb(esc(_call_label(s_)))}</code></p><pre class="out">{verb(esc(o.strip(chr(10))))}</pre>'
                       for s_, o in segs)
    else:
        body = f'<pre class="out">{verb(esc(txt))}</pre>'
    REF_OUT_STATS["labelled" if segs else "plain"] += 1
    if body is None:
        return [raw('<p class="small ex-out">What this prints with metafor for Python:</p>'), code_block(txt, "text")]
    fold = n > REF_FOLD_AT
    REF_OUT_STATS["folded"] += fold
    how = ", each result under the call that printed it" if segs else ""
    return [raw(f'<details class="ex-output"{"" if fold else " open"}><summary class="ex-out">What this prints with metafor for Python{how} '
                f'({n} line{"" if n == 1 else "s"}{", click to show" if fold else ""})</summary>{body}</details>')]


def own_example_html(name: str, t: str, shared: bool) -> list[str]:
    """The function's own example, shown first; `shared` says whether the help page's example follows it."""
    out = [raw(f'<p class="small own-example">A short example that calls <code>{esc(name)}</code>, written for this site '
               "(it is not part of R's help page).</p>"), code_block(own_example(name), "python")]
    out += ref_output(own_example(name))
    if shared:
        out.append(raw(f'<p class="small">The example of the help page <code>{esc(t)}</code>, which this function shares with other functions:</p>'))
    return out


def examples_html(t: str, name: str | None = None) -> list[str]:
    d = RD[t]
    out = ["## Examples\n"]
    folded = name is not None and name in own_examples.OWN_ONLY and bool(own_example(name))
    if name is not None and own_example(name):
        out += own_example_html(name, t, not folded)
    if folded:                         # many functions on one help page (transf): the shared example is kept, folded away
        out.append(raw(f'<details class="rd-shared"><summary>Example of the help page <code>{esc(t)}</code>, which all functions '
                       "documented on it share</summary>"))
        out += _shared_example_html(t)
        out.append(raw("</details>"))
        return out
    return out + _shared_example_html(t)


def _shared_example_html(t: str) -> list[str]:
    d = RD[t]
    out = []
    py, rc = reader_example(t), r_example_code(t)
    nrun = len(d["examples"].get("dontrun") or [])
    if py:
        out.append(raw(f'<p class="small">R\'s examples translated to Python (from <code>examples/rd/{esc(t)}.py</code> in the repository, shown without '
                       "the lines that record results for the test run). The comments come from R's help page, with R code in them written as Python."
                       + (f" {nrun} part{'s' if nrun > 1 else ''} that R wraps in <code>\\dontrun{{}}</code> {'are' if nrun > 1 else 'is'} marked "
                          "<em>not run by default (as in R)</em>." if nrun else "") + "</p>"))
        miss = missing_calls(t, py)
        if miss:
            out.append(raw('<p class="note examples-missing"><strong>Not translated.</strong> The Python version does not include these calls of R\'s example: '
                           + ", ".join(f"<code>{esc(f)}()</code>" for f in miss) + ".</p>"))
        out.append(code_block(py, "python"))
        out += ref_output(py)
        if rc:
            out.append(raw(f'<p class="small rd-r-link">The same example in R: <a href="{esc(R_REF_PAGE.format(rd=t))}#examples">the examples of the R help page <code>{esc(t)}</code></a>.</p>'))
    elif rc:
        out.append(raw('<p class="note examples-missing"><strong>Not translated.</strong> The Python version of this example is coming. The example from R\'s help page:</p>'))
        out.append(code_block(rc, "r"))
    else:
        raise SystemExit(f"topic {t}: R's help page has examples, but there is neither a translation nor R's example code")
    return out


def py_notes(t: str, name: str | None, status: str = "") -> str:
    """The one box with everything this site adds for Python readers (it is not part of R's help page): the Python function,
    the translation's notes, what it says about the Python version (taken out of R's sections), the Python result, the
    methods' arguments, who made the Python version, and (function pages) the status against R and Julia."""
    d = RD[t]
    h = []
    if name is not None and name in FN_INTRO:
        h.append(FN_INTRO[name])
    if name is not None:
        obj = getattr(mp, name)
        doc, has_doc = own_doc(obj)
        if has_doc:
            h.append('<details class="pydoc"><summary>Python docstring</summary>' + doc_html(doc) + "</details>")
    for x in d.get("python_notes") or []:
        h.append(f'<h4 class="py-notes-h">{esc(x.get("heading") or "")}</h4>')
        if "value" in x:
            h.append(verb(_value_html(x["value"])))
        elif "see_also" in x:
            h.append(see_also_html(t, "ref" if name is not None else "topic", x["see_also"]))
        elif "code" in x:
            h.append(f'<pre class="py-sig">{esc(chr(10).join(x["code"]))}</pre>')
        else:
            h.append(verb(_items_html(x.get("paragraphs") or [])))
    for sec, sents in py_moved(t):
        h.append(f'<h4 class="py-notes-h">{esc(sec)}: the Python version</h4><ul>' + "".join(f"<li>{verb(rd_inline(x))}</li>" for x in sents) + "</ul>")
    if "value" in d["rd_sections"]:
        v = d.get("value") or {}
        extra = value_rows(t)[1]
        if (v.get("summary") or "").strip() or extra:
            h.append('<h4 class="py-notes-h">Value: the Python result</h4>' + verb(_value_html({"summary": v.get("summary") or "", "fields": extra})))
    if (d.get("examples") or {}).get("note"):
        h.append('<h4 class="py-notes-h">Examples</h4>' + verb(rd_par(d["examples"]["note"])))
    if name is not None and "arguments" not in d["rd_sections"] and callable(getattr(mp, name)):
        h.append('<h4 class="py-notes-h">Arguments</h4><p class="small">R\'s help page has no Arguments section; these are the arguments of the Python function.</p>'
                 + args_table(t, name))
    if name is not None and callable(getattr(mp, name)) and not inspect.isclass(getattr(mp, name)):
        h.append(method_tables(t, name))
    if "author" not in d["rd_sections"]:                 # otherwise the credit follows R's Author text
        h.append(f'<p class="small py-credit">{esc(PY_CREDIT)}</p>')
    h.append(status)
    return ('<div class="py-notes"><p class="py-notes-title"><strong>Notes for Python users</strong> '
            '<span class="small">(added by this site; not part of R\'s help page)</span></p>' + "".join(x for x in h if x) + "</div>")


def live_call(fn: str, obj=None) -> str:
    """fn(a, b=None, method="REML", **ddd) from the live signature (of obj, by default the export fn)."""
    ps = _sig_params(getattr(mp, fn) if obj is None else obj) or []
    return fn + "(" + ", ".join(_param_native(p) if p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD) or _param_default(p) in ("required", "unset")
                                else f"{p.name}={_param_default(p)}" for p in ps) + ")"


USAGE_NA = "# not available in Python: "


def method_sig(klass, meth: str) -> str:
    """(a, b=None, ...) of a method of a result class, without self."""
    ps = [p for p in (_sig_params(getattr(klass, meth)) or []) if p.name != "self"]
    return "(" + ", ".join(_param_native(p) if p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD) or _param_default(p) in ("required", "unset")
                           else f"{p.name}={_param_default(p)}" for p in ps) + ")"


def method_call(var: str, klass, meth: str) -> str:
    return f"{var}.{meth}{method_sig(klass, meth)}"


def _usage_natives(t: str) -> dict:
    """R name -> native name, as the topic's translation pairs them ('leave1out.rma.uni / .rma.mh' gives both)."""
    out = {}
    for fn in RD[t]["native"]["functions"]:
        last = None
        for r in re.split(r"\s*(?:/|,)\s*", fn.get("r_name") or ""):
            r = r.split(" (")[0].strip()
            if r.startswith(".") and last:
                r = last.split(".")[0] + r
            if r:
                out.setdefault(r, (fn.get("native_name") or "").strip())
                last = r
    return out


def usage_call(t: str, rname: str, generic: str, cls) -> str:
    """The Python call for one entry of R's \\usage: the live signature of the function that does it."""
    for g, ents in DISPATCH.items():
        for _mt, mod, fn, _w in ents:
            if R_METHOD.get(fn) == rname:
                return live_call(g, _impl(mod, fn))
    n0 = _usage_natives(t).get(rname, "")
    if n0 in EXPORTS and callable(getattr(mp, n0)) and not inspect.isclass(getattr(mp, n0)):
        return live_call(n0)
    mm = re.findall(r"(?<![\w.])([A-Za-z_]\w*)\.([A-Za-z_]\w*)\b", n0)
    if mm:                                                   # a method of the result object: res.print, Matreg.coef
        var, meth = mm[-1]
        klass = getattr(mp, var) if var in EXPORTS and inspect.isclass(getattr(mp, var)) else None
        if klass is None and cls:
            klass = next((getattr(mp, x) for x in EXPORTS if inspect.isclass(getattr(mp, x)) and NAMEMAP.get(x, {}).get("r_class") == cls), None)
        if klass is not None and callable(getattr(klass, meth, None)):
            return method_call("x" if var[:1].isupper() else var, klass, meth)
    m0 = re.match(r"[A-Za-z_]\w*", n0)
    cands = ([m0.group(0)] if m0 else []) + [x for x in EXPORTS if rname in _RNAME_OF.get(x, [])] \
        + [x for x in EXPORTS if rname in NAMEMAP.get(x, {}).get("r_names", [])] + [rname.replace(".", "_")] + ([generic.replace(".", "_")] if cls else [])
    for c in cands:
        o = getattr(mp, c, None) if c in EXPORTS else None
        if o is not None and callable(o) and not inspect.isclass(o):
            return live_call(c)
    return USAGE_NA + rname + "()"


def s3_label(cls: str) -> str:
    """The comment that introduces an S3 method in Usage, as R's help pages (pkgdown) show it."""
    return "# Default S3 method" if cls == "default" else f"# S3 method for class '{cls}'"


def usage_text(t: str) -> str:
    """The Usage section: one entry per entry of R's \\usage (in its order), each the live Python signature; an S3 method is
    introduced the way R's help pages show it ("# S3 method for class 'rma.uni'", "# Default S3 method")."""
    out = []
    for rname, g, cls, _args in rdsrc.usage_entries(t):
        if cls:
            out.append(s3_label(cls))
        out.append(usage_call(t, rname, g, cls))
    return "\n".join(wrap_sig(x) for x in out) if out else "# (no usage given)"


_USAGE_SIG = re.compile(r"^\s*([A-Za-z_]\w*)\((.*)\)\s*(#.*)?$")


def live_usage(u: str) -> str:
    """A usage line that spells out a function's signature (it has name=default parts) is taken from the live signature,
    so the page never shows defaults the package no longer has; example calls such as forest(res) are kept."""
    m = _USAGE_SIG.match(u)
    if not m or m.group(1) not in EXPORTS or "=" not in m.group(2) or not callable(getattr(mp, m.group(1))) or inspect.isclass(getattr(mp, m.group(1))):
        return u
    args = [a.strip().split("=")[0].lstrip("*") for a in re.split(r",(?![^()\[\]{}]*[)\]}])", m.group(2)) if a.strip()]
    live = {p.name for p in (_sig_params(getattr(mp, m.group(1))) or [])}
    if not args or sum(a in live for a in args) < max(1, len(args) // 2):
        return u                                   # an example call, not the signature
    return live_call(m.group(1)) + (("  " + m.group(3)) if m.group(3) else "")


def _or_r_text(h: str, t: str, key: str) -> str:
    """A section whose translated text said only things about the Python version shows R's own text (those sentences are in the box)."""
    if re.sub(r"<[^>]+>|\s", "", h):
        return h
    return rd_par(re.sub(r"\s+", " ", rdsrc.rd_text(rdsrc.section_body(t, key) or "")).strip())


def rd_body(t: str, name: str | None, where: str = "ref", status: str = "") -> list[str]:
    """The help topic with R's own sections, in the order of R's Rd file; nothing is added between them (what this site adds,
    including the status against R and Julia, is in the one box before them)."""
    d = RD[t]
    out = [raw(py_notes(t, name, status))]
    for k in d["rd_sections"]:
        if k == "description":
            out += ["## Description\n", raw(verb(_or_r_text(rd_par(split_py(d["description"])[0]), t, k)))]
        elif k == "usage":
            out += ["## Usage\n", code_block(usage_text(t), "python")]
        elif k == "arguments":
            out += ["## Arguments\n", raw(args_table(t, name))]
        elif k == "details":
            out += ["## Details\n", raw(verb(_or_r_text(_items_html(_items_split(d["details"])[0]), t, k)))]
        elif k == "value":
            out += ["## Value\n", raw(verb(rd_value_html(t)))]
        elif k == "note":
            out += ["## Note\n", raw(verb(_or_r_text(_items_html(_items_split(d["note"])[0]), t, k)))]
        elif k.startswith("section:"):
            title = k.split(":", 1)[1]
            out += [f"## {title}\n", raw(verb(_or_r_text(_items_html(_items_split(d["sections"][title])[0]), t, k)))]
        elif k == "author":
            out += ["## Author\n", raw(verb("".join(f"<p>{rd_inline(p)}</p>" for p in rdsrc.author_text(t))
                                                  + f'<p class="small py-credit">{esc(PY_CREDIT)}</p>'))]
        elif k == "references":
            out += ["## References\n", raw(verb('<ul class="refs">' + "".join(f"<li>{rd_inline(r)}</li>" for r in d["references"]) + "</ul>"))]
        elif k == "seealso":
            out += ["## See Also\n", raw(see_also_html(t, where))]
        elif k == "examples":
            out += examples_html(t, name)
        else:
            raise SystemExit(f"topic {t}: Rd section {k!r} has no renderer")
    if name is not None and "examples" not in d["rd_sections"] and own_example(name):
        out += ["## Examples\n"] + own_example_html(name, t, False)      # R's help page has no example (forest, addpoly)
    return out


def rd_head(t: str, where: str = "ref") -> str:
    """Title line under the page heading: the help page's title and a link to the help topic."""
    d = RD[t]
    return (f'<p class="rd-title">{verb(rd_inline(d["title"]))}</p>'
            f'<p class="small">R help page <a href="{topic_href(t, where)}"><code>{esc(t)}</code></a> of R metafor 5.3-4, '
            f'translated for Python (R docs, external, not link-checked: <a href="{esc(R_REF_PAGE.format(rd=t))}">wviechtb.github.io/metafor</a>).</p>')


def topic_page(t: str) -> str:
    d = RD[t]
    names = TOPIC_NAMES[t]
    also = sorted({n for n, ts in _NATIVE_OF.items() if t in ts and TOPIC[n] != t})
    fl = []
    for n in names + also:
        fl.append(f'<li><a href="{fn_href(n, "topic")}"><code>{esc(n)}</code></a> {tier_badge(n)}'
                  + (f' <span class="small">(its main page is the help page <a href="{TOPIC[n]}.html"><code>{esc(TOPIC[n])}</code></a>)</span>' if n in also else "") + "</li>")
    rf = ", ".join(f"<code>{esc(x)}</code>" for x in d["r_functions"] if x) or "none"
    if t == "transf":                  # one entry per function, each with its own anchor; the function pages themselves are short
        def _stub(n):
            ob = getattr(mp, n)
            doc, has = own_doc(ob)
            first = public_text(doc).strip().split("\n\n")[0].replace("\n", " ") if has else ""
            first = first.split(". ")[0].rstrip(".") + "." if first else ""
            rn = ", ".join(r_names(n)[:2])
            return (f'<tr id="{n}"><td><a href="{fn_href(n, "topic")}"><code>{esc(n)}</code></a></td><td><code>{esc(rn)}</code></td>'
                    f'<td>{esc(first)}</td><td>{tier_badge(n)}</td></tr>')
        fl = ['<table class="ref transf-stubs"><thead><tr><th>Python</th><th>R</th><th>What it does</th><th>Status</th></tr></thead><tbody>'
              + "".join(_stub(n) for n in names) + "</tbody></table>"]
    head = (f'<p class="crumb"><a href="../index.html">Reference</a> / <a href="../index.html#r-help-topics">R help topics</a></p>')
    intro = (rd_head(t, "topic") + f"<p>R functions on this help page: {rf}.</p>"
             + (("<p>Python functions documented here, one entry each (each also has a short reference page with its arguments, example and status against R):</p>" + fl[0])
                if (fl and t == "transf") else
                "<p>Python functions documented here (each has its own reference page with its status against R):</p><ul>" + "".join(fl) + "</ul>"
                if fl else '<p class="note">No exported Python function is documented on this help page.</p>'))
    lines = ["---\norphan: true\n---\n", raw(head), f"# `{t}`\n", raw(intro)]
    lines += rd_body(t, None, "topic")
    return "\n".join(lines)


def r_side_html(name: str, obj, section: str) -> str:
    """Where this name sits in R metafor (R names, help topic, pkgdown section)."""
    nm = NAMEMAP[name]
    rn = r_names(name)
    t = TOPIC[name]
    h = []
    if rn:
        shown = ", ".join(f"<code>{esc(x)}</code>" for x in rn[:12]) + (f" and {len(rn) - 12} more" if len(rn) > 12 else "")
        h.append(f"<p>R name(s): {shown}.</p>")
    if t:
        others = [x for x in _NATIVE_OF.get(name, []) if x != t]
        others += [x for x in RD if x != t and x not in others and any(r in RD[x]["r_functions"] for r in rn)]
        others += [mt for mt, *_r in DISPATCH.get(name, []) if mt != t and mt not in others]
        h.append(f'<p>R help page: <a href="{topic_href(t)}"><code>{esc(t)}</code></a> (translated for Python on this page).'
                 + (" Also documented on: " + ", ".join(f'<a href="{topic_href(x)}"><code>{esc(x)}</code></a>' for x in sorted(others)) + "." if others else "") + "</p>")
    if rn or t:
        if section in SECTIONS:
            h.append(f'<p>pkgdown section: <a href="index.html#{slug(section)}">{esc(section)}</a> (R metafor <code>_pkgdown.yml</code>, '
                     "pinned commit 0031b3e).</p>")
        else:
            rsec = PKG.get("rd_first_section", {}).get(t) if t else None
            h.append(f'<p>Reference index group: <a href="index.html#{slug(section)}">{esc(section)}</a> (a group of this site, not a section of R metafor\'s '
                     "<code>_pkgdown.yml</code>"
                     + (f'; R lists its help page <code>{esc(t)}</code> under {esc(rsec)}' if rsec else "") + ").</p>")
        h.append("<p>R metafor is by Wolfgang Viechtbauer, GPL (>= 2). metafor for Python is translated from it and may differ in defaults and "
                 "options; see Limitations.</p>")
    elif nm["r_class"]:
        h.append(f'<p>Python type for the R class <code>{esc(nm["r_class"])}</code>. There is no R function of this name. It is a data container (a table, vector or fitted-model result) that functions take or return; the full list is under <a href="index.html#data-types">Data types</a>.</p>')
    else:
        h.append("<p>No R metafor function of this name. This is a Python-side name (container type, constant or helper).</p>")
    return "\n".join(h)


NO_RD_FN = "No R help page: this is a Python-only helper"
NO_RD_TYPE = "No R help page: this is a Python-only type"


NOISE_NOTES = json.loads((HERE / "noise_notes.json").read_text(encoding="utf-8"))   # written reasons (R's own noise) shown on the page of a Partly name; no effect on any label or count
# noise_notes.json is not edited.  Its se_default text says "This name has no case of its own", which is false (se_default has 16 cases of its own: 4 in wp5_se_default and 12 in
# asdfse_se_default, all matched), and se_default reads Measured by the per-name rule (OWN_GROUP_NAMES), so the note is never shown for it; it is dropped here so that it cannot reappear.
NOISE_NOTES.pop("se_default", None)


# 15 December 2026 (docs-wire-py-15dec-c): the names whose label changed with the records of the post-fix rerun at commit d85341f4.  Those records were run on macOS arm64, where rma_mv and
# rma_glmm use R's arithmetic by default; the notice says so on the page of each (the build stops if a listed name is not Measured).
MAC_ONLY_NAMES = ("AIC", "RmaMv", "coef", "dfbetas_mv", "fitstats", "funnel", "logLik", "radial", "vif", "RmaGlmm", "cooks_distance", "cooks_distance_mv", "influence", "dfbetas", "rstandard", "rstudent", "trimfill", "render_fsn", "render_regtest", "hettest", "render_hettest", "labbe", "confint_selmodel", "ranef_mv", "forest")     # merge d (17 December 2026): ranef_mv and forest added: ranef_mv: its four covering groups are rma_mv cases measured on the R-order rma_mv path of macOS arm64; forest: plotdat_forest holds rma_glmm cases measured on the lme4-exact path (seven of them set aside as R4)   # RmaMv added 16 December 2026: on the earlier rma_mv path one of its 383 cases (a/m_nest/el/opt.res) and 5 cases of a/g_0 differ from R (planning/w5/py-mvopt-16dec); RmaGlmm added 16 December 2026: its CM.EL set-asides (planning/w5/py-cmel-16dec) rest on the lme4-exact path of macOS arm64   # 16 December 2026 (py-l1-16dec): dfbetas, trimfill, render_fsn, render_regtest, hettest, render_hettest, labbe and confint_selmodel added: their covering groups hold rma_mv and rma_glmm cases measured on the Mac paths.   # merge c (16 December 2026): influence, dfbetas, rstandard and rstudent are added (second round of merge c): their labels rest on the influence comparison (record-r7c-infl) or the resid-influence comparison (record-r7c-ri) with the scoped R-order arithmetic on macOS arm64 (MAC_ONLY_R21_NOTE); the L1 entries of dfbetas stay withdrawn
MAC_ONLY_R21_NAMES = ("cooks_distance", "cooks_distance_mv", "influence", "dfbetas", "rstandard", "rstudent")     # 16 December 2026 (py-r21-16dec): the label rests on the influence comparison rerun at the commit with the scoped R-order arithmetic, on macOS arm64
MAC_ONLY_R21_NOTE = ("Measured on macOS arm64 only. The comparison of 16 December 2026 behind this label was run on macOS arm64, where NumPy and SciPy use Apple's Accelerate for BLAS. "
                     "For a plain rma.uni fit, rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) compute in the call order of R's LINPACK QR and BLAS (a scoped path of the package, on by default on every system). "
                     "The model with the uncentred moderator year (REML_mods) has a badly conditioned X'WX, so its match to R at relative 1e-10 depends on the last bits of the BLAS; it was measured with Accelerate only, "
                     "with the R model inputs read at full precision (17 digits) by a new copy of the influence runner (user ruling of 16 December 2026). On another BLAS (for example OpenBLAS on Linux) this comparison was not run.")
MAC_ONLY_NOTE = ("Measured on macOS arm64 only. The comparisons of 15 and 16 December 2026 behind this label were run on macOS arm64, where rma_mv and rma_glmm use R's arithmetic by default: "
                 "rma_mv computes in the call order of R's LAPACK and BLAS (its fits, and the methods that refit them, run about 4 to 6 times slower), and rma_glmm uses lme4's own arithmetic. "
                 "On other systems the earlier path is used, and the comparisons with R behind this label were not run there. "
                 "METAFOR_MV_RLINALG=1 or METAFOR_GLMM_EXACT=1 in the environment opts in on other systems (for rma_mv this gives R's call order through SciPy's BLAS, not R's exact bits); "
                 "=0 opts out on macOS arm64.")


# 17 December 2026 (E2; user rulings of 17 December 2026, all yes): the R-order defaults of rma_uni (every fit, rma.ls included) and of the least-squares step of glm.fit are Mac-only defaults, as those of rma_mv and
# rma_glmm are.  e2_maconly_17dec.json lists the names whose label rests on a comparison that passes only with them (name -> paths and groups, derived from the same lane runs with every Mac default switched off: evidence
# TSV records/setaside-evidence-17dec/maconly/optout-flips.tsv); check.py pins both, recomputes that the file and the TSV agree, and checks every page.
E2_MAC_FILE = HERE / "e2_maconly_17dec.json"
E2_MAC: dict = {}
E2_MAC_BAD = ""
if E2_MAC_FILE.exists():
    try:
        _e2m = json.loads(E2_MAC_FILE.read_text(encoding="utf-8"))
        if not (isinstance(_e2m, dict) and isinstance(_e2m.get("names"), dict) and all(isinstance(_v, dict) and set(_v) == {"paths", "groups"} for _v in _e2m["names"].values())
                and all(_n in ASSIGN for _n in _e2m["names"])):
            raise ValueError("expected {'names': {exported name: {'paths': [...], 'groups': [...]}}}")
        E2_MAC = _e2m["names"]
    except (OSError, ValueError) as _ex:
        E2_MAC_BAD = f"{type(_ex).__name__}: {_ex}"
# 19 December 2026 (E2b): the names that become Measured in E2b and whose label rests on a Mac default (profile, plot_profile), from the same opt-out rerun: e2b_maconly_19dec.json, evidence table
# records/setaside-evidence-19dec/maconly/optout-flips-e2b.tsv (rows of the same two dumps as the E2 table).  e2_maconly_17dec.json stays unedited; check_e2b.py pins both new files and recomputes the list.
E2B_MAC_FILE = HERE / "e2b_maconly_19dec.json"
E2B_MAC: dict = {}
E2B_MAC_BAD = ""
if E2B_MAC_FILE.exists():
    try:
        _e2bm = json.loads(E2B_MAC_FILE.read_text(encoding="utf-8"))
        if not (isinstance(_e2bm, dict) and isinstance(_e2bm.get("names"), dict) and all(isinstance(_v, dict) and set(_v) == {"paths", "groups"} for _v in _e2bm["names"].values())
                and all(_n in ASSIGN and _n not in E2_MAC for _n in _e2bm["names"])):
            raise ValueError("expected {'names': {exported name not in e2_maconly_17dec.json: {'paths': [...], 'groups': [...]}}}")
        E2B_MAC = _e2bm["names"]
    except (OSError, ValueError) as _ex:
        E2B_MAC_BAD = f"{type(_ex).__name__}: {_ex}"
MAC_E2_ALL = {**E2_MAC, **E2B_MAC}
E2B_NOTES_FILE = HERE / "e2b_notes_19dec.json"
E2B_NOTES: dict = {}
E2B_NOTES_BAD = ""
if E2B_NOTES_FILE.exists():
    try:
        _e2bn = json.loads(E2B_NOTES_FILE.read_text(encoding="utf-8"))
        if not (isinstance(_e2bn, dict) and isinstance(_e2bn.get("notes"), dict) and all(_n in ASSIGN and isinstance(_v, str) for _n, _v in _e2bn["notes"].items())):
            raise ValueError("expected {'notes': {exported name: text}}")
        E2B_NOTES = _e2bn["notes"]
    except (OSError, ValueError) as _ex:
        E2B_NOTES_BAD = f"{type(_ex).__name__}: {_ex}"
# the limits of the opt-out rerun (E2b: stated on the site): the groups read from older records that were not run with the Mac defaults off, and the names behind them
NO_OPTOUT_FILE = HERE / "records" / "setaside-evidence-17dec" / "maconly" / "no-optout-coverage.json"
try:
    _nop = json.loads(NO_OPTOUT_FILE.read_text(encoding="utf-8"))
    NO_OPTOUT = (len(_nop["groups_without_optout_run"]), len(_nop["names_with_such_a_group"]), all(_x in _nop["names_with_such_a_group"] for _x in ("emmprep", "reporter")))
except (OSError, ValueError, KeyError, TypeError):
    NO_OPTOUT = None
OPTOUT_TOGETHER = ("the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that one rerun (17 December 2026), "
                   "so it does not show which of the switches a given case depends on")


def optout_limits_text() -> str:
    """The limits of the opt-out rerun, as stated on the Verification page (counts read from no-optout-coverage.json)."""
    if NO_OPTOUT is None:
        return ""
    return (f"Limits of the opt-out rerun behind these notices: {OPTOUT_TOGETHER}; and it covered only the 15 comparisons that were rerun on 17 December 2026. "
            f"{NO_OPTOUT[0]} groups come from older records that were not run with the Mac defaults switched off; {NO_OPTOUT[1]} exported names have at least one such group"
            + (" (emmprep and reporter among them)" if NO_OPTOUT[2] else "") + ". A name whose only dependence on a Mac default sits in such a group carries no notice, "
            "so the absence of a notice on a page does not show that its label holds on another system.")


_MAC_OLD = MAC_ONLY_NAMES
MAC_ONLY_NAMES = MAC_ONLY_NAMES + tuple(n for n in MAC_E2_ALL if n not in MAC_ONLY_NAMES)
# 20 December 2026 (py-merge-p100-20dec): the names that become Measured in this merge and whose label rests on a Mac default, from an opt-out rerun of 20 December 2026 (the comparisons behind these names run
# again with METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 set together): p100_maconly_20dec.json, evidence table records/setaside-evidence-p100/maconly/optout-flips-p100.tsv.
# Earlier Mac-only files stay unedited; check_p100.py pins the new file and recomputes the list from the table.  p100_notes_20dec.json: one note per name whose label changes in this merge for a reason
# the group lines alone do not give (printed as "Note of 20 December 2026").
P100_MAC_FILE = HERE / "p100_maconly_20dec.json"
P100_MAC: dict = {}
P100_MAC_BAD = ""
if P100_MAC_FILE.exists():
    try:
        _p1m = json.loads(P100_MAC_FILE.read_text(encoding="utf-8"))
        if not (isinstance(_p1m, dict) and set(_p1m) <= {"names", "_about"} and isinstance(_p1m.get("names"), dict) and all(isinstance(_v, dict) and set(_v) == {"paths", "groups"} for _v in _p1m["names"].values())
                and all(_n in ASSIGN and _n not in MAC_ONLY_NAMES for _n in _p1m["names"])):
            raise ValueError("expected {'names': {exported name without an earlier Mac-only notice: {'paths': [...], 'groups': [...]}}}")
        P100_MAC = _p1m["names"]
    except (OSError, ValueError) as _ex:
        P100_MAC_BAD = f"{type(_ex).__name__}: {_ex}"
MAC_ONLY_NAMES = MAC_ONLY_NAMES + tuple(n for n in P100_MAC if n not in MAC_ONLY_NAMES)
P100_NOTES_FILE = HERE / "p100_notes_20dec.json"
P100_NOTES: dict = {}
P100_NOTES_BAD = ""
if P100_NOTES_FILE.exists():
    try:
        _p1n = json.loads(P100_NOTES_FILE.read_text(encoding="utf-8"))
        if not (isinstance(_p1n, dict) and isinstance(_p1n.get("notes"), dict) and all(_n in ASSIGN and isinstance(_v, str) and _v.strip() for _n, _v in _p1n["notes"].items())):
            raise ValueError("expected {'notes': {exported name: text}}")
        P100_NOTES = _p1n["notes"]
    except (OSError, ValueError) as _ex:
        P100_NOTES_BAD = f"{type(_ex).__name__}: {_ex}"
OPTOUT_TOGETHER_P100 = ("the three switches METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 were set together in that rerun (20 December 2026, the comparisons behind the names that became "
                        "Measured that day), so it does not show which of the switches a given case depends on; rows taken from a separate harness copy (the clubSandwich, vi0, gosh cluster, profile cl, predict vcov and "
                        "rma_mv dfoptim optimiser rows) were not run with the defaults off and are left out of it")


def mac_only_e2_text(name: str) -> str:
    """The body (after the headline) of the Mac-only notice for a name of e2_maconly_17dec.json: the paths its label rests on and how to opt out; for a name that already had a notice the earlier text stays and this is added."""
    ps = [p for p in ("rma_uni", "rma_mv", "rma_glmm", "glm") if p in MAC_E2_ALL[name]["paths"]]
    opts = sorted({_E2_OPT[p] for p in ps})
    return (f"The comparisons behind this label ({', '.join(MAC_E2_ALL[name]['groups'])}) were run on macOS arm64, where " + "; ".join(_E2_PATH_TEXT[p] for p in ps) + ". "
            "With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; " + OPTOUT_TOGETHER + ". "
            "On other systems the earlier path is used, and the comparisons with R behind this label were not run there; " + ", ".join(opts) + " in the environment opts out on macOS arm64, "
            "and =1 opts in elsewhere (the same call order through SciPy's BLAS, not R's bits).")


_E2_PATH_TEXT = {
    "rma_uni": ("rma_uni computes every fit (the heterogeneity estimators, moderators and rma.ls) and the methods that refit one (selmodel, profile, confint, influence, leave1out, permutest, vif, update) in the call order of R's "
                "LINPACK and BLAS (the default on this platform since 17 December 2026; a fit runs about 2 to 5 times slower)"),
    "glm": ("the least-squares step of glm.fit() for the identity and log links, which rma_glmm uses, computes in the BLAS call order of R itself (the default on this platform since 17 December 2026)"),
    "rma_mv": "rma_mv computes in the call order of R's LAPACK and BLAS (its fits, and the methods that refit them, run about 4 to 6 times slower)",
    "rma_glmm": "rma_glmm uses lme4's own arithmetic"}
_E2_OPT = {"rma_uni": "METAFOR_MV_RLINALG=0", "glm": "METAFOR_GLM_VECLIB=0", "rma_mv": "METAFOR_MV_RLINALG=0", "rma_glmm": "METAFOR_GLMM_EXACT=0"}


_P100_PATH_TEXT = {**_E2_PATH_TEXT,
                   "nlm_ls": "a location-scale model fitted with optimizer = \"nlm\" runs the translation of R's nlm inside the R-order arithmetic of rma_uni (the default on this platform since 19 December 2026)",
                   "uobyqa_ls": ("a location-scale model fitted with optimizer = \"uobyqa\" runs a translation of minqa's UOBYQA (minqa 1.2.8) inside the R-order arithmetic of rma_uni "
                                 "(the default on this platform since 20 December 2026; with the opt-out the earlier BFGS and Newton stand-in runs, with a warning)")}
_P100_OPT = {**_E2_OPT, "nlm_ls": "METAFOR_MV_RLINALG=0", "uobyqa_ls": "METAFOR_MV_RLINALG=0"}


def mac_only_p100_text(name: str) -> str:
    """The body (after the headline) of the Mac-only notice for a name of p100_maconly_20dec.json."""
    v = P100_MAC[name]
    ps = [p for p in ("rma_uni", "rma_mv", "rma_glmm", "glm", "nlm_ls", "uobyqa_ls") if p in v["paths"]]
    opts = sorted({_P100_OPT[p] for p in ps})
    gs, add = list(v["groups"]), ""
    if name == "profile" and _PP2_OPT:      # py-p100-profile2-20dec: the opt-out rows of the profile2 record (records/setaside-evidence-pp2/optout-flips-pp2.tsv)
        gs += [g for g, _, _, f in _PP2_OPT if f > 0 and g not in gs]
        add = (f" In the profile2 comparison of 20 December 2026, {sum(r[2] for r in _PP2_OPT)} of its {sum(r[1] for r in _PP2_OPT)} cases match R with the Mac defaults switched off "
               f"(all {sum(r[1] for r in _PP2_OPT)} with them on); the cases that then fail are rma_mv fits.")
    return (f"The comparisons behind this label ({', '.join(gs)}) were run on macOS arm64, where " + "; ".join(_P100_PATH_TEXT[p] for p in ps) + ". "
            "With the Mac defaults switched off the same comparisons were run again and at least one case of these groups no longer matches R; " + OPTOUT_TOGETHER_P100 + ". "
            "On other systems the earlier path is used, and the comparisons with R behind this label were not run there; " + ", ".join(opts) + " in the environment opts out on macOS arm64, "
            "and =1 opts in elsewhere (the same call order through SciPy's BLAS, not R's bits)." + add)


def _pp2_opt_rows():
    """(group, cases, passed with the defaults off, failed only with them off) for each row of optout-flips-pp2.tsv; [] if it cannot be read."""
    import csv as _csv2
    try:
        with (HERE / "records" / "setaside-evidence-pp2" / "optout-flips-pp2.tsv").open(encoding="utf-8") as fh:
            return [(r["group"], int(r["passed_default"]) + int(r["failed_default_only"]), int(r["passed_optout"]), int(r["failed_optout_only"]))
                    for r in _csv2.DictReader(fh, delimiter="\t")]
    except (OSError, KeyError, ValueError):
        return []


_PP2_OPT = _pp2_opt_rows()
def status_r_html(name: str, keys: list) -> str:
    """Our status against R (the "Compared with R" block of every reference page)."""
    tr = TIER[name]
    parts = []
    if keys:
        parts = [f'<div class="{"status-ok" if tr["css"] == "ok" else "notice"}"><p><strong>{esc(tr["head"])}</strong> {esc(tr["text"])}</p></div>']
        for k in keys:
            parts.append(ev_dl(REC[k], k))
            if FRESH.get(k, {}).get("open_text"):
                parts.append(f'<div class="notice" id="open-decision-{esc(k)}"><p><strong>Open decision.</strong> {esc(FRESH[k]["open_text"])} '
                             f'See <a href="../verification.html#open-decision">the open decision on the Verification page</a>.</p></div>')
        if tr["key"] == "mk" and name in WIRED_NAMES and final_labels()["key"][keys[0]] != "measured" and _noise_only(name):
            _sa = name_set_aside(name)
            parts.append('<div class="noise-note" id="noise-note"><p><strong>' + esc(noise_wire_sentence(name, len(_sa))) + '</strong> The cases are '
                         + "; ".join(f'<code>{esc(i)}</code> (group "{esc(REC[g]["label"])}")' for g, i in _sa) + '.</p>'
                         '<p class="small">' + esc(NOISE_WIRE[name]["caveat"] + (" " if NOISE_WIRE[name]["caveat"] else "")) +
                         'The group result above is unchanged: its counts still treat these cases as not matched, and the group keeps its own label. This name reads Measured because every one of its failing cases, in every group that covers it, is shown to be R noise, and no other case of those groups failed.</p></div>')
        elif tr["key"] == "mk" and name in WIRED_NAMES and final_labels()["key"][keys[0]] != "measured":
            _sa = name_set_aside(name)
            _cav = (NOISE_WIRE.get(name) or {}).get("caveat") or ""
            parts.append('<div class="noise-note" id="noise-note"><p><strong>' + esc(noise_wire_sentence(name, len(_sa))) + '</strong> The cases, each with its rule:</p>'
                         + setaside_cases_html(name) +
                         '<p class="small">' + esc(_cav + (" " if _cav else "")) +
                         'The group result above is unchanged: its counts still treat these cases as not matched, the record is not edited, and the group keeps its own label. '
                         + ('This name reads Measured because its one failing case is an intended difference from R, set aside as named above, and no other case of its group failed.</p></div>'
                            if name in INTENDED_NAMES else
                            'This name reads Measured because every one of its failing cases, in every group that covers it, is set aside under one of the rules named above, '
                            'and no other case of those groups failed.</p></div>'))
        elif tr["key"] == "mk":
            _sa = name_set_aside(name)
            parts.append('<p><strong>Cases set aside as R numerical noise (' + str(len(_sa)) + ').</strong> '
                         + "; ".join(f'<code>{esc(i)}</code> (group "{esc(REC[g]["label"])}")' for g, i in _sa) + '. '
                         "In each of these R itself gives a different answer when one input is moved by 1e-12, by more than the tolerance, so the package could not be required to match it.</p>")
        if name in E2B_NOTES:
            parts.append('<p class="note" id="e2b-note"><strong>Note of 19 December 2026.</strong> ' + esc(E2B_NOTES[name]) + '</p>')
        if name in P100_NOTES and name not in INTENDED_NAMES:      # the NA note of the p100 merge says no rule sets the case aside; the ruling of 20 December 2026 replaces it
            parts.append('<p class="note" id="p100-note"><strong>Note of 20 December 2026.</strong> ' + esc(P100_NOTES[name]) + '</p>')
        if name in FR.NAME_NOTES:
            parts.append('<p class="note"><strong>Further evidence (no effect on the label above).</strong> ' + esc(FR.NAME_NOTES[name]) + '</p>')
        if name in MAC_ONLY_NAMES:
            if tr["key"] not in ("measured", "mk"):
                raise SystemExit(f"MAC_ONLY_NAMES: {name} is not Measured ({tr['key']}); remove it from the list")
            if name in P100_MAC:
                parts.append('<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> ' + esc(mac_only_p100_text(name)) + '</p></div>')
            elif name in MAC_E2_ALL and name not in _MAC_OLD:
                parts.append('<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> ' + esc(mac_only_e2_text(name)) + '</p></div>')
            else:
                parts.append('<div class="notice" id="mac-only-note"><p><strong>Measured on macOS arm64 only.</strong> ' + esc((MAC_ONLY_R21_NOTE if name in MAC_ONLY_R21_NAMES else MAC_ONLY_NOTE).split(". ", 1)[1])
                             + (" " + esc(mac_only_e2_text(name)) if name in MAC_E2_ALL else "") + '</p></div>')
        if name in OWN_GROUP_NAMES:
            parts.append('<div class="notice" id="own-groups-note"><p><strong>Measured for this name alone.</strong> ' + esc(own_group_note_text(name)) + '</p></div>')
        if name in HELD_NAMES and tr["key"] == "partly":
            parts.append('<div class="notice" id="held-note"><p><strong>Held at Partly matches R.</strong> ' + esc(HELD_REASON[name]) + '</p></div>')
        if name in NOISE_NOTES and tr["key"] == "partly" and name not in HELD_NAMES:
            _nn = NOISE_NOTES[name]
            parts.append('<div class="noise-note" id="noise-note"><p><strong>Differs from R only within R\'s own run-to-run noise.</strong> ' + esc(_nn["text"]) + '</p>'
                         '<p class="small">' + esc(_nn["record"]) + ' This note is evidence only: it does not change the label above, and the name is still counted as Partly matches R.</p></div>')
        parts.append(f'<p class="note">This is a group result: it covers every function in the group above and is not a per-function count. '
                     f'See <a href="../verification.html#{esc(keys[0])}">this group on the Verification page</a>.</p>')
    elif tr["key"] == "norc":
        parts.append(f'<div class="status-py"><p><strong>{esc(tr["head"])}</strong> R metafor has no function or behaviour of this name to compare with. This name is {esc(NORC_KIND[name])}. '
                     "No record compares it, so it carries no match label (this is not the same as NOT VERIFIED, which is for names that have an R counterpart that has not been compared yet).</p></div>")
    elif tr["key"] == "tr":
        parts.append(f'<div class="status-tr"><p><strong>{esc(tr["head"])}</strong> {esc(tr_note(name))}</p></div>')
    elif not TOPIC.get(name) and kind_of(getattr(mp, name)) != "Function":
        parts.append('<div class="status-py"><p><strong>NOT VERIFIED against R.</strong> A Python-only type or constant: R metafor has no function of this name, '
                     "so there is nothing to compare with R.</p></div>")
    else:
        parts.append('<div class="status-nv"><p><strong>NOT VERIFIED against R.</strong> No comparison with R is on record for this name yet, '
                     "so treat its results as unchecked (not as wrong)."
                     + (f" {FIT_CHECKED[name]} (see the caution below); these checks are reported, but they do not make the status a match." if name in FIT_CHECKED else "")
                     + (tr_note(name) if name in _TR_OF else "") + "</p>"
                     f"<p>{esc(nv_mentions(name))}</p></div>")
    if name in NAME_CAVEAT:
        parts.append(f'<div class="notice"><p><strong>Caution.</strong> {esc(NAME_CAVEAT[name])}</p></div>')
    return "\n".join(parts)


_LINKSHIM = HERE / "_build" / "link-shim"
LINKS: dict = {}


def links_data() -> dict:
    """links.py finds each function's page by looking at a built site; for this site it looks at the pages this build writes
    (empty stand-in files under _build/link-shim), so a first build finds them too. The Julia site is read as built."""
    if not LINKS:
        if _LINKSHIM.exists():
            shutil.rmtree(_LINKSHIM)
        for n in EXPORTS:
            (_LINKSHIM / "reference").mkdir(parents=True, exist_ok=True)
            (_LINKSHIM / "reference" / f"{_stems[n]}.html").touch()
        (_LINKSHIM / "reference" / "topics").mkdir(parents=True, exist_ok=True)
        for t in RD:
            (_LINKSHIM / "reference" / "topics" / f"{t}.html").touch()
        links.PY_HTML = _LINKSHIM
        LINKS.update(links.build())
    return LINKS


CRAN_GONE = ("cmicalc", "deltamethod", "hettest", "methods.deltamethod", "methods.vcovmat", "pairmat", "predict.matreg", "print.deltamethod", "se")


def same_elsewhere(name: str) -> str:
    """The 'Same function elsewhere' box of a function page: R metafor (Wolfgang Viechtbauer's page, the CRAN manual,
    metafor-project.org) and the same function in the Julia version (a link only)."""
    b = links.box_html(links_data(), f"reference/{_stems[name]}.html", "python")
    if b:
        b = b.replace("<p><strong>Same function elsewhere</strong></p>", "", 1)     # the section heading says it

        def _note(m):                                         # a note heading of the R-issues record, without its record keeping
            t = re.sub(r"^NEW(?: \([^)]*\))?: ", "", m.group(2))
            t = re.sub(r" \((?:[^()]|\([^()]*\))*\)$", "", t)
            return m.group(1) + t + m.group(3)
        b = re.sub(r'(<p class="note-on-r"><strong>Note on R:</strong> )(.*?)( \(<a |</p>)', _note, b)
        # nine CRAN-manual pages do not exist (404): point to R's own function page instead
        b = re.sub(r'https://search\.r-project\.org/CRAN/refmans/metafor/html/(%s)\.html' % "|".join(re.escape(x) for x in CRAN_GONE),
                   lambda m: R_REF_PAGE.format(rd=m.group(1)), b)
        return keep_raw(plain_words(b))
    rn = r_names(name)
    t = TOPIC.get(name)
    li = []
    if t:
        li.append(f'<li>R metafor help page: <a href="{esc(R_REF_PAGE.format(rd=t))}"><code>{esc(t)}</code></a> '
                  f'(<a href="{esc(METAFOR_PROJECT)}">metafor-project.org</a>)</li>')
    else:
        li.append(f'<li>R metafor has no function of this name{" (" + ", ".join(rn[:3]) + ")" if rn else ""}: it is a Python-side '
                  f'{"type" if inspect.isclass(getattr(mp, name)) else "helper"}. R metafor: <a href="{esc(METAFOR_PROJECT)}">metafor-project.org</a>.</li>')
    li.append(f'<li>Julia: <a href="{esc(JULIA_SITE)}reference/index.html">the reference index of the Julia version</a></li>')
    return '<div class="same-elsewhere"><ul>' + "".join(li) + "</ul></div>"


STATUS_WORD = {"DONE": "Done", "PARTIAL": "Partly", "MISSING": "Missing"}


def function_table_md() -> str:
    """Section 8 of the three-way page: every R export, its status in the Python and Julia ledgers, and the page of each."""
    d = links_data()
    rows = []
    for rn in sorted(d["by_r_name"], key=str.lower):
        e = d["by_r_name"][rn]
        cells = []
        for site, here_site in (("python", True), ("julia", False)):
            x = e[site]
            st = STATUS_WORD.get(x["status"], "Not applicable" if x["status"].startswith("NA") else x["status"])
            nm = f"<code>{esc(x['name'] or '')}</code>" if x["name"] else ""
            if x["path"]:
                href = x["path"] if here_site else x["url"]
                nm = f'<a href="{esc(href)}">{nm or esc(Path(x["path"]).stem)}</a>'
            cells.append(f"{nm}<br><span class=\"small\">{esc(st)}</span>")
        rref = f'<a href="{esc(e["r"]["reference"])}"><code>{esc(rn)}</code></a>' if e["r"]["reference"] else f"<code>{esc(rn)}</code>"
        rows.append(f"<tr><td>{rref}</td><td>{cells[0]}</td><td>{keep_raw(cells[1])}</td></tr>")
    note = "" if d["meta"]["julia_address_confirmed"] else " The public address of the Julia site is not confirmed yet in the settings file, so its links may move."
    return ("## 8. Every R function: status in Python and in Julia\n\n" + raw(
        f"<p>The {len(rows)} names that R metafor 5.3-4 exports, with the status each one has in the project ledgers (Done = a second person checked it against R and it passed). "
        "The R name links Wolfgang Viechtbauer's own page for that function; the Python name links its page on this site; the Julia name links its page on the Julia site." + note + "</p>"
        '<div class="table-scroll"><table class="ref prose-table fn3"><thead><tr><th>R name</th><th>Python</th><th>Julia</th></tr></thead><tbody>'
        + "".join(rows) + "</tbody></table></div>") + "\n")


def status_block(name: str, keys: list) -> list[str]:
    """The status sections of a function page: Compared with R (after R's own sections, when the page has them), then the
    'Same function elsewhere' box with links to R metafor and to the Julia version."""
    return ["## Compared with R\n", raw(status_r_html(name, keys)), "## Same function elsewhere\n",
            raw(f'<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.{esc(name)}(...)</code>.</p>' + same_elsewhere(name))]


# a reference page points to the plot page that draws it and to the worked example that uses it (the pages are under ../plots and ../analyses, ../examples)
GALLERY_OF = {"forest": "forest", "funnel": "funnel", "radial": "radial", "labbe": "labbe", "baujat": "baujat", "qqnorm": "qqnorm", "regplot": "regplot",
              "gosh": "gosh", "plot_gosh": "gosh", "profile": "profile", "cumul": "cumul", "influence": "influence", "plot_infl": "influence", "addpoly": "forest"}
_EX_RR = ("examples/rma-reml-confint-predict-bcg", "REML fit with confidence and prediction intervals")
WORKED_OF = {
    "rma": [("analyses/p1-bcg-metaregression", "BCG meta-regression"), _EX_RR], "rma_uni": [("analyses/p1-bcg-metaregression", "BCG meta-regression"), _EX_RR],
    "rma_mh": [("analyses/binary", "binary data")], "rma_peto": [("analyses/binary", "binary data")], "rma_mv": [("analyses/multilevel", "multilevel model")],
    "rma_glmm": [("analyses/proportions-glmm", "proportions with a GLMM")], "escalc": [("examples/escalc-rr-bcg", "log risk ratios"), ("examples/escalc-smd-normand", "standardized mean differences")],
    "leave1out": [("examples/leave1out-bcg", "leave-one-out")], "regtest": [("examples/regtest-ranktest-bcg", "regression and rank tests")],
    "ranktest": [("examples/regtest-ranktest-bcg", "regression and rank tests")], "confint": [_EX_RR], "predict": [_EX_RR],
    "selmodel": [("analyses/selection-models", "selection models")], "trimfill": [("analyses/pubbias", "publication bias")],
    "robust": [("analyses/cluster-robust", "cluster-robust inference")], "vcalc": [("analyses/multilevel-vcalc", "model with vcalc")],
    "matreg": [("analyses/matreg-craft2003", "matrix regression")], "influence": [("analyses/influence", "influence diagnostics")],
    "cooks_distance": [("analyses/influence", "influence diagnostics")], "hatvalues": [("analyses/influence", "influence diagnostics")],
    "rstudent": [("analyses/influence", "influence diagnostics")], "dfbetas": [("analyses/influence", "influence diagnostics")],
}


def site_pointers(name: str) -> str:
    """'See it drawn' (plot page) and 'worked example' lines of a reference page; '' when there is none."""
    bits = []
    if name in GALLERY_OF:
        bits.append(f'Drawn on the <a href="../plots/{GALLERY_OF[name]}.html">plot page <code>{esc(GALLERY_OF[name])}</code></a>.')
    ex = WORKED_OF.get(name, [])
    if ex:
        bits.append("Worked example: " + ", ".join(f'<a href="../{h}.html">{esc(lbl)}</a>' for h, lbl in ex) + ".")
    return f'<p class="small site-pointers">{" ".join(bits)}</p>' if bits else ""


SHORT_REF = {n for n in EXPORTS if n.startswith("transf_") and TOPIC.get(n) == "transf"}   # the 58 transformation functions share one help page


def short_ref_body(t: str, name: str) -> list[str]:
    """A transformation function's own page is short: the sections of R's help page are the same for all 58 functions and are
    shown once, on the help page (reference/topics/transf.html), which also lists every function with a stub."""
    out = [raw(f'<p class="note short-ref">All transformation functions share one help page. Its description, usage, details and references are on '
               f'<a href="topics/{t}.html#{name}">Transformation functions</a>, where this function has its own entry; this page keeps what is specific to '
               f'<code>{esc(name)}</code>: its notes, arguments, example and status.</p>'),
           raw(py_notes(t, name, ""))]
    out += ["## Arguments\n", raw(args_table(t, name))]
    if own_example(name):
        out += ["## Examples\n"] + own_example_html(name, t, False)
    return out


def ref_page(name: str):
    obj = getattr(mp, name)
    section, keys, _ = ASSIGN[name]
    doc, has_doc = own_doc(obj)
    STATUS[name] = "measured" if keys else name_label(name)
    if keys and any(unreconciled(k) for k in keys):
        LOOSE.add(name)
    TIER[name] = compute_tier(name, keys)
    EVB[name] = evidence_record(name, keys)
    t = TOPIC[name]
    lines = [raw(f'<p class="crumb"><a href="index.html">Reference</a> / {kind_of(obj)}</p>'), f"# `{name}`\n",
             raw(lead_html(name, obj, t))]
    if t:
        lines.append(raw(f'<p class="small r-line">R version of this function: <a href="{esc(R_REF_PAGE.format(rd=t))}"><code>{esc(t)}</code></a> on the R metafor site.</p>'))
        if site_pointers(name):
            lines.append(raw(site_pointers(name)))
        if name in SHORT_REF:
            lines += short_ref_body(t, name)
        else:
            lines += rd_body(t, name, "ref")
    else:
        lines.append(raw(f'<p class="small no-rd">{NO_RD_TYPE if inspect.isclass(obj) else NO_RD_FN}: '
                         "R metafor has no help page for this name, so this page shows the Python signature and docstring only.</p>"))
        if name in FN_INTRO:
            lines.append(raw(FN_INTRO[name]))
        lines += ["## Documentation\n"]
        if has_doc:
            lines += [raw(doc_html(doc)), ""]
        else:
            lines += [raw('<p class="note">This name has no docstring of its own in metafor for Python at build time.</p>')]
        if callable(obj) and not inspect.isclass(obj):
            lines.append("## Arguments\n")
            lines.append(raw(args_table(None, name)))
        lines.append("## R metafor\n")
        lines.append(raw(r_side_html(name, obj, section)))
    lines += status_block(name, keys)           # the site's own sections, after R's sections (top level on every function page)
    if t:                                       # where the page comes from: collapsed at the foot of the page
        lines.append(raw('<details class="about-page"><summary>About this page</summary>' + rd_head(t).split("</p>", 1)[1]
                         + '<div class="rd-where small">' + r_side_html(name, obj, section) + "</div></details>"))
    write(REF / f"{_stems[name]}.md", "\n".join(lines))


def py_call(name: str, obj) -> str:
    """The signature line shown at the top of a reference page, as Python documentation shows it: metafor.name(...)."""
    if callable(obj) and not inspect.isclass(obj) and _sig_params(obj) is not None:
        return "metafor." + live_call(name)
    b = signature_block(name, obj)
    if b.startswith("class "):
        return "class metafor." + b[len("class "):]
    return "metafor." + b


def summary_line(name: str, obj, t) -> str:
    """One-line summary under the page title: the R help page's title, or else the first line of the docstring."""
    if t:
        return verb(rd_inline(RD[t]["title"]))
    doc, has_doc = own_doc(obj)
    if has_doc:
        first = public_text(doc).strip().split("\n\n")[0].replace("\n", " ")
        return esc(first)
    return ""


def lead_html(name: str, obj, t) -> str:
    """Top of a reference page, in the order of Python API documentation: one-line summary, then the signature block
    with its source link; the argument table and R's sections follow."""
    sm = summary_line(name, obj, t)
    src = source_link(obj, name)
    return ((f'<p class="rd-title sig-summary">{sm}</p>' if sm else "")
            + f'<div class="sig-block"><pre class="py-sig">{sig_lines_html(wrap_sig(py_call(name, obj)))}</pre>{src}</div>')


def sig_lines_html(sig: str) -> str:
    """The wrapped signature as one block per line, so that a narrow screen that wraps a line again keeps the
    hanging indent (CSS: span.sig-l)."""
    return "".join(f'<span class="sig-l">{esc(ln)}</span>' for ln in sig.split("\n"))


def ref_index():
    nfun = sum(1 for n in EXPORTS if callable(getattr(mp, n)) and not inspect.isclass(getattr(mp, n)))
    ntype = sum(1 for n in EXPORTS if inspect.isclass(getattr(mp, n)))
    nconst = len(EXPORTS) - nfun - ntype
    allsec = [(s, SECTION_DESC[s]) for s in SECTIONS] + [(FINAL_SECTION, FINAL_DESC)] + ([(UNPLACED_SECTION, UNPLACED_DESC)] if UNMAPPED else [])
    isty = lambda n: inspect.isclass(getattr(mp, n))   # noqa: E731
    allsec = [(s, d_) for s, d_ in allsec if any(section_of(n) == s and not isty(n) for n in EXPORTS)]   # a section with no Python name is not shown
    out = ["# Reference\n"]
    start = ("<div class=\"note\"><p><strong>Start here.</strong> The six names most people need first:</p><ul>"
             '<li><a href="escalc.html"><code>escalc</code></a>: turn reported numbers into effect sizes and variances.</li>'
             '<li><a href="rma_uni.html"><code>rma_uni</code></a>: fit the meta-analysis model.</li>'
             '<li><a href="predict.html"><code>predict</code></a>: estimates and prediction intervals from a fitted model.</li>'
             '<li><a href="confint.html"><code>confint</code></a>: confidence intervals for tau^2 and the heterogeneity measures.</li>'
             '<li><a href="forest.html"><code>forest</code></a>: draw a forest plot.</li>'
             '<li><a href="leave1out.html"><code>leave1out</code></a>: check whether one study drives the result.</li></ul>'
             "</div>")
    _keys = [k for k in ("measured", "mk", "matches", "partly", "tr", "nv", "norc") if any(SP.key_of_display(TIER[n]["label"]) == k for n in EXPORTS)]
    _short = {"measured": "every recorded R case matched within a recorded tolerance, and the record lists no gaps.",
              "mk": "as Measured, except that K unmatched cases are set aside as R numerical noise" + _MK_RULES_EXTRA + " and listed by id on the function's page; no other case failed." + (_nai.RULE_SENTENCE if INTENDED_NAMES else ""),
              "norc": "R has no function or behaviour of this name to compare (a type, constant, loader or helper of the Python package), and no record covers it.",
              "matches": "every recorded R case matched and the record lists no gaps, but no tolerance is recorded.",
              "partly": "a comparison with R is on record, but at least one case did not match, or the record lists parts not checked. The function's page says how many of how many matched.",
              "tr": "no recorded comparison covers it, but its group passed tests against stored R output (N of M tests passed).",
              "nv": "no comparison with R is on record yet. This does not mean it is wrong."}
    _shown = dict(SP.DISPLAY, tr="Checked against R (translation test, N of M)")
    legend = ('<div class="note label-key"><p><strong>What the status labels mean.</strong> Each name below carries one label:</p><ul>'
              + "".join(f'<li><span class="badge {SP.CSS[k]}">{esc(_shown[k])}</span>: {esc(_short[k])}</li>' for k in _keys)
              + '</ul><p class="small">The one rule that gives each label, in full, is on <a href="../compared-with-r.html">Compared with R</a>.</p></div>')
    h = ['<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>.</p>', start, f"<p>{len(EXPORTS)} exported names of metafor for Python ({nfun} functions, {nconst} constants, {ntype} types), grouped in the {len(SECTIONS)} sections of R "
         "metafor's <code>_pkgdown.yml</code> plus the section <em>Python-side types and helpers</em> (names that have no R "
         "counterpart) and a last section, <em>Data types</em> (containers). Each name is listed once, in the section of its main R topic. "
         "</p>",
         f'<p class="note">Section mapping source: {esc(PKG["source"])}; <code>_pkgdown.yml</code> sha256 <code>{esc(PKG["yml_sha256"][:12])}</code>, '
         "topics resolved to Rd files through the <code>\\alias{}</code> entries of the pinned <code>man/*.Rd</code>. Not independently checked against GitHub (no network use); see ALIGNMENT-REPORT.md in the repository.</p>"]
    h.append('<ul class="toc-list">' + "\n".join(
        f'<li><a href="#{slug(t)}">{esc(t)}</a> ({sum(1 for n in EXPORTS if section_of(n) == t and not isty(n))})</li>' for t, _ in allsec)
        + '<li><a href="#data-types">Data types</a> (' + str(ntype) + ')</li></ul>')
    h.append(legend)
    out.append(raw("\n".join(h)))
    for t, desc in allsec:
        names = [n for n in EXPORTS if section_of(n) == t and not isty(n)]
        out.append(f"## {t}\n")
        if not names:
            out.append(raw(f'<p>{esc(desc)}</p><p class="note">No exported Python name falls in this section.</p>'))
            continue
        rows = [f"<p>{esc(desc)}</p>", '<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>']
        _sh = [n for n in names if n in SHORT_REF]
        if _sh:   # the transformation functions: one row for the group (its page lists them all), the 58 links folded under it
            rows.append(f'<tr class="group-row"><td colspan="3"><a href="topics/transf.html"><code>transf_*</code>: {len(_sh)} transformation functions</a>, '
                        'documented together with a short page for each. <details class="rd-shared"><summary>List all of them</summary><table class="ref"><tbody>'
                        + "".join(f'<tr><td><a href="{_stems[n]}.html"><code>{esc(n)}</code></a></td><td>{tier_badge(n)}</td></tr>' for n in _sh)
                        + "</tbody></table></details></td></tr>")
        for n in names:
            if n in SHORT_REF:
                continue
            nm = NAMEMAP[n]
            rn = r_names(n)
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
    out.append("## R help topics\n")
    rows = ["<p>Every help page of R metafor 5.3-4, translated for Python, in R's section order (Description, Usage, Arguments, Details, Value, Note, Author, References, See Also, Examples). "
            f"{len(RD)} help pages; each function page above shows the page that documents it. "
            f"{sum(1 for n in EXPORTS if TOPIC[n])} exported functions have a help page; {sum(1 for n in EXPORTS if not TOPIC[n] and callable(getattr(mp, n)) and not isty(n))} Python-only helpers and the {ntype} types have none.</p>",
            '<table class="ref"><thead><tr><th>Help page</th><th>Title</th><th>Python functions</th></tr></thead><tbody>']
    for t in sorted(RD, key=str.lower):
        fns = TOPIC_NAMES[t]
        rows.append(f'<tr><td><a href="{topic_href(t)}"><code>{esc(t)}</code></a></td><td>{verb(rd_inline(RD[t]["title"]))}</td><td>'
                    + (", ".join(f'<a href="{_stems[n]}.html"><code>{esc(n)}</code></a>' for n in fns) if fns else '<span class="small">none</span>') + "</td></tr>")
    rows.append("</tbody></table>")
    out.append(raw("\n".join(rows)))
    out.append("```{toctree}\n:hidden:\n:maxdepth: 1\n")
    out += [_stems[n] for n in EXPORTS]
    out.append("```\n")
    write(REF / "index.md", "\n".join(out))
    # the Reference sidebar: the same sections as this index, in the same order (read by docs-port/site_hooks.py)
    groups = [{"title": t, "id": slug(t), "names": [[n, _stems[n]] for n in EXPORTS if section_of(n) == t and not isty(n) and n not in SHORT_REF]
               + ([["transf_* (%d functions)" % len(SHORT_REF), "topics/transf"]] if any(section_of(n) == t for n in SHORT_REF) else [])} for t, _ in allsec]
    groups.append({"title": "Data types", "id": "data-types", "names": [[n, _stems[n]] for n in EXPORTS if isty(n)]})
    (SRC / "_ref_groups.json").write_text(json.dumps([g for g in groups if g["names"]], indent=0), encoding="utf-8")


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
    ("Load the module", "The Python package is imported as metafor (import metafor). "
     "numpy is the standard Python array library; the examples below use it to type small tables of numbers.",
     "import numpy as np\nimport metafor as mp"),
    ("Effect sizes with escalc", "Six invented two-by-two tables, typed here for the example (not a published dataset). "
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
    ("A meta-regression", "One invented moderator (a study-level variable that might explain differences between studies), passed as a one-column table so that its coefficient is named X1 in the printout.",
     "import pandas as pd\nx = np.array([10.0, 20, 30, 40, 50, 60])\nfm = mp.rma_uni(dat[\"yi\"], dat[\"vi\"], mods=pd.DataFrame({\"X1\": x}))\nprint(fm)"),
    ("Publication-bias and sensitivity helpers", "regtest is an Egger-type regression test for funnel-plot asymmetry, a possible sign of publication bias. "
     "It returns an object indexed by R's element names; here we print two of its entries.",
     "rt = mp.regtest(fit)\nprint({\"zval\": rt[\"zval\"], \"pval\": rt[\"pval\"]})"),
    ("A forest plot layout", "A forest plot shows one row per study (its estimate with a confidence interval) and the pooled result at the bottom. "
     "forest(..., draw=False) returns the plot data (the layout) without drawing; render() draws that layout with matplotlib, and the figure is saved as forest.png (shown below the output). "
     "Without matplotlib the layout is still returned, so the first two lines work without a plotting backend.",
     "layout = mp.forest(fit, draw=False)\nprint(list(layout)[:4])\nfrom metafor.plot_render import render\nfig, ax = render(layout[\"trace\"], figsize=(7, 3.2))\nfig.savefig(\"forest.png\", dpi=130)"),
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
        "The result is a dictionary that holds the layout (positions, labels, intervals) a plot would be drawn from; here are the names of its first four entries. Nothing was drawn here.",
        ["xlim"]),
}


def _forest_snippet_without_matplotlib():
    """matplotlib is not installed in every build environment: the page then keeps the draw=False example without the figure."""
    import importlib.util
    if importlib.util.find_spec("matplotlib") is not None:
        return
    for i, (title, text, code) in enumerate(SNIPPETS):
        if "forest.png" in code:
            SNIPPETS[i] = (title, "With draw=False, forest() returns the plot data (the layout) without drawing, so no plotting backend is needed; "
                           "leave draw=False out to draw the figure (this needs matplotlib, which this build did not have, so no figure is shown here; the Plots page has the figures).",
                           "layout = mp.forest(fit, draw=False)\nprint(list(layout)[:4])")


def run_snippets() -> list[tuple]:
    _forest_snippet_without_matplotlib()
    ns: dict = {}
    res = []
    _gs = HERE / "assets" / "getting-started"          # figures that the snippets save are written here (relative file names)
    _gs.mkdir(parents=True, exist_ok=True)
    _cwd0 = os.getcwd()
    os.chdir(_gs)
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
    os.chdir(_cwd0)
    return res


def getting_started(env) -> str:
    out = ["# Getting started\n",
           raw('<div class="status-ok"><p><strong>Under development, and the source code is not published yet.</strong> Publication is pending. '
               "metafor for Python is <strong>not</strong> on PyPI yet, so <code>pip install metafor</code> will not find it, and a clone or download of the public repository "
               "does not contain the code this site describes, so the steps below do not work there.</p>"
               "<p>The steps below show what a reader who has a copy of the project folder (the folder that contains <code>src/</code> and <code>pyproject.toml</code>) would run. "
               "The outputs shown on this page were produced from the developers' working copy.</p></div>"
               "<h2>Try it in four steps</h2>"
               "<ol>"
               "<li>Open a terminal and go into the project folder. Replace <code>path/to/metafor-py</code> with the place where your copy of the folder is:"
               '<pre class="code">cd path/to/metafor-py</pre>'
               "Every command on this page is run from inside that folder. Check that the terminal is in the right folder:"
               """<pre class="code">python -c "import os; print(os.path.isdir('src/metafor'))"</pre>"""
               '<p class="small">Expected output:</p><pre class="out">True</pre>'
               "<p class=\"small\">If this prints <code>False</code>, or if step 4 stops with <code>No module named 'metafor'</code> or <code>can't open file</code>, "
               "the terminal is in the wrong folder. Go into the project folder with <code>cd</code> and run the check again.</p></li>"
               "<li>Use Python 3.10 or newer. The package itself needs <code>numpy</code> and <code>scipy</code> (the two packages the project declares as dependencies). "
               "The code on this page also imports <code>pandas</code> (the meta-regression block). "
               + ("The forest-plot block draws its figure with <code>matplotlib</code> (through <code>metafor.plot_render</code>), " if env["mpl"] else
                  "The forest-plot block calls <code>forest(fit, draw=False)</code>, which returns the plot data without drawing and does not need <code>matplotlib</code>; "
                  "<code>matplotlib</code> is needed only when you leave <code>draw=False</code> out to draw the figure, ")
               + "so to have all four available, for example:"
               '<pre class="code">python -m pip install numpy scipy pandas matplotlib</pre></li>'
               "<li>Copy the Python code blocks of the sections below (from <strong>Load the module</strong> on), in order, into one file called <code>try_metafor.py</code>, saved in the project folder.</li>"
               "<li>Run it:"
               '<pre class="code">PYTHONPATH=src python try_metafor.py</pre>'
               "<code>PYTHONPATH=src</code> tells Python where to find the package, because it is not installed. "
               "On Windows PowerShell use <code>$env:PYTHONPATH = \"src\"; python try_metafor.py</code>.</li>"
               "</ol>"
               "<p class=\"small\">The repository README also describes an editable install from a local checkout (<code>python -m pip install -e .</code>); this site was built with "
               "<code>PYTHONPATH=src</code> and was not tested with an install.</p>"),
           raw("<p>Every block below was run by the generator when this page was built "
               f"({esc(env['date'])}, Python {esc(env['py'])}, NumPy {esc(env['np'])}, SciPy {esc(env['sp'])}; the source code is not published yet, publication is pending, so there is no public package commit to cite, "
               "and this build was made from a local, unpublished working copy). The numbers are invented, only to show the syntax, and the output is the real output of that run. "
               'It was not compared with R here; the R comparisons are on the <a href="verification.html">Verification</a> page. '
               "Under each output, a <strong>Reading this</strong> line says in plain words what the printed numbers mean.</p>")]
    for title, text, code, output in run_snippets():
        out.append(f"## {title}\n")
        out.append(raw(f'<p>{esc(text)}</p><pre class="code">{esc(code)}</pre><p class="small">Output:</p><pre class="out">{esc(output)}</pre>'
                       + ('<figure class="plotfig"><img src="_static/getting-started/forest.png" alt="Forest plot of the six invented studies: log risk ratios with 95% confidence intervals and the pooled random-effects estimate as a diamond" loading="lazy">'
                          '<figcaption>The figure that the code above saves as forest.png: one row per invented study and the pooled estimate at the bottom.</figcaption></figure>' if "forest.png" in code else "")
                       + (f'<p class="note"><strong>Reading this.</strong> {esc(READING[title][0])}</p>' if title in READING else "")))
    return "\n".join(out)


ROBUST_N, ROBUST_PASS_OLD = 385, 341   # robust suite size and passes under SciPy 1.16 (the 27 November record 'robust', now retired)
assert str(ROBUST_N) in RETIRED['robust']['py'] and str(ROBUST_PASS_OLD) in RETIRED['robust']['py']


# (title, what this means for you, details, source)
LIMITS = [
    ("rma.ls (location-scale models)",
     "A location-scale model lets the heterogeneity itself depend on a moderator. For these models metafor for Python now uses a translation of R's default search routine (nlminb), as R does. The 27 November record was made with a different routine, and results could differ noticeably "
     "(in one test a scale parameter came out as -37.2 where R gave -24.2; in a run of 3 December the same test differed from R by 2.9e-7). The later comparisons with R are on the Verification page. Check rma.ls results against R before relying on them. The other gaps recorded for this group are measure=GEN input and a few options that are still missing (for example R's alpha.min/alpha.max and some optimiser names). link=identity, optbeta and randhet are available now and were checked against R.",
     "When the 27 November record was made, the location-scale (rma.ls) fit used BFGS plus Newton where R uses nlminb; it now uses the translated nlminb for the default optimiser with a log link (as rma_mv does; selmodel can use it). In the 27 November record: ls-norm: alpha2 -37.2 vs R -24.2 (rel 0.54); confint for ls ML/REML upper bound 2.3535 vs 2.3114 (rel 1.8e-2); alpha.min/alpha.max and some optimizer choices not implemented. link=identity, optbeta and randhet were listed here as not implemented when the records were made; they are available now and were checked on fresh R cases (28 cases, PYFIX14-VERIFY and PYFIX15-VERIFY). confint type=GENQ and GENQM have no R reference (CompQuadForm is absent here). permutest.rma.ls p-values differ up to 14%. The user decided to keep these gaps (the project notes (univariate-model comparison record)).",
     "the project notes (univariate-model comparison record); the project notes (overall summary)"),
    ("rma_mv (multilevel models)",
     "rma_mv fits models with several effect sizes per study or other nested structure. Its results agree with R only to a relative difference of about 1e-6 to 1e-4 (roughly 4 to 6 significant digits), because R's own optimiser stops early, and some model structures (listed in the details) give different answers from R. "
     "Printing and summarising an rma_mv fit work and match R's text on R-matched fits, and hatvalues and ranef for rma_mv are listed as Done in the 1 December ledger.",
     "R's nlminb stops short on some of these fits; full fits agree with R only to a relative difference of about 1e-6 to 1e-4 where it does. Cases that differed when the records were made: sp-SPGAU, two-UN-HCS, sp-SPLIN, ucminf. The records listed as not done: print and summary text for rma.mv, vccon, optbeta, lambda1/lambda2, nearpd, UNR, PHY*, dist=gcd, real sparse algebra, predict for GEN/GDIAG and hatvalues/ranef for rma.mv. In the 1 December ledger print and summary text, hatvalues and ranef are Done, and optbeta, vccon, lambda1/lambda2 and control nearpd were checked on 21 fresh R cases and equal R (PYFIX14-VERIFY; parms differs only where R miscounts). Still open: dist='gcd', a character inner variable in SP*, predict() for GEN/GDIAG, hesspack='pracma' and optim BFGS and Nelder-Mead were not checked by a verifier on fresh R cases; the other optimiser names are stand-ins; sparse=TRUE works with dense arrays.",
     "the project notes (multivariate-model comparison record); the project notes (overall summary)"),
    ("selmodel (selection models)",
     "Selection models can be fitted, including the step-function model with monotonic constraint (type = 'stepcon', fitted with a translation of Rsolnp). The main fit equals R to about 1e-8 in the log-likelihood and 1e-5 in the estimates (checked by a second person on new data sets); the likelihood-ratio test of tau^2 for stepcon depends on the linear-algebra library, and R itself changes with it, so it can differ from R. The optimisers nloptr and alabama, optimisers other than optim BFGS, Nelder-Mead, nlminb and solnp, and hesspack = 'calculus' are not available. Confidence intervals for these models are listed as Done in the 1 December ledger (profile bounds at 1e-4 absolute).",
     "Not available: nloptr, alabama and constrOptim.nl for stepcon, optimizers other than optim BFGS, Nelder-Mead, nlminb and solnp, and hesspack='calculus'. type='stepcon', Nelder-Mead and nlminb were listed here as missing when the records were made and have been added since (PYFIX17, PYFIX18; second-person checks PYFIX17-VERIFY and PYFIX18-VERIFY: stepcon main fit ll 1e-8 and estimates 1e-5 on fresh R cases except in flat directions; the LRT.tau2 refit is platform-fragile and differed from R under both linear-algebra libraries in 2 of 14 new refits; printed output equals R's in 24 of 36 new fits, the rest differ in numbers only). confint.rma.uni.selmodel was listed as NOT VERIFIED then; the 1 December ledger has it as Done.",
     "the project notes (diagnostics comparison record)"),
    ("rma_glmm (binomial and Poisson models)",
     f"rma_glmm results match R to within {STRUCT['fits_glmm']['tol']} in only {STRUCT['fits_glmm']['passes']} of the {STRUCT['fits_glmm']['cases']} cases of the 3 December comparison "
     f"({FRESH['fits_glmm']['r_err']} of the {STRUCT['fits_glmm']['cases']} are R errors, which Python also raised with the same text in {FRESH['fits_glmm']['r_err_same']}). "
     f"In the other {STRUCT['fits_glmm']['cases'] - STRUCT['fits_glmm']['passes']} the difference is larger or the returned item differs in type (see the gap line of the group on the Verification page). "
     "The 27 November record gave 136 of 334 scored cases within 1e-4 and some very large gaps (for example 1.6e14 for some fixed-effect estimates with the bobyqa and nlm optimisers); "
     "a check by a second person on 2 December found that of the 278 listed cases that are fits, 178 are within 1e-4 of R and 105 within 1e-6, and that R's errors are reproduced in 52 of 53 cases. "
     "The three records use different case lists and tolerances, so their counts are not comparable. Use rma_glmm with caution and compare the result with R.",
     f"{STRUCT['fits_glmm']['cases'] - STRUCT['fits_glmm']['passes']} of the {STRUCT['fits_glmm']['cases']} rma.glmm fit cases of the 3 December comparison are not matched (tolerance {STRUCT['fits_glmm']['tol']}, no per-case override); "
     f"{STRUCT['fits_glmm']['passes']} are. {FRESH['fits_glmm']['gap']}. {FRESH['fits_glmm']['note']} "
     "The 27 November record (retired, no longer behind any name) listed 336 fit cases, 334 scored, 136 within 1e-4; its examples of gaps were glmerCtrl maxfun UM.FS p-value gap 0.73, CM.EL QE.Wld 0.39, scaleX FALSE CM.AL vb 1.02, UM.RS se relative gap up to 0.10 and 1.6e14 on bobyqa and nlm fixed effects.",
     "the project notes (overall summary); the project notes (rma.glmm and utilities comparison record)"),
    ("matreg (regression from a correlation matrix)",
     "You can fit a matreg model, print it, summarise it, and get confidence intervals and predictions for it. All four are listed as Done in the 1 December ledger (they were not ported when the first records were made).",
     "print, summary, confint and predict were not implemented when the first records were made; they are ported now (print_matreg, summary_matreg, confint_matreg, predict_matreg) and count as Done. "
     "The comparison with R (matreg group; first run 3 December, rerun after the package fix of 13 December 2026: "
     f"{STRUCT['matreg']['passes']} of {STRUCT['matreg']['cases']} cases matched) also checked the nearpd path. After that fix it equals R for a well-conditioned matrix and for a badly conditioned one; "
     "in the second matreg comparison (113 of 114 cases matched) the printed table of one nearpd case on a badly conditioned matrix still differs from R's in the last printed digits of five very large numbers on three of its lines, and the match was measured on the macOS build used for the R results.",
     "the project notes (multivariate-model comparison record); the project notes (fresh comparison with R 5.3-4, 3 December 2026)"),
    ("Plots",
     "The recorded tests compared plot data and shapes with R's, not images; plots are re-drawn, not pixel copies of R's, and the figures in the Plots gallery were looked at, not tested. The gallery figures show the radial plot with its axis and labels; known drawing differences are listed on each plot page. The plot types that the older records listed as missing (qqnorm envelope, gosh random subsets, preddist, plot.permutest, plot.vif) are available now; the details say which others were not re-checked.",
     "Figures are re-draws, not pixel copies. Python: radial lacks x-axis, z label and arc tick labels; forest axis ticks cramped and a weight label can overlap a CI line; plot.infl panels lack titles. Listed as not implemented or not covered when the plot records were made: qqnorm envelope=TRUE, gosh random subsets, preddist, plot.permutest and plot.vif. These are Done in the 1 December ledger (qqnorm envelope equal to R on 7 fresh cases, gosh random subsets identical to R's, preddist checked, plot.vif checked on 3 fresh cases). plot.rma.mv and plot.rma.glmm stop in R as well as in Python. Not re-checked here: funnel of trimfill/selmodel/rma.ls objects, forest of rma.mv/ls/glmm/selmodel, profile computation, forest(order=vector).",
     "the project notes (plot comparison record)"),
    ("Diagnostics",
     "The older records listed the functions in the details as not compared with R; most of them are Done in the 1 December ledger (vif, weights, profile for rma_mv and the print methods), as the details say. Check the details before treating a result as unchecked.",
     "Listed as NOT VERIFIED when the records were made: vif(sim) and vif(reestimate) on rma.mv; print methods for all diagnostic functions; weights.rma.mv; rma.ls and rma.mh IRR/IRD in influence; rma.mv with W/R/sparse/second inner|outer term in influence; profile options pred/blup/time and plots; print.robust.rma; stepcon and Nelder-Mead/nlminb selmodel optimisers. In the 1 December ledger vif, weights.rma.mv, profile.rma.mv and the print methods for fsn, hc, infl, gosh, ranktest, regtest and vif are Done; type='stepcon' has been added since and was checked by a second person (the selmodel ledger rows stay partly matching).",
     "the project notes (diagnostics comparison record)"),
    ("Print and summary text",
     "For most models the printed summary text matches R's. In the 3 December comparison with R, print and summary text matched in "
     f"{STRUCT['methods_print']['passes']} of {STRUCT['methods_print']['cases']} cases for rma_uni and rma_ls fits, {STRUCT['mv_methods_print']['passes']} of {STRUCT['mv_methods_print']['cases']} for rma_mv fits, "
     f"{STRUCT['glmm_methods_print']['passes']} of {STRUCT['glmm_methods_print']['cases']} for rma_glmm fits and {sum(STRUCT[k]['passes'] for k in _IPRINT)} of {sum(STRUCT[k]['cases'] for k in _IPRINT)} for the printed results of the influence and bias functions. "
     "The ones that differ in those groups are rma_glmm CM.EL and UM.FS. Printed text of robust, selmodel and matreg was not covered.",
     "Counts are those of the groups methods_print, mv_methods_print and glmm_methods_print and of the per-function groups \"printed output of ...\" on the Verification page, compared as identical lines at width 80. "
     f"The 27 November record had {RETIRED['print']['rc']} R cases for print and summary text, of which {RETIRED['print']['py']} matched, mostly rma_ls and confint text; it no longer stands behind any name. "
     "Not covered by the 3 December comparison: print and summary text of robust, selmodel and matreg (rma_mv and matreg text is Done in the 1 December ledger).",
     "the project notes (fresh comparison with R 5.3-4, 3 December 2026); the project notes (overall summary)"),
    ("Platform dependence",
     f"R rounds slightly differently on Apple-silicon Macs. {RTET_NOTE} In the 27 November suite, with SciPy 1.16, {ROBUST_N - ROBUST_PASS_OLD} tests of the robust-variance code differed from R by about 1.4e-10 (a tiny rounding difference with no practical effect); with SciPy 1.18 all {ROBUST_N} passed. "
     f"The 3 December comparison of robust (SciPy 1.16.2) found no such difference: the largest relative gap among passing closed-form cases is {FRESH['robust']['max_gap']:.1e}. "
     "Two large-sample SMD1 and SMD1H cases differ from R by 9.3e-10 relative because R's lgamma rounds as a fused multiply-add on arm64.",
     f"R on arm64 uses fused multiply-adds; the tetrachoric and conv_2x2 code mirror them and match R on arm64 only. Under SciPy 1.16 the diagnostics robust suite of 27 November showed {ROBUST_N - ROBUST_PASS_OLD} rounding failures near 1.4e-10 against a 1e-10 tolerance; SciPy 1.18 passed {ROBUST_N} of {ROBUST_N}. "
     "The cases of SMD1 and SMD1H with 900000 per group are the escalc group's listed gap.",
     "the project notes (overall summary); the project notes (fresh comparison with R 5.3-4, 3 December 2026)"),
    ("NumPy 2.5",
     "An incompatibility with NumPy 2.5.5 was found and fixed, and the tests were run again cleanly. This site was built with NumPy " + np.__version__ + ".",
     "The project notes (overall summary) report that metafor for Python was incompatible with NumPy 2.5.5 (one-element array to scalar conversion). The diagnostics comparison record says that those conversions were replaced in the code of the univariate model methods and of matreg, and that the re-run was clean. This site was built with NumPy " + np.__version__ + ".",
     "the project notes (overall summary); the project notes (diagnostics comparison record)"),
    ("Tolerances",
     "A tolerance is how close two numbers must be to count as a match. Where a tolerance is recorded, the default is a relative difference of 1e-10 (about ten significant digits). Several families used looser tolerances, named in the details, because R itself is less precise there. For many groups the reports record no tolerance at all (the status then reads '" + SP.DISPLAY["matches"] + "' or, if anything did not match, '" + SP.DISPLAY["partly"] + "'), so do not assume 1e-10 for them.",
     f"Default relative tolerance, where one is recorded, is 1e-10. {TOL_SENT}The {FRESH_TOL_TEXT}. {RTET_NOTE} They are listed in the per-file provenance notes and in the tests data folder.",
     "the project notes (overall summary); per-file provenance notes"),
    ("Datasets",
     ("The classic example datasets (from the R package metadat) are not included, because their licences are unclear. You can load them yourself from a folder you provide; the examples show how." if not N_DATA_FILES else
      "Dataset files from the R package metadat are present in this build (metafor/data), although their licences are unclear; check them before you redistribute them."),
     DATA_LINE + " metadat declares only GPL (>= 2) for the package and no data page states a licence for the underlying data; all 39 datasets are marked unresolved. The loader reads a folder you provide.",
     "the project notes (overall summary)"),
    ("Not yet decided",
     "These are open questions for the developers, such as which of two versions of the influence diagnostics becomes the standard. They do not affect the basic examples. One question that was listed here is settled: R's default optimiser nlminb is translated and in use; the details say which of R's other optimisers are not.",
     "Which influence implementation is the default (the univariate-model suite's or the diagnostics suite's); the `.default` methods, the `rma` and `rma_uni` alias, base-R links and the dependency policy; GENQM (farebrother). "
     "Settled since these notes were written: the question about nlminb. R's nlminb (the routine without bounds) is translated step by step. It is the default optimiser of rma_mv, of location-scale models with a log link and of rma_glmm with model CM.EL, and selmodel can use it; the variant of nlminb with bounds is not translated. "
     "R's optim methods BFGS and Nelder-Mead and the solnp optimiser (Rsolnp) are translated too. "
     "Since 16 and 17 December 2026 rma_mv also runs translations of ucminf, nlm, nloptr (its BOBYQA algorithm, NLOPT_LN_BOBYQA, only) and of hjk, nmk and mads (dfoptim): these are translated line by line, not mapped to another routine, and the 14 optimiser cases of the rma_mv comparison match R (the rma_mv page says how they were run). "
     "Not translated: the minqa optimisers (uobyqa, newuoa, bobyqa), subplex and optimParallel. In rma_mv a SciPy routine runs in their place under R's name, so the result can differ from R's in the last digits (their control arguments are not used, and a warning says so when one is given). "
     "lbfgsb3c, BBoptim, Rcgmin and Rvmmin stop in rma_mv with a 'not implemented' error, and so does nloptr in selmodel. These translations are in rma_mv only. In a location-scale model a name that is not available gives a warning and the fit runs with another optimiser.",
     "the project notes (overall summary)"),
    ("Release checklist",
     "This is not a release. The project keeps an internal release checklist that is not shipped with this site, so its state cannot be checked from here, and this site makes no claim about it. Nothing on this site is a checklist pass.",
     "The release checklist is internal to the project and is not part of what this site ships; no count from it is given here.",
     "the project notes (overall summary)"),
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
        c += json.dumps(REC) + json.dumps(RETIRED) + json.dumps({k: {a: b for a, b in v.items() if a != "unrec"} for k, v in STRUCT.items()}) + TOL_TEXT + FRESH_TOL_TEXT + RTET_NOTE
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
               "<strong>NOT VERIFIED</strong> means that function has not yet been compared with R in the project's recorded test reports, so treat its results as unchecked. A few such functions were checked in a worked example or a separate cross-check; their pages say so, and that does not change the label. It does not mean the function is wrong.</p>"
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
    """News is one page with Updates now: this short page keeps the old address and points to the change history and to R's own news."""
    return ("---\norphan: true\n---\n\n# News\n\n"
            "The change history of the Python version is on the [Updates](updates.md) page. "
            "The news of the R package itself is on its own site: "
            f"[R metafor news]({R_NEWS_URL}).\n")


def home(env) -> str:
    nm = sum(1 for n in EXPORTS if STATUS[n] == "measured")
    ntr = sum(1 for n in EXPORTS if STATUS[n] == "tr")
    nnorc = sum(1 for n in EXPORTS if STATUS[n] == "norc")
    nv = len(EXPORTS) - nm - ntr - nnorc
    nfun = sum(1 for n in EXPORTS if callable(getattr(mp, n)) and not inspect.isclass(getattr(mp, n)))
    ntype = sum(1 for n in EXPORTS if inspect.isclass(getattr(mp, n)))
    nconst = len(EXPORTS) - nfun - ntype
    ndoc = sum(1 for n in EXPORTS if own_doc(getattr(mp, n))[1])
    body = f"""<p class="lead"><strong>metafor for Python</strong> brings the R package <strong>metafor</strong> (version 5.3-4), developed by Wolfgang Viechtbauer, to Python users. It follows R's functions, arguments and results closely, and is checked against real R output wherever a comparison exists.</p>
<div class="note"><p><strong>Before you start.</strong> This is a preview: it is not on PyPI yet, and the source code is not published yet (publication is pending), so a clone of the public repository does not contain it. <a href="getting-started.html">Getting started</a> shows what a reader with a copy of the project folder would run (Python with <code>PYTHONPATH=src</code>). Each function page says whether it has been compared with R; <strong>NOT VERIFIED</strong> means no comparison is on record yet, not that the function is wrong. If you only use R, cite the original metafor.</p></div>
<div class="cards">
<a class="card" href="getting-started.html"><strong>Getting started</strong><span>Real calls, run when this site was built.</span></a>
<a class="card" href="examples/index.html"><strong>Examples</strong><span>{len(EX_ORDER)} worked examples: the Python code, what it prints, and a note on how to read it.</span></a>
<a class="card" href="analyses/index.html"><strong>Analysis examples</strong><span>{guide_pages.wave_n_analyses()} worked analyses, each with the Python code, its output and a note on how to read it.</span></a>
<a class="card" href="reference/index.html"><strong>Reference</strong><span>{len(EXPORTS)} exported names, in {len(SECTIONS)} sections of R's help index plus two Python-only sections.</span></a>
<a class="card" href="verification.html"><strong>Verification</strong><span>R cases, matches and measured gaps per function group.</span></a>
<a class="card" href="limitations.html"><strong>Limitations</strong><span>What does not work yet, and what that means for you.</span></a>
<a class="card" href="plots.html"><strong>Plots</strong><span>{len(plots_pages.PLOTS)} plot pages with the figure and the code that draws it, and per-function plot status.</span></a>
<a class="card" href="function-map.html"><strong>Function map</strong><span>Every metafor function, grouped by task, with its presence in Python.</span></a>
<a class="card" href="features.html"><strong>Features and R parity</strong><span>Which R functions exist in Python.</span></a>
<a class="card" href="tips.html"><strong>Tips</strong><span>15 tips, with a cheat sheet of renamed arguments.</span></a>
<a class="card" href="notes/index.html"><strong>Tips and notes</strong><span>Longer notes on single questions, each worked in Python.</span></a>
<a class="card" href="faq.html"><strong>FAQ and help</strong><span>Short answers to common questions, and where to find documentation and ask for help.</span></a>
<a class="card" href="datasets.html"><strong>Datasets</strong><span>The 110 metadat datasets that ship with metafor for Python, how to load them, and the 4 that do not.</span></a>
<a class="card" href="recipes.html"><strong>Recipes</strong><span>Frequently needed tasks, each with Python code and its results.</span></a>
<a class="card" href="match-r.html"><strong>How closely we match R</strong><span>The scoreboard for Python: names done and partly done, and the worked pages.</span></a>
<a class="card" href="three-way.html"><strong>R, Python and Julia compared</strong><span>The one side-by-side page: scoreboard, nlminb, every worked page and every function.</span></a>
<a class="card" href="updates.html"><strong>Updates</strong><span>What changed in the Python version, by date. R's own news is linked there.</span></a>
<a class="card" href="credits-and-links.html"><strong>Credits and links</strong><span>Credits, licences and further reading.</span></a>
</div>
<div class="also-available"><p><strong>Also available.</strong></p><ul>
<li>R metafor, the original, by Wolfgang Viechtbauer: <a href="{esc(METAFOR_PROJECT)}">metafor-project.org</a>, with his function pages at <a href="{esc(R_REF_INDEX)}">wviechtb.github.io/metafor</a>. Every function page of this site links its R page.</li>
<li>The Julia version of metafor has <a href="{esc(JULIA_SITE)}">its own site</a>.</li>
<li>All three side by side: <a href="three-way.html">R, Python and Julia compared</a>.</li></ul></div>"""
    body2 = f"""<ul>
<li>{len(EXPORTS)} exported names: {nfun} functions, {nconst} constants and {ntype} types (classes); {ndoc} have a docstring (built-in help text) of their own, {len(EXPORTS) - ndoc} do not.</li>
<li>Against R: {nm} of the {len(EXPORTS)} names have a recorded comparison with R (a group result: the comparison covers a whole group of related functions, not each function on its own); {ntr} more are labelled <strong>Checked against R (translation test, N of M)</strong>: their group passed a translation test against stored R metafor 5.3-4 output on simulated data, which is weaker than a recorded comparison; {nnorc} have <strong>No R counterpart</strong> (a type, constant, loader or helper of the Python package that R has nothing to compare it with); and {nv} are <strong>NOT VERIFIED against R</strong> (not yet compared with R).</li>
<li>These counts differ from <a href="match-r.html">How closely we match R</a> because they count different things; see the first paragraph of <a href="verification.html">Verification</a>.</li>
<li>Function pages: {sum(1 for n in EXPORTS if TOPIC[n])} exported functions show the full R help page that documents them ({len(RD)} help pages in all, translated for Python), with the R examples translated to Python where that translation exists.</li>
<li>{DATA_LINE} Only <a href="getting-started.html">Getting started</a> uses numbers typed on the page. The Examples pages show recorded outputs; to regenerate them you need R with the metadat package installed.</li>
</ul>"""
    body3 = """<p>metafor for Python is licensed under <strong>GPL-2.0-only</strong>. The R package metafor is by <strong>Wolfgang Viechtbauer</strong>, Copyright (C) Wolfgang Viechtbauer, also GPL (>= 2); metafor for Python is translated from it, follows its structure closely, and was modified (translated to Python) in 2026. The per-file provenance notes are in the repository. Please cite the original: Viechtbauer, W. (2010), Conducting meta-analyses in R with the metafor package, Journal of Statistical Software, 36(3), 1-48.</p>"""
    return ("# metafor-py: metafor for Python\n\n" + raw(body) + "\n## What is in this build\n\n" + raw(body2)
            + "\n## Licence and credit\n\n" + raw(body3) + "\n"
            + "```{toctree}\n:hidden:\n:maxdepth: 1\n\ngetting-started\nexamples/index\nanalyses/index\nreference/index\nverification\nplots\nfunction-map\nfeatures\ntips\nnotes/index\nrecipes\ndatasets\nhelp\nfaq\ncheat-sheet\nmatch-r\nthree-way\nlimitations\nupdates\ncredits-and-links\n```\n")


def verification() -> str:
    nm = sum(1 for n in EXPORTS if STATUS[n] == "measured")
    ntr = sum(1 for n in EXPORTS if STATUS[n] == "tr")
    nnorc = sum(1 for n in EXPORTS if STATUS[n] == "norc")
    nv = len(EXPORTS) - nm - ntr - nnorc
    members: dict[str, list[str]] = {}
    for n in EXPORTS:
        for k in ASSIGN[n][1]:
            members.setdefault(k, []).append(n)
    out = ["# Verification against R\n"]
    n_unrec = sum(1 for k in REC if unreconciled(k))
    # one example of counts that do not add up, taken from the records themselves (empty when no group has such counts)
    _ex = next((k for k in REC if unreconciled(k)), None)
    _ex_txt = (f" (for example, for the group \"{esc(REC[_ex]['label'])}\": {esc(STRUCT[_ex]['unrec'](STRUCT[_ex]['cases'], STRUCT[_ex]['passes']))})" if _ex and STRUCT[_ex].get("unrec") else "")
    n_fresh = len(FRESH)
    labcount = {x: sum(1 for k in REC if final_labels()["key"][k] == x) for x in ("measured", "matches", "partly")}
    _bylab = collections.Counter(SP.key_of_display(TIER[n]["label"]) for n in EXPORTS)
    assert sum(_bylab.values()) == len(EXPORTS) and None not in _bylab
    _shown = dict(SP.DISPLAY, tr="Checked against R (translation test, N of M)")
    _means = {"measured": "Every recorded R case matched within a recorded tolerance.",
              "mk": "As Measured, except that K unmatched cases are set aside as R numerical noise" + _MK_RULES_EXTRA + "; each is listed by id on the function's page, and no other case failed." + (_nai.RULE_SENTENCE if INTENDED_NAMES else ""),
              "norc": "R has no function or behaviour of this name to compare (a type, constant, loader or helper of the Python package); listed apart below with the kind of name.",
              "matches": "Every recorded R case matched, but no tolerance is recorded.",
              "partly": "A comparison is on record, and at least one case did not match or a part was not checked.",
              "tr": "No recorded comparison, but its group passed tests against stored R output.",
              "nv": "No comparison with R is on record yet. This does not mean it is wrong."}
    top = [f"<p>We ran the same inputs through R metafor 5.3-4 and through metafor for Python, and compared the answers. "
           f"Each of the {len(EXPORTS)} names that metafor for Python exports gets one status label from those comparisons, and the first table counts the names under each label. "
           "The second table gives the evidence, one row for each group of functions that was compared.</p>",
           '<table class="ref label-counts"><thead><tr><th>Status label</th><th>Names</th><th>What it means</th></tr></thead><tbody>'
           + "".join(f'<tr data-count="{k}"><td><span class="badge {SP.CSS[k]}">{esc(_shown[k])}</span></td><td>{_bylab[k]}</td><td>{esc(_means[k])}</td></tr>'
                     for k in ("measured", "mk", "matches", "partly", "tr", "nv", "norc") if _bylab[k])
           + f'<tr><td><strong>All exported names</strong></td><td><strong>{len(EXPORTS)}</strong></td><td></td></tr></tbody></table>']
    FOLD = '<details class="fold"><summary>{}</summary>'
    h = top + [FR.open_decision_html(), FOLD.format("Why this page and \"How closely we match R\" show different numbers") + ("<p>The two pages count different things. "
          "\"How closely we match R\" counts the 279 names that R <code>metafor</code> exports, one row each, and marks a name Done when an independent reviewer ran it against R 5.3-4 and found that it agreed (268 of 279). "
          f"This page counts the {len(EXPORTS)} names that <code>metafor</code> for Python exports, including names R does not have (classes, result types, helpers), and gives each name the weakest label that the stored test reports allow. "
          f"Those reports date from 27 November, except that {n_fresh} of the {len(REC)} groups below come from comparisons with R 5.3-4 made on 3 December 2026. All of them record results for whole groups of functions, with a case count, a tolerance and a pass count. "
          "A name can therefore be Done on \"How closely we match R\" and still read \"Partly matches R\" or \"NOT VERIFIED\" here: the reviewer's check is not written into these reports, a case in the report did not match, or the counts in the report do not add up" + _ex_txt + ". "
          "\"NOT VERIFIED\" here means that no stored report covers the name; it does not mean the name was not checked, and it does not mean it is wrong. "
          "Where the two pages differ, \"How closely we match R\" was reviewed name by name on 2 December, while this page records group-level reports dated 27 November and the comparisons of 3 December.</p>") + "</details>",
         FOLD.format("Where the numbers come from, and the tolerances") + "<p>Ground truth is real R metafor 5.3-4 (pinned commit 0031b3e). The case counts and gap text in each row are quoted from the project's overall summary notes "
         "(dated 2026-11-27), from one of its recorded test reports, or from the comparison of 3 December 2026 (there R and Python were both run again, on new or re-checked inputs, with one stated tolerance per kind of quantity); the repository holds them. The Status column is not quoted: it is derived from those records by the one rule stated below. "
         "\"Re-run\" means the suite was run again in that session; \"recorded test report only\" means the report is the only source and the project team did not run it again. "
         "Nothing was re-measured by the site generator. Each row's source lines are quoted verbatim on the reference pages of its functions.</p>",
         "<p><strong>Tolerances.</strong> Where the reports record a tolerance, the default is a relative difference of 1e-10 (about ten significant digits). Several families used looser tolerances, "
         f"{('and the records give them as: ' + esc(TOL_TEXT) + '. ') if TOL_TEXT else ''}The {esc(FRESH_TOL_TEXT)}. {esc(RTET_NOTE)} Each row shows its recorded tolerance on the line <em>Tolerance</em> in the Status column. For many groups the reports record no tolerance at all (the line then reads <em>none recorded</em>), so do not assume 1e-10 for them.</p></details>",
         "<p><strong>Reference values and the linear-algebra library (BLAS).</strong> " + esc(BLAS_NOTE.split(". ", 1)[1]) + "</p>",
         '<p id="mac-only-note"><strong>Measured on macOS arm64 only.</strong> ' + esc(MAC_ONLY_NOTE.split(". ", 1)[1]) + " The names whose label rests on these comparisons: "
         + ", ".join(MAC_ONLY_NAMES) + ". For " + " and ".join(MAC_ONLY_R21_NAMES) + " the comparison is the influence comparison of 16 December 2026: " + esc(MAC_ONLY_R21_NOTE.split(". ", 1)[1])
         + (" Since 17 December 2026 the same holds for the R-order defaults of rma_uni (every fit, rma.ls included) and of the least-squares step of glm.fit: " + esc(_E2_PATH_TEXT["rma_uni"]) + "; " + esc(_E2_PATH_TEXT["glm"])
            + ". METAFOR_MV_RLINALG=0 and METAFOR_GLM_VECLIB=0 opt out on macOS arm64; each page of a name with this notice says which paths its label rests on." if E2_MAC else "")
         + ((" " + esc(optout_limits_text())) if E2_MAC and NO_OPTOUT else "") + "</p>",
         FOLD.format("The rule that gives each status") + "<p><strong>Status column.</strong> One rule gives the status on every page of this site (this table, the reference pages, Compared with R). "
         f"{esc(SP.RULE)} A Compared with R entry that a group joins, and an entry that covers several exported names, also carries the weakest status of its members. "
         f"In this table {labcount['measured']} group(s) {'is' if labcount['measured'] == 1 else 'are'} {esc(SP.DISPLAY['measured'])}, {labcount['matches']} {'is' if labcount['matches'] == 1 else 'are'} {esc(SP.DISPLAY['matches'])} and {labcount['partly']} {'is' if labcount['partly'] == 1 else 'are'} {esc(SP.DISPLAY['partly'])}; "
         f"{n_unrec} group(s) have counts that do not agree, marked <strong>{esc(SP.NOT_RECONCILED)}</strong>: their pass counts are shown as recorded, never as a match count.</p></details>",
         "<p><strong>How to read the table.</strong> A <em>case</em> is one model or calculation run in both R and Python with the same data. A case is recorded as matching when the report says every number agreed with R. "
         "The <em>gap</em> column says what differed and by how much; "
         "for example 2e-9 is 0.000000002. Terms: tau2 is the between-study variance; QM is the test statistic for the moderators. "
         "Where R's own optimiser stops early, a larger tolerance was accepted for those cases and recorded as an override. "
         "Plot results come from the plot test report and were not re-run by this site.</p>",
         FOLD.format("Terms used in the table (rtol, override, nlminb, ...)") + "<p><strong>Terms used below.</strong> <em>rtol</em> is a relative tolerance (how large a relative difference still counts as a match). An <em>override</em> is a larger tolerance accepted for one named case. "
         "<em>nlminb</em>, <em>BFGS</em> and <em>ucminf</em> are optimisers (routines that search for the best-fitting parameter values); R's default one, nlminb, is translated in Python (used by default in rma_mv and in location-scale models; selmodel can use it), so only some older records mention a different optimiser. "
         "<em>arm64 fused multiply-add</em> is a CPU instruction on Apple-silicon Macs that rounds a multiplication and an addition together, which changes the last digits. "
         "<em>mpmath</em> is a Python library that computes with 40 or more digits, used as a precise check.</p></details>",
         FOLD.format("How the names split between recorded comparisons, translation tests and no record") + f"<p>Of the {len(EXPORTS)} exported names, <strong>{nm}</strong> have a recorded comparison with R (a group result), "
         f"<strong>{ntr}</strong> are labelled Checked against R (translation test, N of M), and <strong>{nv}</strong> are <strong>NOT VERIFIED against R</strong>. "
         "The translation tests are not rows of this table: they were run once for this documentation build (each test compares Python with a stored R metafor 5.3-4 output file on simulated data), and the list near the end of this page names them. NOT VERIFIED means not yet compared with R: it does not mean wrong, it means there is no evidence either way yet. "
         "Check the list at the bottom of this page before relying on those names.</p></details>",
         '<div class="table-scroll"><table class="ref prose-table vtab"><thead><tr><th>Group</th><th>Status</th><th>R cases</th><th>Python result</th><th>Unmatched, measured gap</th><th>Source</th></tr></thead><tbody>']
    for k, r in REC.items():
        names = members.get(k, [])
        fn_only = [n for n in names if not inspect.isclass(getattr(mp, n))]
        names = fn_only or names
        shown = ", ".join(names[:8]) + (", ..." if len(names) > 8 else "")
        fk = final_labels()["key"][k]
        why = "; ".join(x for x in REC_STATUS[k][1] if not x.startswith(SP.NOT_RECONCILED))
        wd = final_labels()["why"][k]
        _parts = (["the pass count and the R case count do not agree, so the counts are not a match count (see the Python result column)"] if unreconciled(k) else []) + ([why] if why else []) + ([f"the label is the weaker one of a group or entry that shares an exported name with this group ({'; '.join(wd)})"] if wd else [])
        _own_k = len(FRESH.get(k, {}).get("set_aside") or []) if fk == "measured" else 0
        _all_k = len(final_labels()["set_aside"][k]) if fk == "measured" else 0     # the label of the names of this group: the same on every page
        stat = (f'<span class="badge {SP.CSS[fk]}">{esc(SP.mk_label(_all_k) if _all_k else SP.DISPLAY[fk])}</span><br><span class="small tol">Tolerance: {esc(tol_show(k))}</span>'
                + (f'<br><span class="small">Of the cases set aside, {_all_k - _own_k} belong{"s" if _all_k - _own_k == 1 else ""} to another group of the same name.</span>' if _all_k > _own_k else "")
                + (f'<br><span class="small">{esc(_cap_first("; ".join(_parts)))}.</span>' if fk != "measured" and _parts else ""))
        h.append(f'<tr id="{esc(k)}" data-label="{fk}"><td><strong>{esc(r["label"])}</strong><br><span class="small">{esc(shown)}</span></td><td>{stat}</td><td>{esc(r["rc"])}</td>'
                 f'<td>{esc(py_display(k))}' + (f'<br><strong>{esc(unreconciled(k))}</strong>' if unreconciled(k) else '') + (f'<br><span class="small">{esc(FRESH[k]["postfix"])}</span>' if FRESH.get(k, {}).get("postfix") else '') + f'</td><td>{esc(r["gap"]) if r["gap"] else "none recorded"}</td><td><span class="small">{esc(file_tags(r))}</span></td></tr>')
    h.append("</tbody></table></div>")
    out.append(raw("\n".join(h)))
    guide_pages.THREE_WAY_EXTRA.append(cross_table_html().replace("## Compared with Julia", "## 9. Evidence groups: the Python record beside the Julia record", 1))
    nvn = [n for n in EXPORTS if STATUS[n] == "nv" and not inspect.isclass(getattr(mp, n))]
    trn = [n for n in EXPORTS if STATUS[n] == "tr"]
    out.append("## Checked in a translation test\n")
    out.append(raw("<p>These names have no recorded comparison report, but their group passed a translation test: each test compares the Python result with a stored "
                   "R metafor 5.3-4 output file on simulated data, and no test failed. The label gives N of M tests passed for the whole group. One test can compare many values, so these are test counts, not R case counts, and no tolerance is recorded.</p>"
                   '<table class="ref"><thead><tr><th>Group</th><th>Status</th><th>Names</th></tr></thead><tbody>'
                   + "".join(f'<tr id="tr-{esc(k)}"><td><code>{esc(k)}</code></td><td>{tier_badge(g["names"][0])}</td><td>'
                             + ", ".join(f'<a href="reference/{_stems[n]}.html"><code>{esc(n)}</code></a>' for n in g["names"] if n in EXPORTS) + "</td></tr>"
                             for k, g in TR_GROUPS.items() if k in TR_OK)
                   + "</tbody></table>"
                   + "<p>Groups whose translation test had a failure, or did not run, stay NOT VERIFIED: "
                   + "; ".join(f'<code>{esc(k)}</code> ({g["passes"]} of {g["cases"]} passed, {g["fail"]} failed)' if g["cases"] else f"<code>{esc(k)}</code> (not run)"
                               for k, g in TR_GROUPS.items() if k not in TR_OK)
                   + "".join(f'; <code>{esc(m)}</code> (the test did not run)' for m in TR_NOT_RUN) + ".</p>"))
    _norc = [n for n in EXPORTS if STATUS[n] == "norc"]
    assert set(_norc) <= set(NORC_KIND), sorted(set(_norc) - set(NORC_KIND))     # every name given the label has its one line (a line for a name that has since gained a record is not used)
    if _norc:
        out.append("## Names with no R counterpart\n")
    if _norc:
        out.append(raw(f'<p>These {len(_norc)} names have <strong>No R counterpart</strong>: R metafor has no function or behaviour of this name to compare with, and no record compares them. '
                   "This is not a weaker form of NOT VERIFIED. A name that has any R function or R behaviour to compare, or that any record covers, keeps the label of its record "
                   "and is never listed here. Each line says what kind of name it is.</p>"
                   '<table class="ref" id="no-r-counterpart"><thead><tr><th>Name</th><th>What kind of name it is</th></tr></thead><tbody>'
                   + "".join(f'<tr><td><a href="reference/{_stems[n]}.html"><code>{esc(n)}</code></a></td><td>{esc(NORC_KIND[n])}</td></tr>' for n in _norc)
                   + "</tbody></table>"))
    out.append("## Exported names with no R comparison on record\n")
    out.append(raw('<p>These functions are <strong>NOT VERIFIED against R</strong> (not yet compared with R in the recorded test reports). Data types (containers) are listed on the Reference page under Data types.</p>'
                   f'<p class="note"><strong>Fit statistics.</strong> {esc(extra_pages.FIT_STORY)}</p>'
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
        return ("Called with one rma_uni fit and draw=False: returned a dictionary of plot data." if type(v).__name__ == "PlotData"
                else f"Called with one rma_uni fit and draw=False: returned <code>{esc(type(v).__name__)}</code>.")
    except Exception as e:
        first = str(e).splitlines()[0] if str(e) else ""
        env_note = (" The default call asks for the simulated envelope (envelope=True, as in R), which is not implemented, so the default call fails; "
                    "the recorded comparison with R used envelope=False only." if "envelope" in first else "")
        if type(e).__name__ == "NotImplementedInPort":
            return f"Called with one rma_uni fit, draw=False and no other option: the call fails, because a default setting asks for something not implemented in Python. Message: {esc(first)}{env_note}"
        note = env_note or " (needs other arguments or input not built here)"
        return f"Called with one rma_uni fit and draw=False: error, <code>{esc(type(e).__name__ + ': ' + first)}</code>.{note}"


def plot_rnames(n: str) -> str:
    """R counterparts of a plot function; an R method that has no comparison of its own on record (forest.default) is marked as on Compared with R."""
    out = []
    for r in NAMEMAP[n]["r_names"]:
        if r == "forest.default":
            out.append(esc(r) + ' <span class="small">(done by <code>forest</code> when it is given a vector of estimates; the group record has no separate '
                       'forest.default comparison; see <a href="compared-with-r.html#c-forest-default">Compared with R</a>)</span>')
        else:
            out.append(esc(r))
    return ", ".join(out)


def plots(env) -> str:
    fit = mp.rma_uni(np.array([-0.5, -0.9, -1.2, -0.3, -0.7, -0.4]), np.array([0.05, 0.08, 0.1, 0.06, 0.04, 0.07]), method="REML")
    import plots_pages
    out = ["# Plots\n", raw(plots_pages.gallery_html()), "## Status of each plot function\n"]
    _nall, _n3 = plots_pages.figure_count()
    h = ["<p>Two separate questions apply to every plot function. (1) Does the recorded graphics-call trace match R's? The plot test report records this, but no tolerance is recorded for the plot groups (each row on the <a href=\"verification.html\">Verification</a> page shows <em>Tolerance: none recorded</em>), so do not assume 1e-10; "
         "the measured gaps for plot groups are listed on the Verification page. These are matches of recorded trace data, not of figures. (2) Does the function draw a figure here? That depends on the renderer. "
         f"The {plots_pages._num(_nall)} figures in the gallery above were drawn by the scripts on each plot page"
         + (f", {plots_pages._num(_n3)} of them in Python and R and {plots_pages._num(_nall - _n3)} in R only" if _n3 != _nall else ", in Python and R")
         + ", and the figures were looked at side by side. "
         "Rendering is a re-draw and not a pixel copy of R. The differences found are listed on each plot page. The smoke calls below used <code>draw=False</code>, which returns the plot data without drawing; "
         "<code>draw=True</code> was not called by this table.</p>",
         "<p>Known drawing differences from R are listed on the plot pages: the profile plot has no connecting line, the default four-panel plot has a label overlap in its forest panel, "
         "and the radial plot has more empty space than R's. The gallery figures were looked at, not tested.</p>",
         '<table class="ref"><thead><tr><th>Function</th><th>Status</th><th>R counterpart</th><th>Trace comparison with R (plot test report)</th><th>Smoke call in this build</th></tr></thead><tbody>']
    for n in PLOT_NAMES:
        keys = ASSIGN[n][1]
        if keys:
            r = REC[keys[0]]
            res = f'<a href="verification.html#{esc(keys[0])}">{esc(r["py"])}</a> (R cases: {esc(r["rc"])})'
        else:
            res = "NOT VERIFIED against R"
        sm = smoke(n, fit) if n in SMOKE else "Not called here (needs inputs this page does not build)."
        h.append(f'<tr data-name="{esc(n)}"><td><a href="reference/{_stems[n]}.html"><code>{esc(n)}</code></a></td><td>{tier_badge(n)}</td><td>{plot_rnames(n)}</td><td>{res}</td><td>{sm}</td></tr>')
    h.append("</tbody></table>")
    h.append("<p>Not covered by the recorded plot comparison: qqnorm envelope=TRUE and gosh random subsets (R RNG); funnel of trimfill, selmodel and rma.ls objects; "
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
# Wording corrections to the spec text, checked against each spec's own table (no number is changed; each old phrase must be present).
EX_TEXT_FIX = {
    ("escalc-smd-normand", "notes"): [(
        "differences of this size are at the 15 significant digits of the reference values.",
        "the largest relative difference in any full-precision row of the table is 1.99e-12 (Python; Julia 1.99e-12), in the per-study p-values, which is agreement to about 12 significant digits. "
        "The two prediction-interval rows are compared with R's printed text (4 decimals) and differ by up to 1.70e-5 relative, which is that rounding.")],
    ("leave1out-bcg", "notes"): [(
        "Python 4.26e-13, Julia 4.26e-13, both in Q (values near 150).",
        "Python 4.26e-13, in the Q row of the cluster=alloc table (Q from 28.3 to 135.6; Python's largest difference in the Q row of the main table is 3.98e-13); "
        "Julia 4.26e-13, in the Q row of the main table (Q from 68.0 to 152.2).")],
    ("rma-moderators-bcg", "r_source"): [(
        "Every row uses the printed text of the R output (4 decimal places; 2 for I2, H2 and R2)",
        "Every row except the three coefficient estimates and tau2 uses the printed text of the R output (4 decimals; 2 for I2, H2 and R2)"),
        ("The column the R 5.0-1 cross-check holds", "The column 'R 5.0-1 cross-check (live run)' holds")],
    ("regtest-ranktest-bcg", "notes"): [(
        "regtest and ranktest return a dict-like object (Python)",
        "regtest and ranktest return a result object in Python, whose fields can be read either as rt.zval or as rt[\"zval\"] (both are used on this site),")],
}
for (_i, _fld), _subs in EX_TEXT_FIX.items():
    for _a, _b in _subs:
        if _a not in EXAMPLES[_i][_fld]:
            raise SystemExit(f"EX_TEXT_FIX: {_i}.{_fld} no longer contains {_a!r}")
        EXAMPLES[_i][_fld] = EXAMPLES[_i][_fld].replace(_a, _b)
# This site shows Python and R only: the spec fields that also describe the Julia run are replaced by their Python-site text.
for (_i, _fld), _v in SPT.EX_PY_FIELDS.items():
    if _fld not in EXAMPLES[_i]:
        raise SystemExit(f"single_port_text.EX_PY_FIELDS: {_i} has no field {_fld!r}")
    EXAMPLES[_i][_fld] = _v
# The data-identity caveat the other examples list; for escalc-rr it is a note (the 26 yi/vi values are the only evidence that the data agree).
EX_DATA_NOTE = {"escalc-rr-bcg": ("Data identity: the page code loads dat.bcg from your own metadat export. That this copy is the one behind the stored 5.3-4 reference output "
                                  "rests on the agreement of all 26 yi and vi values; the two copies were not compared row by row. No R call was made for this page.")}
# The caveats this page's own Source text states are listed as NOT VERIFIED, as on the sibling pages, so the same rule gives the same label.
EX_NV_ADD = {"escalc-rr-bcg": [
    "A fresh run of R metafor 5.3-4 for this page: no R call was made here (the installed R has metafor 5.0-1), so the R column is the stored 5.3-4 reference output, not a re-run.",
    "That the CSV export used here (from your own metadat) is identical to the data behind the 5.3-4 reference output, beyond the agreement of all 26 yi and vi values; the two copies were not compared row by row."]}
for _i, _items in EX_NV_ADD.items():
    for _x in _items:
        assert ("5.3-4" in EXAMPLES[_i]["r_source"] + EXAMPLES[_i]["r_live"]), _i
    EXAMPLES[_i]["not_verified"] = list(EXAMPLES[_i]["not_verified"]) + _items
EX_COL = {"r_precision": "R precision", "rel_diff_python": "relative diff (Python vs R)", "rel_diff_julia": "relative diff (Julia vs R)",
          "r_5_0_1_live": "R 5.0-1 cross-check (live run)", "max_rel_diff_python": "largest relative diff over studies (Python vs R)",
          "max_rel_diff_julia": "largest relative diff over studies (Julia vs R)", "note": "Note"}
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
        reasons.append(f"{n_na} of the {len(comp)} rows are NA in R and Python, so no number was compared there")
    if d["not_verified"]:
        reasons.append(f"the page lists {len(d['not_verified'])} item(s) under NOT VERIFIED (end of the page)")
    return ("partly measured" if reasons else "measured"), reasons      # spec vocabulary; shown as 'example: partly compared' / 'example: fully compared'


EX_POLICY = {i: example_policy(d) for i, d in EXAMPLES.items()}
for _i, (_st, _rs) in EX_POLICY.items():
    if EXAMPLES[_i]["status"] != _st:
        if _st == "measured":       # the site never shows a stronger label than the spec gives
            raise SystemExit(f"{_i}: spec status {EXAMPLES[_i]['status']!r} differs from the status the rows give ({_st!r}: {_rs})")
        EXAMPLES[_i]["status"] = _st
GPL_NOTICE = ('<p class="note">metafor for Python is translated from R metafor by <strong>Wolfgang Viechtbauer</strong> (metafor 5.3-4, '
              "Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results above are the "
              "ground truth; no dataset rows are shown, only results.</p>")


def example_badge(status: str) -> str:
    if status == "measured":
        return '<span class="badge ok">example: fully compared</span>'
    return '<span class="badge partial">example: partly compared</span>'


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
        "The prediction interval (pi), the range where a new trial's true effect is expected to fall, is 0.1546 to 1.5490; it includes 1, and its upper limit 1.5490 means the interval includes effects up to about 55% higher risk, so in a new setting the true effect could range from strongly protective (about 85% fewer cases at 0.1546) to possibly harmful. The average (0.4894) hides a wide range of true effects, as the high I^2 above already shows. "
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


def example_page(i: str, evidence: bool = False) -> str:
    d = EXAMPLES[i]
    comp = d["comparison"]
    extra = [k for k in comp[0] if k not in ("quantity", "r", "python", "julia", "abs_diff_python", "abs_diff_julia", "r_provenance") and "julia" not in k]
    head = ["Quantity", "Python", "R", "abs diff (Python vs R)", "R provenance"] + [EX_COL.get(k, k.replace("_", " ")) for k in extra]
    rows = []
    for c in comp:
        na = _all_na(c["r"]) and _all_na(c["python"])
        cells = [f"<code>{esc(c['quantity'])}</code>" + (" <em>(NA in R and Python; no numeric comparison)</em>" if na else ""),
                 num(c["python"]), num(c["r"]), sci(c["abs_diff_python"]), esc(prov_text(c["r_provenance"]))]
        for k in extra:
            v = c.get(k)
            cells.append(sci(v) if k.startswith(("rel_", "max_rel")) else (num(v) if isinstance(v, (int, float)) else esc(v if v is not None else "")))
        rows.append("<tr>" + "".join(f"<td>{x}</td>" for x in cells) + "</tr>")
    mx = max(c["abs_diff_python"] for c in comp if isinstance(c["abs_diff_python"], (int, float)))
    nv = d["not_verified"]
    n_na = sum(1 for c in comp if _all_na(c["r"]) and _all_na(c["python"]))
    cmp_txt = (f"{len(comp)} compared quantities" if not n_na else
               f"{len(comp)} rows, {len(comp) - n_na} numeric comparisons ({n_na} row{'s' if n_na > 1 else ''} NA in R and Python, so no number was compared)")
    nv_html = ('<ul>' + "".join(f"<li>{esc(x)}</li>" for x in nv) + "</ul>") if nv else "<p>Nothing in this example is listed as NOT VERIFIED.</p>"
    _rt = [c["quantity"] for c in comp if "printed text" in str(c.get("r_provenance", ""))]
    rnd = (f" The rows compared with R's printed, rounded text ({', '.join(q.split(' (')[0] for q in _rt)}) agree only to that rounding; the other rows are full precision." if _rt and mx > 1e-6 else "")
    st_, why_ = EX_POLICY[i]
    why_html = ("" if not why_ else '<div class="notice"><p><strong>Why partly compared.</strong></p><ul>' + "".join(f"<li>{esc(x)}.</li>" for x in why_) + "</ul></div>")
    live_html = ('<p class="note"><strong>R versions.</strong> This page names R metafor 5.3-4 as the reference. ' + esc(d["r_live"]) + " "
                 "This status applies to this worked example only; it is not the status of the function's whole group on the Verification page.</p>")
    _crumb = (f'<p class="crumb"><a href="../index.html">R checks</a> / {esc(d["title"])}</p>\n<p>This page is for readers who want to see how closely the numbers of the worked example '
              f'<a href="../../examples/{i}.html">{esc(d["title"])}</a> match R <code>metafor</code> 5.3-4. The lesson shows only the Python code and output. '
              f'<a href="../../examples/{i}.html">Back to the lesson</a>.</p>' if evidence else '<p class="crumb"><a href="index.html">Examples</a></p>')
    top = (f'{_crumb}\n<p>{example_badge(st_)} '
           f'<span class="small">{cmp_txt}; largest absolute difference, Python vs R: {mx:.2e}.{rnd}</span></p>\n{why_html}\n{live_html}\n'
           f'<p>{esc(d["intro"])}</p>\n<p><strong>R function call:</strong> <code>{esc(d["r_functions"])}</code></p>\n'
           f'<h2>Data access</h2>\n<p>{esc(d["data_access"])}</p>')
    sec = lambda h, t, c="code": f'<h2>{h}</h2>\n<pre class="{c}">{esc(t)}</pre>'   # noqa: E731
    if i in EX_READ:
        for needle in EX_READ[i][1]:
            assert needle in d["python_output"], f"{i}: reading quotes {needle!r}, not in the Python output"
    reading = (f'<h2>Reading this</h2>\n<p>{EX_READ[i][0].replace("@N@", str(len(comp))).replace("@MX@", f"{mx:.2e}")}</p>' if i in EX_READ else "")
    terms = ('<p class="small"><strong>NOT VERIFIED</strong> (the items in this section) means we could not compare that item with R\'s answer, so treat it as unchecked, not as wrong.</p>')
    # Python first, R in the second tab; the R console output is not repeated (the compared numbers below are the evidence)
    body = "\n".join([top, "<h2>Code</h2>\n" + guide_pages.tab_block({"py": d["python_code"], "r": d["r_code"]}, f"tabs-ex-{i}", "Code in Python and R"),
                       sec("Output: Python", d["python_output"], "out") + reading,
                       f"<h2>{esc(r_ref_heading(comp))}</h2>\n<p>The provenance column says where each R value comes from. "
                       "Differences are absolute, computed as |value - R|.</p>\n"
                       '<table class="ref"><thead><tr>' + "".join(f"<th>{esc(h)}</th>" for h in head) + "</tr></thead><tbody>\n"
                       + "\n".join(rows) + "\n</tbody></table>",
                       f'<h2>Source</h2>\n<p>{esc(d["r_source"])}</p>' + (f'\n<p class="note">{esc(EX_DATA_NOTE[i])}</p>' if i in EX_DATA_NOTE else ""),
                       f'<h2 id="not-verified">NOT VERIFIED</h2>\n{terms}{nv_html}',
                       f'<h2>Notes</h2>\n<p>{esc(d["notes"])}</p>',
                       f'<h2>Licence and credit</h2>\n{GPL_NOTICE}'])
    return (f"# Numbers checked against R: {d['title']}\n\n" if evidence else f"# {d['title']}\n\n") + raw(body) + "\n"


EX_R_TOPICS = {   # example -> [(function, R help topic)]: Wolfgang Viechtbauer's reference pages
    "escalc-rr-bcg": [("escalc", "escalc")],
    "rma-reml-confint-predict-bcg": [("rma", "rma.uni"), ("confint", "confint.rma"), ("predict", "predict.rma")],
    "rma-moderators-bcg": [("rma", "rma.uni"), ("anova", "anova.rma"), ("predict", "predict.rma")],
    "escalc-smd-normand": [("escalc", "escalc"), ("rma", "rma.uni"), ("predict", "predict.rma")],
    "leave1out-bcg": [("leave1out", "leave1out")],
    "regtest-ranktest-bcg": [("regtest", "regtest"), ("ranktest", "ranktest")],
}
EX_DATA = {"escalc-rr-bcg": "dat.bcg", "rma-reml-confint-predict-bcg": "dat.bcg", "rma-moderators-bcg": "dat.bcg", "escalc-smd-normand": "dat.normand1999",
           "leave1out-bcg": "dat.bcg", "regtest-ranktest-bcg": "dat.bcg"}
_EX_READ_DROP = re.compile(r"compared quantit|comparison table|R printed|rounding|the languages|\bR\b(?![\^2])")


def example_numbers(i: str) -> tuple[int, float, int]:
    """(rows compared, largest absolute difference from R, rows above 1e-6) from the example's own comparison rows."""
    vals = [c["abs_diff_python"] for c in EXAMPLES[i]["comparison"] if isinstance(c["abs_diff_python"], (int, float))]
    return len(vals), max(vals, default=0.0), sum(1 for v in vals if v > 1e-6)


def example_lesson(i: str) -> str:
    """A worked example as a Python-only lesson: code on the bundled data, the printed output, how to read it. The comparison with R is on r-check/examples/<i>."""
    d = EXAMPLES[i]
    code = (HERE / "outputs" / f"examples-{i}.py").read_text(encoding="utf-8").rstrip("\n")
    outp = (HERE / "outputs" / f"examples-{i}.txt").read_text(encoding="utf-8").strip("\n")
    n, mx, bad = example_numbers(i)
    st_, _ = EX_POLICY[i]
    if st_ == "measured":
        badge = f"Checked against R metafor 5.3-4: {n} quantities, largest difference {sci(mx)}. [Details](../r-check/examples/{i}.md)"
    else:
        badge = (f"Partly checked against R metafor 5.3-4: {n} quantities, largest difference {sci(mx)}; the [details page](../r-check/examples/{i}.md) says what was not compared.")
    read = EX_READ[i][0].replace("@N@", str(n)).replace("@MX@", f"{mx:.2e}")
    for needle in EX_READ[i][1]:
        assert needle in outp, f"{i}: reading quotes {needle!r}, not in the printed output"
    read = " ".join(x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z<])", re.sub(r"</?code>", "`", read)) if not _EX_READ_DROP.search(x))
    links = "; ".join(f"[`{fn}`]({R_REF_PAGE.format(rd=t)})" for fn, t in EX_R_TOPICS[i])
    intro = re.sub(r"\s+", " ", d["intro"]).strip()
    body = (f"# {d['title']}\n\n" + raw(f'<p class="crumb"><a href="index.html">Examples</a> / {esc(d["title"])}</p>') + f"\n{badge}\n\n"
            f"## Description\n\n{intro}\n\nThe data set `{EX_DATA[i]}` ships with metafor for Python: `load_dataset(\"{EX_DATA[i]}\")` reads it by name. No data rows are printed here, only results.\n\n"
            f"## Code\n\n```python\n{code}\n```\n\n## Output\n\nWhat the code prints:\n\n```text\n{outp}\n```\n\n"
            f"## How to read this\n\n{read}\n\nWolfgang Viechtbauer's reference pages for the functions used here: {links}.\n\n"
            "## Licence and credit\n\n" + guide_pages.raw(guide_pages.GPL) + "\n")
    guide_pages.CHECKS[f"examples/{i}"] = {"title": f"Numbers checked against R: {d['title']}", "name": i, "sec": "examples", "short": d["title"], "md": "", "n": n, "big": mx, "bad": bad,
                                            "path": f"r-check/examples/{i}.md"}
    return body


def examples_lesson_index() -> str:
    items = []
    for i in EX_ORDER:
        d = EXAMPLES[i]
        n, mx, bad = example_numbers(i)
        first = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", d["intro"]).strip())[0]
        items.append(f'<tr><td><a href="{i}.html">{esc(d["title"])}</a></td><td>{esc(first)}</td>'
                     f'<td class="small">{n} quantities checked against R; <a href="../r-check/examples/{i}.html">details</a></td></tr>')
    body = ("<p>Each example shows the Python code, what it prints, and a plain note on how to read the numbers. The data sets ship with metafor for Python, so every snippet runs as it stands. "
            "The comparison with R <code>metafor</code> 5.3-4 for each example is on its own page, linked in the last column.</p>"
            "<p><strong>New to metafor?</strong> Start with the random-effects (REML) example, then the meta-regression.</p>"
            '<table class="ref aidx"><thead><tr><th>Example</th><th>What it shows</th><th>Check against R</th></tr></thead><tbody>\n' + "\n".join(items) + "</tbody></table>"
            + guide_pages.GPL)
    return ("# Examples\n\n" + raw(body) + "\n```{toctree}\n:hidden:\n:maxdepth: 1\n\n" + "\n".join(EX_ORDER) + "\n```\n")


def examples_index_evidence() -> str:
    t = examples_index()
    t = t.replace("# Examples\n", "# Numbers checked against R: the worked examples\n\n[Back to the worked examples](../../examples/index.md)\n", 1)
    return re.sub(r"\n```\{toctree\}.*", "\n", t, flags=re.S)


def examples_index() -> str:
    items = []
    for i in EX_ORDER:
        d = EXAMPLES[i]
        st_, why_ = EX_POLICY[i]
        items.append(f'<tr><td><a href="{i}.html">{esc(d["title"])}</a></td><td><code>{esc(d["r_functions"].split("; ")[0])}</code></td>'
                     f'<td>{example_badge(st_)}</td><td class="small">{esc("; ".join(why_)) if why_ else "no reason recorded"}</td></tr>')
    n_live = sum(1 for d in EXAMPLES.values() if d["r_live_version"])
    body = ("<p>Each example shows the Python code and its real output, the R code in a second tab, and a table of the compared numbers and their "
            "absolute differences from R. Each table lists where each R number came from (its provenance, for example a saved reference file). We do not ship the datasets: the code loads them from your own R installation, "
            "and only results are shown. Each page has a <strong>Reading this</strong> section that says in plain words what the numbers mean.</p>"
            "<p><strong>New to metafor?</strong> Start with the random-effects (REML) example, then the meta-regression.</p>"
            "<p>These example labels describe one worked example only. They are not function status labels (Measured, Matches R, tolerance not recorded, Partly matches R and NOT VERIFIED against R, which come from the one rule on the Verification page). "
            "<strong>example: fully compared</strong> = every row compares with 5.3-4 reference output at full precision, no row is NA, and the page lists nothing under NOT VERIFIED. <strong>example: partly compared</strong> = the compared numbers agree to the sizes shown, but at least one of those conditions fails; the Reasons column and the top of each page say exactly which (for example R values only at R's printed rounding, a row with no number, or items listed as NOT VERIFIED). "
            "<strong>NOT VERIFIED</strong> means we could not compare that item with R's answer, so treat it as unchecked, not as wrong. "
            f"<strong>R versions.</strong> All {len(EXAMPLES)} pages name R metafor 5.3-4 as the reference, but the R code was run live (only in R metafor 5.0-1) on {n_live} of them and not run at all on the other {len(EXAMPLES) - n_live}; the compared R numbers are stored 5.3-4 reference output. Each page says which.</p>"
            '<table class="ref"><thead><tr><th>Example</th><th>R call</th><th>Status</th><th>Reasons</th></tr></thead><tbody>\n' + "\n".join(items) + "</tbody></table>"
            + GPL_NOTICE)
    return ("# Examples\n\n" + raw(body) + "\n```{toctree}\n:hidden:\n:maxdepth: 1\n\n" + "\n".join(EX_ORDER) + "\n```\n")



CONF = '''# Generated by docs-port/gen.py. Do not edit.
from pathlib import Path
project = "metafor-py"
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
extensions = ["myst_parser", "site_hooks"]
source_suffix = {".md": "markdown"}
master_doc = "index"
exclude_patterns = ["_build"]
html_theme = "pydata_like"
html_theme_path = [str(Path(__file__).resolve().parent.parent / "_theme")]
html_static_path = [str(Path(__file__).resolve().parent.parent / "assets")]
html_css_files = ["site.css", "extra.css", "plots.css", "guide.css"]
# math in the help-page text ($...$ and \\(...\\)) is typeset by MathJax
html_js_files = ["mathjax-config.js", ("https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js", {"defer": "defer", "id": "MathJax-script"})]
html_context = {"build_date": "@DATE@", "dataset_line": "@DATALINE@"}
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


def add_r_lines(SRC: Path) -> None:
    """One line under the title of the front pages that points to R's own pages (the R function pages, the metadat data sets)."""
    lines = {
        "reference/index.md": f"R's own list of the functions: [wviechtb.github.io/metafor]({R_REF_INDEX}).",
        "getting-started.md": f"In R: [`rma.uni`]({R_REF_PAGE.format(rd='rma.uni')}) is the model-fitting function used here, and the metafor project has [worked analyses](https://www.metafor-project.org/doku.php/analyses).",
        "features.md": f"R's own list of the functions: [wviechtb.github.io/metafor]({R_REF_INDEX}).",
        "cheat-sheet.md": f"R's own list of the functions: [wviechtb.github.io/metafor]({R_REF_INDEX}).",
        "function-map.md": f"R's own list of the functions: [wviechtb.github.io/metafor]({R_REF_INDEX}).",
        "datasets.md": "The data sets come from the R package [metadat](https://wviechtb.github.io/metadat/); each one has a page there (linked in the table below).",
    }
    for rel, text in lines.items():
        f = SRC / rel
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        head, sep, rest = t.partition("\n")
        assert head.startswith("# "), rel
        m = re.match(r"\n*(```\{raw\} html\n<p class=\"crumb\">.*?\n```\n)", rest, re.S)
        if m:
            head, rest = head + "\n\n" + m.group(1), rest[m.end():]
        f.write_text(head + "\n\n" + text + "\n\n" + rest.lstrip("\n"), encoding="utf-8")


def main():
    if SRC.exists():
        shutil.rmtree(SRC)
    SRC.mkdir(parents=True)
    env = env_stamp()
    for n in EXPORTS:
        ref_page(n)
    for t in RD:
        write(REF / "topics" / f"{t}.md", topic_page(t))
    ref_index()
    write(SRC / "index.md", home(env))
    write(SRC / "getting-started.md", getting_started(env))
    write(SRC / "verification.md", verification())
    import plots_pages  # gallery and one page per plot (docs-port/plots_pages.py)
    _ptoc = plots_pages.build(SRC, HERE, _stems)
    write(SRC / "plots.md", plots(env) + "\n" + _ptoc + guide_pages.wave_plots_md())
    (HERE / "assets" / "plots.css").write_text(plots_pages.CSS, encoding="utf-8")
    # guide_pages (imported at the top): analysis examples, function map, features, tips, cheat sheet, mirrored pages
    guide_pages.REF_STEMS = _stems
    guide_pages.R_REFERENCE_OF = lambda r: ((links_data()["by_r_name"].get(r) or {}).get("r") or {}).get("reference") or ""
    guide_pages.THREE_WAY_EXTRA.insert(0, function_table_md())
    guide_pages.build(write, SRC, HERE)
    write(SRC / "limitations.md", limitations())
    write(SRC / "examples" / "index.md", examples_lesson_index())
    for _i in EX_ORDER:
        write(SRC / "examples" / f"{_i}.md", example_lesson(_i))
        write(SRC / "r-check" / "examples" / f"{_i}.md", example_page(_i, evidence=True))
    write(SRC / "r-check" / "examples" / "index.md", examples_index_evidence())
    guide_pages.CHECKS["examples/index"] = {"title": "Numbers checked against R: the worked examples", "name": "index", "sec": "examples", "short": "All worked examples (summary table)", "md": "",
                                            "n": 0, "big": 0.0, "bad": 0, "path": "r-check/examples/index.md", "no_numbers": True}
    write(SRC / "r-check" / "index.md", guide_pages.rcheck_index_md())
    import extra_pages  # base-functions and compared-with-r pages (docs-port/extra_pages.py)
    extra_pages.build(write, SRC, HERE, EXPORTS, _stems, NAMEMAP, PKG)
    write(SRC / "news.md", news(env))
    add_r_lines(SRC)
    write(SRC / "conf.py", CONF.replace("@DATE@", env["date"]).replace("@DATALINE@", DATA_LINE))
    (HERE / "_build").mkdir(exist_ok=True)
    (HERE / "_build" / "evidence-by-name.json").write_text(json.dumps(EVB, indent=1), encoding="utf-8")
    (HERE / "_build" / "ref-example-codes.json").write_text(json.dumps(REF_CODES, indent=1, sort_keys=True), encoding="utf-8")
    print(f"reference example outputs: {REF_OUT_STATS['labelled']} labelled by call, {REF_OUT_STATS['plain']} shown whole, {REF_OUT_STATS['folded']} folded (more than {REF_FOLD_AT} lines)")
    nm = sum(1 for n in EXPORTS if STATUS[n] == "measured")
    ntr = sum(1 for n in EXPORTS if STATUS[n] == "tr")
    nnorc = sum(1 for n in EXPORTS if STATUS[n] == "norc")
    print(f"exports={len(EXPORTS)} measured={nm} translation_test={ntr} no_r_counterpart={nnorc} not_verified={len(EXPORTS) - nm - ntr - nnorc} records={len(REC)} "
          f"topics={len(RD)} functions_with_topic={sum(1 for n in EXPORTS if TOPIC[n])} without_topic={sum(1 for n in EXPORTS if not TOPIC[n])}")


if __name__ == "__main__":
    main()
