# SPDX-License-Identifier: GPL-2.0-or-later
#
# Matplotlib replay of the primitive traces recorded by plot_trace, for the Python version of the plot
# functions of the R package 'metafor' 5.3-4 (pinned commit 0031b3e).  The drawing conventions
# (pch, lty, cex, text pos/adj, axes, par("usr")) follow R's base graphics; it is a faithful
# re-drawing, not a pixel copy.
"""Replay a :class:`metafor.plot_trace.Trace` on matplotlib."""

import re

import numpy as np

from .plot_trace import NA

_LTY = {"solid": "-", "dashed": (0, (4, 4)), "dotted": (0, (1, 3)), "dotdash": (0, (1, 3, 4, 3)),
        "longdash": (0, (7, 3)), "twodash": (0, (2, 2, 6, 2)), "blank": "None",
        0: "None", 1: "-", 2: (0, (4, 4)), 3: (0, (1, 3)), 4: (0, (1, 3, 4, 3)), 5: (0, (7, 3)), 6: (0, (2, 2, 6, 2))}

_PCH = {0: ("s", False), 1: ("o", False), 2: ("^", False), 3: ("P", False), 4: ("X", False), 5: ("D", False),
        6: ("v", False), 15: ("s", True), 16: ("o", True), 17: ("^", True), 18: ("D", True), 19: ("o", True),
        20: ("o", True), 21: ("o", "bg"), 22: ("s", "bg"), 23: ("D", "bg"), 24: ("^", "bg"), 25: ("v", "bg")}

_POS = {1: ("center", "top", (0, -1)), 2: ("right", "center", (-1, 0)), 3: ("center", "bottom", (0, 1)),
        4: ("left", "center", (1, 0))}

_LEGLOC = {"topleft": "upper left", "topright": "upper right", "bottomleft": "lower left",
           "bottomright": "lower right", "top": "upper center", "bottom": "lower center", "left": "center left",
           "right": "center right", "center": "center"}


def _is_na(v):
    if v is NA or v is None:
        return True
    if isinstance(v, float) and np.isnan(v):
        return True
    return False


def _color(c):
    """R colour -> matplotlib colour ('none' for NA / transparent)."""
    if _is_na(c):
        return "none"
    if isinstance(c, str):
        if c == "transparent":
            return "none"
        m = re.fullmatch(r"gr[ae]y(\d+)", c)
        if m:
            g = int(m.group(1)) / 100.0
            return (g, g, g)
        return c
    return c


def _vec(v, n=None):
    """Value -> list (a scalar is recycled to n when n is given)."""
    if v is None:
        return None
    if isinstance(v, (str, bytes)) or np.ndim(v) == 0:
        v = [v]
    v = list(np.asarray(v, dtype=object).ravel()) if not isinstance(v, list) else v
    if n is not None and len(v) == 1:
        v = v * n
    return v


def _num(v):
    return np.array([np.nan if _is_na(x) else float(x) for x in _vec(v)], dtype=float)


def _split_args(t):
    """Top-level comma split of an R argument list (quotes and parentheses respected)."""
    out, depth, cur, q = [], 0, "", None
    for ch in t:
        if q:
            cur += ch
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
            cur += ch
        elif ch == "(":
            depth += 1
            cur += ch
        elif ch == ")":
            depth -= 1
            cur += ch
        elif ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    out.append(cur.strip())
    return out


def _math(t):
    t = re.sub(r",\s*\.\.\.\s*$", "", t)
    t = t.replace(" == ", " = ")
    for _ in range(3):
        t = re.sub(r"frac\(((?:[^(),]|\([^()]*\))*),\s*((?:[^(),]|\([^()]*\))*)\)", r"\\frac{\1}{\2}", t)
    for _ in range(3):
        t = re.sub(r"sqrt\(((?:[^()]|\([^()]*\))*)\)", r"\\sqrt{\1}", t)
    t = re.sub(r"hat\(([^()]*)\)", r"\\hat{\1}", t)
    t = re.sub(r"\b(tau|mu|theta|Phi|phi|sigma|rho|gamma)\b", r"\\\1", t)
    t = re.sub(r"(\w)\[(\w+)\]", r"\1_{\2}", t)
    return t.replace("*", " ")


