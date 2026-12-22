# SPDX-License-Identifier: GPL-2.0-only
"""predict() with NA in newmods under each na.action, against R metafor 5.3-4.

R reads options("na.action"): "na.omit" drops the rows of NA (and returns no rows when all are NA); the other three
keep them as NA.  R's rma() leaves options(na.action = "na.pass") set after a formula error, so a session that has
had one shows NA rows under the default; the port does not copy that leak.  The R script beside this file
(``test_gaps_predict_na_22dec_make.R``) made the values (hexadecimal doubles, macOS arm64).
"""
import numpy as np
import pandas as pd
import pytest

import metafor as mf

D = pd.DataFrame(dict(
    yi=[0.2, -0.1, 0.35, 0.05, 0.4, -0.25, 0.15, 0.3, -0.05, 0.1, 0.45, 0.0],
    vi=[0.04, 0.05, 0.03, 0.06, 0.04, 0.05, 0.03, 0.07, 0.04, 0.05, 0.06, 0.03],
    x=[1.5, 2.25, 3.0, 4.5, 5.25, 4.0, 6.0, 7.5, 8.25, 9.0, 10.5, 11.25]))

# na.action, newmods, pred (R 5.3-4)
CASES = [
    ("na.omit", np.nan, []),
    ("na.omit", [1, np.nan, 3], ['0x1.23d1ea7cb9c3cp-3', '0x1.1d0de4bab057p-3']),
    ("na.omit", [np.nan, np.nan], []),
    ("na.exclude", np.nan, ['nan']),
    ("na.exclude", [1, np.nan, 3], ['0x1.23d1ea7cb9c3cp-3', 'nan', '0x1.1d0de4bab057p-3']),
    ("na.exclude", [np.nan, np.nan], ['nan', 'nan']),
    ("na.pass", np.nan, ['nan']),
    ("na.pass", [1, np.nan, 3], ['0x1.23d1ea7cb9c3cp-3', 'nan', '0x1.1d0de4bab057p-3']),
    ("na.pass", [np.nan, np.nan], ['nan', 'nan']),
    ("na.fail", np.nan, ['nan']),
    ("na.fail", [1, np.nan, 3], ['0x1.23d1ea7cb9c3cp-3', 'nan', '0x1.1d0de4bab057p-3']),
    ("na.fail", [np.nan, np.nan], ['nan', 'nan']),
]


@pytest.fixture(autouse=True)
def _restore_na_action():
    old = mf.get_na_action()
    yield
    mf.set_na_action(old)


@pytest.mark.parametrize("na,nm,pred", CASES, ids=["%s-%d" % (c[0], i) for i, c in enumerate(CASES)])
def test_predict_na_newmods(na, nm, pred):
    f = mf.rma("yi", "vi", mods="~ x", data=D, method="REML")
    mf.set_na_action(na)
    q = mf.predict(f, newmods=np.array(nm, dtype=float))
    got = np.atleast_1d(np.asarray(q.pred, dtype=float))
    ref = np.array([float.fromhex(s) for s in pred])
    assert got.shape == ref.shape
    np.testing.assert_allclose(got, ref, rtol=1e-9, atol=0, equal_nan=True)
