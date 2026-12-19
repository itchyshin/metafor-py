# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of R 4.6.0 src/nmath: qt.c (qt), pt.c (pt), pbeta.c (pbeta, pbeta_raw), lbeta.c (lbeta) and the part of
# toms708.c (bratio and the routines it calls) that is reached when min(a, b) <= 1.  Mathlib: Copyright (C) 1998
# Ross Ihaka, 2000--2025 The R Core Team; TOMS 708: A. R. DiDonato and A. H. Morris Jr (1992), translated and
# changed by the R Core Team; GPL version 2 or later.  This file is GPL-2.0-or-later.
"""R's ``qt()`` and ``pt()`` (Student's t quantile and distribution function), operation for operation.

Why: the shaded predictive distribution of ``forest.rma()`` / ``addpoly.default()`` runs from
``qt(q.lo, df) * se + pred`` to ``qt(q.hi, df) * se + pred``, and the colours at the two ends are decided by the last
bits of the density there (see ``_nmath_dt``).  ``qt_exact`` (scipy's quantile plus Newton steps) agrees with R's
``qt`` to about 1e-15 relative, not to the bit, and its last bit depends on the scipy version, so the two end
colours could still come out the other way round.  R's ``qt`` ends with Hill's Taylor steps on R's own ``pt`` and
``dt``, so the last bit of ``qt`` needs R's ``pt``, which is ``pbeta`` (TOMS 708 ``bratio``).

What follows R's C text:
* qt.c, pt.c, pbeta.c, lbeta.c in full (warnings are not raised; the values returned are R's).
* toms708.c: ``bratio`` for min(a, b) <= 1 (every call from ``pt``: one shape parameter is 1/2) with ``fpser``,
  ``apser``, ``bpser``, ``bup``, ``bgrat``, ``grat_r``, ``brcmp1``, ``esum``, ``exparg``, ``rexpm1``, ``alnrel``,
  ``rlog1``, ``erf__``, ``erfc1``, ``gam1``, ``gamln1``, ``psi``, ``betaln``, ``gsumln``, ``bcorr``, ``algdiv``,
  ``gamln``.  NOT translated: the branch for a > 1 and b > 1 (``bfrac``, ``basym``, ``brcomp``); ``bratio`` raises
  ``NotImplementedError`` there, so ``pbeta`` here is not a general incomplete beta function.
* Fused multiply-add as in ``_nmath_gamma`` (rule of clang's ``tryEmitFMulAdd`` for the arm64 macOS build of R):
  for ``L + R`` / ``L - R`` inside one C expression, a product on the left is fused, else a product on the right;
  nothing is fused across statements, through a ``?:`` operand or through a division.  Each place calls ``_F``;
  the comment beside it gives the C text.  Elsewhere (x86-64) R does not fuse, and neither does this file.
* ``tanpi`` (df = 1) is libm's ``__tanpi`` on macOS, as in R.

Checked bit for bit against live R on macOS arm64 (tests/port/test_nmath_pt.py and the grid in the planning
records).
"""

import ctypes
import math

from ._fma import R_FUSES as _R_FUSES, rfma as _rfma
from ._nmath_dt import dt
from ._nmath_gamma import (DBL_EPSILON, DBL_MAX, DBL_MIN, M_LN2, M_LN_SQRT_2PI, M_PI, M_SQRT2, ML_NAN, ML_NEGINF,
                           ML_POSINF, _R_Log1_Exp, _c_int, _c_lgamma, _div, _exp, _expm1, _libm, _log, _log1p, _pow,
                           _sqrt, gammafn, lgammacor, lgammafn, pnorm, qnorm)

M_SQRT_PI = 1.772453850905516027298167483341
M_PI_2 = 1.570796326794896619231321691640
M_1_PI = 0.318309886183790671537767526745
_INT_MAX = 2147483647
_DBL_MANT_DIG = 53
_DBL_MAX_EXP = 1024
_DBL_MIN_EXP = -1021

try:
    _c_tanpi = _libm.__tanpi
    _c_tanpi.restype = ctypes.c_double
    _c_tanpi.argtypes = [ctypes.c_double]
except AttributeError:      # not macOS: R uses its own tanpi()
    _c_tanpi = None


class _SinCos(ctypes.Structure):
    _fields_ = [("s", ctypes.c_double), ("c", ctypes.c_double)]


try:
    _c_sincos = _libm.__sincos_stret
    _c_sincos.restype = _SinCos
    _c_sincos.argtypes = [ctypes.c_double]
except AttributeError:      # not macOS
    _c_sincos = None


def _sincos(z):
    """sin(z) and cos(z) of one argument in one C expression: Apple clang calls libm's __sincos_stret, whose two
    results are not always the last-bit results of sin() and cos()."""
    if _c_sincos is not None and _R_FUSES:
        r = _c_sincos(z)
        return r.s, r.c
    return math.sin(z), math.cos(z)


def _F(a, b, c):
    """a*b + c as R's build evaluates it (fused on arm64 macOS); IEEE results where Python would raise."""
    try:
        return _rfma(a, b, c)
    except (OverflowError, ValueError):
        return a * b + c


def _horner(coefs, x):
    """((c0 * x + c1) * x + c2) * x + ...: one fused operation per step in the contracted build."""
    v = coefs[0]
    for c in coefs[1:]:
        v = _F(v, x, c)
    return v


def tanpi(x):
    """R: tanpi(x) (cospi.c)."""
    if x != x:
        return x
    if not math.isfinite(x):
        return ML_NAN
    if _c_tanpi is not None:
        return _c_tanpi(x)
    x = math.fmod(x, 1.)
    if x <= -0.5:
        x += 1
    elif x > 0.5:
        x -= 1
    if x == 0.:
        return 0.
    if x == 0.5:
        return ML_NAN
    if x == 0.25:
        return 1.
    if x == -0.25:
        return -1.
    return math.tan(M_PI * x)


# ------------------------------------------------------------------------------------------------------------------
# toms708.c: the small functions
# ------------------------------------------------------------------------------------------------------------------
def exparg(l):
    lnb = .69314718055995
    m = _DBL_MAX_EXP if l == 0 else _DBL_MIN_EXP - 1
    return m * lnb * .99999


def esum(mu, x, give_log):
    """exp(mu + x)."""
    if give_log:
        return x + float(mu)
    if x > 0.:
        if mu > 0:
            return _exp(float(mu)) * _exp(x)
        w = mu + x
        if w < 0.:
            return _exp(float(mu)) * _exp(x)
    else:
        if mu < 0:
            return _exp(float(mu)) * _exp(x)
        w = mu + x
        if w > 0.:
            return _exp(float(mu)) * _exp(x)
    return _exp(w)


