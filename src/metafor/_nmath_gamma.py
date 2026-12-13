# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of R 4.6.0 src/nmath: qgamma.c (qgamma, qchisq_appr), pgamma.c (pgamma, pgamma_raw, logcf, log1pmx,
# lgamma1p, dpois_wrap, pgamma_smallx, pd_upper_series, pd_lower_cf, pd_lower_series, dpnorm, ppois_asymp),
# dgamma.c, dpois.c (dpois_raw), bd0.c (ebd0 and its table), stirlerr.c, lgamma.c (lgammafn), gamma.c (gammafn),
# lgammacor.c, chebyshev.c (chebyshev_eval), pnorm.c (pnorm5, pnorm_both), qnorm.c (qnorm5), dnorm.c (dnorm4),
# cospi.c (sinpi) and the dpq.h macros they use.  Mathlib: Copyright (C) 1998 Ross Ihaka, 2000--2025 The R Core
# Team, 2004--2015 The R Foundation, 2005-6 Morten Welinder; GPL version 2 or later.  This file is
# GPL-2.0-or-later.
"""R's ``qgamma()`` and the nmath routines it calls, operation for operation.

Why: ``estmeansd::qe.mean.sd`` fits a gamma distribution by least squares on ``qgamma`` values with ``optim``
L-BFGS-B, and the optimiser's path is sensitive to the last bit of every quantile.  SciPy's ``gammaincinv`` (the
stand-in used before) differs from R's ``qgamma`` in the 15th to 16th digit, which was enough to move the fitted
gamma parameters by up to 4e-4 relative.

What follows R's C text:
* The algorithms and their branch structure (AS 91 start in ``qchisq_appr``, seven-term Taylor iteration with
  ``pgamma_raw``, final Newton steps on the log scale with ``pgamma``/``dgamma``), the series and continued
  fractions of pgamma.c, ``ebd0`` with its 129 x 4 table of single-precision logs, ``stirlerr``, ``lgammafn``,
  ``gammafn`` (with the ``(int)2*y`` test that is always true, so ``stirlerr`` is always used for 10 < y), the
  Chebyshev series and Cody's pnorm.
* Fused multiply-add: R 4.6.0 on arm64 macOS is built with Apple clang, which contracts ``a*b + c`` (and
  ``a*b - c``, ``c - a*b``) inside one C expression into a single fused operation (``-ffp-contract=on``).  The rule
  clang applies (CodeGen ``tryEmitFMulAdd``) is followed here: for ``L + R`` / ``L - R``, if ``L`` is a product
  it is fused, else if ``R`` is a product it is fused; nothing is fused across statements, through a
  ``?:`` operand or through a division.  Every such place calls ``_fma``; the comment beside it gives the C text.
  (Checked: lgammafn(449999) needs the fused ``(x - 0.5)*log(x) + M_LN_SQRT_2PI`` to equal R; see
  planning/w5/REPORT-python-escalc-fixes.md.)  An R build without contraction (x86-64) can differ in the last bit.
* ``lgamma`` (C99, used by ``stirlerr`` for 1 <= n <= 5.25) and ``__sinpi`` (used by R's ``sinpi`` on macOS)
  are called from the system libm through ctypes, since CPython's ``math.lgamma`` is its own algorithm, not libm's.
  ``exp``, ``log``, ``log1p``, ``expm1``, ``pow`` and ``sin`` from ``math`` are libm's.
* Warnings (ML_WARNING) are not raised; the values returned are R's (NaN where R returns NaN).
"""

import ctypes
import ctypes.util
import math

from ._fma import fma as _fma_impl

DBL_EPSILON = 2.220446049250313e-16
DBL_MIN = 2.2250738585072014e-308
DBL_MAX = 1.7976931348623157e308
DBL_MAX_EXP = 1024
ML_POSINF = math.inf
ML_NEGINF = -math.inf
ML_NAN = math.nan

M_LN2 = 0.693147180559945309417232121458
M_PI = 3.141592653589793238462643383280
M_2PI = 6.283185307179586476925286766559
M_SQRT2 = 1.414213562373095048801688724210
M_SQRT_32 = 5.656854249492380195206754896838
M_1_SQRT_2PI = 0.398942280401432677939946059934
M_LN_2PI = 1.837877066409345483560659472811
M_LN_SQRT_2PI = 0.918938533204672741780329736406
M_LN_SQRT_PId2 = 0.225791352644727432363097614947


def _fma(a, b, c):
    """a*b + c with one rounding (the contracted C expression); IEEE results where Python would raise."""
    try:
        return _fma_impl(a, b, c)
    except (OverflowError, ValueError):
        return a * b + c


def _div(a, b):
    """C double division (x/0 = +-Inf, 0/0 = NaN)."""
    try:
        return a / b
    except ZeroDivisionError:
        if a != a or a == 0.0:
            return math.nan
        neg = (a < 0.0) != (math.copysign(1.0, b) < 0.0)
        return -math.inf if neg else math.inf


def _log(x):
    """C log(): log(0) = -Inf, log(<0) = NaN, log(Inf) = Inf."""
    if x != x:
        return x
    if x == 0.0:
        return -math.inf
    if x < 0.0:
        return math.nan
    if x == math.inf:
        return x
    return math.log(x)


def _log1p(x):
    if x != x:
        return x
    if x == -1.0:
        return -math.inf
    if x < -1.0:
        return math.nan
    if x == math.inf:
        return x
    return math.log1p(x)


def _exp(x):
    if x != x:
        return x
    try:
        return math.exp(x)
    except OverflowError:
        return math.inf


def _expm1(x):
    if x != x:
        return x
    try:
        return math.expm1(x)
    except OverflowError:
        return math.inf


def _sqrt(x):
    if x != x or x < 0.0:
        return math.nan
    return math.sqrt(x)


def _pow(x, y):
    """C pow() (libm); IEEE special cases where Python raises."""
    try:
        return math.pow(x, y)
    except ValueError:
        return math.nan
    except OverflowError:
        return math.inf if (x > 0 or float(y).is_integer() and int(y) % 2 == 0) else -math.inf
    except ZeroDivisionError:
        return math.inf


def _fmax2(x, y):
    if x != x or y != y:
        return x + y
    return y if x < y else x


def _isfinite(x):
    return math.isfinite(x)


_libm = ctypes.CDLL(ctypes.util.find_library("m") or None)
_libm.lgamma.restype = ctypes.c_double
_libm.lgamma.argtypes = [ctypes.c_double]
try:
    _c_sinpi = _libm.__sinpi
    _c_sinpi.restype = ctypes.c_double
    _c_sinpi.argtypes = [ctypes.c_double]
except AttributeError:      # not macOS: R uses its own sinpi()
    _c_sinpi = None


def _c_lgamma(x):
    """C99 lgamma() of the system libm (stirlerr.c calls it, not lgammafn)."""
    return _libm.lgamma(x)


def sinpi(x):
    """R: sinpi(x) (cospi.c); macOS R uses libm's __sinpi."""
    if x != x:
        return x
    if not math.isfinite(x):
        return math.nan
    if _c_sinpi is not None:
        return _c_sinpi(x)
    x = math.fmod(x, 2.0)
    if x <= -1:
        x += 2.0
    elif x > 1.0:
        x -= 2.0
    if x == 0.0 or x == 1.0:
        return 0.0
    if x == 0.5:
        return 1.0
    if x == -0.5:
        return -1.0
    return math.sin(M_PI * x)


def _R_Log1_Exp(x):
    """dpq.h R_Log1_Exp(x) = log(1 - exp(x))."""
    return _log(-_expm1(x)) if x > -M_LN2 else _log1p(-_exp(x))


# ------------------------------------------------------------------------------------------------------------------
# chebyshev.c, lgammacor.c, gamma.c, lgamma.c, stirlerr.c
# ------------------------------------------------------------------------------------------------------------------
def chebyshev_eval(x, a, n):
    if n < 1 or n > 1000:
        return ML_NAN
    if x < -1.1 or x > 1.1:
        return ML_NAN
    twox = x * 2
    b2 = b1 = 0.0
    b0 = 0.0
    for i in range(1, n + 1):
        b2 = b1
        b1 = b0
        b0 = _fma(twox, b1, -b2) + a[n - i]          # twox * b1 - b2 + a[n - i]
    return (b0 - b2) * 0.5


_ALGMCS = (+.1666389480451863247205729650822e+0, -.1384948176067563840732986059135e-4,
           +.9810825646924729426157171547487e-8, -.1809129475572494194263306266719e-10,
           +.6221098041892605227126015543416e-13, -.3399615005417721944303330599666e-15,
           +.2683181998482698748957538846666e-17, -.2868042435334643284144622399999e-19,
           +.3962837061046434803679306666666e-21, -.6831888753985766870111999999999e-23,
           +.1429227355942498147573333333333e-24, -.3547598158101070547199999999999e-26,
           +.1025680058010470912000000000000e-27, -.3401102254316748799999999999999e-29,
           +.1276642195630062933333333333333e-30)


def lgammacor(x):
    nalgm = 5
    xbig = 94906265.62425156
    if x < 10:
        return ML_NAN
    elif x < xbig:
        tmp = 10 / x
        return chebyshev_eval(_fma(tmp * tmp, 2, -1), _ALGMCS, nalgm) / x     # tmp * tmp * 2 - 1
    return 1 / (x * 12)


