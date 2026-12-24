# SPDX-License-Identifier: GPL-2.0-or-later
# Python version of the R package 'metafor' (Wolfgang Viechtbauer): pilot slices S1-S7 plus escalc,
# escalc methods, helpers/conv/fmt/transf and reshape.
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

# ---- Merged modules. Names that two modules define (influence family) first take the uni_methods versions here;
# the influence_diagnostics versions are importable as metafor.influence_diagnostics.
from .uni_methods import (weights, residuals, vcov, df_residual, nobs, coef, fitted, logLik, deviance, AIC, BIC,
                          dfbetas, ListRma, NamedVec)
# Decision 2026-11-27: the influence family uses the influence_diagnostics versions (they match R on 446 cases and store digits as 9 values).
from .influence_diagnostics import (leave1out, hatvalues, weights, rstandard, rstudent, influence, cooks_distance, dfbetas)
from .rma_mh_peto import RmaMh, RmaPeto
# influence_diagnostics's weights() does not handle rma.mh / rma.peto fits made by rma_mh/rma_peto; the uni_methods version does (matches R), so route those.
from . import uni_methods as _uni_methods_mod
_influence_weights = weights
def weights(x, *a, **kw):
    # rma.mh / rma.peto, rma.mv (weights_mv) and the classes R refuses (rma.glmm, selmodel) go to uni_methods
    use_uni_methods = isinstance(x, (RmaMh, RmaPeto)) or _uni_methods_mod._klass(x) in ("mv", "glmm", "sel")
    if kw.get("na_action") is None and len(a) < 2:   # R reads options(na.action) when weights() is called
        kw["na_action"] = get_na_action()
    target = _uni_methods_mod.weights if use_uni_methods else _influence_weights
    import inspect as _insp
    params = _insp.signature(target).parameters
    if not any(p.kind is p.VAR_KEYWORD for p in params.values()):
        kw = {k: v for k, v in kw.items() if k in params}      # R: '...' of weights() is ignored silently
    return target(x, *a, **kw)
weights.__doc__ = _influence_weights.__doc__
from .formula_utils import model_matrix_rhs
from .rma_util import get_na_action, set_na_action
from .radial_plot import radial
from .labbe_plot import labbe
from .baujat_plot import baujat
from .likelihood_plot import llplot
from .qqnorm_plot import qqnorm
from .regression_plot import regplot
from .addpoly_plot import addpoly
from .gosh_plot import gosh, plot_gosh
from .rma_plot import plot_rma
from .influence_plot import plot_infl
from .cumul_plot import plot_cumul
from .profile_plot import plot_profile
from .influence_diagnostics import cumul
from .bias_tests import trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif
from .profile_likelihood import profile
from .permutest_location_scale import permutest_ls
from .profile_ls_methods import profile_rma_ls
from .profile_sel_methods import profile_selmodel
from .matreg_fit import matreg, Matreg
from . import glmm_methods
from .mf_options import (getmfopt, setmfopt, get_digits, space_on, emmprep, EmmGrid, reporter, reporter_rmd)
from .datasets import load_metadat, list_metadat, load_dataset, list_datasets, dataset_info, vcv_phylo
from ._warn import MetaforWarning

__all__ += ["weights", "residuals", "vcov", "df_residual", "nobs", "coef", "fitted", "logLik", "deviance", "AIC",
    "BIC", "dfbetas", "ListRma", "NamedVec", "RmaMh", "RmaPeto", "model_matrix", "radial", "labbe", "baujat",
    "llplot", "qqnorm", "regplot", "addpoly", "gosh", "plot_gosh", "plot_rma", "plot_infl", "plot_cumul",
    "plot_profile", "cumul", "trimfill", "regtest", "ranktest", "fsn", "tes", "hc", "hettest", "vif", "profile",
    "permutest_ls", "profile_rma_ls", "profile_selmodel", "matreg", "Matreg", "getmfopt", "setmfopt", "get_digits",
    "space_on", "emmprep", "EmmGrid", "reporter", "reporter_rmd", "load_metadat", "list_metadat",
    "load_dataset", "list_datasets", "dataset_info", "vcv_phylo", "MetaforWarning"]

