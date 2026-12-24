# SPDX-License-Identifier: GPL-2.0-or-later
"""rma.uni faults found by the 10 Dec sweep (F1-F6, plus the .int back-transformations): each expectation is produced
by a live Rscript call (metafor 5.3-4) when the test runs; the tests skip when Rscript or the 5.3-4 library is absent.

F1 print/summary with negative tau2; F2 confint with tau2.min < -min(vi); F3 residuals(type="rstudent") of a saturated
FE model; F4 predict(transf = transf.*.int, targs = list(tau2 = )); F5 anova(full, reduced)$R2 for a saturated FE
model; F6 coefficient name of a one-column unnamed moderator matrix."""
import contextlib
import io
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

YI = np.array([0.42, 0.11, 0.68, -0.05, 0.31, 0.93, 0.18, 0.55, -0.12, 0.74])
VI = np.array([0.05, 0.012, 0.09, 0.008, 0.03, 0.15, 0.02, 0.065, 0.015, 0.11])
YU = np.array([0.30, 0.31, 0.29, 0.30, 0.32, 0.28])           # under-dispersed: negative tau2 when tau2.min < 0
VU = np.array([0.02, 0.03, 0.025, 0.02, 0.03, 0.025])
XS = np.array([0.0, 1.0])
SRC = np.array(["a", "a", "b", "b", "c", "c", "d", "d", "e", "e"], dtype=object)

PRE = """suppressMessages(library(metafor))
yi <- c(0.42,0.11,0.68,-0.05,0.31,0.93,0.18,0.55,-0.12,0.74)
vi <- c(0.05,0.012,0.09,0.008,0.03,0.15,0.02,0.065,0.015,0.11)
yu <- c(0.30,0.31,0.29,0.30,0.32,0.28); vu <- c(0.02,0.03,0.025,0.02,0.03,0.025)
sat <- data.frame(yi = c(0.1, 0.6), vi = c(0.04, 0.09), x = c(0, 1))
src <- factor(c("a","a","b","b","c","c","d","d","e","e"))
"""
_cache = {}


def r_text(code):
    if code not in _cache:
        env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
        p = subprocess.run([RSCRIPT, "--vanilla", "-e", PRE + code], capture_output=True, text=True, env=env, timeout=300)
        assert p.returncode == 0, p.stderr[-800:]
        _cache[code] = p.stdout
    return _cache[code]


def lines(s):
    return [ln.rstrip() for ln in s.strip("\n").split("\n")]


def pytext(obj):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        print(obj)
    return buf.getvalue()


@pytest.fixture(autouse=True)
def _quiet():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        yield


def _neg_fit():
    return mf.rma(yi=YU, vi=VU, method="EB", control={"tau2.min": -0.01})


@pytest.mark.parametrize("how", ["print", "summary"])
def test_f1_print_negative_tau2(how):
    r = _neg_fit()
    assert r.tau2 < 0
    txt = pytext(r if how == "print" else r.summary())
    code = ('r <- suppressWarnings(rma(yu, vu, method = "EB", control = list(tau2.min = -0.01)))\n'
            + ("print(r)" if how == "print" else "print(summary(r))"))
    assert lines(txt) == lines(r_text(code))
    assert "tau (square root of estimated tau^2 value):      NA" in txt


