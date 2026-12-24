# SPDX-License-Identifier: GPL-2.0-or-later
#
# Numerical building blocks of R's base graphics/stats that the plot translations of 'metafor' 5.3-4 (pinned commit
# 0031b3e) call: hist(), density(), colorRamp()/colorRampPalette()/rgb(), col2rgb(), abbreviate().  They are
# translated from the R 4.6.0 sources (graphics:::hist.default, stats:::density.default with the new
# old.coords=FALSE default, grDevices::colorRamp, the rgb() C code).  The R package metafor is
# Copyright (C) Wolfgang Viechtbauer, GPL-2.0-or-later.
"""R hist(), density(), colour ramps and abbreviate()."""

import math
import re

import numpy as np
from ._fma import rfma
from ._rhelp import quantile7 as _q7

from ._plot_utils import r_pretty
from .plot_trace import rseq

# ---------------------------------------------------------------------------
# colours
# ---------------------------------------------------------------------------

_NAMED = {"black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0), "green": (0, 255, 0),
          "blue": (0, 0, 255), "yellow": (255, 255, 0), "gray": (190, 190, 190), "grey": (190, 190, 190),
          "darkgray": (169, 169, 169), "darkgrey": (169, 169, 169), "lightgray": (211, 211, 211),
          "lightgrey": (211, 211, 211), "orange": (255, 165, 0), "purple": (160, 32, 240),
          "transparent": (255, 255, 255), "firebrick": (178, 34, 34), "dodgerblue": (30, 144, 255),
          "darkblue": (0, 0, 139), "darkred": (139, 0, 0), "steelblue": (70, 130, 180)}


_PALETTE = [(0, 0, 0), (223, 83, 107), (97, 208, 79), (34, 151, 230), (40, 226, 229), (205, 11, 188), (245, 199, 16), (158, 158, 158)]


def col2rgb(c):
    """R: col2rgb(c) for one colour (name, '#RRGGBB' or '#RRGGBBAA'): integer triple 0..255."""
    if isinstance(c, (int, float, np.integer, np.floating)) or (isinstance(c, str) and re.fullmatch(r"\s*\d+(\.\d*)?\s*", c)):
        n = int(float(c))        # R: a number indexes palette() (R >= 4.0 default), recycled; 0 is an error
        if n < 0 or float(c) < 0:
            raise ValueError("numerical color values must be positive")
        if n == 0:
            raise ValueError("numerical color values must be positive")
        return _PALETTE[(n - 1) % 8]
    c = str(c)
    if c.startswith("#"):
        return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    if not c.startswith("#"):
        c = c.replace(" ", "").lower()       # R: colour names are case- and space-insensitive
    m = re.fullmatch(r"gr[ae]y(\d+)", c)
    if m:
        g = int(int(m.group(1)) * 2.55 + 0.5)     # R's colour table: gray50 is 127 and gray90 is 229
        return (g, g, g)
    if c in _NAMED:
        return _NAMED[c]
    from ._rcolors import R_COLORS   # every name of R's colors()
    if c in R_COLORS:
        return R_COLORS[c]
    raise ValueError("unsupported colour %r" % c)


def rgb_unit(r, g, b, alpha=None):
    """R: rgb(r, g, b[, alpha]) with maxColorValue=1: each channel (unsigned)(255*x + 0.5); the alpha channel
    is written whenever it is given."""
    sc = lambda x: int(255 * float(x) + 0.5)
    s = "#%02X%02X%02X" % (sc(r), sc(g), sc(b))
    if alpha is not None:
        s += "%02X" % sc(alpha)
    return s


def rgb_255(r, g, b):
    """R: rgb(r, g, b, maxColorValue=255): the C code coerces the channels to integer (truncation)."""
    return "#%02X%02X%02X" % (int(r), int(g), int(b))


