# SPDX-License-Identifier: GPL-2.0-or-later
"""print(regtest(..., model = "lm", ret.fit = TRUE)) against R (metafor 5.3-4): R prints print(summary(<lm>)).  One live
Rscript call per run; skipped when Rscript or the 5.3-4 library is missing.  Text compared exactly (line by line)."""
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

YI = [0.12, -0.31, 0.45, 0.08, 0.27, -0.05, 0.62, 0.19, 0.33, -0.12, 0.51, 0.02]
VI = [0.04, 0.025, 0.06, 0.015, 0.032, 0.048, 0.071, 0.02, 0.055, 0.036, 0.044, 0.028]
X1 = [1.2, 0.4, 2.1, 0.9, 1.6, 0.2, 2.5, 1.1, 1.9, 0.6, 2.2, 0.8]
NI = [40, 62, 25, 80, 47, 33, 21, 75, 28, 44, 36, 55]
BIG = {"yi": [1.5, 2.4, 0.3, 1.9, -0.8, 2.2, 3.1, 0.6, 1.1, 2.8, 1.7, 0.2],
       "vi": [0.0004, 0.0009, 0.0003, 0.0016, 0.00025, 0.0011, 0.0007, 0.0002, 0.0013, 0.0008, 0.00045, 0.0006]}

# id -> (yi, vi, mods or None, k, predictor, R args)
CASES = {
    "sei_12": (YI, VI, None, 12, "sei", ""),
    "vi_12": (YI, VI, None, 12, "vi", ""),
    "sei_mod_12": (YI, VI, X1, 12, "sei", ""),
    "sei_k6": (YI[:6], VI[:6], None, 6, "sei", ""),
    "sei_k7": (YI[:7], VI[:7], None, 7, "sei", ""),
    "sei_k4_mod": (YI[:4], VI[:4], X1[:4], 4, "sei", ""),
    "ni_12": (YI, VI, None, 12, "ni", ""),
    "sqrtninv_12": (YI, VI, None, 12, "sqrtninv", ""),
    "equal_vi_ni": (YI, [0.03] * 12, None, 12, "ni", ""),
    "tiny_vi": (BIG["yi"], BIG["vi"], None, 12, "sei", ""),
    "tiny_vi_vi": (BIG["yi"], BIG["vi"], None, 12, "vi", ""),
}

R_SCRIPT = r"""
.libPaths(c(Sys.getenv("METAFOR_R_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
res <- list()
for (c in inp$cases) res[[c$id]] <- tryCatch({
  yi <- unlist(c$yi); vi <- unlist(c$vi); ni <- unlist(inp$ni)[seq_along(yi)]
  if (is.null(c$mods)) {
    r <- regtest(yi, vi, ni = ni, model = "lm", predictor = c$predictor, ret.fit = TRUE)
  } else {
    m <- rma(yi, vi, mods = unlist(c$mods))
    r <- regtest(m, model = "lm", predictor = c$predictor, ret.fit = TRUE)
  }
  list(out = paste(capture.output(print(r)), collapse = "\n"))
}, error = function(e) list(error = conditionMessage(e)))
write(toJSON(res, auto_unbox = TRUE, null = "null"), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres():
    d = pathlib.Path(tempfile.mkdtemp(prefix="rrt"))
    try:
        cases = [{"id": k, "yi": v[0], "vi": v[1], "mods": v[2], "predictor": v[4]} for k, v in CASES.items()]
        (d / "in.json").write_text(json.dumps({"cases": cases, "ni": NI}))
        (d / "s.R").write_text(R_SCRIPT)
        env = dict(os.environ, METAFOR_R_LIB=RLIB)
        p = subprocess.run([RSCRIPT, str(d / "s.R"), (d / "in.json").read_text(), str(d / "out.json")], capture_output=True,
                           text=True, env=env, timeout=600)
        assert p.returncode == 0, p.stderr
        return json.loads((d / "out.json").read_text())
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


@pytest.mark.parametrize("cid", list(CASES))
def test_regtest_lm_retfit_print_matches_r(rres, cid):
    yi, vi, mods, k, pred, _ = CASES[cid]
    assert "out" in rres[cid], rres[cid]
    ni = np.array(NI[:k], dtype=float)
    if mods is None:
        r = mf.regtest(yi, vi=vi, ni=ni, model="lm", predictor=pred, ret_fit=True)
    else:
        r = mf.regtest(mf.rma(yi, vi, mods=np.array(mods)), model="lm", predictor=pred, ret_fit=True)
    txt = mf.render_regtest(r)
    got = txt.split("\n")
    want = rres[cid]["out"].split("\n")
    # capture.output() drops the trailing empty element that print's final newline gives
    while got and got[-1] == "":
        got.pop()
    while want and want[-1] == "":
        want.pop()
    assert got == want
