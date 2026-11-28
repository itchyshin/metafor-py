# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of rma.mv() from the R package 'metafor' 5.3-4 (rma.mv.r,
# misc.func.hidden.rma.mv.r, predict.rma.r; pinned commit 0031b3e).  Original R code
# Copyright (C) Wolfgang Viechtbauer.  This port is distributed under the same licence
# (GPL-2.0-or-later).  See PROVENANCE.md (section S3) for what is copied versus adapted.
"""rma_mv(): multilevel / multivariate random- and mixed-effects meta-analysis models.

Supported: random = '~ 1 | a', '~ 1 | a/b/c' (nested), '~ inner | outer' (one or two such
terms) with struct in CS, HCS, UN, ID, DIAG, AR, HAR, CAR; V as vector / matrix / list of
matrices; W; mods (formula, matrix, dict of columns); REML, ML, FE/EE/CE; test 'z', 't', 'knha'/
'adhoc' (with dfs 'residual' / 'contain' / numeric); fixed values for sigma2, tau2, rho, gamma2,
phi (NaN = estimate); predict().

Not ported (raise NotImplementedError / NotImplementedInPort): R-matrix argument ``R``,
struct in UNR/GEN/GDIAG/SP*/PHY*, ``sparse``, ``vccon``, ``optbeta`` (penalised/free beta),
``cvvc`` (Hessian of the variance components), hatvalues/ranef/rstandard & co. for rma.mv.

Conventions follow rma_uni (attribute names are the R names with '.' -> '_'; ``btt`` is 1-based;
``level`` is stored as the tail probability).  Grouping variables, ``yi``, ``V``, ``mods`` may be
passed as column names with ``data`` (a dict of equal-length columns) or directly as arrays.
"""

import copy
import math
import re
import warnings

import numpy as np
from scipy import linalg as _sla
from scipy import stats

from . import _mv_optim as _mo
from ._optim import numderiv_hessian
from ._print import get_digits as _get_digits
from .rma_uni import (FitStats, NotImplementedInPort, _chkpd, _expand1, _getsubset, _is_intercept, _level,
                      _lm_coef_na, _make_unique, _model_matrix, _set_btt, _to_matrix)

_EPS = np.finfo(float).eps


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------

def _isna_arr(a):
    a = np.asarray(a)
    if a.dtype.kind in "fc":
        return np.isnan(a)
    if a.dtype.kind in "iub":
        return np.zeros(a.shape, dtype=bool)
    return np.array([(v is None) or (isinstance(v, float) and math.isnan(v)) for v in a.ravel()],
                    dtype=bool).reshape(a.shape)


def _lab(v):
    if isinstance(v, (float, np.floating)) and float(v).is_integer():
        return str(int(v))
    if isinstance(v, (np.integer,)):
        return str(int(v))
    return str(v)


def _factor(values):
    """R: factor(x) -> (integer codes 0..n-1, labels); levels sorted (numeric or lexical)."""
    a = np.asarray(values)
    if a.dtype.kind in "iufb":
        u, codes = np.unique(a, return_inverse=True)
        return codes.astype(int), [_lab(x) for x in u]
    raw = list(a.ravel())
    try:
        lv = sorted(set(raw))
    except TypeError:
        lv = sorted(set(raw), key=str)
    pos = {v: i for i, v in enumerate(lv)}
    return np.array([pos[v] for v in raw], dtype=int), [_lab(v) for v in lv]


def _refactor(codes):
    """Drop unused levels, keep order of the remaining ones (R: factor(<factor>))."""
    u, inv = np.unique(codes, return_inverse=True)
    return inv.astype(int), u


def _indicator(codes, n):
    Z = np.zeros((len(codes), n))
    Z[np.arange(len(codes)), codes] = 1.0
    return Z


def _getdata(name, data):
    if data is None:
        raise ValueError("Cannot find variable '%s' (no 'data' specified)." % name)
    try:
        return data[name]
    except (KeyError, IndexError, TypeError):
        raise ValueError("Cannot find variable '%s' in the data." % name)


def _resolve_var(token, data):
    """A variable in a 'random' formula: a column name or factor(<name>)."""
    token = token.strip()
    m = re.fullmatch(r"factor\(([A-Za-z_.][A-Za-z0-9_.]*)\)", token)
    name = m.group(1) if m else token
    if not re.fullmatch(r"[A-Za-z_.][A-Za-z0-9_.]*", name):
        raise NotImplementedInPort("Term '%s' in 'random' is not a plain column name or factor(<name>)." % token)
    v = np.asarray(_getdata(name, data))
    return v


def _parse_random(random, data, k, structs):
    """Return (s_terms, g_terms, formulas): s_terms = list of (names, codes, na) for '~ 1 | ...'
    terms (one entry per level of a slash); g_terms = list of dicts for '~ inner | outer' terms
    (inner variables as a list of columns, outer column, kind).  ``structs`` (length 2, modified
    in place: GEN becomes GDIAG for '~ ... || outer')."""
    if isinstance(random, str):
        random = [random]
    random = list(random)
    s_terms, g_terms, formulas = [], [], []
    for f in random:
        if not isinstance(f, str):
            raise ValueError("All elements of 'random' must be formulas (strings like '~ 1 | study').")
        t = f.replace(" ", "")
        if "|" not in t:
            raise ValueError("All formulas in 'random' must contain a grouping variable after the | symbol.")
        if "$" in t:
            raise ValueError("Cannot use '$' notation in formulas in the 'random' argument (use the 'data' argument instead).")
        if ":" in t:
            raise ValueError("Cannot use ':' notation in formulas in the 'random' argument (use 'interaction()' instead).")
        if "%in%" in t:
            raise ValueError("Cannot use '%in%' notation in formulas in the 'random' argument (use 'interaction()' instead).")
        has_dbl = "||" in t
        t = t.replace("||", "|").lstrip("~")
        inner, outer = t.split("|", 1)
        if inner == "1":
            vars_ = [v for v in outer.split("/")]
            cols = [_resolve_var(v, data) for v in vars_]
            for c in cols:
                if len(c) != k:
                    raise ValueError("Length of the variables specified via the 'random' argument does not match the length of the data.")
            # prefixes a, a/b, a/b/c (R: interaction(..., lex.order=TRUE)), each its own sigma^2
            fac = [_factor(c) for c in cols]
            codes_list = [f_[0] for f_ in fac]
            names = []
            for p in range(1, len(vars_) + 1):
                names.append("/".join(vars_[:p]))
            s_terms.append((names, codes_list, [_isna_arr(c) for c in cols], [f_[1] for f_ in fac]))
        else:
            if "/" in outer or "/" in inner:
                raise ValueError("Cannot use '~ inner | outer1/outer2' type terms in the 'random' argument.")
            io = len(g_terms)
            if io >= 2:
                raise ValueError("Only up to two '~ inner | outer' formulas allowed in the 'random' argument.")
            st = structs[io]
            if st in ("GEN", "GDIAG"):
                # R: expand the inner formula with model.matrix() and recombine with the outer variable
                X, nms, _ = _to_matrix("~" + inner, data, k)
                nms = ["intrcpt" if _is_intercept(X[:, j]) else n for j, n in enumerate(nms)]
                inner_cols, inner_names = [X[:, j] for j in range(X.shape[1])], nms
                if has_dbl:
                    structs[io] = "GDIAG"
                st = structs[io]
                kind = "gen"
            else:
                inner_names = inner.split("+")
                inner_cols = [_resolve_var(v, data) for v in inner_names]
                kind = "sp" if st in _mo._SP else "factor"
            co = _resolve_var(outer, data)
            if len(co) != k or any(len(c) != k for c in inner_cols):
                raise ValueError("Length of the variables specified via the 'random' argument does not match the length of the data.")
            g_terms.append(dict(formula=f, inner_names=list(inner_names), inner_cols=inner_cols, outer_name=outer,
                                outer_raw=co, kind=kind))
        formulas.append(f)
    return s_terms, g_terms


def _is_sym(a):
    d = np.abs(a - a.T)
    sc = np.mean(np.abs(a))
    return bool(np.mean(d) <= 100 * _EPS * (sc if sc > 0 else 1.0))


def _prep_R(R, s_names, s_labels):
    """R: the checks on the 'R' argument.  Returns (list of (matrix, names) or None per
    '~ 1 | id' term, Rfix)."""
    if not isinstance(R, dict) or any(str(n) == "" for n in R.keys()):
        raise ValueError("Argument 'R' must be a *named* list.")
    R = {str(n): v for n, v in R.items() if v is not None}
    out, Rfix = [], []
    for nm, labs in zip(s_names, s_labels):
        v = R.get(nm)
        if v is None:
            out.append(None)
            Rfix.append(False)
            continue
        if isinstance(v, tuple) and len(v) == 2 and not np.isscalar(v[0]):
            M, dn = np.asarray(v[0], dtype=float), [str(x) for x in v[1]]
        else:
            M, dn = np.atleast_2d(np.asarray(v, dtype=float)), None
        if M.ndim != 2 or M.shape[0] != M.shape[1]:
            raise ValueError("Elements of 'R' must be square matrices.")
        if not _is_sym(M):
            raise ValueError("Elements of 'R' must be symmetric matrices.")
        M = (M + M.T) / 2
        if dn is None:
            if len(labs) != M.shape[0]:
                raise ValueError("Elements of 'R' must have dimension names.")
            dn = list(labs)
        keep = [i for i, n in enumerate(dn) if n not in dn[:i]]
        M, dn = M[np.ix_(keep, keep)], [dn[i] for i in keep]
        if np.isnan(M).any():
            raise ValueError("No missing values allowed in matrices specified via 'R'.")
        if any(l_ not in dn for l_ in labs):
            raise ValueError("There are levels in '%s' for which there are no matching rows/columns in the corresponding 'R' matrix." % nm)
        if any(n not in labs for n in dn):
            warnings.warn("There are rows/columns in the 'R' matrix for '%s' for which there are no data." % nm)
        out.append((M, dn))
        Rfix.append(True)
    return out, Rfix


