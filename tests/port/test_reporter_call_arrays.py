# SPDX-License-Identifier: GPL-2.0-or-later
"""reporter(): the model call in the report text when the fit was made from arrays.

The report has the sentence "The model call that was used to fit the model was '`...`'".  Since fits record their
call, a fit made from numpy arrays put the full text of every array there (``rma(yi = array([-0.88931133, ...]),
vi = array([...]))``, over several lines inside the inline code).  Now an array argument is written by its name, which
is what the sentence reads in R for ``rma(yi, vi)``; a fit made with column names is unchanged
(``rma(yi = yi, vi = vi, data = dat)``, as R).

Run:  python3 -m pytest tests/port/test_reporter_call_arrays.py"""
import os
import tempfile
import warnings

import numpy as np

import metafor as mf

YI = np.array([-0.8893, -1.5854, -1.3481, -1.4416, -0.2175, -0.7861, -1.6209, 0.0120, -0.4694, -1.3713, -0.3394, 0.4459, -0.0173])
VI = np.array([0.3256, 0.1946, 0.4154, 0.0200, 0.0512, 0.0069, 0.2230, 0.0040, 0.0564, 0.0730, 0.0124, 0.5325, 0.0714])


def _sentence(res):
    with tempfile.TemporaryDirectory() as d, warnings.catch_warnings():
        warnings.simplefilter("ignore")
        path = mf.reporter(res, dir=d, filename="rep")
        with open(path) as fh:
            text = fh.read()
    assert os.path.basename(path) == "rep.rmd"
    i = text.index("The model call that was used to fit the model was")
    return text[i:text.index("'. ", i) + 2]


def test_arrays_are_written_by_name():
    res = mf.rma(YI, VI)
    assert _sentence(res) == "The model call that was used to fit the model was '`rma(yi = yi, vi = vi)`'."
    assert "array(" in repr(res.call)                     # the stored call itself still holds the arrays (update() needs them)


def test_lists_and_other_arguments():
    res = mf.rma(list(YI), list(VI), method="DL", level=90, control=dict(maxiter=200))
    assert _sentence(res) == ("The model call that was used to fit the model was "
                              "'`rma(yi = yi, vi = vi, method = \"DL\", level = 90, control = list(maxiter = 200))`'.")


def test_column_names_are_unchanged():
    dat = dict(yi=YI, vi=VI)
    res = mf.rma("yi", "vi", data=dat)
    assert _sentence(res) == "The model call that was used to fit the model was '`rma(yi = yi, vi = vi, data = dat)`'."
    assert res.call.short() == repr(res.call)


def test_a_call_given_by_the_user_is_kept():
    res = mf.rma(YI, VI)
    with tempfile.TemporaryDirectory() as d, warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with open(mf.reporter(res, dir=d, filename="rep", call="rma(yi, vi)")) as fh:
            assert "was '`rma(yi, vi)`'. " in fh.read()
