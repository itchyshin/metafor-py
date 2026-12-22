# SPDX-License-Identifier: GPL-2.0-only
"""aggregate() of an escalc object with NA in 'time' or 'obs' and with text as 'time', against R metafor 5.3-4.

R builds the correlation matrix of each cluster and forms S %*% R %*% S with a dense diagonal matrix S, where 0 * NA
is NA: one NA in the matrix (an NA in 'time' of a cluster with two or more estimates, or in 'obs' for "CS*CAR") makes
every element of V NA, every estimate is dropped and R stops with "Processing terminated since k == 0.".  Text as
'time' stops in outer() with "non-numeric argument to binary operator" for the three structures that use it.  The
structures that do not use the variable are not affected.
"""
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor as mf

NOK = "Processing terminated since k == 0."
TXT = "non-numeric argument to binary operator"


def data():
    d = pd.DataFrame(dict(id=[1, 1, 1, 2, 2], yi=[.1, .3, .2, .5, .4], vi=[.1, .12, .09, .2, .15],
                          obs=[1, 2, 3, 1, 2], tm=[1, 2, 3, 1, 2], tt=list("abcab")))
    return mf.escalc(yi="yi", vi="vi", data=d)


def run(**kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.aggregate(data(), cluster="id", rho=.5, phi=.5, **kw)


def nan_at(col, i):
    v = np.asarray(data()[col], float).copy()
    v[i] = np.nan
    return v


@pytest.mark.parametrize("struct", ["CAR", "CS+CAR", "CS*CAR"])
@pytest.mark.parametrize("pos", [1, 4])
def test_na_in_time_stops(struct, pos):
    with pytest.raises(Exception) as e:
        run(time=nan_at("tm", pos), obs=np.asarray(data()["obs"], float), struct=struct)
    assert str(e.value) == NOK


def test_all_na_in_time_stops():
    with pytest.raises(Exception) as e:
        run(time=np.full(5, np.nan), struct="CAR")
    assert str(e.value) == NOK


@pytest.mark.parametrize("pos", [1])
def test_na_in_obs_stops_for_cs_car(pos):
    with pytest.raises(Exception) as e:
        run(time="tm", obs=nan_at("obs", pos), struct="CS*CAR")
    assert str(e.value) == NOK


@pytest.mark.parametrize("struct", ["CAR", "CS+CAR", "CS*CAR"])
def test_text_time_stops(struct):
    with pytest.raises(Exception) as e:
        run(time="tt", obs="obs", struct=struct)
    assert str(e.value) == TXT


@pytest.mark.parametrize("kw", [dict(time=nan_at("tm", 1), struct="CS"), dict(time="tt", struct="CS"),
                                dict(time="tm", obs=nan_at("obs", 1), struct="CS+CAR"),
                                dict(time="tm", obs=nan_at("obs", 1), struct="CAR"),
                                dict(obs=nan_at("obs", 1), struct="ID")])
def test_unused_variable_is_ignored(kw):
    r = run(**kw)
    assert len(r["yi"]) == 2 and np.all(np.isfinite(np.asarray(r["yi"], float)))