_GAMCS = (+.8571195590989331421920062399942e-2, +.4415381324841006757191315771652e-2,
          +.5685043681599363378632664588789e-1, -.4219835396418560501012500186624e-2,
          +.1326808181212460220584006796352e-2, -.1893024529798880432523947023886e-3,
          +.3606925327441245256578082217225e-4, -.6056761904460864218485548290365e-5,
          +.1055829546302283344731823509093e-5, -.1811967365542384048291855891166e-6,
          +.3117724964715322277790254593169e-7, -.5354219639019687140874081024347e-8,
          +.9193275519859588946887786825940e-9, -.1577941280288339761767423273953e-9,
          +.2707980622934954543266540433089e-10, -.4646818653825730144081661058933e-11,
          +.7973350192007419656460767175359e-12, -.1368078209830916025799499172309e-12,
          +.2347319486563800657233471771688e-13, -.4027432614949066932766570534699e-14,
          +.6910051747372100912138336975257e-15, -.1185584500221992907052387126192e-15,
          +.2034148542496373955201026051932e-16, -.3490054341717405849274012949108e-17,
          +.5987993856485305567135051066026e-18, -.1027378057872228074490069778431e-18,
          +.1762702816060529824942759660748e-19, -.3024320653735306260958772112042e-20,
          +.5188914660218397839717833550506e-21, -.8902770842456576692449251601066e-22,
          +.1527474068493342602274596891306e-22, -.2620731256187362900257328332799e-23,
          +.4496464047830538670331046570666e-24, -.7714712731336877911703901525333e-25,
          +.1323635453126044036486572714666e-25, -.2270999412942928816702313813333e-26,
          +.3896418998003991449320816639999e-27, -.6685198115125953327792127999999e-28,
          +.1146998663140024384347613866666e-28, -.1967938586345134677295103999999e-29,
          +.3376448816585338090334890666666e-30, -.5793070335782135784625493333333e-31)


def _c_int(x):
    """C (int) conversion: truncation toward zero."""
    return int(math.trunc(x))


def gammafn(x):
    ngam = 22
    xmin = -170.5674972726612
    xmax = 171.61447887182298
    xsml = 2.2474362225598545e-308
    if x != x:
        return x
    if x == 0 or (x < 0 and x == round(x)):
        return ML_NAN
    y = abs(x)
    if y <= 10:
        n = _c_int(x)
        if x < 0:
            n -= 1
        y = x - n
        n -= 1
        value = chebyshev_eval(_fma(y, 2, -1), _GAMCS, ngam) + .9375      # y * 2 - 1
        if n == 0:
            return value
        if n < 0:
            if y < xsml:
                return ML_POSINF if x > 0 else ML_NEGINF
            n = -n
            for i in range(n):
                value = _div(value, x + i)
            return value
        for i in range(1, n + 1):
            value *= (y + i)
        return value
    if x > xmax:
        return ML_POSINF
    if x < xmin:
        return 0.0
    if y <= 50 and y == _c_int(y):
        value = 1.0
        for i in range(2, _c_int(y)):
            value *= i
    else:
        # exp((y - 0.5) * log(y) - y + M_LN_SQRT_2PI + ((2*y == (int)2*y) ? stirlerr(y) : lgammacor(y)));
        # (int)2*y is ((int)2)*y, so the test is always true and stirlerr(y) is used.
        value = _exp(_fma(y - 0.5, _log(y), -y) + M_LN_SQRT_2PI + stirlerr(y))
    if x > 0:
        return value
    sinpiy = sinpi(y)
    if sinpiy == 0:
        return ML_POSINF
    return -M_PI / (y * sinpiy * value)


def lgammafn(x):
    """R: lgammafn(x) = log|Gamma(x)|."""
    xmax = 2.5327372760800758e+305
    if x != x:
        return x
    if x <= 0 and x == math.trunc(x):
        return ML_POSINF
    y = abs(x)
    if y < 1e-306:
        return -_log(y)
    if y <= 10:
        return _log(abs(gammafn(x)))
    if y > xmax:
        return ML_POSINF
    if x > 0:
        if x > 1e17:
            return x * (_log(x) - 1.)
        elif x > 4934720.:
            return _fma(x - 0.5, _log(x), M_LN_SQRT_2PI) - x       # M_LN_SQRT_2PI + (x - 0.5) * log(x) - x
        return _fma(x - 0.5, _log(x), M_LN_SQRT_2PI) - x + lgammacor(x)
    sinpiy = abs(sinpi(y))
    if sinpiy == 0:
        return ML_NAN
    # M_LN_SQRT_PId2 + (x - 0.5) * log(y) - x - log(sinpiy) - lgammacor(y)
    return _fma(x - 0.5, _log(y), M_LN_SQRT_PId2) - x - _log(sinpiy) - lgammacor(y)


_S = (0.083333333333333333333, 0.00277777777777777777778, 0.00079365079365079365079365,
      0.000595238095238095238095238, 0.0008417508417508417508417508, 0.0019175269175269175269175262,
      0.0064102564102564102564102561, 0.029550653594771241830065352, 0.17964437236883057316493850,
      1.3924322169059011164274315, 13.402864044168391994478957, 156.84828462600201730636509,
      2193.1033333333333333333333, 36108.771253724989357173269, 691472.26885131306710839498,
      15238221.539407416192283370, 382900751.39141414141414141)
_SFERR_HALVES = (
    0.0, 0.1534264097200273452913848, 0.0810614667953272582196702, 0.0548141210519176538961390,
    0.0413406959554092940938221, 0.03316287351993628748511048, 0.02767792568499833914878929,
    0.02374616365629749597132920, 0.02079067210376509311152277, 0.01848845053267318523077934,
    0.01664469118982119216319487, 0.01513497322191737887351255, 0.01387612882307074799874573,
    0.01281046524292022692424986, 0.01189670994589177009505572, 0.01110455975820691732662991,
    0.010411265261972096497478567, 0.009799416126158803298389475, 0.009255462182712732917728637,
    0.008768700134139385462952823, 0.008330563433362871256469318, 0.007934114564314020547248100,
    0.007573675487951840794972024, 0.007244554301320383179543912, 0.006942840107209529865664152,
    0.006665247032707682442354394, 0.006408994188004207068439631, 0.006171712263039457647532867,
    0.005951370112758847735624416, 0.005746216513010115682023589, 0.005554733551962801371038690)


def _stirl_series(n, nn, k):
    """(S0-(S1-(...(S[k-2] - S[k-1]/nn)/nn...)/nn)/nn)/n: the innermost S[k-1]/nn first, then outwards."""
    v = _S[k - 2] - _S[k - 1] / nn
    for j in range(k - 3, -1, -1):
        v = _S[j] - v / nn
    return v / n


def stirlerr(n):
    if n <= 23.5:
        nn = n + n
        if n <= 15. and nn == _c_int(nn):
            return _SFERR_HALVES[_c_int(nn)]
        if n <= 5.25:
            if n >= 1.:
                l_n = _log(n)
                # lgamma(n) + n*(1 - l_n) + ldexp(l_n - M_LN_2PI, -1)
                return _fma(n, 1 - l_n, _c_lgamma(n)) + math.ldexp(l_n - M_LN_2PI, -1)
            # lgamma1p(n) - (n + 0.5)*log(n) + n - M_LN_SQRT_2PI
            return _fma(-(n + 0.5), _log(n), lgamma1p(n)) + n - M_LN_SQRT_2PI
        nn = n * n
        if n > 12.8:
            return _stirl_series(n, nn, 7)
        if n > 12.3:
            return _stirl_series(n, nn, 8)
        if n > 8.9:
            return _stirl_series(n, nn, 9)
        if n > 7.3:
            return _stirl_series(n, nn, 11)
        if n > 6.6:
            return _stirl_series(n, nn, 13)
        if n > 6.1:
            return _stirl_series(n, nn, 15)
        return _stirl_series(n, nn, 17)
    nn = n * n
    if n > 15.7e6:
        return _S[0] / n
    if n > 6180:
        return _stirl_series(n, nn, 2)
    if n > 205:
        return _stirl_series(n, nn, 3)
    if n > 86:
        return _stirl_series(n, nn, 4)
    if n > 27:
        return _stirl_series(n, nn, 5)
    return _stirl_series(n, nn, 6)


# ------------------------------------------------------------------------------------------------------------------
# pgamma.c: logcf, log1pmx, lgamma1p
# ------------------------------------------------------------------------------------------------------------------
_SCALEFACTOR = 1.157920892373162e+77            # (2^32)^8 = 2^256
_M_CUTOFF = M_LN2 * DBL_MAX_EXP / DBL_EPSILON   # = 3.196577e18


