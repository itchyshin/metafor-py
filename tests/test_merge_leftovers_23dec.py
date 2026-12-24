"""Points left open when the two repairs of chained calls were merged.  Values of R metafor 5.3-4 (clubSandwich for
robust()), run on 23 December 2026."""
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import mf_options

approx = pytest.approx


def bcg():
    return mf.escalc("OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))


def fit_mv(*args, **kwargs):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_mv(*args, **kwargs)


# 1. rma.mv() warns that 'ni' is disregarded, but uses it, also in place of attr(yi, "ni")

NI = list(range(100, 113))


@pytest.mark.parametrize("fit", [
    lambda d: mf.rma_mv("yi", "vi", data=d, ni=NI), lambda d: mf.rma_mv(d["yi"], d["vi"], ni=NI),
    lambda d: mf.rma_mv("yi ~ 1", "vi", data=d, ni=NI)])
def test_rma_mv_uses_ni(fit):
    with pytest.warns(mf.MetaforWarning, match=r"Extra argument \('ni'\) disregarded."):
        x = fit(bcg())
    assert x.ni.tolist() == NI


def test_rma_mv_ni_with_subset_wrong_length_and_column_name():
    assert fit_mv("yi", "vi", data=bcg(), ni=NI, subset=[1, 2, 3, 4, 5]).ni.tolist() == NI[:5]
    assert fit_mv("yi", "vi", data=bcg(), ni=[1, 2, 3]).ni is None
    with pytest.raises(ValueError, match="object 'tpos' not found"):
        fit_mv("yi", "vi", data=bcg(), ni="tpos")


# 2. Values that do not come from R

def test_bcg_log_odds_ratios_ml_as_sas_proc_mixed():
    """van Houwelingen, Arends and Stijnen (2002), Statistics in Medicine 21, 589-624 (SAS PROC MIXED)."""
    d = bcg()
    f = mf.rma_uni(yi=d["yi"], vi=d["vi"], method="ML")
    assert float(np.ravel(f.tau2)[0]) == approx(0.30245716, abs=1e-5)
    assert float(f.beta[0]) == approx(-0.74197023, abs=1e-5)
    assert float(f.se[0]) == approx(0.17795376, abs=1e-5)


Y = np.array([.9, -.2, .4, 1.1, .3, .6, -.1, .8, .2, .5, 1.0, .0, .7, .45, -.3, .35, .15, .95, .25, .65])
V = np.array([.05, .2, .11, .3, .07, .15, .09, .25, .13, .4, .06, .18, .08, .22, .1, .12, .35, .14, .16, .19])
MOD = np.array([.1, -1.2, .5, 1.4, -.3, .8, -.9, .2, 0, 1.1, 1.6, -.6, .4, -.1, -1.5, .7, .3, 1.2, -.4, .9])
CL = np.repeat(np.arange(6), [2, 4, 3, 5, 2, 4])


def test_cr3_is_the_leave_one_cluster_out_sum():
    """Bell and McCaffrey (2002): with the weights of the fit kept fixed, CR3 is the sum over clusters of the squared
    change of the estimates when the cluster is left out."""
    f = mf.rma_uni(yi=Y, vi=V, mods=MOD)
    r = mf.robust(f, cluster=CL, clubSandwich=True, vcov="CR3")
    X = np.column_stack([np.ones(len(Y)), MOD])
    w = 1 / (V + float(np.ravel(f.tau2)[0]))

    def coef(keep):
        return np.linalg.solve((X[keep].T * w[keep]) @ X[keep], (X[keep].T * w[keep]) @ Y[keep])

    change = [coef(CL != j) - coef(np.ones(len(Y), bool)) for j in range(6)]
    assert np.asarray(r.vb) == approx(sum(np.outer(c, c) for c in change), rel=1e-10)


def test_cr2_with_equal_weights_and_cluster_sizes():
    """Equal variances and m clusters of one size, intercept only: the CR2 standard error is that of the m cluster
    means, with m - 1 degrees of freedom."""
    f = mf.rma_uni(yi=Y[:18], vi=np.full(18, .1))
    cl = np.repeat(np.arange(6), 3)
    r = mf.robust(f, cluster=cl, clubSandwich=True)
    means = Y[:18].reshape(6, 3).mean(axis=1)
    assert float(r.se[0]) == approx(np.std(means, ddof=1) / np.sqrt(6), rel=1e-10)
    assert float(np.ravel(r.dfs)[0]) == approx(5, rel=1e-10)


# 3. A refused setmfopt() on unset options leaves list(space = TRUE), as in R (getmfopt() need not return what it did)

def test_refused_option_on_unset_options_sets_space_as_r():
    before = mf_options._STATE["value"]
    try:
        mf_options._reset(None)
        with pytest.raises(ValueError, match="'space' must be a logical."):
            mf.setmfopt(space=mf.RList([True]))
        assert mf.getmfopt() == {"space": True}
    finally:
        mf_options._reset(before)


# 4. A moderator matrix without column names and without a constant column: R stops, here the results are returned;
#    they are those of R with column names

def test_robust_clubsandwich_nameless_moderator_matrix():
    d = bcg()
    dat = mf.load_dataset("dat.bcg")
    X = np.column_stack([dat["ablat"], dat["year"]]).astype(float)
    f = mf.rma_uni(yi=d["yi"], vi=d["vi"], mods=X, intercept=False)
    r = mf.robust(f, cluster=np.arange(13), clubSandwich=True)
    assert np.ravel(r.beta) == approx([-0.0314876434069, 0.000152177194728], rel=1e-7)
    assert np.ravel(r.se) == approx([0.0042794994364, 8.26707259585e-05], rel=1e-7)
    assert np.ravel(r.dfs) == approx([4.86695668933, 3.41244497103], rel=1e-7)
