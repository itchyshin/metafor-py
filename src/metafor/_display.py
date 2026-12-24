# SPDX-License-Identifier: GPL-2.0-or-later
#
# Default text display for the result classes, following print.rma.uni.r (robust and trim-and-fill branches),
# print.rma.mv.r, print.rma.glmm.r, print.summary.rma.r, print.confint.rma.r and the print methods of
# fsn/regtest/ranktest/infl.rma.uni/matreg from the R package 'metafor' 5.3-4 (pinned commit 0031b3e).
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.
"""What ``print(obj)``, ``repr(obj)`` and ``obj.summary()`` show for each fitted object.

Importing this module attaches ``format``/``__str__``/``__repr__``/``print``/``summary`` to the result classes, so
that the text R's ``print()`` writes is what Python shows by default.  The model files themselves are untouched: the
renderers live in the ``*_print*`` modules and this module only connects them.

``str(obj)`` is R's printed text without the final newline (``paste(capture.output(print(obj)), collapse="\\n")``).
"""
import math
import sys

import numpy as np

from ._print import _LEGEND, fmtp1, fmtx, fmtx1, rnum
from .rma_glmm import RmaGlmm
from .rma_mv import RmaMv
from .rma_uni import RmaUni, SummaryRma
from .uni_methods import ListRma
from .bias_tests import RmaUniTrimfill, BiasResult
from .matreg_fit import Matreg
from ._selmodel import RmaUniSelmodel
from .gosh_plot import Gosh

_DEFAULT_FOOTSYM = ("¹", "1)", "²", "2)", "³", "3)")


def _footsym():
    """R: .get.footsym()."""
    from .mf_options import getmfopt
    try:
        fs = getmfopt("footsym")
    except Exception:  # noqa: BLE001 -- an unusable option state means the default, as in R
        fs = None
    if fs is None or len(fs) != 6:
        return list(_DEFAULT_FOOTSYM)
    return [str(s) for s in fs]


def _legend_arg(legend, default):
    """R's ``legend`` argument passed through ``...``: None = default, NaN/"NA" = no legend and no footnote symbols."""
    if legend is None:
        return default, False
    if (isinstance(legend, str) and legend == "NA") or (isinstance(legend, float) and math.isnan(legend)):
        return False, True
    return bool(legend), False


def _str(self):
    return self.format()[:-1]


def _print_method(self, *a, file=None, **kw):
    (file or sys.stdout).write(self.format(*a, **kw))


# ---------------------------------------------------------------------------
# rma.uni: robust.rma and rma.uni.trimfill branches of print.rma.uni
# ---------------------------------------------------------------------------

_uni_format_base = RmaUni.format


def _robust_attr(x, name, default=None):
    r = getattr(x, "robust_result", None) or {}
    if name in r:
        return r[name]
    return getattr(x, name.replace(".", "_"), default)


def _cluster_block(x):
    """'Number of estimates / clusters / Estimates per cluster' lines of print.rma.uni / print.rma.mv."""
    tcl = _robust_attr(x, "tcl")
    counts = list(tcl["counts"]) if isinstance(tcl, dict) else list(np.atleast_1d(tcl))
    counts = [int(c) for c in counts]
    if all(c == counts[0] for c in counts):
        per = str(counts[0])
    else:
        med = float(np.median(counts))
        per = "%d-%d (mean: %s, median: %s)" % (min(counts), max(counts), fmtx1(float(np.mean(counts)), 2),
                                                rnum(round(med, 2)))
    return ("Number of estimates:   %d\nNumber of clusters:    %d\nEstimates per cluster: %s\n\n"
            % (x.k, int(_robust_attr(x, "n")), per))


def _robust_footnote(x, sym):
    """Footnote of a cluster-robust fit (R: the last block of print.rma.uni / print.rma.mv)."""
    out = sym + " results based on cluster-robust inference (var-cov estimator: " + str(_robust_attr(x, "vbest"))
    what = "t-test and confidence interval" if x.int_only else "t/F-tests and confidence intervals"
    if _robust_attr(x, "robumethod", "default") == "default":
        out += ",\n   approx " + what + ", df: residual method)"
    elif (_robust_attr(x, "coef_test") == "Satterthwaite" and _robust_attr(x, "conf_test") == "Satterthwaite"
          and _robust_attr(x, "wald_test") == "HTZ"):
        out += ",\n   approx " + what + ", df: Satterthwaite approx)"
    else:
        out += ")"
    return out


