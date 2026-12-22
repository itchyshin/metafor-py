# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_glmm(measure="OR", model="UM.FS"): the Wald heterogeneity test must not depend on the order of the studies.

QE.Wld is b' V^-1 b with b and V from the saturated glm().  R's vcov() of a glm is symmetric to the bit (chol2inv of
the QR factor); the matrix inverse used here is not, and with rare events its two triangles differed by 1e-6
(relative), on entries of order 7e9.  The Cholesky factor was taken from one triangle, so on the table below QE.Wld
was 1.51918317, 1.579066085, 2.376098804, 2.123581131 or missing, depending on the study order, where R gives
1.458270 in every order (R's own spread over the 16 orders: 2.2e-6, relative).  The matrix is now made symmetric
before the factorisation.

Reference: R 4.6.0, metafor 5.3-4, lme4 2.0-1, macOS arm64; hexadecimal doubles written with sprintf("%a") by

    d <- list(ai=c(3,4,18,2,6,7,2,0), bi=c(322,843,801,240,765,668,886,765), ci=c(2,1,0,2,0,3,1,3),
              di=c(366,235,670,737,567,268,266,369))
    for (s in 0:7) { o <- ((0:7 + s) %% 8) + 1; for (rv in c(FALSE, TRUE)) { oo <- if (rv) rev(o) else o
      r <- suppressWarnings(rma.glmm(measure="OR", model="UM.FS", ai=d$ai[oo], bi=d$bi[oo], ci=d$ci[oo], di=d$di[oo]))
      cat(s, rv, sprintf("%a", r$QE.Wld), "\n") } }

The counts are integers, so both sides work from the same numbers.  The bound of 5e-6 is about twice R's own spread.

Run:  python3 -m pytest tests/port/test_glmm_umfs_qewld_order_r.py"""
import warnings

import numpy as np
import pytest

from metafor.rma_glmm import rma_glmm

D = dict(ai=[3, 4, 18, 2, 6, 7, 2, 0], bi=[322, 843, 801, 240, 765, 668, 886, 765], ci=[2, 1, 0, 2, 0, 3, 1, 3],
         di=[366, 235, 670, 737, 567, 268, 266, 369])
# (rotation, reversed, R's QE.Wld)
R = [
    (0, False, "0x1.75512eaed8edfp+0"),
    (0, True, "0x1.7551266c0797ep+0"),
    (1, False, "0x1.7551266c07951p+0"),
    (1, True, "0x1.7551266c07966p+0"),
    (2, False, "0x1.7551266c07946p+0"),
    (2, True, "0x1.75510f62f4533p+0"),
    (3, False, "0x1.75512ee9a39b8p+0"),
    (3, True, "0x1.7551266c0797ep+0"),
    (4, False, "0x1.7551266c07972p+0"),
    (4, True, "0x1.7551452b5c99ep+0"),
    (5, False, "0x1.7551421ada1cfp+0"),
    (5, True, "0x1.7551266c079bp+0"),
    (6, False, "0x1.7551266c07966p+0"),
    (6, True, "0x1.7551266c0794ep+0"),
    (7, False, "0x1.7551266c07979p+0"),
    (7, True, "0x1.755110182332dp+0"),
]


def _order(s, rv):
    o = [(i + s) % 8 for i in range(8)]
    return o[::-1] if rv else o


@pytest.mark.parametrize("s,rv,r", R, ids=["rot%d%s" % (s, "-rev" if rv else "") for s, rv, _ in R])
def test_qe_wld_equals_r_in_every_study_order(s, rv, r):
    oo = _order(s, rv)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = rma_glmm(measure="OR", model="UM.FS", **{k: [v[i] for i in oo] for k, v in D.items()})
    np.testing.assert_allclose(res.QE_Wld, float.fromhex(r), rtol=5e-6)


def test_r_itself_is_stable_over_the_orders():
    v = np.array([float.fromhex(r) for _, _, r in R])
    assert (v.max() - v.min()) / v.min() < 2.5e-6
