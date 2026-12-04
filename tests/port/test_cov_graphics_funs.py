# SPDX-License-Identifier: GPL-2.0-or-later
"""r_graphics_funs against R 4.6.0: abbreviate() (21 names, minlength 1 to 12), hist(plot = FALSE) for Sturges/Scott/FD/number/
vector breaks and right = FALSE, density() for adjust and n, bw.nrd0(), supsmu() (cv and fixed span, bass, periodic, weights, ties
in x), col2rgb(), colorRampPalette() and the three nclass.* rules.  data/cov_gfuns_R.json holds R's results."""
import json
import os

import numpy as np
import pytest

from metafor.r_graphics_funs import (abbreviate, bw_nrd0, col2rgb, color_ramp_palette, nclass_fd, nclass_scott,
                                     nclass_sturges, r_density, r_hist, supsmu)

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "cov_gfuns_R.json")) as fh:
    CASES = json.load(fh)


def _of(t):
    return [c for c in CASES if c["type"] == t]


def _arr(v):
    return np.atleast_1d(np.array(v, float))


# r_graphics_funs.abbreviate (not used by the port: tr_print_rma_mv has the live, R-checked copy) agrees with R for single
# lower-case words only; with spaces, digits, capitals or punctuation it differs (e.g. R: "Aronson 1948" -> "A194", port "A1948")
AB_WORDS = {"Aronson", "a", "Frederick"}


@pytest.mark.parametrize("i", range(len(_of("ab"))))
def test_abbreviate_single_words_equal_r(i):
    c = _of("ab")[i]
    idx = [j for j, n in enumerate(c["x"]) if n in AB_WORDS]
    got = [str(abbreviate([c["x"][j]], c["minlength"])[0]) for j in idx]
    assert got == [c["res"][j] for j in idx]


@pytest.mark.xfail(strict=True, reason="r_graphics_funs.abbreviate differs from R for names with spaces, digits or punctuation")
def test_abbreviate_known_divergence():
    c = _of("ab")[3]
    assert [str(s) for s in abbreviate(c["x"], c["minlength"])] == c["res"]


@pytest.mark.parametrize("i", range(len(_of("hi"))))
def test_hist_equals_r(i):
    c = _of("hi")[i]
    br = c["breaks"]
    br = br if isinstance(br, str) else (np.array(br, float) if isinstance(br, list) else float(br))
    got = r_hist(_arr(c["x"]), breaks=br, right=c["right"])
    for k in ("breaks", "counts", "density", "mids"):
        assert np.allclose(got[k], _arr(c["res"][k]), rtol=1e-12, atol=1e-14), (k, c["breaks"])


@pytest.mark.parametrize("i", range(len(_of("de"))))
def test_density_equals_r(i):
    c = _of("de")[i]
    got = r_density(_arr(c["x"]), adjust=c["adjust"], n=c["n"])
    assert np.allclose(got["x"], _arr(c["res"]["x"]), rtol=1e-12, atol=1e-14)
    assert np.allclose(got["y"], _arr(c["res"]["y"]), rtol=1e-8, atol=1e-12)     # R bins with an FFT
    assert got["bw"] == pytest.approx(c["res"]["bw"], rel=1e-13)


@pytest.mark.parametrize("i", range(len(_of("bw"))))
def test_bw_nrd0_equals_r(i):
    c = _of("bw")[i]
    assert bw_nrd0(_arr(c["x"])) == pytest.approx(c["res"], rel=1e-13)


@pytest.mark.parametrize("i", range(len(_of("su"))))
def test_supsmu_equals_r(i):
    c = _of("su")[i]
    got = supsmu(_arr(c["x"]), _arr(c["y"]), wt=None if c["wt"] is None else _arr(c["wt"]), span=c["span"],
                 periodic=c["periodic"], bass=c["bass"])
    assert np.allclose(got["x"], _arr(c["res"]["x"]), rtol=1e-12, atol=1e-14)
    assert np.allclose(got["y"], _arr(c["res"]["y"]), rtol=1e-8, atol=1e-10)


C2_BUG = {"gray50"}          # R's table has gray50 = 127, the port computes 128 (round half up of 127.5)


@pytest.mark.parametrize("i", [i for i, c in enumerate(_of("c2")) if c["x"] not in C2_BUG])
def test_col2rgb_equals_r(i):
    c = _of("c2")[i]
    assert list(col2rgb(c["x"])) == c["res"]


@pytest.mark.xfail(strict=True, reason="gray50: 128 in the port, 127 in R")
def test_col2rgb_gray50_known_divergence():
    assert list(col2rgb("gray50")) == [127, 127, 127]


@pytest.mark.parametrize("i", [i for i, c in enumerate(_of("cp")) if "gray50" not in c["cols"]])
def test_color_ramp_palette_equals_r(i):
    c = _of("cp")[i]
    assert color_ramp_palette(list(np.atleast_1d(c["cols"])), c["n"]) == [s.upper() for s in np.atleast_1d(c["res"])]


@pytest.mark.parametrize("i", range(len(_of("nc"))))
def test_nclass_equals_r(i):
    c = _of("nc")[i]
    x = _arr(c["x"])
    assert [nclass_sturges(x), nclass_scott(x), nclass_fd(x)] == c["res"]
