# SPDX-License-Identifier: GPL-2.0-or-later
"""Influence family fixes checked against R metafor 5.3-4 (oracle: tests/oracle_influence_pyfix1/oracle.json,
made by make_oracle.R in the same folder).

1. influence(time=True) prints R's text: a blank line, then "Processing time: H hours, M minutes, S seconds".
2. cumul() and leave1out() confidence limits match R to 1e-10 relative, 1e-12 absolute.  The cause of the old
   gap was scipy's t quantile for very small degrees of freedom (df = 1 to 3), which is off by 1e-12 to 4e-11
   relative; R's qt() is exact there.
3. influence() accepts code1 and code2 (strings of Python code, run once before the loop and once per deleted
   study, as R evaluates them).
"""
import contextlib
import io
import json
import os
import re

import numpy as np

import metafor as mf
from metafor import influence_diagnostics as mod

with open(os.path.join(os.path.dirname(__file__), "oracle_influence_pyfix1", "oracle.json")) as fh:
    O = json.load(fh)
RTOL, ATOL = 1e-10, 1e-12


def _fit():
    return mf.rma_uni(O["yi"], O["vi"], method="REML", test="knha")


def _close(got, exp):
    got, exp = np.asarray(got, float), np.asarray(exp, float)
    assert got.shape == exp.shape
    np.testing.assert_allclose(got, exp, rtol=RTOL, atol=ATOL)


def test_print_time_text_matches_r():
    for x, txt in zip(O["time_x"], O["time_txt"]):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod._print_time(x)
        assert buf.getvalue() == txt + "\n", (x, buf.getvalue(), txt)


def test_print_time_rounds_ties_as_r():
    """R's round() sends a value that is halfway between two candidates in double arithmetic to the even one
    (0.165 gives 0.16 seconds, 0.155 gives 0.16, 0.005 gives 0); Python's round() gave 0.17, 0.15 and 0.01."""
    assert len(O["time_tie_x"]) == 17
    for x, txt in zip(O["time_tie_x"], O["time_tie_txt"]):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod._print_time(x)
        assert buf.getvalue() == txt + "\n", (x, buf.getvalue(), txt)


def test_influence_time_text_with_a_fixed_clock(monkeypatch):
    """influence(), leave1out() and cumul() with time=True: the complete output for a known elapsed time, as R
    prints it (R: metafor:::.print.time(0.165) and .print.time(61.5))."""
    f = _fit()
    for elapsed in (0.165, 61.5):
        want = O["time_tie_txt"][O["time_tie_x"].index(elapsed)] + "\n"
        for fn in (mf.influence, mf.leave1out, mf.cumul):
            ticks = iter([0.0, elapsed])
            monkeypatch.setattr(mod._time, "perf_counter", lambda: next(ticks))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                fn(f, time=True)
            monkeypatch.undo()
            assert buf.getvalue() == want, (fn.__name__, elapsed, buf.getvalue())


def test_influence_time_output_format():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mf.influence(_fit(), time=True)
    txt = buf.getvalue()
    assert re.fullmatch(r"\nProcessing time: 0 hours, 0 minutes, [0-9.]+ seconds\n", txt), repr(txt)


def test_cumul_limits_match_r():
    r = mf.cumul(_fit())
    _close(r.ci_lb, O["cumul"]["ci.lb"])
    _close(r.ci_ub, O["cumul"]["ci.ub"])
    _close(r.se, O["cumul"]["se"])


def test_leave1out_limits_match_r():
    f3 = mf.rma_uni(O["yi"][:3], O["vi"][:3], method="REML", test="knha")
    r3 = mf.leave1out(f3)
    _close(r3.ci_lb, O["leave1out3"]["ci.lb"])
    _close(r3.ci_ub, O["leave1out3"]["ci.ub"])
    r = mf.leave1out(_fit())
    _close(r.ci_lb, O["leave1out"]["ci.lb"])
    _close(r.ci_ub, O["leave1out"]["ci.ub"])


def test_influence_code1_code2():
    f = _fit()
    ref = mf.influence(f)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        got = mf.influence(f, code1="print('start', k)", code2="print('step', i)")
    lines = buf.getvalue().split("\n")[:-1]
    assert lines == ["start 13"] + ["step %d" % j for j in range(1, 14)]
    assert np.array_equal(np.asarray(got.inf.cook_d), np.asarray(ref.inf.cook_d))


def test_leave1out_cumul_time_code():
    f = _fit()
    for fn in (mf.leave1out, mf.cumul):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fn(f, time=True, code1="print('start')", code2="print('step', i)")
        txt = buf.getvalue()
        assert txt.startswith("start\nstep 1\n") and "step 13\n" in txt
        assert re.search(r"\nProcessing time: 0 hours, 0 minutes, [0-9.]+ seconds\n$", txt), repr(txt)
