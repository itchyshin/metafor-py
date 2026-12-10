# SPDX-License-Identifier: GPL-2.0-or-later
"""More emmeans cases against R (metafor 5.3-4 + emmeans 2.0.3), found by the independent check of 10 Dec:

* pairs / contrast with type = "response" and a NUMERIC by variable: R turns the by column into a character vector
  (``x = -1:``, ``x = 1.5:``, sorted by value), the port printed ``x = -1.0:`` and kept it numeric;
* ``test(emmeans(...), adjust = , type = , null = )``;
* ``regrid()`` returns a grid that supports pairs / contrast / test / emmeans / summary / joint tests;
* contrasts of one-level groups (``~ 1 | h``, a single level of a factor): ``(nothing)`` / nonEst, or R's errors.

Same harness as test_r14_emm_by.py: one live Rscript call gives, for every case, ``capture.output(print(x))`` (compared line
by line, exactly) or the summary data frame (columns in order, text equal, numbers to rtol 1e-9 / atol 1e-10, except the
p values and the tukey / dunnett-dependent confidence limits at the lane's tolerance B: rtol 1e-6, atol 1e-8); errors are
compared by message. The tests skip when Rscript, the 5.3-4 library or emmeans is not available."""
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

N = {"yi": [0.11, 0.36, -0.22, 0.48, 0.05, 0.31, 0.09, -0.14, 0.52, 0.27, 0.18, -0.03],
     "vi": [0.036, 0.043, 0.051, 0.029, 0.062, 0.038, 0.047, 0.033, 0.058, 0.041, 0.035, 0.049],
     "ai": [10, 5, 8, 12, 3, 9, 14, 6, 11, 4, 7, 13], "bi": [20, 30, 25, 18, 27, 21, 16, 29, 22, 28, 19, 24],
     "ci": [4, 9, 12, 7, 6, 11, 5, 10, 8, 13, 9, 6], "di": [26, 20, 22, 23, 24, 19, 25, 21, 23, 18, 20, 22],
     "ni": [30, 35, 33, 30, 30, 30, 30, 35, 33, 32, 26, 37], "ti": [30, 35, 33, 30, 30, 30, 30, 35, 33, 32, 26, 37],
     "g": ["a", "b", "c"] * 4, "h": ["u"] * 6 + ["v"] * 6,
     "x": [0.82, 0.59, -0.31, 1.4, -0.8, 0.12, -1.1, 0.7, 0.26, -0.45, 0.95, -0.2]}
DATA = {"N": N}
FITS = {
    "orx": ("rma(measure = \"OR\", ai = ai, bi = bi, ci = ci, di = di, mods = ~ g + x, data = N)", "rma_uni",
            dict(measure="OR", ai="ai", bi="bi", ci="ci", di="di", mods="~ g + x")),
    "orgh": ("rma(measure = \"OR\", ai = ai, bi = bi, ci = ci, di = di, mods = ~ g * h + x, data = N)", "rma_uni",
             dict(measure="OR", ai="ai", bi="bi", ci="ci", di="di", mods="~ g * h + x")),
    "plo": ("rma(measure = \"PLO\", xi = ai, ni = ni, mods = ~ g + x, data = N)", "rma_uni",
            dict(measure="PLO", xi="ai", ni="ni", mods="~ g + x")),
    "prz": ("rma(measure = \"PRZ\", xi = ai, ni = ni, mods = ~ g + x, data = N)", "rma_uni",
            dict(measure="PRZ", xi="ai", ni="ni", mods="~ g + x")),
    "irs": ("rma(measure = \"IRS\", xi = ai, ti = ti, mods = ~ g + x, data = N)", "rma_uni",
            dict(measure="IRS", xi="ai", ti="ti", mods="~ g + x")),
    "gx": ("rma(yi, vi, mods = ~ g + x, data = N)", "rma_uni", dict(mods="~ g + x")),
    "gh": ("rma(yi, vi, mods = ~ g * h + x, data = N)", "rma_uni", dict(mods="~ g * h + x")),
    "knh": ("rma(yi, vi, mods = ~ g * h + x, data = N, test = \"knha\")", "rma_uni", dict(mods="~ g * h + x", test="knha")),
    "orp": ("rma(measure = \"OR\", ai = ai, bi = bi, ci = ci, di = di, mods = ~ g * h, data = N)", "rma_uni",
            dict(measure="OR", ai="ai", bi="bi", ci="ci", di="di", mods="~ g * h")),
    "ploh": ("rma(measure = \"PLO\", xi = ai, ni = ni, mods = ~ g * h, data = N)", "rma_uni",
             dict(measure="PLO", xi="ai", ni="ni", mods="~ g * h")),
    "knhp": ("rma(yi, vi, mods = ~ g * h, data = N, test = \"knha\")", "rma_uni", dict(mods="~ g * h", test="knha")),
}
PREP = {
    "none": {},
    "atx": {"at": {"x": [-1, 0, 1.5]}},
    "atxu": {"at": {"x": [1234.5, 2, -1]}},
    "atxs": {"at": {"x": [1e-4, 1e5, 123456, 0.1 + 0.2]}},
    "atxv": {"at": {"x": [1.5, -1, 0.5]}},
    "atg": {"at": {"g": ["a"]}},
    "atgx": {"at": {"g": ["a"], "x": [0, 1]}},
}
CASES = {}


