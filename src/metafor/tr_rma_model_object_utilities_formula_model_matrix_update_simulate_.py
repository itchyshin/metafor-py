# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of formula.rma(), model.matrix.rma(), update.rma() and simulate.rma() from the R package metafor 5.3-4.
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.
"""Group module "rma model-object utilities (formula/model.matrix/update/simulate)".

The translation itself lives in :mod:`metafor.tr_rma_model_object_utilities`; this module exposes the same
objects under the group's full name so that the group has one importable entry point.  No code is duplicated.
"""

from .tr_rma_model_object_utilities import (RmaCall, deparse_formula, fit_call, formula_rma, model_matrix_rma, rnorm,
                                            simulate_rma, update_formula, update_rma)

__all__ = ["formula_rma", "model_matrix_rma", "update_rma", "simulate_rma", "update_formula", "deparse_formula",
           "fit_call", "RmaCall", "rnorm"]
