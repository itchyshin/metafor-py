# SPDX-License-Identifier: GPL-2.0-or-later
"""Printed text of emmprep() / emmeans() results against R (metafor 5.3-4 + emmeans 2.0.3).

Every expectation is produced by one live Rscript call when the tests run (``capture.output(print(x))`` of the emmeans
object); the tests skip when Rscript, the 5.3-4 library or emmeans is not available.  The Python text is compared line
by line, exactly (no whitespace normalisation); errors are compared by message.

Covered: the grid (show/str and summary), emmeans (link / response, level, averaged-over and transformation notes),
pairs / contrast (all methods that are implemented, adjustments, confidence limits, response scale, the (nothing) row),
test (null, joint), joint_tests, regrid, and the error messages of bad contrast methods, adjustments and variables.
Messages that R sends to stderr (the 'NOTE: Results may be misleading' line, adjust-changed notes) are not part of the
printed text."""
import json
import os
import shutil
import subprocess
import warnings

import numpy as np
import pytest

import metafor as mf

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")

DATA = {
    "D": {"yi": [0.12, -0.31, 0.45, 0.08, 0.27, -0.05, 0.62, 0.19, 0.33, -0.12, 0.51, 0.02],
          "vi": [0.04, 0.025, 0.06, 0.015, 0.032, 0.048, 0.071, 0.02, 0.055, 0.036, 0.044, 0.028],
          "x1": [1.2, 0.4, 2.1, 0.9, 1.6, 0.2, 2.5, 1.1, 1.9, 0.6, 2.2, 0.8],
          "x2": [0.5, 1.5, 0.2, 1.1, 0.9, 1.8, 0.3, 1.4, 0.7, 1.0, 1.6, 0.4],
          "g": ["a", "b", "c"] * 4, "h": ["u", "u", "u", "v", "v", "v"] * 2,
          "hn": [1, 2, 10, 1, 2, 10, 2, 10, 1, 10, 1, 2], "study": [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6],
          "id": list(range(1, 13))},
    "T": {"ai": [10, 5, 8, 12, 3, 9, 14, 6], "bi": [20, 30, 25, 18, 27, 21, 16, 29],
          "ci": [4, 9, 12, 7, 6, 11, 5, 10], "di": [26, 20, 22, 23, 24, 19, 25, 21],
          "grp": ["a", "b", "a", "b", "a", "b", "a", "b"], "grp2": ["u", "u", "v", "v", "w", "w", "u", "v"]},
    "P": {"xi": [12, 30, 7, 22, 15, 9], "ni": [40, 60, 35, 50, 45, 30], "grp": ["a", "b", "a", "b", "a", "b"]},
    "D4c": {"yi": [.1, .4, -.2, .3, .6, 0, .2, .5], "vi": [.04, .06, .03, .05, .09, .02, .04, .05],
            "g": ["a", "B", "c", "D"] * 2},
    "D4": {"yi": [.1, .4, -.2, .3, .6, 0, .2, .5], "vi": [.04, .06, .03, .05, .09, .02, .04, .05],
           "g": ["a", "b", "c", "d"] * 2, "s": ["a-b", "c/d", "e+f", "g h"] * 2, "x": [-1, 0, 1, 2] * 2},
}

