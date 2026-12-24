#
# Copyright (c) 1992, Michael J. D. Powell (M.J.D.Powell@damtp.cam.ac.uk)
# Copyright (c) 2004, Jean-Sebastien Roy (js@jeannot.org)
#
# Permission is hereby granted, free of charge, to any person obtaining a
# copy of this software and associated documentation files (the
# "Software"), to deal in the Software without restriction, including
# without limitation the rights to use, copy, modify, merge, publish,
# distribute, sublicense, and/or sell copies of the Software, and to
# permit persons to whom the Software is furnished to do so, subject to
# the following conditions:
#
# The above copyright notice and this permission notice shall be included
# in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS
# OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
# IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY
# CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,
# TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE
# SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
#

# Mechanical control-flow translation of NLopt 2.10.1 cobyla.c.
# Powell COBYLA2 (cobylb and trstlp). Regenerate with tools/generate_nlopt_cobyla_kernel.py.
from ._nlopt_cobyla_support import (
    HUGE_VAL, NLOPT_FORCED_STOP, NLOPT_FTOL_REACHED, NLOPT_MAXEVAL_REACHED,
    NLOPT_MAXTIME_REACHED, NLOPT_MINF_MAX_REACHED, NLOPT_ROUNDOFF_LIMITED,
    NLOPT_SUCCESS, NLOPT_XTOL_REACHED, _Array, _div, fabs, lcg_urand,
    nlopt_isinf, nlopt_stop_evals, nlopt_stop_forced, nlopt_stop_ftol, nlopt_stop_time, sqrt,
)