# ---- Translation groups (tr_*). Each group is imported from its canonical module (the four byte-identical
# long-named copies were removed on 2026-11-28); the tr_Selection_model_... / tr_rma_model_object_utilities_formula_...
# modules only re-export, so importing the canonical module exposes the same objects.
from .tr_contrast_pair_vector_matrix_helpers import contrmat, pairmat, vec2mat, cmicalc
from .tr_deltamethod_and_se_generics import (deltamethod, DeltaMethod, coef_deltamethod, vcov_deltamethod,
    render_deltamethod, print_deltamethod, se, se_default, se_rma)
from . import tr_rma_model_object_utilities as _rma_utils_mod
from .tr_rma_model_object_utilities import (formula_rma, model_matrix_rma, update_rma, simulate_rma, update_formula,
    deparse_formula, fit_call, RmaCall, rnorm)
from .tr_list_rma_vcovmat import (subset_list_rma, set_list_rma, head_list_rma, tail_list_rma,
    as_data_frame_list_rma, as_matrix_list_rma, as_vcovmat, vcov_mat, subset_vcovmat, format_vcovmat,
    as_data_frame_anova, as_data_frame_list_anova, format_list_anova, print_list_anova, as_data_frame_confint,
    as_data_frame_list_confint, as_data_frame_vif, as_data_frame, as_matrix)
from .tr_matreg_methods import (summary_matreg, format_matreg, format_summary_matreg, print_matreg, confint_matreg,
    format_confint_matreg, print_confint_matreg, predict_matreg, format_predict_matreg, print_predict_matreg,
    SummaryMatreg, ConfintMatreg, PredictMatreg)
from .tr_print_rma_mv import render_rma_mv, render_summary_rma_mv, abbreviate
from .tr_confint_rma_mv import confint_rma_mv, ConfintMvError
from .tr_other_rma_mv_extractor_diagnostic_methods import (ranef_mv, weights_mv, residuals_mv, anova_mv,
    cooks_distance_mv, dfbetas_mv)
from .tr_r_style_printing_of_bias_heterogeneity_influence_results import (render_fsn, render_regtest,
    render_ranktest, render_tes, render_hc, render_hettest, render_vif, render_infl, render_bias_result)
from .tr_print_permutest_gosh_profile_selmodel import (render_permutest, render_gosh, render_profile,
    render_selmodel, format_real)
from .tr_selmodel_confint_plot import confint_selmodel, plot_selmodel, SelmodelCIError
from .tr_missing_plot_methods import (plot_permutest, plot_vif, points_regplot, plot_rma_mv, plot_rma_glmm,
    qqnorm_rma_mv, qqnorm_rma_glmm)

__all__ += ["contrmat", "pairmat", "vec2mat", "cmicalc", "deltamethod", "DeltaMethod", "coef_deltamethod",
    "vcov_deltamethod", "render_deltamethod", "print_deltamethod", "se", "se_default", "se_rma", "formula_rma",
    "model_matrix_rma", "update_rma", "simulate_rma", "update_formula", "deparse_formula", "fit_call", "RmaCall",
    "rnorm", "subset_list_rma", "set_list_rma", "head_list_rma", "tail_list_rma", "as_data_frame_list_rma",
    "as_matrix_list_rma", "as_vcovmat", "vcov_mat", "subset_vcovmat", "format_vcovmat", "as_data_frame_anova",
    "as_data_frame_list_anova", "format_list_anova", "print_list_anova", "as_data_frame_confint",
    "as_data_frame_list_confint", "as_data_frame_vif", "as_data_frame", "as_matrix", "summary_matreg",
    "format_matreg", "format_summary_matreg", "print_matreg", "confint_matreg", "format_confint_matreg",
    "print_confint_matreg", "predict_matreg", "format_predict_matreg", "print_predict_matreg", "SummaryMatreg",
    "ConfintMatreg", "PredictMatreg", "render_rma_mv", "render_summary_rma_mv", "abbreviate", "confint_rma_mv",
    "ConfintMvError", "ranef_mv", "weights_mv", "residuals_mv", "anova_mv", "cooks_distance_mv", "dfbetas_mv",
    "render_fsn", "render_regtest", "render_ranktest", "render_tes", "render_hc", "render_hettest", "render_vif",
    "render_infl", "render_bias_result", "render_permutest", "render_gosh", "render_profile", "render_selmodel",
    "format_real", "confint_selmodel", "plot_selmodel", "SelmodelCIError", "plot_permutest", "plot_vif",
    "points_regplot", "plot_rma_mv", "plot_rma_glmm", "qqnorm_rma_mv", "qqnorm_rma_glmm"]

