# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of addpoly(), addpoly.default(), addpoly.rma() and addpoly.predict.rma() from the R package
# 'metafor' 5.3-4 (pinned commit 0031b3e) that records every graphics primitive in R's order (plot_trace).
# Original R code Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""addpoly(): add polygons (summary estimates) to a forest plot drawn by forest_plot.forest_rma()."""

import math
import warnings
from ._warn import MetaforWarning

import numpy as np
from scipy import stats

from ._forest import (_applyolim, _psort, draw_pred_distribution, parse_predtail, preddist_cdf_bounds,
                      process_fonts, process_preddist)
from .rma_uni import _level
from .plot_common import finish, lty_ok, lty_pad, na_action_in_force, predict_any
from .forest_plot import (_MLAB, POLYLEN, apply_f, arrow_poly, current_plot, diamond, expand1, getfromenv, rpad,
                        pct_label)
from .plot_trace import NA, Trace, _norm_key, coladj, fmtx, rseq

# names that R's text(), segments(), polygon(), rect() and lines() take through ... without a warning: the
# graphical parameters of par() and the title arguments (checked in R 4.6.0)
_R_GRAPHICAL_PARS = frozenset("""adj ann ask bg bty cex cex.axis cex.lab cex.main cex.sub col col.axis col.lab col.main
col.sub crt err family fg fig fin font font.axis font.lab font.main font.sub las lend lheight ljoin lmitre lty lwd mai
mar mex mfcol mfg mfrow mgp mkh new oma omd omi pch pin plt ps pty smo srt tck tcl usr xaxp xaxs xaxt xlog xpd yaxp
yaxs yaxt ylbias ylog main sub xlab ylab vfont""".split())


def _g(obj, name, default=None):
    try:
        v = obj[name]
    except (KeyError, TypeError, AttributeError):
        v = getattr(obj, name, default)
    return default if v is None else v


def _rmax(a, b):
    return np.nan if (np.isnan(a) or np.isnan(b)) else max(a, b)


def _rmin(a, b):
    return np.nan if (np.isnan(a) or np.isnan(b)) else min(a, b)


