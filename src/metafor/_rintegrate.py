# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of the QUADPACK routines behind R's integrate(): dqagie/dqk15i (infinite range), dqagse/dqk21
# (finite range), dqelg (epsilon algorithm) and dqpsrt (sort), from R 4.6.0 src/appl/integrate.c
# (Copyright (C) 2001-2025 The R Core Team, GPL >= 2; the C code is itself a translation of the public domain
# QUADPACK routines).  The statements follow the C code one for one, so the floating-point path is R's; where R's C
# compiler fuses a multiplication with an addition inside one expression (arm64 macOS builds), the same fused
# multiply-add is used (see _fma.rfma).
"""R: ``integrate(f, lower, upper, subdivisions, rel.tol, abs.tol)`` with R's own QUADPACK translation."""

import math
import sys

from ._fma import rfma

_EPS = sys.float_info.epsilon
_DBL_MIN = sys.float_info.min
_DBL_MAX = sys.float_info.max

_WG15 = (0., .129484966168869693270611432679082, 0., .27970539148927666790146777142378, 0.,
         .381830050505118944950369775488975, 0., .417959183673469387755102040816327)
_XGK15 = (.991455371120812639206854697526329, .949107912342758524526189684047851,
          .864864423359769072789712788640926, .741531185599394439863864773280788,
          .58608723546769113029414483825873, .405845151377397166906606412076961,
          .207784955007898467600689403773245, 0.)
_WGK15 = (.02293532201052922496373200805897, .063092092629978553290700663189204,
          .104790010322250183839876322541518, .140653259715525918745189590510238,
          .16900472663926790282658342659855, .190350578064785409913256402421014,
          .204432940075298892414161999234649, .209482141084727828012999174891714)

_WG21 = (.066671344308688137593568809893332, .149451349150580593145776339657697,
         .219086362515982043995534934228163, .269266719309996355091226921569469,
         .295524224714752870173892994651338)
_XGK21 = (.995657163025808080735527280689003, .973906528517171720077964012084452,
          .930157491355708226001207180059508, .865063366688984510732096688423493,
          .780817726586416897063717578345042, .679409568299024406234327365114874,
          .562757134668604683339000099272694, .433395394129247190799265943165784,
          .294392862701460198131126603103866, .14887433898163121088482600112972, 0.)
_WGK21 = (.011694638867371874278064396062192, .03255816230796472747881897245939,
          .05475589657435199603138130024458, .07503967481091995276704314091619,
          .093125454583697605535065465083366, .109387158802297641899210590325805,
          .123491976262065851077958109831074, .134709217311473325928054001771707,
          .142775938577060080797094273138717, .147739104901338491374841515972068,
          .149445554002916905664936468389821)


def _div(a, b):
    """IEEE division (C semantics: x/0 is +-inf or nan, never an exception)."""
    try:
        return a / b
    except ZeroDivisionError:
        if a != a or a == 0:
            return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, b)


def _pow15(x):
    return math.pow(x, 1.5)


def _qk15i(f, boun, inf, a, b):
    """rdqk15i: returns (result, abserr, resabs, resasc).  ``f`` maps a list of abscissae to a list of values."""
    dinf = float(min(1, inf))
    centr = (a + b) * .5
    hlgth = (b - a) * .5
    tabsc1 = boun + dinf * (1. - centr) / centr
    vec = [0.0] * 15
    vec2 = [0.0] * 15
    vec[0] = tabsc1
    if inf == 2:
        vec2[0] = -tabsc1
    for j in range(1, 8):
        absc = hlgth * _XGK15[j - 1]
        absc1 = centr - absc
        absc2 = centr + absc
        tabsc1 = boun + dinf * (1. - absc1) / absc1
        tabsc2 = boun + dinf * (1. - absc2) / absc2
        vec[2 * j - 1] = tabsc1
        vec[2 * j] = tabsc2
        if inf == 2:
            vec2[2 * j - 1] = -tabsc1
            vec2[2 * j] = -tabsc2
    vec = f(vec)
    if inf == 2:
        vec2 = f(vec2)
    fval1 = vec[0]
    if inf == 2:
        fval1 += vec2[0]
    fc = fval1 / centr / centr
    resg = _WG15[7] * fc
    resk = _WGK15[7] * fc
    resabs = abs(resk)
    fv1 = [0.0] * 7
    fv2 = [0.0] * 7
    for j in range(1, 8):
        absc = hlgth * _XGK15[j - 1]
        absc1 = centr - absc
        absc2 = centr + absc
        fval1 = vec[2 * j - 1]
        fval2 = vec[2 * j]
        if inf == 2:
            fval1 += vec2[2 * j - 1]
        if inf == 2:
            fval2 += vec2[2 * j]
        fval1 = fval1 / absc1 / absc1
        fval2 = fval2 / absc2 / absc2
        fv1[j - 1] = fval1
        fv2[j - 1] = fval2
        fsum = fval1 + fval2
        resg = rfma(_WG15[j - 1], fsum, resg)
        resk = rfma(_WGK15[j - 1], fsum, resk)
        resabs = rfma(_WGK15[j - 1], abs(fval1) + abs(fval2), resabs)
    reskh = resk * .5
    resasc = _WGK15[7] * abs(fc - reskh)
    for j in range(1, 8):
        resasc = rfma(_WGK15[j - 1], abs(fv1[j - 1] - reskh) + abs(fv2[j - 1] - reskh), resasc)
    result = resk * hlgth
    resasc *= hlgth
    resabs *= hlgth
    abserr = abs((resk - resg) * hlgth)
    if resasc != 0. and abserr != 0.:
        abserr = resasc * min(1., _pow15(abserr * 200. / resasc))
    if resabs > _DBL_MIN / (_EPS * 50.):
        abserr = max(_EPS * 50. * resabs, abserr)
    return result, abserr, resabs, resasc