def render_robust_uni(x, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False, legend=None):
    """R: print.rma.uni() for an object of class c("robust.rma", "rma", "rma.uni")."""
    from .print_rma import _dfcol, _fmtp_list, _numrn, _results_table, dg
    if signif_legend is None:
        signif_legend = signif_stars
    legend, nosym = _legend_arg(legend, True)
    fs = [""] * 6 if nosym else _footsym()
    d = dg(getattr(x, "digits", None), digits)
    base = _uni_format_base(x, digits=digits, showfit=showfit, signif_stars=signif_stars, signif_legend=False,
                            num=num)
    head, sep, _ = base.partition("Model Results:\n\n")
    pos = head.find("Test of Moderators (")
    block = _cluster_block(x)
    if pos >= 0:
        eol = head.index("\n", pos)
        head = head[:pos] + block + head[pos:eol] + fs[0] + head[eol:]
    else:
        head = head + block
    t_test = x.test in ("knha", "adhoc", "t")
    beta = np.atleast_1d(x.beta).ravel()
    names = ["estimate", "se", "tval" if t_test else "zval"]
    cols = [fmtx(beta, d["est"]), fmtx(x.se, d["se"]), fmtx(x.zval, d["test"])]
    if t_test:
        names.append("df")
        cols.append(_dfcol(x.ddf, len(beta)))
    names += ["pval", "ci.lb", "ci.ub"]
    cols += [_fmtp_list(x.pval, d["pval"]), fmtx(x.ci_lb, d["ci"]), fmtx(x.ci_ub, d["ci"])]
    if t_test and fs[0] != "":
        # R: .addfootsym() paste0()s the numeric df column (round(ddf, 2)), so each cell is as.character() of its
        # own value ("3.3"), not format() of the whole column ("3.30")
        dd = np.round(np.atleast_1d(np.asarray(x.ddf, dtype=float)), 2)
        dd = np.repeat(dd, len(beta)) if len(dd) == 1 else dd
        cols[3] = [rnum(v) for v in dd]
        for j in range(1, 7):                       # R: .addfootsym(res.table, 2:7, footsym[1])
            names[j] = names[j] + fs[0]
            cols[j] = [v + " " for v in cols[j]]
    rn = _numrn(list(x.beta_names), num)
    out = [head, sep, _results_table(names, cols, rn, signif_stars, x.pval, x.int_only)]
    if signif_legend or legend:
        out.append("\n---")
    if signif_legend:
        out.append("\nSignif. codes:  " + _LEGEND + "\n")
    if legend:
        out.append("\n" + _robust_footnote(x, fs[1]) + "\n")
    out.append("\n")
    return "".join(out)


def _uni_format(self, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False, legend=None):
    """Text that R's print() writes (ends with a blank line)."""
    if type(self).__name__ == "RobustRmaUni" and getattr(self, "model", "rma.uni") == "rma.uni":
        return render_robust_uni(self, digits, showfit, signif_stars, signif_legend, num, legend)
    return _uni_format_base(self, digits=digits, showfit=showfit, signif_stars=signif_stars,
                            signif_legend=signif_legend, num=num)


def _trimfill_format(self, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False):
    """R: print.rma.uni() for class c("rma.uni.trimfill", "rma.uni", "rma")."""
    from .print_rma import dg
    d = dg(getattr(self, "digits", None), digits)
    k0 = rnum(self.k0)
    out = ["\n", "Estimated number of missing studies on the %s side: %s (SE = %s)\n"
           % (self.side, k0, fmtx1(self.se_k0, d["se"]))]
    if getattr(self, "k0_est", None) == "R0":
        out.append("Test of H0: no missing studies on the %s side:     " % self.side + " " * len(k0)
                   + "p-val " + fmtp1(self.p_k0, d["pval"], equal=True, sep=True) + "\n")
    out.append(_uni_format_base(self, digits=digits, showfit=showfit, signif_stars=signif_stars,
                                signif_legend=signif_legend, num=num))
    return "".join(out)


