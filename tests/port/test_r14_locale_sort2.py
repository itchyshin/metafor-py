# SPDX-License-Identifier: GPL-2.0-or-later
"""Locale-order sorting beyond rma(): rma.mv levels / ranef, aggregate() mode, accent and special-letter ranks.
Each expectation is a live Rscript call (metafor 5.3-4 library); skipped when Rscript or the library is missing."""
import json
import os
import shutil
import subprocess

import numpy as np
import pytest

import metafor as mf
from metafor.reshape import _ckey

RLIB = os.environ.get("METAFOR_R_LIB", "/Users/z3437171/metafor-work/Rlib-5.3-4")
RSCRIPT = shutil.which("Rscript")
pytestmark = pytest.mark.skipif(RSCRIPT is None or not os.path.isdir(RLIB), reason="Rscript / R library 5.3-4 not available")


def run_r(code, payload=None):
    env = dict(os.environ, R_LIBS_SITE="", R_LIBS=RLIB)
    p = subprocess.run([RSCRIPT, "--vanilla", "-e", code], input=json.dumps(payload) if payload is not None else None,
                       capture_output=True, text=True, env=env, timeout=600)
    assert p.returncode == 0, p.stderr[-800:]
    return json.loads(p.stdout)


# ---- _ckey vs R sort(): accents, decomposed input, letters without a decomposition
SETS = [
    ["a", "á", "ă", "ǎ", "å", "ã", "ą", "à", "â", "ä", "ā", "ȧ", "ạ", "b"],
    ["A", "Á", "Ă", "Ǎ", "Å", "Ã", "Ą", "a", "á", "B"],
    ["e", "é", "ě", "ę", "ė", "ē", "ê", "è", "ë", "f"],
    ["c", "ç", "č", "ć", "d", "s", "š", "ş", "z", "ž", "ż"],
    ["o", "ö", "ø", "ő", "p", "Ø", "O", "oe", "of", "œ"],
    ["a", "ae", "AE", "æ", "Æ", "aez", "af", "b"],
    ["s", "ss", "SS", "ß", "sr", "st", "t"],
    ["d", "đ", "Đ", "ð", "Ð", "dz", "e"],
    ["h", "ħ", "Ħ", "i", "ij", "ı", "j", "k"],
    ["l", "ł", "Ł", "lz", "m", "n", "ŋ", "nz", "o"],
    ["t", "ŧ", "Ŧ", "u", "p", "q", "qa", "ĸ", "r"],
    ["á", "á", "a", "b", "à", "à", "é", "é", "Á", "z"],
    ["Møller", "Moller", "Möller", "Mueller", "Muller", "Łukasz", "Lukasz", "Lz"],
]


@pytest.fixture(scope="module")
def rsorted():
    code = ("x <- jsonlite::fromJSON(readLines('stdin'), simplifyVector=FALSE); "
            "cat(jsonlite::toJSON(lapply(x, function(s) as.list(sort(unique(unlist(s))))), auto_unbox=TRUE))")
    return run_r(code, SETS)


@pytest.mark.parametrize("i", range(len(SETS)))
def test_ckey_matches_r_sort(i, rsorted):
    got = sorted(set(SETS[i]), key=_ckey)
    exp = rsorted[i]
    # precomposed and decomposed spellings of one letter are equal in R; compare after collapsing ties
    assert [_ckey(z) for z in got] == [_ckey(z) for z in exp]
    for a, b in zip(got, exp):
        assert _ckey(a) == _ckey(b)


# ---- rma.mv: g.levels.f, tau2 / rho / G order and ranef() row order follow the locale order
def _mv_data(labels, k=12, seed=3):
    rng = np.random.default_rng(seed)
    rows = []
    for s in range(k):
        for j, t in enumerate(labels):
            vi = 0.02 + 0.05 * rng.random()
            yi = 0.2 * (j + 1) + 0.3 * rng.standard_normal() + 0.4 * (s % 3)
            rows.append((s + 1, t, yi, vi))
    return {"study": [r[0] for r in rows], "trt": [r[1] for r in rows],
            "yi": [r[2] for r in rows], "vi": [r[3] for r in rows]}


