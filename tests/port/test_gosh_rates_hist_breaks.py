# SPDX-License-Identifier: GPL-2.0-or-later
"""gosh() for rma.mh fits of person-time data (IRR, IRD) and hist() with breaks "Scott" / "FD".

Oracle values come from R 5.3-4 metafor (dat.nielweise2008, 511 exact subsets; set.seed(8), subsets=200) and
from R 4.6.0 hist(), grDevices::nclass.scott() and nclass.FD()."""
import sys
import warnings

import numpy as np
import pytest

from metafor.gosh_plot import gosh
from metafor.r_sample import dbinom
from metafor.r_graphics_funs import nclass_fd, nclass_scott, r_hist
from metafor.rma_mh_peto import rma_mh

X1 = [7, 8, 3, 6, 1, 1, 17, 3, 2]
T1 = [1344, 1600, 12012, 1536, 370, 729, 6760, 1107, 320]
X2 = [11, 8, 14, 10, 1, 8, 15, 7, 3]
T2 = [1988, 1461, 10962, 1503, 483, 913, 6840, 1015, 440]

# measure: (sum estimate, sum QE, sum I2) over all 511 subsets; same for the 200 random subsets and their
# first three estimates
EXACT = {"IRR": (-233.546638285577, 2167.04225171924, 9904.25068660055),
         "IRD": (-0.614345387111855, 1865.02773213109, 7482.75298496448)}
RAND = {"IRR": (-83.510675786712, 772.838405600571, 3608.31448536146,
                [-0.090882496477173, -0.0870113769896297, 0.266513648014303]),
        "IRD": (-0.209537173293289, 666.395148597942, 2610.01839239036,
                [-0.000475701574264203, -0.000568181818181818, 0.000632309327961502])}


# dbinom(1:9, 9, 0.5) of the R build the random-subset values above come from (R 4.6.0, arm64).  R's values differ
# in the last bit on x86-64, which changes the subsets R draws there; on such a machine the test hands these
# probabilities to gosh() so that the same subsets are drawn (tests/port/test_plots_pygap3.py checks the draws of
# each machine type against R on that machine type).
ARM64_PROB = [float.fromhex(h) for h in (
    "0x1.2000000000004p-6", "0x1.2p-4", "0x1.5000000000004p-3", "0x1.f800000000001p-3", "0x1.f800000000001p-3",
    "0x1.5000000000004p-3", "0x1.2p-4", "0x1.1ffffffffffffp-6", "0x1p-9")]


def _fit(measure):
    return rma_mh(x1i=X1, x2i=X2, t1i=T1, t2i=T2, measure=measure)


@pytest.mark.parametrize("measure", ["IRR", "IRD"])
def test_gosh_mh_rates_exact(measure):
    g = gosh(_fit(measure), progbar=False)
    r = g.res
    assert len(r["estimate"]) == 511 and g.incl.shape == (511, 9) and g.fit.all()
    np.testing.assert_allclose([r["estimate"].sum(), r["QE"].sum(), r["I2"].sum()], EXACT[measure], rtol=1e-10)


@pytest.mark.parametrize("measure", ["IRR", "IRD"])
def test_gosh_mh_rates_random(measure):
    same = [dbinom(x, 9, 0.5) for x in range(1, 10)] == ARM64_PROB
    g = gosh(_fit(measure), subsets=200, seed=8, progbar=False, _prob=None if same else ARM64_PROB)
    r = g.res
    s_est, s_qe, s_i2, first = RAND[measure]
    assert len(r["estimate"]) == 200
    np.testing.assert_allclose([r["estimate"].sum(), r["QE"].sum(), r["I2"].sum()], [s_est, s_qe, s_i2], rtol=1e-10)
    np.testing.assert_allclose(r["estimate"][:3], first, rtol=1e-10)


def test_gosh_failed_fits_are_reported():
    # an object whose refit data are unusable: every subset raises, and the error text is part of the message
    x = _fit("IRR")
    x.outdat_f = {"ai": x.outdat_f["x1i"]}      # missing the rate data the refit needs
    with pytest.raises(ValueError, match=r"All model fits failed\. First error: KeyError"):
        gosh(x, progbar=False)


# nclass values and the hist() breaks and counts of R 4.6.0
HIST_CASES = [
    ([0.1, 0.5, 0.52, 0.9, 1.3, 2.2, 2.4, 3.1, 3.3, 4.8, 7.7, 8.1], 2, 4,
     [0, 5, 10], [10, 2], [0, 2, 4, 6, 8, 10], [5, 4, 1, 1, 1]),
    ([1, 1, 1, 1, 1, 1, 2, 2, 3, 10.123456, 4, 4], 3, 5,
     [0, 5, 10, 15], [11, 0, 1], [0, 2, 4, 6, 8, 10, 12], [8, 3, 0, 0, 0, 1]),
    ([5] * 11 + [6], 3, 7,
     [5, 5.5, 6], [11, 1], [5, 5.2, 5.4, 5.6, 5.8, 6], [11, 0, 0, 0, 1]),
]


@pytest.mark.parametrize("x,ns,nf,bs,cs,bf,cf", HIST_CASES)
def test_hist_scott_fd(x, ns, nf, bs, cs, bf, cf):
    assert nclass_scott(np.array(x)) == ns
    assert nclass_fd(np.array(x)) == nf
    h = r_hist(x, "Scott")
    np.testing.assert_allclose(h["breaks"], bs, rtol=1e-12)
    assert list(h["counts"]) == cs
    for key in ("FD", "fd", "Freedman-Diaconis", "freedman"):
        h = r_hist(x, key)
        np.testing.assert_allclose(h["breaks"], bf, rtol=1e-12)
        assert list(h["counts"]) == cf
    with pytest.raises(ValueError, match="should be one of"):
        r_hist(x, "nope")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