def _selmodel_format(self, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False,
                     legend=None):
    """R: print.rma.uni() for class c("rma.uni.selmodel", "rma.uni", "rma")."""
    from .tr_print_permutest_gosh_profile_selmodel import render_selmodel
    return render_selmodel(self, digits=digits, showfit=showfit, signif_stars=signif_stars,
                           signif_legend=signif_legend, num=num, legend=legend)


RmaUni.format = _uni_format
RmaUniTrimfill.format = _trimfill_format
RmaUniSelmodel.format = _selmodel_format
for _cls in (RmaUni, RmaUniTrimfill, RmaUniSelmodel):
    _cls.__str__ = _str
    _cls.__repr__ = _str


# ---------------------------------------------------------------------------
# rma.mv (and robust.rma on rma.mv)
# ---------------------------------------------------------------------------

def _mv_format(self, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False, legend=None):
    """Text that R's print() writes for an rma.mv fit (ends with a blank line)."""
    from .tr_print_rma_mv import render_rma_mv
    return render_rma_mv(self, digits=digits, showfit=showfit, signif_stars=signif_stars,
                         signif_legend=signif_legend, num=num, legend=legend)


def _summary(self, digits=None):
    """R: summary.rma(); the returned object prints with the fit-statistics block."""
    return SummaryRma(self, digits)


RmaMv.format = _mv_format
RmaMv.__str__ = _str
RmaMv.__repr__ = _str
RmaMv.print = _print_method
RmaMv.summary = _summary


# ---------------------------------------------------------------------------
# rma.glmm
# ---------------------------------------------------------------------------

def _glmm_format(self, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False):
    """Text that R's print() writes for an rma.glmm fit (ends with a blank line)."""
    from .glmm_methods import render_rma_glmm
    return render_rma_glmm(self, digits, showfit, signif_stars, signif_legend, num)


RmaGlmm.format = _glmm_format
RmaGlmm.__str__ = _str
RmaGlmm.__repr__ = _str
RmaGlmm.print = _print_method
RmaGlmm.summary = _summary


# ---------------------------------------------------------------------------
# fsn, regtest, ranktest, tes, hc, hettest, vif results
# ---------------------------------------------------------------------------

_bias_repr_base = BiasResult.__repr__


def _bias_format(self, **kw):
    from .tr_r_style_printing_of_bias_heterogeneity_influence_results import render_bias_result
    return render_bias_result(self, **kw)


def _bias_str(self):
    try:
        return self.format()[:-1]
    except (ValueError, NotImplementedError):     # no R print method for this result (or not implemented)
        return _bias_repr_base(self)


BiasResult.format = _bias_format
BiasResult.__str__ = _bias_str
BiasResult.__repr__ = _bias_str
BiasResult.print = _print_method


# ---------------------------------------------------------------------------
# list.rma results: influence (infl.rma.uni), predict, confint (with the empty-set message), anova
# ---------------------------------------------------------------------------

_list_format_base = ListRma.format
_list_repr_base = ListRma.__repr__


def _is_infl(d):
    return "inf" in d and "dfbs" in d and "is_infl" in d


def _ci_null_message(self):
    """R: print.confint.rma() sends this with message() (to stderr) when the tau^2 CI is the empty set."""
    if not getattr(self, "ci_null", False) or "random" not in self.__dict__:
        return
    sys.stderr.write("\nThe upper and lower CI bounds for tau^2 both fall below %s.\n"
                     "The CIs are therefore equal to the null/empty set.\n" % rnum(round(float(self.tau2_min), 4)))


def _list_format(self, digits=None, **kw):
    if _is_infl(self.__dict__):
        from .tr_r_style_printing_of_bias_heterogeneity_influence_results import render_infl
        return render_infl(self, digits=digits, **kw)
    return _list_format_base(self, digits)


def _list_str(self):
    try:
        txt = self.format()[:-1]
    except (TypeError, KeyError, NotImplementedError):
        return _list_repr_base(self)
    _ci_null_message(self)
    return txt


def _list_print(self, digits=None, file=None, **kw):
    txt = self.format(digits, **kw)
    _ci_null_message(self)
    (file or sys.stdout).write(txt)


ListRma.format = _list_format
ListRma.__str__ = _list_str
ListRma.__repr__ = _list_str
ListRma.print = _list_print


# ---------------------------------------------------------------------------
# matreg
# ---------------------------------------------------------------------------

