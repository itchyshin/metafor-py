# SPDX-License-Identifier: GPL-2.0-or-later
"""forest.rma, forest.default and forest.cumul.rma: the arguments R passes on through '...' (an unknown argument such as zzz,
na.action given as an argument, real graphics parameters such as xpd, lwd, las, col.axis) and options("na.action"), against LIVE R
5.3-4 (nothing stored: R is run when the test runs, with metafor's own plot functions and every graphics primitive recorded,
fap_trace_lib.R).  Values are compared (the recorded drawing calls: names, coordinates, labels, usr), never pixels; rtol 1e-10.

Why this file exists (16 December 2026, py-forest-16dec): the documentation of the port still listed "forest_default(zzz=1) and
forest_default(na_action='na.fail') do not forward graphics arguments" as a difference from R.  This file runs those calls, and the same
calls on every model class forest.rma takes, live against R.  They match; the fix of 9 December (Trace.dots) is what makes them match.
The file is the evidence and the guard.  The one divergence it found had a different cause (selmodel() dropped the measure, so the x label
of a forest of a selmodel fit differed); that is fixed and the 11 selmodel cases now equal R on arm64 macOS.  They keep their own test
because they are a strict xfail off arm64 macOS (see the comment at SELMODEL_FOREST), with or without the dots.

Skipped when Rscript or the R library with metafor 5.3.4 is not available (env METAFOR_R_LIB, default
/Users/z3437171/metafor-work/Rlib-5.3-4)."""
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import warnings

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import plot_compare  # noqa: E402
import metafor as mf  # noqa: E402
import metafor._mv_optim as mvo  # noqa: E402
from metafor import _fma  # noqa: E402
from metafor.cumul_plot import cumul  # noqa: E402
from metafor.forest_plot import forest_cumul, forest_default, forest_rma  # noqa: E402
from metafor.rma_util import set_na_action  # noqa: E402

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="live R with metafor 5.3.4 is not available")

ACTS = ("na.fail", "na.omit", "na.exclude", "na.pass")

R_CODE = r'''
setwd(Sys.getenv("PORT_TESTS_DIR"))
Sys.setenv(ORACLE_LIB = Sys.getenv("METAFOR_R_LIB"))
source("fap_trace_lib.R"); E <- mk_env()
b <- dat.bcg; b$slab <- paste0("T", b$trial)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b)
dN <- dat; dN$yi[3] <- NA
fits <- list(
  resD = rma(yi, vi, data=dat, method="DL", slab=slab),
  resM = rma(yi, vi, mods=~ablat, data=dat, method="DL", slab=slab),
  resN = rma(yi, vi, data=dN, method="DL", slab=slab),
  resX = rma(yi, vi, data=dN, method="DL", slab=slab, na.action="na.exclude"),
  resP = rma(yi, vi, data=dN, method="DL", slab=slab, na.action="na.pass"),
  mh = rma.mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b, slab=slab),
  pe = rma.peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b, slab=slab),
  mv = rma.mv(yi, vi, random=~1|trial, data=dat, slab=slab),
  mvM = rma.mv(yi, vi, mods=~ablat, random=~1|trial, data=dat, slab=slab),
  gl = rma.glmm(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=b, measure="OR", model="UM.FS", slab=slab))
fits$tf <- trimfill(fits$resD)
fits$sm <- selmodel(fits$resD, type="stepfun", steps=c(0.025,1))
cu <- cumul(fits$resD); cuNA <- suppressWarnings(cumul(fits$resN))
cases <- list()
add <- function(name, f, ..., opt=NULL) {
  r <- tryCatch({ if (!is.null(opt)) { old <- options(na.action=opt); on.exit(options(old)) }
                  run_traced(E, f, ...) }, error=function(e) list(error=conditionMessage(e)))
  if (is.null(r$error)) r$ret <- NULL
  cases[[name]] <<- r
}
Fr <- "forest.rma"; Cu <- "forest.cumul.rma"; Fd <- "forest.default"
for (nm in names(fits)) {
  o <- fits[[nm]]
  add(paste0(nm, ".zzz"), Fr, o, zzz=1)
  add(paste0(nm, ".zzzchr"), Fr, o, zzz="a")
  add(paste0(nm, ".two"), Fr, o, zzz=1, yyy="b", na.action="na.omit")
  for (a in c("na.fail","na.omit","na.exclude","na.pass")) {
    add(paste0(nm, ".na.", a), Fr, o, na.action=a)
    add(paste0(nm, ".opt.", a), Fr, o, opt=a)
  }
}
for (nm in c("resD","resM","resN","mh","mvM")) {
  o <- fits[[nm]]
  add(paste0(nm, ".xpd"), Fr, o, xpd=TRUE); add(paste0(nm, ".lwd"), Fr, o, lwd=2)
  add(paste0(nm, ".las"), Fr, o, las=1); add(paste0(nm, ".colax"), Fr, o, col.axis="red")
}
add("cu.zzz", Cu, cu, zzz=1); add("cu.na.fail", Cu, cu, na.action="na.fail"); add("cu.na.omit", Cu, cu, na.action="na.omit")
add("cu.two", Cu, cu, zzz=1, na.action="na.omit"); add("cu.xpd", Cu, cu, xpd=TRUE); add("cu.lwd", Cu, cu, lwd=2)
add("cuNA.zzz", Cu, cuNA, zzz=1)
for (a in ACTS_R) add(paste0("cu.opt.", a), Cu, cu, opt=a)
yN <- c(dat$yi[1:2], NA, dat$yi[4:13])
add("D.zzz", Fd, dat$yi, dat$vi, slab=dat$slab, zzz=1)
add("D.two", Fd, dat$yi, dat$vi, slab=dat$slab, zzz=1, na.action="na.omit")
add("D.xpd", Fd, dat$yi, dat$vi, slab=dat$slab, xpd=TRUE); add("D.lwd", Fd, dat$yi, dat$vi, slab=dat$slab, lwd=2)
for (a in c("na.fail","na.omit","na.pass")) add(paste0("D.", a), Fd, yN, dat$vi, slab=dat$slab, na.action=a)
for (a in ACTS_R) add(paste0("D.opt.", a), Fd, yN, dat$vi, slab=dat$slab, opt=a)
jsonlite::write_json(list(cases=cases), Sys.getenv("PORT_ORACLE_OUT"), auto_unbox=TRUE, digits=13, na="string", null="null")
'''.replace("ACTS_R", 'c("na.fail","na.omit","na.exclude","na.pass")')


