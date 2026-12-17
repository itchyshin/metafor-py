# SPDX-License-Identifier: GPL-2.0-or-later
"""selmodel() from the port's OWN ML fit against LIVE R 5.3-4 (E1 integration, 17 Dec 2026): the two cases that were strict xfails in
test_selmodel_ml_start_live_r.py (py-sel-16dec; the port's ML fit differed from R's in the last bit of beta and tau2, which selmodel() amplifies to 1e-4).
With rma_uni's R-order arithmetic as the default on macOS arm64 the two pass (rtol 1e-10, as there).  Failed before the default was switched on.
The old file is untouched; its two strict xfails now XPASS(strict) on macOS arm64 by design (the marker says to delete it).  Mac-only: elsewhere the
gap is the old one."""
import pytest

from metafor import _mv_optim as mvo

from test_selmodel_ml_start_live_r import _same, _sel, ref  # noqa: F401  (ref is a fixture)

pytestmark = pytest.mark.skipif(not mvo._DEFAULT_R_LINALG, reason="rma_uni's R-order arithmetic is the default on macOS arm64 with Accelerate only")


def test_bcg_logistic_two_sided_from_port_fit(ref):  # noqa: F811
    d = ref["bcg"]
    _same(_sel("bcg", d, "ML", "logistic", "two.sided"), d, 1e-10)


def test_tie_halfnorm_from_port_fit(ref):  # noqa: F811
    d = ref["tie"]
    _same(_sel("tie", d, "REML", "halfnorm", "greater"), d, 1e-10)
