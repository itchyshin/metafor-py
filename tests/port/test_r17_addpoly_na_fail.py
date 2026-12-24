# SPDX-License-Identifier: GPL-2.0-or-later
"""addpoly.default() with a missing estimate under options(na.action = "na.fail"): R stops with "Missing values in results.";
na.omit drops the polygon; without a missing value na.fail is harmless.  Outcome and error text compared with a live Rscript
call (metafor 5.3-4).  (na.exclude / na.pass: R stops with an internal "'from' must be a finite number" -- not copied, not tested.)"""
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

YI = [0.12, -0.31, 0.45, 0.08, 0.27, -0.05, 0.62, 0.19]
VI = [0.04, 0.025, 0.06, 0.015, 0.032, 0.048, 0.071, 0.02]
# id -> (na.action, estimates, vi-NA instead)
CASES = {
    "omit_na_x": ("na.omit", [0.2, None, 0.3]),
    "fail_na_x": ("na.fail", [0.2, None, 0.3]),
    "fail_na_x_first": ("na.fail", [None, 0.2, 0.3]),
    "fail_no_na": ("na.fail", [0.2, 0.1, 0.3]),
    "omit_no_na": ("na.omit", [0.2, 0.1, 0.3]),
}
R_SCRIPT = r"""
.libPaths(c(Sys.getenv("METAFOR_R_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
m <- rma(unlist(inp$yi), unlist(inp$vi)); pdf(NULL); res <- list()
for (c in inp$cases) {
  options(na.action = c$na)
  forest(m, rows = 8:1)
  x <- sapply(c$x, function(v) if (is.null(v)) NA_real_ else v)
  res[[c$id]] <- tryCatch({addpoly(x, sei = c(0.1, 0.1, 0.1), rows = c(-1.5, -2.5, -3.5), mlab = c("a", "b", "c")); "ok"},
                          error = function(e) conditionMessage(e))
}
write(toJSON(res, auto_unbox = TRUE), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres():
    d = pathlib.Path(tempfile.mkdtemp(prefix="rap"))
    try:
        (d / "s.R").write_text(R_SCRIPT)
        cases = [{"id": k, "na": v[0], "x": v[1]} for k, v in CASES.items()]
        (d / "in.json").write_text(json.dumps({"yi": YI, "vi": VI, "cases": cases}))
        p = subprocess.run([RSCRIPT, str(d / "s.R"), (d / "in.json").read_text(), str(d / "out.json")], capture_output=True,
                           text=True, env=dict(os.environ, METAFOR_R_LIB=RLIB), timeout=600)
        assert p.returncode == 0, p.stderr
        return json.loads((d / "out.json").read_text())
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


@pytest.mark.parametrize("cid", list(CASES))
def test_addpoly_na_action_matches_r(rres, cid):
    na, x = CASES[cid]
    fo = mf.forest(mf.rma(YI, VI), rows=np.arange(8, 0, -1), draw=False)
    old = mf.set_na_action(na)
    try:
        try:
            mf.addpoly(np.array([np.nan if v is None else v for v in x]), sei=[0.1, 0.1, 0.1], rows=[-1.5, -2.5, -3.5],
                       mlab=["a", "b", "c"], trace=fo["trace"], draw=False)
            got = "ok"
        except Exception as e:     # noqa: BLE001 - the text is what is compared
            got = str(e)
    finally:
        mf.set_na_action(old)
    assert got == rres[cid]
