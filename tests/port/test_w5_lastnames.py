# SPDX-License-Identifier: GPL-2.0-or-later
"""Differences from R found by lane py-lastnames (metafor 5.3-4, R 4.6.0), fixed in src.  R values read on 2026-12-05."""
import numpy as np
import pytest  # noqa: F401

import metafor as mf


def test_decimal_in_function_argument():
    # R: model.matrix(~ abs(x1 - 1.2)) -> intercept and |x1 - 1.2|
    x1 = np.array([1.2, 0.4, 2.1])
    X, names = mf.model_matrix_rhs("abs(x1 - 1.2)", {"x1": x1}, 3)
    assert np.allclose(X[:, 0], 1)
    assert np.allclose(X[:, 1], np.abs(x1 - 1.2))
    assert names[0] == "intrcpt"


def test_digits_option_length_one_named():
    # R .get.digits: a length-one digits option is one number for all nine parts, whatever its name
    try:
        mf.setmfopt(digits={"se": 1})
        d = mf.get_digits()
        assert all(d[n] == 1 for n in d if n != "pval") and d["pval"] == 2
        mf.setmfopt(digits={"e": 7})
        assert all(v == 7 for v in mf.get_digits().values())
        mf.setmfopt(digits={"se": 1, "est": 3})       # length two: only the named parts
        d = mf.get_digits()
        assert d["se"] == 1 and d["est"] == 3 and d["ci"] == 4
    finally:
        mf.setmfopt(digits=None)


def test_default_digits_pval_at_least_2():
    # R: attr(escalc(..., digits=0), "digits") and digits=1 have pval 2, the others 0 / 1
    for v in (0, 1):
        d = mf.default_digits(v)
        assert d["pval"] == 2 and d["est"] == v
    assert mf.default_digits(3)["pval"] == 3


def test_vcv_phylo_corr_zero_tip_diagonal():
    # ape::vcv(corr=TRUE): the diagonal is exactly 1 (cov2cor); off-diagonals with a zero variance are NaN
    C, tips = mf.vcv_phylo("((A:0,B:1):0,(C:1,D:1):1);", corr=True)
    assert tips == ["A", "B", "C", "D"]
    assert np.allclose(np.diag(C), 1)
    assert np.isnan(C[0, 1]) and np.isnan(C[1, 0])
    assert C[2, 3] == pytest.approx(0.5) and C[1, 2] == 0


def test_render_gosh_wrong_class():
    yi = np.array([0.1, 0.3, -0.2, 0.4]); vi = np.array([0.04, 0.05, 0.03, 0.06])
    with pytest.raises(Exception) as e:
        mf.render_gosh(mf.rma(yi, vi))
    assert str(e.value) == "Argument 'x' must be an object of class \"gosh.rma\"."


def test_reporter_rmd_abbreviated_format():
    yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    res = mf.rma(yi, vi)
    a = mf.reporter_rmd(res, format="pdf")
    b = mf.reporter_rmd(res, format="pdf_document")
    assert a == b
    assert a[:3] == ["---", "output:", "  pdf_document:"]
