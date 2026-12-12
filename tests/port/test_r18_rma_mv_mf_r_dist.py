# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv() stored elements mf.r and dist, expected values taken from live R (metafor 5.3-4) on the same made-up data:

  i <- 1:12; yi = round(sin(i)*.5+.2, 4) with yi[5] <- NA; vi = .02 + .01*(i %% 3); g1 = rep(c("a","b","c"), each=4);
  g2 = i %% 4; g3 = rep(1:6, each=2)
  rma.mv(yi, vi, random=..., data=d)$mf.r  is  list(data.frame(<variables of the formula, in formula order>)) after
  subset and NA removal; $dist is list("euclidean","euclidean") by default (recycled / abbreviation-resolved otherwise)."""
import warnings

import numpy as np

from metafor import rma_mv

I = np.arange(1, 13)
D = dict(yi=np.round(np.sin(I) * 0.5 + 0.2, 4), vi=0.02 + 0.01 * (I % 3), g1=np.repeat(["a", "b", "c"], 4),
         g2=(I % 4).astype(float), g3=np.repeat(np.arange(1, 7), 2))
D["yi"][4] = np.nan
G1 = ["a"] * 4 + ["b"] * 3 + ["c"] * 4       # 11 rows after dropping row 5 (NA)
G2 = [1, 2, 3, 0, 2, 3, 0, 1, 2, 3, 0]


def _fit(random, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_mv("yi", "vi", random=random, data=D, **kw)


def _cols(df):
    return list(df.keys())


def test_mf_r_nested():
    f = _fit("~ 1 | g1/g2")
    assert len(f.mf_r) == 1 and _cols(f.mf_r[0]) == ["g1", "g2"]
    assert list(f.mf_r[0]["g1"]) == G1
    assert list(f.mf_r[0]["g2"]) == [float(v) for v in G2]


def test_mf_r_two_formulas():
    f = _fit(["~ 1 | g1", "~ 1 | g3"])
    assert [_cols(m) for m in f.mf_r] == [["g1"], ["g3"]]
    assert list(f.mf_r[1]["g3"]) == [1, 1, 2, 2, 3, 4, 4, 5, 5, 6, 6]


def test_mf_r_inner_outer_order_and_factor_wrapper():
    f = _fit(["~ factor(g2) | g1"], struct="CS")
    assert len(f.mf_r) == 1 and _cols(f.mf_r[0]) == ["g2", "g1"]     # R: get_all_vars -> raw variables, formula order
    assert list(f.mf_r[0]["g2"]) == [float(v) for v in G2]


def test_mf_r_subset_applied():
    f = _fit(["~ g2 | g1"], struct="HCS", subset=np.arange(2, 13))   # R: subset=-1
    assert _cols(f.mf_r[0]) == ["g2", "g1"] and len(f.mf_r[0]["g1"]) == 10
    assert list(f.mf_r[0]["g1"]) == ["a", "a", "a", "b", "b", "b", "c", "c", "c", "c"]
    assert list(f.mf_r[0]["g2"]) == [2, 3, 0, 2, 3, 0, 1, 2, 3, 0]


def test_dist_default_and_given():
    assert list(_fit("~ 1 | g1").dist) == ["euclidean", "euclidean"]
    assert list(_fit("~ 1 | g1/g2").dist) == ["euclidean", "euclidean"]
    assert list(_fit("~ 1 | g1", dist=["man", "max"]).dist) == ["manhattan", "maximum"]
    assert list(_fit("~ 1 | g1", dist="man").dist) == ["manhattan", "manhattan"]


if __name__ == "__main__":
    for n, fn in list(globals().items()):
        if n.startswith("test_"):
            fn()
            print("ok", n)
