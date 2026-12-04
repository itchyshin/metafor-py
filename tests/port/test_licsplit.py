# SPDX-License-Identifier: GPL-2.0-only
"""The estmeansd translation is the optional add-on metafor-estmeansd (GPL-3.0-or-later). conv_fivenum methods "qe",
"bc" and "mln" import it lazily; without it they raise an ImportError that names the add-on and the pip command."""
import sys

import numpy as np
import pytest

import metafor as mf


def _call(method):
    return mf.conv_fivenum(min=[1.0], q1=[2.0], median=[3.0], q3=[4.5], max=[8.0], n=[40], method=method)


@pytest.mark.parametrize("method", ["qe", "bc", "mln"])
def test_missing_addon_message(method, monkeypatch):
    for k in [k for k in sys.modules if k == "metafor_estmeansd" or k.startswith("metafor_estmeansd.")]:
        monkeypatch.delitem(sys.modules, k)
    monkeypatch.setitem(sys.modules, "metafor_estmeansd", None)  # blocks the import (ImportError)
    with pytest.raises(ImportError) as ei:
        _call(method)
    msg = str(ei.value)
    assert "metafor-estmeansd" in msg and "pip install" in msg and "addons/estmeansd" in msg


def test_blue_does_not_need_the_addon(monkeypatch):
    ref = _call("blue")
    monkeypatch.setitem(sys.modules, "metafor_estmeansd", None)
    out = _call("blue")  # no ImportError, same numbers
    np.testing.assert_array_equal(np.asarray(out["mean"], dtype=float), np.asarray(ref["mean"], dtype=float))
    np.testing.assert_array_equal(np.asarray(out["sd"], dtype=float), np.asarray(ref["sd"], dtype=float))
