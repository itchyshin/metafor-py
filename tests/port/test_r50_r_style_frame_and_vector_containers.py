# SPDX-License-Identifier: GPL-2.0-or-later
"""R 5.0-1 cross-check: container classes (RFrame, RList, RArray, RFactor, NamedVec) against the R oracle
oracle_r50/r_style_frame_and_vector_containers.json (R 4.6.0, metafor 5.0.1; jsonlite).

Plain script, no pytest needed (``python3 test_r50_...py``); pytest also collects ``test_*`` wrappers.
Tolerance 1e-8 relative for numbers; strings/integers/NA exact.  Failures are recorded, never loosened.
Python equivalents: RFrame, RList, RArray (metafor.reshape), RFactor (metafor._rhelp),
NamedVec (metafor.uni_methods).  Print/head/rclass/rwidth have no Python port helpers; those cases
call whatever exists and otherwise FAIL with 'not implemented' (recorded, not skipped).
"""
import json
import math
import os
import sys
import traceback

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from metafor.reshape import RArray, RFrame, RList, Factor, _wrap, rclass  # noqa: E402
from metafor._rhelp import RFactor  # noqa: E402
from metafor.uni_methods import NamedVec  # noqa: E402

with open(os.path.join(HERE, "oracle_r50", "r_style_frame_and_vector_containers" + os.environ.get("METAFOR_ORACLE_SUFFIX", "") + ".json")) as fh:
    O = json.load(fh)
INP, OUT = O["inputs"], O["outputs"]
RTOL = 1e-8


def close(a, b):
    a, b = float(a), float(b)
    return a == b or abs(a - b) <= RTOL * max(abs(a), abs(b))


def eq_num(got, exp, what):
    got = list(np.asarray(got, dtype=float).ravel()) if not isinstance(got, (list, tuple)) else list(got)
    assert len(got) == len(exp), "%s: length %d vs %d" % (what, len(got), len(exp))
    for i, (g, e) in enumerate(zip(got, exp)):
        assert close(g, e), "%s[%d]: %r vs %r" % (what, i, g, e)


def eq(got, exp, what):
    assert got == exp, "%s: got %r, expected %r" % (what, got, exp)


def NI(what):
    raise AssertionError("not implemented in port: %s" % what)


# ---------------------------------------------------------------- builders
def make_frame():
    d = INP["df"]
    grp = Factor(d["grp"], d["grp_levels"])
    return RFrame(d["names"], [np.array(d["study"], dtype=object), np.array(d["yi"]), np.array(d["vi"]), grp],
                  d["rownames"], attrs={"measure": "SMD"}, col_attrs={"yi": {"label": "effect"}})


def make_array():
    a = INP["array"]
    arr = np.array(a["values_colmajor"]).reshape(a["dim"], order="F")
    return _wrap(arr, a["dimnames"], "array")


def make_list():
    return RList([[1, 2, 3], "x", RList([2.5, [True, None]], ["d", "e"])], ["a", "b", "c"])


def make_factor():
    f = INP["factor"]
    return RFactor([None if v == "NA" else v for v in f["values"]], f["levels"])


def make_namedvec():
    n = INP["named_vec"]
    return NamedVec(zip(n["names"], n["values"]))


def col_class(c):
    if isinstance(c, Factor):
        return "factor"
    c = np.asarray(c)
    return "character" if c.dtype.kind in "OUS" else "numeric" if c.dtype.kind == "f" else "integer"


# ---------------------------------------------------------------- cases
def c_frame_struct():
    o, f = OUT["RFrame"], make_frame()
    eq(f.nrow, o["nrow"], "nrow"); eq(f.ncol, o["ncol"], "ncol")
    eq(f.names, o["names"], "names"); eq(f.row_names, o["rownames"], "rownames")
    eq([f.nrow, f.ncol], o["dim"], "dim")
    eq([col_class(c) for c in f._cols], o["col_classes"], "col_classes")
    eq(f["grp"].levels, o["factor_levels"], "factor levels")
    eq_num(f["yi"], INP["df"]["yi"], "yi"); eq_num(f["vi"], INP["df"]["vi"], "vi")


def c_frame_class():
    eq(list(RFrame.r_class), list(np.atleast_1d(OUT["RFrame"]["class"])), "frame class")


