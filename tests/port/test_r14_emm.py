# SPDX-License-Identifier: GPL-2.0-or-later
"""EmmGrid / emmprep parity with R (metafor 5.3-4 + emmeans): every expectation is produced by one live Rscript call
when the tests run; the tests skip when Rscript, the 5.3-4 library or emmeans is not available.

Covered: reference grid (levels, linfct), at / cov.reduce, df = Inf (not NaN), row order of multi-variable specs,
factor(x) terms, pairs, contrast (pairwise, revpairwise, eff, trt.vs.ctrl, poly, custom), test, joint tests,
regrid, and the two cases where R itself stops (joint_tests without a factor, emtrends on an emmGrid).
Tolerances are those of the lane: grid quantities 1e-12 + 1e-10 rel, estimates 1e-8 + 1e-6 rel."""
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
    "T": {"ai": [10, 5, 8, 12, 3, 9], "bi": [20, 30, 25, 18, 27, 21], "ci": [4, 9, 12, 7, 6, 11],
          "di": [26, 20, 22, 23, 24, 19], "grp": ["a", "b", "a", "b", "a", "b"]},
    "P": {"xi": [12, 30, 7, 22, 15, 9], "ni": [40, 60, 35, 50, 45, 30]},
}
DATA["D4"] = {"yi": [.1, .4, -.2, .3, .6, 0, .2, .5], "vi": [.04, .06, .03, .05, .09, .02, .04, .05],
              "g": ["a", "B", "c", "D"] * 2, "s": ["a-b", "c/d", "e+f", "g h"] * 2, "x": [-1, 0, 1, 2] * 2}
DATA["Dna"] = {k: list(v) for k, v in DATA["D"].items()}
DATA["Dna"]["yi"][2] = None
DATA["Dna"]["x1"][6] = None

# name -> (R call, python constructor, data name, python arguments)
FITS = {
    "e_g": ("rma(yi, vi, mods = ~ g, data = D)", "rma_uni", "D", dict(mods="~ g")),
    "e_x": ("rma(yi, vi, mods = ~ x1, data = D)", "rma_uni", "D", dict(mods="~ x1")),
    "e_gx": ("rma(yi, vi, mods = ~ g + x1, data = D)", "rma_uni", "D", dict(mods="~ g + x1")),
    "e_xg": ("rma(yi, vi, mods = ~ x1 + g, data = D)", "rma_uni", "D", dict(mods="~ x1 + g")),
    "e_gix": ("rma(yi, vi, mods = ~ g * x1, data = D)", "rma_uni", "D", dict(mods="~ g * x1")),
    "e_gh": ("rma(yi, vi, mods = ~ g * h, data = D)", "rma_uni", "D", dict(mods="~ g * h")),
    "e_gph": ("rma(yi, vi, mods = ~ g + h, data = D)", "rma_uni", "D", dict(mods="~ g + h")),
    "e_xx": ("rma(yi, vi, mods = ~ x1 + x2, data = D)", "rma_uni", "D", dict(mods="~ x1 + x2")),
    "e_int": ("rma(yi, vi, data = D)", "rma_uni", "D", dict()),
    "e_knha": ("rma(yi, vi, mods = ~ g + x1, data = D, test = \"knha\")", "rma_uni", "D", dict(mods="~ g + x1", test="knha")),
    "e_fe": ("rma(yi, vi, mods = ~ g, data = D, method = \"FE\")", "rma_uni", "D", dict(mods="~ g", method="FE")),
    "e_fac": ("rma(yi, vi, mods = ~ factor(hn), data = D)", "rma_uni", "D", dict(mods="~ factor(hn)")),
    "e_na": ("rma(yi, vi, mods = ~ g + x1, data = Dna)", "rma_uni", "Dna", dict(mods="~ g + x1")),
    "e_4": ("rma(yi, vi, mods = ~ g, data = D4)", "rma_uni", "D4", dict(mods="~ g")),
    "e_s": ("rma(yi, vi, mods = ~ s, data = D4)", "rma_uni", "D4", dict(mods="~ s")),
    "e_rr": ("rma(measure = \"RR\", ai = ai, bi = bi, ci = ci, di = di, mods = ~ grp, data = T)", "rma_uni", "T",
             dict(measure="RR", ai="ai", bi="bi", ci="ci", di="di", mods="~ grp")),
    "e_plo": ("rma(measure = \"PLO\", xi = xi, ni = ni, data = P)", "rma_uni", "P", dict(measure="PLO", xi="xi", ni="ni")),
    "e_mv": ("rma.mv(yi, vi, mods = ~ g + x1, random = ~ 1 | study/id, data = D)", "rma_mv", "D",
             dict(mods="~ g + x1", random="~ 1 | study/id")),
}
PY_ARGS = {"e_mv": lambda d: dict(V=d["vi"], yi=d["yi"])}

