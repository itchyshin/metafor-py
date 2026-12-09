"""rma.peto on two identical 2x2 tables (QE = 0): R returns the estimate, QE = 0, QEp = 1, I2 = 0, H2 = 0 (pmax(0, -Inf) = 0).
The port raised ZeroDivisionError on the I2 line, which cumul() and gosh() turned into NA / a dropped row.
Expected values: R 4.6.0, metafor 5.3-4 (R_LIBS=Rlib-5.3-4), rma.peto(ai=c(4,4), bi=c(119,119), ci=c(11,11), di=c(128,128));
cumul(rma.peto) on the 6 tables [1,1,2,2,3,3] of the BCG data; copied from R's printed %.17g output (13 Dec round, 9 December 2026)."""
import warnings

import numpy as np
import pytest

import metafor as mf

AI = np.array([4, 6, 3, 62, 33, 180.]); BI = np.array([119, 300, 228, 13536, 5036, 1361.])
CI = np.array([11, 29, 11, 248, 47, 372.]); DI = np.array([128, 274, 209, 12619, 5761, 1079.])


def test_peto_two_identical_tables_matches_r():
    p = mf.rma_peto(ai=AI[[0, 0]], bi=BI[[0, 0]], ci=CI[[0, 0]], di=DI[[0, 0]])
    assert float(p.beta[0]) == pytest.approx(-0.86038334731641941, rel=1e-12)
    assert float(p.se) == pytest.approx(0.37605596786140671, rel=1e-12)
    assert p.QE == 0 and p.QEp == 1 and p.I2 == 0 and p.H2 == 0


def test_peto_cumul_on_tied_tables_has_no_missing_step():
    idx = [0, 0, 1, 1, 2, 2]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        p = mf.rma_peto(ai=AI[idx], bi=BI[idx], ci=CI[idx], di=DI[idx])
        cu = mf.cumul(p)
    want = [-0.86038334731641941, -0.86038334731641941, -1.1525239657870774, -1.2400864988592595, -1.2385422768726466, -1.2373433142822579]
    np.testing.assert_allclose(np.asarray(cu["estimate"], float), want, rtol=1e-12)


def test_peto_gosh_on_tied_tables_has_no_missing_subset():
    idx = [0, 0, 1, 1, 2, 2]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        p = mf.rma_peto(ai=AI[idx], bi=BI[idx], ci=CI[idx], di=DI[idx])
        g = mf.gosh(p, progbar=False)
    est = np.asarray(g["res"]["estimate"], float)
    assert not np.isnan(est).any()
