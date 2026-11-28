# SPDX-License-Identifier: GPL-2.0-or-later
# Python port of the R package 'metafor' (Wolfgang Viechtbauer): pilot slices S1-S7 plus workstream W1
# (escalc, escalc methods, helpers/conv/fmt/transf, reshape).
from .escalc import (Escalc, escalc, NA, IMPLEMENTED)
from .escalc_methods import (AttrArray, new_escalc, default_digits, copy_escalc, getitem_escalc,
    dollar_assign_escalc, cbind_escalc, rbind_escalc, summary_escalc, aggregate_escalc, print_escalc,
    format_escalc, head_escalc, escalc_info, register_escalc_methods, unregister_escalc_methods)
from .transf import (transf_abt, transf_ahw, transf_arcsin, transf_clestod, transf_dtobesd, transf_dtocles,
    transf_dtocles_int, transf_dtocliffd, transf_dtolnor_logis, transf_dtolnor_norm, transf_dtomd,
    transf_dtoovl, transf_dtorbis, transf_dtorpb, transf_dtou1, transf_dtou2, transf_dtou3, transf_exp_int,
    transf_exp_mode, transf_iabt, transf_iabt_int, transf_iabt_mode, transf_iahw, transf_iahw_int,
    transf_iahw_mode, transf_iarcsin, transf_iarcsin_int, transf_iarcsin_mode, transf_iirft, transf_ilogit,
    transf_ilogit_int, transf_ilogit_mode, transf_ipft, transf_ipft_hm, transf_iprobit, transf_iprobit_int,
    transf_iprobit_mode, transf_irft, transf_isqrt, transf_lnortod_logis, transf_lnortod_norm,
    transf_lnortord, transf_lnortorr, transf_lnortortet_digby, transf_lnortortet_pearson, transf_logit,
    transf_pft, transf_probit, transf_r2toz, transf_rpbtod, transf_rpbtorbis, transf_rtod, transf_rtorpb,
    transf_rtoz, transf_ztor, transf_ztor2, transf_ztor_int, transf_ztor_mode)
from .conv import (conv_2x2, conv_delta, conv_fivenum, conv_wald)
from .fmt import (fmtp, fmtp2, fmtt, fmtx)
from .helpers import (replmiss, dfround)
from ._rhelp import (NamedVector, RDataFrame, RStrVec, RFactor, RMatrix)
from .reshape import (to_long, to_table, to_wide, rcalc, blsplit, bldiag, RFrame, Factor, RArray, RSparse, RList)

from .rma_uni import RmaLs, RmaUni, rma, rma_uni
from .uni_methods import (anova, blup, confint, cooks_distance, fitstats, hatvalues, influence, leave1out, predict,
                          ranef, rstandard, rstudent)
from .rma_mh_peto import rma_mh, rma_peto
from .vcalc import vcalc
from .rma_mv import RmaMv, rma_mv
from .robust import robust
from .rma_glmm import RmaGlmm, rma_glmm
from ._forest import forest
from ._funnel import funnel
from ._permutest import permutest
from ._selmodel import selmodel

