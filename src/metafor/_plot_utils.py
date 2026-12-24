# SPDX-License-Identifier: GPL-2.0-or-later
#
# Helpers shared by forest() and funnel() in the Python version of 'metafor' 5.3-4
# (pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer.
# Same licence (GPL-2.0-or-later).  See src/metafor/PROVENANCE-S4S7.md.
"""R's pretty(), the light-theme colour adjustment, number formatting and axis labels."""

import math
import sys

import numpy as np

_DBL_EPSILON = sys.float_info.epsilon


class PlotData(dict):
    """The list that R's forest()/funnel() return invisibly (``res$xlim`` also works as
    ``res.xlim`` and ``res["xlim"]``), plus the matplotlib ``fig`` / ``ax`` that were drawn on."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            try:
                return self[name.replace("_", ".")]
            except KeyError:
                raise AttributeError(name) from None


def r_pretty(lo, hi, n=5, min_n=None, shrink_sml=0.75, high_u_bias=1.5, u5_bias=None):
    """R's pretty.default() for a range (R_pretty() in src/appl/pretty.c, eps.correct=0).

    R: pretty(x=c(lo, hi), n=n).  Returns the sequence ns*unit ... nu*unit.
    """
    if min_n is None:
        min_n = n // 3
    h = high_u_bias
    h5 = (0.5 + 1.5 * h) if u5_bias is None else u5_bias
    lo, hi = float(lo), float(hi)
    ndiv = n
    dx = hi - lo
    if dx == 0 and hi == 0:
        cell = 1.0
        i_small = True
    else:
        cell = max(abs(lo), abs(hi))
        U = 1 + (1 / (1 + h) if h5 >= 1.5 * h + 0.5 else 1.5 / (1 + h5))
        U *= max(1, ndiv) * _DBL_EPSILON
        i_small = dx < cell * U * 3
    if i_small:
        if cell > 10:
            cell = 9 + cell / 10
        cell *= shrink_sml
        if min_n > 1:
            cell /= min_n
    else:
        cell = dx
        if ndiv > 1:
            cell /= ndiv
    if cell < 20 * sys.float_info.min:
        cell = 20 * sys.float_info.min
    base = 10.0 ** math.floor(math.log10(cell))
    unit = base
    if 2 * base - cell < h * (cell - unit):
        unit = 2 * base
        if 5 * base - cell < h5 * (cell - unit):
            unit = 5 * base
            if 10 * base - cell < h * (cell - unit):
                unit = 10 * base
    ns = math.floor(lo / unit + 1e-7)
    nu = math.ceil(hi / unit - 1e-7)
    while ns * unit > lo + 1e-10 * unit:
        ns -= 1
    while nu * unit < hi - 1e-10 * unit:
        nu += 1
    k = int(0.5 + nu - ns)
    if k < min_n:
        k = min_n - k
        if ns >= 0:
            nu += k // 2
            ns -= k // 2 + k % 2
        else:
            ns -= k // 2
            nu += k // 2 + k % 2
    vals = np.arange(ns, nu + 1) * unit
    vals[np.abs(vals) < 1e-14 * unit] = 0.0   # R: zaps values within 1e-14 of 0 relative to the unit
    return vals


def coladj_light(value):
    """R's .coladj() in the default light theme for a white background: grey level 255 + value*255."""
    g = int(min(255, max(0, 255 + round(value * 255))))
    return "#%02X%02X%02X" % (g, g, g)


def fmtx(x, digits, drop0ifint=False):
    """Fixed-point formatting like metafor's fmtx() (no minus-sign tricks)."""
    out = []
    for v in np.atleast_1d(x):
        if v is None or (isinstance(v, float) and math.isnan(v)):
            out.append("NA")
            continue
        s = "%.*f" % (digits, v)
        if drop0ifint and float(v) == round(float(v)):
            s = "%d" % round(float(v))
        out.append(s)
    return out


def setlab(measure, transf_char, atransf_char, gentype, short=False):
    """R: .setlab() restricted to the measures with a log-scale label that BCG-type analyses need
    (RR, OR, IRR, RD, MD, SMD, COR, ZCOR, GEN); other measures fall back to the generic label."""
    lab = {1: "Observed Outcome", 2: "Overall Estimate", 3: "Estimate"}[gentype]
    plain = transf_char == "FALSE" and atransf_char == "FALSE"
    expd = {"exp"}
    table = {"RR": ("Log[RR]", "Log Risk Ratio", "Risk Ratio", "Risk Ratio (log scale)"),
             "OR": ("Log[OR]", "Log Odds Ratio", "Odds Ratio", "Odds Ratio (log scale)"),
             "IRR": ("Log[IRR]", "Log Incidence Rate Ratio", "Rate Ratio", "Incidence Rate Ratio (log scale)")}
    simple = {"RD": ("Risk Difference", "Risk Difference"), "MD": ("MD", "Mean Difference"),
              "SMD": ("SMD", "Standardized Mean Difference"), "COR": ("COR", "Correlation Coefficient")}
    if measure in table:
        s, l, es, el = table[measure]
        if plain:
            return s if short else l
        lab = lab if short else "Transformed " + l
        if atransf_char in expd:
            lab = es if short else el
        if transf_char in expd:
            lab = es if short else es
        return lab
    if measure in simple:
        s, l = simple[measure]
        if plain:
            return s if short else l
        return lab if short else "Transformed " + l
    return lab
