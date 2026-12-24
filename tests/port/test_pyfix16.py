# SPDX-License-Identifier: GPL-2.0-or-later
"""Findings of PYFIX15-VERIFY, pinned by fresh R output (metafor 5.3-4); oracle oracle_pyfix16/pyfix16.json, made by
oracle_pyfix16/make_pyfix16.R.

A. ``pandas_ni`` matches the stored ``ni`` to rows by the whole row (every stored column the frame still has), not by
   ``yi`` alone, and gives no ``ni`` when rows could be confused: swapping rows with a tied ``yi`` but different ``ni``
   and resetting the index never gives a wrong ``ni``.
B. conv_delta(): no numpy RuntimeWarning for an infinite or NaN ``yi`` (R's own warnings only).
C. regtest(...).fit.ni is set as R sets r$fit$ni.
"""
import itertools
import json
import os
import sys
import warnings

import numpy as np
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor as mf  # noqa: E402
from metafor._rhelp import pandas_ni  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix16", "pyfix16.json")) as fh:
    O = json.load(fh)

NI_SETS = ["dat.assink2016", "dat.bangertdrowns2004", "dat.berkey1998", "dat.raudenbush1985"]


def _a(v):
    v = v if isinstance(v, list) else [v]
    return np.array([np.nan if x is None else x for x in v], dtype=float)


def _w(ref):
    w = ref.get("warnings", [])
    return w if isinstance(w, list) else [w]


def _run(f):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = f()
    return r, [str(x.message) for x in w]


def _q(f):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f()


# ---- A. tied yi: never a wrong ni ---------------------------------------------------------------------------------

def test_tied_rows_exist_where_verify_found_them():
    assert len(O["ties"]["dat.bangertdrowns2004"]["groups"]) == 6
    assert len(O["ties"]["dat.raudenbush1985"]["groups"]) == 2
    for name in NI_SETS:
        np.testing.assert_array_equal(pandas_ni(mf.load_dataset(name), "yi"), _a(O["ties"][name]["ni"]))


@pytest.mark.parametrize("name", NI_SETS)
def test_tied_swap_then_reset_never_gives_wrong_ni(name):
    """PYFIX15-VERIFY Finding A: R carries the true ni with the rows; Python gives R's ni or none, never another row's."""
    d = mf.load_dataset(name)
    for sw in O["ties"][name]["swaps"]:
        p = np.arange(len(d))
        p[[sw["i"], sw["j"]]] = p[[sw["j"], sw["i"]]]
        s = d.iloc[p].reset_index(drop=True)
        assert pandas_ni(s, "yi") is None
        fit = _q(lambda: mf.rma("yi", "vi", data=s))
        assert fit.ni is None
        # labels kept: the rows still carry their own ni, as in R
        np.testing.assert_array_equal(pandas_ni(d.iloc[p], "yi"), _a(sw["ni"]))
        np.testing.assert_array_equal(np.asarray(_q(lambda: mf.rma("yi", "vi", data=d.iloc[p])).ni, float),
                                      _a(sw["fit_ni"]))


@pytest.mark.parametrize("name", NI_SETS)
def test_all_permutations_of_tied_rows(name):
    """Every permutation within each group of tied yi, with and without reset_index: R's ni or none."""
    d = mf.load_dataset(name)
    full = _a(O["ties"][name]["ni"])
    for g in O["ties"][name]["groups"]:
        for perm in itertools.permutations(g):
            if list(perm) == list(g):
                continue
            p = np.arange(len(d))
            p[list(g)] = list(perm)
            for cols in (None, ["yi", "vi"], ["yi"]):
                e = d if cols is None else d[cols]
                ni = pandas_ni(e.iloc[p].reset_index(drop=True), "yi")
                assert ni is None or np.array_equal(ni, full[p], equal_nan=True)
                ni = pandas_ni(e.iloc[p], "yi")
                assert ni is None or np.array_equal(ni, full[p], equal_nan=True)
                if cols is None:                         # whole rows: labels kept, the ni moves with them
                    np.testing.assert_array_equal(ni, full[p])


def test_columns_that_cannot_tell_tied_rows_apart_give_no_ni():
    d = mf.load_dataset("dat.raudenbush1985")
    assert pandas_ni(d[["yi"]], "yi") is None            # rows 6 and 16 share yi, ni differ: ambiguous
    np.testing.assert_array_equal(pandas_ni(d[["yi", "vi"]], "yi"), _a(O["ties"]["dat.raudenbush1985"]["ni"]))