PREP = {
    "none": ({}, {}),
    "dfInf": ({"df": "Inf"}, {"df": np.inf}),
    "tranprobit": ({"tran": "probit"}, {"tran": "probit"}),
    "transqrt": ({"tran": "sqrt"}, {"tran": "sqrt"}),
    "df5": ({"df": 5}, {"df": 5}),
    "at012": ({"at": {"x1": [0, 1, 2]}}, {"at": {"x1": [0, 1, 2]}}),
    "covmedian": ({"cov.reduce": "median"}, {"cov_reduce": np.median}),
    "covrange": ({"cov.reduce": "range"}, {"cov_reduce": lambda v: [np.min(v), np.max(v)]}),
}

CUSTOM = {"c1": [1, -1, 0], "c2": [0.5, 0.5, -1]}


def C(cid, fit, op, prep="none", spec=None, **kw):
    return dict(id=cid, fit=fit, op=op, prep=prep, spec=spec, **kw)


CASES = (
    [C("grid/%s" % f, f, "grid") for f in ("e_g", "e_x", "e_gx", "e_xg", "e_gix", "e_gh", "e_gph", "e_xx", "e_int",
                                           "e_knha", "e_fe", "e_fac", "e_na", "e_rr", "e_plo", "e_mv")]
    + [C("grid/e_gx/%s" % p, "e_gx", "grid", prep=p) for p in ("at012", "covmedian", "covrange", "df5", "dfInf")]
    + [C("emmeans/%s/%s" % (f, s), f, "emmeans", spec=s)
       for f, s in (("e_g", "g"), ("e_x", "x1"), ("e_gx", "g"), ("e_gx", "x1"), ("e_gx", "1"), ("e_gh", "g * h"),
                    ("e_gh", "h * g"), ("e_gh", "g"), ("e_xg", "g"), ("e_fac", "hn"), ("e_na", "g"), ("e_int", "1"),
                    ("e_knha", "g"), ("e_fe", "g"), ("e_mv", "g"), ("e_gix", "g"))]
    + [C("emmeans/e_gx/g/%s" % p, "e_gx", "emmeans", prep=p, spec="g") for p in
       ("at012", "covmedian", "covrange", "df5", "dfInf")]
    + [C("emmeans/e_gx/g-x1/at012", "e_gx", "emmeans", prep="at012", spec="g * x1")]
    + [C("emmeans/e_rr/grp/response", "e_rr", "emmeans", spec="grp", type="response"),
       C("emmeans/e_plo/1/response", "e_plo", "emmeans", spec="1", type="response"),
       C("emmeans/e_g/g/level0.9", "e_g", "emmeans", spec="g", level=0.9)]
    + [C("pairs/%s" % f, f, "pairs", spec="g") for f in ("e_g", "e_gx", "e_knha", "e_fe", "e_mv")]
    + [C("pairs/e_gh", "e_gh", "pairs", spec="g * h"), C("pairs/e_fac", "e_fac", "pairs", spec="hn"),
       C("pairs/e_g/none", "e_g", "pairs", spec="g", adjust="none"),
       C("pairs/e_g/reverse", "e_g", "pairs", spec="g", reverse=True),
       C("pairs/e_knha/df5", "e_knha", "pairs", prep="df5", spec="g"),
       C("pairs/e_rr/response", "e_rr", "pairs", spec="grp", type="response")]
    + [C("contrast/%s/%s" % (f, m), f, "contrast", spec="g", method=m)
       for f in ("e_g", "e_knha") for m in ("eff", "trt.vs.ctrl", "poly", "revpairwise")]
    + [C("contrast/%s/custom" % f, f, "contrast", spec="g", method=CUSTOM) for f in ("e_g", "e_knha", "e_mv")]
    + [C("pairs/e_gx/g-x1/at012", "e_gx", "pairs", prep="at012", spec="g * x1"),
       C("contrast/e_fac/eff", "e_fac", "contrast", spec="hn", method="eff"),
       C("contrast/e_fac/trt.vs.ctrl", "e_fac", "contrast", spec="hn", method="trt.vs.ctrl"),
       C("contrast/e_fac/poly", "e_fac", "contrast", spec="hn", method="poly")]
    + [C("contrast/e_gh/poly", "e_gh", "contrast", spec="g * h", method="poly")]
    + [C("joint_tests/%s" % f, f, "joint_tests") for f in ("e_g", "e_gx", "e_gix", "e_gh", "e_gph", "e_knha", "e_mv",
                                                          "e_fac", "e_xg", "e_xx", "e_x", "e_int")]
    + [C("test-joint/emmeans/%s" % f, f, "test_joint_emm", spec="g") for f in ("e_g", "e_knha", "e_mv")]
    + [C("test-joint/pairs/%s" % f, f, "test_joint_pairs", spec="g") for f in ("e_g", "e_knha", "e_mv")]
    + [C("test/emmeans/%s" % f, f, "test_emm", spec="g") for f in ("e_g", "e_knha")]
    + [C("grid/e_4", "e_4", "grid"), C("grid/e_s", "e_s", "grid"),
       C("emmeans/e_4/g", "e_4", "emmeans", spec="g"),
       C("pairs/e_4/rev", "e_4", "pairs", spec="g", reverse=True),
       C("contrast/e_4/revpairwise", "e_4", "contrast", spec="g", method="revpairwise"),
       C("pairs/e_4/rev-g*h", "e_gh", "pairs", spec="g * h", reverse=True),
       C("pairs/e_s", "e_s", "pairs", spec="s"), C("pairs/e_s/rev", "e_s", "pairs", spec="s", reverse=True),
       C("contrast/e_s/eff", "e_s", "contrast", spec="s", method="eff"),
       C("contrast/e_s/ctrl", "e_s", "contrast", spec="s", method="trt.vs.ctrl"),
       C("pairs/e_g/one", "e_g", "pairs", spec="1"),
       C("pairs/e_gx/negative-at", "e_gx", "pairs", prep="at012", spec="x1")]
    + [C("contrast/e_4/%s/tukey" % m, "e_4", "contrast", spec="g", method=m, adjust="tukey")
       for m in ("eff", "trt.vs.ctrl", "poly")]
    + [C("contrast/e_4/custom/tukey", "e_4", "contrast", spec="g", method={"c1": [1, -1, 0, 0]}, adjust="tukey")]
    + [C("%s/e_4/scheffe" % o, "e_4", o, spec="g", adjust="scheffe", **({"method": "trt.vs.ctrl"} if o == "contrast" else {}))
       for o in ("pairs", "contrast")]
    + [C("contrast/e_knha/eff/scheffe", "e_knha", "contrast", spec="g", method="eff", adjust="scheffe")]
    + [C("pairs/e_4/ci", "e_4", "pairs", spec="g", infer=[True, False]),
       C("pairs/e_4/ci-test-l90", "e_4", "pairs", spec="g", infer=[True, True], level=0.9),
       C("pairs/e_knha/ci", "e_knha", "pairs", spec="g", infer=[True, True]),
       C("pairs/e_g/ci-none", "e_g", "pairs", spec="g", adjust="none", infer=[True, False]),
       C("pairs/e_g/ci-bonf", "e_g", "pairs", spec="g", adjust="bonferroni", infer=[True, False]),
       C("pairs/e_g/ci-sidak", "e_g", "pairs", spec="g", adjust="sidak", infer=[True, False]),
       C("pairs/e_g/ci-scheffe", "e_g", "pairs", spec="g", adjust="scheffe", infer=[True, False]),
       C("contrast/e_4/eff/ci", "e_4", "contrast", spec="g", method="eff", infer=[True, False], level=0.9),
       C("pairs/e_rr/response/ci", "e_rr", "pairs", spec="grp", type="response", infer=[True, True])]
    + [C("emmeans/e_4/g/%s" % p, "e_4", "emmeans", prep=p, spec="g", type="response") for p in ("tranprobit", "transqrt")]
    + [C("pairs/e_4/%s/response" % p, "e_4", "pairs", prep=p, spec="g", type="response") for p in ("tranprobit", "transqrt")]
    + [C("regrid/e_rr", "e_rr", "regrid", spec="grp"), C("emtrends/e_gix", "e_gix", "emtrends", spec="g", var="x1")]
)

