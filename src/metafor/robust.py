# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of robust() for rma.mv objects from the R package 'metafor' 5.3-4
# (robust.r, robust.rma.mv.r; pinned commit 0031b3e).  Original R code Copyright (C)
# Wolfgang Viechtbauer.  This version is distributed under the same licence
# (GPL-2.0-or-later).  See PROVENANCE.md (section S3).
"""robust(): cluster-robust (sandwich) inference for rma.uni and rma.mv models (see robust_methods.py)."""

import copy
import warnings
from ._warn import MetaforWarning
from collections import Counter

import numpy as np
from scipy import stats

from .rma_mv import RmaMv, RobustRmaMv
from .rma_uni import NotImplementedInPort, _getsubset, _level


def robust(x, cluster=None, adjust=True, clubSandwich=False, digits=None, **kw):
    """R: robust() for rma_uni and rma_mv fits (robust.rma.uni / robust.rma.mv), all options.

    ``cluster``: a column name of ``x.data`` or a vector with one value per row of the original data.
    ``adjust``: True (CR1, factor n/(n-p)), False (CR0), or 'Stata'/'Stata1'/'Stata2'.
    ``clubSandwich=True``: CR2 (or ``vcov=`` CR0/CR1/CR1p/CR1S/CR3) with Satterthwaite (or ``coef_test=``,
    ``conf_test=``, ``wald_test=``) small-sample tests, computed as the R package clubSandwich does.
    Implemented in robust_methods.py; the earlier rma.mv-only version is kept as ``_pilot_robust_mv``.
    """
    from .robust_methods import robust_rma
    from .rma_mh_peto import RmaMh
    from .uni_methods import _klass, _no_method
    from .bias_tests import _nomethod_vec
    _nomethod_vec(x, "robust")
    if isinstance(x, RmaMh) or _klass(x) == "glmm":   # R: robust() has methods for rma.uni and rma.mv only
        _no_method("robust", x)
    return robust_rma(x, cluster, adjust=adjust, clubSandwich=clubSandwich, digits=digits, **kw)


def _pilot_robust_mv(x, cluster, adjust=True, clubSandwich=False, digits=None, **kw):
    """Cluster-robust Wald-type tests and CIs (R: robust.rma.mv).

    ``cluster`` is a column name of ``x.data`` or an array of the length of the original data set.
    ``adjust``: True (CR1, factor n/(n-p)), False (CR0), or 'Stata'/'Stata1'/'Stata2'.
    ``clubSandwich=True`` (CR2 + Satterthwaite via the clubSandwich package) is not implemented.
    """
    if not isinstance(x, RmaMv):
        raise NotImplementedInPort("robust() is only implemented for rma_mv objects.")
    if clubSandwich:
        raise NotImplementedError("robust(clubSandwich=True) (CR2 cluster-robust inference via the R package "
                                  "'clubSandwich') is not implemented; use clubSandwich=False.")
    for kk in kw:
        if kk not in ("vcov", "coef_test", "conf_test", "wald_test", "verbose"):
            raise TypeError("Extra argument '%s' disregarded." % kk)
    if cluster is None:
        raise ValueError("Must specify the 'cluster' variable.")
    lvl = x.level
    if isinstance(cluster, str):
        if x.data is None:
            raise ValueError("Cannot find variable '%s' (no 'data' specified)." % cluster)
        cluster = x.data[cluster]
    cluster = np.asarray(cluster)
    if len(cluster) != x.k_all:
        raise ValueError("Length of the variable specified via 'cluster' (%d) does not correspond to the size of the "
                         "original dataset (%d)." % (len(cluster), x.k_all))
    cluster = _getsubset(cluster, x.subset)
    cluster = cluster[x.not_na]
    if any((c is None) or (isinstance(c, float) and np.isnan(c)) for c in cluster.tolist()):
        raise ValueError("No missing values allowed in 'cluster' variable.")
    if len(cluster) == 0:
        raise ValueError("Cannot find 'cluster' variable (or it has zero length).")
    ucl = list(dict.fromkeys(cluster.tolist()))
    n = len(ucl)
    dfs = n - x.p
    if dfs <= 0:
        raise ValueError("Number of clusters (%d) must be larger than the number of fixed effects (%d)." % (n, x.p))

    # bread = (X'WX)^-1 X'W with W = M^-1 (or the user's weight matrix)
    if x.W is None:
        try:
            L = np.linalg.cholesky(x.M)
        except np.linalg.LinAlgError:
            raise ValueError("Cannot invert marginal var-cov matrix.")
        Li = np.linalg.inv(L)
        W = Li.T @ Li
        bread = x.vb @ x.X.T @ W
    else:
        A = x.W
        stXAX = np.linalg.inv(x.X.T @ A @ x.X)
        stXAX = (stXAX + stXAX.T) / 2
        bread = stXAX @ x.X.T @ A

    ei = x.yi - x.X @ x.beta
    vb = np.zeros((x.p, x.p))
    for c in ucl:
        sel = np.array([cc == c for cc in cluster.tolist()])
        u = bread[:, sel] @ ei[sel]
        vb += np.outer(u, u)
    vbest = "CR0"
    if adjust is True:
        vb = (n / dfs) * vb
        vbest = "CR1"
    if isinstance(adjust, str) and adjust in ("Stata", "Stata1"):
        vb = (n / (n - 1) * (x.k - 1) / (x.k - x.p)) * vb
        vbest = "CR1.S1"
    if isinstance(adjust, str) and adjust == "Stata2":
        vb = (n / (n - 1)) * vb
        vbest = "CR1.S2"
    is0 = np.diag(vb) < 100 * np.finfo(float).eps
    vb[is0, :] = np.nan
    vb[:, is0] = np.nan

    beta = x.beta
    se = np.sqrt(np.diag(vb))
    zval = beta / se
    pval = 2 * stats.t.sf(np.abs(zval), dfs)
    from .robust_methods import _qt_upper  # R's qt() to 1e-15 (scipy's quantile alone is off by up to 1e-11)
    crit = _qt_upper(lvl / 2, dfs) if np.ndim(dfs) else float(_qt_upper(lvl / 2, dfs)[0])
    ci_lb, ci_ub = beta - crit * se, beta + crit * se
    bi = np.array(x.btt) - 1
    try:
        vsub = vb[np.ix_(bi, bi)]
        Lq = np.linalg.cholesky(vsub)
        zq = np.linalg.solve(Lq, beta[bi])
        QM = float(zq @ zq)
    except np.linalg.LinAlgError:
        QM = np.nan
    if np.isnan(QM):
        warnings.warn("Could not obtain the cluster-robust omnibus Wald test.", MetaforWarning)
    QM = QM / x.m
    QMdf = (x.m, float(dfs))
    QMp = float(stats.f.sf(QM, x.m, dfs))

    res = copy.copy(x)
    res.__class__ = RobustRmaMv
    res.ddf = float(dfs)
    res.dfs = float(dfs)
    res.vb, res.se, res.zval, res.pval, res.ci_lb, res.ci_ub = vb, se, zval, pval, ci_lb, ci_ub
    res.QM, res.QMdf, res.QMp = QM, QMdf, QMp
    res.n = n
    cnt = Counter(cluster.tolist())
    res.tcl = {c: cnt[c] for c in ucl}
    res.test = "t"
    res.vbest = vbest
    res.s2w = 1.0
    res.robumethod = "default"
    res.cluster = cluster
    return res
