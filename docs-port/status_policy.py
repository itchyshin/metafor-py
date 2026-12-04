"""ONE status policy for the whole site (reference pages, index, Verification, Compared with R, Plots, Examples).

Every badge is derived here from the same kind of record:  (R cases, passes, tolerance, gaps listed, reasons the counts do not agree).
Nothing in this file is typed per page.  gen.py holds the records; extra_pages.py holds the Compared-with-R entries; both call weakest()
so that one function never carries two different labels on different pages (check.py repeats the comparison on the built HTML).
"""
from __future__ import annotations

import re

# strength order: higher is stronger
ORDER = {"measured": 4, "matches": 3, "partly": 2, "tr": 1, "nv": 0}
DISPLAY = {"measured": "Measured",
           "matches": "Matches R, tolerance not recorded",
           "partly": "Partly matches R",
           "tr": "Checked against R (translation test)",
           "nv": "NOT VERIFIED against R"}
# one badge colour per label (the theme defines .badge.ok / .matches / .partly / .tr / .nv)
CSS = {"measured": "ok", "matches": "matches", "partly": "partly", "tr": "tr", "nv": "nv"}
GLOSS = {
    "measured": "The record gives a tolerance, the number of R cases and the number matched; every recorded case matched within that tolerance, and the record lists no gaps.",
    "matches": "Every recorded R case matched and the record lists no gaps, but the record gives no tolerance (how close counts as a match), so the closeness of the agreement is not stated.",
    "partly": "A comparison with R is on record, but at least one recorded case did not match, the record lists gaps (options not implemented or parts not checked), "
              "or the counts do not show that every case matched (no case count, or counts that do not agree with each other). The status line says how many of how many matched.",
    "tr": "No recorded comparison report covers it, but its group passed a translation test: each test compares the Python result with a stored R metafor 5.3-4 output file "
          "on simulated data, and no test failed. N of M says how many tests passed of those run (a skipped test counts as not passed). It is weaker than a recorded comparison: "
          "there is no case count against R and no recorded tolerance.",
    "nv": "No comparison with R is recorded for this one. Treat its results as unchecked; this does not mean it is wrong. A check in one worked example, or an R 5.3-4 cross-check, "
          "is reported in the text where there is one, but it does not make the status a match.",
}
# The ONE rule, in words.  Every page that explains the status prints this sentence; policy() below is the same rule in code, and
# check.py recomputes it from the structured records without calling policy().
RULE = ("Each status is derived from the records by one rule. "
        "Measured: the record gives a tolerance and the number of R cases, every recorded case matched (no more passes than cases), and no gaps are listed. "
        "Matches R, tolerance not recorded: every recorded case matched and no gaps are listed, but no tolerance is recorded. "
        "Partly matches R: any recorded failure, gap or unmatched case, or counts that do not show that every case matched; the status line gives N of M matched. "
        "Checked against R (translation test, N of M): no recorded comparison covers it, but its group passed a translation test against stored R metafor 5.3-4 output "
        "on simulated data with no failed test, and N of M tests passed. "
        "NOT VERIFIED against R: no comparison with R is on record (a check in one worked example or an R 5.3-4 cross-check is reported in the text, but it does not make the status a match). "
        "Where groups share an exported name, each carries the weakest status of the members. Each exported name has one status, the same on every page.")
# the one standard sentence for counts that disagree
NOT_RECONCILED = "Counts not reconciled"


def tr_label(passes: int, tests: int) -> str:
    """The shown label of a translation-test result: 'Checked against R (translation test, N of M)'."""
    return f"Checked against R (translation test, {passes} of {tests})"


_TR_RE = re.compile(r"^Checked against R \(translation test, \d+ of \d+\)$")


def key_of_display(s):
    """Label key of a shown label (None when the text is not one of the shared labels)."""
    if s is None:
        return None
    for k, v in DISPLAY.items():
        if k != "tr" and s == v:
            return k
    return "tr" if _TR_RE.match(s) else None


def is_label(s) -> bool:
    return key_of_display(s) is not None


def weakest(labels):
    labels = list(labels)
    return min(labels, key=lambda k: ORDER[k]) if labels else "nv"


def not_reconciled_sentence(detail: str) -> str:
    return f"{NOT_RECONCILED}: {detail}. These numbers are not a match count."


def matched_phrase(cases, passes) -> str:
    """'N of M matched' wording (only when the counts can be read as a match count)."""
    return f"matched: {passes} of {cases} recorded R cases"


def policy(cases, passes, tol, gaps, unrec=None, tol_part=None):
    """Return (label key, reasons).  cases/passes are ints or None; tol is a string or None; gaps is a bool;
    unrec is a ready detail string when the reports disagree in a way the numbers alone do not show;
    tol_part is the wording of a tolerance the record gives for part of the group only (it is shown, but it is not a tolerance for the group)."""
    reasons = []
    partly = False
    if cases is None:
        reasons.append("the total number of R cases is not stated" + (f" ({passes} passes are recorded)" if passes is not None else ""))
        partly = True
    if passes is None:
        reasons.append("no pass count is stated")
        partly = True
    if cases is not None and passes is not None:
        if passes > cases or unrec:
            partly = True
            if not unrec:
                reasons.append(not_reconciled_sentence(f"{passes} passes are recorded against {cases} R cases"))
        else:
            reasons.append(matched_phrase(cases, passes))
            if passes < cases:
                partly = True
    if unrec:
        reasons.append(not_reconciled_sentence(unrec))
    if gaps:
        reasons.append("the record lists gaps (see the gap line)")
        partly = True
    if tol is None:
        reasons.append(f"no tolerance is recorded for the whole group (the record gives {tol_part})" if tol_part else "no tolerance is recorded")
    if partly:
        return "partly", reasons
    if tol is None:
        return "matches", reasons
    return "measured", reasons
