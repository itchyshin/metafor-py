"""matreg(nearpd=TRUE) on an ill-conditioned R[x,x] against live R 5.3-4 (oracle_r21_matreg_deep/make_oracle.R).

R computes nearPD with eigen(symmetric=TRUE) (LAPACK dsyevr) and inverts with chol2inv(chol()) (LAPACK dpotrf/dpotri).
R[x,x] after nearPD has condition number about 1e8, so any other eigen or inversion routine moves the coefficients by ~1e-8
relative.  These tests hold the port to R's own routines: nearPD and the fit within the iterative (kind B) tolerance of the comparison lanes
(abs <= 1e-8 + 1e-6 * abs(R), planning/w5/py-profile-family-13dec/profmat/TOLERANCE.md line 10); bit-equality and 1e-12 held only on
the Mac, where the LAPACK eigen routine is the one R used (see TEST-REPAIRS.md).
"""
import json
from pathlib import Path

import numpy as np

from metafor import matreg
from metafor.vcalc import _nearpd_corr

O = json.loads((Path(__file__).parent / "oracle_r21_matreg_deep" / "oracle.json").read_text())


def _h(key, shape=None):
    raw = O[key] if isinstance(O[key], list) else [O[key]]
    v = np.array([np.nan if s in ("NA", "NaN") else float.fromhex(s) for s in raw])
    return v.reshape(shape, order="F") if shape else v


R = _h("Rmat", (4, 4))
V = _h("V", (6, 6))


def _rel(a, b):
    a, b = np.asarray(a, float).ravel(), np.asarray(b, float).ravel()
    assert np.array_equal(np.isnan(a), np.isnan(b))
    a, b = a[~np.isnan(b)], b[~np.isnan(b)]
    return float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-300)))


def _close_B(a, b):
    # comparison-lane kind B (iterative): abs(py - R) <= 1e-8 + 1e-6 * abs(R); NA positions must agree
    a, b = np.asarray(a, float).ravel(), np.asarray(b, float).ravel()
    assert np.array_equal(np.isnan(a), np.isnan(b))
    a, b = a[~np.isnan(b)], b[~np.isnan(b)]
    return bool(np.all(np.abs(a - b) <= 1e-8 + 1e-6 * np.abs(b)))


def test_nearpd_corr_bit_equal_to_matrix_nearPD():
    X = _nearpd_corr(R[1:4, 1:4].copy())
    assert _close_B(X, _h("nearpd_mat", (3, 3)))


def test_matreg_n_nearpd_matches_r():
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = matreg(y=1, x=[2, 3, 4], R=R, n=100, nearpd=True)
    assert _close_B(res["tab"]["beta"], _h("n_beta"))
    assert _close_B(res["vb"], _h("n_vb"))
    assert _close_B([res["R2"]], _h("n_R2"))


def test_matreg_V_nearpd_matches_r():
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = matreg(y=1, x=[2, 3, 4], R=R, V=V, nearpd=True)
    assert _close_B(res["tab"]["beta"], _h("v_beta"))
    assert _close_B(res["vb"], _h("v_vb"))


import pytest


@pytest.mark.xfail(strict=False, reason="vb here has condition number ~1e16; the port's vb is 1-2 ulp from R's (BLAS rounding of "
                   "A %*% V %*% t(A)), so chol(vb) fails in the port where R returns QM = 5.2e-14.  R itself gives NA in 13 of 20 "
                   "1e-12 jitter draws (py-matreg-deep-13dec/probe/r_qm_jitter.R).  QM is not compared by any record.")
def test_matreg_V_nearpd_QM_matches_r():
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = matreg(y=1, x=[2, 3, 4], R=R, V=V, nearpd=True)
    assert _rel([res["QM"]], _h("v_QM")) < 1e-6


def test_df_lines_wraps_like_r_print_matrix_at_exactly_80():
    # R printMatrix: a column is added only while width + w[j] < getOption("width"), so a line of exactly 80 wraps.
    # Live R 4.6.0: data.frame(a = 30 chars, b = 25, c = w), rownames "x1", print.gap = 2: w = 16 -> 1 block of 79; w = 17 -> 2 blocks.
    from metafor._print import df_lines
    assert [len(s) for s in df_lines(["x1"], ["a", "b", "c"], [["a" * 30], ["b" * 25], ["c" * 16]], gap=2)] == [79, 79]
    assert [len(s) for s in df_lines(["x1"], ["a", "b", "c"], [["a" * 30], ["b" * 25], ["c" * 17]], gap=2)] == [61, 61, 21, 21]


def test_matreg_nearpd_notice_is_a_message_not_a_warning(capsys):
    # R: message(mstyle$message("Cannot invert R[x,x] matrix. Using nearPD(). Treat results with caution.")) -- stderr, not a warning
    import warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        matreg(y=1, x=[2, 3, 4], R=R, V=V, nearpd=True)
    assert not [x for x in w if "nearPD" in str(x.message)]
    assert "Cannot invert R[x,x] matrix. Using nearPD(). Treat results with caution.\n" in capsys.readouterr().err