def case(cid, fit, rexpr, pyfn, prep="none", mode="print"):
    assert cid not in CASES, cid
    CASES[cid] = dict(id=cid, fit=fit, prep=prep, r=rexpr, py=pyfn, mode=mode)


def both(cid, fit, rexpr, pyfn, prep="none"):
    case(cid, fit, rexpr, pyfn, prep, "print")
    case(cid + "/df", fit, rexpr, pyfn, prep, "df")


# ---- (1) pairs / contrast, type = "response", numeric by variable -------------------------------------------------------------
for fit, preps in (("orx", ("atx", "atxu", "atxs")), ("plo", ("atx", "atxu")), ("prz", ("atx",)), ("irs", ("atx",)),
                   ("gx", ("atx",))):
    for pr in preps:
        for ty in ("response", "link"):
            both("numby/%s/%s/pairs/%s" % (fit, pr, ty), fit, "pairs(emmeans(g, ~ g | x), type = \"%s\")" % ty,
                 lambda g, ty=ty: g.pairs("g | x", type=ty), pr)
            both("numby/%s/%s/pairs-ci/%s" % (fit, pr, ty), fit,
                 "pairs(emmeans(g, ~ g | x), type = \"%s\", infer = c(TRUE, TRUE))" % ty,
                 lambda g, ty=ty: g.pairs("g | x", type=ty, infer=(True, True)), pr)
            for m in ("eff", "poly", "trt.vs.ctrl", "identity", "helmert"):
                both("numby/%s/%s/%s/%s" % (fit, pr, m, ty), fit, "contrast(emmeans(g, ~ g | x), \"%s\", type = \"%s\")" % (m, ty),
                     lambda g, m=m, ty=ty: g.contrast("g | x", method=m, type=ty), pr)
            both("numby/%s/%s/consec/%s" % (fit, pr, ty), fit,
                 "contrast(emmeans(g, ~ g | x), \"consec\", type = \"%s\", adjust = \"holm\")" % ty,
                 lambda g, ty=ty: g.contrast("g | x", method="consec", type=ty, adjust="holm"), pr)
        if fit in ("orx", "plo"):
            both("numby/%s/%s/by-arg" % (fit, pr), fit, "pairs(emmeans(g, ~ g * x), by = \"x\", type = \"response\", adjust = \"none\")",
                 lambda g: g.pairs("g * x", by="x", type="response", adjust="none"), pr)
            both("numby/%s/%s/rev-by-g" % (fit, pr), fit, "pairs(emmeans(g, ~ g * x), by = \"g\", type = \"response\", reverse = TRUE)",
                 lambda g: g.pairs("g * x", by="g", type="response", reverse=True), pr)
both("numby/orgh/x|g*h", "orgh", "pairs(emmeans(g, ~ x | g * h), type = \"response\")",
     lambda g: g.pairs("x | g * h", type="response"), "atx")
both("numby/orgh/g|h*x", "orgh", "pairs(emmeans(g, ~ g | h * x), type = \"response\")",
     lambda g: g.pairs("g | h * x", type="response"), "atx")