register_escalc_methods()

# ---- R-named generics that dispatch on the class of the fitted object (R: S3 dispatch).  coef, vcov, fitted,
# residuals, ranef, blup, anova, confint, predict, logLik, AIC, BIC, fitstats, nobs and df_residual dispatch inside
# uni_methods; the wrappers below cover the generics whose methods live in several modules.
import functools as _functools
import numpy as _np
import inspect as _inspect
from . import glmm_methods as _glmm_mod
from . import _warn as _warn_mod
from .tr_other_rma_mv_extractor_diagnostic_methods import chk_par_mv as _chk_par_mv
from .uni_methods import sigma


from .bias_tests import _nomethod_vec


def _ignore_dots(fn):
    """R's '...' of rstandard(), hatvalues() and weights(): a name no formal takes is ignored without a warning."""
    sig = _inspect.signature(fn)
    if any(p.kind is p.VAR_KEYWORD for p in sig.parameters.values()):
        return fn
    names = {n for n, p in sig.parameters.items() if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)}

    @_functools.wraps(fn)
    def g(x, *a, **kw):
        return fn(x, *a, **{k: v for k, v in kw.items() if k in names})
    g.__signature__ = sig
    return g


def _guard(fn, rname, notav=(), nomethod=()):
    """Wrap ``fn`` with R's class checks: classes in ``notav`` get "Method not available ...", classes in
    ``nomethod`` get "no applicable method ..." (tags as in uni_methods._klass, plus 'robust', 'mhpeto' for
    rma.mh / rma.peto fits and 'ls' for rma.ls fits)."""
    @_functools.wraps(fn)
    def g(x, *a, **kw):
        _nomethod_vec(x, rname)    # R: a plain numeric vector has no method of any of these generics
        tag = _uni_methods_mod._klass(x)
        tags = {tag, "robust" if _uni_methods_mod._is_robust(x) else None,
                "mhpeto" if isinstance(x, (RmaMh, RmaPeto)) else None, "ls" if isinstance(x, RmaLs) else None}
        if tags & set(nomethod):
            _uni_methods_mod._no_method(rname, x)
        if tags & set(notav):
            _uni_methods_mod._not_avail(x)
        return fn(x, *a, **kw)
    return g


from ._print import r_formals as _r_formals


from ._rhelp import check_flag as _check_flag, IF_FLAG as _IF_FLAG, IF_K as _IF_K


