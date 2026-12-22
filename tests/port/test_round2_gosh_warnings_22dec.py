# SPDX-License-Identifier: GPL-2.0-only
"""gosh(): the refits of the subsets give no warnings, as in R metafor 5.3-4.

R refits every subset inside try(suppressWarnings(...)).  Here the refits passed on their warnings ("Ratio of
largest to smallest sampling variance extremely large", "Some yi/vi values are NA"): 7, 5 and 8 warnings for the
three calls below, none in R (checked with withCallingHandlers() around gosh(f, progbar=FALSE)).
"""
import warnings

import numpy as np
import pytest

import metafor as mf

yi = np.array([0.1, 0.5, 0.3, -0.2])
vi = np.array([1e-9, 0.02, 4e3, 0.05])
FITS = dict(uni=lambda: mf.rma_uni(yi, vi), mod=lambda: mf.rma_uni(yi, vi, mods=np.array([1, 2, 3, 5.]).reshape(-1, 1)),
            mh=lambda: mf.rma_mh(measure="OR", ai=[0, 3, 5, 2], bi=[10, 20, 30, 5], ci=[0, 4, 6, 1], di=[12, 22, 28, 9]))


@pytest.mark.parametrize("name", list(FITS))
def test_gosh_refits_are_silent(name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = FITS[name]()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        mf.gosh(f)
    assert [str(i.message) for i in w] == []
