"""metafor._uobyqa.minqa_uobyqa against R's minqa::uobyqa (minqa 1.2.8): every evaluated point, in order.

Oracle: tests/uobyqa_oracle.json, written by tests/uobyqa_make_oracle.R on macOS arm64 (R 4.6.0).  R records every
call of fn (minqa's check call at the start, the calls of the Fortran code, the fval call at the end) as C99 hex
doubles.  The test replays R's values: the objective handed to the port returns R's value for the k-th call and
notes the point it was asked for, so the comparison is of the optimiser alone.  The points agree to the bit where
the compiled minqa fuses multiply-adds as the translation assumes (arm64); elsewhere they agree to rounding."""
import json
import os
import platform
import sys

import numpy as np
import pytest

from metafor._bobyqa import FUSED
from metafor._uobyqa import minqa_uobyqa

ORACLE = json.load(open(os.path.join(os.path.dirname(__file__), "uobyqa_oracle.json")))
CASES = ORACLE["cases"]


def _h(v):
    return [float.fromhex(s) for s in ([v] if isinstance(v, str) else v)]


def _replay(case):
    fs = _h(case["f"])
    asked = []

    def fn(x):
        k = len(asked)
        asked.append(np.array(x, dtype=float))
        return fs[min(k, len(fs) - 1)]

    ctl = {k: (float.fromhex(v) if isinstance(v, str) else v) for k, v in dict(case["control"] or {}).items()}
    res = minqa_uobyqa(fn, _h(case["par0"]), **ctl)
    return res, asked


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
_NO_FMA = pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
    "reference recorded from R's minqa::uobyqa on arm64 macOS, where the compiled Fortran fuses multiply-adds; without that "
    "the optimiser trace differs and so does the evaluation count (x86-64 vs R: cheb6 191 vs 135, powell4 324 vs 307, "
    "rosen 120 vs 101, rosen_rho 141 vs 116)"))
_NO_FMA_IDS = {"cheb6", "powell4", "rosen", "rosen_rho"}   # the other cases agree without fused multiply-adds


@pytest.mark.parametrize("name", [pytest.param(n, marks=_NO_FMA) if n in _NO_FMA_IDS else n for n in sorted(CASES)])
def test_points_and_result(name):
    case = CASES[name]
    res, asked = _replay(case)
    xs = [np.array(_h(x)) for x in case["x"]]
    assert res["feval"] == case["feval"]
    assert res["ierr"] == case["ierr"]
    assert res["msg"] == case["msg"]
    assert len(asked) == len(xs) == case["feval"] + 2
    if FUSED:
        for k, (a, b) in enumerate(zip(asked, xs)):
            assert a.tolist() == b.tolist(), "call %d of %s" % (k + 1, name)
        assert res["par"].tolist() == _h(case["res_par"])
        assert res["fval"] == _h(case["fval"])[0]
    else:  # pragma: no cover - not arm64: two roundings where the compiled code has one
        np.testing.assert_allclose(res["par"], _h(case["res_par"]), rtol=1e-5, atol=1e-7)


def test_needs_two_parameters():
    with pytest.raises(ValueError):
        minqa_uobyqa(lambda x: float(x[0]) ** 2, [1.0])


def test_bad_radii_and_start():
    with pytest.raises(ValueError):
        minqa_uobyqa(lambda x: float(np.sum(x * x)), [1.0, 2.0], rhobeg=1e-3, rhoend=1e-2)
    with pytest.raises(ValueError):
        minqa_uobyqa(lambda x: float(np.sum(x * x)), [1.0, np.inf])

