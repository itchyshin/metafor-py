# SPDX-License-Identifier: GPL-2.0-only
"""cut() with numeric breaks, labels, right, include.lowest, dig.lab and ordered_result in mods, against R metafor 5.3-4.

The level names are R's: the breaks written by formatC() with ``dig.lab`` significant digits (more until they differ),
as ``(a,b]`` or ``[a,b)``, first or last interval closed with ``include.lowest``; ``Inf`` and ``-Inf`` are padded to a
common width (``(5, Inf]``); ``labels = FALSE`` gives the integer codes as a numeric column; ``cut(x, 3)`` makes
three equal-width intervals over the range.  The R script beside this file (``test_gaps_cut_22dec_make.R``) made the
values below as hexadecimal doubles (macOS arm64).  Coefficients of an ordered factor (``ordered_result = TRUE``) use
the polynomial contrasts, which the port computes to about 1e-13, not to the last bit; they are compared to 1e-11.
"""
import platform

import numpy as np
import pandas as pd
import pytest

import metafor as mf
import metafor._mv_optim as _mvo

R_ARITH = bool(_mvo._R_LINALG) and platform.system() == "Darwin" and platform.machine() == "arm64"

D = pd.DataFrame(dict(
    yi=[0.2, -0.1, 0.35, 0.05, 0.4, -0.25, 0.15, 0.3, -0.05, 0.1, 0.45, 0.0],
    vi=[0.04, 0.05, 0.03, 0.06, 0.04, 0.05, 0.03, 0.07, 0.04, 0.05, 0.06, 0.03],
    x=[1.5, 2.25, 3.0, 4.5, 5.25, np.nan, 6.0, 7.5, 8.25, 9.0, 10.5, 11.25],
    z=[0.5, -1.0, 0.25, 2.0, -0.75, 1.5, 0.0, 1.25, -2.0, 0.75, 1.0, -0.5]))