def rexpm1(x):
    """exp(x) - 1."""
    p1 = 9.14041914819518e-10
    p2 = .0238082361044469
    q1 = -.499999999085958
    q2 = .107141568980644
    q3 = -.0119041179760821
    q4 = 5.95130811860248e-4
    if abs(x) <= 0.15:
        # x * (((p2 * x + p1) * x + 1.) / ((((q4 * x + q3) * x + q2) * x + q1) * x + 1.))
        return x * (_horner((p2, p1, 1.), x) / _horner((q4, q3, q2, q1, 1.), x))
    w = _exp(x)
    if x > 0.:
        return w * (0.5 - 1. / w + 0.5)
    return w - 0.5 - 0.5


def alnrel(a):
    """ln(1 + a)."""
    if abs(a) > 0.375:
        return _log(1. + a)
    p1 = -1.29418923021993
    p2 = .405303492862024
    p3 = -.0178874546012214
    q1 = -1.62752256355323
    q2 = .747811014037616
    q3 = -.0845104217945565
    t = a / (a + 2.)
    t2 = t * t
    # (((p3 * t2 + p2) * t2 + p1) * t2 + 1.) / (((q3 * t2 + q2) * t2 + q1) * t2 + 1.)
    w = _horner((p3, p2, p1, 1.), t2) / _horner((q3, q2, q1, 1.), t2)
    return t * 2. * w


def rlog1(x):
    """x - ln(1 + x)."""
    a = .0566749439387324
    b = .0456512608815524
    p0 = .333333333333333
    p1 = -.224696413112536
    p2 = .00620886815375787
    q1 = -1.27408923933623
    q2 = .354508718369557
    if x < -0.39 or x > 0.57:
        w = x + 0.5 + 0.5
        return x - _log(w)
    if x < -0.18:
        h = x + .3
        h /= .7
        w1 = _F(-h, .3, a)                      # a - h * .3
    elif x > 0.18:
        h = _F(x, .75, -.25)                    # x * .75 - .25
        w1 = b + h / 3.
    else:
        h = x
        w1 = 0.
    r = h / (h + 2.)
    t = r * r
    w = _horner((p2, p1, p0), t) / _horner((q2, q1, 1.), t)     # ((p2*t + p1)*t + p0) / ((q2*t + q1)*t + 1.)
    # t * 2. * (1. / (1. - r) - r * w) + w1
    return _F(t * 2., _F(-r, w, 1. / (1. - r)), w1)


_ERF_C = .564189583547756
_ERF_A = (7.7105849500132e-5, -.00133733772997339, .0323076579225834, .0479137145607681, .128379167095513)
_ERF_B = (.00301048631703895, .0538971687740286, .375795757275549)
_ERF_P = (-1.36864857382717e-7, .564195517478974, 7.21175825088309, 43.1622272220567, 152.98928504694,
          339.320816734344, 451.918953711873, 300.459261020162)
_ERF_Q = (1., 12.7827273196294, 77.0001529352295, 277.585444743988, 638.980264465631, 931.35409485061,
          790.950925327898, 300.459260956983)
_ERF_R = (2.10144126479064, 26.2370141675169, 21.3688200555087, 4.6580782871847, .282094791773523)
_ERF_S = (94.153775055546, 187.11481179959, 99.0191814623914, 18.0124575948747)


def erf__(x):
    """The real error function."""
    ax = abs(x)
    if ax <= 0.5:
        t = x * x
        top = _horner(_ERF_A, t) + 1.           # (((a[0]*t + a[1])*t + a[2])*t + a[3])*t + a[4] + 1.
        bot = _horner(_ERF_B + (1.,), t)        # ((b[0]*t + b[1])*t + b[2])*t + 1.
        return x * (top / bot)
    if ax <= 4.:
        top = _horner(_ERF_P, ax)
        bot = _horner(_ERF_Q, ax)
        R = 0.5 - _exp(-x * x) * top / bot + 0.5
        return -R if x < 0 else R
    if ax >= 5.8:
        return 1. if x > 0 else -1.
    x2 = x * x
    t = 1. / x2
    top = _horner(_ERF_R, t)
    bot = _horner(_ERF_S + (1.,), t)
    t = (_ERF_C - top / (x2 * bot)) / ax
    R = _F(-_exp(-x2), t, 0.5) + 0.5            # 0.5 - exp(-x2) * t + 0.5
    return -R if x < 0 else R


def erfc1(ind, x):
    """erfc(x) if ind = 0, else exp(x*x) * erfc(x)."""
    ax = abs(x)
    if ax <= 0.5:
        t = x * x
        top = _horner(_ERF_A, t) + 1.
        bot = _horner(_ERF_B + (1.,), t)
        ret_val = _F(-x, top / bot, 0.5) + 0.5  # 0.5 - x * (top / bot) + 0.5
        if ind != 0:
            ret_val = _exp(t) * ret_val
        return ret_val
    if ax <= 4.:
        top = _horner(_ERF_P, ax)
        bot = _horner(_ERF_Q, ax)
        ret_val = top / bot
    else:
        if x <= -5.6:
            ret_val = 2.
            if ind != 0:
                ret_val = _exp(x * x) * 2.
            return ret_val
        if ind == 0 and (x > 100. or x * x > -exparg(1)):
            return 0.
        t = 1. / (x * x)
        top = _horner(_ERF_R, t)
        bot = _horner(_ERF_S + (1.,), t)
        ret_val = (_ERF_C - t * top / bot) / ax
    if ind != 0:
        if x < 0.:
            ret_val = _F(_exp(x * x), 2., -ret_val)     # exp(x * x) * 2. - ret_val
    else:
        w = x * x
        t = w
        e = w - t
        ret_val = (0.5 - e + 0.5) * _exp(-t) * ret_val
        if x < 0.:
            ret_val = 2. - ret_val
    return ret_val


_GAM1_R = (-.422784335098468, -.771330383816272, -.244757765222226, .118378989872749, 9.30357293360349e-4,
           -.0118290993445146, .00223047661158249, 2.66505979058923e-4, -1.32674909766242e-4)
_GAM1_P = (.577215664901533, -.409078193005776, -.230975380857675, .0597275330452234, .0076696818164949,
           -.00514889771323592, 5.89597428611429e-4)