@pytest.fixture(scope="module")
def oracle():
    d = tempfile.mkdtemp(prefix="forest_dots_live_")
    try:
        out = os.path.join(d, "oracle.json")
        script = os.path.join(d, "run.R")
        with open(script, "w") as fh:
            fh.write(R_CODE)
        env = dict(os.environ, PORT_TESTS_DIR=HERE, METAFOR_R_LIB=RLIB, PORT_ORACLE_OUT=out, R_LIBS_SITE="", R_LIBS=RLIB, OPENBLAS_NUM_THREADS="1")
        p = subprocess.run([RSCRIPT, script], env=env, capture_output=True, text=True, timeout=900)
        if p.returncode != 0 or not os.path.exists(out):
            pytest.skip("the R run failed: " + p.stderr[-400:])
        with open(out) as fh:
            return json.load(fh)["cases"]
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


# ---- the port side ----------------------------------------------------------------------------------------------------------------------
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    B = mf.load_dataset("dat.bcg")
    SLAB = ["T%d" % t for t in B["trial"]]
    ES = mf.escalc(measure="RR", ai=B["tpos"], bi=B["tneg"], ci=B["cpos"], di=B["cneg"], data=B)
    YI = np.asarray(ES["yi"], float)
    VI = np.asarray(ES["vi"], float)
    ABL = np.asarray(B["ablat"], float)
    YIN = YI.copy()
    YIN[2] = np.nan


def _fit(y, act=None, **kw):
    old = set_na_action(act) if act else None
    try:
        return mf.rma(y, VI, method="DL", slab=SLAB, measure="RR", **kw)
    finally:
        if act:
            set_na_action(old)


_cache = {}


def _objs():
    if not _cache:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            c = _cache
            c["resD"] = _fit(YI)
            c["resM"] = _fit(YI, mods="~ablat", data=dict(ablat=ABL))
            c["resN"] = _fit(YIN)
            c["resX"] = _fit(YIN, "na.exclude")
            c["resP"] = _fit(YIN, "na.pass")
            kw = dict(ai=B["tpos"], bi=B["tneg"], ci=B["cpos"], di=B["cneg"], slab=SLAB)
            c["mh"] = mf.rma_mh(**kw)
            c["pe"] = mf.rma_peto(**kw)
            c["mv"] = mf.rma_mv("yi", "vi", random="~ 1 | trial", data=ES, slab=SLAB)
            c["mvM"] = mf.rma_mv("yi", "vi", mods="~ablat", random="~ 1 | trial", data=ES, slab=SLAB)
            c["gl"] = mf.rma_glmm(measure="OR", model="UM.FS", **kw)
            c["tf"] = mf.trimfill(c["resD"])
            c["sm"] = mf.selmodel(c["resD"], type="stepfun", steps=[0.025, 1])
            c["cu"] = cumul(c["resD"])
            c["cuNA"] = cumul(c["resN"])
    return _cache


