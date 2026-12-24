"""Round-13 follow-up; expected texts/values from R 4.6.0, metafor 5.3-4 (checked by hand with Rscript, 9 December 2026)."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

import metafor as mf
from metafor.r_graphics_funs import col2rgb

U = dict(yi=np.array([.1, .3, .2, .5, .4]), vi=np.array([.04, .05, .04, .06, .05]))
T = dict(ai=np.array([4, 6, 3, 62, 33, 180, 8.]), bi=np.array([119, 300, 228, 13536, 5036, 1361, 2537.]),
         ci=np.array([11, 29, 11, 248, 47, 372, 10.]), di=np.array([128, 274, 209, 12619, 5761, 1079, 619.]))


def _msg(f):
    with pytest.raises(Exception) as e:
        f()
    return str(e.value)


def test_funnel_yaxis_text():
    u = mf.rma(**U)
    want = "'arg' should be one of “sei”, “vi”, “seinv”, “vinv”, “ni”, “ninv”, “sqrtni”, “sqrtninv”, “lni”, “wi”"
    assert _msg(lambda: mf.funnel(u, yaxis="zz", draw=False)) == want


def test_hist_breaks_text():
    from metafor.r_graphics_funs import r_hist
    assert _msg(lambda: r_hist(np.array([1., 2, 3]), breaks="zz")) == "'arg' should be one of “sturges”, “fd”, “freedman-diaconis”, “scott”"


def test_rstandard_type_text():
    u = mf.rma(**U)
    assert _msg(lambda: mf.rstandard(u, type="zz")) == "'arg' should be one of “marginal”, “conditional”"


@pytest.mark.parametrize("c,want", [("DarkRed", (139, 0, 0)), ("dark red", (139, 0, 0)), ("Red", (255, 0, 0)), ("8", (158, 158, 158)),
                                    (8, (158, 158, 158)), (1, (0, 0, 0)), (9, (0, 0, 0)), (2, (223, 83, 107)), ("transparent", (255, 255, 255))])
def test_col2rgb_r_forms(c, want):
    assert tuple(col2rgb(c)) == want


def test_col2rgb_zero_is_error():
    assert _msg(lambda: col2rgb(0)) == "numerical color values must be positive"


def test_tes_binom_vi0_text():
    assert _msg(lambda: mf.tes(x=[1, 2], vi=[0, 1], test="binom")) == "'p' must be a single number between 0 and 1"


@pytest.mark.parametrize("xlim,want", [([np.nan], "'from' must be a finite number"), ([], "'from' must be of length 1"),
                                       ([0.0, np.nan], "'to' must be a finite number"), ([np.nan, 1.0], "'to' must be a finite number")])
def test_llplot_xlim_text(xlim, want):
    assert _msg(lambda: mf.llplot(measure="OR", xlim=xlim, xvals=20, draw=False, **T)) == want