__all__ = ["escalc", "Escalc", "NA", "IMPLEMENTED", "AttrArray", "new_escalc", "default_digits", "copy_escalc",
    "getitem_escalc", "dollar_assign_escalc", "cbind_escalc", "rbind_escalc", "summary_escalc",
    "aggregate_escalc", "print_escalc", "format_escalc", "head_escalc", "escalc_info",
    "register_escalc_methods", "unregister_escalc_methods", "transf_abt", "transf_ahw", "transf_arcsin",
    "transf_clestod", "transf_dtobesd", "transf_dtocles", "transf_dtocles_int", "transf_dtocliffd",
    "transf_dtolnor_logis", "transf_dtolnor_norm", "transf_dtomd", "transf_dtoovl", "transf_dtorbis",
    "transf_dtorpb", "transf_dtou1", "transf_dtou2", "transf_dtou3", "transf_exp_int", "transf_exp_mode",
    "transf_iabt", "transf_iabt_int", "transf_iabt_mode", "transf_iahw", "transf_iahw_int", "transf_iahw_mode",
    "transf_iarcsin", "transf_iarcsin_int", "transf_iarcsin_mode", "transf_iirft", "transf_ilogit",
    "transf_ilogit_int", "transf_ilogit_mode", "transf_ipft", "transf_ipft_hm", "transf_iprobit",
    "transf_iprobit_int", "transf_iprobit_mode", "transf_irft", "transf_isqrt", "transf_lnortod_logis",
    "transf_lnortod_norm", "transf_lnortord", "transf_lnortorr", "transf_lnortortet_digby",
    "transf_lnortortet_pearson", "transf_logit", "transf_pft", "transf_probit", "transf_r2toz",
    "transf_rpbtod", "transf_rpbtorbis", "transf_rtod", "transf_rtorpb", "transf_rtoz", "transf_ztor",
    "transf_ztor2", "transf_ztor_int", "transf_ztor_mode", "conv_2x2", "conv_delta", "conv_fivenum",
    "conv_wald", "fmtp", "fmtp2", "fmtt", "fmtx", "replmiss", "dfround", "NamedVector", "RDataFrame",
    "RStrVec", "RFactor", "RMatrix", "to_long", "to_table", "to_wide", "rcalc", "blsplit", "bldiag", "RFrame",
    "Factor", "RArray", "RSparse", "RList", "RmaLs", "RmaUni", "rma", "rma_uni", "anova", "blup", "confint",
    "cooks_distance", "fitstats", "hatvalues", "influence", "leave1out", "predict", "ranef", "rstandard",
    "rstudent", "rma_mh", "rma_peto", "vcalc", "RmaMv", "rma_mv", "robust", "RmaGlmm", "rma_glmm", "forest",
    "funnel", "permutest", "selmodel"]

# ---- Overnight lane merge (W2 to W6). Names that two lanes define (influence family) keep the W2 versions here;
# the W4 versions are importable as metafor.w4_influence (decision pending, see planning/overnight/MORNING.md).
from .uni_methods import (weights, residuals, vcov, df_residual, nobs, coef, fitted, logLik, deviance, AIC, BIC,
                          dfbetas, ListRma, NamedVec)
# Decision 2026-11-27: the influence family uses the W4 versions (they match R on W4's 446 cases and store digits as 9 values).
from .w4_influence import (leave1out, hatvalues, weights, rstandard, rstudent, influence, cooks_distance, dfbetas)
from .rma_mh_peto import RmaMh, RmaPeto
# W4's weights() does not handle rma.mh / rma.peto fits made by W2's rma_mh/rma_peto; W2's version does (matches R), so route those.
from . import uni_methods as _w2um
_w4_weights = weights
def weights(x, *a, **kw):
    return (_w2um.weights if isinstance(x, (RmaMh, RmaPeto)) else _w4_weights)(x, *a, **kw)
weights.__doc__ = _w4_weights.__doc__
from .w2_formula import model_matrix
from .w3_radial import radial
from .w3_labbe import labbe
from .w3_baujat import baujat
from .w3_llplot import llplot
from .w3_qqnorm import qqnorm
from .w3_regplot import regplot
from .w3_addpoly import addpoly
from .w3_gosh import gosh, plot_gosh
from .w3_plot_rma import plot_rma
from .w3_infl import plot_infl
from .w3_cumul import plot_cumul
from .w3_profile import plot_profile
from .w4_influence import cumul
from .w4_bias import trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif
from .w4_profile import profile
from .w4_permutest_ls import permutest_ls
from .w4_profile_ls import profile_rma_ls
from .w4_profile_sel import profile_selmodel
from .w5_matreg import matreg, Matreg
from . import w6_glmm_methods
from .w6_util import (getmfopt, setmfopt, get_digits, space_on, emmprep, EmmGrid, reporter, reporter_rmd)
from .w6_data import load_metadat, list_metadat

__all__ += ["weights", "residuals", "vcov", "df_residual", "nobs", "coef", "fitted", "logLik", "deviance", "AIC",
    "BIC", "dfbetas", "ListRma", "NamedVec", "RmaMh", "RmaPeto", "model_matrix", "radial", "labbe", "baujat",
    "llplot", "qqnorm", "regplot", "addpoly", "gosh", "plot_gosh", "plot_rma", "plot_infl", "plot_cumul",
    "plot_profile", "cumul", "trimfill", "regtest", "ranktest", "fsn", "tes", "hc", "hettest", "vif", "profile",
    "permutest_ls", "profile_rma_ls", "profile_selmodel", "matreg", "Matreg", "getmfopt", "setmfopt", "get_digits",
    "space_on", "emmprep", "EmmGrid", "reporter", "reporter_rmd", "load_metadat", "list_metadat"]

register_escalc_methods()