_BQUOTE = re.compile(r'^(?:"[^"~]*" ~ [^"~]+|[^"~]+ ~ "[^"~]*")$')


def _expr_to_tex(s):
    """Best-effort conversion of a deparsed R expression() to mathtext; plain text if it fails."""
    if isinstance(s, str) and _BQUOTE.match(s):
        # a deparsed bquote() call, e.g. "Profile Plot for" ~ sigma[1]^2 (text and symbols joined by spaces)
        try:
            out = " ".join(a[1:-1] if a.startswith('"') else "$" + _math(a) + "$" for a in s.split(" ~ "))
            from matplotlib import mathtext
            mathtext.MathTextParser("path").parse(out)
            return out
        except Exception:
            return s.replace('"', "").replace(" ~ ", " ")
    if not (isinstance(s, str) and s.startswith("expression(")):
        return s
    t = s[len("expression("):-1]
    try:
        if t.startswith("paste(") and t.endswith(")"):
            parts = []
            for a in _split_args(t[len("paste("):-1]):
                if len(a) >= 2 and a[0] in "\"'" and a[-1] == a[0]:
                    parts.append(a[1:-1])
                else:
                    parts.append("$" + _math(a) + "$")
            out = "".join(parts)
        elif len(t) >= 2 and t[0] == '"' and t[-1] == '"':
            out = t[1:-1]
        else:
            out = "$" + _math(t) + "$"
        from matplotlib import mathtext
        mathtext.MathTextParser("path").parse(out)
        return out
    except Exception:
        return re.sub(r"[$\\{}]", "", t)


def _label(s):
    if _is_na(s):
        return ""
    if isinstance(s, (float, np.floating)):
        return ("%g" % s)
    return _expr_to_tex(str(s))


_FAMILY = {"sans": "sans-serif", "helvetica": "sans-serif", "serif": "serif", "times": "serif", "mono": "monospace",
           "courier": "monospace"}


def _fontkw(r):
    """matplotlib text properties for a text-like record: R's par(family=, font=) at the time of the call (the
    record's "par") and the font= argument of text()/mtext(), which overrides the face (1 plain, 2 bold, 3 italic,
    4 bold italic)."""
    par = r.get("par") or {}
    kw = {}
    fam = str(par.get("family", ""))
    if fam:
        kw["family"] = _FAMILY.get(fam.lower(), fam)
    face = r["args"].get("font")
    if face is None or _is_na(face) or np.ndim(face) != 0:
        face = par.get("font", 1)
    face = int(face)
    if face in (2, 4):
        kw["fontweight"] = "bold"
    if face in (3, 4):
        kw["fontstyle"] = "italic"
    return kw


def _markers(ax, x, y, pch, cex, col, bg):
    n = len(x)
    pch = _vec(pch if pch is not None else 1, n)
    cex = _vec(cex if cex is not None else 1, n)
    col = _vec(col if col is not None else "black", n)
    bg = _vec(bg if bg is not None else "none", n)
    # R's points() recycles pch, cex, col and bg of any length over the points (radial(pch=1:3) with 13 studies)
    pch, cex, col, bg = ([v[i % len(v)] for i in range(n)] for v in (pch, cex, col, bg))
    for i in range(n):
        if np.isnan(x[i]) or np.isnan(y[i]) or _is_na(pch[i]):
            continue
        mk, fill = _PCH.get(int(pch[i]), ("o", False))
        c = _color(col[i])
        face = c if fill is True else (_color(bg[i]) if fill == "bg" else "none")
        size = (6.0 * (1.0 if _is_na(cex[i]) else float(cex[i])))
        ax.plot([x[i]], [y[i]], linestyle="None", marker=mk, markersize=size, markerfacecolor=face,
                markeredgecolor=c, markeredgewidth=0.8)


