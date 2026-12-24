# SPDX-License-Identifier: GPL-2.0-only
"""relevel() and droplevels() of a factor column inside a formula term, against R metafor 5.3-4.

``relevel(f, ref)`` moves a level (name or position) to the front; ``droplevels(f)`` drops the unused levels; a
column that is not a factor stops as in R.  The R script beside this file (``test_gaps_relevel_22dec_make.R``) made
the values (hexadecimal doubles, macOS arm64).
"""
import math
import platform
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor as mf
import metafor._mv_optim as _mvo

R_ARITH = bool(_mvo._R_LINALG) and platform.system() == "Darwin" and platform.machine() == "arm64"

D = pd.DataFrame(dict(yi=[0.2, -0.1, 0.35, 0.05, 0.4, -0.25, 0.15, 0.3, -0.05, 0.1, 0.45, 0.0],
                      vi=[0.04, 0.05, 0.03, 0.06, 0.04, 0.05, 0.03, 0.07, 0.04, 0.05, 0.06, 0.03]))
D["g"] = pd.Categorical(list("abcd") * 3, categories=list("abcde"))
D["ch"] = list("abcd") * 3
D["og"] = pd.Categorical(list("abcd") * 3, categories=list("abcd"), ordered=True)

# formula, coefficient names, beta, error message (R 5.3-4)
CASES = [
    ("droplevels(g)", ['intrcpt', 'droplevels(g)b', 'droplevels(g)c', 'droplevels(g)d'], ['0x1.7777777777774p-3', '-0x1.111111111110bp-2', '0x1.b4e81b4e81b4ep-4', '-0x1.a8c536fe1a8c4p-4'], None),
    ("relevel(g, ref = 'c')", ['intrcpt', 'relevel(g, ref = "c")a', 'relevel(g, ref = "c")b', 'relevel(g, ref = "c")d'], ['0x1.28f5c28f5c28dp-2', '-0x1.b4e81b4e81b47p-4', '-0x1.7e4b17e4b17e3p-2', '-0x1.aed6a9264e205p-3'], None),
    ("relevel(g, 'c')", ['intrcpt', 'relevel(g, "c")a', 'relevel(g, "c")b', 'relevel(g, "c")d'], ['0x1.28f5c28f5c28dp-2', '-0x1.b4e81b4e81b47p-4', '-0x1.7e4b17e4b17e3p-2', '-0x1.aed6a9264e205p-3'], None),
    ("relevel(g, ref = 3)", ['intrcpt', 'relevel(g, ref = 3)a', 'relevel(g, ref = 3)b', 'relevel(g, ref = 3)d'], ['0x1.28f5c28f5c28dp-2', '-0x1.b4e81b4e81b47p-4', '-0x1.7e4b17e4b17e3p-2', '-0x1.aed6a9264e205p-3'], None),
    ("relevel(g, ref = 'e')", ['intrcpt', 'relevel(g, ref = "e")a', 'relevel(g, ref = "e")b', 'relevel(g, ref = "e")c'], ['0x1.4629b7f0d4629p-4', '0x1.a8c536fe1a8cap-4', '-0x1.4dbf86a314dbfp-3', '0x1.aed6a9264e20dp-3'], None),
    ("relevel(g, ref = 'z')", None, None, "'ref' must be an existing level"),
    ("relevel(g, ref = 9)", None, None, "ref = 9 must be in 1L:5"),
    ("relevel(ch, ref = 'c')", None, None, "'relevel' only for (unordered) factors"),
    ("relevel(og, ref = 'c')", None, None, "'relevel' only for unordered factors"),
    ("droplevels(ch)", None, None, "no applicable method for 'droplevels' applied to an object of class \"character\""),
]


@pytest.mark.parametrize("fm,names,beta,err", CASES, ids=[c[0] for c in CASES])
def test_matches_r(fm, names, beta, err):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if err is not None:
            with pytest.raises(ValueError) as e:
                mf.rma("yi", "vi", mods="~ " + fm, data=D, method="REML")
            assert str(e.value) == err
            return
        f = mf.rma("yi", "vi", mods="~ " + fm, data=D, method="REML")
    assert list(f.beta_names) == names
    if R_ARITH:
        np.testing.assert_allclose(np.ravel(f.beta), [float.fromhex(s) for s in beta], rtol=1e-9, atol=0)
