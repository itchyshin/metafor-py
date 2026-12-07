"""ONE status policy for the whole site (reference pages, index, Verification, Compared with R, Plots, Examples).

Every badge is derived here from the same kind of record:  (R cases, passes, tolerance, gaps listed, reasons the counts do not agree).
Nothing in this file is typed per page.  gen.py holds the records; extra_pages.py holds the Compared-with-R entries; both call weakest()
so that one function never carries two different labels on different pages (check.py repeats the comparison on the built HTML).
"""
from __future__ import annotations

import re

# strength order: higher is stronger
# "mk" (Measured, K cases set aside) is a Measured group or name with set-aside noise cases; it is as strong as Measured, so it never changes a weakest-member result.
# "norc" (No R counterpart) is not on the strength scale: it is given only to a name that has no R function or R behaviour to compare and that no record covers.
ORDER = {"measured": 4, "mk": 4, "matches": 3, "partly": 2, "tr": 1, "nv": 0, "norc": 0}
DISPLAY = {"measured": "Measured",
           "mk": "Measured, K cases set aside",
           "norc": "No R counterpart",
           "matches": "Matches R, tolerance not recorded",
           "partly": "Partly matches R",
           "tr": "Checked against R (translation test)",
           "nv": "NOT VERIFIED against R"}
# one badge colour per label (the theme defines .badge.ok / .matches / .partly / .tr / .nv)
CSS = {"measured": "ok", "mk": "ok", "matches": "matches", "partly": "partly", "tr": "tr", "nv": "nv", "norc": "norc"}
GLOSS = {
    "mk": "As Measured, except that K recorded R cases did not match and are set aside because they are R numerical noise: R's own answer moves under a change of 1e-12 in one input "
          "(the record's own pre-fixed R-against-R check) by more than the tolerance, so the package could not be required to match it. Each set-aside case is listed by id, and no other case failed.",
    "norc": "R metafor has no function or behaviour of this name to compare with: it is a type, constant, loader or helper of the Python package, and no recorded comparison covers it. "
            "This is not a weaker form of NOT VERIFIED: there is nothing in R to check it against.",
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
        "Measured, K cases set aside: the same as Measured, except that K unmatched cases are set aside, and only when every unmatched case of the group is classed in the record as R numerical noise "
        "(the comparison itself ran R against R, with one input changed by 1e-12, as a check fixed before the run, and R moved by more than the tolerance, so the package could not be required to match R there). "
        "Set aside never covers a bug of the package, an error-text difference, a fault of R, a fault of the comparison script, a case where the gap is not shown to exceed the movement of R itself, "
        "or a noise rule based only on printed text; if any other unmatched case exists, the status is Partly matches R. Each set-aside case is listed by id. "
        "Partly matches R: any recorded failure, gap or unmatched case (other than the set-aside noise cases), or counts that do not show that every case matched; the status line gives N of M matched. "
        "Checked against R (translation test, N of M): no recorded comparison covers it, but its group passed a translation test against stored R metafor 5.3-4 output "
        "on simulated data with no failed test, and N of M tests passed. "
        "NOT VERIFIED against R: no comparison with R is on record (a check in one worked example or an R 5.3-4 cross-check is reported in the text, but it does not make the status a match). "
        "No R counterpart: the name has no R function or R behaviour to compare (a type, constant, loader or helper of the Python package) and no record compares it; "
        "such names are listed apart with one line each on what kind of name they are. A name that any record covers keeps the label of that record. "
        "Where groups share an exported name, each carries the weakest status of the members. Each exported name has one status, the same on every page.")
# the one standard sentence for counts that disagree
NOT_RECONCILED = "Counts not reconciled"


def tr_label(passes: int, tests: int) -> str:
    """The shown label of a translation-test result: 'Checked against R (translation test, N of M)'."""
    return f"Checked against R (translation test, {passes} of {tests})"


_TR_RE = re.compile(r"^Checked against R \(translation test, \d+ of \d+\)$")
_MK_RE = re.compile(r"^Measured, \d+ cases? set aside$")


def mk_label(k: int) -> str:
    """The shown label of a Measured result with K cases set aside as R numerical noise: 'Measured, K cases set aside'."""
    return f"Measured, {k} case{'' if k == 1 else 's'} set aside"


def key_of_display(s):
    """Label key of a shown label (None when the text is not one of the shared labels)."""
    if s is None:
        return None
    for k, v in DISPLAY.items():
        if k not in ("tr", "mk") and s == v:
            return k
    if _MK_RE.match(s):
        return "mk"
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


def policy(cases, passes, tol, gaps, unrec=None, tol_part=None, set_aside=0):
    """Return (label key, reasons).  cases/passes are ints or None; tol is a string or None; gaps is a bool;
    unrec is a ready detail string when the reports disagree in a way the numbers alone do not show;
    tol_part is the wording of a tolerance the record gives for part of the group only (it is shown, but it is not a tolerance for the group).
    set_aside is the number of unmatched cases that the record classes as R numerical noise; the caller passes it only when EVERY unmatched case of the group is such a case
    (gaps then means a gap other than those cases).  The group then reads Measured (the name-level label 'Measured, K cases set aside' is made from it), never Matches R."""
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
            reasons.append(matched_phrase(cases, passes) + (f"; {set_aside} further case{'' if set_aside == 1 else 's'} set aside as R numerical noise (listed on this page)" if set_aside else ""))
            if passes + set_aside < cases:
                partly = True
    if unrec:
        reasons.append(not_reconciled_sentence(unrec))
    if gaps:
        reasons.append("the record lists gaps (see the gap line)")
        partly = True
    if tol is None:
        reasons.append(f"no tolerance is recorded for the whole group (the record gives {tol_part})" if tol_part else "no tolerance is recorded")
        if set_aside:
            partly = True       # without a recorded tolerance there is no standard that the set-aside cases failed, so nothing is set aside
    if partly:
        return "partly", reasons
    if tol is None:
        return "matches", reasons
    return "measured", reasons
