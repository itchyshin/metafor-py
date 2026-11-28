# SPDX-License-Identifier: GPL-2.0-or-later
#
# W4 "selmodel" adapter around the pilot port in _selmodel.py (selmodel.rma.uni.r, metafor 5.3-4, pinned
# commit 0031b3e; original R code Copyright (C) Wolfgang Viechtbauer; GPL-2.0-or-later).
"""selmodel() entry point for W4.

The fixes found by the W4 oracle (planning/w4/oracle-w4-selmodel.json) are made directly in _selmodel.py
(W4 owns it; every change is listed in PROVENANCE-W4-selmodel.md).  This module only adds what the port's
RmaUni object cannot carry: R's ``x$ni`` (sample sizes, needed for prec="ninv"/"sqrtninv").  In R, escalc()
stores ni as an attribute of yi and rma() keeps it; the port's rma_uni() does not, so pass ``ni=`` here.
"""

import copy

import numpy as np

from ._selmodel import RmaUniSelmodel, selmodel as _selmodel

__all__ = ["selmodel", "RmaUniSelmodel"]


def selmodel(x, type=None, alternative="greater", prec=None, subset=None, delta=None, steps=None,
             decreasing=False, verbose=False, digits=None, control=None, ni=None, **ddd):
    """R: selmodel.rma.uni().  ``ni``: sample sizes of the studies in the model (R's ``x$ni``)."""
    if ni is not None:
        x = copy.copy(x)
        x.ni = np.asarray(ni, float)
    return _selmodel(x, type=type, alternative=alternative, prec=prec, subset=subset, delta=delta, steps=steps,
                     decreasing=decreasing, verbose=verbose, digits=digits, control=control, **ddd)
