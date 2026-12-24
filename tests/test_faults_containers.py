# SPDX-License-Identifier: GPL-2.0-or-later
"""PredictMatreg as a mutable mapping, and RFactor of dates."""
import numpy as np
import pandas as pd
import pytest

import metafor as mf
from metafor._rhelp import RFactor


def _pred():
    S = np.array([[1, .5], [.5, 1]])
    fit = mf.matreg(1, [2], R=S, n=50)
    return mf.predict_matreg(fit, newmods=[1.0, 0.5])


def test_predict_matreg_copy_update_del():
    p = _pred()
    q = p.copy()
    assert type(q) is type(p) and q.keys() == p.keys()
    q.update({"extra": 1}, more=2)
    assert q["extra"] == 1 and q["more"] == 2 and "extra" not in p
    del q["extra"]
    del q["ci.lb"]
    assert "extra" not in q and "ci_lb" not in q and "ci_lb" in p
    with pytest.raises(KeyError):
        del q["nothing"]


def test_predict_matreg_dataframe_is_not_silently_the_key_names():
    with pytest.raises(TypeError, match="as_data_frame_list_rma"):
        pd.DataFrame(_pred())


def test_rfactor_of_timestamps_is_sorted():
    a, b = pd.Timestamp("2021-03-01"), pd.Timestamp("2020-01-01")
    f = RFactor([a, b, a, None])
    assert f.levels == [b, a]
    assert f.codes.tolist() == [1, 0, 1, -1]
