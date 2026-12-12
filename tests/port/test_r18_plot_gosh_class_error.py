"""plot.gosh.rma() on a non-gosh object: R stops with the .chkclass message (live R 5.3-4)."""
import json
import os
import subprocess
import tempfile

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

import metafor as mf

R_ENV = dict(os.environ, R_LIBS_SITE="", R_LIBS="/Users/z3437171/metafor-work/Rlib-5.3-4")
R_CODE = r'''
suppressMessages(library(metafor))
d <- escalc("RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
f <- rma(yi, vi, data=d, method="DL")
e <- tryCatch(plot(f, ci=FALSE) , error=function(e) "x")
m <- tryCatch(metafor:::plot.gosh.rma(f), error=function(e) conditionMessage(e))
cat(jsonlite::toJSON(list(yi=d$yi, vi=d$vi, msg=m), auto_unbox=TRUE, digits=NA))
'''


@pytest.fixture(scope="module")
def ref():
    with tempfile.NamedTemporaryFile("w", suffix=".R", delete=False) as fh:
        fh.write(R_CODE)
    r = subprocess.run(["Rscript", "--vanilla", fh.name], capture_output=True, text=True, env=R_ENV)
    os.unlink(fh.name)
    if r.returncode != 0:
        pytest.skip("R unavailable: " + r.stderr[-200:])
    return json.loads(r.stdout[r.stdout.index("{"):])


def test_plot_gosh_on_rma_object_errors_like_r(ref):
    assert "must be an object of class" in ref["msg"] and "gosh.rma" in ref["msg"]
    fit = mf.rma_uni(np.array(ref["yi"]), np.array(ref["vi"]), method="DL")
    with pytest.raises(ValueError) as ei:
        mf.plot_gosh(fit)
    assert not isinstance(ei.value, AttributeError)
    assert ei.value.args[0].replace("'", "").replace('"', "") == ref["msg"].replace("'", "").replace('"', "")
