"""W5 round 9n, package 3: rma_glmm() measures RR, PLN (log link) and RD, PR (identity link).

R values: R 4.6.0 (arm64, vecLib BLAS), metafor 5.3-4, lme4 2.0-1, calls
    rma.glmm(ai=, n1i=, ci=, n2i=, measure=, model=, method=)   and   rma.glmm(xi=ai, ni=n1i, measure=, method=)
on dat.nielweise2007 ("nie") and dat.collins1985a ("col": b.xti, nti, b.xci, nci).  Each entry is
(beta, se, tau2, logLik, QE.Wld, QE.LRT) or R's error message.  The strict comparison (rtol 1e-6) on other data
is the lane planning/w5/py-glmm-links; here plain-GLM numbers are held to 1e-8 and glmer() numbers to the gap
measured when the code was written (the simplex search of glmer() stops short of the optimum and its
finite-difference Hessian amplifies the last digits of the deviance)."""
import math
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _glmm, _glmm_lme4

nan = float("nan")
R = {
    "nie RR UM.FS EE": (-1.18818660959033, 0.217447303098228, 0, -55.7291980363794, 11.3755050152925, 28.1949202512276),
    "col RR UM.FS EE": (-0.0920956612339941, 0.0759743512258741, 0, -105.396908888711, 30.7371552282539, 41.2282101965787),
    "nie RR UM.FS ML": (-1.18343370932712, 0.263263977464785, 0.246743860930666, -50.0619654341667, 11.3755050152925, 28.1949202512276),
    "col RR UM.FS ML": (-0.128954420247011, 0.0982153439173338, 0.0592139979270663, -97.7204427393225, 30.7371552282539, 41.2282101965787),
    "nie RR UM.RS EE": (-1.18226891177706, 0.217282057568965, 0, -35.1029341983549, 12.7425548638008, 28.2193754343761),
    "col RR UM.RS EE": (-0.0906333306073716, 0.0765932685552582, 0, -41.464887764211, 40.2595517155505, 38.437482824186),
    "nie RR UM.RS ML": (-1.23482355517787, 0.316675241426603, 0.647539075841638, -74.8435842719156, 12.7760952548072, 28.2216501985227),
    "col RR UM.RS ML": (-0.12955839881902, 0.102533630563515, 0.063517636684683, -125.620886883848, 40.259529505261, 38.4950302236101),
    "nie RD UM.FS EE": "Cannot fit FE model (set 'verbose=TRUE' to obtain further details).",
    "col RD UM.FS EE": (-0.0213782444654719, 0.0165020368767818, 0, -105.344462860086, 42.0088535354913, 41.123318139594),
    "nie RD UM.FS ML": "Cannot fit FE model (set 'verbose=TRUE' to obtain further details).",
    "col RD UM.FS ML": "Cannot fit ML model (set 'verbose=TRUE' to obtain further details).",
    "nie RD UM.RS EE": "Cannot fit FE model (set 'verbose=TRUE' to obtain further details).",
    "col RD UM.RS EE": "$ operator is invalid for atomic vectors",
    "nie RD UM.RS ML": "Cannot fit FE model (set 'verbose=TRUE' to obtain further details).",
    "col RD UM.RS ML": "$ operator is invalid for atomic vectors",
    "nie PR EE": (0.0108216432865731, 0.00207132684989567, 0, -33.8840273183821, nan, nan),
    "col PR EE": (0.209053497942387, 0.0116657894887326, 0, -67.9370336430721, nan, nan),
    "nie PR ML": "Cannot fit ML model (set 'verbose=TRUE' to obtain further details).",
    "col PR ML": "Cannot fit ML model (set 'verbose=TRUE' to obtain further details).",
    "nie PLN EE": (-4.52620714216147, 0.191405335013217, 0, -33.8840273183821, 16.2841522302568, 37.9896615203522),
    "col PLN EE": (-1.56516508862049, 0.0558023096837672, 0, -67.9370336430721, 40.2595267369905, 53.0659475205991),
    "nie PLN ML": (-4.82121400396825, 0.350964546945069, 0.796405547792727, -19.9440537745122, 16.2841522302568, 37.9896615203522),
    "col PLN ML": (-1.60399920506334, 0.0897579380430695, 0.0750937325239038, -52.8533256718911, 40.2595267369905, 53.0659475205991),
}
# The saturated identity-link glm() of these two cases has fitted values that are 0 in exact arithmetic; whether
# glm.fit() finds them valid (0 < mu) depends on the last bit of R's BLAS (vecLib here, reference BLAS arithmetic
# in _glmm._gl_dqrls), so QE is not asserted (R: fit / "Cannot fit saturated model"; here the other way round).
QE_BLAS = {"col RD UM.FS EE", "col PR EE"}
# these fail in R only through the saturated model above (ML needs it) or agree by it
GLM_ONLY = lambda key: key.endswith("EE") and ("UM.RS" not in key)


def _data(nm):
    if nm == "nie":
        d = mf.load_dataset("dat.nielweise2007")
        return [np.asarray(d[c], float) for c in ("ai", "n1i", "ci", "n2i")]
    d = mf.load_dataset("dat.collins1985a")
    return [np.asarray(d[c], float) for c in ("b.xti", "nti", "b.xci", "nci")]


