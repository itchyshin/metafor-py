# SPDX-License-Identifier: GPL-2.0-or-later
"""x$outdat.f and x$outdat of rma.glmm fits, against live-R references (R 4.6.0, metafor 5.3-4).

Reference: oracle_r21_glmm_other/outdat_oracle.json, made by oracle_r21_glmm_other/make_oracle.R.

rma.glmm() starts with ``ai <- bi <- ci <- di <- x1i <- x2i <- t1i <- t2i <- xi <- mi <- ti <- NA_real_`` and fills
only the cells of the chosen measure, so the cells the measure does not use stay a length-one NA (not NULL) in
both lists.  Before 13 December 2026 the port stored None for them (cases a/g_umfs/el/outdat and
a/g_umfs/el/outdat.f of the result-types comparison).
"""
import json
import os
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "oracle_r21_glmm_other", "outdat_oracle.json")) as _fh:
    ORACLE = json.load(_fh)


def _df(name):
    d = ORACLE["data"][name]
    return pd.DataFrame({k: np.array([np.nan if z is None else z for z in v], float) for k, v in d.items()})


def _fit(case):
    bcg, bcgNA, bcg00, hart = _df("bcg"), _df("bcgNA"), _df("bcg00"), _df("hart")
    tab = dict(ai="tpos", bi="tneg", ci="cpos", di="cneg", measure="OR")
    calls = {
        "OR_UMFS": lambda: mf.rma_glmm(data=bcg, model="UM.FS", **tab),
        "OR_CMAL": lambda: mf.rma_glmm(data=bcg, model="CM.AL", **tab),
        "OR_n": lambda: mf.rma_glmm(ai="tpos", n1i=bcg.tpos + bcg.tneg, ci="cpos", n2i=bcg.cpos + bcg.cneg, data=bcg,
                                    measure="OR", model="CM.AL"),
        "OR_NA": lambda: mf.rma_glmm(data=bcgNA, model="CM.AL", mods="~ ablat", **tab),
        "OR_subset": lambda: mf.rma_glmm(data=bcg, model="CM.AL", subset=list(range(2, 10)), **tab),
        "OR_drop00": lambda: mf.rma_glmm(data=bcg00, model="CM.AL", **tab),
        "IRR_UMFS": lambda: mf.rma_glmm(x1i="x1i", x2i="x2i", t1i="t1i", t2i="t2i", data=hart, measure="IRR",
                                        model="UM.FS"),
        "PLO": lambda: mf.rma_glmm(xi="tpos", mi="tneg", data=bcg, measure="PLO"),
        "IRLN": lambda: mf.rma_glmm(xi="x1i", ti="t1i", data=hart, measure="IRLN"),
    }
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return calls[case]()


def _check(py, ref, label):
    assert ref["t"] != "NULL", label
    assert py is not None, label          # R: NA_real_, never NULL
    v =np.atleast_1d(np.asarray(py, dtype=float))
    assert v.shape == (ref["len"],), label
    na = np.atleast_1d(ref["na"])
    assert np.array_equal(np.isnan(v), na), label
    vals = np.atleast_1d(np.asarray(ref["v"], float))
    np.testing.assert_array_equal(v[~na], vals[~na], err_msg=label)


@pytest.mark.parametrize("case", sorted(ORACLE["cases"]))
def test_outdat_cells_follow_r(case):
    ref = ORACLE["cases"][case]
    res = _fit(case)
    assert list(res.outdat_f) == ref["names.f"]
    assert list(res.outdat) == ref["names"]
    for nm in ref["names.f"]:
        _check(res.outdat_f[nm], ref["outdat.f"][nm], "%s outdat.f$%s" % (case, nm))
    for nm in ref["names"]:
        _check(res.outdat[nm], ref["outdat"][nm], "%s outdat$%s" % (case, nm))


def test_unused_cells_are_a_scalar_na_not_none():
    res = _fit("OR_UMFS")
    for nm in ("x1i", "x2i", "t1i", "t2i", "xi", "mi", "ti"):
        assert res.outdat_f[nm] is not None and np.ndim(res.outdat_f[nm]) == 0 and np.isnan(res.outdat_f[nm])
        assert res.outdat[nm] is not None and np.ndim(res.outdat[nm]) == 0 and np.isnan(res.outdat[nm])
