# SPDX-License-Identifier: GPL-2.0-or-later
"""selmodel() end points against LIVE R 5.3-4 for the two cases whose only fault is the last bit of the input fit (py-sel-16dec).

selmodel() starts its optimiser at the beta and tau2 of the ML fit it is given (R: beta.init = x$beta, tau2.init = log(x$tau2 + 0.001)).
numDeriv's Richardson Hessian (r = 6, steps down to 1e-4 * |delta| / 32 at a flat likelihood) amplifies a one-bit difference of that start
into se differences of 1e-4 (the log-likelihood itself is bit-identical to R's: integrand, integrate() and the sums were compared call by
call).  Two tests per case:
  * test_..._from_R_fit_bits: the port's selmodel() started from R's own ML fit (beta, tau2 set to R's bits) reproduces R's whole result
    to 1e-10: selmodel() is faithful.  Passes on the base.
  * test_..._from_port_fit: the port's own ML fit as input.  It differs from R's in the last bit of beta and tau2 on the base (rma.uni's
    arithmetic order), so this is a strict xfail on the base; it passes once rma_uni's R-order path (rma_uni.py with _rlinalg.py, another
    lane) is merged, and then the xfail turns into an XPASS(strict) failure that says to delete the marker.
Cases: sel/bcg/logistic/alternative=two.sided (fits_selmodel) and the REML fit of the 'tie' data refitted by ML inside selmodel() for the
halfnorm model (psel/tie-halfnorm/delta=1 of profmat_profile_selmodel starts here).
Skipped without Rscript or the R library (env METAFOR_R_LIB, default /Users/z3437171/metafor-work/Rlib-5.3-4)."""
import json
import os
import shutil
import subprocess
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim as mvo

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="live R with metafor 5.3.4 is not available")

R_CODE = r'''
suppressMessages({library(metafor); library(jsonlite)})
b <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
yt <- c(0.2, 0.2, 0.5, 0.5, 0.5, 0.1, 0.1, 0.3); vt <- c(0.04, 0.04, 0.04, 0.02, 0.02, 0.02, 0.05, 0.05)
get <- function(s) list(beta=as.numeric(s$beta), tau2=s$tau2, delta=as.numeric(s$delta), se=as.numeric(s$se), se.delta=as.numeric(s$se.delta),
                        se.tau2=s$se.tau2, ll=s$ll, vb=as.numeric(s$vb))
r1 <- rma(b$yi, b$vi, method="ML"); s1 <- selmodel(r1, type="logistic", alternative="two.sided")
r2 <- rma(yt, vt, method="ML"); s2 <- selmodel(rma(yt, vt, method="REML"), type="halfnorm")
out <- list(bcg=list(yi=as.numeric(b$yi), vi=as.numeric(b$vi), fit=list(beta=as.numeric(r1$beta), tau2=r1$tau2), sel=get(s1)),
            tie=list(yi=yt, vi=vt, fit=list(beta=as.numeric(r2$beta), tau2=r2$tau2), sel=get(s2)))
cat(toJSON(out, auto_unbox=TRUE, digits=I(17)))
'''

KEYS = ("beta", "tau2", "delta", "se", "se.delta", "se.tau2", "ll")


@pytest.fixture(scope="module")
def ref(tmp_path_factory):
    p = tmp_path_factory.mktemp("selml") / "p.R"
    p.write_text(R_CODE)
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    r = subprocess.run([RSCRIPT, str(p)], capture_output=True, text=True, env=env, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


def _sel(case, d, method, type_, alt, set_fit=None):
    fit = mf.rma(np.array(d["yi"]), np.array(d["vi"]), method=method)
    if set_fit is not None:
        fit.beta = np.array(set_fit["beta"], float).reshape(np.shape(fit.beta))
        fit.b = fit.beta
        fit.tau2 = float(set_fit["tau2"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.selmodel(fit, type=type_, alternative=alt)


def _same(s, r, rtol):
    got = dict(beta=np.ravel(s.beta), tau2=float(s.tau2), delta=np.ravel(s.delta), se=np.ravel(s.se), **{"se.delta": np.ravel(s.se_delta),
               "se.tau2": float(s.se_tau2), "ll": float(s.ll)})
    for k in KEYS:
        np.testing.assert_allclose(got[k], np.ravel(r["sel"][k]), rtol=rtol, atol=0, err_msg=k)


def test_bcg_logistic_two_sided_from_R_fit_bits(ref):
    d = ref["bcg"]
    _same(_sel("bcg", d, "ML", "logistic", "two.sided", set_fit=d["fit"]), d, 1e-10)


def test_tie_halfnorm_from_R_fit_bits(ref):
    # selmodel() refits a REML input by ML itself; the ML fit of R (beta, tau2 at R's bits) is the input here, so the refit is skipped
    d = ref["tie"]
    _same(_sel("tie", d, "ML", "halfnorm", "greater", set_fit=d["fit"]), d, 1e-10)


_X = pytest.mark.xfail(not (mvo._DEFAULT_R_LINALG and mvo._R_LINALG), strict=True, reason="the port's ML fit differs from R's in the last bit of beta and tau2 (rma_uni arithmetic order); "
                       "selmodel() amplifies it; fixed by rma_uni's R-order path, which is another lane")


@_X
def test_bcg_logistic_two_sided_from_port_fit(ref):
    d = ref["bcg"]
    _same(_sel("bcg", d, "ML", "logistic", "two.sided"), d, 1e-10)


@_X
def test_tie_halfnorm_from_port_fit(ref):
    d = ref["tie"]
    _same(_sel("tie", d, "REML", "halfnorm", "greater"), d, 1e-10)
