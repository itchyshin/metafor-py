# SPDX-License-Identifier: GPL-2.0-or-later
"""predict() on rma_mv fits: partial level names, levels that are not (both) specified, hetvar, and prob without a
prediction interval; and selmodel() on robust fits, against live R (metafor 5.3-4), 23 Dec 2026.  Reference:
oracle_predict_levels_review_23dec/oracle.json, made by make_oracle.R.  The variance components are fixed, so no
optimiser is involved.
"""
import json
import os
import warnings

import numpy as np
import pytest

import metafor as mf

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oracle_predict_levels_review_23dec")
with open(os.path.join(HERE, "oracle.json")) as fh:
    ORACLE = json.load(fh)


def _num(v):
    return np.array([np.nan if z == "NA" else float(z) for z in (v if isinstance(v, list) else [v])])


D = {k: np.array(v, dtype=object) if k == "arm" else _num(v) for k, v in ORACLE["data"].items()}
for _k in ("tm", "st", "es"):
    D[_k] = D[_k].astype(int)
_HCS = dict(random="~ arm | st", struct="HCS", tau2=[0.05, 0.02, 0.1], rho=0.4)
_GH = dict(random=["~ arm | st", "~ tm | es"], struct=["HCS", "HCS"], tau2=[0.05, 0.02, 0.1], rho=0.4,
           gamma2=[0.01, 0.03, 0.06], phi=0.2)
MODELS = {"hcs": _HCS, "hcsx": dict(_HCS, mods="~ x"), "fe": dict(_HCS, method="FE"), "gh": _GH,
          "ghx": dict(_GH, mods="~ x"),
          "genx": dict(random="~ x | st", struct="GEN", tau2=[0.05, 0.02], rho=0.1, mods="~ x")}


@pytest.mark.parametrize("case", ORACLE["predict"], ids=lambda c: c["model"] + "-" + json.dumps(c["args"]))
def test_predict_levels_and_prob(case):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = mf.rma_mv(D["yi"], D["vi"], data=D, **MODELS[case["model"]])
    kw = {k.replace(".", "_"): v for k, v in case["args"].items()}
    want = case["result"]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        if want.get("error") is not None:
            with pytest.raises(ValueError) as err:
                mf.predict(res, **kw)
            assert str(err.value) == want["error"]
            return
        got = mf.predict(res, **kw)
    assert [str(z.message) for z in w] == want["warnings"]
    for key in ("pred", "se", "ci.lb", "ci.ub", "pi.lb", "pi.ub", "pi.se", "prob"):
        val = getattr(got, key.replace(".", "_"), None)
        assert (val is None) == (key not in want), key
        if val is not None:
            np.testing.assert_allclose(np.asarray(val, dtype=float), _num(want[key]), rtol=1e-8, atol=1e-10,
                                       equal_nan=True, err_msg=key)
    for key in ("tau2.level", "gamma2.level"):
        lev = getattr(got, key.replace(".", "_"), None)
        assert (lev is None) == (key not in want), key
        if lev is not None:
            assert ["NA" if v != v else str(v) for v in lev] == want[key]


@pytest.mark.parametrize("clubSandwich", [False, True])
def test_selmodel_refuses_robust_fits(clubSandwich):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.robust(mf.rma(D["yi"], D["vi"]), cluster=D["st"], clubSandwich=clubSandwich)
    with pytest.raises(ValueError) as err:
        mf.selmodel(r, type="beta")
    assert str(err.value) == ORACLE["selmodel"][int(clubSandwich)]
