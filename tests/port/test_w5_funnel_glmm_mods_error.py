# SPDX-License-Identifier: GPL-2.0-or-later
"""14 Dec 2026 (lane py-plots-profile): funnel() of an rma.glmm model WITH moderators.  R: funnel.rma() calls rstandard() (or rstudent(), type = "rstudent") on
the model and stops with R's own UseMethod error because no such method exists for rma.glmm.  The port stopped with its own NotImplementedInPort text.
The expected text comes from live R (metafor 5.3-4); the test fails on the code before the fix."""
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import warnings

import matplotlib
matplotlib.use("Agg")
import pytest

import metafor as mf

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")
R_SCRIPT = r"""
.libPaths(c(Sys.getenv("METAFOR_R_LIB"), .libPaths())); suppressMessages({library(metafor); library(jsonlite)}); pdf(NULL)
d <- dat.bcg[1:8, ]
m <- rma.glmm(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = d, mods = ~ ablat, measure = "OR", model = "UM.FS")
msg <- function(ty) tryCatch({funnel(m, type = ty); "no error"}, error = function(e) conditionMessage(e))
write(toJSON(list(data = d[c("tpos", "tneg", "cpos", "cneg", "ablat")], rstandard = msg("rstandard"), rstudent = msg("rstudent")), auto_unbox = TRUE, digits = NA, dataframe = "columns"), commandArgs(TRUE)[1])
"""


@pytest.fixture(scope="module")
def rres():
    d = pathlib.Path(tempfile.mkdtemp(prefix="rfg"))
    try:
        (d / "s.R").write_text(R_SCRIPT)
        p = subprocess.run([RSCRIPT, str(d / "s.R"), str(d / "out.json")], capture_output=True, text=True, env=dict(os.environ, METAFOR_R_LIB=RLIB), timeout=900)
        assert p.returncode == 0, p.stderr
        return json.loads((d / "out.json").read_text())
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


def _port_error(r, ty):
    D = r["data"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = mf.rma_glmm(ai=D["tpos"], bi=D["tneg"], ci=D["cpos"], di=D["cneg"], data=dict(ablat=D["ablat"]), mods="~ablat", measure="OR", model="UM.FS")
        try:
            mf.funnel(m, type=ty, draw=False)
        except Exception as e:  # noqa: BLE001
            return str(e)
    return "no error"


@pytest.mark.parametrize("ty", ["rstandard", "rstudent"])
def test_funnel_glmm_mods_error_text(rres, ty):
    assert rres[ty].startswith("no applicable method for")
    assert _port_error(rres, ty) == rres[ty]
