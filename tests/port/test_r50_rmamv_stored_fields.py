# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.0-1 semantics of three stored RmaMv fields; made-up input, expected values reasoned from the rma.mv() source
(and confirmed by hand against metafor 5.0-1 in R):

  * nobs(x, all=TRUE)["subset"] is sum(x$subset) where R stores subset as a logical mask, i.e. the number of rows kept;
  * s.levels.f / s.nlevels.f are copied BEFORE NA removal (s.levels / s.nlevels after it);
  * digits is .set.digits(): the full named vector c(est=4, se=4, test=4, pval=4, ci=4, var=4, sevar=4, fit=4, het=4).
No pytest needed: `python tests/port/test_r50_rmamv_stored_fields.py`."""
import warnings

import numpy as np

from metafor import rma_mv, uni_methods as U

NAMES = ("est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het")


def _dat(n=16):
    rng = np.random.default_rng(7)
    yi = rng.normal(0.2, 0.3, n)
    vi = rng.uniform(0.02, 0.06, n)
    g1 = np.repeat(["a", "b", "c", "d"], n // 4)     # 4 levels of the grouping factor
    g2 = np.array(["s%d" % i for i in range(n)])      # 16 levels (one per row)
    return yi, vi, g1, g2


def _fit(subset=None, na_rows=()):
    yi, vi, g1, g2 = _dat()
    yi = yi.copy()
    for i in na_rows:
        yi[i] = np.nan
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_mv(yi="yi", V="vi", random="~ 1 | g1", data=dict(yi=yi, vi=vi, g1=g1, g2=g2), subset=subset)


def test_nobs_all_subset_is_count_not_index_sum():
    f = _fit(subset=np.arange(1, 14))                 # R's 1-based study numbers 1..13 -> index sum would be 91
    v = U.nobs(f, all=True)
    assert v["subset"] == 13, v
    assert v["studies"] == 13 and v["data"] == 16 and v["not.na"] == 13 and v["effective"] == 13
    assert v["df.residual"] == 12


def test_nobs_all_subset_logical_mask_and_none():
    mask = np.zeros(16, dtype=bool)
    mask[[0, 1, 4, 5, 8, 9, 12]] = True               # 7 rows kept
    assert U.nobs(_fit(subset=mask), all=True)["subset"] == 7
    assert U.nobs(_fit(), all=True)["subset"] == 0    # R: sum(NULL) = 0


def test_s_levels_f_copied_before_na_removal():
    # group "d" (rows 12..15) has all yi NA, so it disappears after NA removal but not in the *_f copies
    f = _fit(na_rows=(12, 13, 14, 15))
    assert f.s_levels == [["a", "b", "c"]]
    assert f.s_levels_f == [["a", "b", "c", "d"]]
    assert list(f.s_nlevels) == [3] and list(f.s_nlevels_f) == [4]
    assert f.k == 12 and f.k_f == 16


def test_s_levels_f_after_subset_before_na():
    # subset drops group "a" (rows 0..3): R subsets mf.s first, then copies levels
    f = _fit(subset=np.arange(5, 17), na_rows=(15,))   # R 1-based rows 5..16; NA in the last row of "d"
    assert f.s_levels_f == [["b", "c", "d"]] and f.s_levels == [["b", "c", "d"]]


def test_digits_is_full_named_default_vector():
    f = _fit()
    assert list(f.digits.keys()) == list(NAMES)
    assert all(v == 4 for v in f.digits.values())


def test_digits_scalar_and_named_follow_set_digits():
    yi, vi, g1, g2 = _dat()
    kw = dict(yi="yi", V="vi", random="~ 1 | g1", data=dict(yi=yi, vi=vi, g1=g1, g2=g2))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f3 = rma_mv(digits=3, **kw)
        fn = rma_mv(digits=dict(est=2, pval=3), **kw)
        f1 = rma_mv(digits=1, **kw)
    assert all(v == 3 for v in f3.digits.values())
    assert fn.digits["est"] == 2 and fn.digits["pval"] == 3 and fn.digits["se"] == 4
    assert f1.digits["pval"] == 2 and f1.digits["est"] == 1     # .set.digits(): pval <= 1 is bumped to 2


if __name__ == "__main__":
    n = 0
    for k, v in sorted(globals().items()):
        if k.startswith("test_"):
            v()
            n += 1
            print("ok", k)
    print(n, "passed")
