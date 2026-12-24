# SPDX-License-Identifier: GPL-2.0-only
"""W5 round 9 night, package 8: R's ``progbar`` / ``parallel`` / ``ncpus`` / ``cl`` arguments of cumul, leave1out,
rstudent, rstandard, dfbetas and cooks_distance (wrapper ``_progpar`` in metafor/__init__.py).

Every expected number and message is R metafor 5.3-4 output (R 4.6.0) of 6 December 2026. The leave-one-out models are
fitted one after another whatever the arguments, so a result must be the one of the default call. Lane:
planning/w5/py-progbar."""
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor as mf

YI = [0.2, -0.1, 0.5, 0.0, 0.3, -0.2, 0.7, 0.1]
VI = [0.05, 0.02, 0.07, 0.01, 0.03, 0.04, 0.08, 0.02]
DF = pd.DataFrame(dict(yi=YI, vi=VI, g=[1, 1, 2, 2, 3, 3, 4, 4]))
TAB = dict(ai=[4, 6, 3, 62, 33, 180, 8, 505], bi=[119, 300, 228, 13536, 5036, 1361, 2537, 87886],
           ci=[11, 29, 11, 248, 47, 372, 10, 499], di=[128, 274, 209, 12619, 5761, 1079, 619, 87892])


@pytest.fixture(scope="module")
def fits():
    return dict(u=mf.rma(YI, VI, method="DL"), mh=mf.rma_mh(**TAB), pe=mf.rma_peto(**TAB),
                mv=mf.rma_mv("yi", "vi", random="~ 1 | g", data=DF, sigma2=0.02))


def close(got, want):
    np.testing.assert_allclose(np.asarray(got, float), want, rtol=1e-10, atol=1e-12)


def test_progbar_numbers_equal_r(fits):
    close(mf.cumul(fits["u"], progbar=False).estimate,
          [0.19999999999999998, 2.6830389761774617e-17, 0.14590264661038158, 0.063337920927585681, 0.11180180019614243,
           0.070106371743643994, 0.13677646218041181, 0.12225211005056046])
    close(mf.leave1out(fits["u"], progbar=False).estimate,
          [0.11887402433770247, 0.16574234019596912, 0.087524543714089492, 0.16139099892429429, 0.096401474568177228,
           0.15988090238255975, 0.069152973429653139, 0.13677646218041181])
    close(mf.rstudent(fits["u"], progbar=False).z,
          [0.26922013102587716, -1.1134935029768196, 1.3175726588827339, -0.66190181104483192, 0.79631028062546338,
           -1.3410265786252389, 2.0362824639158847, -0.14054799031742729])


def test_mv_parallel_numbers_equal_r(fits):
    close(mf.rstudent(fits["mv"], progbar=False, parallel="no", ncpus=1, cl=None).z,
          [0.4608419629872334, -1.0306119109582421, 1.3753575679340426, -0.70905285581677691, 1.0608078965581511,
           -1.2343747473867512, 1.9519449147798782, -0.043383631872587966])
    close(mf.cooks_distance(fits["mv"], progbar=False, parallel="snow", ncpus=1),
          [0.026968290665426924, 0.22812294909301994, 0.036287038958303729, 0.38521672114192845, 0.22894236725162478,
           0.17461010246579564, 0.100533067792498, 0.067929070103990158])
    close(mf.dfbetas(fits["mv"], progbar=False, parallel="no").intrcpt,
          [0.16422025047303673, -0.47762218237119169, 0.19049157188259991, -0.62065829660283145, 0.47847922342733412,
           -0.4178637367202323, 0.31706949994046729, -0.26063205885690682])


@pytest.mark.parametrize("fn,key,field", [
    ("cumul", "u", "estimate"), ("cumul", "mh", "estimate"), ("cumul", "pe", "estimate"), ("leave1out", "u", "ci_lb"),
    ("leave1out", "mh", "Q"), ("leave1out", "pe", "se"), ("rstudent", "u", "resid"), ("rstudent", "mh", "z"),
    ("rstudent", "pe", "z"), ("rstudent", "mv", "z"), ("rstandard", "mv", "z"), ("rstandard", "u", "z"),
    ("dfbetas", "u", "intrcpt"), ("dfbetas", "mv", "intrcpt"), ("cooks_distance", "u", None), ("cooks_distance", "mv", None)])
def test_same_as_default(fits, fn, key, field):
    f = getattr(mf, fn)
    extra = dict(progbar=False, parallel="multicore", ncpus=2, cl=None) if key == "mv" else dict(progbar=False)
    get = (lambda r: np.asarray(r)) if field is None else (lambda r: np.asarray(getattr(r, field)))
    with warnings.catch_warnings():
        warnings.simplefilter("error")           # R gives no warning for these calls either
        got = get(f(fits[key], **extra))
    np.testing.assert_array_equal(got, get(f(fits[key])))


def test_mv_argument_checks_as_r(fits):
    mv = fits["mv"]
    for f in (mf.rstudent, mf.cooks_distance, mf.dfbetas):
        with pytest.raises(ValueError, match="^'arg' should be one of “no”, “snow”, “multicore”$"):
            f(mv, parallel="foo")
        with pytest.raises(ValueError, match="^Argument 'ncpus' must be >= 1.$"):
            f(mv, parallel="multicore", ncpus=0)
        with pytest.raises(ValueError, match="^'arg' must be of length 1$"):
            f(mv, parallel=["no", "snow"])
        f(mv, parallel="snow", ncpus=0)          # R: "snow" with fewer than 2 processes is "no"; no check of ncpus
        f(mv, parallel="no", ncpus=0)
        f(mv, cl=3)                              # R: a 'cl' that is not a SOCKcluster is not used
    with pytest.raises(ValueError, match="^Argument 'ncpus' must be >= 1.$"):
        mf.rstudent(mv, parallel="multi", ncpus=0)       # partial matching of match.arg()
    mf.rstandard(mv, progbar=False, parallel="foo")      # R: rstandard.rma.mv ignores '...' without a check


def test_non_mv_parallel_gives_r_warning(fits):
    for f, kw, msg in [(mf.cumul, dict(parallel="no"), "Extra argument ('parallel') disregarded."),
                       (mf.leave1out, dict(parallel="no", ncpus=1), "Extra arguments ('parallel', 'ncpus') disregarded."),
                       (mf.rstudent, dict(parallel="no"), "Extra argument ('parallel') disregarded."),
                       (mf.cooks_distance, dict(ncpus=2), "Extra argument ('ncpus') disregarded."),
                       (mf.dfbetas, dict(cl=None), "Extra argument ('cl') disregarded.")]:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            f(fits["u"], progbar=False, **kw)
        assert [str(x.message) for x in w] == [msg]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        mf.rstudent(fits["mh"], parallel="no")
    assert [str(x.message) for x in w] == ["Extra argument ('parallel') disregarded."]
