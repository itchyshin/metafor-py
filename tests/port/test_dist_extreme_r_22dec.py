# SPDX-License-Identifier: GPL-2.0-or-later
"""Distances of the spatial rma.mv structures on extreme coordinates equal R's dist() (22 December 2026).

R's dist() never stops: squared differences that overflow give Inf, those that underflow give 0, a pair of coordinates whose
difference is NaN (a missing value, or Inf minus Inf) is left out and the sum of the other columns is scaled up by
(number of columns) / (number of columns used), and a pair with no usable column is NA.  The port's Euclidean loop raised
"OverflowError: overflow in fma" for coordinates of about 1e155 and larger, where R goes on and rma.mv() stops with
"Final variance-covariance matrix is not positive definite."  The Manhattan distances were summed pairwise by numpy and
differed from R's column after column sum in the last bit when there are 8 or more columns.

Record: data/dist_extreme_r_22dec.json, made by data/make_dist_extreme_r_22dec.R with R 4.6.0 / metafor 5.3-4 on arm64 macOS;
inputs and results are hexadecimal doubles ("inf", "-inf" and "nan" are written out).  Off arm64 macOS R does not fuse the
multiply and add of the Euclidean sum, so there the finite Euclidean values are compared for where they are Inf, NaN and 0 only.

Run:  python3 -m pytest tests/port/test_dist_extreme_r_22dec.py"""
import importlib
import json
import os
import platform
import sys
import warnings

import numpy as np
import pytest

import metafor as mf

RM = importlib.import_module("metafor.rma_mv")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "dist_extreme_r_22dec.json")) as _fh:
    REC = json.load(_fh)

_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")


def _rd(values):
    return np.array([float(v) if v in ("nan", "inf", "-inf") else float.fromhex(v) for v in values])


def _lower(D):
    n = D.shape[0]
    return np.array([D[i, j] for j in range(n) for i in range(j + 1, n)])    # R: Dm[lower.tri(Dm)], column by column


def _port_dist(name, method):
    rec = REC["dist"][name]
    X = _rd(rec["x"]).reshape((rec["nc"], rec["n"])).T                       # R matrices are stored column by column
    cols = [X[:, j] for j in range(rec["nc"])]
    with np.errstate(all="ignore"):
        return np.asarray(RM._dist_matrix(method, {"inner_cols": cols, "names": ["x%d" % j for j in range(len(cols))]}, cols, None), dtype=float)


@pytest.mark.parametrize("method", ["euclidean", "manhattan", "maximum"])
@pytest.mark.parametrize("name", sorted(REC["dist"]))
def test_distances_equal_rs_dist(name, method):
    D = _port_dist(name, method)                                             # must not raise
    got, want = _lower(D), _rd(REC["dist"][name][method])
    assert got.shape == want.shape
    assert np.array_equal(np.isnan(got), np.isnan(want))
    assert np.array_equal(np.isinf(got), np.isinf(want))
    assert np.array_equal(got == 0, want == 0)
    if method != "euclidean" or _ARM64_MAC:
        differ = int(np.sum(~((got == want) | (np.isnan(got) & np.isnan(want)))))
        assert differ == 0, "%d of %d distances differ from R's" % (differ, len(want))
    assert not np.diag(D).any()
    assert np.array_equal(D, D.T, equal_nan=True)


def test_the_record_holds_overflow_underflow_nan_and_inf():
    eu = {name: _rd(rec["euclidean"]) for name, rec in REC["dist"].items()}
    assert np.isinf(eu["big155"]).all() and np.isinf(eu["big300"]).all() and np.isinf(eu["max"]).all()
    assert 0 < int(np.isinf(eu["big154_edge"]).sum()) < len(eu["big154_edge"])
    assert not eu["small170"].any() and 0 < int((eu["denormal"] == 0).sum()) < len(eu["denormal"])
    assert 0 < int(np.isnan(eu["nan"]).sum()) < len(eu["nan"]) and np.isnan(eu["onecol"]).any()
    assert np.isinf(eu["inf"]).any() and np.isfinite(eu["inf"]).any()


_STOPS = [(scale, key) for scale, rec in sorted(REC["fits"].items()) for key, r in sorted(rec.items())
          if key != "inputs" and r["out"] == "ERR" and "nlminb" not in r["msg"]]


@pytest.mark.parametrize("scale,key", _STOPS)
def test_fit_stops_with_rs_text(scale, key):
    # distances that are all Inf or all 0: R stops with its own text, before or after the optimiser, and so does the port
    rec = REC["fits"][scale]
    dat = {col: _rd(rec["inputs"][col]) for col in ("yi", "vi", "px", "py")}
    dat["grp"] = np.ones(len(dat["yi"]), dtype=int)
    struct, dist = key.split("/")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(Exception) as err:
            mf.rma_mv("yi", "vi", random="~ px + py | grp", struct=struct, dist=dist, data=dat)
    assert not isinstance(err.value, OverflowError)
    assert str(err.value) == rec[key]["msg"]


def test_the_stops_cover_overflow_and_underflow():
    scales = {scale for scale, key in _STOPS if key.endswith("/euclidean")}
    assert {"sc1e+155", "sc1e+160", "sc1e+300", "sc1e-170", "sc1e-300"} <= scales