def _progpar(fn, mv=False, dots=True):
    """Give ``fn`` R's ``progbar``, ``parallel``, ``ncpus`` and ``cl`` arguments.

    R: every method of cumul, leave1out, rstudent, cooks.distance and dfbetas has ``progbar``; the rma.mv methods of
    rstudent, cooks.distance and dfbetas (``mv=True``) also have ``parallel``, ``ncpus`` and ``cl``.  The port
    fits the leave-one-out models one after another, so the result is the one of the default call; for an
    rma.mv fit the three arguments are checked as R checks them.  Where R's method does not have them (rma.uni,
    rma.mh, rma.peto fits) they fall into R's ``...``: ``dots=True`` gives R's warning (``.chkdots()``),
    ``dots=False`` is for rstandard, whose methods ignore ``...`` without a warning (and have no ``progbar``).
    ``progbar=True`` draws a bar only where the function behind already draws one (influence, cooks_distance)."""
    takes_progbar = "progbar" in _inspect.signature(fn).parameters

    @_functools.wraps(fn)
    def g(x, *a, **kw):
        given = [n for n in kw if n in ("progbar", "parallel", "ncpus", "cl")]
        if not given:
            return fn(x, *a, **kw)
        progbar = kw.pop("progbar", False)
        bad = None
        try:
            if mv and isinstance(x, RmaMv):    # R: !progbar
                _check_flag(progbar, "invalid argument type", _IF_FLAG[1], **_IF_K)
            else:
                _check_flag(progbar, *_IF_FLAG, **_IF_K)
        except ValueError as e:
            bad = e
        par = {n: kw.pop(n) for n in ("parallel", "ncpus", "cl") if n in kw}
        if mv and isinstance(x, RmaMv):
            _chk_par_mv(par.get("parallel", "no"), par.get("ncpus", 1), par.get("cl"))
        elif dots and par:
            extra = [n for n in given if n != "progbar"]       # in the order of the call, as R lists them
            _warn_mod.warn("Extra argument%s(%s) disregarded." % ("s " if len(extra) > 1 else " ",
                                                                  ", ".join("'%s'" % n for n in extra)))
        if bad is not None:
            fn(x, *a, **kw)    # R reads progbar only after the other arguments: an error of theirs comes first
            raise bad
        if takes_progbar and "progbar" in given:
            kw["progbar"] = progbar
        return fn(x, *a, **kw)
    # the signature that help() and inspect show: the one of fn plus R's arguments
    sig = _inspect.signature(fn)
    new = [("progbar", False)] * (dots and not takes_progbar) + [("parallel", "no"), ("ncpus", 1), ("cl", None)] * mv
    pars = [p for p in sig.parameters.values() if p.kind != p.VAR_KEYWORD]
    pars += [_inspect.Parameter(n, _inspect.Parameter.KEYWORD_ONLY, default=d) for n, d in new if n not in sig.parameters]
    pars += [p for p in sig.parameters.values() if p.kind == p.VAR_KEYWORD]
    g.__signature__ = sig.replace(parameters=pars)
    return g


def _progflag(fn):
    """R: ``if (progbar)`` of influence() stops for a string or a vector."""
    @_functools.wraps(fn)
    def g(x, *a, **kw):
        if "progbar" in kw:
            try:
                _check_flag(kw["progbar"], *_IF_FLAG, **_IF_K)
            except ValueError as e:
                kw.pop("progbar")
                fn(x, *a, **kw)    # R reads progbar only after the other arguments: an error of theirs comes first
                raise e
        return fn(x, *a, **kw)
    return g


def _dots(fn, rname):
    """R's '...' of rstudent, cooks.distance and dfbetas.  The rma.uni and rma.mh / rma.peto methods hand '...' to
    influence() or check it with .chkdots(), the rma.mv methods have cluster and reestimate as arguments and check
    the rest: what no formal takes and the method does not use is disregarded with R's warning (an unknown name, but
    also cluster for an rma.uni fit, or btt for rstudent of an rma.mv fit); ``time`` prints R's processing time;
    ``code1``, ``code2`` and ``LB`` (R's undocumented hooks) are accepted and not used."""
    own = set(_inspect.signature(fn).parameters)
    ok = {  # (rma.uni, rma.mv, rma.mh / rma.peto): names R takes through '...' without a warning
        "rstudent": ({"btt", "time", "code1", "code2"}, {"time", "LB", "code1", "code2"}, {"time", "code1", "code2"}),
        "cooks.distance": ({"btt", "digits", "time", "code1", "code2"}, {"btt", "time", "LB", "code1", "code2"}, set()),
        "dfbetas": ({"btt", "digits", "time", "code1", "code2"}, {"time", "LB", "code1", "code2"}, set()),
    }[rname]
    formals = {"rstudent": {"digits"}, "cooks.distance": set(), "dfbetas": set()}[rname]
    mv_formals = {"cluster", "reestimate"}
    always = {"progbar", "parallel", "ncpus", "cl", "na_action"}     # handled by _progpar and the function itself

    @_functools.wraps(fn)
    def g(x, *a, **kw):
        c = 1 if isinstance(x, RmaMv) else (2 if isinstance(x, (RmaMh, RmaPeto)) else 0)
        take = always | formals | (mv_formals if c == 1 else set())
        keep, extra, timed = {}, [], False
        for k, v in kw.items():
            if k in take:
                keep[k] = v
            elif k in ok[c]:
                if k == "time":
                    timed = bool(v)
                elif k in own:
                    keep[k] = v
            else:
                extra.append(k)
        if extra:
            _warn_mod.warn("Extra argument%s(%s) disregarded." % ("s " if len(extra) > 1 else " ",
                                                                  ", ".join("'%s'" % n for n in extra)))
        if not timed:
            return fn(x, *a, **keep)
        import time as _time
        t0 = _time.perf_counter()
        res = fn(x, *a, **keep)
        from .influence_diagnostics import _print_time
        _print_time(_time.perf_counter() - t0)
        return res
    g.__signature__ = _inspect.signature(fn)
    return g


