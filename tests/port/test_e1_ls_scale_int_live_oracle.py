# SPDX-License-Identifier: GPL-2.0-or-later
"""rma.ls with scale = ~1 (case "ls-scale-int" of test_rma_uni.py) against an oracle captured from LIVE R 5.3-4 on macOS arm64, with the data and the
values at 17 significant digits (oracle-e1-ls-scale-int-live.json, made by oracle_e1/make_ls_scale_int.R; E1 integration, 17 Dec 2026).

Why a new copy: the old test (test_rma_uni.py::test_rma_case[ls-scale-int]) feeds the port the data of oracle-w2-rma.json, which holds them at 15 significant
digits; the likelihood in alpha is flat (se.alpha 0.54), and data rounded at 1e-15 move ci.ub.alpha by 1.2e-8 relative against the test's rtol of 1e-8.
That test and its oracle are untouched and STILL FAIL (1.2e-8 vs 1e-8) once rma.ls runs in R's arithmetic (py-rmals-s1-16dec).  Same checker, same tolerances
(rtol 1e-8, atol 1e-10; nothing loosened); only the oracle differs.  Mac-only (the R-order path is the default only there)."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracle_common as C  # noqa: E402
import test_rma_uni as T  # noqa: E402
from metafor import _mv_optim as mvo  # noqa: E402

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oracle_uni", "oracle-e1-ls-scale-int-live.json")
_O = C._walk(json.load(open(_P)))

pytestmark = pytest.mark.skipif(not mvo._DEFAULT_R_LINALG, reason="R's arithmetic for rma.ls is the default on macOS arm64 with Accelerate only")


def test_ls_scale_int_live_r(monkeypatch):
    monkeypatch.setitem(T.DATA, "bcg", _O["meta"]["data"]["bcg"])   # the 17-digit data of the same oracle
    probs = T.check_case(_O["cases"][0])
    assert not probs, "; ".join(probs)