def _qk21(f, a, b):
    """rdqk21: returns (result, abserr, resabs, resasc)."""
    centr = (a + b) * .5
    hlgth = (b - a) * .5
    dhlgth = abs(hlgth)
    resg = 0.
    vec = [0.0] * 21
    vec[0] = centr
    for j in range(1, 6):
        jtw = 2 * j
        absc = hlgth * _XGK21[jtw - 1]
        vec[2 * j - 1] = centr - absc
        vec[2 * j] = centr + absc
    for j in range(1, 6):
        jtwm1 = 2 * j - 1
        absc = hlgth * _XGK21[jtwm1 - 1]
        vec[2 * j + 9] = centr - absc
        vec[2 * j + 10] = centr + absc
    vec = f(vec)
    fc = vec[0]
    resk = _WGK21[10] * fc
    resabs = abs(resk)
    fv1 = [0.0] * 10
    fv2 = [0.0] * 10
    for j in range(1, 6):
        jtw = 2 * j
        fval1 = vec[2 * j - 1]
        fval2 = vec[2 * j]
        fv1[jtw - 1] = fval1
        fv2[jtw - 1] = fval2
        fsum = fval1 + fval2
        resg = rfma(_WG21[j - 1], fsum, resg)
        resk = rfma(_WGK21[jtw - 1], fsum, resk)
        resabs = rfma(_WGK21[jtw - 1], abs(fval1) + abs(fval2), resabs)
    for j in range(1, 6):
        jtwm1 = 2 * j - 1
        fval1 = vec[2 * j + 9]
        fval2 = vec[2 * j + 10]
        fv1[jtwm1 - 1] = fval1
        fv2[jtwm1 - 1] = fval2
        fsum = fval1 + fval2
        resk = rfma(_WGK21[jtwm1 - 1], fsum, resk)
        resabs = rfma(_WGK21[jtwm1 - 1], abs(fval1) + abs(fval2), resabs)
    reskh = resk * .5
    resasc = _WGK21[10] * abs(fc - reskh)
    for j in range(1, 11):
        resasc = rfma(_WGK21[j - 1], abs(fv1[j - 1] - reskh) + abs(fv2[j - 1] - reskh), resasc)
    result = resk * hlgth
    resabs *= dhlgth
    resasc *= dhlgth
    abserr = abs((resk - resg) * hlgth)
    if resasc != 0. and abserr != 0.:
        abserr = resasc * min(1., _pow15(abserr * 200. / resasc))
    if resabs > _DBL_MIN / (_EPS * 50.):
        abserr = max(_EPS * 50. * resabs, abserr)
    return result, abserr, resabs, resasc


