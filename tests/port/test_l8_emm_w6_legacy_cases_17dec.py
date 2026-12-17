# SPDX-License-Identifier: GPL-2.0-or-later
"""L8 (17 Dec 2026): the 8 emmprep cases of the 28 Nov utilities lane (planning/w6/oracle-w6-util.json) that tests/port/test_mf_options.py
lists as "not ported" (EMM_NOT_PORTED).  pairs(), contrast(), joint_tests(), regrid() and emtrends() exist now; the two cases with at= on an
existing reference grid did not run (EmmGrid.emmeans() refused the keyword).  In R, emmeans(<emmGrid>, ..., at = ) ignores at.

Each case is compared with the stored R result (numeric columns rtol 1e-6, atol 1e-8, as in test_mf_options.py; text columns exactly; the R error
message for emtrends).  test_at_ignored_live_r also runs R itself (R_LIBS=metafor-work/Rlib-5.3-4 or the METAFOR_RLIB environment variable);
skipped when R or emmeans is missing.

Run:  PYTHONPATH=src python -m pytest tests/port/test_l8_emm_w6_legacy_cases_17dec.py"""
import os
import re
import shutil
import subprocess
import sys
import warnings

import numpy as np
import pytest

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import test_mf_options as T  # noqa: E402
from metafor import mf_options as U  # noqa: E402

warnings.simplefilter("ignore")
CASES = T.CASES
IDS = ["emmprep.grid-alloc-pairs", "emmprep.grid-alloc-pairs-adjust-none", "emmprep.contrast-custom", "emmprep.joint-test", "emmprep.regrid",
       "emmprep.emtrends-unsupported", "emmprep.grid-both", "emmprep.grid-interaction"]


def _run(cid):
    m = T._emm_models()
    g = lambda name: U.emmprep(m[name])  # noqa: E731
    if cid == "emmprep.grid-alloc-pairs":
        return g("e_alloc").pairs("alloc")
    if cid == "emmprep.grid-alloc-pairs-adjust-none":
        return g("e_alloc").pairs("alloc", adjust="none")
    if cid == "emmprep.contrast-custom":
        return g("e_alloc").contrast("alloc", method={"a": [1, -1, 0], "b": [0, 1, -1]})
    if cid == "emmprep.joint-test":
        return g("e_alloc").joint_tests()
    if cid == "emmprep.regrid":
        return g("e_alloc").regrid("alloc")
    if cid == "emmprep.emtrends-unsupported":
        return g("e_ablat").emtrends("1", var="ablat")
    if cid == "emmprep.grid-both":
        return g("e_both").emmeans("alloc | ablat", at={"ablat": [20, 40]})
    if cid == "emmprep.grid-interaction":
        return g("e_inter").emmeans("alloc | ablat", at={"ablat": [20, 40]})
    raise KeyError(cid)


def _compare(cid, got):
    o = CASES[cid]["out"]["columns"]
    bad = []
    for key, col in o.items():
        if key not in got:
            bad.append("column %s missing (port: %s)" % (key, list(got)))
            continue
        if col["type"] != "character" and col.get("class") != "factor":
            want = np.array([np.nan if v is None else v for v in col["value"]], float)
            if "special" in col:
                want = np.array([np.inf if sp == "Inf" else v for v, sp in zip(want, col["special"])], float)
            have = np.asarray(got[key], float)
            if key in ("df", "df2") and np.all(np.isinf(want)):
                ok = bool(np.all(np.isnan(have)) or np.all(np.isinf(have)))
            else:
                ok = have.shape == want.shape and np.allclose(have, want, rtol=1e-6, atol=1e-8)
            if not ok:
                bad.append("%s port %s vs R %s" % (key, np.round(have, 6).tolist(), np.round(want, 6).tolist()))
        elif [str(v) for v in got[key]] != [str(v) for v in col["value"]]:
            bad.append("%s labels %s vs R %s" % (key, list(got[key]), col["value"]))
    return bad


@pytest.mark.parametrize("cid", [i for i in IDS if i != "emmprep.emtrends-unsupported"])
def test_w6_case_matches_stored_r(cid):
    assert not _compare(cid, _run(cid))


def test_w6_emtrends_error_text_matches_stored_r():
    want = CASES["emmprep.emtrends-unsupported"]["error"]
    want = re.sub(r"^error in evaluating the argument 'object' in selecting a method for function 'summary': ", "", want)
    with pytest.raises(Exception) as ei:
        _run("emmprep.emtrends-unsupported")
    assert T._norm_err(ei.value) == T._norm_err(want)


def test_at_is_ignored_without_by_too():
    m = T._emm_models()
    g = U.emmprep(m["e_both"])
    a, b = g.emmeans("alloc", at={"ablat": 20}), g.emmeans("alloc")
    for k in b:
        assert np.array_equal(np.asarray(a[k], dtype=object), np.asarray(b[k], dtype=object)), k


_RLIB = os.environ.get("METAFOR_RLIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")


def _live_r(code):
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=_RLIB)
    r = subprocess.run(["Rscript", "-e", code], capture_output=True, text=True, env=env, timeout=120)
    return r.returncode, r.stdout


@pytest.mark.skipif(shutil.which("Rscript") is None or not os.path.isdir(_RLIB), reason="needs Rscript and the metafor 5.3-4 library")
def test_at_ignored_live_r():
    """Live R: emmeans(<emmGrid>, ~alloc | ablat, at = list(ablat = c(20, 40))) equals the same call without at, and the port equals both."""
    code = ('suppressMessages({library(metafor); library(emmeans)}); d <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg); '
            'x <- rma(yi, vi, mods = ~ablat + alloc, data = d, method = "REML"); g <- emmprep(x); '
            'a <- as.data.frame(emmeans(g, ~alloc | ablat, at = list(ablat = c(20, 40)))); b <- as.data.frame(emmeans(g, ~alloc | ablat)); '
            'cat("SAME", identical(a, b), "\\n"); cat("EST", sprintf("%.12g", a$emmean), "\\n"); cat("ABLAT", sprintf("%.12g", a$ablat), "\\n")')
    rc, out = _live_r(code)
    if rc != 0 or "emmeans" in out and "SAME" not in out:
        pytest.skip("emmeans not usable in this R library")
    assert "SAME TRUE" in out
    est = [float(v) for v in re.search(r"EST (.*)", out).group(1).split()]
    abl = [float(v) for v in re.search(r"ABLAT (.*)", out).group(1).split()]
    got = _run("emmprep.grid-both")
    assert np.allclose(np.asarray(got["emmean"], float), est, rtol=1e-6, atol=1e-8)
    assert np.allclose(np.asarray(got["ablat"], float), abl, rtol=1e-9)