def _typed(ax, r, default):
    """Draw the x / y values of a plot(), points() or lines() record the way its ``type`` says (R: plot.xy()):
    "p" symbols, "l" a line, "o" and "b" a line with the symbols on it, "c" the line alone, "h" vertical lines from
    zero, "s" / "S" steps (horizontal first / vertical first), "n" nothing.  ``default`` is the type of the R
    function when none is given ("p" for plot() and points(), "l" for lines())."""
    a = r["args"]
    g = a.get
    typ = g("type") if isinstance(g("type"), str) else default
    if typ == "n" or g("x") is None or g("y") is None:
        return
    x, y = np.atleast_1d(_num(g("x"))), np.atleast_1d(_num(g("y")))
    if np.all(np.isnan(x)) or np.all(np.isnan(y)):
        return
    col = g("col", "black")
    lwd = g("lwd", 1)
    lkw = dict(color=_color(_vec(col)[0]), linestyle=_LTY.get(g("lty", "solid"), "-"),
               linewidth=0.75 * float(1 if _is_na(lwd) or np.ndim(lwd) else lwd), clip_on=not r.get("xpd", False))
    if typ in ("l", "o", "b", "c"):
        ax.plot(x, y, **lkw)
    elif typ in ("s", "S"):
        ax.plot(x, y, drawstyle="steps-post" if typ == "s" else "steps-pre", **lkw)
    elif typ == "h":
        ax.vlines(x, 0, y, colors=lkw["color"], linestyles=lkw["linestyle"], linewidth=lkw["linewidth"])
    if typ in ("p", "o", "b"):
        _markers(ax, x, y, g("pch", 1), g("cex", 1), col, g("bg", "none"))


def _slots_for_group(plt, spec, figsize):
    nr, nc = spec
    h = figsize[1] * max(1, nr * 0.8) if nr <= 2 else 2.6 * nr
    # constrained layout: the gaps between panels are measured from the titles, axis labels and tick labels at
    # draw time, so no x label runs into the title of the panel below, also when the figure is resized afterwards
    # (fixed hspace / wspace fractions did both)
    fig, axs = plt.subplots(nr, nc, figsize=(figsize[0] * max(1, nc * 0.8), h), squeeze=False, layout="constrained")
    fig.get_layout_engine().set(h_pad=0.06, w_pad=0.06, hspace=0.04, wspace=0.04)
    return fig, list(axs.ravel())


def _slots_for_layout(plt, a, figsize):
    """R: layout(mat, widths, heights); ``mat`` is recorded flattened column-major (as R's trace does), the
    dimensions follow from the lengths of widths / heights.  Panel 2 of a 2 x 2 layout is left to plot.new()."""
    mat = np.atleast_1d(np.asarray(a["mat"], int))
    widths, heights = a.get("widths"), a.get("heights")
    nc = 1 if widths is None else len(np.atleast_1d(widths))
    nr = 1 if heights is None else len(np.atleast_1d(heights))
    m = mat.reshape((nr, nc), order="F")
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(nr, nc, width_ratios=None if widths is None else list(np.atleast_1d(widths)),
                          height_ratios=None if heights is None else list(np.atleast_1d(heights)),
                          hspace=0.05, wspace=0.05)
    order = list(range(1, int(m.max()) + 1))
    if len(order) == 4:      # xhist and yhist: plot.new() takes the empty panel 2
        order = [1, 3, 4]
    slots = []
    for pnum in order:
        rr, cc = np.where(m == pnum)
        slots.append(fig.add_subplot(gs[rr.min():rr.max() + 1, cc.min():cc.max() + 1]))
    return fig, slots


