# SPDX-License-Identifier: GPL-2.0-or-later
"""funnel(..., zzz = 1): R hands '...' to plot, rect, axis, abline, lines, segments, points, polygon and text (not
box) and each of them warns '"zzz" is not a graphical parameter'.  The port must forward the argument to the same
recorded calls.  Which calls receive it is read from a live Rscript run (metafor 5.3-4); skipped without R."""
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import warnings

import pytest

import metafor as mf

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")
SCRIPT = pathlib.Path(__file__).parent / "oracle_r18" / "make_funnel_dots.R"


@pytest.fixture(scope="module")
def r_truth():
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
        subprocess.run([RSCRIPT, str(SCRIPT)], cwd=d, env=env, check=True, capture_output=True)
        return json.load(open(os.path.join(d, "funnel_dots.json")))


def _as_list(v):
    return [v] if isinstance(v, str) else list(v)


def _run(kind):
    tpos = [4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27]
    tneg = [119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886]
    cpos = [11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29]
    cneg = [128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825]
    d = mf.escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg)
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        if kind == "rma":
            out = mf.funnel(mf.rma(d["yi"], d["vi"]), level=[90, 95, 99], shade=["white", "gray55", "gray75"],
                            zzz=1, draw=False)
        else:
            out = mf.funnel(d["yi"], d["vi"], zzz=1, draw=False)
    return out, [str(w.message) for w in wl]


@pytest.mark.parametrize("kind", ["rma", "default"])
def test_funnel_unknown_argument_reaches_the_same_calls_as_in_r(r_truth, kind):
    out, msgs = _run(kind)
    recs = out.trace.records if hasattr(out, "trace") else out["trace"].records
    got = {r["fn"] for r in recs if r["args"].get("zzz") == 1}
    assert got == set(_as_list(r_truth[kind]["with_zzz"]))
    assert not {r["fn"] for r in recs if r["fn"] in _as_list(r_truth[kind]["without_zzz"]) and "zzz" in r["args"]}
    assert msgs.count(_as_list(r_truth[kind]["warnings"])[0]) == 1
