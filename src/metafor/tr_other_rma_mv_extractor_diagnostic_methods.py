# SPDX-License-Identifier: GPL-2.0-or-later
"""rma.mv extractor and diagnostic methods missing from this version.

Translated from the R package metafor 5.3-4 (Wolfgang Viechtbauer; GPL-2.0-or-later):
``ranef.rma.mv`` (ranef.rma.mv.r), ``weights.rma.mv`` (weights.rma.mv.r), and the ``rma.mv`` branches of
``residuals.rma`` (residuals.rma.r) and ``anova.rma`` (anova.rma.r). ``cooks.distance.rma.mv`` and
``dfbetas.rma.mv`` already exist for :class:`RmaMv` in :mod:`metafor.influence_diagnostics`; they are re-exported
here so the group has one entry point (:func:`cooks_distance_mv`, :func:`dfbetas_mv`).

R takes ``na.action`` from ``options()``; here it is the ``na_action`` argument, as elsewhere in this version.
"""
import re
import warnings
from ._warn import MetaforWarning

import numpy as np
from ._rhelp import qt_exact as _qt_exact
from scipy import stats

from .rma_mv import RmaMv, rma_mv
from .rma_uni import NotImplementedInPort, _chol_quad, _level, _set_btt
from .uni_methods import ListRma, NamedVec, _hyp_frame, _hyp_strings, _get_dg, _with_dimnames
from .rma_util import match_arg, p_adjust
from . import influence_diagnostics as _infl

__all__ = ["ranef_mv", "weights_mv", "residuals_mv", "anova_mv", "cooks_distance_mv", "dfbetas_mv"]

_EPS = np.finfo(float).eps
_SPGEN = ("SPEXP", "SPGAU", "SPLIN", "SPRAT", "SPSPH", "PHYBM", "PHYPL", "PHYPD", "GEN", "GDIAG")
_T_TESTS = ("knha", "adhoc", "t")


def _chk_mv(x, arg="object"):
    if not isinstance(x, RmaMv):
        raise TypeError("Argument '%s' must be an object of class \"rma.mv\"." % arg)


def _chol2inv(A):
    """R: chol2inv(chol(A)); raises numpy.linalg.LinAlgError when A is not positive definite."""
    L = np.linalg.cholesky(np.asarray(A, dtype=float))
    Li = np.linalg.inv(L)
    return Li.T @ Li


def _zap(v):
    v = np.array(v, dtype=float)
    v[np.abs(v) < 100 * _EPS] = 0.0
    return v


def _make_unique(x):
    """metafor:::.make.unique: every member of a duplicated group gets the suffix .1, .2, ..."""
    x = [str(z) for z in x]
    out = list(x)
    for u in dict.fromkeys(x):
        idx = [i for i, z in enumerate(x) if z == u]
        if len(idx) > 1:
            for j, i in enumerate(idx):
                out[i] = "%s.%d" % (u, j + 1)
    return out


def _ddf_re(dfs, k, p, var):
    """metafor:::.ddf.calc(..., beta=FALSE) for one random-effects grouping variable."""
    if not isinstance(dfs, str):
        dfs = "contain"
    if dfs == "residual":
        ddf = k - p
    else:
        ddf = len(np.unique(np.asarray(var))) - p
    return max(ddf, 1)


def _labels(codes, levels):
    codes = np.asarray(codes)
    return [str(levels[int(c)]) for c in codes]


def _r_order2(primary, secondary):
    """base::order(primary, secondary) for integer factor codes (stable)."""
    return np.lexsort((np.asarray(secondary), np.asarray(primary)))


_R_RESERVED = ("if", "else", "repeat", "while", "function", "for", "next", "break", "TRUE", "FALSE", "NULL", "Inf",
               "NaN", "NA", "NA_integer_", "NA_real_", "NA_character_", "in")


class _RanefList(dict):
    """The result of ``ranef()`` for an :func:`rma_mv` fit: a dict of tables keyed like R's list of data frames.
    ``str()`` / ``format()`` give what R's print() writes."""

    def format(self):
        out = []
        for name, table in self.items():
            syntactic = re.fullmatch(r"([A-Za-z]|\.(?![0-9]))[A-Za-z0-9._]*", name) and name not in _R_RESERVED
            out += ["$" + (name if syntactic else "`%s`" % name), "NULL\n" if table is None else table.format()]    # ends with a newline
        return "\n".join(out) + "\n"

    def __str__(self):
        return self.format()[:-1]


