# SPDX-License-Identifier: GPL-2.0-or-later
"""Small R-parity checks (round 14): each expectation is produced by a live Rscript call (metafor 5.3-4) when the
test runs; the tests skip when Rscript or the 5.3-4 library is not available.  Cases that still differ from R are
strict xfails with the cause, so they flip to failures the day the cause is fixed.

Covered: cumul/leave1out error text for classes without an R method; cumul(collapse = TRUE) row labels; rma.peto
cumul with tied tables; anova(X=) hypothesis frame; trimfill / cumul on bit-sensitive input (all-equal yi, decimal tie)."""
import contextlib
import io
import os
import platform
import shutil
import subprocess
import sys
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim as mvo

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")

YI = [0.42, 0.11, 0.68, -0.05, 0.31, 0.93, 0.18, 0.55, -0.12, 0.74]
VI = [0.05, 0.012, 0.09, 0.008, 0.03, 0.15, 0.02, 0.065, 0.015, 0.11]
CL = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]
PT = dict(ai=[5, 5, 7, 7, 6, 6, 3, 3, 8, 8], bi=[95, 95, 93, 93, 94, 94, 97, 97, 92, 92],
          ci=[9, 9, 11, 11, 10, 10, 6, 6, 12, 12], di=[91, 91, 89, 89, 90, 90, 94, 94, 88, 88])

PRE = """suppressMessages(library(metafor))
yi <- c(0.42,0.11,0.68,-0.05,0.31,0.93,0.18,0.55,-0.12,0.74)
vi <- c(0.05,0.012,0.09,0.008,0.03,0.15,0.02,0.065,0.015,0.11)
cl <- c(1,1,2,2,3,3,4,4,5,5)
s8 <- 1:8
yi8 <- c(.1,.3,.2,.5,.4,.6,.35,.15); vi8 <- c(.02,.03,.04,.05,.06,.07,.03,.04); g8 <- rep(1:4,2)
ai<-c(5,5,7,7,6,6,3,3,8,8);bi<-c(95,95,93,93,94,94,97,97,92,92);ci<-c(9,9,11,11,10,10,6,6,12,12);di<-c(91,91,89,89,90,90,94,94,88,88)
cap <- function(expr) tryCatch({v <- expr; paste(capture.output(print(v)), collapse="\\n")}, error=function(e) paste0("ERROR: ", conditionMessage(e)))
"""


_cache = {}


def r_text(code):
    """Run R code that prints one result via cap(); return the text."""
    if code not in _cache:
        env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
        p = subprocess.run([RSCRIPT, "--vanilla", "-e", PRE + "cat(" + code + ")"], capture_output=True, text=True, env=env, timeout=300)
        assert p.returncode == 0, p.stderr[-800:]
        _cache[code] = p.stdout
    return _cache[code]


def py_text(fn):
    buf = io.StringIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            with contextlib.redirect_stdout(buf):
                print(fn())
        except Exception as e:                       # noqa: BLE001
            return "ERROR: " + str(e)
    return buf.getvalue().rstrip("\n")


def lines(s):
    return [ln.rstrip() for ln in s.strip("\n").split("\n")]


def _fits():
    yi, vi = np.array([.1, .3, .2, .5, .4, .6, .35, .15]), np.array([.02, .03, .04, .05, .06, .07, .03, .04])
    g = np.tile(np.arange(1, 5), 2)
    data = {"yi": yi, "vi": vi, "s": np.arange(1, 9)}
    u = mf.rma(yi, vi)
    return {
        "mv": (lambda: mf.rma_mv(yi, vi, random="~ 1 | s", data=data), "rma.mv(yi8, vi8, random = ~1 | s8)"),
        "robust": (lambda: mf.robust(u, cluster=g), "robust(rma(yi8, vi8), cluster = g8)"),
        "ls": (lambda: mf.rma(yi, vi, scale="~ vi", data=data), "rma(yi8, vi8, scale = ~vi8)"),
    }


@pytest.mark.parametrize("cls", ["mv", "robust", "ls"])
@pytest.mark.parametrize("fn", ["cumul", "leave1out"])
def test_no_method_error_text_matches_r(cls, fn):
    mk, rcall = _fits()[cls]
    want = r_text("cap(%s(%s))" % (fn, rcall))
    assert want.startswith("ERROR: ")
    got = py_text(lambda: getattr(mf, fn)(mk()))
    assert got == want


@pytest.mark.parametrize("fn", ["cumul", "leave1out"])
def test_numeric_vector_error_text_matches_r(fn):
    want = r_text("cap(%s(c(0.1, 0.2, 0.3)))" % fn)
    assert py_text(lambda: getattr(mf, fn)([0.1, 0.2, 0.3])) == want
    want = r_text("cap(%s(1:3))" % fn)
    assert py_text(lambda: getattr(mf, fn)(np.arange(1, 4))) == want


