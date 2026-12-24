# SPDX-License-Identifier: GPL-2.0-only
"""tanh() inside a formula term, against R metafor 5.3-4 (values from ``test_gaps_formula_22dec_make.R``, macOS arm64)."""
import math
import platform
import warnings

import numpy as np
import pandas as pd

import metafor as mf
import metafor._mv_optim as _mvo

R_ARITH = bool(_mvo._R_LINALG) and platform.system() == "Darwin" and platform.machine() == "arm64"

D = pd.DataFrame(dict(
    yi=[0.2, -0.1, 0.35, 0.05, 0.4, -0.25, 0.15, 0.3, -0.05, 0.1, 0.45, 0.0],
    vi=[0.04, 0.05, 0.03, 0.06, 0.04, 0.05, 0.03, 0.07, 0.04, 0.05, 0.06, 0.03],
    x=[1.5, 2.25, 3.0, 4.5, 5.25, np.nan, 6.0, 7.5, 8.25, 9.0, 10.5, 11.25],
    z=[0.5, -1.0, 0.25, 2.0, -0.75, 1.5, 0.0, 1.25, -2.0, 0.75, 1.0, -0.5]))


TANH = (['0x1.5203c7a46f3a3p-3', '-0x1.378f377ad9ceap-10'], ['0x1.19fdb590e5f0cp+1', '0x1.1d1e0b5da56fep+1'], ['0x1.cb072d3b33ea4p+0'])


def test_tanh_matches_r():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma("yi", "vi", mods="~ tanh(x)", data=D, method="REML")
    assert list(f.beta_names) == ["intrcpt", "tanh(x)"]
    if R_ARITH:
        np.testing.assert_allclose(np.ravel(f.beta), [float.fromhex(s) for s in TANH[0]], rtol=1e-9, atol=0)
        np.testing.assert_allclose(np.ravel(f.se), [float.fromhex(s) for s in TANH[1]], rtol=1e-9, atol=0)
        assert math.isclose(float(mf.logLik(f)), float.fromhex(TANH[2][0]), rel_tol=1e-9)
