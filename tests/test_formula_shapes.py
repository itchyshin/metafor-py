"""Model-matrix formula shapes checked against R metafor 5.3-4 (values recorded from R 5.3-4).

Run: PYTHONPATH=src python -m pytest tests/test_formula_shapes.py
"""
import warnings

import numpy as np
import pytest

import metafor as mf

BCG = [
    ("~ alloc + ablat", "intrcpt,allocrandom,allocsystematic,ablat",
     [0.2931936937, -0.2674916666, 0.05846197382, -0.0272757391], -7.398282),
    ("~ alloc*ablat", "intrcpt,allocrandom,allocsystematic,ablat,allocrandom:ablat,allocsystematic:ablat",
     [0.02088453027, 0.006801248753, 0.4710537561, -0.01834091173, -0.009814401533, -0.01249174272], -6.93166),
    ("~ 0 + alloc + alloc:ablat", "allocalternate,allocrandom,allocsystematic,allocalternate:ablat,allocrandom:ablat,allocsystematic:ablat",
     [0.02088453027, 0.02768577902, 0.4919382864, -0.01834091173, -0.02815531326, -0.03083265445], -6.93166),
    ("~ alloc:ablat", "intrcpt,allocalternate:ablat,allocrandom:ablat,allocsystematic:ablat",
     [0.1642186081, -0.02207104172, -0.03100640619, -0.02214513903], -7.323221),
    ("~ ablat + I(ablat^2)", "intrcpt,ablat,I(ablat^2)", [-0.3889323391, 0.0218063448, -0.0007962975726], -7.435948),
    ("~ ablat*alloc + yearc", "intrcpt,ablat,allocrandom,allocsystematic,yearc,ablat:allocrandom,ablat:allocsystematic",
     [-0.1156796263, -0.01261495128, -0.02970290656, 0.4651018574, 0.008875238689, -0.01124642262, -0.01434137728], -6.426389),
    ("~ alloc + alloc:yearc", "intrcpt,allocrandom,allocsystematic,allocalternate:yearc,allocrandom:yearc,allocsystematic:yearc",
     [-0.4165462145, -0.5736065759, -0.3677658141, 0.02842841318, 0.01975184605, 0.08073383199], -7.192068),
    ("~ 0 + alloc:ablat", "allocalternate:ablat,allocrandom:ablat,allocsystematic:ablat",
     [-0.0177853576, -0.02762845073, -0.01563834495], -8.357727),
    ("~ ablat:alloc", "intrcpt,ablat:allocalternate,ablat:allocrandom,ablat:allocsystematic",
     [0.1642186081, -0.02207104172, -0.03100640619, -0.02214513903], -7.323221),
    ("~ alloc:ablat + ablat", "intrcpt,ablat,allocrandom:ablat,allocsystematic:ablat",
     [0.1642186081, -0.02207104172, -0.008935364474, -7.409731336e-05], -7.323221),
    ("~ factor(alloc)*yearc",
     "intrcpt,factor(alloc)random,factor(alloc)systematic,yearc,factor(alloc)random:yearc,factor(alloc)systematic:yearc",
     [-0.4165462145, -0.5736065759, -0.3677658141, 0.02842841318, -0.008676567133, 0.05230541881], -7.192068),
    # nesting (/ and %in%), powers, and interaction names in R's variable order (values recorded from R 5.3-4)
    ("~ alloc/ablat", "intrcpt,allocrandom,allocsystematic,allocalternate:ablat,allocrandom:ablat,allocsystematic:ablat",
     [0.02088453027, 0.006801248753, 0.4710537561, -0.01834091173, -0.02815531326, -0.03083265445], -6.931659664),
    ("~ ablat/alloc", "intrcpt,ablat,ablat:allocrandom,ablat:allocsystematic",
     [0.1642186081, -0.02207104172, -0.008935364474, -7.409731336e-05], -7.323221369),
    ("~ alloc/reg", "intrcpt,allocrandom,allocsystematic,allocalternate:reglo,allocrandom:reglo,allocsystematic:reglo,allocrandom:regmid,allocsystematic:regmid",
     [-0.7861155858, -0.5700552825, -0.5852292177, 0.5685682636, 0.7911858785, 1.031985975, 0.8867532196, 1.490603936], -4.859903852),
    ("~ (alloc+ablat+yearc)^2", "intrcpt,allocrandom,allocsystematic,ablat,yearc,allocrandom:ablat,allocsystematic:ablat,allocrandom:yearc,ablat:yearc",
     [-1.508299626, 1.327249288, 0.2072367694, 0.04353439288, 0.1084706171, -0.06749701799, -0.02912259466, -0.09222123626, -0.0003790013565], -4.746655744),
    ("~ yearc + alloc:yearc", "intrcpt,yearc,yearc:allocrandom,yearc:allocsystematic",
     [-0.829661272, 0.01490108662, 0.00322346206, 0.06871879202], -8.750658195),
    ("~ yearc + yearc:alloc", "intrcpt,yearc,yearc:allocrandom,yearc:allocsystematic",
     [-0.829661272, 0.01490108662, 0.00322346206, 0.06871879202], -8.750658195),
    ("~ alloc:yearc + yearc", "intrcpt,yearc,allocrandom:yearc,allocsystematic:yearc",
     [-0.829661272, 0.01490108662, 0.00322346206, 0.06871879202], -8.750658195),
    ("~ alloc + reg %in% alloc", "intrcpt,allocrandom,allocsystematic,allocalternate:reglo,allocrandom:reglo,allocsystematic:reglo,allocrandom:regmid,allocsystematic:regmid",
     [-0.7861155858, -0.5700552825, -0.5852292177, 0.5685682636, 0.7911858785, 1.031985975, 0.8867532196, 1.490603936], -4.859903852),
    ("~ 0 + alloc/ablat", "allocalternate,allocrandom,allocsystematic,allocalternate:ablat,allocrandom:ablat,allocsystematic:ablat",
     [0.02088453027, 0.02768577902, 0.4919382864, -0.01834091173, -0.02815531326, -0.03083265445], -6.931659664),
    ("~ alloc*reg", "intrcpt,allocrandom,allocsystematic,reglo,regmid,allocrandom:reglo,allocsystematic:reglo,allocrandom:regmid",
     [-0.7861155858, -0.5700552825, -0.5852292177, 0.5685682636, 1.490603936, 0.2226176149, 0.4634177115, -0.6038507165], -4.859903852),
    ("~ reg:alloc + alloc + reg", "intrcpt,allocrandom,allocsystematic,reglo,regmid,reglo:allocrandom,regmid:allocrandom,reglo:allocsystematic",
     [-0.7861155858, -0.5700552825, -0.5852292177, 0.5685682636, 1.490603936, 0.2226176149, -0.6038507165, 0.4634177115], -4.859903852),
]

