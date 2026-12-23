"""Checks of the 23 December chained-call repairs.  Expected values from live R 4.6.0 with metafor 5.3-4 (arm64 macOS)."""
import numpy as np
import pytest

import metafor as mf


@pytest.mark.parametrize("remove", ["pop", "del"])
def test_column_shortened_in_place_does_not_crash(remove):
    d = mf.load_dataset("dat.bangertdrowns2004")
    col = d["yi"]
    if remove == "pop":
        col.pop(col.index[-1])
    else:
        del col[col.index[-1]]
    if len(col) == len(d):        # a pandas in which the frame's column is not changed in place
        return
    m = mf.rma(col, d["vi"].loc[col.index])
    assert m.k == 47 and m.ni is None


def test_rma_takes_the_diagonal_of_a_sparse_v():
    pytest.importorskip("scipy.sparse")
    d = mf.load_dataset("dat.assink2016")
    V = mf.vcalc("vi", cluster="study", obs="esid", rho=0.6, data=d, sparse=True)
    with pytest.warns(Warning, match="Using only the diagonal elements"):
        m = mf.rma(d["yi"], V, method="DL")          # R: rma(d$yi, V, method="DL")
    np.testing.assert_allclose([np.ravel(m.beta)[0], m.se[0], m.tau2],
                               [0.52510121195881, 0.0470035639354218, 0.160416963835298], rtol=1e-10)
