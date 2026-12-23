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


# ---- "Extra argument(s) disregarded" and its neighbours (the same calls were run in R 5.3-4) -------------------------

def _warns(f, *a, **kw):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        res = f(*a, **kw)
    return [str(w.message) for w in ws], res


def _models():
    d = dict(yi=YI, vi=VI, ab=AB, id=np.arange(1, 14))
    ai, bi = np.array([10, 17, 3, 41, 30, 13, 9, 43.]), np.array([203, 347, 131, 322, 390, 260, 64, 335.])
    ci, di = np.array([27, 26, 17, 70, 10, 44, 45, 36.]), np.array([183, 178, 381, 394, 134, 261, 65, 215.])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return dict(
            uni=mf.rma(YI, VI, method="REML"), unim=mf.rma(YI, VI, mods="~ab", data=d, method="REML"),
            ls=mf.rma(YI, VI, scale="~ab", mods="~ab", data=d, method="ML"),
            mv=mf.rma_mv("yi", "vi", mods="~ab", random="~1|id", data=d, method="ML"),
            mh=mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR"))


@pytest.mark.parametrize("model,kw,names", [
    ("mv", dict(fixed=True, random=False), ["random"]),
    ("ls", dict(type="PL"), ["type"]),
    ("mh", dict(fixed=True), ["fixed"]),
    ("mh", dict(type="PL", foo=2), ["type", "foo"]),
    ("uni", dict(alpha=1), ["alpha"]),
])
def test_confint_arguments_that_are_not_formals_of_the_method_are_disregarded(model, kw, names):
    ws, _ = _warns(mf.confint, _models()[model], **kw)
    msg = "Extra argument%s(%s) disregarded." % ("s " if len(names) > 1 else " ", ", ".join("'%s'" % n for n in names))
    assert msg in ws


def test_confint_formal_arguments_do_not_warn():
    m = _models()
    assert [w for w in _warns(mf.confint, m["mv"], fixed=True)[0] if "Extra" in w] == []
    assert [w for w in _warns(mf.confint, m["uni"], fixed=True, random=False)[0] if "Extra" in w] == []


@pytest.mark.parametrize("fn,model,kw,names", [
    (mf.rstudent, "uni", dict(cluster=np.arange(13) % 4), ["cluster"]),
    (mf.rstudent, "mh", dict(reestimate=False), ["reestimate"]),
    (mf.rstudent, "mv", dict(foo=1), ["foo"]),
    (mf.rstudent, "mv", dict(btt=1), ["btt"]),
    (mf.cooks_distance, "uni", dict(cluster=np.arange(13) % 4, foo=1), ["cluster", "foo"]),
    (mf.dfbetas, "uni", dict(reestimate=False), ["reestimate"]),
    (mf.dfbetas, "mv", dict(btt=1), ["btt"]),
])
def test_rstudent_family_extra_arguments_warn_like_r(fn, model, kw, names):
    ws, _ = _warns(fn, _models()[model], **kw)
    msg = "Extra argument%s(%s) disregarded." % ("s " if len(names) > 1 else " ", ", ".join("'%s'" % n for n in names))
    assert msg in ws


@pytest.mark.parametrize("fn,model,kw", [(mf.rstudent, "uni", dict(btt=1)), (mf.cooks_distance, "uni", dict(btt=1)),
                                         (mf.cooks_distance, "mv", dict(btt=1)), (mf.dfbetas, "uni", dict(btt=1)),
                                         (mf.rstudent, "mv", dict(LB=True)),
                                         (mf.rstudent, "mv", dict(cluster=np.arange(13) % 4))])
def test_rstudent_family_arguments_r_takes_do_not_warn(fn, model, kw):
    assert [w for w in _warns(fn, _models()[model], **kw)[0] if "Extra" in w] == []


def test_rstudent_time_prints_processing_time(capsys):
    mf.rstudent(_models()["uni"], time=True)
    assert "Processing time:" in capsys.readouterr().out


@pytest.mark.parametrize("model,kw,names", [("ls", dict(hetvar=0.1), ["hetvar"]),
                                            ("ls", dict(tau2_levels=1), ["tau2.levels"]),
                                            ("uni", dict(newscale=1), ["newscale"])])
def test_predict_arguments_without_formal_are_disregarded(model, kw, names):
    ws, _ = _warns(mf.predict, _models()[model], **kw)
    assert "Extra argument (%s) disregarded." % ", ".join("'%s'" % n for n in names) in ws


@pytest.mark.parametrize("model", ["mv", "unim"])
def test_predict_mv_tau2_levels_with_fitted_values_warns(model):
    m = _models()[model]
    ws, _ = _warns(mf.predict, m, tau2_levels=1)
    assert ("Arguments 'tau2.levels' and 'gamma2.levels' ignored when obtaining fitted values." in ws) == (model == "mv")


def test_predict_numeric_prob_is_the_text_of_the_number():
    r = _models()["uni"]
    num = mf.predict(r, prob=0.1)
    txt = mf.predict(r, prob=">0.1")
    np.testing.assert_array_equal(np.asarray(num.prob), np.asarray(txt.prob))


# ---- logical flags of the wrong type stop as in R (each pair of messages was read from R 5.3-4) --------------------

IF_MSG = ("argument is not interpretable as logical", "the condition has length > 1")
NOT_MSG = ("invalid argument type", "'length = 2' in coercion to 'logical(1)'")
AND_MSG = ("invalid 'x' type in 'x && y'", "'length = 2' in coercion to 'logical(1)'")
OR_MSG = ("invalid 'x' type in 'x || y'", "'length = 2' in coercion to 'logical(1)'")
VIF_PROGBAR_MSG = ("invalid argument type", "the condition has length > 1")


def _flag_cases():
    ai, bi = np.array([5, 6, 7, 4, 8, 3, 6, 5.]), np.array([20, 22, 18, 25, 17, 30, 21, 19.])
    ci, di = np.array([8, 9, 6, 7, 9, 5, 10, 6.]), np.array([18, 20, 22, 24, 16, 28, 19, 21.])
    d = dict(yi=YI, vi=VI, ab=AB, id=np.arange(1, 14))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit, fitm = mf.rma(YI, VI), mf.rma(YI, VI, mods="~ab", data=d)
    return [
        (lambda v: mf.rma_uni(YI, VI, intercept=v), NOT_MSG), (lambda v: mf.rma_uni(YI, VI, weighted=v), IF_MSG),
        (lambda v: mf.rma_uni(YI, VI, verbose=v), IF_MSG),
        (lambda v: mf.rma_mv(YI, VI, random="~1|id", data=d, intercept=v), NOT_MSG),
        (lambda v: mf.rma_mv(YI, VI, random="~1|id", data=d, sparse=v), IF_MSG),
        (lambda v: mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, verbose=v), IF_MSG),
        (lambda v: mf.rma_peto(ai=ai, bi=bi, ci=ci, di=di, verbose=v), IF_MSG),
        (lambda v: mf.predict(fit, addx=v), IF_MSG), (lambda v: mf.predict(fit, vcov=v), IF_MSG),
        (lambda v: mf.confint(fit, fixed=v), NOT_MSG), (lambda v: mf.confint(fit, random=v), NOT_MSG),
        (lambda v: mf.confint(fit, verbose=v), IF_MSG),
        (lambda v: mf.permutest(fit, iter=20, exact=v), OR_MSG), (lambda v: mf.permutest(fit, iter=20, progbar=v), IF_MSG),
        (lambda v: mf.vif(fitm, table=v), AND_MSG), (lambda v: mf.vif(fitm, reestimate=v), AND_MSG),
        (lambda v: mf.vif(fitm, progbar=v), VIF_PROGBAR_MSG),
        (lambda v: mf.leave1out(fit, progbar=v), IF_MSG), (lambda v: mf.cumul(fit, progbar=v), IF_MSG),
        (lambda v: mf.influence(fit, progbar=v), IF_MSG), (lambda v: mf.trimfill(fit, verbose=v), IF_MSG),
        (lambda v: mf.selmodel(fit, type="beta", verbose=v), IF_MSG),
    ]