def _matreg_str(self):
    from .tr_matreg_methods import SummaryMatreg, format_matreg, format_summary_matreg
    if isinstance(self, SummaryMatreg):
        return format_summary_matreg(self)[:-1]
    return format_matreg(self)[:-1]


def _matreg_summary(self, digits=None):
    """R: summary.matreg()."""
    from .tr_matreg_methods import summary_matreg
    return summary_matreg(self, digits)


Matreg.__str__ = _matreg_str
Matreg.__repr__ = _matreg_str
Matreg.summary = _matreg_summary


# ---------------------------------------------------------------------------
# gosh (R: print.gosh.rma)
# ---------------------------------------------------------------------------

def _gosh_format(self, digits=None):
    from .tr_print_permutest_gosh_profile_selmodel import render_gosh
    return render_gosh(self, digits=digits)


Gosh.format = _gosh_format
Gosh.__str__ = _str
Gosh.__repr__ = _str
Gosh.print = _print_method


# ---------------------------------------------------------------------------
# fitstats (R: a 5 x 1 numeric matrix of logLik, deviance, AIC, BIC, AICc for one model, a data frame for several)
# ---------------------------------------------------------------------------

def _fitstats_lines(rows, cols, columns):
    from .tr_print_permutest_gosh_profile_selmodel import format_real   # R: formatReal (fixed or scientific)
    cells = [format_real([float(v) for v in cv], nan_text="NA") for cv in columns]
    rw = max(len(r) for r in rows)
    widths = [max([len(c)] + [len(v) for v in cv]) for c, cv in zip(cols, cells)]
    lines = [" " * rw + "".join(" " + c.rjust(w) for c, w in zip(cols, widths))]
    for i, r in enumerate(rows):
        lines.append(r.ljust(rw) + "".join(" " + cv[i].rjust(w) for cv, w in zip(cells, widths)))
    return "\n".join(lines) + "\n"


class FitstatsMatrix(np.ndarray):
    """R: the numeric matrix fitstats() returns for one model: 5 rows (logLik, deviance, AIC, BIC, AICc) and 1 column
    ("REML" or "ML"), with R's dimnames in ``dimnames``; prints as R does.

    Besides the usual array indexing (``fs[2, 0]``), names select as in R (``fs["AIC", "REML"]``), and a column name
    alone gives that column as a named vector (``fs["REML"]["AIC"]``; also ``keys()``, ``values()``, ``items()``)."""
    dimnames = None

    def __new__(cls, columns, rownames, colnames):
        out = np.array([list(c) for c in columns], dtype=float).T.view(cls)
        out.dimnames = [list(rownames), list(colnames)]
        return out

    def __array_finalize__(self, obj):
        self.dimnames = getattr(obj, "dimnames", None)

    @property
    def rownames(self):
        return self.dimnames[0]

    @property
    def colnames(self):
        return self.dimnames[1]

    def _column(self, name):
        from .uni_methods import NamedVec
        return NamedVec(zip(self.dimnames[0], np.asarray(self)[:, self.dimnames[1].index(name)]))

    def __getitem__(self, key):
        a = np.asarray(self)
        if isinstance(key, str):
            if key in self.dimnames[1]:
                return self._column(key)
            raise KeyError(key)
        if isinstance(key, tuple) and len(key) == 2 and any(isinstance(z, str) for z in key):
            i, j = (nm.index(z) if isinstance(z, str) else z for z, nm in zip(key, self.dimnames))
            return a[i, j]
        return a[key]

    def keys(self):
        return list(self.dimnames[1])

    def values(self):
        return [self._column(c) for c in self.dimnames[1]]

    def items(self):
        return [(c, self._column(c)) for c in self.dimnames[1]]

    def format(self):
        return _fitstats_lines(self.dimnames[0], self.dimnames[1], np.asarray(self).T)

    __str__ = _str
    __repr__ = _str
    print = _print_method


class FitstatsTable(dict):
    """R: the data frame fitstats() returns for several models, ``{column: {statistic: value}}``; prints as R does."""

    def format(self):
        cols = list(self)
        rows = list(self[cols[0]]) if cols else []
        return _fitstats_lines(rows, cols, [[self[c][r] for r in rows] for c in cols])

    __str__ = _str
    __repr__ = _str
    print = _print_method


__all__ = ["render_robust_uni", "FitstatsTable", "FitstatsMatrix"]

del _cls
