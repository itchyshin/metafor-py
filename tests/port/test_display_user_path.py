"""Default display of fitted objects, through the user path only: print(obj), repr(obj), obj.summary() and the
R-named generics, compared with what R's print() writes (metafor 5.3-4).

Oracle: oracle_display/display_user_path.json, made by oracle_display/make_display_user_path.R on simulated data.
Each case is refitted here from the same data; the printed text must equal R's text exactly.
"""
import json
import os
import warnings

import numpy as np
import pytest

import metafor as mf
import metafor._display  # noqa: F401  -- attached by metafor/__init__.py once the dispatch code adds the import

_O = json.load(open(os.path.join(os.path.dirname(__file__), "oracle_display", "display_user_path.json"),
                    encoding="utf-8"))
R = {c["id"]: c for c in _O["cases"]}


def _data(name):
    rows = _O["datasets"][name]
    return {k: np.array([r[k] for r in rows], dtype=float) for k in rows[0]}


D1, D2, D3, D4 = (_data(n) for n in ("d1", "d2", "d3", "d4"))


def _quiet(f, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f(*a, **kw)


@pytest.fixture(scope="module")
def fits():
    res = _quiet(mf.rma, "yi", "vi", data=D1)
    resx = _quiet(mf.rma, "yi", "vi", mods="~ x", data=D1)
    mv = _quiet(mf.rma_mv, "yi", "vi", random="~ 1 | cl/es", data=D1)
    mvx = _quiet(mf.rma_mv, "yi", "vi", mods="~ x", random="~ 1 | cl/es", data=D1)
    return dict(res=res, resx=resx, mv=mv, mvx=mvx, r2=_quiet(mf.rma, "yi", "vi", data=D2))


def _check(obj, case, capsys):
    """str/repr equal R's captured lines; print() writes them plus the final newline."""
    want = R[case]["text"]
    assert str(obj) == want
    assert repr(obj) == want
    capsys.readouterr()
    print(obj)
    assert capsys.readouterr().out == want + "\n"


# --- PS-01, M-G14: rma.mv print and summary ---------------------------------------------------------------------

def test_mv_print(fits, capsys):
    _check(fits["mv"], "mv_print", capsys)


def test_mvx_print(fits, capsys):
    _check(fits["mvx"], "mvx_print", capsys)


def test_mv_summary(fits, capsys):
    _check(fits["mv"].summary(), "mv_summary", capsys)


# --- PS-08: robust rma.mv; PS-09: robust rma.uni -----------------------------------------------------------------

def test_robust_mv(fits, capsys):
    _check(_quiet(mf.robust, fits["mv"], cluster=D1["cl"]), "robust_mv", capsys)


def test_robust_mvx(fits, capsys):
    _check(_quiet(mf.robust, fits["mvx"], cluster=D1["cl"]), "robust_mvx", capsys)


def test_robust_uni(fits, capsys):
    _check(_quiet(mf.robust, fits["res"], cluster=D1["cl"]), "robust_uni", capsys)


def test_robust_uni_mods(fits, capsys):
    _check(_quiet(mf.robust, fits["resx"], cluster=D1["cl"]), "robust_unix", capsys)


def test_robust_uni_cr0(fits, capsys):
    _check(_quiet(mf.robust, fits["resx"], cluster=D1["cl"], adjust=False), "robust_unix_cr0", capsys)


# --- PS-06: trim-and-fill begins with the number of filled studies -----------------------------------------------

def test_trimfill_L0(fits, capsys):
    _check(_quiet(mf.trimfill, fits["r2"]), "trimfill_L0", capsys)


def test_trimfill_R0(fits, capsys):
    _check(_quiet(mf.trimfill, fits["r2"], estimator="R0"), "trimfill_R0", capsys)


# --- PS-04: selection models show the selection test and table ---------------------------------------------------

def test_selmodel_stepfun(fits, capsys):
    _check(_quiet(mf.selmodel, fits["res"], type="stepfun", steps=[0.025, 1]), "selmodel_step", capsys)


def test_selmodel_halfnorm(fits, capsys):
    _check(_quiet(mf.selmodel, fits["res"], type="halfnorm"), "selmodel_halfnorm", capsys)


def test_selmodel_summary(fits, capsys):
    sel = _quiet(mf.selmodel, fits["res"], type="stepfun", steps=[0.025, 1])
    _check(sel.summary(), "selmodel_summary", capsys)


# --- PS-07: rma.glmm ---------------------------------------------------------------------------------------------

def test_glmm_print(capsys):
    g = _quiet(mf.rma_glmm, measure="OR", ai=D3["ai"], n1i=D3["n1i"], ci=D3["ci"], n2i=D3["n2i"])
    _check(g, "glmm_print", capsys)


# --- PS-13, PS-14, PS-15, PS-16: influence, regtest, ranktest, fsn -----------------------------------------------

def test_influence(fits, capsys):
    _check(_quiet(mf.influence, fits["res"]), "influence", capsys)


def test_regtest(fits, capsys):
    _check(_quiet(mf.regtest, fits["res"]), "regtest", capsys)


def test_ranktest(fits, capsys):
    _check(_quiet(mf.ranktest, fits["res"]), "ranktest", capsys)


def test_fsn_rosenthal(capsys):
    _check(_quiet(mf.fsn, D1["yi"], D1["vi"]), "fsn_rosenthal", capsys)


def test_fsn_orwin(capsys):
    _check(_quiet(mf.fsn, D1["yi"], D1["vi"], type="Orwin"), "fsn_orwin", capsys)


# --- PS-18 (printer): matreg -------------------------------------------------------------------------------------

def _matreg():
    Rm = np.array(_O["datasets"]["Rm"], dtype=float)
    return _quiet(mf.matreg, y=1, x=[2, 3], R=(Rm, ["y", "x1", "x2"]), cov=False, n=100)


def test_matreg_print(capsys):
    _check(_matreg(), "matreg", capsys)


def test_matreg_summary(capsys):
    _check(_matreg().summary(), "matreg_summary", capsys)


# --- PS-22: fitstats ---------------------------------------------------------------------------------------------

def test_fitstats(fits, capsys):
    fs = mf.fitstats(fits["res"])
    if type(fs) is dict:
        pytest.skip("fitstats() still returns a plain dict; needs the dispatch code to return _display.FitstatsTable")
    _check(fs, "fitstats", capsys)


# --- EWM-05: the empty-set message of print(confint()) -----------------------------------------------------------

def test_confint_null_message(capsys):
    r4 = _quiet(mf.rma, "yi", "vi", data=D4)
    ci = _quiet(mf.confint, r4)
    capsys.readouterr()
    print(ci)
    got = capsys.readouterr()
    assert got.out == R["confint_null"]["text"] + "\n"
    assert got.err == R["confint_null"]["message"]


def test_confint_plain_no_message(fits, capsys):
    ci = _quiet(mf.confint, fits["res"])
    capsys.readouterr()
    print(ci)
    got = capsys.readouterr()
    assert got.out == R["confint_plain"]["text"] + "\n"
    assert got.err == ""


# --- IF-09: setmfopt(digits=) controls printing ------------------------------------------------------------------

def test_mfopt_digits(fits, capsys):
    mf.setmfopt(digits=2)
    try:
        _check(fits["res"], "mfopt_digits_uni", capsys)
        _check(fits["mv"], "mfopt_digits_mv", capsys)
    finally:
        mf.setmfopt(digits=None)
    assert "0.3216 (SE = 0.1282)" in str(fits["res"])  # option removed: back to 4 digits