class _RanefFrame(ListRma):
    """One table of ``ranef()`` for an :func:`rma_mv` fit (R: a data frame with columns ``intrcpt``, ``se``,
    ``pi.lb``, ``pi.ub``). Attribute access keeps the port's spelling (``fr.pi_lb``; ``fr["pi.lb"]`` works too) and so
    does ``keys()`` (the convention of every ListRma, which the lane harnesses of the resid-influence comparison
    read); ``to_dict()``, the data-frame view, returns the column names as R prints them (``pi.lb``, ``pi.ub``)."""
    _R_NAMES = {"pi_lb": "pi.lb", "pi_ub": "pi.ub"}

    def to_dict(self):
        return {self._R_NAMES.get(k, k): v for k, v in self.__dict__.items()}


_RanefFrame.__name__ = _RanefFrame.__qualname__ = "ListRma"   # the type name stays "ListRma" as before (code that dispatches on the type name sees no change)


def _re_frame(pred, se, lb, ub, rownames):
    return _RanefFrame(intrcpt=pred, se=se, pi_lb=lb, pi_ub=ub, rownames=list(rownames))


def _rows(fr, idx):
    idx = np.asarray(idx, dtype=int)
    return _RanefFrame(intrcpt=fr.intrcpt[idx], se=fr.se[idx], pi_lb=fr.pi_lb[idx], pi_ub=fr.pi_ub[idx],
                        rownames=[fr.rownames[i] for i in idx])


def _gh_term(x, which, ei, W, I, Hmat, crit_z, level):
    """The '~ inner | outer' part of ranef.rma.mv (which = 'G' or 'H')."""
    if which == "G":
        Z1, Z2, Gm, mf, st, lev, formula = x.Z_G1, x.Z_G2, x.G, x.mf_g, x.struct[0], x.g_levels_f, x.formulas[0]
    else:
        Z1, Z2, Gm, mf, st, lev, formula = x.Z_H1, x.Z_H2, x.H, x.mf_h, x.struct[1], x.h_levels_f, x.formulas[1]
    G = (Z1 @ Gm @ Z1.T) * (Z2 @ Z2.T)
    GW = G @ W
    pred = _zap(GW @ ei)
    vpred = G - (GW @ (I - Hmat) @ G)
    crit = crit_z
    if x.test in _T_TESTS:
        crit = _qt_exact(level / 2, _ddf_re(x.dfs, x.k, x.p, mf["outer"]), lower_tail=False)
    se = np.sqrt(np.diag(vpred))
    lb, ub = pred - crit * se, pred + crit * se
    inner = _labels(mf["inner"], lev[0])
    outer = _labels(mf["outer"], lev[1])
    if st in _SPGEN:
        ids = np.asarray(x.ids)[np.asarray(x.not_na)]
        w = max(len("%d" % v) for v in ids)
        rnames = ["%*d | %s" % (w, v, o) for v, o in zip(ids, outer)]
    else:
        w = max(len(s) for s in inner)
        rnames = ["%*s | %s" % (w, s, o) for s, o in zip(inner, outer)]
    keep = np.array([rn not in rnames[:i] for i, rn in enumerate(rnames)])
    fr = _re_frame(pred[keep], se[keep], lb[keep], ub[keep], [r for r, kk in zip(rnames, keep) if kk])
    vp = vpred[np.ix_(keep, keep)]
    if st in _SPGEN:
        order = np.arange(x.k)          # R quirk: seq_len(k) even after removing duplicated rows
    else:
        order = _r_order2(np.asarray(mf["outer"])[keep], np.asarray(mf["inner"])[keep])
    fr = _rows(fr, order)
    vp = vp[np.ix_(order, order)]
    return fr, vp, _fname(formula)


def _fname(formula):
    """R: paste0(x$formulas[[1]], collapse="") of a one-sided formula: '~' followed by the deparsed rhs."""
    rhs = formula.strip()
    if rhs.startswith("~"):
        rhs = rhs[1:].strip()
    return "~" + rhs