FITS = {
    "e_g": ("rma(yi, vi, mods = ~ g, data = D)", "rma_uni", "D", dict(mods="~ g")),
    "e_gh": ("rma(yi, vi, mods = ~ g * h, data = D)", "rma_uni", "D", dict(mods="~ g * h")),
    "e_gx": ("rma(yi, vi, mods = ~ g + x1, data = D)", "rma_uni", "D", dict(mods="~ g + x1")),
    "e_ghx": ("rma(yi, vi, mods = ~ g + h + x1, data = D)", "rma_uni", "D", dict(mods="~ g + h + x1")),
    "e_gix": ("rma(yi, vi, mods = ~ g * x1, data = D)", "rma_uni", "D", dict(mods="~ g * x1")),
    "e_xx": ("rma(yi, vi, mods = ~ x1 + x2, data = D)", "rma_uni", "D", dict(mods="~ x1 + x2")),
    "e_int": ("rma(yi, vi, data = D)", "rma_uni", "D", dict()),
    "e_knha": ("rma(yi, vi, mods = ~ g + x1, data = D, test = \"knha\")", "rma_uni", "D", dict(mods="~ g + x1", test="knha")),
    "e_fac": ("rma(yi, vi, mods = ~ factor(hn), data = D)", "rma_uni", "D", dict(mods="~ factor(hn)")),
    "e_4": ("rma(yi, vi, mods = ~ g, data = D4)", "rma_uni", "D4", dict(mods="~ g")),
    "e_4c": ("rma(yi, vi, mods = ~ g, data = D4c)", "rma_uni", "D4c", dict(mods="~ g")),
    "e_s": ("rma(yi, vi, mods = ~ s, data = D4)", "rma_uni", "D4", dict(mods="~ s")),
    "e_rr": ("rma(measure = \"RR\", ai = ai, bi = bi, ci = ci, di = di, mods = ~ grp, data = T)", "rma_uni", "T",
             dict(measure="RR", ai="ai", bi="bi", ci="ci", di="di", mods="~ grp")),
    "e_rr2": ("rma(measure = \"RR\", ai = ai, bi = bi, ci = ci, di = di, mods = ~ grp + grp2, data = T)", "rma_uni", "T",
              dict(measure="RR", ai="ai", bi="bi", ci="ci", di="di", mods="~ grp + grp2")),
    "e_plo": ("rma(measure = \"PLO\", xi = xi, ni = ni, mods = ~ grp, data = P)", "rma_uni", "P",
              dict(measure="PLO", xi="xi", ni="ni", mods="~ grp")),
    "e_mv": ("rma.mv(yi, vi, mods = ~ g + x1, random = ~ 1 | study/id, data = D)", "rma_mv", "D",
             dict(mods="~ g + x1", random="~ 1 | study/id")),
}
PY_ARGS = {"e_mv": lambda d: dict(V=d["vi"], yi=d["yi"])}

PREP = {
    "none": ({}, {}),
    "dfInf": ({"df": "Inf"}, {"df": np.inf}),
    "tranprobit": ({"tran": "probit"}, {"tran": "probit"}),
    "transqrt": ({"tran": "sqrt"}, {"tran": "sqrt"}),
    "tranlog": ({"tran": "log"}, {"tran": "log"}),
    "df5": ({"df": 5}, {"df": 5}),
    "at012": ({"at": {"x1": [0, 1, 2]}}, {"at": {"x1": [0, 1, 2]}}),
    "at-g": ({"at": {"g": ["a", "c"]}}, {"at": {"g": ["a", "c"]}}),
    "covrange": ({"cov.reduce": "range"}, {"cov_reduce": lambda v: [np.min(v), np.max(v)]}),
}

# id -> (fit, prep, R expression of the object to print (g = the grid), python callable)
CASES = {}


def case(cid, fit, rexpr, pyfn, prep="none", mode="print"):
    assert cid not in CASES, cid
    CASES[cid] = dict(id=cid, fit=fit, prep=prep, r=rexpr, py=pyfn, mode=mode)


def E(spec, **kw):
    return lambda g: g.emmeans(spec, **kw)


# ---- the grid -------------------------------------------------------------------------------------------------------
for f in ("e_g", "e_gh", "e_gx", "e_ghx", "e_gix", "e_xx", "e_int", "e_knha", "e_fac", "e_4", "e_s", "e_rr", "e_plo", "e_mv"):
    case("show/%s" % f, f, "g", lambda g: str(g), mode="show")
    case("summary/%s" % f, f, "g", lambda g: g.summary())
for p in ("at012", "at-g", "covrange", "tranprobit", "transqrt", "tranlog", "df5", "dfInf"):
    case("show/e_ghx/%s" % p, "e_ghx", "g", lambda g: str(g), prep=p, mode="show")
    case("summary/e_ghx/%s" % p, "e_ghx", "g", lambda g: g.summary(), prep=p)

# ---- emmeans --------------------------------------------------------------------------------------------------------
for f, s in (("e_g", "g"), ("e_gh", "g * h"), ("e_gh", "h * g"), ("e_gh", "g"), ("e_gh", "h"), ("e_gh", "1"), ("e_gx", "g"),
             ("e_gx", "x1"), ("e_gx", "1"), ("e_gix", "g"), ("e_xx", "x1"), ("e_xx", "x2"), ("e_int", "1"),
             ("e_knha", "g"), ("e_fac", "hn"), ("e_4", "g"), ("e_s", "s"), ("e_mv", "g"), ("e_ghx", "g")):
    case("emmeans/%s/%s" % (f, s), f, "emmeans(g, ~ %s)" % s, E(s))
    case("emmeans/%s/%s/level90" % (f, s), f, "emmeans(g, ~ %s, level = 0.9)" % s, E(s, level=0.9))