def FR(o, **k):
    return forest_rma(o, draw=False, **k)


def FC(o, **k):
    return forest_cumul(o, draw=False, **k)


def FD(y=None, **k):
    return forest_default(YI if y is None else y, VI, slab=SLAB, draw=False, **k)


def _opt(act, f):
    old = set_na_action(act)
    try:
        return f()
    finally:
        set_na_action(old)


def _cases():
    c = {}
    names = ("resD", "resM", "resN", "resX", "resP", "mh", "pe", "mv", "mvM", "gl", "tf", "sm")
    for nm in names:
        c[nm + ".zzz"] = lambda nm=nm: FR(_objs()[nm], zzz=1)
        c[nm + ".zzzchr"] = lambda nm=nm: FR(_objs()[nm], zzz="a")
        c[nm + ".two"] = lambda nm=nm: FR(_objs()[nm], zzz=1, yyy="b", na_action="na.omit")
        for a in ACTS:
            c["%s.na.%s" % (nm, a)] = lambda nm=nm, a=a: FR(_objs()[nm], na_action=a)
            c["%s.opt.%s" % (nm, a)] = lambda nm=nm, a=a: _opt(a, lambda: FR(_objs()[nm]))
    for nm in ("resD", "resM", "resN", "mh", "mvM"):
        c[nm + ".xpd"] = lambda nm=nm: FR(_objs()[nm], xpd=True)
        c[nm + ".lwd"] = lambda nm=nm: FR(_objs()[nm], lwd=2)
        c[nm + ".las"] = lambda nm=nm: FR(_objs()[nm], las=1)
        c[nm + ".colax"] = lambda nm=nm: FR(_objs()[nm], col_axis="red")
    c["cu.zzz"] = lambda: FC(_objs()["cu"], zzz=1)
    c["cu.na.fail"] = lambda: FC(_objs()["cu"], na_action="na.fail")
    c["cu.na.omit"] = lambda: FC(_objs()["cu"], na_action="na.omit")
    c["cu.two"] = lambda: FC(_objs()["cu"], zzz=1, na_action="na.omit")
    c["cu.xpd"] = lambda: FC(_objs()["cu"], xpd=True)
    c["cu.lwd"] = lambda: FC(_objs()["cu"], lwd=2)
    c["cuNA.zzz"] = lambda: FC(_objs()["cuNA"], zzz=1)
    for a in ACTS:
        c["cu.opt." + a] = lambda a=a: _opt(a, lambda: FC(_objs()["cu"]))
    yn = np.r_[YI[:2], np.nan, YI[3:]]
    c["D.zzz"] = lambda: FD(zzz=1, measure="RR")
    c["D.two"] = lambda: FD(zzz=1, na_action="na.omit", measure="RR")
    c["D.xpd"] = lambda: FD(xpd=True, measure="RR")
    c["D.lwd"] = lambda: FD(lwd=2, measure="RR")
    for a in ("na.fail", "na.omit", "na.pass"):
        c["D." + a] = lambda a=a: FD(yn, na_action=a)
    for a in ACTS:
        c["D.opt." + a] = lambda a=a: _opt(a, lambda: FD(yn))
    return c


CASES = _cases()
# The forests of the selmodel fit (11 cases).  selmodel() now keeps the measure ("RR"), so the labels equal R's; the cases are kept apart
# because their numbers equal R's only with R's own arithmetic.  R's BFGS does not converge for selmodel(type="stepfun") on BCG (delta about
# 96.8), so last-bit differences in the DL fit and in the likelihood grow about 1e4-fold into the plotted polygon.  Measured (rtol 1e-10):
# arm64 macOS with the defaults, largest gap 4.97e-14; with one of the two arm64-only pieces off, 1.96e-11 and 4.5e-11 (still passes);
# with both off (METAFOR_MV_RLINALG=0 and no fused multiply-add) and on Linux x86-64, all 11 fail (first gap 1.03e-10, 3:polygon.x).
SELMODEL_FOREST = sorted(k for k in CASES if k.startswith("sm."))
SELMODEL_OFF_ARM64 = pytest.mark.xfail(
    not (mvo._DEFAULT_R_LINALG and mvo._R_LINALG) and not _fma.R_FUSES, strict=True,
    reason="R's BFGS does not converge for selmodel(type='stepfun') on BCG (delta about 96.8), so last-bit differences in the DL fit and the "
           "likelihood grow about 1e4-fold into the plotted polygon: without both R's LAPACK call order (arm64 macOS default) and the fused "
           "multiply-add the first gap is 1.03e-10 in 3:polygon.x (rtol 1e-10); with both it is 4.97e-14, with one 1.96e-11 or 4.5e-11")


