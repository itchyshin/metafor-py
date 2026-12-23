# SPDX-License-Identifier: GPL-2.0-only
"""forest() arguments checked against R 5.3-4 (the same calls were run in R and the traced primitives compared):
an explicit predstyle switches addpred on; a numeric lty turns into a character vector in R and is refused as a line
type; forest(addpred=TRUE) of a FE model with moderators stops with R's own message."""
import warnings
import numpy as np
import pytest
import metafor as mf
from metafor.forest_plot import forest_rma, forest_default, forest_cumul
from metafor.addpoly_plot import addpoly_rma

YI = np.array([-0.5, -1, 0.25, -0.75, -1.5, 0.1, -0.3, -0.9, 0.5, -0.2, -1.1, -0.6, 0.3])
VI = np.array([8, 10, 20, 12, 5, 30, 25, 9, 40, 16, 7, 14, 18]) / 64
AB = np.array([16, 37, 35, 13, 22, 42, 25, 35, 10, 16, 39, 22, 20], float)


def fit(method, mods=None):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma(YI, VI, mods=mods, data=dict(ab=AB) if mods else None, method=method)


def calls(x, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return [t["fn"] for t in forest_rma(x, draw=False, **kw)["trace"].to_json()]


def test_explicit_predstyle_line_adds_the_prediction_interval():
    re = fit("REML")
    assert calls(re) == calls(re, addpred=False)
    assert len(calls(re, predstyle="line")) == len(calls(re)) + 3     # R: 67 versus 64 primitives
    assert calls(re, predstyle="line") == calls(re, addpred=True)
    assert calls(re, predstyle="line", addpred=False) == calls(re, addpred=True)


@pytest.mark.parametrize("lty", [2, 1, [1, 2]])
def test_numeric_lty_is_refused_as_r_does(lty):
    with pytest.raises(ValueError, match="invalid line type: must be length 2, 4, 6 or 8"):
        forest_rma(fit("REML"), lty=lty, draw=False)


def test_numeric_lty_is_refused_by_forest_default():
    with pytest.raises(ValueError, match="invalid line type: must be length 2, 4, 6 or 8"):
        forest_default(YI, VI, lty=2, draw=False)


def test_numeric_lty_kept_numeric_when_long_enough_and_hex_strings():
    re = fit("REML")
    assert calls(re, lty=[1, 2, 3]) == calls(re)
    assert calls(re, lty="44") == calls(re)
    forest_default(YI, VI, lty=[1, 2], draw=False)
    forest_default(YI, VI, lty=44, draw=False)
    with pytest.raises(ValueError, match="zeroes are not allowed"):
        forest_rma(re, lty="0a", draw=False)
    with pytest.raises(ValueError, match="invalid hex digit"):
        forest_rma(re, lty="zz", draw=False)


def test_numeric_lty_in_cumul_and_addpoly():
    re = fit("REML")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cu = mf.cumul(re)
        with pytest.raises(ValueError, match="invalid line type"):
            forest_cumul(cu, lty=1, draw=False)
        f = forest_rma(re, draw=False)
        with pytest.raises(ValueError, match="invalid line type"):
            addpoly_rma(re, trace=f["trace"], draw=False, addpred=True, row=-1, lty=2)
        addpoly_rma(re, trace=f["trace"], draw=False, addpred=True, row=-1, lty="44")


@pytest.mark.parametrize("kw", [dict(addpred=True), dict(predstyle="bar")])
def test_addpred_fe_with_moderators_stops_like_r(kw):
    with pytest.raises(ValueError, match="'from' must be of length 1"):
        forest_rma(fit("FE", "~ ab"), draw=False, **kw)
    forest_rma(fit("FE", "~ ab"), draw=False)       # without addpred R draws


def test_predict_rma_mv_fe_has_no_prediction_interval_like_r(capsys):
    d = dict(yi=YI, vi=VI, ab=AB, id=np.arange(1, 14))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fe = mf.rma_mv("yi", "vi", data=d, method="FE")
        fem = mf.rma_mv("yi", "vi", mods="~ab", data=d, method="FE")
        re = mf.rma_mv("yi", "vi", random="~1|id", data=d, method="REML")
        for f in (fe, fem):
            p = mf.predict(f)
            assert not any(k in p.keys() for k in ("pi_lb", "pi_ub", "cr_lb", "cr_ub"))
            print(p)
        assert all(k in mf.predict(re).keys() for k in ("pi_lb", "pi_ub", "cr_lb", "cr_ub"))
    out = capsys.readouterr().out
    assert "pi.lb" not in out and "ci.lb" in out
