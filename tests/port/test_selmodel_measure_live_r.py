# SPDX-License-Identifier: GPL-2.0-or-later
"""selmodel() keeps the measure of the fit it refits (R: rma(yi = x$yi, ...) carries attr(yi, "measure")), against LIVE R 5.3-4.

py-sel-16dec.  Before the fix selmodel() of a non-ML fit refitted with the default measure, so the result said "GEN" where R says
"RR" or "OR" (found by tests/port/test_forest_dots_na_live_r.py: 11 strict xfails).  Skipped without Rscript or the R library
(env METAFOR_R_LIB, default /Users/z3437171/metafor-work/Rlib-5.3-4)."""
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
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="live R with metafor 5.3.4 is not available")

R_CODE = r'''
suppressMessages(library(metafor)); library(jsonlite)
b <- dat.bcg; b$slab <- paste0("T", b$trial)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b)
fits <- list(
 reml=rma(yi,vi,data=dat,slab=slab), dl=rma(yi,vi,data=dat,method="DL",slab=slab), ml=rma(yi,vi,data=dat,method="ML",slab=slab),
 ee=rma(yi,vi,data=dat,method="EE",slab=slab), mod=rma(yi,vi,mods=~ablat,data=dat,method="REML",slab=slab),
 ors=rma(ai=tpos,bi=tneg,ci=cpos,di=cneg,data=b,measure="OR",method="REML",slab=slab))
out <- lapply(fits, function(f){ s <- suppressWarnings(selmodel(f, type="stepfun", steps=c(0.025,1)))
  list(measure=s$measure, method=s$method, k=s$k, ni=as.numeric(s$ni), slab=as.character(s$slab), slab.null=s$slab.null)})
cat(toJSON(out, auto_unbox=TRUE, digits=NA, na="string"))
'''


@pytest.fixture(scope="module")
def ref(tmp_path_factory):
    d = tmp_path_factory.mktemp("selm")
    p = d / "p.R"
    p.write_text(R_CODE)
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    r = subprocess.run([RSCRIPT, str(p)], capture_output=True, text=True, env=env, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


def _fits():
    from metafor.datasets import load_dataset
    b = load_dataset("dat.bcg")
    b["slab"] = ["T%d" % t for t in b["trial"]]
    dat = mf.escalc("RR", ai=b.tpos, bi=b.tneg, ci=b.cpos, di=b.cneg, data=b)
    return {
        "reml": mf.rma(yi="yi", vi="vi", data=dat, slab=b["slab"]),
        "dl": mf.rma(yi="yi", vi="vi", data=dat, method="DL", slab=b["slab"]),
        "ml": mf.rma(yi="yi", vi="vi", data=dat, method="ML", slab=b["slab"]),
        "ee": mf.rma(yi="yi", vi="vi", data=dat, method="EE", slab=b["slab"]),
        "mod": mf.rma(yi="yi", vi="vi", mods="~ablat", data=dat, method="REML", slab=b["slab"]),
        "ors": mf.rma(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=b, measure="OR", method="REML", slab=b["slab"]),
    }


@pytest.mark.parametrize("name", ["reml", "dl", "ml", "ee", "mod", "ors"])
def test_selmodel_keeps_measure_and_method(name, ref):
    fit = _fits()[name]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s = mf.selmodel(fit, type="stepfun", steps=[0.025, 1])
    r = ref[name]
    assert s.measure == r["measure"] == ("OR" if name == "ors" else "RR")
    assert s.method == r["method"]
    assert s.k == r["k"]
    np.testing.assert_allclose(np.asarray(s.ni, float), r["ni"], rtol=0, atol=0)
    assert list(s.slab) == r["slab"]
