"""Error / warning texts and the bundled-data 'measure' attribute, compared with texts produced by R metafor 5.3-4
(each expected string below was copied from a fresh R run, not from the Python code)."""
import warnings

import pandas as pd
import pytest

import metafor as m
from metafor.datasets import load_dataset

D = pd.DataFrame(dict(yi=[.1, .3, .2, .5, .4], vi=[.1, .2, .1, .3, .2], x=[1, 2, 3, 4, 5]))

ERR = [
    (lambda: m.rma("yi", "vi", data=D, mods="~x", scale="~x", link="foo"), "'arg' should be one of “log”, “identity”"),
    (lambda: m.rma("zz", "vi", data=D), "Cannot find the object/variable ('zz') specified for the 'yi' argument."),
    (lambda: m.rma_mv("yi", "vi", random="~1|x", data=D, dfs="foo"), "'arg' should be one of “residual”, “contain”"),
    (lambda: m.rma_mv("zz", "vi", random="~1|x", data=D), "Cannot find the object/variable ('zz') specified for the 'yi' argument."),
]


@pytest.mark.parametrize("fn,msg", ERR)
def test_error_text_matches_r(fn, msg):
    with pytest.raises(Exception) as ei:
        fn()
    assert str(ei.value) == msg


def test_smd_size_warning_matches_r():
    d2 = D.copy()
    d2.loc[2, "yi"] = 2.5
    with pytest.warns(UserWarning) as w:
        m.rma("yi", "vi", data=d2, measure="SMD")
    assert any(str(x.message) == "One or more SMD values are unusually large (i.e., abs(yi) > 2).\n"
               "Maybe SEs were used in place of SDs to compute them?" for x in w)


@pytest.mark.parametrize("name,measure", [("assink2016", "SMD"), ("bangertdrowns2004", "SMD"),
                                          ("konstantopoulos2011", "SMD"), ("raudenbush1985", "SMD"),
                                          ("hackshaw1998", "OR"), ("begg1989", "PR"), ("berkey1998", "MD")])
def test_bundled_yi_carries_measure(name, measure):
    d = load_dataset("dat." + name)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert m.rma(yi="yi", vi="vi", data=d).measure == measure
        # a recomputed column no longer carries R's attribute
        d2 = d.copy()
        d2["yi"] = d2["yi"] * 1.0001
        assert m.rma(yi="yi", vi="vi", data=d2).measure == "GEN"



# ---- second round: texts and fits copied from fresh R 5.3-4 runs (seeds 20261211 to 20261214) -------------------------
import numpy as np

_YI = [0.547126309378262, -0.00398511222176966, 0.169910498500365, -0.65062839207102, -0.262040237189883,
       0.317039798339103, 0.229675990395864, 0.106369710404046, -0.00781832588442363, -0.196381517689239]
_VI = [0.0779800171032548, 0.283479224434122, 0.117398929651827, 0.279138534376398, 0.293482092441991,
       0.127955194134265, 0.143451214572415, 0.0978817547205836, 0.266914672832936, 0.264688414605334]
_DF = pd.DataFrame(dict(yi=_YI, vi=_VI, s=range(1, 11)))


def test_dataframe_yi_with_yi_and_vi_columns():
    msg = "The object/variable specified for the 'yi' argument is a data frame with multiple columns."
    for fn in (lambda: m.rma(_DF[["yi", "vi"]], _DF.vi), lambda: m.rma(yi=_DF[["yi", "vi"]], data=_DF),
               lambda: m.rma_mv(_DF[["yi", "vi"]], _DF.vi, random="~1|s", data=_DF)):
        with pytest.raises(ValueError) as ei:
            fn()
        assert str(ei.value) == msg


def test_empty_model_matrix_is_coerced_like_r():
    warn = "Cannot fit model with an empty model matrix. Coerced an intercept into the model."
    with pytest.warns(UserWarning) as w:
        r1 = m.rma("yi", "vi", mods="~0", data=_DF)
    assert any(str(x.message) == warn for x in w)
    with pytest.warns(UserWarning) as w:
        r2 = m.rma_mv("yi", "vi", mods="~-1", random="~1|s", data=_DF)
    assert any(str(x.message) == warn for x in w)
    assert abs(r1.beta[0] - 0.14941152594242) < 1e-8
    assert abs(r2.beta[0] - 0.149411525905032) < 1e-8


@pytest.mark.parametrize("fn", [lambda: m.rma("yi", "vi", mods="~zz", data=_DF),
                                lambda: m.rma_mv("yi", "vi", mods="~zz", random="~1|s", data=_DF)])
def test_missing_moderator_text(fn):
    with pytest.raises(ValueError) as ei:
        fn()
    assert str(ei.value) == "object 'zz' not found"


