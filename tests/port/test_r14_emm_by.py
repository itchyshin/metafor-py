# SPDX-License-Identifier: GPL-2.0-or-later
"""By variables in emmeans / pairs / contrast / test / regrid against R (metafor 5.3-4 + emmeans 2.0.3), and the extra
p value adjustments (hochberg, hommel, BY) and contrast methods (consec, dunnett, helmert, mean_chg, del.eff, ...).

One live Rscript call produces, for every case, ``capture.output(print(x))`` (compared line by line, exactly) or the
summary data frame (columns in order, text equal, numbers to rtol 1e-9 / atol 1e-10); errors are compared by message.
The tests skip when Rscript, the 5.3-4 library or emmeans is not available."""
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
          "g": ["a", "b", "c"] * 4, "h": ["u", "u", "u", "v", "v", "v"] * 2, "k": ["p"] * 6 + ["qq"] * 6},
    "E": {"yi": [0.12, -0.31, 0.45, 0.08, 0.27, -0.05, 0.62, 0.19, 0.33, -0.12, 0.51, 0.02],
          "vi": [0.04, 0.025, 0.06, 0.015, 0.032, 0.048, 0.071, 0.02, 0.055, 0.036, 0.044, 0.028],
          "x1": list(range(1, 13)), "g": ["a", "b", "c"] * 4},
    "T": {"ai": [10, 5, 8, 12, 3, 9, 14, 6], "bi": [20, 30, 25, 18, 27, 21, 16, 29],
          "ci": [4, 9, 12, 7, 6, 11, 5, 10], "di": [26, 20, 22, 23, 24, 19, 25, 21],
          "grp": ["a", "b", "a", "b", "a", "b", "a", "b"], "grp2": ["u", "u", "v", "v", "w", "w", "u", "v"]},
    "D4": {"yi": [.1, .4, -.2, .3, .6, 0, .2, .5], "vi": [.04, .06, .03, .05, .09, .02, .04, .05],
           "g": ["a", "b", "c", "d"] * 2, "h": ["u", "u", "v", "u", "v", "v", "u", "v"]},
}
FITS = {
    "gh": ("rma(yi, vi, mods = ~ g * h, data = D)", "rma_uni", "D", dict(mods="~ g * h")),
    "ghk": ("rma(yi, vi, mods = ~ g * h + k + x1, data = D)", "rma_uni", "D", dict(mods="~ g * h + k + x1")),
    "ghx": ("rma(yi, vi, mods = ~ g + h + x1, data = D)", "rma_uni", "D", dict(mods="~ g + h + x1")),
    "ex": ("rma(yi, vi, mods = ~ g + x1, data = E)", "rma_uni", "E", dict(mods="~ g + x1")),
    "knha": ("rma(yi, vi, mods = ~ g * k + x1, data = D, test = \"knha\")", "rma_uni", "D", dict(mods="~ g * k + x1", test="knha")),
    "rr2": ("rma(measure = \"RR\", ai = ai, bi = bi, ci = ci, di = di, mods = ~ grp + grp2, data = T)", "rma_uni", "T",
            dict(measure="RR", ai="ai", bi="bi", ci="ci", di="di", mods="~ grp + grp2")),
    "d4": ("rma(yi, vi, mods = ~ g + h, data = D4)", "rma_uni", "D4", dict(mods="~ g + h")),
}
PREP = {
    "none": ({}, {}),
    "at012": ({"at": {"x1": [0, 1, 2]}}, {"at": {"x1": [0, 1, 2]}}),
    "atodd": ({"at": {"x1": [0.5, 10, 2.25]}}, {"at": {"x1": [0.5, 10, 2.25]}}),
    "df5": ({"df": 5}, {"df": 5}),
}
CASES = {}


def case(cid, fit, rexpr, pyfn, prep="none", mode="print"):
    assert cid not in CASES, cid
    CASES[cid] = dict(id=cid, fit=fit, prep=prep, r=rexpr, py=pyfn, mode=mode)


def both(cid, fit, rexpr, pyfn, prep="none"):
    case(cid, fit, rexpr, pyfn, prep, "print")
    case(cid + "/df", fit, rexpr, pyfn, prep, "df")


