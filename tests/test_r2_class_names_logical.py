# SPDX-License-Identifier: GPL-2.0-or-later
"""Behaviour read from R metafor 5.3-4: logical moderators, ranef(transf=) under na.fail, R class chains,
stored table data, update() call order, and two table helpers."""
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor as mf

warnings.simplefilter("ignore")

DAT = pd.DataFrame(dict(yi=[.1, .3, .2, .5, .4], vi=[.02] * 5, b=[True, False, False, True, False], g=[1, 2, 4, 5, 6]))
TAB = dict(ai=[1, 2, 3], bi=[4, 5, 6], ci=[2, 2, 2], di=[5, 5, 5])


@pytest.mark.parametrize("mods, names", [("~ b", ["intrcpt", "bTRUE"]),
                                         ("~ b + g + b:g", ["intrcpt", "bTRUE", "g", "bTRUE:g"]),
                                         ("~ b - 1", ["bFALSE", "bTRUE"])])
def test_logical_moderator_names(mods, names):
    assert list(mf.rma("yi", "vi", mods=mods, data=DAT).X_names) == names


def test_ranef_mv_transf_na_fail_stops_like_r():
    res = mf.rma_mv([np.nan, .5, .2, .3, .4, .2], [.1] * 6, random="~ 1 | st", data=dict(st=[1, 1, 2, 2, 3, 3]))
    with pytest.raises(TypeError, match="non-numeric argument to mathematical function"):
        mf.ranef(res, transf=np.exp, na_action="na.fail")


def _chain(x):
    return [c.__name__ for c in type(x).__mro__ if c is not object and not c.__name__.startswith("_")]


def test_class_chains():
    uni = mf.rma("yi", "vi", data=DAT)
    mh, peto = mf.rma_mh(**TAB), mf.rma_peto(**TAB)
    assert _chain(uni) == ["RmaUni", "Rma"]
    assert _chain(mh) == ["RmaMh", "Rma"]
    assert _chain(peto) == ["RmaPeto", "Rma"]
    pred = mf.predict(uni)
    assert _chain(pred) == ["PredictRma", "ListRma"]
    assert _chain(pred[[0]]) == ["ListRma"]   # R: the subset is just "list.rma"
    assert _chain(mf.cumul(uni)) == ["ListRma", "CumulRma"]
    assert _chain(mf.cumul(peto)) == ["ListRma", "CumulRma"]


def test_stored_table_data():
    uni = mf.rma("yi", "vi", data=DAT)
    assert list(uni.outdat_f) == ["ai", "bi", "ci", "di", "x1i", "x2i", "t1i", "t2i"]
    assert all(np.isnan(v) for v in uni.outdat_f.values())
    mh = mf.rma_mh(**TAB)
    assert list(mh.outdat) == ["ai", "bi", "ci", "di", "x1i", "x2i", "t1i", "t2i"]
    assert np.isnan(mh.outdat["t2i"])
    assert len(mf.leave1out(mh)["estimate"]) == 3 and len(mf.rstudent(mh)["resid"]) == 3
    irr = mf.rma_mh(x1i=[1, 2, 3], x2i=[3, 4, 5], t1i=[10] * 3, t2i=[10] * 3, measure="IRR")
    assert np.isnan(irr.outdat["ai"]) and len(mf.leave1out(irr)["estimate"]) == 3
    assert list(mf.rma_peto(**TAB).outdat) == ["ai", "bi", "ci", "di"]


def test_update_appends_a_new_mods_argument():
    res = mf.rma("yi", "vi", data=DAT, method="REML")
    call = str(mf.update(res, "~ . + g", evaluate=False))
    assert call.index("mods") > call.index("method")


def test_rframe_unique_names_and_scientific_column():
    f = mf.RFrame(["n", "n"], [np.array([1e-10, 1.0, 2.0]), np.array([1.0, 2.0, 3.0])])
    assert "1e-10" in str(f) and "2e+00" in str(f)
    assert f.select([1, 0]).names == ["n", "n.1"]
    f.set_col("z", np.array([1.0, 2.0, 3.0]))
    assert f.names == ["n", "n.1", "z"]


def test_data_frame_only_escalc_object_prints_as_data_frame():
    d = mf.new_escalc({"yi": [0.1, -0.2], "vi": [0.01, 0.02]}, cls=("data.frame",))
    assert d.format() == "    yi   vi\n1  0.1 0.01\n2 -0.2 0.02\n"   # R: print() (generic), not print.escalc()
