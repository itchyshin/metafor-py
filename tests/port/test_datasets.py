# SPDX-License-Identifier: GPL-2.0-or-later
"""Bundled metadat datasets: every dataset loads; 10 data frames, a matrix and a tree (vcv) are compared cell by cell
with R (metadat 1.6-0, ape).  The R comparison needs Rscript with metadat and ape (library path METADAT_RLIB, default
the project's R 5.3-4 library) and is skipped otherwise.  Run with pytest, or directly: python tests/port/test_datasets.py"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

import pandas as pd  # noqa: E402

from metafor import datasets as w  # noqa: E402

RLIB = os.environ.get("METADAT_RLIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
CMP = ["dat.bcg", "dat.bakdash2021", "dat.linde2015", "dat.stowe2010", "dat.chiarito2020", "dat.bauer2002",
       "dat.meeker2017", "dat.mccurdy2020", "dat.lehmann2018", "dat.besson2016"]
LISTS = ("dat.lim2014", "dat.maire2019", "dat.metap", "dat.moura2021")

R_SCRIPT = r"""
.libPaths(c(Sys.getenv("METADAT_RLIB"), .libPaths()))
suppressPackageStartupMessages({library(metadat); library(ape); library(jsonlite)})
args <- commandArgs(TRUE); out <- args[1]; nms <- args[-1]
hx <- function(x) ifelse(is.na(x), NA_character_, sprintf("%a", x))
col <- function(x) {
  r <- list(class = class(x)[1])
  if (is.factor(x)) { r$levels <- levels(x); r$ordered <- is.ordered(x); r$values <- as.character(x) }
  else if (is.double(x)) r$values <- hx(x)
  else if (is.integer(x)) r$values <- ifelse(is.na(x), NA_character_, as.character(x))
  else if (is.logical(x)) r$values <- ifelse(is.na(x), NA_character_, ifelse(x, "TRUE", "FALSE"))
  else r$values <- as.character(x)
  r
}
res <- list()
for (n in nms) {
  d <- get(n, envir = asNamespace("metadat"))
  res[[n]] <- list(rownames = rownames(d), names = names(d), cols = lapply(d, col))
}
m <- dat.maire2019$dmat
res[["dmat"]] <- list(rownames = rownames(m), colnames = colnames(m), values = hx(as.vector(m)))
tr <- dat.moura2021$tree
res[["vcv"]] <- list(tips = tr$tip.label, values = hx(as.vector(vcv(tr))), corr = hx(as.vector(vcv(tr, corr = TRUE))))
writeLines(toJSON(res, auto_unbox = FALSE, na = "null", digits = NA), out)
"""


def test_list_and_load_every_dataset():
    names = w.list_datasets()
    assert len(names) == 110
    idx = w._index()
    assert {e["name"] for e in idx["excluded"]} == {"dat.crede2010", "dat.landenberger2005", "dat.lopez2019",
                                                    "dat.hannum2020"}
    for n in names:
        cb = w.dataset_info(n, show=False)
        d = w.load_dataset(n)
        if n in LISTS:
            assert isinstance(d, dict) and list(d) == [e["name"] for e in cb["elements"]]
            continue
        assert isinstance(d, pd.DataFrame) and d.shape == (cb["nrow"], cb["ncol"]), n
        for c in cb["columns"]:
            s = d[c["name"]]
            assert int(s.isna().sum()) == c.get("n_missing", 0), (n, c["name"])
            if c.get("levels"):
                assert isinstance(s.dtype, pd.CategoricalDtype), (n, c["name"])
                assert list(s.cat.categories) == c["levels"] and s.cat.ordered == bool(c.get("ordered"))
            elif c["r_class"] == "numeric":
                assert s.dtype == np.float64
            elif c["r_class"] == "integer":
                assert s.dtype == (np.float64 if c.get("n_missing") else np.int64)


def test_list_elements_and_errors():
    assert isinstance(w.load_dataset("moura2021", "tree"), str)
    assert w.load_dataset("dat.maire2019", "dmat").shape == (35, 35)
    assert w.load_dataset("dat.metap", "beckerp").shape == (5,)
    assert list(w.load_dataset("dat.meeker2017").index[:2]) == ["CHW", "CLE"]
    for call, msg in ((lambda: w.load_dataset("dat.crede2010"), "is not bundled"),
                      (lambda: w.load_dataset("dat.zzz"), "Cannot find the dataset"),
                      (lambda: w.load_dataset("dat.bcg", "x"), "applies only to list datasets"),
                      (lambda: w.load_dataset("dat.metap", "zz"), "has no element"),
                      (lambda: w.vcv_phylo(w.load_dataset("dat.lim2014", "o_o_adj_tree")), "no branch lengths")):
        try:
            call()
        except ValueError as e:
            assert msg in str(e), str(e)
        else:
            raise AssertionError("no error: " + msg)


def test_dataset_info_prints():
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert w.dataset_info("bcg") is None
    txt = buf.getvalue()
    assert txt.startswith("dat.bcg: Studies on the Effectiveness of the BCG Vaccine")
    assert "Colditz, G. A." in txt and "GPL (>= 2)" in txt and "ablat" in txt


def test_vcv_phylo_small():
    C, labs = w.vcv_phylo("((A:1,B:2):3,(C:1,'D e':1)x:0.5)root:9;")
    assert labs == ["A", "B", "C", "D e"]
    assert np.array_equal(C, [[4, 3, 0, 0], [3, 5, 0, 0], [0, 0, 1.5, 0.5], [0, 0, 0.5, 1.5]])
    R, _ = w.vcv_phylo("((A:1,B:1):1,C:2);", corr=True)
    assert np.allclose(np.diag(R), 1) and math.isclose(R[0, 1], 0.5)


def _r_oracle():
    rs = shutil.which("Rscript")
    if rs is None or not os.path.isdir(RLIB):
        return None
    with tempfile.TemporaryDirectory() as td:
        script, out = os.path.join(td, "o.R"), os.path.join(td, "o.json")
        with open(script, "w") as fh:
            fh.write(R_SCRIPT)
        env = dict(os.environ, METADAT_RLIB=RLIB)
        r = subprocess.run([rs, "--vanilla", script, out] + CMP, env=env, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(r.stderr)
        with open(out, encoding="utf-8") as fh:
            return json.load(fh)


def _same_double(py, r):
    if r is None:
        return isinstance(py, float) and math.isnan(py)
    return float(py) == float.fromhex(r) and math.copysign(1, float(py)) == math.copysign(1, float.fromhex(r))


def test_ten_datasets_match_r_cell_by_cell():
    o = _r_oracle()
    if o is None:
        try:
            import pytest
            pytest.skip("Rscript or the R library with metadat is not available")
        except ImportError:
            print("skipped: Rscript or the R library with metadat is not available")
            return
    ncell = 0
    for n in CMP:
        d, ref = w.load_dataset(n), o[n]
        assert list(d.columns) == ref["names"], n
        rn = ref["rownames"]
        if rn != [str(i) for i in range(1, len(d) + 1)]:
            assert [str(x) for x in d.index] == rn, n
        for c in ref["names"]:
            rc, s = ref["cols"][c], d[c]
            vals, cls = rc["values"], rc["class"][0]
            assert len(vals) == len(s), (n, c)
            if cls in ("factor", "ordered"):
                assert list(s.cat.categories) == rc["levels"] and s.cat.ordered == rc["ordered"][0], (n, c)
            for i, (pv, rv) in enumerate(zip(s.tolist(), vals)):
                if cls == "numeric":
                    ok = _same_double(pv, rv)
                elif cls == "integer":
                    ok = (rv is None and math.isnan(pv)) or (rv is not None and float(pv) == float(rv))
                elif cls == "logical":
                    ok = (rv is None and pv is None) or (rv is not None and pv == (rv == "TRUE"))
                else:  # character / factor
                    ok = (rv is None and (pv is None or (isinstance(pv, float) and math.isnan(pv)))) or pv == rv
                assert ok, (n, c, i, pv, rv)
                ncell += 1
    m = w.load_dataset("dat.maire2019", "dmat")
    assert list(m.index) == o["dmat"]["rownames"] and list(m.columns) == o["dmat"]["colnames"]
    assert all(_same_double(a, b) for a, b in zip(m.to_numpy().ravel(order="F"), o["dmat"]["values"]))
    C, tips = w.vcv_phylo(w.load_dataset("dat.moura2021", "tree"))
    assert tips == o["vcv"]["tips"]
    assert all(_same_double(a, b) for a, b in zip(C.ravel(order="F"), o["vcv"]["values"]))
    Rc, _ = w.vcv_phylo(w.load_dataset("dat.moura2021", "tree"), corr=True)
    assert np.allclose(Rc.ravel(order="F"), [float.fromhex(x) for x in o["vcv"]["corr"]], rtol=1e-14, atol=0)
    return ncell


if __name__ == "__main__":
    test_list_and_load_every_dataset()
    test_list_elements_and_errors()
    test_dataset_info_prints()
    test_vcv_phylo_small()
    print("cells compared with R:", test_ten_datasets_match_r_cell_by_cell())
    print("all dataset tests passed")
