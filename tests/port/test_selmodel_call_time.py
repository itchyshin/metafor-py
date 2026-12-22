# SPDX-License-Identifier: GPL-2.0-or-later
"""The stored call and time of results that are built from another fit, against R 5.3-4.

R (R 4.6.0, metafor 5.3-4, macOS arm64; run of 21 December 2026):

    dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
    res <- rma(yi, vi, data=dat, method="ML")
    selmodel(res, type="beta")$call                    selmodel.rma.uni(x = res, type = "beta")
    update(selmodel(res, type="beta"))$call            selmodel.rma.uni(x = res, type = "beta")       (a selmodel fit)
    update(sel, type="logistic")$call                  selmodel.rma.uni(x = res, type = "logistic")
    summary(sel)$call                                  selmodel.rma.uni(x = res, type = "beta")
    robust(res, cluster=trial)$call                    rma(yi = yi, vi = vi, data = dat, method = "ML")   (the base call)
    summary(res)$call                                  rma(yi = yi, vi = vi, data = dat, method = "ML")
    trimfill(res)  with 0 studies filled               returns the fit itself, so its call and time
    trimfill(res)  with studies filled                 the call is a deparsed do.call of rma.uni (not reproduced here)

Until 21 December 2026 a selmodel() result carried the call and the time of the fit in ``x``, and update() of it
refitted that model instead of the selection model.

Run:  python3 -m pytest tests/port/test_selmodel_call_time.py"""
import warnings

import numpy as np

import metafor as mf
from metafor import _selmodel

BCG = dict(tpos=[4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27], tneg=[119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886],
           cpos=[11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29], cneg=[128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825])
BASE = 'rma(yi = yi, vi = vi, data = dat, method = "ML")'


def _fits():
    dat = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=BCG)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = mf.rma("yi", "vi", data=dat, method="ML")
        sel = mf.selmodel(res, type="beta")
    return dat, res, sel


def test_selmodel_has_its_own_call_and_time():
    dat, res, sel = _fits()
    assert repr(res.call) == BASE
    assert repr(sel.call) == 'selmodel.rma.uni(x = res, type = "beta")'
    assert isinstance(sel.time, float) and sel.time > 0 and sel.time != res.time
    assert repr(res.call) == BASE and isinstance(res.time, float)          # the base fit is not touched
    assert repr(mf.summary(sel).call) == 'selmodel.rma.uni(x = res, type = "beta")'


def test_update_of_a_selmodel_fit_refits_the_selection_model():
    dat, res, sel = _fits()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        again = mf.update(sel)
        other = mf.update(sel, type="logistic")
    assert isinstance(again, _selmodel.RmaUniSelmodel) and isinstance(other, _selmodel.RmaUniSelmodel)
    assert repr(again.call) == 'selmodel.rma.uni(x = res, type = "beta")'
    assert repr(other.call) == 'selmodel.rma.uni(x = res, type = "logistic")'
    np.testing.assert_allclose(again.beta, sel.beta, rtol=0, atol=0)
    np.testing.assert_allclose(again.delta, sel.delta, rtol=0, atol=0)
    assert other.type == "logistic"


def test_a_fit_given_inline_and_a_direct_call():
    dat, res, sel = _fits()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        inline = mf.selmodel(mf.rma("yi", "vi", data=dat, method="ML"), "beta")
        direct = _selmodel.selmodel(res, type="beta")
    assert repr(inline.call) == 'selmodel.rma.uni(x = x, type = "beta")'      # no variable holds the fit
    assert direct.call is None and direct.time is None                        # not the call of the fit in 'x'


def test_other_results_built_from_a_fit():
    dat, res, sel = _fits()
    rob = mf.robust(res, cluster=np.arange(1, 14))
    assert repr(rob.call) == BASE and rob.time == res.time                    # R keeps the base call and time
    assert repr(mf.summary(res).call) == BASE
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tf0 = mf.trimfill(res, side="left")
        tf = mf.trimfill(res)
    assert tf0.k0 == 0 and repr(tf0.call) == BASE and tf0.time == res.time    # R: res <- x when nothing is filled
    assert tf.k0 > 0 and tf.call is None                                      # R: a deparsed do.call(rma.uni, ...)
