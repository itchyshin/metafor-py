# SPDX-License-Identifier: GPL-2.0-or-later
"""Generic-by-class smoke matrix (Rose guard 2, ROSE-GAPS.md section 4).

One test per ``S3method(generic, class)`` row of the pinned R metafor 5.3-4 NAMESPACE. Each test
builds a small simulated fixture of that class and calls the R-named generic through the public
Python name (``metafor.confint``, ``metafor.plot``, ``metafor.head`` ...), then prints the result
through the user path (``print``/``repr``). Recipes: ``tests/parity/smoke_lib.py``, which mirrors
``tools/parity_smoke_r.R``.

Expectation, from R (``parity/r_smoke.tsv``, written by tools/parity_smoke_r.R):
* R succeeds -> the port must succeed and print, unless ``parity/manifest.csv`` marks the row
  ``refused (D-...)``; then the test is an expected failure.
* R itself stops (e.g. confint on rma.glmm) -> recorded, not asserted.
* R's oracle needs a package that is not installed in the pinned library (deltamethod needs
  'calculus') -> treated as "R succeeds".

Run: OPENBLAS_NUM_THREADS=1 PYTHONPATH=src python -m pytest tests/parity/test_smoke_matrix.py -q
Plot rows need matplotlib (the optional plot extra).
"""
import csv
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
R_SMOKE = os.environ.get("PARITY_R_SMOKE", os.path.join(ROOT, "parity", "r_smoke.tsv"))
MANIFEST = os.environ.get("PARITY_MANIFEST", os.path.join(ROOT, "parity", "manifest.csv"))

import smoke_lib  # noqa: E402


def _rows():
    with open(R_SMOKE, encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))


def _refused():
    if not os.path.exists(MANIFEST):
        return {}
    with open(MANIFEST, encoding="utf-8") as fh:
        return {(r["generic"], r["class"]): r["python_status"] for r in csv.DictReader(fh)
                if r["kind"] == "s3method" and r["python_status"].startswith("refused")}


ROWS = _rows()
REFUSED = _refused()


@pytest.mark.parametrize("row", ROWS, ids=["%s.%s" % (r["generic"], r["class"]) for r in ROWS])
def test_generic_by_class(row):
    gen, cls = row["generic"], row["class"]
    r_ok = row["r_outcome"] == "ok" or "Please install" in row["r_message"]
    res = smoke_lib.run_row(gen, cls)
    if not r_ok:
        pytest.skip("R stops too: %s (port: %s)" % (row["r_message"][:80], res["outcome"]))
    if (gen, cls) in REFUSED:
        pytest.xfail(REFUSED[(gen, cls)])
    other = (" Working code exists under another name: %s." % res["other_names"]) if res["other_names"] else ""
    assert res["outcome"] == "ok", "%s(<%s>) failed: %s: %s.%s" % (gen, cls, res["error_type"], res["error"], other)
    assert res["print_ok"] == "yes", "result of %s(<%s>) does not print R-style: %s" % (gen, cls, res["print_note"])
