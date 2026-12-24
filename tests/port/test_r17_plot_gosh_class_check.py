# SPDX-License-Identifier: GPL-2.0-or-later
"""plot_gosh() (R: plot.gosh.rma) on something that is not a gosh() result: R's .chkclass() message comes first, before
match.arg(het).  Error text compared with a live Rscript call (metafor 5.3-4); skipped when R or the library is missing."""
import json
import os
import pathlib
import shutil
import subprocess
import tempfile

import numpy as np
import pytest

import metafor as mf

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")

YI = [0.12, -0.31, 0.45, 0.08, 0.27, -0.05, 0.62, 0.19]
VI = [0.04, 0.025, 0.06, 0.015, 0.032, 0.048, 0.071, 0.02]

R_SCRIPT = r"""
.libPaths(c(Sys.getenv("METAFOR_R_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
yi <- c(0.12, -0.31, 0.45, 0.08, 0.27, -0.05, 0.62, 0.19); vi <- c(0.04, 0.025, 0.06, 0.015, 0.032, 0.048, 0.071, 0.02)
m <- rma(yi, vi)
f <- metafor:::plot.gosh.rma
msg <- function(expr) tryCatch({expr; NA_character_}, error = function(e) conditionMessage(e))
res <- list(model = msg(f(m)), model_badhet = msg(f(m, het = "zz")), number = msg(f(1)), string = msg(f("a")),
            list = msg(f(list(1))), null = msg(f(NULL)),
            gosh_badhet = msg(f(gosh(m, progbar = FALSE, subsets = 20), het = "zz")),
            gosh_tau2_fe = msg(f(gosh(rma(yi, vi, method = "FE"), progbar = FALSE, subsets = 20), het = "tau2")))
write(toJSON(res, auto_unbox = TRUE, null = "null"), commandArgs(TRUE)[1])
"""


@pytest.fixture(scope="module")
def rres():
    d = pathlib.Path(tempfile.mkdtemp(prefix="rpg"))
    try:
        (d / "s.R").write_text(R_SCRIPT)
        p = subprocess.run([RSCRIPT, str(d / "s.R"), str(d / "out.json")], capture_output=True, text=True,
                           env=dict(os.environ, METAFOR_R_LIB=RLIB), timeout=600)
        assert p.returncode == 0, p.stderr
        return json.loads((d / "out.json").read_text())
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


def _msg(f):
    try:
        f()
    except Exception as e:     # noqa: BLE001 - the text is what is compared
        return str(e)
    return None


def test_plot_gosh_class_check_matches_r(rres):
    m = mf.rma(YI, VI)
    g = mf.gosh(m, progbar=False, subsets=20, seed=1)
    got = {
        "model": _msg(lambda: mf.plot_gosh(m, draw=False)),
        "model_badhet": _msg(lambda: mf.plot_gosh(m, het="zz", draw=False)),
        "number": _msg(lambda: mf.plot_gosh(1, draw=False)),
        "string": _msg(lambda: mf.plot_gosh("a", draw=False)),
        "list": _msg(lambda: mf.plot_gosh([1], draw=False)),
        "null": _msg(lambda: mf.plot_gosh(None, draw=False)),
        "gosh_badhet": _msg(lambda: mf.plot_gosh(g, het="zz", draw=False)),
    }
    for k, v in got.items():
        assert v == rres[k], (k, v, rres[k])
    mfe = mf.rma(YI, VI, method="FE")
    gfe = mf.gosh(mfe, progbar=False, subsets=20, seed=1)
    assert _msg(lambda: mf.plot_gosh(gfe, het="tau2", draw=False)) == rres["gosh_tau2_fe"]