BERKEY = [
    ("~ 0 + outcome + outcome:yearc", "outcomeAL,outcomePD,outcomeAL:yearc,outcomePD:yearc",
     [-0.3351287268, 0.3478987653, -0.01082781753, 0.0009746645281], 6.004296),
    ("~ outcome*yearc", "intrcpt,outcomePD,yearc,outcomePD:yearc",
     [-0.3351287268, 0.6830274921, -0.01082781753, 0.01180248206], 6.004296),
    ("~ outcome + outcome:yearc", "intrcpt,outcomePD,outcomeAL:yearc,outcomePD:yearc",
     [-0.3351287268, 0.6830274921, -0.01082781753, 0.0009746645288], 6.004296),
    ("~ 0 + outcome:yearc + outcome", "outcomeAL,outcomePD,outcomeAL:yearc,outcomePD:yearc",
     [-0.3351287268, 0.3478987653, -0.01082781753, 0.0009746645281], 6.004296),
    ("~ outcome/yearc", "intrcpt,outcomePD,outcomeAL:yearc,outcomePD:yearc",
     [-0.3351287268, 0.6830274921, -0.01082781753, 0.0009746645288], 6.004296341),
    ("~ yearc/outcome", "intrcpt,yearc,yearc:outcomePD",
     [0.2222475795, -0.05624387666, 0.06785669902], -1.835148865),
    ("~ yearc + outcome:yearc", "intrcpt,yearc,yearc:outcomePD",
     [0.2222475795, -0.05624387666, 0.06785669902], -1.835148865),
    ("~ yearc + yearc:outcome", "intrcpt,yearc,yearc:outcomePD",
     [0.2222475795, -0.05624387666, 0.06785669902], -1.835148865),
    ("~ 0 + outcome/yearc", "outcomeAL,outcomePD,outcomeAL:yearc,outcomePD:yearc",
     [-0.3351287268, 0.3478987653, -0.01082781753, 0.0009746645281], 6.004296341),
    ("~ outcome:yearc + yearc", "intrcpt,yearc,outcomePD:yearc",
     [0.2222475795, -0.05624387666, 0.06785669902], -1.835148865),
]


@pytest.fixture(scope="module")
def bcg():
    d = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
    d["yearc"] = d["year"] - 1966
    d["reg"] = np.where(d["ablat"] <= 20, "lo", np.where(d["ablat"] <= 40, "mid", "hi"))
    return d


@pytest.fixture(scope="module")
def berkey():
    d = mf.load_dataset("dat.berkey1998")
    V = mf.bldiag(*[np.array(d.loc[d["trial"] == t, ["v1i", "v2i"]]) for t in d["trial"].unique()])
    d["yearc"] = d["year"] - 1983
    return d, V