_GAM1_Q = (1., .427569613095214, .158451672430138, .0261132021441447, .00423244297896961)


def gam1(a):
    """1/gamma(a + 1) - 1 for -0.5 <= a <= 1.5."""
    d = a - 0.5
    t = d - 0.5 if d > 0. else a
    if t < 0.:
        s1 = .273076135303957
        s2 = .0559398236957378
        top = _horner(_GAM1_R[::-1], t)         # (((((((r[8]*t + r[7])*t + r[6])*t + ...)*t + r[1])*t + r[0]
        bot = _horner((s2, s1, 1.), t)          # (s2 * t + s1) * t + 1.
        w = top / bot
        if d > 0.:
            return t * w / a
        return a * (w + 0.5 + 0.5)
    if t == 0:
        return 0.
    top = _horner(_GAM1_P[::-1], t)             # (((((p[6]*t + p[5])*t + p[4])*t + p[3])*t + p[2])*t + p[1])*t + p[0]
    bot = _horner((_GAM1_Q[4], _GAM1_Q[3], _GAM1_Q[2], _GAM1_Q[1], 1.), t)
    w = top / bot
    if d > 0.:
        return t / a * (w - 0.5 - 0.5)
    return a * w


def gamln1(a):
    """ln(gamma(1 + a)) for -0.2 <= a <= 1.25."""
    if a < 0.6:
        p = (-.00271935708322958, -.0673562214325671, -.402055799310489, -.780427615533591, -.168860593646662,
             .844203922187225, .577215664901533)                    # p6 ... p0
        q = (6.67465618796164e-4, .0325038868253937, .361951990101499, 1.56875193295039, 3.12755088914843,
             2.88743195473681, 1.)                                  # q6 ... q1, 1.
        w = _horner(p, a) / _horner(q, a)
        return -a * w
    r = (4.97958207639485e-4, .017050248402265, .156513060486551, .565221050691933, .848044614534529,
         .422784335098467)                                          # r5 ... r0
    s = (1.16165475989616e-4, .00713309612391, .10155218743983, .548042109832463, 1.24313399877507, 1.)
    x = a - 0.5 - 0.5
    w = _horner(r, x) / _horner(s, x)
    return x * w


_PSI_P1 = (.0089538502298197, 4.77762828042627, 142.441585084029, 1186.45200713425, 3633.51846806499,
           4138.10161269013, 1305.60269827897)
_PSI_Q1 = (44.8452573429826, 520.752771467162, 2210.0079924783, 3641.27349079381, 1908.310765963,
           6.91091682714533e-6)
_PSI_P2 = (-2.12940445131011, -7.01677227766759, -4.48616543918019, -.648157123766197)
_PSI_Q2 = (32.2703493791143, 89.2920700481861, 54.6117738103215, 7.77788548522962)


def psi(x):
    """The digamma function (0 where it cannot be computed)."""
    piov4 = .785398163397448
    dx0 = 1.461632144968362341262659542325721325
    xmax1 = float(_INT_MAX)
    d2 = 0.5 / (0.5 * DBL_EPSILON)
    if xmax1 > d2:
        xmax1 = d2
    xsmall = 1e-9
    aug = 0.
    if x < 0.5:
        if abs(x) <= xsmall:
            if x == 0.:
                return 0.
            aug = -1. / x
        else:
            w = -x
            sgn = piov4
            if w <= 0.:
                w = -w
                sgn = -sgn
            if w >= xmax1:
                return 0.
            nq = _c_int(w)
            w -= float(nq)
            nq = _c_int(w * 4.)
            w = _F(-float(nq), 0.25, w) * 4.    # (w - (double) nq * 0.25) * 4.
            n = nq // 2
            if n + n != nq:
                w = 1. - w
            z = piov4 * w
            m = n // 2
            if m + m != n:
                sgn = -sgn
            n = (nq + 1) // 2
            m = n // 2
            m += m
            if m == n:
                if z == 0.:
                    return 0.
                sz, cz = _sincos(z)
                aug = sgn * (cz / sz * 4.)      # sgn * (cos(z) / sin(z) * 4.)
            else:
                sz, cz = _sincos(z)
                aug = sgn * (sz / cz * 4.)      # sgn * (sin(z) / cos(z) * 4.)
        x = 1. - x
    if x <= 3.:
        den = x
        upper = _PSI_P1[0] * x
        for i in range(1, 6):
            den = (den + _PSI_Q1[i - 1]) * x
            upper = (upper + _PSI_P1[i]) * x
        den = (upper + _PSI_P1[6]) / (den + _PSI_Q1[5])
        xmx0 = x - dx0
        return _F(den, xmx0, aug)               # den * xmx0 + aug
    if x < xmax1:
        w = 1. / (x * x)
        den = w
        upper = _PSI_P2[0] * w
        for i in range(1, 4):
            den = (den + _PSI_Q2[i - 1]) * w
            upper = (upper + _PSI_P2[i]) * w
        aug = upper / (den + _PSI_Q2[3]) - 0.5 / x + aug
    return aug + _log(x)


_C0 = .0833333333333333
_C1 = -.00277777777760991
_C2 = 7.9365066682539e-4
_C3 = -5.9520293135187e-4
_C4 = 8.37308034031215e-4
_C5 = -.00165322962780713


def _del_w(x, t):
    """s3 ... s11 and w of bcorr() / algdiv():
    ((((c5 * s11 * t + c4 * s9) * t + c3 * s7) * t + c2 * s5) * t + c1 * s3) * t + c0."""
    x2 = x * x
    s3 = x + x2 + 1.
    s5 = _F(x2, s3, x) + 1.                     # x + x2 * s3 + 1.
    s7 = _F(x2, s5, x) + 1.
    s9 = _F(x2, s7, x) + 1.
    s11 = _F(x2, s9, x) + 1.
    w = _F(_C5 * s11, t, _C4 * s9)
    w = _F(w, t, _C3 * s7)
    w = _F(w, t, _C2 * s5)
    w = _F(w, t, _C1 * s3)
    return _F(w, t, _C0)


def gamln(a):
    """ln(gamma(a)) for positive a."""
    d = .418938533204673
    if a <= 0.8:
        return gamln1(a) - _log(a)
    if a <= 2.25:
        return gamln1(a - 0.5 - 0.5)
    if a < 10.:
        n = _c_int(a - 1.25)
        t = a
        w = 1.
        for _ in range(n):
            t += -1.
            w *= t
        return gamln1(t - 1.) + _log(w)
    t = 1. / (a * a)
    w = _horner((_C5, _C4, _C3, _C2, _C1, _C0), t) / a
    return _F(a - 0.5, _log(a) - 1., d + w)     # d + w + (a - 0.5) * (log(a) - 1.)