R_SCRIPT = r"""
suppressMessages({library(metafor); library(emmeans); library(jsonlite)})
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
for (nm in names(inp$data)) assign(nm, as.data.frame(lapply(inp$data[[nm]], function(v) unlist(lapply(v, function(z) if (is.null(z)) NA else z)))), globalenv())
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
num <- function(x) lapply(x, function(z) if (is.na(z)) NULL else if (is.infinite(z)) (if (z > 0) "Inf" else "-Inf") else z)
ser <- function(df) { df <- as.data.frame(df, check.names = FALSE); out <- list(); for (nm in names(df)) { v <- df[[nm]]; out[[nm]] <- if (is.numeric(v) || is.logical(v)) list(t = "n", v = num(v)) else list(t = "s", v = as.list(as.character(v))) }; out }
one <- function(c) {
  g <- do.call(emmprep, c(list(getfit(c$fit)), prep_args(c$prep)))
  sp <- if (!is.null(c$spec)) as.formula(paste("~", c$spec)) else NULL
  op <- c$op
  if (op == "grid") {
    q <- list(); for (nm in names(g@levels)) q[[paste0("levels$", nm)]] <- if (is.numeric(g@levels[[nm]])) list(t = "n", v = num(g@levels[[nm]])) else list(t = "s", v = as.list(g@levels[[nm]]))
    q$levelnames <- list(t = "s", v = as.list(names(g@levels))); q$nrow <- list(t = "n", v = list(nrow(g@grid)))
    q$linfct <- list(t = "n", v = num(as.numeric(g@linfct)), dim = dim(g@linfct)); q$colnames <- list(t = "s", v = as.list(colnames(g@linfct)))
    return(q)
  }
  if (op == "joint_tests") return(ser(joint_tests(g)))
  if (op == "emtrends") { emtrends(g, sp, var = c$var); return(NULL) }
  em <- if (!is.null(c$level)) emmeans(g, sp) else emmeans(g, sp)
  if (op == "emmeans") return(ser(summary(em, type = if (is.null(c$type)) "link" else c$type, level = if (is.null(c$level)) 0.95 else c$level)))
  inf <- if (is.null(c$infer)) c(FALSE, TRUE) else unlist(c$infer); lev <- if (is.null(c$level)) 0.95 else c$level
  if (op == "pairs") { o <- pairs(em, adjust = if (is.null(c$adjust)) "tukey" else c$adjust, reverse = isTRUE(c$reverse)); return(ser(summary(o, type = if (is.null(c$type)) "link" else c$type, infer = inf, level = lev))) }
  if (op == "contrast") { m <- if (is.character(c$method)) c$method else lapply(c$method, unlist); o <- if (is.null(c$adjust)) contrast(em, method = m) else contrast(em, method = m, adjust = c$adjust); return(ser(summary(o, infer = inf, level = lev))) }
  if (op == "test_joint_emm") return(ser(test(em, joint = TRUE)))
  if (op == "test_joint_pairs") return(ser(test(pairs(em), joint = TRUE)))
  if (op == "test_emm") return(ser(test(em)))
  if (op == "regrid") return(ser(summary(regrid(em))))
  stop("bad op")
}
res <- list()
for (c in inp$cases) res[[c$id]] <- tryCatch(list(ok = one(c)), error = function(e) list(error = conditionMessage(e)))
write(toJSON(res, auto_unbox = TRUE, null = "null", digits = NA), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres(tmp_path_factory):
    d = tmp_path_factory.mktemp("emm")
    (d / "in.json").write_text(json.dumps({
        "data": DATA, "fits": {k: v[0] for k, v in FITS.items()}, "prep": {k: v[0] for k, v in PREP.items()},
        "cases": CASES}))
    (d / "run.R").write_text(R_SCRIPT)
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    p = subprocess.run([RSCRIPT, "--vanilla", str(d / "run.R"), str(d / "in.json"), str(d / "out.json")],
                       capture_output=True, text=True, env=env, timeout=600)
    if p.returncode != 0:
        pytest.skip("R run failed: " + p.stderr[-500:])
    return json.loads((d / "out.json").read_text())


_fits = {}


def pyfit(name):
    if name not in _fits:
        _, ctor, dn, kw = FITS[name]
        raw = DATA[dn]
        dat = {k: np.array([np.nan if z is None else z for z in v]) if any(z is None for z in v) else np.array(v)
               for k, v in raw.items()}
        kw = dict(kw)
        kw.update(PY_ARGS[name](raw) if name in PY_ARGS else dict(yi="yi", vi="vi") if "xi" not in kw and "ai" not in kw else {})
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _fits[name] = getattr(mf, ctor)(data=dat, **kw)
    return _fits[name]


def num_of(v):
    return np.array([np.nan if z is None else (np.inf if z == "Inf" else -np.inf if z == "-Inf" else z)
                     for z in v["v"]], dtype=float)


def same_num(py, r, tol):
    py = np.asarray(py, dtype=float).ravel()
    assert py.shape == r.shape, (py, r)
    assert np.array_equal(np.isnan(py), np.isnan(r)), (py, r)
    assert np.array_equal(np.isinf(py), np.isinf(r)) and np.array_equal(py[np.isinf(py)], r[np.isinf(r)]), (py, r)
    f = ~(np.isnan(r) | np.isinf(r))
    a, b = tol
    assert np.all(np.abs(py[f] - r[f]) <= a + b * np.abs(r[f])), (py[f], r[f])


def same_col(py, rv):
    if rv["t"] == "s":
        got = [z if isinstance(z, str) else ("%.15g" % z) for z in np.atleast_1d(py).tolist()]
        assert got == rv["v"]
    else:
        same_num(py, num_of(rv), (1e-8, 1e-6))


def df_cmp(out, rq):
    assert list(out) == list(rq), (list(out), list(rq))
    for k, v in out.items():
        same_col(v, rq[k])


def run_py(c):
    g = mf.emmprep(pyfit(c["fit"]), **PREP[c["prep"]][1])
    op, sp = c["op"], c["spec"]
    if op == "emmeans":
        return g.emmeans(sp, type=c.get("type", "link"), level=c.get("level", 0.95))
    if op == "pairs":
        return g.pairs(sp, adjust=c.get("adjust", "tukey"), reverse=c.get("reverse", False), type=c.get("type", "link"),
                       level=c.get("level", 0.95), infer=tuple(c.get("infer", (False, True))))
    if op == "contrast":
        return g.contrast(sp, method=c["method"], adjust=c.get("adjust"), level=c.get("level", 0.95),
                          infer=tuple(c.get("infer", (False, True))))
    if op == "joint_tests":
        return g.joint_tests()
    if op == "test_joint_emm":
        return g.test(sp, joint=True)
    if op == "test_joint_pairs":
        return g.test(sp, joint=True, pairs=True)
    if op == "test_emm":
        return g.test(sp)
    if op == "regrid":
        return g.regrid(sp)
    if op == "emtrends":
        return g.emtrends(sp, var=c["var"])
    raise AssertionError(op)


@pytest.mark.parametrize("c", [c for c in CASES if c["op"] == "grid"], ids=lambda c: c["id"])
def test_grid(c, rres):
    r = rres[c["id"]]["ok"]
    g = mf.emmprep(pyfit(c["fit"]), **PREP[c["prep"]][1])
    lev = g.levels
    assert list(lev) == r["levelnames"]["v"]
    for k, v in lev.items():
        rv = r["levels$%s" % k]
        if rv["t"] == "s":
            assert [str(z) for z in v] == rv["v"]
        else:
            same_num(v, num_of(rv), (1e-12, 1e-10))
    lin = np.atleast_2d(np.asarray(g.linfct, dtype=float))
    assert lin.shape[0] == r["nrow"]["v"][0]
    assert list(g.names) == r["colnames"]["v"]
    rl = r["linfct"]
    assert list(lin.shape) == list(rl["dim"])
    same_num(lin.ravel(order="F"), num_of(rl), (1e-12, 1e-10))


@pytest.mark.parametrize("c", [c for c in CASES if c["op"] not in ("grid", "emtrends")], ids=lambda c: c["id"])
def test_table(c, rres):
    r = rres[c["id"]]
    if "error" in r:
        with pytest.raises(Exception) as ei:
            run_py(c)
        assert " ".join(str(ei.value).split()) == " ".join(r["error"].split())
        return
    df_cmp(run_py(c), r["ok"])


def test_emtrends_stops_like_r(rres):
    c = [c for c in CASES if c["op"] == "emtrends"][0]
    r = rres[c["id"]]
    assert "error" in r
    with pytest.raises(Exception) as ei:
        run_py(c)
    assert " ".join(str(ei.value).split()) == " ".join(r["error"].split())
