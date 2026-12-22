# SPDX-License-Identifier: GPL-2.0-or-later
"""metafor.reshape.rclass() against class() in R for fitted models and what is derived from them.

Oracle: tests/port/data/rclass_objects_r534.json (make_rclass_objects_oracle.R; R 4.6.0, metafor 5.3-4).

Until 21 December 2026: a robust fit gave robust.rma, rma.uni, rma (R: robust.rma, rma, rma.uni), logLik() gave
numeric (R: logLik), summary() of a fit and a character column of an escalc object raised "No R class mapping".

Run:  python3 -m pytest tests/port/test_rclass_objects_r.py"""
import json
import os
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor.reshape import rclass

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "data", "rclass_objects_r534.json")) as _fh:
    O = json.load(_fh)

BCG = dict(trial=np.arange(1, 14), author=["Aronson", "Ferguson & Simes", "Rosenthal et al", "Hart & Sutherland", "Frimodt-Moller et al",
                                           "Stein & Aronson", "Vandiviere et al", "TPT Madras", "Coetzee & Berjak", "Rosenthal et al",
                                           "Comstock et al", "Comstock & Webster", "Comstock et al"],
           year=np.array([1948, 1949, 1960, 1977, 1973, 1953, 1973, 1980, 1968, 1961, 1974, 1969, 1976]),
           tpos=[4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27], tneg=[119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886],
           cpos=[11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29], cneg=[128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825],
           ablat=np.array([44, 55, 42, 52, 13, 44, 19, 13, 27, 42, 18, 33, 33]),
           alloc=["random", "random", "random", "random", "alternate", "alternate", "random", "random", "random", "systematic", "systematic",
                  "systematic", "systematic"])


def _objects():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        dat = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=BCG)
        res = mf.rma("yi", "vi", data=dat, method="ML")
        mv = mf.rma_mv("yi", "vi", random="~ 1 | trial", data=dat)
        ls = mf.rma("yi", "vi", scale="~ ablat", data=dat)
        mh = mf.rma_mh(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=BCG)
        peto = mf.rma_peto(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=BCG)
        glmm = mf.rma_glmm(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=BCG)
        sel = mf.selmodel(res, type="beta")
        tf = mf.trimfill(res)
        rob = mf.robust(res, cluster=BCG["trial"])
        robmv = mf.robust(mv, cluster=BCG["trial"])
        fits = {"rma.uni": res, "rma.mv": mv, "rma.ls": ls, "rma.mh": mh, "rma.peto": peto, "rma.glmm": glmm, "selmodel": sel,
                "trimfill": tf, "robust.uni": rob, "robust.mv": robmv}
        out = dict(fits)
        for k, f in fits.items():
            out["summary." + k.replace("rma.", "")] = mf.summary(f)
        out.update({"logLik.uni": mf.logLik(res), "logLik.uni.REML": mf.logLik(res, REML=True), "logLik.mv": mf.logLik(mv),
                    "logLik.ls": mf.logLik(ls), "logLik.mh": mf.logLik(mh), "logLik.glmm": mf.logLik(glmm),
                    "logLik.selmodel": mf.logLik(sel), "logLik.robust": mf.logLik(rob),
                    "col.alloc": dat["alloc"], "col.author": dat["author"], "col.yi": dat["yi"], "col.year": dat["year"],
                    "col.trial": dat["trial"], "escalc": dat, "AIC": mf.AIC(res), "coef": mf.coef(res), "vcov": mf.vcov(res),
                    "nobs": mf.nobs(res)})
    return out


OBJ = _objects()
KEYS = [k for k in O if k not in ("session", "robust.ls")]


def test_every_oracle_entry_has_an_object():
    assert sorted(KEYS) == sorted(OBJ)
    assert "error" in O["robust.ls"]                     # R has no robust() for rma.ls fits


@pytest.mark.parametrize("key", KEYS)
def test_rclass_equals_r(key):
    assert rclass(OBJ[key]) == O[key]


def test_loglik_is_still_a_number():
    ll = OBJ["logLik.uni"]
    assert isinstance(ll, float) and repr(ll) == repr(float(ll)) and ll + 0.0 == float(ll)
    assert type(ll + 0.0) is float
    assert rclass(float(ll)) == ["numeric"]


def test_unknown_objects_still_raise():
    with pytest.raises(TypeError, match="No R class mapping"):
        rclass(object())
    with pytest.raises(TypeError, match="No R class mapping"):
        rclass(np.array([1, "a", None], dtype=object))