def test_change_to_another_stored_column_drops_ni():
    d = mf.load_dataset("dat.bangertdrowns2004")
    e = d.copy()
    e.loc[0, "vi"] = 9.0
    assert pandas_ni(e, "yi") is None
    e = d.copy()
    e["extra"] = 1.0                                     # a new column is not part of the stored rows
    np.testing.assert_array_equal(pandas_ni(e, "yi"), pandas_ni(d, "yi"))


# ---- B. conv_delta: an infinite or NaN yi leaks no numpy warning --------------------------------------------------

_TF = {"rtoz": mf.transf_rtoz, "ztor": mf.transf_ztor, "logit": mf.transf_logit, "ilogit": mf.transf_ilogit,
       "log": np.log, "sqrt": np.sqrt, "inv": lambda x: 1 / x, "arcsin": mf.transf_arcsin}


@pytest.mark.parametrize("key", sorted(O["cd"]))
def test_conv_delta_infinite_input(key):
    tn, xn = key.split(" ")
    ref = O["cd"][key]
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        res, w = _run(lambda: mf.conv_delta(np.array([0.3, float(xn), 0.6]), np.array([0.1, 0.2, 0.3]),
                                            transf=_TF[tn]))
    assert w == _w(ref)
    np.testing.assert_allclose(np.asarray(res["yi"], float), _a(ref["yi"]), rtol=1e-10, equal_nan=True)
    np.testing.assert_allclose(np.asarray(res["vi"], float), _a(ref["vi"]), rtol=1e-7, equal_nan=True)


# ---- C. regtest(...).fit.ni ---------------------------------------------------------------------------------------

_BD = mf.load_dataset("dat.bangertdrowns2004")
_RD = mf.load_dataset("dat.raudenbush1985")
_BD2 = _BD.copy()
_BD2.loc[2, "yi"] = np.nan
_NINA = _BD["ni"].to_numpy(float).copy()
_NINA[4] = np.nan
_RES = lambda: mf.rma("yi", "vi", data=_BD)  # noqa: E731
RG = {
    "rma_sei": lambda: mf.regtest(_RES()),
    "rma_ni": lambda: mf.regtest(_RES(), predictor="ni"),
    "rma_rev_ni": lambda: mf.regtest(_RES(), ni=_BD["ni"].to_numpy(float)[::-1].copy(), predictor="ni"),
    "rma_ni_na": lambda: mf.regtest(_RES(), ni=_NINA, predictor="ni"),
    "rma_mods": lambda: mf.regtest(mf.rma("yi", "vi", mods="~grade", data=_BD), predictor="sqrtninv"),
    "rma_subset": lambda: mf.regtest(mf.rma("yi", "vi", data=_BD, subset=np.arange(1, 31))),
    "rd_ni": lambda: mf.regtest(mf.rma("yi", "vi", data=_RD), predictor="ni"),
    "rma_na": lambda: mf.regtest(mf.rma("yi", "vi", ni="ni", data=_BD2), predictor="ninv"),
    "def": lambda: mf.regtest("yi", vi="vi", data=_BD),
    "def_subset": lambda: mf.regtest("yi", vi="vi", data=_BD, subset=np.arange(1, 31)),
    "def_explicit": lambda: mf.regtest("yi", vi="vi", ni=_BD["ni"].to_numpy(float)[::-1].copy(), data=_BD,
                                       predictor="ni"),
    "def_ni_na": lambda: mf.regtest(_BD["yi"].to_numpy(float), vi=_BD["vi"].to_numpy(float), ni=_NINA,
                                    predictor="ni"),
    "def_rd": lambda: mf.regtest("yi", vi="vi", data=_RD),
}


@pytest.mark.parametrize("key", sorted(RG))
def test_regtest_fit_ni(key):
    ref = O["rg"][key]
    r = _q(RG[key])
    if ref["fit_ni"] is None:
        assert r.fit.ni is None
    else:
        np.testing.assert_array_equal(np.asarray(r.fit.ni, float), _a(ref["fit_ni"]))
    np.testing.assert_allclose(r.zval, ref["zval"], rtol=1e-6)
    np.testing.assert_allclose(r.pval, ref["pval"], rtol=1e-5)


def test_regtest_lm_fit_unchanged():
    r = _q(lambda: mf.regtest(_RES(), model="lm"))
    assert isinstance(r.fit, dict) and "ni" not in r.fit