# R refuses these for robust.rma and rma.uni.selmodel fits, and has no method for rma.glmm (influence and
# leave1out have no method for rma.mv either).  hatvalues, cooks.distance, dfbetas and influence have no method
# for rma.mh / rma.peto; rstudent, cooks.distance, dfbetas and influence are refused for rma.ls.
# The class checks come first, as in R (R's dispatch fails, or the method stops, before any other argument is read).
rstandard = _guard(_ignore_dots(_progpar(rstandard, dots=False)), "rstandard", notav=("robust", "sel"), nomethod=("glmm",))
rstudent = _guard(_dots(_progpar(rstudent, mv=True), "rstudent"), "rstudent", notav=("robust", "sel", "ls"), nomethod=("glmm",))
hatvalues = _guard(_ignore_dots(hatvalues), "hatvalues", notav=("sel",), nomethod=("glmm", "mhpeto"))
cooks_distance = _guard(_dots(_progpar(cooks_distance, mv=True), "cooks.distance"), "cooks.distance", notav=("sel", "ls"),
                        nomethod=("glmm", "mhpeto"))
dfbetas = _guard(_dots(_progpar(dfbetas, mv=True), "dfbetas"), "dfbetas", notav=("robust", "sel", "ls"), nomethod=("glmm", "mhpeto"))
influence = _guard(_progflag(influence), "influence", notav=("robust", "sel", "ls"), nomethod=("glmm", "mv", "mhpeto"))
leave1out = _guard(_r_formals("x cluster digits transf targs progbar")(_progpar(leave1out)), "leave1out",
                   notav=("robust", "sel"), nomethod=("glmm", "mv"))
cumul = _guard(_r_formals("x order digits transf targs collapse progbar")(_progpar(cumul)), "cumul", nomethod=("mv",))   # glmm: refused inside cumul()

_profile_uni_mv = profile


@_functools.wraps(_profile_uni_mv)
def profile(fitted, *args, **kw):
    """R: profile() for rma.uni, rma.mv, rma.ls (profile_rma_ls) and rma.uni.selmodel (profile_selmodel) fits."""
    tag = _uni_methods_mod._klass(fitted)
    if tag == "glmm":
        _uni_methods_mod._no_method("profile", fitted)
    if tag == "sel":
        return profile_selmodel(fitted, *args, **kw)
    if isinstance(fitted, RmaLs):
        return profile_rma_ls(fitted, *args, **kw)
    return _profile_uni_mv(fitted, *args, **kw)


_permutest_uni = permutest


