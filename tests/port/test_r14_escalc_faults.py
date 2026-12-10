"""escalc sweep faults (R 4.6, metafor 5.3-4, expected values from live Rscript).

F2  RTET boundary table (0,26,12,20): not fixed (R fragility + 1-ulp pmvnorm difference); see report.
F5  RTET/ZTET with a negative cell count (add=-1): qnorm() of a negative proportion is NaN, pmvnorm() stops, and the
    try() in .rtet() gives NA, NA with "Could not estimate tetrachoric correlation coefficient." (once).
F6  a data column holding -0.0 prints as 0 (R's format()), not -0.
"""
import warnings

import numpy as np
import pandas as pd

import metafor as mf


def test_f2_rtet_boundary_yi_matches_r():
    # vi for this table is NOT asserted: R's value (1485356.07763015) is Hessian noise that moves 4x with
    # ndeps and 1000x with a 1e-3 relative change of the start value; the port gives 1177719.57 because of a
    # 1-ulp difference in one pmvnorm cell (see report).  Only yi is a stable target.
    r = mf.escalc("RTET", ai=0, bi=26, ci=12, di=20)
    assert r.yi[0] == -1.0


def test_f5_negative_cells_give_na_with_one_warning():
    for me in ("RTET", "ZTET"):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            r = mf.escalc(me, ai=0, bi=5, ci=0, di=26, add=-1)
        msgs = [str(x.message) for x in w]
        assert msgs == ["Could not estimate tetrachoric correlation coefficient."]
        assert np.isnan(r.yi[0]) and np.isnan(r.vi[0])


def test_f6_negative_zero_in_data_column_prints_as_zero():
    dd = pd.DataFrame({"x": [-0.0, 1.5], "yi": [-0.0, 0.2], "vi": [1.0, 1.0]})
    assert str(mf.escalc("GEN", yi="yi", vi="vi", data=dd)) == (
        "\n    x      yi     vi \n1 0.0 -0.0000 1.0000 \n2 1.5  0.2000 1.0000 \n")
    dd = pd.DataFrame({"x": [-0.0, -0.0], "yi": [0.1, 0.2], "vi": [1.0, 1.0]})
    assert str(mf.escalc("GEN", yi="yi", vi="vi", data=dd)) == (
        "\n  x     yi     vi \n1 0 0.1000 1.0000 \n2 0 0.2000 1.0000 \n")