def test_cumul_collapse_labels_match_r():
    """R labels the collapsed clusters 1, 2, ... (not 1.0); FE model so that no printed value sits on a rounding tie."""
    want = r_text("cap(cumul(rma(yi, vi, method = 'FE'), order = cl, collapse = TRUE))")
    res = mf.rma(YI, VI, method="FE")
    got = py_text(lambda: mf.cumul(res, order=np.array(CL, dtype=float), collapse=True))
    assert lines(got) == lines(want)


def test_leave1out_cluster_labels_match_r():
    want = r_text("cap(leave1out(rma(yi, vi, method = 'FE'), cluster = cl))")
    res = mf.rma(YI, VI, method="FE")
    got = py_text(lambda: mf.leave1out(res, cluster=np.array(CL, dtype=float)))
    assert lines(got) == lines(want)


@pytest.mark.parametrize("fn", ["cumul", "leave1out"])
def test_peto_tied_tables_match_r(fn):
    want = r_text("cap(%s(rma.peto(ai = ai, bi = bi, ci = ci, di = di)))" % fn)
    res = mf.rma_peto(**PT)
    got = py_text(lambda: getattr(mf, fn)(res))
    assert lines(got) == lines(want)


def test_anova_X_hyp_frame_matches_r():
    """anova(X =): R's hyp is a one-column data frame (column name "", row names "1:", "2:"); the port keeps the same
    cells and row names (jsonlite-style column key "1")."""
    want = r_text("cap(anova(rma(y, v, mods = ~ x, data = data.frame(y = yi8, v = vi8, x = vi8)), X = rbind(c(0, 1), c(1, 0)))$hyp)")
    v8 = np.array([.02, .03, .04, .05, .06, .07, .03, .04])
    x = mf.rma("y", "v", mods="~ x", data={"y": np.array([.1, .3, .2, .5, .4, .6, .35, .15]), "v": v8, "x": v8})
    a = mf.anova(x, X=np.array([[0, 1], [1, 0]]))
    cells, rn = list(a.hyp["1"]), list(a.hyp[".rownames"])
    got = "\n".join("%s %s" % (r, c) for r, c in zip(rn, cells))
    rl = [ln for ln in lines(want) if ln.strip()]
    rcells = [ln.split(None, 1)[1].strip() for ln in rl[1:]] if rl and rl[0].strip() == "" else [ln.split(None, 1)[1].strip() for ln in rl if ln.split(None, 1)[0].endswith(":")]
    assert rn == ["1:", "2:"]
    assert [c.strip() for c in cells] == rcells, (got, want)


# ---- cases that still differ from R: strict xfail, cause recorded ------------------------------------------------

_BIT = ("last-bit difference in the intercept-only weighted mean: the port's _invcalc (numpy QR, rma_uni.py) and R's LINPACK "
        "dqrdc2 round differently at 1 ulp; trimfill on all-equal yi turns on the sign of beta - yi, cumul/leave1out on a "
        "decimal tie of tau2 (0.01705000000000000612 in R, 0.01704999999999999918 in the port)")


@pytest.mark.xfail(strict=True, reason=_BIT)
@pytest.mark.parametrize("kw", ["", ", side = 'right', estimator = 'R0'"])
def test_trimfill_all_equal_yi_matches_r(kw):
    yi, vi = [0.3] * 10, VI
    want = r_text("cap(trimfill(rma(rep(0.3, 10), vi, method = 'FE')%s))" % kw)
    res = mf.rma(yi, vi, method="FE")
    pk = {} if not kw else dict(side="right", estimator="R0")
    assert py_text(lambda: mf.trimfill(res, **pk)) == want


# The mark was measured on arm64 macOS with METAFOR_MV_RLINALG=0 and stays strict there.  Elsewhere it is not strict: tau2 of step 2 is a
# decimal tie (0.01705 up to the last bit) and the test compares with R on the same machine.  On x86-64 Linux (Totoro, 22 December 2026)
# R holds 0.01704999999999999918 and prints 0.0170, the port holds the same double, and the test passes although the R-order path is off;
# another BLAS can put R and the port on different sides of the tie.
_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")


@pytest.mark.xfail(not (mvo._DEFAULT_R_LINALG and mvo._R_LINALG), strict=_ARM64_MAC, reason=_BIT)
def test_cumul_decimal_tie_print_matches_r():
    want = r_text("cap(cumul(rma(yi, vi, method = 'DL')))")
    res = mf.rma(YI, VI, method="DL")
    assert lines(py_text(lambda: mf.cumul(res))) == lines(want)