def _bldiag(mats):
    return _sla.block_diag(*[np.atleast_2d(np.asarray(m, dtype=float)) for m in mats])


# ---------------------------------------------------------------------------
# result class
# ---------------------------------------------------------------------------

class RmaMv:
    """Fitted model of class c("rma.mv", "rma"); attribute names follow R ('.' -> '_')."""

    def __getitem__(self, key):
        return getattr(self, key.replace(".", "_"))

    def __contains__(self, key):
        return hasattr(self, key.replace(".", "_"))

    def __repr__(self):
        return "<RmaMv method=%s k=%d p=%d sigma2=%s tau2=%s beta=%s>" % (
            self.method, self.k, self.p, np.array2string(np.atleast_1d(self.sigma2), precision=4),
            np.array2string(np.atleast_1d(self.tau2), precision=4), np.array2string(self.beta, precision=4))

    def logLik(self, REML=None):
        reml = (self.method == "REML") if REML is None else bool(REML)
        return self.fit_stats["REML" if reml else "ML"]["ll"]

    def predict(self, *a, **kw):
        return predict_rma_mv(self, *a, **kw)

    def coef(self):
        return self.beta

    def vcov(self):
        return self.vb


class RobustRmaMv(RmaMv):
    """c("robust.rma", "rma", "rma.mv")."""


# ---------------------------------------------------------------------------
# the model function
# ---------------------------------------------------------------------------

_CON_DEFAULTS = {"verbose": False, "optimizer": "nlminb", "optmethod": "BFGS", "REMLf": True, "evtol": 1e-07,
                 "nearpd": False, "hesstol": _EPS ** 0.5, "check.k.gtr.1": True, "mfmaxit": np.inf,
                 "sigma2.init": None, "tau2.init": None, "rho.init": None, "gamma2.init": None, "phi.init": None,
                 "cholesky": None, "hesspack": "numDeriv", "hessianCtrl": None, "parallel": None, "cl": None, "ncpus": 1}


def _process_term(tidx, term, struct, tau2, rho, subset_idx, k_sub, isG, tau2_name):
    """R: .process.G.aftersub for one '~ inner | outer' term (data handling part)."""
    kind = term["kind"]
    if struct not in _mo._STRUCTS:
        raise NotImplementedInPort("struct='%s' is not ported (supported: %s)." % (struct, ", ".join(_mo._STRUCTS)))
    if kind == "factor" and len(term["inner_cols"]) != 1:
        raise ValueError("Only a single inner variable allowed for an '~ inner | outer' term when 'struct=\"%s\"'." % struct)
    inner_cols = [_getsubset(np.asarray(c), subset_idx) for c in term["inner_cols"]]
    outer_raw = _getsubset(np.asarray(term["outer_raw"]), subset_idx)
    if any(_isna_arr(c).any() for c in inner_cols) or _isna_arr(outer_raw).any():
        raise ValueError("No NAs allowed in variables specified via the 'random' argument.")
    g_values = None
    if struct == "CAR":
        if np.asarray(inner_cols[0]).dtype.kind not in "iuf":
            raise ValueError("Inner variable in '~ inner | outer' term must be numeric for 'struct=\"CAR\"'.")
        g_values = np.unique(np.round(np.asarray(inner_cols[0], dtype=float), 8))
    return dict(formula=term["formula"], names=list(term["inner_names"]) + [term["outer_name"]], inner_cols=inner_cols,
                inner_raw=inner_cols[0], outer_raw=outer_raw, g_values=g_values, struct=struct, kind=kind)


def _row_keys(cols):
    """One hashable key per row of the inner variables (R: paste(row, collapse=' + '))."""
    cols = [np.asarray(c) for c in cols]
    out = []
    for i in range(len(cols[0])):
        out.append(tuple(_lab(c[i]) if c.dtype.kind in "iufb" else str(c[i]) for c in cols))
    return out


def _dist_matrix(distspec, info, Cmat_cols, names):
    """R: the distance matrix part of .process.G.afterrmna for the SP structures."""
    if isinstance(distspec, tuple) and len(distspec) == 2 and not isinstance(distspec[0], str):
        D, dn = np.asarray(distspec[0], dtype=float), [str(v) for v in distspec[1]]
    elif isinstance(distspec, np.ndarray):
        D, dn = np.asarray(distspec, dtype=float), None
    else:
        D = dn = None
    if D is not None:
        if np.isnan(D).any():
            raise ValueError("No missing values allowed in matrices specified via 'dist'.")
        if D.ndim != 2 or D.shape[0] != D.shape[1]:
            raise ValueError("Distance matrices specified via 'dist' must be square matrices.")
        if not np.allclose(D, D.T, rtol=1.5e-8, atol=0):
            raise ValueError("Distance matrices specified via 'dist' must be symmetric matrices.")
        keys = [t[0] for t in _row_keys([info["inner_cols"][0]])]
        if dn is None:  # dimension names = the sorted levels of the inner variable
            dn = _factor(info["inner_cols"][0])[1]
            if len(dn) != D.shape[0]:
                raise ValueError("Cannot match the rows/columns of the 'dist' matrix to the levels of the inner variable (give the dimension names as a tuple (matrix, names)).")
        if len(set(dn)) != len(dn):
            raise ValueError("Distance matrices specified via 'dist' must have unique dimension names.")
        if any(kk not in dn for kk in keys):
            raise ValueError("There are levels in '%s' for which there are no matching rows/columns in the corresponding 'dist' matrix." % info["names"][0])
        pos = {n: i for i, n in enumerate(dn)}
        idx = np.array([pos[kk] for kk in keys])
        return D[np.ix_(idx, idx)]
    Cmat = []
    for c in Cmat_cols:
        c = np.asarray(c)
        if c.dtype.kind not in "iuf":
            raise NotImplementedInPort("Character/factor inner variables with the SP* structures are not ported (numeric coordinates only).")
        Cmat.append(c.astype(float))
    Cmat = np.column_stack(Cmat)
    if callable(distspec):
        return np.asarray(distspec(Cmat), dtype=float)
    diff = np.abs(Cmat[:, None, :] - Cmat[None, :, :])
    if distspec == "euclidean":
        return np.sqrt((diff ** 2).sum(axis=2))
    if distspec == "maximum":
        return diff.max(axis=2)
    if distspec == "manhattan":
        return diff.sum(axis=2)
    raise NotImplementedInPort("dist='%s' (great-circle distances need the 'sp' package) is not ported." % (distspec,))


