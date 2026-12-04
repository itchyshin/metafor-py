"""W5 Phase 2 (Python fix lane 4): the rma.ls log-likelihood sums left to right as R's sum() does.

On the simulated data of the model-object-utilities oracle, rma(yi, vi, mods=~x1, scale=~x2, method="ML") converges in R
("relative convergence (4)", beta 0.189257300129476, 0.0288575047898746; se 0.0929421706542321, 0.070986779633026).
tau^2 is about 1e-12 for every study (alpha about -25), so the likelihood is flat; with numpy's pairwise sum in the
log-likelihood nlminb ended with false convergence (8) and the fit stopped with "did not achieve convergence".
"""
import json
import os
import warnings

import numpy as np

import metafor as mf

HERE = os.path.dirname(__file__)


def test_rma_ls_ml_flat_likelihood_converges_like_R():
    G = json.load(open(os.path.join(HERE, "oracle_tr", "rma_model_object_utilities_formula_model_matrix_update_simulate_.json")))
    D = {k: (np.array(v) if k in ("g", "slab") else np.array([np.nan if e is None else e for e in v], float)) for k, v in G["data"].items()}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma_uni("yi", "vi", mods="~ x1", scale="~ x2", data=D, method="ML")
    np.testing.assert_allclose(np.ravel(f.beta), [0.189257300129476, 0.0288575047898746], rtol=1e-8)
    np.testing.assert_allclose(np.ravel(f.se), [0.0929421706542321, 0.070986779633026], rtol=1e-8)
