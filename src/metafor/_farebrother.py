"""Farebrother (1984) algorithm AS 204 for the distribution of a positive linear
combination of (non-central) chi-square random variables.

Translation of ``CompQuadForm::farebrother()`` (Ruben's series as coded by Farebrother,
Applied Statistics 33, 332-339).  CompQuadForm is not available in the private R
library used for this version, so this module is checked against independent methods
(exact chi-square, Imhof numerical inversion, Monte Carlo) rather than against R.

    Q = sum_i lambda_i * chi2(h_i, delta_i)

``farebrother(q, lambda_)["Qq"]`` is the upper tail P(Q > q), as in CompQuadForm.
"""

import math

import numpy as np
from scipy.special import ndtr

_LNSRPI2 = 0.22579135264472743236  # log(sqrt(pi / 2))


def _ruben(lam, mult, delta, c, mode, maxit, eps):
    """AS 204 (RUBEN): returns (res, dnsty, ifault) with res = P(Q < c)."""
    n = len(lam)
    if n < 1 or c <= 0 or maxit < 1 or eps <= 0.0:
        return -2.0, 0.0, 2
    tol = -200.0
    smax = lam[0]
    bbeta = smax
    for i in range(n):
        hold = lam[i]
        if hold <= 0.0 or mult[i] < 1 or delta[i] < 0.0:
            return -7.0, 0.0, -(i + 1)
        if bbeta > hold:
            bbeta = hold
        if smax < hold:
            smax = hold
    if mode > 0.0:
        bbeta = mode * bbeta
    else:
        bbeta = 2.0 / (1.0 / bbeta + 1.0 / smax)
    k = 0
    s = 1.0
    sum1 = 0.0
    gamma = np.empty(n)
    theta = np.ones(n)
    for i in range(n):
        hold = bbeta / lam[i]
        gamma[i] = 1.0 - hold
        s *= hold ** mult[i]
        sum1 += delta[i]
        k += int(mult[i])
    ao = math.exp(0.5 * (math.log(s) - sum1)) if s > 0 else 0.0
    if ao <= 0.0:
        return 0.0, 0.0, 1
    z = c / bbeta
    # probability and density of chi-square on k degrees of freedom
    if k % 2 == 0:
        i0 = 2
        lans = -0.5 * z
        dans = math.exp(lans)
        pans = 1.0 - dans
    else:
        i0 = 1
        lans = -0.5 * (z + math.log(z)) - _LNSRPI2
        dans = math.exp(lans)
        pans = 2.0 * float(ndtr(math.sqrt(z))) - 1.0
    k -= 2
    for j in range(i0, k + 1, 2):
        if lans < tol:
            lans += math.log(z / j)
            dans = math.exp(lans)
        else:
            dans = dans * z / j
        pans -= dans
    # successive terms of the expansion
    prbty = pans
    dnsty = dans
    eps2 = eps / ao
    aoinv = 1.0 / ao
    s = aoinv - 1.0
    a = np.empty(maxit)
    b = np.empty(maxit)
    mult_f = np.asarray(mult, dtype=float)
    delta = np.asarray(delta, dtype=float)
    ifault = 4
    for m in range(1, maxit + 1):
        hold = theta
        hold2 = hold * gamma
        theta = hold2
        sum1 = 0.5 * float(np.sum(hold2 * mult_f + m * delta * (hold - hold2)))
        b[m - 1] = sum1
        if m > 1:
            # sum_{i=1}^{m-1} b(i) * a(m-i)
            sum1 += float(np.dot(b[:m - 1], a[m - 2::-1]))
        a[m - 1] = sum1 / m
        sum1 = a[m - 1]
        k += 2
        if lans < tol:
            lans += math.log(z / k)
            dans = math.exp(lans)
        else:
            dans = dans * z / k
        pans -= dans
        s -= sum1
        dnsty += dans * sum1
        sum1 = pans * sum1
        prbty += sum1
        if prbty < -aoinv:
            return -3.0, dnsty, 3
        if abs(pans * s) < eps2 and abs(sum1) < eps2:
            ifault = 0
            break
    dnsty = ao * dnsty / (bbeta + bbeta)
    prbty = ao * prbty
    if prbty < 0.0 or prbty > 1.0:
        ifault += 5
    elif dnsty < 0.0:
        ifault += 6
    return prbty, dnsty, ifault


def farebrother(q, lambda_, h=None, delta=None, maxit=100000, eps=10 ** -10, mode=1):
    """R: CompQuadForm::farebrother(); returns dict(Qq = P(Q > q), dnsty, ifault).

    ifault: 0 ok; 1 required accuracy not obtainable (underflow); 2 bad input;
    3 round-off error; 4 maxit reached; 5/6 result outside [0,1] / negative density;
    -i lambda[i], h[i] or delta[i] out of range.
    """
    lam = [float(v) for v in np.atleast_1d(lambda_)]
    r = len(lam)
    h = [1] * r if h is None else [int(v) for v in np.atleast_1d(h)]
    delta = [0.0] * r if delta is None else [float(v) for v in np.atleast_1d(delta)]
    if len(h) != r:
        raise ValueError("lambda and h should have the same length!")
    if len(delta) != r:
        raise ValueError("lambda and delta should have the same length!")
    res, dnsty, ifault = _ruben(lam, h, delta, float(q), float(mode), int(maxit), float(eps))
    return {"Qq": 1.0 - res, "dnsty": dnsty, "ifault": ifault}
