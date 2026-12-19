# SPDX-License-Identifier: GPL-2.0-or-later
"""R's dt() (nmath/dt.c, bd0.c, stirlerr.c) and the predictive-distribution shading that uses it.

Reference values: live R 4.6.0 (macOS arm64), written as hex doubles by tests/port/data/nmath_dt_make.R
(``Rscript nmath_dt_make.R nmath_dt_R.tsv small``; 1616 rows).  The comparison is bit for bit, so it runs only on
the platform of the reference values (R's C code is contracted into fused multiply-adds there).
"""
import gzip
import math
import os

import numpy as np
import pytest

import metafor as mf
from metafor._fma import R_FUSES

HERE = os.path.dirname(os.path.abspath(__file__))
needs_r_platform = pytest.mark.skipif(not R_FUSES, reason="reference values are from R on macOS arm64")


def _rows():
    with gzip.open(os.path.join(HERE, "data", "nmath_dt_R.tsv.gz"), "rt") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        assert head[:4] == ["x", "n", "dt", "ldt"]
        return [[float.fromhex(v) if v not in ("Inf", "-Inf", "NaN", "NA") else float(v.replace("NA", "nan"))
                 for v in line.rstrip("\n").split("\t")] for line in fh]


def _same(a, b):
    return (a != a and b != b) or (a == b and math.copysign(1.0, a) == math.copysign(1.0, b))


@needs_r_platform
def test_dt_equals_r_bit_for_bit():
    from metafor._nmath_dt import dt
    rows = _rows()
    assert len(rows) == 1616
    bad = [(x, n) for x, n, d, ld, *_ in rows if not _same(dt(x, n), d)]
    assert bad == []
    bad = [(x, n) for x, n, d, ld, *_ in rows if not _same(dt(x, n, True), ld)]
    assert bad == []


@needs_r_platform
def test_dnorm_equals_r_bit_for_bit():
    from metafor._nmath_gamma import dnorm
    rows = _rows()
    assert [r[0] for r in rows if not _same(dnorm(r[0], 0.0, 1.0, False), r[4])] == []
    assert [r[0] for r in rows if not _same(dnorm(r[0], -0.98, 0.49, False), r[5])] == []


def test_dt_special_values():
    from metafor._nmath_dt import dt, dt_vec
    assert math.isnan(dt(math.nan, 3.0)) and math.isnan(dt(1.0, math.nan))
    assert math.isnan(dt(1.0, 0.0)) and math.isnan(dt(1.0, -2.0))
    assert dt(math.inf, 3.0) == 0.0 and dt(-math.inf, 3.0, True) == -math.inf
    assert abs(dt(0.3, math.inf) - 0.38138781546052414) < 1e-16
    v = dt_vec(np.array([-1.0, 0.0, 1.0]), 5.0)
    assert v.shape == (3,) and v[0] == v[2] == dt(1.0, 5.0) and v[1] == dt(0.0, 5.0)
    # a density: close to the textbook formula
    ref = math.gamma(3.0) / (math.sqrt(5.0 * math.pi) * math.gamma(2.5)) * (1 + 1.0 / 5.0) ** -3.0
    assert abs(dt(1.0, 5.0) - ref) < 1e-15


@needs_r_platform
def test_addpoly_shade_knha_end_colours_match_r():
    """R (live, 5.3-4): the first and the last of the 10000 shading rectangles of
    addpoly(<DL fit with test='knha' of the first six BCG trials>, predstyle='shade') are '#F2F2F2' and '#F1F1F1':
    the intensity is exactly 1 at the smaller of the two end densities and 1 - 2^-53 at the other, and rgb()
    truncates.  Which end is the smaller one is decided by the last bits of dt()."""
    ai = np.array([4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27.])
    bi = np.array([119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886.])
    ci = np.array([11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29.])
    di = np.array([128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825.])
    u = mf.rma(measure="RR", method="DL", ai=ai, bi=bi, ci=ci, di=di)
    u6 = mf.rma(measure="RR", method="DL", test="knha", ai=ai[:6], bi=bi[:6], ci=ci[:6], di=di[:6])
    fo = mf.forest(u, addfit=False, ylim=[-3, 16], rows=list(range(3, 16)), draw=False)
    n0 = len(fo["trace"].records)
    out = mf.addpoly(u6, row=1, predstyle="shade", trace=fo["trace"], draw=False)
    rects = [r for r in out["trace"].records[n0:] if r["fn"] == "rect" and np.size(r["args"]["col"]) > 1000]
    assert len(rects) == 1
    col = list(rects[0]["args"]["col"])
    assert len(col) == 10000
    assert (col[0], col[-1]) == ("#F2F2F2", "#F1F1F1")