def addpoly_default(x, vi=None, sei=None, ci_lb=None, ci_ub=None, pi_lb=None, pi_ub=None, rows=-1, level=None,
                    annotate=None, predstyle="line", predlim=None, digits=None, width=None, mlab=None, transf=None,
                    atransf=None, targs=None, efac=None, col=None, border=None, lty=None, fonts=None, cex=None,
                    constarea=False, pi_se=None, pi_dist="norm", pi_ddf=np.inf, pi_level=None, preddist=None, predtail=None,
                    trace=None, draw=True, ax=None, **ddd):
    """R: addpoly.default().  ``trace`` must be the trace of the forest plot the polygons are added to (the plot
    region, the forest settings in R's .metafor and the usr come from it).  ``pi_se``, ``pi_dist``, ``pi_ddf`` and
    ``pi_level`` stand for the attributes R attaches to pi.lb (needed by predstyle='shade' and 'dist').

    ``predstyle`` 'shade' and 'dist' draw the predictive distribution of a single estimate (normal, or t with
    ``pi_ddf`` df, scaled by ``pi_se``), also with ``transf`` (one of exp, transf_ztor, tanh, transf_ilogit, plogis,
    transf_iarcsin, transf_iprobit, pnorm, transf_iahw, transf_iabt).  ``predlim`` (length 2, plotted scale) sets
    its range, ``predtail`` (for 'dist', e.g. '<0') the cutoff whose two sides get ``col[2]`` and ``col[3]``, and
    ``preddist`` a user-supplied distribution (see _forest.process_preddist), which also supplies the PI bounds
    unless ``pi_lb`` and ``pi_ub`` are given."""
    if trace is None:
        # R draws on the open device: use the last forest plot (its trace and, when drawn, its axes)
        cur = current_plot()
        trace = None if cur is None else cur["trace"]
        if draw and ax is None and cur is not None and cur.get("ax") is not None:
            ax = cur["ax"]
            ax.cla()        # the axes are redrawn from the whole trace, the new polygons included
    if isinstance(trace, dict):     # the object that forest() returned, in place of its trace
        trace = trace.get("trace")
    if trace is None or trace.usr is None:
        raise ValueError("addpoly() needs an existing forest plot: call forest() first.")
    tr = trace
    if fonts is None:
        fonts = getfromenv("fonts")
    fnt = process_fonts(fonts, 2, tr.family)     # R: par(family=names(fonts)[1], font=fonts[1])
    tr.set_font(*fnt[0])
    ddd = dict(ddd)
    if ddd.get("cr_lb") is not None:
        pi_lb = ddd.pop("cr_lb")
    if ddd.get("cr_ub") is not None:
        pi_ub = ddd.pop("cr_ub")
    ddd.pop("cr_lb", None)
    ddd.pop("cr_ub", None)
    alim = ddd.pop("alim", None)
    alim = getfromenv("alim") if alim is None else alim
    if alim is not None:
        if len(alim) != 2:
            raise ValueError("Argument 'alim' must be of length 2.")
        if np.any(np.isnan(alim)):
            raise ValueError("Argument 'alim' cannot contain NAs.")
        alim = sorted(float(a) for a in alim)
    olim = ddd.pop("olim", None)
    olim = getfromenv("olim") if olim is None else olim
    if olim is not None:
        if len(olim) != 2:
            raise ValueError("Argument 'olim' must be of length 2.")
        olim = sorted(float(a) for a in olim)
    if level is None:
        level = getfromenv("level", 0.05)
    else:
        level = _level(level)
    pi_level = level if pi_level is None else pi_level
    if annotate is None:
        annotate = getfromenv("annotate", True)
    if digits is None:
        digits = getfromenv("digits", 2)
    if np.ndim(digits) > 0:
        digits = list(digits)[0]
    if width is None:
        width = getfromenv("width")
    if transf is None:
        transf = getfromenv("transf")
    if atransf is None:
        atransf = getfromenv("atransf")
    if callable(transf) and callable(atransf):
        raise ValueError("Use either 'transf' or 'atransf' to specify a transformation (not both).")
    if targs is None:
        targs = getfromenv("targs")
    if predstyle not in ("line", "line2", "polygon", "diamond", "bar", "shade", "dist"):
        raise ValueError("'arg' should be one of “line”, “line2”, “polygon”, “diamond”, “bar”, “shade”, “dist”")
    yi = np.atleast_1d(np.asarray(x, float)).copy()
    k = len(yi)
    pdo = None
    if preddist is not None:
        if k != 1:
            raise ValueError("Can only use 'preddist' when plotting a single estimate.")
        pdo = process_preddist(preddist, pi_level, trace=tr)
        pi_level = pdo["level"]

    if efac is None:
        efac = list(expand1(getfromenv("efac", 1), 4))
    else:
        efac = list(expand1(efac, 4))
        if predstyle in ("line", "line2"):
            if len(efac) == 2:
                efac = [efac[1], efac[1], efac[0], efac[0]]
            if len(efac) == 3:
                efac = [efac[1], efac[2], efac[0], efac[0]]
        else:
            if len(efac) == 2:
                efac = [efac[0], efac[0], efac[0], efac[1]]
            if len(efac) == 3:
                efac = [efac[2], efac[2], efac[0], efac[1]]
    efac = [np.nan if e == 0 else float(e) for e in efac]
    rowadj = ddd.pop("rowadj", None)
    if rowadj is None:
        rowadj = getfromenv("rowadj", [0.0, 0.0, 0.0])
    elif np.ndim(rowadj) == 0 or len(rowadj) == 1:
        rowadj = [float(np.ravel(rowadj)[0])] * 2
    rowadj = list(rowadj)
    annosym = ddd.pop("annosym", None)
    annosym = getfromenv("annosym") if annosym is None else annosym
    if annosym is None:
        annosym = [" [", ", ", "]", "-", " "]
    annosym = list(annosym)
    if len(annosym) == 3:
        annosym += ["-", " "]
    if len(annosym) == 4:
        annosym += [" "]
    if len(annosym) != 5:
        raise ValueError("Argument 'annosym' must be a vector of length 3 (or 4 or 5).")
    textpos_arg = ddd.pop("textpos", None)
    lcol = ddd.pop("lcol", "black")
    # R: every other argument in ... goes on to text(), segments(), polygon(), rect() and lines() (the l*() wrappers
    # only strip the names handled above), which draw as usual and warn when it is not a graphical parameter
    for nm in ("addpred", "addcred", "pi_type", "pi.type", "predtype", "preddist", "predtail"):
        ddd.pop(nm, None)
    gp = {_norm_key(nm): v for nm, v in ddd.items()}
    for nm in gp:
        if nm not in _R_GRAPHICAL_PARS:
            warnings.warn('"%s" is not a graphical parameter' % nm, MetaforWarning, stacklevel=2)
    n_before = len(tr.records)

    if k == 1:
        col2 = coladj(-0.60) if predstyle == "dist" else "black"
        col3 = coladj(-0.05) if predstyle == "shade" else coladj(-0.20)
        if col is None:
            col = ["black", col2, col3, NA]
        else:
            col = [col] if isinstance(col, str) else list(col)
            if len(col) == 1:
                col = [col[0], col2, col3, NA]
            if len(col) == 2:
                col = col + [col3, NA]
            if len(col) == 3:
                col = col + [NA]
        if border is None:
            border = ["black", "black"]
        else:
            border = [border] if isinstance(border, str) else list(border)
            if len(border) == 1:
                border = [border[0], "black"]
    else:
        if predstyle != "line":
            raise ValueError("Can only use predstyle='%s' when plotting a single polygon." % predstyle)
        if col is None:
            col = "black"
        if border is None:
            border = "black"
    if lty is None:
        lty = "dotted"
    lty = lty_pad(lty, ["solid"])

    if mlab is None:
        if predstyle == "line":
            mlab = [""] * k
        elif predstyle in ("line2", "polygon", "diamond", "bar", "shade"):
            mlab = ["", "Prediction Interval" + annosym[0] + pct_label(pi_level, digits) + "% PI" + annosym[2]]
        elif predstyle == "dist":
            mlab = ["", "Predictive Distribution" + annosym[0] + pct_label(pi_level, digits) + "% PI" + annosym[2]]
    else:
        mlab = [mlab] if isinstance(mlab, str) else list(mlab)
        if predstyle == "line":
            mlab = list(expand1(mlab, k))
            if len(mlab) != k:
                raise ValueError("Length of the 'mlab' argument (%d) does not correspond to the number of "
                                 "polygons to be plotted (%d)." % (len(mlab), k))
        elif len(mlab) == 1 and predstyle != "dist":
            mlab = mlab + ["Prediction Interval" + annosym[0] + pct_label(pi_level, digits) + "% PI" + annosym[2]]
        elif len(mlab) == 1:
            mlab = mlab + ["Predictive Distribution" + annosym[0] + pct_label(pi_level, digits) + "% PI" + annosym[2]]

    # CI bounds
    if ci_lb is not None and ci_ub is not None:
        ci_lb = np.atleast_1d(np.asarray(ci_lb, float)).copy()
        ci_ub = np.atleast_1d(np.asarray(ci_ub, float)).copy()
        if len(ci_lb) != len(ci_ub):
            raise ValueError("Length of 'ci.lb' and 'ci.ub' are not the same.")
        if len(ci_lb) != k:
            raise ValueError("Length of ('ci.lb','ci.ub') does not match the length of 'x'.")
        vi_ = np.where(np.isnan(ci_lb) | np.isnan(ci_ub), np.nan, 1.0)
    else:
        if vi is None:
            if sei is None:
                raise ValueError("Must specify either 'vi', 'sei', or ('ci.lb','ci.ub').")
            vi = np.asarray(sei, float) ** 2
        vi_ = np.atleast_1d(np.asarray(vi, float)).copy()
        if len(vi_) != k:
            raise ValueError("Length of 'vi' (or 'sei') does not match the length of 'x'.")
        crit = float(stats.norm.isf(level / 2))
        ci_lb = yi - crit * np.sqrt(vi_)
        ci_ub = yi + crit * np.sqrt(vi_)
    if pdo is not None:
        # R: with 'preddist' the bounds are its own, else (when the caller gave none) those of its cdf
        if pdo["pi_lb"] is None or pdo["pi_ub"] is None:
            cdf_lb, cdf_ub = preddist_cdf_bounds(pdo, pi_level)
        if pdo["pi_lb"] is None:
            if pi_lb is None:
                pi_lb = [cdf_lb]
        else:
            pi_lb = [pdo["pi_lb"]]
        if pdo["pi_ub"] is None:
            if pi_ub is None:
                pi_ub = [cdf_ub]
        else:
            pi_ub = [pdo["pi_ub"]]
    if pi_lb is not None and pi_ub is not None:
        pi_lb = np.atleast_1d(np.asarray(pi_lb, float)).copy()
        pi_ub = np.atleast_1d(np.asarray(pi_ub, float)).copy()
        if len(pi_lb) != len(pi_ub):
            raise ValueError("Length of 'pi.lb' and 'pi.ub' are not the same.")
        if len(pi_lb) != k:
            raise ValueError("Length of ('pi.lb', 'pi.ub') does not match the length of 'x'.")
    else:
        if predstyle != "line":
            raise ValueError("Cannot add prediction interval if 'pi.lb' and 'pi.ub' are unspecified.")
        pi_lb = np.full(k, np.nan)
        pi_ub = np.full(k, np.nan)

    # rows
    if rows is None:
        rows_ = -np.arange(1, k + 1).astype(float)
    else:
        rows_ = np.atleast_1d(np.asarray(rows, float))
        if len(rows_) == 1:
            rows_ = rows_[0] - np.arange(k)
    if predstyle == "line":
        if len(rows_) != k:
            raise ValueError("Length of the 'rows' argument (%d) does not correspond to the number of polygons "
                             "to be plotted (%d)." % (len(rows_), k))
    elif len(rows_) == 1:
        rows_ = np.r_[rows_, rows_ - 1]

    na = np.isnan(yi) | np.isnan(vi_)
    if na.any():
        if na_action_in_force() == "na.fail":     # R: stop(mstyle$stop("Missing values in results."))
            raise ValueError("Missing values in results.")
        not_na = ~na
        yi, vi_, ci_lb, ci_ub, pi_lb, pi_ub = (a[not_na] for a in (yi, vi_, ci_lb, ci_ub, pi_lb, pi_ub))
        if predstyle == "line":
            mlab = [m for m, f in zip(mlab, not_na) if f]
            rows_new = rows_.copy()
            for r in rows_[na]:
                rows_new[rows_ <= r] += 1
            rows_ = rows_new[not_na]
    k = len(yi)
    if k == 0:
        raise ValueError("Processing terminated since k = 0.")
    yi_u = yi.copy()
    if callable(transf):
        yi, ci_lb, ci_ub, pi_lb, pi_ub = (apply_f(transf, a, targs) for a in (yi, ci_lb, ci_ub, pi_lb, pi_ub))
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    pi_lb, pi_ub = _psort(pi_lb, pi_ub)
    if olim is not None:
        yi, ci_lb, ci_ub, pi_lb, pi_ub = (_applyolim(a, olim) for a in (yi, ci_lb, ci_ub, pi_lb, pi_ub))

    usr = tr.usr
    height = usr[3] - usr[2]
    cex_adj = min(1.0, 20.0 / height)
    xlim = list(usr[:2])
    if cex is None:
        cex = getfromenv("cex")
    if cex is None:
        cex = 1.0 * cex_adj
    textpos = list(xlim) if textpos_arg is None else list(textpos_arg)
    if textpos_arg is None and getfromenv("textpos") is not None:
        textpos = list(getfromenv("textpos"))
    if len(textpos) != 2:
        raise ValueError("Argument 'textpos' must be of length 2.")
    if np.isnan(textpos[0]):
        textpos[0] = xlim[0]
    if np.isnan(textpos[1]):
        textpos[1] = xlim[1]
    two_rows = predstyle in ("line2", "polygon", "diamond", "bar", "shade", "dist")

    if annotate:
        f = (lambda v: apply_f(atransf, v, targs)) if callable(atransf) else (lambda v: np.asarray(v, float))
        if two_rows:
            est, lo_, hi_ = np.r_[yi, np.nan], np.r_[ci_lb, pi_lb], np.r_[ci_ub, pi_ub]
        else:
            est, lo_, hi_ = yi, ci_lb, ci_ub
        if callable(atransf):
            est, lo_, hi_ = f(est), f(lo_), f(hi_)
            lo_, hi_ = _psort(lo_, hi_)
        txt = [list(fmtx(c, digits)) for c in (est, lo_, hi_)]
        if width is None:
            wd = [max(len(s) for s in c) for c in txt]
        else:
            wd = list(expand1(width, 3))
        txt = [rpad(c, w) for c, w in zip(txt, wd)]
        lines = [txt[0][r] + annosym[0] + txt[1][r] + annosym[1] + txt[2][r] + annosym[2] for r in range(len(txt[0]))]
        if two_rows:
            lines[1] = lines[1].replace("NA", "")
        lines = [s.replace("-", annosym[3]).replace(" ", annosym[4]) for s in lines]
        tr.set_font(*fnt[1])
        if two_rows:
            tr.text(textpos[1], np.array([rows_[0], rows_[1]]) + rowadj[1], labels=np.array(lines, dtype=object),
                    pos=2, cex=cex)
        else:
            tr.text(textpos[1], rows_ + rowadj[1], labels=np.array(lines, dtype=object), pos=2, cex=cex)
        tr.set_font(*fnt[0])

    col_ = list(expand1(col, k)) if k > 1 or isinstance(col, str) else list(col)
    if len(col_) == 1 and k > 1:
        col_ = col_ * k
    border_ = list(expand1(border, k)) if (k > 1 or isinstance(border, str)) else list(border)
    lcol_ = list(expand1(lcol, k))

    if constarea is True:
        area = (ci_ub - ci_lb) * (height / 100) * cex * efac[0]
        area = area / np.nanmin(area)
        polheight = (height / 100) * cex * efac[2] * (1 / area)
    else:
        polheight = np.full(k, (height / 100) * cex * efac[2])
    ciendheight = height / 150 * cex * efac[0]
    arrowwidth = 1.4 / 100 * cex * (xlim[1] - xlim[0])
    arrowheight = height / 150 * cex * efac[1]
    barheight = min(0.25, height / 150 * cex * efac[3])
    pipolheight = (height / 100) * cex * efac[3]

    for i in range(k):
        if predstyle in ("line", "line2"):
            tr.segments(_rmax(pi_lb[i], alim[0]), rows_[i], _rmin(pi_ub[i], alim[1]), rows_[i], lty=lty_ok(lty[0]),
                        col=lcol_[i])
            if not np.isnan(pi_lb[i]):
                if pi_lb[i] >= alim[0]:
                    tr.segments(pi_lb[i], rows_[i] - ciendheight, pi_lb[i], rows_[i] + ciendheight, lty=lty_ok(lty[1]),
                                col=lcol_[i])
                else:
                    px, py = arrow_poly("l", alim, arrowwidth, rows_[i], arrowheight)
                    tr.polygon(x=px, y=py, col=lcol_[i], border=lcol_[i])
            if not np.isnan(pi_ub[i]):
                if pi_ub[i] <= alim[1]:
                    tr.segments(pi_ub[i], rows_[i] - ciendheight, pi_ub[i], rows_[i] + ciendheight, lty=lty_ok(lty[1]),
                                col=lcol_[i])
                else:
                    px, py = arrow_poly("r", alim, arrowwidth, rows_[i], arrowheight)
                    tr.polygon(x=px, y=py, col=lcol_[i], border=lcol_[i])
        if predstyle in ("polygon", "diamond"):
            xs, ys = diamond(pi_lb[i], yi[i], pi_ub[i], rows_[1], pipolheight, alim)
            tr.polygon(x=xs, y=ys, col=col_[1], border=border_[1])
        if predstyle == "bar":
            if pi_lb[i] >= alim[0]:
                tr.rect(pi_lb[i], rows_[1] - barheight, yi[i], rows_[1] + barheight, col=col_[1], border=border_[1])
            else:
                tr.rect(alim[0] + arrowwidth, rows_[1] - barheight, yi[i], rows_[1] + barheight, col=col_[1],
                        border=border_[1])
                px, py = arrow_poly("l", alim, arrowwidth, rows_[1], barheight)
                tr.polygon(x=px, y=py, col=col_[1], border=col_[1])
            if pi_ub[i] <= alim[1]:
                tr.rect(pi_ub[i], rows_[1] - barheight, yi[i], rows_[1] + barheight, col=col_[1], border=border_[1])
            else:
                tr.rect(alim[1] - arrowwidth, rows_[1] - barheight, yi[i], rows_[1] + barheight, col=col_[1],
                        border=border_[1])
                px, py = arrow_poly("r", alim, arrowwidth, rows_[1], barheight)
                tr.polygon(x=px, y=py, col=col_[1], border=col_[1])
        if predstyle in ("shade", "dist"):
            if pdo is None and pi_se is None:
                raise ValueError("Cannot extract the SE of the prediction interval.")
            se_ = None if pi_se is None else (float(np.ravel(pi_se)[i]) if np.ndim(pi_se) else float(pi_se))
            tail0, lower_tail = parse_predtail(predtail, yi_u[i]) if predstyle == "dist" else (np.nan, False)
            draw_pred_distribution(tr, predstyle, rows_[1], rows_[1] - 0.5, yi_u[i], se_, pi_dist, pi_ddf, pdo,
                                   predlim, tail0, lower_tail, pi_level, transf, alim, olim, col_, border_, barheight,
                                   efac[3], pi_lb[i], pi_ub[i])
        xs, ys = diamond(ci_lb[i], yi[i], ci_ub[i], rows_[i], polheight[i], alim)
        tr.polygon(x=xs, y=ys, col=col_[i] if i < len(col_) else col_[0],
                   border=border_[i] if i < len(border_) else border_[0])
        if mlab is not None:
            tr.text(textpos[0], rows_[i] + rowadj[0], mlab[i], pos=4, cex=cex)
            if two_rows:
                tr.text(textpos[0], rows_[1] + rowadj[0], mlab[1], pos=4, cex=cex)
    if gp:
        for rec in tr.records[n_before:]:
            for nm, v in gp.items():
                rec["args"].setdefault(nm, v)
    return finish(tr, {}, draw, ax)