# formula, coefficient names, beta, k -- or formula, 'ERR', R's message
CASES = [
    ("cut(x, c(0, 5, 10, 15))", ["intrcpt", "cut(x, c(0, 5, 10, 15))(5,10]", "cut(x, c(0, 5, 10, 15))(10,15]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, breaks = c(0, 5, 10, 15))", ["intrcpt", "cut(x, breaks = c(0, 5, 10, 15))(5,10]", "cut(x, breaks = c(0, 5, 10, 15))(10,15]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(0, 5, 10, 15), right = FALSE)", ["intrcpt", "cut(x, c(0, 5, 10, 15), right = FALSE)[5,10)", "cut(x, c(0, 5, 10, 15), right = FALSE)[10,15)"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(1.5, 5, 10, 11.25))", ["intrcpt", "cut(x, c(1.5, 5, 10, 11.25))(5,10]", "cut(x, c(1.5, 5, 10, 11.25))(10,11.2]"], ['0x1.2100648a51ba4p-3', '0x1.f0f5ace78f473p-6', '0x1.4b0c46fcfccb2p-6'], 10),
    ("cut(x, c(1.5, 5, 10, 11.25), include.lowest = TRUE)", ["intrcpt", "cut(x, c(1.5, 5, 10, 11.25), include.lowest = TRUE)(5,10]", "cut(x, c(1.5, 5, 10, 11.25), include.lowest = TRUE)(10,11.2]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(1.5, 5, 10, 11.25), right = FALSE, include.lowest = TRUE)", ["intrcpt", "cut(x, c(1.5, 5, 10, 11.25), right = FALSE, include.lowest = TRUE)[5,10)", "cut(x, c(1.5, 5, 10, 11.25), right = FALSE, include.lowest = TRUE)[10,11.2]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(1.5, 5, 10, 11.25), right = FALSE)", ["intrcpt", "cut(x, c(1.5, 5, 10, 11.25), right = FALSE)[5,10)", "cut(x, c(1.5, 5, 10, 11.25), right = FALSE)[10,11.2)"], ['0x1.4e25b9efd4e22p-3', '0x1.d6f503861d799p-8', '0x1.25b9efd4e25bcp-2'], 10),
    ("cut(x, c(0, 5, 10, 15), labels = c(\"lo\", \"mid\", \"hi\"))", ["intrcpt", "cut(x, c(0, 5, 10, 15), labels = c(\"lo\", \"mid\", \"hi\"))mid", "cut(x, c(0, 5, 10, 15), labels = c(\"lo\", \"mid\", \"hi\"))hi"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(0, 5, 10, 15), labels = FALSE)", ["intrcpt", "cut(x, c(0, 5, 10, 15), labels = FALSE)"], ['0x1.60addea45e69bp-3', '-0x1.2aba1a3e7d456p-8'], 11),
    ("cut(x, c(0, 5, 10, 15), labels = c(\"lo\", \"mid\", \"hi\"), ordered_result = TRUE)", ["intrcpt", "cut(x, c(0, 5, 10, 15), labels = c(\"lo\", \"mid\", \"hi\"), ordered_result = TRUE).L", "cut(x, c(0, 5, 10, 15), labels = c(\"lo\", \"mid\", \"hi\"), ordered_result = TRUE).Q"], ['0x1.4aca3c07da30cp-3', '-0x1.c7dd20f76446ap-8', '-0x1.6a2161b76ce05p-7'], 11),
    ("cut(x, c(-Inf, 5, Inf))", ["intrcpt", "cut(x, c(-Inf, 5, Inf))(5, Inf]"], ['0x1.4e25b9efd4e21p-3', '0x1.24fdcb933b1b8p-10'], 11),
    ("cut(x, c(-Inf, 2.5, 5, Inf), right = FALSE)", ["intrcpt", "cut(x, c(-Inf, 2.5, 5, Inf), right = FALSE)[2.5,5)", "cut(x, c(-Inf, 2.5, 5, Inf), right = FALSE)[5, Inf)"], ['0x1.1111111111111p-4', '0x1.777777777776fp-3', '0x1.8fce59fce59f6p-4'], 11),
    ("cut(x, c(0, 1234.5678, 20000))", ["intrcpt"], ['0x1.4f9bbc3a7cdddp-3'], 11),
    ("cut(x, c(0, 5.123456, 10.123457, 15))", ["intrcpt", "cut(x, c(0, 5.123456, 10.123457, 15))(5.12,10.1]", "cut(x, c(0, 5.123456, 10.123457, 15))(10.1,15]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(0, 5.1234, 5.1236, 15), dig.lab = 4)", ["intrcpt", "cut(x, c(0, 5.1234, 5.1236, 15), dig.lab = 4)(5.124,15]"], ['0x1.4e25b9efd4e21p-3', '0x1.24fdcb933b1b8p-10'], 11),
    ("cut(x, c(0, 5.1234, 5.1236, 15))", ["intrcpt", "cut(x, c(0, 5.1234, 5.1236, 15))(5.124,15]"], ['0x1.4e25b9efd4e21p-3', '0x1.24fdcb933b1b8p-10'], 11),
    ("cut(x, c(0, 1e5, 1e6))", ["intrcpt"], ['0x1.4f9bbc3a7cdddp-3'], 11),
    ("cut(x, c(0, 0.0001, 100))", ["intrcpt"], ['0x1.4f9bbc3a7cdddp-3'], 11),
    ("cut(x, c(-5, 0, 5, 10, 15))", ["intrcpt", "cut(x, c(-5, 0, 5, 10, 15))(0,5]", "cut(x, c(-5, 0, 5, 10, 15))(5,10]"], ['0x1.377a0dbca3e38p-3', '0x1.425828d6e200ep-7', '0x1.2e5842a1a634fp-6'], 11),
    ("cut(x, c(15, 10, 5, 0))", ["intrcpt", "cut(x, c(15, 10, 5, 0))(5,10]", "cut(x, c(15, 10, 5, 0))(10,15]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(0, 5, 5, 15))", 'ERR', "'breaks' are not unique"),
    ("cut(x, c(0, 5))", 'ERR', "contrasts can be applied only to factors with 2 or more levels"),
    ("cut(x, 3)", ["intrcpt", "cut(x, 3)(4.75,8]", "cut(x, 3)(8,11.3]"], ['0x1.4e25b9efd4e1fp-3', '0x1.a37ed44f5712ap-4', '-0x1.3896e7bf53895p-4'], 11),
    ("cut(z, c(-2, -0.5, 0, 0.5, 2))", ["intrcpt", "cut(z, c(-2, -0.5, 0, 0.5, 2))(-0.5,0]", "cut(z, c(-2, -0.5, 0, 0.5, 2))(0,0.5]", "cut(z, c(-2, -0.5, 0, 0.5, 2))(0.5,2]"], ['0x1.a4ccb0e385ce4p-4', '0x1.83336b05c12fp-5', '0x1.715b3740463bap-3', '0x1.55425c5acc9cp-7'], 11),
    ("cut(z, c(-2, -0.5, 0, 0.5, 2), include.lowest = TRUE)", ["intrcpt", "cut(z, c(-2, -0.5, 0, 0.5, 2), include.lowest = TRUE)(-0.5,0]", "cut(z, c(-2, -0.5, 0, 0.5, 2), include.lowest = TRUE)(0,0.5]", "cut(z, c(-2, -0.5, 0, 0.5, 2), include.lowest = TRUE)(0.5,2]"], ['0x1.0ba76d97b99a7p-4', '0x1.5abef8ceaccc1p-4', '0x1.c03d8f405daf5p-3', '0x1.7b1ab106a9d62p-5'], 12),
    ("cut(z, c(-2, 0, 2), dig.lab = 1)", ["intrcpt", "cut(z, c(-2, 0, 2), dig.lab = 1)(0,2]"], ['0x1.dce5ac5a68222p-4', '0x1.ff05bf33910bp-5'], 11),
    ("cut(x, c(0, 5, 10, 15)) + z", ["intrcpt", "cut(x, c(0, 5, 10, 15))(5,10]", "cut(x, c(0, 5, 10, 15))(10,15]", "z"], ['0x1.14f1c93552503p-3', '0x1.e1d3dddf58996p-5', '0x1.e4169fde0e2e2p-7', '0x1.3e1a98581ac6fp-4'], 11),
    ("cut(x, c(0, 5, 10, 15)):z", ["intrcpt", "cut(x, c(0, 5, 10, 15))(0,5]:z", "cut(x, c(0, 5, 10, 15))(5,10]:z", "cut(x, c(0, 5, 10, 15))(10,15]:z"], ['0x1.54ef3e419a08dp-3', '0x1.24cd8d4998f9fp-5', '0x1.b29a6988e3745p-5', '0x1.3333333333335p-2'], 11),
    ("cut(x, c(0, 5, 10, 15))*z", ["intrcpt", "cut(x, c(0, 5, 10, 15))(5,10]", "cut(x, c(0, 5, 10, 15))(10,15]", "z", "cut(x, c(0, 5, 10, 15))(5,10]:z", "cut(x, c(0, 5, 10, 15))(10,15]:z"], ['0x1.2c13416435009p-3', '0x1.553a4bc6cfcb7p-5', '0x1.c7fc73bf8c955p-9', '0x1.5a6fc1fdbbb9fp-5', '0x1.066ae2082c165p-6', '0x1.07e53af37bbbep-2'], 11),
    ("0 + cut(x, c(0, 5, 10, 15))", ["cut(x, c(0, 5, 10, 15))(0,5]", "cut(x, c(0, 5, 10, 15))(5,10]", "cut(x, c(0, 5, 10, 15))(10,15]"], ['0x1.4b9f904a12041p-3', '0x1.5d451610d8aa5p-3', '0x1.377a0dbca3e38p-3'], 11),
    ("cut(x, c(0, 5, 10, 15), labels = c(\"a\", \"a\", \"b\"))", ["intrcpt", "cut(x, c(0, 5, 10, 15), labels = c(\"a\", \"a\", \"b\"))b"], ['0x1.5649f640c9d16p-3', '-0x1.18b6186cb4f2dp-6'], 11),
    ("cut(x, c(0, 5, 10, 15), labels = c(\"a\", \"b\"))", 'ERR', "number of intervals and length of 'labels' differ"),
    ("cut(x + 1, c(0, 5, 10, 15))", ["intrcpt", "cut(x + 1, c(0, 5, 10, 15))(5,10]", "cut(x + 1, c(0, 5, 10, 15))(10,15]"], ['0x1.7eccb40c2e492p-3', '-0x1.02069ad380be6p-5', '-0x1.29c2ee84e9389p-5'], 11),
    ("cut(x, c(0, 5, 10, 15), right = F)", ["intrcpt", "cut(x, c(0, 5, 10, 15), right = F)[5,10)", "cut(x, c(0, 5, 10, 15), right = F)[10,15)"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(0, 5, 10, 15), TRUE)", 'ERR', "number of intervals and length of 'labels' differ"),
    ("cut(x, c(0, 100, 200))", ["intrcpt"], ['0x1.4f9bbc3a7cdddp-3'], 11),
    ("cut(x, c(0, 3, 6, 9, 12))", ["intrcpt", "cut(x, c(0, 3, 6, 9, 12))(3,6]", "cut(x, c(0, 3, 6, 9, 12))(6,9]", "cut(x, c(0, 3, 6, 9, 12))(9,12]"], ['0x1.7be1de54171f9p-3', '0x1.a158f878d42cap-6', '-0x1.9765a7fa5cad6p-4', '-0x1.095255a252dafp-5'], 11),
    ("cut(x, c(0, 12.5, 1e10))", ["intrcpt"], ['0x1.4f9bbc3a7cdddp-3'], 11),
    ("cut(x, c(0, 5, 10, 1e15))", ["intrcpt", "cut(x, c(0, 5, 10, 1e+15))(5,10]", "cut(x, c(0, 5, 10, 1e+15))(10,1e+15]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(0, 5, 10, 123456789))", ["intrcpt", "cut(x, c(0, 5, 10, 123456789))(5,10]", "cut(x, c(0, 5, 10, 123456789))(10,1.23e+08]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(0, 5, 10, 15), dig.lab = 2)", ["intrcpt", "cut(x, c(0, 5, 10, 15), dig.lab = 2)(5,10]", "cut(x, c(0, 5, 10, 15), dig.lab = 2)(10,15]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(0, 5, 10, 15), dig.lab = 15)", ["intrcpt", "cut(x, c(0, 5, 10, 15), dig.lab = 15)(5,10]", "cut(x, c(0, 5, 10, 15), dig.lab = 15)(10,15]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(0, 0.1+0.2, 10, 15), dig.lab = 17)", ["intrcpt", "cut(x, c(0, 0.1 + 0.2, 10, 15), dig.lab = 17)(0.30000000000000004,10]"], ['0x1.3333333333332p-3', '0x1.18b6186cb4f36p-6'], 11),
    ("cut(x, breaks = c(0, 5, 10, 15), labels = NULL)", ["intrcpt", "cut(x, breaks = c(0, 5, 10, 15), labels = NULL)(5,10]", "cut(x, breaks = c(0, 5, 10, 15), labels = NULL)(10,15]"], ['0x1.4b9f904a1203ep-3', '0x1.1a585c6c6a67fp-7', '-0x1.425828d6e2084p-7'], 11),
    ("cut(x, c(0, 5, 10, 15), TRUE, TRUE)", 'ERR', "number of intervals and length of 'labels' differ"),
    ("cut(x, c(0, 5, 10, NA))", ["intrcpt", "cut(x, c(0, 5, 10, NA))(5,10]"], ['0x1.4e25b9efd4e25p-3', '0x1.d6f503861d6f1p-8'], 9),
    ("cut(x, c(0, 5, 10, 15), ordered_result = TRUE)", ["intrcpt", "cut(x, c(0, 5, 10, 15), ordered_result = TRUE).L", "cut(x, c(0, 5, 10, 15), ordered_result = TRUE).Q"], ['0x1.4aca3c07da30cp-3', '-0x1.c7dd20f76446ap-8', '-0x1.6a2161b76ce05p-7'], 11),
]


@pytest.mark.parametrize("case", CASES, ids=[c[0] for c in CASES])
def test_matches_r(case):
    fm = case[0]
    if case[1] == "ERR":
        with pytest.raises(ValueError) as e:
            mf.rma("yi", "vi", mods="~ " + fm, data=D, method="REML")
        assert case[2] in str(e.value)
        return
    f = mf.rma("yi", "vi", mods="~ " + fm, data=D, method="REML")
    assert list(f.beta_names) == case[1]
    assert f.k == case[3]
    want = [float.fromhex(s) for s in case[2]]
    got = list(np.ravel(f.beta))
    if R_ARITH and "ordered_result" not in fm:
        assert got == want
    else:
        np.testing.assert_allclose(got, want, rtol=1e-11 if "ordered_result" in fm else 1e-6, atol=1e-12)