def ranef_mv(x, level=None, digits=None, transf=None, targs=None, verbose=False, expand=False, vcov=False,
             na_action=None):
    """Best linear unbiased predictions of the random effects of an :func:`rma_mv` fit (R: ``ranef.rma.mv``).

    Returns a dict keyed like R's list (``"study"``, ``"study/esid"``, ``"~outcome | study"``, ...) whose values
    hold ``intrcpt``, ``se``, ``pi_lb``, ``pi_ub`` and ``rownames``. With ``vcov=True`` the result is
    ``ListRma(pred=<that dict>, vcov=<dict of matrices>)``. With ``transf`` the ``se`` column is dropped
    (R drops it as well). For ``struct="GEN"``/``"GDIAG"`` the G term returns R's bare matrix of predictions
    (``ListRma(pred=..., rownames=..., colnames=...)``) instead of the list.
    """
    _chk_mv(x)
    na = _infl._na(na_action, x)
    if x.yi is None or x.M is None or x.X is None:
        raise ValueError("Information needed to compute the BLUPs is not available in the model object.")
    level = _level(x.level if level is None else level)
    crit = stats.norm.isf(level / 2) if x.test == "z" else np.nan
    if x.W is not None:
        raise ValueError("Extraction of random effects not available for models with non-standard weights.")
    W = _chol2inv(x.M)
    stXWX = _chol2inv(x.X.T @ W @ x.X)
    Hmat = x.X @ stXWX @ x.X.T @ W
    ei = np.asarray(x.yi, dtype=float) - x.X @ np.asarray(x.beta, dtype=float).ravel()
    I = np.eye(x.k)
    out, vc = _RanefList(), {}
    if x.withS:
        for j in range(x.sigma2s):
            nl = int(x.s_nlevels[j])
            if x.Rfix[j]:
                D = x.sigma2[j] * np.asarray(x.R[j], dtype=float)
            else:
                D = x.sigma2[j] * np.eye(nl)
            Z = np.asarray(x.Z_S[j], dtype=float)
            DZtW = D @ Z.T @ W
            pred = _zap(DZtW @ ei)
            vpred = D - (DZtW @ (I - Hmat) @ Z @ D)
            cj = crit
            if x.test in _T_TESTS:
                cj = _qt_exact(level / 2, _ddf_re(x.dfs, x.k, x.p, x.mf_s[j]), lower_tail=False)
            se = np.sqrt(np.diag(vpred))
            fr = _re_frame(pred, se, pred - cj * se, pred + cj * se, x.s_levels[j])
            name = x.s_names[j]
            if na == "na.fail":     # R: out[[j]] is never assigned, so the list holds NULL
                out[name] = vc[name] = None
            if na == "na.omit":
                out[name] = fr
                if vcov:
                    vc[name] = vpred
            if na in ("na.exclude", "na.pass"):
                lf = list(x.s_levels_f[j])
                present = np.array([lv in set(x.s_levels[j]) for lv in lf])
                full = {c: np.full(len(lf), np.nan) for c in ("intrcpt", "se", "pi_lb", "pi_ub")}
                for c in full:
                    full[c][present] = getattr(fr, c)
                fr = _re_frame(full["intrcpt"], full["se"], full["pi_lb"], full["pi_ub"], lf)
                out[name] = fr
                vc[name] = None     # R: vcov[[j]] is only filled under na.omit
            if expand:
                rows = (Z @ np.arange(1, nl + 1)).astype(int) - 1
                fr = _rows(fr, rows)
                fr.rownames = _make_unique([x.s_levels[j][r] for r in rows])
                out[name] = fr
    if x.withG:
        if x.struct[0] in ("GEN", "GDIAG"):
            outer = np.asarray(x.mf_g["outer"])
            ulev = np.unique(outer)
            Z1 = np.asarray(x.Z_G1, dtype=float)
            pred = np.full((len(ulev), Z1.shape[1]), np.nan)
            for j, lv in enumerate(ulev):
                incl = np.where(outer == lv)[0]
                pred[j] = x.G @ Z1[incl].T @ W[np.ix_(incl, incl)] @ ei[incl]
            pred[np.abs(pred) < 100 * _EPS] = 0.0
            return ListRma(pred=pred, rownames=[str(x.g_levels_f[1][int(v)]) for v in ulev], colnames=None)
        fr, vp, nm = _gh_term(x, "G", ei, W, I, Hmat, crit, level)
        out[nm] = fr
        if vcov:
            vc[nm] = vp
    if x.withH and x.struct[1] not in ("GEN", "GDIAG"):
        fr, vp, nm = _gh_term(x, "H", ei, W, I, Hmat, crit, level)
        out[nm] = fr
        if vcov:
            vc[nm] = vp
    if callable(transf):
        for nm, fr in out.items():
            if fr is None:     # R: the transformation is applied to NULL
                raise TypeError("non-numeric argument to mathematical function")
            vals = [fr.intrcpt, fr.pi_lb, fr.pi_ub]
            if targs is None:
                vals = [np.asarray(transf(v), dtype=float) for v in vals]
            else:
                vals = [np.asarray(transf(v, targs), dtype=float) for v in vals]
            out[nm] = _RanefFrame(intrcpt=vals[0], pi_lb=vals[1], pi_ub=vals[2], rownames=fr.rownames)
    if not out:
        return None
    if vcov:
        return ListRma(pred=out, vcov=vc)
    return out