def cobylb(n, m, mpp, x, minf, rhobeg, rhoend, stop, lb, ub, iprint, con, sim, simi, datmat, a, vsig, veta, sigbar, dx, w, iact, calcfc, state):
    pc = 'B214'
    while True:
        if pc == 'B214':
            cmin = 0.0
            cmax = 0.0
            prerem = 0.0
            prerec = 0.0
            parsig = 0.0
            rho = _Array([0.0])
            sum = 0.0
            f = _Array([0.0])
            iflag = 0
            ifull = _Array([0])
            rc = NLOPT_SUCCESS
            seed = _Array([((n[0] + m[0]) & 0xffffffff)])
            minf[0] = HUGE_VAL
            a_dim1 = n[0]
            a_offset = (1 + (a_dim1 * 1))
            a -= a_offset
            simi_dim1 = n[0]
            simi_offset = (1 + (simi_dim1 * 1))
            simi -= simi_offset
            sim_dim1 = n[0]
            sim_offset = (1 + (sim_dim1 * 1))
            sim -= sim_offset
            datmat_dim1 = mpp[0]
            datmat_offset = (1 + (datmat_dim1 * 1))
            datmat -= datmat_offset
            x -= 1
            con -= 1
            vsig -= 1
            veta -= 1
            sigbar -= 1
            dx -= 1
            w -= 1
            iact -= 1
            lb -= 1
            ub -= 1
            iptem = (n[0] if (n[0] <= 4) else 4)
            iptemp = (iptem + 1)
            np = (n[0] + 1)
            mp = (m[0] + 1)
            alpha = .25
            beta = 2.1
            gamma_ = .5
            delta = 1.1
            rho[0] = rhobeg[0]
            parmu = 0.
            temp = _div(1., rho[0])
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                sim[(i__ + (np * sim_dim1))] = x[i__]
                i__2 = n[0]
                j = 1
                while (j <= i__2):
                    sim[(i__ + (j * sim_dim1))] = 0.
                    simi[(i__ + (j * simi_dim1))] = 0.
                    j += 1
                rhocur = rho[0]
                if ((x[i__] + rhocur) > ub[i__]):
                    if ((x[i__] - rhocur) >= lb[i__]):
                        rhocur = (-rhocur)
                    else:
                        if ((ub[i__] - x[i__]) > (x[i__] - lb[i__])):
                            rhocur = (0.5 * (ub[i__] - x[i__]))
                        else:
                            rhocur = (0.5 * (x[i__] - lb[i__]))
                sim[(i__ + (i__ * sim_dim1))] = rhocur
                simi[(i__ + (i__ * simi_dim1))] = _div(1.0, rhocur)
                i__ += 1
            jdrop = np
            ibrnch = 0
            pc = 'L40'
            continue
        elif pc == 'L40':
            if nlopt_stop_forced(stop):
                rc = NLOPT_FORCED_STOP
            else:
                if (stop.nevals_p[0] > 0):
                    if nlopt_stop_evals(stop):
                        rc = NLOPT_MAXEVAL_REACHED
                    else:
                        if nlopt_stop_time(stop):
                            rc = NLOPT_MAXTIME_REACHED
            pc = 'L600' if (rc != NLOPT_SUCCESS) else 'B161'
            continue
        elif pc == 'B161':
            stop.nevals_p[0] += 1
            pc = 'B159' if calcfc(n[0], m[0], x.advance(1), f, con.advance(1), state) else 'B158'
            continue
        elif pc == 'B159':
            rc = NLOPT_FORCED_STOP
            pc = 'L600'
            continue
        elif pc == 'B158':
            resmax = 0.
            feasible = 1
            if (m[0] > 0):
                i__1 = m[0]
                k = 1
                while (k <= i__1):
                    d__1 = resmax
                    d__2 = (-con[k])
                    resmax = (d__1 if (d__1 >= d__2) else d__2)
                    if (d__2 > state.con_tol[(k - 1)]):
                        feasible = 0
                    k += 1
            pc = 'B154' if ((f[0] < stop.minf_max) and feasible) else 'B153'
            continue
        elif pc == 'B154':
            rc = NLOPT_MINF_MAX_REACHED
            pc = 'L620'
            continue
        elif pc == 'B153':
            if ((stop.nevals_p[0] == (iprint[0] - 1)) or (iprint[0] == 3)):
                i__1 = iptem
                i__ = 1
                while (i__ <= i__1):
                    i__ += 1
                if (iptem < n[0]):
                    i__1 = n[0]
                    i__ = iptemp
                    while (i__ <= i__1):
                        i__ += 1
            con[mp] = f[0]
            con[mpp[0]] = resmax
            pc = 'L440' if (ibrnch == 1) else 'B149'
            continue
        elif pc == 'B149':
            i__1 = mpp[0]
            k = 1
            while (k <= i__1):
                datmat[(k + (jdrop * datmat_dim1))] = con[k]
                k += 1
            pc = 'L130' if (stop.nevals_p[0] > np) else 'B146'
            continue
        elif pc == 'B146':
            if (jdrop <= n[0]):
                if (datmat[(mp + (np * datmat_dim1))] <= f[0]):
                    x[jdrop] = sim[(jdrop + (np * sim_dim1))]
                else:
                    rhocur = (x[jdrop] - sim[(jdrop + (np * sim_dim1))])
                    sim[(jdrop + (np * sim_dim1))] = x[jdrop]
                    i__1 = mpp[0]
                    k = 1
                    while (k <= i__1):
                        datmat[(k + (jdrop * datmat_dim1))] = datmat[(k + (np * datmat_dim1))]
                        datmat[(k + (np * datmat_dim1))] = con[k]
                        k += 1
                    i__1 = jdrop
                    k = 1
                    while (k <= i__1):
                        sim[(jdrop + (k * sim_dim1))] = (-rhocur)
                        temp = 0.
                        i__2 = jdrop
                        i__ = k
                        while (i__ <= i__2):
                            temp -= simi[(i__ + (k * simi_dim1))]
                            i__ += 1
                        simi[(jdrop + (k * simi_dim1))] = temp
                        k += 1
            pc = 'B144' if (stop.nevals_p[0] <= n[0]) else 'L130'
            continue
        elif pc == 'B144':
            jdrop = stop.nevals_p[0]
            x[jdrop] += sim[(jdrop + (jdrop * sim_dim1))]
            pc = 'L40'
            continue
        elif pc == 'L130':
            ibrnch = 1
            pc = 'L140'
            continue
        elif pc == 'L140':
            phimin = (datmat[(mp + (np * datmat_dim1))] + (parmu * datmat[(mpp[0] + (np * datmat_dim1))]))
            nbest = np
            i__1 = n[0]
            j = 1
            while (j <= i__1):
                temp = (datmat[(mp + (j * datmat_dim1))] + (parmu * datmat[(mpp[0] + (j * datmat_dim1))]))
                if (temp < phimin):
                    nbest = j
                    phimin = temp
                else:
                    if ((temp == phimin) and (parmu == 0.)):
                        if (datmat[(mpp[0] + (j * datmat_dim1))] < datmat[(mpp[0] + (nbest * datmat_dim1))]):
                            nbest = j
                j += 1
            if (nbest <= n[0]):
                i__1 = mpp[0]
                i__ = 1
                while (i__ <= i__1):
                    temp = datmat[(i__ + (np * datmat_dim1))]
                    datmat[(i__ + (np * datmat_dim1))] = datmat[(i__ + (nbest * datmat_dim1))]
                    datmat[(i__ + (nbest * datmat_dim1))] = temp
                    i__ += 1
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    temp = sim[(i__ + (nbest * sim_dim1))]
                    sim[(i__ + (nbest * sim_dim1))] = 0.
                    sim[(i__ + (np * sim_dim1))] += temp
                    tempa = 0.
                    i__2 = n[0]
                    k = 1
                    while (k <= i__2):
                        sim[(i__ + (k * sim_dim1))] -= temp
                        tempa -= simi[(k + (i__ * simi_dim1))]
                        k += 1
                    simi[(nbest + (i__ * simi_dim1))] = tempa
                    i__ += 1
            error = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                i__2 = n[0]
                j = 1
                while (j <= i__2):
                    temp = 0.
                    if (i__ == j):
                        temp += (-1.)
                    i__3 = n[0]
                    k = 1
                    while (k <= i__3):
                        if (sim[(k + (j * sim_dim1))] != 0):
                            temp += (simi[(i__ + (k * simi_dim1))] * sim[(k + (j * sim_dim1))])
                        k += 1
                    d__1 = error
                    d__2 = fabs(temp)
                    error = (d__1 if (d__1 >= d__2) else d__2)
                    j += 1
                i__ += 1
            pc = 'B130' if (error > .1) else 'B129'
            continue
        elif pc == 'B130':
            rc = NLOPT_ROUNDOFF_LIMITED
            pc = 'L600'
            continue
        elif pc == 'B129':
            i__2 = mp
            k = 1
            while (k <= i__2):
                con[k] = (-datmat[(k + (np * datmat_dim1))])
                i__1 = n[0]
                j = 1
                while (j <= i__1):
                    w[j] = (datmat[(k + (j * datmat_dim1))] + con[k])
                    j += 1
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    temp = 0.
                    i__3 = n[0]
                    j = 1
                    while (j <= i__3):
                        temp += (w[j] * simi[(j + (i__ * simi_dim1))])
                        j += 1
                    if (k == mp):
                        temp = (-temp)
                    a[(i__ + (k * a_dim1))] = temp
                    i__ += 1
                k += 1
            iflag = 1
            parsig = (alpha * rho[0])
            pareta = (beta * rho[0])
            i__1 = n[0]
            j = 1
            while (j <= i__1):
                wsig = 0.
                weta = 0.
                i__2 = n[0]
                i__ = 1
                while (i__ <= i__2):
                    d__1 = simi[(j + (i__ * simi_dim1))]
                    wsig += (d__1 * d__1)
                    d__1 = sim[(i__ + (j * sim_dim1))]
                    weta += (d__1 * d__1)
                    i__ += 1
                vsig[j] = _div(1., sqrt(wsig))
                veta[j] = sqrt(weta)
                if ((vsig[j] < parsig) or (veta[j] > pareta)):
                    iflag = 0
                j += 1
            pc = 'L370' if ((ibrnch == 1) or (iflag == 1)) else 'B121'
            continue
        elif pc == 'B121':
            jdrop = 0
            temp = pareta
            i__1 = n[0]
            j = 1
            while (j <= i__1):
                if (veta[j] > temp):
                    jdrop = j
                    temp = veta[j]
                j += 1
            if (jdrop == 0):
                i__1 = n[0]
                j = 1
                while (j <= i__1):
                    if (vsig[j] < temp):
                        jdrop = j
                        temp = vsig[j]
                    j += 1
            temp = ((gamma_ * rho[0]) * vsig[jdrop])
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                dx[i__] = (temp * simi[(jdrop + (i__ * simi_dim1))])
                i__ += 1
            cvmaxp = 0.
            cvmaxm = 0.
            i__1 = mp
            k = 1
            while (k <= i__1):
                sum = 0.
                i__2 = n[0]
                i__ = 1
                while (i__ <= i__2):
                    sum += (a[(i__ + (k * a_dim1))] * dx[i__])
                    i__ += 1
                if (k < mp):
                    temp = datmat[(k + (np * datmat_dim1))]
                    d__1 = cvmaxp
                    d__2 = ((-sum) - temp)
                    cvmaxp = (d__1 if (d__1 >= d__2) else d__2)
                    d__1 = cvmaxm
                    d__2 = (sum - temp)
                    cvmaxm = (d__1 if (d__1 >= d__2) else d__2)
                k += 1
            dxsign = 1.
            if ((parmu * (cvmaxp - cvmaxm)) > (sum + sum)):
                dxsign = (-1.)
            temp = 0.
            i__1 = n[0]
            i__ = 1
            pc = 'B93'
            continue
        elif pc == 'B104':
            dx[i__] = ((dxsign * dx[i__]) * lcg_urand(seed, 0.01, 1))
            xi = sim[(i__ + (np * sim_dim1))]
            pc = 'fixdx'
            continue
        elif pc == 'fixdx':
            if ((xi + dx[i__]) > ub[i__]):
                dx[i__] = (-dx[i__])
            pc = 'B99' if ((xi + dx[i__]) < lb[i__]) else 'B96'
            continue
        elif pc == 'B99':
            pc = 'B97' if ((xi - dx[i__]) <= ub[i__]) else 'B98'
            continue
        elif pc == 'B98':
            dx[i__] *= 0.5
            pc = 'fixdx'
            continue
        elif pc == 'B97':
            dx[i__] = (-dx[i__])
            pc = 'B96'
            continue
        elif pc == 'B96':
            sim[(i__ + (jdrop * sim_dim1))] = dx[i__]
            temp += (simi[(jdrop + (i__ * simi_dim1))] * dx[i__])
            i__ += 1
            pc = 'B93'
            continue
        elif pc == 'B93':
            pc = 'B104' if (i__ <= i__1) else 'B92'
            continue
        elif pc == 'B92':
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                simi[(jdrop + (i__ * simi_dim1))] = _div(simi[(jdrop + (i__ * simi_dim1))], temp)
                i__ += 1
            i__1 = n[0]
            j = 1
            while (j <= i__1):
                if (j != jdrop):
                    temp = 0.
                    i__2 = n[0]
                    i__ = 1
                    while (i__ <= i__2):
                        temp += (simi[(j + (i__ * simi_dim1))] * dx[i__])
                        i__ += 1
                    i__2 = n[0]
                    i__ = 1
                    while (i__ <= i__2):
                        simi[(j + (i__ * simi_dim1))] -= (temp * simi[(jdrop + (i__ * simi_dim1))])
                        i__ += 1
                x[j] = (sim[(j + (np * sim_dim1))] + dx[j])
                j += 1
            pc = 'L40'
            continue
        elif pc == 'L370':
            iz = 1
            izdota = (iz + (n[0] * n[0]))
            ivmc = (izdota + n[0])
            isdirn = (ivmc + mp)
            idxnew = (isdirn + n[0])
            ivmd = (idxnew + n[0])
            rc = trstlp(n, m, a.advance(a_offset), con.advance(1), rho, dx.advance(1), ifull, iact.advance(1), w.advance(iz), w.advance(izdota), w.advance(ivmc), w.advance(isdirn), w.advance(idxnew), w.advance(ivmd))
            pc = 'L600' if (rc != NLOPT_SUCCESS) else 'B79'
            continue
        elif pc == 'B79':
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                xi = sim[(i__ + (np * sim_dim1))]
                if ((xi + dx[i__]) > ub[i__]):
                    dx[i__] = (ub[i__] - xi)
                if ((xi + dx[i__]) < lb[i__]):
                    dx[i__] = (xi - lb[i__])
                i__ += 1
            pc = 'B76' if (ifull[0] == 0) else 'B71'
            continue
        elif pc == 'B76':
            temp = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                d__1 = dx[i__]
                temp += (d__1 * d__1)
                i__ += 1
            pc = 'B72' if (temp < ((rho[0] * .25) * rho[0])) else 'B71'
            continue
        elif pc == 'B72':
            ibrnch = 1
            pc = 'L550'
            continue
        elif pc == 'B71':
            resnew = 0.
            con[mp] = 0.
            i__1 = mp
            k = 1
            while (k <= i__1):
                sum = con[k]
                i__2 = n[0]
                i__ = 1
                while (i__ <= i__2):
                    sum -= (a[(i__ + (k * a_dim1))] * dx[i__])
                    i__ += 1
                if (k < mp):
                    resnew = (resnew if (resnew >= sum) else sum)
                k += 1
            barmu = 0.
            prerec = (datmat[(mpp[0] + (np * datmat_dim1))] - resnew)
            if (prerec > 0.):
                barmu = _div(sum, prerec)
            pc = 'B63' if (parmu < (barmu * 1.5)) else 'B53'
            continue
        elif pc == 'B63':
            parmu = (barmu * 2.)
            phi = (datmat[(mp + (np * datmat_dim1))] + (parmu * datmat[(mpp[0] + (np * datmat_dim1))]))
            i__1 = n[0]
            j = 1
            pc = 'B54'
            continue
        elif pc == 'B59':
            temp = (datmat[(mp + (j * datmat_dim1))] + (parmu * datmat[(mpp[0] + (j * datmat_dim1))]))
            pc = 'L140' if (temp < phi) else 'B57'
            continue
        elif pc == 'B57':
            pc = 'B56' if ((temp == phi) and (parmu == 0.)) else 'B55'
            continue
        elif pc == 'B56':
            pc = 'L140' if (datmat[(mpp[0] + (j * datmat_dim1))] < datmat[(mpp[0] + (np * datmat_dim1))]) else 'B55'
            continue
        elif pc == 'B55':
            j += 1
            pc = 'B54'
            continue
        elif pc == 'B54':
            pc = 'B59' if (j <= i__1) else 'B53'
            continue
        elif pc == 'B53':
            prerem = ((parmu * prerec) - sum)
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                x[i__] = (sim[(i__ + (np * sim_dim1))] + dx[i__])
                i__ += 1
            ibrnch = 1
            pc = 'L40'
            continue
        elif pc == 'L440':
            vmold = (datmat[(mp + (np * datmat_dim1))] + (parmu * datmat[(mpp[0] + (np * datmat_dim1))]))
            vmnew = (f[0] + (parmu * resmax))
            trured = (vmold - vmnew)
            if ((parmu == 0.) and (f[0] == datmat[(mp + (np * datmat_dim1))])):
                prerem = prerec
                trured = (datmat[(mpp[0] + (np * datmat_dim1))] - resmax)
            ratio = 0.
            if (trured <= 0.):
                ratio = 1.
            jdrop = 0
            i__1 = n[0]
            j = 1
            while (j <= i__1):
                temp = 0.
                i__2 = n[0]
                i__ = 1
                while (i__ <= i__2):
                    temp += (simi[(j + (i__ * simi_dim1))] * dx[i__])
                    i__ += 1
                temp = fabs(temp)
                if (temp > ratio):
                    jdrop = j
                    ratio = temp
                sigbar[j] = (temp * vsig[j])
                j += 1
            edgmax = (delta * rho[0])
            l = 0
            i__1 = n[0]
            j = 1
            while (j <= i__1):
                if ((sigbar[j] >= parsig) or (sigbar[j] >= vsig[j])):
                    temp = veta[j]
                    if (trured > 0.):
                        temp = 0.
                        i__2 = n[0]
                        i__ = 1
                        while (i__ <= i__2):
                            d__1 = (dx[i__] - sim[(i__ + (j * sim_dim1))])
                            temp += (d__1 * d__1)
                            i__ += 1
                        temp = sqrt(temp)
                    if (temp > edgmax):
                        l = j
                        edgmax = temp
                j += 1
            if (l > 0):
                jdrop = l
            pc = 'L550' if (jdrop == 0) else 'B33'
            continue
        elif pc == 'B33':
            temp = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                sim[(i__ + (jdrop * sim_dim1))] = dx[i__]
                temp += (simi[(jdrop + (i__ * simi_dim1))] * dx[i__])
                i__ += 1
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                simi[(jdrop + (i__ * simi_dim1))] = _div(simi[(jdrop + (i__ * simi_dim1))], temp)
                i__ += 1
            i__1 = n[0]
            j = 1
            while (j <= i__1):
                if (j != jdrop):
                    temp = 0.
                    i__2 = n[0]
                    i__ = 1
                    while (i__ <= i__2):
                        temp += (simi[(j + (i__ * simi_dim1))] * dx[i__])
                        i__ += 1
                    i__2 = n[0]
                    i__ = 1
                    while (i__ <= i__2):
                        simi[(j + (i__ * simi_dim1))] -= (temp * simi[(jdrop + (i__ * simi_dim1))])
                        i__ += 1
                j += 1
            i__1 = mpp[0]
            k = 1
            while (k <= i__1):
                datmat[(k + (jdrop * datmat_dim1))] = con[k]
                k += 1
            pc = 'B23' if ((trured > 0.) and (trured >= (prerem * .1))) else 'L550'
            continue
        elif pc == 'B23':
            if (((trured >= (prerem * 0.9)) and (trured <= (prerem * 1.1))) and iflag):
                rho[0] *= 2.0
            pc = 'L140'
            continue
        elif pc == 'L550':
            pc = 'B20' if (iflag == 0) else 'B19'
            continue
        elif pc == 'B20':
            ibrnch = 0
            pc = 'L140'
            continue
        elif pc == 'B19':
            fbest = (f[0] if (ifull[0] == 1) else datmat[(mp + (np * datmat_dim1))])
            pc = 'B17' if ((fbest < minf[0]) and nlopt_stop_ftol(stop, fbest, minf[0])) else 'B16'
            continue
        elif pc == 'B17':
            rc = NLOPT_FTOL_REACHED
            pc = 'L600'
            continue
        elif pc == 'B16':
            minf[0] = fbest
            pc = 'B13' if (rho[0] > rhoend) else 'B14'
            continue
        elif pc == 'B14':
            rc = (NLOPT_XTOL_REACHED if (rhoend > 0) else NLOPT_ROUNDOFF_LIMITED)
            pc = 'L620' if (ifull[0] == 1) else 'L600'
            continue
        elif pc == 'B13':
            rho[0] *= .5
            if (rho[0] <= (rhoend * 1.5)):
                rho[0] = rhoend
            if (parmu > 0.):
                denom = 0.
                i__1 = mp
                k = 1
                while (k <= i__1):
                    cmin = datmat[(k + (np * datmat_dim1))]
                    cmax = cmin
                    i__2 = n[0]
                    i__ = 1
                    while (i__ <= i__2):
                        d__1 = cmin
                        d__2 = datmat[(k + (i__ * datmat_dim1))]
                        cmin = (d__1 if (d__1 <= d__2) else d__2)
                        d__1 = cmax
                        d__2 = datmat[(k + (i__ * datmat_dim1))]
                        cmax = (d__1 if (d__1 >= d__2) else d__2)
                        i__ += 1
                    if ((k <= m[0]) and (cmin < (cmax * .5))):
                        temp = ((cmax if (cmax >= 0.) else 0.) - cmin)
                        if (denom <= 0.):
                            denom = temp
                        else:
                            denom = (denom if (denom <= temp) else temp)
                    k += 1
                if (denom == 0.):
                    parmu = 0.
                else:
                    if ((cmax - cmin) < (parmu * denom)):
                        parmu = _div((cmax - cmin), denom)
            if (iprint[0] == 2):
                i__1 = iptem
                i__ = 1
                while (i__ <= i__1):
                    i__ += 1
                if (iptem < n[0]):
                    i__1 = n[0]
                    i__ = iptemp
                    while (i__ <= i__1):
                        i__ += 1
            pc = 'L140'
            continue
        elif pc == 'L600':
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                x[i__] = sim[(i__ + (np * sim_dim1))]
                i__ += 1
            f[0] = datmat[(mp + (np * datmat_dim1))]
            resmax = datmat[(mpp[0] + (np * datmat_dim1))]
            pc = 'L620'
            continue
        elif pc == 'L620':
            minf[0] = f[0]
            if (iprint[0] >= 1):
                i__1 = iptem
                i__ = 1
                while (i__ <= i__1):
                    i__ += 1
                if (iptem < n[0]):
                    i__1 = n[0]
                    i__ = iptemp
                    while (i__ <= i__1):
                        i__ += 1
            return rc
        else:
            raise RuntimeError(f"invalid COBYLA state: {pc}")

