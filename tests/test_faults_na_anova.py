# SPDX-License-Identifier: GPL-2.0-or-later
"""anova(btt=<named list>), and vcov / ranef under na.action na.fail (expected values from R metafor 5.3-4)."""
import warnings

import numpy as np
import pytest

import metafor as mf


def _d():
    return dict(yi=np.array([.1, .5, .2, .9, .3, .4]), vi=np.array([.1, .2, .1, .15, .1, .2]), x=np.arange(1, 7.),
                z=np.array([2, 1, 4, 3, 6, 2.]), s=np.array([1, 1, 2, 2, 3, 3]))


@pytest.mark.parametrize("fit", ["rma", "rma_mv"])
def test_anova_named_list(fit):
    res = getattr(mf, fit)("yi", "vi", mods="~ x + z", data=_d())
    out = mf.anova(res, btt={"a": "x", "b": "z"})
    assert out.keys() == ["x", "z"]
    assert mf.anova(res, btt={"a": 2, "b": 3}).keys() == ["2", "3"]
    assert mf.anova(res, btt=mf.RList([2, 3])).keys() == ["2", "3"]
    if fit == "rma":
        np.testing.assert_allclose([out["x"].QM, out["z"].QM], [0.8360748, 0.4341268], atol=1e-6)


def test_na_fail():
    d = _d()
    old = mf.get_na_action()
    res = mf.rma("yi", "vi", data=d)
    mv = mf.rma_mv("yi", "vi", random="~ 1 | s", data=d)
    d["yi"][0] = np.nan
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res_na = mf.rma("yi", "vi", data=d)
    try:
        mf.set_na_action("na.fail")
        assert mf.ranef(mv) == {"s": None}
        assert np.shape(mf.vcov(res, type="resid")) == (6, 6)
        with pytest.raises(ValueError, match="Missing values in data."):
            mf.vcov(res_na, type="resid")
    finally:
        mf.set_na_action(old)