def gsumln(a, b):
    """ln(gamma(a + b)) for 1 <= a <= 2 and 1 <= b <= 2."""
    x = a + b - 2.
    if x <= 0.25:
        return gamln1(x + 1.)
    if x <= 1.25:
        return gamln1(x) + alnrel(x)
    return gamln1(x - 1.) + _log(x * (x + 1.))


def bcorr(a0, b0):
    """del(a0) + del(b0) - del(a0 + b0) for a0, b0 >= 8."""
    a = min(a0, b0)
    b = max(a0, b0)
    h = a / b
    c = h / (h + 1.)
    x = 1. / (h + 1.)
    t = 1. / b
    t *= t
    w = _del_w(x, t)
    w *= c / b
    t = 1. / a
    t *= t
    return _horner((_C5, _C4, _C3, _C2, _C1, _C0), t) / a + w


def algdiv(a, b):
    """ln(gamma(b) / gamma(a + b)) when b >= 8."""
    if a > b:
        h = b / a
        c = 1. / (h + 1.)
        x = h / (h + 1.)
        d = a + (b - 0.5)
    else:
        h = a / b
        c = h / (h + 1.)
        x = 1. / (h + 1.)
        d = b + (a - 0.5)
    t = 1. / (b * b)
    w = _del_w(x, t)
    w *= c / b
    u = d * alnrel(a / b)
    v = a * (_log(b) - 1.)
    if u > v:
        return w - v - u
    return w - u - v


def betaln(a0, b0):
    """ln(beta(a0, b0))."""
    a = min(a0, b0)
    b = max(a0, b0)
    if a < 8.:
        if a < 1.:
            if b < 8.:
                return gamln(a) + (gamln(b) - gamln(a + b))
            return gamln(a) + algdiv(a, b)
        skip = False
        w = 0.
        if a < 2.:
            if b <= 2.:
                return gamln(a) + gamln(b) - gsumln(a, b)
            if b < 8.:
                skip = True                     # w = 0.; goto L40
            else:
                return gamln(a) + algdiv(a, b)
        if skip or b <= 1e3:
            if not skip:
                n = _c_int(a - 1.)
                w = 1.
                for _ in range(n):
                    a += -1.
                    h = a / b
                    w *= h / (h + 1.)
                w = _log(w)
                if b >= 8.:
                    return w + gamln(a) + algdiv(a, b)
            n = _c_int(b - 1.)
            z = 1.
            for _ in range(n):
                b += -1.
                z *= b / (a + b)
            return w + _log(z) + (gamln(a) + (gamln(b) - gsumln(a, b)))
        n = _c_int(a - 1.)
        w = 1.
        for _ in range(n):
            a += -1.
            w *= a / (a / b + 1.)
        # log(w) - n * log(b) + (gamln(a) + algdiv(a, b))
        return _F(-float(n), _log(b), _log(w)) + (gamln(a) + algdiv(a, b))
    e = .918938533204673
    w = bcorr(a, b)
    h = a / b
    u = -(a - 0.5) * _log(h / (h + 1.))
    v = b * alnrel(h)
    if u > v:
        return _F(_log(b), -0.5, e) + w - v - u     # log(b) * -0.5 + e + w - v - u
    return _F(_log(b), -0.5, e) + w - u - v


# ------------------------------------------------------------------------------------------------------------------
# toms708.c: fpser, apser, bpser, bup, brcmp1, bgrat, grat_r, bratio
# ------------------------------------------------------------------------------------------------------------------
def fpser(a, b, x, eps, log_p):
    """I_x(a, b) for b < min(eps, eps * a) and x <= 0.5."""
    if log_p:
        ans = a * _log(x)
    elif a > eps * 0.001:
        t = a * _log(x)
        if t < exparg(1):
            return 0.
        ans = _exp(t)
    else:
        ans = 1.
    if log_p:
        ans += _log(b) - _log(a)
    else:
        ans *= b / a
    tol = eps / a
    an = a + 1.
    t = x
    s = t / an
    while True:
        an += 1.
        t = x * t
        c = t / an
        s += c
        if not abs(c) > tol:
            break
    if log_p:
        ans += _log1p(a * s)
    else:
        ans *= _F(a, s, 1.)                     # a * s + 1.
    return ans


def apser(a, b, x, eps):
    """I_{1-x}(b, a) for a <= min(eps, eps * b), b * x <= 1 and x <= 0.5."""
    g = .577215664901533
    bx = b * x
    t = x - bx
    if b * eps <= 0.02:
        c = _log(x) + psi(b) + g + t
    else:
        c = _log(bx) + g + t
    tol = eps * 5. * abs(c)
    j = 1.
    s = 0.
    while True:
        j += 1.
        t *= x - bx / j
        aj = t / j
        s += aj
        if not abs(aj) > tol:
            break
    return -a * (c + s)


def bpser(a, b, x, eps, log_p):
    """Power series for I_x(a, b) when b <= 1 or b * x <= 0.7."""
    d0 = ML_NEGINF if log_p else 0.
    if x == 0.:
        return d0
    a0 = min(a, b)
    if a0 >= 1.:
        z = _F(a, _log(x), -betaln(a, b))       # a * log(x) - betaln(a, b)
        ans = z - _log(a) if log_p else _exp(z) / a
    else:
        b0 = max(a, b)
        if b0 < 8.:
            if b0 <= 1.:
                if log_p:
                    ans = a * _log(x)
                else:
                    ans = _pow(x, a)
                    if ans == 0.:
                        return ans
                apb = a + b
                if apb > 1.:
                    u = a + b - 1.
                    z = (gam1(u) + 1.) / apb
                else:
                    z = gam1(apb) + 1.
                c = (gam1(a) + 1.) * (gam1(b) + 1.) / z
                if log_p:
                    ans += _log(c * (b / apb))
                else:
                    ans *= c * (b / apb)
            else:
                u = gamln1(a0)
                m = _c_int(b0 - 1.)
                if m >= 1:
                    c = 1.
                    for _ in range(m):
                        b0 += -1.
                        c *= b0 / (a0 + b0)
                    u += _log(c)
                z = _F(a, _log(x), -u)          # a * log(x) - u
                b0 += -1.
                apb = a0 + b0
                if apb > 1.:
                    u = a0 + b0 - 1.
                    t = (gam1(u) + 1.) / apb
                else:
                    t = gam1(apb) + 1.
                if log_p:
                    ans = z + _log(a0 / a) + _log1p(gam1(b0)) - _log(t)
                else:
                    ans = _exp(z) * (a0 / a) * (gam1(b0) + 1.) / t
        else:
            u = gamln1(a0) + algdiv(a0, b0)
            z = _F(a, _log(x), -u)              # a * log(x) - u
            if log_p:
                ans = z + _log(a0 / a)
            else:
                ans = a0 / a * _exp(z)
    if ans == d0 or (not log_p and a <= eps * 0.1):
        return ans
    tol = eps / a
    n = 0.
    total = 0.
    c = 1.
    while True:
        n += 1.
        c *= (0.5 - b / n + 0.5) * x
        w = c / (a + n)
        total += w
        if not (n < 1e7 and abs(w) > tol):
            break
    if log_p:
        if a * total > -1.:
            ans += _log1p(a * total)
        else:
            ans = ML_NEGINF
    elif a * total > -1.:
        ans *= _F(a, total, 1.)                 # a * sum + 1.
    else:
        ans = 0.
    return ans


