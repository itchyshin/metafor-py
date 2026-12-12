# SPDX-License-Identifier: GPL-2.0-or-later
"""emmprep()/emmeans() on a two-factor fit: row order (first factor fastest), df = Inf (not NaN) and by-specs
('g | h', 'h | g') against one live Rscript call (metafor 5.3-4 + emmeans). Skips without R."""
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

D = {"yi": [0.12, -0.31, 0.45, 0.08, 0.27, -0.05, 0.62, 0.19, 0.33, -0.12, 0.51, 0.02],
     "vi": [0.04, 0.025, 0.06, 0.015, 0.032, 0.048, 0.071, 0.02, 0.055, 0.036, 0.044, 0.028],
     "g": ["a", "b", "c"] * 4, "h": ["u", "u", "u", "v", "v", "v"] * 2}
SPECS = ["g", "h", "g * h", "h * g", "g | h", "h | g"]

R_SCRIPT = r"""
suppressMessages({library(metafor); library(emmeans); library(jsonlite)})
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
D <- as.data.frame(lapply(inp$D, unlist))
g <- emmprep(rma(yi, vi, mods = ~ g * h, data = D))
res <- list()
for (s in inp$specs) {
  d <- as.data.frame(summary(emmeans(g, as.formula(paste("~", s)))), check.names = FALSE)
  res[[s]] <- lapply(d, function(v) if (is.numeric(v)) lapply(v, function(z) if (is.infinite(z)) "Inf" else z) else as.list(as.character(v)))
}
write(toJSON(res, auto_unbox = TRUE, digits = NA), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres(tmp_path_factory):
    d = tmp_path_factory.mktemp("emmby")
    (d / "in.json").write_text(json.dumps({"D": D, "specs": SPECS}))
    (d / "run.R").write_text(R_SCRIPT)
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    p = subprocess.run([RSCRIPT, "--vanilla", str(d / "run.R"), str(d / "in.json"), str(d / "out.json")],
                       capture_output=True, text=True, env=env, timeout=600)
    if p.returncode != 0:
        pytest.skip("R run failed: " + p.stderr[-500:])
    return json.loads((d / "out.json").read_text())


@pytest.mark.parametrize("spec", SPECS)
def test_emmeans_table_matches_r(spec, rres):
    dat = {k: np.array(v) for k, v in D.items()}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = mf.rma_uni(yi="yi", vi="vi", mods="~ g * h", data=dat)
    out = mf.emmprep(fit).emmeans(spec)
    r = rres[spec]
    assert list(out) == list(r)
    for k, rv in r.items():
        got = np.atleast_1d(out[k]).tolist()
        if isinstance(rv[0], str) and rv[0] not in ("Inf", "-Inf"):
            assert [z if isinstance(z, str) else "%.15g" % z for z in got] == rv
        else:
            rr = np.array([np.inf if z == "Inf" else z for z in rv], dtype=float)
            gg = np.asarray(got, dtype=float)
            assert not np.isnan(gg).any(), (k, gg)
            fin = np.isfinite(rr)
            assert np.array_equal(np.isinf(gg), np.isinf(rr))
            assert np.all(np.abs(gg[fin] - rr[fin]) <= 1e-8 + 1e-6 * np.abs(rr[fin]))