def _logcf(x, i, d, eps):
    c1 = 2 * d
    c2 = i + d
    c4 = c2 + d
    a1 = c2
    b1 = i * _fma(-i, x, c2)                     # i * (c2 - i * x)
    b2 = d * d * x
    a2 = _fma(c4, c2, -b2)                       # c4 * c2 - b2
    b2 = _fma(c4, b1, -(i * b2))                 # c4 * b1 - i * b2
    while abs(_fma(a2, b1, -(a1 * b2))) > abs(eps * b1 * b2):   # fabs(a2 * b1 - a1 * b2) > fabs(eps * b1 * b2)
        c3 = c2 * c2 * x
        c2 += d
        c4 += d
        a1 = _fma(c4, a2, -(c3 * a1))            # c4 * a2 - c3 * a1
        b1 = _fma(c4, b2, -(c3 * b1))            # c4 * b2 - c3 * b1
        c3 = c1 * c1 * x
        c1 += d
        c4 += d
        a2 = _fma(c4, a1, -(c3 * a2))            # c4 * a1 - c3 * a2
        b2 = _fma(c4, b1, -(c3 * b2))            # c4 * b1 - c3 * b2
        if abs(b2) > _SCALEFACTOR:
            a1 /= _SCALEFACTOR
            b1 /= _SCALEFACTOR
            a2 /= _SCALEFACTOR
            b2 /= _SCALEFACTOR
        elif abs(b2) < 1 / _SCALEFACTOR:
            a1 *= _SCALEFACTOR
            b1 *= _SCALEFACTOR
            a2 *= _SCALEFACTOR
            b2 *= _SCALEFACTOR
    return a2 / b2


def log1pmx(x):
    """R: log1pmx(x) = log(1 + x) - x."""
    minLog1Value = -0.79149064
    if x > 1 or x < minLog1Value:
        return _log1p(x) - x
    r = x / (2 + x)
    y = r * r
    if abs(x) < 1e-2:
        two = 2.0
        # r * ((((two / 9 * y + two / 7) * y + two / 5) * y + two / 3) * y - x)
        return r * _fma(_fma(_fma(_fma(two / 9, y, two / 7), y, two / 5), y, two / 3), y, -x)
    tol_logcf = 1e-14
    return r * _fma(2 * y, _logcf(y, 3, 2, tol_logcf), -x)      # r * (2 * y * logcf (y, 3, 2, tol_logcf) - x)


_LG1P_COEFFS = (
    0.3224670334241132182362075833230126e-0, 0.6735230105319809513324605383715000e-1,
    0.2058080842778454787900092413529198e-1, 0.7385551028673985266273097291406834e-2,
    0.2890510330741523285752988298486755e-2, 0.1192753911703260977113935692828109e-2,
    0.5096695247430424223356548135815582e-3, 0.2231547584535793797614188036013401e-3,
    0.9945751278180853371459589003190170e-4, 0.4492623673813314170020750240635786e-4,
    0.2050721277567069155316650397830591e-4, 0.9439488275268395903987425104415055e-5,
    0.4374866789907487804181793223952411e-5, 0.2039215753801366236781900709670839e-5,
    0.9551412130407419832857179772951265e-6, 0.4492469198764566043294290331193655e-6,
    0.2120718480555466586923135901077628e-6, 0.1004322482396809960872083050053344e-6,
    0.4769810169363980565760193417246730e-7, 0.2271109460894316491031998116062124e-7,
    0.1083865921489695409107491757968159e-7, 0.5183475041970046655121248647057669e-8,
    0.2483674543802478317185008663991718e-8, 0.1192140140586091207442548202774640e-8,
    0.5731367241678862013330194857961011e-9, 0.2759522885124233145178149692816341e-9,
    0.1330476437424448948149715720858008e-9, 0.6422964563838100022082448087644648e-10,
    0.3104424774732227276239215783404066e-10, 0.1502138408075414217093301048780668e-10,
    0.7275974480239079662504549924814047e-11, 0.3527742476575915083615072228655483e-11,
    0.1711991790559617908601084114443031e-11, 0.8315385841420284819798357793954418e-12,
    0.4042200525289440065536008957032895e-12, 0.1966475631096616490411045679010286e-12,
    0.9573630387838555763782200936508615e-13, 0.4664076026428374224576492565974577e-13,
    0.2273736960065972320633279596737272e-13, 0.1109139947083452201658320007192334e-13)


def lgamma1p(a):
    """R: lgamma1p(a) = log(gamma(a + 1)), accurate also for small a."""
    if abs(a) >= 0.5:
        return lgammafn(a + 1)
    eulers_const = 0.5772156649015328606065120900824024
    N = 40
    c = 0.2273736845824652515226821577978691e-12
    tol_logcf = 1e-14
    lgam = c * _logcf(-a / 2, N + 2, 1, tol_logcf)
    for i in range(N - 1, -1, -1):
        lgam = _fma(-a, lgam, _LG1P_COEFFS[i])                    # coeffs[i] - a * lgam
    return _fma(_fma(a, lgam, -eulers_const), a, -log1pmx(a))     # (a * lgam - eulers_const) * a - log1pmx (a)