def test_tau2_text_matches_r():
    with pytest.raises(TypeError, match="^non-numeric argument to binary operator$"):
        m.rma("yi", "vi", tau2="abc", data=_DF)
    with pytest.raises(ValueError, match="^Argument 'tau2' must be a scalar.$"):
        m.rma("yi", "vi", tau2=[1, 2], data=_DF)
    with pytest.raises(ValueError, match="^Some marginal variances are negative.$"):
        m.rma("yi", "vi", tau2=-1, data=_DF)


_INF = {"FE": "W:NaNs produced", "EE": "W:NaNs produced", "CE": "W:NaNs produced",
        **{k: "E:NA/NaN/Inf in foreign function call (arg 1)" for k in ("DL", "HS", "HE", "SJ", "HSk", "SJIT")},
        **{k: "E:missing value where TRUE/FALSE needed" for k in ("EB", "PM", "MP", "DLIT", "ML", "REML")}}


@pytest.mark.parametrize("meth", sorted(_INF))
def test_infinite_yi_matches_r_without_numpy_warnings(meth):
    yi = np.array([.1, .2, np.inf, .4, .5, .3, .6, .1])
    vi = np.linspace(.05, .2, 8)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            m.rma(yi, vi, method=meth)
            got = [str(x.message) for x in w]
            assert got == ["NaNs produced"] and _INF[meth].startswith("W:")
            assert got[0] == _INF[meth][2:]
        except ValueError as e:
            assert _INF[meth] == "E:" + str(e)
            assert [str(x.message) for x in w] == []


# ---- third round (fresh R 5.3-4, seeds 20261220 to 20261222) ---------------------------------------------------------
def test_rma_mv_random_missing_variable_text():
    for r in ("~1|zz", ["~1|s", "~1|zz"]):
        with pytest.raises(ValueError) as ei:
            m.rma_mv("yi", "vi", random=r, data=_DF)
        assert str(ei.value) == "object 'zz' not found"


def test_tau2_list_text():
    with pytest.raises(ValueError) as ei:
        m.rma("yi", "vi", tau2=[[1]], data=_DF)
    assert str(ei.value) == "invalid 'type' (list) of argument"
    # with a moderator R fits (no error)
    d = _DF.assign(x=np.arange(10.0))
    assert np.isinf(m.rma("yi", "vi", mods="~x", tau2=np.inf, data=d).tau2)


def test_rma_mv_sigma2_text():
    for v in ("abc", [[1]]):
        with pytest.raises(TypeError) as ei:
            m.rma_mv("yi", "vi", random="~1|s", sigma2=v, data=_DF)
        assert str(ei.value) == "non-numeric argument to binary operator"


@pytest.mark.parametrize("meth", ["FE", "EE", "CE"])
@pytest.mark.parametrize("bad", [np.inf, -np.inf])
def test_infinite_yi_with_moderator_stops_like_r(meth, bad):
    d = _DF.assign(x=np.arange(10.0))
    d.loc[2, "yi"] = bad
    with pytest.warns(UserWarning) as w:
        with pytest.raises(ValueError) as ei:
            m.rma("yi", "vi", mods="~x", data=d, method=meth)
    assert str(ei.value) == ("error in evaluating the argument 'object' in selecting a method for function 'summary': "
                             "NA/NaN/Inf in 'y'")
    assert [str(x.message) for x in w] == ["NaNs produced"]


# ---- fourth round (fresh R 5.3-4, seeds 20261231 to 20261235; 5 data sets per check) ---------------------------------
_D4 = _DF.assign(x1=np.arange(10.0) % 4, x2=np.cos(np.arange(10.0)), cl=[1, 1, 2, 2, 3, 3, 4, 4, 5, 5], inn=[1, 2] * 5)


def test_btt_character_vector_uses_first_element_with_r_warning():
    with pytest.warns(UserWarning) as w:
        r = m.rma("yi", "vi", mods="~x1+x2", data=_D4, btt=["x1", "x2"])
    assert any(str(x.message) == "argument 'pattern' has length > 1 and only the first element will be used" for x in w)
    assert list(r.btt) == [2]
    with pytest.warns(UserWarning):
        r2 = m.rma_mv("yi", "vi", mods="~x1+x2", random="~1|s", data=_D4, btt=["x1", "x2"])
    assert list(r2.btt) == [2]
    with pytest.raises(ValueError, match="^Non-existent coefficient\\(s\\) specified via 'btt'.$"):
        m.rma("yi", "vi", mods="~x1+x2", data=_D4, btt=np.nan)