for f, s in (("e_rr", "grp"), ("e_rr2", "grp"), ("e_rr2", "grp * grp2"), ("e_rr2", "1"), ("e_plo", "grp"), ("e_plo", "1")):
    for ty in ("link", "response"):
        case("emmeans/%s/%s/%s" % (f, s, ty), f, "emmeans(g, ~ %s, type = \"%s\")" % (s, ty), E(s, type=ty))
case("emmeans/e_rr/type-resp-partial", "e_rr", "emmeans(g, ~ grp, type = \"resp\")", E("grp", type="resp"))
case("emmeans/e_rr/type-nosuch", "e_rr", "emmeans(g, ~ grp, type = \"nosuch\")", E("grp", type="nosuch"))
case("emmeans/e_rr/type-unlink", "e_rr", "emmeans(g, ~ grp, type = \"unlink\")", E("grp", type="unlink"))
for p in ("tranprobit", "transqrt"):
    for ty in ("link", "response"):
        case("emmeans/e_4/g/%s/%s" % (p, ty), "e_4", "emmeans(g, ~ g, type = \"%s\")" % ty, E("g", type=ty), prep=p)
case("emmeans/e_ghx/g/at012", "e_ghx", "emmeans(g, ~ g)", E("g"), prep="at012")
case("emmeans/e_ghx/g*x1/at012", "e_ghx", "emmeans(g, ~ g * x1)", E("g * x1"), prep="at012")
case("emmeans/e_ghx/x1/at012", "e_ghx", "emmeans(g, ~ x1)", E("x1"), prep="at012")
case("emmeans/e_ghx/g/at-g", "e_ghx", "emmeans(g, ~ g)", E("g"), prep="at-g")
case("emmeans/e_ghx/g/df5", "e_ghx", "emmeans(g, ~ g)", E("g"), prep="df5")
case("emmeans/e_ghx/x1/covrange", "e_ghx", "emmeans(g, ~ x1)", E("x1"), prep="covrange")
case("emmeans/e_g/string-spec", "e_g", "emmeans(g, \"g\")", E("g"))
case("emmeans/e_rr/tranlog", "e_gx", "emmeans(g, ~ g, type = \"response\")", E("g", type="response"), prep="tranlog")

# ---- pairs / contrast -----------------------------------------------------------------------------------------------
for f, s in (("e_g", "g"), ("e_gh", "g"), ("e_gh", "g * h"), ("e_gx", "g"), ("e_gx", "x1"), ("e_knha", "g"), ("e_fac", "hn"),
             ("e_4", "g"), ("e_s", "s"), ("e_mv", "g"), ("e_int", "1"), ("e_gh", "1")):
    case("pairs/%s/%s" % (f, s), f, "pairs(emmeans(g, ~ %s))" % s, lambda g, s=s: g.pairs(s))
    case("pairs/%s/%s/rev" % (f, s), f, "pairs(emmeans(g, ~ %s), reverse = TRUE)" % s, lambda g, s=s: g.pairs(s, reverse=True))
for ad in ("none", "bonferroni", "bonf", "sidak", "holm", "fdr", "BH", "scheffe", "Tukey", "tukey"):
    case("pairs/e_g/adjust-%s" % ad, "e_g", "pairs(emmeans(g, ~ g), adjust = \"%s\")" % ad, lambda g, ad=ad: g.pairs("g", adjust=ad))
    case("pairs/e_4/adjust-%s" % ad, "e_4", "pairs(emmeans(g, ~ g), adjust = \"%s\")" % ad, lambda g, ad=ad: g.pairs("g", adjust=ad))
for infer in ((True, False), (True, True)):
    r_inf = "c(%s, %s)" % tuple(str(z).upper() for z in infer)
    for f in ("e_g", "e_4", "e_knha"):
        for ad in ("tukey", "none", "bonferroni", "sidak", "scheffe", "holm"):
            case("pairs/%s/ci%s/%s" % (f, infer, ad), f, "pairs(emmeans(g, ~ g), adjust = \"%s\", infer = %s)" % (ad, r_inf),
                 lambda g, ad=ad, infer=infer: g.pairs("g", adjust=ad, infer=infer))
    case("pairs/e_4/ci%s/level90" % (infer,), "e_4", "pairs(emmeans(g, ~ g), infer = %s, level = 0.9)" % r_inf,
         lambda g, infer=infer: g.pairs("g", infer=infer, level=0.9))
