# SPDX-License-Identifier: GPL-2.0-or-later
"""Plot differences from R that the coverage oracles found (COVERAGE-REPORT.md, "Real differences"), now fixed in src.

Each case that was a strict expected failure in test_cov_plots.py, test_cov_plots2.py, test_cov_forest.py,
test_cov_addpoly.py or test_cov_graphics_funs.py is compared here with its R trace (metafor 5.3-4, R 4.6.0), and the
behaviour next to it is checked against what R does.  The R results written into this file (messages, labels, the gray
table) were read from R 5.3-4 on 2026-12-04 with the calls given in the comments.

One difference is a fault in R and is not copied: labbe(lty=<3 line types>, legend=TRUE), see the last tests."""
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_cov_addpoly as TA  # noqa: E402
import test_cov_forest as TF  # noqa: E402
import test_cov_plots as T1  # noqa: E402
import test_cov_plots2 as T2  # noqa: E402
from metafor import uni_methods  # noqa: E402
from metafor.forest_plot import forest_cumul  # noqa: E402
from metafor.influence_plot import plot_infl  # noqa: E402
from metafor.labbe_plot import labbe  # noqa: E402
from metafor.plot_common import RInt  # noqa: E402
from metafor.r_graphics_funs import col2rgb, color_ramp_palette  # noqa: E402
from metafor.radial_plot import radial  # noqa: E402
from metafor.rma_uni import rma_uni  # noqa: E402

# R: match.arg() inside legend(), for funnel(res, legend="oops") and labbe(res, legend="oops")
LEGEND_MSG = ("'arg' should be one of “bottomright”, “bottom”, “bottomleft”, “left”, “topleft”, “top”, “topright”, "
              "“right”, “center”")