def test_rho_texts():
    kw = dict(random="~inn|cl", data=_D4)
    with pytest.raises(ValueError, match=r"^Specified value\(s\) of rho must be in \[-1,1\].$"):
        m.rma_mv("yi", "vi", struct="CS", rho="abc", **kw)
    with pytest.raises(ValueError, match=r"^Specified value\(s\) of rho must be in \[0,1\].$"):
        m.rma_mv("yi", "vi", struct="CAR", rho="a", **kw)
    for v in ("0.2", [[0.2]]):
        with pytest.raises(TypeError, match="^non-numeric argument to binary operator$"):
            m.rma_mv("yi", "vi", struct="CS", rho=v, **kw)


def test_tau2_list_of_two_and_list_na():
    with pytest.raises(ValueError, match="^Argument 'tau2' must be a scalar.$"):
        m.rma("yi", "vi", tau2=[[1], [2]], data=_D4)
    r = m.rma("yi", "vi", tau2=[[np.nan]], data=_D4)       # R fits (NA means: estimate)
    assert r.tau2 == m.rma("yi", "vi", data=_D4).tau2


def test_infinite_yi_intercept_only_fe_has_nan_qe_and_mv_stops():
    yi = np.array([.1, .2, np.inf, .4, .3])
    with pytest.warns(UserWarning):
        r = m.rma(yi, np.full(5, .1), method="FE")
    assert np.isnan(r.QE) and np.isnan(r.QEp) and r.tau2 == 0
    d = _D4.copy()
    d.loc[2, "yi"] = np.inf
    for kw in (dict(), dict(mods="~x1")):
        with pytest.raises(ValueError, match="^Error in check for redundant predictors.$"):
            m.rma_mv("yi", "vi", random="~1|s", data=d, **kw)


def test_remlf_text_gives_nan_loglik():
    r = m.rma("yi", "vi", data=_D4, control={"REMLf": "a"})
    assert np.isnan(float(m.logLik(r)))


@pytest.mark.parametrize("kw,exc,msg", [
    (dict(level=True), ValueError, "The 'level' argument must be numeric."),
    (dict(level="a"), ValueError, "Argument 'level' must be between 0 and 100."),
    (dict(level=np.nan), ValueError, "missing value where TRUE/FALSE needed"),
    (dict(digits=np.nan), ValueError, "missing value where TRUE/FALSE needed"),
    (dict(test=True), ValueError, "Unknown option specified for the 'test' argument."),
    (dict(test=["z", "t"]), ValueError, "the condition has length > 1"),
    (dict(method=np.nan), ValueError, "Unknown 'method' specified."),
    (dict(slab=True), ValueError, "Length of the 'slab' argument (1) does not correspond to the size of the dataset (10)."),
    (dict(control={"tau2.min": "a"}), TypeError, "non-numeric argument to binary operator"),
])
def test_rma_argument_checks_match_r(kw, exc, msg):
    with pytest.raises(exc) as ei:
        m.rma("yi", "vi", data=_D4, **kw)
    assert str(ei.value) == msg


@pytest.mark.parametrize("kw,msg", [
    (dict(struct=np.nan), "Unknown 'struct' specified."),
    (dict(struct=1), "Unknown 'struct' specified."),
    (dict(method=["ML", "REML"]), "the condition has length > 1"),
    (dict(Rscale=[0, 1]), "the condition has length > 1"),
    (dict(control={"hessian": True}), "$ operator is invalid for atomic vectors"),
    (dict(control={"cholesky": "abc"}), "invalid 'x' type in 'x && y'"),
    (dict(digits=np.nan), "missing value where TRUE/FALSE needed"),
])
def test_rma_mv_argument_checks_match_r(kw, msg):
    kw.setdefault("random", "~1|s")
    if "struct" in kw:
        kw["random"] = "~inn|cl"
    with pytest.raises(ValueError) as ei:
        m.rma_mv("yi", "vi", data=_D4, **kw)
    assert str(ei.value) == msg


def test_control_that_is_not_a_named_list_is_ignored_like_r():
    ref = m.rma("yi", "vi", data=_D4).tau2
    assert m.rma("yi", "vi", data=_D4, control="abc").tau2 == ref
    assert m.rma("yi", "vi", data=_D4, control=[1]).tau2 == ref


def test_rma_mv_random_function_terms():
    with pytest.raises(ValueError, match="^object 'zz' not found$"):
        m.rma_mv("yi", "vi", random="~1|log(zz)", data=_D4)
    a = m.rma_mv("yi", "vi", random="~1|log(s)", data=_D4)
    b = m.rma_mv("yi", "vi", random="~1|s", data=_D4)
    assert abs(float(np.ravel(a.sigma2)[0]) - float(np.ravel(b.sigma2)[0])) < 1e-8
