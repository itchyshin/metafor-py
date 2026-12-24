# SPDX-License-Identifier: GPL-2.0-or-later
"""setmfopt(): what is stored when a value is rejected, as R metafor 5.3-4 does it (22 December 2026).

R's setmfopt() first replaces a missing option list by list(space = TRUE) and stores that, then checks the new values one by one, and
stores the new list only after every check passed.  So a rejected call leaves an existing option list untouched, but turns a missing
(NULL) option list into list(space = TRUE).  The port does the same; this file pins it against R's output.

The expected states below are the output of this R script (R 4.6.0, metafor 5.3-4, arm64 macOS), one line per case:

    options(metafor=NULL);             try(setmfopt(space=list(TRUE)))                -> list(space = TRUE)
    options(metafor=NULL);             try(setmfopt(digits=NA))                       -> list(space = TRUE)
    options(metafor=list(check=TRUE)); try(setmfopt(theme="dark", space=list(TRUE)))  -> list(check = TRUE)
    options(metafor=list(check=TRUE)); try(setmfopt(theme="dark", digits=list()))     -> list(check = TRUE)
    options(metafor=5);                try(setmfopt(space=list(TRUE)))                -> 5   (error: subscript out of bounds)
    options(metafor=NULL);             setmfopt(space=FALSE)                          -> list(space = FALSE)
    options(metafor=NULL);             setmfopt()                                     -> list(space = TRUE)

tests/test_faults_setmfopt.py::test_rejected compares getmfopt() before and after a rejected call.  It holds whenever an option list
exists (a fresh session has one), and fails when an earlier test left the option list missing: then R, and the port, store
list(space = TRUE).  That is R's behaviour, not a fault of the port, so the last test here repeats those six checks from a known state.
"""
import numpy as np
import pytest

import metafor as mf
from metafor import mf_options


@pytest.fixture(autouse=True)
def _restore_state():
    saved = mf_options._STATE["value"]
    yield
    mf_options._reset(saved)


def _call(state, **kw):
    mf_options._reset(state)
    try:
        mf.setmfopt(**kw)
        return None, mf_options._STATE["value"]
    except Exception as e:  # noqa: BLE001 - the message is compared below
        return str(e), mf_options._STATE["value"]


@pytest.mark.parametrize("state, kw, message, after", [
    (None, {"space": mf.RList([True])}, "'space' must be a logical.", {"space": True}),
    (None, {"digits": np.nan}, "'digits' must be a numeric vector.", {"space": True}),
    ({"check": True}, {"theme": "dark", "space": mf.RList([True])}, "'space' must be a logical.", {"check": True}),
    ({"check": True}, {"theme": "dark", "digits": mf.RList()}, "'digits' must be a numeric vector.", {"check": True}),
    (5, {"space": mf.RList([True])}, "subscript out of bounds", 5),
    (None, {"space": False}, None, {"space": False}),
    (None, {}, None, {"space": True}),
], ids=["null-space", "null-digits", "list-theme-space", "list-theme-digits", "not-a-list", "null-accepted", "null-no-args"])
def test_state_after_call_is_rs(state, kw, message, after):
    got_message, got_state = _call(state, **kw)
    assert got_message == message
    assert got_state == after and type(got_state) is type(after)


def test_valid_option_before_a_rejected_one_is_not_stored():
    # R checks and collects in a local copy; nothing of a call is stored when a later value is rejected
    for bad in ({"space": mf.RList([True])}, {"digits": [np.nan, np.nan]}, {"fg": 3}, {"bg": 3}):
        message, state = _call({"check": True, "space": True}, **{"theme": "dark", **bad})
        assert message is not None and state == {"check": True, "space": True}, bad


@pytest.mark.parametrize("opt, value, message", [
    ("space", mf.RList([True]), "'space' must be a logical."),
    ("digits", mf.RList([2], ["est"]), "'digits' must be a numeric vector."),
    ("digits", mf.RList(), "'digits' must be a numeric vector."),
    ("digits", np.nan, "'digits' must be a numeric vector."),
    ("digits", [np.nan, np.nan], "'digits' must be a numeric vector."),
    ("digits", {"est": np.nan}, "'digits' must be a numeric vector."),
])
def test_rejected_from_the_fresh_session_state(opt, value, message):
    # the six cases of tests/test_faults_setmfopt.py::test_rejected, started from the option list of a fresh session
    fresh = {"check": True, "silent": False, "space": True, "theme": "default"}
    mf_options._reset(dict(fresh))
    before = mf.getmfopt()
    with pytest.raises(ValueError) as e:
        mf.setmfopt(**{opt: value})
    assert str(e.value) == message and mf.getmfopt() == before == fresh