# ------------------------------------------------------------------------------------------------------------------
# bd0.c: ebd0 ; dpois.c: dpois_raw
# ------------------------------------------------------------------------------------------------------------------
_BD0_SCALE_HEX = (
    ("+0x1.62e430p-1", "-0x1.05c610p-29", "-0x1.950d88p-54", "+0x1.d9cc02p-79"),
    ("+0x1.5ee02cp-1", "-0x1.6dbe98p-25", "-0x1.51e540p-50", "+0x1.2bfa48p-74"),
    ("+0x1.5ad404p-1", "+0x1.86b3e4p-26", "+0x1.9f6534p-50", "+0x1.54be04p-74"),
    ("+0x1.570124p-1", "-0x1.9ed750p-25", "-0x1.f37dd0p-51", "+0x1.10b770p-77"),
    ("+0x1.5326e4p-1", "-0x1.9b9874p-25", "-0x1.378194p-49", "+0x1.56feb2p-74"),
    ("+0x1.4f4528p-1", "+0x1.aca70cp-28", "+0x1.103e74p-53", "+0x1.9c410ap-81"),
    ("+0x1.4b5bd8p-1", "-0x1.6a91d8p-25", "-0x1.8e43d0p-50", "-0x1.afba9ep-77"),
    ("+0x1.47ae54p-1", "-0x1.abb51cp-25", "+0x1.19b798p-51", "+0x1.45e09cp-76"),
    ("+0x1.43fa00p-1", "-0x1.d06318p-25", "-0x1.8858d8p-49", "-0x1.1927c4p-75"),
    ("+0x1.3ffa40p-1", "+0x1.1a427cp-25", "+0x1.151640p-53", "-0x1.4f5606p-77"),
    ("+0x1.3c7c80p-1", "-0x1.19bf48p-34", "+0x1.05fc94p-58", "-0x1.c096fcp-82"),
    ("+0x1.38b320p-1", "+0x1.6b5778p-25", "+0x1.be38d0p-50", "-0x1.075e96p-74"),
    ("+0x1.34e288p-1", "+0x1.d9ce1cp-25", "+0x1.316eb8p-49", "+0x1.2d885cp-73"),
    ("+0x1.315124p-1", "+0x1.c2fc60p-29", "-0x1.4396fcp-53", "+0x1.acf376p-78"),
    ("+0x1.2db954p-1", "+0x1.720de4p-25", "-0x1.d39b04p-49", "-0x1.f11176p-76"),
    ("+0x1.2a1b08p-1", "-0x1.562494p-25", "+0x1.a7863cp-49", "+0x1.85dd64p-73"),
    ("+0x1.267620p-1", "+0x1.3430e0p-29", "-0x1.96a958p-56", "+0x1.f8e636p-82"),
    ("+0x1.23130cp-1", "+0x1.7bebf4p-25", "+0x1.416f1cp-52", "-0x1.78dd36p-77"),
    ("+0x1.1faa34p-1", "+0x1.70e128p-26", "+0x1.81817cp-50", "-0x1.c2179cp-76"),
    ("+0x1.1bf204p-1", "+0x1.3a9620p-28", "+0x1.2f94c0p-52", "+0x1.9096c0p-76"),
    ("+0x1.187ce4p-1", "-0x1.077870p-27", "+0x1.655a80p-51", "+0x1.eaafd6p-78"),
    ("+0x1.1501c0p-1", "-0x1.406cacp-25", "-0x1.e72290p-49", "+0x1.5dd800p-73"),
    ("+0x1.11cb80p-1", "+0x1.787cd0p-25", "-0x1.efdc78p-51", "-0x1.5380cep-77"),
    ("+0x1.0e4498p-1", "+0x1.747324p-27", "-0x1.024548p-51", "+0x1.77a5a6p-75"),
    ("+0x1.0b036cp-1", "+0x1.690c74p-25", "+0x1.5d0cc4p-50", "-0x1.c0e23cp-76"),
    ("+0x1.077070p-1", "-0x1.a769bcp-27", "+0x1.452234p-52", "+0x1.6ba668p-76"),
    ("+0x1.04240cp-1", "-0x1.a686acp-27", "-0x1.ef46b0p-52", "-0x1.5ce10cp-76"),
    ("+0x1.00d22cp-1", "+0x1.fc0e10p-25", "+0x1.6ee034p-50", "-0x1.19a2ccp-74"),
    ("+0x1.faf588p-2", "+0x1.ef1e64p-27", "-0x1.26504cp-54", "-0x1.b15792p-82"),
    ("+0x1.f4d87cp-2", "+0x1.d7b980p-26", "-0x1.a114d8p-50", "+0x1.9758c6p-75"),
    ("+0x1.ee1414p-2", "+0x1.2ec060p-26", "+0x1.dc00fcp-52", "+0x1.f8833cp-76"),
    ("+0x1.e7e32cp-2", "-0x1.ac796cp-27", "-0x1.a68818p-54", "+0x1.235d02p-78"),
    ("+0x1.e108a0p-2", "-0x1.768ba4p-28", "-0x1.f050a8p-52", "+0x1.00d632p-82"),
    ("+0x1.dac354p-2", "-0x1.d3a6acp-30", "+0x1.18734cp-57", "-0x1.f97902p-83"),
    ("+0x1.d47424p-2", "+0x1.7dbbacp-31", "-0x1.d5ada4p-56", "+0x1.56fcaap-81"),
    ("+0x1.ce1af0p-2", "+0x1.70be7cp-27", "+0x1.6f6fa4p-51", "+0x1.7955a2p-75"),
    ("+0x1.c7b798p-2", "+0x1.ec36ecp-26", "-0x1.07e294p-50", "-0x1.ca183cp-75"),
    ("+0x1.c1ef04p-2", "+0x1.c1dfd4p-26", "+0x1.888eecp-50", "-0x1.fd6b86p-75"),
    ("+0x1.bb7810p-2", "+0x1.478bfcp-26", "+0x1.245b8cp-50", "+0x1.ea9d52p-74"),
    ("+0x1.b59da0p-2", "-0x1.882b08p-27", "+0x1.31573cp-53", "-0x1.8c249ap-77"),
    ("+0x1.af1294p-2", "-0x1.b710f4p-27", "+0x1.622670p-51", "+0x1.128578p-76"),
    ("+0x1.a925d4p-2", "-0x1.0ae750p-27", "+0x1.574ed4p-51", "+0x1.084996p-75"),
    ("+0x1.a33040p-2", "+0x1.027d30p-29", "+0x1.b9a550p-53", "-0x1.b2e38ap-78"),
    ("+0x1.9d31c0p-2", "-0x1.5ec12cp-26", "-0x1.5245e0p-52", "+0x1.2522d0p-79"),
    ("+0x1.972a34p-2", "+0x1.135158p-30", "+0x1.a5c09cp-56", "+0x1.24b70ep-80"),
    ("+0x1.911984p-2", "+0x1.0995d4p-26", "+0x1.3bfb5cp-50", "+0x1.2c9dd6p-75"),
    ("+0x1.8bad98p-2", "-0x1.1d6144p-29", "+0x1.5b9208p-53", "+0x1.1ec158p-77"),
    ("+0x1.858b58p-2", "-0x1.1b4678p-27", "+0x1.56cab4p-53", "-0x1.2fdc0cp-78"),
    ("+0x1.7f5fa0p-2", "+0x1.3aaf48p-27", "+0x1.461964p-51", "+0x1.4ae476p-75"),
    ("+0x1.79db68p-2", "-0x1.7e5054p-26", "+0x1.673750p-51", "-0x1.a11f7ap-76"),
    ("+0x1.744f88p-2", "-0x1.cc0e18p-26", "-0x1.1e9d18p-50", "-0x1.6c06bcp-78"),
    ("+0x1.6e08ecp-2", "-0x1.5d45e0p-26", "-0x1.c73ec8p-50", "+0x1.318d72p-74"),
    ("+0x1.686c80p-2", "+0x1.e9b14cp-26", "-0x1.13bbd4p-50", "-0x1.efeb1cp-78"),
    ("+0x1.62c830p-2", "-0x1.a8c70cp-27", "-0x1.5a1214p-51", "-0x1.bab3fcp-79"),
    ("+0x1.5d1bdcp-2", "-0x1.4fec6cp-31", "+0x1.423638p-56", "+0x1.ee3feep-83"),
    ("+0x1.576770p-2", "+0x1.7455a8p-26", "-0x1.3ab654p-50", "-0x1.26be4cp-75"),
    ("+0x1.5262e0p-2", "-0x1.146778p-26", "-0x1.b9f708p-52", "-0x1.294018p-77"),
    ("+0x1.4c9f08p-2", "+0x1.e152c4p-26", "-0x1.dde710p-53", "+0x1.fd2208p-77"),
    ("+0x1.46d2d8p-2", "+0x1.c28058p-26", "-0x1.936284p-50", "+0x1.9fdd68p-74"),
    ("+0x1.41b940p-2", "+0x1.cce0c0p-26", "-0x1.1a4050p-50", "+0x1.bc0376p-76"),
    ("+0x1.3bdd24p-2", "+0x1.d6296cp-27", "+0x1.425b48p-51", "-0x1.cddb2cp-77"),
    ("+0x1.36b578p-2", "-0x1.287ddcp-27", "-0x1.2d0f4cp-51", "+0x1.38447ep-75"),
    ("+0x1.31871cp-2", "+0x1.2a8830p-27", "+0x1.3eae54p-52", "-0x1.898136p-77"),
    ("+0x1.2b9304p-2", "-0x1.51d8b8p-28", "+0x1.27694cp-52", "-0x1.fd852ap-76"),
    ("+0x1.265620p-2", "-0x1.d98f3cp-27", "+0x1.a44338p-51", "-0x1.56e85ep-78"),
    ("+0x1.211254p-2", "+0x1.986160p-26", "+0x1.73c5d0p-51", "+0x1.4a861ep-75"),
    ("+0x1.1bc794p-2", "+0x1.fa3918p-27", "+0x1.879c5cp-51", "+0x1.16107cp-78"),
    ("+0x1.1675ccp-2", "-0x1.4545a0p-26", "+0x1.c07398p-51", "+0x1.f55c42p-76"),
    ("+0x1.111ce4p-2", "+0x1.f72670p-37", "-0x1.b84b5cp-61", "+0x1.a4a4dcp-85"),
    ("+0x1.0c81d4p-2", "+0x1.0c150cp-27", "+0x1.218600p-51", "-0x1.d17312p-76"),
    ("+0x1.071b84p-2", "+0x1.fcd590p-26", "+0x1.a3a2e0p-51", "+0x1.fe5ef8p-76"),
    ("+0x1.01ade4p-2", "-0x1.bb1844p-28", "+0x1.db3cccp-52", "+0x1.1f56fcp-77"),
    ("+0x1.fa01c4p-3", "-0x1.12a0d0p-29", "-0x1.f71fb0p-54", "+0x1.e287a4p-78"),
    ("+0x1.ef0adcp-3", "+0x1.7b8b28p-28", "-0x1.35bce4p-52", "-0x1.abc8f8p-79"),
    ("+0x1.e598ecp-3", "+0x1.5a87e4p-27", "-0x1.134bd0p-51", "+0x1.c2cebep-76"),
    ("+0x1.da85d8p-3", "-0x1.df31b0p-27", "+0x1.94c16cp-57", "+0x1.8fd7eap-82"),
    ("+0x1.d0fb80p-3", "-0x1.bb5434p-28", "-0x1.ea5640p-52", "-0x1.8ceca4p-77"),
    ("+0x1.c765b8p-3", "+0x1.e4d68cp-27", "+0x1.5b59b4p-51", "+0x1.76f6c4p-76"),
    ("+0x1.bdc46cp-3", "-0x1.1cbb50p-27", "+0x1.2da010p-51", "+0x1.eb282cp-75"),
    ("+0x1.b27980p-3", "-0x1.1b9ce0p-27", "+0x1.7756f8p-52", "+0x1.2ff572p-76"),
    ("+0x1.a8bed0p-3", "-0x1.bbe874p-30", "+0x1.85cf20p-56", "+0x1.b9cf18p-80"),
    ("+0x1.9ef83cp-3", "+0x1.2769a4p-27", "-0x1.85bda0p-52", "+0x1.8c8018p-79"),
    ("+0x1.9525a8p-3", "+0x1.cf456cp-27", "-0x1.7137d8p-52", "-0x1.f158e8p-76"),
    ("+0x1.8b46f8p-3", "+0x1.11b12cp-30", "+0x1.9f2104p-54", "-0x1.22836ep-78"),
    ("+0x1.83040cp-3", "+0x1.2379e4p-28", "+0x1.b71c70p-52", "-0x1.990cdep-76"),
    ("+0x1.790ed4p-3", "+0x1.dc4c68p-28", "-0x1.910ac8p-52", "+0x1.dd1bd6p-76"),
    ("+0x1.6f0d28p-3", "+0x1.5cad68p-28", "+0x1.737c94p-52", "-0x1.9184bap-77"),
    ("+0x1.64fee8p-3", "+0x1.04bf88p-28", "+0x1.6fca28p-52", "+0x1.8884a8p-76"),
    ("+0x1.5c9400p-3", "+0x1.d65cb0p-29", "-0x1.b2919cp-53", "+0x1.b99bcep-77"),
    ("+0x1.526e60p-3", "-0x1.c5e4bcp-27", "-0x1.0ba380p-52", "+0x1.d6e3ccp-79"),
    ("+0x1.483bccp-3", "+0x1.9cdc7cp-28", "-0x1.5ad8dcp-54", "-0x1.392d3cp-83"),
    ("+0x1.3fb25cp-3", "-0x1.a6ad74p-27", "+0x1.5be6b4p-52", "-0x1.4e0114p-77"),
    ("+0x1.371fc4p-3", "-0x1.fe1708p-27", "-0x1.78864cp-52", "-0x1.27543ap-76"),
    ("+0x1.2cca10p-3", "-0x1.4141b4p-28", "-0x1.ef191cp-52", "+0x1.00ee08p-76"),
    ("+0x1.242310p-3", "+0x1.3ba510p-27", "-0x1.d003c8p-51", "+0x1.162640p-76"),
    ("+0x1.1b72acp-3", "+0x1.52f67cp-27", "-0x1.fd6fa0p-51", "+0x1.1a3966p-77"),
    ("+0x1.10f8e4p-3", "+0x1.129cd8p-30", "+0x1.31ef30p-55", "+0x1.a73e38p-79"),
    ("+0x1.08338cp-3", "-0x1.005d7cp-27", "-0x1.661a9cp-51", "+0x1.1f138ap-79"),
    ("+0x1.fec914p-4", "-0x1.c482a8p-29", "-0x1.55746cp-54", "+0x1.99f932p-80"),
    ("+0x1.ed1794p-4", "+0x1.d06f00p-29", "+0x1.75e45cp-53", "-0x1.d0483ep-78"),
    ("+0x1.db5270p-4", "+0x1.87d928p-32", "-0x1.0f52a4p-57", "+0x1.81f4a6p-84"),
    ("+0x1.c97978p-4", "+0x1.af1d24p-29", "-0x1.0977d0p-60", "-0x1.8839d0p-84"),
    ("+0x1.b78c84p-4", "-0x1.44f124p-28", "-0x1.ef7bc4p-52", "+0x1.9e0650p-78"),
    ("+0x1.a58b60p-4", "+0x1.856464p-29", "+0x1.c651d0p-55", "+0x1.b06b0cp-79"),
    ("+0x1.9375e4p-4", "+0x1.5595ecp-28", "+0x1.dc3738p-52", "+0x1.86c89ap-81"),
    ("+0x1.814be4p-4", "-0x1.c073fcp-28", "-0x1.371f88p-53", "-0x1.5f4080p-77"),
    ("+0x1.6f0d28p-4", "+0x1.5cad68p-29", "+0x1.737c94p-53", "-0x1.9184bap-78"),
    ("+0x1.60658cp-4", "-0x1.6c8af4p-28", "+0x1.d8ef74p-55", "+0x1.c4f792p-80"),
    ("+0x1.4e0110p-4", "+0x1.146b5cp-29", "+0x1.73f7ccp-54", "-0x1.d28db8p-79"),
    ("+0x1.3b8758p-4", "+0x1.8b1b70p-28", "-0x1.20aca4p-52", "-0x1.651894p-76"),
    ("+0x1.28f834p-4", "+0x1.43b6a4p-30", "-0x1.452af8p-55", "+0x1.976892p-80"),
    ("+0x1.1a0fbcp-4", "-0x1.e4075cp-28", "+0x1.1fe618p-52", "+0x1.9d6dc2p-77"),
    ("+0x1.075984p-4", "-0x1.4ce370p-29", "-0x1.d9fc98p-53", "+0x1.4ccf12p-77"),
    ("+0x1.f0a30cp-5", "+0x1.162a68p-37", "-0x1.e83368p-61", "-0x1.d222a6p-86"),
    ("+0x1.cae730p-5", "-0x1.1a8f7cp-31", "-0x1.5f9014p-55", "+0x1.2720c0p-79"),
    ("+0x1.ac9724p-5", "-0x1.e8ee08p-29", "+0x1.a7de04p-54", "-0x1.9bba74p-78"),
    ("+0x1.868a84p-5", "-0x1.ef8128p-30", "+0x1.dc5eccp-54", "-0x1.58d250p-79"),
    ("+0x1.67f950p-5", "-0x1.ed684cp-30", "-0x1.f060c0p-55", "-0x1.b1294cp-80"),
    ("+0x1.494accp-5", "+0x1.a6c890p-32", "-0x1.c3ad48p-56", "-0x1.6dc66cp-84"),
    ("+0x1.22c71cp-5", "-0x1.8abe2cp-32", "-0x1.7e7078p-56", "-0x1.ddc3dcp-86"),
    ("+0x1.03d5d8p-5", "+0x1.79cfbcp-31", "-0x1.da7c4cp-58", "+0x1.4e7582p-83"),
    ("+0x1.c98d18p-6", "+0x1.a01904p-31", "-0x1.854164p-55", "+0x1.883c36p-79"),
    ("+0x1.8b31fcp-6", "-0x1.356500p-30", "+0x1.c3ab48p-55", "+0x1.b69bdap-80"),
    ("+0x1.3cea44p-6", "+0x1.a352bcp-33", "-0x1.8865acp-57", "-0x1.48159cp-81"),
    ("+0x1.fc0a8cp-7", "-0x1.e07f84p-32", "+0x1.e7cf6cp-58", "+0x1.3a69c0p-82"),
    ("+0x1.7dc474p-7", "+0x1.f810a8p-31", "-0x1.245b5cp-56", "-0x1.a1f4f8p-80"),
    ("+0x1.fe02a8p-8", "-0x1.4ef988p-32", "+0x1.1f86ecp-57", "+0x1.20723cp-81"),
    ("+0x1.ff00acp-9", "-0x1.d4ef44p-33", "+0x1.2821acp-63", "+0x1.5a6d32p-87"),
    ("0", "0", "0", "0"),
)
_BD0_SCALE = tuple(tuple(0.0 if v == "0" else float.fromhex(v) for v in row) for row in _BD0_SCALE_HEX)