def brcmp1(mu, a, b, x, y, give_log):
    """exp(mu) * x^a * y^b / beta(a, b)."""
    a0 = min(a, b)
    if a0 < 8.:
        if x <= .375:
            lnx = _log(x)
            lny = alnrel(-x)
        elif y > .375:
            lnx = _log(x)
            lny = _log(y)
        else:
            lnx = alnrel(-y)
            lny = _log(y)
        z = _F(a, lnx, b * lny)                 # a * lnx + b * lny
        if a0 >= 1.:
            z -= betaln(a, b)
            return esum(mu, z, give_log)
        b0 = max(a, b)
        if b0 >= 8.:
            u = gamln1(a0) + algdiv(a0, b0)
            if give_log:
                return _log(a0) + esum(mu, z - u, True)
            return a0 * esum(mu, z - u, False)
        if b0 <= 1.:
            ans = esum(mu, z, give_log)
            if ans == (ML_NEGINF if give_log else 0.):
                return ans
            apb = a + b
            if apb > 1.:
                z = (gam1(apb - 1.) + 1.) / apb
            else:
                z = gam1(apb) + 1.
            if give_log:
                c = _log1p(gam1(a)) + _log1p(gam1(b)) - _log(z)
                return ans + _log(a0) + c - _log1p(a0 / b0)
            c = (gam1(a) + 1.) * (gam1(b) + 1.) / z
            return ans * (a0 * c) / (a0 / b0 + 1.)
        u = gamln1(a0)
        n = _c_int(b0 - 1.)
        if n >= 1:
            c = 1.
            for _ in range(n):
                b0 += -1.
                c *= b0 / (a0 + b0)
            u += _log(c)
        z -= u
        b0 += -1.
        apb = a0 + b0
        if apb > 1.:
            t = (gam1(apb - 1.) + 1.) / apb
        else:
            t = gam1(apb) + 1.
        if give_log:
            return _log(a0) + esum(mu, z, True) + _log1p(gam1(b0)) - _log(t)
        return a0 * esum(mu, z, False) * (gam1(b0) + 1.) / t
    const__ = .398942280401433
    apb = a + b
    if math.isfinite(apb):
        lam = _F(-apb, x, a) if a <= b else _F(apb, y, -b)      # a - apb * x : apb * y - b
    else:
        lam = _F(a, y, -(b * x))                                # a*y - b*x
    if a > b:
        h = b / a
        x0 = 1. / (h + 1.)
        y0 = h / (h + 1.)
    else:
        h = a / b
        x0 = h / (h + 1.)
        y0 = 1. / (h + 1.)
    lx0 = -_log1p(b / a)
    e = -lam / a
    u = e - _log(x / x0) if abs(e) > 0.6 else rlog1(e)
    e = lam / b
    v = e - _log(y / y0) if abs(e) > 0.6 else rlog1(e)
    z = esum(mu, -_F(a, u, b * v), give_log)                    # -(a * u + b * v)
    if give_log:
        return _log(const__) + (_log(b) + lx0) / 2. + z - bcorr(a, b)
    return const__ * _sqrt(b * x0) * z * _exp(-bcorr(a, b))


def bup(a, b, x, y, n, eps, give_log):
    """I_x(a, b) - I_x(a + n, b) for a positive integer n."""
    apb = a + b
    ap1 = a + 1.
    if n > 1 and a >= 1. and apb >= ap1 * 1.1:
        mu = _c_int(abs(exparg(1)))
        k = _c_int(exparg(0))
        if mu > k:
            mu = k
        d = _exp(-float(mu))
    else:
        mu = 0
        d = 1.
    if give_log:
        ret_val = brcmp1(mu, a, b, x, y, True) - _log(a)
    else:
        ret_val = brcmp1(mu, a, b, x, y, False) / a
    if n == 1 or (give_log and ret_val == ML_NEGINF) or (not give_log and ret_val == 0.):
        return ret_val
    nm1 = n - 1
    w = d
    k = 0
    if b > 1.:
        if y > 1e-4:
            r = (b - 1.) * x / y - a
            if r >= 1.:
                k = _c_int(r) if r < nm1 else nm1
        else:
            k = nm1
        for i in range(k):
            l = float(i)
            d *= (apb + l) / (ap1 + l) * x
            w += d
    for i in range(k, nm1):
        l = float(i)
        d *= (apb + l) / (ap1 + l) * x
        w += d
        if d <= eps * w:
            break
    if give_log:
        ret_val += _log(w)
    else:
        ret_val *= w
    return ret_val


