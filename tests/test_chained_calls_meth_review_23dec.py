"""Chained calls, second set: faults found in the review of test_chained_calls_meth_23dec.py, against live R metafor 5.3-4.

Expected values: test_chained_calls_meth_review_23dec.txt, written by test_chained_calls_meth_review_23dec_make.R."""
import os
import warnings

import numpy as np
import pytest

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "test_chained_calls_meth_review_23dec.txt"), encoding="utf-8") as _f:
    R = {ln.split("\t")[0]: ln.rstrip("\n").split("\t")[1:] for ln in _f}


def L(name):
    return mf.load_dataset("dat." + name)


def bcg():
    return mf.escalc("RR", data=L("bcg"), slab="author", ai="tpos", bi="tneg", ci="cpos", di="cneg")


def run(f):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            v = f()
        except Exception as e:
            v = str(e)
    return v, [str(i.message) for i in w]


def num(key):
    return pytest.approx([np.nan if v == "NA" else float(v) for v in R[key]], rel=1e-6, nan_ok=True)


def ls(v):
    return np.asarray(v, dtype=float).ravel().tolist()


def with_helpers():
    e = bcg()
    for name, v in dict(phi=0.1, a1=20., a2=25., N=50., lo=1., me=3., up=6.).items():
        e[name] = np.full(13, v)
    return e


def test_conv_2x2_and_fivenum_keep_the_escalc_class():
    e = with_helpers()
    c2 = mf.conv_2x2(ri="phi", n1i="a1", n2i="a2", ni="N", data=e)
    c5 = mf.conv_fivenum(min="lo", median="me", max="up", n="N", data=e)
    for key, x in (("c22", c2), ("c5", c5)):
        assert R[key + ".class"][0] == "escalc" and isinstance(x, mf.Escalc)
        assert sorted(x["yi"].attrs) == R[key + ".yi.attrs"]
        assert ls(x["yi"].attrs["ni"]) == num(key + ".ni")
    plain = mf.conv_fivenum(min="lo", median="me", max="up", n="N", data={k: np.asarray(e[k]) for k in ("lo", "me", "up", "N")})
    assert R["c5.class.df"] == ["data.frame"] and not isinstance(plain, mf.Escalc)


def test_conv_delta_of_a_yi_vector_keeps_ni():
    b = bcg()
    cd = mf.conv_delta(yi=b["yi"], vi=b["vi"], transf=np.exp, var_names=["y", "v"])
    assert ls(cd["y"].attrs["ni"]) == num("cd.ni")


def test_escalc_on_a_bundled_escalc_data_set_keeps_ni():
    g = mf.escalc("GEN", yi="yi", vi="vi", data=L("raudenbush1985"))
    assert ls(g["yi"].attrs["ni"]) == num("gen.ni")
    assert [mf.regtest(mf.rma("yi", "vi", data=g), predictor="ni").zval] == num("gen.regtest")
    g = mf.escalc("OR", ai=[1, 2, 3], bi=[3, 4, 5], ci=[1, 2, 3], di=[5, 6, 7], data=L("raudenbush1985").iloc[:3], var_names=["a", "b"])
    assert ls(g["yi"].attrs["ni"]) == num("gen2.ni") and list(np.atleast_1d(g["yi"].attrs["measure"])) == R["gen2.measure"]


@pytest.mark.parametrize("na", ["na.omit", "na.exclude", "na.pass"])
def test_leave1out_of_trimfill_of_a_subset(na):
    tf = mf.trimfill(mf.rma("yi", "vi", data=bcg(), subset=[-2, -4]), side="right")
    out, w = run(lambda: mf.leave1out(tf, na_action=na))
    assert ls(out["estimate"]) == num("l1o." + na)
    assert list(out["slab"]) == R["l1o.slab." + na]
    assert [str(len(w))] + sorted(set(w)) == R["l1o.warn." + na]


def test_funnel_of_missing_deleted_residuals():
    fit = mf.rma_mv([.1, .5], [.1, .2], mods="~ x", data={"x": [0., 1.]})
    assert [run(lambda: mf.funnel(fit, type="rstudent", draw=False))[0]] == R["funnel.rstudent"]


