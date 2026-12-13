"""Bit-level checks of the RTET and SMD1/SMD1H pieces against live R (oracle_r21_escalc13/make_oracle.R).

R 4.6.0, metafor 5.3-4, mvtnorm 1.4-1 on arm64 macOS (fused multiply-add builds).  The bivariate normal
probabilities and the tetrachoric results are compared for exact equality: R's own RTET variance for tables
with a zero cell is a finite-difference Hessian of a likelihood that is flat up to rounding, so it is only
reproduced when every likelihood value is R's to the last bit.
"""
import json
import math
import platform
import warnings
from pathlib import Path

import numpy as np
import pytest

import metafor as mf
from metafor import _rtet

ORACLE = json.loads((Path(__file__).parent / "oracle_r21_escalc13" / "oracle.json").read_text())
ARM_MAC = platform.system() == "Darwin" and platform.machine() == "arm64"
bitexact = pytest.mark.skipif(not ARM_MAC, reason="oracle values are those of an arm64 macOS (fused multiply-add) R build")


def fx(s):
    return math.nan if s is None else float.fromhex(s)


@bitexact
def test_pmvnorm_cell_probs_bit_exact():
    o = ORACLE["pmvnorm"]
    bad = []
    for i, (rho, cr, cc) in enumerate(zip(o["rho"], o["cut_row"], o["cut_col"])):
        got = _rtet._cell_probs(fx(rho), fx(cr), fx(cc))
        want = tuple(fx(v) for v in o["p"][i])
        if got != want:
            bad.append(i)
    assert bad == []


@bitexact
@pytest.mark.parametrize("case", ["zero", "bundled2"])
def test_rtet_zero_cells_bit_exact(case):
    o = ORACLE["rtet"][case]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = mf.escalc("RTET", ai=o["ai"], bi=o["bi"], ci=o["ci"], di=o["di"])
    for col in ("yi", "vi"):
        got = np.asarray(res[col], dtype=float)
        want = np.array([fx(v) for v in o[col]])
        assert np.array_equal(np.isnan(got), np.isnan(want)), col
        ok = ~np.isnan(want)
        assert [v.hex() for v in got[ok]] == [v.hex() for v in want[ok]], col


@bitexact
def test_cmicalc_bit_exact():
    o = ORACLE["cmicalc"]
    mi = np.array([fx(v) for v in o["mi"]])
    for method in ("exact", "approx"):
        got = np.asarray(mf.cmicalc(mi, method), dtype=float)
        want = np.array([fx(v) for v in o[method]])
        bad = [(mi[i], got[i].hex(), want[i].hex()) for i in range(len(mi)) if got[i] != want[i]]
        assert bad == [], (method, bad[:5])


@bitexact
@pytest.mark.parametrize("measure", ["SMD1", "SMD1H"])
def test_smd1_large_groups_bit_exact(measure):
    o = ORACLE[measure]
    args = {k: o[k] for k in ("m1i", "m2i", "sd2i", "n1i", "n2i")}
    if measure == "SMD1H":
        args["sd1i"] = o["sd1i"]
    res = mf.escalc(measure, **args)
    for col in ("yi", "vi"):
        got = [float(v).hex() for v in np.asarray(res[col], dtype=float)]
        assert got == [fx(v).hex() for v in o[col]], col
