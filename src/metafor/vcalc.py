# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of vcalc() from the R package 'metafor' 5.3-4 (vcalc.r; pinned commit
# 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer.  This version is distributed
# under the same licence (GPL-2.0-or-later).  See PROVENANCE.md (section S3).
"""Construct or approximate the variance-covariance matrix of dependent effect sizes (``vcalc``).

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.
"""

import warnings
from ._warn import MetaforWarning

import numpy as np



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
    """R: is.matrix(rho).  A correlation matrix with labels is passed as a tuple (matrix, labels), as a data frame
    (labels from its index and columns), or as a plain two-dimensional array (without labels, which R rejects)."""
    if isinstance(x, tuple) and len(x) == 2 and np.ndim(x[0]) == 2 and np.ndim(x[1]) <= 1:
        return True
    if hasattr(x, "index") and hasattr(x, "columns") and hasattr(x, "to_numpy"):
        return True
    if isinstance(x, np.ndarray) and x.ndim == 2:
        return True
    return False


def _is_vec(x):
    """R: .is.vector(rho): a scalar or a plain vector of numbers (not a matrix or a list of matrices)."""
    if _is_mat(x):
        return False
    if isinstance(x, (list, tuple)):
        return all(isinstance(e, (int, float, np.integer, np.floating)) for e in x)
    return np.ndim(x) <= 1


def _eigen_sym(A):
    """R: eigen(A, symmetric = TRUE): LAPACK dsyevr (jobz 'V', range 'A', uplo 'L', abstol 0), values in decreasing order.
    numpy.linalg.eigh calls a different LAPACK routine (dsyevd), whose last bits differ from R's."""
    from scipy.linalg import lapack
    w, Z, _m, _isuppz, info = lapack.dsyevr(np.asfortranarray(A, dtype=float), compute_v=1, range="A", lower=1, abstol=0.0)
    if info != 0:
        raise np.linalg.LinAlgError("error code %d from Lapack routine 'dsyevr'" % info)
    return w[::-1], Z[:, ::-1]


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
        d, Q = _eigen_sym(R)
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
    d, Q = _eigen_sym(X)
    Eps = posd_tol * abs(d[0])
    if d[n - 1] < Eps:
        d = np.where(d < Eps, Eps, d)
        o_diag = np.diag(X).copy()
        X = Q @ (d[:, None] * Q.T)
        D = np.sqrt(np.maximum(Eps, o_diag) / np.diag(X))
        X = D[:, None] * X * D[None, :]
    np.fill_diagonal(X, 1.0)   # R: if (corr) diag(X) <- 1, after the final eigenvalue floor
    # R returns X as a "dpoMatrix" (symmetric, uplo "U"); the callers' as.matrix() of it reads the upper triangle only,
    # so the lower triangle is the transpose of the upper (D * X * rep(D, each = n) above need not be exactly symmetric)
    il = np.tril_indices(n, -1)
    X[il] = X.T[il]
    return X


def _rho_parts(rho):
    """Split a correlation matrix into (matrix, row labels or None, column labels or None)."""
    if isinstance(rho, tuple):
        mat, lab = np.asarray(rho[0], dtype=float), [str(l) for l in np.ravel(rho[1])]
        return mat, lab, lab
    if hasattr(rho, "index") and hasattr(rho, "columns"):
        mat = np.asarray(rho.to_numpy(), dtype=float)
        idx = [str(l) for l in rho.index]
        col = [str(l) for l in rho.columns]
        default_idx = idx == [str(i) for i in range(len(idx))]
        default_col = col == [str(i) for i in range(len(col))]
        return mat, (None if default_idx else idx), (None if default_col else col)
    return np.asarray(rho, dtype=float), None, None


def _rho_matrix(rho, values):
    """R: a scalar rho (also a 1 x 1 matrix) becomes a matrix with 1 on the diagonal and rho elsewhere, with
    dimnames unique(values).  Returns (matrix, row labels, column labels); the labels are None when absent."""
    if _is_mat(rho):
        mat, rl, cl = _rho_parts(rho)
        if mat.size != 1:
            return mat, rl, cl
        rho = float(mat.ravel()[0])
    if np.size(rho) != 1:
        return np.asarray(rho, dtype=float).reshape(-1, 1), None, None
    u = list(dict.fromkeys(str(v) for v in values))
    n = len(u)
    mat = np.full((n, n), float(np.ravel(rho)[0]))
    np.fill_diagonal(mat, 1.0)
    return mat, u, u


