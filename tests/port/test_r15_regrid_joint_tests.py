# SPDX-License-Identifier: GPL-2.0-or-later
"""joint_tests() of a regrid()ed emmGrid against R (metafor 5.3-4 + emmeans): one live Rscript call per run; skipped when
Rscript, the 5.3-4 library or emmeans is missing.  Tolerance: 1e-8 + 1e-6 rel on df2, F.ratio, p.value (as the lane's
estimate tolerance); df1 and term names exactly."""
import json
import os
import shutil
import subprocess

import numpy as np
import pytest

import metafor as mf

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")

D = {"yi": [0.12, -0.31, 0.45, 0.08, 0.27, -0.05, 0.62, 0.19, 0.33, -0.12, 0.51, 0.02],
     "vi": [0.04, 0.025, 0.06, 0.015, 0.032, 0.048, 0.071, 0.02, 0.055, 0.036, 0.044, 0.028],
     "g": ["a", "b", "c"] * 4, "h": ["u", "u", "u", "v", "v", "v"] * 2,
     "x1": [1.2, 0.4, 2.1, 0.9, 1.6, 0.2, 2.5, 1.1, 1.9, 0.6, 2.2, 0.8]}

# id -> (R mods, extra R args, python extra args, regrid spec, by)
CASES = {
    "gh_gh": ("~ g * h", "", {}, "g * h", None),
    "gh_gh_by": ("~ g * h", "", {}, "g * h", "h"),
    "gh_g": ("~ g * h", "", {}, "g", None),
    "gh_h": ("~ g * h", "", {}, "h", None),
    "gph_gh": ("~ g + h", "", {}, "g * h", None),
    "gh_knha": ("~ g * h", ', test = "knha"', {"test": "knha"}, "g * h", None),
    "gh_knha_by": ("~ g * h", ', test = "knha"', {"test": "knha"}, "g * h", "h"),
    "gphx_g": ("~ g + h + x1", "", {}, "g", None),
    "gx_g": ("~ g + x1", "", {}, "g", None),
    "gh_one": ("~ g * h", "", {}, "1", None),
    "gh_by_h_only": ("~ g * h", "", {}, "h", "h"),
    "gph_gh_sing": ("~ g + h + x1", "", {}, "g * h", None),
}

R_SCRIPT = r"""
suppressMessages({library(metafor); library(emmeans); library(jsonlite)})
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
D <- as.data.frame(lapply(inp$D, function(v) unlist(v)))
res <- list()
for (c in inp$cases) res[[c$id]] <- tryCatch({
  m <- eval(parse(text = sprintf("rma(yi, vi, mods = %s, data = D%s)", c$mods, c$extra)))
  r <- regrid(emmeans(emmprep(m), as.formula(paste("~", c$spec))))
  jt <- if (is.null(c$by)) joint_tests(r) else joint_tests(r, by = c$by)
  d <- as.data.frame(jt); d[] <- lapply(d, function(z) if (is.factor(z)) as.character(z) else z)
  list(ok = as.list(d))
}, error = function(e) list(error = conditionMessage(e)))
write(toJSON(res, auto_unbox = TRUE, null = "null", digits = NA), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres():
    import pathlib
    import tempfile
    d = pathlib.Path(tempfile.mkdtemp(prefix="rjt"))
    try:
        (d / "in.json").write_text(json.dumps({"D": D, "cases": [
            dict(id=k, mods=v[0], extra=v[1], spec=v[3], by=v[4]) for k, v in CASES.items()]}))
        (d / "run.R").write_text(R_SCRIPT)
        env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB, LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
        p = subprocess.run([RSCRIPT, "--vanilla", str(d / "run.R"), str(d / "in.json"), str(d / "out.json")],
                           capture_output=True, text=True, env=env, timeout=600)
        if p.returncode != 0:
            pytest.skip("R run failed: " + p.stderr[-500:])
        return json.loads((d / "out.json").read_text())
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


def _col(v):
    return v if isinstance(v, list) else [v]


@pytest.mark.parametrize("cid", list(CASES))
def test_regrid_joint_tests_matches_r(rres, cid):
    mods, _, pyx, spec, by = CASES[cid]
    r = rres[cid]
    fit = mf.rma_uni(yi="yi", vi="vi", data=D, mods=mods, **pyx)
    grid = mf.emmprep(fit)
    if "error" in r:
        with pytest.raises(Exception) as ei:
            grid.regrid(spec).joint_tests(by=by)
        assert not isinstance(ei.value, NotImplementedError)
        assert r["error"].strip() in str(ei.value)
        return
    py = grid.regrid(spec).joint_tests(by=by)
    ro = r["ok"]
    assert list(py["model term"]) == [str(z) for z in _col(ro["model term"])]
    assert [int(z) for z in py["df1"]] == [int(z) for z in _col(ro["df1"])]
    for k_py, k_r in (("df2", "df2"), ("F.ratio", "F.ratio"), ("p.value", "p.value")):
        exp = np.array([np.inf if z in ("Inf", "inf") else np.nan if z in ("NA", None) else float(z) for z in _col(ro[k_r])])
        got = np.asarray(py[k_py], dtype=float)
        assert got.shape == exp.shape
        np.testing.assert_allclose(got, exp, rtol=1e-6, atol=1e-8, err_msg=k_py)
    if by is not None:
        assert [str(z) for z in py[by]] == [str(z) for z in _col(ro[by])]
