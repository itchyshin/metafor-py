"""len(RDataFrame) is R's length() of a data.frame: the number of columns.

Oracle: tests/oracle_r19/rcontainers.json ("rdataframe"), written by tests/r19_rcontainers_make_oracle.R."""
import numpy as np
import pytest

import metafor as mf
from r19_rcontainers_common import ORACLE

R = ORACLE["rdataframe"]

FRAMES = {
    "df0": lambda: mf.RDataFrame({"x": np.array([], dtype=float), "y": np.array([], dtype=object)}),
    "df1": lambda: mf.RDataFrame({"yi": np.array([0.1, 0.2, 0.3]), "vi": np.array([0.01, 0.02, 0.03]),
                                  "g": np.array(["a", "b", "c"], dtype=object)}),
    "dfnc": lambda: mf.RDataFrame({}, row_names=["r1", "r2"]),
}


@pytest.mark.parametrize("case", sorted(FRAMES))
def test_len_nrow_ncol(case):
    d = FRAMES[case]()
    assert (len(d), d.nrow, d.ncol) == (R[case]["length"], R[case]["nrow"], R[case]["ncol"])