both("numby/orgh/g*h|x", "orgh", "pairs(emmeans(g, ~ g * h | x), type = \"response\")",
     lambda g: g.pairs("g * h | x", type="response"), "atx")

# ---- (2) test(adjust =, type =, null =) -------------------------------------------------------------------------------------------
for fit, sp, pr in (("orgh", "g | h", "atx"), ("orgh", "g | x", "atx"), ("orgh", "g * h", "atx"), ("orgh", "g", "atx"),
                    ("plo", "g | x", "atx"), ("prz", "g | x", "atx"), ("irs", "g", "atx"), ("knh", "g | h", "atx"),
                    ("gx", "g | x", "atx")):
    for ty in ("link", "response"):
        both("test/%s/%s/%s" % (fit, sp, ty), fit, "test(emmeans(g, ~ %s), type = \"%s\")" % (sp, ty),
             lambda g, sp=sp, ty=ty: g.test(sp, type=ty), pr)
        both("test/%s/%s/%s/null" % (fit, sp, ty), fit, "test(emmeans(g, ~ %s), type = \"%s\", null = 0.2)" % (sp, ty),
             lambda g, sp=sp, ty=ty: g.test(sp, type=ty, null=0.2), pr)
for ad in ("none", "bonferroni", "sidak", "holm", "hochberg", "hommel", "BH", "BY", "fdr", "scheffe", "tukey", "dunnettx"):
    for fit, sp in (("orgh", "g | h"), ("knh", "g | h"), ("orgh", "g * h"), ("gx", "g")):
        for ty in ("link", "response"):
            both("test-adj/%s/%s/%s/%s" % (fit, sp, ad, ty), fit,
                 "test(emmeans(g, ~ %s), adjust = \"%s\", type = \"%s\", null = 0.3)" % (sp, ad, ty),
                 lambda g, sp=sp, ad=ad, ty=ty: g.test(sp, adjust=ad, type=ty, null=0.3), "atx")
both("test-adj/orgh/g/default-type", "orgh", "test(emmeans(g, ~ g), adjust = \"holm\")",
     lambda g: g.test("g", adjust="holm"), "atx")
both("test-adj/orgh/by", "orgh", "test(emmeans(g, ~ g * h), by = \"h\", adjust = \"holm\")",
     lambda g: g.test("g * h", by="h", adjust="holm"), "atx")
case("test-adj/err/bad-adjust", "orgh", "test(emmeans(g, ~ g | h), adjust = \"zzz\")",
     lambda g: g.test("g | h", adjust="zzz"), "atx")

# ---- (3) regrid() is a grid ---------------------------------------------------------------------------------------------------------
for fit, sp in (("orp", "g | h"), ("orp", "g * h"), ("orp", "g"), ("orp", "h"), ("orp", "1"), ("ploh", "g | h"),
                ("knhp", "g | h"), ("knhp", "g * h"), ("gh", "g | h")):
    pr = "atx" if fit in ("gh", "gx") else "none"
    nm = "regrid/%s/%s" % (fit, sp)
    rg = "regrid(emmeans(g, ~ %s))" % sp
    mk = lambda g, sp=sp: g.regrid(sp)       # noqa: E731
    both(nm + "/print", fit, rg, mk, pr)
    both(nm + "/pairs", fit, "pairs(%s)" % rg, lambda g, mk=mk: mk(g).pairs(), pr)
    both(nm + "/pairs-adj", fit, "pairs(%s, adjust = \"holm\", infer = c(TRUE, TRUE))" % rg,
         lambda g, mk=mk: mk(g).pairs(adjust="holm", infer=(True, True)), pr)
    both(nm + "/pairs-rev", fit, "pairs(%s, reverse = TRUE, adjust = \"none\")" % rg,
         lambda g, mk=mk: mk(g).pairs(reverse=True, adjust="none"), pr)
    both(nm + "/confint-pairs", fit, "confint(pairs(%s), level = 0.9)" % rg,
         lambda g, mk=mk: mk(g).pairs(infer=(True, False), level=0.9), pr)
    both(nm + "/contrast-eff", fit, "contrast(%s, \"eff\")" % rg, lambda g, mk=mk: mk(g).contrast(method="eff"), pr)
    both(nm + "/contrast-ctrl", fit, "contrast(%s, \"trt.vs.ctrl\")" % rg, lambda g, mk=mk: mk(g).contrast(method="trt.vs.ctrl"), pr)
    both(nm + "/contrast-consec", fit, "contrast(%s, \"consec\", adjust = \"BY\")" % rg,
         lambda g, mk=mk: mk(g).contrast(method="consec", adjust="BY"), pr)
    both(nm + "/test", fit, "test(%s)" % rg, lambda g, mk=mk: mk(g).test(), pr)
    both(nm + "/test-adj", fit, "test(%s, null = 0.1, adjust = \"holm\")" % rg,
         lambda g, mk=mk: mk(g).test(null=0.1, adjust="holm"), pr)
    case(nm + "/joint", fit, "test(%s, joint = TRUE)" % rg, lambda g, mk=mk: mk(g).test(joint=True), pr)
    case(nm + "/joint-pairs", fit, "test(pairs(%s), joint = TRUE)" % rg, lambda g, mk=mk: mk(g).test(joint=True, pairs=True), pr)
    both(nm + "/regrid-again", fit, "regrid(%s)" % rg, lambda g, mk=mk: mk(g).regrid(), pr)
