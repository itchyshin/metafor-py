# SPDX-License-Identifier: GPL-2.0-or-later
"""Regression tests for the escalc differences found by the w5 fresh comparison with R 5.3-4.

Every expected value below was generated with Rscript (R 4.6.0, metafor 5.3-4); see the commented R call.
Tolerance: rtol 1e-10, atol 1e-12 (the same as the comparison that found the differences)."""
import warnings

import numpy as np

import metafor as mf
from metafor.escalc import NA, _cmicalc

RTOL, ATOL = 1e-10, 1e-12


def _close(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    assert np.array_equal(np.isnan(x), np.isnan(y)), (x, y)
    m = ~np.isnan(y)
    assert np.all(np.abs(x[m] - y[m]) <= ATOL + RTOL * np.abs(y[m])), (x, y)


def _d():
    # R: d <- escalc(measure="OR", ai=1:7, bi=5:11, ci=2:8, di=6:12)
    return mf.escalc("OR", ai=np.arange(1., 8), bi=np.arange(5., 12), ci=np.arange(2., 9), di=np.arange(6., 13))


def test_escalc_gen_keeps_values_next_to_NA():
    # R: escalc(measure="GEN", yi=c(.1,NA,.3), vi=c(.1,.2,NA)) keeps yi[3] and vi[2] (NA_real_, not NaN)
    g = mf.escalc(measure="GEN", yi=np.array([.1, NA, .3]), vi=np.array([.1, .2, NA]))
    _close(g["yi"], [0.1, np.nan, 0.3])
    _close(g["vi"], [0.1, 0.2, np.nan])


def test_escalc_r2f_zr2f_zero_r2():
    # R: escalc(measure="R2F", r2i=c(0,.3), mi=c(2,2), ni=c(30,30)); same with ZR2F
    r = mf.escalc("R2F", r2i=[0, .3], mi=[2, 2], ni=[30, 30])
    _close(r["yi"], [0, 0.29999999999999999])
    _close(r["vi"], [0.0023674221946650043, 0.012993589062585131])
    z = mf.escalc("ZR2F", r2i=[0, .3], mi=[2, 2], ni=[30, 30])
    _close(z["yi"], [0, 0.61512200465607647])
    _close(z["vi"], [0.0023674221946650043, 0.015690845384114395])


def test_escalc_cmicalc_large_mi():
    # R: cmicalc(c(5,23,150.5,500,1e4,1e5,1e6))  (scipy's gammaln differs from R's lgamma for large mi)
    exp = [0.84074868245968926, 0.96697212114976239, 0.99500693299614262, 0.99849912443760658,
           0.99992499781065969, 0.99999250002922391, 0.99999925028560843]
    _close(_cmicalc(np.array([5, 23, 150.5, 500, 1e4, 1e5, 1e6])), exp)


def test_escalc_methods_keep_yi_vi_names():
    d = _d()
    for o in (mf.head_escalc(d, 3), mf.getitem_escalc(d, i=[0, 2, 4]), mf.summary_escalc(d),
              mf.rbind_escalc(d, d), mf.cbind_escalc(d, z=[1] * 7),
              mf.aggregate_escalc(d, cluster=np.array([1, 1, 2, 2, 3, 3, 3]), rho=.4)):
        assert o.attrs["yi.names"] == ["yi"] and o.attrs["vi.names"] == ["vi"]   # R: both "yi" / "vi"


def test_escalc_getitem_keeps_row_names():
    # R: attributes(d[c(1,3,5),])$row.names is 1 3 5; d[c(2,2,5),] has 2, 2.1, 5
    d = _d()
    assert mf.getitem_escalc(d, i=[0, 2, 4]).row_names == ["1", "3", "5"]
    assert mf.getitem_escalc(d, i=[1, 1, 4]).row_names == ["2", "2.1", "5"]


def test_escalc_aggregate_values_and_na_rm_false():
    d = _d()
    a = mf.aggregate_escalc(d, cluster=np.array([1, 1, 2, 2, 3, 3, 3]), rho=.4)
    _close(a["yi"], [-0.33005653513633731, -0.1254063530614434, -0.058093654048552407])
    _close(a["vi"], [0.97335811287921392, 0.52980891485735626, 0.29868173476155618])
    # R: e <- escalc(measure="GEN", yi=c(.1,NA,.2,.5), vi=c(.04,.05,.04,.06)); aggregate(e, cluster=c(1,1,2,2), rho=.4, na.rm=FALSE)
    e = mf.escalc(measure="GEN", yi=np.array([.1, NA, .2, .5]), vi=np.array([.04, .05, .04, .06]))
    a = mf.aggregate_escalc(e, cluster=np.array([1, 1, 2, 2]), rho=.4, na_rm=False)
    _close(a["yi"], [np.nan, 0.30066451941710859])
    _close(a["vi"], [0.030983212204573951, 0.033153442951702999])
    a = mf.aggregate_escalc(e, cluster=np.array([1, 1, 2, 2]), rho=.4)
    _close(a["yi"], [0.1, 0.30066451941710859])
    _close(a["vi"], [0.04, 0.033153442951702999])


def test_escalc_no_numpy_runtime_warning_in_conv_2x2():
    # R is silent here; the port leaked "invalid value encountered in scalar add" from round() (48 cases in the w5 run)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        mf.conv_2x2(ori=[1.5, 3.2, 0.5, 1.0, 12.0, 0.2], n1i=[20, 35, 18, 40, 25, 60], n2i=[22, 33, 20, 38, 27, 55],
                    correct=True, drop01=True)
    assert not [x for x in w if issubclass(x.category, RuntimeWarning)]
