"""trimfill() when all yi are equal (zero spread): R returns a result (or its own error text) because its arithmetic rounds the
pooled mean and the slope on sqrt(vi) to particular last bits.  The port used to stop ("did not converge" / "argument must be
coercible to non-negative integer") on the cases marked FIXED; the values below are from R (metafor 5.3-4:
rma(rep(0.3, 10), vi, method = "FE" / "REML"); then trimfill(x, ...)), run on 14 Dec 2026.
trimfill() runs its fits inside rma_uni._linpack_invcalc(), where .invcalc follows R's LINPACK QR (_invcalc_p1 / _invcalc_linpack) instead of LAPACK's;
the port also uses R-order arithmetic for ordinary fits where that backend is enabled."""
import math

import numpy as np
import pytest

import metafor as mf

VI = np.array([0.05, 0.012, 0.09, 0.008, 0.03, 0.15, 0.02, 0.065, 0.015, 0.11])
YI = np.full(10, 0.3)
E_ERR1 = "missing value where TRUE/FALSE needed"
E_ERR2 = "argument must be coercible to non-negative integer"
# call -> (kwargs, R: k0, side, se_k0 (None = NaN), p_k0 (None = NaN), k_all, or the error text)
CASES = {
    "default":  (dict(),                                1, "FIXED", dict(k0=6, side="left", se_k0=1.7467877192840013, p_k0=None, k_all=16)),
    "R0right":  (dict(side="right", estimator="R0"),    1, "FIXED", dict(k0=0, side="right", se_k0=1.4142135623730951, p_k0=0.5, k_all=10)),
    "left":     (dict(side="left"),                     0, "ok",    dict(k0=6, side="left", se_k0=1.7467877192840013, p_k0=None, k_all=16)),
    "right":    (dict(side="right"),                    0, "ok",    dict(k0=0, side="right", se_k0=None, p_k0=None, k_all=10)),
    "Q0":       (dict(estimator="Q0"),                  0, "ok",    dict(error=E_ERR1)),
    "R0":       (dict(estimator="R0"),                  0, "ok",    dict(error=E_ERR2)),
    "R0left":   (dict(side="left", estimator="R0"),     0, "ok",    dict(error=E_ERR2)),
}


@pytest.mark.parametrize("method", ["FE", "REML"])
@pytest.mark.parametrize("name", list(CASES))
def test_trimfill_equal_yi_matches_R(name, method):
    kw, _, _, exp = CASES[name]
    x = mf.rma(YI, VI, method=method)
    if "error" in exp:
        with pytest.raises(ValueError) as ei:
            mf.trimfill(x, **kw)
        assert str(ei.value) == exp["error"]
        return
    r = mf.trimfill(x, **kw)
    assert r.k0 == exp["k0"] and r.side == exp["side"] and r.k_all == exp["k_all"]
    assert int(np.sum(r.fill)) == exp["k0"]
    for got, want in ((r.se_k0, exp["se_k0"]), (r.p_k0, exp["p_k0"])):
        if want is None:
            assert math.isnan(got)
        else:
            assert got == pytest.approx(want, rel=1e-12)
    assert float(np.ravel(r.beta)[0]) == pytest.approx(0.3, abs=1e-12)


def test_invcalc_intercept_only_bits_like_R():
    """R: qr.solve(sqrt(W) %*% X, diag(k)) then tcrossprod, for X = 1 and 1/vi weights of 6 studies: the weighted mean of equal yi is
    0.29999999999999993 in R (LAPACK QR gives 0.30000000000000004)."""
    vi = np.array([0.02, 0.05, 0.03, 0.09, 0.04, 0.06])
    from metafor.rma_uni import _linpack_invcalc
    for method in ("FE", "REML"):
        with _linpack_invcalc():
            assert float(mf.rma(np.full(6, 0.3), vi, method=method).beta[0]) == 0.29999999999999993


def test_invcalc_opt_out_keeps_lapack_bits():
    """A normal fit on the earlier backend keeps LAPACK's last bits."""
    from metafor._mv_optim import r_order_linalg

    vi = np.array([0.02, 0.05, 0.03, 0.09, 0.04, 0.06])
    with r_order_linalg(False):
        assert float(mf.rma(np.full(6, 0.3), vi, method="FE").beta[0]) == 0.30000000000000004
