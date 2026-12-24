"""summary_rma(): the R method summary.rma() called directly (lane py-methods-13dec, 13 December 2026).

Oracle: tests/oracle_r21_methods13/oracle.json, written by make_oracle.R in that folder with R 4.6.0 and metafor 5.3-4.
"""
import json
import os

import pytest

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
ORA = json.load(open(os.path.join(HERE, "oracle_r21_methods13", "oracle.json"), encoding="utf-8"))


def _txt(x):
    return "\n".join(ln.rstrip() for ln in str(x).rstrip("\n").split("\n"))


def test_summary_rma_class_check_number():
    with pytest.raises(TypeError) as e:
        mf.summary_rma(1)
    assert str(e.value) == ORA["err_num"]


def test_summary_rma_class_check_dict():
    with pytest.raises(TypeError) as e:
        mf.summary_rma({"a": 1})
    assert str(e.value) == ORA["err_list"]


@pytest.fixture(scope="module")
def res():
    return mf.rma(ORA["yi"], ORA["vi"])


def test_summary_rma_prints_as_r(res):
    assert _txt(mf.summary_rma(res)) == _txt(ORA["print_default"])
    assert _txt(mf.summary_rma(res)) == _txt(mf.summary(res))


def test_summary_rma_digits(res):
    assert _txt(mf.summary_rma(res, digits=2)) == _txt(ORA["print_d2"])


def test_summary_rma_exported():
    assert "summary_rma" in mf.__all__
