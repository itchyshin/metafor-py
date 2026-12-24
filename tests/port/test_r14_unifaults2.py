# SPDX-License-Identifier: GPL-2.0-or-later
"""Faults found by the independent check of the 10 Dec r14 changes (items F-A, F-C, F-E5, F-E7, F-E8); each expectation
is produced by a live Rscript call (metafor 5.3-4) when the test runs; the tests skip when Rscript or the library is absent.

F-A  row labels of an unnamed moderator / scale matrix without an intercept column (R: NULL names, printed 1, 2, ...)
F-C  rformat_num() follows R's format(): 7 significant digits and the fixed-versus-scientific choice
F-E5 predict() with a negative tau2 warns "NaNs produced" (R) rather than numpy's text
F-E7 a vector-valued user transformation is not silently truncated
F-E8 escalc() with a vector 'add' of the wrong length gives R's warning texts."""
import contextlib
import io
import os
import shutil
import subprocess
import tempfile
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor._print import rformat_num

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")

YI = np.array([0.42, 0.11, 0.68, -0.05, 0.31, 0.93, 0.18, 0.55, -0.12, 0.74])
VI = np.array([0.05, 0.012, 0.09, 0.008, 0.03, 0.15, 0.02, 0.065, 0.015, 0.11])
X = np.array([1, 3, 2, 5, 4, 7, 6, 9, 8, 10.])
Z = np.array([1, 0, 1, 1, 0, 0, 1, 0, 1, 0.])
YU = np.array([0.30, 0.31, 0.29, 0.30, 0.32, 0.28])
VU = np.array([0.02, 0.03, 0.025, 0.02, 0.03, 0.025])
CELLS = dict(ai=[0, 3, 6, 5], bi=[5, 7, 4, 5], ci=[2, 0, 3, 2], di=[8, 6, 0, 8])

PRE = """suppressMessages(library(metafor))
yi <- c(0.42,0.11,0.68,-0.05,0.31,0.93,0.18,0.55,-0.12,0.74)
vi <- c(0.05,0.012,0.09,0.008,0.03,0.15,0.02,0.065,0.015,0.11)
x <- c(1,3,2,5,4,7,6,9,8,10); z <- c(1,0,1,1,0,0,1,0,1,0)
yu <- c(0.30,0.31,0.29,0.30,0.32,0.28); vu <- c(0.02,0.03,0.025,0.02,0.03,0.025)
W <- function(expr) withCallingHandlers(expr, warning = function(w) {cat("W:", conditionMessage(w), "\\n"); invokeRestart("muffleWarning")})
cells <- data.frame(ai = c(0,3,6,5), bi = c(5,7,4,5), ci = c(2,0,3,2), di = c(8,6,0,8))
"""
_cache = {}


def r_text(code):
    if code not in _cache:
        env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
        with tempfile.NamedTemporaryFile("w", suffix=".R", delete=False) as fh:
            fh.write(PRE + code)
        try:
            p = subprocess.run([RSCRIPT, "--vanilla", fh.name], capture_output=True, text=True, env=env, timeout=600)
        finally:
            os.unlink(fh.name)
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


def coef_rows(txt):
    """The coefficient rows of every 'Model Results' table (label and numbers)."""
    ls = lines(txt)
    out = []
    for i, ln in enumerate(ls):
        if ln.startswith("Model Results") or ln.strip().startswith("estimate"):
            j = i + 1 if ln.strip().startswith("estimate") else i + 2
            while j < len(ls) and ls[j].strip() and not ls[j].startswith("---"):
                out.append(ls[j])
                j += 1
    return out


# ---------------------------------------------------------------------------------------------------- F-A
M2 = np.column_stack([X, Z])
FA = [
    ("mods one-col, intercept=FALSE", dict(mods=X[:, None], intercept=False), "mods = matrix(x, ncol = 1), intercept = FALSE"),
    ("mods one-col", dict(mods=X[:, None]), "mods = matrix(x, ncol = 1)"),
    ("mods two-col, intercept=FALSE", dict(mods=M2, intercept=False), "mods = unname(cbind(x, z)), intercept = FALSE"),
    ("mods two-col", dict(mods=M2), "mods = unname(cbind(x, z))"),
    ("scale two-col + one-col mods", dict(scale=M2, mods=X[:, None]), "scale = unname(cbind(x, z)), mods = matrix(x, ncol = 1)"),
    ("scale two-col + mods two-col, no intercept", dict(scale=M2, mods=M2, intercept=False),
     "scale = unname(cbind(x, z)), mods = unname(cbind(x, z)), intercept = FALSE"),
]


@pytest.mark.parametrize("label,kw,rarg", FA, ids=[f[0] for f in FA])
def test_fa_unnamed_matrix_row_labels(label, kw, rarg):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma(YI, VI, **kw)
    assert lines(pytext(r)) == lines(r_text("print(rma(yi, vi, %s))" % rarg))


# ---------------------------------------------------------------------------------------------------- F-C
def _rand_vectors(n, seed):
    rng = np.random.default_rng(seed)
    pool = [0, 1, 2, 5, 10, 100, 1000, 1e5, 1e6, 123456, 1234567, 12345678, 0.1, 0.5, 1e-4, 1e-5, 0.00012, -1e-5,
            99999.5, 999999.9, 9999999.5, 0.99999999, 9996, 1e15, 1e-15, 5e-324, 1.5e300]
    out = []
    for i in range(n):
        m, kind = int(rng.integers(1, 8)), i % 7
        if kind == 0:
            v = rng.normal(size=m) * 10.0 ** rng.integers(-25, 25, size=m)
        elif kind == 1:
            v = np.round(rng.normal(size=m) * 10.0 ** rng.integers(-3, 6, size=m), int(rng.integers(0, 6)))
        elif kind == 2:
            v = rng.normal(size=m) * 10.0 ** int(rng.integers(-2, 3))
        elif kind == 3:
            v = rng.choice(pool, size=m)
        elif kind == 4:
            v = np.concatenate([rng.normal(size=m) * 10.0 ** int(rng.integers(-8, 8)), [0.0]])
        elif kind == 5:
            v = rng.normal(size=m) * 10.0 ** rng.integers(-310, 300, size=m)
        else:
            v = rng.choice(pool, size=m) * rng.choice([1, -1], size=m)
        out.append([float(a) for a in v])
    return out


