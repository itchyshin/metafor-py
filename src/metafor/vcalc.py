# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of vcalc() from the R package 'metafor' 5.3-4 (vcalc.r; pinned commit
# 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer.  This port is distributed
# under the same licence (GPL-2.0-or-later).  See PROVENANCE.md (section S3).
"""vcalc(): construct a block-diagonal var-cov matrix of the sampling errors."""

import warnings

import numpy as np

from .rma_uni import NotImplementedInPort


def _getx(x, data, numeric=False):
    if x is None:
        return None
    if isinstance(x, str):
        if data is None:
            raise ValueError("Cannot find variable '%s' (no 'data' specified)." % x)
        x = data[x]
    a = np.asarray(x)
    if numeric:
        a = a.astype(float)
    return a


def _is_mat(x):
    """A user-supplied correlation matrix is passed as a tuple (matrix, labels)."""
    return isinstance(x, tuple) and len(x) == 2 and np.ndim(x[0]) == 2 and np.ndim(x[1]) <= 1


def _is_vec(x):
    """R: .is.vector(rho): a scalar or a plain vector of numbers (not a matrix or a list of matrices)."""
    if _is_mat(x):
        return False
    if isinstance(x, (list, tuple)):
        return all(isinstance(e, (int, float, np.integer, np.floating)) for e in x)
    return np.ndim(x) <= 1


def _nearpd_corr(x, eig_tol=1e-6, conv_tol=1e-7, posd_tol=1e-8, maxit=100):
    """Matrix::nearPD(x, corr=TRUE) (Higham 2002 with Dykstra's correction, then the final eigenvalue floor)."""
    x = (x + x.T) / 2
    n = x.shape[1]
    D_S = np.zeros_like(x)
    X = x.copy()
    it, converged = 0, False
    while it < maxit and not converged:
        Y = X
        R = Y - D_S
        d, Q = np.linalg.eigh(R)
        d, Q = d[::-1], Q[:, ::-1]
        p = d > eig_tol * d[0]
        if not p.any():
            raise ValueError("Matrix seems negative semi-definite")
        Q = Q[:, p]
        X = (Q * d[p]) @ Q.T
        D_S = X - R
        np.fill_diagonal(X, 1.0)
        nrm = lambda a: np.max(np.sum(np.abs(a), axis=1))  # noqa: E731  (norm type "I")
        conv = nrm(Y - X) / nrm(Y)
        it += 1
        converged = conv <= conv_tol
    d, Q = np.linalg.eigh(X)
    d, Q = d[::-1], Q[:, ::-1]
    Eps = posd_tol * abs(d[0])
    if d[n - 1] < Eps:
        d = np.where(d < Eps, Eps, d)
        o_diag = np.diag(X).copy()
        X = Q @ (d[:, None] * Q.T)
        D = np.sqrt(np.maximum(Eps, o_diag) / np.diag(X))
        X = D[:, None] * X * D[None, :]
    return X


def _rho_matrix(rho, values):
    """R: scalar rho -> matrix with 1 on the diagonal and rho elsewhere, dimnames = unique(values).
    A user-supplied matrix is passed as (matrix, labels)."""
    if _is_mat(rho):
        mat, labels = np.asarray(rho[0], dtype=float), [str(l) for l in rho[1]]
        if mat.shape[0] != mat.shape[1]:
            raise ValueError("All matrices specified via 'rho' argument must be square matrices.")
        return {l: i for i, l in enumerate(labels)}, mat
    if np.ndim(rho) == 0:
        u = list(dict.fromkeys(str(v) for v in values))
        n = len(u)
        mat = np.full((n, n), float(rho))
        np.fill_diagonal(mat, 1.0)
        return {l: i for i, l in enumerate(u)}, mat
    raise NotImplementedInPort("'rho' must be a scalar or a (matrix, labels) tuple in this port.")


