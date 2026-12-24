"""W5 round 9, Python fix cluster 2: differences from R found by the lanes py-lastnames-r2 (render_gosh mean at an
exact tie, reporter_rmd directory check, vcv_phylo error texts).  R values: R 4.6.0, metafor 5.3-4, ape 5.8-1."""
import numpy as np
import pytest

import metafor as mf
from metafor.tr_print_permutest_gosh_profile_selmodel import _r_mean


def test_r_mean_two_pass_at_exact_tie():
    # R: k <- rep(2:7, choose(7, 2:7)); sum(k) is 441, mean(k) is 3.6750000000000016 (prints 3.68 with 2 digits);
    # sum(k)/120 is 3.6749999999999998 (prints 3.67)
    k = np.repeat(np.arange(2.0, 8.0), [21, 35, 35, 21, 7, 1])
    assert k.sum() / len(k) == 3.6749999999999998
    assert _r_mean(k) == 3.6750000000000016
    assert "%.2f" % _r_mean(k) == "3.68"


def test_r_mean_plain_cases():
    assert _r_mean(np.array([1.0, 2.0, 4.0])) == 7.0 / 3.0
    assert _r_mean(np.array([0.5])) == 0.5


def _fit():
    yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    return mf.rma(yi, vi)


def test_reporter_rmd_missing_directory():
    # R: reporter(res, dir = "/nonexistent/dir/zzz") stops with this text
    with pytest.raises(ValueError) as e:
        mf.reporter_rmd(_fit(), dir_="/nonexistent/dir/zzz")
    assert str(e.value) == "Specified directory does not exist."


def test_reporter_rmd_directory_not_a_string():
    with pytest.raises(ValueError) as e:
        mf.reporter_rmd(_fit(), dir_=3)
    assert str(e.value) == "Argument 'dir' must be a character string."


def test_reporter_rmd_format_is_checked_before_directory():
    # R: match.arg(format) comes before the directory check
    with pytest.raises(ValueError) as e:
        mf.reporter_rmd(_fit(), dir_="/nonexistent/dir/zzz", format="xml_document")
    assert str(e.value).startswith("'arg' should be one of")


def test_reporter_rmd_existing_directory_and_placeholder(tmp_path):
    res = _fit()
    lines = mf.reporter_rmd(res, dir_=str(tmp_path))
    assert any(str(tmp_path) in line for line in lines)
    assert mf.reporter_rmd(res)[:3] == ["---", "output:", "  html_document:"]      # default "<DIR>" is not checked


@pytest.mark.parametrize("tree,msg", [
    ("((A,B),(C,D));", "the tree has no branch lengths"),                                    # ape::vcv.phylo()
    ("((A:1,B:1);", "numbers of left and right parentheses in Newick string not equal"),     # ape::read.tree()
    ("((A:1,B:1)));", "numbers of left and right parentheses in Newick string not equal"),
])
def test_vcv_phylo_error_texts_of_ape(tree, msg):
    with pytest.raises(ValueError) as e:
        mf.vcv_phylo(tree)
    assert str(e.value) == msg


def test_predict_vcov_names_of_a_single_prediction():
    # R: predict(..., vcov=TRUE)$vcov has dimnames "1" for one predicted value; only the label of the prediction
    # itself is blanked (R names vcovpred before it sets slab to "")
    yi = np.array([0.12, -0.51, 0.85, 0.08, 0.57, -0.35, 1.02, 0.19])
    vi = np.array([0.040, 0.025, 0.060, 0.015, 0.032, 0.048, 0.071, 0.020])
    D = dict(yi=yi, vi=vi, x1m=np.array([1.2, 0.4, 2.1, 0.9, 1.6, 0.2, 2.5, 1.1]),
             x2m=np.array([0, 1, 0, 1, 1, 0, 0, 1.0]))
    fits = [(mf.rma_uni(yi, vi), {}),
            (mf.rma_uni("yi", "vi", mods="~ x1m", data=D), dict(newmods=0.5)),
            (mf.rma_uni("yi", "vi", mods="~ x1m", scale="~ x2m", data=D), dict(newmods=0.5)),
            (mf.rma_uni("yi", "vi", mods="~ x1m", scale="~ x2m", data=D), dict(newscale=1))]
    for fit, kw in fits:
        p = mf.predict(fit, vcov=True, **kw)
        assert p.vcov.rownames == ["1"] and p.vcov.colnames == ["1"]
        assert list(p.pred.slab) == [""]
    p = mf.predict(fits[1][0], newmods=[0.5, 1.0], vcov=True)
    assert p.vcov.rownames == ["1", "2"]