def addpoly_rma(x, row=-2, level=None, annotate=None, addpred=False, predstyle=None, predlim=None, digits=None,
                width=None, mlab=None, transf=None, atransf=None, targs=None, efac=None, col=None, border=None,
                lty=None, fonts=None, cex=None, trace=None, draw=True, ax=None, **ddd):
    """R: addpoly.rma() (an intercept-only model)."""
    if not x.int_only:
        raise ValueError("Fitted model should not contain moderators.")
    if predstyle is None:
        predstyle = "line"
    else:
        addpred = True
    if ddd.get("addcred") is not None:
        addpred = ddd.pop("addcred")
    ddd.pop("addcred", None)
    lvl = _level(x.level if level is None else level)
    ptype = ddd.pop("predtype", ddd.pop("pi_type", None))
    pr = predict_any(x, lvl, "default" if ptype is None else ptype)
    ci_lb, ci_ub = np.ravel(pr["ci_lb"]), np.ravel(pr["ci_ub"])
    extra = {}
    if addpred and (_g(pr, "pi_lb") is None or _g(pr, "pi_ub") is None):
        # R: rma.mh / rma.peto have no prediction interval; warning("Could not extract prediction interval bounds.") and no PI drawn
        warnings.warn("Could not extract prediction interval bounds.", MetaforWarning)
        pi_lb = pi_ub = None      # R: NULL, so addpoly.default() stops for predstyle 'shade' / 'dist' and draws no PI for 'line'
    elif addpred:
        pi_lb, pi_ub = np.ravel(pr["pi_lb"]), np.ravel(pr["pi_ub"])
        extra = dict(pi_se=_g(pr, "pi_se"), pi_dist=_g(pr, "pi_dist", "norm"),
                     pi_ddf=_g(pr, "pi_ddf", np.inf), pi_level=lvl)
    else:
        pi_lb = pi_ub = np.array([np.nan])
    if mlab is None:
        mlab = _MLAB.get(x.method, "Random-Effects Model")
    return addpoly_default(np.ravel(x.beta), ci_lb=ci_lb, ci_ub=ci_ub, pi_lb=pi_lb, pi_ub=pi_ub, rows=row,
                           level=lvl,
                           annotate=annotate, predstyle=predstyle, predlim=predlim, digits=digits, width=width,
                           mlab=mlab, transf=transf, atransf=atransf, targs=targs, efac=efac, col=col,
                           border=border, lty=lty, fonts=fonts, cex=cex, trace=trace, draw=draw, ax=ax,
                           **extra, **ddd)


