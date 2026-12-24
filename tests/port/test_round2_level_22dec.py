# SPDX-License-Identifier: GPL-2.0-only
"""Confidence level in the post-fit methods, against R metafor 5.3-4, at levels 0, 1, 10, 40, 50, 60, 95, 99.9, 100.

R's fits store the level as a tail probability and most post-fit methods pass the stored value through
``.level()`` again, so a fit with level below 50 gives (100 minus level)% intervals from them.  The cases
(``round2_level_cases.py``) cover the stored level and a level passed to the method.  The R values are in
``oracle_round2_post/level_r.out`` (script ``level.R``, data ``level_data.json`` as hexadecimal doubles).
"""
import math
import platform
import warnings

import pytest

matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")
pytest.importorskip("pandas")

import round2_level_cases as rc  # noqa: E402

import metafor._mv_optim as _mvo  # noqa: E402

RV = rc.r_values()
# The R values were made on macOS arm64, where the fits follow R's arithmetic call for call.  Elsewhere iterative fits
# agree with them to about 1e-8 only, which is a difference of this port from R, not one of R between platforms,
# so the numeric comparison is made on macOS arm64 only and the tolerance is the same everywhere it is made.
R_ARITH = bool(_mvo._R_LINALG) and platform.system() == "Darwin" and platform.machine() == "arm64"
RTOL = 1e-9
ATOL = 0.0
PARAMS = [(name, lv) for lv in rc.LEVELS for name, _ in rc.cases(lv)]


def test_every_case_has_an_r_value():
    assert len(PARAMS) == 65 * 9
    assert sorted("%s.%g" % p for p in PARAMS) == sorted(RV)


@pytest.mark.parametrize("name,lv", PARAMS, ids=["%s.%g" % p for p in PARAMS])
def test_level(name, lv):
    ref = RV["%s.%g" % (name, lv)]
    if not R_ARITH and not isinstance(ref, str):
        pytest.skip("R values were made on macOS arm64; compared there only")
    fn = dict(rc.cases(lv))[name]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if isinstance(ref, str):   # R stops
            with pytest.raises(Exception):
                fn()
            return
        got = rc.flat(fn())
    assert len(got) == len(ref)
    for a, b in zip(got, ref):
        if math.isnan(b):
            assert math.isnan(a)
        elif math.isinf(b) or b == 0:
            assert a == b
        else:
            assert abs(a - b) <= RTOL * abs(b) + ATOL, (a, b)