def weights_mv(x, type="diagonal", na_action=None):
    """Weights of an :func:`rma_mv` fit (R: ``weights.rma.mv``).

    ``type="diagonal"``: the diagonal of the weight matrix in percent; ``"matrix"``: the full weight matrix;
    ``"rowsum"``: row-sum weights in percent (intercept-only models). The weight matrix is the inverse of the
    marginal var-cov matrix, or the user-supplied ``W``. Vectors are ``NamedVec`` keyed by the study labels; the
    matrix is returned as R returns it, a matrix whose ``names`` attribute holds the study labels (R: its row and
    column names).
    """
    _chk_mv(x)
    if x.not_na is None:
        raise ValueError("Information needed to compute the weights is not available in the model object.")
    na = _infl._na(na_action, x)
    type = match_arg(type, ("diagonal", "matrix", "rowsum"))
    W = _chol2inv(x.M) if x.W is None else np.asarray(x.W, dtype=float)
    nn = np.asarray(x.not_na, dtype=bool)
    slab = [str(s) for s in np.asarray(x.slab).ravel()]

    def _vec(wi, msg):
        weight = np.full(x.k_f, np.nan)
        weight[nn] = wi / np.sum(wi) * 100
        names = slab
        if na == "na.omit":
            weight = weight[nn]
            names = [s for s, kk in zip(slab, nn) if kk]
        if na == "na.fail" and not nn.all():
            raise ValueError(msg)
        return NamedVec(zip(names, weight))

    if type == "diagonal":
        return _vec(np.diag(W).copy(), "Missing values in weights.")
    if type == "matrix":
        Wf = np.full((x.k_f, x.k_f), np.nan)
        Wf[np.ix_(nn, nn)] = W
        names = slab
        if na == "na.omit":
            Wf = Wf[np.ix_(nn, nn)]
            names = [s for s, kk in zip(slab, nn) if kk]
        if na == "na.fail" and not nn.all():
            raise ValueError("Missing values in results.")
        return _with_dimnames(Wf, names)
    if not x.int_only:
        raise ValueError("Row-sum weights are only meaningful for intercept-only models.")
    return _vec(np.sum(W, axis=1), "Missing values in weights.")


def residuals_mv(x, type="response", na_action=None):
    """Residuals of an :func:`rma_mv` fit (R: ``residuals.rma``).

    ``type`` is one of ``"response"``, ``"rstandard"``, ``"rstudent"``, ``"pearson"``, ``"cholesky"``. Returns a
    ``NamedVec`` keyed by the study labels.
    """
    _chk_mv(x)
    na = _infl._na(na_action, x)
    if x.yi_f is None or x.X_f is None:
        raise ValueError("Information needed to compute the residuals is not available in the model object.")
    type = match_arg(type, ("response", "rstandard", "rstudent", "pearson", "cholesky"))
    slab = [str(s) for s in np.asarray(x.slab).ravel()]
    if type in ("rstandard", "rstudent"):   # R: rstandard.rma.mv() / rstudent.rma.mv() refuse robust.rma fits
        from .uni_methods import _is_robust, _not_avail
        if _is_robust(x):
            _not_avail(x)
    if type == "rstandard":
        tmp = _infl.rstandard(x, na_action=na)
        return NamedVec(zip([str(s) for s in tmp["slab"]], np.asarray(tmp["z"], dtype=float)))
    if type == "rstudent":
        tmp = _infl.rstudent(x, na_action=na)
        return NamedVec(zip([str(s) for s in tmp["slab"]], np.asarray(tmp["z"], dtype=float)))
    nn = np.asarray(x.not_na, dtype=bool)
    beta = np.asarray(x.beta, dtype=float).ravel()
    if type == "response":
        out = _zap(np.asarray(x.yi_f, dtype=float) - x.X_f @ beta)
    elif type == "pearson":
        out = _zap(np.asarray(x.yi_f, dtype=float) - x.X_f @ beta)
        se = np.full(x.k_f, np.nan)
        se[nn] = np.sqrt(np.diag(np.asarray(x.M, dtype=float)))
        out = out / se
    else:
        e = _zap(np.asarray(x.yi, dtype=float) - x.X @ beta)
        try:
            L = np.linalg.cholesky(_chol2inv(x.M)).T        # R: chol() returns the upper factor
        except np.linalg.LinAlgError:
            raise ValueError("Could not take Cholesky decomposition of the marginal var-cov matrix.")
        out = np.full(x.k_f, np.nan)
        out[nn] = L @ e
    names = slab
    if na == "na.omit":
        out = out[nn]
        names = [s for s, kk in zip(slab, nn) if kk]
    if na == "na.exclude":
        out[~nn] = np.nan
    if na == "na.fail" and not nn.all():
        raise ValueError("Missing values in results.")
    return NamedVec(zip(names, out))


