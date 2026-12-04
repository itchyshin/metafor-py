"""W5 Phase 2 (Python fix lane 6): plot.rma residual panels with missing values, and the seeded qqnorm envelope.

Every expected value is what R 5.3-4 (R 4.6.0) gives for the same input.

1. plot.rma(): under options(na.action = "na.exclude" / "na.pass") the "Standardized Residuals" panel keeps the
   study with a missing value (ids = x$ids, an NA point, a grey line through the non-missing points); under na.omit
   the study is dropped (unchanged).  A moderator model with a missing moderator stops in R with
   "need finite 'xlim' values" (range(fitted(x)) under na.pass has an NA).
2. qqnorm(): the simulated envelope is R's when the same seed is given (R: set.seed(seed); rnorm(k * reps)).
"""
import warnings

import numpy as np

import metafor as mf
from metafor.rma_util import set_na_action

YI = np.array([.2, np.nan, .4, .1, .5, .3])
VI = np.array([.04, .05, .03, .02, .06, .02])
# R: options(na.action="na.exclude"); rstandard(rma(YI, VI, method="DL"))$z
Z_R = np.array([-0.36004114991154801, np.nan, 0.85558526389299694, -1.39443337755679320, 1.00146092115877727,
                0.27888667551135804])


class _na:
    def __init__(self, v):
        self.v = v

    def __enter__(self):
        self.old = set_na_action(self.v)

    def __exit__(self, *a):
        set_na_action(self.old)


def _records(res, fn):
    return [r for r in res["trace"].records if r["fn"] == fn]


def _resid_panel(p):
    """The records of the last panel (from its plot() call on)."""
    recs = p["trace"].records
    start = max(i for i, r in enumerate(recs) if r["fn"] == "plot")
    return recs[start:]


def _plot_under(act):
    with _na(act), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma(YI, VI, method="DL")
        return mf.plot(r, draw=False)


def _check_keeps_na(act):
    panel = _resid_panel(_plot_under(act))
    assert panel[0]["fn"] == "plot"
    np.testing.assert_allclose(np.ravel(panel[0]["args"]["xlim"]), [1, 6])
    np.testing.assert_allclose(np.ravel(panel[0]["args"]["ylim"]), [-2, 2])
    lines = [r for r in panel if r["fn"] == "lines"]
    assert len(lines) == 2
    # R: lines(seq_len(k)[not.na], z[not.na], col = col.na)
    np.testing.assert_allclose(np.asarray(lines[0]["args"]["x"], float), [1, 3, 4, 5, 6])
    np.testing.assert_allclose(np.asarray(lines[0]["args"]["y"], float), Z_R[~np.isnan(Z_R)], rtol=1e-12)
    # R: lines(seq_len(k), z) and points(x = seq_len(k), y = z)
    np.testing.assert_allclose(np.asarray(lines[1]["args"]["x"], float), [1, 2, 3, 4, 5, 6])
    np.testing.assert_allclose(np.asarray(lines[1]["args"]["y"], float), Z_R, rtol=1e-12)
    pts = [r for r in panel if r["fn"] == "points"][0]
    np.testing.assert_allclose(np.asarray(pts["args"]["y"], float), Z_R, rtol=1e-12)
    ax = [r for r in panel if r["fn"] == "axis"][0]
    np.testing.assert_allclose(np.asarray(ax["args"]["at"], float), [1, 2, 3, 4, 5, 6])
    assert [int(v) for v in ax["args"]["labels"]] == [1, 2, 3, 4, 5, 6]


def test_plot_rma_resid_panel_keeps_na_study_exclude():
    _check_keeps_na("na.exclude")


def test_plot_rma_resid_panel_keeps_na_study_pass():
    _check_keeps_na("na.pass")