def color_ramp(colors, x):
    """R: colorRamp(colors)(x) (space 'rgb', interpolate 'linear', bias 1): rows of channel values 0..255 (not
    rounded), via stats::approxfun on seq(0, 1, length.out=length(colors))."""
    cols = np.array([col2rgb(c) for c in colors], float) / 255.0
    n = len(colors)
    xg = rseq(0.0, 1.0, n) if n > 1 else np.array([0.0])
    out = np.empty((len(x), 3))
    for ii, v in enumerate(x):
        for ch in range(3):
            y = cols[:, ch]
            if v <= xg[0]:
                val = y[0]
            elif v >= xg[-1]:
                val = y[-1]
            else:
                j = int(np.searchsorted(xg, v, side="right"))   # xg[j-1] <= v < xg[j]
                i = j - 1
                if v == xg[j]:
                    val = y[j]
                elif v == xg[i]:
                    val = y[i]
                else:
                    # R's approx1(): y[i] + (y[j] - y[i]) * ((v - x[i])/(x[j] - x[i])), which the arm64 macOS
                    # build contracts into one fused multiply-add (a channel can land on the other side of
                    # an integer before rgb() truncates it)
                    val = rfma(float(y[j] - y[i]), float((v - xg[i]) / (xg[j] - xg[i])), float(y[i]))
            out[ii, ch] = min(max(val, 0.0), 1.0) * 255
    return out


def color_ramp_palette(colors, n):
    """R: colorRampPalette(colors)(n): hex colours (channels truncated by rgb(..., maxColorValue=255))."""
    n = int(n)
    if n <= 0:
        return []
    m = color_ramp(colors, rseq(0.0, 1.0, n))
    return [rgb_255(*row) for row in m]


# ---------------------------------------------------------------------------
# hist()
# ---------------------------------------------------------------------------

def nclass_sturges(x):
    return math.ceil(math.log2(len(x)) + 1)


def nclass_scott(x):
    """R: grDevices::nclass.scott(x): number of classes by Scott's rule (3.5 sd n^(-1/3) bin width)."""
    x = np.asarray(x, float)
    h = 3.5 * math.sqrt(float(np.var(x, ddof=1))) * len(x) ** (-1.0 / 3.0)
    if h > 0:
        return max(1, math.ceil((float(x.max()) - float(x.min())) / h))
    return 1


def _signif(x, digits):
    """R: signif(x, digits) for a double vector (fprec: scale, round half to even, unscale)."""
    out = np.array(x, float)
    for i, v in enumerate(out):
        if not np.isfinite(v) or v == 0:
            continue
        sgn = 1.0 if v > 0 else -1.0
        a = abs(v)
        e10 = digits - 1 - math.floor(math.log10(a))
        if e10 > 0:
            pw = 10.0 ** e10
            out[i] = sgn * (np.rint(a * pw) / pw)
        else:
            pw = 10.0 ** (-e10)
            out[i] = sgn * (np.rint(a / pw) * pw)
    return out


def nclass_fd(x, digits=5):
    """R: grDevices::nclass.FD(x, digits): number of classes by the Freedman-Diaconis rule (bin width
    2 IQR n^(-1/3) of x rounded to ``digits`` significant digits; widened through wider quantile ranges, then
    3.5 sd, when the IQR is zero)."""
    x = np.asarray(x, float)
    xs = _signif(x, digits)
    h = 2 * (_q7(xs, 0.75) - _q7(xs, 0.25))
    if h == 0:
        xs = np.sort(xs)
        al, al_min = 1 / 4, 1 / 512
        while h == 0:
            al = al / 2
            if not al >= al_min:
                break
            lo, hi = _q7(xs, [al, 1 - al])
            h = (hi - lo) / (1 - 2 * al)
    if h == 0:
        h = 3.5 * math.sqrt(float(np.var(x, ddof=1)))
    if h > 0:
        return math.ceil((float(x.max()) - float(x.min())) / h * len(x) ** (1.0 / 3.0))
    return 1


_HIST_BREAKS = ("sturges", "fd", "freedman-diaconis", "scott")