# ---------------------------------------------------------------------------
# anova.rma for rma.mv fits
# ---------------------------------------------------------------------------

def _expand_rhs(rhs, m, what):
    if rhs is None:
        return np.zeros(m)
    r = np.atleast_1d(np.asarray(rhs, dtype=float))
    if len(r) == 1:
        r = np.repeat(r, m)
    if len(r) != m:
        raise ValueError("Length of 'rhs' (%d) does not match the number of %s (%d)." % (len(r), what, m))
    return r


def _class_mv(x):
    return ["rma.mv", "rma"]


def _beta(x):
    return np.asarray(x.beta, dtype=float).ravel()


def _anova_btt_mv(x, btt, rhs, adjust, digits, fixed):
    if btt is None:
        btt_ = list(x.btt)
    else:
        # R: a character vector of length > 1 or a list gives one test per element. Python: a list/tuple whose
        # elements are strings or sequences (e.g. [[1], [2]] for R's list(1, 2)); a list of numbers is one vector.
        from .uni_methods import _named_list
        btt = _named_list(btt)
        islist = isinstance(btt, (list, tuple)) and len(btt) > 0 and \
            any(isinstance(b, (str, list, tuple, np.ndarray)) for b in btt)
        if islist:
            if rhs is not None:
                raise ValueError("Cannot use 'rhs' argument when specifying a list for 'btt'.")
            sav = [anova_mv(x, btt=b, digits=digits, fixed=fixed) for b in btt]
            if adjust is not None:
                pv = p_adjust([s.QMp for s in sav], adjust)
                for s, pj in zip(sav, pv):
                    s.QMp = float(pj)
            from ._print import format_btt
            keys = [b if isinstance(b, str) else format_btt(list(np.atleast_1d(b))) for b in btt]
            return ListRma(**dict(zip(keys, sav)))
        btt_ = _set_btt(btt, x.p, x.int_incl, x.xnames, fixed=fixed)
    m = len(btt_)
    rhs_ = _expand_rhs(rhs, m, "coefficients tested")
    beta = _beta(x).copy()
    idx = [b - 1 for b in btt_]
    beta[idx] = beta[idx] - rhs_
    from .robust_methods import is_clubsandwich
    if is_clubsandwich(x):   # R: clubSandwich::Wald_test() at every call, with the test chosen in robust()
        from .robust_methods import cs_wald_test
        QM, QMdf, QMp = cs_wald_test(x, np.eye(x.p)[idx, :], beta, "Could not obtain the cluster-robust Wald test "
                                                                   "(use verbose=TRUE for more details).")
    else:
        QM = _chol_quad(np.asarray(x.vb)[np.ix_(idx, idx)], beta[idx])
        if x.test in _T_TESTS:
            QM = QM / m
            QMdf = (m, x.QMdf[1])
            QMp = float(stats.f.sf(QM, QMdf[0], QMdf[1]))
        else:
            QMdf = (m, np.nan)
            QMp = float(stats.chi2.sf(QM, QMdf[0]))
    if adjust is not None:
        QMp = float(p_adjust([QMp], adjust)[0])
    return ListRma(QM=QM, QMdf=QMdf, QMp=QMp, btt=btt_, k=x.k, p=x.p, m=m, test=x.test, digits=digits,
                   type="Wald.btt", class_=_class_mv(x))