def test_fc_rformat_num_matches_r_format_random_vectors():
    vecs = _rand_vectors(1400, 20261210)
    code = "vs <- list(\n" + ",\n".join("c(" + ",".join(repr(a) for a in v) + ")" for v in vecs) + ")\n" \
           'for (v in vs) cat(paste(trimws(format(v)), collapse = "|"), "\\n", sep = "")\n'
    rout = lines(r_text(code))
    assert len(rout) == len(vecs)
    bad = [(v, ro) for v, ro in zip(vecs, rout) if "|".join(s.strip() for s in rformat_num(v)) != ro]
    assert not bad, bad[:3]


@pytest.mark.parametrize("v", [[-1e-5, 2.0], [-1e-20, 0.3], [9446752.686, 6.6e-06], [100000.0], [0.1, 0.25, 1 / 3],
                               [1.0, 2.0, 3.0], [-0.0, 1.5], [123456.789, 0.001234], [1e5, 1e-4, 1234567.0]])
def test_fc_rformat_num_cases(v):
    rv = "c(" + ",".join(repr(a) for a in v) + ")"
    assert "|".join(s.strip() for s in rformat_num(v)) == lines(r_text('cat(paste(trimws(format(%s)), collapse = "|"), "\\n")' % rv))[0]


def test_fc_rformat_num_na_inf_and_integers():
    assert rformat_num([1.5, float("nan"), float("inf"), -float("inf")]) == ["1.5", "NA", "Inf", "-Inf"]
    assert rformat_num([5, 100000, 7]) == ["5", "100000", "7"]            # integer type: never scientific (R: formatInteger)


def test_fc_escalc_print_wide_range():
    d = {"y": np.array([-0.00001, 2.0]), "yi": np.array([0.0, 0.2]), "vi": np.array([1.0, 1.0])}
    e = mf.escalc("GEN", yi=d["yi"], vi=d["vi"], data=d)
    out = r_text('print(escalc("GEN", yi = yi, vi = vi, data = data.frame(y = c(-0.00001, 2), yi = c(0, .2), vi = 1)))')
    assert lines(pytext(e)) == lines(out)


# ---------------------------------------------------------------------------------------------------- F-E5
def _warns(fn):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            res = fn()
        except Exception as e:      # noqa: BLE001
            res = e
    return res, [str(x.message) for x in w]


@pytest.mark.parametrize("kw,rarg", [({}, ""), ({"transf": np.exp}, ", transf = exp")])
def test_fe5_predict_negative_tau2_nan_warning(kw, rarg):
    f = mf.rma(YU, VU, control={"tau2.min": -0.01})
    assert f.tau2 < 0
    res, msgs = _warns(lambda: mf.predict(f, **kw))
    out = lines(r_text('f <- rma(yu, vu, control = list(tau2.min = -0.01))\np <- W(predict(f%s))\ncat(p$pred, "\\n")' % rarg))
    assert msgs == [ln[3:].strip() for ln in out if ln.startswith("W:")] == ["NaNs produced"]
    assert np.isnan(np.asarray(res.pi_lb, dtype=float)).all()


# ---------------------------------------------------------------------------------------------------- F-E7
def test_fe7_vector_valued_transformation_errors():
    f = mf.rma(YU, VU)
    out = r_text('f <- rma(yu, vu)\np <- predict(f, transf = function(x, t) c(x, x), targs = list(1))\n'
                 'r <- try(print(p), silent = TRUE)\ncat(class(r), "\\n")')
    assert out.split()[-1] == "try-error"                # R fails (when printing the result)
    with pytest.raises(ValueError):
        mf.predict(f, transf=lambda x, t: np.array([x, x]), targs=[1])
    with pytest.raises(ValueError):
        mf.predict(f, transf=lambda x: np.array([x, x]))
    ok = mf.predict(f, transf=lambda x, t: np.array([x * t[0]]), targs=[2.0])      # length one: fine
    np.testing.assert_allclose(np.asarray(ok.pred, dtype=float), 2 * mf.predict(f).pred)


# ---------------------------------------------------------------------------------------------------- F-E8
@pytest.mark.parametrize("measure", ["RTET", "ZTET", "OR"])
@pytest.mark.parametrize("add", [[.5, .5], [.5, .5, .3], [.5] * 5, [.5] * 6, [.5] * 8])
def test_fe8_vector_add_wrong_length_warnings(measure, add):
    res, msgs = _warns(lambda: mf.escalc(measure, **CELLS, add=add))
    rarg = "c(" + ",".join(repr(a) for a in add) + ")"
    out = lines(r_text('e <- W(escalc("%s", ai = ai, bi = bi, ci = ci, di = di, data = cells, add = %s))\n'
                       'cat(sprintf("%%.6f", e$yi), "\\n")' % (measure, rarg)))
    assert msgs == [ln[3:].strip() for ln in out if ln.startswith("W:")]
    rv = [float(t) for t in out[-1].split()]
    np.testing.assert_allclose(np.asarray(res["yi"], dtype=float), rv, atol=5e-7)
