"""R 5.3-4 oracle (tests/oracle_r21_asdf_family/vcovmat_1x1.json, made by r21_asdf_family_make_oracle.R).

vcov(res, type = "obs" / "fitted") of a k = 1 model is, in R, a bare number of class c("vcovmat", "numeric"): `out[not.na, not.na]` drops the dimensions.  R's print() and `[` then
stop with internal errors ("argument of length 0", "incorrect number of dimensions"), a fault of R that the package does not copy.  The package treats the bare number as the
1 x 1 matrix it should be, so that print and `[` give what R gives for the 1 x 1 vcovmat matrix (the path vcov(type = "resid") takes, which R handles without a fault).
The bare number itself (class, value) follows R."""
import json
import pathlib

import numpy as np
import pytest

import metafor as mf
from metafor import tr_list_rma_vcovmat as T

ORA = pathlib.Path(__file__).parent / "oracle_r21_asdf_family"
ORACLE = json.loads((ORA / "vcovmat_1x1.json").read_text())


def lines(s):
    """printed text as the lane compares it: trailing blanks of every line and trailing empty lines ignored."""
    ls = [z.rstrip() for z in s.split("\n")]
    while ls and ls[-1] == "":
        ls.pop()
    return ls


@pytest.fixture(scope="module")
def bare():
    return T.vcov_mat(mf.rma(yi=[0.12], vi=[0.04], method="FE"), "obs")


def test_bare_number_follows_r(bare):
    assert list(bare.cls) == ORACLE["bare"]["class"]
    assert float(bare) == ORACLE["bare"]["value"]
    assert np.ndim(bare) == 0


def test_print_of_bare_number_is_the_1x1_print(bare):
    assert lines(T.format_vcovmat(bare)) == lines(ORACLE["print_default"])
    assert lines(T.format_vcovmat(bare, digits=2)) == lines(ORACLE["print_digits2"])


def test_cell_and_row_of_bare_number(bare):
    assert T.subset_vcovmat(bare, 0, 0) == ORACLE["cell11"]
    assert T.subset_vcovmat(bare, 0) == ORACLE["row1"]


def test_col_nodrop_keeps_the_class(bare):
    out = T.subset_vcovmat(bare, None, 0, drop=False)
    assert np.asarray(out).shape == tuple(ORACLE["col1_nodrop"]["dim"])
    assert list(out.cls) == ORACLE["col1_nodrop"]["class"]
    assert float(np.asarray(out)[0, 0]) == ORACLE["col1_nodrop"]["value"]


def test_minus1_is_the_empty_matrix(bare):
    out = T.subset_vcovmat(bare, [], [])
    assert list(np.asarray(out).shape) == ORACLE["minus1"]["dim"]
    assert lines(T.format_vcovmat(out)) == lines(ORACLE["minus1"]["print"])


def test_out_of_range_block_stops_as_in_r(bare):
    with pytest.raises(IndexError, match=ORACLE["block12_err"]):
        T.subset_vcovmat(bare, [0, 1], [0, 1])


# ---- cov2cor: the diagonal is exactly 1 (R: stats::cov2cor), so a VIF of one coefficient is 1 whatever its variance ----------------------------------------------------
COR = json.loads((ORA / "cov2cor.json").read_text(encoding="utf-8"))


def _num(v):
    return np.nan if v == "NaN" or v == "NA" else float(v)


def _arr(v):
    return np.array([_num(z) for z in np.atleast_1d(v)], dtype=float)


@pytest.mark.parametrize("key", sorted(COR["cases"]))
def test_cov2cor_follows_R(key):
    from metafor.bias_tests import _cov2cor
    c = COR["cases"][key]
    n = c["n"]
    got = _cov2cor(_arr(c["V"]).reshape(n, n, order="F"))
    want = _arr(c["cor"]).reshape(n, n, order="F")
    assert np.array_equal(np.isnan(got), np.isnan(want))
    assert np.allclose(got[~np.isnan(got)], want[~np.isnan(want)], rtol=1e-12, atol=1e-12)


def test_vif_of_one_coefficient_is_1_when_the_variance_is_nan():
    """vif(<rma.ls>, table = TRUE) of a boundary fit whose vcov(type = "alpha") is NA: R's cov2cor() gives 1 on the diagonal, so the VIF of the one coefficient is 1 (live R: 1 in all 20 jittered runs)."""
    from metafor.bias_tests import _compvif
    out = _compvif(0, [[2]], np.full((2, 2), np.nan), True, False, spec=[[2]], colnames=["intrcpt", "x2"])
    assert out["vif"] == COR["dets"]["gvif_nan11"] and out["sif"] == 1.0
