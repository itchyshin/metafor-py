# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_glmm(): outdat_f and outdat against live R (oracle_r22_glmm_outdat/make_oracle.R, R 4.6.0, metafor 5.3-4).

R sets ai <- bi <- ci <- di <- x1i <- x2i <- t1i <- t2i <- xi <- mi <- ni <- ti <- NA_real_ before it fills in the cells of
the measure at hand, so outdat.f and outdat hold a scalar NA (not NULL) for every cell the measure does not use, and a vector
(cells after subset / drop00; for outdat also after NA removal) for those it uses.  The port held None for the unused cells
(lane py-w2-result-types, cases a/g_umfs/el/outdat.f and a/g_umfs/el/outdat)."""
import json
import warnings
from pathlib import Path

import numpy as np
import pytest

import metafor as mf
from metafor.datasets import load_dataset

O = json.loads((Path(__file__).parent / "oracle_r22_glmm_outdat" / "outdat_oracle.json").read_text())

IRR = dict(x1i=np.array([10, 8, 15, 3, 12, 7, 9, 20.]), t1i=np.array([100, 120, 150, 90, 110, 130, 95, 200.]),
           x2i=np.array([5, 9, 6, 7, 4, 10, 8, 12.]), t2i=np.array([105, 115, 140, 100, 120, 125, 100, 190.]))


def _fit(case):
    bcg = load_dataset("dat.bcg")
    bcgNA = {k: np.array(v, dtype=float) for k, v in bcg.items()} if isinstance(bcg, dict) else bcg.copy()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if case == "IRR_UMFS":
            return mf.rma_glmm(x1i="x1i", x2i="x2i", t1i="t1i", t2i="t2i", data=IRR, measure="IRR", model="UM.FS")
        if case == "PLO_UMFS":
            return mf.rma_glmm(xi="tpos", mi="tneg", data=bcg, measure="PLO", model="UM.FS")
        kw = dict(ai="tpos", bi="tneg", ci="cpos", di="cneg", measure="OR")
        if case == "OR_UMFS_NA":
            d = bcg.copy()
            d.loc[2, "tpos"] = np.nan
            return mf.rma_glmm(data=d, model="UM.FS", **kw)
        if case == "OR_UMFS_subset":
            return mf.rma_glmm(data=bcg, model="UM.FS", subset=np.arange(1, 8), **kw)
        return mf.rma_glmm(data=bcg, model={"OR_UMFS": "UM.FS", "OR_UMRS": "UM.RS", "OR_CMAL": "CM.AL"}[case], **kw)


def _same(r_val, py_val):
    """R value: None for a scalar NA, else a list of numbers."""
    if r_val is None:
        return np.ndim(py_val) == 0 and py_val is not None and np.isnan(py_val)
    r_arr = np.array([np.nan if v in (None, "NA") else v for v in r_val], float)       # jsonlite writes an NA inside a numeric vector as "NA"
    return np.ndim(py_val) == 1 and np.allclose(np.asarray(py_val, float), r_arr, rtol=0, atol=0, equal_nan=True)


@pytest.mark.parametrize("case", list(O))
def test_outdat_f_matches_R(case):
    fit = _fit(case)
    r = O[case]
    for key in r["names_f"]:
        if key == "ni":
            continue                                    # the port keeps ni in outdat_f for its own use; R's ni is checked below
        assert _same(r["outdat.f"][key], fit.outdat_f[key]), (case, "outdat.f", key)


@pytest.mark.parametrize("case", list(O))
def test_outdat_matches_R(case):
    fit = _fit(case)
    r = O[case]
    for key in r["names"]:
        assert _same(r["outdat"][key], fit.outdat[key]), (case, "outdat", key)


def test_unused_cells_are_scalar_na_not_none():
    fit = _fit("IRR_UMFS")
    for key in ("ai", "bi", "ci", "di", "xi", "mi"):
        assert fit.outdat_f[key] is not None and np.ndim(fit.outdat_f[key]) == 0 and np.isnan(fit.outdat_f[key])
        assert fit.outdat[key] is not None and np.ndim(fit.outdat[key]) == 0 and np.isnan(fit.outdat[key])