def _call(key):
    parts = key.split()
    ai, n1i, ci, n2i = _data(parts[0])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if parts[1] in ("RR", "RD"):
            return mf.rma_glmm(ai=ai, n1i=n1i, ci=ci, n2i=n2i, measure=parts[1], model=parts[2], method=parts[3])
        return mf.rma_glmm(xi=ai, ni=n1i, measure=parts[1], method=parts[2])


def _close(a, b, rtol):
    if math.isnan(b):
        return math.isnan(a)
    return abs(a - b) <= 1e-8 + rtol * abs(b)


@pytest.mark.parametrize("key", sorted(R))
def test_w5r9n_link_measures_against_r(key):
    ref = R[key]
    if isinstance(ref, str):
        with pytest.raises(ValueError) as e:
            _call(key)
        assert str(e.value) == ref
        return
    r = _call(key)
    got = (float(np.ravel(r.beta)[0]), float(np.ravel(r.se)[0]), float(r.tau2), float(r.fit_stats["ML"]["ll"]),
           float(r.QE_Wld), float(r.QE_LRT))
    glm_only = GLM_ONLY(key)
    tol = dict(beta=1e-8 if glm_only else 5e-5, se=1e-8 if glm_only else 5e-4, tau2=1e-4, ll=1e-8 if glm_only else 5e-6,
               QE_Wld=1e-8 if "UM.RS" not in key else 5e-4, QE_LRT=1e-8 if "UM.RS" not in key else 1e-5)
    for name, a, b in zip(("beta", "se", "tau2", "ll", "QE_Wld", "QE_LRT"), got, ref):
        if name.startswith("QE") and key in QE_BLAS:
            continue
        assert _close(a, b, tol[name]), (key, name, a, b)


def test_w5r9n_bcg_identity_fe_loglik_minus_inf():
    # R: rma.glmm(ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg, measure="RD", model="UM.RS", method="EE")
    # returns logLik = -Inf (a fitted mean outside (0, 1) in the Laplace deviance) and QE.LRT = NaN
    d = mf.load_dataset("dat.bcg")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma_glmm(ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], measure="RD", model="UM.RS", method="EE")
    assert r.fit_stats["ML"]["ll"] == -math.inf
    assert math.isnan(r.QE_LRT)
    assert abs(float(np.ravel(r.beta)[0]) - -0.0009996405) < 1e-9
    assert abs(r.QE_Wld - 269.94) < 0.01


def test_w5r9n_dqrls_is_least_squares():
    rng = np.random.default_rng(1)
    A, y = rng.normal(size=(20, 6)), rng.normal(size=20)
    coef, rank = _glmm._gl_dqrls(A, y)
    assert rank == 6
    assert np.max(np.abs(coef - np.linalg.lstsq(A, y, rcond=None)[0])) < 1e-13
    # a column that repeats an earlier one is pivoted out (coefficient 0, rank reduced), as dqrdc2 does
    A2 = np.column_stack([A, A[:, 0]])
    coef2, rank2 = _glmm._gl_dqrls(A2, y, tol=1e-7)
    assert rank2 == 6 and coef2[6] == 0.0
    assert np.max(np.abs(coef2[:6] - coef)) < 1e-12


def test_w5r9n_glm_fit_link_logit_equals_glm_fit():
    d = mf.load_dataset("dat.bcg")
    x = np.asarray(d["tpos"], float)
    n = x + np.asarray(d["tneg"], float)
    X = np.column_stack([np.ones(len(x)), np.asarray(d["ablat"], float)])
    a = _glmm.glm_fit(X, x, n, "binomial")
    b = _glmm.glm_fit_link(X, x, n, "logit")
    assert np.max(np.abs(a["coef"] - b["coef"])) < 1e-10
    assert np.max(np.abs(a["vcov"] - b["vcov"])) < 1e-10
    assert abs(a["ll"] - b["ll"]) < 1e-8


def test_w5r9n_glm_fit_link_errors():
    # identity link, no events at all: the first IRLS step gives a fitted mean of 0, which is not valid, and there is
    # no earlier coefficient vector to step back to (R: "no valid set of coefficients has been found")
    with pytest.raises(_glmm.GlmError) as e:
        _glmm.glm_fit_link(np.ones((2, 1)), [0.0, 0.0], [10.0, 10.0], "identity")
    assert str(e.value).startswith("no valid set of coefficients has been found")


def test_w5r9n_glmer_link_logit_agrees_with_glmer_plo():
    # the link-general engine with the logit link fits the same model as the engine used for measure "PLO"
    d = mf.load_dataset("dat.bcg")
    x = np.asarray(d["tpos"], float)
    n = x + np.asarray(d["tneg"], float)
    k = len(x)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ref = mf.rma_glmm(xi=x, ni=n, measure="PLO", method="ML")
    eye = np.eye(k)
    f = _glmm_lme4.glmer_link("logit", x, n, np.ones((k, 1)), eye, lambda th: th[0] * eye, [1.0], [0.0], np.arange(k),
                              None, nagq=7)
    assert abs(f["beta"][0] - float(np.ravel(ref.beta)[0])) < 2e-5
    assert abs(f["theta"][0] ** 2 - ref.tau2) < 2e-4 * ref.tau2
    assert abs(np.sqrt(f["vcov"][0, 0]) - float(np.ravel(ref.se)[0])) < 5e-4