def _anova_X_mv(x, X, rhs, adjust, dg, digits, abbrev):
    X = np.asarray(X)
    if X.dtype.kind in "OUS":
        raise ValueError("Argument 'X' must be a numeric vector/matrix.")
    X = X.astype(float)
    if X.ndim <= 1:
        X = X.reshape(1, -1)
    if x.int_incl and X.shape[1] == x.p - 1:
        X = np.column_stack([np.ones(X.shape[0]), X])
    if X.shape[1] != x.p:
        raise ValueError("Length or number of columns of 'X' (%d) does not match the number of model coefficients "
                         "(%d)." % (X.shape[1], x.p))
    m = X.shape[0]
    from .robust_methods import is_clubsandwich
    if is_clubsandwich(x):   # R: linear_contrast() and Wald_test() of clubSandwich at every call
        from .robust_methods import cs_anova_X
        cs = cs_anova_X(x, X, rhs is not None)
        pval = cs["pval"]
        if adjust is not None:
            pval = np.asarray(p_adjust(pval, adjust), dtype=float)
        hyp = _hyp_strings(X, x.xnames, np.zeros(m), dg["est"])
        if abbrev:
            hyp = [h.replace("factor(", "").replace(")", "") for h in hyp]
        return ListRma(QM=cs["QM"], QMdf=cs["QMdf"], QMp=cs["QMp"], hyp=_hyp_frame(hyp), Xb=cs["Xb"].reshape(-1, 1),
                       se=cs["se"], zval=cs["zval"], pval=pval, k=x.k, p=x.p, m=m, test=x.test, ddf=cs["ddf"],
                       digits=digits, type="Wald.Xb")
    t_test = x.test in _T_TESTS
    xddf = np.atleast_1d(np.asarray(x.ddf, dtype=float))
    if t_test:
        if len(xddf) == 1:
            ddf = np.repeat(xddf, m)
        else:
            ddf = np.array([np.min(xddf[X[j] != 0]) for j in range(m)])
    else:
        ddf = np.full(m, np.nan)
    rhs_ = _expand_rhs(rhs, m, "linear combinations")
    vb = np.asarray(x.vb, dtype=float)
    Xb = X @ _beta(x) - rhs_
    vXb = X @ vb @ X.T
    se = np.sqrt(np.diag(vXb))
    with np.errstate(all="ignore"):
        zval = Xb / se
    if t_test:
        pval = np.array([2 * stats.t.sf(abs(zval[j]), ddf[j]) if ddf[j] > 0 else np.nan for j in range(m)])
    else:
        pval = 2 * stats.norm.sf(np.abs(zval))
    QM = QMp = np.nan
    QMdf = np.nan
    if np.linalg.matrix_rank(X) == m:
        QM = _chol_quad(vXb, Xb)
        if t_test:
            QM = QM / m
            QMdf = (m, float(np.min(ddf)))
            QMp = float(stats.f.sf(QM, QMdf[0], QMdf[1])) if QMdf[1] > 0 else np.nan
        else:
            QMdf = (m, np.nan)
            QMp = float(stats.chi2.sf(QM, QMdf[0]))
    hyp = _hyp_strings(X, x.xnames, rhs_, dg["est"])
    if abbrev:
        hyp = [h.replace("factor(", "").replace(")", "") for h in hyp]
    if adjust is not None:
        pval = np.asarray(p_adjust(pval, adjust), dtype=float)
    return ListRma(QM=QM, QMdf=QMdf, QMp=QMp, hyp=_hyp_frame(hyp), Xb=Xb.reshape(-1, 1), se=se, zval=zval,
                   pval=pval, k=x.k, p=x.p, m=m, test=x.test, ddf=ddf, digits=digits, type="Wald.Xb")


def _same(a, b):
    if a is None or b is None:
        return a is None and b is None
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return a.shape == b.shape and np.array_equal(a, b, equal_nan=True)


def _is_nested(Xf, Xr):
    """metafor:::.is.nested()."""
    if Xf.shape[0] != Xr.shape[0]:
        return False
    rank_f = max(np.linalg.matrix_rank(Xf), np.linalg.matrix_rank(Xr))
    return rank_f == np.linalg.matrix_rank(np.column_stack([Xf, Xr]))


def _refit_ml(mod):
    """R: update(model, method="ML") for an rma.mv fit (same data, terms, R/Rscale, dist and fixed components)."""
    from .bias_tests import _mv_refit_kwargs
    kw = _mv_refit_kwargs(mod)
    kw["method"] = "ML"
    if mod.vccon is not None:
        kw["vccon"] = mod.vccon
    if mod.optbeta:
        kw["optbeta"] = True
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_mv(mod.yi, mod.V, mods=mod.X, **kw)