def ebd0(x, M):
    """R: ebd0(x, M, &yh, &yl): x * log(x / M) + (M - x) as the pair (yh, yl)."""
    Sb = 10
    S = float(1 << Sb)
    N = 128
    yl = yh = 0.0
    if x == M:
        return yh, yl
    if x == 0:
        return M, yl
    if M == 0:
        return ML_POSINF, yl
    if _div(M, x) == ML_POSINF:
        return M, yl
    r, e = math.frexp(M / x)
    if M_LN2 * float(-e) > 1. + DBL_MAX / x:
        return ML_POSINF, yl
    i = _c_int(math.floor(_fma(r - 0.5, float(2 * N), 0.5)))   # (int) floor ((r - 0.5) * (2 * N) + 0.5)
    f = math.floor(S / (0.5 + i / (2.0 * N)) + 0.5)
    fg = math.ldexp(f, -(e + Sb))
    if fg == ML_POSINF:
        return fg, yl

    def add1(d, yh, yl):
        d1 = math.floor(d + 0.5)
        d2 = d - d1
        return yh + d1, yl + d2

    yh, yl = add1(-x * log1pmx(_fma(M, fg, -x) / x), yh, yl)    # -x * log1pmx ((M * fg - x) / x)
    if fg == 1:
        return yh, yl
    for j in range(4):
        yh, yl = add1(x * _BD0_SCALE[i][j], yh, yl)
        yh, yl = add1(-x * _BD0_SCALE[0][j] * e, yh, yl)
        if not math.isfinite(yh):
            return ML_POSINF, 0.0
    yh, yl = add1(M, yh, yl)
    yh, yl = add1(-M * fg, yh, yl)
    return yh, yl


_M_SQRT_2PI = 2.50662827463100050241576528481104525301
_X_LRG = 2.86111748575702815380240589208115399625e+307


def dpois_raw(x, lam, give_log):
    if lam == 0:
        return (0. if give_log else 1.) if x == 0 else (ML_NEGINF if give_log else 0.)
    if not math.isfinite(lam):
        return ML_NEGINF if give_log else 0.
    if x < 0:
        return ML_NEGINF if give_log else 0.
    if x <= lam * DBL_MIN:
        return -lam if give_log else _exp(-lam)
    if lam < x * DBL_MIN:
        if not math.isfinite(x):
            return ML_NEGINF if give_log else 0.
        v = _fma(x, _log(lam), -lam) - lgammafn(x + 1)            # -lambda + x*log(lambda) -lgammafn(x+1)
        return v if give_log else _exp(v)
    yh, yl = ebd0(x, lam)
    yl += stirlerr(x)
    Lrg_x = x >= _X_LRG
    r = _M_SQRT_2PI * _sqrt(x) if Lrg_x else M_2PI * x
    if give_log:
        # -yl - yh - (Lrg_x ? log(r) : 0.5 * log(r)): the ?: operand is not contracted
        return -yl - yh - (_log(r) if Lrg_x else 0.5 * _log(r))
    return _exp(-yl) * _exp(-yh) / (r if Lrg_x else _sqrt(r))


def dgamma(x, shape, scale, give_log):
    if x != x or shape != shape or scale != scale:
        return x + shape + scale
    if shape < 0 or scale <= 0:
        return ML_NAN
    if x < 0:
        return ML_NEGINF if give_log else 0.
    if shape == 0:
        return ML_POSINF if x == 0 else (ML_NEGINF if give_log else 0.)
    if x == 0:
        if shape < 1:
            return ML_POSINF
        if shape > 1:
            return ML_NEGINF if give_log else 0.
        return -_log(scale) if give_log else 1 / scale
    if shape < 1:
        pr = dpois_raw(shape, x / scale, give_log)
        if give_log:
            return pr + (_log(shape / x) if math.isfinite(shape / x) else _log(shape) - _log(x))
        return pr * shape / x
    pr = dpois_raw(shape - 1, x / scale, give_log)
    return pr - _log(scale) if give_log else pr / scale