def trstlp(n, m, a, b, rho, dx, ifull, iact, z__, zdota, vmultc, sdirn, dxnew, vmultd):
    pc = 'B218'
    while True:
        if pc == 'B218':
            resold = 0.0
            icon = 0
            nactx = 0
            z_dim1 = n[0]
            z_offset = (1 + (z_dim1 * 1))
            z__ -= z_offset
            a_dim1 = n[0]
            a_offset = (1 + (a_dim1 * 1))
            a -= a_offset
            b -= 1
            dx -= 1
            iact -= 1
            zdota -= 1
            vmultc -= 1
            sdirn -= 1
            dxnew -= 1
            vmultd -= 1
            ifull[0] = 1
            mcon = m[0]
            nact = 0
            resmax = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                i__2 = n[0]
                j = 1
                while (j <= i__2):
                    z__[(i__ + (j * z_dim1))] = 0.
                    j += 1
                z__[(i__ + (i__ * z_dim1))] = 1.
                dx[i__] = 0.
                i__ += 1
            if (m[0] >= 1):
                i__1 = m[0]
                k = 1
                while (k <= i__1):
                    if (b[k] > resmax):
                        resmax = b[k]
                        icon = k
                    k += 1
                i__1 = m[0]
                k = 1
                while (k <= i__1):
                    iact[k] = k
                    vmultc[k] = (resmax - b[k])
                    k += 1
            pc = 'L480' if (resmax == 0.) else 'B193'
            continue
        elif pc == 'B193':
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                sdirn[i__] = 0.
                i__ += 1
            pc = 'L60'
            continue
        elif pc == 'L60':
            optold = 0.
            icount = 0
            pc = 'L70'
            continue
        elif pc == 'L70':
            if (mcon == m[0]):
                optnew = resmax
            else:
                optnew = 0.
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    optnew -= (dx[i__] * a[(i__ + (mcon * a_dim1))])
                    i__ += 1
            pc = 'B180' if ((icount == 0) or (optnew < optold)) else 'B185'
            continue
        elif pc == 'B185':
            pc = 'B182' if (nact > nactx) else 'B184'
            continue
        elif pc == 'B184':
            icount -= 1
            pc = 'L490' if (icount == 0) else 'B177'
            continue
        elif pc == 'B182':
            nactx = nact
            icount = 3
            pc = 'B177'
            continue
        elif pc == 'B180':
            optold = optnew
            nactx = nact
            icount = 3
            pc = 'B177'
            continue
        elif pc == 'B177':
            pc = 'L260' if (icon <= nact) else 'B176'
            continue
        elif pc == 'B176':
            kk = iact[icon]
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                dxnew[i__] = a[(i__ + (kk * a_dim1))]
                i__ += 1
            tot = 0.
            k = n[0]
            pc = 'L100'
            continue
        elif pc == 'L100':
            pc = 'B169' if (k > nact) else 'B160'
            continue
        elif pc == 'B169':
            sp = 0.
            spabs = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                temp = (z__[(i__ + (k * z_dim1))] * dxnew[i__])
                sp += temp
                spabs += fabs(temp)
                i__ += 1
            acca = (spabs + (fabs(sp) * .1))
            accb = (spabs + (fabs(sp) * .2))
            if ((spabs >= acca) or (acca >= accb)):
                sp = 0.
            if (tot == 0.):
                tot = sp
            else:
                kp = (k + 1)
                temp = sqrt(((sp * sp) + (tot * tot)))
                alpha = _div(sp, temp)
                beta = _div(tot, temp)
                tot = temp
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    temp = ((alpha * z__[(i__ + (k * z_dim1))]) + (beta * z__[(i__ + (kp * z_dim1))]))
                    z__[(i__ + (kp * z_dim1))] = ((alpha * z__[(i__ + (kp * z_dim1))]) - (beta * z__[(i__ + (k * z_dim1))]))
                    z__[(i__ + (k * z_dim1))] = temp
                    i__ += 1
            k -= 1
            pc = 'L100'
            continue
        elif pc == 'B160':
            pc = 'B159' if (tot != 0.) else 'B155'
            continue
        elif pc == 'B159':
            nact += 1
            zdota[nact] = tot
            vmultc[icon] = vmultc[nact]
            vmultc[nact] = 0.
            pc = 'L210'
            continue
        elif pc == 'B155':
            ratio = (-1.)
            k = nact
            pc = 'L130'
            continue
        elif pc == 'L130':
            zdotv = 0.
            zdvabs = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                temp = (z__[(i__ + (k * z_dim1))] * dxnew[i__])
                zdotv += temp
                zdvabs += fabs(temp)
                i__ += 1
            acca = (zdvabs + (fabs(zdotv) * .1))
            accb = (zdvabs + (fabs(zdotv) * .2))
            if ((zdvabs < acca) and (acca < accb)):
                temp = _div(zdotv, zdota[k])
                if ((temp > 0.) and (iact[k] <= m[0])):
                    tempa = _div(vmultc[k], temp)
                    if ((ratio < 0.) or (tempa < ratio)):
                        ratio = tempa
                if (k >= 2):
                    kw = iact[k]
                    i__1 = n[0]
                    i__ = 1
                    while (i__ <= i__1):
                        dxnew[i__] -= (temp * a[(i__ + (kw * a_dim1))])
                        i__ += 1
                vmultd[k] = temp
            else:
                vmultd[k] = 0.
            k -= 1
            pc = 'L130' if (k > 0) else 'B143'
            continue
        elif pc == 'B143':
            pc = 'L490' if (ratio < 0.) else 'B142'
            continue
        elif pc == 'B142':
            i__1 = nact
            k = 1
            while (k <= i__1):
                d__1 = 0.
                d__2 = (vmultc[k] - (ratio * vmultd[k]))
                vmultc[k] = (d__1 if (d__1 >= d__2) else d__2)
                k += 1
            pc = 'B139' if (icon < nact) else 'B116'
            continue
        elif pc == 'B139':
            isave = iact[icon]
            vsave = vmultc[icon]
            k = icon
            pc = 'L170'
            continue
        elif pc == 'L170':
            kp = (k + 1)
            kw = iact[kp]
            sp = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                sp += (z__[(i__ + (k * z_dim1))] * a[(i__ + (kw * a_dim1))])
                i__ += 1
            d__1 = zdota[kp]
            temp = sqrt(((sp * sp) + (d__1 * d__1)))
            alpha = _div(zdota[kp], temp)
            beta = _div(sp, temp)
            zdota[kp] = (alpha * zdota[k])
            zdota[k] = temp
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                temp = ((alpha * z__[(i__ + (kp * z_dim1))]) + (beta * z__[(i__ + (k * z_dim1))]))
                z__[(i__ + (kp * z_dim1))] = ((alpha * z__[(i__ + (k * z_dim1))]) - (beta * z__[(i__ + (kp * z_dim1))]))
                z__[(i__ + (k * z_dim1))] = temp
                i__ += 1
            iact[k] = kw
            vmultc[k] = vmultc[kp]
            k = kp
            pc = 'L170' if (k < nact) else 'B118'
            continue
        elif pc == 'B118':
            iact[k] = isave
            vmultc[k] = vsave
            pc = 'B116'
            continue
        elif pc == 'B116':
            temp = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                temp += (z__[(i__ + (nact * z_dim1))] * a[(i__ + (kk * a_dim1))])
                i__ += 1
            pc = 'L490' if (temp == 0.) else 'B112'
            continue
        elif pc == 'B112':
            zdota[nact] = temp
            vmultc[icon] = 0.
            vmultc[nact] = ratio
            pc = 'L210'
            continue
        elif pc == 'L210':
            iact[icon] = iact[nact]
            iact[nact] = kk
            if ((mcon > m[0]) and (kk != mcon)):
                k = (nact - 1)
                sp = 0.
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    sp += (z__[(i__ + (k * z_dim1))] * a[(i__ + (kk * a_dim1))])
                    i__ += 1
                d__1 = zdota[nact]
                temp = sqrt(((sp * sp) + (d__1 * d__1)))
                alpha = _div(zdota[nact], temp)
                beta = _div(sp, temp)
                zdota[nact] = (alpha * zdota[k])
                zdota[k] = temp
                i__1 = n[0]
                i__ = 1
                while (i__ <= i__1):
                    temp = ((alpha * z__[(i__ + (nact * z_dim1))]) + (beta * z__[(i__ + (k * z_dim1))]))
                    z__[(i__ + (nact * z_dim1))] = ((alpha * z__[(i__ + (k * z_dim1))]) - (beta * z__[(i__ + (nact * z_dim1))]))
                    z__[(i__ + (k * z_dim1))] = temp
                    i__ += 1
                iact[nact] = iact[k]
                iact[k] = kk
                temp = vmultc[k]
                vmultc[k] = vmultc[nact]
                vmultc[nact] = temp
            pc = 'L320' if (mcon > m[0]) else 'B104'
            continue
        elif pc == 'B104':
            kk = iact[nact]
            temp = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                temp += (sdirn[i__] * a[(i__ + (kk * a_dim1))])
                i__ += 1
            temp += (-1.)
            temp = _div(temp, zdota[nact])
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                sdirn[i__] -= (temp * z__[(i__ + (nact * z_dim1))])
                i__ += 1
            pc = 'L340'
            continue
        elif pc == 'L260':
            pc = 'B94' if (icon < nact) else 'B71'
            continue
        elif pc == 'B94':
            isave = iact[icon]
            vsave = vmultc[icon]
            k = icon
            pc = 'L270'
            continue
        elif pc == 'L270':
            kp = (k + 1)
            kk = iact[kp]
            sp = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                sp += (z__[(i__ + (k * z_dim1))] * a[(i__ + (kk * a_dim1))])
                i__ += 1
            d__1 = zdota[kp]
            temp = sqrt(((sp * sp) + (d__1 * d__1)))
            alpha = _div(zdota[kp], temp)
            beta = _div(sp, temp)
            zdota[kp] = (alpha * zdota[k])
            zdota[k] = temp
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                temp = ((alpha * z__[(i__ + (kp * z_dim1))]) + (beta * z__[(i__ + (k * z_dim1))]))
                z__[(i__ + (kp * z_dim1))] = ((alpha * z__[(i__ + (k * z_dim1))]) - (beta * z__[(i__ + (kp * z_dim1))]))
                z__[(i__ + (k * z_dim1))] = temp
                i__ += 1
            iact[k] = kk
            vmultc[k] = vmultc[kp]
            k = kp
            pc = 'L270' if (k < nact) else 'B73'
            continue
        elif pc == 'B73':
            iact[k] = isave
            vmultc[k] = vsave
            pc = 'B71'
            continue
        elif pc == 'B71':
            nact -= 1
            pc = 'L320' if (mcon > m[0]) else 'B69'
            continue
        elif pc == 'B69':
            temp = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                temp += (sdirn[i__] * z__[(i__ + ((nact + 1) * z_dim1))])
                i__ += 1
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                sdirn[i__] -= (temp * z__[(i__ + ((nact + 1) * z_dim1))])
                i__ += 1
            pc = 'L340'
            continue
        elif pc == 'L320':
            temp = _div(1., zdota[nact])
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                sdirn[i__] = (temp * z__[(i__ + (nact * z_dim1))])
                i__ += 1
            pc = 'L340'
            continue
        elif pc == 'L340':
            dd = (rho[0] * rho[0])
            sd = 0.
            ss = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                if (((d__1 := dx[i__]), fabs(d__1))[-1] >= (rho[0] * 1e-6)):
                    d__2 = dx[i__]
                    dd -= (d__2 * d__2)
                sd += (dx[i__] * sdirn[i__])
                d__1 = sdirn[i__]
                ss += (d__1 * d__1)
                i__ += 1
            pc = 'L490' if (dd <= 0.) else 'B53'
            continue
        elif pc == 'B53':
            temp = sqrt((ss * dd))
            if (fabs(sd) >= (temp * 1e-6)):
                temp = sqrt(((ss * dd) + (sd * sd)))
            stpful = _div(dd, (temp + sd))
            step = stpful
            pc = 'B48' if (mcon == m[0]) else 'B44'
            continue
        elif pc == 'B48':
            acca = (step + (resmax * .1))
            accb = (step + (resmax * .2))
            pc = 'L480' if ((step >= acca) or (acca >= accb)) else 'B45'
            continue
        elif pc == 'B45':
            step = (step if (step <= resmax) else resmax)
            pc = 'B44'
            continue
        elif pc == 'B44':
            if nlopt_isinf(step):
                return NLOPT_ROUNDOFF_LIMITED
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                dxnew[i__] = (dx[i__] + (step * sdirn[i__]))
                i__ += 1
            if (mcon == m[0]):
                resold = resmax
                resmax = 0.
                i__1 = nact
                k = 1
                while (k <= i__1):
                    kk = iact[k]
                    temp = b[kk]
                    i__2 = n[0]
                    i__ = 1
                    while (i__ <= i__2):
                        temp -= (a[(i__ + (kk * a_dim1))] * dxnew[i__])
                        i__ += 1
                    resmax = (resmax if (resmax >= temp) else temp)
                    k += 1
            k = nact
            pc = 'L390'
            continue
        elif pc == 'L390':
            zdotw = 0.
            zdwabs = 0.
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                temp = (z__[(i__ + (k * z_dim1))] * dxnew[i__])
                zdotw += temp
                zdwabs += fabs(temp)
                i__ += 1
            acca = (zdwabs + (fabs(zdotw) * .1))
            accb = (zdwabs + (fabs(zdotw) * .2))
            if ((zdwabs >= acca) or (acca >= accb)):
                zdotw = 0.
            vmultd[k] = _div(zdotw, zdota[k])
            pc = 'B29' if (k >= 2) else 'B25'
            continue
        elif pc == 'B29':
            kk = iact[k]
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                dxnew[i__] -= (vmultd[k] * a[(i__ + (kk * a_dim1))])
                i__ += 1
            k -= 1
            pc = 'L390'
            continue
        elif pc == 'B25':
            if (mcon > m[0]):
                d__1 = 0.
                d__2 = vmultd[nact]
                vmultd[nact] = (d__1 if (d__1 >= d__2) else d__2)
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                dxnew[i__] = (dx[i__] + (step * sdirn[i__]))
                i__ += 1
            if (mcon > nact):
                kl = (nact + 1)
                i__1 = mcon
                k = kl
                while (k <= i__1):
                    kk = iact[k]
                    sum = (resmax - b[kk])
                    sumabs = (resmax + ((d__1 := b[kk]), fabs(d__1))[-1])
                    i__2 = n[0]
                    i__ = 1
                    while (i__ <= i__2):
                        temp = (a[(i__ + (kk * a_dim1))] * dxnew[i__])
                        sum += temp
                        sumabs += fabs(temp)
                        i__ += 1
                    acca = (sumabs + (fabs(sum) * .1))
                    accb = (sumabs + (fabs(sum) * .2))
                    if ((sumabs >= acca) or (acca >= accb)):
                        sum = 0.
                    vmultd[k] = sum
                    k += 1
            ratio = 1.
            icon = 0
            i__1 = mcon
            k = 1
            while (k <= i__1):
                if (vmultd[k] < 0.):
                    temp = _div(vmultc[k], (vmultc[k] - vmultd[k]))
                    if (temp < ratio):
                        ratio = temp
                        icon = k
                k += 1
            temp = (1. - ratio)
            i__1 = n[0]
            i__ = 1
            while (i__ <= i__1):
                dx[i__] = ((temp * dx[i__]) + (ratio * dxnew[i__]))
                i__ += 1
            i__1 = mcon
            k = 1
            while (k <= i__1):
                d__1 = 0.
                d__2 = ((temp * vmultc[k]) + (ratio * vmultd[k]))
                vmultc[k] = (d__1 if (d__1 >= d__2) else d__2)
                k += 1
            if (mcon == m[0]):
                resmax = (resold + (ratio * (resmax - resold)))
            pc = 'L70' if (icon > 0) else 'B10'
            continue
        elif pc == 'B10':
            pc = 'L500' if (step == stpful) else 'L480'
            continue
        elif pc == 'L480':
            mcon = (m[0] + 1)
            icon = mcon
            iact[mcon] = mcon
            vmultc[mcon] = 0.
            pc = 'L60'
            continue
        elif pc == 'L490':
            pc = 'L480' if (mcon == m[0]) else 'B2'
            continue
        elif pc == 'B2':
            ifull[0] = 0
            pc = 'L500'
            continue
        elif pc == 'L500':
            return NLOPT_SUCCESS
        else:
            raise RuntimeError(f"invalid COBYLA state: {pc}")
