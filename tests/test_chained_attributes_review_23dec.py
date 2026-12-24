# SPDX-License-Identifier: GPL-2.0-or-later
"""Class, digits and attributes of escalc objects along chains of calls: cases found when the repair was reviewed.

All expected values come from live R 4.6 with metafor 5.3-4, run on 2026-12-23; the R call stands next to each check.
``es`` is escalc("RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg, slab=author, digits=2)."""
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor.escalc import Escalc

ABCD = dict(ai="tpos", bi="tneg", ci="cpos", di="cneg")


@pytest.fixture
def es():
    return mf.escalc("RR", data=mf.load_dataset("dat.bcg"), slab="author", digits=2, **ABCD)


def _wide(es, study):
    x = mf.getitem_escalc(es, range(9), slice(None))
    x["st"], x["grp"] = np.array(study, dtype=float), np.array(list("ababcabac"), dtype=object)
    return x


# ---- cbind() drops the digits, data.frame() the class ----------------------------------------------------------------

def test_cbind_does_not_keep_the_digits(es):
    assert "-0.89 " in str(es) and "-0.8893" not in str(es)
    es["o"], es["n"], es["n1"] = np.linspace(.5, 3, 13), np.full(13, 100.), np.full(13, 40.)
    es["g1"], es["g2"] = np.resize(np.array(["A", "B"], dtype=object), 13), np.full(13, "C", dtype=object)
    for x in (mf.conv_2x2(ori="o", ni="n", n1i="n1", n2i="n1", data=es),            # conv.2x2(ori=o, ni=n, ..., data=es)
              mf.conv_fivenum(q1=es["o"] - 1, median="o", q3=es["o"] + 1, n="n", data=es),
              mf.contrmat(es, "g1", "g2"),                                          # contrmat(es, "g1", "g2")
              mf.to_long("RR", data=es, append=["author", "yi", "vi"], **ABCD)):
        assert isinstance(x, Escalc) and "-0.8893" in str(x)                        # attr(x, "digits") is NULL


def test_to_long_as_one_long_table_is_a_plain_data_frame(es):
    # to.long("MPOR", ..., data=es, append=c("author","yi"), vlong=TRUE): class "data.frame", attributes of yi are kept
    x = mf.to_long("MPOR", data=es, append=["author", "yi"], vlong=True, **ABCD)
    assert not isinstance(x, Escalc) and "yi.names" not in x.attrs
    assert x.col_attrs["yi"]["measure"] == "RR" and [int(v) for v in x.col_attrs["yi"]["ni"][3:5]] == [262, 609]


def test_to_long_without_the_vi_column(es):
    x = mf.to_long("RR", data=es, append=["author", "yi"], **ABCD)
    assert x.attrs["yi.names"] == ["yi"] and not x.attrs.get("vi.names")            # attr(x, "vi.names") is NULL


# ---- to_wide(): rbind() of the studies -------------------------------------------------------------------------------

def test_to_wide_with_a_study_of_one_row_drops_ni_and_slab(es):
    x = _wide(es, [1, 2, 2, 3, 3, 3, 4, 4, 4])
    w = mf.to_wide(x, study="st", grp="grp", ref="a", grpvars=["tpos"])
    assert w.col_attrs["yi"] == {"measure": "RR"}                                   # attributes(w$yi): measure only
    r = mf.rma(w["yi"], w["vi"])
    assert r.ni is None and r.measure == "RR" and [str(s) for s in r.slab] == ["1", "2", "3", "4", "5", "6"]


def test_to_wide_second_column_keeps_the_measure(es):
    w = mf.to_wide(_wide(es, [1, 1, 2, 2, 2, 3, 3, 4, 4]), study="st", grp="grp", ref="a", grpvars=["yi", "vi"])
    assert [int(v) for v in w.col_attrs["yi.1"]["ni"]] == [609, 26465, 10877, 3174, 14776]
    assert w.col_attrs["yi.2"]["measure"] == "RR"
    r = mf.rma(w["yi.2"], w["vi.2"], method="EE")                                   # rma(w$yi.2, w$vi.2, method="EE")
    assert r.measure == "RR" and r.ni is None


# ---- printing, missing labels, warnings, the refit of regtest() ------------------------------------------------------

def test_dfround_with_strings_prints(es):
    x = mf.dfround(mf.getitem_escalc(es, range(4), ["ablat", "yi", "vi"]), [0, 1, 2], drop0=False)
    assert [s.split() for s in str(x).strip("\n").split("\n")] == [
        ["ablat", "yi", "vi"], ["1", "44", "-0.9", "0.33"], ["2", "55", "-1.6", "0.19"], ["3", "42", "-1.3", "0.42"],
        ["4", "52", "-1.4", "0.02"]]


def test_missing_study_labels_stop(es):
    x = mf.getitem_escalc(es, [0, 1, 2, 20], slice(None))                           # es[c(1:3, 21), ]
    with pytest.raises(ValueError, match="NAs in study labels"):
        mf.rma("yi", "vi", data=x)
    with pytest.raises(ValueError, match="NAs in study labels"):
        mf.rma("yi", "vi", data=mf.rbind_escalc(x, es))


def test_aggregate_after_conv_delta_is_silent(es):
    es["yi"][1] = np.nan
    es["vi"][1] = np.nan
    x = mf.conv_delta("yi", "vi", data=es, transf=np.exp, var_names=("a", "b"))
    x["cl"] = np.resize([1, 2], 13)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        mf.aggregate(x, cluster="cl", struct="ID")


def test_regtest_refit_keeps_the_default_of_add():
    e = mf.escalc("PHI", data=mf.load_dataset("dat.bcg"), **ABCD)
    f = mf.regtest(mf.rma("yi", "vi", data=e)).fit
    assert f.measure == "PHI" and f.add == 0.5                                      # regtest(rma(yi, vi, data=e))$fit$add


# ---- no shared memory ------------------------------------------------------------------------------------------------

def test_results_do_not_share_memory_with_their_source(es):
    e2 = mf.escalc("GEN", yi=es["yi"], vi=es["vi"], data=es, var_names=("a", "b"))
    cb = mf.cbind_escalc(es, z=np.arange(13))
    fits = [mf.rma("yi", "vi", data=es), mf.rma(es["yi"], es["vi"]), mf.rma(es), mf.rma("yi ~ year", "vi", data=es),
            mf.rma_mv("yi", "vi", data=es), mf.rma_mv(es["yi"], es["vi"])]
    for a in ("ni", "slab"):
        for held in (es.col_attrs["yi"][a], es["yi"].attrs[a]):
            assert not np.shares_memory(held, e2.col_attrs["yi"][a])
            for r in fits:
                assert not np.shares_memory(held, getattr(r, a))
    assert not any(np.shares_memory(es["yi"], r.yi) for r in fits)
    assert not any(np.shares_memory(es[c], cb[c]) for c in es.keys())
