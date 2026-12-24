"""funnel() of a model with moderators and a sample-size y-axis, against live R metafor 5.3-4.

R takes x$ni.f[not.na]; before this test the port dropped 'ni' for every model with moderators and stopped with a
TypeError.  Expected values (studies and their sample sizes) are from R on dat.bcg (measure="OR"); with yaxis="ni" the
y values are whole numbers, so they are compared exactly."""
import warnings

import numpy as np
import pytest

import metafor as mf

NI = [262, 609, 451, 26465, 10877, 2992, 3174, 176782, 14776, 3381, 77972, 4839, 34767]


def bcg():
    return mf.escalc("OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))


def funnel(fit, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.funnel(fit, draw=False, **kw)


@pytest.mark.parametrize("yaxis,f", [("ni", lambda n: n), ("ninv", lambda n: 1 / n), ("sqrtni", np.sqrt),
                                     ("sqrtninv", lambda n: 1 / np.sqrt(n)), ("lni", np.log)])
def test_yaxis_of_sample_sizes(yaxis, f):
    out = funnel(mf.rma("yi", "vi", mods="~ ablat", data=bcg()), yaxis=yaxis)
    assert np.allclose(np.asarray(out["y"], float), f(np.array(NI, float)), rtol=1e-12)


def test_subset_and_missing_moderator():
    out = funnel(mf.rma("yi", "vi", mods="~ ablat", data=bcg(), subset=[i != 1 for i in range(13)]), yaxis="ni")
    assert list(out["y"]) == NI[:1] + NI[2:]
    es = bcg()
    es["abNA"] = [np.nan if i == 2 else v for i, v in enumerate(es["ablat"])]
    out = funnel(mf.rma("yi", "vi", mods="~ abNA", data=es), yaxis="ni")
    assert list(out["y"]) == NI[:2] + NI[3:]
    assert list(out["slab"]) == [i for i in range(1, 14) if i != 3]


def test_other_model_classes():
    es = bcg()
    for fit in (mf.rma("yi", "vi", mods="~ ablat", scale="~ ablat", data=es),
                mf.rma_mv("yi", "vi", mods="~ ablat", random="~ 1 | trial", data=es)):
        assert list(funnel(fit, yaxis="ni")["y"]) == NI