def vcalc(vi, cluster, subgroup=None, obs=None, type=None, time1=None, time2=None, grp1=None, grp2=None,
          w1=None, w2=None, data=None, rho=None, phi=None, rvars=None, checkpd=True, nearpd=False, sparse=False,
          retdat=False, **ddd):
    """Construct the variance-covariance matrix of dependent effect sizes.

    Builds (or approximates) the ``V`` matrix of the sampling errors of effect size estimates that
    are dependent within clusters (for example, several estimates from the same study). The result
    is typically passed as ``V`` to :func:`rma_mv`. R: ``vcalc()``.

    Parameters
    ----------
    vi : array_like or str
        Sampling variances of the effect size estimates (length ``k``), or the name of a column of
        ``data``. A single value is repeated for every row.
    cluster : array_like or str
        Clustering variable (for example, a study identifier). Rows with the same value may be
        dependent; rows with different values are treated as independent. Missing values are not
        allowed.
    subgroup : array_like or str, optional
        Independent subgroups within clusters (no overlap of subjects across subgroups). Rows of
        different subgroups in the same cluster are treated as independent, so from here on a
        "cluster" means the combination of ``cluster`` and ``subgroup``.
    obs : array_like or str, optional
        Distinguishes estimates that measure the same construct with different scales or
        instruments (for example, two depression scales). Requires ``rho``.
    type : array_like or str, optional
        Distinguishes estimates for different types of constructs or outcomes measured in the same
        subjects (for example, depression and anxiety). Requires ``rho``.
    time1 : array_like or str, optional
        Numeric time points at which the estimates were obtained (in the first condition, when the
        estimates are contrasts between two conditions). Requires ``phi``.
    time2 : array_like or str, optional
        Numeric time points of the second condition (only for contrasts based on a within-subjects
        design). Requires ``time1`` and ``grp2``.
    grp1 : array_like or str, optional
        Group of the first condition, when the estimates are contrasts between two conditions.
    grp2 : array_like or str, optional
        Group of the second condition (for example, a shared control group). Requires ``grp1``.
    w1 : array_like or str, optional
        Size of the group (or, more generally, the inverse-sampling-variance weight) of the first
        condition. By default all groups are assumed equal in size.
    w2 : array_like or str, optional
        Size (or weight) of the group of the second condition. Requires ``w1`` and ``grp2``.
    data : dict or data frame, optional
        Data containing the variables named by string arguments above.
    rho : float, sequence, tuple or list, optional
        Correlation(s) among the sampling errors of estimates obtained at the same time (see Notes).
        A scalar; a pair ``[within, between]`` when both ``obs`` and ``type`` are given; a
        correlation matrix passed as a tuple ``(matrix, labels)``, where ``labels`` are the unique
        ``obs`` or ``type`` values in row/column order; or a list of such elements (two elements,
        within- then between-construct, when both ``obs`` and ``type`` are given). All values must
        lie in [-1, 1]. A matrix may also be a data frame whose index and columns hold the labels.
    phi : float, optional
        Autocorrelation of the sampling errors of two estimates that differ by one unit on the time
        variable. Must lie in [-1, 1].
    rvars : list of str or str, optional
        Names of the columns of ``data`` that hold each study's correlation matrix, row by row (see
        Notes), or a string ``"first:last"`` naming a consecutive range of columns. When given, all
        arguments above except ``cluster`` and ``subgroup`` are ignored (with a warning).
    checkpd : bool, default True
        Check that the variance-covariance matrix within each cluster is positive definite; a
        warning names each cluster where it is not.
    nearpd : bool, default False
        Replace a non-positive-definite within-cluster correlation matrix by the nearest positive
        definite correlation matrix (as R's ``Matrix::nearPD``). Use with caution, and only after
        understanding why the matrix is not positive definite.
    sparse : bool, default False
        Whether the result is returned as a sparse matrix (``scipy.sparse.csc_matrix``), which saves
        memory when there are many clusters.
    retdat : bool, default False
        Whether the data used to construct the matrix are returned together with it, as a data frame
        with columns ``cluster``, ``type``, ``obs``, ``grp1``, ``grp2``, ``time1``, ``time2``, ``w1``,
        ``w2``, ``vi`` and ``V.1`` to ``V.k`` (the columns of the matrix). Not possible with
        ``sparse=True``.
    nearPD : bool, optional
        Alternative spelling of ``nearpd``. Other extra keyword arguments are ignored with a warning.

    Returns
    -------
    numpy.ndarray, scipy.sparse.csc_matrix or RDataFrame
        The ``k x k`` variance-covariance matrix, where ``k`` is the length of ``vi``. It is block
        diagonal when the rows of each cluster are contiguous. A sparse matrix when ``sparse=True``,
        and a data frame when ``retdat=True``.

    Raises
    ------
    ValueError
        If required inputs are missing, lengths do not match, or ``rho``/``phi`` are invalid.

    Notes
    -----
    Standard models such as :func:`rma_uni` assume that the sampling errors are independent. This
    fails when several estimates come from the same subjects. ``vcalc`` covers these common cases,
    which can be combined:

    1. Several scales for the same construct (``obs``): the sampling errors correlate by ``rho``,
       for which the correlation between the scales (or a rough guess) is a usual proxy.
    2. Several types of constructs in the same subjects (``type``): ``rho`` is the correlation
       between the constructs. With both ``type`` and ``obs``, ``rho`` gives the within-construct
       and then the between-construct correlation.
    3. Repeated measurements over time (``time1``): two estimates that are ``d`` time units apart
       have correlation ``phi ** d``.
    4. Contrasts sharing a condition (``grp1``, ``grp2``): for example, treatments A and B each
       compared with the same control, coded ``grp1=[2, 3]``, ``grp2=[1, 1]``. With equal group
       sizes this gives a correlation of 0.5; ``w1`` and ``w2`` give a more accurate value. For
       within-subjects contrasts, add ``time1`` and ``time2`` (and ``phi``).

    With ``rvars``, let ``k_i`` be the number of rows of cluster ``i``. The first ``k_i`` columns
    named in ``rvars`` hold the lower triangle of that cluster's correlation matrix (unused cells may
    be missing), so there must be as many ``rvars`` columns as rows in the largest cluster. The rows
    of each cluster must be consecutive.

    A within-cluster matrix that is not positive definite often signals a misapplied argument or
    implausible ``rho``/``phi`` values; check the reason before using ``nearpd=True``.

    Examples
    --------
    Two studies, each reporting two scales of the same construct, correlated at 0.6:

    >>> import metafor as mf
    >>> import numpy as np
    >>> vi = [0.02, 0.03, 0.04, 0.05]
    >>> V = mf.vcalc(vi, cluster=[1, 1, 2, 2], obs=[1, 2, 1, 2], rho=0.6)
    >>> np.round(V, 4)
    array([[0.02  , 0.0147, 0.    , 0.    ],
           [0.0147, 0.03  , 0.    , 0.    ],
           [0.    , 0.    , 0.04  , 0.0268],
           [0.    , 0.    , 0.0268, 0.05  ]])

    Three treatments compared with one shared control group (equal group sizes):

    >>> V = mf.vcalc([0.02, 0.03, 0.04], cluster=[1, 1, 1], grp1=[2, 3, 4], grp2=[1, 1, 1])
    >>> round(float(V[0, 1] / np.sqrt(V[0, 0] * V[1, 1])), 4)
    0.5

    Measurements at three time points with autocorrelation 0.8:

    >>> V = mf.vcalc([0.02, 0.03, 0.04], cluster=[1, 1, 1], time1=[1, 2, 3], phi=0.8)
    >>> round(float(V[0, 2] / np.sqrt(V[0, 0] * V[2, 2])), 4)
    0.64

    Two constructs, each measured with two scales (``rho`` is within- then between-construct):

    >>> V = mf.vcalc([0.02, 0.03, 0.04, 0.05], cluster=[1, 1, 1, 1], type=[1, 1, 2, 2],
    ...              obs=[1, 2, 1, 2], rho=[0.7, 0.4])
    >>> round(float(V[0, 1]), 4), round(float(V[0, 2]), 4)
    (0.0171, 0.0113)

    A correlation matrix for named construct types, passed with its labels:

    >>> R = np.array([[1.0, 0.5], [0.5, 1.0]])
    >>> V = mf.vcalc([0.02, 0.03], cluster=[1, 1], type=["dep", "anx"],
    ...              rho=(R, np.array(["anx", "dep"])))
    >>> round(float(V[0, 1]), 4)
    0.0122

    Study-specific correlations stored in columns of ``data`` (lower triangle, row by row):

    >>> d = {"vi": [0.02, 0.03, 0.04], "study": [1, 1, 2],
    ...      "r1": [1.0, 0.6, 1.0], "r2": [np.nan, 1.0, np.nan]}
    >>> V = mf.vcalc("vi", "study", data=d, rvars=["r1", "r2"])
    >>> np.round(V, 4)
    array([[0.02  , 0.0147, 0.    ],
           [0.0147, 0.03  , 0.    ],
           [0.    , 0.    , 0.04  ]])

    See Also
    --------
    rma_mv : Multilevel/multivariate models that take ``V``.
    escalc : Compute the effect sizes and sampling variances.
    rcalc : Variance-covariance matrix of dependent correlation coefficients.
    bldiag : Build a block-diagonal matrix.
    blsplit : Split a block-diagonal matrix into its blocks.

    References
    ----------
    Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. *Journal of
    Statistical Software*, 36(3), 1-48. https://doi.org/10.18637/jss.v036.i03
    """
    extra = [kk for kk in ddd if kk not in ("nearPD", "retdat")]
    if extra:
        warnings.warn("Extra argument%s (%s) disregarded." % (
            "s" if len(extra) > 1 else "", ", ".join("'%s'" % kk for kk in extra)), MetaforWarning)
    if ddd.get("nearPD") is True:
        nearpd = True
    if vi is None:
        raise ValueError("Must specify the 'vi' variable.")
    if cluster is None:
        raise ValueError("Must specify the 'cluster' variable.")
    if rvars is not None and data is None:
        raise ValueError("Must specify the 'data' argument when using 'rvars'.")
    subgroup_spec, type_spec, obs_spec = subgroup is not None, type is not None, obs is not None
    grp1_spec, grp2_spec = grp1 is not None, grp2 is not None
    time1_spec, time2_spec = time1 is not None, time2 is not None
    has_w1, has_w2 = w1 is not None, w2 is not None

    vi = _getx(vi, data, numeric=True)
    cluster = _getx(cluster, data)
    subgroup = _getx(subgroup, data)
    type = _getx(type, data)
    obs = _getx(obs, data)
    grp1, grp2 = _getx(grp1, data), _getx(grp2, data)
    for _nm, _v in (("time1", time1), ("time2", time2), ("w1", w1), ("w2", w2)):
        if _v is not None:
            _a = _getx(_v, data)
            if _a.dtype.kind not in "biuf":
                raise ValueError("The object/variable specified for the '%s' argument is not numeric." % _nm)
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
        if has_w2 and not has_w1:
            raise ValueError("Either specify only 'w1', both 'w1' and 'w2', or neither.")
        if has_w2 and not grp2_spec:
            raise ValueError("Must specify 'grp2' when 'w2' is specified.")
        if not has_w1:
            w1 = np.ones(k)
        if not has_w2:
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
        rho_obs, ro_r, ro_c = _rho_matrix(rho_l[0], obs_s)
        rho_type, rt_r, rt_c = _rho_matrix(rho_l[1], type_s)
        if any(m_.shape[0] != m_.shape[1] for m_ in (rho_obs, rho_type)):
            raise ValueError("All matrices specified via 'rho' argument must be square matrices.")
        if np.any(np.abs(rho_obs) > 1) or np.any(np.abs(rho_type) > 1):
            raise ValueError("All correlations specified via 'rho' must be in [-1,1].")
        if (ro_r is None and ro_c is None) or (rt_r is None and rt_c is None):
            raise ValueError("Any matrices specified via 'rho' must have dimension names.")
        ro_r, ro_c = ro_r if ro_r is not None else ro_c, ro_c if ro_c is not None else ro_r
        rt_r, rt_c = rt_r if rt_r is not None else rt_c, rt_c if rt_c is not None else rt_r
        idx_obs, idx_obs_c = {l: i for i, l in enumerate(ro_r)}, {l: i for i, l in enumerate(ro_c)}
        idx_type, idx_type_c = {l: i for i, l in enumerate(rt_r)}, {l: i for i, l in enumerate(rt_c)}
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

        R = None
        blocks = {}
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
                                pre = rho_obs[idx_obs[obs_s[ci]], idx_obs_c[obs_s[cj]]]
                        else:
                            pre = rho_type[idx_type[type_s[ci]], idx_type_c[type_s[cj]]]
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
            blocks[cl] = (cl_i, Rc)
    else:
        not_miss = [type_spec, obs_spec, grp1_spec, grp2_spec, time1_spec, time2_spec, has_w1, has_w2,
                    rho is not None, phi is not None]
        if any(not_miss):
            args = ["type", "obs", "grp1", "grp2", "time1", "time2", "w1", "w2", "rho", "phi"]
            warnings.warn("Argument%s '%s' ignored for when 'rvars' is specified." % (
                "s" if sum(not_miss) > 1 else "", ",".join(a for a, m in zip(args, not_miss) if m)), MetaforWarning)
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
                warnings.warn("There are missing values in 'rvals' for cluster %s." % c, MetaforWarning)
            x = x.copy()
            iu = np.triu_indices(kc, 1)
            x[iu] = x.T[iu]
            blocks.append(x)
        # R: bldiag(R) in order of unique(cluster); this assumes the rows of each cluster are contiguous
        order = np.concatenate([np.where(cl_str == c)[0] for c in ucluster])
        if not np.array_equal(order, np.arange(k)):
            warnings.warn("Rows of the clusters are not contiguous: as in R's vcalc(), the block-diagonal "
                          "matrix is built in order of unique(cluster), which does not match the row order.", MetaforWarning)
        R = _bldiag(blocks)
        blocks = {}
        for c in ucluster:
            sel = np.where(cl_str == c)[0]
            blocks[c] = (sel, R[np.ix_(sel, sel)].copy())

    if checkpd or nearpd:
        for c in ucluster:
            sel, Ri = blocks[c]
            if not np.isnan(Ri).any() and np.any(np.linalg.eigvalsh((Ri + Ri.T) / 2) <= np.finfo(float).eps):
                if nearpd:
                    try:
                        Ri = _nearpd_corr(Ri)
                    except Exception:  # noqa: BLE001
                        warnings.warn("Using nearPD() failed in cluster %s." % c, MetaforWarning)
                    else:
                        if not np.isnan(Ri).any() and np.any(np.linalg.eigvalsh((Ri + Ri.T) / 2) <= np.finfo(float).eps):
                            warnings.warn("The var-cov matrix still appears to be not positive definite in cluster %s even after nearPD()." % c, MetaforWarning)
                        blocks[c] = (sel, Ri)
                else:
                    warnings.warn("The var-cov matrix appears to be not positive definite in cluster %s." % c, MetaforWarning)

    S = np.sqrt(vi)
    if R is None and sparse:
        from scipy import sparse as _sp
        ri = np.concatenate([np.repeat(sel, len(sel)) for sel, _ in blocks.values()])
        ci = np.concatenate([np.tile(sel, len(sel)) for sel, _ in blocks.values()])
        vv = np.concatenate([Rc.ravel() for _, Rc in blocks.values()])
        Rs = _sp.coo_matrix((vv, (ri, ci)), shape=(k, k)).tocsc()
        Rs.eliminate_zeros()
        D = _sp.diags(S)
        V = (D @ Rs @ D).tocsc()
    else:
        if R is None:
            R = np.zeros((k, k))
        for sel, Rc in blocks.values():
            R[np.ix_(sel, sel)] = Rc
        V = S[:, None] * R * S[None, :]
        if sparse:
            from scipy import sparse as _sp
            V = _sp.csc_matrix(V)
    if retdat:
        if sparse:
            raise ValueError("cannot coerce class \u2018structure(\"dgCMatrix\", package = \"Matrix\")\u2019 to a data.frame")
        from ._rhelp import RDataFrame
        cols = {"cluster": cluster if not subgroup_spec else cl_str}
        if rvars is None:
            cols.update({"type": type_s, "obs": obs_s, "grp1": grp1, "grp2": grp2, "time1": time1, "time2": time2,
                         "w1": w1, "w2": w2})
        cols["vi"] = vi
        for j in range(k):
            cols["V.%d" % (j + 1)] = V[:, j].copy()
        return RDataFrame(cols)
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
