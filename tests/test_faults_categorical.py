# SPDX-License-Identifier: GPL-2.0-or-later
"""Level order of pandas Categorical moderators (expected values from R metafor 5.3-4)."""
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor as mf


def _d():
    return pd.DataFrame(dict(yi=[.1, .5, .2, .9], vi=[.1] * 4, x=[1, 2, 3, 4],
                             g=pd.Categorical(list("baba"), categories=["b", "a"]),
                             z=pd.Categorical(list("baba"), categories=["b", "a", "z"]),
                             o=pd.Categorical(list("lhml"), categories=["l", "m", "h"], ordered=True)))


def _check(res, names, values):
    assert list(res.beta_names) == names
    np.testing.assert_allclose(np.ravel(res.beta), values, atol=1e-10)


def _rma(mods, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma("yi", "vi", mods=mods, data=kw.pop("data", _d()), **kw)


def test_level_order():
    _check(_rma("~ g"), ["intrcpt", "ga"], [.15, .55])
    _check(_rma("~ g - 1"), ["gb", "ga"], [.15, .7])
    _check(_rma("~ factor(z)"), ["intrcpt", "factor(z)a"], [.15, .55])


def test_unused_level_dropped_as_redundant():
    _check(_rma("~ z"), ["intrcpt", "za"], [.15, .55])
    _check(_rma("~ z:x"), ["intrcpt", "zb:x", "za:x"], [1 / 15, 13 / 300, .21])


def test_ordered_uses_polynomial_contrasts():
    _check(_rma("~ o"), ["intrcpt", "o.L", "o.Q"], [.4, 0, .24494897427831781])


def test_escalc_object_keeps_level_order():
    dat = mf.escalc("GEN", yi="yi", vi="vi", data=_d())
    _check(mf.rma("yi", "vi", mods="~ g", data=dat), ["intrcpt", "ga"], [.15, .55])
    _check(_rma("~ o", data=dat), ["intrcpt", "o.L", "o.Q"], [.4, 0, .24494897427831781])


def test_rma_mv_levels():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = mf.rma_mv("yi", "vi", mods="~ g", data=_d())
        _check(res, ["intrcpt", "ga"], [.15, .55])
        d = _d().assign(h=pd.Categorical(list("vuuv"), categories=["v", "u"]))
        res = mf.rma_mv("yi", "vi", random="~ g | h", struct="UN", data=d, tau2=[1, 2], rho=0)
    assert [list(v) for v in res.g_levels_f] == [["b", "a"], ["v", "u"]]


def test_emmprep_level_order():
    res = _rma("~ g")
    out = mf.emmprep(res, verbose=False).emmeans("g")
    assert list(out["g"]) == ["b", "a"]
    np.testing.assert_allclose(out["emmean"], [.15, .7], atol=1e-10)


def _nd():
    return pd.DataFrame(dict(yi=[.1, .5, .2, .9, .4, .3], vi=[.1] * 6,
                             n=pd.Categorical([3, 1, 2] * 2, categories=[3, 1, 2]),
                             o=pd.Categorical([1, 2, 3] * 2, categories=[1, 2, 3], ordered=True)))


@pytest.mark.parametrize("make", [
    lambda e: e, lambda e: e.head(), lambda e: mf.head(e), lambda e: mf.getitem_escalc(e, list(range(1, 7))),
    lambda e: mf.rbind(e, e), lambda e: mf.escalc("GEN", yi="yi", vi="vi", data=e),
    lambda e: mf.rbind(_nd(), _nd()), lambda e: mf.escalc("GEN", yi="yi", vi="vi", data=mf.rbind(_nd(), _nd())),
], ids=["escalc", "head-method", "head", "index", "rbind", "escalc2", "rbind-pandas", "escalc-rbind-pandas"])
def test_non_string_categories_stay_factors(make):
    dat = make(mf.escalc("GEN", yi="yi", vi="vi", data=_nd()))
    assert list(_rma("~ n", data=dat).beta_names) == ["intrcpt", "n1", "n2"]
    assert list(_rma("~ o", data=dat).beta_names) == ["intrcpt", "o.L", "o.Q"]


def test_boolean_categories_are_named_as_in_r():
    d = _nd().assign(b=pd.Categorical([True, False] * 3))
    for dat in (d, mf.escalc("GEN", yi="yi", vi="vi", data=d)):
        assert list(_rma("~ b", data=dat).beta_names) == ["intrcpt", "bTRUE"]
        assert list(_rma("~ factor(b)", data=dat).beta_names) == ["intrcpt", "factor(b)TRUE"]
