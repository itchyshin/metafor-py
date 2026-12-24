# SPDX-License-Identifier: GPL-2.0-only
"""Logical flags of the wrong type, checked where R first uses them (R 5.3-4: the same calls were run in R and the
messages compared).  A call with two mistakes gives the message of the one R meets first; NA and empty vectors stop
as in R; the strings "T" and "TRUE" pass an if () and stop at a later && or ||."""
import warnings
import numpy as np
import pytest
import metafor as mf

YI = np.array([-0.5, -1, 0.25, -0.75, -1.5, 0.1, -0.3, -0.9, 0.5, -0.2, -1.1, -0.6, 0.3])
VI = np.array([8, 10, 20, 12, 5, 30, 25, 9, 40, 16, 7, 14, 18]) / 64
X1 = np.array([1.0, 2, 3, 1, 5, 2, 3, 1, 4, 2, 5, 3, 1])
ID = np.arange(1, 14)
D = dict(yi=YI, vi=VI, x1=X1, id=ID)
AI = np.array([5, 6, 7, 4, 8, 3, 6, 5, 9, 4, 7, 6.])
BI = np.array([20, 22, 18, 25, 17, 30, 21, 19, 24, 23, 20, 22.])
CI = np.array([8, 9, 6, 7, 9, 5, 10, 6, 8, 9, 7, 5.])
DI = np.array([18, 20, 22, 24, 16, 28, 19, 21, 20, 22, 18, 25.])


def msg(f):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            f()
        except Exception as e:
            return str(e)
    return "ok"


@pytest.fixture(scope="module")
def fits():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        o = {}
        o["fit"] = mf.rma(YI, VI)
        o["fe"] = mf.rma(YI, VI, method="FE")
        o["mods"] = mf.rma(YI, VI, mods="~x1", data=D)
        o["mv"] = mf.rma_mv("yi", "vi", random="~1|id", data=D)
        o["ls"] = mf.rma(YI, VI, scale="~x1", data=D)
        o["sel"] = mf.selmodel(o["fit"], type="stepfun", steps=[0.025])
        return o


# two mistakes: R meets the other one first
def test_two_mistakes_give_the_message_r_meets_first(fits):
    assert msg(lambda: mf.vif(fits["fit"], progbar="x")) == "VIFs not applicable to intercept-only models."
    assert msg(lambda: mf.vif(fits["fit"], table="x")) == "VIFs not applicable to intercept-only models."
    assert msg(lambda: mf.trimfill(fits["mods"], verbose="x")) == \
        "Trim-and-fill method only applicable to models without moderators."
    assert "no applicable method" in msg(lambda: mf.trimfill(fits["mv"], verbose="x"))
    assert msg(lambda: mf.confint(fits["fe"], verbose="x")) == "Model does not contain a random-effects component."
    assert msg(lambda: mf.confint(fits["fit"], fixed=True, random=False, verbose="x")) == "ok"
    assert msg(lambda: mf.confint(fits["fit"], fixed=True, random="x")) == "argument is not interpretable as logical"
    assert msg(lambda: mf.leave1out(fits["mods"], progbar="x")) == "Method only applicable to models without moderators."
    assert msg(lambda: mf.cumul(fits["mods"], progbar="x")) == "Method only applicable to models without moderators."
    assert msg(lambda: mf.permutest(fits["fit"], exact="x", iter=1)) == "Argument 'iter' must be >= 2."
    assert msg(lambda: mf.rma_mh(ai=[1, 2], bi=[3, 4], ci=[2, 3], di=[4, 5], measure="RR2", verbose="x")) == \
        "Mantel-Haenszel method can only be used with measures OR, RR, RD, IRR, and IRD."
    assert msg(lambda: mf.predict(fits["fit"], vcov="x", hetvar="a")) == "Argument 'hetvar' must be a numeric vector."
    assert msg(lambda: mf.rma_mh(ai=[1, 2], bi=[3, 4], ci=[2, 3], di=[4, 5], drop00="x", to="zz")) == \
        "Unknown 'to' argument specified."