# ------------------------------------------------------------------------------------------------------------------
# dnorm.c, pnorm.c, qnorm.c
# ------------------------------------------------------------------------------------------------------------------
def dnorm(x, mu, sigma, give_log):
    if x != x or mu != mu or sigma != sigma:
        return x + mu + sigma
    if sigma < 0:
        return ML_NAN
    if not math.isfinite(sigma):
        return ML_NEGINF if give_log else 0.
    if not math.isfinite(x) and mu == x:
        return ML_NAN
    if sigma == 0:
        return ML_POSINF if x == mu else (ML_NEGINF if give_log else 0.)
    x = (x - mu) / sigma
    if not math.isfinite(x):
        return ML_NEGINF if give_log else 0.
    x = abs(x)
    if x >= 2 * math.sqrt(DBL_MAX):
        return ML_NEGINF if give_log else 0.
    if give_log:
        return -(_fma(0.5 * x, x, M_LN_SQRT_2PI) + _log(sigma))    # -(M_LN_SQRT_2PI + 0.5 * x * x + log(sigma))
    if x < 5:
        return M_1_SQRT_2PI * _exp(-0.5 * x * x) / sigma
    if x > math.sqrt(-2 * M_LN2 * (-1021 + 1 - 53)):
        return 0.
    x1 = math.ldexp(round(math.ldexp(x, 16)), -16)      # R_forceint = nearbyint (ties to even) = Python round
    x2 = x - x1
    return M_1_SQRT_2PI / sigma * (_exp(-0.5 * x1 * x1) * _exp(_fma(-0.5, x2, -x1) * x2))


_PA = (2.2352520354606839287, 161.02823106855587881, 1067.6894854603709582, 18154.981253343561249,
       0.065682337918207449113)
_PB = (47.20258190468824187, 976.09855173777669322, 10260.932208618978205, 45507.789335026729956)
_PC = (0.39894151208813466764, 8.8831497943883759412, 93.506656132177855979, 597.27027639480026226,
       2494.5375852903726711, 6848.1904505362823326, 11602.651437647350124, 9842.7148383839780218,
       1.0765576773720192317e-8)
_PD = (22.266688044328115691, 235.38790178262499861, 1519.377599407554805, 6485.558298266760755,
       18615.571640885098091, 34900.952721145977266, 38912.003286093271411, 19685.429676859990727)
_PP = (0.21589853405795699, 0.1274011611602473639, 0.022235277870649807, 0.001421619193227893466,
       2.9112874951168792e-5, 0.02307344176494017303)
_PQ = (1.28426009614491121, 0.468238212480865118, 0.0659881378689285515, 0.00378239633202758244,
       7.29751555083966205e-5)


def pnorm_both(x, i_tail, log_p):
    """R: pnorm_both(x, &cum, &ccum, i_tail, log_p); returns (cum, ccum) (None where R leaves it unset)."""
    if x != x:
        return x, x
    cum = ccum = None
    eps = DBL_EPSILON * 0.5
    lower = i_tail != 1
    upper = i_tail != 0
    y = abs(x)

    def do_del(X, temp):
        xsq = math.ldexp(math.trunc(math.ldexp(X, 4)), -4)
        dl = (X - xsq) * (X + xsq)
        c = cc = None
        if log_p:
            c = _fma(-xsq, math.ldexp(xsq, -1), -math.ldexp(dl, -1)) + _log(temp)   # (-xsq * d_2(xsq)) -d_2(del) + log(temp)
            if (lower and x > 0.) or (upper and x <= 0.):
                cc = _log1p(-_exp(-xsq * math.ldexp(xsq, -1)) * _exp(-math.ldexp(dl, -1)) * temp)
        else:
            c = _exp(-xsq * math.ldexp(xsq, -1)) * _exp(-math.ldexp(dl, -1)) * temp
            cc = 1.0 - c
        return c, cc

    def swap(c, cc):
        if x > 0.:
            temp = c
            if lower:
                c = cc
            cc = temp
        return c, cc

    if y <= 0.67448975:
        if y > eps:
            xsq = x * x
            xnum = _PA[4] * xsq
            xden = xsq
            for i in range(3):
                xnum = (xnum + _PA[i]) * xsq
                xden = (xden + _PB[i]) * xsq
        else:
            xnum = xden = 0.0
        temp = x * (xnum + _PA[3]) / (xden + _PB[3])
        if lower:
            cum = 0.5 + temp
        if upper:
            ccum = 0.5 - temp
        if log_p:
            if lower:
                cum = _log(cum)
            if upper:
                ccum = _log(ccum)
    elif y <= M_SQRT_32:
        xnum = _PC[8] * y
        xden = y
        for i in range(7):
            xnum = (xnum + _PC[i]) * y
            xden = (xden + _PD[i]) * y
        temp = (xnum + _PC[7]) / (xden + _PD[7])
        cum, ccum = do_del(y, temp)
        cum, ccum = swap(cum, ccum)
    elif (log_p and y < 1e170) or (lower and -38.4674 < x < 8.2924) or (upper and -8.2924 < x < 38.4674):
        xsq = 1.0 / (x * x)
        xnum = _PP[5] * xsq
        xden = xsq
        for i in range(4):
            xnum = (xnum + _PP[i]) * xsq
            xden = (xden + _PQ[i]) * xsq
        temp = xsq * (xnum + _PP[4]) / (xden + _PQ[4])
        temp = (M_1_SQRT_2PI - temp) / y
        cum, ccum = do_del(x, temp)
        cum, ccum = swap(cum, ccum)
    else:
        if x > 0:
            cum, ccum = (0. if log_p else 1.), (ML_NEGINF if log_p else 0.)
        else:
            cum, ccum = (ML_NEGINF if log_p else 0.), (0. if log_p else 1.)
    return cum, ccum


def pnorm(x, mu, sigma, lower_tail, log_p):
    """R: pnorm5(x, mu, sigma, lower_tail, log_p)."""
    if x != x or mu != mu or sigma != sigma:
        return x + mu + sigma
    if not math.isfinite(x) and mu == x:
        return ML_NAN
    R_DT_0 = (ML_NEGINF if log_p else 0.) if lower_tail else (0. if log_p else 1.)
    R_DT_1 = (0. if log_p else 1.) if lower_tail else (ML_NEGINF if log_p else 0.)
    if sigma <= 0:
        if sigma < 0:
            return ML_NAN
        return R_DT_0 if x < mu else R_DT_1
    p = (x - mu) / sigma
    if not math.isfinite(p):
        return R_DT_0 if x < mu else R_DT_1
    cum, ccum = pnorm_both(p, 0 if lower_tail else 1, log_p)
    return cum if lower_tail else ccum


def _horner(r, coefs):
    """(((c0 * r + c1) * r + c2) * r ...): each step a contracted multiply-add."""
    v = _fma(r, coefs[0], coefs[1])
    for c in coefs[2:]:
        v = _fma(v, r, c)
    return v


def qnorm(p, mu, sigma, lower_tail, log_p):
    """R: qnorm5(p, mu, sigma, lower_tail, log_p) (AS 241 with R's extreme-tail extension)."""
    if p != p or mu != mu or sigma != sigma:
        return p + mu + sigma
    if log_p:
        if p > 0:
            return ML_NAN
        if p == 0:
            return ML_POSINF if lower_tail else ML_NEGINF
        if p == ML_NEGINF:
            return ML_NEGINF if lower_tail else ML_POSINF
    else:
        if p < 0 or p > 1:
            return ML_NAN
        if p == 0:
            return ML_NEGINF if lower_tail else ML_POSINF
        if p == 1:
            return ML_POSINF if lower_tail else ML_NEGINF
    if sigma < 0:
        return ML_NAN
    if sigma == 0:
        return mu
    if log_p:
        p_ = _exp(p) if lower_tail else -_expm1(p)
    else:
        p_ = p if lower_tail else (0.5 - p + 0.5)
    q = p_ - 0.5
    if abs(q) <= .425:
        r = _fma(-q, q, .180625)                                  # .180625 - q * q
        val = q * _horner(r, (2509.0809287301226727, 33430.575583588128105, 67265.770927008700853,
                              45921.953931549871457, 13731.693765509461125, 1971.5909503065514427,
                              133.14166789178437745, 3.387132872796366608)) \
            / _horner(r, (5226.495278852854561, 28729.085735721942674, 39307.89580009271061,
                          21213.794301586595867, 5394.1960214247511077, 687.1870074920579083,
                          42.313330701600911252, 1.))
    else:
        if log_p and ((lower_tail and q <= 0) or (not lower_tail and q > 0)):
            lp = p
        else:
            if q > 0:      # R_DT_CIv(p)
                pc = ((-_expm1(p) if lower_tail else _exp(p)) if log_p else ((0.5 - p + 0.5) if lower_tail else p))
            else:
                pc = p_
            lp = _log(pc)
        r = _sqrt(-lp)
        if r <= 5.:
            r += -1.6
            val = _horner(r, (7.7454501427834140764e-4, .0227238449892691845833, .24178072517745061177,
                              1.27045825245236838258, 3.64784832476320460504, 5.7694972214606914055,
                              4.6303378461565452959, 1.42343711074968357734)) \
                / _horner(r, (1.05075007164441684324e-9, 5.475938084995344946e-4, .0151986665636164571966,
                              .14810397642748007459, .68976733498510000455, 1.6763848301838038494,
                              2.05319162663775882187, 1.))
        elif r <= 27:
            r += -5.
            val = _horner(r, (2.01033439929228813265e-7, 2.71155556874348757815e-5, .0012426609473880784386,
                              .026532189526576123093, .29656057182850489123, 1.7848265399172913358,
                              5.4637849111641143699, 6.6579046435011037772)) \
                / _horner(r, (2.04426310338993978564e-15, 1.4215117583164458887e-7, 1.8463183175100546818e-5,
                              7.868691311456132591e-4, .0148753612908506148525, .13692988092273580531,
                              .59983220655588793769, 1.))
        else:
            if r >= 6.4e8:
                val = r * M_SQRT2
            else:
                s2 = -math.ldexp(lp, 1)
                x2 = s2 - _log(M_2PI * s2)
                if r < 36000.:
                    x2 = s2 - _log(M_2PI * x2) - 2. / (2. + x2)
                    if r < 840.:
                        x2 = _fma(2, _log1p(-(1 - 1 / (4 + x2)) / (2. + x2)), s2 - _log(M_2PI * x2))
                        if r < 109.:
                            x2 = _fma(2, _log1p(-(1 - (1 - 5 / (6 + x2)) / (4. + x2)) / (2. + x2)),
                                      s2 - _log(M_2PI * x2))
                            if r < 55.:
                                x2 = _fma(2, _log1p(-(1 - (1 - (5 - 9 / (8. + x2)) / (6. + x2)) / (4. + x2))
                                                    / (2. + x2)), s2 - _log(M_2PI * x2))
                val = _sqrt(x2)
        if q < 0.0:
            val = -val
    return _fma(sigma, val, mu)                                   # mu + sigma * val