@pytest.mark.parametrize("wt", ["chi-sq", "Naive-Fp", "HTZ"])
def test_cr1p_with_as_many_clusters_as_coefficients(wt):
    d = L("raudenbush1985")
    r, w = run(lambda: mf.robust(mf.rma("yi", "vi", mods="~ weeks", data=d), cluster=d["tester"], clubSandwich=True, vcov="CR1p", wald_test=wt))
    assert [r.QM] == num("cr1p.QM." + wt) and w == R["cr1p.warn." + wt]
    assert run(lambda: mf.anova(r)) == (R["cr1p.anova." + wt][0], [])


def test_cr1p_naive_tp_warns_once():
    d = L("raudenbush1985")
    r, _ = run(lambda: mf.robust(mf.rma("yi", "vi", mods="~ weeks", data=d), cluster=d["tester"], clubSandwich=True, vcov="CR1p", coef_test="naive-tp"))
    assert run(lambda: mf.anova(r, X=[1, 0]))[1] == R["cr1p.X.warn"]


def test_no_numpy_warning_from_missing_sampling_variances():
    """R is silent here; the missing value of the attribute arithmetic is a signalling NaN in numpy."""
    b = bcg()
    b["cl"] = np.array([1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6])
    cd = mf.conv_delta(yi="yi", vi="vi", data=b, transf=np.exp, var_names=["y2", "v2"])
    miss = cd["v2"]
    miss[2] = np.frombuffer(np.array([0x7FF00000000007A2], dtype=np.uint64).tobytes())[0]
    cd["v2"] = miss
    assert run(lambda: mf.forest(cd["y2"], cd["v2"], draw=False))[1] == []


# ---- a result does not share changeable memory with its source

def _change(e):
    a = e.col_attrs["yi"]
    a["ni"][:] = -1.0
    a["slab"][:] = "changed"


@pytest.mark.parametrize("fit", [
    lambda e: mf.rma("yi", "vi", data=e), lambda e: mf.rma(e["yi"], e["vi"]), lambda e: mf.rma("yi ~ 1", "vi", data=e),
    lambda e: mf.rma_mv("yi", "vi", data=e)])
def test_fit_keeps_its_ni_and_slab(fit):
    e = bcg()
    x = fit(e)
    _change(e)
    assert ls(x.ni) == num("cd.ni") and "changed" not in list(x.slab)


@pytest.mark.parametrize("step", [
    lambda e: mf.escalc("GEN", yi="yi", vi="vi", data=e), lambda e: e.head(13),
    lambda e: mf.conv_delta(yi="yi", vi="vi", data=e, transf=np.exp, var_names=["y2", "v2"]),
    lambda e: mf.conv_2x2(ri="phi", n1i="a1", n2i="a2", ni="N", data=e),
    lambda e: mf.conv_fivenum(min="lo", median="me", max="up", n="N", data=e)])
def test_data_step_keeps_its_ni(step):
    e = with_helpers()
    x = step(e)
    _change(e)
    assert ls(x["yi"].attrs["ni"]) == num("cd.ni")


def test_conv_fivenum_does_not_share_the_columns_of_a_data_frame():
    pd = pytest.importorskip("pandas")
    d = pd.DataFrame({"lo": [1., 2.], "me": [3., 4.], "up": [6., 8.], "n": [50., 60.]})
    x = mf.conv_fivenum(min="lo", median="me", max="up", n="n", data=d)
    assert not any(np.shares_memory(np.asarray(x[c]), d[c].to_numpy()) for c in d.columns)


def test_update_of_trimfill_does_not_share_ni_with_the_trimfill_fit():
    tf = mf.trimfill(mf.rma("yi", "vi", data=bcg()))
    want = ls(tf.ni)
    u = mf.update(tf, method="ML")
    u.ni[:] = -1.0
    assert ls(tf.ni) == want and ls(mf.update(tf, method="ML").ni) == want