@pytest.mark.parametrize("i", range(21))
def test_wrong_type_flags_stop_as_in_r(i):
    f, (str_msg, vec_msg) = _flag_cases()[i]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(ValueError) as e1:
            f("x")
        assert str(e1.value) == str_msg
        with pytest.raises(ValueError) as e2:
            f([True, False])
        assert str(e2.value) == vec_msg


def test_proper_flags_still_pass():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = mf.rma(YI, VI, intercept=1, weighted=True, verbose=False)
        mf.predict(fit, addx=True, vcov=True)
        mf.confint(fit, fixed=True, random=False)
        mf.permutest(fit, iter=20, exact=False, progbar=False)
        mf.leave1out(fit, progbar=False)


def test_drop00_text_is_unknown_for_rma_mh_and_rma_peto():
    ai, bi = np.array([5, 6, 7, 4, 8, 3, 6, 5.]), np.array([20, 22, 18, 25, 17, 30, 21, 19.])
    ci, di = np.array([8, 9, 6, 7, 9, 5, 10, 6.]), np.array([18, 20, 22, 24, 16, 28, 19, 21.])
    for f in (mf.rma_mh, mf.rma_peto):
        with pytest.raises(ValueError, match="Unknown 'drop00' argument specified."):
            f(ai=ai, bi=bi, ci=ci, di=di, drop00="x")