for fit, sp, sub in (("orp", "g | h", "g"), ("orp", "g | h", "h"), ("orp", "g * h", "g"), ("orp", "g * h", "1"),
                     ("knhp", "g * h", "h"), ("ploh", "g * h", "g"), ("orp", "g", "1")):
    nm = "regrid/%s/%s/emmeans-%s" % (fit, sp, sub)
    both(nm, fit, "emmeans(regrid(emmeans(g, ~ %s)), ~ %s)" % (sp, sub),
         lambda g, sp=sp, sub=sub: g.regrid(sp).emmeans(sub), "none")
    both(nm + "/pairs", fit, "pairs(emmeans(regrid(emmeans(g, ~ %s)), ~ %s))" % (sp, sub),
         lambda g, sp=sp, sub=sub: g.regrid(sp).pairs(sub), "none")
both("regrid/orx/g|x/numeric-by", "orx", "pairs(regrid(emmeans(g, ~ g | x)))", lambda g: g.regrid("g | x").pairs(), "atx")
both("regrid/orx/g|x/numeric-by-print", "orx", "regrid(emmeans(g, ~ g | x))", lambda g: g.regrid("g | x"), "atxv")
both("regrid/orgh/g/avg", "orgh", "pairs(regrid(emmeans(g, ~ g)))", lambda g: g.regrid("g").pairs(), "atx")
both("regrid/orgh/g/avg-emm", "orgh", "emmeans(regrid(emmeans(g, ~ g | h)), ~ 1)", lambda g: g.regrid("g | h").emmeans("1"), "atx")
both("regrid/orgh/g|h/test-by", "orgh", "test(regrid(emmeans(g, ~ g * h)), by = \"g\")",
     lambda g: g.regrid("g * h").test(by="g"), "atx")
case("regrid/err/pairs-badby", "orp", "pairs(regrid(emmeans(g, ~ g | h)), by = \"zz\")",
     lambda g: g.regrid("g | h").pairs(by="zz"))

# ---- (4) one-level groups ---------------------------------------------------------------------------------------------------------------
ALLM = ("pairwise", "revpairwise", "tukey", "eff", "del.eff", "consec", "dunnett", "trt.vs.ctrl", "trt.vs.ctrl1", "trt.vs.ctrlk",
        "helmert", "mean_chg", "poly", "identity")
