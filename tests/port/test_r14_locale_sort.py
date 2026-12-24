# SPDX-License-Identifier: GPL-2.0-or-later
"""String factor levels follow R's locale collation (R run via Rscript --vanilla uses ICU, en_AU here), not code point.
Each expectation is a live Rscript call (metafor 5.3-4 library); skipped when Rscript or the library is missing."""
import json
import os
import shutil
import subprocess

import numpy as np
import pytest

import metafor as mf
from metafor.formula_utils import _factor_levels

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")

SETS = [
    ["a", "B", "c", "D"],
    ["b", "A", "B", "a"],
    ["ab", "aB", "Ab", "AB", "a", "A"],
    ["x1", "x10", "x2", "X1", "x_1", "x-1", "x.1", "x 1"],
    ["a_b", "a b", "a-b", "a.b", "ab", "a,b", "a;b", "a:b"],
    ["10", "9", "1", "2", "a", "_", "-", "Z"],
    ["trt", "Ctrl", "ctrl", "Trt", "placebo", "Placebo"],
    ["_x", "-a", ".a", "1", "10", "2", "a", "A", "(a)", "[a]", "a+b", "a/b", "a&b"],
    ["e", "é", "E", "f", "è", "d", "É"],
    ["e", "\u00e9", "E", "f", "\u00e8", "d", "\u00c9", "\u00ea", "\u00eb", "\u0113", "\u00fc", "u", "U", "\u00f1", "n", "\u00f6", "o", "\u00e5", "a", "z"],
    ["a1", "A1", "a.1", "a_1", "B2", "b2", "b10", "B1"],
    ["grp 1", "grp 10", "grp 2", "Grp 1", "grp_1", "grp-1"],
    ["Alpha", "beta", "Gamma", "delta", "alpha", "Beta", "gamma", "Delta"],
    ["a'b", "a\"b", "a!b", "a?b", "a@b", "a#b", "a$b", "a%b", "a*b", "a=b", "a<b", "a>b", "a|b", "a~b", "a^b"],
]


def r_sorted(sets):
    code = "x <- jsonlite::fromJSON(readLines('stdin'), simplifyVector=FALSE); " \
           "cat(jsonlite::toJSON(lapply(x, function(s) as.list(sort(unique(unlist(s))))), auto_unbox=TRUE))"
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    p = subprocess.run([RSCRIPT, "--vanilla", "-e", code], input=json.dumps(sets), capture_output=True, text=True, env=env, timeout=300)
    if p.returncode != 0:
        pytest.skip("jsonlite unavailable: " + p.stderr[-200:])
    return json.loads(p.stdout)


@pytest.fixture(scope="module")
def rsorted():
    return r_sorted(SETS)


@pytest.mark.parametrize("i", range(len(SETS)))
def test_levels_match_r_sort(i, rsorted):
    vals = SETS[i] * 2
    _, _, levels = _factor_levels(np.array(vals, dtype=object))
    assert levels == rsorted[i]


def test_rma_reference_level_and_names():
    g = ["a", "B", "c", "D"] * 3
    yi = [0.1, 0.4, 0.3, 0.8, 0.2, 0.5, 0.35, 0.7, 0.15, 0.45, 0.25, 0.9]
    vi = [0.05, 0.04, 0.06, 0.03, 0.05, 0.04, 0.06, 0.03, 0.05, 0.04, 0.06, 0.03]
    code = ("suppressMessages(library(metafor)); d <- data.frame(yi=c(%s), vi=c(%s), g=rep(c('a','B','c','D'),3)); "
            "r <- rma(yi, vi, mods=~g, data=d); cat(names(coef(r)), sep='|'); cat('\\n'); cat(format(coef(r), digits=15), sep='|')"
            % (",".join(map(str, yi)), ",".join(map(str, vi))))
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    p = subprocess.run([RSCRIPT, "--vanilla", "-e", code], capture_output=True, text=True, env=env, timeout=300)
    assert p.returncode == 0, p.stderr[-500:]
    rn, rc = p.stdout.strip().split("\n")
    res = mf.rma(yi, vi, mods="~ g", data={"yi": yi, "vi": vi, "g": g})
    assert list(res.beta_names if hasattr(res, "beta_names") else res.coef_names) == rn.split("|")
    np.testing.assert_allclose(np.asarray(res.beta, float).ravel(), [float(z) for z in rc.split("|")], rtol=1e-8, atol=1e-10)
