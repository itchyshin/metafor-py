# SPDX-License-Identifier: GPL-2.0-or-later
"""ranef() of an rma_mv fit: the table columns are named as R names them ('pi.lb' / 'pi.ub'), checked LIVE against R.

R 5.3-4 is run at test time (Rscript, R_LIBS pointing at the metafor 5.3-4 library); the test skips if R or the
library is missing. The Python attribute spelling (``fr.pi_lb``) and ``fr['pi.lb']`` both keep working; to_dict() (the data-frame view an encoder sees)
reports R's names; keys() keeps the port's spelling. Values: 1e-8 relative.
Run: PYTHONPATH=src python -m pytest tests/port/test_ranef_mv_rnames_live.py"""
import json
import os
import shutil
import subprocess
import tempfile

import numpy as np
import pytest

from metafor import _mv_optim, rma_mv
from metafor import tr_other_rma_mv_extractor_diagnostic_methods as T

HERE = os.path.dirname(os.path.abspath(__file__))
RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")


@pytest.fixture(scope="module")
def R():
    if shutil.which("Rscript") is None or not os.path.isdir(RLIB):
        pytest.skip("live R / metafor 5.3-4 library not available")
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "o.json")
        env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
        subprocess.run(["Rscript", os.path.join(HERE, "oracle_ranef_names", "make_live.R"), p], check=True, env=env,
                       capture_output=True)
        return json.load(open(p))


def _col(v, key):
    return np.array([np.nan if z is None else z for z in v[key]], dtype=float)


@pytest.fixture(scope="module")
def fits(R):
    d = R["data"]
    kon = {k: np.array(v) if k in ("district", "school") else _col(d["kon"], k) for k, v in d["kon"].items()}
    bk = {k: np.array(v) if k in ("trial", "outcome", "author") else _col(d["berkey"], k) for k, v in d["berkey"].items()}
    V = np.array(d["V"], dtype=float)
    f1 = rma_mv("yi", "vi", mods="~ year", random="~ 1 | district/school", data=kon)
    f2 = rma_mv("yi", V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=bk)
    return f1, f2


def _check(py, rt):
    assert list(py) == list(rt)          # the names of the list: R's "district", "district/school"
    for nm, tab in rt.items():
        fr = py[nm]
        # keys() keeps the port's spelling for every ListRma (pi_lb); to_dict() is the data-frame view with R's names
        assert [k for k in fr.keys() if k != "rownames"] == [k.replace(".", "_") for k in tab["names"]]
        assert [k for k in fr.to_dict() if k != "rownames"] == tab["names"]
        assert list(fr.rownames) == tab["rownames"]
        for k in tab["names"]:
            exp = np.array([np.nan if z is None else z for z in tab["cols"][k]], dtype=float)
            np.testing.assert_allclose(np.asarray(fr[k], dtype=float), exp, rtol=1e-8, atol=1e-10)
        assert type(fr).__name__ == "ListRma"   # the type name is unchanged
        # the Python spelling still reaches the same data
        np.testing.assert_array_equal(fr.pi_lb, fr["pi.lb"])
        np.testing.assert_array_equal(fr.pi_ub, fr["pi.ub"])
        assert "pi.lb" in fr and "pi_lb" in fr


# Strict xfail off the R-order path (the rule of tests/port/XFAIL-OFF-ARM64-21dec.md) for the three ranef() checks of the three-level fit on
# dat.konstantopoulos2011.  They compare with R on the same machine at 1e-8, which is tighter than the optimiser's accuracy: the port
# stops 2.6e-7 (x86-64 Linux) or 8.1e-7 (arm64 macOS with METAFOR_MV_RLINALG=0) from R's sigma2, and the district effects move by 1.9e-7
# or 6.6e-7.  R's own nlminb, BFGS and Nelder-Mead differ from each other by 1.3e-7 to 3.7e-7 in sigma2, R on Linux differs from R on
# arm64 macOS by 7.7e-7, and R's log-likelihood at all these points lies within 1.4e-11.  On the R-order path sigma2 is R's double.
_KON_OFF_R_ORDER = pytest.mark.xfail(not (_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG), strict=True, reason=(
    "compared with live R at 1e-8, tighter than the optimiser's accuracy off the R-order path: sigma2 is 2.6e-7 to 8.1e-7 from R's, "
    "while R's own optimisers differ by 1.3e-7 to 3.7e-7 and R's log-likelihood at all these points lies within 1.4e-11"))


@_KON_OFF_R_ORDER
def test_kon(R, fits):
    _check(T.ranef_mv(fits[0]), R["kon"])


@_KON_OFF_R_ORDER
def test_kon_level(R, fits):
    _check(T.ranef_mv(fits[0], level=90), R["kon_l90"])


@_KON_OFF_R_ORDER
def test_kon_transf(R, fits):
    py = T.ranef_mv(fits[0], transf=np.exp)
    _check(py, R["kon_exp"])
    assert [k for k in py["district"].to_dict() if k != "rownames"] == ["intrcpt", "pi.lb", "pi.ub"]


def test_berkey(R, fits):
    _check(T.ranef_mv(fits[1]), R["berkey"])