for ty in ("link", "response"):
    for f, s in (("e_rr", "grp"), ("e_rr2", "grp"), ("e_rr2", "grp * grp2"), ("e_rr2", "1"), ("e_plo", "grp")):
        case("pairs/%s/%s/%s" % (f, s, ty), f, "pairs(emmeans(g, ~ %s), type = \"%s\")" % (s, ty),
             lambda g, s=s, ty=ty: g.pairs(s, type=ty))
        case("pairs/%s/%s/%s/ci" % (f, s, ty), f, "pairs(emmeans(g, ~ %s), type = \"%s\", infer = c(TRUE, TRUE))" % (s, ty),
             lambda g, s=s, ty=ty: g.pairs(s, type=ty, infer=(True, True)))
    for p in ("tranprobit", "transqrt"):
        case("pairs/e_4/%s/%s" % (p, ty), "e_4", "pairs(emmeans(g, ~ g), type = \"%s\")" % ty,
             lambda g, ty=ty: g.pairs("g", type=ty), prep=p)
CONTRASTS = {"eff": "\"eff\"", "trt.vs.ctrl": "\"trt.vs.ctrl\"", "poly": "\"poly\"", "revpairwise": "\"revpairwise\"",
             "pairwise": "\"pairwise\""}
for f, s in (("e_g", "g"), ("e_4", "g"), ("e_knha", "g"), ("e_fac", "hn"), ("e_gh", "g * h"), ("e_gh", "g")):
    for m, rm in CONTRASTS.items():
        case("contrast/%s/%s/%s" % (f, s, m), f, "contrast(emmeans(g, ~ %s), %s)" % (s, rm),
             lambda g, s=s, m=m: g.contrast(s, method=m))
for m in ("eff", "trt.vs.ctrl", "poly"):
    for ad in ("tukey", "scheffe", "none", "holm", "bonferroni", "sidak", "dunnettx"):
        case("contrast/e_4/%s/adjust-%s" % (m, ad), "e_4", "contrast(emmeans(g, ~ g), %s, adjust = \"%s\")" % (CONTRASTS[m], ad),
             lambda g, m=m, ad=ad: g.contrast("g", method=m, adjust=ad))
    if m == "trt.vs.ctrl":        # confidence limits with the dunnettx adjustment (R: uniroot) are not implemented
        continue
    case("contrast/e_4/%s/ci" % m, "e_4", "contrast(emmeans(g, ~ g), %s, infer = c(TRUE, FALSE), level = 0.9)" % CONTRASTS[m],
         lambda g, m=m: g.contrast("g", method=m, infer=(True, False), level=0.9))
    case("contrast/e_4/%s/ci-test" % m, "e_4", "contrast(emmeans(g, ~ g), %s, infer = c(TRUE, TRUE))" % CONTRASTS[m],
         lambda g, m=m: g.contrast("g", method=m, infer=(True, True)))
case("contrast/e_4/custom", "e_4", "contrast(emmeans(g, ~ g), list(c1 = c(1, -1, 0, 0), c2 = c(0.5, 0.5, -1, 0)))",
     lambda g: g.contrast("g", method={"c1": [1, -1, 0, 0], "c2": [0.5, 0.5, -1, 0]}))
case("contrast/e_4/custom-one", "e_4", "contrast(emmeans(g, ~ g), list(c1 = c(1, -1, 0, 0)))",
     lambda g: g.contrast("g", method={"c1": [1, -1, 0, 0]}))
case("contrast/e_4/custom-tukey", "e_4", "contrast(emmeans(g, ~ g), list(c1 = c(1, -1, 0, 0), c2 = c(0, 1, -1, 0)), adjust = \"tukey\")",
     lambda g: g.contrast("g", method={"c1": [1, -1, 0, 0], "c2": [0, 1, -1, 0]}, adjust="tukey"))
