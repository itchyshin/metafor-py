# SPDX-License-Identifier: GPL-2.0-or-later
"""rma.mv(cvvc=...) with every variance component fixed: R warns that the Hessian cannot be inverted (20 Dec 2026)."""
import numpy as np
import pytest

import metafor as mf
from behav20dec_live import r_run, same_warnings

CVVC = {"varcov": ('"varcov"', "varcov"), "varcor": ('"varcor"', "varcor"), "true": ("TRUE", True),
        "transf": ('"transf"', "transf")}
MODELS = {"sigma2": ("random=~1|trial, sigma2=0.1", dict(random="~ 1 | trial", sigma2=0.1)),
          "cs": ('random=~two|grp, struct="CS", tau2=0.1, rho=0.5',
                 dict(random="~ two | grp", struct="CS", tau2=0.1, rho=0.5))}


@pytest.fixture(scope="module")
def rec():
    return r_run({m + "_" + c: "rma.mv(yi, vi, %s, cvvc=%s, data=dat)" % (MODELS[m][0], CVVC[c][0])
                  for m in MODELS for c in CVVC})


@pytest.mark.parametrize("cvvc", sorted(CVVC))
@pytest.mark.parametrize("model", sorted(MODELS))
def test_all_fixed_hessian(rec, model, cvvc):
    d = mf.load_dataset("dat.bcg")
    es = mf.escalc("RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"])
    data = {"trial": list(range(1, 14)), "grp": [i % 4 + 1 for i in range(13)], "two": ["x", "y"] * 6 + ["x"]}
    res = same_warnings(lambda: mf.rma_mv(es["yi"], es["vi"], data=data, cvvc=CVVC[cvvc][1], **MODELS[model][1]),
                        rec[model + "_" + cvvc])
    assert np.all(np.isnan(np.asarray(res.vvc, float)))