def grat_r(a, x, log_r, eps):
    """Q(a, x) / r, where r = exp(-x) x^a / gamma(a) = exp(log_r); a <= 1."""
    if a * x == 0.:
        if x <= a:
            return _exp(-log_r)
        return 0.
    if a == 0.5:
        if x < 0.25:
            p = erf__(_sqrt(x))
            return (0.5 - p + 0.5) * _exp(-log_r)
        sx = _sqrt(x)
        return erfc1(1, sx) / sx * M_SQRT_PI
    if x < 1.1:
        an = 3.
        c = x
        total = x / (a + 3.)
        tol = eps * 0.1 / (a + 1.)
        while True:
            an += 1.
            c *= -(x / an)
            t = c / (a + an)
            total += t
            if not abs(t) > tol:
                break
        # a * x * ((sum/6. - 0.5/(a + 2.)) * x + 1./(a + 1.))
        j = a * x * _F(total / 6. - 0.5 / (a + 2.), x, 1. / (a + 1.))
        z = a * _log(x)
        h = gam1(a)
        g = h + 1.
        if (x >= 0.25 and (a < x / 2.59)) or (z > -0.13394):
            l = rexpm1(z)
            q = _F(_F(l + 0.5 + 0.5, j, -l), g, -h)             # ((l + 0.5 + 0.5) * j - l) * g - h
            if q <= 0.:
                return 0.
            return q * _exp(-log_r)
        p = _exp(z) * g * (0.5 - j + 0.5)
        return (0.5 - p + 0.5) * _exp(-log_r)
    a2n_1 = 1.
    a2n = 1.
    b2n_1 = x
    b2n = x + (1. - a)
    c = 1.
    while True:
        a2n_1 = _F(x, a2n, c * a2n_1)           # x * a2n + c * a2n_1
        b2n_1 = _F(x, b2n, c * b2n_1)           # x * b2n + c * b2n_1
        am0 = a2n_1 / b2n_1
        c += 1.
        c_a = c - a
        a2n = _F(c_a, a2n, a2n_1)               # a2n_1 + c_a * a2n
        b2n = _F(c_a, b2n, b2n_1)               # b2n_1 + c_a * b2n
        an0 = a2n / b2n
        if not abs(an0 - am0) >= eps * an0:
            break
    return an0


def _logspace_add(logx, logy):
    return max(logx, logy) + _log1p(_exp(-abs(logx - logy)))


def bgrat(a, b, x, y, w, eps, log_w):
    """Asymptotic expansion for I_x(a, b) when a is larger than b: returns (w + I_x(a, b), ierr); with log_w,
    w is on the log scale.  a >= 15 and b <= 1 are assumed."""
    n_terms = 30
    c = [0.] * n_terms
    d = [0.] * n_terms
    bm1 = b - 0.5 - 0.5
    nu = _F(bm1, 0.5, a)                        # a + bm1 * 0.5
    lnx = _log(x) if y > 0.375 else alnrel(-y)
    z = -nu * lnx
    if b * z == 0.:
        return w, 1
    # log(b) + log1p(gam1(b)) + b * log(z) + nu * lnx
    log_r = _F(nu, lnx, _F(b, _log(z), _log(b) + _log1p(gam1(b))))
    log_u = log_r - _F(b, _log(nu), algdiv(b, a))               # log_r - (algdiv(b, a) + b * log(nu))
    u = _exp(log_u)
    if log_u == ML_NEGINF:
        return w, 2
    u_0 = (u == 0.)
    if log_w:
        l = 0. if w == ML_NEGINF else _exp(w - log_u)
    else:
        l = 0. if w == 0. else _exp(_log(w) - log_u)
    q_r = grat_r(b, z, log_r, eps)
    v = 0.25 / (nu * nu)
    t2 = lnx * 0.25 * lnx
    j = q_r
    total = j
    t = 1.
    cn = 1.
    n2 = 0.
    ierr = 0
    for n in range(1, n_terms + 1):
        bp2n = b + n2
        j = _F(bp2n * (bp2n + 1.), j, (z + bp2n + 1.) * t) * v  # (bp2n * (bp2n + 1.) * j + (z + bp2n + 1.) * t) * v
        n2 += 2.
        t *= t2
        cn /= n2 * (n2 + 1.)
        nm1 = n - 1
        c[nm1] = cn
        s = 0.
        if n > 1:
            coef = b - n
            for i in range(1, nm1 + 1):
                s = _F(coef * c[i - 1], d[nm1 - i], s)          # s += coef * c[i - 1] * d[nm1 - i]
                coef += b
        d[nm1] = _F(bm1, cn, s / n)             # bm1 * cn + s / n
        dj = d[nm1] * j
        total += dj
        if total <= 0.:
            return w, 3
        if abs(dj) <= eps * (total + l):
            ierr = 0
            break
        elif n == n_terms:
            ierr = 4
    if log_w:
        w = _logspace_add(w, log_u + _log(total))
    else:
        w += _exp(log_u + _log(total)) if u_0 else u * total
    return w, ierr


def _log1_exp_708(x):
    """toms708.c redefines R_Log1_Exp(x) with its own rexpm1(): ((x) > -M_LN2 ? log(-rexpm1(x)) : log1p(-exp(x)))."""
    return _log(-rexpm1(x)) if x > -M_LN2 else _log1p(-_exp(x))


