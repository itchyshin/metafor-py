# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of permutest.rma.ls() from the R package 'metafor' 5.3-4 (permutest.rma.ls.r; pinned commit
# 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer.  Same licence (GPL-2.0-or-later).
"""permutest() for location-scale models (class "rma.ls").

Exact tests follow R's enumeration (sign flips for an intercept-only location model, distinct row
permutations of the sorted X / Z otherwise).  The random version uses the translation of R's generator
(r_rng), so ``seed=`` reproduces R's draws.  R quirk reproduced: with control p2defn="px2" and
stat="test", R compares with ``x$zval.alpha.[j]`` (a typo; NULL), so pval.alpha is NaN.
"""

import warnings
from ._print import get_digits as _get_digits
from ._warn import MetaforWarning

import numpy as np

from . import r_rng
from ._permutest import _check_iter, _exact_iter, _r_double, _mean_narm, _pvals, _unique_perm_labels
from ._selmodel import _match_arg
from .rma_uni import RmaLs, _cols_dict, _set_btt, rma_uni


class PermutestRmaLs:
    """R's class c("permutest.rma.ls", "permutest.rma.uni") (names with '.' replaced by '_')."""

    def __getitem__(self, key):
        return getattr(self, key.replace(".", "_"))

    def format(self, digits=None):
        """Text that R's print() would write (ends with a blank line)."""
        from .tr_print_permutest_gosh_profile_selmodel import render_permutest
        return render_permutest(self, digits=digits, beta_names=getattr(self, "beta_names", None),
                                alpha_names=getattr(self, "alpha_names", None))

    def __str__(self):
        return self.format()[:-1]

    def __repr__(self):
        return "<permutest.rma.ls pval=%s pval_alpha=%s>" % (self.pval, self.pval_alpha)


def _exact_iter_mat(M):
    _, labels = np.unique(M, axis=0, return_inverse=True)
    counts = np.bincount(np.ravel(labels))
    import math
    num = math.factorial(M.shape[0])
    for c in counts:
        num //= math.factorial(int(c))
    return _r_double(num)


