# SPDX-License-Identifier: GPL-2.0-or-later
"""print(ranef(<rma.mv>)) under na.fail (expected text from R metafor 5.3-4: '$st' followed by NULL)."""
import warnings

import numpy as np

import metafor as mf


def test_print_ranef_mv_na_fail():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = mf.rma_mv([np.nan, .5, .2, .3, .4, .2], [.1] * 6, random="~ 1 | st",
                        data=dict(st=[1, 1, 2, 2, 3, 3]))
    out = mf.ranef(res, na_action="na.fail")
    assert str(out) == "$st\nNULL\n"