def rma_mv(yi=None, V=None, W=None, mods=None, data=None, slab=None, subset=None, random=None, struct=None,
           intercept=True, method="REML", test="z", dfs="residual", level=95, btt=None, R=None, Rscale="cor",
           sigma2=None, tau2=None, rho=None, gamma2=None, phi=None, cvvc=False, sparse=False, verbose=False,
           control=None, digits=None, **ddd):
    """Fit a multilevel/multivariate meta-analytic model (R: rma.mv)."""
    if method not in ("FE", "EE", "CE", "ML", "REML"):
        raise ValueError("Unknown 'method' specified.")
    struct_given = struct is not None
    if struct is None:
        struct = "CS"
    structs = [struct, struct] if isinstance(struct, str) else list(struct)
    if len(structs) == 1:
        structs = structs * 2
    allowed = ("CS", "HCS", "UN", "AR", "HAR", "CAR", "ID", "DIAG", "SPEXP", "SPGAU", "SPLIN", "SPRAT", "SPSPH", "GEN", "GDIAG")
    if any(s not in allowed for s in structs):
        raise ValueError("Unknown 'struct' specified.")
    for bad in ("optbeta", "beta", "vccon", "lambda1", "lambda2"):
        if ddd.get(bad) not in (None, False, 0):
            raise NotImplementedInPort("Argument '%s' is not ported." % bad)
    # R: Rscale (character, logical or integer)
    if isinstance(Rscale, str):
        cands = [c for c in ("none", "cor", "cor0", "cov0") if c == Rscale] or \
            [c for c in ("none", "cor", "cor0", "cov0") if c.startswith(Rscale)]
        if len(cands) != 1:
            raise ValueError("'arg' should be one of 'none', 'cor', 'cor0', 'cov0'")
        Rscale = cands[0]
    elif isinstance(Rscale, (bool, np.bool_)):
        Rscale = "cor" if Rscale else "none"
    else:
        Rscale = int(round(float(Rscale)))
        if Rscale > 3 or Rscale < 0:
            raise ValueError("Unknown 'Rscale' value specified.")
        Rscale = {0: "none", 1: "cor", 2: "cor0", 3: "cov0"}[Rscale]
    # R: 'dist' argument (one spec per '~ inner | outer' term)
    distspec = ddd.get("dist")
    if distspec is None:
        distspec = ["euclidean", "euclidean"]
    else:
        if isinstance(distspec, (np.ndarray, tuple)) or callable(distspec) or isinstance(distspec, str):
            distspec = [distspec]
        distspec = list(distspec)
        if len(distspec) == 1:
            distspec = distspec * 2
        methods_ = ("euclidean", "maximum", "manhattan", "gcd")
        for j in range(len(distspec)):
            if isinstance(distspec[j], str):
                m_ = [x for x in methods_ if x.startswith(distspec[j])]
                if len(m_) != 1:
                    raise ValueError("Argument 'dist' must be one of 'euclidean', 'maximum', 'manhattan', or 'gcd'.")
                distspec[j] = m_[0]
    control = dict(control or {})
    test = test.lower()
    if ddd.get("tdist") is False:
        test = "z"
    if ddd.get("tdist") is True:
        test = "t"
    if test not in ("z", "t", "knha", "hksj", "adhoc"):
        raise ValueError("Unknown option specified for the 'test' argument.")
    if test == "hksj":
        test = "knha"
    if isinstance(dfs, str):
        if dfs not in ("residual", "contain"):
            raise ValueError("Unknown option for 'dfs'.")
    if test == "z" and (not isinstance(dfs, str) or dfs == "contain"):
        test = "t"

    # control (R: defaults replaced by user values via pmatch(); everything else is optimiser control)
    con = dict(_CON_DEFAULTS)
    for key, val in control.items():
        if key in con:
            con[key] = val
    optcontrol = {kk: vv for kk, vv in control.items() if kk not in _CON_DEFAULTS}
    _optimizers = ("optim", "nlminb", "uobyqa", "newuoa", "bobyqa", "nloptr", "nlm", "hjk", "nmk", "mads", "ucminf", "lbfgsb3c",
                   "subplex", "BBoptim", "optimParallel", "Nelder-Mead", "BFGS", "CG", "L-BFGS-B", "SANN", "Brent", "Rcgmin", "Rvmmin")
    _o = [x for x in _optimizers if x == con["optimizer"]] or [x for x in _optimizers if x.startswith(str(con["optimizer"]))]
    if len(_o) != 1:
        raise ValueError("'arg' should be one of %s" % ", ".join("'%s'" % x for x in _optimizers))
    con["optimizer"] = _o[0]
    _om = [x for x in ("Nelder-Mead", "BFGS", "CG", "L-BFGS-B", "SANN", "Brent") if x.startswith(str(con["optmethod"]))]
    if len(_om) != 1:
        raise ValueError("'arg' should be one of 'Nelder-Mead', 'BFGS', 'CG', 'L-BFGS-B', 'SANN', 'Brent'")
    con["optmethod"] = _om[0]

    # ---- yi / V / W / mods ------------------------------------------------
    formula_yi = None
    formula_mods = None
    if isinstance(yi, str) and "~" in yi:
        formula_yi = yi
        lhs, rhs = yi.split("~", 1)
        yi = np.asarray(_getdata(lhs.strip(), data), dtype=float)
        mods = "~" + rhs
        intercept = False
    elif isinstance(yi, str):
        yi = _getdata(yi, data)
    if hasattr(yi, "yi") and not isinstance(yi, np.ndarray):  # Escalc-like
        yi = yi.yi
    yi = np.asarray(yi, dtype=float).ravel()
    k = len(yi)
    k_all = k
    if V is None:
        raise ValueError("Must specify the 'V' argument.")
    if isinstance(V, str):
        V = _getdata(V, data)
    if isinstance(V, (list, tuple)) and len(V) and all(isinstance(m, np.ndarray) and m.ndim == 2 for m in V):
        if any(m.shape[0] != m.shape[1] for m in V):
            raise ValueError("All list elements in 'V' must be square matrices.")
        V = _bldiag(V)
    V = np.asarray(V, dtype=float)
    V0 = bool(V.ndim <= 1 and np.all(V == 0))
    if V.ndim == 0 or V.ndim == 1 or V.shape[0] == 1 or V.shape[1] == 1:
        vv = V.ravel()
        if len(vv) == 1:
            vv = np.repeat(vv, k)
        V = np.diag(vv)
    if V.shape[0] != V.shape[1]:
        raise ValueError("'V' must be a square matrix.")
    if not V0 and not np.allclose(V, V.T, rtol=1e-12, atol=1e-14, equal_nan=True):
        raise ValueError("'V' must be a symmetric matrix.")
    if V.shape[0] != k:
        raise ValueError("Length of 'yi' (%d) and the length/dimensions of 'V' (%d) are not the same." % (k, V.shape[0]))
    A = None
    if W is not None:
        if isinstance(W, str):
            W = _getdata(W, data)
        W = np.asarray(W, dtype=float)
        if W.ndim <= 1 or W.shape[0] == 1 or W.shape[1] == 1:
            ww = W.ravel()
            if len(ww) == 1:
                ww = np.repeat(ww, k)
            A = np.diag(ww)
        else:
            A = W
        if A.shape != (k, k):
            raise ValueError("Length of 'yi' (%d) and length/dimensions of 'W' (%d) are not the same." % (k, A.shape[0]))
        if not np.allclose(A, A.T, equal_nan=True):
            raise ValueError("'W' must be a symmetric matrix.")
    ni = None

    # ---- model matrix -----------------------------------------------------
    if mods is not None and not isinstance(mods, str) and isinstance(mods, (list, tuple)) and len(mods) and \
            isinstance(mods[0], str):
        raise ValueError("The model matrix contains character variables.")
    X0 = None
    mods_names = None
    if mods is not None:
        if isinstance(mods, str):
            formula_mods = mods
            s = mods.strip()
            if s.replace(" ", "") == "~1":
                X0, mods_names = np.ones((k, 1)), ["intrcpt"]
                intercept = False
            else:
                X0, mods_names, _ = _to_matrix(mods, data, k)
                intercept = False
        else:
            X0, mods_names, _ = _to_matrix(mods, data, k)
        if X0.shape[0] != k:
            raise ValueError("Number of rows in the model matrix (%d) does not match the length of the outcome vector (%d)." % (X0.shape[0], k))

    # ---- random terms -----------------------------------------------------
    withS = withG = withH = False
    s_terms, g_terms = [], []
    if method not in ("FE", "EE", "CE") and random is not None:
        s_terms, g_terms = _parse_random(random, data, k, structs)
    if not g_terms and struct_given:
        warnings.warn("Model does not contain an '~ inner | outer' term, so 'struct' argument is disregaded.")
    if method in ("FE", "EE", "CE") and random is not None:
        warnings.warn("The 'random' argument is disregaded when method=\"%s\"." % method)
    ids = np.arange(k)
    subset_idx = None
    if subset is not None:
        sb = np.asarray(subset)
        if sb.dtype == bool:
            if len(sb) != k:
                raise ValueError("Length of the 'subset' argument does not match the size of the data.")
            subset_idx = np.where(sb)[0]
        else:
            subset_idx = sb.astype(int)
        yi = yi[subset_idx]
        V = V[np.ix_(subset_idx, subset_idx)]
        if A is not None:
            A = A[np.ix_(subset_idx, subset_idx)]
        if X0 is not None:
            X0 = X0[subset_idx]
        ids = ids[subset_idx]
        k = len(yi)
    # slab
    if slab is None:
        slab_arr = np.arange(1, k + 1)
    else:
        slab_arr = np.asarray(slab)
        if subset_idx is not None and len(slab_arr) == k_all:
            slab_arr = slab_arr[subset_idx]
        if len(slab_arr) != k:
            raise ValueError("Length of the 'slab' argument does not correspond to the size of the dataset.")

    # S terms: codes after subsetting
    s_codes, s_names, s_na, s_labels = [], [], [], []
    for names, codes_list, nas, labs_list in s_terms:
        for nm, codes_full, p in zip(names, [None] * len(names), range(len(names))):
            # build interaction code of the first p+1 variables (lex order, drop unused)
            cl = [_getsubset(c, subset_idx) for c in codes_list[:p + 1]]
            na = np.zeros(k, dtype=bool)
            for z in nas[:p + 1]:
                na |= _getsubset(z, subset_idx)
            if na.any():
                raise ValueError("No NAs allowed in variables specified in the 'random' argument.")
            if p == 0:
                comb = cl[0]
                lv = np.unique(comb)
                labs = [labs_list[0][i] for i in lv]  # labels of the levels present (code order)
                comb = np.searchsorted(lv, comb)
            else:
                tup = list(zip(*[c.tolist() for c in cl]))
                uniq = sorted(set(tup))
                pos = {t: i for i, t in enumerate(uniq)}
                comb = np.array([pos[t] for t in tup], dtype=int)
                labs = ["/".join(labs_list[j][t[j]] for j in range(p + 1)) for t in uniq]
            s_codes.append(comb)
            s_names.append(nm)
            s_labels.append(labs)
    withS = len(s_codes) > 0
    sigma2s = len(s_codes) if withS else 1
    s_levels_f = [list(labs) for labs in s_labels]   # R: s.levels.f / s.nlevels.f (copied before NA removal)
    s_nlevels_f = [len(labs) for labs in s_levels_f]
    if withS:
        sigma2_arg = np.full(sigma2s, np.nan) if sigma2 is None else _expand1(sigma2, sigma2s)
        if len(sigma2_arg) != sigma2s:
            raise ValueError("Length of the 'sigma2' argument (%d) does not match the actual number of variance components (%d)." % (len(sigma2_arg), sigma2s))
        if np.any(sigma2_arg[~np.isnan(sigma2_arg)] < 0):
            raise ValueError("Specified value(s) of 'sigma2' must be non-negative.")
    else:
        sigma2_arg = np.array([0.0])

    # ---- R argument (R: checks on R, done after subsetting) ----------------
    withR = False
    Rfix = [False] * (sigma2s if withS else 1)
    R_in = [None] * (sigma2s if withS else 1)
    if R is not None and withS:
        R_in, Rfix = _prep_R(R, s_names, s_labels)
        withR = True
        if not any(Rfix):
            warnings.warn("Argument 'R' specified, but list name(s) not in 'random'.")
            withR = False
            R_in = [None] * sigma2s

    withG = len(g_terms) >= 1
    withH = len(g_terms) == 2
    G_info = H_info = None
    tau2s = rhos = gamma2s = phis = 1
    tau2_arg = rho_arg = gamma2_arg = phi_arg = None

    def _counts(struct_, nlev, npar_inner=None):
        if struct_ in ("CS", "ID", "AR", "CAR") or struct_ in _mo._SP:
            return 1, 1
        if struct_ in ("HCS", "DIAG", "HAR"):
            return nlev, 1
        if struct_ == "GEN":
            return npar_inner, (npar_inner * (npar_inner - 1) // 2 if npar_inner > 1 else 1)
        if struct_ == "GDIAG":
            return npar_inner, 1
        return nlev, (nlev * (nlev - 1) // 2 if nlev > 1 else 1)  # UN

    def _setup_term(idx, isG):
        term = g_terms[idx]
        st = structs[idx]
        info = _process_term(idx, term, st, None, None, subset_idx, k, isG, "tau2" if isG else "gamma2")
        ocodes, olabs = _factor(info["outer_raw"])
        if info["kind"] == "factor":
            icodes, ilabs = _factor(info["inner_raw"])
            info.update(inner_codes=icodes, inner_levels_f=ilabs)
        else:
            # SP*/GEN/GDIAG: the 'levels' of the inner term are the distinct rows of the inner variables
            keys = _row_keys(info["inner_cols"])
            uk = sorted(set(keys))
            pos = {t: i for i, t in enumerate(uk)}
            icodes = np.array([pos[t] for t in keys], dtype=int)
            ilabs = [" + ".join(t) for t in uk]
            info.update(inner_codes=icodes, inner_levels_f=ilabs)
        info.update(outer_codes=ocodes, outer_levels_f=olabs, nlev_f=(len(ilabs), len(olabs)))
        a, b = _counts(st, len(ilabs), len(info["inner_cols"]))
        info["vs"], info["rs"] = a, b
        v_arg, r_arg = (tau2, rho) if isG else (gamma2, phi)
        v_arg = np.full(a, np.nan) if v_arg is None else _expand1(v_arg, a)
        r_arg = np.full(b, np.nan) if r_arg is None else _expand1(r_arg, b)
        nm_v, nm_r = ("tau2", "rho") if isG else ("gamma2", "phi")
        if len(v_arg) != a:
            raise ValueError("Length of the %s argument (%d) does not match the actual number of variance components (%d)." % (nm_v, len(v_arg), a))
        if len(r_arg) != b:
            raise ValueError("Length of the %s argument (%d) does not match the actual number of correlations (%d)." % (nm_r, len(r_arg), b))
        if np.any(v_arg[~np.isnan(v_arg)] < 0):
            raise ValueError("Specified value(s) of %s must be >= 0." % nm_v)
        rr = r_arg[~np.isnan(r_arg)]
        if st == "CAR" and np.any((rr > 1) | (rr < 0)):
            raise ValueError("Specified value(s) of %s must be in [0,1]." % nm_r)
        if st in _mo._SP and np.any(rr < 0):
            raise ValueError("Specified value(s) of %s must be >= 0." % nm_r)
        if st != "CAR" and st not in _mo._SP and np.any(np.abs(rr) > 1):
            raise ValueError("Specified value(s) of %s must be in [-1,1]." % nm_r)
        info["v_arg"], info["r_arg"] = v_arg, r_arg
        return info

    if withG:
        G_info = _setup_term(0, True)
        tau2s, rhos = G_info["vs"], G_info["rs"]
    if withH:
        H_info = _setup_term(1, False)
        gamma2s, phis = H_info["vs"], H_info["rs"]

    # ---- NA handling ------------------------------------------------------
    has_na = np.isnan(yi)
    if X0 is not None:
        has_na |= np.isnan(X0).any(axis=1)
    if not V0:
        dg = ~np.isnan(np.diag(V))
        nn = dg.copy()
        for i in np.where(dg)[0]:
            nn[i] = not np.isnan(V[i, dg]).any()
        has_na |= ~nn
    if A is not None:
        has_na |= np.isnan(A).any(axis=1)
    not_na = ~has_na
    yi_f, V_f, X0_f, A_f = yi, V, X0, A
    k_f = k
    if has_na.any():
        yi = yi[not_na]
        V = V[np.ix_(not_na, not_na)]
        if A is not None:
            A = A[np.ix_(not_na, not_na)]
        if X0 is not None:
            X0 = X0[not_na]
        s_codes = [c[not_na] for c in s_codes]
        warnings.warn("%d row%s with NAs omitted from model fitting." % (int(has_na.sum()), "s" if has_na.sum() > 1 else ""))
        k = len(yi)
    if k <= 1:
        raise ValueError("Processing terminated since k <= 1.")
    vi = np.diag(V).copy()
    allvipos = True
    if np.any(vi <= 0):
        allvipos = False
        if not V0:
            warnings.warn("There are outcomes with non-positive sampling variances.")
        neg = vi < 0
        if neg.any():
            V[neg, :] = 0
            V[:, neg] = 0
            vi[neg] = 0
            warnings.warn("Negative sampling variances constrained to 0.")
    if not V0 and not _chkpd(V):
        warnings.warn("'V' appears to be not positive definite.")
    with np.errstate(divide="ignore", invalid="ignore"):
        vimaxmin = vi.max() / vi.min()
    if np.isfinite(vimaxmin) and vimaxmin >= 1e7:
        warnings.warn("Ratio of largest to smallest sampling variance extremely large. May not be able to obtain stable results.")

    # ---- X --------------------------------------------------------------
    if X0 is None and not intercept:
        warnings.warn("Must either include an intercept and/or moderators in the model.\nCoerced an intercept into the model.")
        intercept = True
    if intercept:
        X = np.column_stack([np.ones(k)] + ([X0] if X0 is not None else []))
        X_f = np.column_stack([np.ones(k_f)] + ([X0_f] if X0_f is not None else []))
        xnames = ["intrcpt"] + (list(mods_names) if mods_names else [])
    else:
        X, X_f, xnames = X0, X0_f, list(mods_names)
    coef_na = _lm_coef_na(X)
    if coef_na.any():
        warnings.warn("Redundant predictors dropped from the model.")
        X = X[:, ~coef_na]
        X_f = X_f[:, ~coef_na]
        xnames = [n for n, c in zip(xnames, coef_na) if not c]
    is_int = np.array([_is_intercept(X[:, j]) for j in range(X.shape[1])])
    if is_int.any():
        int_incl = True
        keep = np.where(~is_int)[0]
        X = np.column_stack([np.ones(k), X[:, keep]])
        X_f = np.column_stack([np.ones(k_f), X_f[:, keep]])
        xnames = ["intrcpt"] + [xnames[j] for j in keep]
        intercept = True
    else:
        int_incl = False
    if not _chkpd(X.T @ X, tol=con["evtol"]):
        raise ValueError("Model matrix not of full rank. Cannot fit model.")
    p = X.shape[1]
    xnames = _make_unique(xnames)
    int_only = (p == 1) and _is_intercept(X[:, 0])
    btt_ = _set_btt(btt, p, int_incl, xnames)
    m = len(btt_)

    # ---- S terms after NA removal ------------------------------------------
    D_S, Z_S, s_nlevels, s_levels = [], [], [], []
    mf_s = []
    if withS:
        recoded, s_levels = [], []
        for c, labs in zip(s_codes, s_labels):
            cc, u = _refactor(c)
            recoded.append(cc)
            s_levels.append([labs[i] for i in u])
        s_codes = recoded
        s_nlevels = [int(c.max()) + 1 for c in s_codes]
        if np.any(np.isnan(sigma2_arg) & (np.array(s_nlevels) == 1)) and con["check.k.gtr.1"]:
            sigma2_arg = np.where(np.isnan(sigma2_arg) & (np.array(s_nlevels) == 1), 0.0, sigma2_arg)
            warnings.warn("Single-level factor(s) found in 'random' argument. Corresponding 'sigma2' value(s) fixed to 0.")
        for c, nl in zip(s_codes, s_nlevels):
            Z = _indicator(c, nl)
            Z_S.append(Z)
        # R matrices: reorder to the levels present, then rescale (R: Rscale)
        R_use = [None] * sigma2s
        if withR:
            for j in range(sigma2s):
                if not Rfix[j]:
                    continue
                M, dn = R_in[j]
                ii = [dn.index(l_) for l_ in s_levels[j]]
                M = M[np.ix_(ii, ii)]
                if Rscale in ("cor", "cor0"):
                    if np.any(np.diag(M) <= 0):
                        raise ValueError("Cannot use Rscale=\"cor\" or Rscale=\"cor0\" with non-positive values on the diagonal of an 'R' matrix.")
                    sd = np.sqrt(np.diag(M))
                    M = M / np.outer(sd, sd)
                    if np.any(np.abs(M) > 1):
                        warnings.warn("Some values are larger than +-1 in an 'R' matrix after cov2cor() (see 'Rscale' argument).")
                if Rscale == "cor0":
                    M = (M - M.min()) / (1 - M.min())
                if Rscale == "cov0":
                    M = M - M.min()
                R_use[j] = M
        for j, (Z, nl) in enumerate(zip(Z_S, s_nlevels)):
            if Rfix[j]:
                D_S.append(Z @ R_use[j] @ Z.T)
            else:
                D_S.append(Z @ Z.T)
        mf_s = s_codes

    # ---- G / H after NA removal (R: .process.G.afterrmna) -------------------
    def _after(info, isG):
        st = info["struct"]
        nlev_f = info["nlev_f"]
        icodes_f, ocodes_f = info["inner_codes"], info["outer_codes"]
        icodes = icodes_f[not_na] if has_na.any() else icodes_f
        ocodes = ocodes_f[not_na] if has_na.any() else ocodes_f
        kind = info["kind"]
        if kind == "factor":
            Z1 = _indicator(icodes_f, nlev_f[0])[not_na] if has_na.any() else _indicator(icodes_f, nlev_f[0])
        elif kind == "sp":
            Z1 = np.eye(k)
        else:  # GEN / GDIAG: the model matrix of the inner formula
            Zg = np.column_stack(info["inner_cols"])
            Z1 = Zg[not_na] if has_na.any() else Zg
        Z2 = _indicator(ocodes_f, nlev_f[1])[not_na] if has_na.any() else _indicator(ocodes_f, nlev_f[1])
        present_inner = np.unique(icodes)
        g_levels_r = np.ones(nlev_f[0], dtype=bool)
        g_levels_r[present_inner] = False
        nl_inner = len(present_inner)
        nl_outer = len(np.unique(ocodes))
        v_arg, r_arg = info["v_arg"].copy(), info["r_arg"].copy()
        nm_r = "rho" if isG else "phi"
        nm_v = "tau2" if isG else "gamma2"
        if np.any(g_levels_r) and st not in ("AR", "CAR") and kind == "factor":
            warnings.warn("One or more levels of inner factor (i.e., %s) removed due to NAs." %
                          ", ".join(np.array(info["inner_levels_f"])[g_levels_r]))
        if st in ("ID", "DIAG", "GDIAG"):
            r_arg = np.array([0.0])
        if nl_inner == 1 and kind != "factor":
            raise ValueError("Cannot fit model since inner term only has a single level.")
        if nl_inner == 1 and st in ("CS", "HCS", "AR", "HAR", "CAR") and np.isnan(r_arg[0]):
            r_arg = np.array([0.0])
            warnings.warn("Inner factor has only a single level, so fixed value of %s to 0." % nm_r)
        # k per level of the inner factor (number of outer groups in which the level occurs)
        tab = np.zeros((nlev_f[0], nlev_f[1]))
        np.add.at(tab, (icodes, ocodes), 1)
        if kind == "factor":
            g_levels_k = (tab > 0).sum(axis=1)
        else:  # SP*/GEN/GDIAG: number of rows per distinct inner value
            g_levels_k = tab.sum(axis=1).astype(int)
        if st in ("HCS", "UN", "DIAG", "HAR") and con["check.k.gtr.1"]:
            sel = np.isnan(v_arg) & (g_levels_k == 1)
            if sel.any():
                v_arg[sel] = 0.0
                warnings.warn("Inner factor has k=1 for one or more levels. Corresponding 'tau2' value(s) fixed to 0.")
        if nl_outer == len(icodes):
            if st in ("CS", "HCS", "AR", "HAR", "CAR") and np.isnan(r_arg[0]):
                r_arg = np.array([0.0])
                warnings.warn("Each level of the outer factor contains only a single level of the inner factor, so fixed value of %s to 0." % nm_r)
            if kind == "sp":
                raise ValueError("Cannot fit model since each level of the outer factor contains only a single level of the inner term.")
        comb = Z2.T @ Z1 if kind == "factor" else None
        g_levels_comb_k = None
        if kind != "factor":
            pass
        elif st in ("UN",):
            tot = np.zeros((nlev_f[0], nlev_f[0]))
            for row in comb:
                x = row > 0
                tot += np.outer(x, x)
            ri, ci = _mo.lower_tri_idx(nlev_f[0])
            g_levels_comb_k = tot[ri, ci] if nlev_f[0] > 1 else np.zeros(0, dtype=bool)
            if nlev_f[0] > 1:
                z = (g_levels_comb_k == 0) & np.isnan(r_arg)
                if z.any():
                    r_arg[z] = 0.0
                    warnings.warn("Some combinations of the levels of the inner factor never occurred. Corresponding %s value(s) fixed to 0." % nm_r)
            if nlev_f[0] == 1 and np.isnan(r_arg[0]):
                r_arg = np.array([0.0])
                warnings.warn("Inner factor has only a single level, so fixed value of %s to 0." % nm_r)
        elif st in ("CS", "HCS", "AR", "HAR", "CAR", "ID", "DIAG"):
            tot = np.zeros((nlev_f[0], nlev_f[0]))
            for row in comb:
                x = row > 0
                tot += np.outer(x, x)
            ri, ci = _mo.lower_tri_idx(nlev_f[0])
            g_levels_comb_k = tot[ri, ci] if nlev_f[0] > 1 else np.zeros(0, dtype=bool)
        # removed levels: fixed variance 0 (HCS, HAR, DIAG, UN) and correlations 0 (UN)
        if np.any(g_levels_r) and st in ("HCS", "HAR", "DIAG", "UN"):
            v_arg[g_levels_r] = 0.0
            warnings.warn("Fixed %s to 0 for removed level(s)." % nm_v)
        if np.any(g_levels_r) and st == "UN":
            ri, ci = _mo.lower_tri_idx(nlev_f[0])
            r_arg = np.where(g_levels_r[ri] | g_levels_r[ci], 0.0, r_arg)
        # bivariate special case
        if nlev_f[0] == 2:
            if st in ("CS", "AR", "CAR") and (not np.isnan(v_arg[0])) and v_arg[0] == 0:
                r_arg = np.array([0.0])
            if st in ("HCS", "UN", "HAR") and np.any(v_arg[:2] == 0):
                r_arg = np.array([0.0])
        Dmat, rho_init = None, None
        if kind == "sp":
            keep_cols = [np.asarray(c)[not_na] if has_na.any() else np.asarray(c) for c in info["inner_cols"]]
            ii = dict(info)
            ii["inner_cols"] = keep_cols
            Dmat = _dist_matrix(distspec[0 if isG else 1], ii, keep_cols, info["names"])
            rho_init = float(np.quantile(Dmat[np.tril_indices(Dmat.shape[0], -1)], 0.25))
        info.update(Z1=Z1, Z2=Z2, g_levels_r=g_levels_r, g_levels_k=g_levels_k, g_levels_comb_k=g_levels_comb_k,
                    v_fix=v_arg, r_fix=r_arg, nlev=(nl_inner, nl_outer), icodes=icodes, ocodes=ocodes,
                    Dmat=Dmat, rho_init=rho_init)
        return info

    if withG:
        _after(G_info, True)
    if withH:
        _after(H_info, False)

    # ---- initial values (R: total / (sigma2s + tau2s + gamma2s)) ------------------
    Y = yi
    total = None
    QE = np.nan
    if not V0:
        try:
            Lc = np.linalg.cholesky(V)
            Vi = np.linalg.inv(V)
            Vi = (Vi + Vi.T) / 2
            if not np.all(np.isfinite(Vi)):
                raise np.linalg.LinAlgError
            XtVi = X.T @ Vi
            try:
                beta_fe = np.linalg.solve(XtVi @ X, XtVi @ Y)
                with np.errstate(divide="ignore"):
                    total = max(0.001 * (sigma2s + tau2s + gamma2s),
                                float(np.var(Y - X @ beta_fe, ddof=1)) - 1.0 / float(np.mean(1.0 / np.diag(V))))
                r_ = Y - X @ beta_fe
                QE = float(r_ @ Vi @ r_)
            except np.linalg.LinAlgError:
                total = float(np.var(Y, ddof=1))
        except np.linalg.LinAlgError:
            total = None
    if total is None:
        beta0 = np.linalg.lstsq(X, Y, rcond=None)[0]
        res_ = Y - X @ beta0
        total = float(res_ @ res_ / (k - p)) if k > p else float(np.var(Y, ddof=1)) / 100
        if not np.isfinite(total):
            total = float(np.var(Y, ddof=1)) / 100
    denom = sigma2s + tau2s + gamma2s

    def _init(v, n, default):
        if v is None:
            return np.full(n, default)
        v = _expand1(v, n)
        return v

    sigma2_init = _init(con["sigma2.init"], sigma2s, total / denom)
    tau2_init = _init(con["tau2.init"], tau2s, total / denom)
    gamma2_init = _init(con["gamma2.init"], gamma2s, total / denom)
    rho_init = _init(con["rho.init"], rhos, 0.5 if not (withG and G_info["rho_init"] is not None) else G_info["rho_init"])
    phi_init = _init(con["phi.init"], phis, 0.5 if not (withH and H_info["rho_init"] is not None) else H_info["rho_init"])
    if withS and np.any(sigma2_init <= 0):
        raise ValueError("Value(s) of 'sigma2.init' must be > 0.")
    for nm_, ini_, on_, st_ in (("tau2.init", tau2_init, withG, structs[0]), ("gamma2.init", gamma2_init, withH, structs[1])):
        if on_ and np.any(ini_ <= 0):
            raise ValueError("Value(s) of '%s' must be > 0." % nm_)
    for nm_, ini_, on_, st_ in (("rho.init", rho_init, withG, structs[0]), ("phi.init", phi_init, withH, structs[1])):
        if not on_:
            continue
        if st_ == "CAR" and np.any((ini_ <= 0) | (ini_ >= 1)):
            raise ValueError("Value(s) of '%s' must be in (0,1)." % nm_)
        if st_ in _mo._SP and np.any(ini_ <= 0):
            raise ValueError("Value(s) of '%s' must be > 0." % nm_)
        if st_ != "CAR" and st_ not in _mo._SP and np.any((ini_ <= -1) | (ini_ >= 1)):
            raise ValueError("Value(s) of '%s' must be in (-1,1)." % nm_)
    chol_ok = ("UN", "GEN")
    chol_flag = [False, False]
    if con["cholesky"] is None:
        chol_flag = [structs[0] in chol_ok, structs[1] in chol_ok]
    else:
        chol_flag = list(np.atleast_1d(con["cholesky"]).astype(bool))
        if len(chol_flag) == 1:
            chol_flag = chol_flag * 2
        chol_flag = [chol_flag[0] and structs[0] in chol_ok, chol_flag[1] and structs[1] in chol_ok]
    if not withG:
        chol_flag[0] = False
    if not withH:
        chol_flag[1] = False

    def _init_pars(info, vinit, rinit, chol):
        st = info["struct"]
        if chol:
            Gm = _mo.con_vcov_UN(vinit, rinit)
            try:
                L = np.linalg.cholesky(Gm)
            except np.linalg.LinAlgError:
                raise ValueError("Cannot take Choleski decomposition of initial 'G' matrix.")
            n = len(vinit)
            vp = np.diag(L).copy()
            rp = L[_mo.lower_tri_idx(n)] if n > 1 else np.array([0.0])
            return vp, rp
        vp = np.log(vinit)
        if st == "CAR":
            rp = np.log(rinit / (1 - rinit))
        elif st in _mo._SP:
            rp = np.log(rinit)
        else:
            rp = np.arctanh(rinit)
        return vp, rp

    par_parts = []
    if withS:
        par_parts.append(np.log(sigma2_init))
    Gterm = Hterm = None
    if withG:
        vp, rp = _init_pars(G_info, tau2_init, rho_init, chol_flag[0])
        par_parts += [vp, rp]
        Gterm = _mo.Term(G_info["struct"], G_info["Z1"], G_info["Z2"], G_info["g_levels_r"], G_info["g_values"],
                         G_info["v_fix"], G_info["r_fix"], chol_flag[0], Dmat=G_info["Dmat"])
    if withH:
        vp, rp = _init_pars(H_info, gamma2_init, phi_init, chol_flag[1])
        par_parts += [vp, rp]
        Hterm = _mo.Term(H_info["struct"], H_info["Z1"], H_info["Z2"], H_info["g_levels_r"], H_info["g_values"],
                         H_info["v_fix"], H_info["r_fix"], chol_flag[1], Dmat=H_info["Dmat"])
    par0 = np.concatenate(par_parts) if par_parts else np.zeros(0)
    reml = method == "REML"
    lik = _mo.MVLik(Y, V, X, D_S if withS else None, sigma2_arg, Gterm, Hterm, reml, REMLf=con["REMLf"])

    # ---- fit ------------------------------------------------------------
    opt_info = dict(converged=True, gnorm=0.0, nfree=0)
    if method not in ("FE", "EE", "CE") and (withS or withG or withH):
        if lik.free.any():
            starts = []
            plateau_pos = []
            for T_, sl_ in ((Gterm, lik.g_r_sl), (Hterm, lik.h_r_sl)):
                if T_ is not None and T_.struct in _mo._SP and np.isnan(T_.r_arg[0]) and con["rho.init"] is None and con["phi.init"] is None:
                    plateau_pos += list(np.arange(len(par0))[sl_])
                    for fac in (0.1, 0.3, 3.0):
                        pp = par0.copy()
                        pp[sl_] = pp[sl_] + np.log(fac)
                        starts.append(pp)
            par, opt_info = lik.optimise(par0, optimizer=con["optimizer"], optmethod=con["optmethod"], optcontrol=optcontrol,
                                         extra_starts=starts, plateau_pos=(np.array(plateau_pos, dtype=int) if plateau_pos else None))
            if not opt_info["converged"] and con["optimizer"] == "nlminb":
                # R: stopifnot(opt.res$convergence == 0): the optimum sits on a kink (no vanishing gradient), nlminb stops
                raise ValueError("Optimizer (nlminb) did not achieve convergence (max |gradient| = %.2e)." % opt_info["gnorm"])
            if not opt_info["converged"]:
                warnings.warn("Optimizer (BFGS+Newton) did not reach a stationary point (max |gradient| = %.2e)." % opt_info["gnorm"])
        else:
            par = par0  # all fixed: nothing to optimise
        if p == k:
            pass  # saturated model: R fixes unestimated components to 0; not needed in the dense path
    else:
        par = par0
    fitres = lik.fit(par, A=A)
    beta = fitres["beta"]
    vb = fitres["vb"]
    parts = fitres["parts"]
    M = fitres["M"]
    llvals = fitres["llvals"]

    sigma2_est = parts["sigma2"] if withS else np.array([0.0])
    tau2_est = parts["tau2"] if withG else np.array([0.0])
    rho_est = parts["rho"] if withG else np.array([0.0])
    gamma2_est = parts["gamma2"] if withH else np.array([0.0])
    phi_est = parts["phi"] if withH else np.array([0.0])
    G_mat = parts.get("G")
    H_mat = parts.get("H")

    # ---- tests of the fixed effects ------------------------------------------
    mf_g = None if not withG else dict(inner=G_info["icodes"], outer=G_info["ocodes"])
    mf_h = None if not withH else dict(inner=H_info["icodes"], outer=H_info["ocodes"])
    if test in ("knha", "adhoc", "t"):
        ddf = _ddf_calc(dfs, X, k, p, mf_s, mf_g, mf_h)
    else:
        ddf = np.full(p, np.nan)
    s2w = 1.0
    if test in ("knha", "adhoc"):
        warnings.warn("Use of the Knapp and Hartung method for 'rma.mv()' models is experimental.")
        rr = Y - X @ beta
        RSS = float(rr @ np.linalg.inv(M) @ rr)
        s2w = 0.0 if RSS <= _EPS else RSS / (k - p)
    if test == "adhoc":
        s2w = max(s2w, 1.0)
    vb = s2w * vb
    bi = np.array(btt_) - 1
    try:
        Lq = np.linalg.cholesky(vb[np.ix_(bi, bi)])
        zq = np.linalg.solve(Lq, beta[bi])
        QM = float(zq @ zq)
    except np.linalg.LinAlgError:
        QM = np.nan
    se = np.sqrt(np.diag(vb))
    with np.errstate(divide="ignore", invalid="ignore"):
        zval = beta / se
    lvl = _level(level)
    if test in ("knha", "adhoc", "t"):
        QM = QM / m
        QMdf = (m, float(np.min(ddf[bi])))
        QMp = float(stats.f.sf(QM, QMdf[0], QMdf[1])) if QMdf[1] > 0 else np.nan
        pval = np.array([2 * stats.t.sf(abs(zval[j]), ddf[j]) if ddf[j] > 0 else np.nan for j in range(p)])
        crit = np.array([stats.t.isf(lvl / 2, ddf[j]) if ddf[j] > 0 else np.nan for j in range(p)])
    else:
        QMdf = (m, np.nan)
        QMp = float(stats.chi2.sf(QM, QMdf[0]))
        pval = 2 * stats.norm.sf(np.abs(zval))
        crit = stats.norm.isf(lvl / 2)
    ci_lb = beta - crit * se
    ci_ub = beta + crit * se

    QEdf = k - p
    if QEdf > 0:
        QEp = float(stats.chi2.sf(QE, QEdf)) if np.isfinite(QE) else np.nan
    else:
        QE, QEp = 0.0, 1.0
    ll_QE = -0.5 * k * math.log(2 * math.pi) - 0.5 * np.linalg.slogdet(V)[1] if not V0 else np.nan

    # ---- Hessian of the variance components (R: cvvc) -------------------------
    hessian_, vvc = None, None
    if cvvc is True:
        cvvc = "varcor"
    if (method not in ("FE", "EE", "CE") and random is not None and isinstance(cvvc, str)
            and cvvc in ("varcor", "varcov", "transf")):
        sigma2_fx = (~np.isnan(sigma2_arg)) if withS else np.zeros(0, dtype=bool)
        any_fix = bool(sigma2_fx.any()) or any(bool((~np.isnan(T["v_fix"])).any() or (~np.isnan(T["r_fix"])).any())
                                                for T in (G_info, H_info) if T is not None)
        if cvvc == "varcov" and any_fix:
            warnings.warn("Cannot use cvvc='varcov' when one or more components are fixed. Setting cvvc='varcor'.")
            cvvc = "varcor"
        if cvvc == "varcov" and any(st_ not in ("UN", "GEN") for st_ in structs):
            warnings.warn("Cannot use cvvc='varcov' for the specified structure(s). Setting cvvc='varcor'.")
            cvvc = "varcor"
        if lik.npar == 0:
            pass
        else:
            if cvvc == "transf":
                xh = par
                cholh = (chol_flag[0], chol_flag[1])
            else:
                parts_h = [sigma2_est] if withS else []
                if withG:
                    parts_h += [tau2_est, (G_mat[_mo.lower_tri_idx(G_mat.shape[0])] if G_mat.shape[0] > 1 else np.zeros(0))
                                if cvvc == "varcov" else rho_est]
                if withH:
                    parts_h += [gamma2_est, (H_mat[_mo.lower_tri_idx(H_mat.shape[0])] if H_mat.shape[0] > 1 else np.zeros(0))
                                if cvvc == "varcov" else phi_est]
                xh = np.concatenate([np.atleast_1d(a_) for a_ in parts_h])
                cholh = (False, False)
            vtr, vcc = cvvc == "transf", cvvc == "varcov"
            try:
                with np.errstate(all="ignore"):
                    Hs = numderiv_hessian(lambda x_: lik.negll(x_, vctransf=vtr, vccov=vcc, chol=cholh), xh, r=8)
            except Exception:
                Hs = None
            if Hs is None or not np.all(np.isfinite(Hs)):
                warnings.warn("Error when trying to compute the Hessian.")
                hessian_ = np.nan
            else:
                if cvvc == "varcov" and withG:
                    def _pos(t):
                        pm = np.full((t, t), np.nan)
                        pm[np.diag_indices(t)] = np.arange(1, t + 1)
                        ri_, ci_ = _mo.lower_tri_idx(t)
                        if t > 1:
                            pm[ri_, ci_] = np.arange(t + 1, t * (t + 1) // 2 + 1)
                        ri2, ci2 = np.tril_indices(t)  # column-major lower triangle with the diagonal
                        o = np.lexsort((ri2, ci2))
                        return pm[ri2[o], ci2[o]].astype(int) - 1
                    posG = _pos(tau2s)
                    pos = np.concatenate([np.arange(sigma2s), sigma2s + posG]) if withS else posG
                    if withH:
                        pos = np.concatenate([pos, pos.max() + 1 + _pos(gamma2s)])
                    Hs = Hs[np.ix_(pos, pos)]
                hest = ~np.all(np.abs(Hs) <= con["hesstol"], axis=1)
                hessian_ = Hs[np.ix_(hest, hest)]
                try:
                    vvc = np.linalg.inv(hessian_)
                    np.linalg.cholesky(hessian_)
                    vvc = (vvc + vvc.T) / 2
                    if not np.all(np.isfinite(vvc)):
                        raise np.linalg.LinAlgError
                except np.linalg.LinAlgError:
                    warnings.warn("Error when trying to invert the Hessian.")
                    vvc = np.nan

    # ---- fit statistics ---------------------------------------------------
    p_est = p
    sigma2_fix = (~np.isnan(sigma2_arg)) if withS else np.zeros(0, dtype=bool)
    tau2_fix = (~np.isnan(G_info["v_fix"])) if withG else np.zeros(0, dtype=bool)
    rho_fix = (~np.isnan(G_info["r_fix"])) if withG else np.zeros(0, dtype=bool)
    gamma2_fix = (~np.isnan(H_info["v_fix"])) if withH else np.zeros(0, dtype=bool)
    phi_fix = (~np.isnan(H_info["r_fix"])) if withH else np.zeros(0, dtype=bool)
    parms = p_est + int((~sigma2_fix).sum()) + int((~tau2_fix).sum()) + int((~rho_fix).sum()) + \
        int((~gamma2_fix).sum()) + int((~phi_fix).sum())
    ll_ML, ll_REML = llvals
    dev_ML = -2 * (ll_ML - ll_QE) if allvipos else -2 * ll_ML
    AIC_ML = -2 * ll_ML + 2 * parms
    BIC_ML = -2 * ll_ML + parms * math.log(k)
    AICc_ML = -2 * ll_ML + 2 * parms * max(k, parms + 2) / (max(k, parms + 2) - parms - 1)
    dev_REML = -2 * ll_REML
    AIC_REML = -2 * ll_REML + 2 * parms
    BIC_REML = -2 * ll_REML + parms * math.log(k - p)
    AICc_REML = -2 * ll_REML + 2 * parms * max(k - p, parms + 2) / (max(k - p, parms + 2) - parms - 1)
    fit_stats = FitStats(ML=dict(ll=ll_ML, dev=dev_ML, AIC=AIC_ML, BIC=BIC_ML, AICc=AICc_ML),
                         REML=dict(ll=ll_REML, dev=dev_REML, AIC=AIC_REML, BIC=BIC_REML, AICc=AICc_REML))

    # ---- result ------------------------------------------------------------------
    res = RmaMv()
    res.b = res.beta = beta
    res.se, res.zval, res.pval, res.ci_lb, res.ci_ub, res.vb = se, zval, pval, ci_lb, ci_ub, vb
    res.sigma2, res.tau2, res.rho, res.gamma2, res.phi = sigma2_est, tau2_est, rho_est, gamma2_est, phi_est
    res.QE, res.QEdf, res.QEp, res.QM, res.QMdf, res.QMp = QE, QEdf, QEp, QM, QMdf, QMp
    res.k, res.k_f, res.k_eff, res.k_all, res.p, res.p_eff, res.parms = k, k_f, k, k_all, p, p, parms
    res.int_only, res.int_incl, res.intercept, res.allvipos, res.coef_na = int_only, int_incl, intercept, allvipos, coef_na
    res.yi, res.vi, res.V, res.W, res.X = yi, vi, V, A, X
    res.yi_f, res.V_f, res.X_f, res.W_f, res.ni = yi_f, V_f, X_f, A_f, ni
    res.vi_f, res.ni_f, res.digits = np.diag(V_f).copy(), ni, _get_digits(digits)   # R: vi.f, ni.f, digits (.set.digits: full named vector)
    res.s_levels = s_levels if withS else None                           # R: s.levels (levels present after NA removal)
    res.s_levels_f = s_levels_f if withS else None                      # R: s.levels.f (levels before NA removal)
    res.slab_null = slab is None                                         # R: slab.null
    res.M, res.G, res.H = M, G_mat, H_mat
    res.ids, res.not_na, res.subset, res.slab = ids, not_na, subset_idx, slab_arr
    res.measure, res.method, res.weighted, res.optbeta = "GEN", method, True, False
    res.opt_res = dict(par=par, **opt_info)
    res.test, res.dfs, res.ddf, res.s2w, res.btt, res.m = test, dfs, ddf, s2w, btt_, m
    res.level, res.control, res.verbose = lvl, control, verbose
    res.fit_stats = fit_stats
    res.vc_fix = dict(sigma2=sigma2_fix if withS else None, tau2=tau2_fix if withG else None,
                      rho=rho_fix if withG else None, gamma2=gamma2_fix if withH else None, phi=phi_fix if withH else None)
    res.withS, res.withG, res.withH, res.withR = withS, withG, withH, withR
    res.hessian, res.vvc, res.cvvc = hessian_, vvc, cvvc
    res.Rfix, res.R, res.Rscale = Rfix, ([None if rr is None else rr[0] for rr in R_in] if withR else None), Rscale
    res.sigma2s, res.tau2s, res.rhos, res.gamma2s, res.phis = sigma2s, tau2s, rhos, gamma2s, phis
    res.s_names = s_names if withS else None
    res.g_names = G_info["names"] if withG else None
    res.h_names = H_info["names"] if withH else None
    res.s_nlevels = np.array(s_nlevels) if withS else None
    res.s_nlevels_f = np.array(s_nlevels_f) if withS else None
    res.g_nlevels = np.array(G_info["nlev"]) if withG else None
    res.g_nlevels_f = np.array(G_info["nlev_f"]) if withG else None
    res.h_nlevels = np.array(H_info["nlev"]) if withH else None
    res.h_nlevels_f = np.array(H_info["nlev_f"]) if withH else None
    res.g_levels_f = [G_info["inner_levels_f"], G_info["outer_levels_f"]] if withG else None
    res.h_levels_f = [H_info["inner_levels_f"], H_info["outer_levels_f"]] if withH else None
    res.g_levels_k = G_info["g_levels_k"] if withG else None
    res.g_nlevels_k = res.g_levels_k
    res.g_levels_comb_k = G_info["g_levels_comb_k"] if withG else None
    res.h_levels_k = H_info["g_levels_k"] if withH else None
    res.h_levels_comb_k = H_info["g_levels_comb_k"] if withH else None
    res.struct = structs
    res.formulas = [g["formula"] for g in g_terms] + [None] * (2 - len(g_terms))
    res.random = random
    res.mf_s, res.mf_g, res.mf_h = mf_s, mf_g, mf_h
    res.mf_g_f = None if not withG else dict(inner=G_info["inner_codes"], outer=G_info["outer_codes"])
    res.mf_h_f = None if not withH else dict(inner=H_info["inner_codes"], outer=H_info["outer_codes"])
    res.Z_S = Z_S if withS else None
    res.Z_G1, res.Z_G2 = (G_info["Z1"], G_info["Z2"]) if withG else (None, None)
    res.Z_H1, res.Z_H2 = (H_info["Z1"], H_info["Z2"]) if withH else (None, None)
    res.formula_yi, res.formula_mods = formula_yi, formula_mods
    res.xnames = xnames
    res.data = data
    res.dist = ddd.get("dist")
    res.sparse = bool(sparse)
    res.optimizer = opt_info.get("engine", "none")
    return res


def _const_within(xj, codes):
    """R: all(apply(table(X[,j], f) > 0, 2, sum) == 1): xj takes one value within each level of f."""
    for c in np.unique(codes):
        if len(np.unique(xj[codes == c])) != 1:
            return False
    return True


def _ddf_calc(dfs, X, k, p, mf_s, mf_g, mf_h):
    """R: .ddf.calc(beta=TRUE)."""
    if not isinstance(dfs, str):
        ddf = _expand1(dfs, p)
        if len(ddf) != p:
            raise ValueError("Length of the 'dfs' argument (%d) does not match the number of model coefficient (%d)." % (len(ddf), p))
    elif dfs == "residual":
        ddf = np.full(p, float(k - p))
    else:  # contain
        s_cols = list(mf_s or [])
        g_cols = [mf_g["inner"], mf_g["outer"]] if mf_g is not None else []
        h_cols = [mf_h["inner"], mf_h["outer"]] if mf_h is not None else []
        s_ddf = np.full(p, float(k))
        g_ddf = np.full(p, float(k))
        h_ddf = np.full(p, float(k))
        for j in range(p):
            for cols, out in ((s_cols, s_ddf), (g_cols, g_ddf), (h_cols, h_ddf)):
                if not cols:
                    continue
                nl = np.array([len(np.unique(c)) for c in cols])
                lvl = np.array([_const_within(X[:, j], c) for c in cols])
                if lvl.any():
                    out[j] = nl[lvl].min()
        ddf = np.minimum(np.minimum(s_ddf, g_ddf), h_ddf) - p
    ddf = np.where(ddf < 1, 1.0, ddf)
    return np.asarray(ddf, dtype=float)


# ---------------------------------------------------------------------------
# predict (R: predict.rma for rma.mv objects)
# ---------------------------------------------------------------------------

class PredMv(dict):
    """List-like prediction result with attribute access (R: class 'list.rma')."""

    def __getattr__(self, name):
        try:
            return self[name.replace(".", "_")]
        except KeyError:
            raise AttributeError(name)


def predict_rma_mv(x, newmods=None, intercept=None, tau2_levels=None, gamma2_levels=None, hetvar=None,
                   addx=False, level=None, adjust=False, predtype="default", newvi=None, **kw):
    """Predicted average outcomes with CIs and prediction intervals (R: predict.rma, rma.mv branch)."""
    if x.int_only and newmods is not None:
        raise ValueError("Cannot specify new moderator values for models without moderators.")
    int_spec = intercept is not None
    if intercept is None:
        intercept = x.intercept
    lvl = x.level if level is None else _level(level)
    predtype = predtype.lower()
    spec_pi_ddf = None
    mt = re.fullmatch(r"t([0-9]+)", predtype)
    if mt:
        spec_pi_ddf = float(mt.group(1))
        predtype = "tdf"
    if predtype not in ("default", "simple", "riley", "t", "tdf"):
        raise ValueError("Unknown option specified for the 'predtype' argument.")
    if x.withG and any(s in ("GEN", "GDIAG") for s in x.struct):
        raise NotImplementedInPort("predict() for struct GEN/GDIAG is not ported.")

    def _levels_arr(v):
        return None if v is None else (list(v) if not np.isscalar(v) else [v])

    tau2_levels, gamma2_levels = _levels_arr(tau2_levels), _levels_arr(gamma2_levels)
    rnames = None
    if newmods is None:
        if x.int_only:
            if not x.withG:
                k_new, X_new = 1, np.ones((1, 1))
            elif x.withG and x.withH:
                if tau2_levels is None and gamma2_levels is None:
                    k_new = x.tau2s * x.gamma2s
                    X_new = np.ones((k_new, 1))
                    tau2_levels = [1] * k_new if x.tau2s == 1 else list(np.repeat(x.g_levels_f[0], x.gamma2s))
                    gamma2_levels = [1] * k_new if x.gamma2s == 1 else list(np.tile(x.h_levels_f[0], x.tau2s))
                elif (tau2_levels is None) != (gamma2_levels is None):
                    raise ValueError("Either specify both of 'tau2.levels' and 'gamma2.levels' or neither.")
                else:
                    if len(tau2_levels) != len(gamma2_levels):
                        raise ValueError("Length of 'tau2.levels' and 'gamma2.levels' are not the same.")
                    k_new = len(tau2_levels)
                    X_new = np.ones((k_new, 1))
            else:
                if tau2_levels is None:
                    k_new = x.tau2s
                    X_new = np.ones((k_new, 1))
                    tau2_levels = [1] * k_new if x.tau2s == 1 else list(x.g_levels_f[0])
                else:
                    k_new = len(tau2_levels)
                    X_new = np.ones((k_new, 1))
                gamma2_levels = [1] * k_new
        else:
            k_new, X_new = x.k_f, x.X_f
            if x.withG:
                tau2_levels = [x.g_levels_f[0][c] for c in x.mf_g_f["inner"]]
            if x.withH:
                gamma2_levels = [x.h_levels_f[0][c] for c in x.mf_h_f["inner"]]
    else:
        nm = np.asarray(newmods, dtype=float)
        singlemod = (nm.ndim <= 1 or nm.shape[1] == 1) and ((not x.int_incl and x.p == 1) or (x.int_incl and x.p == 2))
        if singlemod:
            nm = nm.ravel()
            k_new, X_new = len(nm), nm[:, None]
        else:
            if nm.ndim <= 1 or nm.shape[0] == 1:
                k_new, X_new = 1, np.atleast_2d(nm)
            else:
                k_new, X_new = nm.shape[0], nm
        if not (not singlemod and X_new.shape[1] == x.p):
            if x.int_incl:
                X_new = np.column_stack([np.full(X_new.shape[0], 1.0 if intercept else 0.0), X_new])
        elif int_spec:
            warnings.warn("Arguments 'intercept' ignored when 'newmods' includes 'p' columns.")
        if X_new.shape[1] != x.p:
            raise ValueError("Dimensions of 'newmods' (%d) do not the match dimensions of the model (%d)." % (X_new.shape[1], x.p))

    # tau2 / gamma2 levels (R: only needed when there are multiple tau^2 / gamma^2 values)
    def _fix_levels(levels, ns, levs_f, nlev_f, name):
        if ns > 1:
            if levels is not None:
                if all(isinstance(v, (int, np.integer, float, np.floating)) and not isinstance(v, bool) for v in levels):
                    levels = [int(round(v)) for v in levels]
                    if any(v < 1 or v > nlev_f for v in levels):
                        raise ValueError("Non-existing %s values specified via '%s' argument." % (name, name))
                else:
                    if any(v not in levs_f for v in levels):
                        raise ValueError("Non-existing levels specified via '%s' argument." % name)
                if len(levels) == 1:
                    levels = levels * k_new
                if len(levels) != k_new:
                    raise ValueError("Length of the '%s' argument (%d) does not match the number of predicted values (%d)." % (name, len(levels), k_new))
            return levels
        return [1] * k_new

    if x.withG:
        tau2_levels = _fix_levels(tau2_levels, x.tau2s, x.g_levels_f[0], x.g_nlevels_f[0], "tau2.levels")
    if x.withH:
        gamma2_levels = _fix_levels(gamma2_levels, x.gamma2s, x.h_levels_f[0], x.h_nlevels_f[0], "gamma2.levels")

    # confidence intervals
    ddf_x = np.atleast_1d(x.ddf)
    if len(ddf_x) == 1:
        ddf = np.repeat(ddf_x, k_new)
    else:
        ddf = np.array([np.min(ddf_x[X_new[j] != 0]) for j in range(k_new)], dtype=float)
    ddf = np.where(np.isnan(ddf), x.k - x.p, ddf)
    pred = X_new @ x.beta
    vpred = np.einsum("ij,jk,ik->i", X_new, x.vb, X_new)
    div = 2 * k_new if adjust else 2
    if x.test in ("knha", "adhoc", "t"):
        crit = np.array([stats.t.isf(lvl / div, ddf[j]) if ddf[j] > 0 else np.nan for j in range(k_new)])
        pi_dist = "t"
    else:
        crit = np.full(k_new, stats.norm.isf(lvl / div))
        pi_dist = "norm"
    vpred = np.where(vpred < 0, np.nan, vpred)
    se = np.sqrt(vpred)
    ci_lb, ci_ub = pred - crit * se, pred + crit * se

    # prediction intervals
    if predtype == "simple":
        crit = np.full(k_new, stats.norm.isf(lvl / div))
        vpred = np.zeros(k_new)
        pi_dist = "norm"
    pi_ddf = ddf
    if predtype in ("riley", "t", "tdf"):
        if predtype == "riley":
            pi_ddf = ddf - x.parms + x.p
        elif predtype == "t":
            pi_ddf = ddf
        else:
            pi_ddf = np.full(k_new, spec_pi_ddf)
        pi_ddf = np.where(pi_ddf < 1, 1.0, pi_ddf)
        crit = np.array([stats.t.isf(lvl / div, pi_ddf[j]) if pi_ddf[j] > 0 else np.nan for j in range(k_new)])
        pi_dist = "t"
    newvi_ = np.zeros(k_new) if newvi is None else _expand1(newvi, k_new)
    if len(newvi_) != k_new:
        raise ValueError("Length of the 'newvi' argument (%d) does not match the number of predicted values (%d)." % (len(newvi_), k_new))

    def _pick(vec, levels, levs_f):
        out = np.empty(k_new)
        for j in range(k_new):
            lv = levels[j]
            idx = lv - 1 if isinstance(lv, (int, np.integer)) else levs_f.index(lv)
            out[j] = vec[idx]
        return out

    pi_se = None
    if hetvar is not None:
        hv = _expand1(hetvar, k_new)
        pi_se = np.sqrt(vpred + hv + newvi_)
    else:
        s2 = float(np.sum(x.sigma2)) if x.withS else 0.0
        if not x.withG:
            pi_se = np.sqrt(vpred + s2 + newvi_)
        elif not x.withH:
            if x.tau2s == 1:
                pi_se = np.sqrt(vpred + s2 + x.tau2[0] + newvi_)
            elif tau2_levels is None:
                pi_se = None
            else:
                pi_se = np.sqrt(vpred + s2 + _pick(x.tau2, tau2_levels, x.g_levels_f[0]) + newvi_)
        else:
            if x.tau2s == 1 and x.gamma2s == 1:
                pi_se = np.sqrt(vpred + s2 + x.tau2[0] + x.gamma2[0] + newvi_)
            elif tau2_levels is None or gamma2_levels is None:
                pi_se = None
            else:
                t_ = x.tau2[0] if x.tau2s == 1 else _pick(x.tau2, tau2_levels, x.g_levels_f[0])
                g_ = x.gamma2[0] if x.gamma2s == 1 else _pick(x.gamma2, gamma2_levels, x.h_levels_f[0])
                pi_se = np.sqrt(vpred + s2 + t_ + g_ + newvi_)
    if pi_se is None:
        pi_lb = pi_ub = np.full(k_new, np.nan)
    else:
        pi_lb, pi_ub = pred - crit * pi_se, pred + crit * pi_se
    ci_lb, ci_ub = np.minimum(ci_lb, ci_ub), np.maximum(ci_lb, ci_ub)
    pi_lb, pi_ub = np.minimum(pi_lb, pi_ub), np.maximum(pi_lb, pi_ub)
    if newmods is None and not x.int_only:
        slab = list(x.slab)
    else:
        slab = list(range(1, k_new + 1))
    if k_new == 1 and rnames is None:
        slab = [""]
    out = PredMv(pred=pred, se=se, ci_lb=ci_lb, ci_ub=ci_ub, pi_lb=pi_lb, pi_ub=pi_ub, cr_lb=pi_lb, cr_ub=pi_ub)
    if x.withG and x.tau2s > 1:
        out["tau2_level"] = tau2_levels
    if x.withH and x.gamma2s > 1:
        out["gamma2_level"] = gamma2_levels
    if addx:
        out["X"] = X_new
    out["slab"] = slab
    out["method"] = x.method
    out["pred_type"] = "location"
    if x.test != "z":
        out["ddf"] = ddf
    out["pi_dist"] = pi_dist
    if pi_dist == "t":
        out["pi_ddf"] = pi_ddf
    out["pi_se"] = pi_se
    return out
