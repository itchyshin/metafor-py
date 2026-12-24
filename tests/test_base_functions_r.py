"""Package calls that replaced hand-written R base/stats helpers, checked against R 5.3-4 oracles.

Oracle values were produced with metafor 5.3-4 first on .libPaths() (R stats::quantile, stats::binom.test):
    set.seed(2026); x <- round(rnorm(37), 4); x[c(5, 19)] <- NA
    (and tests/port/oracle_basefn/make_quantile_oracle.R for the 1,320-case quantile oracle)
    quantile(x, p, na.rm = TRUE); y <- round(rexp(8), 3); quantile(y, p)
    binom.test(x, n, p, alternative = a)$p.value
See planning/overnight/BASEFN-PY.md for the audit that chose these replacements.
"""

import math
import os

import numpy as np
import pytest

from metafor._rhelp import quantile7
from metafor.bias_tests import _binom_test

NA = math.nan
P = [0, 0.025, 0.1, 0.25, 0.5, 0.75, 0.9, 0.975, 1]

X = [0.5206, -1.0797, 0.1392, -0.0847, NA, -2.5161, -0.7351, -1.0201, 0.1136, -0.4738, -0.4082,
     -0.7304, -0.2214, -0.2258, -2.5469, 1.347, 0.6164, 0.2176, NA, 0.6897, -0.3287, -0.1647, -1.392,
     1.4658, 0.0482, 1.9081, 1.7309, 0.0581, 0.6453, 1.7256, -0.529, 0.1664, -0.2547, 0.3328, 0.1824,
     1.1646, 0.5935]
QX = [-2.5468999999999999, -2.5207199999999998, -1.05586, -0.441, 0.058099999999999999,
      0.60494999999999999, 1.4182800000000002, 1.7574799999999997, 1.9080999999999999]
Y = [1.876, 0.265, 0.436, 0.084, 2.024, 0.086, 0.563, 0.079]
QY = [0.079000000000000001, 0.079875000000000002, 0.082500000000000004, 0.085500000000000007,
      0.35050000000000003, 0.89124999999999988, 1.9203999999999999, 1.9981, 2.024]


@pytest.mark.parametrize("x, q", [(X, QX), (Y, QY)])
def test_quantile7_matches_r_quantile_type7(x, q):
    """R quantile(x, p, na.rm=TRUE) (type 7) == _rhelp.quantile7, bit for bit (the shared helper used by
    print.gosh.rma, print.tes, plot.permutest, plot.vif, qqnorm envelopes, the selmodel plot CI and rma.mv rho.init)."""
    got = quantile7(np.array(x), P, na_rm=True)
    assert got.tolist() == q
    for p, qi in zip(P, q):                       # scalar form used by print.gosh.rma
        assert quantile7(np.array(x), p, na_rm=True) == qi


def _oracle_cases():
    path = os.path.join(os.path.dirname(__file__), "port", "oracle_basefn", "quantile7.txt")
    with open(path) as fh:
        lines = [ln.split() for ln in fh if not ln.startswith("#")]
    out = []
    for ln in lines:
        block, n = ln[0], int(float.fromhex(ln[1]))
        x = [math.nan if v == "NA" else float.fromhex(v) for v in ln[2:2 + n]]
        q = [float.fromhex(v) for v in ln[2 + n:]]
        out.append((block, x, q))
    return out


QP = [0, 0.025, 0.1, 0.25, 0.333, 0.5, 0.7, 0.75, 0.9, 0.975, 1]


def test_quantile7_oracle_zero_ulp():
    """1,320 cases (120 simulated vectors x 11 probabilities, the same draws as Metafor.jl's oracle) plus 660
    na.rm=TRUE cases: quantile7 equals R exactly (zero ulp), where np.nanquantile differed in 207 of the 1,320."""
    cases = _oracle_cases()
    b1 = [c for c in cases if c[0] == "1"]
    b2 = [c for c in cases if c[0] == "2"]
    assert len(b1) * len(QP) == 1320 and len(b2) * len(QP) == 660
    bad = []
    for block, x, q in cases:
        got = quantile7(np.array(x), QP, na_rm=(block == "2"))
        bad += [(block, len(x), p, g, r) for p, g, r in zip(QP, got.tolist(), q) if g != r]
    assert not bad, bad[:5]


def test_quantile7_na_without_na_rm_errors_like_r():
    with pytest.raises(ValueError, match="na.rm"):
        quantile7([1.0, math.nan, 2.0], 0.5)


BINOM = {  # (x, n, p): (two.sided, less, greater)
    (7, 20, 0.5): (0.26317596435546875, 0.13158798217773438, 0.94234085083007812),
    (13, 27, 0.5): (1.0, 0.50000000000000022, 0.649445980787277),
    (3, 11, 0.4): (0.54278612992000019, 0.29628426239999989, 0.88108318720000001),
    (0, 9, 0.3): (0.06564844899999997, 0.040353607, 1.0),
    (15, 15, 0.5): (6.103515625e-05, 1.0, 3.0517578125e-05),
    (4, 30, 0.137): (1.0, 0.60606031839971164, 0.60334743792902978),
    (22, 40, 0.71): (0.035055275544381377, 0.022877799129264131, 0.98986852885656962),
}


@pytest.mark.parametrize("args", list(BINOM))
def test_binom_test_matches_r(args):
    """R binom.test(x, n, p, alternative)$p.value == scipy.stats.binomtest via _binom_test."""
    for alt, expected in zip(["two.sided", "less", "greater"], BINOM[args]):
        assert _binom_test(*args, alt) == pytest.approx(expected, rel=1e-12, abs=1e-15)
    # fsn passes integer-valued floats (kpos + fsnum / 2 with fsnum even)
    x, n, p = args
    assert _binom_test(float(x), float(n), p) == pytest.approx(BINOM[args][0], rel=1e-12, abs=1e-15)


def test_binom_test_non_integer_errors_like_r():
    with pytest.raises(ValueError, match="nonnegative and integer"):
        _binom_test(2.5, 10, 0.5)
