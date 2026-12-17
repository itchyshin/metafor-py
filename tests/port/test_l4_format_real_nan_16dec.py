"""L4 (16 Dec 2026): format_real prints NaN as "NaN" and NA (None) as "NA", as R's format() does (owner ruling of 13 Dec 2026).
Expected text is taken from live R (R 4.6.0, metafor 5.3-4 library) when Rscript is available; the literal strings below are what R gave.
Package-internal callers keep their own text: they pass NaN for a missing value and print "NA" (nan_text="NA")."""
import os
import shutil
import subprocess

import numpy as np
import pytest

import metafor as mf
from metafor.tr_print_permutest_gosh_profile_selmodel import format_real

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
NAN, NA = float("nan"), None

CASES = [                                       # (values, digits, R literal)
    ([NAN], 7, "NaN"),
    ([1, NAN, -2], 7, "NaN"),
    ([NA], 7, "NA"),
    ([1, NA, 3], 7, "NA"),
    ([NA, NAN], 7, "NA"),
    ([1.5, float("inf"), NA, -2.25, NAN], 7, "NA"),
]
RCODE = {
    0: "format(NaN, digits = 7)", 1: "format(c(1, NaN, -2), digits = 7)", 2: "format(NA_real_, digits = 7)",
    3: "format(c(1, NA, 3), digits = 7)", 4: "format(c(NA, NaN), digits = 7)", 5: "format(c(1.5, Inf, NA, -2.25, NaN), digits = 7)",
}


def _r(code):
    if shutil.which("Rscript") is None or not os.path.isdir(RLIB):
        pytest.skip("Rscript or the metafor 5.3-4 library is not available")
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    out = subprocess.run(["Rscript", "-e", "cat(paste0('[', %s, ']', collapse = '|'))" % code], env=env, capture_output=True, text=True, check=True).stdout
    return [s for s in out.split("|")]


@pytest.mark.parametrize("i", range(len(CASES)))
def test_format_real_nan_na_as_R(i):
    v, d, _ = CASES[i]
    want = [s[1:-1] for s in _r(RCODE[i])]
    assert mf.format_real(v, digits=d) == want


def test_literal_texts():
    assert mf.format_real([NAN]) == ["NaN"]
    assert mf.format_real([1, NAN, -2]) == ["  1", "NaN", " -2"]
    assert mf.format_real([NA]) == ["NA"]
    assert mf.format_real([1, NA, 3]) == [" 1", "NA", " 3"]
    assert mf.format_real(np.array([NAN, 2.5])) == ["NaN", "2.5"]


def test_internal_callers_keep_NA_for_missing_values():
    # the package represents a missing value by NaN; text of its own printers stays "NA"
    assert format_real([1.5, NAN], nan_text="NA") == ["1.5", " NA"]