def test_plot_rma_resid_panel_na_omit_drops_the_study():
    panel = _resid_panel(_plot_under("na.omit"))
    np.testing.assert_allclose(np.ravel(panel[0]["args"]["xlim"]), [1, 5])
    lines = [r for r in panel if r["fn"] == "lines"]
    np.testing.assert_allclose(np.asarray(lines[0]["args"]["x"], float), [1, 2, 3, 4, 5])
    np.testing.assert_allclose(np.asarray(lines[1]["args"]["y"], float), Z_R[~np.isnan(Z_R)], rtol=1e-12)
    ax = [r for r in panel if r["fn"] == "axis"][0]
    assert [int(v) for v in ax["args"]["labels"]] == [1, 3, 4, 5, 6]


def test_plot_rma_missing_moderator_stops_like_R():
    # R: x <- c(1,2,NA,4,5,6); plot(rma(c(.2,.3,.4,.1,.5,.3), VI, mods=~x, method="DL"))
    #    Error in plot.window(...) : need finite 'xlim' values
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma(np.array([.2, .3, .4, .1, .5, .3]), VI, mods="~x", data=dict(x=np.array([1, 2, np.nan, 4, 5, 6])),
                   method="DL")
        try:
            mf.plot(r, draw=False)
            msg = "no error"
        except Exception as e:  # noqa: BLE001
            msg = str(e)
    assert msg == "need finite 'xlim' values"


def test_qqnorm_envelope_is_Rs_with_the_same_seed():
    # R: r <- rma(c(.2,.3,.4,.1,.5,.3), VI, method="DL"); qqnorm(r, seed=77, reps=50, smooth=FALSE)
    #    (lower and upper envelope: the y of the two lines() calls, from the trace harness values below)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma(np.array([.2, .3, .4, .1, .5, .3]), VI, method="DL")
        q = mf.qqnorm(r, seed=77, reps=50, smooth=False, draw=False)
    lines = _records(q, "lines")
    np.testing.assert_allclose(np.asarray(lines[0]["args"]["y"], float), ENV_LB_R, rtol=1e-12)
    np.testing.assert_allclose(np.asarray(lines[1]["args"]["y"], float), ENV_UB_R, rtol=1e-12)


ENV_LB_R = np.array([-2.833965084804421330, -1.239320009893630115, -0.646178765733568805, -0.456748354674405777,
                     -0.061232513217593522, 0.462414732916078930])
ENV_UB_R = np.array([-0.421486328389216125, 0.012712581652976311, 0.282835257713422827, 0.590773354830810060,
                     1.428301964207022712, 2.367203582635679648])


# ---- 3. supsmu() with fewer than four points (the default qqnorm envelope of a k = 2 or k = 3 fit never returned) ----
def test_supsmu_small_n_matches_R_and_returns():
    from metafor.r_graphics_funs import supsmu
    # R: supsmu(c(-0.5,0.5), c(1,2)); supsmu(c(1,2,3), c(1,3,2)); supsmu(c(-1,0,1), c(-1.2,0.1,0.9)); supsmu(c(1,2), c(1,2))
    np.testing.assert_allclose(supsmu([-0.5, 0.5], [1, 2])["y"], [1, 2], rtol=1e-13)
    np.testing.assert_allclose(supsmu([1, 2, 3], [1, 3, 2])["y"], [1.5, 2.0, 2.5], rtol=1e-13)
    np.testing.assert_allclose(supsmu([-1, 0, 1], [-1.2, 0.1, 0.9])["y"],
                               [-1.116666666666666696, -0.066666666666666652, 0.983333333333333393], rtol=1e-13)
    np.testing.assert_allclose(supsmu([1, 2], [1, 2])["y"], [1, 2], rtol=1e-13)
    # R itself never returns from supsmu(c(-2,-1), c(1,2)) (it reads the word in front of x); the port returns
    assert len(supsmu([-2, -1], [1, 2])["y"]) == 2


def test_qqnorm_default_envelope_k2_and_k3_return():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for yi, vi in (([0.2, 0.5], [0.04, 0.09]), ([0.2, 0.5, 0.1], [0.04, 0.09, 0.02])):
            q = mf.qqnorm(mf.rma(np.array(yi), np.array(vi), method="DL"), seed=19, draw=False)
            assert len(_records(q, "polygon")) == 1