for ty in ("link", "response"):
    for m in ("eff", "trt.vs.ctrl", "poly", "revpairwise"):
        case("contrast/e_rr2/grp2/%s/%s" % (m, ty), "e_rr2", "contrast(emmeans(g, ~ grp2), %s, type = \"%s\")" % (CONTRASTS[m], ty),
             lambda g, m=m, ty=ty: g.contrast("grp2", method=m, type=ty))
    case("contrast/e_rr2/custom-nonzero/%s" % ty, "e_rr2", "contrast(emmeans(g, ~ grp2), list(a = c(1, 0.5, 0)), type = \"%s\")" % ty,
         lambda g, ty=ty: g.contrast("grp2", method={"a": [1, 0.5, 0]}, type=ty))
    case("contrast/e_rr2/custom-zero/%s" % ty, "e_rr2", "contrast(emmeans(g, ~ grp2), list(a = c(1, -0.5, -0.5)), type = \"%s\")" % ty,
         lambda g, ty=ty: g.contrast("grp2", method={"a": [1, -0.5, -0.5]}, type=ty))

for op, rx, fn in (("emmeans", "emmeans(g, ~ g)", lambda g: g.emmeans("g")), ("pairs", "pairs(emmeans(g, ~ g))", lambda g: g.pairs("g")),
                   ("eff", "contrast(emmeans(g, ~ g), \"eff\")", lambda g: g.contrast("g", method="eff"))):
    case("mixedcase/%s" % op, "e_4c", rx, fn)
case("show/e_4c", "e_4c", "g", lambda g: str(g), mode="show")

# ---- test -----------------------------------------------------------------------------------------------------------
for f, s in (("e_g", "g"), ("e_gh", "g"), ("e_gx", "x1"), ("e_knha", "g"), ("e_int", "1"), ("e_4", "g"), ("e_mv", "g")):
    case("test/%s/%s" % (f, s), f, "test(emmeans(g, ~ %s))" % s, lambda g, s=s: g.test(s))
    case("test/%s/%s/null" % (f, s), f, "test(emmeans(g, ~ %s), null = 0.1)" % s, lambda g, s=s: g.test(s, null=0.1))
    case("test-joint/%s/%s" % (f, s), f, "test(emmeans(g, ~ %s), joint = TRUE)" % s, lambda g, s=s: g.test(s, joint=True))
for f in ("e_g", "e_knha", "e_mv", "e_4", "e_gh"):
    case("test-joint-pairs/%s" % f, f, "test(pairs(emmeans(g, ~ g)), joint = TRUE)", lambda g: g.test("g", joint=True, pairs=True))
case("test/e_rr/grp", "e_rr", "test(emmeans(g, ~ grp))", lambda g: g.test("grp"))
case("test/e_rr/grp/null", "e_rr", "test(emmeans(g, ~ grp), null = 0.5)", lambda g: g.test("grp", null=0.5))
case("test/e_4/g/probit", "e_4", "test(emmeans(g, ~ g))", lambda g: g.test("g"), prep="tranprobit")

# ---- joint_tests / regrid -------------------------------------------------------------------------------------------
for f in ("e_g", "e_gh", "e_gx", "e_ghx", "e_gix", "e_xx", "e_knha", "e_fac", "e_4", "e_mv", "e_rr2", "e_plo"):
    case("joint_tests/%s" % f, f, "joint_tests(g)", lambda g: g.joint_tests())
for f, s in (("e_rr", "grp"), ("e_rr2", "grp"), ("e_rr2", "grp * grp2"), ("e_rr2", "1"), ("e_plo", "grp"), ("e_g", "g"), ("e_gh", "g")):
    case("regrid/%s/%s" % (f, s), f, "regrid(emmeans(g, ~ %s))" % s, lambda g, s=s: g.regrid(s))
case("regrid/e_4/probit", "e_4", "regrid(emmeans(g, ~ g))", lambda g: g.regrid("g"), prep="tranprobit")

# ---- errors ---------------------------------------------------------------------------------------------------------
case("err/bad-method", "e_g", "contrast(emmeans(g, ~ g), \"foo\")", lambda g: g.contrast("g", method="foo"))
case("err/bad-method-nodot", "e_g", "contrast(emmeans(g, ~ g), \"pair\")", lambda g: g.contrast("g", method="pair"))
case("err/bad-adjust-pairs", "e_g", "pairs(emmeans(g, ~ g), adjust = \"foo\")", lambda g: g.pairs("g", adjust="foo"))
case("err/bad-adjust-ambiguous", "e_g", "pairs(emmeans(g, ~ g), adjust = \"s\")", lambda g: g.pairs("g", adjust="s"))
case("err/bad-adjust-contrast", "e_4", "contrast(emmeans(g, ~ g), \"eff\", adjust = \"zzz\")",
     lambda g: g.contrast("g", method="eff", adjust="zzz"))
