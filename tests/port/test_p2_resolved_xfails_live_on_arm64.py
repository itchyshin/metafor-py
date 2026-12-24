# SPDX-License-Identifier: GPL-2.0-or-later
"""The platform-conditional strict xfails of test_r14_small.py, test_selmodel_ml_start_live_r.py and test_cov_num_prof.py
(21 Dec 2026).

Those tests carry xfail(<R-order arithmetic is off>, strict=True).  With R-order on they have no xfail and must pass;
with it off an unexpected pass fails.  The one way they could go quiet on arm64 macOS is the R-order default turning
off there (for example Accelerate's BLAS symbols no longer loading), which would turn the resolved assertions back into
expected failures without anyone seeing it.  This file fails in that case, and checks the markers themselves."""
import os
import platform
import sys

import pytest

from metafor import _mv_optim as mvo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ARM_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
ON = bool(mvo._DEFAULT_R_LINALG and mvo._R_LINALG)


@pytest.mark.skipif(not ARM_MAC, reason="arm64 macOS only")
def test_r_order_is_the_default_on_arm64_macos():
    assert mvo._DEFAULT_R_LINALG is True


def _xfail(marks):
    found = [m for m in marks if m.name == "xfail"]
    assert len(found) == 1, marks
    return found[0]


def _check(mark, active):
    """The marker is strict; it is conditional and active exactly when `active`."""
    assert mark.kwargs.get("strict") is True, mark
    assert len(mark.args) == 1 and bool(mark.args[0]) is active, mark


def test_markers_are_strict_and_off_exactly_when_r_order_is_on():
    r14 = pytest.importorskip("test_r14_small")
    sel = pytest.importorskip("test_selmodel_ml_start_live_r")
    prof = pytest.importorskip("test_cov_num_prof")
    _check(_xfail(r14.test_cumul_decimal_tie_print_matches_r.pytestmark), not ON)
    for fn in (sel.test_bcg_logistic_two_sided_from_port_fit, sel.test_tie_halfnorm_from_port_fit):
        _check(_xfail(fn.pytestmark), not ON)
    params = [m for m in prof.test_prof_known_divergence_from_r.pytestmark if m.name == "parametrize"][0].args[1]
    seen = set()
    for p in params:
        name, = p.values
        seen.add(name)
        _check(_xfail(p.marks), not (name == "pf.mv.gamma2" and ON))
    assert seen == set(prof.KNOWN)