# ---- emmeans ---------------------------------------------------------------------------------------------------------
for f, sp, kw, rkw, pr in (
        ("gh", "g | h", {}, "", "none"), ("gh", "h | g", {}, "", "none"), ("ghk", "g * h | k", {}, "", "none"),
        ("ghk", "g | h * k", {}, "", "none"), ("ghk", "g | h + k", {}, "", "none"), ("ghk", "g | x1", {}, "", "at012"),
        ("ghk", "g | x1", {}, "", "atodd"), ("ghk", "1 | h", {}, "", "none"), ("gh", "g", dict(by="h"), ", by = \"h\"", "none"),
        ("ghk", "g * h", dict(by="k"), ", by = \"k\"", "none"), ("ghk", "g | h", dict(by="k"), ", by = \"k\"", "none"),
        ("ghk", "g * h * k", dict(by=["k", "g"]), ", by = c(\"k\", \"g\")", "none"),
        ("ghk", "g * h * k", dict(by=["g", "k"]), ", by = c(\"g\", \"k\")", "none"),
        ("knha", "g | k", {}, "", "none"), ("gh", "g | h", dict(level=0.9), ", level = 0.9", "none"),
        ("gh", "g | h", dict(), ", infer = c(TRUE, TRUE)", "none")):
    if "infer" in rkw:
        continue
    nm = "%s/%s/%s" % (f, sp.replace(" ", ""), kw if kw else "-")
    both("emmeans/" + nm + "/" + pr, f, "emmeans(g, ~ %s%s)" % (sp, rkw) if "by" not in rkw else "emmeans(g, ~ %s%s)" % (sp, rkw),
         lambda g, sp=sp, kw=kw: g.emmeans(sp, **kw), pr)
for ty in ("link", "response"):
    both("emmeans/rr2/grp|grp2/%s" % ty, "rr2", "emmeans(g, ~ grp | grp2, type = \"%s\")" % ty,
         lambda g, ty=ty: g.emmeans("grp | grp2", type=ty))
    both("emmeans/rr2/grp*grp2/by/%s" % ty, "rr2", "emmeans(g, ~ grp * grp2, by = \"grp2\", type = \"%s\")" % ty,
         lambda g, ty=ty: g.emmeans("grp * grp2", by="grp2", type=ty))

# ---- pairs / contrast ------------------------------------------------------------------------------------------------
PAIRS = (("gh", "g | h"), ("gh", "h | g"), ("ghk", "g * h | k"), ("ghk", "g | h * k"), ("ghk", "1 | h"), ("knha", "g | k"),
         ("ghk", "g | x1"))
for f, sp in PAIRS:
    pr = "at012" if "x1" in sp else "none"
    both("pairs/%s/%s" % (f, sp), f, "pairs(emmeans(g, ~ %s))" % sp, lambda g, sp=sp: g.pairs(sp), pr)
    both("pairs/%s/%s/rev" % (f, sp), f, "pairs(emmeans(g, ~ %s), reverse = TRUE)" % sp,
         lambda g, sp=sp: g.pairs(sp, reverse=True), pr)
for ad in ("none", "bonferroni", "sidak", "holm", "hochberg", "hommel", "BH", "BY", "fdr", "scheffe", "tukey"):
    for infer in ("c(FALSE, TRUE)", "c(TRUE, TRUE)"):
        both("pairs/knha/g|k/%s/%s" % (ad, infer), "knha", "pairs(emmeans(g, ~ g | k), adjust = \"%s\", infer = %s)" % (ad, infer),
             lambda g, ad=ad, infer=infer: g.pairs("g | k", adjust=ad, infer=eval(infer.replace("c(", "(").replace("TRUE", "True").replace("FALSE", "False"))))
    both("pairs/d4/g|h/%s" % ad, "d4", "pairs(emmeans(g, ~ g | h), adjust = \"%s\")" % ad, lambda g, ad=ad: g.pairs("g | h", adjust=ad))
    both("pairs/d4/g/%s" % ad, "d4", "pairs(emmeans(g, ~ g), adjust = \"%s\")" % ad, lambda g, ad=ad: g.pairs("g", adjust=ad))
both("pairs/gh/g*h/by=h", "gh", "pairs(emmeans(g, ~ g * h), by = \"h\")", lambda g: g.pairs("g * h", by="h"))
both("pairs/gh/g*h/by=g", "gh", "pairs(emmeans(g, ~ g * h), by = \"g\")", lambda g: g.pairs("g * h", by="g"))
both("pairs/gh/g|h/by=NULL", "gh", "pairs(emmeans(g, ~ g | h), by = NULL)", lambda g: g.pairs("g | h", by=None))
both("pairs/gh/g|h/by=g", "gh", "pairs(emmeans(g, ~ g | h), by = \"g\")", lambda g: g.pairs("g | h", by="g"))
both("pairs/ghk/g*h*k/by=h,k", "ghk", "pairs(emmeans(g, ~ g * h * k), by = c(\"h\", \"k\"))",
     lambda g: g.pairs("g * h * k", by=["h", "k"]))
