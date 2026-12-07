"""w5r9n package 5: the R attributes of the bundled escalc data sets (measure, ni, yi.names, vi.names, digits, class).

R 4.6.0 + metafor 5.3-4 + metadat 1.6.0 (checked by running R, 6 Dec 2026; lane planning/w5/py-measure-attr):
  attr(dat.riley2003$yi, "measure")   -> "GEN"        attr(dat.mccurdy2020$yi, "measure") -> "GEN"
  attr(dat.bangertdrowns2004, "digits") -> 3          attr(dat.assink2016, "digits") -> NULL
  attr(dat.ishak2007, "yi.names")     -> c("y4i", "y3i", "y2i", "y1i")
  attr(dat.metap$cholest$p, "measure") -> "OR"        class(dat.metap$cholest) -> "data.frame"
  class(dat.berkey1998r) -> c("escalc", "data.frame"), no measure attribute on yi
  rma(yi, vi, data = dat.assink2016)  -> warning "One or more SMD values are unusually large (i.e., abs(yi) > 2).\n
                                         Maybe SEs were used in place of SDs to compute them?" (once per yi vector)
  print(dat.hackshaw1998): the yi column starts the second block (a line of 80 characters is not allowed)
  print(head(dat.bangertdrowns2004)): minutes is NA in rows 1 to 3 (an integer column with NA)
"""
import io
import sys
import warnings

import numpy as np

import metafor as mf

SMD_TEXT = ("One or more SMD values are unusually large (i.e., abs(yi) > 2).\n"
            "Maybe SEs were used in place of SDs to compute them?")


def _info(name, element=None):
    return mf.escalc_info(mf.load_dataset(name, element) if element else mf.load_dataset(name))


def _measures(i):
    return {n: a["measure"][0] for n, a in zip(i["names"], i["cattrs"]) if a and a.get("measure")}


def test_measure_attribute_of_every_escalc_data_set():
    want = {"dat.assink2016": {"yi": "SMD"}, "dat.bangertdrowns2004": {"yi": "SMD"}, "dat.begg1989": {"yi": "PR"},
            "dat.berkey1998": {"yi": "MD"}, "dat.berkey1998r": {}, "dat.hackshaw1998": {"yi": "OR"},
            "dat.ishak2007": {"y1i": "MD", "y2i": "MD", "y3i": "MD", "y4i": "MD"},
            "dat.konstantopoulos2011": {"yi": "SMD"}, "dat.mccurdy2020": {"yi": "GEN"},
            "dat.raudenbush1985": {"yi": "SMD"}, "dat.riley2003": {"yi": "GEN"}}
    for name, m in want.items():
        i = _info(name)
        assert _measures(i) == m, name
        assert i["class"] == ["escalc", "data.frame"], name
    i = _info("dat.metap", "cholest")
    assert _measures(i) == {"p": "OR"} and i["class"] == ["data.frame"]
    assert len(i["cattrs"][i["names"].index("p")]["ni"]) == 34


def test_object_attributes():
    i = _info("dat.bangertdrowns2004")
    assert i["attrs"] == {"digits": 3, "yi.names": ["yi"], "vi.names": ["vi"]}
    assert i["row_names"][:3] == ["1", "2", "3"] and i["row_names_auto"]
    assert "digits" not in _info("dat.assink2016")["attrs"]
    i = _info("dat.ishak2007")
    assert i["attrs"]["yi.names"] == ["y4i", "y3i", "y2i", "y1i"] and i["attrs"]["vi.names"] == ["v4i", "v3i", "v2i", "v1i"]
    assert i["attrs"]["digits"]["pval"] == 2 and i["attrs"]["digits"]["est"] == 1
    i = _info("dat.bcg")       # a plain data frame in R
    assert i["class"] == ["data.frame"] and i["attrs"] == {} and not any(i["cattrs"])
    assert _info("dat.bauer2002")["row_names"] == ["1", "2", "5", "3", "4"]


def test_escalc_object_and_fit_measure():
    d = mf.load_dataset("dat.berkey1998")
    e = mf.copy_escalc(d)
    assert type(e).__name__ == "Escalc" and e.measure == "MD"
    assert sorted(e["yi"].attrs) == ["measure", "ni"]
    assert mf.rma(e["yi"], e["vi"]).measure == "MD"        # R: rma(dat$yi, dat$vi)
    assert mf.rma("yi", "vi", data=d).measure == "MD"
    assert mf.rma("yi", "vi", data=mf.load_dataset("dat.riley2003")).measure == "GEN"
    assert mf.rma("yi", "vi", data=d, measure="RR").measure == "RR"
    s = mf.summary_escalc(d)                                # R: summary(dat.berkey1998)
    assert np.allclose(s["zi"], np.asarray(d["yi"]) / np.sqrt(np.asarray(d["vi"])), rtol=1e-12)
    try:
        mf.summary_escalc(mf.load_dataset("dat.bcg"))
        raise AssertionError("no error")
    except ValueError as err:
        assert str(err) == "Argument 'object' must be an object of class \"escalc\"."


def test_smd_warning_text_once_per_yi():
    esc = sys.modules["metafor.escalc"]
    del esc._YICHECKS[:]
    d = mf.load_dataset("dat.assink2016")
    got = []
    for _ in range(2):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            assert mf.rma("yi", "vi", data=d).measure == "SMD"
        got.append([str(x.message) for x in w])
    assert got == [[SMD_TEXT], []]


def _printed(x):
    buf = io.StringIO()
    mf.print_escalc(x, file=buf)
    return buf.getvalue().split("\n")


def test_print_wrap_and_integer_na():
    out = _printed(mf.load_dataset("dat.hackshaw1998"))
    assert out[1].rstrip() == "   study       author year   country       design cases   or or.lb or.ub"
    assert max(len(s.rstrip()) for s in out) <= 79
    out = _printed(mf.head_escalc(mf.load_dataset("dat.bangertdrowns2004")))
    assert out[2].rstrip() == "1  1 Ashworth 1992     4     15      NA   1        1    1    1    0    1"
    assert out[3].rstrip() == "2  2    Ayers 1993     2     10      NA   1       NA    1    1    1    0"
    assert out[9].rstrip() == "1       Nursing  60  0.650 0.070"
    e = mf.new_escalc({"a": [1, None, 3], "yi": [.1, .2, .3], "vi": [.1, .1, .1]}, kinds={"a": "integer"},
                      attrs={"yi.names": ["yi"], "vi.names": ["vi"]})
    assert _printed(mf.head_escalc(e, 2))[3].split()[:2] == ["2", "NA"]