NA = np.nan
CASES = [
    # (call, value, R's message)
    ("rma intercept", lambda v: mf.rma(YI, VI, intercept=v), "x", "invalid argument type"),
    ("rma intercept", lambda v: mf.rma(YI, VI, intercept=v), NA, "missing value where TRUE/FALSE needed"),
    ("rma intercept", lambda v: mf.rma(YI, VI, intercept=v), [], "missing value where TRUE/FALSE needed"),
    ("rma intercept", lambda v: mf.rma(YI, VI, intercept=v), None, "invalid argument type"),
    ("rma weighted", lambda v: mf.rma(YI, VI, weighted=v), NA, "missing value where TRUE/FALSE needed"),
    ("rma weighted", lambda v: mf.rma(YI, VI, weighted=v), [], "argument is of length zero"),
    ("rma weighted", lambda v: mf.rma(YI, VI, weighted=v), None, "argument is of length zero"),
    ("rma verbose", lambda v: mf.rma(YI, VI, verbose=v), "T", "invalid 'x' type in 'x && y'"),
    ("rma verbose", lambda v: mf.rma(YI, VI, verbose=v), "x", "argument is not interpretable as logical"),
    ("rma verbose", lambda v: mf.rma(YI, VI, verbose=v), NA, "missing value where TRUE/FALSE needed"),
    ("rma verbose", lambda v: mf.rma(YI, VI, verbose=v), [], "argument is of length zero"),
    ("rma_mv sparse", lambda v: mf.rma_mv("yi", "vi", random="~1|id", data=D, sparse=v), "T", "invalid 'x' type in 'x && y'"),
    ("rma_mv sparse", lambda v: mf.rma_mv("yi", "vi", random="~1|id", data=D, sparse=v), NA, "missing value where TRUE/FALSE needed"),
    ("rma_mv sparse", lambda v: mf.rma_mv("yi", "vi", random="~1|id", data=D, sparse=v), [], "argument is of length zero"),
    ("rma_mv intercept", lambda v: mf.rma_mv("yi", "vi", random="~1|id", data=D, intercept=v), NA, "missing value where TRUE/FALSE needed"),
    ("rma_mv verbose", lambda v: mf.rma_mv("yi", "vi", random="~1|id", data=D, verbose=v), NA, "missing value where TRUE/FALSE needed"),
    ("rma_mh verbose", lambda v: mf.rma_mh(ai=AI, bi=BI, ci=CI, di=DI, verbose=v), "T", "invalid 'x' type in 'x || y'"),
    ("rma_peto verbose", lambda v: mf.rma_peto(ai=AI, bi=BI, ci=CI, di=DI, verbose=v), NA, "missing value where TRUE/FALSE needed"),
    ("rma_mh drop00", lambda v: mf.rma_mh(ai=AI, bi=BI, ci=CI, di=DI, drop00=v), 0, "Unknown 'drop00' argument specified."),
    ("rma_mh drop00", lambda v: mf.rma_mh(ai=AI, bi=BI, ci=CI, di=DI, drop00=v), 2, "Unknown 'drop00' argument specified."),
    ("rma_mh drop00", lambda v: mf.rma_mh(ai=AI, bi=BI, ci=CI, di=DI, drop00=v), NA, "Unknown 'drop00' argument specified."),
    ("rma_peto drop00", lambda v: mf.rma_peto(ai=AI, bi=BI, ci=CI, di=DI, drop00=v), "T", "Unknown 'drop00' argument specified."),
    ("rma_mh drop00", lambda v: mf.rma_mh(ai=AI, bi=BI, ci=CI, di=DI, drop00=v), [],
     "Argument 'drop00' should specify one or two values (see 'help(rma.mh)')."),
    ("rma_peto drop00", lambda v: mf.rma_peto(ai=AI, bi=BI, ci=CI, di=DI, drop00=v), None,
     "Argument 'drop00' should specify one or two values (see 'help(rma.peto)')."),
]


@pytest.mark.parametrize("name,f,v,expected", CASES, ids=[c[0] + ":" + repr(c[2]) for c in CASES])
def test_wrong_flag_stops_as_r(name, f, v, expected):
    assert msg(lambda: f(v)) == expected


def test_flags_in_methods(fits):
    fit, mods, mv, ls, sel = (fits[k] for k in ("fit", "mods", "mv", "ls", "sel"))
    I = "argument is not interpretable as logical"
    NAm = "missing value where TRUE/FALSE needed"
    L0 = "argument is of length zero"
    assert msg(lambda: mf.predict(fit, addx=NA)) == NAm
    assert msg(lambda: mf.predict(fit, addx=[])) == L0
    assert msg(lambda: mf.predict(fit, vcov="T")) == "operations are possible only for numeric, logical or complex types"
    assert msg(lambda: mf.predict(mv, addx="x")) == I
    assert msg(lambda: mf.predict(mv, vcov="T")) == "operations are possible only for numeric, logical or complex types"
    assert msg(lambda: mf.predict(ls, addx=NA)) == NAm
    assert msg(lambda: mf.confint(fit, fixed=NA)) == NAm
    assert msg(lambda: mf.confint(fit, fixed=[])) == L0
    assert msg(lambda: mf.confint(fit, random=[])) == NAm
    assert msg(lambda: mf.confint(fit, verbose="T")) == "ok"
    assert msg(lambda: mf.confint(fit, verbose=[])) == L0
    for x in (mv, ls, sel):                     # fixed= and verbose= of the other methods
        assert msg(lambda: mf.confint(x, fixed="x")) == "invalid argument type"
        assert msg(lambda: mf.confint(x, fixed=[True, False])) == "'length = 2' in coercion to 'logical(1)'"
        assert msg(lambda: mf.confint(x, fixed=[])) == NAm
        assert msg(lambda: mf.confint(x, verbose="x")) == I
        assert msg(lambda: mf.confint(x, verbose=[True, False])) == "the condition has length > 1"
    assert msg(lambda: mf.confint(ls, alpha=1, verbose=NA)) == NAm
    assert msg(lambda: mf.confint(mv, sigma2=1, verbose="x")) == I
    assert msg(lambda: mf.confint(sel, tau2=1, verbose="x")) == I
    assert msg(lambda: mf.selmodel(fit, type="stepfun", steps=[0.025], verbose="T")) == "invalid 'x' type in 'x || y'"
    assert msg(lambda: mf.permutest(fit, iter=20, exact=None)) == "invalid 'x' type in 'x || y'"
    assert msg(lambda: mf.permutest(fit, iter=20, exact=NA)) == NAm
    assert msg(lambda: mf.permutest(fit, iter=20, progbar=[])) == L0
    assert msg(lambda: mf.vif(mods, table=NA)) == NAm
    assert msg(lambda: mf.vif(mods, table=[])) == NAm
    assert msg(lambda: mf.vif(mods, reestimate=[])) == L0
    assert msg(lambda: mf.vif(mods, progbar=[])) == L0
    assert msg(lambda: mf.vif(mods, progbar="x")) == "invalid argument type"
    for fn in (mf.leave1out, mf.cumul, mf.rstudent, mf.cooks_distance, mf.dfbetas, mf.influence):
        assert msg(lambda: fn(fit, progbar=NA)) == NAm
        assert msg(lambda: fn(fit, progbar=[])) == L0
    for fn in (mf.rstudent, mf.cooks_distance, mf.dfbetas):    # rma.mv methods use !progbar
        assert msg(lambda: fn(mv, progbar="x")) == "invalid argument type"
        assert msg(lambda: fn(mv, progbar="T")) == "invalid argument type"