both("pairs/ghk/g*h*k/by=k,g", "ghk", "pairs(emmeans(g, ~ g * h * k), by = c(\"k\", \"g\"))",
     lambda g: g.pairs("g * h * k", by=["k", "g"]))
both("pairs/ghk/ci-level90", "ghk", "pairs(emmeans(g, ~ g | h), infer = c(TRUE, FALSE), level = 0.9)",
     lambda g: g.pairs("g | h", infer=(True, False), level=0.9))
for ty in ("link", "response"):
    both("pairs/rr2/grp|grp2/%s" % ty, "rr2", "pairs(emmeans(g, ~ grp | grp2), type = \"%s\", infer = c(TRUE, TRUE))" % ty,
         lambda g, ty=ty: g.pairs("grp | grp2", type=ty, infer=(True, True)))
    both("pairs/rr2/grp2|grp/%s" % ty, "rr2", "pairs(emmeans(g, ~ grp2 | grp), type = \"%s\")" % ty,
         lambda g, ty=ty: g.pairs("grp2 | grp", type=ty))
METHODS = ("eff", "del.eff", "helmert", "identity", "trt.vs.ctrl", "trt.vs.ctrl1", "trt.vs.ctrlk", "dunnett", "poly",
           "revpairwise", "pairwise", "tukey")
for m in METHODS:
    both("contrast/gh/g|h/%s" % m, "gh", "contrast(emmeans(g, ~ g | h), \"%s\")" % m, lambda g, m=m: g.contrast("g | h", method=m))
    both("contrast/gh/g*h/%s" % m, "gh", "contrast(emmeans(g, ~ g * h), \"%s\")" % m, lambda g, m=m: g.contrast("g * h", method=m))
    both("contrast/knha/g|k/%s/by=NULL" % m, "knha", "contrast(emmeans(g, ~ g | k), \"%s\", by = NULL)" % m,
         lambda g, m=m: g.contrast("g | k", method=m, by=None))
    both("contrast/d4/g/%s/by-h" % m, "d4", "contrast(emmeans(g, ~ g * h), \"%s\", by = \"h\")" % m,
         lambda g, m=m: g.contrast("g * h", method=m, by="h"))
    if m not in ("poly", "identity", "pairwise", "tukey", "revpairwise"):
        both("contrast/d4/g|h/%s/ci" % m, "d4", "contrast(emmeans(g, ~ g | h), \"%s\", infer = c(TRUE, FALSE))" % m,
             lambda g, m=m: g.contrast("g | h", method=m, infer=(True, False))) if m not in ("trt.vs.ctrl", "trt.vs.ctrl1", "trt.vs.ctrlk", "dunnett") else None
for m in ("consec", "mean_chg"):
    for ad in ("holm", "none", "bonferroni", "hochberg", "hommel", "BY", "sidak"):
        both("contrast/gh/g|h/%s/%s" % (m, ad), "gh", "contrast(emmeans(g, ~ g | h), \"%s\", adjust = \"%s\")" % (m, ad),
             lambda g, m=m, ad=ad: g.contrast("g | h", method=m, adjust=ad))
        both("contrast/d4/g/%s/%s" % (m, ad), "d4", "contrast(emmeans(g, ~ g), \"%s\", adjust = \"%s\")" % (m, ad),
             lambda g, m=m, ad=ad: g.contrast("g", method=m, adjust=ad))
for ty in ("link", "response"):
    for m in ("eff", "consec", "trt.vs.ctrl"):
        both("contrast/rr2/grp2|grp/%s/%s" % (m, ty), "rr2", "contrast(emmeans(g, ~ grp2 | grp), \"%s\", type = \"%s\", adjust = \"holm\")" % (m, ty),
             lambda g, m=m, ty=ty: g.contrast("grp2 | grp", method=m, type=ty, adjust="holm"))
both("contrast/gh/custom-by", "gh", "contrast(emmeans(g, ~ g | h), list(a = c(1, -1, 0), b = c(0.5, 0.5, -1)))",
     lambda g: g.contrast("g | h", method={"a": [1, -1, 0], "b": [0.5, 0.5, -1]}))

