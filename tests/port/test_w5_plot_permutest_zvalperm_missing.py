# SPDX-License-Identifier: GPL-2.0-or-later
"""14 Dec 2026 (lane py-plots-profile): plot() of a permutest.rma.uni result whose 'zval.perm' field is missing.  R reads ``perm1 <- x$zval.perm[beta]`` (NULL),
then ``seq_len(ncol(perm1))`` stops with R's internal message 'argument must be coercible to non-negative integer'.  The port stopped with a raw numpy
IndexError ('index 1 is out of bounds ...').  The expected text comes from live R (metafor 5.3-4); the test fails on the code before the fix."""
import copy
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import warnings

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

import metafor as mf
from metafor.tr_missing_plot_methods import plot_permutest

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")
R_SCRIPT = r"""
.libPaths(c(Sys.getenv("METAFOR_R_LIB"), .libPaths())); suppressMessages({library(metafor); library(jsonlite)}); pdf(NULL)
d6 <- dat.bcg[1:6, ]; d6 <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = d6)
r_mod <- rma(yi, vi, mods = ~ablat, data = d6); pt <- permutest(r_mod, exact = TRUE, progbar = FALSE)
pt$zval.perm <- NULL
msg <- tryCatch({suppressWarnings(plot(pt)); "no error"}, error = function(e) conditionMessage(e))
pq <- permutest(r_mod, exact = TRUE, progbar = FALSE); pq$QM.perm <- NULL
msg2 <- tryCatch({plot(pq, QM = TRUE); "no error"}, error = function(e) conditionMessage(e))
write(toJSON(list(data = d6[c("yi", "vi", "ablat")], msg = msg, msg_qm = msg2), auto_unbox = TRUE, digits = NA, dataframe = "columns"), commandArgs(TRUE)[1])
"""


@pytest.fixture(scope="module")
def rres():
    d = pathlib.Path(tempfile.mkdtemp(prefix="rpp"))
    try:
        (d / "s.R").write_text(R_SCRIPT)
        p = subprocess.run([RSCRIPT, str(d / "s.R"), str(d / "out.json")], capture_output=True, text=True, env=dict(os.environ, METAFOR_R_LIB=RLIB), timeout=900)
        assert p.returncode == 0, p.stderr
        return json.loads((d / "out.json").read_text())
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


def _perm(r):
    D = r["data"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = mf.rma_uni(np.asarray(D["yi"], float), np.asarray(D["vi"], float), mods=np.asarray(D["ablat"], float).reshape(-1, 1))
        return mf.permutest(m, exact=True, progbar=False)


def test_zval_perm_missing_error_text(rres):
    pt = _perm(rres)
    pt0 = copy.copy(pt)
    pt0.zval_perm = None
    assert rres["msg"] == "argument must be coercible to non-negative integer"
    with pytest.raises(Exception) as ei:
        plot_permutest(pt0, draw=False)
    assert str(ei.value) == rres["msg"]


def test_qm_perm_missing_is_not_an_error(rres):
    """the sibling check R does have: QM.perm removed with QM = TRUE returns (no error)."""
    assert rres["msg_qm"] == "no error"
    pq = copy.copy(_perm(rres))
    pq.QM_perm = None
    plot_permutest(pq, QM=True, draw=False)