@pytest.mark.parametrize("f,names,beta,ll", BCG)
def test_rma_uni_formula_shapes(bcg, f, names, beta, ll):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = mf.rma("yi", "vi", mods=f, data=bcg, method="REML")
    assert list(m.beta_names) == names.split(",")
    np.testing.assert_allclose(np.asarray(m.beta).ravel(), beta, rtol=1e-5, atol=1e-8)
    np.testing.assert_allclose(float(mf.logLik(m)), ll, atol=1e-5)


@pytest.mark.parametrize("f,names,beta,ll", BERKEY)
def test_rma_mv_formula_shapes(berkey, f, names, beta, ll):
    d, V = berkey
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = mf.rma_mv(d["yi"], V, mods=f, random="~ outcome | trial", struct="UN", data=d, method="ML")
    assert list(m.xnames) == names.split(",")
    np.testing.assert_allclose(np.asarray(m.beta).ravel(), beta, rtol=1e-4, atol=1e-6)
    np.testing.assert_allclose(float(mf.logLik(m)), ll, atol=1e-4)


@pytest.mark.parametrize("f,names,beta,ll", BCG[:3])
def test_model_matrix_names_bcg(bcg, f, names, beta, ll):
    from metafor.formula_utils import model_matrix_rhs
    X, nm = model_matrix_rhs(f.lstrip("~ "), bcg, len(bcg))
    assert nm == names.split(",")


def test_reshape_accepts_dataframe():
    """to_long() and to_table() take a pandas DataFrame like the dict of columns (was a TypeError)."""
    df = mf.load_dataset("dat.bcg")
    cols = {c: df[c].to_numpy() for c in df.columns}
    for fn in (mf.to_long, mf.to_table):
        a = fn(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=df)
        b = fn(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=cols)
        assert np.asarray(a).shape == np.asarray(b).shape
        assert np.asarray(a).astype(str).tolist() == np.asarray(b).astype(str).tolist()


def test_mods_coefficient_names():
    """Coefficient names from mods, as in R 5.3-4: DataFrame/dict columns, 1-d vector ('mods'), unnamed matrix ('.1', '.2')."""
    d = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
    y, v = d["yi"], d["vi"]
    X = np.column_stack([d["ablat"], d["year"]])
    assert list(mf.rma(y, v, mods=d[["ablat", "year"]]).beta_names) == ["intrcpt", "ablat", "year"]
    assert list(mf.rma(y, v, mods={"ablat": d["ablat"]}).beta_names) == ["intrcpt", "ablat"]
    assert list(mf.rma(y, v, mods=d["ablat"]).beta_names) == ["intrcpt", "mods"]
    assert list(mf.rma(y, v, mods=X).beta_names) == ["intrcpt", ".1", ".2"]
    assert list(mf.rma_mv(y, v, mods=d[["ablat", "year"]], random="~ 1 | trial", data=d).xnames) == ["intrcpt", "ablat", "year"]


def test_funnel_refline_nan_matches_r():
    pytest.importorskip("matplotlib")
    """funnel(refline=NA) is accepted; the plot region equals R 5.3-4's par('usr') (dat.bcg, RR, REML)."""
    import matplotlib
    matplotlib.use("Agg")
    d = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
    m = mf.rma(d["yi"], d["vi"])
    r_usr = {"sei": [-1.9267863, 0.7518015, 0.7589192, -0.0291892], "vi": [-1.9267863, 0.7518015, 0.55380608, -0.02130023]}
    for ya, ref in r_usr.items():
        out = mf.funnel(m, refline=np.nan, yaxis=ya)
        np.testing.assert_allclose(out.trace.usr, ref, rtol=1e-6)
    out = mf.funnel(m, refline=np.nan, xlim=[-2, 1])
    np.testing.assert_allclose(out.trace.usr[:2], [-2.12, 1.12], rtol=1e-9)


def test_funnel_rma_mv_with_moderators_matches_r():
    pytest.importorskip("matplotlib")
    """funnel() of an rma.mv model with moderators plots residuals; par('usr') from R 5.3-4 (dat.berkey1998)."""
    import matplotlib
    matplotlib.use("Agg")
    d = mf.load_dataset("dat.berkey1998")
    V = mf.bldiag(*[np.array(d.loc[d["trial"] == t, ["v1i", "v2i"]]) for t in d["trial"].unique()])
    m = mf.rma_mv(d["yi"], V, mods="~ 0 + outcome", random="~ outcome | trial", struct="UN", data=d)
    ref = {("rstandard", "sei"): [-0.597461491, 0.597461491, 0.244618988, -0.009408423],
           ("rstudent", "sei"): [-0.74440757, 0.74440757, 0.30478320, -0.01172243],
           ("rstandard", "vi"): [-0.59746149, 0.59746149, 0.05753697, -0.00221296]}
    for (ty, ya), usr in ref.items():
        out = mf.funnel(m, type=ty, yaxis=ya)
        np.testing.assert_allclose(out.trace.usr, usr, rtol=1e-5)
    np.testing.assert_allclose(np.asarray(out.x)[:3], [0.116572, 0.019215, -0.153428], atol=1e-5)
