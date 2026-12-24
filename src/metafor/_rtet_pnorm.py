# SPDX-License-Identifier: GPL-2.0-or-later
"""Translation of R's pnorm() (Cody 1969 rational approximations; nmath/pnorm.c),
lower tail, non-log.  Needed so that tetrachoric results reproduce R to the
last bit (mvtnorm's bivariate code calls R's pnorm)."""

import math

from ._fma import fma as _fma0

_A = (2.2352520354606839287, 161.02823106855587881, 1067.6894854603709582,
      18154.981253343561249, 0.065682337918207449113)
_B = (47.20258190468824187, 976.09855173777669322, 10260.932208618978205,
      45507.789335026729956)
_C = (0.39894151208813466764, 8.8831497943883759412, 93.506656132177855979,
      597.27027639480026226, 2494.5375852903726711, 6848.1904505362823326,
      11602.651437647350124, 9842.7148383839780218, 1.0765576773720192317e-8)
_D = (22.266688044328115691, 235.38790178262499861, 1519.377599407554805,
      6485.558298266760755, 18615.571640885098091, 34900.952721145977266,
      38912.003286093271411, 19685.429676859990727)
_P = (0.21589853405795699, 0.1274011611602473639, 0.022235277870649807,
      0.001421619193227893466, 2.9112874951168792e-5, 0.02307344176494017303)
_Q = (1.28426009614491121, 0.468238212480865118, 0.0659881378689285515,
      0.00378239633202758244, 7.29751555083966205e-5)
_M_1_SQRT_2PI = 0.398942280401432677939946059934
_SQRT32 = 5.656854249492380195206754896838
_EPS = 2.220446049250313e-16 * 0.5


def pnorm(x):
    if math.isnan(x):
        return x
    if math.isinf(x):
        return 0.0 if x < 0 else 1.0
    y = abs(x)
    if y <= 0.67448975:
        if y > _EPS:
            xsq = x * x
            xnum = _A[4] * xsq
            xden = xsq
            for i in range(3):
                xnum = (xnum + _A[i]) * xsq
                xden = (xden + _B[i]) * xsq
        else:
            xnum = xden = 0.0
        temp = x * (xnum + _A[3]) / (xden + _B[3])
        return 0.5 + temp
    if y <= _SQRT32:
        xnum = _C[8] * y
        xden = y
        for i in range(7):
            xnum = (xnum + _C[i]) * y
            xden = (xden + _D[i]) * y
        temp = (xnum + _C[7]) / (xden + _D[7])
    elif -38.4674 < x < 8.2924:      # R >= 4.5 (denormals allowed); up to R 4.4.x the bound was -37.5193
        xsq = 1.0 / (x * x)
        xnum = _P[5] * xsq
        xden = xsq
        for i in range(4):
            xnum = (xnum + _P[i]) * xsq
            xden = (xden + _Q[i]) * xsq
        temp = xsq * (xnum + _P[4]) / (xden + _Q[4])
        temp = (_M_1_SQRT_2PI - temp) / y
    else:
        return 1.0 if x > 0 else 0.0
    xsq = math.trunc(y * 16) / 16
    dl = (y - xsq) * (y + xsq)
    cum = math.exp(-xsq * xsq * 0.5) * math.exp(-dl * 0.5) * temp
    ccum = 1.0 - cum
    return ccum if x > 0 else cum


def _horner(r, coefs, fma=_fma0):
    """((((c[0]*r + c[1])*r + c[2])*r ...) with each multiply-add fused, as
    in R's clang build (-ffp-contract=on)."""
    v = coefs[0]
    for c in coefs[1:]:
        v = fma(v, r, c)
    return v


def qnorm(p, fma=_fma0):
    """Translation of R's qnorm() (Wichura's AS 241), lower tail, non-log.  ``fma`` is the multiply-add used (fused, as
    in the arm64 macOS R build the stored values come from; selmodel() passes the platform's choice)."""
    _fma = fma
    if math.isnan(p) or p < 0 or p > 1:
        return math.nan
    if p == 0:
        return -math.inf
    if p == 1:
        return math.inf
    q = p - 0.5
    if abs(q) <= 0.425:
        r = _fma(-q, q, 0.180625)
        num = _horner(r, (2509.0809287301226727, 33430.575583588128105, 67265.770927008700853,
                          45921.953931549871457, 13731.693765509461125, 1971.5909503065514427,
                          133.14166789178437745, 3.387132872796366608), fma)
        den = _horner(r, (5226.495278852854561, 28729.085735721942674, 39307.89580009271061,
                          21213.794301586595867, 5394.1960214247511077, 687.1870074920579083,
                          42.313330701600911252, 1.0), fma)
        return q * num / den
    r = p if q < 0 else 1.0 - p
    r = math.sqrt(-math.log(r))
    if r <= 5.0:
        r -= 1.6
        num = _horner(r, (7.7454501427834140764e-4, 0.0227238449892691845833, 0.24178072517745061177,
                          1.27045825245236838258, 3.64784832476320460504, 5.7694972214606914055,
                          4.6303378461565452959, 1.42343711074968357734), fma)
        den = _horner(r, (1.05075007164441684324e-9, 5.475938084995344946e-4, 0.0151986665636164571966,
                          0.14810397642748007459, 0.68976733498510000455, 1.6763848301838038494,
                          2.05319162663775882187, 1.0), fma)
    else:
        r -= 5.0
        num = _horner(r, (2.01033439929228813265e-7, 2.71155556874348757815e-5, 0.0012426609473880784386,
                          0.026532189526576123093, 0.29656057182850489123, 1.7848265399172913358,
                          5.4637849111641143699, 6.6579046435011037772), fma)
        den = _horner(r, (2.04426310338993978564e-15, 1.4215117583164458887e-7, 1.8463183175100546818e-5,
                          7.868691311456132591e-4, 0.0148753612908506148525, 0.13692988092273580531,
                          0.59983220655588793769, 1.0), fma)
    val = num / den
    return -val if q < 0 else val
