# SPDX-License-Identifier: GPL-2.0-or-later
#
# "selmodel" adapter around the pilot version in _selmodel.py (selmodel.rma.uni.r, metafor 5.3-4, pinned
# commit 0031b3e; original R code Copyright (C) Wolfgang Viechtbauer; GPL-2.0-or-later).
"""selmodel() entry point.

The fixes found by the oracle (the selmodel oracle file) are made directly in _selmodel.py
(every change is listed in PROVENANCE-selmodel-methods.md).  This module only adds what this version's
RmaUni object cannot carry: R's ``x$ni`` (sample sizes, needed for prec="ninv"/"sqrtninv").  In R, escalc()
stores ni as an attribute of yi and rma() keeps it; this version's rma_uni() does not, so pass ``ni=`` here.
"""

import copy

import numpy as np

from ._selmodel import RmaUniSelmodel, selmodel as _selmodel

__all__ = ["selmodel", "RmaUniSelmodel"]


def selmodel(x, type=None, alternative="greater", prec=None, subset=None, delta=None, steps=None,
             decreasing=False, verbose=False, digits=None, control=None, ni=None, **ddd):
    """R: selmodel.rma.uni().  ``ni``: sample sizes of the studies in the model (R's ``x$ni``)."""
    from ._rhelp import check_flag, IF_FLAG
    check_flag(verbose, *IF_FLAG)
    if ni is not None:
        x = copy.copy(x)
        x.ni = np.asarray(ni, float)
    return _selmodel(x, type=type, alternative=alternative, prec=prec, subset=subset, delta=delta, steps=steps,
                     decreasing=decreasing, verbose=verbose, digits=digits, control=control, **ddd)
