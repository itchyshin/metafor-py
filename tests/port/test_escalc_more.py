# SPDX-License-Identifier: GPL-2.0-or-later
"""Supplemental escalc() oracle: every measure x vtype x correct, count measures x add/to/drop00.

Oracle: tests/port/oracle_escalc_more/oracle_escalc_more.json, written by gen_oracle.R in the same folder
(real R metafor 5.3-4, simulated inputs). yi and vi are compared at rtol 1e-10 with exact NA positions;
recorded R errors must raise ValueError with the same message (whitespace-normalised).
"""
import json
import os
import warnings

import numpy as np
import pytest

from metafor.escalc import NA as RNA, escalc

ORACLE = os.path.join(os.path.dirname(__file__), "oracle_escalc_more", "oracle_escalc_more.json")
with open(ORACLE) as fh:
    CASES = json.load(fh)["cases"]

RTOL, ATOL = 1e-10, 1e-12

# Documented exception (R-side numerical defect, not a port bug): UCOR study 7 (ri = -0.053, ni = 18) needs
# 2F1(1/2, 1/2; 8; 1 - ri^2) with x = 0.997191. R calls gsl::hyperg_2F1 (gsl 2.1-9), which returns 1.0370573,
# larger than 2F1(1/2, 1/2; 8; 1) = Gamma(8)Gamma(7)/Gamma(7.5)^2 = 1.0363284; a series with positive terms
# cannot exceed its value at x = 1, so gsl is wrong here (c - a - b = 7 is an integer and x is near 1).
# A 50-digit series gives 1.03620720111444284862, which scipy and the port reproduce to 1e-16. The same gsl
# error hits vtype="UB" (2F1(1, 1; 9; x): gsl 1.1460765, 50-digit 1.1423227) and spills into every row for
# vtype="AV" (weighted mean of yi, about 1e-6 relative). For these cells we check the port against the
# 50-digit values (rtol 1e-13) and only require R's numbers within the size of the gsl error.
GSL_ROW = 6                                                         # 0-based row of study 7
YI_ROW7 = -0.053 * 1.0362072011144428486165224883740072446290374361161
VI_UB_ROW7 = 0.070935385832484374216129585633132823105413307466465


def _gsl_case(case):
    return case["measure"] == "UCOR" and "error" not in case and case["args"]["ni"][GSL_ROW] == 18


def _gsl_rtol(case, col):
    """Per-row rtol vector against R for the documented UCOR cells."""
    k = len(case[col])
    rt = np.full(k, RTOL)
    vt = case["opts"].get("vtype", "LS")
    vts = vt if isinstance(vt, list) else [vt] * k
    if col == "yi":
        rt[GSL_ROW] = 1e-3
    else:
        if "AV" in vts:
            rt[:] = 1e-5
        rt[GSL_ROW] = 6e-2 if vts[GSL_ROW] in ("UB", "AV") else 1e-3
    return rt


def _arg(v):
    if isinstance(v, list):
        if all(isinstance(x, str) or x is None for x in v) and any(isinstance(x, str) for x in v):
            return v
        return np.array([RNA if x is None else x for x in v], dtype=float)   # R's NA, not a plain NaN
    return v


def _num(x):
    return np.array([np.nan if v is None else v for v in x], dtype=float)


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_escalc_more(case):
    kw = {k: _arg(v) for k, v in case["args"].items()}
    kw.update(case["opts"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if "error" in case:
            with pytest.raises(ValueError) as ei:
                escalc(case["measure"], **kw)
            assert " ".join(str(ei.value).split()) == " ".join(case["error"].split())
            return
        res = escalc(case["measure"], **kw)
    for col in ("yi", "vi"):
        got = np.asarray(res[col], dtype=float)
        exp = _num(case[col])
        assert (np.isnan(got) == np.isnan(exp)).all(), "%s NA positions: %s vs %s" % (col, got, exp)
        ok = ~np.isnan(exp)
        rt = _gsl_rtol(case, col) if _gsl_case(case) else np.full(len(exp), RTOL)
        assert (np.abs(got[ok] - exp[ok]) <= ATOL + rt[ok] * np.abs(exp[ok])).all(), \
            "%s: got %r want %r" % (col, got.tolist(), exp.tolist())
    if _gsl_case(case):
        vt = case["opts"].get("vtype", "LS")
        np.testing.assert_allclose(np.asarray(res["yi"], dtype=float)[GSL_ROW], YI_ROW7, rtol=1e-13)
        if (vt[GSL_ROW] if isinstance(vt, list) else vt) == "UB":
            np.testing.assert_allclose(np.asarray(res["vi"], dtype=float)[GSL_ROW], VI_UB_ROW7, rtol=1e-13)
