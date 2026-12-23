"""permutest() refuses at once, as R 5.3-4 does, when an exact test needs more permutations than R's largest integer.

The counts and texts are those of live R (metafor 5.3-4, dat.bcg, log risk ratios)."""
import math

import numpy as np
import pytest

import metafor as mf

LARGE = "Number of iterations requested too large."
MANY = "Too many iterations required for an exact permutation test"


@pytest.fixture(scope="module")
def dat():
    d = mf.load_dataset("dat.bcg")
    return mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=d)


def _x(dat, times):
    return np.tile(np.asarray(dat["yi"], float), times), np.tile(np.asarray(dat["vi"], float), times)


def test_exact_test_with_too_many_permutations(dat):
    fit = mf.rma("yi", "vi", mods="~ ablat + alloc", data=dat)
    assert mf.permutest(fit, exact="i") == 3113510400
    with pytest.raises(ValueError, match=LARGE):
        mf.permutest(fit, exact=True)
    with pytest.raises(ValueError, match=LARGE):
        mf.permutest(fit, iter=3_000_000_000)


def test_sign_flips(dat):
    yi, vi = _x(dat, 3)
    with pytest.raises(ValueError, match=LARGE):                          # 2^39
        mf.permutest(mf.rma(yi, vi), exact=True)
    fit = mf.rma("yi", "vi", data=dat)                                    # 2^13 <= iter: the exact test is run
    a, b = mf.permutest(fit, iter=3_000_000_000), mf.permutest(fit, exact=True)
    assert np.array_equal(np.ravel(a.pval), np.ravel(b.pval))


def test_count_beyond_a_double(dat):
    yi, vi = _x(dat, 14)
    fit = mf.rma(yi, vi, mods=np.arange(1.0, 183.0))
    assert mf.permutest(fit, exact="i") == math.inf
    with pytest.raises(ValueError, match=MANY):
        mf.permutest(fit, exact=True)


def test_location_scale(dat):
    fit = mf.rma("yi", "vi", mods="~ ablat + year", scale="~ alloc", data=dat)
    assert list(mf.permutest(fit, exact="i")) == [6227020800, 25740]
    for kw in (dict(exact=True), dict(iter=3_000_000_000)):
        with pytest.raises(ValueError, match=LARGE):
            mf.permutest(fit, **kw)
