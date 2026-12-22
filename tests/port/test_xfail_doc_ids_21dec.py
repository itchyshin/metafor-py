# SPDX-License-Identifier: GPL-2.0-or-later
"""XFAIL-OFF-ARM64-21dec.md names every id that is known to stay red off arm64 macOS (21 December 2026).

A review found ids that fail on GitHub and on Totoro but were in no list of that document, 63 live-R forest ids that fail on Linux when R
is installed, and ids called "Totoro only" that also fail on arm64 macOS with METAFOR_MV_RLINALG=0.  This file checks the document's lists,
not the tests themselves: nothing is run."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
with open(os.path.join(HERE, "XFAIL-OFF-ARM64-21dec.md"), encoding="utf-8") as fh:
    DOC = fh.read()

ACTS = ["na.exclude", "na.fail", "na.omit", "na.pass"]
BASE = ["two", "zzz", "zzzchr"] + ["na." + a for a in ACTS] + ["opt." + a for a in ACTS]
F1 = "tests/port/test_forest_dots_na_live_r.py::"
F2 = "tests/port/test_forest_dots_na_live_r_selfix.py::"
FOREST = ([f + "test_dots_and_na_action_equal_live_r[%s.%s]" % (m, c) for f in (F1, F2)
           for m, cs in (("gl", BASE), ("mvM", BASE + ["colax", "las", "lwd", "xpd"])) for c in cs]
          + [F2 + "test_selmodel_measure_kept[sm.%s]" % c for c in BASE])
SIX = ["tests/port/test_permutest.py::test_permutest[LSA6/%s]" % c for c in ("att=2", "btt=2", "exact", "skip.alpha")] + [
    "tests/port/test_glmm.py::test_options_control", "tests/port/test_selmodel_methods.py::test_selmodel[hack/stepcon/default]"]


def _block(start):
    """The ids listed under the paragraph that starts with `start`, up to the next paragraph that is not a list item."""
    lines = DOC[DOC.index("\n" + start) + 1:].split("\n")
    ids = []
    for ln in lines[1:]:
        if ln and not ln.startswith(("* ", "  ")) and ids:
            break
        ids += re.findall(r"^\* `(tests/[^`]+)`", ln)
    return ids


def test_the_six_ids_red_on_github_and_totoro_are_listed():
    assert len(SIX) == 6
    assert set(SIX) <= set(_block("Fail on GitHub and on Totoro"))
    assert "1.5e-2" in DOC and "not rounding" in DOC


def test_the_63_live_r_forest_ids_are_listed():
    assert len(FOREST) == 63 and len(set(FOREST)) == 63
    assert sorted(_block("* **`sm.`")) == sorted(FOREST)


def test_totoro_only_holds_no_id_that_fails_on_the_mac_with_the_switch_off():
    only = _block("Fail on Totoro only")
    both = _block("Fail on Totoro and on the Mac with the switch off")
    assert len(only) == 4 and len(both) == 6
    for key in ("ls-btt", "confint-ls_REML", "confint-alpha2-ls_REML", "test_fixed_tau2_k_equals_p_se_tau2"):
        assert not [i for i in only if key in i] and [i for i in both if key in i], key


def test_three_d_npt7_is_not_said_to_need_more_than_the_fused_multiply_add_on_linux():
    assert "For `three_d` and `three_d_npt7`" not in DOC
    assert "`three_d_npt7` passes" in DOC


def test_every_id_in_the_document_names_an_existing_test_file():
    paths = set(re.findall(r"`(tests/[\w/.]+\.py)::", DOC))
    assert len(paths) >= 20
    for path in sorted(paths):
        assert os.path.isfile(os.path.join(ROOT, path)), path


# ---- second review (22 December 2026) ----------------------------------------------------------------------------


def test_the_permutest_gap_is_given_for_the_machine_it_was_measured_on():
    assert "1.47e-2 measured on Totoro" not in DOC
    assert "1.47e-2 and 9.76e-3 in the GitHub run" in DOC
    assert "1.18e-2 and 1.61e-3 on Totoro" in DOC
    assert "5.78e-3 and 1.61e-3 on the Mac" in DOC


def test_dates_are_those_of_the_commits():
    for late in ("on 22 December after a review", "21 and 22 December", "Measured on Totoro on 22 December"):
        assert late not in DOC, late