for fit, sp, pr in (("gh", "1 | h", "none"), ("gh", "1", "none"), ("gh", "g", "atg"), ("gh", "g | h", "atg"), ("gh", "g | x", "atgx"),
                    ("knh", "1 | h", "none"), ("knh", "g | h", "atg"), ("orgh", "1 | h", "none"), ("orgh", "g | h", "atg"),
                    ("orgh", "g", "atg")):
    for m in ALLM:
        adj = ", adjust = \"holm\"" if m in ("consec", "mean_chg") else ""
        pyadj = {"adjust": "holm"} if m in ("consec", "mean_chg") else {}
        both("one/%s/%s/%s/%s" % (fit, sp, m, pr), fit, "contrast(emmeans(g, ~ %s), \"%s\"%s)" % (sp, m, adj),
             lambda g, sp=sp, m=m, pyadj=pyadj: g.contrast(sp, method=m, **pyadj), pr)
    for ty in ("link", "response"):
        both("one/%s/%s/pairs/%s/%s" % (fit, sp, ty, pr), fit, "pairs(emmeans(g, ~ %s), type = \"%s\", infer = c(TRUE, TRUE))" % (sp, ty),
             lambda g, sp=sp, ty=ty: g.pairs(sp, type=ty, infer=(True, True)), pr)
    both("one/%s/%s/dict/%s" % (fit, sp, pr), fit, "contrast(emmeans(g, ~ %s), list(a = 1))" % sp,
         lambda g, sp=sp: g.contrast(sp, method={"a": [1]}), pr)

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
    d = tmp_path_factory.mktemp("emmmore")
    (d / "in.json").write_text(json.dumps({
        "data": DATA, "fits": {k: v[0] for k, v in FITS.items()}, "prep": PREP,
        "cases": [dict(id=c["id"], fit=c["fit"], prep=c["prep"], r=c["r"], mode=c["mode"]) for c in CASES.values()]}))
    (d / "run.R").write_text(R_SCRIPT)
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB, LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
    p = subprocess.run([RSCRIPT, "--vanilla", str(d / "run.R"), str(d / "in.json"), str(d / "out.json")],
                       capture_output=True, text=True, env=env, timeout=1800)
    if p.returncode != 0:
        pytest.skip("R run failed: " + p.stderr[-500:])
    return json.loads((d / "out.json").read_text())


_fits = {}


def pyfit(name):
    if name not in _fits:
        _, ctor, kw = FITS[name]
        dat = {k: np.array(v) for k, v in N.items()}
        kw = dict(kw)
        if not any(k in kw for k in ("ai", "xi")):
            kw.update(yi="yi", vi="vi")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _fits[name] = getattr(mf, ctor)(data=dat, **kw)
    return _fits[name]


def _num(v):
    return [None if (z is None or not np.isfinite(z)) else float(z) for z in np.asarray(v, dtype=float)]


# Recorded, not hidden: the printed SE is on a 3-digit rounding tie (the df-mode values agree to 1e-9).
TIE = "SE on a 3-digit rounding tie, R and port differ by one unit in the last digit, R's value is a rounding tie"
XFAIL = {"numby/orx/atxu/identity/response", "numby/orx/atxu/identity/link"}


def _p(cid):
    return pytest.param(cid, id=cid, marks=[pytest.mark.xfail(strict=True, reason=TIE)] if cid in XFAIL else [])


@pytest.mark.parametrize("cid", [_p(c) for c in CASES])
def test_more(cid, rres):
    c = CASES[cid]
    r = rres[cid]
    g = mf.emmprep(pyfit(c["fit"]), **PREP[c["prep"]])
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
                # tolerance B (rtol 1e-6, atol 1e-8) for the p values and for the confidence limits that use R's qtukey /
                # .qdunnx (R's ptukey / .pdunnx are only accurate to about 5e-8); everything else stays strict
                rx = c["r"]
                ptk = "adjust" not in rx and ("pairs(" in rx or any(m in rx for m in ('"pairwise"', '"revpairwise"', '"tukey"',
                                                                                        "trt.vs.ctrl", "dunnett")))
                ptk = ptk or any('adjust = "%s"' % a_ in rx for a_ in ("tukey", "dunnettx"))
                loose = k == "p.value" or (k in ("lower.CL", "upper.CL", "asymp.LCL", "asymp.UCL") and ptk)
                rt, at = (1e-6, 1e-8) if loose else (1e-9, 1e-10)
                np.testing.assert_allclose(aa, bb, rtol=rt, atol=at, err_msg=k)
        return
    got = str(x).split("\n")
    assert got == r["ok"], "\n--- python\n%s\n--- R\n%s" % ("\n".join(got), "\n".join(r["ok"]))
