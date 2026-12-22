# SPDX-License-Identifier: GPL-2.0-or-later
"""joint_tests() against live R (metafor 5.3-4 + emmeans), two gaps found by lane py-regrid-joint-r15:
(1) an additive model with a finite-df test regridded to g*h cells: R returns the g and h rows and an NA "(confounded)"
row (with test z R itself stops: "numbers of columns of arguments do not match", and Python must too);
(2) joint_tests() of the table returned by grid.emmeans(spec).
Also: with by=, R puts the by columns right after "model term".
Tolerance kind B: df2, F.ratio, Chisq, p.value within 1e-8 abs + 1e-6 rel; term labels, df1, note, column names exact."""
import json
import os
import pathlib
import shutil
import subprocess
import tempfile

import numpy as np
import pytest

import metafor as mf

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")

D = {"yi": [0.1353, 0.4496, 0.8551, 0.8404, 0.2353, 0.5731, 0.6742, 0.2098, 0.1348, 0.2621, 0.3226, 0.0654],
     "vi": [0.0762, 0.0448, 0.0686, 0.0642, 0.0553, 0.0488, 0.0639, 0.034, 0.0456, 0.0233, 0.0288, 0.0533],
     "x": [2.06, 1.455, 0.895, 2.274, 2.014, 1.085, 1.59, 0.466, 2.095, 1.043, 0.066, 1.868],
     "g": ["a", "b", "c"] * 4, "h": ["u", "u", "u", "v", "v", "v"] * 2, "id": [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6]}

# name -> (class, mods, extra args, op, spec, by)
CASES = {}
for fit, (cls, mods, extra) in {
        "uni_add_t": ("uni", "~ g + h", {"test": "t"}), "uni_add_knha": ("uni", "~ g + h", {"test": "knha"}),
        "uni_add_z": ("uni", "~ g + h", {}), "uni_addx_knha": ("uni", "~ g + h + x", {"test": "knha"}),
        "uni_add_dl_t": ("uni", "~ g + h", {"method": "DL", "test": "t"}),
        "mv_add_t": ("mv", "~ g + h", {"test": "t"}), "mv_add_z": ("mv", "~ g + h", {}),
        "ls_add_t": ("ls", "~ g + h", {"test": "t"}), "ls_add_z": ("ls", "~ g + h", {}),
        "uni_int_t": ("uni", "~ g * h", {"test": "t"}), "uni_int_z": ("uni", "~ g * h", {}),
        "mv_int_z": ("mv", "~ g * h", {})}.items():
    for op, spec, by in (("regrid", "g*h", None), ("regrid", "g*h", "h"), ("regrid", "g*h", "g"),
                         ("emm", "g*h", None), ("emm", "g*h", "h"), ("emm", "g", None)):
        CASES["%s|%s|%s|%s" % (fit, op, spec, by)] = (cls, mods, extra, op, spec, by)

R_SCRIPT = r"""
suppressMessages({library(metafor); library(emmeans); library(jsonlite)})
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
D <- as.data.frame(lapply(inp$D, function(v) unlist(v)))
res <- list()
for (c in inp$cases) res[[c$id]] <- tryCatch({
  ex <- if (length(c$extra)) paste0(", ", paste(names(c$extra), sprintf("'%s'", unlist(c$extra)), sep = " = ", collapse = ", ")) else ""
  m <- eval(parse(text = switch(c$cls,
    uni = sprintf("rma(yi, vi, mods = %s, data = D%s)", c$mods, ex),
    mv = sprintf("rma.mv(yi, vi, mods = %s, random = ~ 1 | id, data = D%s)", c$mods, ex),
    ls = sprintf("rma(yi, vi, mods = %s, scale = ~ x, data = D%s)", c$mods, ex))))
  e <- emmeans(emmprep(m), as.formula(paste("~", c$spec)))
  obj <- if (c$op == "regrid") regrid(e) else e
  jt <- if (is.null(c$by)) joint_tests(obj) else joint_tests(obj, by = c$by)
  d <- as.data.frame(jt); d[] <- lapply(d, function(z) if (is.factor(z)) as.character(z) else z)
  list(ok = list(names = as.list(names(d)), cols = as.list(d)))
}, error = function(e) list(error = conditionMessage(e)))
write(toJSON(res, auto_unbox = TRUE, null = "null", digits = NA), commandArgs(TRUE)[2])
"""


