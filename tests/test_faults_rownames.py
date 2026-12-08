# SPDX-License-Identifier: GPL-2.0-or-later
"""Row labels from a pandas index, and rbind() of plain data frames (expected values from R)."""
import pandas as pd
import pytest

import metafor as mf


def _d():
    return pd.DataFrame(dict(yi=[.1, .2, .3, .4], vi=[.01] * 4))


def _esc(d):
    return mf.escalc("GEN", yi="yi", vi="vi", data=d)


def test_only_default_index_is_numbered_from_one():
    assert list(_esc(_d()).row_names) == ["1", "2", "3", "4"]
    assert list(_esc(_d().iloc[::-1]).row_names) == ["3", "2", "1", "0"]
    assert list(_esc(_d().iloc[2:]).row_names) == ["2", "3"]
    assert list(_esc(_d()[_d().yi > .25]).row_names) == ["2", "3"]
    assert list(_esc(_d().iloc[:3].set_axis([2001, 2005, 2010])).row_names) == ["2001", "2005", "2010"]
    assert list(_esc(_d().set_axis(range(1, 5))).row_names) == ["1", "2", "3", "4"]


def test_string_and_named_index_are_kept():
    assert list(_esc(_d().set_axis(list("wxyz"))).row_names) == list("wxyz")
    named = _d().set_axis(pd.Index([2001, 2002, 2003, 2004], name="year"))
    assert list(_esc(named).row_names) == ["2001", "2002", "2003", "2004"]


# expected values from R: rbind() of data frames / escalc objects with integer row names
@pytest.mark.parametrize("labels, expected", [
    ([None, None], "1 2 3 4 5 6"),
    ([[0, 1, 2], [0, 1, 2]], "0 1 2 01 11 21"),
    ([[0, 1, 2], None], "0 1 2 11 21 3"),
    ([None, [0, 1, 2]], "1 2 3 0 11 21"),
    ([list("abc"), None, list("abc")], "a b c 1 2 3 a1 b1 c1"),
    ([None, [2, 3, 4], None], "1 2 3 21 31 4 11 22 32"),
    ([[2001, 2005, 2010]] * 2, "2001 2005 2010 20011 20051 20101"),
])
def test_rbind_row_names(labels, expected):
    frames = [_d().iloc[:3] if l is None else _d().iloc[:3].set_axis(l) for l in labels]
    assert " ".join(mf.rbind(*frames).row_names) == expected
    assert " ".join(mf.rbind(*[_esc(f) for f in frames]).row_names) == expected


def test_rbind_of_plain_frames_prints_and_slices():
    r = mf.rbind(_d().iloc[:2], _d().iloc[2:].reset_index(drop=True))
    assert str(r) == repr(r) == "   yi   vi\n1 0.1 0.01\n2 0.2 0.01\n3 0.3 0.01\n4 0.4 0.01"
    s = r[1:3]
    assert list(s.row_names) == ["2", "3"] and s["yi"].tolist() == [.2, .3]
    assert r[[True, False, False, True]]["yi"].tolist() == [.1, .4]
    assert r[[3, 0]]["yi"].tolist() == [.4, .1]
    assert r[["vi"]].names == ["vi"]