def c_frame_print():
    f = make_frame()
    fn = getattr(f, "format", None) or getattr(f, "print", None)
    if fn is None:
        NI("RFrame print/format")
    eq(str(fn()).split("\n"), OUT["RFrame"]["print"], "print")


def c_frame_attrs():
    f = make_frame()
    if not hasattr(f, "attrs"):
        NI("RFrame attributes (attr(df,'measure'), column attributes)")
    eq(f.attrs.get("measure"), "SMD", "attr measure")


def c_list_struct():
    o, x = OUT["RList"], make_list()
    eq(len(x), o["length"], "length"); eq(x.names, o["names"], "names")
    eq(x[2].names, o["nested_names"], "nested names")
    eq_num(x[0], [1, 2, 3], "a"); eq(x[1], "x", "b"); eq_num([x[2][0]], [2.5], "c$d")
    eq(x[2][1], [True, None], "c$e")


def c_list_print():
    x = make_list()
    fn = getattr(x, "format", None) or getattr(x, "print", None)
    if fn is None:
        NI("RList print/format")
    eq(str(fn()).split("\n"), OUT["RList"]["print"], "print")


def c_array_struct():
    o, a = OUT["RArray"], make_array()
    eq(list(a.shape), o["dim"], "dim"); eq(a.dimnames, o["dimnames"], "dimnames")
    eq(a.size, o["length"], "length")
    eq_num(a.ravel(order="F"), o["values_colmajor"], "values_colmajor")
    eq(a.rownames, o["dimnames"][0], "rownames"); eq(a.colnames, o["dimnames"][1], "colnames")


def c_array_slice():
    a = make_array()
    sl = np.asarray(a[:, :, 0])
    exp = np.array(INP["array"]["values_colmajor"][:6]).reshape(2, 3, order="F")
    eq_num(sl.ravel(), exp.ravel(), "slice k1")


def c_array_print():
    a = make_array()
    fn = getattr(a, "format", None) or getattr(a, "print", None)
    if fn is None:
        NI("RArray print/format")
    eq(str(fn()).split("\n"), OUT["RArray"]["print"], "print")


def c_factor_struct():
    o, f = OUT["RFactor"], make_factor()
    eq(f.levels, o["levels"], "levels"); eq(len(f), o["n"], "n"); eq(len(f.levels), o["nlevels"], "nlevels")
    codes = [None if c < 0 else int(c) + 1 for c in f.codes]
    eq(codes, [None if c == "NA" else c for c in o["codes"]], "codes (1-based, NA=None)")


def c_factor_print():
    f = make_factor()
    fn = getattr(f, "format", None) or getattr(f, "print", None)
    if fn is None:
        NI("RFactor print/format")
    eq(str(fn()).split("\n"), OUT["RFactor"]["print"], "print")


def c_namedvec_struct():
    o, v = OUT["NamedVec"], make_namedvec()
    eq(list(v.keys()), o["names"], "names"); eq_num(np.asarray(v), o["values"], "values")
    eq(len(v), o["length"], "length")


def c_namedvec_print():
    v = make_namedvec()
    fn = getattr(v, "format", None) or getattr(v, "print", None)
    if fn is None:
        NI("NamedVec print/format")
    eq(str(fn()).split("\n"), OUT["NamedVec"]["print"], "print")


def c_head():
    o, f = OUT["head"], make_frame()
    fn = getattr(f, "head", None)
    if fn is None:
        NI("head(RFrame)")
    eq(fn().nrow, 6, "default nrow"); eq(fn(3).nrow, o["nrow_n3"], "n=3"); eq(fn(-2).nrow, o["neg2_nrow"], "n=-2")
    eq(fn(0).nrow, 0, "n=0"); eq(fn(100).nrow, 8, "n>nrow")


def c_head_vec():
    v = make_namedvec()
    fn = getattr(v, "head", None)
    if fn is None:
        NI("head(NamedVec, 2)")
    eq_num(np.asarray(fn(2)), OUT["head"]["vec"], "head vec")


