# SPDX-License-Identifier: GPL-2.0-or-later
"""gosh(parallel = "snow", cl = <cluster>): R fits the subsets on the cluster object, the port on an executor (its documented stand-in for the
cluster); the result is the serial result.  Compared with live Rscript (metafor 5.3-4, parallel::makeCluster(1)): every column of res, for an
intercept-only DL model (closed forms), a REML model (refits) and a moderator model (refits in R's arithmetic).  This is the one argument row
of the argsweep comparison that was not run (gosh.rma cl: needs a cluster object)."""
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import warnings
from concurrent.futures import ThreadPoolExecutor

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

import metafor as mf

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")

AI = [4, 6, 3, 62, 33, 180, 8, 505.]
BI = [119, 300, 228, 13536, 5036, 1361, 2537, 87886.]
CI = [11, 29, 11, 248, 47, 372, 10, 499.]
DI = [128, 274, 209, 12619, 5761, 1079, 619, 87892.]
ABLAT = [44., 55, 42, 52, 13, 44, 19, 13]
CASES = {"dl": dict(method="DL", mods=False), "reml": dict(method="REML", mods=False), "dl-mods": dict(method="DL", mods=True)}
R_SCRIPT = r"""
.libPaths(c(Sys.getenv("METAFOR_R_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite); library(parallel)})
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
cl <- makeCluster(1); on.exit(stopCluster(cl))
res <- list()
for (c in inp$cases) {
  d <- data.frame(ablat = unlist(inp$ablat))
  fit <- if (c$mods) rma(measure = "RR", ai = unlist(inp$ai), bi = unlist(inp$bi), ci = unlist(inp$ci), di = unlist(inp$di), mods = ~ ablat, data = d, method = c$method)
         else rma(measure = "RR", ai = unlist(inp$ai), bi = unlist(inp$bi), ci = unlist(inp$ci), di = unlist(inp$di), method = c$method)
  g <- suppressWarnings(gosh(fit, progbar = FALSE, parallel = "snow", ncpus = 2, cl = cl))
  res[[c$id]] <- lapply(as.list(g$res), function(v) lapply(as.numeric(v), function(z) if (is.na(z)) "NA" else z))
}
write(toJSON(res, auto_unbox = TRUE, digits = NA), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres():
    d = pathlib.Path(tempfile.mkdtemp(prefix="rgcl"))
    try:
        (d / "s.R").write_text(R_SCRIPT)
        cases = [{"id": k, "method": v["method"], "mods": v["mods"]} for k, v in CASES.items()]
        (d / "in.json").write_text(json.dumps({"ai": AI, "bi": BI, "ci": CI, "di": DI, "ablat": ABLAT, "cases": cases}))
        p = subprocess.run([RSCRIPT, str(d / "s.R"), (d / "in.json").read_text(), str(d / "out.json")], capture_output=True,
                           text=True, env=dict(os.environ, METAFOR_R_LIB=RLIB, R_LIBS_SITE="", R_LIBS=RLIB), timeout=900)
        assert p.returncode == 0, p.stderr
        return json.loads((d / "out.json").read_text())
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


def _cv(v):
    return np.array([np.nan if z == "NA" else z for z in v], float)


@pytest.mark.parametrize("cid", list(CASES))
def test_gosh_with_cluster_matches_r(rres, cid):
    c = CASES[cid]
    kw = dict(mods=np.array(ABLAT).reshape(-1, 1)) if c["mods"] else {}
    fit = mf.rma(measure="RR", method=c["method"], ai=np.array(AI), bi=np.array(BI), ci=np.array(CI), di=np.array(DI), **kw)
    with warnings.catch_warnings(), ThreadPoolExecutor(max_workers=2) as ex:
        warnings.simplefilter("ignore")
        g = mf.gosh(fit, progbar=False, parallel="snow", ncpus=2, cl=ex)
        s = mf.gosh(fit, progbar=False)
    for col, v in rres[cid].items():
        r = _cv(v)
        col = {"ablat": "X"}.get(col, col)      # R names the moderator column by the formula term, the port by the matrix argument
        p = np.asarray(g["res"][col], float)
        assert p.shape == r.shape
        np.testing.assert_array_equal(np.isnan(p), np.isnan(r))
        ok = ~np.isnan(r)
        np.testing.assert_allclose(p[ok], r[ok], rtol=1e-10, atol=1e-12)
        np.testing.assert_array_equal(np.asarray(g["res"][col], float), np.asarray(s["res"][col], float))   # the cluster gives the serial result
