# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of permutest.rma.uni() from the R package 'metafor' 5.3-4 (permutest.rma.uni.r,
# misc.func.hidden.permutest.r; pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang
# Viechtbauer.  Same licence (GPL-2.0-or-later).  See src/metafor/PROVENANCE-S4S7.md.
"""permutest(): permutation test for rma.uni models.

Exact enumeration (2^k sign flips for intercept-only models; all distinct row permutations of the
model matrix otherwise) follows the algorithm of R.  The random-draw version uses a translation of R's own
generator (``r_rng``: Mersenne-Twister, ``set.seed()`` and ``sample()`` with rejection sampling), so
``permutest(x, iter=..., seed=s)`` uses R's draws.
"""

import math
import warnings
from ._print import get_digits as _get_digits
from ._warn import MetaforWarning

import numpy as np

from . import r_rng
from ._optim import uniroot
from ._selmodel import _match_arg
from .rma_uni import RmaUni, _cols_dict, _level, _set_btt, rma_uni


class PermutestRmaUni:
    """R's class "permutest.rma.uni" (attribute names are R's with '.' replaced by '_')."""

    def __getitem__(self, key):
        return getattr(self, key.replace(".", "_"))

    def __contains__(self, key):
        return hasattr(self, key.replace(".", "_"))

    def format(self, digits=None):
        """Text that R's print() would write (ends with a blank line)."""
        from .tr_print_permutest_gosh_profile_selmodel import render_permutest
        return render_permutest(self, digits=digits, beta_names=getattr(self, "beta_names", None))

    def __str__(self):
        return self.format()[:-1]

    def __repr__(self):
        return "<permutest.rma.uni exact_iter=%s pval=%s QMp=%.6g>" % (
            self.exact_iter, np.array2string(np.atleast_1d(self.pval), precision=6), self.QMp)


def _refit(x, yi, mods, intercept, btt):
    """R: .do.call(rma.uni, list(yi=..., vi=..., weights=x$weights, mods=..., intercept=..., method=x$method,
    weighted=x$weighted, test=x$test, level=x$level, btt=..., tau2=ifelse(x$tau2.fix, x$tau2, NA),
    control=x$control, skipr2=TRUE))."""
    kw = dict(weights=x.weights, intercept=intercept, method=x.method, weighted=x.weighted, test=x.test,
              level=x.level, btt=btt, tau2=(float(np.ravel(x.tau2)[0]) if x.tau2_fix else None),
              control=x.control, skipr2=True)
    if mods is not None:
        kw["mods"] = _cols_dict(mods)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_uni(yi, x.vi, **kw)


def _unique_perm_labels(labels):
    """All distinct permutations of the multiset ``labels`` (R: .genuperms, same set, own order)."""
    from collections import Counter
    cnt = Counter(labels)
    keys = sorted(cnt)
    n = len(labels)
    cur = []

    def rec():
        if len(cur) == n:
            yield list(cur)
            return
        for kk in keys:
            if cnt[kk] > 0:
                cnt[kk] -= 1
                cur.append(kk)
                yield from rec()
                cur.pop()
                cnt[kk] += 1

    yield from rec()


def _r_double(num):
    """An integer as R's double: exact up to 2^53, rounded above, Inf when it is too large for a double."""
    if num <= 2 ** 53:
        return int(num)
    try:
        return float(num)
    except OverflowError:
        return math.inf


def _check_iter(n, what=""):
    """R stops before it starts when the matrix of the permutation results cannot have `n` rows (its limit is the
    largest integer); `what` is "", " of the location model" or " of the scale model"."""
    if n == math.inf:
        raise ValueError("Too many iterations required for an exact permutation test%s." % what)
    if n > 2147483647:
        raise ValueError("Number of iterations requested too large.")
    return n


def _exact_iter(x):
    k = x.k
    if x.int_only:
        return 2 ** k
    X = np.asarray(x.X, float)
    _, labels = np.unique(X, axis=0, return_inverse=True)
    counts = np.bincount(np.ravel(labels))
    num = math.factorial(k)
    for c in counts:
        num //= math.factorial(int(c))
    return _r_double(num)                               # R: a double (prod() / prod() is rounded to 53 bits)


