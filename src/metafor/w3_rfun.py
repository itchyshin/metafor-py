# SPDX-License-Identifier: GPL-2.0-or-later
#
# Numerical building blocks of R's base graphics/stats that the W3 plot ports of 'metafor' 5.3-4 (pinned commit
# 0031b3e) call: hist(), density(), colorRamp()/colorRampPalette()/rgb(), col2rgb(), abbreviate().  They are
# ported from the R 4.6.0 sources (graphics:::hist.default, stats:::density.default with the new
# old.coords=FALSE default, grDevices::colorRamp, the rgb() C code).  The R package metafor is
# Copyright (C) Wolfgang Viechtbauer, GPL-2.0-or-later.
"""R hist(), density(), colour ramps and abbreviate()."""

import math
import re

import numpy as np

from ._plot_utils import r_pretty
from .w3_trace import rseq

# ---------------------------------------------------------------------------
# colours
# ---------------------------------------------------------------------------

_NAMED = {"black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0), "green": (0, 255, 0),
          "blue": (0, 0, 255), "yellow": (255, 255, 0), "gray": (190, 190, 190), "grey": (190, 190, 190),
          "darkgray": (169, 169, 169), "darkgrey": (169, 169, 169), "lightgray": (211, 211, 211),
          "lightgrey": (211, 211, 211), "orange": (255, 165, 0), "purple": (160, 32, 240),
          "transparent": (255, 255, 255), "firebrick": (178, 34, 34), "dodgerblue": (30, 144, 255),
          "darkblue": (0, 0, 139), "darkred": (139, 0, 0), "steelblue": (70, 130, 180)}


def col2rgb(c):
    """R: col2rgb(c) for one colour (name, '#RRGGBB' or '#RRGGBBAA'): integer triple 0..255."""
    c = str(c)
    if c.startswith("#"):
        return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    m = re.fullmatch(r"gr[ae]y(\d+)", c)
    if m:
        g = int(int(m.group(1)) * 255 / 100 + 0.5)
        return (g, g, g)
    if c in _NAMED:
        return _NAMED[c]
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
                    val = y[i] + (y[j] - y[i]) * ((v - xg[i]) / (xg[j] - xg[i]))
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
            key = breaks.lower()
            if key == "sturges":
                breaks = nclass_sturges(x)
            else:
                raise NotImplementedError("hist(breaks=%r) is not ported (only 'Sturges' or numbers/vectors)" % breaks)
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
    iqr = float(np.percentile(x, 75) - np.percentile(x, 25))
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