def _pretty_in(lo, hi, n=5):
    """R's pretty(c(lo, hi), n) restricted to [lo, hi] (the ticks axis() draws by default; linear scale only).

    Graphics use GEPretty, i.e. R_pretty with high.u.bias h = 0.8 and u5.bias h5 = 1.7."""
    if not (np.isfinite(lo) and np.isfinite(hi)) or hi <= lo:
        return np.array([])
    cell = (hi - lo) / n
    base = 10.0 ** np.floor(np.log10(cell))
    unit = base
    if 2 * base - cell < 0.8 * (cell - unit):
        unit = 2 * base
        if 5 * base - cell < 1.7 * (cell - unit):
            unit = 5 * base
            if 10 * base - cell < 0.8 * (cell - unit):
                unit = 10 * base
    k0, k1 = int(np.ceil(lo / unit - 1e-9)), int(np.floor(hi / unit + 1e-9))
    return np.round(np.arange(k0, k1 + 1) * unit, 12)


def _log_ticks(ax, lo, hi):
    """y axis on a log scale spanning less than one decade: R puts pretty() ticks, labelled 1.0, 1.5, ..."""
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter, NullLocator
    if hi / lo >= 10:
        return
    at = _pretty_in(lo, hi)
    if len(at) == 0:
        return
    dec = max(0, max(len(("%.6g" % v).partition(".")[2]) for v in at))
    ax.yaxis.set_major_locator(FixedLocator(at))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "%.*f" % (dec, v)))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_minor_formatter(NullFormatter())