@_functools.wraps(_permutest_uni)
def permutest(x, *args, **kw):
    """R: permutest() for rma.uni and rma.ls (permutest_ls) fits; R refuses it for robust and selection-model fits
    and has no method for rma.mv or rma.glmm."""
    _nomethod_vec(x, "permutest")
    tag = _uni_methods_mod._klass(x)
    if tag in ("mv", "glmm") or isinstance(x, (RmaMh, RmaPeto)):   # R: permutest() has methods for rma.uni only
        _uni_methods_mod._no_method("permutest", x)
    if tag == "sel" or _uni_methods_mod._is_robust(x):
        _uni_methods_mod._not_avail(x)
    if isinstance(x, RmaLs):
        return permutest_ls(x, *args, **kw)
    return _permutest_uni(x, *args, **kw)


def model_matrix(x, *args, **kw):
    """R: model.matrix(object, asdf = FALSE) for a fitted model (all rma classes).

    A formula string as first argument evaluates it as before (``model_matrix_rhs(rhs, data, k)``)."""
    if isinstance(x, str):
        return model_matrix_rhs(x, *args, **kw)
    if _uni_methods_mod._klass(x) == "glmm" and not args and not kw:
        return _glmm_mod.model_matrix(x)
    if not _rma_utils_mod._rclass(x):   # R: model.matrix.default() on something that is not a fitted model
        raise TypeError("$ operator is invalid for atomic vectors" if _rma_utils_mod._is_atomic(x)
                        else "no terms component nor attribute")
    return model_matrix_rma(x, *args, **kw)


def formula(x, type="mods", **ddd):
    """R: formula(x, type = c("mods", "yi", "scale")): the formula of a fitted model, spaced as R prints it
    (None when there is none)."""
    if not _rma_utils_mod._rclass(x):   # R: formula.default() / formula.character() on something that is not a fitted model
        raise TypeError("invalid formula \"%s\": not a call" % x if isinstance(x, str) and "~" not in x
                        else "invalid formula")
    f = formula_rma(x, type=type, **ddd)
    return deparse_formula(f) if isinstance(f, str) else f


def update(object, formula_=None, evaluate=True, **extras):
    """R: update(object, formula., ..., evaluate = TRUE): refit a model with changed arguments.

    Fits made with ``rma``, ``rma_uni``, ``rma_mv``, ``rma_glmm``, ``rma_mh`` and ``rma_peto`` record their call,
    so ``update(res, mods="~ . + x2")`` works on them directly."""
    return update_rma(object, formula_, evaluate=evaluate, **extras)


def summary(object, *args, **kw):
    """R: summary(): the summary of a fitted model or matreg fit (prints with the fit statistics)."""
    from .matreg_fit import Matreg as _Mr
    if isinstance(object, _Mr):
        return summary_matreg(object, *args, **kw)
    s = getattr(object, "summary", None)
    if callable(s):
        return s(*args, **kw)
    raise TypeError("no applicable method for 'summary' applied to an object of class \"%s\"" % type(object).__name__)


def summary_rma(object, digits=None, **ddd):
    """R: summary.rma(object, digits, ...): the fit, classed to print with the fit statistics (``summary()`` on a fit
    calls this).  Stops, as R, when ``object`` is not a fitted model; further arguments are ignored, as in R."""
    from .tr_deltamethod_and_se_generics import _is_rma_obj
    if not _is_rma_obj(object):
        raise TypeError("Argument 'object' must be an object of class \"rma\".")
    return object.summary() if digits is None else object.summary(digits=digits)


def _pandas_column(s):
    """A pandas column as the port holds it: a categorical becomes a Factor, anything else a numpy array."""
    if getattr(s.dtype, "categories", None) is None:
        return s.to_numpy()
    from .formula_utils import categorical_column
    from .reshape import Factor
    values, levels = categorical_column(s)
    return Factor(values, levels, s.dtype.ordered)


def _base_columns(x):
    """The columns of a plain data frame (RFrame, pandas DataFrame) or R list (dict, RList), else None."""
    from .reshape import RFrame, RList
    if isinstance(x, RFrame):
        return list(x.names), list(x._cols)
    if hasattr(x, "iloc") and hasattr(x, "columns"):
        return [str(c) for c in x.columns], [_pandas_column(x.iloc[:, j]) for j in range(x.shape[1])]
    if type(x) is dict:
        return list(x), list(x.values())
    if type(x) is RList:
        return list(x.names or []), list(x)
    return None