def test_ordinary_flags_still_work(fits):
    fit, mods = fits["fit"], fits["mods"]
    for b in (True, False, np.True_, np.False_, 1, 0):
        mf.predict(fit, addx=b, vcov=b)
        mf.confint(fit, fixed=b, verbose=b)
        mf.vif(mods, table=b, reestimate=b, progbar=b)
        mf.trimfill(fit, verbose=b)
        mf.leave1out(fit, progbar=b)
    mf.permutest(fit, iter=20, exact=False, progbar=False, seed=1)
    assert mf.permutest(fit, exact="i") > 0
    mf.rma_mh(ai=AI, bi=BI, ci=CI, di=DI, drop00=[True, False])
    mf.rma_mh(ai=AI, bi=BI, ci=CI, di=DI, drop00=np.True_)


def test_extra_arguments_and_parm_warn_as_r(fits):
    mv, ls, sel = fits["mv"], fits["ls"], fits["sel"]

    def warns(f):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            f()
        return [str(x.message) for x in w if "'parm'" in str(x.message) or "Extra" in str(x.message)]
    assert warns(lambda: mf.predict(mv, newscale=1)) == ["Extra argument ('newscale') disregarded."]
    assert warns(lambda: mf.predict(mv, addz=True)) == ["Extra argument ('addz') disregarded."]
    p = "Argument 'parm' (currently) ignored."
    assert warns(lambda: mf.confint(ls, parm=1, alpha=1)) == [p]
    assert warns(lambda: mf.confint(ls, parm=1)) == [p] * 3           # R: once, and once for each of the two components
    assert warns(lambda: mf.confint(mv, parm=1)) == [p] * 2
    assert warns(lambda: mf.confint(sel, parm=1)) == [p] * 3
    assert warns(lambda: mf.confint(sel, parm=1, tau2=1)) == [p]


def test_confint_of_rma_mv_with_moderators_and_random_effect():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = mf.rma_mv("yi", "vi", mods="~x1", random="~1|id", data=D)
        r = mf.confint(m)
        assert r is not None
        with pytest.raises(Exception, match="No components for which a CI can be obtained."):
            mf.confint(mf.rma_mv("yi", "vi", mods="~x1", data=D, method="REML"))


def test_mh_peto_read_verbose_before_drop00():
    # R 5.3-4: rma.mh() and rma.peto() read 'verbose' before escalc() reads 'drop00'
    import pytest
    import metafor as mf
    kw = dict(ai=[4, 6, 3], bi=[119, 300, 228], ci=[11, 29, 11], di=[128, 274, 209])
    for f in (mf.rma_mh, mf.rma_peto):
        with pytest.raises(ValueError, match="argument is not interpretable as logical"):
            f(verbose="x", drop00="y", **kw)
        with pytest.raises(ValueError, match="Unknown 'drop00' argument specified"):
            f(drop00="y", level="q", **kw)


def test_vif_sim_works_for_the_scale_part():
    import numpy as np
    import metafor as mf
    rng = np.random.default_rng(3)
    x, z = rng.normal(size=30), rng.normal(size=30)
    v = np.full(30, 0.02)
    r = mf.rma(rng.normal(size=30) * 0.5, v, scale=np.column_stack([x, z]))
    out = mf.vif(r, sim=5, seed=1)
    assert out is not None