def bratio(a, b, x, y, log_p):
    """R: bratio(a, b, x, y, &w, &w1, &ierr, log_p): (w, w1, ierr) with w = I_x(a, b), w1 = 1 - I_x(a, b).
    Only min(a, b) <= 1 is translated (NotImplementedError otherwise)."""
    d0 = ML_NEGINF if log_p else 0.
    d1 = 0. if log_p else 1.
    w = d0
    w1 = d0
    if x != x or y != y or a != a or b != b:
        return w, w1, 9
    if a < 0. or b < 0.:
        return w, w1, 1
    if a == 0. and b == 0.:
        return w, w1, 2
    if x < 0. or x > 1.:
        return w, w1, 3
    if y < 0. or y > 1.:
        return w, w1, 4
    eps = DBL_EPSILON
    z = x + y - 0.5 - 0.5
    if abs(z) > eps * 3.:
        return w, w1, 5
    if x == 0.:
        if a == 0.:
            return w, w1, 6
        return d0, d1, 0
    if y == 0.:
        if b == 0.:
            return w, w1, 7
        return d1, d0, 0
    if a == 0.:
        return d1, d0, 0
    if b == 0.:
        return d0, d1, 0

    eps = max(eps, 1e-15)
    a_lt_b = a < b
    if (b if a_lt_b else a) < eps * .001:
        if log_p:
            if a_lt_b:
                return _log1p(-a / (a + b)), _log(a / (a + b)), 0
            return _log(b / (a + b)), _log1p(-b / (a + b)), 0
        return b / (a + b), a / (a + b), 0

    if not min(a, b) <= 1.:
        raise NotImplementedError("bratio(): the branch for a > 1 and b > 1 (bfrac, basym) is not translated")

    ierr = 0
    do_swap = x > 0.5
    if do_swap:
        a0, x0, b0, y0 = b, y, a, x
    else:
        a0, x0, b0, y0 = a, x, b, y

    def finish(w, w1):
        return (w1, w, ierr) if do_swap else (w, w1, ierr)

    def end_from_w1(w1):
        if log_p:
            return finish(_log1p(-w1), _log(w1))
        return finish(0.5 - w1 + 0.5, w1)

    def w_bpser():
        w = bpser(a0, b0, x0, eps, log_p)
        return finish(w, _log1_exp_708(w) if log_p else 0.5 - w + 0.5)

    def w1_bpser():
        w1 = bpser(b0, a0, y0, eps, log_p)
        return finish(_log1_exp_708(w1) if log_p else 0.5 - w1 + 0.5, w1)

    if b0 < min(eps, eps * a0):
        w = fpser(a0, b0, x0, eps, log_p)
        return finish(w, _log1_exp_708(w) if log_p else 0.5 - w + 0.5)
    if a0 < min(eps, eps * b0) and b0 * x0 <= 1.:
        return end_from_w1(apser(a0, b0, x0, eps))

    did_bup = False
    n = 20
    w1 = None
    if max(a0, b0) > 1.:
        if b0 <= 1.:
            return w_bpser()
        if x0 >= 0.29:
            return w1_bpser()
        if x0 < 0.1 and _pow(x0 * b0, a0) <= 0.7:
            return w_bpser()
        if b0 > 15.:
            w1 = 0.
    else:
        if a0 >= min(0.2, b0):
            return w_bpser()
        if _pow(x0, a0) <= 0.9:
            return w_bpser()
        if x0 >= 0.3:
            return w1_bpser()
    if w1 is None:
        w1 = bup(b0, a0, y0, x0, n, eps, False)
        did_bup = True
        b0 += n
    w1, ierr1 = bgrat(b0, a0, y0, x0, w1, 15 * eps, False)
    if w1 == 0 or (0 < w1 < DBL_MIN):
        if did_bup:
            w1 = bup(b0 - n, a0, y0, x0, n, eps, True)
        else:
            w1 = ML_NEGINF
        w1, ierr1 = bgrat(b0, a0, y0, x0, w1, 15 * eps, True)
        if ierr1:
            ierr = 10 + ierr1
        if log_p:
            return finish(_log1_exp_708(w1), w1)
        return finish(-_expm1(w1), _exp(w1))
    if ierr1:
        ierr = 10 + ierr1
    return end_from_w1(w1)


# ------------------------------------------------------------------------------------------------------------------
# lbeta.c, pbeta.c, pt.c, qt.c
# ------------------------------------------------------------------------------------------------------------------
def lbeta(a, b):
    """R: lbeta(a, b)."""
    if a != a or b != b:
        return a + b
    p = q = a
    if b < p:
        p = b
    if b > q:
        q = b
    if p < 0:
        return ML_NAN
    if p == 0:
        return ML_POSINF
    if not math.isfinite(q):
        return ML_NEGINF
    if p >= 10:
        corr = lgammacor(p) + lgammacor(q) - lgammacor(p + q)
        # log(q) * -0.5 + M_LN_SQRT_2PI + corr + (p - 0.5) * log(p / (p + q)) + q * log1p(-p / (p + q))
        v = _F(_log(q), -0.5, M_LN_SQRT_2PI) + corr
        v = _F(p - 0.5, _log(p / (p + q)), v)
        return _F(q, _log1p(-p / (p + q)), v)
    if q >= 10:
        corr = lgammacor(q) - lgammacor(p + q)
        # lgammafn(p) + corr + p - p * log(p + q) + (q - 0.5) * log1p(-p / (p + q))
        v = _F(-p, _log(p + q), lgammafn(p) + corr + p)
        return _F(q - 0.5, _log1p(-p / (p + q)), v)
    if p < 1e-306:
        return _c_lgamma(p) + (_c_lgamma(q) - _c_lgamma(p + q))
    return _log(gammafn(p) * (gammafn(q) / gammafn(p + q)))


def pbeta_raw(x, a, b, lower_tail, log_p):
    d0 = ML_NEGINF if log_p else 0.
    d1 = 0. if log_p else 1.
    dt0, dt1 = (d0, d1) if lower_tail else (d1, d0)
    if x >= 1:
        return dt1
    if a == 0 or b == 0 or not math.isfinite(a) or not math.isfinite(b):
        if a == 0 and b == 0:
            return -M_LN2 if log_p else 0.5
        if a == 0 or _div(a, b) == 0:
            return dt1
        if b == 0 or _div(b, a) == 0:
            return dt0
        return dt0 if x < 0.5 else dt1
    if x <= 0:
        return dt0
    x1 = 0.5 - x + 0.5
    w, wc, _ierr = bratio(a, b, x, x1, log_p)
    return w if lower_tail else wc


def pbeta(x, a, b, lower_tail=True, log_p=False):
    """R: pbeta(x, a, b, lower_tail, log_p); only for min(a, b) <= 1 (see ``bratio``)."""
    if x != x or a != a or b != b:
        return x + a + b
    if a < 0 or b < 0:
        return ML_NAN
    return pbeta_raw(x, a, b, lower_tail, log_p)


def pt(x, n, lower_tail=True, log_p=False):
    """R: pt(x, n, lower_tail, log_p) (pt.c)."""
    if x != x or n != n:
        return x + n
    if n <= 0.0:
        return ML_NAN
    d0 = ML_NEGINF if log_p else 0.
    d1 = 0. if log_p else 1.
    if not math.isfinite(x):
        if x < 0:
            return d0 if lower_tail else d1
        return d1 if lower_tail else d0
    if not math.isfinite(n):
        return pnorm(x, 0.0, 1.0, lower_tail, log_p)

    nx = _F(x / n, x, 1.)                       # 1 + (x/n)*x
    if nx > 1e100:
        # -0.5*n*(2*log(fabs(x)) - log(n)) - lbeta(0.5*n, 0.5) - log(0.5*n)
        lval = _F(-0.5 * n, _F(2., _log(abs(x)), -_log(n)), -lbeta(0.5 * n, 0.5)) - _log(0.5 * n)
        val = lval if log_p else _exp(lval)
    elif n > x * x:
        val = pbeta(x * x / _F(x, x, n), 0.5, n / 2., False, log_p)     # x * x / (n + x * x)
    else:
        val = pbeta(1. / nx, n / 2., 0.5, True, log_p)

    if x <= 0.:
        lower_tail = not lower_tail
    if log_p:
        if lower_tail:
            return _log1p(-0.5 * _exp(val))
        return val - M_LN2
    val /= 2.
    return (0.5 - val + 0.5) if lower_tail else val