def addpoly_predict_rma(x, rows=-2, annotate=None, addpred=False, predstyle=None, predlim=None, digits=None,
                        width=None, mlab=None, transf=None, atransf=None, targs=None, efac=None, col=None,
                        border=None, lty=None, fonts=None, cex=None, constarea=False, trace=None, draw=True,
                        ax=None, **ddd):
    """R: addpoly.predict.rma() (the result of predict())."""
    if _g(x, "pred_type") == "scale":
        raise ValueError("Cannot add polygons based on predicted scale values.")
    if predstyle is None:
        predstyle = "line"
    else:
        addpred = True
    extra = {}
    if addpred and (_g(x, "pi_lb") is None or _g(x, "pi_ub") is None):
        warnings.warn("Could not extract prediction interval bounds.", MetaforWarning)   # R: no pi.lb / pi.ub (rma.mh, rma.peto, FE): NULL
        pi_lb = pi_ub = None
    elif addpred:
        pi_lb, pi_ub = np.ravel(x["pi_lb"]), np.ravel(x["pi_ub"])
        extra = dict(pi_se=_g(x, "pi_se"), pi_dist=_g(x, "pi_dist", "norm"), pi_ddf=_g(x, "pi_ddf", np.inf))
        lvl = getattr(x, "attr_level", None)   # R: attr(pi.lb, "level"), set by predict()
        if lvl is None:
            lvl = _g(x, "level")
        if lvl is not None:
            extra["pi_level"] = lvl if getattr(x, "attr_level", None) is not None else _level(lvl)
    else:
        pi_lb = pi_ub = np.full(len(np.ravel(x["pred"])), np.nan)
    return addpoly_default(np.ravel(x["pred"]), ci_lb=np.ravel(x["ci_lb"]), ci_ub=np.ravel(x["ci_ub"]), pi_lb=pi_lb,
                           pi_ub=pi_ub, rows=rows, annotate=annotate, predstyle=predstyle, predlim=predlim,
                           digits=digits, width=width, mlab=mlab, transf=transf, atransf=atransf, targs=targs,
                           efac=efac, col=col, border=border, lty=lty, fonts=fonts, cex=cex, constarea=constarea,
                           trace=trace, draw=draw, ax=ax, **extra, **ddd)


def addpoly(x, *args, **kw):
    """R: addpoly() generic: dispatches on the class of ``x`` (an rma fit, a predict() result, or numbers).

    The methods draw summary polygons on the open forest plot.  ``predstyle`` is one of 'line', 'line2', 'polygon',
    'diamond', 'bar', 'shade' or 'dist'; 'shade' and 'dist' (one polygon only) draw the predictive distribution and
    accept ``transf``, ``predlim``, ``predtail`` and ``preddist`` as described in addpoly_default().  ``constarea``
    (R: ``constarea=TRUE``) gives the polygons the same area; ``fonts`` sets the font family (and, as a dict
    ``{family: face}``, the face) of the labels and of the annotations and defaults to the fonts of the forest plot
    (see _forest.process_fonts)."""
    if hasattr(x, "int_only") and hasattr(x, "method"):
        return addpoly_rma(x, *args, **kw)
    if not isinstance(x, (list, tuple, np.ndarray, float, int)) and _g(x, "pred") is not None \
            and _g(x, "ci_lb") is not None:
        return addpoly_predict_rma(x, *args, **kw)
    return addpoly_default(x, *args, **kw)