def c_ncol_nrow():
    f, a = make_frame(), make_array()
    eq(f.ncol, OUT["ncol"]["df"], "ncol df"); eq(f.nrow, OUT["nrow"]["df"], "nrow df")
    eq(a.shape[1], OUT["ncol"]["arr_dim2"], "ncol arr"); eq(a.shape[0], OUT["nrow"]["arr_dim1"], "nrow arr")
    e = RFrame([], [])
    eq(e.ncol, OUT["ncol"]["df_empty"], "ncol empty"); eq(e.nrow, OUT["nrow"]["df_empty"], "nrow empty")


def c_rownames():
    o = OUT["rownames"]
    eq(make_frame().row_names, o["df"], "df")
    eq(RFrame(["x"], [np.arange(3.0)]).row_names, o["default"], "default rownames")
    eq(make_array().rownames, o["arr"], "arr")
    eq(list(make_namedvec().keys()), o["vec"], "vec")


def c_colattrs():
    f = make_frame()
    if not hasattr(f, "col_attrs"):
        NI("column attributes (attributes(df$col))")
    eq(f.col_attrs["yi"], OUT["colattrs"]["yi"], "yi attrs")


def c_attr():
    f = make_frame()
    if not hasattr(f, "attrs"):
        NI("attr(x, 'measure')")
    eq(f.attrs.get("measure"), OUT["attr"]["measure"], "measure")


def c_setattr():
    f = make_frame()
    if not hasattr(f, "attrs"):
        NI("attr(x, 'tag') <- value")
    f.attrs["tag"] = "t1"
    eq(f.attrs["tag"], OUT["setattr!"]["after"], "after"); eq(f.names, OUT["setattr!"]["names_after"], "names")


def c_rclass():
    from metafor import rma

    frame = make_frame()
    values = {"df": frame, "list": make_list(), "arr": make_array(),
              "mat": np.arange(4).reshape(2, 2), "factor": make_factor(), "numeric": make_namedvec(),
              "int": np.arange(3), "chr": "a", "lgl": True, "rma": rma(frame["yi"], frame["vi"])}
    for key, value in values.items():
        eq(rclass(value), list(np.atleast_1d(OUT["rclass"][key])), key)


def test_rclass_survives_frame_roundtrip_and_recognizes_specialized_results():
    from copy import copy, deepcopy
    import pickle

    from metafor import escalc, rma
    from metafor.bias_tests import trimfill

    frame = make_frame()
    for result in (frame[:1], copy(frame), deepcopy(frame), pickle.loads(pickle.dumps(frame))):
        assert rclass(result) == ["data.frame"]
    effects = escalc("RR", ai=[3, 4], bi=[5, 6], ci=[2, 2], di=[7, 8])
    assert rclass(effects) == ["escalc", "data.frame"]
    fit = rma([0.1, 0.2, 0.4, 0.5, 0.8, 1.1], [0.01, 0.02, 0.01, 0.04, 0.09, 0.08], method="DL")
    assert rclass(trimfill(fit)) == ["rma.uni.trimfill", "rma.uni", "rma"]


def c_rwidth():
    o = OUT["rwidth"]
    strs = INP["width_strings"]
    chars = [len(s) for s in strs[:4]]
    eq(chars, o["nchar_chars"][:4], "nchar chars")
    eq([len(s.encode()) for s in strs[:4]], o["nchar_bytes"][:4], "nchar bytes")
    eq(["%5s" % s for s in strs[:2]], o["formatC_pad"], "formatC pad")
    eq(["%-5s" % s for s in strs[:2]], o["format_pad"], "format pad")
    eq(o["width_option"], 80, "option width")


CASES = [(k[2:], v) for k, v in sorted(globals().items()) if k.startswith("c_") and callable(v)]


def run():
    passed, failed = [], []
    for name, fn in CASES:
        try:
            fn()
            passed.append(name)
        except AssertionError as e:
            failed.append((name, str(e)))
        except Exception as e:  # noqa: BLE001
            failed.append((name, "%s: %s" % (type(e).__name__, e)))
    return passed, failed


def test_all():
    passed, failed = run()
    assert not failed, failed


if __name__ == "__main__":
    p, f = run()
    print("r50 r_style_frame_and_vector_containers: %d passed, %d failed of %d" % (len(p), len(f), len(p) + len(f)))
    for n, m in f:
        print("FAIL %s: %s" % (n, m))
    sys.exit(1 if f else 0)