def _anova_models_mv(object, object2, test, df, refit, digits):
    if not hasattr(object2, "fit_stats") or not hasattr(object2, "beta"):
        raise TypeError("Argument 'object2' must be an object of class \"rma\".")
    if type(object) is not type(object2):
        raise ValueError("Class of 'object' must be the same as class of 'object2'.")
    test = "LRT" if test is None else match_arg(test, ("LRT", "Wald"))
    model_f, model_r = object, object2
    parms_f, parms_r = model_f.parms, model_r.parms
    if df is None and parms_f == parms_r:
        raise ValueError("Models have the same number of parameters.")
    if df is None and parms_f < parms_r:
        model_f, model_r = object2, object
        parms_f, parms_r = model_f.parms, model_r.parms
    if df is None:
        if not (_same(model_f.yi, model_r.yi) and _same(model_f.V, model_r.V)):
            raise ValueError("The observed outcomes and/or sampling variances/covariances are not equal in the full "
                             "and reduced model.")
    elif not _same(model_f.yi, model_r.yi):
        raise ValueError("The observed outcomes are not equal in the full and reduced model.")
    if test == "Wald" and model_f.method != model_r.method:
        raise ValueError("Full and reduced model must use the same 'method' for the model fitting.")
    FE = ("FE", "EE", "CE")
    if model_f.method in FE and model_r.method not in FE:
        raise ValueError("Full model uses a fixed- and reduced model uses a random/mixed-effects model.")
    if (model_f.method == "ML" and model_r.method == "REML") or (model_r.method == "ML" and model_f.method == "REML"):
        raise ValueError("Mismatch between the use of %s and %s estimation in the full versus reduced model."
                         % (model_f.method, model_r.method))
    if test == "LRT" and (model_f.method not in FE + ("ML", "REML") or model_r.method not in FE + ("ML", "REML")):
        warnings.warn("LRTs should be based on ML/REML estimation.", MetaforWarning)
    if test == "LRT" and model_f.method == "REML" and not _same(model_f.X, model_r.X):
        if refit:
            try:
                model_f = _refit_ml(model_f)
            except Exception:  # noqa: BLE001  (R: try-error)
                raise ValueError("Refitting the full model with ML estimation failed.")
            try:
                model_r = _refit_ml(model_r)
            except Exception:  # noqa: BLE001
                raise ValueError("Refitting the reduced model with ML estimation failed.")
            parms_f, parms_r = model_f.parms, model_r.parms
        else:
            warnings.warn("REML comparisons not meaningful for models with different fixed effects\n"
                          "(use 'refit=TRUE' to refit both models based on ML estimation).", MetaforWarning)
    if test == "LRT" and not _same(model_f.X, model_r.X) and not _is_nested(model_f.X, model_r.X):
        warnings.warn("The models being compared appear not to be nested.", MetaforWarning)
    R2 = np.nan              # rma.mv: R2, tau2.f and tau2.r are NA
    if test == "LRT":
        if df is None:
            parms_diff = parms_f - parms_r
        else:
            parms_f = parms_f + df
            parms_diff = df
        col = "REML" if model_f.method == "REML" else "ML"
        LRT = model_r.fit_stats[col]["dev"] - model_f.fit_stats[col]["dev"]
        LRT = max(LRT, 0.0)
        pval = float(stats.chi2.sf(LRT, parms_diff))
        names = ("ll", "dev", "AIC", "BIC", "AICc")
        return ListRma(fit_stats_f=NamedVec((n, model_f.fit_stats[col][n]) for n in names),
                       fit_stats_r=NamedVec((n, model_r.fit_stats[col][n]) for n in names), parms_f=parms_f,
                       parms_r=parms_r, LRT=LRT, pval=pval, QE_f=model_f.QE, QE_r=model_r.QE, tau2_f=np.nan,
                       tau2_r=np.nan, R2=R2, method=model_f.method, class_f=_class_mv(model_f), digits=digits,
                       type="LRT")
    btt = [n for n in model_f.xnames if n not in model_r.xnames]
    if not btt:
        raise ValueError("Full and reduced models appear to contain the same moderators.")
    if [n for n in model_r.xnames if n not in model_f.xnames]:
        raise ValueError("There are coefficients in the reduced model that are not in the full model.")
    return anova_mv(model_f, btt=[model_f.xnames.index(n) + 1 for n in btt])


