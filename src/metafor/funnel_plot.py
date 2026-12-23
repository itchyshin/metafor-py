# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of funnel.rma() and funnel.default() from the R package 'metafor' 5.3-4 (funnel.rma.r,
# funnel.default.r, misc.func.hidden.funnel.r; pinned commit 0031b3e) that records every graphics primitive in
# R's order (plot_trace).  Original R code Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""Traced funnel plots for rma.uni / rma.mh / rma.peto / rma.mv objects (needed by plot.rma.*) and for plain
vectors (funnel.default)."""

import warnings
from ._print import r_formals as _r_formals
from .addpoly_plot import _R_GRAPHICAL_PARS
from ._rhelp import r_logical_index, yi_attributes
from ._warn import MetaforWarning

import numpy as np
from scipy import stats

from ._forest import _fname
from .rma_uni import _level
from .plot_common import (NotImplementedInPort, cls, digits_as_r, finish, na_action_in_force, not_na_yivi_of,
                          rstandard_uni, slab_of)
from .qqnorm_plot import _rstandard_mhpeto
from .r_graphics_funs import color_ramp_palette
from .plot_trace import NA, Trace, _norm_key, ax_ticks, coladj, fmtx, rseq, setlab

_YLAB = {"sei": "Standard Error", "vi": "Variance", "seinv": "Inverse Standard Error",
         "vinv": "Inverse Variance", "ni": "Sample Size", "ninv": "Inverse Sample Size",
         "sqrtni": "Square Root Sample Size", "sqrtninv": "Inverse Square Root Sample Size",
         "lni": "Log Sample Size", "wi": "Weight (in %)"}
_DIGITS = {"ni": (2, 0), "wi": (2, 2)}
_FUNNEL_CLASSES = ("RmaUni", "RmaUniTrimfill", "RmaUniSelmodel", "RmaMh", "RmaPeto", "RmaMv", "RmaGlmm", "RmaLs")
_YAXES = "“sei”, “vi”, “seinv”, “vinv”, “ni”, “ninv”, “sqrtni”, “sqrtninv”, “lni”, “wi”"


# ---------------------------------------------------------------------------
# a miniature of R's deparse() line breaking (cutoff 60), for the legend text that R builds as expressions
# ---------------------------------------------------------------------------

class _Dp:
    def __init__(self):
        self.out, self.len, self.indent, self.start = [], 0, 0, True

    def p(self, t):
        if self.start:
            self.start = False
            for i in range(1, self.indent + 1):
                tab = "    " if i <= 4 else "  "
                self.out.append(tab)
                self.len += len(tab)
        self.out.append(t)
        self.len += len(t)

    def linebreak(self, st):
        if self.len > 60:
            if not st[0]:
                st[0] = True
                self.indent += 1
            self.len, self.start = 0, True     # writeline(); the line ends are dropped (paste(collapse=""))

    def node(self, n):
        kind = n[0]
        if kind == "str":
            self.p('"%s"' % n[1])
        elif kind == "name":
            self.p(n[1])
        elif kind == "bin":
            st = [False]
            self.node(n[1])
            self.p(" ")
            self.p(n[2])
            self.p(" ")
            self.linebreak(st)
            self.node(n[3])
            if st[0]:
                self.indent -= 1
        elif kind == "call":
            self.p(n[1] + "(")
            st = [False]
            for i, a in enumerate(n[2]):
                self.node(a)
                if i < len(n[2]) - 1:
                    self.p(", ")
                    self.linebreak(st)
            if st[0]:
                self.indent -= 1
            self.p(")")
        elif kind == "expr":
            self.p("expression(")
            st = [False]
            for i, a in enumerate(n[1]):
                if i > 0:
                    self.p(", ")
                self.linebreak(st)
                self.node(a)
            if st[0]:
                self.indent -= 1
            self.p(")")

    def text(self, n):
        self.node(n)
        return "".join(self.out)


def _num_chars(v):
    """nchar(as.character(signif(v, 8))) with options(scipen=100)."""
    return len(np.format_float_positional(float(np.float64("%.8g" % v)), trim="-"))


def _pmatch(names, target):
    out = []
    for nm in names:
        hit = [t for t in target if t == nm]
        if not hit:
            hit = [t for t in target if t.startswith(nm)]
        out.append(hit[0] if len(hit) == 1 else None)
    return out


def _funnel_legend(tr, legend, level, shade, back, yaxis, trimfill, pch, col, bg, pch_vec, col_vec, bg_vec, colci,
                   pch_fill=21):
    """R: .funnel.legend()."""
    lopts = dict(x="topright", y=None, inset=0.01, bty="o", bg=coladj(0.0), studies=True, show="pvals",
                 cex=[1, 2, 1], x_intersp=1, y_intersp=1)
    keymap = {"x": "x", "y": "y", "inset": "inset", "bty": "bty", "bg": "bg", "studies": "studies", "show": "show",
              "cex": "cex", "x.intersp": "x_intersp", "y.intersp": "y_intersp"}
    if isinstance(legend, dict):
        for k, v in legend.items():
            hit = _pmatch([k], list(keymap))[0]
            if hit is not None:
                lopts[keymap[hit]] = v
        legend = True
        cx = lopts["cex"]
        cx = [cx] if np.ndim(cx) == 0 else list(cx)
        if len(cx) == 1:
            cx = [cx[0], 2 * cx[0], cx[0]]
        if len(cx) == 2:
            cx = [cx[0], cx[1], cx[0]]
        lopts["cex"] = cx
    elif isinstance(legend, str):
        lopts["x"] = legend
        legend = True
    elif not isinstance(legend, (bool, np.bool_)):
        raise ValueError("Argument 'legend' must either be logical, a string, or a list.")
    show = lopts["show"]
    if not (show is None or (isinstance(show, float) and np.isnan(show))) and show not in ("pvals", "cis"):
        raise ValueError("Valid options for 'show' are 'pvals, 'cis', or NA.")
    if show is None or (isinstance(show, float) and np.isnan(show)):
        show = None
    if legend and yaxis not in ("sei", "vi", "seinv", "vinv"):
        show = None
    if pch_vec or col_vec or bg_vec:
        lopts["studies"] = False
    if not lopts["studies"] and show is None:
        legend = False
    if not legend:
        return
    nodes, plain = [], []
    pch_l, col_l, pt_cex, pt_bg = [], [], [], []
    cex = lopts["cex"]
    if show == "pvals":
        lv = [float(np.float64("%.8g" % v)) for v in list(level) + [0.0]]
        lvals = len(lv)
        lchars = max(0, max(_num_chars(v) for v in lv) - 2)
        for i in range(lvals):
            if i == 0:
                a, b = fmtx(lv[i], lchars)[0], fmtx(1, lchars)[0]
            elif i < lvals - 1:
                a, b = fmtx(lv[i], lchars)[0], fmtx(lv[i - 1], lchars)[0]
            else:
                a, b = fmtx(0, lchars)[0], fmtx(lv[i - 1], lchars)[0]
            nodes.append(("call", "paste", [("bin", ("str", a), "<", ("name", "p")),
                                            ("bin", ("call", "phantom", []), "<=", ("str", b))]))
            plain.append("%s < p <= %s" % (a, b))
        pch_l = [22] * lvals
        col_l = [colci] * lvals
        pt_cex = [cex[1]] * lvals
        pt_bg = list(shade) + [back]
    if show == "cis":
        lv = [100 - 100 * v for v in level]
        lvals = len(lv)
        lchars = max(0, max(len(np.format_float_positional(float("%.15g" % v), trim="-")) for v in lv) - 3)
        for i in range(lvals):
            t = fmtx(lv[i], lchars)[0]
            nodes.append(("call", "paste", [("bin", ("str", t), "*", ("str", "% CI Region"))]))
            plain.append("%s%% CI Region" % t)
        pch_l = [22] * lvals
        col_l = [colci] * lvals
        pt_cex = [cex[1]] * lvals
        pt_bg = list(shade)
    if lopts["studies"]:
        if trimfill:
            nodes.append(("call", "plain", [("bin", ("name", "Observed"), "~", ("name", "Studies"))]))
            plain.append("Observed Studies")
        else:
            nodes.append(("call", "plain", [("name", "Studies")]))
            plain.append("Studies")
        pch_l.append(pch[0])
        col_l.append(col[0])
        pt_cex.append(cex[2])
        pt_bg.append(bg[0])
        if trimfill:
            nodes.append(("call", "plain", [("bin", ("name", "Imputed"), "~", ("name", "Studies"))]))
            plain.append("Imputed Studies")
            pch_l.append(np.ravel([pch_fill])[0])
            col_l.append(col[1])
            pt_cex.append(cex[2])
            pt_bg.append(bg[1])
    tr.legend(x=lopts["x"], y=lopts["y"], inset=lopts["inset"], bty=lopts["bty"], bg=lopts["bg"], cex=cex[0],
              x_intersp=lopts["x_intersp"], y_intersp=lopts["y_intersp"], pch=pch_l, col=col_l, pt_cex=pt_cex,
              pt_bg=pt_bg, legend=_Dp().text(("expr", nodes)), legend_plain=plain)


def _levels(level):
    """R: .level(level, allow.vector=TRUE)."""
    lv = np.atleast_1d(np.asarray(level, float))
    if np.any(np.isnan(lv)):
        raise ValueError("Argument 'level' cannot be NA or NULL.")
    return np.array([_level(float(v)) for v in lv])


def _expand_len(v, n, what, name, k_desc):
    v = [v] if np.ndim(v) == 0 or isinstance(v, str) else list(v)
    if len(v) == 1:
        v = v * n
    if len(v) != n:
        raise ValueError("Length of the '%s' argument (%d) does not correspond to the %s (%d)."
                         % (name, len(v), what, n))
    return v


def _setup_shade(shade, level_in):
    """R: the shade / multiple-level handling at the top of funnel.rma() / funnel.default()."""
    if shade is None:
        shade = [coladj(0.0)]
    elif isinstance(shade, str) or np.ndim(shade) == 0:
        shade = [shade]
    shade = list(shade)
    if np.size(level_in) > 1 and len(shade) == 1:
        shade2 = coladj(-0.5)
        sh = color_ramp_palette([shade[0], shade2], int(np.size(level_in)))
        shade = [sh[0]] + sh[1:][::-1]
    return shade


@_r_formals("x yaxis xlim ylim xlab ylab slab steps at atransf targs digits level addtau2 type back shade hlines refline lty pch pch_fill col bg label offset legend")
def funnel_rma(x, yaxis="sei", xlim=None, ylim=None, xlab=None, ylab=None, slab=None, steps=5, at=None,
               atransf=None, targs=None, digits=None, level=None, addtau2=False, type="rstandard", back=None,
               shade=None, hlines=None, refline=None, lty=3, pch=None, pch_fill=None, col=None, bg=None, label=False,
               offset=0.4, legend=False, trace=None, draw=True, ax=None, **ddd):
    """R: funnel.rma().  Records into ``trace`` (a new Trace unless given) and returns the R return value (x, y,
    slab, and ``fill`` for a trimfill() result) plus ``trace``.  Models with moderators: rma.uni only."""
    robust = cls(x).startswith("Robust")     # R: class c("robust.rma", <class of the fit>)
    kind = cls(x)[len("Robust"):] if robust else cls(x)
    if kind not in _FUNNEL_CLASSES:
        raise ValueError("Argument 'x' must be an object of class \"rma\".")
    is_tf = kind == "RmaUniTrimfill"
    if yaxis not in _YLAB:
        raise ValueError("'arg' should be one of " + _YAXES)
    if type not in ("rstandard", "rstudent"):
        raise ValueError("'arg' should be one of “rstandard”, “rstudent”")
    atransf_char = _fname(atransf)
    lvl_in = x.level if level is None else level
    if lvl_in is None or np.any(np.isnan(np.atleast_1d(lvl_in).astype(float))):
        raise ValueError("Argument 'level' cannot be NA or NULL.")
    back = coladj(-0.2) if back is None else back
    shade = _setup_shade(shade, lvl_in)
    hlines = coladj(0.0) if hlines is None else hlines
    ddd = dict(ddd)
    if refline is None and ddd.pop("_refline_null", False):
        refline = np.nan
    pch_vec = pch is not None and np.size(pch) > 1
    col_vec = col is not None and np.size(col) > 1
    bg_vec = bg is not None and np.size(bg) > 1
    if yaxis in ("ni", "ninv", "sqrtni", "sqrtninv", "lni") and getattr(x, "ni", None) is None:
        raise ValueError("No sample size information stored in model object.")
    k_all = int(x.k_all)
    sub = getattr(x, "subset", None)

    def _subs(v):
        if sub is None:
            return list(v)
        s = np.asarray(sub)
        return [a for a, m in zip(v, s) if m] if s.dtype == bool else [v[i] for i in s]

    def _vec(v, default, name):
        v = default if v is None else v
        v = [v] if np.ndim(v) == 0 or isinstance(v, str) else list(v)
        if len(v) == 1:
            v = v * k_all
        if len(v) != k_all:
            raise ValueError("Length of the '%s' argument (%d) does not correspond to the size of the original "
                             "dataset (%d)." % (name, len(v), k_all))
        return np.array(_subs(v), dtype=object)

    if slab is None:
        slab_ = np.array(slab_of(x), dtype=object)
    else:
        if len(slab) != k_all:
            raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the original "
                             "dataset (%d)." % (len(slab), k_all))
        slab_ = np.array(_subs(list(slab)), dtype=object)
    pch_ = _vec(pch, 19, "pch")
    if pch_fill is None:
        pch_fill = 21
    if not is_tf:
        col_ = _vec(col, "black", "col")
        bg_ = _vec(bg, coladj(-0.1), "bg")
    else:       # R: two colours, for the observed and the imputed studies
        col_ = ["black", "black"] if col is None else ([col, "black"] if np.ndim(col) == 0 else list(col))
        bg_ = [coladj(-0.6), coladj(-0.1)] if bg is None else ([bg, coladj(-0.1)] if np.ndim(bg) == 0 else list(bg))
        col_vec = bg_vec = False
    fill = None

    if bool(x.int_only):
        if refline is None:
            refline = float(np.ravel(x.beta)[0])
        if kind == "RmaMv" and addtau2:
            warnings.warn("Argument 'addtau2' ignored for 'rma.mv' models.", MetaforWarning, stacklevel=3)
            addtau2 = False
        if kind == "RmaMv":      # R: x$yi / x$vi / x$ni are already subsetted and without NAs
            keep = np.asarray(x.not_na, bool)
            yi, vi = np.asarray(x.yi, float), np.asarray(x.vi, float)
            ni = None if getattr(x, "ni", None) is None else np.asarray(x.ni, float)
        else:
            keep = not_na_yivi_of(x)
            yi = np.asarray(x.yi_f, float)[keep]
            vi = np.asarray(x.vi_f, float)[keep]
            ni = None if getattr(x, "ni_f", None) is None else np.asarray(x.ni_f, float)[keep]
        sei = np.sqrt(vi)
        slab_ = slab_[keep] if len(slab_) == len(keep) else slab_
        if is_tf:
            # R: fill, slab and pch are indexed by x$not.na also when their lengths differ from it (no study filled in
            # and a missing yi; a fit with 'subset'): NA beyond the end of 'fill', the first values of 'pch' are used
            fill = r_logical_index(np.asarray(x.fill, bool), keep)
            pch_ = r_logical_index(pch_, keep)[:len(yi)]
            if len(slab_) != len(yi):
                raise ValueError("arguments imply differing number of rows: %d, %d" % (len(yi), len(slab_)))
        else:
            pch_, col_, bg_ = pch_[keep], col_[keep], bg_[keep]
        if xlab is None:
            xlab = setlab(x.measure, "FALSE", atransf_char, 1)
    else:
        if refline is None:
            refline = 0.0
        if addtau2:
            warnings.warn("Argument 'addtau2' ignored for models that contain moderators.", MetaforWarning, stacklevel=3)
            addtau2 = False
        if robust:      # R: rstandard() / rstudent() refuse the model
            raise ValueError("Method not available for objects of class \"robust.rma\".")
        if kind == "RmaMv":      # R: rstandard() / rstudent() of an rma.mv model, na.pass
            from . import influence_diagnostics as _idg
            res = _idg.rstandard(x, na_action="na.pass") if type == "rstandard" else \
                _idg.rstudent(x, na_action="na.pass")
            res = dict(resid=np.asarray(res["resid"], float), se=np.asarray(res["se"], float))
        elif kind == "RmaGlmm":      # R: rstandard() / rstudent() has no method for rma.glmm (UseMethod fails)
            raise TypeError("no applicable method for '%s' applied to an object of class \"c('rma.glmm', 'rma')\"" % type)
        elif kind not in ("RmaUni", "RmaLs"):
            raise NotImplementedInPort("funnel() with moderators is available for rma.uni, rma.ls and rma.mv models only.")
        else:
            res = rstandard_uni(x) if type == "rstandard" else None
        if res is None:
            from .plot_common import rstudent_uni
            res = rstudent_uni(x)
        not_na = ~np.isnan(res["resid"])
        yi = np.asarray(res["resid"], float)[not_na]
        sei = np.asarray(res["se"], float)[not_na]
        ni = getattr(x, "ni_f", None)      # R: x$ni.f[not.na]
        if ni is not None:
            ni = np.asarray(ni, float)
            if len(ni) != len(not_na):      # residuals of the rows without missing values only
                ni = ni[np.asarray(x.not_na, bool)]
            ni = ni[not_na]
        vi = sei ** 2
        mask = np.asarray(x.not_na, bool) if len(slab_) == len(x.not_na) else None
        if mask is not None and len(not_na) != len(slab_):     # residuals of the rows without missing values only
            slab_, pch_, col_, bg_ = slab_[mask], pch_[mask], col_[mask], bg_[mask]
        slab_, pch_, col_, bg_ = (a[not_na] for a in (slab_, pch_, col_, bg_))
        if xlab is None:
            xlab = "Residual Value"
    if kind == "RmaLs" and addtau2:
        warnings.warn("Argument 'addtau2' ignored for 'rma.ls' models.", MetaforWarning, stacklevel=3)
        addtau2 = False
    tau2 = float(np.ravel(x.tau2)[0]) if addtau2 and getattr(x, "tau2", None) is not None else 0.0
    weights = None
    if yaxis == "wi":
        from . import uni_methods
        weights = np.asarray(uni_methods.weights(x, na_action="na.omit"), float)
    return _funnel_core(yaxis, yi, vi, sei, ni, weights, slab_, pch_, col_, bg_, refline, tau2, xlab, ylab, xlim, ylim,
                        steps, at, atransf, atransf_char, targs, digits, lvl_in, back, shade, hlines, lty, label,
                        offset, legend, pch_vec, col_vec, bg_vec, pch if pch is not None else 19,
                        col_ if is_tf else (col if col is not None else "black"),
                        bg_ if is_tf else (bg if bg is not None else coladj(-0.1)), ddd, x.level,
                        trace, draw, ax, fill=fill, pch_fill=pch_fill)


@_r_formals("x vi sei ni subset yaxis xlim ylim xlab ylab slab steps at atransf targs digits level back shade hlines refline lty pch col bg label offset legend")
def funnel_default(x, vi=None, sei=None, ni=None, subset=None, yaxis="sei", xlim=None, ylim=None, xlab=None,
                   ylab=None, slab=None, steps=5, at=None, atransf=None, targs=None, digits=None, level=95,
                   back=None, shade=None, hlines=None, refline=0, lty=3, pch=None, col=None, bg=None, label=False,
                   offset=0.4, legend=False, measure=None, trace=None, draw=True, ax=None, **ddd):
    """R: funnel.default().  ``x`` is the vector of effects (R's yi); ``measure`` stands for
    attr(yi, "measure") (set by escalc(); R drops it when ``subset`` is used, so it is ignored then);
    ``subset`` is a logical vector or 1-based indices."""
    na_action_in_force()
    if yaxis not in _YLAB:
        raise ValueError("'arg' should be one of " + _YAXES)
    atransf_char = _fname(atransf)
    if level is None or np.any(np.isnan(np.atleast_1d(level).astype(float))):
        raise ValueError("Argument 'level' cannot be NA or NULL.")
    back = coladj(-0.2) if back is None else back
    shade = _setup_shade(shade, level)
    hlines = coladj(0.0) if hlines is None else hlines
    if refline is None:
        refline = np.nan
    yi_at = yi_attributes(x)        # R: attr(yi, "ni"), attr(yi, "slab"), attr(yi, "measure")
    yi = np.asarray(x, float).copy()
    k = len(yi)
    measure_attr = measure is None and "measure" in yi_at
    measure = yi_at["measure"] if measure_attr else measure
    if slab is None and len(yi_at.get("slab", ())) == k:
        slab = yi_at["slab"]
    if yaxis in ("ni", "ninv", "sqrtni", "sqrtninv", "lni"):
        ni = yi_at.get("ni") if ni is None else ni
        if ni is not None and len(ni) != k:
            raise ValueError("Length of the 'ni' argument (%d) does not correspond to the number of outcomes (%d)."
                             % (len(ni), k))
        if ni is None:
            raise ValueError("No sample size information available.")
    if vi is None and sei is not None:
        vi = np.asarray(sei, float) ** 2
    if sei is None and vi is not None:
        sei = np.sqrt(np.asarray(vi, float))
    if yaxis in ("sei", "vi", "seinv", "vinv", "wi"):
        if vi is None:
            raise ValueError("Must specify the 'vi' or 'sei' argument.")
        if len(vi) != k:
            raise ValueError("Length of 'yi' and 'vi' (or 'sei') are not the same.")
    vi = None if vi is None else np.where(np.asarray(vi, float) < 0, 0.0, np.asarray(vi, float))
    sei = None if sei is None else np.where(np.asarray(sei, float) < 0, 0.0, np.asarray(sei, float))
    slab_ = np.arange(1, k + 1).astype(object) if slab is None else np.array(list(slab), dtype=object)
    if len(slab_) != k:
        raise ValueError("Length of the 'slab' argument (%d) does not correspond to the number of outcomes (%d)."
                         % (len(slab_), k))
    digits_given = digits
    pch_vec = pch is not None and np.size(pch) > 1
    col_vec = col is not None and np.size(col) > 1
    bg_vec = bg is not None and np.size(bg) > 1
    pch_ = np.array(_expand_len(19 if pch is None else pch, k, "number of outcomes", "pch", k), dtype=object)
    col_ = np.array(_expand_len("black" if col is None else col, k, "number of outcomes", "col", k), dtype=object)
    bg_ = np.array(_expand_len(coladj(-0.1) if bg is None else bg, k, "number of outcomes", "bg", k), dtype=object)
    ddd = dict(ddd)
    ni_ = None if ni is None else np.asarray(ni, float)
    if subset is not None:
        sb = np.asarray(subset)
        if sb.dtype != bool:
            m = np.zeros(k, bool)
            m[sb.astype(int) - 1] = True
            sb = m
        yi, slab_, pch_, col_, bg_ = (a[sb] for a in (yi, slab_, pch_, col_, bg_))
        vi = None if vi is None else vi[sb]
        sei = None if sei is None else sei[sb]
        ni_ = None if ni_ is None else ni_[sb]
        measure = None
    has_na = np.isnan(yi)
    if yaxis in ("vi", "vinv", "sei", "seinv"):
        has_na = has_na | np.isnan(vi)
    if yaxis in ("ni", "ninv", "sqrtni", "sqrtninv", "lni"):
        has_na = has_na | np.isnan(ni_)
    if has_na.any():
        nn = ~has_na
        measure = None if measure_attr else measure      # R: yi[not.na] drops the attributes
        yi, slab_, pch_, col_, bg_ = (a[nn] for a in (yi, slab_, pch_, col_, bg_))
        vi = None if vi is None else vi[nn]
        sei = None if sei is None else sei[nn]
        ni_ = None if ni_ is None else ni_[nn]
    if xlab is None:
        xlab = setlab("GEN" if measure is None else measure, "FALSE", atransf_char, 1)
    if len(yi) < 2:
        raise ValueError("Plotting terminated since k < 2.")
    weights = None
    if yaxis == "wi":
        if np.any(vi <= 0):
            raise ValueError("Cannot plot weights when there are non-positive sampling variances in the data.")
        weights = 1 / vi
        weights = weights / weights.sum() * 100
    return _funnel_core(yaxis, yi, vi, sei, ni_, weights, slab_, pch_, col_, bg_, refline, 0.0, xlab, ylab, xlim, ylim,
                        steps, at, atransf, atransf_char, targs, digits_given, level, back, shade, hlines, lty, label,
                        offset, legend, pch_vec, col_vec, bg_vec, pch if pch is not None else 19,
                        col if col is not None else "black", bg if bg is not None else coladj(-0.1), ddd, 95,
                        trace, draw, ax)


def _funnel_core(yaxis, yi, vi, sei, ni, weights, slab_, pch_, col_, bg_, refline, tau2, xlab, ylab, xlim, ylim,
                 steps, at, atransf, atransf_char, targs, digits, lvl_in, back, shade, hlines, lty, label, offset,
                 legend, pch_vec, col_vec, bg_vec, pch_raw, col_raw, bg_raw, ddd, level2_default, trace, draw, ax,
                 fill=None, pch_fill=21):
    """The common drawing part of funnel.rma() and funnel.default() (everything after the data were collected)."""
    refline2 = ddd.pop("refline2", None)
    level2 = ddd.pop("level2", None)
    lty2 = ddd.pop("lty2", 3)
    ci_res = int(ddd.pop("ci_res", 1000))
    colref = ddd.pop("colref", coladj(-0.6))
    colci = ddd.pop("colci", coladj(-0.6))
    colbox = ddd.pop("colbox", coladj(-0.6))
    at_lab_arg = ddd.pop("at_lab", None)
    # R passes 'cex' on through '...'; of the calls that receive it only points() and text() use it (size of the
    # points and of the study labels)
    cexkw = {"cex": ddd.pop("cex")} if "cex" in ddd else {}
    # R: every other argument in '...' goes on to plot(), rect(), axis(), abline(), lines(), segments(), points(),
    # polygon() and text() (not box()); each warns when it is not a graphical parameter
    gp = {_norm_key(nm): v for nm, v in ddd.items()}
    for nm in ddd:
        if _norm_key(nm) not in _R_GRAPHICAL_PARS:
            warnings.warn('"%s" is not a graphical parameter' % nm, MetaforWarning, stacklevel=3)
    if digits is None:
        digits = _DIGITS.get(yaxis, (2, 3))
    else:
        digits = digits_as_r(digits)
        if np.ndim(digits) == 0:
            digits = (digits, digits)
    digits = list(digits)
    lty = [lty, lty] if np.ndim(lty) == 0 or isinstance(lty, str) else list(lty)
    if len(lty) == 1:
        lty = lty * 2
    if ylab is None:
        ylab = _YLAB[yaxis]
    if len(np.atleast_1d(label)) != 1 and not isinstance(label, str):
        raise ValueError("Argument 'label' should be of length 1.")
    yi = np.asarray(yi, float)
    levels = None

    if ylim is None:
        if len(yi) == 0:      # e.g. rstudent() of an rma_mv model gives only missing values
            if yaxis in ("sei", "vi"):
                warnings.warn("no non-missing arguments to max; returning -Inf", MetaforWarning, stacklevel=3)
            raise ValueError("Setting 'ylim' automatically not possible (must set y-axis limits manually).")
        with np.errstate(divide="ignore"):
            ylim = {"sei": lambda: [sei.max(), 0.0], "vi": lambda: [vi.max(), 0.0],
                    "seinv": lambda: [(1 / sei).min(), (1 / sei).max()],
                    "vinv": lambda: [(1 / vi).min(), (1 / vi).max()],
                    "ni": lambda: [np.nanmin(ni), np.nanmax(ni)],
                    "ninv": lambda: [np.nanmax(1 / ni), np.nanmin(1 / ni)],
                    "sqrtni": lambda: [np.nanmin(np.sqrt(ni)), np.nanmax(np.sqrt(ni))],
                    "sqrtninv": lambda: [np.nanmax(1 / np.sqrt(ni)), np.nanmin(1 / np.sqrt(ni))],
                    "lni": lambda: [np.nanmin(np.log(ni)), np.nanmax(np.log(ni))],
                    "wi": lambda: [weights.min(), weights.max()]}[yaxis]()
        ylim = [float(v) for v in ylim]
        if any(np.isinf(ylim)):
            raise ValueError("Setting 'ylim' automatically not possible (must set y-axis limits manually).")
    else:
        ylim = [float(v) for v in ylim]
        if yaxis in ("sei", "vi", "ninv", "sqrtninv"):
            ylim = [max(ylim), min(ylim)]
        else:
            ylim = [min(ylim), max(ylim)]
        if yaxis in ("sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv", "lni", "wi") and (ylim[0] < 0 or ylim[1] < 0):
            raise ValueError("Both y-axis limits must be >= 0.")
        if yaxis in ("seinv", "vinv") and (ylim[0] <= 0 or ylim[1] <= 0):
            raise ValueError("Both y-axis limits must be > 0.")

    weight_axes = yaxis in ("sei", "vi", "seinv", "vinv")
    if weight_axes:
        levels = _levels(lvl_in)
        lvals = len(levels)
        level_min = float(levels.min())
        zc = float(stats.norm.isf(level_min / 2))
        bot = {"sei": lambda: np.sqrt(ylim[0] ** 2 + tau2), "vi": lambda: np.sqrt(ylim[0] + tau2),
               "seinv": lambda: np.sqrt(1 / ylim[0] ** 2 + tau2), "vinv": lambda: np.sqrt(1 / ylim[0] + tau2)}[yaxis]()
        x_lb_bot, x_ub_bot = refline - zc * bot, refline + zc * bot
        if xlim is None:
            xlim = [float(np.nanmin([x_lb_bot, yi.min()])), float(np.nanmax([x_ub_bot, yi.max()]))]  # R: na.rm = TRUE
            rx = xlim[1] - xlim[0]
            xlim = [xlim[0] - rx * 0.10, xlim[1] + rx * 0.10]
        else:
            xlim = sorted(float(v) for v in xlim)
    else:
        if xlim is None:
            xlim = [yi.min(), yi.max()]
            rx = xlim[1] - xlim[0]
            xlim = [xlim[0] - rx * 0.10, xlim[1] + rx * 0.10]
        else:
            xlim = sorted(float(v) for v in xlim)
    if at is not None:
        at = np.asarray(at, float)
        xlim = [min(xlim[0], np.nanmin(at)), max(xlim[1], np.nanmax(at))]

    tr = Trace() if trace is None else trace
    tr.dots = gp
    tr.plot(np.nan, np.nan, xlim=list(xlim), ylim=list(ylim), xlab=xlab, ylab=ylab, xaxt="n", yaxt="n", bty="n")
    usr = tr.usr
    tr.rect(usr[0], usr[2], usr[1], usr[3], col=back, border=NA)
    yat = rseq(ylim[0], ylim[1], steps)
    tr.axis(side=2, at=yat, labels=fmtx(yat, digits[1], drop0ifint=True))
    tr.abline(h=rseq(ylim[0], ylim[1], steps), col=hlines)
    if weight_axes:
        if yaxis in ("sei", "vi"):
            rylim = ylim[0] - ylim[1]
            ylim[0] = ylim[0] + rylim * 0.10
            ylim[1] = max(0.0, ylim[1] - rylim * 0.10)
        else:
            rylim = ylim[1] - ylim[0]
            ylim[1] = ylim[1] + rylim * 0.10
        yi_vals = rseq(ylim[0], ylim[1], ci_res)
        vi_vals = {"sei": lambda: yi_vals ** 2, "vi": lambda: yi_vals, "seinv": lambda: 1 / yi_vals ** 2,
                   "vinv": lambda: 1 / yi_vals}[yaxis]()
        for m in range(lvals - 1, -1, -1):
            zm = float(stats.norm.isf(levels[m] / 2))
            ci_left = refline - zm * np.sqrt(vi_vals + tau2)
            ci_right = refline + zm * np.sqrt(vi_vals + tau2)
            tr.polygon(np.r_[ci_left, ci_right[::-1]], np.r_[yi_vals, yi_vals[::-1]], border=NA,
                       col=shade[m] if m < len(shade) else shade[-1])
            tr.lines(ci_left, yi_vals, lty=lty[0], col=colci)
            tr.lines(ci_right, yi_vals, lty=lty[0], col=colci)
        if refline2 is not None:
            lv2 = _level(level2_default if level2 is None else level2)
            z2 = float(stats.norm.isf(lv2 / 2))
            tr.lines(refline2 - z2 * np.sqrt(vi_vals + tau2), yi_vals, lty=lty2, col=colci)
            tr.lines(refline2 + z2 * np.sqrt(vi_vals + tau2), yi_vals, lty=lty2, col=colci)
        tr.segments(refline, ylim[0], refline, ylim[1], lty=lty[1], col=colref)
        if refline2 is not None:
            tr.segments(refline2, ylim[0], refline2, ylim[1], lty=lty2, col=colref)
    else:
        tr.abline(v=refline, lty=lty[1], col=colref)
        if refline2 is not None:
            tr.abline(v=refline2, lty=lty2, col=colref)
    xvals = yi
    yvals = {"sei": lambda: sei, "vi": lambda: vi, "seinv": lambda: 1 / sei, "vinv": lambda: 1 / vi,
             "ni": lambda: ni, "ninv": lambda: 1 / ni, "sqrtni": lambda: np.sqrt(ni),
             "sqrtninv": lambda: 1 / np.sqrt(ni), "lni": lambda: np.log(ni), "wi": lambda: weights}[yaxis]()
    if fill is None:
        tr.points(x=xvals, y=yvals, pch=pch_, col=col_, bg=bg_, **cexkw)
    else:       # R: observed studies, then the imputed ones (pch.fill)
        is_filled = np.array([bool(f) for f in fill])
        observed = np.array([f is not None and not f for f in fill])      # an NA in 'fill' (None) draws no point
        tr.points(x=xvals[observed], y=yvals[observed], pch=pch_, col=col_[0], bg=bg_[0], **cexkw)
        tr.points(x=xvals[is_filled], y=yvals[is_filled], pch=pch_fill, col=col_[1], bg=bg_[1], **cexkw)
    if at is None:
        at = ax_ticks(usr[0], usr[1])
    else:
        at = at[(at > usr[0]) & (at < usr[1])]
    if at_lab_arg is None:
        if callable(atransf) and targs is not None:
            import inspect
            try:
                _np = len(inspect.signature(atransf).parameters)
            except (TypeError, ValueError):  # builtins and ufuncs: R's is.primitive()
                _np = None
            if _np == 1:
                raise ValueError("Function specified via 'atransf' does not appear to have an argument for 'targs'.")
        av = np.array([float(atransf(float(a)) if targs is None else atransf(float(a), targs)) for a in at]) \
            if callable(atransf) else at
        at_lab = fmtx(av, digits[0], drop0ifint=True)
    else:
        at_lab = at_lab_arg
    tr.axis(side=1, at=at, labels=at_lab)
    if not (isinstance(colbox, float) and np.isnan(colbox)):
        tr.box(bty="l", col=colbox)
    k = len(yi)
    if not (label is False or label is None):
        if np.isnan(refline):
            refline = float(np.nanmean(yi))
        if isinstance(label, str):
            if label == "all":
                lab = np.arange(k)
            elif label == "out":
                lab = np.arange(k) if not weight_axes else \
                    np.where(np.abs(yi - refline) / np.sqrt(vi + tau2) >= zc)[0]
            else:
                lab = np.array([], int)
        elif label is True:
            lab = np.arange(k)
        else:
            n = int(min(max(round(label), 0), k))
            lab = np.argsort(-np.abs(yi - refline), kind="stable")[:n]
        for i in lab:
            tr.text(yi[i], yvals[i], slab_[i], pos=4 if yi[i] - refline >= 0 else 2, offset=offset, **cexkw)
    if legend not in (False, None):
        lev_for_legend = levels if weight_axes else np.atleast_1d(np.asarray(lvl_in, float))
        if fill is None:
            _funnel_legend(tr, legend, lev_for_legend, shade, back, yaxis, False, [pch_raw], [col_raw], [bg_raw],
                           pch_vec, col_vec, bg_vec, colci)
        else:
            _funnel_legend(tr, legend, lev_for_legend, shade, back, yaxis, True, [pch_raw], list(col_raw),
                           list(bg_raw), pch_vec, col_vec, bg_vec, colci, pch_fill=pch_fill)
    ret = dict(x=xvals, y=yvals, slab=slab_)
    if fill is not None:
        ret["fill"] = fill
    tr.dots = None
    return finish(tr, ret, draw, ax)
