# SPDX-License-Identifier: GPL-2.0-or-later
"""rma.ls with scale = ~1 (case "ls-scale-int" of test_rma_uni.py) against an oracle captured from LIVE R 5.3-4 on macOS arm64, with the data and the
values at 17 significant digits (oracle-e1-ls-scale-int-live.json, made by oracle_e1/make_ls_scale_int.R; E1 integration, 17 Dec 2026).

The archived result was produced from full-precision data while its inputs are stored at 15 significant
digits. The original test also uses this live reference on macOS arm64 with R-order arithmetic. This check
runs the same comparator directly with the inputs and fit serialized together.
"""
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