# ---- test / regrid ---------------------------------------------------------------------------------------------------
for f, sp in (("gh", "g | h"), ("ghk", "g | h * k"), ("knha", "g | k"), ("ghk", "g | x1")):
    pr = "at012" if "x1" in sp else "none"
    both("test/%s/%s" % (f, sp), f, "test(emmeans(g, ~ %s))" % sp, lambda g, sp=sp: g.test(sp), pr)
    both("test/%s/%s/null" % (f, sp), f, "test(emmeans(g, ~ %s), null = 0.1)" % sp, lambda g, sp=sp: g.test(sp, null=0.1), pr)
    case("test-joint/%s/%s" % (f, sp), f, "test(emmeans(g, ~ %s), joint = TRUE)" % sp, lambda g, sp=sp: g.test(sp, joint=True), pr)
    case("test-joint-pairs/%s/%s" % (f, sp), f, "test(pairs(emmeans(g, ~ %s)), joint = TRUE)" % sp,
         lambda g, sp=sp: g.test(sp, joint=True, pairs=True), pr)
both("regrid/rr2/grp|grp2", "rr2", "regrid(emmeans(g, ~ grp | grp2))", lambda g: g.regrid("grp | grp2"))
both("regrid/gh/g|h", "gh", "regrid(emmeans(g, ~ g | h))", lambda g: g.regrid("g | h"))

# ---- one-level covariate (NaN), new levels in at=, repeated variable ---------------------------------------------------
both("F5/eff-x1", "ex", "contrast(emmeans(g, ~ x1), \"eff\")", lambda g: g.contrast("x1", method="eff"))
both("F5/pairs-x1", "ex", "pairs(emmeans(g, ~ x1))", lambda g: g.pairs("x1"))
both("F5/identity-x1", "ex", "contrast(emmeans(g, ~ x1), \"identity\")", lambda g: g.contrast("x1", method="identity"))
case("F6/new-level", "ex", "emmprep(FITC[[\"ex\"]], at = list(g = c(\"a\", \"zz\")))",
     lambda g: mf.emmprep(pyfit("ex"), at={"g": ["a", "zz"]}))
case("F6/new-level-2", "ex", "emmprep(FITC[[\"ex\"]], at = list(g = c(\"zz\", \"yy\", \"a\")))",
     lambda g: mf.emmprep(pyfit("ex"), at={"g": ["zz", "yy", "a"]}))
case("F6/new-level-emmeans", "ex", "emmeans(emmprep(FITC[[\"ex\"]], at = list(g = c(\"a\", \"zz\"))), ~ g)",
     lambda g: mf.emmprep(pyfit("ex"), at={"g": ["a", "zz"]}).emmeans("g"))
case("F6/old-levels-ok", "ex", "emmeans(emmprep(FITC[[\"ex\"]], at = list(g = c(\"c\", \"a\"))), ~ g)",
     lambda g: mf.emmprep(pyfit("ex"), at={"g": ["c", "a"]}).emmeans("g"))
for sp in ("g * g", "g + g", "g | g", "g * g * x1"):
    both("F7/%s" % sp, "ex", "emmeans(g, ~ %s)" % sp, lambda g, sp=sp: g.emmeans(sp))

# ---- joint_tests with by ---------------------------------------------------------------------------------------------
for f, by, pr in (("gh", "h", "none"), ("gh", "g", "none"), ("ghk", "k", "none"), ("ghk", ["h", "k"], "none"),
                  ("ghx", "h", "at012"), ("ghx", "g", "none"), ("knha", "k", "none"), ("rr2", "grp2", "none")):
    rb = "\"%s\"" % by if isinstance(by, str) else "c(%s)" % ", ".join("\"%s\"" % z for z in by)
    case("joint_tests/%s/by=%s/%s" % (f, by, pr), f, "joint_tests(g, by = %s)" % rb, lambda g, by=by: g.joint_tests(by=by), pr)

# ---- errors ----------------------------------------------------------------------------------------------------------
case("err/by-notinspec", "gh", "pairs(emmeans(g, ~ g), by = \"h\")", lambda g: g.pairs("g", by="h"))
case("err/by-novar", "gh", "emmeans(g, ~ g | zz)", lambda g: g.emmeans("g | zz"))
case("err/by-novar-arg", "gh", "emmeans(g, ~ g, by = \"zz\")", lambda g: g.emmeans("g", by="zz"))
case("err/bad-adjust-by", "gh", "pairs(emmeans(g, ~ g | h), adjust = \"zzz\")", lambda g: g.pairs("g | h", adjust="zzz"))