# ------------------------------------------------------------------------------------------------------------------
# pgamma.c
# ------------------------------------------------------------------------------------------------------------------
def _dpois_wrap(x_plus_1, lam, give_log):
    if not math.isfinite(lam):
        return ML_NEGINF if give_log else 0.
    if x_plus_1 > 1:
        return dpois_raw(x_plus_1 - 1, lam, give_log)
    if lam > abs(x_plus_1 - 1) * _M_CUTOFF:
        v = -lam - lgammafn(x_plus_1)
        return v if give_log else _exp(v)
    d = dpois_raw(x_plus_1, lam, give_log)
    return d + _log(x_plus_1 / lam) if give_log else d * (x_plus_1 / lam)


def _pgamma_smallx(x, alph, lower_tail, log_p):
    sum_ = 0.0
    c = alph
    n = 0.0
    while True:
        n += 1
        c *= -x / n
        term = c / (alph + n)
        sum_ += term
        if not (abs(term) > DBL_EPSILON * abs(sum_)):
            break
    if lower_tail:
        f1 = _log1p(sum_) if log_p else 1 + sum_
        if alph > 1:
            f2 = dpois_raw(alph, x, log_p)
            f2 = f2 + x if log_p else f2 * _exp(x)
        elif log_p:
            f2 = _fma(alph, _log(x), -lgamma1p(alph))            # alph * log (x) - lgamma1p (alph)
        else:
            f2 = _pow(x, alph) / _exp(lgamma1p(alph))
        return f1 + f2 if log_p else f1 * f2
    lf2 = _fma(alph, _log(x), -lgamma1p(alph))                     # alph * log (x) - lgamma1p (alph)
    if log_p:
        return _R_Log1_Exp(_log1p(sum_) + lf2)
    f1m1 = sum_
    f2m1 = _expm1(lf2)
    return -_fma(f1m1, f2m1, f1m1 + f2m1)                          # -(f1m1 + f2m1 + f1m1 * f2m1)


def _pd_upper_series(x, y, log_p):
    term = x / y
    sum_ = term
    while True:
        y += 1
        term *= x / y
        sum_ += term
        if not (term > sum_ * DBL_EPSILON):
            break
    return _log(sum_) if log_p else sum_


def _pd_lower_cf(y, d):
    f = 0.0
    max_it = 200000
    if y == 0:
        return 0
    f0 = y / d
    if abs(y - 1) < abs(d) * DBL_EPSILON:
        return f0
    if f0 > 1.:
        f0 = 1.
    c2 = y
    c4 = d
    a1 = 0.0
    b1 = 1.0
    a2 = y
    b2 = d
    while b2 > _SCALEFACTOR:
        a1 /= _SCALEFACTOR
        b1 /= _SCALEFACTOR
        a2 /= _SCALEFACTOR
        b2 /= _SCALEFACTOR
    i = 0.0
    of = -1.
    while i < max_it:
        i += 1
        c2 -= 1
        c3 = i * c2
        c4 += 2
        a1 = _fma(c4, a2, c3 * a1)                                 # c4 * a2 + c3 * a1
        b1 = _fma(c4, b2, c3 * b1)                                 # c4 * b2 + c3 * b1
        i += 1
        c2 -= 1
        c3 = i * c2
        c4 += 2
        a2 = _fma(c4, a1, c3 * a2)                                 # c4 * a1 + c3 * a2
        b2 = _fma(c4, b1, c3 * b2)                                 # c4 * b1 + c3 * b2
        if b2 > _SCALEFACTOR:
            a1 /= _SCALEFACTOR
            b1 /= _SCALEFACTOR
            a2 /= _SCALEFACTOR
            b2 /= _SCALEFACTOR
        if b2 != 0:
            f = a2 / b2
            if abs(f - of) <= DBL_EPSILON * _fmax2(f0, abs(f)):
                return f
            of = f
    return f


def _pd_lower_series(lam, y):
    term = 1.0
    sum_ = 0.0
    while y >= 1 and term > sum_ * DBL_EPSILON:
        term *= y / lam
        sum_ += term
        y -= 1
    if y != math.floor(y):
        f = _pd_lower_cf(y, lam + 1 - y)
        sum_ = _fma(term, f, sum_)                                  # sum += term * f
    return sum_


def _dpnorm(x, lower_tail, lp):
    if x < 0:
        x = -x
        lower_tail = not lower_tail
    if x > 10 and not lower_tail:
        term = 1 / x
        sum_ = term
        x2 = x * x
        i = 1.0
        while True:
            term *= -i / x2
            sum_ += term
            i += 2
            if not (abs(term) > DBL_EPSILON * sum_):
                break
        return 1 / sum_
    d = dnorm(x, 0., 1., False)
    return d / _exp(lp)


_COEFS_A = (-1e99, 2 / 3., -4 / 135., 8 / 2835., 16 / 8505., -8992 / 12629925., -334144 / 492567075.,
            698752 / 1477701225.)
_COEFS_B = (-1e99, 1 / 12., 1 / 288., -139 / 51840., -571 / 2488320., 163879 / 209018880.,
            5246819 / 75246796800., -534703531 / 902961561600.)


def _ppois_asymp(x, lam, lower_tail, log_p):
    dfm = lam - x
    pt_ = -log1pmx(dfm / x)
    s2pt = _sqrt(2 * x * pt_)
    if dfm < 0:
        s2pt = -s2pt
    res12 = 0.0
    res1_ig = res1_term = _sqrt(x)
    res2_ig = res2_term = s2pt
    for i in range(1, 8):
        res12 = _fma(res1_ig, _COEFS_A[i], res12)                  # res12 += res1_ig * coefs_a[i]
        res12 = _fma(res2_ig, _COEFS_B[i], res12)                  # res12 += res2_ig * coefs_b[i]
        res1_term *= pt_ / i
        res2_term *= 2 * pt_ / (2 * i + 1)
        res1_ig = res1_ig / x + res1_term
        res2_ig = res2_ig / x + res2_term
    elfb = x
    elfb_term = 1.0
    for i in range(1, 8):
        elfb = _fma(elfb_term, _COEFS_B[i], elfb)                  # elfb += elfb_term * coefs_b[i]
        elfb_term /= x
    if not lower_tail:
        elfb = -elfb
    f = res12 / elfb
    np_ = pnorm(s2pt, 0.0, 1.0, not lower_tail, log_p)
    if log_p:
        n_d_over_p = _dpnorm(s2pt, not lower_tail, np_)
        return np_ + _log1p(f * n_d_over_p)
    nd = dnorm(s2pt, 0., 1., log_p)
    return _fma(f, nd, np_)                                         # np + f * nd


def pgamma_raw(x, alph, lower_tail, log_p):
    """R: pgamma_raw(x, alph, lower_tail, log_p); (x, alph) not NA, alph > 0."""
    R_D__0 = ML_NEGINF if log_p else 0.
    R_D__1 = 0. if log_p else 1.
    if x <= 0.:
        return R_D__0 if lower_tail else R_D__1
    if x >= ML_POSINF:
        return R_D__1 if lower_tail else R_D__0
    if x < 1:
        res = _pgamma_smallx(x, alph, lower_tail, log_p)
    elif x <= alph - 1 and x < 0.8 * (alph + 50):
        sum_ = _pd_upper_series(x, alph, log_p)
        d = _dpois_wrap(alph, x, log_p)
        if not lower_tail:
            res = _R_Log1_Exp(d + sum_) if log_p else _fma(-d, sum_, 1)     # 1 - d * sum
        else:
            res = sum_ + d if log_p else sum_ * d
    elif alph - 1 < x and alph < 0.8 * (x + 50):
        d = _dpois_wrap(alph, x, log_p)
        if alph < 1:
            if x * DBL_EPSILON > 1 - alph:
                sum_ = R_D__1
            else:
                f = _pd_lower_cf(alph, x - (alph - 1)) * x / alph
                sum_ = _log(f) if log_p else f
        else:
            sum_ = _pd_lower_series(x, alph - 1)
            sum_ = _log1p(sum_) if log_p else 1 + sum_
        if not lower_tail:
            res = sum_ + d if log_p else sum_ * d
        else:
            res = _R_Log1_Exp(d + sum_) if log_p else _fma(-d, sum_, 1)     # 1 - d * sum
    else:
        res = _ppois_asymp(alph - 1, x, not lower_tail, log_p)
    if not log_p and res < DBL_MIN / DBL_EPSILON:
        return _exp(pgamma_raw(x, alph, lower_tail, True))
    return res