def _qelg(n, epstab, res3la, nres):
    """rdqelg.  ``epstab`` (0-based list of 52) and ``res3la`` (list of 3) are updated in place.
    Returns (n, result, abserr, nres)."""
    E = epstab
    nres += 1
    abserr = _DBL_MAX
    result = E[n - 1]
    if n < 3:
        abserr = max(abserr, _EPS * 5. * abs(result))
        return n, result, abserr, nres
    limexp = 50
    E[n + 1] = E[n - 1]
    newelm = (n - 1) // 2
    E[n - 1] = _DBL_MAX
    num = n
    k1 = n
    done = False
    for i in range(1, newelm + 1):
        k2 = k1 - 1
        k3 = k1 - 2
        res = E[k1 + 1]
        e0 = E[k3 - 1]
        e1 = E[k2 - 1]
        e2 = res
        e1abs = abs(e1)
        delta2 = e2 - e1
        err2 = abs(delta2)
        tol2 = max(abs(e2), e1abs) * _EPS
        delta3 = e1 - e0
        err3 = abs(delta3)
        tol3 = max(e1abs, abs(e0)) * _EPS
        if err2 <= tol2 and err3 <= tol3:
            result = res
            abserr = err2 + err3
            done = True
            break
        e3 = E[k1 - 1]
        E[k1 - 1] = e1
        delta1 = e1 - e3
        err1 = abs(delta1)
        tol1 = max(e1abs, abs(e3)) * _EPS
        ok = False
        if err1 > tol1 and err2 > tol2 and err3 > tol3:
            ss = 1. / delta1 + 1. / delta2 - 1. / delta3
            epsinf = abs(ss * e1)
            if epsinf > 1e-4:
                ok = True
        if not ok:
            n = i + i - 1
            break
        res = e1 + 1. / ss
        E[k1 - 1] = res
        k1 -= 2
        errA = err2 + abs(res - e2) + err3
        if errA <= abserr:
            abserr = errA
            result = res
    if done:
        abserr = max(abserr, _EPS * 5. * abs(result))
        return n, result, abserr, nres
    if n == limexp:
        n = 2 * (limexp // 2) - 1
    ib = 2 if (num // 2) * 2 == num else 1
    ie = newelm + 1
    for i in range(1, ie + 1):
        ib2 = ib + 2
        E[ib - 1] = E[ib2 - 1]
        ib = ib2
    if num != n:
        indx = num - n + 1
        for i in range(1, n + 1):
            E[i - 1] = E[indx - 1]
            indx += 1
    if nres >= 4:
        abserr = abs(result - res3la[2]) + abs(result - res3la[1]) + abs(result - res3la[0])
        res3la[0] = res3la[1]
        res3la[1] = res3la[2]
        res3la[2] = result
    else:
        res3la[nres - 1] = result
        abserr = _DBL_MAX
    abserr = max(abserr, _EPS * 5. * abs(result))
    return n, result, abserr, nres


def _qpsrt(limit, last, maxerr, elist, iord, nrmax):
    """rdqpsrt (1-based ``elist`` and ``iord``).  Returns (maxerr, ermax, nrmax)."""
    if last <= 2:
        iord[1] = 1
        iord[2] = 2
    else:
        errmax = elist[maxerr]
        if nrmax > 1:
            ido = nrmax - 1
            for _ in range(1, ido + 1):
                isucc = iord[nrmax - 1]
                if errmax <= elist[isucc]:
                    break
                iord[nrmax] = isucc
                nrmax -= 1
        if last > limit // 2 + 2:
            jupbn = limit + 3 - last
        else:
            jupbn = last
        errmin = elist[last]
        jbnd = jupbn - 1
        placed = False
        i = nrmax + 1
        while i <= jbnd:
            isucc = iord[i]
            if errmax >= elist[isucc]:
                iord[i - 1] = maxerr
                j = i
                k = jbnd
                while j <= jbnd:
                    isucc = iord[k]
                    if errmin < elist[isucc]:
                        iord[k + 1] = last
                        placed = True
                        break
                    iord[k + 1] = isucc
                    j += 1
                    k -= 1
                if not placed:
                    iord[i] = last
                    placed = True
                break
            iord[i - 1] = isucc
            i += 1
        if not placed:
            iord[jbnd] = maxerr
            iord[jupbn] = last
    maxerr = iord[nrmax]
    return maxerr, elist[maxerr], nrmax


def _qag(f, a, b, epsabs, epsrel, limit, infinite, boun=0.0, inf=0):
    """rdqagie (``infinite``) or rdqagse.  Returns (result, abserr, neval, ier, last)."""
    if infinite:
        def rule(lo, hi):
            return _qk15i(f, boun, inf, lo, hi)
        a_, b_ = 0., 1.
    else:
        def rule(lo, hi):
            return _qk21(f, lo, hi)
        a_, b_ = a, b
    alist = [0.0] * (limit + 2)
    blist = [0.0] * (limit + 2)
    rlist = [0.0] * (limit + 2)
    elist = [0.0] * (limit + 2)
    iord = [0] * (limit + 2)
    ier = 0
    last = 0
    result = 0.
    abserr = 0.
    alist[1] = a_
    blist[1] = b_
    rlist[1] = 0.
    elist[1] = 0.
    if infinite:
        iord[1] = 0
    if epsabs <= 0. and epsrel < max(_EPS * 50., 5e-29):
        return result, abserr, 0, 6, last
    uflow = _DBL_MIN
    oflow = _DBL_MAX
    ierro = 0
    result, abserr, defabs, resabs = rule(a_, b_)
    last = 1
    rlist[1] = result
    elist[1] = abserr
    iord[1] = 1
    dres = abs(result)
    errbnd = max(epsabs, epsrel * dres)
    if abserr <= _EPS * 100. * defabs and abserr > errbnd:
        ier = 2
    if limit == 1:
        ier = 1
    if ier != 0 or (abserr <= errbnd and abserr != resabs) or abserr == 0.:
        return _qag_finish(infinite, inf, result, abserr, last, ier, 0, 0.0, 0.0, 0.0, 0.0, False, rlist, True)
    rlist2 = [0.0] * 52
    res3la = [0.0, 0.0, 0.0]
    rlist2[0] = result
    errmax = abserr
    maxerr = 1
    area = result
    errsum = abserr
    abserr = oflow
    nrmax = 1
    nres = 0
    numrl2 = 2
    ktmin = 0
    extrap = False
    noext = False
    iroff1 = iroff2 = iroff3 = 0
    ksgn = -1
    if dres >= rfma(-_EPS, 50., 1.) * defabs:
        ksgn = 1
    small = 0.0
    erlarg = 0.0
    ertest = 0.0
    correc = 0.0
    goto115 = False
    last = 2
    while last <= limit:
        a1 = alist[maxerr]
        b1 = (alist[maxerr] + blist[maxerr]) * .5
        a2 = b1
        b2 = blist[maxerr]
        erlast = errmax
        area1, error1, resabs, defab1 = rule(a1, b1)
        area2, error2, resabs, defab2 = rule(a2, b2)
        area12 = area1 + area2
        erro12 = error1 + error2
        errsum = errsum + erro12 - errmax
        area = area + area12 - rlist[maxerr]
        if not (defab1 == error1 or defab2 == error2):
            if abs(rlist[maxerr] - area12) <= abs(area12) * 1e-5 and erro12 >= errmax * .99:
                if extrap:
                    iroff2 += 1
                else:
                    iroff1 += 1
            if last > 10 and erro12 > errmax:
                iroff3 += 1
        rlist[maxerr] = area1
        rlist[last] = area2
        errbnd = max(epsabs, epsrel * abs(area))
        if iroff1 + iroff2 >= 10 or iroff3 >= 20:
            ier = 2
        if iroff2 >= 5:
            ierro = 3
        if last == limit:
            ier = 1
        if max(abs(a1), abs(b2)) <= rfma(_EPS, 100., 1.) * rfma(uflow, 1e3, abs(a2)):
            ier = 4
        if infinite:
            small_cond = error2 <= error1
        else:
            small_cond = not (error2 > error1)
        if small_cond:
            alist[last] = a2
            blist[maxerr] = b1
            blist[last] = b2
            elist[maxerr] = error1
            elist[last] = error2
        else:
            alist[maxerr] = a2
            alist[last] = a1
            blist[last] = b1
            rlist[maxerr] = area2
            rlist[last] = area1
            elist[maxerr] = error2
            elist[last] = error1
        maxerr, errmax, nrmax = _qpsrt(limit, last, maxerr, elist, iord, nrmax)
        if errsum <= errbnd:
            goto115 = True
            break
        if ier != 0:
            break
        if last == 2:
            small = .375 if infinite else abs(b - a) * .375
            erlarg = errsum
            ertest = errbnd
            rlist2[1] = area
            last += 1
            continue
        if noext:
            last += 1
            continue
        erlarg -= erlast
        if abs(b1 - a1) > small:
            erlarg += erro12
        if not extrap:
            if abs(blist[maxerr] - alist[maxerr]) > small:
                last += 1
                continue
            extrap = True
            nrmax = 2
        skip_to_l90 = False
        if ierro != 3 and erlarg > ertest:
            idd = nrmax
            jupbnd = last
            if last > limit // 2 + 2:
                jupbnd = limit + 3 - last
            for _ in range(idd, jupbnd + 1):
                maxerr = iord[nrmax]
                errmax = elist[maxerr]
                if abs(blist[maxerr] - alist[maxerr]) > small:
                    skip_to_l90 = True
                    break
                nrmax += 1
        if skip_to_l90:
            last += 1
            continue
        numrl2 += 1
        rlist2[numrl2 - 1] = area
        numrl2, reseps, abseps, nres = _qelg(numrl2, rlist2, res3la, nres)
        ktmin += 1
        if ktmin > 5 and abserr < errsum * .001:
            ier = 5
        if abseps < abserr:
            ktmin = 0
            abserr = abseps
            result = reseps
            correc = erlarg
            ertest = max(epsabs, epsrel * abs(reseps))
            if abserr <= ertest:
                break
        if numrl2 == 1:
            noext = True
        if ier == 5:
            break
        maxerr = iord[1]
        errmax = elist[maxerr]
        nrmax = 1
        extrap = False
        small *= .5
        erlarg = errsum
        last += 1
    # ---- after the loop
    if not goto115:
        if abserr == oflow:
            goto115 = True
        else:
            go130 = False
            if infinite:
                if ier + ierro != 0:
                    if ierro == 3:
                        abserr += correc
                    if ier == 0:
                        ier = 3
                    if result == 0. or area == 0.:
                        if abserr > errsum:
                            goto115 = True
                        elif area == 0.:
                            go130 = True
                    else:
                        if abserr / abs(result) > errsum / abs(area):
                            goto115 = True
                if not goto115 and not go130:
                    if ksgn == -1 and max(abs(result), abs(area)) <= defabs * .01:
                        pass
                    elif .01 > _div(result, area) or _div(result, area) > 100. or errsum > abs(area):
                        ier = 6
            else:
                if ier + ierro != 0:
                    if ierro == 3:
                        abserr += correc
                    if ier == 0:
                        ier = 3
                    if result == 0. or area == 0.:
                        if abserr > errsum:
                            goto115 = True
                        elif area == 0.:
                            go130 = True
                    else:
                        if abserr / abs(result) > errsum / abs(area):
                            goto115 = True
                if not goto115 and not go130:
                    if (not (ksgn == -1 and max(abs(result), abs(area)) <= defabs * .01)
                            and (.01 > _div(result, area) or _div(result, area) > 100. or errsum > abs(area))):
                        ier = 5
    if goto115:
        result = 0.
        for k in range(1, last + 1):
            result += rlist[k]
        abserr = errsum
    return _qag_finish(infinite, inf, result, abserr, last, ier, 0, 0.0, 0.0, 0.0, 0.0, False, rlist, False)


def _qag_finish(infinite, inf, result, abserr, last, ier, _a, _b, _c, _d, _e, _f, _rlist, early):
    if infinite:
        neval = last * 30 - 15
        if inf == 2:
            neval <<= 1
        if ier > 2:
            ier -= 1
    else:
        neval = last * 42 - 21
    return result, abserr, neval, ier, last


_IER_MSG = {1: "maximum number of subdivisions reached", 2: "roundoff error was detected",
            3: "extremely bad integrand behaviour", 4: "roundoff error is detected in the extrapolation table",
            5: "the integral is probably divergent", 6: "the input is invalid"}


def r_integrate_full(f, lower, upper, subdivisions=100, rel_tol=_EPS ** 0.25, abs_tol=None):
    """R: ``integrate(f, lower, upper, subdivisions=, rel.tol=, abs.tol=)`` with ``stop.on.error = TRUE``.

    ``f`` is a scalar function (R passes vectors of 15 or 21 points; the values are the same).  Returns
    ``(value, abs_error, subdivisions)``; raises ``ValueError`` with R's message where R stops."""
    if abs_tol is None:
        abs_tol = rel_tol
    if lower != lower or upper != upper:
        raise ValueError("a limit is NA or NaN")
    limit = int(subdivisions)
    if limit < 1 or (abs_tol <= 0 and rel_tol < max(50 * _EPS, 0.5e-28)):
        raise ValueError("invalid parameter values")

    def fvec(xs):
        out = []
        for x in xs:
            v = float(f(x))
            if not math.isfinite(v):
                raise ValueError("non-finite function value")
            out.append(v)
        return out

    if math.isfinite(lower) and math.isfinite(upper):
        res = _qag(fvec, lower, upper, abs_tol, rel_tol, limit, False)
    else:
        if math.isfinite(lower):
            inf, bound = 1, lower
        elif math.isfinite(upper):
            inf, bound = -1, upper
        else:
            inf, bound = 2, 0.0
        res = _qag(fvec, 0., 1., abs_tol, rel_tol, limit, True, boun=bound, inf=inf)
    value, abserr, neval, ier, last = res
    if ier == 6 or ier > 0:
        raise ValueError(_IER_MSG.get(ier, "integration failed"))
    return value, abserr, last


def r_integrate(f, lower, upper, subdivisions=100, rel_tol=_EPS ** 0.25, abs_tol=None):
    """R: ``integrate(...)$value``."""
    return r_integrate_full(f, lower, upper, subdivisions, rel_tol, abs_tol)[0]
