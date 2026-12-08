"""R: head/tail/[ of predict() and cumul() results are plain list.rma; print.escalc rejects a plain data frame."""
import pandas as pd
import pytest

import metafor as mf


@pytest.mark.parametrize("make", [lambda r: mf.predict(r, newmods=None), mf.cumul])
def test_subset_drops_subclass(make):
    r = mf.rma(yi=[0.1, 0.5, 0.2, 0.9], vi=[0.1, 0.2, 0.1, 0.3])
    x = make(r)
    if not hasattr(x, "slab"):
        pytest.skip("single-row prediction has no rows to subset")
    assert type(mf.head_list_rma(x, 2)) is mf.uni_methods.ListRma


def test_print_escalc_rejects_pandas():
    with pytest.raises(Exception, match="escalc"):
        mf.format_escalc(pd.DataFrame({"a": [1.0]}))