def _norm(s):
    return " ".join(str(s).split()).replace("‘", "'").replace("’", "'")


def _check(name, oracle):
    ref = oracle[name]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res, err = CASES[name](), None
    except Exception as ex:  # noqa: BLE001
        res, err = None, str(ex)
    finally:
        set_na_action("na.omit")
    if "error" in ref:
        assert err is not None, "R stops with %r, the port returns" % ref["error"]
        assert _norm(err) == _norm(ref["error"]), "R: %r, port: %r" % (ref["error"], err)
        return
    assert err is None, "the port stops with %r where R draws" % err
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {})} for r in res["trace"].records]
    errs, gap, skipped = [], plot_compare.Gap(), []
    plot_compare.compare_trace(ref["trace"], pt, 1e-10, errs, gap, skipped)
    assert not errs, "; ".join(errs[:5])


# Strict xfails for the live-R forests off arm64 macOS (added 22 December 2026; the rule of tests/port/XFAIL-OFF-ARM64-21dec.md).
# gl. (forest of rma.glmm(model = "UM.FS") on BCG), x86-64 Linux: one number differs, the lower confidence limit of the summary polygon
# (R -1.0891173582811, port -1.08909822722112, 1.76e-5 relative; tolerance 1e-10).  The port and R stop at the same point (beta agrees to
# 1.3e-9) and differ in the standard error (5.6e-5), which comes from glmer's finite-difference Hessian (step 1e-4); R's own deriv12
# gives standard errors spread over 6.8e-5 at 20 points within 1e-9 of its stopping point, so R does not reproduce it either.
# mvM. (forest of rma.mv(mods = ~ ablat)), off the R-order path: gaps 2.85e-10 to 7.2e-10 relative in the fitted-value polygons (x86-64
# Linux and arm64 macOS with METAFOR_MV_RLINALG=0); the optimiser stops at a point that differs from R's in the last digits.
_LINUX_X86_64 = sys.platform.startswith("linux") and platform.machine() == "x86_64"
_OFF_R_ORDER = not (mvo._DEFAULT_R_LINALG and mvo._R_LINALG)
_GL_LINUX = pytest.mark.xfail(_LINUX_X86_64, strict=True, reason=(
    "the standard error of rma.glmm(model='UM.FS') comes from glmer's finite-difference Hessian, which R itself does not reproduce beyond "
    "about 5e-5; on x86-64 Linux the lower limit of the summary polygon is 1.76e-5 from live R (tolerance 1e-10)"))
_MVM_OFF_R_ORDER = pytest.mark.xfail(_OFF_R_ORDER, strict=True, reason=(
    "off the R-order path the rma.mv optimiser stops at a point that differs from R's in the last digits: the fitted-value polygons are "
    "2.85e-10 to 7.2e-10 from live R (tolerance 1e-10)"))


def _live_marks(name):
    return [_GL_LINUX] if name.startswith("gl.") else [_MVM_OFF_R_ORDER] if name.startswith("mvM.") else []


@pytest.mark.parametrize("name", [pytest.param(n, marks=_live_marks(n)) for n in sorted(set(CASES) - set(SELMODEL_FOREST))])
def test_dots_and_na_action_equal_live_r(name, oracle):
    _check(name, oracle)


@SELMODEL_OFF_ARM64
@pytest.mark.parametrize("name", SELMODEL_FOREST)
def test_selmodel_forest_matches_live_r(name, oracle):
    _check(name, oracle)


def test_the_unknown_argument_is_recorded_on_the_drawing_calls(oracle):
    """The point of the file in one assertion: R records zzz on each call it hands '...' to, and so does the port."""
    ref = oracle["resD.zzz"]["trace"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = FR(_objs()["resD"], zzz=1)
    r_fns = sorted({t["fn"] for t in ref if "zzz" in t["args"]})
    p_fns = sorted({t["fn"] for t in res["trace"].records if "zzz" in t["args"]})
    assert r_fns and r_fns == p_fns, (r_fns, p_fns)


def test_generic_forest_passes_the_dots_like_forest_rma(oracle):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a = mf.forest(_objs()["resD"], zzz=1, na_action="na.omit", draw=False)
        b = FR(_objs()["resD"], zzz=1, na_action="na.omit")
    ra = [(r["fn"], sorted(r["args"])) for r in a["trace"].records]
    rb = [(r["fn"], sorted(r["args"])) for r in b["trace"].records]
    assert ra == rb