def _refit(x, yi, X, Z, intercept, btt=None, att=None, skiphes=False):
    kw = dict(weights=x.weights, intercept=intercept, scale=_cols_dict(Z), link=x.link, method=x.method,
              weighted=x.weighted, test=x.test, level=x.level, control=x.control, skiphes=skiphes)
    if X is not None:
        kw["mods"] = _cols_dict(X)
    if btt is not None:
        kw["btt"] = btt
    if att is not None:
        kw["att"] = att
    afix = np.asarray(x.alpha_fix, bool)
    if afix.any():     # R: alpha=ifelse(x$alpha.fix, x$alpha, NA)
        kw["alpha"] = np.where(afix, np.ravel(x.alpha), np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_uni(np.asarray(yi, float), x.vi, **kw)


def _sorted(M):
    return M[np.lexsort(M.T[::-1]), :]


def _perm_rows(M):
    """Exact: all distinct row orders of the sorted M (R: X[permmat[i,],], permmat from .genuperms)."""
    Ms = _sorted(M)
    _, lab = np.unique(Ms, axis=0, return_inverse=True)
    lab = np.ravel(lab)
    first = {}
    for r_, l_ in enumerate(lab):
        first.setdefault(int(l_), r_)
    for perm in _unique_perm_labels([int(v) for v in lab]):
        yield Ms[[first[l_] for l_ in perm], :]


def permutest_ls(x, exact=False, iter=1000, btt=None, att=None, progbar=False, digits=None, control=None, **ddd):
    """R: permutest.rma.ls().  R's ``...`` names skip.beta / skip.alpha may be given as skip_beta / skip_alpha."""
    if not isinstance(x, RmaLs):
        raise TypeError("permutest_ls() requires an rma.ls object.")
    if getattr(x, "yi", None) is None or getattr(x, "vi", None) is None:
        raise ValueError("Information needed to carry out permutation test is not available in the model object.")
    for a, b in (("skip_beta", "skip.beta"), ("skip_alpha", "skip.alpha")):
        if a in ddd:
            ddd[b] = ddd.pop(a)
    ok = ("tol", "time", "seed", "verbose", "permci", "skip.beta", "skip.alpha", "fixed", "code1", "code2", "code3", "code4")
    bad = [a for a in ddd if a not in ok]
    if bad:
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(bad) > 1 else " ", ", ".join("'%s'" % a for a in bad)), MetaforWarning)
    fixed = bool(ddd.get("fixed", False))
    if ddd.get("permci") is True:
        warnings.warn("Permutation-based CIs for location-scale models not currently available.", MetaforWarning)
    skip_beta = ddd.get("skip.beta") is True
    skip_alpha = ddd.get("skip.alpha") is True
    iter = int(round(iter))
    if iter <= 1:
        raise ValueError("Argument 'iter' must be >= 2.")
    if x.Z_int_only:
        skip_alpha = True
        warnings.warn("Cannot carry out a permutation test for an intercept-only scale model.", MetaforWarning)
    if skip_beta and skip_alpha:
        raise ValueError("Must run permutation test for at least one part of the model.")
    con = dict(comptol=np.finfo(float).eps ** 0.5, alternative="two.sided", p2defn="abs", stat="test")
    for kname, v in (control or {}).items():
        m = [c for c in con if c == kname] or [c for c in con if c.startswith(kname)]
        if len(m) == 1:
            con[m[0]] = v
    con["alternative"] = _match_arg(con["alternative"], ["two.sided", "less", "greater"])
    con["p2defn"] = _match_arg(con["p2defn"], ["abs", "px2"])
    con["stat"] = _match_arg(con["stat"], ["test", "coef"])
    if "tol" in ddd:
        con["comptol"] = ddd["tol"]
    comptol = con["comptol"]
    if isinstance(exact, str) and exact == "i":
        skip_beta = skip_alpha = True
    beta_names = list(getattr(x, "beta_names", None) or getattr(x, "X_names", None) or [])   # R: rownames(x$beta)
    alpha_names = list(getattr(x, "alpha_names", None) or getattr(x, "Z_names", None) or [])
    if btt is not None or att is not None:
        btt_ = _set_btt(btt if btt is not None else x.btt, x.p, x.int_incl, x.X_names, fixed=fixed)
        att_ = _set_btt(att if att is not None else x.att, x.q, x.Z_int_incl, x.Z_names, fixed=fixed)
        x = _refit(x, x.yi, np.asarray(x.X, float), np.asarray(x.Z, float), False, btt=btt_, att=att_)

    yi = np.asarray(x.yi, float)
    k, p, q = x.k, x.p, x.q
    Xm, Zm = np.asarray(x.X, float), np.asarray(x.Z, float)
    X_exact_iter = 2 ** k if x.int_only else _exact_iter_mat(Xm)
    i_exact_iter = [X_exact_iter]

    def _seed():
        s0 = r_rng.seed_draw()
        r_rng.set_seed(ddd["seed"] if ddd.get("seed") is not None else s0)

    beta_obs, zval_obs = np.ravel(x.beta), np.ravel(x.zval)
    if not skip_beta:
        X_exact, X_iter = bool(exact), iter
        if X_exact or X_exact_iter <= X_iter:
            X_exact, X_iter = True, X_exact_iter
        _check_iter(X_iter, " of the location model")
        if not X_exact:
            _seed()
        ncol = 1 if x.int_only else p
        zval_perm = np.full((X_iter, ncol), np.nan)
        beta_perm = np.full((X_iter, ncol), np.nan)
        QM_perm = np.full(X_iter, np.nan)

        def store(i, res):
            beta_perm[i, :] = np.ravel(res.beta)
            zval_perm[i, :] = np.ravel(res.zval)
            QM_perm[i] = float(res.QM)

        if (not x.int_only) and Xm.shape[1] == 1:
            # R quirk: as.data.frame(X)[order(...),] drops a one-column X to a vector; X[perm,] then fails
            raise ValueError("incorrect number of dimensions")
        if x.int_only:
            if X_exact:
                for i in range(X_iter):
                    signs = np.where(((i // (2 ** np.arange(k))) % 2) == 0, 1.0, -1.0)
                    try:
                        store(i, _refit(x, signs * yi, None, Zm, True, btt=[1], skiphes=True))
                    except Exception:
                        continue
            else:
                i = 0
                while i < X_iter:
                    signs = r_rng.sample_replace([-1.0, 1.0], k)
                    try:
                        res = _refit(x, signs * yi, None, Zm, True, btt=[1], skiphes=True)
                    except Exception:
                        continue
                    store(i, res)
                    i += 1
        else:
            if X_exact:
                for i, Xp in enumerate(_perm_rows(Xm)):
                    try:
                        store(i, _refit(x, yi, Xp, Zm, False, btt=list(x.btt)))
                    except Exception:
                        continue
            else:
                Xs = _sorted(Xm)
                i = 0
                while i < X_iter:
                    try:
                        res = _refit(x, yi, Xs[r_rng.sample_perm(k), :], Zm, False, btt=list(x.btt))
                    except Exception:
                        continue
                    store(i, res)
                    i += 1
        if not X_exact:
            beta_perm[0, :], zval_perm[0, :], QM_perm[0] = beta_obs, zval_obs, float(x.QM)
        pval = _pvals(con, zval_perm, beta_perm, zval_obs, beta_obs)
        if x.int_only:
            pval = float(pval[0])
        QMp = _mean_narm(QM_perm, QM_perm >= float(x.QM) - comptol, float(x.QM))
    else:
        beta_perm = zval_perm = QM_perm = np.nan
        pval, QMp = x.pval, x.QMp
        X_exact_iter = 0

    Z_exact_iter = np.nan if x.Z_int_only else _exact_iter_mat(Zm)
    i_exact_iter.append(Z_exact_iter)
    alpha_obs, zalpha_obs = np.ravel(x.alpha), np.ravel(x.zval_alpha)
    if not skip_alpha:
        Z_exact, Z_iter = bool(exact), iter
        if Z_exact or Z_exact_iter <= Z_iter:
            Z_exact, Z_iter = True, Z_exact_iter
        _check_iter(Z_iter, " of the scale model")
        if not Z_exact:
            _seed()
        zval_alpha_perm = np.full((Z_iter, q), np.nan)
        alpha_perm = np.full((Z_iter, q), np.nan)
        QS_perm = np.full(Z_iter, np.nan)

        def store_a(i, res):
            alpha_perm[i, :] = np.ravel(res.alpha)
            zval_alpha_perm[i, :] = np.ravel(res.zval_alpha)
            QS_perm[i] = float(res.QS)

        Xarg = Xm          # R: mods=x$X, intercept=FALSE
        if Zm.shape[1] == 1:
            # R quirk: as.data.frame(Z)[order(...),] drops a one-column Z to a vector; Z[perm,] then fails
            raise ValueError("incorrect number of dimensions")
        if Z_exact:
            for i, Zp in enumerate(_perm_rows(Zm)):
                try:
                    store_a(i, _refit(x, yi, Xarg, Zp, False, att=list(x.att)))
                except Exception:
                    continue
        else:
            Zs = _sorted(Zm)
            i = 0
            while i < Z_iter:
                try:
                    res = _refit(x, yi, Xarg, Zs[r_rng.sample_perm(k), :], False, att=list(x.att))
                except Exception:
                    continue
                store_a(i, res)
                i += 1
        if not Z_exact:
            alpha_perm[0, :], zval_alpha_perm[0, :], QS_perm[0] = alpha_obs, zalpha_obs, float(x.QS)
        if con["alternative"] == "two.sided" and con["p2defn"] == "px2" and con["stat"] == "test":
            pval_alpha = np.full(q, np.nan)      # R quirk: x$zval.alpha.[j] is NULL, mean(logical(0)) is NaN
        else:
            pval_alpha = _pvals(con, zval_alpha_perm, alpha_perm, zalpha_obs, alpha_obs)
        pval_alpha = np.where(np.asarray(x.alpha_fix, bool), np.nan, pval_alpha)
        QSp = _mean_narm(QS_perm, QS_perm >= float(x.QS) - comptol, float(x.QS))
    else:
        alpha_perm = zval_alpha_perm = QS_perm = np.nan
        pval_alpha, QSp = x.pval_alpha, np.nan
        Z_exact_iter = 0

    if isinstance(exact, str) and exact == "i":
        return np.array(i_exact_iter, float)

    out = PermutestRmaLs()
    out.pval, out.QMdf, out.QMp, out.beta, out.se, out.zval = pval, x.QMdf, QMp, x.beta, x.se, x.zval
    out.ci_lb, out.ci_ub, out.QM = x.ci_lb, x.ci_ub, x.QM
    out.pval_alpha, out.QSdf, out.QSp, out.alpha, out.se_alpha = pval_alpha, x.QSdf, QSp, x.alpha, x.se_alpha
    out.zval_alpha, out.ci_lb_alpha, out.ci_ub_alpha, out.QS = x.zval_alpha, x.ci_lb_alpha, x.ci_ub_alpha, x.QS
    out.k, out.p, out.btt, out.m, out.test, out.dfs, out.ddf = k, p, x.btt, x.m, x.test, x.dfs, x.ddf
    out.q, out.att = q, x.att
    out.m_alpha, out.ddf_alpha = x.m_alpha, x.ddf_alpha   # R: m.alpha = x$m.alpha, ddf.alpha = x$ddf.alpha
    out.int_only, out.int_incl, out.Z_int_only, out.Z_int_incl = x.int_only, x.int_incl, x.Z_int_only, x.Z_int_incl
    out.digits, out.exact_iter, out.Z_exact_iter = _get_digits(x.digits, digits), X_exact_iter, Z_exact_iter
    out.beta_names, out.alpha_names = beta_names or None, alpha_names or None
    out.permci, out.alternative, out.p2defn, out.stat = False, con["alternative"], con["p2defn"], con["stat"]
    out.skip_beta, out.QM_perm, out.zval_perm, out.beta_perm = skip_beta, QM_perm, zval_perm, beta_perm
    out.skip_alpha, out.QS_perm, out.zval_alpha_perm, out.alpha_perm = skip_alpha, QS_perm, zval_alpha_perm, alpha_perm
    return out
