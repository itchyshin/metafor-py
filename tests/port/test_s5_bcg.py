# SPDX-License-Identifier: GPL-2.0-or-later
"""S5: print/summary text parity with metafor 5.3-4 on the `rma` help-page BCG example.

Oracle: planning/p5/oracle-s5.json, made by make-s5.R with real R.  Every str() must equal R's
captured print() output character for character.  Also checks yi/vi against the oracle.
"""
import json
import os

import numpy as np

from metafor import anova, confint, escalc, leave1out, predict, rma

_HERE = os.path.dirname(__file__)
_CAND = [os.environ.get("ORACLE_S5", ""),
         os.path.join(_HERE, "data", "oracle-s5.json")]
_PATH = next(p for p in _CAND if p and os.path.exists(p))
with open(_PATH) as fh:
    O = json.load(fh)

# dat.bcg (metafor)
BCG = dict(
    trial=np.arange(1, 14),
    author=np.array(["Aronson", "Ferguson & Simes", "Rosenthal et al", "Hart & Sutherland", "Frimodt-Moller et al",
                     "Stein & Aronson", "Vandiviere et al", "TPT Madras", "Coetzee & Berjak", "Rosenthal et al",
                     "Comstock et al", "Comstock & Webster", "Comstock et al"]),
    year=np.array([1948, 1949, 1960, 1977, 1973, 1953, 1973, 1980, 1968, 1961, 1974, 1969, 1976]),
    tpos=np.array([4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27]),
    tneg=np.array([119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886]),
    cpos=np.array([11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29]),
    cneg=np.array([128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825]),
    ablat=np.array([44, 55, 42, 52, 13, 44, 19, 13, 27, 42, 18, 33, 33]),
    alloc=np.array(["random", "random", "random", "random", "alternate", "alternate", "random", "random", "random",
                    "systematic", "systematic", "systematic", "systematic"]))

# the R data frame column order is trial, author, year, tpos, tneg, cpos, cneg, ablat, alloc
DAT = escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=BCG)
RES = rma(DAT["yi"], DAT["vi"])
RES2 = rma(DAT["yi"], DAT["vi"], mods="~ ablat + year", data=DAT.to_dict(), method="REML")
RES3 = rma(DAT["yi"], DAT["vi"], method="FE")


def _eq(got, key):
    assert got == O[key], "%s differs from R:\n--- got\n%s\n--- R\n%s" % (key, got, O[key])


def test_yi_vi_numeric():
    np.testing.assert_allclose(DAT["yi"], O["vi_check"]["yi"], rtol=1e-12, atol=1e-14)
    np.testing.assert_allclose(DAT["vi"], O["vi_check"]["vi"], rtol=1e-12, atol=1e-14)


def test_escalc_print():
    _eq(str(DAT), "escalc_print")


def test_escalc_head():
    _eq(str(DAT.head()), "escalc_head")


def test_rma_print():
    _eq(str(RES), "rma_print")


def test_rma_summary():
    _eq(str(RES.summary()), "rma_summary")


def test_rma_mods_print():
    _eq(str(RES2), "rma_mods_print")


def test_rma_fe_print():
    _eq(str(RES3), "rma_fe_print")


def test_predict_print():
    _eq(str(predict(RES, transf=np.exp)), "predict_print")


def test_predict_mods_print():
    _eq(str(predict(RES2, newmods=[30, 1950])), "predict_mods_print")


def test_confint_print():
    _eq(str(confint(RES)), "confint_print")


def test_anova_print():
    _eq(str(anova(RES2, btt=2)), "anova_print")


def test_leave1out_print():
    _eq(str(leave1out(RES)), "leave1out_print")


def test_methods_and_repr_agree():
    assert str(RES.confint()) == str(confint(RES))
    assert repr(RES) == str(RES)
    assert repr(DAT) == str(DAT)


def test_subset_slab_consistency():
    """subset (R's rule: 1-based numbers in any order select a mask) + NA + slab: every method must label rows
    consistently, in the original study order (R: .chksubset returns a logical vector)."""
    yi = np.array([.1, .5, np.nan, .3, .8, .2, .4, .9])
    vi = np.array([.1, .2, .1, .1, .3, .2, .1, .2])
    slab = np.array(list("abcdefgh"))
    exp_slab = ["a", "b", "e", "f", "g", "h"]
    r = rma(yi, vi, mods=np.arange(8.), slab=slab, subset=np.array([8, 1, 2, 3, 5, 6, 7]))
    assert list(r.ids) == [1, 2, 3, 5, 6, 7, 8] and r.k == 6 and r.k_f == 7
    for got in (r.predict().slab, r.rstandard().slab, r.blup().slab, r.influence().inf["slab"]):
        assert list(got) == exp_slab
    r0 = rma(yi, vi, slab=slab, subset=np.array([8, 1, 2, 3, 5, 6, 7]))
    assert list(r0.leave1out().slab) == ["-" + s for s in exp_slab]
    r1 = rma(yi, vi, slab=slab, subset=np.array([True, True, True, False, True, True, True, True]))
    assert list(r1.slab) == list("abcefgh")


def test_single_prediction_has_empty_label():
    """R: predicting a single value uses "" as study label (so the printed row has no row name)."""
    assert list(predict(RES).slab) == [""]