def _is_frame(x):
    from .reshape import RFrame
    return isinstance(x, RFrame) or (hasattr(x, "iloc") and hasattr(x, "columns"))


def _xy_coords(x):
    """R: xy.coords() of a data frame (first two columns) or of a list with components 'x' and 'y'."""
    names, cols = _base_columns(x)
    if _is_frame(x):
        if len(cols) > 1:
            return cols[0], cols[1], names[0], names[1]
        return range(1, len(cols[0]) + 1), cols[0], "Index", names[0]
    if "x" in names and "y" in names:
        return x["x"], x["y"], "x", "y"
    raise TypeError("'x' is a list, but does not have components 'x' and 'y'")


def plot(x, *args, **kw):
    """R: plot() for fitted models and for the results of influence, cumul, gosh, profile, permutest, vif and
    selmodel: dispatches to plot_rma / plot_rma_mv / plot_rma_glmm / plot_infl / plot_cumul / plot_gosh /
    plot_profile / plot_permutest / plot_vif / plot_selmodel."""
    from .gosh_plot import Gosh
    from ._permutest import PermutestRmaUni
    from .permutest_location_scale import PermutestRmaLs
    from .bias_tests import BiasResult
    tag = _uni_methods_mod._klass(x)
    if tag == "sel":
        return plot_selmodel(x, *args, **kw)
    if tag == "mv":
        return plot_rma_mv(x, *args, **kw)
    if tag == "glmm":
        return plot_rma_glmm(x, *args, **kw)
    if isinstance(x, (RmaUni, RmaMh)):
        return plot_rma(x, *args, **kw)
    if isinstance(x, Gosh):
        return plot_gosh(x, *args, **kw)
    if isinstance(x, (PermutestRmaUni, PermutestRmaLs)):
        return plot_permutest(x, *args, **kw)
    if isinstance(x, BiasResult) and "vif" in getattr(x, "_cls", ""):
        return plot_vif(x, *args, **kw)
    if isinstance(x, ListRma) and "inf" in x and "dfbs" in x:
        return plot_infl(x, *args, **kw)
    if isinstance(x, ListRma) and "estimate" in x and "order" in x:
        return plot_cumul(x, *args, **kw)
    if isinstance(x, dict) and ("comps" in x or "maxll" in x):
        return plot_profile(x, *args, **kw)
    if _base_columns(x) is not None:   # R: plot.data.frame() / plot.default() on a plain data frame or list
        import matplotlib.pyplot as plt
        if _is_frame(x) and len(_base_columns(x)[1]) > 2:   # R: pairs()
            names, cols = _base_columns(x)
            n = len(cols)
            axes = plt.subplots(n, n)[1]
            for i in range(n):
                for j in range(n):
                    if i == j:
                        axes[i][j].text(0.5, 0.5, names[i], ha="center", va="center")
                    else:
                        axes[i][j].plot(cols[j], cols[i], "o", mfc="none", color="black")
            return None
        xv, yv, xlab, ylab = _xy_coords(x)
        ax = plt.subplots()[1]
        ax.plot(xv, yv, "o", mfc="none", color="black")
        ax.set_xlabel(xlab)
        ax.set_ylabel(ylab)
        return None
    raise TypeError("No plot method for an object of class \"%s\"." % type(x).__name__)


def head(x, n=6):
    """R: head(): the first rows of an escalc object or of a list.rma result (n < 0: all but the last |n|)."""
    if isinstance(x, Escalc):
        return head_escalc(x, n)
    if isinstance(x, ListRma):
        return head_list_rma(x, n)
    raise TypeError("no applicable method for 'head' applied to an object of class \"%s\"" % type(x).__name__)


def tail(x, n=6):
    """R: tail(): the last rows of a list.rma result (n < 0: all but the first |n|)."""
    if isinstance(x, ListRma):
        return tail_list_rma(x, n)
    raise TypeError("no applicable method for 'tail' applied to an object of class \"%s\"" % type(x).__name__)


