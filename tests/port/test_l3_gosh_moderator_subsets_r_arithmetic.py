# SPDX-License-Identifier: GPL-2.0-or-later
"""gosh() of a moderator model with an uncentred moderator (BCG, first k studies, ablat, DL, RR): R refits every subset with rma.uni(), whose
matrix arithmetic (LINPACK .invcalc, BLAS call order) the port reproduces only inside rma_uni._r_linalg_scope().  gosh() ran its subset fits
outside that scope, so the QE of the ill-conditioned 3-study subset (studies 1, 3, 6: two distinct moderator values) was 2.3e-11 away from R's
(relative 7e-10; tolerance rtol 1e-10, atol 1e-12) and I2 5.9e-11.  Every column of res compared with live Rscript (metafor 5.3-4) at that tolerance."""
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
ABLAT = [44., 55, 42, 52, 13, 44, 19, 13, 27, 42, 18, 33, 33]
KS = [6, 7, 8, 9]
R_SCRIPT = r"""
.libPaths(c(Sys.getenv("METAFOR_R_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
res <- list()
for (k in unlist(inp$ks)) {
  i <- seq_len(k)
  fit <- rma(measure = "RR", ai = unlist(inp$ai)[i], bi = unlist(inp$bi)[i], ci = unlist(inp$ci)[i], di = unlist(inp$di)[i],
             mods = ~ ablat, data = data.frame(ablat = unlist(inp$ablat)[i]), method = "DL")
  g <- suppressWarnings(gosh(fit, progbar = FALSE))
  res[[as.character(k)]] <- lapply(as.list(g$res), function(v) lapply(as.numeric(v), function(z) if (is.na(z)) "NA" else z))
}
write(toJSON(res, auto_unbox = TRUE, digits = NA), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres():
    d = pathlib.Path(tempfile.mkdtemp(prefix="rgosh"))
    try:
        (d / "s.R").write_text(R_SCRIPT)
        (d / "in.json").write_text(json.dumps({"ks": KS, "ai": AI, "bi": BI, "ci": CI, "di": DI, "ablat": ABLAT}))
        p = subprocess.run([RSCRIPT, str(d / "s.R"), (d / "in.json").read_text(), str(d / "out.json")], capture_output=True,
                           text=True, env=dict(os.environ, METAFOR_R_LIB=RLIB, R_LIBS_SITE="", R_LIBS=RLIB), timeout=900)
        assert p.returncode == 0, p.stderr
        return json.loads((d / "out.json").read_text())
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


def _cv(v):
    return np.array([np.nan if z == "NA" else z for z in v], float)


@pytest.mark.parametrize("k", KS)
@pytest.mark.parametrize("col", ["QE", "I2", "H2", "tau2", "tau", "k"])
def test_gosh_moderator_columns_match_r(rres, k, col):
    i = slice(0, k)
    fit = mf.rma(measure="RR", method="DL", ai=np.array(AI[i]), bi=np.array(BI[i]), ci=np.array(CI[i]), di=np.array(DI[i]),
                 mods=np.array(ABLAT[i]).reshape(-1, 1))
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        g = mf.gosh(fit, progbar=False)
    r = _cv(rres[str(k)][col])
    p = np.asarray(g["res"][col], float)
    assert p.shape == r.shape
    np.testing.assert_array_equal(np.isnan(p), np.isnan(r))
    ok = ~np.isnan(r)
    np.testing.assert_allclose(p[ok], r[ok], rtol=1e-10, atol=1e-12)