def render(trace, ax=None, figsize=(6.4, 6.4)):
    """Replay ``trace`` (a Trace or a list of records) on matplotlib; returns (fig, ax) of the first panel.

    Multi-panel traces: ``trace.groups`` ([(first record index, (nrow, ncol)), ...], R's par(mfrow=)) and
    layout() records start a figure whose panels the following plot() calls fill in order (all figures are in
    ``fig.plot_figs``).  Primitives not drawn: hist/density (their rect()/lines() are), contour/image/curve/symbols/
    lowess (later rounds add them).
    """
    import matplotlib
    import matplotlib.pyplot as plt
    groups = list(getattr(trace, "groups", None) or [])
    multi = ax is None and (len(groups) > 0 or any(r["fn"] == "layout" and np.size(r["args"].get("mat", 1)) > 1
                                                    for r in (trace.records if hasattr(trace, "records")
                                                              else trace)))
    figs, slots, slot_i = [], [], 0
    if ax is None and not multi:
        rr = trace.records if hasattr(trace, "records") else trace
        wide = any(r["fn"] == "text" and r["args"].get("pos") == 2 and np.ndim(r["args"].get("labels", 0)) > 0
                   for r in rr)      # forest: a right-aligned text column with one entry per row
        if wide and tuple(figsize) == (6.4, 6.4):
            figsize = (9.0, 6.4)           # R's 700 x 500 device is relatively wider: keep text clear of the CI lines
        fig, ax = plt.subplots(figsize=figsize)
        if wide:
            fig.subplots_adjust(bottom=0.17, top=0.95)
        # room below the axis for the margin text (points: see mtext, side 1), also when the figure is not high
        need = [float(r["args"].get("line") or 0) * 10 + 20
                + (1 + str(_label(r["args"].get("text"))).count("\n")) * 14 * float(np.max(r["args"].get("cex") or 1))
                for r in rr if r["fn"] == "mtext" and int(r["args"].get("side", 3)) == 1
                and str(_label(r["args"].get("text"))).strip()]
        if need and max(need) / (figsize[1] * 72) > fig.subplotpars.bottom:
            fig.subplots_adjust(bottom=min(max(need) / (figsize[1] * 72), 0.6))
        figs.append(fig)
    elif ax is not None:
        fig = ax.figure
    else:
        fig = None
    recs = trace.records if hasattr(trace, "records") else trace
    gstart = {st: spec for st, spec in groups}
    if any(r.get("xpd") for r in recs) and not multi:   # drawing outside the plot region (radial arcs): leave room
        ml = [float(r["args"].get("line", 0)) for r in recs
              if r["fn"] == "mtext" and int(r["args"].get("side", 3)) == 2 and r["args"].get("las") == 1]
        left = 0.2 if not ml else min(0.45, (max(ml) * 14.4 + 70) / (figsize[0] * 72))   # R: 1 margin line = 14.4 pt
        fig.subplots_adjust(left=left, right=0.8)
    if ax is not None:
        ax.set_axisbelow(False)
    pending_grid = None
    first_ax = ax
    for ri, r in enumerate(recs):
        fn, a = r["fn"], r["args"]
        g = a.get
        if multi and ri in gstart:
            f_, slots = _slots_for_group(plt, gstart[ri], figsize)
            figs.append(f_)
            slot_i = 0
        if fn == "layout":
            if multi and np.size(a.get("mat", 1)) > 1:
                f_, slots = _slots_for_layout(plt, a, figsize)
                figs.append(f_)
                slot_i = 0
            continue
        if fn in ("hist", "density"):
            continue
        if fn == "qqnorm" and a.get("plot.it") is False:     # qqnorm(..., plot.it = FALSE): computation only
            continue
        if multi and fn in ("plot", "qqnorm"):
            ax = slots[min(slot_i, len(slots) - 1)]
            ax.set_axisbelow(False)
            slot_i += 1
            if first_ax is None:
                first_ax = ax
        if ax is None:      # records before the first plot() of a multi-panel trace
            continue
        if fn == "plot" or fn == "qqnorm":
            usr = r.get("usr")
            if fn == "qqnorm":
                x, y = r["ret"]["x"], r["ret"]["y"]
                _markers(ax, x, y, g("pch", 1), g("cex", 1), g("col", "black"), g("bg", "none"))
                ax.set_xlabel("Theoretical Quantiles")
                ax.set_ylabel("Sample Quantiles")
            if usr is not None:
                ax._plot_usr = [float(u) for u in usr]
                lg = g("log") or ""
                if "y" in lg:
                    ax.set_yscale("log")
                    ax.set_ylim(10 ** usr[2], 10 ** usr[3])
                else:
                    ax.set_ylim(usr[2], usr[3])
                if "x" in lg:
                    ax.set_xscale("log")
                    ax.set_xlim(10 ** usr[0], 10 ** usr[1])
                else:
                    ax.set_xlim(usr[0], usr[1])
                ax.set_autoscale_on(False)
            if fn == "plot":
                _typed(ax, r, "p")
            if fn == "qqnorm" and g("main") is None:
                ax.set_title("Normal Q-Q Plot", fontsize=12, fontweight="bold")      # R's qqnorm default
            if g("main") and not _is_na(g("main")):
                m_ = g("main")      # R: font.main = 2 (bold), but a plotmath expression is drawn in the plain face
                is_expr = isinstance(m_, str) and (m_.startswith("expression(") or bool(_BQUOTE.match(m_)))
                ax.set_title(_label(m_), fontsize=12, fontweight="normal" if is_expr else "bold")
            if fn == "plot":
                if g("xlab") is not None:
                    ax.set_xlabel(_label(g("xlab")))
                if g("ylab") is not None:
                    ax.set_ylabel(_label(g("ylab")))
                if g("xaxt") == "n":
                    ax.set_xticks([])
                elif usr is not None and "x" not in (g("log") or ""):
                    ax.set_xticks(_pretty_in(usr[0], usr[1]))      # R's default axis: pretty() ticks
                if g("yaxt") == "n":
                    ax.set_yticks([])
                elif usr is not None and "y" not in (g("log") or ""):
                    ax.set_yticks(_pretty_in(usr[2], usr[3]))
                if usr is not None and "y" in (g("log") or "") and g("yaxt") != "n":
                    _log_ticks(ax, 10 ** usr[2], 10 ** usr[3])
            bty = g("bty", "o")
            for side, sp in ax.spines.items():
                sp.set_visible(True)
            if bty == "n":
                for sp in ax.spines.values():
                    sp.set_visible(False)
            elif bty == "l":
                ax.spines["top"].set_visible(False)
                ax.spines["right"].set_visible(False)
        elif fn == "polygon":
            x, y = _num(g("x")), _num(g("y"))
            ax.fill(x, y, facecolor=_color(g("col", "none")), edgecolor=_color(g("border", "black")),
                    linewidth=0.8, clip_on=True)
        elif fn == "lines":
            _typed(ax, r, "l")
        elif fn == "segments":
            x0, y0, x1, y1 = (np.atleast_1d(_num(g(k))) for k in ("x0", "y0", "x1", "y1"))
            n = max(len(x0), len(y0), len(x1), len(y1))
            x0, y0, x1, y1 = (np.resize(v, n) for v in (x0, y0, x1, y1))
            segcol = _vec(g("col", "black"))
            for i in range(n):
                ax.plot([x0[i], x1[i]], [y0[i], y1[i]], color=_color(segcol[i % len(segcol)]),
                        linestyle=_LTY.get(g("lty", "solid"), "-"), linewidth=0.75 * float(g("lwd", 1)),
                        clip_on=not r.get("xpd", False))
        elif fn == "points":
            _typed(ax, r, "p")
        elif fn == "text":
            x, y = np.atleast_1d(_num(g("x"))), np.atleast_1d(_num(g("y")))
            n = max(len(x), len(y))
            x, y = np.resize(x, n), np.resize(y, n)
            if g("labels") is None:
                continue
            labs = _vec(g("labels"), n)
            cex = _vec(g("cex", 1), n)
            pos = g("pos")
            off = float(g("offset", 0.5))
            fkw = _fontkw(r)
            for i in range(n):
                if np.isnan(x[i]) or np.isnan(y[i]):
                    continue
                fs = 10 * float(cex[i]) * (0.72 if multi else 1)     # R's mfrow shrinks text (cex 0.83 or 0.66)
                if pos is not None:
                    ha, va, d = _POS[int(pos) if np.ndim(pos) == 0 else int(np.atleast_1d(pos)[i])]
                    ax.annotate(_label(labs[i]), (x[i], y[i]), xytext=(d[0] * off * fs * 0.6, d[1] * off * fs * 0.6),
                                textcoords="offset points", ha=ha, va=va, fontsize=fs, clip_on=False,
                                annotation_clip=False, **fkw)
                else:
                    ax.text(x[i], y[i], _label(labs[i]), ha="center", va="center", fontsize=fs, clip_on=False,
                            **fkw)
        elif fn == "abline":
            if g("h") is not None:
                for h in np.atleast_1d(_num(g("h"))):
                    if not np.isnan(h):
                        ax.axhline(h, color=_color(g("col", "black")), linestyle=_LTY.get(g("lty", "solid"), "-"),
                                   linewidth=0.75 * float(g("lwd", 1)))
            if g("v") is not None:
                for v in np.atleast_1d(_num(g("v"))):
                    if not np.isnan(v):
                        ax.axvline(v, color=_color(g("col", "black")), linestyle=_LTY.get(g("lty", "solid"), "-"),
                                   linewidth=0.75 * float(g("lwd", 1)))
            if g("a") is not None:
                xl = np.array(ax.get_xlim())
                ax.plot(xl, float(g("a")) + float(g("b", 1)) * xl, color=_color(g("col", "black")),
                        linestyle=_LTY.get(g("lty", "solid"), "-"), linewidth=0.75 * float(g("lwd", 1)),
                        scalex=False, scaley=False)
        elif fn == "axis":
            side = int(g("side", 1))
            at = g("at")
            labels = g("labels")
            usr_ax = getattr(ax, "_plot_usr", None)
            if at is None:     # R's default: pretty() ticks inside the plot region
                if usr_ax is None or (ax.get_xscale() if side in (1, 3) else ax.get_yscale()) == "log":
                    continue
                lo, hi = (usr_ax[0], usr_ax[1]) if side in (1, 3) else (usr_ax[2], usr_ax[3])
                at = _pretty_in(lo, hi)
                if len(at) == 0:
                    continue
            at = np.atleast_1d(_num(at))
            if labels is None:
                labs = ["%g" % v for v in at]
            else:
                labs = ["" if _is_na(v) else _label(v) for v in _vec(labels, len(at))]
            acc = ax.__dict__.setdefault("_plot_ticks", {}).setdefault(side, {})
            for v, lab in zip(at, labs):
                if lab != "" or float(v) not in acc:
                    acc[float(v)] = lab
            ks = sorted(acc)
            if side in (1, 3):
                ax.set_xticks(ks)
                ax.set_xticklabels([acc[k] for k in ks], **_fontkw(r))
            else:
                ax.set_yticks(ks)
                ax.set_yticklabels([acc[k] for k in ks], **_fontkw(r))
            cax = g("cex.axis")      # R: axis(cex.axis=) scales the tick labels like cex scales text() (10 pt at 1)
            if cax is not None and not _is_na(cax) and np.ndim(cax) == 0:
                ax.tick_params(axis="x" if side in (1, 3) else "y", labelsize=10 * float(cax))
            sp = ax.spines[{1: "bottom", 2: "left", 3: "top", 4: "right"}[side]]
            if not sp.get_visible() or getattr(sp, "_plot_axis", False):   # bty = "n": R draws only the axis segment
                sp.set_visible(True)
                sp.set_bounds(min(ks), max(ks))
                sp._plot_axis = True
        elif fn == "mtext":
            side = int(g("side", 3))
            line = float(g("line", 0))
            txt = _label(g("text"))
            adj = g("adj")
            at = g("at")
            fkw = _fontkw(r)
            if side == 2 and g("las") == 1 and adj == 0:
                ax.annotate(txt, xy=(0, 0.0 if at is None else at), xycoords=("axes fraction", "data"),
                            xytext=(-line * (10 if multi else 14.4), 0), textcoords="offset points", ha="left",
                            va="center",
                            fontsize=10 * float(g("cex", 1)), annotation_clip=False, **fkw)
            elif side == 2:
                ax.annotate(txt, xy=(0, 0.5), xycoords="axes fraction", xytext=(-line * 10, 0),
                            textcoords="offset points", ha="right", va="center", fontsize=10 * float(g("cex", 1)),
                            annotation_clip=False, **fkw)
            elif side == 1 and at is not None and not _is_na(at) and np.ndim(at) == 0:
                ax.annotate(txt, xy=(float(at), 0), xycoords=("data", "axes fraction"), xytext=(0, -line * (9 if multi else 10) - (0 if multi else 20)),
                            textcoords="offset points", ha="center", va="top", fontsize=10 * float(g("cex", 1)),
                            annotation_clip=False, **fkw)
            elif side == 1:
                ax.annotate(txt, xy=(0.5, 0), xycoords="axes fraction", xytext=(0, -line * 10 - 20),
                            textcoords="offset points", ha="center", va="top", fontsize=10 * float(g("cex", 1)),
                            annotation_clip=False, **fkw)
            elif side == 3:
                ax.annotate(txt, xy=(0.5, 1), xycoords="axes fraction", xytext=(0, line * 10 + 4),
                            textcoords="offset points", ha="center", va="bottom", fontsize=10 * float(g("cex", 1)),
                            annotation_clip=False, **fkw)
            else:
                ax.annotate(txt, xy=(1, 0.5), xycoords="axes fraction", xytext=(line * 10 + 4, 0),
                            textcoords="offset points", ha="left", va="center", fontsize=10 * float(g("cex", 1)),
                            annotation_clip=False, **fkw)
        elif fn == "box":
            for sp in ax.spines.values():
                sp.set_visible(True)
            if g("bty") == "l":
                ax.spines["top"].set_visible(False)
                ax.spines["right"].set_visible(False)
        elif fn == "grid":
            ax.grid(True, color=_color(g("col", "lightgray")), linewidth=0.5, linestyle=":")
            ax.set_axisbelow(True)
        elif fn == "rect":
            xl, yb, xr, yt = (np.atleast_1d(_num(g(k))) for k in ("xleft", "ybottom", "xright", "ytop"))
            n = max(len(xl), len(yb), len(xr), len(yt))
            xl, yb, xr, yt = (np.resize(v, n) for v in (xl, yb, xr, yt))
            fcol = _vec(g("col", "none"))
            bcol = _vec(g("border", "black"))
            from matplotlib.patches import Rectangle
            for i in range(n):
                ax.add_patch(Rectangle((xl[i], yb[i]), xr[i] - xl[i], yt[i] - yb[i],
                                       facecolor=_color(fcol[i % len(fcol)]), edgecolor=_color(bcol[i % len(bcol)]),
                                       linewidth=0.5))
        elif fn == "arrows":
            ax.annotate("", xy=(float(g("x1")), float(g("y1"))), xytext=(float(g("x0")), float(g("y0"))),
                        arrowprops=dict(arrowstyle="->"))
        elif fn == "rug":
            x = np.atleast_1d(_num(g("x")))
            lo, hi = ax.get_ylim()
            for v in x:
                ax.plot([v, v], [lo, lo + 0.03 * (hi - lo)], color=_color(g("col", "black")), linewidth=0.5)
        elif fn == "title":
            if g("main"):
                ax.set_title(_label(g("main")))
            if g("xlab"):
                ax.set_xlabel(_label(g("xlab")))
            if g("ylab"):
                ax.set_ylabel(_label(g("ylab")))
        elif fn == "legend":
            _legend(ax, a)
    fig0 = figs[0] if figs else fig
    fig0.plot_figs = figs
    return fig0, first_ax