def _quiet(f, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f(*a, **kw)


def _labels(res, side):
    return [r["args"].get("labels") for r in res["trace"].records if r["fn"] == "axis" and r["args"]["side"] == side]


# ---------------------------------------------------------------- the former expected failures, against the R traces

FIXED = {"reg.at": T1, "rad.err.pch": T2, "inf.err.style": T2, "cum.tau": T2, "cum2.tabfig": TF, "ad.unknown": TA}


@pytest.mark.parametrize("name", sorted(FIXED))
def test_fixed_case_equals_r_trace(name):
    mod = FIXED[name]
    assert "error" not in mod.CASES[name]
    mod._check(name)


# ---------------------------------------------------------------- radial(pch = 1:3)

def test_radial_pch_shorter_than_k_is_recycled_when_drawn():
    """R: radial(res, pch=1:3) draws 13 points with the symbols 1, 2, 3, 1, ...; the port raised IndexError when it
    drew the figure."""
    res = _quiet(radial, T2.resD, pch=[1, 2, 3])
    pts = [r for r in res["trace"].records if r["fn"] == "points"][-1]
    assert list(pts["args"]["pch"]) == [1, 2, 3] and len(pts["args"]["x"]) == 13
    ax = res["fig"].axes[0]
    drawn = [ln.get_marker() for ln in ax.lines if ln.get_linestyle() == "None"]
    assert len(drawn) == 13 and drawn[:6] == drawn[3:9] and len(set(drawn[:3])) == 3
    plt.close(res["fig"])


# ---------------------------------------------------------------- funnel(legend = "oops")

@pytest.mark.parametrize("pos", ["oops", "Top", ""])
def test_funnel_legend_position_must_be_one_of_rs(pos):
    assert T1.CASES["fun.err.legend"]["error"] == LEGEND_MSG
    with pytest.raises(ValueError) as e:
        _quiet(T1.G, T1.resD, legend=pos)
    assert str(e.value) == LEGEND_MSG


@pytest.mark.parametrize("pos", ["top", "topr", "bottomr", "c"])
def test_funnel_legend_position_may_be_abbreviated_as_in_r(pos):
    """R: funnel(res, legend="topr") runs (match.arg() matches partially) and passes the string on as typed."""
    res = _quiet(T1.G, T1.resD, legend=pos)
    assert [r["args"]["x"] for r in res["trace"].records if r["fn"] == "legend"] == [pos]


def test_labbe_legend_position_must_be_one_of_rs():
    with pytest.raises(ValueError) as e:
        _quiet(labbe, T2.resRR, legend="oops", draw=False)
    assert str(e.value) == LEGEND_MSG


# ---------------------------------------------------------------- forest.cumul.rma(tabfig =)

@pytest.mark.parametrize("tabfig, minus, space", [(1, "−", " "), (2, "–", " "),
                                                  (3, "−", " ")])
def test_forest_cumul_tabfig_symbols(tabfig, minus, space):
    """R: tabfig = 1, 2, 3 set annosym to c(thin space + "[", "," + thin space, "]", minus sign or en dash, en or
    figure space), as in forest.rma()."""
    res = _quiet(forest_cumul, TF.cu, tabfig=tabfig, draw=False)
    anno = [r["args"]["labels"] for r in res["trace"].records
            if r["fn"] == "text" and np.ndim(r["args"]["labels"]) == 1 and len(r["args"]["labels"]) == 13
            and "[" in str(r["args"]["labels"][0])][0]
    assert all("-" not in s and " " not in s for s in anno)
    assert anno[0].startswith(minus) and " [" in anno[0] and ", " in anno[0]
    del space


@pytest.mark.parametrize("annosym", [["a", "b"], list("abcdef"), ["a"]])
def test_forest_cumul_annosym_length(annosym):
    """R: forest(cumul(res), annosym=c("a","b")) stops; the port's forest_cumul() did not check the length."""
    with pytest.raises(ValueError) as e:
        _quiet(forest_cumul, TF.cu, annosym=annosym, draw=False)
    assert str(e.value) == "Argument 'annosym' must be a vector of length 3 (or 4 or 5)."


# ---------------------------------------------------------------- regplot(at =, digits =)

AT = [-1.5, -1, -0.5, 0, 0.5]


@pytest.mark.parametrize("digits, expect", [
    (None, ["-1.5", "-1", "-0.5", "0", "0.5"]),                 # R default digits = 2L: trailing zeros dropped
    (RInt(2), ["-1.5", "-1", "-0.5", "0", "0.5"]),              # R: digits = 2L
    (np.int32(1), ["-1.5", "-1", "-0.5", "0", "0.5"]),          # R: digits = 1L
    (2, ["-1.50", "-1.00", "-0.50", "0.00", "0.50"]),           # R: digits = 2 (a double keeps the zeros)
    (1, ["-1.5", "-1.0", "-0.5", "0.0", "0.5"]),                # R: digits = 1
    (0, ["-2", "-1", "-0", "0", "0"]),                          # R: digits = 0
    ([1, 3], ["-1.5", "-1.0", "-0.5", "0.0", "0.5"]),           # R: digits = c(1, 3)
])
def test_regplot_axis_labels_follow_rs_digits_rule(digits, expect):
    """R: regplot(resMD, mod="ablat", at=c(-1.5,-1,-0.5,0,0.5), digits=...) with axis() traced."""
    kw = {} if digits is None else {"digits": digits}
    res = _quiet(T1.R, T1.resMD, mod="ablat", at=AT, **kw)
    assert [str(s) for s in _labels(res, 2)[0]] == expect


def test_regplot_atransf_labels_keep_zeros_for_a_double():
    """R: regplot(resMD, mod="ablat", atransf=exp, at=log(c(0.25,0.5,1,2)), digits=1) labels 0.2, 0.5, 1.0, 2.0."""
    res = _quiet(T1.R, T1.resMD, mod="ablat", atransf=np.exp, at=np.log([0.25, 0.5, 1, 2]), digits=1)
    assert [str(s) for s in _labels(res, 2)[0]] == ["0.2", "0.5", "1.0", "2.0"]


# ---------------------------------------------------------------- plot.infl.rma.uni(slab.style =)

@pytest.mark.parametrize("style, kind", [(7, None), (0, None), (-1, None), ("a", None), (float("nan"), None),
                                         (1, "ids"), (True, "ids"), ("1", "ids"),
                                         (2, "slab"), (2.9, "slab"), ("2", "slab"), (3, "slab"), (3.7, "slab"),
                                         ("3", "slab")])
def test_plot_infl_slab_style_follows_rs_switch(style, kind):
    """R: ids <- switch(slab.style, "1"=x$ids, "2"=x$inf$slab, "3"=abbreviate(x$inf$slab)); any other single value
    gives NULL and axis(labels=NULL) (the tick positions).  Read from R with axis() traced; the study labels here
    are T1..T13, which abbreviate() leaves as they are."""
    res = _quiet(plot_infl, T2.infD, slab_style=style, plotinf=[1], draw=False)
    lab = _labels(res, 1)[0]
    if kind is None:
        assert lab is None
    elif kind == "ids":
        assert [int(v) for v in lab] == list(range(1, 14))
    else:
        assert [str(v) for v in lab] == ["T%d" % i for i in range(1, 14)]


@pytest.mark.parametrize("style", [[2, 3], None])
def test_plot_infl_slab_style_must_be_one_value(style):
    """R: plot(inf, slab.style=c(2,3)) and slab.style=NULL stop in switch()."""
    with pytest.raises(ValueError) as e:
        _quiet(plot_infl, T2.infD, slab_style=style, draw=False)
    assert str(e.value) == "EXPR must be a length 1 vector"


def test_plot_infl_slab_style_3_abbreviates_as_r():
    """R: abbreviate(paste(dat.bcg$author, dat.bcg$year)) and abbreviate(..., 6); plot_infl() used a copy of
    abbreviate() that differs from R for names with spaces, digits and capitals."""
    from metafor.datasets import load_dataset
    d = load_dataset("dat.bcg")
    slab = ["%s %s" % (a, y) for a, y in zip(d["author"], d["year"])]
    inf = _quiet(uni_methods.influence, _quiet(rma_uni, T2.yi, T2.vi, method="DL", slab=slab))
    r4 = ["A194", "F&S1", "Rea1960", "H&S1", "Fea1", "S&A1", "Vea1", "TPM1", "C&B1", "Rea1961", "Cea1974", "C&W1",
          "Cea1976"]
    r6 = ["Ar1948", "F&S194", "Rea1960", "H&S197", "F-Mea1", "S&A195", "Vea197", "TPTM19", "C&B196", "Rea1961",
          "Cea1974", "C&W196", "Cea1976"]
    for kw, expect in (({}, r4), ({"minlength": 6}, r6)):
        res = _quiet(plot_infl, inf, slab_style=3, plotinf=[1], draw=False, **kw)
        assert [str(v) for v in _labels(res, 1)[0]] == expect


# ---------------------------------------------------------------- addpoly(..., zzz = 1)

def _addpoly(**kw):
    f = TA.FA()
    n0 = len(f.trace.records)
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        TA.AD(f, -0.5, rows=1, **TA.CI, **kw)
    return f.trace.records[n0:], [str(w.message) for w in wl]


def test_addpoly_unknown_argument_goes_to_the_primitives_with_rs_warning():
    """R: addpoly(-0.5, ci.lb=-0.9, ci.ub=-0.1, rows=1, zzz=1, yyy=2) draws the polygon and each of text(), segments()
    and polygon() warns '"zzz" is not a graphical parameter' (and the same for yyy).  The port warns once per name."""
    recs, msgs = _addpoly(zzz=1, yyy=2)
    assert [r["fn"] for r in recs] == ["text", "segments", "polygon", "text"]
    assert all(r["args"]["zzz"] == 1 and r["args"]["yyy"] == 2 for r in recs)
    assert sorted(m for m in msgs if "graphical" in m) == ['"yyy" is not a graphical parameter',
                                                         '"zzz" is not a graphical parameter']


def test_addpoly_graphical_parameter_is_passed_on_without_warning():
    """R: addpoly(..., xpd=TRUE) gives no warning; xpd reaches every primitive."""
    recs, msgs = _addpoly(xpd=True)
    assert all(r["args"]["xpd"] is True for r in recs)
    assert not [m for m in msgs if "graphical" in m]


# ---------------------------------------------------------------- colours

# R: sapply(0:100, function(i) col2rgb(paste0("gray", i))[1])
R_GRAY = [0, 3, 5, 8, 10, 13, 15, 18, 20, 23, 26, 28, 31, 33, 36, 38, 41, 43, 46, 48, 51, 54, 56, 59, 61, 64, 66, 69,
          71, 74, 77, 79, 82, 84, 87, 89, 92, 94, 97, 99, 102, 105, 107, 110, 112, 115, 117, 120, 122, 125, 127, 130,
          133, 135, 138, 140, 143, 145, 148, 150, 153, 156, 158, 161, 163, 166, 168, 171, 173, 176, 179, 181, 184,
          186, 189, 191, 194, 196, 199, 201, 204, 207, 209, 212, 214, 217, 219, 222, 224, 227, 229, 232, 235, 237,
          240, 242, 245, 247, 250, 252, 255]


def test_col2rgb_gray_levels_equal_rs_table():
    """gray50 is 127 and gray90 is 229 in R (the port had 128 and 230)."""
    for i, g in enumerate(R_GRAY):
        assert col2rgb("gray%d" % i) == (g, g, g) and col2rgb("grey%d" % i) == (g, g, g), i


def test_color_ramp_palette_with_gray50_equals_r():
    import test_cov_graphics_funs as TG
    cases = [c for c in TG._of("cp") if "gray50" in c["cols"]]
    assert cases
    for c in cases:
        assert color_ramp_palette(list(np.atleast_1d(c["cols"])), c["n"]) == [s.upper() for s in np.atleast_1d(c["res"])]


def test_color_ramp_between_two_ramp_colours_equals_r():
    """R: colorRampPalette(colorRampPalette(c("red","blue"))(13)[2:3])(50)[43] is "#D70026": approx() gives a blue
    channel of 38.999999999999993 on the arm64 macOS build of R (one fused multiply-add), which rgb() truncates to 38;
    plain arithmetic gives 39.  On builds of R that do not fuse, the port does not fuse either (_fma.R_FUSES)."""
    from metafor._fma import R_FUSES
    cp = color_ramp_palette(["red", "blue"], 13)
    assert cp[1:3] == ["#E90015", "#D4002A"]
    assert color_ramp_palette(cp[1:3], 50)[42] == ("#D70026" if R_FUSES else "#D70027")


# ---------------------------------------------------------------- labbe(lty = <3>, legend = TRUE): a fault in R, not copied

def _labbe_legend(**kw):
    res = _quiet(labbe, T2.resRR, legend=True, draw=False, **kw)
    return [r["args"] for r in res["trace"].records if r["fn"] == "legend"][0]


def test_labbe_legend_has_no_na_entry_where_r_adds_one():
    """R: labbe(res, pi=TRUE, ci=TRUE, legend=TRUE, lty=c("solid","dashed","dotted")) draws a legend with five
    entries, the fifth being NA (text "NA"): sel <- c(lty != "blank" & lty != 0, ci, pi) has five elements for four
    entries.  The port draws R's first four entries."""
    ref = [r["args"] for r in T2.CASES["lab.pi.legend"]["trace"] if r["fn"] == "legend"][0]
    assert len(ref["legend"]) == 5 and ref["legend"][4] == "NA" and ref["lty"][4] == "NA"
    got = _labbe_legend(pi=True, ci=True, lty=["solid", "dashed", "dotted"])
    assert list(got["legend"]) == ref["legend"][:4] and list(got["lty"]) == ref["lty"][:4]
    assert [("NA" if not isinstance(v, (int, float)) else v) for v in got["pch"]] == ref["pch"][:4]


def test_labbe_legend_entries_follow_what_is_drawn():
    """R: labbe(res, ci=TRUE, pi=FALSE, legend=TRUE, lty=c("solid","dashed","blank")) lists "95% Prediction Interval"
    (not drawn) and leaves out the confidence interval (drawn), because the third line type shifts the selection.
    The port lists what is drawn."""
    got = _labbe_legend(ci=True, pi=False, lty=["solid", "dashed", "blank"])
    assert list(got["legend"]) == ["Reference Line of No Effect", "Line for the Estimated Effect",
                                   "95% Confidence Interval"]