def r_hist(x, breaks="Sturges", right=True, include_lowest=True, fuzz=1e-7):
    """R: hist(x, breaks=, plot=FALSE) (graphics:::hist.default).  Returns dict(breaks, counts, density, mids)."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    use_br = not (isinstance(breaks, str) or callable(breaks) or np.ndim(breaks) == 0)
    if use_br:
        breaks = np.sort(np.asarray(breaks, float))
        if len(breaks) <= 1:
            use_br = False
    if not use_br:
        if isinstance(breaks, str):
            key = breaks.lower()   # R: match.arg(tolower(breaks), c("sturges", "fd", "freedman-diaconis", "scott"))
            hit = [c for c in _HIST_BREAKS if c == key] or [c for c in _HIST_BREAKS if c.startswith(key)]
            if len(hit) != 1 or not key:
                raise ValueError("'arg' should be one of %s" % ", ".join("“%s”" % c for c in _HIST_BREAKS))
            breaks = {"sturges": nclass_sturges, "fd": nclass_fd, "freedman-diaconis": nclass_fd,
                      "scott": nclass_scott}[hit[0]](x)
        elif callable(breaks):
            breaks = breaks(x)
        if np.ndim(breaks) == 0:
            if not np.isfinite(breaks) or breaks < 1:
                raise ValueError("invalid number of 'breaks'")
            rg = (float(x.min()), float(x.max()))
            breaks = r_pretty(rg[0], rg[1], n=int(breaks), min_n=1)
            if len(breaks) <= 1:
                raise ValueError("hist.default: pretty() error")
        else:
            breaks = np.sort(np.asarray(breaks, float))
    nB = len(breaks)
    h = np.diff(breaks)
    if nB > 5:
        diddle = fuzz * float(np.median(h))
    elif nB <= 3:
        diddle = fuzz * float(x.max() - x.min())
    else:
        diddle = fuzz * float(h[h > 0].min())
    if right:
        fz = np.r_[-diddle if include_lowest else diddle, np.full(nB - 1, diddle)]
    else:
        fz = np.r_[np.full(nB - 1, -diddle), diddle if include_lowest else -diddle]
    fb = breaks + fz
    counts = np.zeros(nB - 1, dtype=int)
    for v in x:
        lo, hi = 0, nB - 1
        if fb[lo] <= v and (v < fb[hi] or (v == fb[hi] and include_lowest)):
            while hi - lo >= 2:
                new = (hi + lo) // 2
                if v > fb[new] or (not right and v == fb[new]):
                    lo = new
                else:
                    hi = new
            counts[lo] += 1
    if counts.sum() < n:
        raise ValueError("some 'x' not counted; maybe 'breaks' do not span range of 'x'")
    dens = counts / (n * h)
    mids = 0.5 * (breaks[1:] + breaks[:-1])
    return dict(breaks=breaks, counts=counts, density=dens, mids=mids)


# ---------------------------------------------------------------------------
# density()
# ---------------------------------------------------------------------------

def _bin_dist(x, w, lo, hi, n):
    """R: C_BinDist(x, weights, lo, up, n): linear binning onto 2n cells."""
    y = np.zeros(2 * n)
    ixmin, ixmax = 0, n - 2
    xdelta = (hi - lo) / (n - 1)
    for xi, wi in zip(x, w):
        if not np.isfinite(xi):
            continue
        xpos = (xi - lo) / xdelta
        ix = int(math.floor(xpos))
        fx = xpos - ix
        if ixmin <= ix <= ixmax:
            y[ix] += wi * (1 - fx)
            y[ix + 1] += wi * fx
        elif ix == -1:
            y[0] += wi * fx
        elif ix == ixmax + 1:
            y[ix] += wi * (1 - fx)
    return y


def bw_nrd0(x):
    x = np.asarray(x, float)
    if len(x) < 2:
        raise ValueError("need at least 2 data points")
    hi = float(np.std(x, ddof=1))
    iqr = _q7(x, 0.75) - _q7(x, 0.25)   # R: IQR(x), type 7
    lo = min(hi, iqr / 1.34)
    if not lo:
        lo = hi or abs(x[0]) or 1.0
    return 0.9 * lo * len(x) ** (-0.2)


def r_density(x, adjust=1.0, n=512, cut=3, ext=4):
    """R 4.6: density(x, adjust=, na.rm=TRUE) with the default gaussian kernel and bw='nrd0'
    (old.coords = FALSE).  Returns dict(x, y, bw, n)."""
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    N = len(x)
    xf = x[np.isfinite(x)]
    nx = len(xf)
    w = np.full(nx, 1.0 / nx)
    tot_mass = nx / N
    n_user = n
    n = max(n, 512)
    if n > 512:
        n = 2 ** math.ceil(math.log2(n))
    bw = bw_nrd0(xf)
    bw = adjust * bw
    if not np.isfinite(bw):
        raise ValueError("non-finite 'bw'")
    if bw <= 0:
        raise ValueError("'bw' is not positive.")
    frm = float(xf.min()) - cut * bw
    to = float(xf.max()) + cut * bw
    lo = frm - ext * bw
    up = to + ext * bw
    y = _bin_dist(xf, w, lo, up, n) * tot_mass
    kords = rseq(0.0, (2 * n - 1) / (n - 1) * (up - lo), 2 * n)
    kords[n + 1:2 * n] = -kords[n - 1:0:-1]
    kords = np.exp(-0.5 * (kords / bw) ** 2) / (bw * math.sqrt(2 * math.pi))
    kk = np.fft.ifft(np.fft.fft(y) * np.conj(np.fft.fft(kords)))
    kords = np.maximum(0.0, kk.real[:n])
    xords = rseq(lo, up, n)
    xo = rseq(frm, to, n_user)
    return dict(x=xo, y=np.interp(xo, xords, kords), bw=bw, n=N)


# ---------------------------------------------------------------------------
# abbreviate()
# ---------------------------------------------------------------------------

def abbreviate(names, minlength=4):
    """R: abbreviate(names, minlength) (method 'left.kept', use.classes=TRUE, strict=FALSE) for ASCII names:
    drop lower-case vowels from the right, then lower-case letters from the right, never touching the first
    character or the first letter of a word, until the minimum length is reached."""
    out = []
    for s in names:
        s = str(s)
        out.append(_abbrev1(s, minlength))
    return np.array(out, dtype=object)


def _abbrev1(s, minlength):
    if len(s) <= minlength:
        return s
    chars = list(s.rstrip(" "))

    def first_of_word(i):
        return i == 0 or chars[i - 1] == " "
    # step 1: lower-case vowels from the right (never the first letter of a word)
    i = len(chars) - 1
    while len(chars) > minlength and i > 0:
        if chars[i] in "aeiou" and not first_of_word(i):
            del chars[i]
        i -= 1
    # step 2: other lower-case letters from the right
    i = len(chars) - 1
    while len(chars) > minlength and i > 0:
        if chars[i].islower() and not first_of_word(i):
            del chars[i]
        i -= 1
    return "".join(c for c in chars if c != " ")


# ---------------------------------------------------------------------------
# supsmu(): Friedman's super smoother (stats::supsmu and its Fortran routines supsmu / smooth in ppr.f)
# ---------------------------------------------------------------------------

# ppr.f sets these with single-precision literals (data spans /0.05,0.2,0.5/ ...), so they carry float32 values
_SPANS = tuple(float(np.float32(v)) for v in (0.05, 0.2, 0.5))
_BIG, _SML, _EPS = (float(np.float32(v)) for v in (1.0e20, 1.0e-7, 1.0e-3))


def _smooth(x, y, w, span, iper, vsmlsq, want_cv):
    """Fortran smooth(): running-lines smoother with span ``span``; returns (smo, acvr) (acvr only if want_cv)."""
    n = len(x)
    smo = np.zeros(n)
    acvr = np.zeros(n)
    xm = ym = var = cvar = fbw = 0.0
    jper = abs(iper)
    ibw = int(0.5 * span * n + 0.5)
    if ibw < 2:
        ibw = 2
    it = 2 * ibw + 1
    if it > n:
        it = n
    for i in range(1, it + 1):
        j = i
        if jper == 2:
            j = i - ibw - 1
        if j >= 1:
            xti = x[j - 1]
        else:
            j = n + j
            xti = x[j - 1] - 1.0
        wt = w[j - 1]
        fbo = fbw
        fbw = fbw + wt
        if fbw > 0:
            xm = (fbo * xm + wt * xti) / fbw
            ym = (fbo * ym + wt * y[j - 1]) / fbw
        tmp = 0.0
        if fbo > 0:
            tmp = fbw * wt * (xti - xm) / fbo
        var = var + tmp * (xti - xm)
        cvar = cvar + tmp * (y[j - 1] - ym)
    for j in range(1, n + 1):
        out = j - ibw - 1
        inn = j + ibw
        if not (jper != 2 and (out < 1 or inn > n)):
            if out < 1:
                out = n + out
                xto = x[out - 1] - 1.0
                xti = x[inn - 1]
            elif inn > n:
                inn = inn - n
                xti = x[inn - 1] + 1.0
                xto = x[out - 1]
            else:
                xto = x[out - 1]
                xti = x[inn - 1]
            wt = w[out - 1]
            fbo = fbw
            fbw = fbw - wt
            tmp = 0.0
            if fbw > 0:
                tmp = fbo * wt * (xto - xm) / fbw
            var = var - tmp * (xto - xm)
            cvar = cvar - tmp * (y[out - 1] - ym)
            if fbw > 0:
                xm = (fbo * xm - wt * xto) / fbw
                ym = (fbo * ym - wt * y[out - 1]) / fbw
            wt = w[inn - 1]
            fbo = fbw
            fbw = fbw + wt
            if fbw > 0:
                xm = (fbo * xm + wt * xti) / fbw
                ym = (fbo * ym + wt * y[inn - 1]) / fbw
            tmp = 0.0
            if fbo > 0:
                tmp = fbw * wt * (xti - xm) / fbo
            var = var + tmp * (xti - xm)
            cvar = cvar + tmp * (y[inn - 1] - ym)
        a = 0.0
        if var > vsmlsq:
            a = cvar / var
        smo[j - 1] = a * (x[j - 1] - xm) + ym
        if iper <= 0 or not want_cv:
            continue
        h = 0.0
        if fbw > 0:
            h = 1.0 / fbw
        if var > vsmlsq:
            h = h + (x[j - 1] - xm) ** 2 / var
        acvr[j - 1] = 0.0
        a = 1.0 - w[j - 1] * h
        if a > 0:
            acvr[j - 1] = abs(y[j - 1] - smo[j - 1]) / a
        elif j > 1:
            acvr[j - 1] = acvr[j - 2]
    # fitted values of tied x values: their weighted mean
    j = 1
    while j <= n:
        j0 = j
        sy = smo[j - 1] * w[j - 1]
        fbw = w[j - 1]
        while j < n and x[j] <= x[j - 1]:
            j += 1
            sy += w[j - 1] * smo[j - 1]
            fbw += w[j - 1]
        if j > j0:
            a = sy / fbw if fbw > 0 else 0.0
            smo[j0 - 1:j] = a
        j += 1
    return smo, acvr


def _supsmu_f(x, y, w, iper, span, alpha):
    """Fortran supsmu() for sorted x."""
    n = len(x)
    if not x[n - 1] > x[0]:
        sw = float(np.sum(w))
        return np.full(n, float(np.sum(w * y)) / sw if sw > 0 else 0.0)
    i = n // 4
    j = 3 * i
    # n < 4 gives i = 0: the Fortran code then reads x(0), the word in front of the vector.  In R that word is the
    # vector's 'truelength' field, 0 for an ordinary vector, so x(0) is 0.0 and the scale is x(j) - 0 for the first
    # j with x(j) > 0.  (If no x is positive R's loop never ends, e.g. supsmu(c(-2,-1), c(1,2)) hangs R; that fault
    # is not copied: the scale is then the range of x, which only sets the "zero variance" threshold.)
    def _xf(m):
        return x[m - 1] if m >= 1 else 0.0
    scale = _xf(j) - _xf(i)
    while not scale > 0:
        if j >= n and i <= 1:
            scale = x[n - 1] - x[0]
            break
        if j < n:
            j += 1
        if i > 1:
            i -= 1
        scale = _xf(j) - _xf(i)
    vsmlsq = (_EPS * scale) ** 2
    jper = iper
    if iper == 2 and (x[0] < 0 or x[n - 1] > 1):
        jper = 1
    if jper < 1 or jper > 2:
        jper = 1
    if span > 0:
        return _smooth(x, y, w, span, jper, vsmlsq, False)[0]
    sc = np.zeros((n, 7))
    for i in range(3):
        sc[:, 2 * i], sc[:, 6] = _smooth(x, y, w, _SPANS[i], jper, vsmlsq, True)
        sc[:, 2 * i + 1] = _smooth(x, sc[:, 6], w, _SPANS[1], -jper, vsmlsq, False)[0]
    for j in range(n):
        resmin = _BIG
        for i in range(3):
            if sc[j, 2 * i + 1] < resmin:
                resmin = sc[j, 2 * i + 1]
                sc[j, 6] = _SPANS[i]
        if 0 < alpha <= 10 and resmin < sc[j, 5] and resmin > 0:
            sc[j, 6] = sc[j, 6] + (_SPANS[2] - sc[j, 6]) * max(_SML, resmin / sc[j, 5]) ** (10.0 - alpha)
    sc[:, 1] = _smooth(x, sc[:, 6], w, _SPANS[1], -jper, vsmlsq, False)[0]
    for j in range(n):
        if sc[j, 1] <= _SPANS[0]:
            sc[j, 1] = _SPANS[0]
        if sc[j, 1] >= _SPANS[2]:
            sc[j, 1] = _SPANS[2]
        f = sc[j, 1] - _SPANS[1]
        if f >= 0:
            f = f / (_SPANS[2] - _SPANS[1])
            sc[j, 3] = (1.0 - f) * sc[j, 2] + f * sc[j, 4]
        else:
            f = -f / (_SPANS[1] - _SPANS[0])
            sc[j, 3] = (1.0 - f) * sc[j, 2] + f * sc[j, 0]
    return _smooth(x, sc[:, 3], w, _SPANS[0], -jper, vsmlsq, False)[0]


def supsmu(x, y, wt=None, span="cv", periodic=False, bass=0):
    """R: supsmu(x, y, wt, span, periodic, bass) (stats).  Returns dict(x=, y=) with duplicate x removed."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(y)
    wt = np.ones(n) if wt is None else np.asarray(wt, float)
    span = 0.0 if span == "cv" else float(span)
    if span < 0 or span > 1:
        raise ValueError("'span' must be between 0 and 1.")
    iper = 2 if periodic else 1
    okay = np.isfinite(x + y + wt)
    xo_, yo_, wo_ = x[okay], y[okay], wt[okay]
    ordr = np.lexsort((yo_, xo_))           # R: order(x, y)
    xo, yo, wo = xo_[ordr], yo_[ordr], wo_[ordr]
    if len(xo) == 0:
        raise ValueError("no finite observations")
    smo = _supsmu_f(xo, yo, wo, iper, span, float(bass))
    keep = np.r_[True, xo[1:] != xo[:-1]]   # R: !duplicated(xo) (xo is sorted)
    return dict(x=xo[keep], y=smo[keep])
