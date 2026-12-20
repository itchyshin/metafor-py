# SPDX-License-Identifier: GPL-2.0-or-later
"""Pin of tests/port/test_r50_containers_result_types.py::test_containers_result_types (lane P0 of PLAN-PARITY-100, 20 Dec 2026).

The old test fails on py-int-19dec, identically at 2b16f328 (before py-int) and at afcfe53d, so it is NOT a py-int regression.  Its only failures are
R list elements that the port's result objects do not carry:
  * `call` (R's match.call(), a language object) and `time` (R's proc.time of the fit) on rma.uni, rma.ls, rma.mh, rma.peto, rma.mv, rma.glmm;
  * `data` on the cumul.rma list.
Every value check of the old test (class, k, p, tau2, beta, se, zval, pval, ci, vb, yi, vi, fit.stats, escalc, matreg, list.rma, permutest) passes.
No decision on record says these three names are left out on purpose: this is a KNOWN GAP, pinned here, not a claim of parity.  This file asserts that
the set of failures is exactly that gap, so any further loss (a value, a class, another missing name) fails here.  The old test is untouched."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_r50_containers_result_types as M  # noqa: E402

_GAP = {
    ("RmaUni", "names"): ["call", "time"],
    ("RmaLs", "names"): ["call", "time"],
    ("RmaMh", "names"): ["call", "time"],
    ("RmaPeto", "names"): ["call", "time"],
    ("RmaMv", "names"): ["call", "time"],
    ("RmaGlmm", "names"): ["call", "time"],
    ("ListRma", "cumul.names"): ["data"],
}


def test_containers_fail_only_on_the_known_gap():
    bad = {}
    for n, c, fn in M.CASES:
        ok, msg = M.run(fn)
        if not ok:
            bad[(n, c)] = msg
    assert set(bad) == set(_GAP), sorted(set(bad) ^ set(_GAP))
    for key, names in _GAP.items():
        assert bad[key].endswith("R names missing: " + ", ".join(names)), (key, bad[key])
