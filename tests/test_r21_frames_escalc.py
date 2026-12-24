"""Class chain of an escalc() result against live R (oracle_r21_frames_escalc/make_oracle.R; R 4.6.0, metafor 5.3-4).

R: class(escalc(...)) is c("escalc", "data.frame"), also after head() and after row subsetting; inherits(x, "data.frame")
and is.data.frame(x) are TRUE, and a generic with no method stops with the class vector in its message.
"""
import json
from pathlib import Path

import numpy as np

import metafor as mf
from metafor import tr_rma_model_object_utilities as U
from metafor._rhelp import RDataFrame

ORACLE = json.loads((Path(__file__).parent / "oracle_r21_frames_escalc" / "oracle.json").read_text())
# the class names the comparison harness (py-w2-result-types spec classmap) maps to R class names
CLASSMAP = {"Escalc": "escalc", "RDataFrame": "data.frame", "RFrame": "data.frame"}


def chain(x):
    return [CLASSMAP.get(c.__name__, "py:" + c.__name__) for c in type(x).__mro__
            if c.__module__ != "builtins" and not c.__name__.startswith("_")]


def _es_smd():
    return mf.escalc(measure="SMD", m1i=[1, 2, 3], sd1i=[1, 1, 2], n1i=[10, 12, 14], m2i=[1.5, 2.5, 2.9], sd2i=[1, 1.2, 2], n2i=[11, 13, 15])


def _es_cor():
    return mf.escalc(measure="ZCOR", ri=[.2, .4, .5], ni=[20, 30, 40])


def _es_mn():
    return mf.escalc(measure="MN", mi=[4, 5, 6], sdi=[1, 1, 1], ni=[10, 10, 10])


def _es_or():
    d = mf.load_dataset("dat.bcg")
    return mf.escalc(measure="OR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)


def test_class_chain_equals_r():
    assert chain(_es_or()) == ORACLE["class_or"]
    assert chain(_es_smd()) == ORACLE["class_smd"]
    assert chain(_es_cor()) == ORACLE["class_cor"]
    assert chain(_es_mn()) == ORACLE["class_mn"]


def test_class_chain_after_head():
    assert chain(_es_or().head(3)) == ORACLE["class_head"]


def test_is_a_data_frame():
    x = _es_or()
    assert ORACLE["inherits_df"] and ORACLE["is_df"]
    assert isinstance(x, RDataFrame)
    assert x.cls == ["escalc", "data.frame"]


def test_no_method_message_names_both_classes():
    with np.errstate(all="ignore"):
        try:
            U.no_method("zzz", _es_or())
        except TypeError as e:
            assert str(e) == ORACLE["usemethod_msg"].replace("'zzz'", "'zzz'")
        else:
            raise AssertionError("no error")


def test_data_frame_interface_unchanged():
    x = _es_or()
    assert list(x.keys()) == ORACLE["names"]
    assert x.nrow == ORACLE["nrow"] and x.ncol == ORACLE["ncol"]
    assert len(x) == ORACLE["nrow"]          # Escalc.__len__ is the number of rows (documented; R's length() is ncol)
    assert x.names == ORACLE["names"]


# ---- reporter(): the progress messages of R's reporter(verbose = TRUE), without rendering --------------------------------------------------------------
def test_reporter_verbose_messages_equal_r(tmp_path, capsys):
    """R writes 'Saving model object to rep.rdata ...' between 'Copying ...' and 'Creating ...' (oracle_reporter.json, live R 5.3-4, rendering stubbed
    and the Rendering/Generated/Opening lines dropped as in the comparison harness).  Without render=True this package saves no .rdata file but writes the
    same message lines."""
    want = json.loads((Path(__file__).parent / "oracle_r21_frames_escalc" / "oracle_reporter.json").read_text())["messages"]
    d = mf.load_dataset("dat.bcg")
    dat = mf.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
    res = mf.rma(dat["yi"], dat["vi"])
    mf.reporter(res, dir=str(tmp_path), filename="rep", open=False, verbose=True)
    err = capsys.readouterr().err
    got = [ln.replace(str(tmp_path), "<DIR>") for ln in err.split("\n")]
    while got and got[-1] == "":
        got.pop()
    assert got == want
