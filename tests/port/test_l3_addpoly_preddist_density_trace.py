# SPDX-License-Identifier: GPL-2.0-or-later
"""addpoly.default(preddist = <numeric draws>): R builds the density of the draws with density(x) (inside try()), a traced call that
comes first in addpoly(); the port computed the density but did not record the call, so the primitive sequence had one call fewer
(plot-data comparison case addpoly/u13_DL/default-preddist-draws-dist: R 72 calls, port 71).  Compared with live Rscript (metafor 5.3-4):
the sequence of recorded primitive names of the addpoly step, the arguments and returned x of the density call, and the polygon data."""
import json
import os
import pathlib
import shutil
import subprocess
import tempfile

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

import metafor as mf

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")

AI = [4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27.]
BI = [119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886.]
CI = [11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29.]
DI = [128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825.]
DRAWS = [-1.51, -1.285, -1.15, -1.06, -0.97, -0.9025, -0.835, -0.79, -0.745, -0.7, -0.6775, -0.6325, -0.5875, -0.52, -0.475, -0.4075,
         -0.3175, -0.2275, -0.07, 0.155]
CASES = {                                   # id -> addpoly arguments
    "dist": dict(predstyle="dist"),
    "shade": dict(predstyle="shade"),
    "dist-pi-given": dict(predstyle="dist", pi_lb=-1.4, pi_ub=0.05),
}
R_SCRIPT = r"""
.libPaths(c(Sys.getenv("METAFOR_R_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
ns <- asNamespace("metafor"); E <- new.env(parent = parent.env(ns)); E$.tr <- list()
for (nm in ls(ns, all.names = TRUE)) { o <- get(nm, envir = ns); if (is.function(o)) environment(o) <- E; assign(nm, o, envir = E) }
mk <- function(fn, getter) {
  orig <- getter(fn)
  E[[fn]] <- function(...) {
    a <- list(...)
    rv <- orig(...)
    rec <- list(fn = fn)
    if (fn == "density") { rec$x <- as.list(unname(a[[1]])); rec$ret_x <- as.list(unname(rv$x)); rec$ret_y <- as.list(unname(rv$y)) }
    if (fn == "polygon") { nm <- names(a); if (is.null(nm)) nm <- rep("", length(a)); xi <- if ("x" %in% nm) which(nm == "x")[1] else which(nm == "")[1]; yi2 <- if ("y" %in% nm) which(nm == "y")[1] else which(nm == "")[2]; rec$x <- as.list(unname(a[[xi]])); rec$y <- as.list(unname(a[[yi2]])) }
    assign(".tr", c(get(".tr", envir = E), list(rec)), envir = E)
    invisible(rv)
  }
}
for (fn in c("text", "polygon", "lines", "segments", "arrows", "points", "axis", "abline", "rect", "mtext", "title", "legend", "plot"))
  mk(fn, function(f) get(f, envir = asNamespace("graphics")))
mk("density", function(f) get(f, envir = asNamespace("stats")))
pdf(NULL); res <- list()
yi <- NULL
for (c in inp$cases) {
  fit <- rma(measure = "RR", ai = unlist(inp$ai), bi = unlist(inp$bi), ci = unlist(inp$ci), di = unlist(inp$di), method = "DL")
  E$forest(fit, addfit = FALSE, ylim = c(-3, 16), rows = 3:15)
  n0 <- length(E$.tr)
  args <- c(list(x = -0.7, rows = 1, preddist = unlist(inp$draws), ci.lb = -1, ci.ub = -0.4), c$args)
  do.call(E$addpoly.default, args)
  res[[c$id]] <- E$.tr[(n0 + 1):length(E$.tr)]
}
write(toJSON(res, auto_unbox = TRUE, digits = NA), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres():
    d = pathlib.Path(tempfile.mkdtemp(prefix="rpd"))
    try:
        (d / "s.R").write_text(R_SCRIPT)
        cases = [{"id": k, "args": {a.replace("_", "."): b for a, b in v.items()}} for k, v in CASES.items()]
        (d / "in.json").write_text(json.dumps({"ai": AI, "bi": BI, "ci": CI, "di": DI, "draws": DRAWS, "cases": cases}))
        p = subprocess.run([RSCRIPT, str(d / "s.R"), (d / "in.json").read_text(), str(d / "out.json")], capture_output=True,
                           text=True, env=dict(os.environ, METAFOR_R_LIB=RLIB, R_LIBS_SITE="", R_LIBS=RLIB), timeout=900)
        assert p.returncode == 0, p.stderr
        return json.loads((d / "out.json").read_text())
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


def _port(args):
    fit = mf.rma(measure="RR", method="DL", ai=np.array(AI), bi=np.array(BI), ci=np.array(CI), di=np.array(DI))
    fo = mf.forest(fit, addfit=False, ylim=[-3, 16], rows=list(range(3, 16)), draw=False)
    n0 = len(fo["trace"].records)
    mf.addpoly(np.array([-0.7]), rows=1, preddist=np.array(DRAWS), ci_lb=np.array([-1.0]), ci_ub=np.array([-0.4]),
               trace=fo["trace"], draw=False, **args)
    return fo["trace"].records[n0:]


@pytest.mark.parametrize("cid", list(CASES))
def test_density_call_recorded_in_r_order(rres, cid):
    rr = rres[cid]
    pr = _port(CASES[cid])
    assert [r["fn"] for r in pr] == [r["fn"] for r in rr]


@pytest.mark.parametrize("cid", list(CASES))
def test_density_call_matches_r(rres, cid):
    rr = [r for r in rres[cid] if r["fn"] == "density"]
    pr = [r for r in _port(CASES[cid]) if r["fn"] == "density"]
    assert len(rr) == len(pr) == 1
    np.testing.assert_allclose(np.asarray(pr[0]["args"]["x"], float), np.asarray(rr[0]["x"], float), rtol=1e-14, atol=0)
    np.testing.assert_allclose(np.asarray(pr[0]["ret"]["x"], float), np.asarray(rr[0]["ret_x"], float), rtol=1e-10, atol=1e-12)
    np.testing.assert_allclose(np.asarray(pr[0]["ret"]["y"], float), np.asarray(rr[0]["ret_y"], float), rtol=1e-10, atol=1e-12)


@pytest.mark.parametrize("cid", list(CASES))
def test_polygons_match_r(rres, cid):
    rr = [r for r in rres[cid] if r["fn"] == "polygon"]
    pr = [r for r in _port(CASES[cid]) if r["fn"] == "polygon"]
    assert len(rr) == len(pr)
    for a, b in zip(pr, rr):
        np.testing.assert_allclose(np.asarray(a["args"]["x"], float), np.asarray(b["x"], float), rtol=1e-10, atol=1e-12)
        np.testing.assert_allclose(np.asarray(a["args"]["y"], float), np.asarray(b["y"], float), rtol=1e-10, atol=1e-12)