def aggregate(x, *args, **kw):
    """R: aggregate() for escalc objects (aggregate.escalc)."""
    if isinstance(x, Escalc):
        return aggregate_escalc(x, *args, **kw)
    if _base_columns(x) is not None and len(args) < 2 and "FUN" not in kw:   # R: aggregate.data.frame(x, by, FUN)
        raise TypeError('argument "FUN" is missing, with no default')
    raise TypeError("no applicable method for 'aggregate' applied to an object of class \"%s\"" % type(x).__name__)


def cbind(*args, **kw):
    """R: cbind() for escalc objects (cbind.escalc)."""
    return cbind_escalc(*args, **kw)


def _rbind_row_names(frames):
    """The row names rbind() gives plain data frames (RFrame, pandas DataFrame)."""
    from ._rhelp import pandas_row_names
    from .escalc_methods import _rbind_labels
    names = [pandas_row_names(x) if hasattr(x, "iloc") else [str(r) for r in x.row_names] for x in frames]
    return _rbind_labels([(n, n == [str(i + 1) for i in range(len(n))]) for n in names])[0]


def rbind(*args, **kw):
    """R: rbind() for escalc objects (rbind.escalc); plain data frames, or lists of single values, are stacked
    into an ``RFrame``.  Row names of the data frames are kept as R keeps them."""
    from .reshape import RFrame, _concat_cols
    frames = bool(args) and all(_is_frame(a) for a in args)
    lists = bool(args) and all(type(a) is dict and a and all(_np.ndim(v) == 0 for v in a.values()) for a in args)
    if (frames or lists) and not kw:
        tabs = [_base_columns(a) for a in args]
        names = tabs[0][0]
        if any(len(t[0]) != len(names) for t in tabs):
            raise ValueError("numbers of columns of arguments do not match")
        if any(sorted(t[0]) != sorted(names) for t in tabs):
            raise ValueError("names do not match previous names")
        parts = [dict(zip(*t)) for t in tabs]
        if lists:
            return RFrame(names, [_np.array([d[n] for d in parts]) for n in names])
        return RFrame(names, [_concat_cols([d[n] for d in parts]) for n in names], _rbind_row_names(args))
    return rbind_escalc(*args, **kw)


def points(x, *args, **kw):
    """R: points() for the result of regplot() (points.regplot); a plain data frame or list with 'x' and 'y' is
    added to the current axes (points.default)."""
    from ._plot_utils import PlotData
    if not isinstance(x, PlotData) and _base_columns(x) is not None:
        import matplotlib.pyplot as plt
        xv, yv = _xy_coords(x)[:2]
        plt.gca().plot(xv, yv, "o", mfc="none", color="black")
        return None
    return points_regplot(x, *args, **kw)


def simulate(object, *args, **kw):
    """R: simulate() for fitted rma models (simulate.rma)."""
    if not _rma_utils_mod._rclass(object):
        _rma_utils_mod.no_method("simulate", object)
    return simulate_rma(object, *args, **kw)


def _record_call(fn):
    """Wrap a model-fitting function so that its result keeps the matched call (R: res$call), which update() and
    formula-based refits need."""
    @_functools.wraps(fn)
    def fit(*args, **kwargs):
        return fit_call(fn, *args, **kwargs)
    fit._metafor_call_wrapper = fit
    return fit


rma = rma_uni = _record_call(rma_uni)
rma_mv = _record_call(rma_mv)
rma_glmm = _record_call(rma_glmm)
rma_mh = _record_call(rma_mh)
rma_peto = _record_call(rma_peto)
selmodel = _record_call(selmodel)     # R: res$call is selmodel.rma.uni(x = res, type = ...), res$time its own time

__all__ += ["get_na_action", "set_na_action", "sigma", "model_matrix_rhs", "formula", "update", "summary", "summary_rma", "plot", "head", "tail", "aggregate",
    "cbind", "rbind", "points", "simulate"]

# R-style default printing (display layer): attaches print/str/summary to the result classes.
from . import _display  # noqa: E402,F401