case("err/bad-var", "e_g", "emmeans(g, ~ zz)", E("zz"))
case("err/bad-var-2", "e_gh", "emmeans(g, ~ g * zz)", E("g * zz"))
case("err/bad-coefs", "e_g", "contrast(emmeans(g, ~ g), list(c(1, -1)))", lambda g: g.contrast("g", method={"a": [1, -1]}))
case("err/bad-coefs-2", "e_4", "contrast(emmeans(g, ~ g), list(a = c(1, -1, 0)))", lambda g: g.contrast("g", method={"a": [1, -1, 0]}))
case("err/joint-nofactor", "e_xx", "joint_tests(g, by = NULL)", lambda g: g.joint_tests())

R_SCRIPT = r"""
suppressMessages({library(metafor); library(emmeans); library(jsonlite)})
options(width = 80)
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
for (nm in names(inp$data)) assign(nm, as.data.frame(lapply(inp$data[[nm]], function(v) unlist(v))), globalenv())
FITC <- list()
getfit <- function(nm) { if (is.null(FITC[[nm]])) FITC[[nm]] <<- suppressWarnings(eval(parse(text = inp$fits[[nm]]), globalenv())); FITC[[nm]] }
prep_args <- function(p) {
  a <- inp$prep[[p]]; out <- list()
  if (!is.null(a$tran)) out$tran <- a$tran
  if (!is.null(a$df)) out$df <- if (identical(a$df, "Inf")) Inf else a$df
  if (!is.null(a$at)) out$at <- lapply(a$at, unlist)
  if (!is.null(a$cov.reduce)) out$cov.reduce <- get(a$cov.reduce)
  out
}
one <- function(c) {
  g <- do.call(emmprep, c(list(getfit(c$fit)), prep_args(c$prep)))
  x <- suppressMessages(eval(parse(text = c$r)))
  if (c$mode == "show") capture.output(show(x)) else capture.output(print(x))
}
res <- list()
for (c in inp$cases) res[[c$id]] <- tryCatch(list(ok = as.list(suppressMessages(one(c)))), error = function(e) list(error = conditionMessage(e)))
write(toJSON(res, auto_unbox = TRUE, null = "null"), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres(tmp_path_factory):
    d = tmp_path_factory.mktemp("emmprint")
    (d / "in.json").write_text(json.dumps({
        "data": DATA, "fits": {k: v[0] for k, v in FITS.items()}, "prep": {k: v[0] for k, v in PREP.items()},
        "cases": [dict(id=c["id"], fit=c["fit"], prep=c["prep"], r=c["r"], mode=c["mode"]) for c in CASES.values()]}))
    (d / "run.R").write_text(R_SCRIPT)
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB, LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
    p = subprocess.run([RSCRIPT, "--vanilla", str(d / "run.R"), str(d / "in.json"), str(d / "out.json")],
                       capture_output=True, text=True, env=env, timeout=900)
    if p.returncode != 0:
        pytest.skip("R run failed: " + p.stderr[-500:])
    return json.loads((d / "out.json").read_text())


_fits = {}


def pyfit(name):
    if name not in _fits:
        _, ctor, dn, kw = FITS[name]
        raw = DATA[dn]
        dat = {k: np.array(v) for k, v in raw.items()}
        kw = dict(kw)
        kw.update(PY_ARGS[name](raw) if name in PY_ARGS else dict(yi="yi", vi="vi") if "xi" not in kw and "ai" not in kw else {})
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _fits[name] = getattr(mf, ctor)(data=dat, **kw)
    return _fits[name]


@pytest.mark.parametrize("cid", list(CASES), ids=list(CASES))
def test_print(cid, rres):
    c = CASES[cid]
    r = rres[cid]
    g = mf.emmprep(pyfit(c["fit"]), **PREP[c["prep"]][1])
    if "error" in r:
        with pytest.raises(Exception) as ei:
            c["py"](g)
        assert str(ei.value) == r["error"]
        return
    got = str(c["py"](g)).split("\n")
    assert got == r["ok"], "\n--- python\n%s\n--- R\n%s" % ("\n".join(got), "\n".join(r["ok"]))