def vcalc(vi, cluster, subgroup=None, obs=None, type=None, time1=None, time2=None, grp1=None, grp2=None,
          w1=None, w2=None, data=None, rho=None, phi=None, rvars=None, checkpd=True, nearpd=False, sparse=False,
          retdat=False):
    """Dense (k x k) matrix V (R: vcalc()).  ``rvars`` is a list of column names of ``data`` (or a
    string 'first:last' naming a range of columns in the column order of ``data``)."""
    # sparse=TRUE: R returns a Matrix::sparseMatrix; this port returns the same values as a dense ndarray.
    if vi is None:
        raise ValueError("Must specify the 'vi' variable.")
    if cluster is None:
        raise ValueError("Must specify the 'cluster' variable.")
    if rvars is not None and data is None:
        raise ValueError("Must specify the 'data' argument when using 'rvars'.")
    subgroup_spec, type_spec, obs_spec = subgroup is not None, type is not None, obs is not None
    grp1_spec, grp2_spec = grp1 is not None, grp2 is not None
    time1_spec, time2_spec = time1 is not None, time2 is not None
    w1_spec, w2_spec = w1 is not None, w2 is not None

    vi = _getx(vi, data, numeric=True)
    cluster = _getx(cluster, data)
    subgroup = _getx(subgroup, data)
    type = _getx(type, data)
    obs = _getx(obs, data)
    grp1, grp2 = _getx(grp1, data), _getx(grp2, data)
    time1, time2 = _getx(time1, data, True), _getx(time2, data, True)
    w1, w2 = _getx(w1, data, True), _getx(w2, data, True)

    vi = np.atleast_1d(vi).astype(float)
    cluster = np.atleast_1d(cluster)
    if len(vi) == 1 and len(cluster) > 1:
        vi = np.repeat(vi, len(cluster))
    k = len(vi)
    if k == 1:
        raise ValueError("Processing terminated since k = 1.")
    if np.any(_isna(cluster)):
        raise ValueError("No missing values allowed in 'cluster' variable.")
    if len(cluster) != k:
        raise ValueError("Length of the variable specified via 'cluster' (%d) does not match the length of 'vi' (%d)." % (len(cluster), k))
    cl_str = np.array([_s(c) for c in cluster], dtype=object)
    if subgroup_spec:
        if np.any(_isna(subgroup)):
            raise ValueError("No missing values allowed in 'subgroup' variable.")
        if len(subgroup) != k:
            raise ValueError("Length of the variable specified via 'subgroup' (%d) does not match the length of 'vi' (%d)." % (len(subgroup), k))
        cl_str = np.array([_s(c) + "." + _s(s) for c, s in zip(cluster, subgroup)], dtype=object)
    ucluster = list(dict.fromkeys(cl_str.tolist()))
    n = len(ucluster)

    if rvars is None:
        if type_spec and rho is None:
            raise ValueError("Must specify 'rho' when 'type' is specified.")
        if not type_spec:
            type = np.ones(k)
        if np.any(_isna(type)):
            raise ValueError("No missing values allowed in 'type' variable.")
        if len(type) != k:
            raise ValueError("Length of the variable specified via 'type' (%d) does not match the length of 'vi' (%d)." % (len(type), k))
        if obs_spec and rho is None:
            raise ValueError("Must specify 'rho' when 'obs' is specified.")
        if not obs_spec:
            obs = np.ones(k)
        if np.any(_isna(obs)):
            raise ValueError("No missing values allowed in 'obs' variable.")
        if len(obs) != k:
            raise ValueError("Length of the variable specified via 'obs' (%d) does not match the length of 'vi' (%d)." % (len(obs), k))
        if grp2_spec and not grp1_spec:
            raise ValueError("Either specify only 'grp1', both 'grp1' and 'grp2', or neither.")
        if not grp1_spec:
            grp1 = np.ones(k)
        if not grp2_spec:
            grp2 = np.full(k, 2.0)
        for nm, g in (("grp1", grp1), ("grp2", grp2)):
            if np.any(_isna(g)):
                raise ValueError("No missing values allowed in '%s' variable." % nm)
            if len(g) != k:
                raise ValueError("Length of the variable specified via '%s' (%d) does not match the length of 'vi' (%d)." % (nm, len(g), k))
        if time2_spec and not time1_spec:
            raise ValueError("Either specify only 'time1', both 'time1' and 'time2', or neither.")
        if time2_spec and not grp2_spec:
            raise ValueError("Must specify 'grp2' when 'time2' is specified.")
        if not time1_spec:
            time1 = np.ones(k)
        if not time2_spec:
            time2 = time1
        if time1_spec or time2_spec:
            if phi is None:
                raise ValueError("Must specify 'phi' when 'time1' and/or 'time2' is specified.")
        else:
            phi = 1.0
        if abs(phi) > 1:
            raise ValueError("Value of argument 'phi' must be in [-1,1].")
        for nm, t in (("time1", time1), ("time2", time2)):
            if np.any(np.isnan(t)):
                raise ValueError("No missing values allowed in '%s' variable." % nm)
            if len(t) != k:
                raise ValueError("Length of the variable specified via '%s' (%d) does not match the length of 'vi' (%d)." % (nm, len(t), k))
        if w2_spec and not w1_spec:
            raise ValueError("Either specify only 'w1', both 'w1' and 'w2', or neither.")
        if w2_spec and not grp2_spec:
            raise ValueError("Must specify 'grp2' when 'w2' is specified.")
        if not w1_spec:
            w1 = np.ones(k)
        if not w2_spec:
            w2 = w1
        for nm, w in (("w1", w1), ("w2", w2)):
            if np.any(np.isnan(w)):
                raise ValueError("No missing values allowed in '%s' variable." % nm)
            if len(w) != k:
                raise ValueError("Length of the variable specified via '%s' (%d) does not match the length of 'vi' (%d)." % (nm, len(w), k))

        # process / create rho (R: list(rho_obs, rho_type))
        if rho is not None and not (_is_vec(rho) or _is_mat(rho) or isinstance(rho, (list, tuple))):
            raise ValueError("Argument 'rho' must either be a vector, a matrix, or a list.")
        if type_spec:
            if obs_spec:
                if _is_vec(rho):
                    if np.size(rho) != 2:
                        raise ValueError("When 'type' and 'obs' are both specified, 'rho' must specify both the within- and between-construct correlations.")
                    rho_l = [float(v) for v in np.ravel(rho)]
                elif _is_mat(rho):
                    raise ValueError("When 'type' and 'obs' are both specified, 'rho' must specify both the within- and between-construct correlations.")
                else:
                    if len(rho) != 2:
                        raise ValueError("When 'type' and 'obs' are both specified and 'rho' is a list, then it must have two elements.")
                    rho_l = list(rho)
            else:
                if _is_vec(rho):
                    if np.size(rho) != 1:
                        raise ValueError("When only 'type' is specified, 'rho' must be a scalar.")
                    rho_l = [0.0, float(np.ravel(rho)[0])]
                elif _is_mat(rho):
                    rho_l = [0.0, rho]
                else:
                    if len(rho) != 1:
                        raise ValueError("When only 'type' is specified, 'rho' must have a single list element.")
                    rho_l = [0.0, rho[0]]
        else:
            if obs_spec:
                if _is_vec(rho):
                    if np.size(rho) != 1:
                        raise ValueError("When only 'obs' is specified, 'rho' must be a scalar.")
                    rho_l = [float(np.ravel(rho)[0]), 0.0]
                elif _is_mat(rho):
                    rho_l = [rho, 0.0]
                else:
                    if len(rho) != 1:
                        raise ValueError("When only 'obs' is specified, 'rho' must have a single list element.")
                    rho_l = [rho[0], 0.0]
            else:
                rho_l = [0.0, 0.0]
        obs_s = np.array([_s(o) for o in obs], dtype=object)
        type_s = np.array([_s(t) for t in type], dtype=object)
        idx_obs, rho_obs = _rho_matrix(rho_l[0], obs_s)
        idx_type, rho_type = _rho_matrix(rho_l[1], type_s)
        if np.any(np.abs(rho_obs) > 1) or np.any(np.abs(rho_type) > 1):
            raise ValueError("All correlations specified via 'rho' must be in [-1,1].")
        if not all(o in idx_obs for o in set(obs_s)):
            raise ValueError("There are 'obs' values with no corresponding row/column in the correlation matrix.")
        if not all(t in idx_type for t in set(type_s)):
            raise ValueError("There are 'type' values with no corresponding row/column in the correlation matrix.")

        grp1_, grp2_ = np.asarray(grp1), np.asarray(grp2)

        def tcor(g_i, t_i, g_j, t_j):
            """ifelse(g_i == g_j, ifelse(t_i == t_j, 1, phi^abs(t_i - t_j)), 0)"""
            if g_i != g_j:
                return 0.0
            if t_i == t_j:
                return 1.0
            return phi ** abs(t_i - t_j)

        R = np.zeros((k, k))
        for cl in ucluster:
            cl_i = np.where(cl_str == cl)[0]
            kc = len(cl_i)
            Rc = np.zeros((kc, kc))
            np.fill_diagonal(Rc, 1.0)
            if kc > 1:
                for i in range(1, kc):
                    for j in range(i + 1):
                        ci, cj = cl_i[i], cl_i[j]
                        if type_s[ci] == type_s[cj]:
                            if obs_s[ci] == obs_s[cj]:
                                pre = 1.0
                            else:
                                pre = rho_obs[idx_obs[obs_s[ci]], idx_obs[obs_s[cj]]]
                        else:
                            pre = rho_type[idx_type[type_s[ci]], idx_type[type_s[cj]]]
                        num = (tcor(grp1_[ci], time1[ci], grp1_[cj], time1[cj]) * np.sqrt(1 / w1[ci] * 1 / w1[cj])
                               - tcor(grp1_[ci], time1[ci], grp2_[cj], time2[cj]) * np.sqrt(1 / w1[ci] * 1 / w2[cj])
                               - tcor(grp2_[ci], time2[ci], grp1_[cj], time1[cj]) * np.sqrt(1 / w2[ci] * 1 / w1[cj])
                               + tcor(grp2_[ci], time2[ci], grp2_[cj], time2[cj]) * np.sqrt(1 / w2[ci] * 1 / w2[cj]))
                        den = (np.sqrt(1 / w1[ci] + 1 / w2[ci]
                                       - 2 * tcor(grp1_[ci], time1[ci], grp2_[ci], time2[ci]) * np.sqrt(1 / w1[ci] * 1 / w2[ci]))
                               * np.sqrt(1 / w1[cj] + 1 / w2[cj]
                                         - 2 * tcor(grp1_[cj], time1[cj], grp2_[cj], time2[cj]) * np.sqrt(1 / w1[cj] * 1 / w2[cj])))
                        Rc[i, j] = pre * num / den
                iu = np.triu_indices(kc, 1)
                Rc[iu] = Rc.T[iu]
            R[np.ix_(cl_i, cl_i)] = Rc
    else:
        not_miss = [type_spec, obs_spec, grp1_spec, grp2_spec, time1_spec, time2_spec, w1_spec, w2_spec,
                    rho is not None, phi is not None]
        if any(not_miss):
            args = ["type", "obs", "grp1", "grp2", "time1", "time2", "w1", "w2", "rho", "phi"]
            warnings.warn("Argument%s '%s' ignored for when 'rvars' is specified." % (
                "s" if sum(not_miss) > 1 else "", ",".join(a for a, m in zip(args, not_miss) if m)))
        names = list(data.keys())
        if isinstance(rvars, str) and ":" in rvars:
            a, b = [t.strip() for t in rvars.split(":")]
            rv = names[names.index(a):names.index(b) + 1]
        elif isinstance(rvars, str):
            rv = [rvars]
        else:
            rv = list(rvars)
        for r_ in rv:
            if r_ not in names:
                raise ValueError("Could not find all variables specified via 'rvars' in 'data'.")
        rmat = np.column_stack([np.asarray(data[r_], dtype=float) for r_ in rv])
        kc_max = max(np.sum(cl_str == c) for c in ucluster)
        if kc_max > len(rv):
            raise ValueError("There %s %d variable%s specified via 'rvars', but there are clusters with more rows." % (
                "is" if len(rv) == 1 else "are", len(rv), "" if len(rv) == 1 else "s"))
        if kc_max != len(rv):
            raise ValueError("There %s %d variable%s specified via 'rvars', but no cluster with this many rows." % (
                "is" if len(rv) == 1 else "are", len(rv), "" if len(rv) == 1 else "s"))
        blocks = []
        for c in ucluster:
            x = rmat[cl_str == c][:, :int(np.sum(cl_str == c))]
            kc = x.shape[0]
            if np.isnan(x[np.tril_indices(kc)]).any():
                warnings.warn("There are missing values in 'rvals' for cluster %s." % c)
            x = x.copy()
            iu = np.triu_indices(kc, 1)
            x[iu] = x.T[iu]
            blocks.append(x)
        # R: bldiag(R) in order of unique(cluster); this assumes the rows of each cluster are contiguous
        order = np.concatenate([np.where(cl_str == c)[0] for c in ucluster])
        if not np.array_equal(order, np.arange(k)):
            warnings.warn("Rows of the clusters are not contiguous: as in R's vcalc(), the block-diagonal "
                          "matrix is built in order of unique(cluster), which does not match the row order.")
        R = _bldiag(blocks)

    if checkpd or nearpd:
        for c in ucluster:
            sel = np.where(cl_str == c)[0]
            Ri = R[np.ix_(sel, sel)]
            if not np.isnan(Ri).any() and np.any(np.linalg.eigvalsh((Ri + Ri.T) / 2) <= np.finfo(float).eps):
                if nearpd:
                    try:
                        Ri = _nearpd_corr(Ri)
                    except Exception:  # noqa: BLE001
                        warnings.warn("Using nearPD() failed in cluster %s." % c)
                    else:
                        if not np.isnan(Ri).any() and np.any(np.linalg.eigvalsh((Ri + Ri.T) / 2) <= np.finfo(float).eps):
                            warnings.warn("The var-cov matrix still appears to be not positive definite in cluster %s even after nearPD()." % c)
                        R[np.ix_(sel, sel)] = Ri
                else:
                    warnings.warn("The var-cov matrix appears to be not positive definite in cluster %s." % c)

    S = np.sqrt(vi)
    V = S[:, None] * R * S[None, :]
    if retdat:
        raise NotImplementedInPort("retdat=TRUE is not ported.")
    return V


def _bldiag(blocks):
    n = sum(b.shape[0] for b in blocks)
    out = np.zeros((n, n))
    pos = 0
    for b in blocks:
        m = b.shape[0]
        out[pos:pos + m, pos:pos + m] = b
        pos += m
    return out


def _s(v):
    if isinstance(v, (float, np.floating)) and float(v).is_integer():
        return str(int(v))
    return str(v.item() if isinstance(v, np.generic) else v)


def _isna(a):
    a = np.asarray(a)
    if a.dtype.kind == "f":
        return np.isnan(a)
    if a.dtype.kind in "OUS":
        return np.array([(v is None) or (isinstance(v, float) and np.isnan(v)) for v in a.ravel()]).reshape(a.shape)
    return np.zeros(a.shape, dtype=bool)
