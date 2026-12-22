"""plot.profile.rma() of profile(fit, sqrt=TRUE): R's default main and xlab say tau, not tau^2 (live R 5.3-4)."""
import json
import os
import shutil
import subprocess
import tempfile

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

import metafor as mf

RSCRIPT = "Rscript"
RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
R_ENV = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
R_CODE = r'''
suppressMessages(library(metafor))
d <- escalc("RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
f <- rma(yi, vi, data=d, method="REML")
out <- list(yi=d$yi, vi=d$vi)
for (s in c(TRUE, FALSE)) {
  p <- profile(f, sqrt=s, progbar=FALSE, plot=FALSE)
  out[[if (s) "sqrt" else "plain"]] <- list(xlab=paste(deparse(p$xlab), collapse=""), main=paste(deparse(p$title), collapse=""))
}
cat(jsonlite::toJSON(out, auto_unbox=TRUE, digits=NA))
'''


@pytest.fixture(scope="module")
def ref():
    if shutil.which(RSCRIPT) is None:
        pytest.skip("needs Rscript")
    with tempfile.NamedTemporaryFile("w", suffix=".R", delete=False) as fh:
        fh.write(R_CODE)
    r = subprocess.run([RSCRIPT, "--vanilla", fh.name], capture_output=True, text=True, env=R_ENV)
    os.unlink(fh.name)
    if r.returncode != 0:
        pytest.skip("R unavailable: " + r.stderr[-200:])
    return json.loads(r.stdout[r.stdout.index("{"):])


def _labels(res):
    t = [t for t in res["trace"] if t["fn"] == "plot"][0]["args"]
    return t["xlab"], t["main"]


def _norm(s):
    return str(s).replace(" ", "")


@pytest.mark.parametrize("sqrt,key", [(True, "sqrt"), (False, "plain")])
def test_profile_plot_default_labels_match_r(ref, sqrt, key):
    fit = mf.rma_uni(np.array(ref["yi"]), np.array(ref["vi"]), method="REML")
    p = mf.profile(fit, sqrt=sqrt, progbar=False)
    res = mf.plot_profile(p, draw=False)
    xlab, main = _labels(res)
    assert _norm(xlab) == _norm(ref[key]["xlab"])
    assert _norm(main) == _norm(ref[key]["main"])