def test_f2_confint_tau2min_below_minvi():
    r = mf.rma(yi=YI, vi=VI, method="DL", control={"tau2.min": -0.02})
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        ci = mf.confint(r)
    msgs = [str(x.message) for x in w if "iterative search" in str(x.message)]
    out = r_text('r <- rma(yi, vi, method = "DL", control = list(tau2.min = -0.02))\n'
                 'ci <- withCallingHandlers(confint(r), warning = function(w) {cat("W:", conditionMessage(w), "\\n"); invokeRestart("muffleWarning")})\n'
                 'cat(sprintf("%.12f %s %s", ci$random[,1], ci$random[,2], ci$random[,3]), sep = "\\n")')
    ls = lines(out)
    rw = [ln[3:].strip() for ln in ls if ln.startswith("W:")]
    assert [m.strip() for m in msgs if "lower" in m or "upper" in m] == [m for m in rw if "iterative search" in m]
    rows = [ln for ln in ls if not ln.startswith("W:")]
    est = [float(ln.split()[0]) for ln in rows]
    np.testing.assert_allclose(np.asarray(ci.random)[:, 0].astype(float), est, rtol=1e-6)
    assert all(ln.split()[1:] == ["NA", "NA"] for ln in rows)
    assert np.all(np.isnan(np.asarray(ci.random)[:, 1:].astype(float)))


def test_f3_residuals_rstudent_saturated():
    r = mf.rma(yi=np.array([0.1, 0.6]), vi=np.array([0.04, 0.09]), mods="~ x", data={"x": XS}, method="FE")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = np.asarray(mf.residuals(r, type="rstudent"), dtype=float)
    assert not [x for x in w if issubclass(x.category, RuntimeWarning)]
    out = r_text('r <- rma(yi, vi, mods = ~x, data = sat, method = "FE")\ncat(residuals(r, type = "rstudent"), "\\n")')
    assert out.split() == ["NA", "NA"]
    assert np.all(np.isnan(res)) and res.size == 2


@pytest.mark.parametrize("fn", ["ilogit_int", "iabt_int", "ztor_int", "iprobit_int", "iarcsin_int", "iahw_int", "exp_int"])
def test_f4_predict_int_transf(fn):
    r = mf.rma(yi=YI, vi=VI)
    p = mf.predict(r, transf=getattr(mf, "transf_" + fn), targs={"tau2": 0.05})
    exp = float(r_text('r <- rma(yi, vi)\ncat(sprintf("%.10f", predict(r, transf = transf.' + fn.replace("_", ".") + ', targs = list(tau2 = 0.05))$pred))'))
    np.testing.assert_allclose(np.asarray(p.pred, dtype=float), [exp], rtol=1e-6)


def test_f5_anova_R2_saturated_fe():
    f1 = mf.rma(yi=YI, vi=VI, mods="~ source", data={"source": SRC}, method="FE")
    f0 = mf.rma(yi=YI, vi=VI, method="FE")
    out = r_text('f1 <- rma(yi, vi, mods = ~src, method = "FE"); f0 <- rma(yi, vi, method = "FE")\ncat(anova(f1, f0)$R2, "\\n")')
    # 5 groups in 10 studies is not saturated: guard the R value against the port, then check a saturated case
    np.testing.assert_allclose(float(mf.anova(f1, f0).R2), float(out), rtol=1e-6)
    s1 = mf.rma(yi=YI[:3], vi=VI[:3], mods="~ s", data={"s": np.array(["a", "b", "c"], dtype=object)}, method="FE")
    s0 = mf.rma(yi=YI[:3], vi=VI[:3], method="FE")
    o2 = r_text('s1 <- rma(yi[1:3], vi[1:3], mods = ~factor(c("a","b","c")), method = "FE"); s0 <- rma(yi[1:3], vi[1:3], method = "FE")\ncat(anova(s1, s0)$R2, "\\n")')
    assert o2.strip() == "NaN"
    assert np.isnan(float(mf.anova(s1, s0).R2))


def test_f6_one_column_matrix_moderator_name():
    x = np.array([10, 20, 30, 40, 50, 12, 25, 33, 41, 18], dtype=float)
    r = mf.rma(yi=YI, vi=VI, mods=x.reshape(-1, 1), method="DL")
    out = r_text('r <- rma(yi, vi, mods = matrix(c(10,20,30,40,50,12,25,33,41,18), ncol = 1), method = "DL")\nprint(r)')
    assert list(r.xnames) == ["intrcpt", ""]
    assert lines(pytext(r)) == lines(out)
