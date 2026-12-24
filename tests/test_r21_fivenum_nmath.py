"""R's qgamma() and the nmath routines it calls (metafor._nmath_gamma), bit for bit against live R 4.6.0.

Oracle: tests/oracle_r21_fivenum/nmath_oracle.json, made by make_nmath_oracle.R (values as C99 hex floats).  The
R build compared with is arm64 macOS (Apple clang, fused multiply-add contraction); off arm64 the last bit of some
values can differ, so the bitwise checks are skipped there and a 1e-14 relative check is used instead.
"""
import json
import math
import os
import platform
import sys

import pytest

from metafor import _nmath_gamma as G

HERE = os.path.dirname(__file__)
ORACLE = json.load(open(os.path.join(HERE, "oracle_r21_fivenum", "nmath_oracle.json")))
BITWISE = platform.machine().lower() in ("arm64", "aarch64") and platform.system() == "Darwin"


def fx(s):
    if s in ("NaN", "NA"):
        return math.nan
    if s == "Inf":
        return math.inf
    if s == "-Inf":
        return -math.inf
    return float.fromhex(s)


def _check(got, exp, what):
    bad = []
    for i, (g, e) in enumerate(zip(got, exp)):
        if g != g and e != e:
            continue
        if BITWISE:
            ok = g == e
        else:
            ok = g == e or (math.isfinite(e) and abs(g - e) <= 1e-14 * abs(e))
        if not ok:
            bad.append((i, g, e))
    assert not bad, f"{what}: {len(bad)} of {len(exp)} differ from R, first {bad[:3]}"


def test_lgammafn_gammafn():
    L = ORACLE["lgamma"]
    x = [fx(v) for v in L["x"]]
    _check([G.lgammafn(v) for v in x], [fx(v) for v in L["lgamma"]], "lgammafn")
    xg = [v for v in x if v < 170]
    _check([G.gammafn(v) for v in xg], [fx(v) for v in L["gamma"]], "gammafn")


@pytest.mark.parametrize("key,lower,logp", [("p", True, False), ("p_log", True, True), ("p_upper", False, False),
                                            ("p_upper_log", False, True)])
def test_pnorm(key, lower, logp):
    N = ORACLE["norm"]
    z = [fx(v) for v in N["z"]]
    _check([G.pnorm(v, 0., 1., lower, logp) for v in z], [fx(v) for v in N[key]], "pnorm " + key)


def test_dnorm_qnorm():
    N = ORACLE["norm"]
    z = [fx(v) for v in N["z"]]
    _check([G.dnorm(v, 0., 1., False) for v in z], [fx(v) for v in N["d"]], "dnorm")
    _check([G.dnorm(v, 0., 1., True) for v in z], [fx(v) for v in N["d_log"]], "dnorm log")
    qp = [fx(v) for v in N["qp"]]
    _check([G.qnorm(v, 0., 1., True, False) for v in qp], [fx(v) for v in N["q"]], "qnorm")


# Strict xfail on x86-64 Linux: one of the 4000 values (index 333, x = 0x1.ec91204f70f77p-1, shape = 0x1.bf78465a1d797p+6) is
# -4.8125946914940226e-185 in R on arm64 macOS (the oracle) and -4.8125946914942963e-185 in R 4.6.1 on x86-64 Linux (Totoro, 21 Dec 2026);
# the port gives the Linux value bit for bit there (5.7e-14 relative from the oracle, above the 1e-14 of this file).
_LINUX_X86_64 = sys.platform.startswith("linux") and platform.machine() == "x86_64"
_PGAMMA_LINUX = pytest.mark.xfail(_LINUX_X86_64, strict=True, reason=(
    "reference recorded from R on arm64 macOS; R on x86-64 Linux gives -4.8125946914942963e-185 for value 333 where the oracle has "
    "-4.8125946914940226e-185, and the port equals the Linux R value"))


@pytest.mark.parametrize("key,lower,logp", [("lower", True, False), ("upper", False, False), ("lower_log", True, True),
                                            pytest.param("upper_log", False, True, marks=[_PGAMMA_LINUX])])
def test_pgamma(key, lower, logp):
    P = ORACLE["pgamma"]
    x = [fx(v) for v in P["x"]]
    sh = [fx(v) for v in P["shape"]]
    _check([G.pgamma(a, b, 1.0, lower, logp) for a, b in zip(x, sh)], [fx(v) for v in P[key]], "pgamma " + key)


def test_dgamma():
    P = ORACLE["pgamma"]
    x = [fx(v) for v in P["x"]]
    sh = [fx(v) for v in P["shape"]]
    _check([G.dgamma(a, b, 1.0, False) for a, b in zip(x, sh)], [fx(v) for v in P["d"]], "dgamma")
    _check([G.dgamma(a, b, 1.0, True) for a, b in zip(x, sh)], [fx(v) for v in P["d_log"]], "dgamma log")


def test_qgamma_rate_parametrisation():
    """R's qgamma(p, shape, rate) is C qgamma(p, shape, scale = 1/rate); 4000 random (p, shape, rate) with shape and
    rate in [0.001, 100] (the box of estmeansd's gamma fit) and the probabilities qe.fit uses."""
    Q = ORACLE["qgamma"]
    p = [fx(v) for v in Q["p"]]
    s = [fx(v) for v in Q["shape"]]
    r = [fx(v) for v in Q["rate"]]
    _check([G.qgamma(a, b, 1 / c) for a, b, c in zip(p, s, r)], [fx(v) for v in Q["q"]], "qgamma")


def test_qgamma_boundaries():
    assert G.qgamma(0.0, 2.0, 1.0) == 0.0
    assert G.qgamma(1.0, 2.0, 1.0) == math.inf
    assert math.isnan(G.qgamma(-0.1, 2.0, 1.0))
    assert math.isnan(G.qgamma(0.5, -1.0, 1.0))
    assert G.qgamma(0.5, 0.0, 1.0) == 0.0


def test_scipy_stand_in_was_not_bitwise():
    """The old stand-in (scipy gammaincinv) does not reproduce R's qgamma on this grid: guards against putting it
    back.  Skipped when scipy is absent."""
    sp = pytest.importorskip("scipy.special")
    Q = ORACLE["qgamma"]
    p = [fx(v) for v in Q["p"]][:1000]
    s = [fx(v) for v in Q["shape"]][:1000]
    r = [fx(v) for v in Q["rate"]][:1000]
    exp = [fx(v) for v in Q["q"]][:1000]
    old = [float(sp.gammaincinv(b, a)) * (1 / c) for a, b, c in zip(p, s, r)]
    assert sum(1 for g, e in zip(old, exp) if g != e) > 100