def anova_mv(x, object2=None, btt=None, X=None, rhs=None, adjust=None, digits=None, refit=False, **ddd):
    """Wald tests and model comparisons for :func:`rma_mv` fits (R: ``anova.rma`` on ``rma.mv`` objects).

    Without ``object2``: Wald test of the coefficients in ``btt`` (``type="Wald.btt"``; a list of ``btt`` items
    gives one test each), or tests of the linear combinations in the rows of ``X`` (``type="Wald.Xb"``). With
    ``object2``: likelihood-ratio test (``test="LRT"``, the default) or Wald test (``test="Wald"``) of the full
    versus the reduced model; ``refit=True`` refits REML models with different fixed effects by ML first.
    Accepted extra arguments as in R: ``test``, ``L`` (alias of ``X``), ``verbose``, ``fixed``, ``df``, ``abbrev``.
    """
    _chk_mv(x)
    ok = {"test", "L", "verbose", "fixed", "df", "abbrev", "att", "Z"}
    bad = [k for k in ddd if k not in ok]
    if bad:
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(bad) > 1 else " ", ", ".join("'%s'" % b for b in bad)), MetaforWarning)
    if ddd.get("att") is not None:
        raise ValueError("Can only specify 'att' for location-scale models.")
    if ddd.get("Z") is not None:
        raise ValueError("Can only specify 'Z' for location-scale models.")
    dg = _get_dg(x, digits)
    if ddd.get("L") is not None:
        X = ddd["L"]
    fixed = ddd.get("fixed") is True
    if adjust is not None:
        if isinstance(adjust, (bool, np.bool_)):
            adjust = "bonferroni" if adjust else "none"
        try:
            adjust = match_arg(adjust, ("holm", "hochberg", "hommel", "bonferroni", "BH", "BY", "fdr", "none"))
        except ValueError:
            raise ValueError("Unknown 'adjust' method specified (see 'help(p.adjust)' for options).")
    dig_out = dg if digits is None else dg
    if object2 is None:
        if X is None:
            return _anova_btt_mv(x, btt, rhs, adjust, dig_out, fixed)
        return _anova_X_mv(x, X, rhs, adjust, dg, dig_out, ddd.get("abbrev") is True)
    if isinstance(object2, RmaMv) is False and hasattr(object2, "measure") and type(object2).__name__ in ("RmaMh", "RmaPeto"):
        raise ValueError("Function not applicable to objects of class \"rma.mh\" or \"rma.peto\".")
    return _anova_models_mv(x, object2, ddd.get("test"), ddd.get("df"), refit, dig_out)


def chk_par_mv(parallel="no", ncpus=1, cl=None):
    """R: the argument checks at the top of ``rstudent.rma.mv`` / ``cooks.distance.rma.mv`` / ``dfbetas.rma.mv``.

    Returns the resolved value of ``parallel``.  The port fits the leave-one-out models one after another whatever
    the value (the result is the same as R's, which does not depend on parallel processing), and there is no
    SOCKcluster in Python, so ``cl`` is never a cluster."""
    choices = ("no", "snow", "multicore")
    if isinstance(parallel, (list, tuple, np.ndarray)):
        if len(parallel) != 1:
            raise ValueError("'arg' must be of length 1")
        parallel = parallel[0]
    if not isinstance(parallel, str):
        raise ValueError("'arg' must be NULL or a character vector")
    # R: match.arg() (an exact match, else a unique partial match)
    hit = [parallel] if parallel in choices else ([c for c in choices if c.startswith(parallel)] if parallel else [])
    if len(hit) != 1:
        raise ValueError("'arg' should be one of “no”, “snow”, “multicore”")
    par = hit[0]
    if par == "no" and ncpus > 1:
        par = "snow"
    if par == "snow" and ncpus < 2:
        par = "no"
    if par != "no" and int(ncpus) < 1:
        raise ValueError("Argument 'ncpus' must be >= 1.")
    return par


def cooks_distance_mv(x, cluster=None, reestimate=True, btt=None, na_action=None, progbar=False, parallel="no", ncpus=1,
                      cl=None):
    """R: ``cooks.distance.rma.mv`` (delegates to :func:`metafor.influence_diagnostics.cooks_distance`).
    ``progbar``, ``parallel``, ``ncpus`` and ``cl`` are checked as in R; the models are fitted one after another."""
    _chk_mv(x, "model")     # R names the first argument of this method 'model'
    chk_par_mv(parallel, ncpus, cl)
    return _infl.cooks_distance(x, cluster=cluster, reestimate=reestimate, btt=btt, na_action=na_action)


def dfbetas_mv(x, cluster=None, reestimate=True, na_action=None, progbar=False, parallel="no", ncpus=1, cl=None):
    """R: ``dfbetas.rma.mv`` (delegates to :func:`metafor.influence_diagnostics.dfbetas`).
    ``progbar``, ``parallel``, ``ncpus`` and ``cl`` are checked as in R; the models are fitted one after another."""
    _chk_mv(x, "model")     # R names the first argument of this method 'model'
    chk_par_mv(parallel, ncpus, cl)
    return _infl.dfbetas(x, cluster=cluster, reestimate=reestimate, na_action=na_action)
