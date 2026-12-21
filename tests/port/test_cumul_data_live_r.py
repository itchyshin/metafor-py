# SPDX-License-Identifier: GPL-2.0-or-later
"""cumul(<rma.uni>)$data against live R (metafor 5.3-4): the rows of the data given to the fit, in the order of the
cumulative analysis, reduced to the rows shown (R: out$data <- data[order, , drop = FALSE][show, , drop = FALSE]).

Why this file exists (21 Dec 2026): tests/port/test_r50_containers_result_types.py reported the R name `data` as missing
from the cumul list whenever pandas was not installed, because the fit then keeps `data` as a dict of columns and
cumul() dropped it.  cumul() now returns a dict of columns in that case, and a DataFrame when pandas is installed.
Both forms are checked here, column by column, against R.

Not covered: a fit made with `subset`.  There R indexes the unsubsetted x$data with positions of the subsetted
variables, so its rows are not the rows of the studies shown; the port picks the studies shown.  That difference is
reported to the owner, not asserted here in either direction."""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

import metafor as mf

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="live R with metafor 5.3.4 is not available")

DAT = {"yi": [0.3, None, 0.1, 0.5, -0.2, 0.4], "vi": [0.1, 0.2, 0.3, 0.1, 0.2, 0.1], "yr": [5, 3, 6, 1, 2, 4],
       "g": ["a", "b", "c", "d", "e", "f"]}
CALLS = {"default": ("cumul(res)", {}),
         "order": ("cumul(res, order = yr)", {"order": "yr"}),
         "decreasing": ("cumul(res, order = yr, decreasing = TRUE)", {"order": "yr", "decreasing": True})}

R_CODE = """
suppressMessages(library(metafor))
dat <- data.frame(yi = c(0.3, NA, 0.1, 0.5, -0.2, 0.4), vi = c(0.1, 0.2, 0.3, 0.1, 0.2, 0.1), yr = c(5, 3, 6, 1, 2, 4),
                  g = letters[1:6], stringsAsFactors = FALSE)
res <- suppressWarnings(rma(yi, vi, data = dat))
out <- list(version = as.character(packageVersion("metafor")))
for (nm in names(calls)) out[[nm]] <- as.list(eval(parse(text = calls[[nm]]))$data)
cat(jsonlite::toJSON(out, digits = NA, auto_unbox = FALSE))
"""


@pytest.fixture(scope="module")
def ref():
    calls = "calls <- list(%s)\n" % ", ".join('%s = "%s"' % (k, v[0]) for k, v in CALLS.items())
    env = dict(os.environ, R_LIBS=RLIB, R_LIBS_SITE="")
    p = subprocess.run([RSCRIPT, "--vanilla", "-e", calls + R_CODE], capture_output=True, text=True, env=env, timeout=120)
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout)
    assert out["version"] == ["5.3.4"], out["version"]
    return out


def _fit():
    yi = np.array([np.nan if v is None else v for v in DAT["yi"]])
    data = {"yi": yi, "vi": np.array(DAT["vi"]), "yr": np.array(DAT["yr"], dtype=float), "g": np.array(DAT["g"])}
    return mf.rma("yi", "vi", data=data)


def _same(got, want):
    assert list(got.keys()) == list(want.keys()), (list(got.keys()), list(want.keys()))
    for key in want:
        g = np.asarray(got[key])
        if key == "g":
            assert [str(v) for v in g] == want[key], key
        else:
            assert np.array_equal(g.astype(float), np.asarray(want[key], dtype=float)), (key, g, want[key])


@pytest.mark.parametrize("name", sorted(CALLS))
def test_cumul_data_without_pandas_matches_r(name, ref, monkeypatch):
    monkeypatch.setitem(sys.modules, "pandas", None)   # 'import pandas' then raises ImportError
    cu = mf.cumul(_fit(), **CALLS[name][1])
    assert isinstance(cu["data"], dict)
    _same(cu["data"], ref[name])


@pytest.mark.parametrize("name", sorted(CALLS))
def test_cumul_data_with_pandas_matches_r(name, ref):
    pd = pytest.importorskip("pandas")
    cu = mf.cumul(_fit(), **CALLS[name][1])
    assert isinstance(cu["data"], pd.DataFrame)
    _same({c: cu["data"][c].to_numpy() for c in cu["data"].columns}, ref[name])
