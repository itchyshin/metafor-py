# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.0-1 cross-check: conv_fivenum (7 five-number summaries x 7 methods x norm/lnorm) against
oracle_r50/conv_fivenum_helper.json (metafor 5.0-1; make_conv_fivenum_helper.R; hand-made data).
Tolerance 1e-8 relative (atol 1e-12); nothing loosened, failures are recorded and listed.  No pytest needed:
run `python tests/port/test_r50_conv_fivenum_helper.py` (also collected by pytest, one test per method/dist).
The oracle script called conv.fivenum(..., test=FALSE) (R's default is test=TRUE, which returns NA for rows
failing the skewness test), so the Python call passes test=False to match.
Oracle cases with ok=false because R packages estmeansd / metaBLUE were missing when the oracle was made are not
comparable here (PYFIX17 ported those methods; they are checked against fresh R in test_pyfix17_fivenum.py): they
are reported as SKIPPED (PYFIX18; before, they counted as passes without checking anything).
Other ok=false cases must raise in Python too."""
import json
import os
import warnings

import numpy as np
import pytest

from metafor.conv import conv_fivenum

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_r50", "conv_fivenum_helper" + os.environ.get("METAFOR_ORACLE_SUFFIX", "") + ".json")))
IN, OUT = O["inputs"], O["outputs"]
RT, AT = 1e-8, 1e-12
CASES = ["%s|%s" % (m, d) for d in IN["dists"] for m in IN["methods"]]


def num(v):
    return np.array([np.nan if x in ("NA", None) else float(x) for x in v], dtype=float)


def col(res, name):
    try:
        v = res[name]
    except Exception:  # noqa: BLE001
        v = getattr(res, name)
    return np.asarray(v, dtype=float).ravel()


def check_one(key):
    method, dist = key.split("|")
    exp = OUT[key]
    grid = IN["grid"]
    if dist == "lnorm":
        grid = [g for g in grid if g["min"] > 0]
    kw = {k: [g[k] for g in grid] for k in ("min", "q1", "median", "q3", "max", "n")}
    if not exp["ok"]:
        if str(exp.get("error", "")).startswith("Please install the "):
            return None, "R package missing in the 5.0-1 oracle; see test_pyfix17_fivenum.py"
        try:
            conv_fivenum(method=method, dist=dist, test=False, **kw)
        except Exception as ex:  # noqa: BLE001
            return True, "R errored (%s); Python raised %s" % (exp["error"], type(ex).__name__)
        return False, "R errored (%s) but Python returned a result" % exp["error"]
    res = conv_fivenum(method=method, dist=dist, test=False, **kw)
    bad = []
    for nm in ("mean", "sd"):
        e, g = num(exp[nm]), col(res, nm)
        if e.shape != g.shape:
            bad.append("%s length %s vs %s" % (nm, g.shape, e.shape))
            continue
        for i, (a, b) in enumerate(zip(e, g)):
            if np.isnan(a) and np.isnan(b):
                continue
            if np.isnan(a) != np.isnan(b) or abs(a - b) > AT + RT * abs(a):
                bad.append("%s[%d] R=%r py=%r" % (nm, i + 1, a, b))
    return (not bad), "; ".join(bad) if bad else "ok"


@pytest.mark.parametrize("key", CASES)
def test_conv_fivenum(key):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            ok, msg = check_one(key)
        except Exception as ex:  # noqa: BLE001
            ok, msg = False, "%s: %s" % (type(ex).__name__, ex)
    if ok is None:
        pytest.skip(msg)
    assert ok, "%s %s" % (key, msg)


def main():
    npass, nfail, fails = 0, 0, []
    for key in CASES:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                ok, msg = check_one(key)
            except Exception as ex:  # noqa: BLE001
                ok, msg = False, "%s: %s" % (type(ex).__name__, ex)
        print("%-4s %-14s %s" % ("skip" if ok is None else ("ok" if ok else "FAIL"), key, msg))
        if ok is None:
            continue
        if ok:
            npass += 1
        else:
            nfail += 1
            fails.append("%s: %s" % (key, msg))
    print("\nR 5.0-1 conv_fivenum: %d passed, %d failed of %d" % (npass, nfail, npass + nfail))
    for f in fails:
        print("  FAILED", f)


if __name__ == "__main__":
    main()