MV_CODE = r"""
suppressMessages(library(metafor))
d <- as.data.frame(jsonlite::fromJSON(readLines('stdin', warn=FALSE), simplifyVector=TRUE))
if (d$struct[1] == "ID1") {
  d$study <- d$study_chr
  r <- rma.mv(yi, vi, random=~1|study, data=d)
  rf <- ranef(r)
  out <- list(lev=r$g.levels.f, rn=rownames(rf[[1]]), ranef=as.numeric(rf[[1]]$intrcpt))
} else {
  r <- rma.mv(yi, vi, random=~trt|study, struct=d$struct[1], data=d)
  out <- list(lev=r$g.levels.f, tau2=as.numeric(r$tau2), rho=as.numeric(r$rho), G=as.numeric(r$G))
}
cat(jsonlite::toJSON(out, auto_unbox=FALSE, digits=NA, na="string"))
"""


def _flat(x):
    return [float(z) for z in np.ravel(np.asarray(x, dtype=float))]


@pytest.mark.parametrize("labels", [["b", "A", "B", "a"], ["trtB", "Trt_a", "trt-c", "TrtA"]])
@pytest.mark.parametrize("struct", ["HCS", "UN", "CS"])
def test_rma_mv_levels_and_params(labels, struct):
    d = _mv_data(labels)
    d["struct"] = [struct] * len(d["yi"])
    R = run_r(MV_CODE, d)
    res = mf.rma_mv(d["yi"], d["vi"], random="~ trt | study", struct=struct, data=d)
    assert list(res.g_levels_f[0]) == R["lev"][0]
    np.testing.assert_allclose(_flat(res.tau2), _flat(R["tau2"]), rtol=1e-4, atol=1e-6)
    np.testing.assert_allclose(_flat(res.rho), _flat(R["rho"]), rtol=1e-4, atol=1e-6)
    np.testing.assert_allclose(_flat(res.G), _flat(R["G"]), rtol=1e-4, atol=1e-6)


def test_rma_mv_ranef_row_order():
    labs = ["b", "A", "B", "a", "_z", "10", "9", "é"]
    rng = np.random.default_rng(5)
    study = [labs[i % len(labs)] for i in range(24)]
    d = {"study_chr": study, "study": study, "yi": list(rng.standard_normal(24) * 0.5 + 0.3),
         "vi": list(0.05 + 0.05 * rng.random(24)), "trt": ["x"] * 24, "struct": ["ID1"] * 24}
    R = run_r(MV_CODE, d)
    res = mf.rma_mv(d["yi"], d["vi"], random="~ 1 | study", data=d)
    rf = res.ranef() if hasattr(res, "ranef") else mf.ranef(res)
    tab = rf[list(rf.keys())[0]] if isinstance(rf, dict) else rf
    rn = list(tab.index) if hasattr(tab, "index") else list(tab["rownames"])
    assert rn == R["rn"]
    np.testing.assert_allclose(_flat(tab["intrcpt"]), _flat(R["ranef"]), rtol=1e-4, atol=1e-6)


# ---- aggregate(): mode of a character column (ties go to the last name in locale order)
def test_aggregate_character_mode():
    study = ["s1", "s1", "s2", "s2"]
    lab = ["a", "B", "é", "E"]
    d = {"study": study, "yi": [0.1, 0.2, 0.3, 0.4], "vi": [0.05, 0.06, 0.07, 0.08], "lab": lab}
    code = r"""
suppressMessages(library(metafor))
d <- as.data.frame(jsonlite::fromJSON(readLines('stdin'), simplifyVector=TRUE))
d <- escalc(measure="GEN", yi=yi, vi=vi, data=d)
a <- aggregate(d, cluster=study, struct="ID")
cat(jsonlite::toJSON(as.character(a$lab)))
"""
    R = run_r(code, d)
    e = mf.escalc(measure="GEN", yi=np.array(d["yi"]), vi=np.array(d["vi"]), data={**d, "yi": np.array(d["yi"]), "vi": np.array(d["vi"])})
    a = mf.aggregate(e, cluster=np.array(study, dtype=object), struct="ID")
    assert [str(z) for z in a["lab"]] == R
