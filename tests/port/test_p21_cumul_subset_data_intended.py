# SPDX-License-Identifier: GPL-2.0-or-later
"""cumul(<rma.uni fitted with subset>)["data"]: an intended difference from R (owner ruling 2 of 21 Dec 2026: keep the
port's behaviour, list it as an intended difference).

R (metafor 5.3-4) indexes the unsubsetted x$data with positions of the subsetted variables, so cumul()$data holds rows
that are not the rows of the studies shown.  The port returns the rows of the studies shown, in the order of the
cumulative analysis.  slab and the estimates agree; only `data` differs.

Record: docs-port/setaside_intended_cumul_subset_21dec.json (same entry form as setaside_intended_20dec.json; a new
file, not wired into gen.py because no recorded comparison case fails).  Evidence, with the R session:
docs-port/records/setaside-evidence-cumul-subset-21dec.  This file pins the port's behaviour, pins what R does (stored
output, and live R when it is available) and so pins the difference in both directions.  The case without subset, where
the port matches R, is in test_cumul_data_live_r.py."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pytest

import metafor as mf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = os.path.join(ROOT, "docs-port")
EV = os.path.join(DOCS, "records", "setaside-evidence-cumul-subset-21dec")
RECORD = os.path.join(DOCS, "setaside_intended_cumul_subset_21dec.json")
RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")

G = np.array(list("abcdef"))
SUBSET = np.array([False, True, True, False, True, True])
CALLS = {"default": {}, "order": {"order": "yr"}, "decreasing": {"order": "yr", "decreasing": True}}
# column g of the result: the studies shown (port) and what R returns
PORT_G = {"default": list("bcef"), "order": list("ebfc"), "decreasing": list("cfbe")}
R_G = {"default": list("abcd"), "order": list("cadb"), "decreasing": list("bdac")}
SLAB = {"default": [2, 3, 5, 6], "order": [5, 2, 6, 3], "decreasing": [3, 6, 2, 5]}

pytestmark = pytest.mark.skipif(not os.path.isdir(EV), reason="docs-port records are not in this checkout")


def _data():
    return {"yi": np.array([0.3, 0.2, 0.1, 0.5, -0.2, 0.4]), "vi": np.array([0.1, 0.2, 0.3, 0.1, 0.2, 0.1]),
            "yr": np.array([5, 3, 6, 1, 2, 4], dtype=float), "g": G.copy()}


def _cumul(name):
    return mf.cumul(mf.rma("yi", "vi", data=_data(), subset=SUBSET), **CALLS[name])


def _cols(d):
    return {c: np.asarray(d[c]) for c in (d.keys() if isinstance(d, dict) else d.columns)}


def _check_port(cu, name):
    d, full = _cols(cu["data"]), _data()
    assert [int(v) for v in cu["slab"]] == SLAB[name]
    assert [str(v) for v in d["g"]] == PORT_G[name]
    rows = np.asarray(SLAB[name]) - 1                       # slab is the 1-based row of the data given to the fit
    for c in ("yi", "vi", "yr"):
        assert np.array_equal(d[c].astype(float), full[c][rows]), c
    assert list(d) == list(full)


@pytest.fixture(scope="module")
def r_stored():
    with open(os.path.join(EV, "out-r.json")) as fh:
        out = json.load(fh)
    assert out["version"] == "5.3.4" and any("metafor_5.3-4" in ln for ln in out["session"])
    return out["cases"]


@pytest.mark.parametrize("name", sorted(CALLS))
def test_port_returns_the_studies_shown_without_pandas(name, monkeypatch):
    monkeypatch.setitem(sys.modules, "pandas", None)        # 'import pandas' then raises ImportError
    cu = _cumul(name)
    assert isinstance(cu["data"], dict)
    _check_port(cu, name)


@pytest.mark.parametrize("name", sorted(CALLS))
def test_port_returns_the_studies_shown_with_pandas(name):
    pd = pytest.importorskip("pandas")
    cu = _cumul(name)
    assert isinstance(cu["data"], pd.DataFrame)
    _check_port(cu, name)


@pytest.mark.parametrize("name", sorted(CALLS))
def test_r_returns_other_rows_and_only_data_differs(name, r_stored):
    r, cu = r_stored[name], _cumul(name)
    # what agrees: the studies shown and the cumulative estimates
    assert r["slab"] == SLAB[name] == [int(v) for v in cu["slab"]]
    np.testing.assert_allclose(np.asarray(cu["estimate"], dtype=float), np.asarray(r["estimate"], dtype=float), rtol=1e-10, atol=1e-14)
    # what differs: R's rows are rows of the unsubsetted data at positions of the subsetted variables
    assert r["data"]["g"] == R_G[name]
    pos = np.array([list(np.flatnonzero(SUBSET) + 1).index(s) for s in SLAB[name]])   # position within the subset
    assert [str(v) for v in G[pos]] == R_G[name]
    assert R_G[name] != PORT_G[name]
    assert [str(v) for v in _cols(cu["data"])["g"]] != r["data"]["g"]


def test_stored_port_output_is_the_port_now():
    with open(os.path.join(EV, "out-py.json")) as fh:
        stored = json.load(fh)["cases"]
    for name in CALLS:
        assert stored[name]["slab"] == SLAB[name] and stored[name]["data"]["g"] == PORT_G[name]


def test_record_lists_the_intended_difference():
    with open(RECORD) as fh:
        rec = json.load(fh)
    assert list(rec) == ["cumul"] and list(rec["cumul"]) == ["cases"]
    (group, items), = rec["cumul"]["cases"].items()
    assert group.endswith(os.path.basename(__file__))
    item, = items
    assert set(item) == {"case", "rule", "evidence", "note"} and item["rule"] == "intended"
    assert item["case"] == "cumul/rma.uni/subset:data"
    for f in ("run_cumul_subset.R", "run_cumul_subset.py", "out-r.json", "out-py.json"):
        assert os.path.isfile(os.path.join(EV, f)) and f in item["evidence"], f


@pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="live R with metafor 5.3.4 is not available")
def test_live_r_repeats_the_stored_r_output(r_stored):
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(os.path.join(EV, "run_cumul_subset.R"), d)
        p = subprocess.run([RSCRIPT, "--vanilla", "run_cumul_subset.R"], cwd=d, capture_output=True, text=True,
                           env=dict(os.environ, R_LIBS=RLIB, R_LIBS_SITE=""), timeout=120)
        assert p.returncode == 0, p.stderr
        with open(os.path.join(d, "out-r.json")) as fh:
            live = json.load(fh)
    assert live["version"] == "5.3.4" and live["cases"] == r_stored