def qt(p, ndf, lower_tail=True, log_p=False):
    """R: qt(p, ndf, lower_tail, log_p) (qt.c)."""
    eps = 1.e-12
    if p != p or ndf != ndf:
        return p + ndf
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
    if ndf <= 0:
        return ML_NAN

    if ndf < 1:
        accu = 1e-13
        Eps = 1e-11
        it = 0
        if log_p:
            p = _exp(p) if lower_tail else -_expm1(p)
        else:
            p = p if lower_tail else (0.5 - p + 0.5)
        if p > 1 - DBL_EPSILON:
            return ML_POSINF
        pp = min(1 - DBL_EPSILON, p * (1 + Eps))
        ux = 1.
        while ux < DBL_MAX and pt(ux, ndf, True, False) < pp:
            ux *= 2
        pp = p * (1 - Eps)
        lx = -1.
        while lx > -DBL_MAX and pt(lx, ndf, True, False) > pp:
            lx *= 2
        while True:
            nx = 0.5 * (lx + ux)
            if pt(nx, ndf, True, False) > p:
                ux = nx
            else:
                lx = nx
            if not _div(ux - lx, abs(nx)) > accu:
                break
            it += 1
            if not it < 1000:
                break
        return 0.5 * (lx + ux)

    if ndf > 1e20:
        return qnorm(p, 0., 1., lower_tail, log_p)

    P = _exp(p) if log_p else p
    neg = (not lower_tail or P < 0.5) and (lower_tail or P > 0.5)
    is_neg_lower = (lower_tail == neg)
    if neg:
        if log_p:
            P = 2 * (P if lower_tail else -_expm1(p))
        else:
            P = 2 * (p if lower_tail else (0.5 - p + 0.5))
    else:
        if log_p:
            P = 2 * (-_expm1(p) if lower_tail else P)
        else:
            P = 2 * ((0.5 - p + 0.5) if lower_tail else p)

    if abs(ndf - 2) < eps:
        if P > DBL_MIN:
            if 3 * P < DBL_EPSILON:
                q = 1 / _sqrt(P)
            elif P > 0.9:
                q = (1 - P) * _sqrt(2 / (P * (2 - P)))
            else:
                q = _sqrt(2 / (P * (2 - P)) - 2)
        else:
            if log_p:
                q = _exp(-p / 2) / M_SQRT2 if is_neg_lower else _div(1, _sqrt(-_expm1(p)))
            else:
                q = ML_POSINF
    elif ndf < 1 + eps:
        if P == 1.:
            q = 0.
        elif P > 0:
            q = _div(1, tanpi(P / 2.))
        else:
            if log_p:
                q = M_1_PI * _exp(-p) if is_neg_lower else _div(-1., M_PI * _expm1(p))
            else:
                q = ML_POSINF
    else:
        x = 0.
        log_P2 = 0.
        a = 1 / (ndf - 0.5)
        b = 48 / (a * a)
        c = _F(_F(20700 * a / b - 98, a, -16), a, 96.36)        # ((20700 * a / b - 98) * a - 16) * a + 96.36
        d = ((94.5 / (b + c) - 3) / b + 1) * _sqrt(a * M_PI_2) * ndf
        P_ok1 = P > DBL_MIN or not log_p
        P_ok = P_ok1
        y = 0.
        if P_ok1:
            y = _pow(d * P, 2.0 / ndf)
            P_ok = (y >= DBL_EPSILON)
        if not P_ok:
            if is_neg_lower:
                log_P2 = p if log_p else _log(p)                # R_D_log(p)
            else:
                log_P2 = _R_Log1_Exp(p) if log_p else _log1p(-p)    # R_D_LExp(p)
            x = (_log(d) + M_LN2 + log_P2) / ndf
            y = _exp(2 * x)

        if (ndf < 2.1 and P > 0.5) or y > 0.05 + a:
            if P_ok:
                x = qnorm(0.5 * P, 0., 1., True, False)
            else:
                x = qnorm(log_P2, 0., 1., lower_tail, True)
            y = x * x
            if ndf < 5:
                c = _F(0.3 * (ndf - 4.5), x + 0.6, c)           # c += 0.3 * (ndf - 4.5) * (x + 0.6)
            # (((0.05 * d * x - 5) * x - 7) * x - 2) * x + b + c
            c = _F(_F(_F(_F(0.05 * d, x, -5), x, -7), x, -2), x, b) + c
            # (((((0.4 * y + 6.3) * y + 36) * y + 94.5) / c - y - 3) / b + 1) * x
            y = ((_F(_F(_F(0.4, y, 6.3), y, 36), y, 94.5) / c - y - 3) / b + 1) * x
            y = _expm1(a * y * y)
            q = _sqrt(ndf * y)
        elif not P_ok and x < -M_LN2 * _DBL_MANT_DIG:
            q = _sqrt(ndf) * _exp(-x)
        else:
            # ((1 / (((ndf + 6) / (ndf * y) - 0.089 * d - 0.822) * (ndf + 2) * 3) + 0.5 / (ndf + 4)) * y - 1)
            #     * (ndf + 1) / (ndf + 2) + 1 / y
            inner = _F(-0.089, d, _div(ndf + 6, ndf * y)) - 0.822
            T = _div(1, inner * (ndf + 2) * 3) + 0.5 / (ndf + 4)
            y = _F(T, y, -1) * (ndf + 1) / (ndf + 2) + _div(1, y)
            q = _sqrt(ndf * y)

        if P_ok1:
            M = abs(math.sqrt(DBL_MAX / 2.) - ndf)
            it = 0
            while it < 10:
                it += 1
                y = dt(q, ndf, False)
                if not y > 0:
                    break
                x = _div(pt(q, ndf, False, False) - P / 2, y)
                if not math.isfinite(x):
                    break
                if not abs(x) > 1e-14 * abs(q):
                    break
                if abs(q) < M:
                    F = q * (ndf + 1) / (2 * _F(q, q, ndf))     # q * (ndf + 1) / (2 * (q * q + ndf))
                else:
                    F = (ndf + 1) / (2 * (q + ndf / q))
                del_q = x * _F(x, F, 1.)                        # x * (1. + x * F)
                if math.isfinite(del_q) and math.isfinite(q + del_q):
                    q += del_q
                elif math.isfinite(x) and math.isfinite(q + x):
                    q += x
                else:
                    break
    return -q if neg else q