def pgamma(x, alph, scale, lower_tail=True, log_p=False):
    """R: pgamma(x, shape = alph, scale = scale, lower.tail, log.p)."""
    if x != x or alph != alph or scale != scale:
        return x + alph + scale
    if alph < 0. or scale <= 0.:
        return ML_NAN
    x = _div(x, scale)
    if x != x:
        return x
    if alph == 0.:
        if x <= 0:
            return (ML_NEGINF if log_p else 0.) if lower_tail else (0. if log_p else 1.)
        return (0. if log_p else 1.) if lower_tail else (ML_NEGINF if log_p else 0.)
    return pgamma_raw(x, alph, lower_tail, log_p)


# ------------------------------------------------------------------------------------------------------------------
# qgamma.c
# ------------------------------------------------------------------------------------------------------------------
_C7 = 4.67
_C8 = 6.66
_C9 = 6.73
_C10 = 13.32


def qchisq_appr(p, nu, g, lower_tail, log_p, tol):
    if p != p or nu != nu:
        return p + nu
    if (log_p and p > 0) or (not log_p and (p < 0 or p > 1)):
        return ML_NAN
    if nu <= 0:
        return ML_NAN
    alpha = 0.5 * nu
    c = alpha - 1

    def R_D_log(pp):
        return pp if log_p else _log(pp)

    def R_D_LExp(pp):
        return _R_Log1_Exp(pp) if log_p else _log1p(-pp)

    def R_DT_log(pp):
        return R_D_log(pp) if lower_tail else R_D_LExp(pp)

    def R_DT_Clog(pp):
        return R_D_LExp(pp) if lower_tail else R_D_log(pp)

    p1 = R_DT_log(p)
    if nu < (-1.24) * p1:
        lgam1pa = lgamma1p(alpha) if alpha < 0.5 else (_log(alpha) + g)
        ch = _exp((lgam1pa + p1) / alpha + M_LN2)
    elif nu > 0.32:
        x = qnorm(p, 0, 1, lower_tail, log_p)
        p1 = 2. / (9 * nu)
        ch = nu * _pow(_fma(x, _sqrt(p1), 1) - p1, 3)               # nu*pow(x*sqrt(p1) + 1-p1, 3)
        if ch > _fma(2.2, nu, 6):                                    # ch > 2.2*nu + 6
            # -2*(R_DT_Clog(p) - c*log(0.5*ch) + g)
            ch = -2 * (_fma(-c, _log(0.5 * ch), R_DT_Clog(p)) + g)
    else:
        ch = 0.4
        a = _fma(c, M_LN2, R_DT_Clog(p) + g)                         # R_DT_Clog(p) + g + c*M_LN2
        while True:
            q = ch
            p1 = 1. / _fma(ch, _C7 + ch, 1)                           # 1. / (1+ch*(C7+ch))
            p2 = ch * _fma(ch, _C8 + ch, _C9)                         # ch*(C9+ch*(C8+ch))
            # -0.5 +(C7+2*ch)*p1 - (C9+ch*(C10+3*ch))/p2
            t = _fma(_fma(2, ch, _C7), p1, -0.5) - _fma(ch, _fma(3, ch, _C10), _C9) / p2
            # ch -= (1- exp(a+0.5*ch)*p2*p1)/t
            ch -= _fma(-(_exp(_fma(0.5, ch, a)) * p2), p1, 1) / t
            if not (abs(q - ch) > tol * abs(ch)):
                break
    return ch


def qgamma(p, alpha, scale, lower_tail=True, log_p=False):
    """R: qgamma(p, shape = alpha, scale = scale, lower.tail, log.p) (nmath/qgamma.c)."""
    EPS1 = 1e-2
    EPS2 = 5e-7
    EPS_N = 1e-15
    MAXIT = 1000
    pMIN = 1e-100
    pMAX = (1 - 1e-14)
    i420 = 1. / 420.
    i2520 = 1. / 2520.
    i5040 = 1. / 5040
    max_it_Newton = 1

    if p != p or alpha != alpha or scale != scale:
        return p + alpha + scale
    if log_p:
        if p > 0:
            return ML_NAN
        if p == 0:
            return ML_POSINF if lower_tail else 0.
        if p == ML_NEGINF:
            return 0. if lower_tail else ML_POSINF
    else:
        if p < 0 or p > 1:
            return ML_NAN
        if p == 0:
            return 0. if lower_tail else ML_POSINF
        if p == 1:
            return ML_POSINF if lower_tail else 0.
    if alpha < 0 or scale <= 0:
        return ML_NAN
    if alpha == 0:
        return 0.
    if alpha < 1e-10:
        max_it_Newton = 7
    # p_ = R_DT_qIv(p)
    if log_p:
        p_ = _exp(p) if lower_tail else -_expm1(p)
    else:
        p_ = p if lower_tail else (0.5 - p + 0.5)
    g = lgammafn(alpha)

    ch = qchisq_appr(p, 2 * alpha, g, lower_tail, log_p, EPS1)
    goto_end = False
    if not math.isfinite(ch):
        max_it_Newton = 0
        goto_end = True
    elif ch < EPS2:
        max_it_Newton = 20
        goto_end = True
    elif p_ > pMAX or p_ < pMIN:
        max_it_Newton = 20
        goto_end = True

    if not goto_end:
        c = alpha - 1
        s6 = _fma(c, _fma(127, c, 346), 120) * i5040                  # (120+c*(346+127*c)) * i5040
        ch0 = ch
        for i in range(1, MAXIT + 1):
            q = ch
            p1 = 0.5 * ch
            p2 = p_ - pgamma_raw(p1, alpha, True, False)
            if not math.isfinite(p2) or ch <= 0:
                ch = ch0
                max_it_Newton = 27
                break
            # t = p2*exp(alpha*M_LN2+g+p1-c*log(ch))
            t = p2 * _exp(_fma(-c, _log(ch), _fma(alpha, M_LN2, g) + p1))
            b = t / ch
            a = _fma(0.5, t, -(b * c))                                # 0.5*t - b*c
            s1 = _fma(a, _fma(a, _fma(a, _fma(a, _fma(60, a, 70), 84), 105), 140), 210) * i420
            s2 = _fma(a, _fma(a, _fma(a, _fma(1278, a, 1141), 966), 735), 420) * i2520
            s3 = _fma(a, _fma(a, _fma(932, a, 707), 462), 210) * i2520
            # (252+ a*(672+1182*a) + c*(294+a*(889+1740*a))) * i5040
            s4 = _fma(c, _fma(a, _fma(1740, a, 889), 294), _fma(a, _fma(1182, a, 672), 252)) * i5040
            # (84+2264*a + c*(1175+606*a)) * i2520
            s5 = _fma(c, _fma(606, a, 1175), _fma(2264, a, 84)) * i2520
            # ch += t*(1+0.5*t*s1-b*c*(s1-b*(s2-b*(s3-b*(s4-b*(s5-b*s6))))))
            k = _fma(-b, _fma(-b, _fma(-b, _fma(-b, _fma(-b, s6, s5), s4), s3), s2), s1)
            ch = _fma(t, _fma(-(b * c), k, _fma(0.5 * t, s1, 1)), ch)
            if abs(q - ch) < EPS2 * ch:
                break
            if abs(q - ch) > 0.1 * ch:
                if ch < q:
                    ch = 0.9 * q
                else:
                    ch = 1.1 * q

    # END:
    x = 0.5 * scale * ch
    if max_it_Newton:
        if not log_p:
            p = _log(p)
            log_p = True
        if x == 0:
            _1_p = 1. + 1e-7
            _1_m = 1. - 1e-7
            x = DBL_MIN
            p_ = pgamma(x, alpha, scale, lower_tail, log_p)
            if (lower_tail and p_ > p * _1_p) or (not lower_tail and p_ < p * _1_m):
                return 0.
        else:
            p_ = pgamma(x, alpha, scale, lower_tail, log_p)
        if p_ == ML_NEGINF:
            return 0
        for i in range(1, max_it_Newton + 1):
            p1 = p_ - p
            if abs(p1) < abs(EPS_N * p):
                break
            g = dgamma(x, alpha, scale, log_p)
            if g == (ML_NEGINF if log_p else 0.):
                break
            t = p1 * _exp(p_ - g) if log_p else p1 / g
            t = x - t if lower_tail else x + t
            p_ = pgamma(t, alpha, scale, lower_tail, log_p)
            if abs(p_ - p) > abs(p1) or (i > 1 and abs(p_ - p) == abs(p1)):
                break
            x = t
    return x