@pytest.fixture(scope="module")
def rres():
    d = pathlib.Path(tempfile.mkdtemp(prefix="rjt16"))
    try:
        (d / "in.json").write_text(json.dumps({"D": D, "cases": [
            dict(id=k, cls=v[0], mods=v[1], extra=v[2], op=v[3], spec=v[4], by=v[5]) for k, v in CASES.items()]}))
        (d / "run.R").write_text(R_SCRIPT)
        env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB, LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
        p = subprocess.run([RSCRIPT, "--vanilla", str(d / "run.R"), str(d / "in.json"), str(d / "out.json")],
                           capture_output=True, text=True, env=env, timeout=900)
        if p.returncode != 0:
            pytest.skip("R run failed: " + p.stderr[-500:])
        return json.loads((d / "out.json").read_text())
    finally:
        shutil.rmtree(d, ignore_errors=True)     # the folder is not needed once the data are read


def _col(v):
    return v if isinstance(v, list) else [v]


def _num(v):
    return np.array([np.inf if z in ("Inf", "inf") else np.nan if z in ("NA", None) else float(z) for z in _col(v)])


def _py(cid):
    cls, mods, extra, op, spec, by = CASES[cid]
    if cls == "uni":
        fit = mf.rma_uni(yi="yi", vi="vi", data=D, mods=mods, **extra)
    elif cls == "mv":
        fit = mf.rma_mv(yi="yi", V="vi", data=D, mods=mods, random="~ 1 | id", **extra)
    else:
        fit = mf.rma_uni(yi="yi", vi="vi", data=D, mods=mods, scale="~ x", **extra)
    grid = mf.emmprep(fit)
    obj = grid.regrid(spec) if op == "regrid" else grid.emmeans(spec)
    return obj.joint_tests(by=by)


@pytest.mark.parametrize("cid", list(CASES))
def test_joint_tests_matches_r(rres, cid):
    r = rres[cid]
    by = CASES[cid][5]
    if "error" in r:
        with pytest.raises(Exception) as ei:
            _py(cid)
        assert not isinstance(ei.value, NotImplementedError)
        assert r["error"].strip() in str(ei.value)
        return
    py = _py(cid)
    ro = r["ok"]
    assert list(py.keys()) == [str(z) for z in _col(ro["names"])]          # names and order (by right after "model term")
    cols = ro["cols"]
    assert list(py["model term"]) == [str(z) for z in _col(cols["model term"])]
    assert [int(z) for z in py["df1"]] == [int(z) for z in _col(cols["df1"])]
    for k in ("df2", "F.ratio", "Chisq", "p.value"):
        if k in cols:
            got = np.asarray(py[k], dtype=float)
            exp = _num(cols[k])
            assert got.shape == exp.shape
            np.testing.assert_allclose(got, exp, rtol=1e-6, atol=1e-8, err_msg=k)       # NA == NA, Inf == Inf
    if "note" in cols:
        assert list(py["note"]) == [str(z) for z in _col(cols["note"])]
    if by is not None:
        assert [str(z) for z in py[by]] == [str(z) for z in _col(cols[by])]


def test_confounded_na_row_shape():
    """The documented case: additive t-test model regridded to g*h."""
    fit = mf.rma_uni(yi="yi", vi="vi", data=D, mods="~ g + h", test="knha")
    jt = mf.emmprep(fit).regrid("g*h").joint_tests()
    assert list(jt["model term"]) == ["g", "h", "(confounded)"]
    assert np.isnan(jt["df2"][2]) and np.isnan(jt["F.ratio"][2]) and np.isnan(jt["p.value"][2])
    assert jt["df1"][2] == 2
