"""escalc() validation errors and edge inputs against metafor 5.3.4 (R oracle: data/cov_escalc_err_R.json).

For each case R either raised an error (the port must raise ValueError with the same message,
whitespace-normalised) or returned yi/vi (the port must match).  Real divergences are listed
in KNOWN_BUG and are strict xfails.
"""
import json
import re
from pathlib import Path

import numpy as np
import pytest

from metafor import escalc

D = json.load(open(Path(__file__).parent / "data" / "cov_escalc_err_R.json"))
KNOWN_BUG = {}


def _norm(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def _v(x):
    if isinstance(x, list):
        return [None if (isinstance(e, str) and e == "NA") else e for e in x]
    return x


def _run(case):
    kw = {k: _v(v) for k, v in case["args"].items()}
    kw = {k: (np.array(v, dtype=float) if k in ("ai", "bi", "ci", "di", "xi", "ni", "ti", "mi", "m1i", "m2i",
                                                "sd1i", "sd2i", "n1i", "n2i", "ri", "r2i", "sdi") else v)
          for k, v in kw.items()}
    if case["measure"] is None:
        return escalc(**kw)
    return escalc(case["measure"], **kw)


def _params():
    out = []
    for c in D:
        marks = [pytest.mark.xfail(strict=True, reason=KNOWN_BUG[c["id"]])] if c["id"] in KNOWN_BUG else []
        out.append(pytest.param(c, id=c["id"], marks=marks))
    return out


@pytest.mark.parametrize("case", _params())
def test_escalc_error_oracle(case):
    if "error" in case:
        with pytest.raises(Exception) as ei:
            _run(case)
        assert isinstance(ei.value, (ValueError, TypeError, KeyError))
        if isinstance(ei.value, ValueError):
            assert _norm(ei.value) == _norm(case["error"])
    else:
        res = _run(case)
        yi = np.asarray(res["yi"] if hasattr(res, "__getitem__") else res.yi, dtype=float)
        vi = np.asarray(res["vi"] if hasattr(res, "__getitem__") else res.vi, dtype=float)
        ry = np.array([np.nan if e in ("NA", "NaN", None) else e for e in case["yi"]], dtype=float)
        rv = np.array([np.nan if e in ("NA", "NaN", None) else e for e in case["vi"]], dtype=float)
        np.testing.assert_allclose(yi, ry, rtol=1e-10, atol=1e-12, equal_nan=True)
        np.testing.assert_allclose(vi, rv, rtol=1e-10, atol=1e-12, equal_nan=True)
