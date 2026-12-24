"""update(res, ..., evaluate = FALSE): R's stored call keeps the data argument as the symbol that was used
(R 4.6.0, metafor 5.3-4: update(res, ~ x1, evaluate = FALSE) prints
    rma(yi = yi, vi = vi, data = dat, method = "REML", mods = ~x1)
).  The port wrote the whole data set into the printed call.  Only the data argument is tested (the rest of the
call text -- function name, quoting -- is a separate, documented difference)."""
import numpy as np
import pandas as pd

import metafor as mf

dat = pd.DataFrame(dict(yi=[.1, .3, .2, .5, .4], vi=[.02] * 5, x1=[1, 2, 4, 5, 6.]))


def _res():
    return mf.rma("yi", "vi", data=dat, method="REML")


def test_data_is_symbol_in_printed_call():
    for kw, f in [({}, None), ({"method": "DL"}, None), ({}, "~ x1")]:
        call = mf.update(_res(), f, evaluate=False, **kw) if f else mf.update(_res(), evaluate=False, **kw)
        s = str(call)
        assert "data = dat" in s
        assert "0.02" not in s                                         # no data-frame dump
        assert "\n" not in s


def test_call_still_evaluates_to_same_fit():
    call = mf.update(_res(), "~ x1", evaluate=False)
    assert call.args["data"] is dat
    ref = mf.update(_res(), "~ x1")
    np.testing.assert_allclose(float(call().beta[1]), float(ref.beta[1]), rtol=1e-12)


def test_other_data_name_and_replaced_data():
    other = dat.copy()
    res = mf.rma("yi", "vi", data=other)
    assert "data = other" in str(mf.update(res, evaluate=False))
    # replacing data in update: the new object is no longer the old symbol
    s = str(mf.update(res, data=dat, evaluate=False))
    assert "data = dat" in s and "data = other" not in s
