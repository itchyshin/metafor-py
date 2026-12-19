# SPDX-License-Identifier: GPL-2.0-or-later
"""R's qt(), pt(), pbeta() (min(a, b) <= 1) and lbeta() (nmath qt.c, pt.c, pbeta.c, lbeta.c, toms708.c).

Reference values: live R 4.6.0 (macOS arm64), written as hex doubles by tests/port/data/nmath_pt_make.R
(``Rscript nmath_pt_make.R nmath_pt_R.tsv small``; 10667 rows, four values each: lower / upper tail, plain / log).
The comparison is bit for bit, so it runs only on the platform of the reference values.
"""
import gzip
import math
import os

import numpy as np
import pytest

from metafor._fma import R_FUSES

HERE = os.path.dirname(os.path.abspath(__file__))
needs_r_platform = pytest.mark.skipif(not R_FUSES, reason="reference values are from R on macOS arm64")
COMBOS = ((True, False), (False, False), (True, True), (False, True))      # (lower_tail, log_p)


def _f(v):
    return float.fromhex(v) if v not in ("Inf", "-Inf", "NaN", "NA") else float(v.replace("NA", "nan"))


def _rows(kind):
    out = []
    with gzip.open(os.path.join(HERE, "data", "nmath_pt_R.tsv.gz"), "rt") as fh:
        assert fh.readline().split("\t")[0] == "kind"
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if p[0] == kind:
                out.append([_f(v) for v in p[1:]])
    return out


def _same(a, b):
    return (a != a and b != b) or a == b


@needs_r_platform
def test_pt_equals_r_bit_for_bit():
    from metafor._nmath_pt import pt
    rows = _rows("pt")
    assert len(rows) == 5285
    bad = [(x, n, lt, lg) for x, n, _, *v in rows for (lt, lg), ref in zip(COMBOS, v)
           if not _same(pt(x, n, lt, lg), ref)]
    assert bad == []


@needs_r_platform
def test_qt_equals_r_bit_for_bit():
    from metafor._nmath_pt import qt
    rows = _rows("qt")
    assert len(rows) == 4832
    bad = []
    for p, n, _, *v in rows:
        lp = math.log(p) if p > 0 else -math.inf
        for (lt, lg), ref in zip(COMBOS, v):
            if not _same(qt(lp if lg else p, n, lt, lg), ref):
                bad.append((p, n, lt, lg))
    assert bad == []


@needs_r_platform
def test_pbeta_and_lbeta_equal_r_bit_for_bit():
    from metafor._nmath_pt import lbeta, pbeta
    rows = _rows("pbeta")
    assert len(rows) == 500
    bad = [(x, a, b, lt, lg) for x, a, b, *v in rows for (lt, lg), ref in zip(COMBOS, v)
           if not _same(pbeta(x, a, b, lt, lg), ref)]
    assert bad == []
    rows = _rows("lbeta")
    assert len(rows) == 50
    assert [(a, b) for a, b, _, v, *_ in rows if not _same(lbeta(a, b), v)] == []


def test_qt_pt_values_and_special_cases():
    from metafor._nmath_pt import bratio, pbeta, pt, qt
    # textbook values (any platform)
    assert abs(qt(0.975, 5.0) - 2.5705818356363141) < 1e-14
    assert abs(qt(0.975, 1.0) - 12.706204736174692) < 1e-12
    assert abs(qt(0.975, 2.0) - 4.3026527297494619) < 1e-14
    assert abs(qt(0.025, 30.0) + 2.0422724563012382) < 1e-14
    assert abs(pt(2.5705818356363141, 5.0) - 0.975) < 1e-15
    assert abs(pt(-1.0, 1.0) - 0.25) < 1e-15
    assert abs(qt(0.9, 0.5) - 10.270324410234281) < 1e-10          # df < 1: bisection on pt
    assert qt(0.5, 7.0) == 0.0 and pt(0.0, 7.0) == 0.5
    assert qt(0.0, 3.0) == -math.inf and qt(1.0, 3.0) == math.inf
    assert qt(0.0, 3.0, lower_tail=False) == math.inf
    assert math.isnan(qt(1.5, 3.0)) and math.isnan(qt(0.3, -1.0)) and math.isnan(qt(math.nan, 3.0))
    assert math.isnan(pt(1.0, 0.0)) and pt(math.inf, 3.0) == 1.0 and pt(-math.inf, 3.0) == 0.0
    assert abs(qt(0.975, math.inf) - 1.959963984540054) < 1e-15 and abs(qt(0.975, 1e21) - 1.959963984540054) < 1e-15
    assert abs(qt(math.log(0.975), 5.0, log_p=True) - 2.5705818356363141) < 1e-13
    # symmetric in the tails
    for df in (1.0, 2.0, 2.5, 5.0, 40.0, 333.3):
        assert qt(0.1, df) == -qt(0.1, df, lower_tail=False)
    # the incomplete beta ratio of this file covers min(a, b) <= 1 only, and says so
    assert abs(pbeta(0.3, 0.5, 4.0) - 0.89877848420613371) < 1e-14
    with pytest.raises(NotImplementedError):
        pbeta(0.3, 2.0, 3.0)
    assert bratio(0.5, 2.0, 0.3, 0.7, False)[2] == 0 and bratio(-1.0, 1.0, 0.5, 0.5, False)[2] == 1


@needs_r_platform
def test_shade_range_uses_r_qt():
    """The ends of the shaded range are R's qt(q, df) * se + pred, bit for bit (live R 4.6.0: the values below)."""
    from metafor._forest import draw_pred_distribution

    class Tr:
        def rect(self, xleft, ybottom, xright, ytop, **k):
            self.x0, self.x1, self.col = float(np.asarray(xright)[0]), float(np.asarray(xleft)[-1]), list(k["col"])

    # shade_cases row 12 of the lane's live-R table: t, pred, se, df, level and R's two critical values and colours
    pred, se, ddf, lev = (float.fromhex(v) for v in R_CASE[:4])
    tr = Tr()
    draw_pred_distribution(tr, "shade", 1.0, 0.5, pred, se, "t", ddf, None, None, np.nan, False, lev, None,
                           [-1e9, 1e9], None, ["gray40", "gray85", "gray95"], ["gray40", "gray40"], 0.2, 1.0, None,
                           None)
    assert (tr.x0.hex(), tr.x1.hex()) == (float.fromhex(R_CASE[4]).hex(), float.fromhex(R_CASE[5]).hex())
    assert (tr.col[0], tr.col[-1]) == (R_CASE[6], R_CASE[7])


R_CASE = ("0x1.9c0c3ed31670cp+1", "0x1.b81515fcb0182p-5", "0x1.98p+5", "0x1.999999999999ap-4",
          "0x1.9087312348428p+1", "0x1.a7914c82e49efp+1", "#F2F2F2", "#F1F1F1")