def permutest(x, exact=False, iter=1000, btt=None, permci=False, progbar=False, digits=None, control=None,
              rng=None, **ddd):
    """R: permutest() / permutest.rma.uni().

    Extra arguments in ``**ddd`` (R's ``...``): ``seed`` (seeds the random version; see module docstring),
    ``tol`` (alias of control comptol), ``fixed`` (for btt strings).  ``rng`` is a numpy Generator or an
    integer seed and is only used when the random-draw test is run.  ``exact="i"`` returns the number of
    iterations an exact test would need.
    """
    if not isinstance(x, RmaUni) or getattr(x, "model", "") in ("rma.ls", "rma.uni.selmodel") or \
            x.__class__.__name__ in ("RmaLs", "RobustRma"):
        raise TypeError("permutest() is only available for rma.uni objects without location-scale, "
                        "selection-model or robust extensions.")
    if getattr(x, "yi", None) is None or getattr(x, "vi", None) is None:
        raise ValueError("Information needed to carry out permutation test is not available in the model object.")
    from ._rhelp import check_flag, IF_FLAG, OR_FLAG, IF_K, OR_K
    bad = [a for a in ddd if a not in ("tol", "time", "seed", "verbose", "fixed", "code1", "code2")]
    if bad:      # R .chkdots() wording
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(bad) > 1 else " ", ", ".join("'%s'" % a for a in bad)), MetaforWarning)
    fixed = bool(ddd.get("fixed", False))
    iter = int(round(iter))
    if iter <= 1:
        raise ValueError("Argument 'iter' must be >= 2.")

    beta_names = list(getattr(x, "beta_names", None) or [])   # R: the refit below keeps the column names of x$X
    if btt is not None:
        btt = _set_btt(btt, x.p, x.int_incl, x.X_names, fixed=fixed)
        x = _refit(x, np.asarray(x.yi, float), np.asarray(x.X, float), False, btt)

    X_exact_iter = _exact_iter(x)
    if isinstance(exact, str) and exact == "i":
        return X_exact_iter
    check_flag(exact, *OR_FLAG, **OR_K)                     # R: X.exact || (X.exact.iter <= X.iter)
    X_exact, X_iter = bool(exact), iter
    if X_exact or X_exact_iter <= X_iter:
        X_exact, X_iter = True, X_exact_iter
    _check_iter(X_iter)

    con = dict(comptol=np.finfo(float).eps ** 0.5, tol=np.finfo(float).eps ** 0.25, maxiter=100,
               alternative="two.sided", p2defn="abs", stat="test", cialt="one.sided", distfac=1, extendInt="no")
    for kname, v in (control or {}).items():
        match = [c for c in con if c.startswith(kname)]
        if len(match) == 1:
            con[match[0]] = v
    # R match.arg() (partial matching, R's wording)
    con["alternative"] = _match_arg(con["alternative"], ["two.sided", "less", "greater"])
    con["p2defn"] = _match_arg(con["p2defn"], ["abs", "px2"])
    con["stat"] = _match_arg(con["stat"], ["test", "coef"])
    if "tol" in ddd:
        con["comptol"] = ddd["tol"]

    # the random version uses a translation of R's own generator (r_rng: Mersenne-Twister, set.seed(), sample()
    # with "Rejection" sampling), so permutest(x, iter=..., seed=s) reproduces R's draws exactly.  As in R, a
    # seed is first drawn from the running stream (as.integer(runif(1)*2e9)) and used when 'seed' is not given.
    # Passing a numpy Generator / integer as `rng` keeps the earlier (non-R) numpy draws.
    use_np = rng is not None
    if not X_exact:
        if use_np:
            gen = rng if isinstance(rng, np.random.Generator) else np.random.default_rng(rng)
        else:
            seed0 = r_rng.seed_draw()
            r_rng.set_seed(ddd["seed"] if ddd.get("seed") is not None else seed0)

    check_flag(progbar, *IF_FLAG, **IF_K)                   # R: if (progbar)
    yi = np.asarray(x.yi, float)
    k, p = x.k, x.p
    Xm = np.asarray(x.X, float)
    beta_obs = np.ravel(x.beta)
    zval_obs = np.ravel(x.zval)
    QM_obs = float(x.QM)

    zval_perm = np.full((X_iter, p), np.nan) if not x.int_only else np.full((X_iter, 1), np.nan)
    beta_perm = np.full_like(zval_perm, np.nan)
    QM_perm = np.full(X_iter, np.nan)

    def store(i, res):
        beta_perm[i, :] = np.ravel(res.beta)
        zval_perm[i, :] = np.ravel(res.zval)
        QM_perm[i] = float(res.QM)

    if x.int_only:
        if X_exact:
            n = 0
            for i in range(X_iter):
                signs = np.where(((i // (2 ** np.arange(k))) % 2) == 0, 1.0, -1.0)    # expand.grid: first factor fastest
                try:
                    store(i, _refit(x, signs * yi, None, True, [1]))
                except Exception:
                    continue
        else:
            i = 0
            while i < X_iter:
                signs = gen.choice([-1.0, 1.0], size=k, replace=True) if use_np else \
                    r_rng.sample_replace([-1.0, 1.0], k)
                try:
                    res = _refit(x, signs * yi, None, True, [1])
                except Exception:
                    continue
                store(i, res)
                i += 1
    else:
        if X_exact:
            _, lab = np.unique(Xm, axis=0, return_inverse=True)
            lab = np.ravel(lab)
            reps = {}
            for r_, l_ in enumerate(lab):
                reps.setdefault(int(l_), r_)
            for i, perm in enumerate(_unique_perm_labels([int(v) for v in lab])):
                try:
                    store(i, _refit(x, yi, Xm[[reps[l_] for l_ in perm], :], False, list(x.btt)))
                except Exception:
                    continue
        else:
            # R: X <- as.data.frame(x$X)[do.call(order, as.data.frame(x$X)),]; mods = X[sample(x$k),]
            Xs = Xm[np.lexsort(Xm.T[::-1]), :]
            i = 0
            while i < X_iter:
                try:
                    perm = gen.permutation(k) if use_np else r_rng.sample_perm(k)
                    res = _refit(x, yi, Xs[perm, :], False, list(x.btt))
                except Exception:
                    continue
                store(i, res)
                i += 1

    if not X_exact:      # the first random permutation is always the observed data
        beta_perm[0, :] = beta_obs
        zval_perm[0, :] = zval_obs
        QM_perm[0] = QM_obs

    pval = _pvals(con, zval_perm, beta_perm, zval_obs, beta_obs)
    if x.int_only:
        pval = float(pval[0])        # R: a scalar for intercept-only models
    comptol = con["comptol"]
    QMp = _mean_narm(QM_perm, QM_perm >= QM_obs - comptol, QM_obs)

    ci_lb = np.array(np.ravel(x.ci_lb), float)
    ci_ub = np.array(np.ravel(x.ci_ub), float)
    alt_out = con["alternative"]
    # R: isTRUE(permci) || is.numeric(permci); a logical vector such as c(TRUE, FALSE) is neither, so no
    # permutation-based CI is computed and the vector is returned as given
    if isinstance(permci, np.bool_):
        permci = bool(permci)
    elif isinstance(permci, (list, tuple, np.ndarray)) and np.shape(permci) == (1,) and np.asarray(permci).dtype == bool:
        permci = bool(np.asarray(permci)[0])          # a logical of length 1 is TRUE or FALSE in R
    _arr = np.asarray(permci) if isinstance(permci, (list, tuple, np.ndarray)) else None
    _is_num = (_arr is not None and _arr.dtype.kind in "iuf") or \
        (_arr is None and not isinstance(permci, (bool, np.bool_)) and isinstance(permci, (int, float, np.integer, np.floating)))
    if permci is True or _is_num:
        level = _level(x.level)
        if 1 / X_iter > level / (1 if con["cialt"] == "one.sided" else 2):
            permci = False
            warnings.warn("Cannot obtain %g%% permutation-based CI; number of permutations (%d) too low."
                          % (100 * (1 - x.level), X_iter), MetaforWarning)
        else:
            if isinstance(permci, bool):
                coefs = list(range(p))
            else:
                _pc = np.atleast_1d(np.asarray(permci, float))
                if np.any(np.isnan(_pc)):     # R: if (any(coefs > x$p) || ...) on NA
                    raise ValueError("missing value where TRUE/FALSE needed")
                coefs = sorted(set(int(round(v)) for v in _pc))
                if any(c > p or c < 1 for c in coefs):
                    raise ValueError("Non-existent coefficients specified via 'permci'.")
                coefs = [c - 1 for c in coefs]
                permci = True
            ci_lb = np.full(p, np.nan)
            ci_ub = np.full(p, np.nan)
            obs_lb, obs_ub = np.ravel(x.ci_lb), np.ravel(x.ci_ub)
            for j in coefs:
                con["alternative"] = "greater" if con["cialt"] == "one.sided" else "two.sided"
                try:
                    ci_lb[j] = uniroot(lambda v: _permci(v, x, j, X_exact, X_iter, level, con, rng, ddd),
                                       interval=(obs_lb[j] - con["distfac"] * (beta_obs[j] - obs_lb[j]), beta_obs[j]),
                                       tol=con["tol"], maxiter=con["maxiter"])["root"]
                except Exception:
                    ci_lb[j] = np.nan
                con["alternative"] = "less" if con["cialt"] == "one.sided" else "two.sided"
                try:
                    ci_ub[j] = uniroot(lambda v: _permci(v, x, j, X_exact, X_iter, level, con, rng, ddd),
                                       interval=(beta_obs[j], obs_ub[j] + con["distfac"] * (obs_ub[j] - beta_obs[j])),
                                       tol=con["tol"], maxiter=con["maxiter"])["root"]
                except Exception:
                    ci_ub[j] = np.nan
            alt_out = con["alternative"]

    out = PermutestRmaUni()
    out.pval, out.QMdf, out.QMp, out.beta, out.se, out.zval = pval, x.QMdf, QMp, x.beta, x.se, x.zval
    out.ci_lb, out.ci_ub, out.QM = ci_lb, ci_ub, x.QM
    out.k, out.p, out.btt, out.m, out.test, out.dfs, out.ddf = x.k, x.p, x.btt, x.m, x.test, x.dfs, x.ddf
    out.int_only, out.int_incl, out.digits, out.exact_iter = x.int_only, x.int_incl, _get_digits(x.digits, digits), X_exact_iter
    out.permci, out.alternative, out.p2defn, out.stat = permci, alt_out, con["p2defn"], con["stat"]
    out.skip_beta = False
    out.beta_names = beta_names
    out.exact = X_exact
    out.QM_perm, out.zval_perm, out.beta_perm = QM_perm, zval_perm, beta_perm
    return out


def _mean_narm(v, hit, obs=None):
    """R: mean(<comparison on v>, na.rm=TRUE).  A comparison with NaN is NA in R and is dropped; in numpy it is
    False, so the permutations whose refit failed (NaN in ``v``) must be removed before taking the mean."""
    if obs is not None and math.isnan(float(obs)):   # R: the observed statistic is NA, so every comparison is NA
        return float("nan")
    keep = ~np.isnan(np.asarray(v, float))
    if not keep.any():
        return float("nan")
    return float(np.mean(np.asarray(hit, bool)[keep]))


def _pvals(con, zval_perm, beta_perm, zval_obs, beta_obs):
    """The p-value block shared by the intercept-only and meta-regression branches of permutest.rma.uni."""
    comptol = con["comptol"]
    alt, p2, stat = con["alternative"], con["p2defn"], con["stat"]
    perm = zval_perm if stat == "test" else beta_perm
    obs = zval_obs if stat == "test" else beta_obs
    p = perm.shape[1]
    out = np.full(p, np.nan)
    for j in range(p):
        v = perm[:, j]
        if alt == "two.sided":
            if p2 == "abs":
                out[j] = _mean_narm(v, np.abs(v) >= abs(obs[j]) - comptol, obs[j])
            elif obs[j] > np.nanmedian(v):
                out[j] = 2 * _mean_narm(v, v >= obs[j] - comptol, obs[j])
            else:
                out[j] = 2 * _mean_narm(v, v <= obs[j] + comptol, obs[j])
        elif alt == "less":
            out[j] = _mean_narm(v, v <= obs[j] + comptol, obs[j])
        else:
            out[j] = _mean_narm(v, v >= obs[j] - comptol, obs[j])
    out[out > 1] = 1.0
    return out


def _permci(val, obj, j, exact, iter_, level, con, rng, ddd):
    """R: .permci() -- objective whose root is the permutation-based CI bound."""
    Xm = np.asarray(obj.X, float)
    res = _refit(obj, np.asarray(obj.yi, float) - val * Xm[:, j], Xm, False, None)
    sub = dict(ddd)
    # R calls permutest(res, exact, iter, progbar=FALSE, control) without a seed (it draws one from the
    # running stream); the numpy path (rng given) keeps passing rng.
    pr = permutest(res, exact=exact, iter=iter_, progbar=False, control=con, rng=rng)
    diff = np.ravel(pr.pval)[j] - level / (1 if con["alternative"] == "two.sided" else 2)
    return diff * 10 if diff < 0 else diff
