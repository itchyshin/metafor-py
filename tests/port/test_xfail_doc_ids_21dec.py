# SPDX-License-Identifier: GPL-2.0-or-later
"""XFAIL-OFF-ARM64-21dec.md names the ids found red off arm64 macOS in the runs it cites (21 December 2026; five more on 22 December).

A review found ids that fail on GitHub and on Totoro but were in no list of that document, 63 live-R forest ids that fail on Linux when R
is installed, and ids called "Totoro only" that also fail on arm64 macOS with METAFOR_MV_RLINALG=0.  A second review (22 December) found
five more ids of the full Totoro run in no list, a permutest gap given for the wrong machine and dates one day late.  The document does
not claim to be complete for every configuration, and says so.  This file checks the document's lists, not the tests themselves: nothing
is run."""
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

FIVE = ["tests/port/test_ranef_mv_rnames_live.py::test_kon", "tests/port/test_ranef_mv_rnames_live.py::test_kon_level",
        "tests/port/test_ranef_mv_rnames_live.py::test_kon_transf", "tests/port/test_r14_small.py::test_cumul_decimal_tie_print_matches_r",
        "tests/test_bcg.py::test_table_adapter_example_emits_rows_and_matrix_parity"]
FIVE_HEAD = "## Five ids of the full Totoro run that were in no list"


def _section(head):
    """The text of the section whose heading starts with `head`, up to the next heading of the same level."""
    body = DOC[DOC.index("\n" + head) + 1:]
    return body[:body.index("\n## ", 1)]


def test_the_five_ids_of_the_totoro_run_that_were_in_no_list_are_listed_with_a_cause():
    sec = _section(FIVE_HEAD)
    assert sorted(re.findall(r"^\* `(tests/[^`]+)`", sec, flags=re.M)) == sorted(FIVE)
    assert _block("Run R when the test runs (skipped on GitHub). Fail on Totoro and on the Mac with the switch off") == FIVE[:3]
    assert _block("Runs R when the test runs (skipped on GitHub). Red on Totoro only") == FIVE[3:4]
    assert _block("Fails wherever the package is not installed") == FIVE[4:]
    for words in ("In none of the five does a user get a wrong result", "XPASS(strict)", "No module named 'metafor_pilot'",
                  "2.6e-7 relative", "0.01704999999999999918"):
        assert words in sec, words


def test_the_permutest_gap_is_given_for_the_machine_it_was_measured_on():
    assert "1.47e-2 measured on Totoro" not in DOC
    assert "1.47e-2 and 9.76e-3 in the GitHub run" in DOC
    assert "1.18e-2 and 1.61e-3 on Totoro" in DOC
    assert "5.78e-3 and 1.61e-3 on the Mac" in DOC


def test_dates_are_those_of_the_commits():
    """The first review's entries were committed on 21 December; only the second review's section and the note on it are of 22 December."""
    sec = _section(FIVE_HEAD)
    rest = DOC.replace(sec, "")
    assert rest.count("22 December") == 1 and "only on 22 December" in rest
    assert "22 December" in sec
    for late in ("on 22 December after a review", "21 and 22 December", "Measured on Totoro on 22 December"):
        assert late not in DOC, late


def test_the_document_does_not_claim_to_be_complete():
    assert "**Not a complete list for every configuration.**" in DOC
    assert "no GitHub run confirms it" in DOC
    assert "names every id that is known to stay red" not in DOC


def test_the_five_ids_name_test_functions_of_their_files():
    for tid in FIVE:
        path, func = tid.split("::")
        with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
            assert re.search(r"^def %s\(" % re.escape(func), fh.read(), flags=re.M), tid
