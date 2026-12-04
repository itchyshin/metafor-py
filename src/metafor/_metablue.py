# SPDX-License-Identifier: GPL-2.0-only
#
# Translation of BLUE_s(), Luo.mean() and Wan.std() from the R package metaBLUE, version 1.0.0, by Xin Yang
# and co-authors.  metaBLUE is licensed under GPL-2 (its DESCRIPTION says "GPL-2", without "or later"), so this
# one module carries GPL-2.0-only.  See NOTICE and src/metafor/PROVENANCE.md, section "metaBLUE / estmeansd".
"""metaBLUE (R package) estimators used by conv_fivenum(method="blue") and by the estmeansd translation.

``blue_s(X, n, type)`` is metaBLUE::BLUE_s: the best linear unbiased estimators of the mean and SD of a normal
sample from its order statistics (Yang et al., 2022), with the expectations and covariances of the normal order
statistics from the David-Johnson expansions.  ``luo_mean`` and ``wan_std`` are metaBLUE::Luo.mean and
metaBLUE::Wan.std.  The R operations are kept in R's order (R vector arithmetic does not fuse multiply-adds).
"""

import math

import numpy as np

from ._rtet_pnorm import qnorm as _qnorm


def _idx(n, type_):
    if type_ == "S1":
        return [1.0, math.floor(n / 2) + 1, n]
    if type_ == "S2":
        return [math.floor(n / 4) + 1, math.floor(n / 2) + 1, math.floor(3 * n / 4) + 1]
    if type_ == "S3":
        return [1.0, math.floor(n / 4) + 1, math.floor(n / 2) + 1, math.floor(3 * n / 4) + 1, n]
    raise ValueError("unknown type %r" % (type_,))


def blue_s(X, n, type_):
    """R: metaBLUE::BLUE_s(X, n, type) for type "S1", "S2" or "S3"; returns (muhat, sigmahat).

    NA (NaN) in X gives NaN for both, as R's matrix product does."""
    n = float(n)
    idx = _idx(n, type_)
    m = len(idx)
    pi = math.pi
    s2 = math.sqrt(2.0)

    def ierfc(u):
        return (-1 / math.sqrt(2)) * _qnorm(u / 2)

    def q1(r):
        return math.exp(ierfc(2 * r / (n + 1)) ** 2) * math.sqrt(2 * pi)

    def q2(r):
        e = ierfc(2 * r / (n + 1))
        return -2 * s2 * math.exp(2 * e ** 2) * pi * e

    def q3(r):
        e = ierfc(2 * r / (1 + n))
        return 2 * s2 * math.exp(3 * e ** 2) * pi ** (3 / 2) * (1 + 4 * e ** 2)

    def q4(r):
        e = ierfc(2 * r / (1 + n))
        return -4 * s2 * math.exp(4 * e ** 2) * pi ** 2 * e * (7 + 12 * e ** 2)

    def ex_r(rr):
        p = rr / (n + 1)
        return (_qnorm(p) + q2(rr) * p * (1 - p) / (2 * (n + 2))
                + (p * (1 - p) / (n + 2) ** 2) * (((1 - p) - p) * q3(rr) / 3 + p * (1 - p) * q4(rr) / 8))

    def var_r(rr):
        p = rr / (n + 1)
        return (p * (1 - p) * q1(rr) ** 2 / (n + 2)
                + (p * (1 - p) / (n + 2) ** 2) * (2 * ((1 - p) - p) * q1(rr) * q2(rr)
                                                  + p * (1 - p) * (q1(rr) * q3(rr) + q2(rr) ** 2 / 2)))

    def covar_rs(rr, ss):
        pr = rr / (n + 1)
        ps = ss / (n + 1)
        return (pr * (1 - ps) * q1(rr) * q1(ss) / (n + 2)
                + (pr * (1 - ps) / (n + 2) ** 2) * (((1 - pr) - pr) * q2(rr) * q1(ss)
                                                   + ((1 - ps) - ps) * q1(rr) * q2(ss)
                                                   + pr * (1 - pr) * q3(rr) * q1(ss) / 2
                                                   + ps * (1 - ps) * q3(ss) * q1(rr) / 2
                                                   + pr * (1 - ps) * q2(rr) * q2(ss) / 2))

    alpha = np.array([ex_r(i) for i in idx])
    B = np.empty((m, m))
    for ii, rr in enumerate(idx):
        for jj, ss in enumerate(idx):
            if rr < ss:
                B[ii, jj] = covar_rs(rr, ss)
            elif rr > ss:
                B[ii, jj] = B[jj, ii]
            else:
                B[ii, jj] = var_r(rr)
    ones = np.ones(m)
    A = np.column_stack([ones, alpha])
    omega = np.linalg.solve(B, np.eye(m))
    delta = float(np.linalg.det(A.T @ omega @ A))
    gamma = omega @ (np.outer(ones, alpha) - np.outer(alpha, ones)) @ omega / delta
    c_mu = -alpha @ gamma
    c_sigma = ones @ gamma
    X = np.asarray(X, dtype=float)
    if np.any(np.isnan(X)):
        return math.nan, math.nan
    return float(c_mu @ X), float(c_sigma @ X)


def luo_mean(X, n, type_):
    """R: metaBLUE::Luo.mean(X, n, type)$muhat."""
    if type_ == "S1":
        return (4 / (4 + n ** 0.75)) * (X[0] + X[2]) / 2 + (n ** 0.75 / (4 + n ** 0.75)) * X[1]
    if type_ == "S2":
        return (0.7 + (0.39 / n)) * (X[0] + X[2]) / 2 + (0.3 - (0.39 / n)) * X[1]
    return ((2.2 / (2.2 + n ** 0.75)) * (X[0] + X[4]) / 2 + (0.7 - (0.72 / (n ** 0.55))) * (X[1] + X[3]) / 2
            + (0.3 + (0.72 / n ** 0.55) - (2.2 / (2.2 + n ** 0.75))) * X[2])


def wan_std(X, n, type_):
    """R: metaBLUE::Wan.std(X, n, type)$sigmahat."""
    if type_ == "S1":
        tao = 2 * _qnorm((n - 0.375) / (n + 0.25))
        return (X[2] - X[0]) / tao
    if type_ == "S2":
        eta = 2 * _qnorm((0.75 * n - 0.125) / (n + 0.25))
        return (X[2] - X[0]) / eta
    tao = 2 * _qnorm((n - 0.375) / (n + 0.25))
    eta = 2 * _qnorm((0.75 * n - 0.125) / (n + 0.25))
    return 0.5 * (X[4] - X[0]) / tao + 0.5 * (X[3] - X[1]) / eta