def _legend(ax, a):
    from matplotlib.lines import Line2D
    g = a.get
    labs = [str(s) for s in _vec(g("legend_plain") if g("legend_plain") is not None else g("legend"))]
    n = len(labs)
    pch = _vec(g("pch"), n) if g("pch") is not None else [NA] * n
    lty = _vec(g("lty"), n) if g("lty") is not None else [NA] * n
    col = _vec(g("col"), n) if g("col") is not None else ["black"] * n
    ptbg = _vec(g("pt.bg"), n) if g("pt.bg") is not None else [NA] * n
    lwd = _vec(g("lwd"), n) if g("lwd") is not None else [1] * n
    handles = []
    for i in range(n):
        mk = None if _is_na(pch[i]) else _PCH.get(int(pch[i]), ("o", False))[0]
        ls = "None" if _is_na(lty[i]) or lty[i] == "blank" else _LTY.get(lty[i], "-")
        if _is_na(lty[i]) and not _is_na(pch[i]):
            ls = "None"
        handles.append(Line2D([0], [0], linestyle=ls, marker=mk, color=_color(col[i]),
                              markerfacecolor=_color(ptbg[i]), markersize=8,
                              linewidth=0.75 * (1.0 if _is_na(lwd[i]) else float(lwd[i]))))
    loc = "best"
    if isinstance(g("x"), str):                    # R's legend() takes an abbreviated keyword ("topr")
        hits = [g("x")] if g("x") in _LEGLOC else [k for k in _LEGLOC if g("x") and k.startswith(g("x"))]
        loc = _LEGLOC[hits[0]] if len(hits) == 1 else "best"
    ax.legend(handles=handles, labels=labs, loc=loc, fontsize=8 * float(g("cex", 1)), borderaxespad=0.5)
