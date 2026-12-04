# SPDX-License-Identifier: GPL-2.0-or-later
#
# Group "Selection-model confint and plot": confint.rma.uni.selmodel() and plot.rma.uni.selmodel() from the R
# package 'metafor' 5.3-4.  Original R code Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""Group-named entry point for the selection-model confint/plot translation.

The translation itself lives in :mod:`metafor.tr_selmodel_confint_plot` (one copy, so the two cannot drift);
this module re-exports it under the workflow's group file name.
"""

from .tr_selmodel_confint_plot import SelmodelCIError, confint_selmodel, plot_selmodel

__all__ = ["confint_selmodel", "plot_selmodel", "SelmodelCIError"]
