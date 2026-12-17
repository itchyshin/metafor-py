"""L4 (16 Dec 2026): the text of update(res, ..., evaluate = FALSE) is R's call: rma(yi = yi, vi = vi, mods = ~x1, data = dat, method = "DL").
The port printed rma_uni(yi = 'yi', vi = 'vi', mods = '~ x1', ...).  Expected text comes from live R (R 4.6.0, metafor 5.3-4 library);
tests skip without Rscript.  A Python argument that is a column name (yi, vi, slab, ...) is R's symbol; other strings are R strings."""
import os
import shutil
import subprocess

import numpy as np
import pytest

import metafor as mf

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
DAT = dict(yi=[0.62, 0.55, -0.50, -0.42, 0.40, 0.11, -0.35, -0.05, 0.10, 0.45],
           vi=[0.040, 0.025, 0.060, 0.015, 0.032, 0.048, 0.071, 0.020, 0.036, 0.055],
           x1=[1.2, 0.4, 2.1, 0.9, 1.6, 0.2, 2.5, 1.1, 1.8, 0.5], x2=[0, 1, 0, 1, 1, 0, 0, 1, 0, 1],
           slab=["S%d" % i for i in range(1, 11)])
RPRE = ("library(metafor); dat <- data.frame(yi=c(%s), vi=c(%s), x1=c(%s), x2=c(%s), slab=paste0('S', 1:10), stringsAsFactors=FALSE); other <- dat; "
        % tuple(", ".join(repr(float(z)) for z in DAT[k]) for k in ("yi", "vi", "x1", "x2")))
# (R update arguments, Python formula_, Python keywords)
CASES = {
    "plain":    ("", None, {}),
    "method":   (', method = "DL"', None, {"method": "DL"}),
    "mods":     (", mods = ~ x2", None, {"mods": "~ x2"}),
    "formula":  (", ~ . + x2", "~ . + x2", {}),
    "level":    (", level = 90", None, {"level": 90}),
    "logical":  (", intercept = FALSE", None, {"intercept": False}),
    "test":     (', test = "knha", method = "DL"', None, {"test": "knha", "method": "DL"}),
    "tau2":     (", tau2 = 0.1", None, {"tau2": 0.1}),
    "digits":   (", digits = 2", None, {"digits": 2}),
    "control":  (", control = list(maxiter = 500)", None, {"control": {"maxiter": 500}}),
    "slab":     (", slab = slab", None, {"slab": "slab"}),
    "data":     (", data = other", None, {"data": "OTHER"}),
}


def _rtext(rargs):
    if shutil.which("Rscript") is None or not os.path.isdir(RLIB):
        pytest.skip("Rscript or the metafor 5.3-4 library is not available")
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    code = RPRE + "res <- rma(yi, vi, mods = ~ x1, data = dat); cat(paste(deparse(update(res, evaluate = FALSE%s), width.cutoff = 500L), collapse = ''))" % rargs
    return subprocess.run(["Rscript", "-e", code], env=env, capture_output=True, text=True, check=True).stdout


@pytest.mark.parametrize("name", list(CASES))
def test_update_evaluate_false_text_as_R(name):
    rargs, f, kw = CASES[name]
    dat = {k: np.array(v) for k, v in DAT.items() if k != "slab"}
    dat["slab"] = np.array(DAT["slab"], dtype=object)
    other = dict(dat)
    kw = {k: (other if v == "OTHER" else v) for k, v in kw.items()}
    res = mf.rma("yi", "vi", mods="~ x1", data=dat)
    call = mf.update(res, f, evaluate=False, **kw) if f else mf.update(res, evaluate=False, **kw)
    assert str(call) == _rtext(rargs)


def test_literal():
    dat = {k: np.array(v) for k, v in DAT.items() if k not in ("slab",)}
    res = mf.rma("yi", "vi", mods="~ x1", data=dat)
    assert str(mf.update(res, evaluate=False, method="DL")) == 'rma(yi = yi, vi = vi, mods = ~x1, data = dat, method = "DL")'


def test_call_still_evaluates():
    dat = {k: np.array(v) for k, v in DAT.items() if k not in ("slab",)}
    res = mf.rma("yi", "vi", mods="~ x1", data=dat)
    call = mf.update(res, evaluate=False, method="DL")
    assert call.name == "rma_uni" and call.args["method"] == "DL"             # the object keeps the Python function and arguments
    np.testing.assert_allclose(float(call().tau2), float(mf.update(res, method="DL").tau2), rtol=1e-12)