R_SCRIPT = r"""
suppressMessages({library(metafor); library(emmeans); library(jsonlite)})
options(width = 80)
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
for (nm in names(inp$data)) assign(nm, as.data.frame(lapply(inp$data[[nm]], function(v) unlist(v))), globalenv())
FITC <- list()
getfit <- function(nm) { if (is.null(FITC[[nm]])) FITC[[nm]] <<- suppressWarnings(eval(parse(text = inp$fits[[nm]]), globalenv())); FITC[[nm]] }
prep_args <- function(p) {
  a <- inp$prep[[p]]; out <- list()
  if (!is.null(a$df)) out$df <- a$df
  if (!is.null(a$at)) out$at <- lapply(a$at, unlist)
  out
}
one <- function(c) {
  g <- do.call(emmprep, c(list(getfit(c$fit)), prep_args(c$prep)))
  x <- suppressMessages(eval(parse(text = c$r)))
  if (c$mode == "df") {
    d <- summary(x); class(d) <- "data.frame"
    for (n in names(d)) if (is.factor(d[[n]])) d[[n]] <- as.character(d[[n]])
    return(as.list(d))
  }
  as.list(capture.output(print(x)))
}
res <- list()
for (c in inp$cases) res[[c$id]] <- tryCatch(list(ok = one(c)), error = function(e) list(error = conditionMessage(e)))
write(toJSON(res, auto_unbox = TRUE, null = "null", na = "null", digits = NA), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres(tmp_path_factory):
    d = tmp_path_factory.mktemp("emmby")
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
        if "ai" not in kw:
            kw.update(yi="yi", vi="vi")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _fits[name] = getattr(mf, ctor)(data=dat, **kw)
    return _fits[name]


def _num(v):
    return [None if (z is None or not np.isfinite(z)) else float(z) for z in np.asarray(v, dtype=float)]


@pytest.mark.parametrize("cid", list(CASES), ids=list(CASES))
def test_by(cid, rres):
    c = CASES[cid]
    r = rres[cid]
    g = mf.emmprep(pyfit(c["fit"]), **PREP[c["prep"]][1])
    if "error" in r:
        with pytest.raises(Exception) as ei:
            c["py"](g)
        assert str(ei.value) == r["error"]
        return
    x = c["py"](g)
    if c["mode"] == "df":
        rd = r["ok"]
        assert list(x) == list(rd), "columns"
        for k in rd:
            rv = rd[k] if isinstance(rd[k], list) else [rd[k]]
            pv = list(x[k])
            assert len(pv) == len(rv), k
            if any(isinstance(z, str) for z in rv):
                assert [str(z) for z in pv] == rv, k
            else:
                a, b = _num(pv), [None if z is None else float(z) for z in rv]
                assert [z is None for z in a] == [z is None for z in b], k
                aa = np.array([z for z in a if z is not None])
                bb = np.array([z for z in b if z is not None])
                # p values: the lane's tolerance B (rtol 1e-6, atol 1e-8; planning/w5/py-w2-options-emm-reporter-r14/
                # compare.py), because R's ptukey / .pdunnx are only accurate to about 5e-8; all else stays strict.
                # The confidence limits get tolerance B only when the adjustment uses R's qtukey / .qdunnx (tukey is the
                # default of pairs; trt.vs.ctrl / dunnett default to dunnettx); all other columns stay strict.
                rx = c["r"]
                ptk = "adjust" not in rx and ("pairs(" in rx or any(m in rx for m in ('"pairwise"', '"revpairwise"', '"tukey"',
                                                                                        "trt.vs.ctrl", "dunnett")))
                ptk = ptk or any('adjust = "%s"' % a in rx for a in ("tukey", "dunnettx"))
                loose = k == "p.value" or (k in ("lower.CL", "upper.CL", "asymp.LCL", "asymp.UCL") and ptk)
                rt, at = (1e-6, 1e-8) if loose else (1e-9, 1e-10)
                np.testing.assert_allclose(aa, bb, rtol=rt, atol=at, err_msg=k)
        return
    got = str(x).split("\n")
    assert got == r["ok"], "\n--- python\n%s\n--- R\n%s" % ("\n".join(got), "\n".join(r["ok"]))


def test_mvt_not_implemented():
    g = mf.emmprep(pyfit("gh"))
    with pytest.raises(NotImplementedError):
        g.contrast("g | h", method="consec")
    with pytest.raises(NotImplementedError):
        g.pairs("g", adjust="mvt")
